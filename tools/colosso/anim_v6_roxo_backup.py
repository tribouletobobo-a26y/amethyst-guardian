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

# ==================================================================== IDLE: respira fundo, observa, o cajado oscila na mão
a = Anim('idle', 4.0, True)
K(a, 'root', 'position', [(0, (0, 0, 0)), (2.0, (0, -0.35, 0), 'sine'), (4.0, (0, 0, 0), 'sine')])
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (2.0, (2.5, 0, 0), 'sine'), (4.0, (0, 0, 0), 'sine')])   # inspira: peito sobe
sym(a, 'shoulder', 'rotation', [(0, (0, 0, 0)), (2.0, (0, 0, -2), 'sine'), (4.0, (0, 0, 0), 'sine')])
sym(a, 'arm', 'rotation', [(0, (0, 0, 0)), (2.0, (-2, 0, -2), 'sine'), (4.0, (0, 0, 0), 'sine')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.9, (0, 0, 0)), (1.5, (-3, 16, 2), 'io'), (2.4, (-3, 14, 2)), (3.1, (2, -8, -1), 'io'), (4.0, (0, 0, 0), 'io')])
noise(a, 'staff', 'rotation', (1.5, 0, 1.5), 1.0)
noise(a, 'waist', 'rotation', (0, 1.2, 0.8), 1.0, seed=3)
heartbeat(a, bpm=30, strength=0.14)
auto_secondary(a, 0.6)

# ==================================================================== IDLE_ALT: gira o cajado entre os dedos, crava no chão e alonga os ombros
a = Anim('idle_alt', 3.4, False)
K(a, 'arm_l', 'rotation', [(0, (0, 0, 0)), (0.45, (38, 0, 12), 'io'), (1.6, (38, 0, 12)), (1.9, (52, 0, 6), 'io'), (2.15, (18, 0, 4), 'in'), (2.4, (22, 0, 4), 'out'), (3.4, (0, 0, 0), 'io')])
K(a, 'fore_l', 'rotation', [(0, (0, 0, 0)), (0.45, (30, 0, 0), 'io'), (1.6, (30, 0, 0)), (2.15, (10, 0, 0), 'in'), (3.4, (0, 0, 0), 'io')])
K(a, 'staff', 'rotation', [(0, (0, 0, 0)), (0.45, (-6, 0, 0), 'io'), (0.5, (-6, 0, 0)), (1.45, (-6, 720, 0), 'io'), (1.6, (-6, 720, 0)), (2.15, (-30, 720, 0), 'in'), (3.4, (0, 720, 0), 'io')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.45, (12, 14, 0), 'io'), (1.6, (14, 14, 0)), (2.15, (-4, 0, 0), 'in'), (2.6, (0, -12, 6), 'io'), (3.0, (0, 10, -6), 'io'), (3.4, (0, 0, 0), 'io')])
K(a, 'shoulder_r', 'rotation', [(0, (0, 0, 0)), (2.4, (0, 0, 0)), (2.7, (-10, 0, -8), 'io'), (3.0, (6, 0, 2), 'io'), (3.4, (0, 0, 0), 'io')])
K(a, 'shoulder_l', 'rotation', [(0, (0, 0, 0)), (2.5, (0, 0, 0)), (2.8, (-10, 0, 8), 'io'), (3.1, (6, 0, -2), 'io'), (3.4, (0, 0, 0), 'io')])
K(a, 'arm_r', 'rotation', [(0, (0, 0, 0)), (2.4, (0, 0, 0)), (2.75, (14, 0, -16), 'io'), (3.4, (0, 0, 0), 'io')])
crystals_pulse(a, [(0, (0, 0, 0)), (2.15, (0, 0, 0)), (2.3, (0.14, 0.18, 0.14), 'out'), (2.9, (0, 0, 0), 'io')])
shake(a, 2.15, 0.25, 0.2)
heartbeat(a, bpm=36, strength=0.14, t_scale=lambda t: 1 + 1.5 * math.exp(-((t - 2.2) / 0.15) ** 2))
auto_secondary(a)

