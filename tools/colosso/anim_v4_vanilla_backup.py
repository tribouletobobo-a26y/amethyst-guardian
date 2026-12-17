# Animações do Colosso de Ametista (estilo vanilla: movimentos amplos, pesados e fáceis de ler).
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
    a.add('body', 'rotation', fn_amp(2.5, 11))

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


def tri(p):
    """onda triangular suavizada (o 'balanço' dos membros dos mobs vanilla)"""
    v = 2 * abs(2 * (p - math.floor(p + 0.5))) - 1
    return math.sin(v * math.pi / 2)

def crystals_pulse(a, keys):
    K(a, 'crystals', 'scale', keys)

# ==================================================================== IDLE: respira devagar, braços pendem, núcleo pulsa
a = Anim('idle', 4.0, True)
K(a, 'body', 'rotation', [(0, (0, 0, 0)), (2.0, (-1.5, 0, 0), 'sine'), (4.0, (0, 0, 0), 'sine')])
K(a, 'body', 'position', [(0, (0, 0, 0)), (2.0, (0, -0.3, 0), 'sine'), (4.0, (0, 0, 0), 'sine')])
sym(a, 'arm', 'rotation', [(0, (0, 0, 0)), (2.0, (-2, 0, -1.5), 'sine'), (4.0, (0, 0, 0), 'sine')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (1.6, (0, 12, 0), 'io'), (2.6, (0, 12, 0)), (3.2, (0, -6, 0), 'io'), (4.0, (0, 0, 0), 'io')])
heartbeat(a, bpm=30, strength=0.12)

# ==================================================================== IDLE_ALT: gira os ombros e sacode a poeira de ametista
a = Anim('idle_alt', 3.0, False)
sym(a, 'arm', 'rotation', [(0, (0, 0, 0)), (0.6, (20, 0, -12), 'io'), (1.2, (-10, 0, -4), 'io'), (1.6, (0, 0, 0), 'io')])
K(a, 'body', 'rotation', [(0, (0, 0, 0)), (0.6, (4, 0, 0), 'io'), (1.2, (-3, 0, 0), 'io'), (1.6, (0, 0, 0), 'io'),
                          (1.9, (0, 0, 4), 'io'), (2.15, (0, 0, -4), 'io'), (2.4, (0, 0, 3), 'io'), (2.7, (0, 0, 0), 'io')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.6, (10, 0, 0), 'io'), (1.6, (0, 0, 0), 'io'), (2.15, (0, -10, 0), 'io'), (3.0, (0, 0, 0), 'io')])
crystals_pulse(a, [(0, (0, 0, 0)), (1.9, (0, 0, 0)), (2.1, (0.12, 0.15, 0.12), 'out'), (2.6, (0, 0, 0), 'io')])

# ==================================================================== WALK: passo pesado de golem (pernas e braços alternados)
for name, L, leg, arm, bob in (('walk', 1.6, 30, 24, 0.8), ('run', 1.0, 42, 38, 1.2)):
    a = Anim(name, L, True)
    a.add('leg_r', 'rotation', (lambda L=L, leg=leg: lambda t: [leg * tri(t / L), 0, 0])())
    a.add('leg_l', 'rotation', (lambda L=L, leg=leg: lambda t: [-leg * tri(t / L), 0, 0])())
    a.add('arm_r', 'rotation', (lambda L=L, arm=arm: lambda t: [-arm * tri(t / L) + 4, 0, 0])())
    a.add('arm_l', 'rotation', (lambda L=L, arm=arm: lambda t: [arm * tri(t / L) + 4, 0, 0])())
    a.add('body', 'rotation', (lambda L=L: lambda t: [-4 if name == 'run' else 0, 0, 3 * math.sin(2 * math.pi * t / L)])())
    a.add('body', 'position', (lambda L=L, bob=bob: lambda t: [0, -bob * abs(math.sin(2 * math.pi * t / L)), 0])())
    a.add('head', 'rotation', (lambda L=L: lambda t: [0, 0, -2 * math.sin(2 * math.pi * t / L)])())
    heartbeat(a, bpm=60 if name == 'walk' else 110, strength=0.12)

