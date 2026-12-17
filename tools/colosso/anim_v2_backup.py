# Animações orgânicas do Warden de Ametista.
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

def auto_secondary(a, ears=1.0, spikes=1.0, jaw=1.0, hands=1.0, head=1.0):
    """partes soltas em todas as animações: reagem ao corpo com atraso e balanço"""
    vert = lambda t: a.value('root', 'position', t)[1] + a.value('waist', 'position', t)[1]
    pitch = lambda t: a.value('chest', 'rotation', t)[0] + a.value('waist', 'rotation', t)[0] + a.value('root', 'rotation', t)[0]
    yaw = lambda t: a.value('chest', 'rotation', t)[1] + a.value('waist', 'rotation', t)[1]
    hpitch = lambda t: a.value('head', 'rotation', t)[0] + pitch(t)
    if head:
        spring(a, 'head', 'rotation', 0, pitch, -0.05 * head, k=60, damp=11)      # cabeça "estabiliza" atrasada
        spring(a, 'head', 'rotation', 1, yaw, -0.06 * head, k=60, damp=11)
    if ears:
        for s, sg in (('r', 1), ('l', -1)):
            spring(a, 'ear_' + s, 'rotation', 2, lambda t: vert(t) * 12 + hpitch(t) * 0.6, 0.11 * ears * sg, k=70, damp=5.5, limit=35)
            spring(a, 'ear_' + s, 'rotation', 1, yaw, -0.05 * ears * sg, k=70, damp=6)
            ev = (lambda s=s: (lambda t: a.value('ear_' + s, 'rotation', t)[2]))()
            spring(a, 'ear_tip_' + s, 'rotation', 2, ev, 0.06 * ears, k=110, damp=6, limit=30)
    if spikes:
        for g, kk, dd in (('c', 75, 6.0), ('r', 62, 5.0), ('l', 68, 5.5)):
            spring(a, 'spikes_' + g, 'rotation', 0, lambda t: pitch(t) + vert(t) * 9, 0.07 * spikes, k=kk, damp=dd, limit=25)
            spring(a, 'spikes_' + g, 'rotation', 2, yaw, (0.03 if g == 'r' else -0.03 if g == 'l' else 0.0) * spikes, k=kk, damp=dd, limit=15)
    if jaw:
        spring(a, 'jaw', 'rotation', 0, lambda t: hpitch(t) + vert(t) * 8, 0.035 * jaw, k=120, damp=8, limit=12)
    if hands:
        for s in ('r', 'l'):
            fv = (lambda s=s: (lambda t: a.value('arm_' + s, 'rotation', t)[0] + a.value('fore_' + s, 'rotation', t)[0] + pitch(t)))()
            spring(a, 'fore_' + s, 'rotation', 0, fv, -0.025 * hands, k=80, damp=8, limit=20)
            spring(a, 'hand_' + s, 'rotation', 0, fv, -0.05 * hands, k=95, damp=7, limit=35)
            fz = (lambda s=s: (lambda t: a.value('arm_' + s, 'rotation', t)[2]))()
            spring(a, 'hand_' + s, 'rotation', 2, fz, -0.04 * hands, k=95, damp=7, limit=25)

def rest_arms(a, out=6, bend=10):
    """pose relaxada dos braços (aberta, cotovelo dobrado) como camada de base"""
    sym(a, 'arm', 'rotation', [(0, (4, 0, -out))])
    sym(a, 'fore', 'rotation', [(0, (bend, 0, 0))])
    sym(a, 'hand', 'rotation', [(0, (-6, 0, 0))])

def gait(a, stride, knee, lean, bob, arm, twist, heavy=1.0, phase_lag=0.06):
    """ciclo de passada (contato → descida → passagem → subida) com troca de peso e contra-rotação do tronco"""
    L = a.length; w = 2 * math.pi / L
    def leg(side):
        off = 0.0 if side == 'r' else L / 2
        def thigh(t):
            p = ((t + off) % L) / L
            return [stride * math.cos(2 * math.pi * p), 0, 0]
        def shin(t):
            p = ((t + off) % L) / L
            swing = max(0.0, math.sin(2 * math.pi * (p - 0.5))) if p > 0.5 else 0.0   # joelho dobra no balanço
            absorb = 0.25 * max(0.0, math.sin(2 * math.pi * p / 0.5 * 0.5)) if p < 0.5 else 0.0
            return [-(4 + knee * swing ** 0.8 + knee * absorb), 0, 0]
        def foot(t):
            p = ((t + off) % L) / L
            heel = -12 * math.exp(-((p - 0.0) / 0.06) ** 2) - 12 * math.exp(-((p - 1.0) / 0.06) ** 2)
            toe = 16 * math.exp(-((p - 0.55) / 0.08) ** 2)
            return [heel + toe - (a.value('shin_' + side, 'rotation', t)[0] + a.value('leg_' + side, 'rotation', t)[0]) * 0.35, 0, 0]
        a.add('leg_' + side, 'rotation', thigh)
        a.add('shin_' + side, 'rotation', shin)
        a.add('foot_' + side, 'rotation', foot)
    leg('r'); leg('l')
    # quadril: desce logo após cada contato (peso) e sobe na passagem
    a.add('root', 'position', lambda t: [0, -bob * heavy * (0.5 + 0.5 * math.cos(2 * w * (t - 0.08 * L))), 0])
    a.add('waist', 'rotation', lambda t: [0, twist * math.cos(w * t), 3.5 * heavy * math.sin(w * t)])
    a.add('chest', 'rotation', lambda t: [lean + 1.5 * math.cos(2 * w * (t - 0.1 * L)), -1.4 * twist * math.cos(w * t), -2.5 * heavy * math.sin(w * t)])
    a.add('neck', 'rotation', lambda t: [-lean * 0.5, 0.9 * twist * math.cos(w * t), 1.5 * math.sin(w * t)])
    # braços balançam ao contrário das pernas, com atraso
    a.add('arm_r', 'rotation', lambda t: [-arm * math.cos(w * (t - phase_lag * L)), 0, 0])
    a.add('arm_l', 'rotation', lambda t: [arm * math.cos(w * (t - phase_lag * L)), 0, 0])

