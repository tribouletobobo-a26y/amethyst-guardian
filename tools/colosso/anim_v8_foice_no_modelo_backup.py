# Animações sofisticadas do Colosso de Ametista (guardião blindado com cajado).
# Motor procedural: poses-chave com curvas de aceleração (antecipação, exagero, elástico), camadas de ruído suave,
# ciclo de passada com troca de peso e física de mola para as partes soltas (orelhas, cristais, mandíbula, mãos,
# cabeça estabilizada). O resultado é "assado" em quadros densos (24 fps) que o GeckoLib toca sem depender de easing.
#
# Convenção (espaço de design, graus): +rx leva um membro pendurado para FRENTE e inclina para TRÁS o que aponta
# para cima (peito/cabeça). Inclinar o peito para frente = rx negativo. Abrir a mandíbula = rx negativo.
# Braço/perna direitos ficam em x<0: abrir para fora = rz negativo (o lado esquerdo é espelhado por sym()).
import math, random

FPS = 24
ANIMS = {}

# ------------------------------------------------------------------ curvas de aceleração
def _back(t, s=1.70158): return 1 + (s + 1) * (t - 1) ** 3 + s * (t - 1) ** 2
EASE = {
    'lin': lambda t: t,
    'in': lambda t: t * t * t,
    'out': lambda t: 1 - (1 - t) ** 3,
    'io': lambda t: 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2,
    'sine': lambda t: -(math.cos(math.pi * t) - 1) / 2,
    'backout': lambda t: _back(t),
    'backout2': lambda t: _back(t, 3.2),
    'backin': lambda t: 2.70158 * t ** 3 - 1.70158 * t * t,
    'expoin': lambda t: 0 if t == 0 else 2 ** (10 * t - 10),
    'expoout': lambda t: 1 if t == 1 else 1 - 2 ** (-10 * t),
    'elastic': lambda t: 0 if t == 0 else 1 if t == 1 else 2 ** (-10 * t) * math.sin((t * 10 - .75) * (2 * math.pi / 3)) + 1,
    'hold': lambda t: 0,
    'linear': lambda t: t,
}

class Anim:
    def __init__(self, name, length, loop):
        self.name, self.length, self.loop = name, length, loop
        self.layers = {}        # (bone, ch) -> [fn(t) -> [x,y,z]]
        ANIMS[name] = self
    def add(self, bone, ch, fn): self.layers.setdefault((bone, ch), []).append(fn)
    def value(self, bone, ch, t):
        v = [0.0, 0.0, 0.0]
        for fn in self.layers.get((bone, ch), []):
            d = fn(t); v = [v[i] + d[i] for i in range(3)]
        return v

def wrapt(a, t): return t % a.length if a.loop else min(max(t, 0.0), a.length)

def K(a, bone, ch, keys):
    """poses-chave [(tempo, (x,y,z), curva)] — a curva vale para o trecho que TERMINA naquela pose"""
    ks = [(t, list(v), e) for t, v, *rest in keys for e in [rest[0] if rest else 'io']]
    if a.loop and ks[-1][0] < a.length: ks.append((a.length, ks[0][1], ks[0][2]))
    def fn(t, ks=ks):
        t = wrapt(a, t)
        if t <= ks[0][0]: return ks[0][1]
        for (t0, v0, _), (t1, v1, e) in zip(ks, ks[1:]):
            if t <= t1:
                f = EASE[e]((t - t0) / (t1 - t0) if t1 > t0 else 1.0)
                return [v0[i] + (v1[i] - v0[i]) * f for i in range(3)]
        return ks[-1][1]
    a.add(bone, ch, fn)

def sym(a, bone, ch, keys):
    K(a, bone + '_r', ch, keys)
    if ch == 'position': K(a, bone + '_l', ch, [(t, (-v[0], v[1], v[2]), *r) for t, v, *r in keys])
    else: K(a, bone + '_l', ch, [(t, (v[0], -v[1], -v[2]), *r) for t, v, *r in keys])

def noise(a, bone, ch, amp, speed=1.0, seed=0, env=None):
    """ruído suave (soma de senos); em loop usa ciclos inteiros para emendar sem salto"""
    rnd = random.Random(hash((a.name, bone, ch, seed)) & 0xffffffff)
    comps = []
    for axis in range(3):
        if not amp[axis]: continue
        for k in range(3):
            cyc = max(1, round(speed * a.length * (1.0 + k * 1.37))) if a.loop else speed * (1.0 + k * 1.37 + rnd.random() * 0.3)
            comps.append((axis, amp[axis] / (k + 1.6), cyc, rnd.random() * 6.283))
    def fn(t):
        v = [0.0, 0.0, 0.0]
        tt = wrapt(a, t)
        for axis, am, cyc, ph in comps:
            w = cyc / a.length if a.loop else cyc
            v[axis] += am * math.sin(2 * math.pi * w * tt + ph)
        e = env(tt) if env else 1.0
        return [x * e for x in v]
    a.add(bone, ch, fn)

def tremor(a, bone, ch, amp, t0, t1, hz=11.0, fade=0.15, seed=1):
    """tremor rápido entre t0 e t1 (mandíbula no rugido, impacto, esforço)"""
    def env(t):
        if t < t0 or t > t1: return 0.0
        return min(1.0, (t - t0) / fade, (t1 - t) / fade)
    rnd = random.Random(seed)
    ph = [rnd.random() * 6.283 for _ in range(6)]
    def fn(t):
        e = env(wrapt(a, t))
        if e == 0: return [0, 0, 0]
        return [amp[i] * e * (0.6 * math.sin(2 * math.pi * hz * t + ph[i]) + 0.4 * math.sin(2 * math.pi * hz * 1.73 * t + ph[i + 3])) for i in range(3)]
    a.add(bone, ch, fn)

def shake(a, t_hit, amp=1.0, dur=0.35):
    """chacoalhão de impacto que decai (raiz + peito)"""
    def fn_amp(scale, hz):
        def fn(t):
            d = wrapt(a, t) - t_hit
            if d < 0 or d > dur: return [0, 0, 0]
            e = (1 - d / dur) ** 2 * amp * scale
            return [e * math.sin(2 * math.pi * hz * d), e * math.sin(2 * math.pi * hz * 1.3 * d + 1), 0]
        return fn
    a.add('root', 'position', fn_amp(0.5, 14))
    a.add('chest', 'rotation', fn_amp(2.5, 11))
    a.add('staff', 'rotation', fn_amp(4.0, 9))

def heartbeat(a, bpm=48, strength=0.22, base=0.0, t_scale=None):
    """núcleo pulsando em 'tum-tum' (escala), com batimento em ciclos inteiros quando em loop"""
    beats = max(1, round(a.length * bpm / 60)) if a.loop else a.length * bpm / 60
    period = a.length / beats
    def fn(t):
        p = (wrapt(a, t) % period) / period
        lub = math.exp(-((p - 0.05) / 0.035) ** 2)
        dub = 0.6 * math.exp(-((p - 0.2) / 0.04) ** 2)
        s = (base + strength * (lub + dub)) * (t_scale(wrapt(a, t)) if t_scale else 1.0)
        return [s, s, s]
    a.add('core', 'scale', fn)