# ==================================================================== ATTACK_SLAM: ergue os dois braços e esmaga o chão (impacto 0,72 s)
a = Anim('attack_slam', 1.5, False)
T = 0.72
sym(a, 'arm', 'rotation', [(0, (0, 0, 0)), (0.5, (160, 0, -8), 'io'), (T, (20, 0, -4), 'in'), (1.0, (15, 0, -4)), (1.5, (0, 0, 0), 'io')])
K(a, 'body', 'rotation', [(0, (0, 0, 0)), (0.5, (8, 0, 0), 'io'), (T, (-16, 0, 0), 'in'), (1.0, (-14, 0, 0)), (1.5, (0, 0, 0), 'io')])
K(a, 'body', 'position', [(0, (0, 0, 0)), (0.5, (0, 0.6, 0), 'io'), (T, (0, -1.6, -1), 'in'), (1.0, (0, -1.4, -1)), (1.5, (0, 0, 0), 'io')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.5, (10, 0, 0), 'io'), (T, (-8, 0, 0), 'in'), (1.5, (0, 0, 0), 'io')])
K(a, 'jaw', 'rotation', [(0, (0, 0, 0)), (0.5, (-18, 0, 0), 'io'), (T + 0.1, (-24, 0, 0), 'out'), (1.3, (0, 0, 0), 'io')])
sym(a, 'leg', 'rotation', [(0, (0, 0, 0)), (T, (10, 0, -3), 'in'), (1.0, (10, 0, -3)), (1.5, (0, 0, 0), 'io')])
shake(a, T, 0.7, 0.3)
heartbeat(a, bpm=80, strength=0.12, t_scale=lambda t: 1 + 2.0 * math.exp(-((t - T) / 0.12) ** 2))

# ==================================================================== ATTACK_SWIPE: golpe lateral com o braço direito (impacto 0,45 s)
a = Anim('attack_swipe', 1.0, False)
T = 0.45
K(a, 'arm_r', 'rotation', [(0, (0, 0, 0)), (0.3, (40, 0, -80), 'io'), (T, (80, 0, 10), 'in'), (0.6, (70, 0, 30), 'out'), (1.0, (0, 0, 0), 'io')])
K(a, 'body', 'rotation', [(0, (0, 0, 0)), (0.3, (0, 25, 0), 'io'), (T, (-4, -25, 0), 'in'), (0.6, (-4, -30, 0), 'out'), (1.0, (0, 0, 0), 'io')])
K(a, 'arm_l', 'rotation', [(0, (0, 0, 0)), (0.3, (-15, 0, 10), 'io'), (0.6, (10, 0, 6), 'io'), (1.0, (0, 0, 0), 'io')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.3, (0, -15, 0), 'io'), (0.6, (0, 15, 0), 'io'), (1.0, (0, 0, 0), 'io')])
K(a, 'leg_l', 'rotation', [(0, (0, 0, 0)), (T, (-14, 0, 0), 'io'), (1.0, (0, 0, 0), 'io')])
shake(a, T, 0.35, 0.2)

# ==================================================================== HIT: recua com o golpe
a = Anim('hit', 0.5, False)
K(a, 'body', 'rotation', [(0, (0, 0, 0)), (0.08, (6, 0, 0), 'out'), (0.5, (0, 0, 0), 'io')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.08, (10, 0, 0), 'out'), (0.5, (0, 0, 0), 'io')])
sym(a, 'arm', 'rotation', [(0, (0, 0, 0)), (0.08, (-6, 0, -6), 'out'), (0.5, (0, 0, 0), 'io')])

# ==================================================================== ROAR: ruge como o devastador (onda em 0,5 s)
a = Anim('roar', 2.4, False)
T = 0.5
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.4, (-10, 0, 0), 'io'), (T + 0.1, (30, 0, 0), 'out'), (1.8, (30, 0, 0)), (2.4, (0, 0, 0), 'io')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.7, (0, 0, 0)), (1.0, (0, 10, 0), 'sine'), (1.35, (0, -10, 0), 'sine'), (1.7, (0, 0, 0), 'sine')])
K(a, 'jaw', 'rotation', [(0, (0, 0, 0)), (0.4, (0, 0, 0)), (T + 0.1, (-40, 0, 0), 'out'), (1.8, (-38, 0, 0)), (2.2, (0, 0, 0), 'io')])
K(a, 'body', 'rotation', [(0, (0, 0, 0)), (0.4, (-8, 0, 0), 'io'), (T + 0.1, (10, 0, 0), 'out'), (1.8, (10, 0, 0)), (2.4, (0, 0, 0), 'io')])
sym(a, 'arm', 'rotation', [(0, (0, 0, 0)), (0.4, (-10, 0, 0), 'io'), (T + 0.1, (30, 0, -55), 'out'), (1.8, (30, 0, -55)), (2.4, (0, 0, 0), 'io')])
crystals_pulse(a, [(0, (0, 0, 0)), (0.4, (0, 0, 0)), (T + 0.1, (0.25, 0.3, 0.25), 'backout'), (1.8, (0.22, 0.26, 0.22)), (2.4, (0, 0, 0), 'io')])
tremor(a, 'jaw', 'rotation', (3, 0, 0), T + 0.1, 1.8, hz=8)
heartbeat(a, bpm=90, strength=0.15, t_scale=lambda t: 1 + 2.5 * max(0.0, min(1.0, (t - 0.4) / 0.2)) * (1 if t < 1.8 else max(0.0, 1 - (t - 1.8) / 0.5)))