# ==================================================================== IDLE (respiração, olhares, batimento)
a = Anim('idle', 6.0, True)
rest_arms(a)
K(a, 'chest', 'rotation', [(0, (1, 0, 0)), (1.9, (-2.5, 0, 0), 'sine'), (3.0, (-2.5, 0, 0), 'sine'), (6.0, (1, 0, 0), 'sine')])   # expira
K(a, 'chest', 'position', [(0, (0, 0.5, 0)), (1.9, (0, -0.2, 0), 'sine'), (6.0, (0, 0.5, 0), 'sine')])
sym(a, 'arm', 'rotation', [(0, (0, 0, -1.5)), (1.9, (0, 0, 0.5), 'sine'), (6.0, (0, 0, -1.5), 'sine')])            # ombros sobem ao inspirar
K(a, 'jaw', 'rotation', [(0, (0, 0, 0)), (1.6, (-4, 0, 0), 'sine'), (2.4, (-4, 0, 0)), (3.4, (0, 0, 0), 'sine')])      # bufa
noise(a, 'waist', 'rotation', (0.8, 2.2, 1.2), 0.5)
noise(a, 'root', 'position', (0.25, 0.1, 0.25), 0.4)
# olhares: segura, vira rápido (com exagero), segura...
K(a, 'neck', 'rotation', [(0, (0, 0, 0)), (1.1, (0, 0, 0), 'hold'), (1.45, (-4, 18, 3), 'backout'), (2.6, (-3, 16, 2), 'sine'),
                          (2.9, (2, -12, -2), 'backout'), (4.2, (1, -10, -1), 'sine'), (4.6, (-6, 4, 0), 'backout'), (6.0, (0, 0, 0), 'sine')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (1.45, (0, 6, 0), 'out'), (2.9, (0, -5, 0), 'out'), (4.6, (-4, 0, 3), 'out'), (6.0, (0, 0, 0), 'sine')])
noise(a, 'head', 'rotation', (0.8, 1.0, 0.6), 1.3, seed=3)
# orelhas: espasmo ocasional
K(a, 'ear_r', 'rotation', [(0, (0, 0, 0)), (3.6, (0, 0, 0), 'hold'), (3.7, (0, 0, -22), 'out'), (4.3, (0, 0, 0), 'elastic')])
K(a, 'ear_l', 'rotation', [(0, (0, 0, 0)), (4.9, (0, 0, 0), 'hold'), (5.0, (0, 0, 18), 'out'), (5.6, (0, 0, 0), 'elastic')])
noise(a, 'fore_r', 'rotation', (2, 0, 0), 0.6, seed=4); noise(a, 'fore_l', 'rotation', (2, 0, 0), 0.6, seed=5)
noise(a, 'hand_r', 'rotation', (4, 0, 2), 0.9, seed=6); noise(a, 'hand_l', 'rotation', (4, 0, 2), 0.9, seed=7)
sym(a, 'leg', 'rotation', [(0, (0, 0, 0)), (1.9, (2, 0, 0), 'sine'), (6.0, (0, 0, 0), 'sine')])
sym(a, 'shin', 'rotation', [(0, (0, 0, 0)), (1.9, (-3.5, 0, 0), 'sine'), (6.0, (0, 0, 0), 'sine')])
K(a, 'root', 'position', [(0, (0, 0, 0)), (1.9, (0, -0.35, 0), 'sine'), (6.0, (0, 0, 0), 'sine')])
heartbeat(a, bpm=40, strength=0.2, base=0.0)
auto_secondary(a)

# ==================================================================== IDLE_ALT (alonga o pescoço, estala os punhos)
a = Anim('idle_alt', 5.0, False)
rest_arms(a)
K(a, 'neck', 'rotation', [(0, (0, 0, 0)), (0.6, (-18, 0, 12), 'io'), (1.3, (-6, 0, -16), 'sine'), (1.9, (14, 0, -10), 'sine'), (2.4, (4, 0, 14), 'sine'), (3.0, (0, 0, 0), 'backout')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (1.9, (10, 0, 0), 'io'), (2.1, (16, 0, 0), 'out'), (2.6, (0, 0, 0), 'io')])
K(a, 'jaw', 'rotation', [(0, (0, 0, 0)), (1.7, (0, 0, 0), 'hold'), (2.1, (-30, 0, 0), 'out'), (2.6, (-26, 0, 0)), (2.9, (0, 0, 0), 'backout')])   # bocejo-rosnado
tremor(a, 'jaw', 'rotation', (3, 0, 0), 2.0, 2.7, hz=8)
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (1.9, (10, 0, 0), 'io'), (2.6, (12, 0, 0)), (3.1, (-4, 0, 0), 'io'), (3.4, (0, 0, 0), 'out'), (5.0, (0, 0, 0))])
sym(a, 'arm', 'rotation', [(0, (0, 0, 0)), (1.9, (10, 0, -30), 'io'), (2.6, (12, 0, -34)), (3.2, (55, 0, 12), 'io'), (4.4, (55, 0, 14)), (5.0, (0, 0, 0), 'io')])
sym(a, 'fore', 'rotation', [(0, (0, 0, 0)), (3.2, (60, 0, 0), 'io'), (4.4, (62, 0, 0)), (5.0, (0, 0, 0), 'io')])
# estalos: as mãos dão trancos rápidos uma contra a outra
for i, tt in enumerate((3.5, 3.8, 4.05)):
    sym(a, 'hand', 'rotation', [(0, (0, 0, 0)), (tt - 0.05, (0, 0, 0), 'hold'), (tt, (-22, 0, 8), 'expoout'), (tt + 0.18, (0, 0, 0), 'out')]) if i == 0 else \
        K(a, 'hand_' + ('l' if i == 1 else 'r'), 'rotation', [(0, (0, 0, 0)), (tt - 0.05, (0, 0, 0), 'hold'), (tt, (-24, 0, 0), 'expoout'), (tt + 0.18, (0, 0, 0), 'out')])
shake(a, 3.5, 0.5, 0.2)
heartbeat(a, bpm=44, strength=0.18)
noise(a, 'waist', 'rotation', (0.6, 1.5, 0.8), 0.5)
auto_secondary(a)