# ------------------------------------------------------------------ física de mola (partes soltas)
def spring(a, bone, ch, axis, driver, gain, k=90.0, damp=9.0, bias=0.0, limit=60.0):
    """move bone/ch[axis] como mola puxada pela VELOCIDADE do sinal driver(t): atraso, exagero e balanço natural"""
    dt = 1 / 240
    n = int(round(a.length / dt))
    loops = 3 if a.loop else 1
    xs, x, v = [], 0.0, 0.0
    prev = driver(0.0)
    for L in range(loops):
        out = []
        for i in range(n + 1):
            t = i * dt
            cur = driver(t)
            vel = (cur - prev) / dt if (i or L) else 0.0
            prev = cur
            target = max(-limit, min(limit, gain * vel + bias))
            acc = k * (target - x) - damp * v
            v += acc * dt; x += v * dt
            out.append(x)
        xs = out
    def fn(t, xs=xs):
        i = min(n, max(0, int(round(wrapt(a, t) / dt))))
        r = [0.0, 0.0, 0.0]; r[axis] = xs[i]; return r
    a.add(bone, ch, fn)


def auto_secondary(a, k=1.0):
    """peso e inércia: ombros, cristais, cabeça, punhos e cajado reagem ao corpo com atraso e balanço"""
    vert = lambda t: a.value('root', 'position', t)[1] + a.value('waist', 'position', t)[1]
    pitch = lambda t: a.value('chest', 'rotation', t)[0] + a.value('waist', 'rotation', t)[0] + a.value('root', 'rotation', t)[0]
    yaw = lambda t: a.value('chest', 'rotation', t)[1] + a.value('waist', 'rotation', t)[1]
    roll = lambda t: a.value('chest', 'rotation', t)[2] + a.value('waist', 'rotation', t)[2]
    spring(a, 'head', 'rotation', 0, pitch, -0.05 * k, k=60, damp=11)               # cabeça estabiliza atrasada
    spring(a, 'head', 'rotation', 1, yaw, -0.06 * k, k=60, damp=11)
    for s, sg in (('r', 1), ('l', -1)):
        spring(a, 'shoulder_' + s, 'rotation', 0, lambda t: pitch(t) + vert(t) * 10, 0.05 * k, k=85, damp=7, limit=12)
        spring(a, 'shoulder_' + s, 'rotation', 2, lambda t: roll(t) + vert(t) * 8 * sg, 0.05 * k, k=85, damp=7, limit=10)
        av = (lambda s=s: (lambda t: a.value('arm_' + s, 'rotation', t)[0] + a.value('fore_' + s, 'rotation', t)[0] + pitch(t)))()
        spring(a, 'fore_' + s, 'rotation', 0, av, -0.02 * k, k=80, damp=8, limit=18)
        spring(a, 'hand_' + s, 'rotation', 0, av, -0.045 * k, k=95, damp=7, limit=30)
        az = (lambda s=s: (lambda t: a.value('arm_' + s, 'rotation', t)[2]))()
        spring(a, 'hand_' + s, 'rotation', 2, az, -0.035 * k, k=95, damp=7, limit=22)
    spring(a, 'crystals', 'rotation', 0, lambda t: pitch(t) + vert(t) * 10, 0.06 * k, k=70, damp=5.5, limit=20)
    spring(a, 'crystals', 'rotation', 2, yaw, 0.03 * k, k=70, damp=5.5, limit=12)
    sv = lambda t: a.value('arm_l', 'rotation', t)[0] + a.value('fore_l', 'rotation', t)[0] + a.value('staff', 'rotation', t)[0] + pitch(t)
    spring(a, 'staff', 'rotation', 0, sv, -0.035 * k, k=70, damp=6, limit=20)     # o cajado tem massa: atrasa e balança
    sz = lambda t: a.value('arm_l', 'rotation', t)[2] + yaw(t)
    spring(a, 'staff', 'rotation', 2, sz, -0.03 * k, k=70, damp=6, limit=15)

def gait(a, stride, knee, lean, bob, arm, twist, heavy=1.0, staff_arm=0.45, lag=0.07):
    """passada pesada: contato → descida → passagem → subida, troca de peso e contra-rotação do tronco"""
    L = a.length; w = 2 * math.pi / L
    def leg(side):
        off = 0.0 if side == 'r' else L / 2
        def thigh(t):
            p = ((t + off) % L) / L
            return [stride * math.cos(2 * math.pi * p), 0, 0]
        def shin(t):
            p = ((t + off) % L) / L
            swing = max(0.0, math.sin(2 * math.pi * (p - 0.5))) if p > 0.5 else 0.0
            absorb = 0.25 * max(0.0, math.sin(2 * math.pi * p)) if p < 0.5 else 0.0
            return [-(3 + knee * swing ** 0.8 + knee * absorb), 0, 0]
        def foot(t):
            p = ((t + off) % L) / L
            heel = -10 * math.exp(-(p / 0.06) ** 2) - 10 * math.exp(-((p - 1.0) / 0.06) ** 2)
            toe = 14 * math.exp(-((p - 0.55) / 0.08) ** 2)
            return [heel + toe - (a.value('shin_' + side, 'rotation', t)[0] + a.value('leg_' + side, 'rotation', t)[0]) * 0.4, 0, 0]
        a.add('leg_' + side, 'rotation', thigh); a.add('shin_' + side, 'rotation', shin); a.add('foot_' + side, 'rotation', foot)
    leg('r'); leg('l')
    a.add('root', 'position', lambda t: [0, -bob * heavy * (0.5 + 0.5 * math.cos(2 * w * (t - 0.08 * L))), 0])
    a.add('waist', 'rotation', lambda t: [0, twist * math.cos(w * t), 3.0 * heavy * math.sin(w * t)])
    a.add('chest', 'rotation', lambda t: [lean + 1.6 * math.cos(2 * w * (t - 0.1 * L)), -1.4 * twist * math.cos(w * t), -2.4 * heavy * math.sin(w * t)])
    a.add('head', 'rotation', lambda t: [-lean * 0.5, 0.9 * twist * math.cos(w * t), 1.6 * math.sin(w * t)])
    a.add('arm_r', 'rotation', lambda t: [-arm * math.cos(w * (t - lag * L)), 0, 0])
    a.add('arm_l', 'rotation', lambda t: [arm * staff_arm * math.cos(w * (t - lag * L)), 0, 0])
    a.add('staff', 'rotation', lambda t: [-arm * staff_arm * 0.6 * math.cos(w * (t - 2 * lag * L)), 0, 0])   # o cajado “rema” atrasado

def crystals_pulse(a, keys): K(a, 'crystals', 'scale', keys)

# ==================================================================== IDLE: curvado, transfere o peso de um pé para o outro, punhos fecham
a = Anim('idle', 4.0, True)
K(a, 'root', 'position', [(0, (0, 0, 0)), (1.0, (0.5, -0.3, 0), 'sine'), (2.0, (0, 0, 0), 'sine'), (3.0, (-0.5, -0.3, 0), 'sine'), (4.0, (0, 0, 0), 'sine')])
K(a, 'waist', 'rotation', [(0, (0, 0, 0)), (1.0, (0, 3, -2.5), 'sine'), (2.0, (0, 0, 0), 'sine'), (3.0, (0, -3, 2.5), 'sine'), (4.0, (0, 0, 0), 'sine')])
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (1.0, (2, 0, 1.5), 'sine'), (2.0, (-1, 0, 0), 'sine'), (3.0, (2, 0, -1.5), 'sine'), (4.0, (0, 0, 0), 'sine')])
K(a, 'leg_r', 'rotation', [(0, (0, 0, 0)), (1.0, (0, 0, 2), 'sine'), (2.0, (0, 0, 0), 'sine'), (3.0, (0, 0, -1), 'sine'), (4.0, (0, 0, 0), 'sine')])
K(a, 'leg_l', 'rotation', [(0, (0, 0, 0)), (1.0, (0, 0, 1), 'sine'), (2.0, (0, 0, 0), 'sine'), (3.0, (0, 0, -2), 'sine'), (4.0, (0, 0, 0), 'sine')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (1.4, (4, -12, -4), 'io'), (2.2, (4, -12, -4)), (2.8, (-2, 6, 3), 'io'), (4.0, (0, 0, 0), 'io')])
sym(a, 'hand', 'scale', [(0, (0, 0, 0)), (0.5, (0.05, -0.04, 0.05), 'io'), (0.9, (0, 0, 0), 'io'), (4.0, (0, 0, 0))])
noise(a, 'staff', 'rotation', (1.5, 0, 1.5), 1.0)
heartbeat(a, bpm=30, strength=0.14)
auto_secondary(a, 0.6)