# ==================================================================== CAST_RAIN: braços ao céu e desce com força (marcas em 0,5 s)
a = Anim('cast_rain', 2.0, False)
sym(a, 'arm', 'rotation', [(0, (0, 0, 0)), (0.5, (170, 0, -20), 'io'), (1.5, (170, 0, -20)), (1.7, (40, 0, -8), 'in'), (2.0, (0, 0, 0), 'io')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.5, (25, 0, 0), 'io'), (1.5, (25, 0, 0)), (2.0, (0, 0, 0), 'io')])
K(a, 'body', 'rotation', [(0, (0, 0, 0)), (0.5, (6, 0, 0), 'io'), (1.5, (6, 0, 0)), (1.7, (-10, 0, 0), 'in'), (2.0, (0, 0, 0), 'io')])
crystals_pulse(a, [(0, (0, 0, 0)), (0.5, (0.2, 0.25, 0.2), 'io'), (1.5, (0.2, 0.25, 0.2)), (2.0, (0, 0, 0), 'io')])
heartbeat(a, bpm=100, strength=0.15, t_scale=lambda t: 1 + 2.0 * min(1.0, max(0.0, (t - 0.3) / 1.0)) * (1 if t < 1.7 else max(0.0, 1 - (t - 1.7) / 0.3)))
shake(a, 1.7, 0.5, 0.25)

# ==================================================================== SHATTER: se encolhe e explode em estilhaços (0,8 s)
a = Anim('shatter', 1.6, False)
T = 0.8
K(a, 'body', 'position', [(0, (0, 0, 0)), (0.7, (0, -2.5, 0), 'io'), (T, (0, 0.5, 0), 'out'), (1.6, (0, 0, 0), 'io')])
K(a, 'body', 'rotation', [(0, (0, 0, 0)), (0.7, (-14, 0, 0), 'io'), (T, (8, 0, 0), 'out'), (1.6, (0, 0, 0), 'io')])
sym(a, 'arm', 'rotation', [(0, (0, 0, 0)), (0.7, (60, 0, 25), 'io'), (T, (20, 0, -80), 'out'), (1.1, (20, 0, -75)), (1.6, (0, 0, 0), 'io')])
sym(a, 'leg', 'rotation', [(0, (0, 0, 0)), (0.7, (8, 0, 0), 'io'), (T, (0, 0, -6), 'out'), (1.6, (0, 0, 0), 'io')])
K(a, 'jaw', 'rotation', [(0, (0, 0, 0)), (T, (-30, 0, 0), 'out'), (1.3, (0, 0, 0), 'io')])
crystals_pulse(a, [(0, (0, 0, 0)), (0.7, (-0.1, -0.1, -0.1), 'io'), (T, (0.35, 0.4, 0.35), 'out'), (1.6, (0, 0, 0), 'io')])
tremor(a, 'body', 'rotation', (1.5, 1.5, 1.5), 0.3, 0.75, hz=12, fade=0.4)
shake(a, T, 0.8, 0.35)
heartbeat(a, bpm=120, strength=0.12, t_scale=lambda t: 1 + 3.0 * math.exp(-((t - T) / 0.15) ** 2))

# ==================================================================== SUMMON: bate a mão no chão (espíritos em 1,1 s)
a = Anim('summon', 2.0, False)
T = 1.1
K(a, 'arm_r', 'rotation', [(0, (0, 0, 0)), (0.8, (150, 0, -10), 'io'), (T, (30, 0, -6), 'in'), (1.5, (30, 0, -6)), (2.0, (0, 0, 0), 'io')])
K(a, 'body', 'rotation', [(0, (0, 0, 0)), (0.8, (6, 0, 0), 'io'), (T, (-22, 0, 0), 'in'), (1.5, (-20, 0, 0)), (2.0, (0, 0, 0), 'io')])
K(a, 'body', 'position', [(0, (0, 0, 0)), (T, (0, -2.5, -1), 'in'), (1.5, (0, -2.2, -1)), (2.0, (0, 0, 0), 'io')])
sym(a, 'leg', 'rotation', [(0, (0, 0, 0)), (T, (14, 0, -4), 'in'), (1.5, (14, 0, -4)), (2.0, (0, 0, 0), 'io')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.8, (10, 0, 0), 'io'), (T, (-10, 0, 0), 'in'), (1.4, (20, 0, 0), 'io'), (2.0, (0, 0, 0), 'io')])
K(a, 'jaw', 'rotation', [(0, (0, 0, 0)), (T, (0, 0, 0)), (1.3, (-30, 0, 0), 'out'), (1.8, (0, 0, 0), 'io')])
crystals_pulse(a, [(0, (0, 0, 0)), (T, (0, 0, 0)), (1.2, (0.25, 0.3, 0.25), 'out'), (2.0, (0, 0, 0), 'io')])
shake(a, T, 0.6, 0.3)