# ==================================================================== WALK / RUN
a = Anim('walk', 1.7, True)
rest_arms(a, out=7, bend=14)
gait(a, stride=24, knee=38, lean=-5, bob=1.2, arm=16, twist=7, heavy=1.2)
heartbeat(a, bpm=70, strength=0.18)
noise(a, 'head', 'rotation', (1.0, 1.5, 0.5), 1.2)
auto_secondary(a, ears=1.4, spikes=1.4)

a = Anim('run', 0.95, True)
rest_arms(a, out=9, bend=38)
gait(a, stride=36, knee=62, lean=-18, bob=2.2, arm=30, twist=10, heavy=1.5, phase_lag=0.08)
K(a, 'head', 'rotation', [(0, (8, 0, 0))])
K(a, 'jaw', 'rotation', [(0, (-8, 0, 0))])
heartbeat(a, bpm=126, strength=0.25)
auto_secondary(a, ears=1.6, spikes=1.6, hands=1.4)

# ==================================================================== ATTACK_SLAM (impacto em 0,72 s)
a = Anim('attack_slam', 1.6, False)
rest_arms(a)
T_HIT = 0.72
K(a, 'root', 'position', [(0, (0, 0, 0)), (0.12, (0, -1.2, 0), 'out'), (0.45, (0, 1.0, 0), 'io'), (T_HIT, (0, -3.2, 0), 'expoin'),
                          (0.95, (0, -2.8, 0), 'out'), (1.35, (0, 0.3, 0), 'io'), (1.6, (0, 0, 0), 'sine')])
K(a, 'waist', 'rotation', [(0, (0, 0, 0)), (0.45, (5, 0, 0), 'io'), (T_HIT, (-10, 0, 0), 'expoin'), (1.0, (-9, 0, 0)), (1.6, (0, 0, 0), 'io')])
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.12, (-6, 0, 0), 'out'), (0.45, (20, 0, 0), 'io'), (T_HIT, (-30, 0, 0), 'expoin'),
                           (1.0, (-26, 0, 0), 'out'), (1.35, (3, 0, 0), 'backout'), (1.6, (0, 0, 0), 'sine')])
sym(a, 'arm', 'rotation', [(0, (0, 0, 0)), (0.12, (-15, 0, -10), 'out'), (0.45, (172, 0, -14), 'io'), (T_HIT, (38, 0, -6), 'expoin'),
                           (1.0, (34, 0, -4)), (1.4, (-6, 0, 0), 'backout'), (1.6, (0, 0, 0), 'sine')])
sym(a, 'fore', 'rotation', [(0, (0, 0, 0)), (0.45, (35, 0, 0), 'io'), (T_HIT - 0.06, (-4, 0, 0), 'in'), (T_HIT, (8, 0, 0), 'out'), (1.6, (0, 0, 0), 'io')])
sym(a, 'hand', 'rotation', [(0, (0, 0, 0)), (0.45, (-25, 0, 0), 'io'), (T_HIT, (30, 0, 0), 'expoin'), (1.1, (10, 0, 0)), (1.6, (0, 0, 0), 'io')])
sym(a, 'leg', 'rotation', [(0, (0, 0, 0)), (0.12, (8, 0, 0), 'out'), (0.45, (-2, 0, 0), 'io'), (T_HIT, (26, 0, -6), 'expoin'), (1.0, (24, 0, -6)), (1.6, (0, 0, 0), 'io')])
sym(a, 'shin', 'rotation', [(0, (0, 0, 0)), (0.12, (-14, 0, 0), 'out'), (0.45, (0, 0, 0), 'io'), (T_HIT, (-44, 0, 0), 'expoin'), (1.0, (-40, 0, 0)), (1.6, (0, 0, 0), 'io')])
sym(a, 'foot', 'rotation', [(0, (0, 0, 0)), (T_HIT, (18, 0, 0), 'expoin'), (1.0, (16, 0, 0)), (1.6, (0, 0, 0), 'io')])
K(a, 'neck', 'rotation', [(0, (0, 0, 0)), (0.45, (12, 0, 0), 'io'), (T_HIT, (-6, 0, 0), 'expoin'), (1.6, (0, 0, 0), 'io')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.45, (14, 0, 0), 'io'), (T_HIT + 0.05, (-16, 0, 0), 'out'), (1.6, (0, 0, 0), 'io')])
K(a, 'jaw', 'rotation', [(0, (0, 0, 0)), (0.4, (-12, 0, 0), 'io'), (T_HIT, (-34, 0, 0), 'expoout'), (1.0, (-30, 0, 0)), (1.4, (0, 0, 0), 'backout')])
shake(a, T_HIT, 1.4, 0.4)
heartbeat(a, bpm=90, strength=0.2, t_scale=lambda t: 1 + 2.5 * math.exp(-((t - T_HIT) / 0.12) ** 2))
auto_secondary(a, spikes=1.8, ears=1.5)

# ==================================================================== ATTACK_SWIPE (impacto em 0,45 s)
a = Anim('attack_swipe', 1.15, False)
rest_arms(a)
T_HIT = 0.45
K(a, 'waist', 'rotation', [(0, (0, 0, 0)), (0.3, (0, 16, 2), 'io'), (T_HIT, (-4, -22, -3), 'expoin'), (0.62, (-5, -30, -3), 'out'), (1.15, (0, 0, 0), 'io')])
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.3, (4, 30, 4), 'io'), (T_HIT, (-10, -32, -6), 'expoin'), (0.62, (-12, -44, -6), 'out'),
                           (0.95, (2, 4, 0), 'backout'), (1.15, (0, 0, 0), 'sine')])
K(a, 'neck', 'rotation', [(0, (0, 0, 0)), (0.22, (0, -18, 0), 'out'), (0.4, (0, 14, 0), 'io'), (0.7, (0, 22, 0), 'out'), (1.15, (0, 0, 0), 'io')])  # olha antes de girar
K(a, 'arm_r', 'rotation', [(0, (0, 0, 0)), (0.3, (25, 0, -98), 'io'), (T_HIT, (78, 0, -12), 'expoin'), (0.62, (70, 0, 30), 'out'),
                           (0.9, (-8, 0, 4), 'backout'), (1.15, (0, 0, 0), 'sine')])