# ==================================================================== IDLE_ALT: bate os punhos um no outro e apoia a foice no ombro
a = Anim('idle_alt', 4.0, False)
K(a, 'arm_r', 'rotation', [(0, (0, 0, 0)), (0.5, (40, 0, -20), 'io'), (0.8, (52, 0, 34), 'expoin'), (1.2, (48, 0, 30)), (1.7, (0, 0, 0), 'io')])
K(a, 'arm_l', 'rotation', [(0, (0, 0, 0)), (0.5, (40, 0, 20), 'io'), (0.8, (52, 0, -34), 'expoin'), (1.2, (48, 0, -30)), (1.7, (10, 0, 0), 'io'),
                           (2.3, (150, 0, 60), 'backout'), (3.3, (148, 0, 58)), (4.0, (0, 0, 0), 'io')])
K(a, 'staff', 'rotation', [(0, (0, 0, 0)), (1.7, (0, 0, 0)), (2.3, (60, 0, -20), 'backout'), (3.3, (58, 0, -20)), (4.0, (0, 0, 0), 'io')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.5, (14, 0, 0), 'io'), (0.8, (8, 0, 0), 'in'), (1.4, (8, 0, 0)), (2.3, (-4, 20, 6), 'io'), (3.3, (-4, 22, 6)), (4.0, (0, 0, 0), 'io')])
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.5, (-6, 0, 0), 'io'), (0.8, (2, 0, 0), 'in'), (1.7, (0, 0, 0), 'io'), (2.3, (4, 8, -3), 'io'), (3.3, (4, 8, -3)), (4.0, (0, 0, 0), 'io')])
crystals_pulse(a, [(0, (0, 0, 0)), (0.8, (0, 0, 0)), (0.9, (0.2, 0.25, 0.2), 'out'), (1.6, (0, 0, 0), 'io')])
shake(a, 0.8, 0.35, 0.2)
heartbeat(a, bpm=36, strength=0.14, t_scale=lambda t: 1 + 1.5 * math.exp(-((t - 0.85) / 0.15) ** 2))
auto_secondary(a)

# ==================================================================== WALK / RUN: passada de gorila, os punhos balançam largos
a = Anim('walk', 1.6, True)
gait(a, stride=22, knee=32, lean=-4, bob=1.0, arm=30, twist=8, heavy=1.3, staff_arm=0.5)
K(a, 'head', 'rotation', [(0, (6, 0, 0))])
heartbeat(a, bpm=56, strength=0.13)
auto_secondary(a)
a = Anim('run', 0.9, True)
gait(a, stride=38, knee=56, lean=-16, bob=1.6, arm=48, twist=10, heavy=1.4, staff_arm=0.55)
K(a, 'head', 'rotation', [(0, (14, 0, 0))])
heartbeat(a, bpm=110, strength=0.14)
auto_secondary(a, 1.2)

# ==================================================================== ATTACK_UPPERCUT: gira o tronco, arma o punho baixo e sobe (impacto 0,5 s)
a = Anim('attack_uppercut', 1.3, False)
T = 0.5
K(a, 'arm_r', 'rotation', [(0, (0, 0, 0)), (0.35, (-34, 0, -10), 'io'), (T, (150, 0, 18), 'expoout'), (0.75, (160, 0, 16), 'out'), (1.3, (0, 0, 0), 'io')])
K(a, 'fore_r', 'rotation', [(0, (0, 0, 0)), (0.35, (40, 0, 0), 'io'), (T, (-10, 0, 0), 'expoout'), (1.3, (0, 0, 0), 'io')])
K(a, 'waist', 'rotation', [(0, (0, 0, 0)), (0.35, (0, -30, 0), 'io'), (T, (0, 24, 0), 'expoout'), (0.75, (0, 28, 0), 'out'), (1.3, (0, 0, 0), 'io')])
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.35, (-14, -8, -6), 'io'), (T, (12, 10, 4), 'expoout'), (0.75, (14, 10, 4)), (1.3, (0, 0, 0), 'io')])
K(a, 'root', 'position', [(0, (0, 0, 0)), (0.35, (0, -2.4, 0), 'io'), (T, (0, 1.2, -1), 'expoout'), (0.75, (0, 0.8, -1)), (1.3, (0, 0, 0), 'io')])
sym(a, 'leg', 'rotation', [(0, (0, 0, 0)), (0.35, (20, 0, -4), 'io'), (T, (-4, 0, 0), 'expoout'), (1.3, (0, 0, 0), 'io')])
sym(a, 'shin', 'rotation', [(0, (0, 0, 0)), (0.35, (-34, 0, 0), 'io'), (T, (0, 0, 0), 'expoout'), (1.3, (0, 0, 0), 'io')])
sym(a, 'foot', 'rotation', [(0, (0, 0, 0)), (0.35, (14, 0, 0), 'io'), (T, (-6, 0, 0), 'expoout'), (1.3, (0, 0, 0), 'io')])
K(a, 'arm_l', 'rotation', [(0, (0, 0, 0)), (0.35, (30, 0, 10), 'io'), (T, (-20, 0, 20), 'expoout'), (1.3, (0, 0, 0), 'io')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.35, (10, 26, 0), 'io'), (T, (-14, -16, 0), 'expoout'), (1.3, (0, 0, 0), 'io')])
shake(a, T, 0.6, 0.25)
crystals_pulse(a, [(0, (0, 0, 0)), (T, (0, 0, 0)), (T + 0.06, (0.18, 0.22, 0.18), 'out'), (1.2, (0, 0, 0), 'io')])
auto_secondary(a)

# ==================================================================== ATTACK_SPIN: braços abertos, dois giros com a foice (acertos 0,65 e 1,15), fica tonto
a = Anim('attack_spin', 2.0, False)
K(a, 'root', 'rotation', [(0, (0, 0, 0)), (0.4, (0, 30, 0), 'io'), (1.45, (0, -720, 0), 'io'), (2.0, (0, -720, 0))])
K(a, 'arm_l', 'rotation', [(0, (0, 0, 0)), (0.4, (0, 0, 100), 'io'), (1.45, (0, 0, 104)), (1.7, (10, 0, 20), 'io'), (2.0, (0, 0, 0), 'io')])
K(a, 'staff', 'rotation', [(0, (0, 0, 0)), (0.4, (-70, 0, 20), 'io'), (1.45, (-70, 0, 20)), (1.7, (-10, 0, 0), 'io'), (2.0, (0, 0, 0), 'io')])
K(a, 'arm_r', 'rotation', [(0, (0, 0, 0)), (0.4, (0, 0, -100), 'io'), (1.45, (0, 0, -104)), (1.7, (10, 0, -20), 'io'), (2.0, (0, 0, 0), 'io')])
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.4, (-8, -14, 0), 'io'), (0.9, (-10, 8, 0), 'io'), (1.45, (-6, 6, 0), 'io'), (2.0, (0, 0, 0), 'io')])
K(a, 'root', 'position', [(0, (0, 0, 0)), (0.4, (0, -1.6, 0), 'io'), (1.45, (0, -1.2, 0)), (1.6, (0.6, -0.4, 0), 'io'), (1.8, (-0.6, -0.4, 0), 'io'), (2.0, (0, 0, 0), 'io')])
# passinhos durante o giro
for i, t0 in enumerate([0.5, 0.75, 1.0, 1.25]):
    side = 'leg_r' if i % 2 == 0 else 'leg_l'
    K(a, side, 'rotation', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + 0.1, (-24, 0, 0), 'out'), (t0 + 0.22, (0, 0, 0), 'in'), (2.0, (0, 0, 0))])