# ==================================================================== WALK / RUN
a = Anim('walk', 1.7, True)
gait(a, stride=24, knee=34, lean=-2, bob=0.9, arm=20, twist=5)
heartbeat(a, bpm=56, strength=0.13)
auto_secondary(a)
a = Anim('run', 1.0, True)
gait(a, stride=36, knee=52, lean=-9, bob=1.4, arm=34, twist=8, heavy=1.25, staff_arm=0.5)
K(a, 'arm_l', 'rotation', [(0, (18, 0, 6))])          # na corrida leva o cajado à frente
heartbeat(a, bpm=108, strength=0.14)
auto_secondary(a, 1.2)

# ==================================================================== ATTACK_SLAM: ergue cajado e punho juntos e esmaga o chão (impacto 0,72 s)
a = Anim('attack_slam', 1.6, False)
T = 0.72
sym(a, 'arm', 'rotation', [(0, (0, 0, 0)), (0.18, (-18, 0, -8), 'io'), (0.52, (150, 0, -60), 'io'), (T, (34, 0, 2), 'expoin'), (1.0, (30, 0, 0)), (1.6, (0, 0, 0), 'io')])
sym(a, 'fore', 'rotation', [(0, (0, 0, 0)), (0.52, (22, 0, 0), 'io'), (T, (0, 0, 0), 'in'), (1.6, (0, 0, 0), 'io')])
K(a, 'staff', 'rotation', [(0, (0, 0, 0)), (0.52, (20, 0, 18), 'io'), (T, (-50, 0, 6), 'expoin'), (1.0, (-48, 0, 6)), (1.6, (0, 0, 0), 'io')])
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.18, (-6, 0, 0), 'io'), (0.52, (14, 0, 0), 'io'), (T, (-24, 0, 0), 'expoin'), (1.0, (-21, 0, 0)), (1.6, (0, 0, 0), 'io')])
K(a, 'root', 'position', [(0, (0, 0, 0)), (0.18, (0, -0.8, 0), 'io'), (0.52, (0, 0.9, 0), 'io'), (T, (0, -2.2, -1.2), 'expoin'), (1.0, (0, -2.0, -1.2)), (1.6, (0, 0, 0), 'io')])
sym(a, 'leg', 'rotation', [(0, (0, 0, 0)), (0.18, (8, 0, 0), 'io'), (0.52, (0, 0, -2), 'io'), (T, (24, 0, -6), 'expoin'), (1.0, (22, 0, -6)), (1.6, (0, 0, 0), 'io')])
sym(a, 'shin', 'rotation', [(0, (0, 0, 0)), (0.18, (-14, 0, 0), 'io'), (0.52, (0, 0, 0), 'io'), (T, (-34, 0, 0), 'expoin'), (1.0, (-30, 0, 0)), (1.6, (0, 0, 0), 'io')])
sym(a, 'foot', 'rotation', [(0, (0, 0, 0)), (0.18, (6, 0, 0), 'io'), (0.52, (0, 0, 0), 'io'), (T, (10, 0, 0), 'expoin'), (1.0, (8, 0, 0)), (1.6, (0, 0, 0), 'io')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.52, (16, 0, 0), 'io'), (T, (-6, 0, 0), 'in'), (1.6, (0, 0, 0), 'io')])
crystals_pulse(a, [(0, (0, 0, 0)), (T, (0, 0, 0)), (T + 0.08, (0.22, 0.28, 0.22), 'out'), (1.5, (0, 0, 0), 'io')])
shake(a, T, 1.0, 0.35)
heartbeat(a, bpm=80, strength=0.12, t_scale=lambda t: 1 + 2.2 * math.exp(-((t - T) / 0.12) ** 2))
auto_secondary(a)