K(a, 'fore_r', 'rotation', [(0, (0, 0, 0)), (0.3, (40, 0, 0), 'io'), (T_HIT, (6, 0, 0), 'expoin'), (0.62, (16, 0, 0)), (1.15, (0, 0, 0), 'io')])
K(a, 'hand_r', 'rotation', [(0, (0, 0, 0)), (0.3, (-30, 0, 20), 'io'), (T_HIT, (20, 0, -25), 'expoin'), (0.8, (0, 0, 0), 'out')])
K(a, 'arm_l', 'rotation', [(0, (0, 0, 0)), (0.3, (-28, 0, 22), 'io'), (T_HIT, (20, 0, 10), 'in'), (0.7, (8, 0, 18)), (1.15, (0, 0, 0), 'io')])   # contrapeso
K(a, 'leg_l', 'rotation', [(0, (0, 0, 0)), (0.3, (-6, 0, 0), 'io'), (T_HIT, (22, 0, 0), 'out'), (0.75, (20, 0, 0)), (1.15, (0, 0, 0), 'io')])    # passo à frente
K(a, 'shin_l', 'rotation', [(0, (0, 0, 0)), (0.32, (-30, 0, 0), 'out'), (T_HIT, (-12, 0, 0), 'in'), (1.15, (0, 0, 0), 'io')])
K(a, 'leg_r', 'rotation', [(0, (0, 0, 0)), (0.3, (6, 0, 0), 'io'), (T_HIT, (-14, 0, 0), 'out'), (1.15, (0, 0, 0), 'io')])
K(a, 'root', 'position', [(0, (0, 0, 0)), (0.3, (0, -0.8, 0.8), 'io'), (T_HIT, (0, -1.6, -1.2), 'in'), (0.7, (0, -1.4, -1.4)), (1.15, (0, 0, 0), 'io')])
K(a, 'jaw', 'rotation', [(0, (0, 0, 0)), (T_HIT, (-22, 0, 0), 'out'), (0.9, (0, 0, 0), 'io')])
shake(a, T_HIT, 0.7, 0.25)
heartbeat(a, bpm=90, strength=0.2, t_scale=lambda t: 1 + 1.6 * math.exp(-((t - T_HIT) / 0.1) ** 2))
auto_secondary(a, spikes=1.6, ears=1.6, hands=1.4)

# ==================================================================== ROAR (onda em 0,5 s; dura 2,6 s)
a = Anim('roar', 2.6, False)
rest_arms(a)
T_R = 0.5
K(a, 'root', 'position', [(0, (0, 0, 0)), (0.42, (0, -1.4, 0.8), 'io'), (T_R, (0, 0.8, -0.6), 'expoout'), (1.9, (0, 0.6, -0.4)), (2.3, (0, -0.3, 0), 'io'), (2.6, (0, 0, 0), 'sine')])
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.42, (-16, 0, 0), 'io'), (T_R + 0.08, (20, 0, 0), 'backout'), (1.9, (16, 0, 0)), (2.3, (-6, 0, 0), 'io'), (2.6, (0, 0, 0), 'sine')])
K(a, 'chest', 'scale', [(0, (0, 0, 0)), (0.42, (0.06, 0.04, 0.08), 'io'), (T_R, (0, 0, 0), 'out')])                           # inspira
K(a, 'neck', 'rotation', [(0, (0, 0, 0)), (0.42, (-22, 0, 0), 'io'), (T_R + 0.08, (26, 0, 0), 'backout'), (1.9, (22, 0, 0)), (2.35, (-8, 0, 0), 'io'), (2.6, (0, 0, 0), 'sine')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.42, (-10, 0, 0), 'io'), (T_R + 0.1, (22, 0, 0), 'backout'), (1.9, (18, 0, 0)), (2.6, (0, 0, 0), 'io')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (T_R + 0.2, (0, 0, 0), 'hold'), (0.9, (0, 10, 4), 'sine'), (1.3, (0, -10, -4), 'sine'), (1.7, (0, 6, 2), 'sine'), (2.0, (0, 0, 0), 'sine')])
K(a, 'jaw', 'rotation', [(0, (0, 0, 0)), (0.42, (-6, 0, 0), 'io'), (T_R + 0.04, (-44, 0, 0), 'expoout'), (1.85, (-40, 0, 0)), (2.2, (2, 0, 0), 'backout'), (2.6, (0, 0, 0))])
tremor(a, 'jaw', 'rotation', (5, 0, 2), T_R + 0.1, 1.85, hz=9)
tremor(a, 'head', 'rotation', (1.5, 1.5, 1.0), T_R + 0.1, 1.85, hz=13, seed=5)
tremor(a, 'chest', 'rotation', (1.2, 0.8, 0.8), T_R, 1.9, hz=12, seed=6)
sym(a, 'arm', 'rotation', [(0, (0, 0, 0)), (0.42, (18, 0, 14), 'io'), (T_R + 0.1, (22, 0, -78), 'backout'), (1.9, (26, 0, -74)), (2.35, (-6, 0, 4), 'io'), (2.6, (0, 0, 0), 'sine')])
sym(a, 'fore', 'rotation', [(0, (0, 0, 0)), (0.42, (60, 0, 0), 'io'), (T_R + 0.12, (48, 0, 0), 'backout'), (1.9, (52, 0, 0)), (2.6, (0, 0, 0), 'io')])
sym(a, 'hand', 'rotation', [(0, (0, 0, 0)), (0.42, (20, 0, 0), 'io'), (T_R + 0.1, (-35, 0, -15), 'backout'), (1.9, (-30, 0, -10)), (2.6, (0, 0, 0), 'io')])
tremor(a, 'hand_r', 'rotation', (6, 0, 4), T_R, 1.9, hz=10, seed=8); tremor(a, 'hand_l', 'rotation', (6, 0, 4), T_R, 1.9, hz=10, seed=9)
for g, sc in (('c', 0.38), ('r', 0.32), ('l', 0.34)):
    K(a, 'spikes_' + g, 'scale', [(0, (0, 0, 0)), (0.42, (-0.08, -0.1, -0.08), 'io'), (T_R + 0.06, (sc, sc + 0.06, sc), 'backout2'), (1.9, (sc - 0.04, sc, sc - 0.04)), (2.4, (0, 0, 0), 'elastic')])
    K(a, 'spikes_' + g, 'rotation', [(0, (0, 0, 0)), (0.42, (-12, 0, 0), 'io'), (T_R + 0.06, (14, 0, 0), 'backout'), (1.9, (12, 0, 0)), (2.5, (0, 0, 0), 'elastic')])