# tonto: cabeça e tronco oscilam
noise(a, 'head', 'rotation', (8, 14, 10), 2.4, env=lambda t: max(0.0, min(1.0, (t - 1.4) / 0.1, (2.0 - t) / 0.2)))
noise(a, 'waist', 'rotation', (0, 0, 6), 1.8, seed=5, env=lambda t: max(0.0, min(1.0, (t - 1.4) / 0.1, (2.0 - t) / 0.2)))
heartbeat(a, bpm=90, strength=0.12)
auto_secondary(a, 1.1)

# ==================================================================== ATTACK_CHARGE: abaixa a cabeça, arrasta a foice, dispara (0,6–1,4) e freia derrapando
a = Anim('attack_charge', 2.2, False)
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.5, (-26, 0, 0), 'io'), (0.6, (-30, 0, 0)), (1.4, (-30, 0, 0)), (1.6, (6, 0, 0), 'out'), (2.2, (0, 0, 0), 'io')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.5, (20, 0, 0), 'io'), (1.4, (20, 0, 0)), (1.6, (-8, 0, 0), 'out'), (2.2, (0, 0, 0), 'io')])
K(a, 'root', 'position', [(0, (0, 0, 0)), (0.5, (0, -2.0, 1.5), 'io'), (0.6, (0, -1.2, 0), 'in'), (1.4, (0, -1.2, 0)), (1.6, (0, -2.0, 1.2), 'out'), (2.2, (0, 0, 0), 'io')])
K(a, 'arm_l', 'rotation', [(0, (0, 0, 0)), (0.5, (-34, 0, 10), 'io'), (1.4, (-34, 0, 10)), (1.6, (40, 0, 20), 'out'), (2.2, (0, 0, 0), 'io')])
K(a, 'staff', 'rotation', [(0, (0, 0, 0)), (0.5, (110, 0, 0), 'io'), (1.4, (110, 0, 0)), (1.6, (-30, 0, 10), 'out'), (2.2, (0, 0, 0), 'io')])
K(a, 'arm_r', 'rotation', [(0, (0, 0, 0)), (0.5, (60, 0, 10), 'io'), (1.4, (60, 0, 10)), (1.6, (30, 0, -20), 'out'), (2.2, (0, 0, 0), 'io')])
# pés raspando na preparação, corrida forte, freada com as pernas à frente
K(a, 'leg_r', 'rotation', [(0, (0, 0, 0)), (0.15, (-14, 0, 0), 'io'), (0.3, (8, 0, 0), 'io'), (0.45, (-14, 0, 0), 'io'), (0.6, (0, 0, 0), 'io'), (1.4, (0, 0, 0)), (1.6, (-34, 0, 0), 'out'), (2.2, (0, 0, 0), 'io')])
K(a, 'leg_l', 'rotation', [(0, (0, 0, 0)), (0.6, (10, 0, 0), 'io'), (1.4, (10, 0, 0)), (1.6, (20, 0, 0), 'out'), (2.2, (0, 0, 0), 'io')])
def dash(t, ph):
    if t < 0.6 or t > 1.4: return 0.0
    env = min(1.0, (t - 0.6) / 0.08, (1.4 - t) / 0.08)
    return env * math.cos(2 * math.pi * (t - 0.6) / 0.4 + ph)
for side, ph in (('r', 0.0), ('l', math.pi)):
    a.add('leg_' + side, 'rotation', (lambda ph: lambda t: [40 * dash(t, ph), 0, 0])(ph))
    a.add('shin_' + side, 'rotation', (lambda ph: lambda t: [-30 * max(0.0, -dash(t, ph + 0.6)) - 10 * (0.6 <= t <= 1.4), 0, 0])(ph))
a.add('root', 'position', lambda t: [0, -0.8 * abs(dash(t, 0.3)), 0])
a.add('waist', 'rotation', lambda t: [0, 6 * dash(t, 0), 0])
crystals_pulse(a, [(0, (0, 0, 0)), (0.6, (0.12, 0.15, 0.12), 'io'), (1.4, (0.12, 0.15, 0.12)), (2.2, (0, 0, 0), 'io')])
shake(a, 1.5, 0.5, 0.3)
heartbeat(a, bpm=110, strength=0.13)
auto_secondary(a, 1.2)

# ==================================================================== ATTACK_LEAP: agacha (0–0,5), salta, se encolhe no ar e cai com os punhos (1,35 s)
a = Anim('attack_leap', 2.4, False)
T0, T1 = 0.5, 1.35
K(a, 'root', 'position', [(0, (0, 0, 0)), (0.45, (0, -3.2, 0), 'io'), (T0, (0, 0.8, 0), 'expoout'), (T1 - 0.05, (0, 0, 0)), (T1, (0, -3.6, -1), 'expoin'), (1.7, (0, -3.2, -1)), (2.4, (0, 0, 0), 'io')])
sym(a, 'leg', 'rotation', [(0, (0, 0, 0)), (0.45, (36, 0, -4), 'io'), (T0, (-16, 0, 0), 'expoout'), (0.75, (40, 0, -6), 'io'), (T1 - 0.1, (10, 0, -4), 'io'), (T1, (36, 0, -8), 'expoin'), (1.7, (32, 0, -8)), (2.4, (0, 0, 0), 'io')])
sym(a, 'shin', 'rotation', [(0, (0, 0, 0)), (0.45, (-60, 0, 0), 'io'), (T0, (0, 0, 0), 'expoout'), (0.75, (-70, 0, 0), 'io'), (T1 - 0.1, (-20, 0, 0), 'io'), (T1, (-58, 0, 0), 'expoin'), (1.7, (-52, 0, 0)), (2.4, (0, 0, 0), 'io')])
sym(a, 'foot', 'rotation', [(0, (0, 0, 0)), (0.45, (24, 0, 0), 'io'), (T0, (-20, 0, 0), 'expoout'), (0.75, (10, 0, 0), 'io'), (T1, (22, 0, 0), 'expoin'), (1.7, (20, 0, 0)), (2.4, (0, 0, 0), 'io')])
sym(a, 'arm', 'rotation', [(0, (0, 0, 0)), (0.45, (-40, 0, 0), 'io'), (T0, (110, 0, -20), 'expoout'), (0.9, (150, 0, -60), 'io'), (T1 - 0.1, (150, 0, -50)), (T1, (60, 0, -10), 'expoin'), (1.7, (56, 0, -10)), (2.4, (0, 0, 0), 'io')])
K(a, 'staff', 'rotation', [(0, (0, 0, 0)), (0.9, (40, 0, 0), 'io'), (T1 - 0.1, (40, 0, 0)), (T1, (-40, 0, 0), 'expoin'), (2.4, (0, 0, 0), 'io')])
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.45, (-22, 0, 0), 'io'), (T0, (10, 0, 0), 'expoout'), (0.9, (8, 0, 0)), (T1, (-30, 0, 0), 'expoin'), (1.7, (-26, 0, 0)), (2.4, (0, 0, 0), 'io')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.45, (16, 0, 0), 'io'), (T0, (-14, 0, 0), 'expoout'), (0.9, (10, 0, 0), 'io'), (T1, (-10, 0, 0), 'in'), (2.4, (0, 0, 0), 'io')])
crystals_pulse(a, [(0, (0, 0, 0)), (T1, (0, 0, 0)), (T1 + 0.08, (0.3, 0.36, 0.3), 'out'), (2.3, (0, 0, 0), 'io')])
shake(a, T1, 1.0, 0.35)
heartbeat(a, bpm=110, strength=0.13, t_scale=lambda t: 1 + 2.2 * math.exp(-((t - T1) / 0.12) ** 2))
auto_secondary(a)