# ==================================================================== ATTACK_SWIPE: corte em arco com a lâmina do cajado (impacto 0,45 s)
a = Anim('attack_swipe', 1.1, False)
T = 0.45
K(a, 'arm_l', 'rotation', [(0, (0, 0, 0)), (0.3, (70, 0, 82), 'io'), (T, (78, 0, -38), 'expoin'), (0.62, (64, 0, -58), 'out'), (1.1, (0, 0, 0), 'io')])
K(a, 'fore_l', 'rotation', [(0, (0, 0, 0)), (0.3, (34, 0, 0), 'io'), (T, (4, 0, 0), 'in'), (1.1, (0, 0, 0), 'io')])
K(a, 'staff', 'rotation', [(0, (0, 0, 0)), (0.3, (60, 0, 30), 'io'), (T, (40, 0, -10), 'in'), (0.62, (38, 0, -20), 'out'), (1.1, (0, 0, 0), 'io')])
K(a, 'waist', 'rotation', [(0, (0, 0, 0)), (0.3, (0, 28, 0), 'io'), (T, (0, -24, 0), 'expoin'), (0.62, (0, -30, 0), 'out'), (1.1, (0, 0, 0), 'io')])
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.3, (4, 12, 4), 'io'), (T, (-8, -14, -4), 'in'), (0.62, (-6, -16, -4), 'out'), (1.1, (0, 0, 0), 'io')])
K(a, 'arm_r', 'rotation', [(0, (0, 0, 0)), (0.3, (-20, 0, -20), 'io'), (T, (22, 0, -10), 'in'), (1.1, (0, 0, 0), 'io')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.3, (0, -30, 0), 'io'), (T, (0, 16, 0), 'in'), (0.7, (0, 20, 0)), (1.1, (0, 0, 0), 'io')])
K(a, 'leg_r', 'rotation', [(0, (0, 0, 0)), (0.3, (-10, 0, 0), 'io'), (T, (14, 0, -4), 'io'), (1.1, (0, 0, 0), 'io')])
K(a, 'leg_l', 'rotation', [(0, (0, 0, 0)), (T, (-16, 0, 4), 'io'), (1.1, (0, 0, 0), 'io')])
shake(a, T, 0.4, 0.22)
auto_secondary(a)

# ==================================================================== HIT: recua o tronco, o cajado chacoalha
a = Anim('hit', 0.6, False)
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.07, (8, 0, 3), 'expoout'), (0.6, (0, 0, 0), 'io')])
K(a, 'root', 'position', [(0, (0, 0, 0)), (0.07, (0, 0, 0.8), 'expoout'), (0.6, (0, 0, 0), 'io')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.07, (12, 0, -4), 'expoout'), (0.6, (0, 0, 0), 'io')])
sym(a, 'arm', 'rotation', [(0, (0, 0, 0)), (0.07, (-10, 0, -8), 'expoout'), (0.6, (0, 0, 0), 'io')])
auto_secondary(a, 1.3)