sym(a, 'ear', 'rotation', [(0, (0, 0, 0)), (0.42, (0, 0, 14), 'io'), (T_R + 0.06, (0, 0, -36), 'backout'), (1.9, (0, 0, -32)), (2.5, (0, 0, 0), 'elastic')])
sym(a, 'leg', 'rotation', [(0, (0, 0, 0)), (0.42, (14, 0, -4), 'io'), (T_R + 0.1, (-4, 0, -8), 'out'), (1.9, (-4, 0, -8)), (2.6, (0, 0, 0), 'io')])
sym(a, 'shin', 'rotation', [(0, (0, 0, 0)), (0.42, (-24, 0, 0), 'io'), (T_R + 0.1, (0, 0, 0), 'out'), (2.6, (0, 0, 0))])
heartbeat(a, bpm=110, strength=0.3, t_scale=lambda t: 0.6 if t < 0.42 else (1 + 3.2 * max(0.0, min(1.0, (t - 0.42) / 0.1)) * (1 if t < 1.9 else max(0.0, 1 - (t - 1.9) / 0.5))))
auto_secondary(a, spikes=1.2, ears=0.6)

# ==================================================================== CAST_RAIN (marcas em 0,5 s)
a = Anim('cast_rain', 2.1, False)
rest_arms(a)
sym(a, 'arm', 'rotation', [(0, (0, 0, 0)), (0.15, (-25, 0, -10), 'out'), (0.5, (176, 0, -22), 'backout'), (1.5, (170, 0, -18)), (1.72, (60, 0, -10), 'expoin'), (2.1, (0, 0, 0), 'io')])
sym(a, 'arm', 'rotation', [(0, (0, 0, 0)), (0.55, (0, 0, 0), 'hold'), (0.85, (0, 12, -6), 'sine'), (1.15, (0, -12, 6), 'sine'), (1.45, (0, 0, 0), 'sine')])   # agita o céu
sym(a, 'fore', 'rotation', [(0, (0, 0, 0)), (0.5, (14, 0, 0), 'io'), (1.5, (20, 0, 0)), (1.72, (0, 0, 0), 'in'), (2.1, (0, 0, 0))])
sym(a, 'hand', 'rotation', [(0, (0, 0, 0)), (0.5, (-40, 0, -10), 'out'), (1.5, (-44, 0, -12)), (1.72, (30, 0, 0), 'expoin'), (2.1, (0, 0, 0), 'io')])
tremor(a, 'arm_r', 'rotation', (2, 2, 2), 0.55, 1.5, hz=8, seed=2); tremor(a, 'arm_l', 'rotation', (2, 2, 2), 0.55, 1.5, hz=8, seed=3)
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.15, (-6, 0, 0), 'out'), (0.55, (14, 0, 0), 'io'), (1.5, (16, 0, 0)), (1.72, (-14, 0, 0), 'expoin'), (2.1, (0, 0, 0), 'backout')])
K(a, 'neck', 'rotation', [(0, (0, 0, 0)), (0.35, (0, 0, 0), 'hold'), (0.7, (22, 0, 0), 'out'), (1.5, (24, 0, 0)), (1.8, (-8, 0, 0), 'in'), (2.1, (0, 0, 0), 'io')])  # olha os braços com atraso
K(a, 'jaw', 'rotation', [(0, (0, 0, 0)), (0.6, (-20, 0, 0), 'out'), (1.5, (-18, 0, 0)), (1.72, (-32, 0, 0), 'out'), (2.1, (0, 0, 0), 'io')])
K(a, 'root', 'position', [(0, (0, 0, 0)), (0.15, (0, -1, 0), 'out'), (0.55, (0, 0.8, 0), 'io'), (1.5, (0, 0.6, 0)), (1.72, (0, -1.4, 0), 'expoin'), (2.1, (0, 0, 0), 'io')])
shake(a, 1.72, 0.8, 0.3)
heartbeat(a, bpm=120, strength=0.25, t_scale=lambda t: 1 + 3.0 * min(1.0, max(0.0, (t - 0.3) / 1.2)) * (1 if t < 1.72 else max(0.0, 1 - (t - 1.72) / 0.3)))
auto_secondary(a)