# ==================================================================== CAST_SPIKES: ergue a foice e crava a lâmina no chão (0,7 s): a trilha parte dali
a = Anim('cast_spikes', 1.8, False)
T = 0.7
K(a, 'arm_l', 'rotation', [(0, (0, 0, 0)), (0.5, (150, 0, 50), 'backout'), (T, (60, 0, 6), 'expoin'), (1.25, (58, 0, 6)), (1.45, (90, 0, 20), 'io'), (1.8, (0, 0, 0), 'io')])
K(a, 'staff', 'rotation', [(0, (0, 0, 0)), (0.5, (30, 0, -10), 'io'), (T, (-70, 0, 4), 'expoin'), (1.25, (-70, 0, 4)), (1.8, (0, 0, 0), 'io')])
K(a, 'arm_r', 'rotation', [(0, (0, 0, 0)), (0.5, (30, 0, -50), 'io'), (T, (50, 0, -14), 'in'), (1.25, (50, 0, -14)), (1.8, (0, 0, 0), 'io')])
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.5, (12, 6, 0), 'io'), (T, (-26, -6, 0), 'expoin'), (1.25, (-24, -6, 0)), (1.8, (0, 0, 0), 'io')])
K(a, 'root', 'position', [(0, (0, 0, 0)), (0.5, (0, 0.6, 0), 'io'), (T, (0, -1.8, -0.6), 'expoin'), (1.25, (0, -1.6, -0.6)), (1.8, (0, 0, 0), 'io')])
sym(a, 'leg', 'rotation', [(0, (0, 0, 0)), (T, (16, 0, -6), 'in'), (1.25, (16, 0, -6)), (1.8, (0, 0, 0), 'io')])
sym(a, 'shin', 'rotation', [(0, (0, 0, 0)), (T, (-26, 0, 0), 'in'), (1.25, (-26, 0, 0)), (1.8, (0, 0, 0), 'io')])
sym(a, 'foot', 'rotation', [(0, (0, 0, 0)), (T, (10, 0, 0), 'in'), (1.25, (10, 0, 0)), (1.8, (0, 0, 0), 'io')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.5, (-12, 0, 0), 'io'), (T, (14, 0, 0), 'in'), (1.25, (6, 0, 0)), (1.8, (0, 0, 0), 'io')])
crystals_pulse(a, [(0, (0, 0, 0)), (0.5, (0.12, 0.15, 0.12), 'io'), (T + 0.06, (0.26, 0.32, 0.26), 'out'), (1.8, (0, 0, 0), 'io')])
tremor(a, 'staff', 'rotation', (2, 0, 2), T, 1.25, hz=10, fade=0.15)
shake(a, T, 0.7, 0.3)
auto_secondary(a)

# ==================================================================== HIT: torce o tronco e dá meio passo para trás
a = Anim('hit', 0.6, False)
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.06, (10, -10, 5), 'expoout'), (0.6, (0, 0, 0), 'io')])
K(a, 'waist', 'rotation', [(0, (0, 0, 0)), (0.06, (0, -6, 0), 'expoout'), (0.6, (0, 0, 0), 'io')])
K(a, 'root', 'position', [(0, (0, 0, 0)), (0.06, (0, 0, 1.0), 'expoout'), (0.6, (0, 0, 0), 'io')])
K(a, 'leg_r', 'rotation', [(0, (0, 0, 0)), (0.12, (-16, 0, 0), 'out'), (0.35, (0, 0, 0), 'io')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.06, (14, -14, -6), 'expoout'), (0.6, (0, 0, 0), 'io')])
sym(a, 'arm', 'rotation', [(0, (0, 0, 0)), (0.06, (-12, 0, -10), 'expoout'), (0.6, (0, 0, 0), 'io')])
auto_secondary(a, 1.3)

# ==================================================================== ROAR: bate no peito três vezes (0,4/0,7/1,0) e ruge de braços abertos (1,3 s)
a = Anim('roar', 3.0, False)
def beat(side, t):
    inward = -46 if side == 'r' else 46
    return [(t - 0.18, (20, 0, 0), 'io'), (t, (74, 0, inward), 'expoin'), (t + 0.1, (66, 0, inward * 0.85), 'out')]
K(a, 'arm_r', 'rotation', [(0, (0, 0, 0))] + beat('r', 0.4) + [(0.7, (30, 0, 0), 'io')] + beat('r', 1.0) + [(1.3, (40, 0, -84), 'backout'), (2.5, (38, 0, -80)), (3.0, (0, 0, 0), 'io')])
K(a, 'arm_l', 'rotation', [(0, (0, 0, 0)), (0.4, (20, 0, 0), 'io')] + beat('l', 0.7) + [(1.0, (30, 0, 0), 'io'), (1.3, (40, 0, 84), 'backout'), (2.5, (38, 0, 80)), (3.0, (0, 0, 0), 'io')])
sym(a, 'fore', 'rotation', [(0, (0, 0, 0)), (0.3, (40, 0, 0), 'io'), (1.1, (40, 0, 0)), (1.3, (-10, 0, 0), 'out'), (2.5, (-10, 0, 0)), (3.0, (0, 0, 0), 'io')])
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.2, (6, 0, 0), 'io'), (0.4, (4, 4, 0), 'in'), (0.7, (4, -4, 0), 'in'), (1.0, (6, 4, 0), 'in'), (1.15, (-10, 0, 0), 'io'), (1.3, (16, 0, 0), 'backout'), (2.5, (14, 0, 0)), (3.0, (0, 0, 0), 'io')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (1.1, (6, 0, 0), 'io'), (1.15, (12, 0, 0), 'io'), (1.3, (-24, 0, 0), 'backout'), (2.5, (-22, 0, 0)), (3.0, (0, 0, 0), 'io')])
K(a, 'root', 'position', [(0, (0, 0, 0)), (1.15, (0, -1.2, 0), 'io'), (1.3, (0, 0.6, 0), 'out'), (2.5, (0, 0.4, 0)), (3.0, (0, 0, 0), 'io')])
sym(a, 'leg', 'rotation', [(0, (0, 0, 0)), (1.15, (6, 0, 0), 'io'), (1.3, (0, 0, -8), 'out'), (2.5, (0, 0, -8)), (3.0, (0, 0, 0), 'io')])
for t0 in (0.4, 0.7, 1.0): shake(a, t0, 0.3, 0.15)
tremor(a, 'chest', 'rotation', (1.8, 1.4, 1.4), 1.3, 2.5, hz=9)
crystals_pulse(a, [(0, (0, 0, 0)), (0.4, (0.06, 0.08, 0.06), 'out'), (0.7, (0.12, 0.15, 0.12), 'out'), (1.0, (0.18, 0.22, 0.18), 'out'), (1.3, (0.3, 0.36, 0.3), 'backout'), (2.5, (0.26, 0.32, 0.26)), (3.0, (0, 0, 0), 'io')])
heartbeat(a, bpm=100, strength=0.15, t_scale=lambda t: 1 + 2.5 * max(0.0, min(1.0, (t - 0.3) / 1.0)) * (1 if t < 2.5 else max(0.0, 1 - (t - 2.5) / 0.5)))
auto_secondary(a, 0.8)