# ==================================================================== ROAR: ergue o cajado ao céu, abre os braços e ruge (onda em 0,5 s)
a = Anim('roar', 2.4, False)
T = 0.5
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.4, (-12, 0, 0), 'io'), (T + 0.1, (14, 0, 0), 'backout'), (1.8, (12, 0, 0)), (2.4, (0, 0, 0), 'io')])
K(a, 'root', 'position', [(0, (0, 0, 0)), (0.4, (0, -1.2, 0), 'io'), (T + 0.1, (0, 0.6, 0), 'out'), (1.8, (0, 0.5, 0)), (2.4, (0, 0, 0), 'io')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.4, (-12, 0, 0), 'io'), (T + 0.1, (26, 0, 0), 'backout'), (1.8, (24, 0, 0)), (2.4, (0, 0, 0), 'io')])
K(a, 'arm_l', 'rotation', [(0, (0, 0, 0)), (0.4, (-14, 0, 0), 'io'), (T + 0.1, (150, 0, 60), 'backout'), (1.8, (146, 0, 58)), (2.4, (0, 0, 0), 'io')])
K(a, 'staff', 'rotation', [(0, (0, 0, 0)), (T + 0.1, (30, 0, -10), 'backout'), (1.8, (30, 0, -10)), (2.4, (0, 0, 0), 'io')])
K(a, 'arm_r', 'rotation', [(0, (0, 0, 0)), (0.4, (-14, 0, 0), 'io'), (T + 0.1, (40, 0, -70), 'backout'), (1.8, (38, 0, -66)), (2.4, (0, 0, 0), 'io')])
K(a, 'hand_r', 'rotation', [(0, (0, 0, 0)), (T + 0.1, (-30, 0, 0), 'out'), (1.8, (-30, 0, 0)), (2.4, (0, 0, 0), 'io')])
sym(a, 'shoulder', 'rotation', [(0, (0, 0, 0)), (T + 0.1, (-8, 0, -12), 'backout'), (1.8, (-8, 0, -12)), (2.4, (0, 0, 0), 'io')])
sym(a, 'leg', 'rotation', [(0, (0, 0, 0)), (0.4, (6, 0, 0), 'io'), (T + 0.1, (0, 0, -8), 'out'), (1.8, (0, 0, -8)), (2.4, (0, 0, 0), 'io')])
tremor(a, 'chest', 'rotation', (1.6, 1.2, 1.2), T + 0.1, 1.8, hz=9)
tremor(a, 'staff', 'rotation', (2.5, 0, 2.5), T + 0.1, 1.8, hz=7, seed=4)
crystals_pulse(a, [(0, (0, 0, 0)), (0.4, (0, 0, 0)), (T + 0.1, (0.28, 0.34, 0.28), 'backout'), (1.8, (0.24, 0.3, 0.24)), (2.4, (0, 0, 0), 'io')])
heartbeat(a, bpm=96, strength=0.15, t_scale=lambda t: 1 + 2.5 * max(0.0, min(1.0, (t - 0.4) / 0.2)) * (1 if t < 1.8 else max(0.0, 1 - (t - 1.8) / 0.5)))
auto_secondary(a, 0.8)

# ==================================================================== CAST_RAIN: gira o cajado acima da cabeça (marcas em 0,5 s) e crava no chão
a = Anim('cast_rain', 2.1, False)
K(a, 'arm_l', 'rotation', [(0, (0, 0, 0)), (0.45, (155, 0, 58), 'backout'), (1.5, (152, 0, 56)), (1.75, (40, 0, 4), 'expoin'), (2.1, (0, 0, 0), 'io')])
K(a, 'staff', 'rotation', [(0, (0, 0, 0)), (0.45, (20, 0, 0), 'io'), (0.5, (20, 0, 0)), (1.45, (20, 1080, 0), 'io'), (1.75, (-40, 1080, 0), 'in'), (2.1, (0, 1080, 0), 'io')])
K(a, 'arm_r', 'rotation', [(0, (0, 0, 0)), (0.45, (60, 0, -60), 'io'), (1.5, (58, 0, -62)), (1.75, (20, 0, -10), 'in'), (2.1, (0, 0, 0), 'io')])
K(a, 'hand_r', 'rotation', [(0, (0, 0, 0)), (0.45, (-40, 0, 0), 'io'), (1.5, (-40, 0, 0)), (2.1, (0, 0, 0), 'io')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.45, (28, 0, 0), 'io'), (1.5, (26, 0, 0)), (1.75, (-6, 0, 0), 'in'), (2.1, (0, 0, 0), 'io')])
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.45, (8, 0, -4), 'io'), (1.5, (8, 0, -4)), (1.75, (-14, 0, 0), 'in'), (2.1, (0, 0, 0), 'io')])
noise(a, 'chest', 'rotation', (0, 3, 1.5), 1.2, env=lambda t: max(0.0, min(1.0, (t - 0.45) / 0.2, (1.5 - t) / 0.2)))
crystals_pulse(a, [(0, (0, 0, 0)), (0.45, (0.2, 0.25, 0.2), 'io'), (1.5, (0.24, 0.3, 0.24)), (2.1, (0, 0, 0), 'io')])
heartbeat(a, bpm=100, strength=0.15, t_scale=lambda t: 1 + 2.0 * min(1.0, max(0.0, (t - 0.3) / 1.0)) * (1 if t < 1.75 else max(0.0, 1 - (t - 1.75) / 0.3)))
shake(a, 1.75, 0.6, 0.25)
auto_secondary(a)