# ==================================================================== SHATTER (explosão em 0,8 s)
a = Anim('shatter', 1.8, False)
rest_arms(a)
T_B = 0.8
K(a, 'root', 'position', [(0, (0, 0, 0)), (0.7, (0, -5, 0), 'io'), (T_B, (0, 1.4, 0), 'expoout'), (1.0, (0, 0.5, 0), 'out'), (1.8, (0, 0, 0), 'elastic')])
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.7, (-34, 0, 0), 'io'), (T_B, (18, 0, 0), 'expoout'), (1.8, (0, 0, 0), 'elastic')])
K(a, 'waist', 'rotation', [(0, (0, 0, 0)), (0.7, (-8, 0, 0), 'io'), (T_B, (6, 0, 0), 'expoout'), (1.8, (0, 0, 0), 'elastic')])
K(a, 'neck', 'rotation', [(0, (0, 0, 0)), (0.7, (-26, 0, 0), 'io'), (T_B, (24, 0, 0), 'expoout'), (1.8, (0, 0, 0), 'elastic')])
K(a, 'jaw', 'rotation', [(0, (0, 0, 0)), (0.7, (0, 0, 0)), (T_B, (-40, 0, 0), 'expoout'), (1.3, (-30, 0, 0)), (1.8, (0, 0, 0), 'io')])
sym(a, 'arm', 'rotation', [(0, (0, 0, 0)), (0.7, (82, 0, 42), 'io'), (T_B, (24, 0, -104), 'expoout'), (1.1, (18, 0, -96)), (1.8, (0, 0, 0), 'elastic')])
sym(a, 'fore', 'rotation', [(0, (0, 0, 0)), (0.7, (74, 0, 0), 'io'), (T_B, (4, 0, 0), 'expoout'), (1.8, (0, 0, 0), 'io')])
sym(a, 'hand', 'rotation', [(0, (0, 0, 0)), (0.7, (30, 0, 0), 'io'), (T_B, (-40, 0, -20), 'expoout'), (1.8, (0, 0, 0), 'elastic')])
sym(a, 'leg', 'rotation', [(0, (0, 0, 0)), (0.7, (40, 0, -8), 'io'), (T_B, (-6, 0, -10), 'expoout'), (1.8, (0, 0, 0), 'elastic')])
sym(a, 'shin', 'rotation', [(0, (0, 0, 0)), (0.7, (-70, 0, 0), 'io'), (T_B, (0, 0, 0), 'expoout'), (1.8, (0, 0, 0))])
sym(a, 'foot', 'rotation', [(0, (0, 0, 0)), (0.7, (30, 0, 0), 'io'), (T_B, (-8, 0, 0), 'expoout'), (1.8, (0, 0, 0), 'elastic')])
tremor(a, 'root', 'position', (0.35, 0.15, 0.35), 0.2, 0.75, hz=16, fade=0.5)       # tremor crescente antes de explodir
tremor(a, 'chest', 'rotation', (2, 2, 2), 0.2, 0.75, hz=14, fade=0.5, seed=4)
for g, sc in (('c', 0.5), ('r', 0.45), ('l', 0.48)):
    K(a, 'spikes_' + g, 'scale', [(0, (0, 0, 0)), (0.7, (-0.15, -0.2, -0.15), 'io'), (T_B, (sc, sc + 0.1, sc), 'expoout'), (1.8, (0, 0, 0), 'elastic')])
shake(a, T_B, 1.6, 0.45)
heartbeat(a, bpm=150, strength=0.25, t_scale=lambda t: (1 - 0.6 * min(1.0, t / 0.7)) if t < T_B else 1 + 3.5 * math.exp(-((t - T_B) / 0.18) ** 2))
auto_secondary(a, spikes=1.4, ears=1.6)

# ==================================================================== SUMMON (espíritos em 1,1 s)
a = Anim('summon', 2.3, False)
rest_arms(a)
T_S = 1.1
K(a, 'root', 'position', [(0, (0, 0, 0)), (0.7, (0, -6.5, 1), 'io'), (0.95, (0, -6, 1), 'sine'), (T_S, (0, -7.2, 1), 'expoin'), (1.4, (0, -6.5, 1), 'out'), (2.0, (0, 0.4, 0), 'io'), (2.3, (0, 0, 0), 'sine')])
K(a, 'leg_r', 'rotation', [(0, (0, 0, 0)), (0.7, (78, 0, 0), 'io'), (1.5, (78, 0, 0)), (2.1, (0, 0, 0), 'io')])
K(a, 'shin_r', 'rotation', [(0, (0, 0, 0)), (0.7, (-98, 0, 0), 'io'), (1.5, (-98, 0, 0)), (2.1, (0, 0, 0), 'io')])
K(a, 'foot_r', 'rotation', [(0, (0, 0, 0)), (0.7, (24, 0, 0), 'io'), (1.5, (24, 0, 0)), (2.1, (0, 0, 0), 'io')])
K(a, 'leg_l', 'rotation', [(0, (0, 0, 0)), (0.5, (-22, 0, 0), 'io'), (1.5, (-18, 0, 0)), (2.1, (0, 0, 0), 'io')])
K(a, 'shin_l', 'rotation', [(0, (0, 0, 0)), (0.7, (-62, 0, 0), 'io'), (1.5, (-62, 0, 0)), (2.1, (0, 0, 0), 'io')])
K(a, 'foot_l', 'rotation', [(0, (0, 0, 0)), (0.7, (40, 0, 0), 'io'), (1.5, (40, 0, 0)), (2.1, (0, 0, 0), 'io')])
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.7, (-26, 0, 6), 'io'), (0.95, (-22, 0, 6), 'sine'), (T_S, (-34, 0, 8), 'expoin'), (1.4, (-20, 0, 4), 'out'), (2.3, (0, 0, 0), 'backout')])
K(a, 'arm_r', 'rotation', [(0, (0, 0, 0)), (0.75, (68, 0, -6), 'io'), (0.95, (60, 0, -6), 'sine'), (T_S, (52, 0, -4), 'expoin'), (1.5, (55, 0, -4)), (2.2, (0, 0, 0), 'io')])
K(a, 'fore_r', 'rotation', [(0, (0, 0, 0)), (0.75, (8, 0, 0), 'io'), (2.2, (0, 0, 0), 'io')])
K(a, 'hand_r', 'rotation', [(0, (0, 0, 0)), (0.75, (-50, 0, 0), 'io'), (T_S, (-62, 0, 0), 'expoin'), (1.5, (-50, 0, 0)), (2.2, (0, 0, 0), 'io')])       # palma no chão
K(a, 'arm_l', 'rotation', [(0, (0, 0, 0)), (0.7, (34, 0, 12), 'io'), (1.5, (30, 0, 12)), (2.2, (0, 0, 0), 'io')])                                     # mão no joelho
K(a, 'fore_l', 'rotation', [(0, (0, 0, 0)), (0.7, (40, 0, 0), 'io'), (2.2, (0, 0, 0), 'io')])
K(a, 'neck', 'rotation', [(0, (0, 0, 0)), (0.7, (-20, 0, 0), 'io'), (T_S, (-26, 0, 0), 'in'), (1.25, (24, 0, 0), 'backout'), (1.8, (14, 0, 0)), (2.3, (0, 0, 0), 'io')])
K(a, 'jaw', 'rotation', [(0, (0, 0, 0)), (T_S, (0, 0, 0), 'hold'), (1.2, (-36, 0, 0), 'expoout'), (1.7, (-28, 0, 0)), (2.1, (0, 0, 0), 'io')])
tremor(a, 'jaw', 'rotation', (4, 0, 0), 1.2, 1.7, hz=9)
for g in 'crl': K(a, 'spikes_' + g, 'scale', [(0, (0, 0, 0)), (T_S, (0, 0, 0), 'hold'), (1.18, (0.3, 0.36, 0.3), 'backout2'), (2.1, (0, 0, 0), 'elastic')])
shake(a, T_S, 1.0, 0.35)
heartbeat(a, bpm=100, strength=0.22, t_scale=lambda t: 1 + 2.8 * math.exp(-((t - T_S) / 0.2) ** 2))
auto_secondary(a)