# ==================================================================== SUMMON: ergue os dois punhos e soca o chão (1,0 s); os espíritos sobem
a = Anim('summon', 2.2, False)
T = 1.0
sym(a, 'arm', 'rotation', [(0, (0, 0, 0)), (0.75, (150, 0, -56), 'backout'), (T, (64, 0, -8), 'expoin'), (1.5, (60, 0, -8)), (2.2, (0, 0, 0), 'io')])
sym(a, 'fore', 'rotation', [(0, (0, 0, 0)), (0.75, (10, 0, 0), 'io'), (T, (-14, 0, 0), 'in'), (1.5, (-14, 0, 0)), (2.2, (0, 0, 0), 'io')])
K(a, 'staff', 'rotation', [(0, (0, 0, 0)), (0.75, (30, 0, 0), 'io'), (T, (-30, 0, 0), 'in'), (2.2, (0, 0, 0), 'io')])
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.75, (14, 0, 0), 'io'), (T, (-36, 0, 0), 'expoin'), (1.5, (-32, 0, 0)), (2.2, (0, 0, 0), 'io')])
K(a, 'root', 'position', [(0, (0, 0, 0)), (0.75, (0, 0.8, 0), 'io'), (T, (0, -3.0, -0.8), 'expoin'), (1.5, (0, -2.8, -0.8)), (2.2, (0, 0, 0), 'io')])
sym(a, 'leg', 'rotation', [(0, (0, 0, 0)), (T, (30, 0, -8), 'in'), (1.5, (30, 0, -8)), (2.2, (0, 0, 0), 'io')])
sym(a, 'shin', 'rotation', [(0, (0, 0, 0)), (T, (-46, 0, 0), 'in'), (1.5, (-46, 0, 0)), (2.2, (0, 0, 0), 'io')])
sym(a, 'foot', 'rotation', [(0, (0, 0, 0)), (T, (16, 0, 0), 'in'), (1.5, (16, 0, 0)), (2.2, (0, 0, 0), 'io')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.75, (-16, 0, 0), 'io'), (T, (10, 0, 0), 'in'), (1.3, (-18, 0, 0), 'io'), (1.6, (-18, 0, 0)), (2.2, (0, 0, 0), 'io')])
crystals_pulse(a, [(0, (0, 0, 0)), (T, (0, 0, 0)), (1.1, (0.28, 0.34, 0.28), 'out'), (2.2, (0, 0, 0), 'io')])
shake(a, T, 0.9, 0.3)
auto_secondary(a)

# ==================================================================== EMERGE: os cristais brotam, as mãos agarram a borda e ele se puxa para fora
a = Anim('emerge', 3.0, False)
K(a, 'root', 'position', [(0, (0, -46, 0)), (0.6, (0, -40, 0), 'io'), (1.2, (0, -24, 0), 'io'), (1.6, (0, -20, 0), 'out'), (2.3, (0, -2.0, 0), 'io'), (2.6, (0, 0.8, 0), 'out'), (3.0, (0, 0, 0), 'io')])
tremor(a, 'root', 'position', (0.3, 0, 0.3), 0.0, 2.4, hz=10, fade=0.3)
sym(a, 'arm', 'rotation', [(0, (150, 0, -30)), (1.2, (160, 0, -40), 'io'), (1.6, (70, 0, -20), 'expoin'), (2.3, (40, 0, -10), 'io'), (2.6, (-6, 0, 0), 'out'), (3.0, (0, 0, 0), 'io')])
sym(a, 'fore', 'rotation', [(0, (0, 0, 0)), (1.6, (40, 0, 0), 'in'), (2.3, (20, 0, 0), 'io'), (3.0, (0, 0, 0), 'io')])
K(a, 'chest', 'rotation', [(0, (-30, 0, 0)), (1.6, (-34, 0, 0), 'io'), (2.3, (-10, 0, 0), 'io'), (2.6, (12, 0, 0), 'backout'), (3.0, (0, 0, 0), 'io')])
K(a, 'head', 'rotation', [(0, (30, 0, 0)), (1.6, (-10, 0, 0), 'io'), (2.6, (-20, 0, 0), 'out'), (3.0, (0, 0, 0), 'io')])
K(a, 'crystals', 'scale', [(0, (-0.9, -0.9, -0.9)), (0.6, (0.2, 0.3, 0.2), 'backout'), (1.0, (0, 0, 0), 'io'), (2.6, (0.2, 0.25, 0.2), 'out'), (3.0, (0, 0, 0), 'io')])
for t0 in (0.6, 1.6): shake(a, t0, 0.5, 0.3)
heartbeat(a, bpm=70, strength=0.12, t_scale=lambda t: 0.4 + 0.6 * min(1.0, t / 2.4))
auto_secondary(a, 0.7)

# ==================================================================== DEATH: cambaleia, a foice pende, os joelhos cedem e ele desaba sobre os punhos
a = Anim('death', 3.0, False)
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.2, (14, 0, -4), 'expoout'), (0.7, (-4, 0, 8), 'io'), (1.4, (-10, 0, 0), 'in'), (1.9, (-42, 0, 2), 'expoin'), (2.1, (-38, 0, 2), 'out'), (3.0, (-46, 0, 4), 'io')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.2, (-16, 0, 0), 'expoout'), (0.7, (6, 0, -10), 'io'), (1.9, (10, 0, 0), 'in'), (2.6, (24, 0, 8), 'io'), (3.0, (30, 0, 10), 'io')])
K(a, 'arm_l', 'rotation', [(0, (0, 0, 0)), (0.2, (-20, 0, 24), 'expoout'), (0.7, (0, 0, 6), 'io'), (1.9, (36, 0, 0), 'expoin'), (3.0, (36, 0, 0))])
K(a, 'staff', 'rotation', [(0, (0, 0, 0)), (0.7, (40, 0, 30), 'io'), (1.0, (80, 0, 40), 'in'), (3.0, (82, 0, 40))])
K(a, 'arm_r', 'rotation', [(0, (0, 0, 0)), (0.2, (-20, 0, -24), 'expoout'), (0.7, (10, 0, -6), 'io'), (1.9, (36, 0, 0), 'expoin'), (3.0, (36, 0, 0))])
for side in ('r', 'l'):
    K(a, 'leg_' + side, 'rotation', [(0, (0, 0, 0)), (0.7, (-6, 0, 0), 'io'), (1.4, (10, 0, 0), 'in'), (3.0, (10, 0, 0))])
    K(a, 'shin_' + side, 'rotation', [(0, (0, 0, 0)), (0.7, (-6, 0, 0), 'io'), (1.4, (-88, 0, 0), 'in'), (3.0, (-88, 0, 0))])
    K(a, 'foot_' + side, 'rotation', [(0, (0, 0, 0)), (1.4, (-2, 0, 0), 'in'), (3.0, (-2, 0, 0))])
K(a, 'root', 'position', [(0, (0, 0, 0)), (0.2, (0, 0, 1.2), 'expoout'), (0.7, (0.6, 0, 0.6), 'io'), (1.4, (0, -5.6, 0), 'in'), (1.55, (0, -5.1, 0), 'out'), (1.7, (0, -5.6, 0), 'io'), (3.0, (0, -5.6, 0))])
shake(a, 1.4, 0.9, 0.3); shake(a, 1.9, 0.7, 0.3)
tremor(a, 'chest', 'rotation', (1.0, 0.6, 1.0), 2.1, 2.9, hz=6, fade=0.3)
def core_death(t):
    if t < 1.9: return max(0.4, 1.0 - t * 0.25)
    flick = 0.15 * math.sin(t * 40)
    return max(0.05, 0.55 - (t - 1.9) * 0.45 + flick)