# ==================================================================== SHATTER: se encolhe, concentra energia e explode abrindo tudo (0,8 s)
a = Anim('shatter', 1.7, False)
T = 0.8
K(a, 'root', 'position', [(0, (0, 0, 0)), (0.7, (0, -2.6, 0), 'io'), (T, (0, 0.8, 0), 'expoout'), (1.7, (0, 0, 0), 'io')])
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.7, (-18, 0, 0), 'io'), (T, (12, 0, 0), 'expoout'), (1.7, (0, 0, 0), 'io')])
sym(a, 'arm', 'rotation', [(0, (0, 0, 0)), (0.7, (70, 0, 22), 'io'), (T, (24, 0, -86), 'expoout'), (1.2, (24, 0, -80)), (1.7, (0, 0, 0), 'io')])
K(a, 'staff', 'rotation', [(0, (0, 0, 0)), (0.7, (-20, 0, 0), 'io'), (T, (10, 0, -30), 'expoout'), (1.7, (0, 0, 0), 'io')])
sym(a, 'leg', 'rotation', [(0, (0, 0, 0)), (0.7, (18, 0, 0), 'io'), (T, (0, 0, -8), 'expoout'), (1.7, (0, 0, 0), 'io')])
sym(a, 'shin', 'rotation', [(0, (0, 0, 0)), (0.7, (-26, 0, 0), 'io'), (T, (0, 0, 0), 'expoout'), (1.7, (0, 0, 0), 'io')])
sym(a, 'foot', 'rotation', [(0, (0, 0, 0)), (0.7, (8, 0, 0), 'io'), (T, (0, 0, 8), 'expoout'), (1.7, (0, 0, 0), 'io')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.7, (-10, 0, 0), 'io'), (T, (22, 0, 0), 'expoout'), (1.7, (0, 0, 0), 'io')])
sym(a, 'shoulder', 'rotation', [(0, (0, 0, 0)), (0.7, (6, 0, 8), 'io'), (T, (-10, 0, -14), 'expoout'), (1.7, (0, 0, 0), 'io')])
crystals_pulse(a, [(0, (0, 0, 0)), (0.7, (-0.1, -0.12, -0.1), 'io'), (T, (0.38, 0.45, 0.38), 'expoout'), (1.7, (0, 0, 0), 'io')])
tremor(a, 'chest', 'rotation', (1.8, 1.8, 1.8), 0.25, 0.76, hz=13, fade=0.4)
shake(a, T, 0.9, 0.35)
heartbeat(a, bpm=120, strength=0.12, t_scale=lambda t: 1 + 3.0 * math.exp(-((t - T) / 0.15) ** 2))
auto_secondary(a)