# ==================================================================== EMERGE (sai do chão; 3,2 s)
a = Anim('emerge', 3.2, False)
rest_arms(a)
K(a, 'root', 'position', [(0, (0, -52, 0)), (0.55, (0, -36, 0), 'out'), (0.9, (0, -34, 0), 'sine'), (1.75, (0, -13, -1), 'io'),
                          (2.2, (0, -3, -1), 'io'), (2.55, (0, 0.8, 0), 'backout'), (3.2, (0, 0, 0), 'sine')])
tremor(a, 'root', 'position', (0.5, 0.2, 0.5), 0.0, 2.3, hz=12, fade=0.3)
K(a, 'root', 'rotation', [(0, (-40, 0, 0)), (0.9, (-34, 0, 0), 'sine'), (1.75, (-22, 0, 4), 'io'), (2.2, (-6, 0, -2), 'io'), (2.55, (2, 0, 0), 'backout'), (3.2, (0, 0, 0), 'sine')])
sym(a, 'arm', 'rotation', [(0, (178, 0, -12)), (0.55, (172, 0, -16), 'out'), (0.95, (95, 0, -18), 'backin'), (1.75, (60, 0, -14), 'io'), (2.3, (-10, 0, -6), 'io'), (3.2, (0, 0, 0), 'io')])
sym(a, 'fore', 'rotation', [(0, (20, 0, 0)), (0.95, (10, 0, 0), 'io'), (1.75, (55, 0, 0), 'io'), (2.3, (8, 0, 0), 'io'), (3.2, (0, 0, 0))])
sym(a, 'hand', 'rotation', [(0, (-30, 0, 0)), (0.95, (-70, 0, 0), 'backin'), (1.75, (-60, 0, 0)), (2.3, (0, 0, 0), 'io')])                  # agarra o chão
K(a, 'leg_r', 'rotation', [(0, (40, 0, 0)), (1.75, (55, 0, 0), 'io'), (2.15, (70, 0, 0), 'out'), (2.55, (0, 0, 0), 'io')])                     # pisa para fora
K(a, 'shin_r', 'rotation', [(0, (-60, 0, 0)), (1.75, (-70, 0, 0), 'io'), (2.15, (-90, 0, 0), 'out'), (2.55, (0, 0, 0), 'io')])
K(a, 'leg_l', 'rotation', [(0, (20, 0, 0)), (2.2, (30, 0, 0), 'io'), (2.6, (0, 0, 0), 'io')])
K(a, 'shin_l', 'rotation', [(0, (-40, 0, 0)), (2.2, (-50, 0, 0), 'io'), (2.6, (0, 0, 0), 'io')])
K(a, 'neck', 'rotation', [(0, (-30, 0, 0)), (1.75, (-10, 0, 0), 'io'), (2.55, (30, 0, 0), 'backout'), (3.2, (0, 0, 0), 'io')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (2.6, (0, 0, 0), 'hold'), (2.72, (0, 16, 8), 'out'), (2.86, (0, -14, -6), 'io'), (2.98, (0, 9, 4), 'io'), (3.1, (0, -4, 0), 'io'), (3.2, (0, 0, 0), 'io')])   # sacode a terra
K(a, 'jaw', 'rotation', [(0, (0, 0, 0)), (2.3, (0, 0, 0), 'hold'), (2.55, (-40, 0, 0), 'expoout'), (2.95, (-34, 0, 0)), (3.2, (0, 0, 0), 'backout')])
tremor(a, 'jaw', 'rotation', (5, 0, 2), 2.55, 2.95, hz=9)
for g in 'crl': K(a, 'spikes_' + g, 'scale', [(0, (-0.3, -0.4, -0.3)), (2.4, (-0.1, -0.1, -0.1), 'io'), (2.6, (0.25, 0.3, 0.25), 'backout2'), (3.2, (0, 0, 0), 'elastic')])
shake(a, 2.55, 1.2, 0.4)
heartbeat(a, bpm=90, strength=0.22, t_scale=lambda t: 0.4 + 0.6 * min(1.0, t / 2.4) + 2.0 * math.exp(-((t - 2.6) / 0.15) ** 2))
auto_secondary(a)

# ==================================================================== HIT (estremece ao levar dano)
a = Anim('hit', 0.55, False)
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.07, (8, 6, -5), 'expoout'), (0.55, (0, 0, 0), 'elastic')])
K(a, 'neck', 'rotation', [(0, (0, 0, 0)), (0.07, (12, -8, 6), 'expoout'), (0.55, (0, 0, 0), 'elastic')])
K(a, 'root', 'position', [(0, (0, 0, 0)), (0.07, (0, -0.4, 0.8), 'expoout'), (0.55, (0, 0, 0), 'elastic')])
K(a, 'jaw', 'rotation', [(0, (0, 0, 0)), (0.08, (-18, 0, 0), 'expoout'), (0.45, (0, 0, 0), 'out')])
sym(a, 'arm', 'rotation', [(0, (0, 0, 0)), (0.08, (-10, 0, -12), 'expoout'), (0.55, (0, 0, 0), 'elastic')])
heartbeat(a, bpm=200, strength=0.1, t_scale=lambda t: 1 + 3 * math.exp(-((t - 0.07) / 0.08) ** 2))
auto_secondary(a, spikes=1.8, ears=1.8)