a.add('core', 'scale', lambda t: [core_death(wrapt(a, t)) - 1] * 3)
crystals_pulse(a, [(0, (0, 0, 0)), (1.9, (0.12, 0.14, 0.12), 'out'), (3.0, (-0.25, -0.3, -0.25), 'io')])
auto_secondary(a, 0.8)

# ==================================================================== ROSTO: expressões faciais (sobrancelhas, olhos, mandíbula)
# sobrancelha direita: rz negativo abaixa a ponta de dentro (bravo); esquerda é o espelho. Olhos: escala em Y (piscar, apertar, arregalar).
def _F(br, bl, by=0.0, ey=0.0, ex=0.0, jaw=0.0, el=None):
    d = {'brow_r': {'rotation': (0, 0, br), 'position': (0, by, 0)}, 'brow_l': {'rotation': (0, 0, bl), 'position': (0, by, 0)},
         'eye_r': {'scale': (ex, ey, 0)}, 'eye_l': {'scale': el if el else (ex, ey, 0)}, 'jaw': {'rotation': (jaw, 0, 0)}}
    return d
EXPR = {
    'neutral': _F(0, 0),
    'calm':    _F(6, -6, 0.2, -0.25),                       # relaxado, pálpebras pesadas
    'curious': dict(_F(0, 0), brow_r={'rotation': (0, 0, 12), 'position': (0, 0.9, 0)}),
    'angry':   _F(-12, 12, -0.4, -0.35),
    'furious': _F(-18, 18, -0.6, -0.5, 0, -8),              # rosna mostrando as presas
    'effort':  _F(-16, 16, -0.6, -0.6, 0, -5),              # força: olhos apertados
    'shout':   _F(-14, 14, -0.2, 0.2, 0.15, -24),           # grito no impacto
    'roar':    _F(-10, 10, 0.4, 0.35, 0.2, -40),
    'pain':    _F(24, -24, 0.5, -0.85, 0, -12),
    'dizzy':   dict(_F(20, 6, 0.0, -0.6, 0, -14, el=(0.25, 0.3, 0)), brow_r={'rotation': (0, 0, 20), 'position': (0, 0.7, 0)}),
    'smug':    dict(_F(-6, 14, -0.2, -0.3), brow_l={'rotation': (0, 0, 14), 'position': (0, -0.5, 0)}, jaw={'rotation': (-3, 0, 0)}),
    'dead':    _F(10, -10, -0.3, -0.97, -0.4, -20),
}
def expr(a, keys):
    """keys: [(tempo, 'expressão', curva)] — mistura as expressões ao longo da animação"""
    tracks = {}
    for t, name, *e in keys:
        pre = EXPR[name]
        for bone in ('brow_r', 'brow_l', 'eye_r', 'eye_l', 'jaw'):
            for ch in ('rotation', 'position', 'scale'):
                v = pre.get(bone, {}).get(ch, (0, 0, 0))
                tracks.setdefault((bone, ch), []).append((t, v, e[0] if e else 'io'))
    for (bone, ch), ks in tracks.items():
        if any(any(abs(x) > 1e-6 for x in v) for _, v, _ in ks): K(a, bone, ch, ks)
def blink(a, times, dur=0.16):
    def fn(t):
        t = wrapt(a, t); v = 0.0
        for t0 in times:
            x = (t - t0) / dur
            if 0 <= x <= 1: v = max(v, math.sin(math.pi * x) ** 0.6)
        return [0, -0.95 * v, 0]
    a.add('eye_r', 'scale', fn); a.add('eye_l', 'scale', fn)
def eye_dart(a, keys):
    """olhar: desloca os dois olhos um pouco (x) — keys [(t, dx)]"""
    K(a, 'eye_r', 'position', [(t, (dx, 0, 0), 'io') for t, dx in keys]); K(a, 'eye_l', 'position', [(t, (dx, 0, 0), 'io') for t, dx in keys])

# ==================================================================== FOICE: anéis giram, gema pulsa, lâmina reage
def rings(a, keys):
    """keys [(tempo, voltas acumuladas, curva)] — anel 1 e 3 num sentido, anel 2 no outro (inteiras nos loops)"""
    K(a, 'staff_ring_1', 'rotation', [(t, (0, 360 * v, 0), *e) for t, v, *e in keys])
    K(a, 'staff_ring_2', 'rotation', [(t, (0, -360 * v, 0), *e) for t, v, *e in keys])
    K(a, 'staff_ring_3', 'rotation', [(t, (0, 720 * v, 0), *e) for t, v, *e in keys])
def gem(a, keys, spin=0):
    K(a, 'staff_gem', 'scale', [(t, (v, v, v), *e) for t, v, *e in keys])
    if spin: K(a, 'staff_gem', 'rotation', [(0, (0, 0, 0), 'linear'), (a.length, (0, 360 * spin, 0), 'linear')])
def blade(a, keys):
    """keys [(tempo, (rx, ry, rz), curva)] — a lâmina gira em volta da cabeça da foice"""
    K(a, 'staff_blade', 'rotation', keys)
def blade_flash(a, times, amp=0.25, dur=0.3):
    def fn(t):
        t = wrapt(a, t); v = 0.0
        for t0 in times:
            if t0 <= t <= t0 + dur: v = max(v, math.exp(-((t - t0) / (dur * 0.35)) ** 2))
        return [v * amp * 0.3, v * amp, v * amp]
    a.add('staff_blade', 'scale', fn)