# ==================================================================== SUMMON: crava o cajado no chão e chama os espíritos (1,1 s)
a = Anim('summon', 2.1, False)
T = 1.1
K(a, 'arm_l', 'rotation', [(0, (0, 0, 0)), (0.8, (145, 0, 55), 'io'), (T, (52, 0, 0), 'expoin'), (1.6, (50, 0, 0)), (2.1, (0, 0, 0), 'io')])
K(a, 'fore_l', 'rotation', [(0, (0, 0, 0)), (0.8, (10, 0, 0), 'io'), (T, (-6, 0, 0), 'in'), (2.1, (0, 0, 0), 'io')])
K(a, 'staff', 'rotation', [(0, (0, 0, 0)), (0.8, (-40, 0, -6), 'io'), (T, (-34, 0, 12), 'in'), (1.6, (-34, 0, 12)), (2.1, (0, 0, 0), 'io')])
K(a, 'arm_r', 'rotation', [(0, (0, 0, 0)), (0.8, (30, 0, -30), 'io'), (T, (60, 0, -24), 'in'), (1.25, (80, 0, -40), 'backout'), (1.6, (80, 0, -40)), (2.1, (0, 0, 0), 'io')])
K(a, 'hand_r', 'rotation', [(0, (0, 0, 0)), (T, (0, 0, 0)), (1.25, (-50, 0, 0), 'out'), (1.6, (-50, 0, 0)), (2.1, (0, 0, 0), 'io')])
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.8, (8, 0, 0), 'io'), (T, (-16, 0, 0), 'expoin'), (1.6, (-14, 0, 0)), (2.1, (0, 0, 0), 'io')])
K(a, 'root', 'position', [(0, (0, 0, 0)), (0.8, (0, 0.5, 0), 'io'), (T, (0, -1.6, 0), 'expoin'), (1.6, (0, -1.4, 0)), (2.1, (0, 0, 0), 'io')])
sym(a, 'leg', 'rotation', [(0, (0, 0, 0)), (T, (16, 0, -5), 'in'), (1.6, (16, 0, -5)), (2.1, (0, 0, 0), 'io')])
sym(a, 'shin', 'rotation', [(0, (0, 0, 0)), (T, (-22, 0, 0), 'in'), (1.6, (-22, 0, 0)), (2.1, (0, 0, 0), 'io')])
sym(a, 'foot', 'rotation', [(0, (0, 0, 0)), (T, (6, 0, 0), 'in'), (1.6, (6, 0, 0)), (2.1, (0, 0, 0), 'io')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.8, (14, 0, 0), 'io'), (T, (-8, 0, 0), 'in'), (1.4, (16, 0, 0), 'io'), (2.1, (0, 0, 0), 'io')])
crystals_pulse(a, [(0, (0, 0, 0)), (T, (0, 0, 0)), (1.2, (0.26, 0.32, 0.26), 'out'), (2.1, (0, 0, 0), 'io')])
shake(a, T, 0.7, 0.3)
auto_secondary(a)

# ==================================================================== EMERGE: o punho rompe o chão primeiro, depois o corpo sobe apoiado no cajado
a = Anim('emerge', 3.0, False)
K(a, 'root', 'position', [(0, (0, -46, 0)), (0.6, (0, -33, 0), 'out'), (2.2, (0, -2.5, 0), 'io'), (2.55, (0, 0.6, 0), 'out'), (3.0, (0, 0, 0), 'io')])
tremor(a, 'root', 'position', (0.3, 0, 0.3), 0.0, 2.3, hz=10, fade=0.3)
K(a, 'arm_r', 'rotation', [(0, (172, 0, -10)), (0.6, (168, 0, -16), 'out'), (1.6, (95, 0, -24), 'io'), (2.4, (8, 0, -4), 'io'), (3.0, (0, 0, 0), 'io')])
K(a, 'arm_l', 'rotation', [(0, (60, 0, 0)), (1.6, (40, 0, 0), 'io'), (2.4, (30, 0, 6), 'io'), (3.0, (0, 0, 0), 'io')])
K(a, 'staff', 'rotation', [(0, (-50, 0, 0)), (2.0, (-40, 0, 0), 'io'), (2.55, (-10, 0, 0), 'out'), (3.0, (0, 0, 0), 'io')])
K(a, 'chest', 'rotation', [(0, (-26, 0, 0)), (2.2, (-10, 0, 0), 'io'), (2.55, (12, 0, 0), 'backout'), (3.0, (0, 0, 0), 'io')])
K(a, 'head', 'rotation', [(0, (-20, 0, 0)), (2.2, (8, 0, 0), 'io'), (2.55, (24, 0, 0), 'out'), (3.0, (0, 0, 0), 'io')])
crystals_pulse(a, [(0, (-0.25, -0.3, -0.25)), (2.2, (0, 0, 0), 'io'), (2.55, (0.22, 0.28, 0.22), 'out'), (3.0, (0, 0, 0), 'io')])
shake(a, 2.55, 0.6, 0.3)
heartbeat(a, bpm=70, strength=0.12, t_scale=lambda t: 0.4 + 0.6 * min(1.0, t / 2.4))
auto_secondary(a, 0.7)