# ==================================================================== EMERGE: sobe do chão, primeiro os braços
a = Anim('emerge', 3.0, False)
K(a, 'root', 'position', [(0, (0, -46, 0)), (0.6, (0, -34, 0), 'out'), (2.2, (0, -3, 0), 'io'), (2.6, (0, 0.5, 0), 'out'), (3.0, (0, 0, 0), 'io')])
tremor(a, 'root', 'position', (0.3, 0, 0.3), 0.0, 2.3, hz=10, fade=0.3)
sym(a, 'arm', 'rotation', [(0, (170, 0, -15)), (0.6, (165, 0, -20), 'out'), (1.6, (100, 0, -25), 'io'), (2.4, (10, 0, -5), 'io'), (3.0, (0, 0, 0), 'io')])
K(a, 'head', 'rotation', [(0, (-20, 0, 0)), (2.2, (10, 0, 0), 'io'), (2.6, (25, 0, 0), 'out'), (3.0, (0, 0, 0), 'io')])
K(a, 'jaw', 'rotation', [(0, (0, 0, 0)), (2.2, (0, 0, 0)), (2.5, (-35, 0, 0), 'out'), (2.9, (0, 0, 0), 'io')])
crystals_pulse(a, [(0, (-0.2, -0.3, -0.2)), (2.2, (0, 0, 0), 'io'), (2.5, (0.2, 0.25, 0.2), 'out'), (3.0, (0, 0, 0), 'io')])
shake(a, 2.5, 0.6, 0.3)
heartbeat(a, bpm=70, strength=0.12, t_scale=lambda t: 0.4 + 0.6 * min(1.0, t / 2.4))

# ==================================================================== DEATH: cambaleia e tomba de lado como os mobs vanilla; o núcleo apaga
a = Anim('death', 3.0, False)
K(a, 'body', 'rotation', [(0, (0, 0, 0)), (0.3, (10, 0, 6), 'out'), (0.9, (-6, 0, -8), 'io'), (1.6, (-4, 0, 0), 'io')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.3, (16, 0, 0), 'out'), (0.9, (-8, 0, -10), 'io'), (1.6, (-10, 0, 0), 'io')])
K(a, 'jaw', 'rotation', [(0, (0, 0, 0)), (0.3, (-25, 0, 0), 'out'), (1.6, (-14, 0, 0), 'io')])
K(a, 'arm_l', 'rotation', [(0, (0, 0, 0)), (0.3, (-20, 0, 30), 'out'), (0.9, (10, 0, 20), 'io'), (1.6, (20, 0, 10), 'io')])
K(a, 'arm_r', 'rotation', [(0, (0, 0, 0)), (0.3, (-20, 0, -30), 'out'), (0.9, (40, 0, -10), 'io'), (1.6, (90, 0, 0), 'in')])
K(a, 'leg_r', 'rotation', [(0, (0, 0, 0)), (0.6, (-14, 0, 0), 'io'), (0.9, (6, 0, 0), 'io'), (1.6, (10, 0, 0))])
K(a, 'leg_l', 'rotation', [(0, (0, 0, 0)), (0.6, (10, 0, 0), 'io'), (0.9, (-6, 0, 0), 'io'), (1.6, (-12, 0, 0))])
K(a, 'root', 'rotation', [(0, (0, 0, 0)), (0.9, (0, 0, -6), 'io'), (1.6, (0, 0, 90), 'in'), (1.75, (0, 0, 84), 'out'), (1.95, (0, 0, 90), 'io'), (3.0, (0, 0, 90))])
K(a, 'root', 'position', [(0, (0, 0, 0)), (0.9, (0, 0, 0)), (1.6, (0, 12.5, 0), 'in'), (1.75, (0, 13, 0), 'out'), (1.95, (0, 12.5, 0), 'io'), (3.0, (0, 12.5, 0))])
shake(a, 1.6, 0.9, 0.35)
def core_death(t):
    if t < 1.6: return max(0.3, 1.0 - t * 0.35)
    return 0.05
a.add('core', 'scale', lambda t: [core_death(wrapt(a, t)) - 1] * 3)
crystals_pulse(a, [(0, (0, 0, 0)), (3.0, (-0.15, -0.2, -0.15), 'io')])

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