A = ANIMS
# ---- parado
a = A['idle']
expr(a, [(0, 'calm'), (1.2, 'calm'), (1.5, 'curious'), (2.3, 'curious'), (2.7, 'calm'), (4.0, 'calm')])
blink(a, [0.6, 3.1, 3.45]); eye_dart(a, [(0, 0), (1.4, -0.5), (2.3, -0.5), (2.8, 0.3), (3.6, 0), (4.0, 0)])
rings(a, [(0, 0, 'linear'), (4.0, 1, 'linear')]); gem(a, [(0, 0), (2.0, 0.12, 'sine'), (4.0, 0, 'sine')], spin=1)
a = A['idle_alt']
expr(a, [(0, 'calm'), (0.5, 'effort'), (0.85, 'shout'), (1.3, 'smug'), (2.3, 'smug'), (3.3, 'calm'), (4.0, 'calm')])
blink(a, [1.5, 3.5]); eye_dart(a, [(0, 0), (1.9, 0.6), (3.2, 0.6), (4.0, 0)])
rings(a, [(0, 0), (1.7, 0.2), (2.4, 1.5, 'io'), (4.0, 2, 'io')]); gem(a, [(0, 0), (0.8, 0), (0.9, 0.4, 'out'), (1.6, 0)], spin=1)
blade(a, [(0, (0, 0, 0)), (1.7, (0, 0, 0)), (2.3, (0, 0, 12), 'backout'), (3.3, (0, 0, 12)), (4.0, (0, 0, 0))])
blade_flash(a, [0.85])
# ---- locomoção
a = A['walk']
expr(a, [(0, 'angry'), (1.6, 'angry')]); blink(a, [1.1])
rings(a, [(0, 0, 'linear'), (1.6, 1, 'linear')]); gem(a, [(0, 0), (0.8, 0.08, 'sine'), (1.6, 0, 'sine')])
a = A['run']
expr(a, [(0, 'furious'), (0.9, 'furious')])
rings(a, [(0, 0, 'linear'), (0.9, 1, 'linear')]); gem(a, [(0, 0.1), (0.45, 0.22, 'sine'), (0.9, 0.1, 'sine')])
blade(a, [(0, (20, 0, 0))])
# ---- ataques
a = A['attack_uppercut']
expr(a, [(0, 'angry'), (0.3, 'effort'), (0.5, 'shout', 'expoout'), (0.8, 'furious'), (1.3, 'angry')])
rings(a, [(0, 0), (0.5, 1, 'expoout'), (1.3, 1.5)]); gem(a, [(0, 0), (0.5, 0.35, 'out'), (1.3, 0)])
a = A['attack_spin']
expr(a, [(0, 'angry'), (0.35, 'effort'), (0.5, 'furious'), (1.35, 'furious'), (1.5, 'dizzy'), (1.85, 'dizzy'), (2.0, 'angry')])
blink(a, [1.6, 1.78], dur=0.1)
rings(a, [(0, 0), (0.4, 0.3), (1.45, 4, 'io'), (2.0, 4.3, 'out')]); gem(a, [(0, 0), (0.5, 0.3), (1.4, 0.3), (1.7, -0.1), (2.0, 0)])
blade(a, [(0, (0, 0, 0)), (0.4, (0, 0, 35), 'backout'), (1.45, (0, 0, 35)), (1.7, (0, 0, -6), 'io'), (2.0, (0, 0, 0))])
blade_flash(a, [0.65, 1.15])
a = A['attack_charge']
expr(a, [(0, 'angry'), (0.4, 'furious'), (0.6, 'roar'), (1.35, 'roar'), (1.55, 'effort'), (2.2, 'angry')])
rings(a, [(0, 0), (0.6, 1), (1.4, 5, 'linear'), (2.2, 5.5, 'out')]); gem(a, [(0, 0), (0.6, 0.3), (1.4, 0.3), (2.2, 0)])
blade(a, [(0, (0, 0, 0)), (0.5, (40, 0, 0), 'io'), (1.4, (40, 0, 0)), (1.6, (-15, 0, 0), 'out'), (2.2, (0, 0, 0))])
a = A['attack_leap']
expr(a, [(0, 'angry'), (0.4, 'effort'), (0.55, 'furious'), (1.25, 'furious'), (1.35, 'shout', 'expoout'), (1.8, 'furious'), (2.4, 'angry')])
rings(a, [(0, 0), (0.5, 0.5), (1.35, 3, 'in'), (2.4, 3.5, 'out')]); gem(a, [(0, 0), (1.2, 0.2), (1.4, 0.5, 'out'), (2.4, 0)])
blade_flash(a, [1.35], 0.3)
a = A['cast_spikes']
expr(a, [(0, 'angry'), (0.45, 'furious'), (0.7, 'shout', 'expoout'), (1.25, 'furious'), (1.8, 'angry')])
rings(a, [(0, 0), (0.5, 1.5, 'in'), (1.25, 4, 'linear'), (1.8, 4.5, 'out')]); gem(a, [(0, 0), (0.5, 0.35), (0.75, 0.6, 'out'), (1.25, 0.4), (1.8, 0)], spin=2)
blade_flash(a, [0.7], 0.35, 0.5)
# ---- reações
a = A['hit']
expr(a, [(0, 'angry'), (0.05, 'pain', 'expoout'), (0.35, 'pain'), (0.6, 'furious')])
gem(a, [(0, 0), (0.06, -0.25, 'expoout'), (0.6, 0)])
a = A['roar']
expr(a, [(0, 'angry'), (0.3, 'furious'), (0.4, 'shout', 'expoout'), (0.55, 'furious'), (0.7, 'shout', 'expoout'), (0.85, 'furious'), (1.0, 'shout', 'expoout'),
         (1.15, 'effort'), (1.3, 'roar', 'backout'), (2.5, 'roar'), (2.8, 'furious'), (3.0, 'angry')])
K(a, 'jaw', 'rotation', [(0, (0, 0, 0)), (1.3, (0, 0, 0)), (1.5, (-4, 0, 0)), (1.7, (3, 0, 0)), (1.9, (-4, 0, 0)), (2.1, (3, 0, 0)), (2.3, (-3, 0, 0)), (2.5, (0, 0, 0)), (3.0, (0, 0, 0))])  # tremor do rugido
rings(a, [(0, 0), (1.3, 1), (2.5, 6, 'linear'), (3.0, 6.5, 'out')]); gem(a, [(0, 0), (1.3, 0.5, 'backout'), (2.5, 0.45), (3.0, 0)], spin=2)
blade_flash(a, [1.3], 0.3, 0.8)
a = A['summon']
expr(a, [(0, 'angry'), (0.6, 'effort'), (1.0, 'shout', 'expoout'), (1.3, 'roar'), (1.6, 'roar'), (2.2, 'angry')])
rings(a, [(0, 0), (1.0, 2, 'in'), (1.6, 3.5), (2.2, 4, 'out')]); gem(a, [(0, 0), (1.0, 0.3), (1.2, 0.6, 'out'), (2.2, 0)], spin=1)
a = A['emerge']
expr(a, [(0, 'dead'), (0.6, 'pain'), (1.2, 'effort'), (2.3, 'effort'), (2.55, 'roar', 'backout'), (2.85, 'furious'), (3.0, 'angry')])
rings(a, [(0, 0), (2.3, 1), (3.0, 3, 'out')]); gem(a, [(0, -0.6), (1.6, -0.2), (2.55, 0.4, 'out'), (3.0, 0)])
a = A['death']
expr(a, [(0, 'angry'), (0.15, 'pain', 'expoout'), (0.7, 'pain'), (1.4, 'shout'), (1.9, 'pain'), (2.3, 'calm'), (2.9, 'dead'), (3.0, 'dead')])
blink(a, [2.45], 0.2)
rings(a, [(0, 0), (0.7, 0.6, 'out'), (3.0, 0.8, 'out')]); gem(a, [(0, 0), (0.15, 0.3, 'out'), (1.9, -0.2), (3.0, -0.9, 'in')])
blade(a, [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (1.6, (25, 0, 0), 'out'), (3.0, (30, 0, 0))])

def _decimate(keys, tol):
    """remove quadros que a interpolação linear reproduz com erro < tol (mantém o 1º e o último)"""
    out = [keys[0]]; i = 0
    while i < len(keys) - 1:
        j = i + 1
        while j + 1 < len(keys):
            (t0, v0), (t1, v1) = keys[i], keys[j + 1]
            ok = True
            for k in range(i + 1, j + 1):
                tk, vk = keys[k]; f = (tk - t0) / (t1 - t0)
                if any(abs(v0[c] + (v1[c] - v0[c]) * f - vk[c]) > tol for c in range(3)): ok = False; break
            if not ok: break
            j += 1
        out.append(keys[j]); i = j
    return out

def _bake(a):
    n = max(2, int(round(a.length * FPS)))
    bones = {}
    for (bone, ch) in a.layers:
        keys = []
        for i in range(n + 1):
            t = a.length * i / n
            v = a.value(bone, ch, t)
            if ch == 'scale': v = [1 + x for x in v]
            keys.append((round(t, 4), [round(x, 3) for x in v]))
        keys = _decimate(keys, 0.004 if ch == 'scale' else 0.04 if ch == 'position' else 0.35)
        base = 1 if ch == 'scale' else 0
        if all(abs(x - base) < 1e-3 for _, v in keys for x in v): continue
        bones.setdefault(bone, {})[ch] = keys
    return dict(length=a.length, loop=a.loop, bones=bones)

ANIM_OBJECTS = dict(ANIMS)
ANIMS = {name: _bake(a) for name, a in ANIM_OBJECTS.items()}