# ==================================================================== DEATH (3,7 s)
a = Anim('death', 3.7, False)
rest_arms(a)
# recua com o golpe final
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.12, (22, 8, -6), 'expoout'), (0.55, (8, -6, 10), 'io'), (0.95, (-6, 0, -8), 'io'), (1.5, (-20, 0, 4), 'io'),
                           (2.0, (-18, 0, 6), 'sine'), (2.75, (-30, 0, 2), 'in'), (3.7, (-32, 0, 0), 'out')])
K(a, 'neck', 'rotation', [(0, (0, 0, 0)), (0.12, (30, 0, 0), 'expoout'), (0.95, (-6, 0, 6), 'io'), (2.0, (-20, 0, 10), 'io'), (2.75, (-10, 0, 0), 'in'), (3.0, (-14, 0, 18), 'out'), (3.7, (-12, 0, 24), 'sine')])
K(a, 'jaw', 'rotation', [(0, (0, 0, 0)), (0.12, (-38, 0, 0), 'expoout'), (0.9, (-20, 0, 0), 'io'), (2.0, (-12, 0, 0)), (3.1, (-26, 0, 0), 'io'), (3.7, (-22, 0, 0))])
# cambaleia dois passos para trás
K(a, 'root', 'position', [(0, (0, 0, 0)), (0.55, (0.6, -0.8, 2.0), 'io'), (0.95, (-0.4, -0.4, 3.2), 'io'), (1.5, (0, -8, 3.2), 'in'),
                          (1.62, (0, -7.2, 3.2), 'out'), (2.0, (0, -7.8, 3.2), 'sine'), (2.5, (0, -8, 3.0), 'sine'), (2.85, (0, -1.6, 2.0), 'expoin'), (3.0, (0, -0.6, 2.0), 'out'), (3.2, (0, -1.4, 2.0), 'io'), (3.7, (0, -1.2, 2.0), 'out')])
K(a, 'leg_l', 'rotation', [(0, (0, 0, 0)), (0.55, (-24, 0, 0), 'io'), (0.95, (-4, 0, 0), 'io'), (1.5, (80, 0, 0), 'in'), (3.7, (80, 0, 0))])
K(a, 'shin_l', 'rotation', [(0, (0, 0, 0)), (0.4, (-30, 0, 0), 'out'), (0.95, (-6, 0, 0), 'io'), (1.5, (-96, 0, 0), 'in'), (3.7, (-96, 0, 0))])
K(a, 'leg_r', 'rotation', [(0, (0, 0, 0)), (0.55, (6, 0, 0), 'io'), (0.95, (-20, 0, 0), 'io'), (1.5, (78, 0, 0), 'in'), (3.7, (78, 0, 0))])
K(a, 'shin_r', 'rotation', [(0, (0, 0, 0)), (0.8, (-28, 0, 0), 'out'), (1.5, (-94, 0, 0), 'in'), (3.7, (-94, 0, 0))])
sym(a, 'foot', 'rotation', [(0, (0, 0, 0)), (1.5, (30, 0, 0), 'in'), (3.7, (30, 0, 0))])
# braços se debatem, depois a mão direita tenta segurar o chão
K(a, 'arm_l', 'rotation', [(0, (0, 0, 0)), (0.15, (-30, 0, 40), 'expoout'), (0.9, (10, 0, 20), 'io'), (1.5, (-5, 0, 8), 'io'), (2.75, (20, 0, 10), 'in'), (3.0, (150, 0, 18), 'out'), (3.7, (150, 0, 18))])
K(a, 'arm_r', 'rotation', [(0, (0, 0, 0)), (0.15, (-34, 0, -44), 'expoout'), (0.9, (6, 0, -18), 'io'), (1.55, (64, 0, -10), 'io'), (2.0, (60, 0, -10)), (2.5, (66, 0, -10)),
                           (2.75, (20, 0, -12), 'in'), (3.0, (148, 0, -16), 'out'), (3.7, (148, 0, -16))])
K(a, 'hand_r', 'rotation', [(0, (0, 0, 0)), (1.55, (-55, 0, 0), 'io'), (2.5, (-58, 0, 0)), (2.75, (10, 0, 0), 'in'), (3.7, (0, 0, 0))])
tremor(a, 'arm_r', 'rotation', (3, 1, 2), 1.6, 2.7, hz=9, fade=0.3)            # braço treme segurando o peso
tremor(a, 'chest', 'rotation', (1.5, 1, 1), 1.6, 2.7, hz=8, fade=0.3, seed=8)
# desaba para frente
K(a, 'root', 'rotation', [(0, (0, 0, 0)), (1.5, (0, 0, 0)), (2.5, (-6, 0, 0), 'sine'), (2.85, (-80, 0, 3), 'expoin'), (3.0, (-74, 0, 3), 'out'), (3.2, (-79, 0, 3), 'io'), (3.7, (-78, 0, 3), 'out')])
shake(a, 2.85, 1.8, 0.5)
for g, rx in (('c', -10), ('r', -18), ('l', -14)):
    K(a, 'spikes_' + g, 'rotation', [(0, (0, 0, 0)), (2.85, (0, 0, 0)), (3.3, (rx, 0, 0), 'backout'), (3.7, (rx, 0, 0))])
    K(a, 'spikes_' + g, 'scale', [(0, (0, 0, 0)), (2.0, (-0.08, -0.08, -0.08), 'io'), (3.7, (-0.2, -0.22, -0.2), 'io')])
sym(a, 'ear', 'rotation', [(0, (0, 0, 0)), (1.5, (0, 0, 20), 'io'), (3.0, (0, 0, 34), 'in'), (3.7, (0, 0, 32), 'elastic')])
# núcleo: pisca, vacila e se apaga (lampejo final no impacto)
def core_death(t):
    if t < 0.15: return 1.0 + 4 * t
    if t < 2.85: return max(0.25, (1.6 - (t - 0.15) * 0.45)) * (0.75 + 0.25 * math.sin(t * 37) * math.sin(t * 13))
    if t < 3.05: return 1.8 * (1 - (t - 2.85) / 0.2) + 0.05
    return 0.05
a.add('core', 'scale', lambda t: [core_death(wrapt(a, t)) - 1] * 3)
auto_secondary(a, head=0.5)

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