# ==================================================================== DEATH: cambaleia, crava o cajado, cai de joelhos apoiado nele; o núcleo apaga
a = Anim('death', 3.0, False)
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.25, (12, 0, 5), 'expoout'), (0.75, (-6, 0, -6), 'io'), (1.45, (-20, 0, 2), 'in'), (1.65, (-17, 0, 2), 'out'), (2.3, (-24, 0, 4), 'io'), (3.0, (-30, 0, 6), 'io')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.25, (18, 0, 0), 'expoout'), (0.75, (-6, 0, -8), 'io'), (1.45, (-12, 0, 0), 'in'), (2.3, (-16, 0, 4), 'io'), (3.0, (-24, 0, 6), 'io')])
K(a, 'arm_l', 'rotation', [(0, (0, 0, 0)), (0.25, (-16, 0, 20), 'expoout'), (0.75, (70, 0, 6), 'io'), (1.45, (58, 0, 2), 'in'), (3.0, (56, 0, 2))])
K(a, 'fore_l', 'rotation', [(0, (0, 0, 0)), (0.75, (-4, 0, 0), 'io'), (3.0, (-4, 0, 0))])
K(a, 'staff', 'rotation', [(0, (0, 0, 0)), (0.75, (-40, 0, 14), 'io'), (1.45, (-46, 0, 14), 'in'), (3.0, (-46, 0, 16))])
K(a, 'arm_r', 'rotation', [(0, (0, 0, 0)), (0.25, (-18, 0, -26), 'expoout'), (0.75, (14, 0, -16), 'io'), (1.45, (24, 0, -8), 'in'), (2.3, (12, 0, -4), 'io'), (3.0, (8, 0, -2), 'io')])
# perna direita: joelho no chão / perna esquerda: pé apoiado à frente
K(a, 'leg_r', 'rotation', [(0, (0, 0, 0)), (0.75, (-10, 0, 0), 'io'), (1.45, (6, 0, -4), 'in'), (3.0, (6, 0, -4))])
K(a, 'shin_r', 'rotation', [(0, (0, 0, 0)), (0.75, (-10, 0, 0), 'io'), (1.45, (-86, 0, 0), 'in'), (3.0, (-86, 0, 0))])
K(a, 'foot_r', 'rotation', [(0, (0, 0, 0)), (1.45, (-4, 0, 0), 'in'), (3.0, (-4, 0, 0))])
K(a, 'leg_l', 'rotation', [(0, (0, 0, 0)), (0.75, (16, 0, 0), 'io'), (1.45, (78, 0, 4), 'in'), (3.0, (78, 0, 4))])
K(a, 'shin_l', 'rotation', [(0, (0, 0, 0)), (0.75, (-10, 0, 0), 'io'), (1.45, (-80, 0, 0), 'in'), (3.0, (-80, 0, 0))])
K(a, 'foot_l', 'rotation', [(0, (0, 0, 0)), (1.45, (2, 0, 0), 'in'), (3.0, (2, 0, 0))])
K(a, 'root', 'position', [(0, (0, 0, 0)), (0.75, (0, 0, 0)), (1.45, (0, -5.4, -0.5), 'in'), (1.6, (0, -5.0, -0.5), 'out'), (1.8, (0, -5.4, -0.5), 'io'), (3.0, (0, -5.4, -0.5))])
shake(a, 1.45, 1.0, 0.35)
tremor(a, 'chest', 'rotation', (1.2, 0.8, 1.2), 1.8, 2.9, hz=6, fade=0.3)
def core_death(t):
    if t < 1.45: return max(0.35, 1.0 - t * 0.3)
    return max(0.05, 0.6 - (t - 1.45) * 0.5)
a.add('core', 'scale', lambda t: [core_death(wrapt(a, t)) - 1] * 3)
crystals_pulse(a, [(0, (0, 0, 0)), (1.45, (0.1, 0.12, 0.1), 'out'), (3.0, (-0.2, -0.25, -0.2), 'io')])
auto_secondary(a, 0.8)

# ==================================================================== assar em quadros (24 fps) para o GeckoLib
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
