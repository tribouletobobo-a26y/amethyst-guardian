# Motor de animação (o mesmo do Colosso), usado aqui para a Foice de Ametista.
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
    a.add('scythe_socket', 'rotation', fn_amp(4.0, 9))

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



# =============================================================================== FOICE DE AMETISTA: animações próprias
# Ossos: root, shaft, pommel, ring_1..3, head, blade, blade_tip, spine, gem, orbit, shard_1..3 (coordenadas do item, px).
# Anéis giram em Y; a órbita gira os estilhaços em volta da cabeça; a gema flutua e gira; a lâmina flexiona em X.
SC_ = 0.75
def rings(a, keys):
    """[(t, voltas, curva)] — anel 1 e 3 num sentido, anel 2 no outro"""
    K(a, 'ring_1', 'rotation', [(t, (0, 360 * v, 0), *e) for t, v, *e in keys])
    K(a, 'ring_2', 'rotation', [(t, (0, -360 * v * 1.5, 0), *e) for t, v, *e in keys])
    K(a, 'ring_3', 'rotation', [(t, (0, 360 * v * 2, 0), *e) for t, v, *e in keys])
def orbit(a, keys): K(a, 'orbit', 'rotation', [(t, (0, 360 * v, 0), *e) for t, v, *e in keys])
def gem_spin(a, turns): K(a, 'gem', 'rotation', [(0, (0, 0, 0), 'linear'), (a.length, (0, 360 * turns, 0), 'linear')])
def gem_scale(a, keys): K(a, 'gem', 'scale', [(t, (v, v, v), *e) for t, v, *e in keys])
def flash(a, bone, times, amp=0.3, dur=0.35):
    def fn(t):
        t = wrapt(a, t); v = 0.0
        for t0 in times:
            if t0 <= t <= t0 + dur: v = max(v, math.exp(-((t - t0) / (dur * 0.35)) ** 2))
        return [v * amp, v * amp, v * amp]
    a.add(bone, 'scale', fn)
def bob(a, bone, amp, period_div=1, phase=0.0):
    a.add(bone, 'position', lambda t: [0, amp * math.sin(2 * math.pi * (wrapt(a, t) / a.length * period_div) + phase), 0])
def ring_float(a, amp=0.35):
    for i, n in enumerate(('ring_1', 'ring_2', 'ring_3')): bob(a, n, amp, 1 if a.loop else 2, i * 2.1)
def shards_breathe(a, amp=0.5):
    for i in range(3): bob(a, 'shard_%d' % (i + 1), amp, 2 if a.loop else 3, i * 2.0)

# ---------------------------------------------------------------- idle: anéis girando devagar, gema flutuando, estilhaços em órbita
a = Anim('idle', 4.0, True)
rings(a, [(0, 0, 'linear'), (4.0, 1, 'linear')]); orbit(a, [(0, 0, 'linear'), (4.0, 1, 'linear')]); gem_spin(a, 1)
bob(a, 'gem', 0.5); ring_float(a); shards_breathe(a)
gem_scale(a, [(0, 0), (1.0, 0.12, 'sine'), (2.0, 0, 'sine'), (3.0, 0.12, 'sine'), (4.0, 0, 'sine')])
noise(a, 'blade_tip', 'rotation', (1.2, 0, 0), 0.8)

# ---------------------------------------------------------------- swing: a lâmina recua e chicoteia (jogador atacando / Gancho do Colosso)
a = Anim('swing', 0.7, False)
K(a, 'blade', 'rotation', [(0, (0, 0, 0)), (0.12, (10, 0, 0), 'io'), (0.22, (-14, 0, 0), 'expoout'), (0.45, (4, 0, 0), 'io'), (0.7, (0, 0, 0), 'io')])
K(a, 'blade_tip', 'rotation', [(0, (0, 0, 0)), (0.14, (14, 0, 0), 'io'), (0.26, (-18, 0, 0), 'expoout'), (0.5, (6, 0, 0), 'io'), (0.7, (0, 0, 0), 'io')])
rings(a, [(0, 0), (0.22, 0.6, 'expoout'), (0.7, 0.8, 'out')]); orbit(a, [(0, 0), (0.22, 0.5, 'expoout'), (0.7, 0.7, 'out')])
flash(a, 'blade', [0.22], 0.12, 0.3); flash(a, 'gem', [0.22], 0.4, 0.3)

# ---------------------------------------------------------------- spin (Redemoinho / habilidade do jogador): a lâmina se abre, anéis disparam
a = Anim('spin', 2.0, False)
K(a, 'blade', 'rotation', [(0, (0, 0, 0)), (0.4, (-12, 0, 0), 'backout'), (1.45, (-12, 0, 0)), (1.7, (6, 0, 0), 'io'), (2.0, (0, 0, 0), 'io')])
K(a, 'blade', 'scale', [(0, (0, 0, 0)), (0.4, (0.1, 0.15, 0.15), 'backout'), (1.45, (0.1, 0.15, 0.15)), (2.0, (0, 0, 0), 'io')])
K(a, 'blade_tip', 'rotation', [(0, (0, 0, 0)), (0.4, (-16, 0, 0), 'backout'), (1.45, (-16, 0, 0)), (1.7, (10, 0, 0), 'io'), (2.0, (0, 0, 0), 'io')])
rings(a, [(0, 0), (0.4, 0.5, 'in'), (1.45, 6, 'linear'), (2.0, 6.6, 'out')]); orbit(a, [(0, 0), (0.4, 0.3), (1.45, 5, 'linear'), (2.0, 5.4, 'out')])
for i in range(3):                                                   # estilhaços se afastam (raio maior) durante o giro
    a_ = math.radians(90 + i * 120)
    K(a, 'shard_%d' % (i + 1), 'position', [(0, (0, 0, 0)), (0.4, (math.cos(a_) * 3, 1, math.sin(a_) * 3), 'backout'), (1.45, (math.cos(a_) * 3, 1, math.sin(a_) * 3)), (2.0, (0, 0, 0), 'io')])
gem_scale(a, [(0, 0), (0.4, 0.35, 'backout'), (1.45, 0.3), (1.65, -0.2, 'io'), (2.0, 0, 'io')]); gem_spin(a, 4)
flash(a, 'blade', [0.65, 1.15], 0.1, 0.3)
tremor(a, 'head', 'rotation', (1.2, 0, 1.2), 1.45, 1.9, hz=8, fade=0.2)  # “tontura” da foice também

# ---------------------------------------------------------------- charge (Investida): a lâmina se estica para a frente como uma lança, energia acumulando
a = Anim('charge', 2.2, False)
K(a, 'blade', 'rotation', [(0, (0, 0, 0)), (0.5, (22, 0, 0), 'io'), (1.4, (22, 0, 0)), (1.6, (-10, 0, 0), 'out'), (2.2, (0, 0, 0), 'io')])
K(a, 'blade_tip', 'rotation', [(0, (0, 0, 0)), (0.5, (18, 0, 0), 'io'), (1.4, (18, 0, 0)), (1.6, (-14, 0, 0), 'out'), (2.2, (0, 0, 0), 'io')])
K(a, 'spine', 'rotation', [(0, (0, 0, 0)), (0.5, (20, 0, 0), 'io'), (1.4, (20, 0, 0)), (2.2, (0, 0, 0), 'io')])
for i, n in enumerate(('ring_1', 'ring_2', 'ring_3')):              # anéis sobem e se juntam na cabeça
    K(a, n, 'position', [(0, (0, 0, 0)), (0.6, (0, (3 - i) * 2.5, 0), 'backout'), (1.4, (0, (3 - i) * 2.5, 0)), (1.7, (0, 0, 0), 'out'), (2.2, (0, 0, 0))])
rings(a, [(0, 0), (0.6, 1, 'in'), (1.4, 7, 'linear'), (2.2, 7.5, 'out')]); orbit(a, [(0, 0), (1.4, 4, 'in'), (2.2, 4.5, 'out')])
gem_scale(a, [(0, 0), (0.6, 0.3), (1.4, 0.5, 'in'), (1.55, 0.7, 'out'), (2.2, 0, 'io')]); gem_spin(a, 5)
tremor(a, 'head', 'rotation', (1.5, 1.5, 1.5), 0.6, 1.4, hz=12, fade=0.1)

# ---------------------------------------------------------------- slam (Salto Esmagador): estilhaços se juntam na lâmina e explodem na queda
a = Anim('slam', 2.4, False)
T = 1.35
K(a, 'blade', 'rotation', [(0, (0, 0, 0)), (0.9, (14, 0, 0), 'io'), (T, (-16, 0, 0), 'expoin'), (1.7, (4, 0, 0), 'io'), (2.4, (0, 0, 0), 'io')])
K(a, 'blade_tip', 'rotation', [(0, (0, 0, 0)), (0.9, (10, 0, 0), 'io'), (T, (-22, 0, 0), 'expoin'), (1.7, (8, 0, 0), 'io'), (2.4, (0, 0, 0), 'io')])
K(a, 'orbit', 'scale', [(0, (0, 0, 0)), (0.9, (-0.6, -0.6, -0.6), 'io'), (T, (-0.6, -0.6, -0.6)), (T + 0.15, (0.6, 0.6, 0.6), 'expoout'), (2.4, (0, 0, 0), 'io')])
orbit(a, [(0, 0), (T, 4, 'in'), (2.4, 4.5, 'out')]); rings(a, [(0, 0), (T, 3, 'in'), (2.4, 3.5, 'out')])
gem_scale(a, [(0, 0), (1.2, 0.25), (T + 0.05, 0.8, 'expoout'), (2.4, 0, 'io')]); gem_spin(a, 3)
flash(a, 'blade', [T], 0.15, 0.4)
tremor(a, 'root', 'rotation', (2, 0, 2), T, T + 0.5, hz=14, fade=0.4)

# ---------------------------------------------------------------- cast (Trilha de Espinhos): a gema sobe girando, os anéis se separam e despencam no golpe
a = Anim('cast', 1.8, False)
T = 0.7
K(a, 'gem', 'position', [(0, (0, 0, 0)), (0.5, (0, 4, 0), 'backout'), (T, (0, -0.5, 0), 'expoin'), (1.25, (0, 0, 0)), (1.8, (0, 0, 0))])
for i, n in enumerate(('ring_1', 'ring_2', 'ring_3')):
    K(a, n, 'position', [(0, (0, 0, 0)), (0.5, (0, 2 + i * 2.5, 0), 'backout'), (T + i * 0.04, (0, -2 - i * 0.5, 0), 'expoin'), (1.0, (0, 0.5, 0), 'out'), (1.8, (0, 0, 0), 'io')])
rings(a, [(0, 0), (0.5, 2, 'in'), (T, 3, 'out'), (1.8, 3.5, 'out')]); gem_spin(a, 3)
gem_scale(a, [(0, 0), (0.5, 0.4, 'backout'), (T + 0.05, 0.9, 'expoout'), (1.25, 0.3), (1.8, 0, 'io')])
K(a, 'blade', 'rotation', [(0, (0, 0, 0)), (0.5, (8, 0, 0), 'io'), (T, (-10, 0, 0), 'expoin'), (1.8, (0, 0, 0), 'io')])
tremor(a, 'head', 'rotation', (1.5, 0, 1.5), T, 1.25, hz=10, fade=0.15)
flash(a, 'blade', [T], 0.12, 0.5)

# ---------------------------------------------------------------- roar: ressoa com as batidas no peito, depois vibra inteira
a = Anim('roar', 3.0, False)
for t0 in (0.4, 0.7, 1.0): flash(a, 'gem', [t0], 0.35, 0.2)
K(a, 'ring_1', 'scale', [(0, (0, 0, 0)), (1.3, (0.35, 0, 0.35), 'backout'), (2.5, (0.3, 0, 0.3)), (3.0, (0, 0, 0), 'io')])
K(a, 'ring_2', 'scale', [(0, (0, 0, 0)), (1.35, (0.45, 0, 0.45), 'backout'), (2.5, (0.4, 0, 0.4)), (3.0, (0, 0, 0), 'io')])
K(a, 'ring_3', 'scale', [(0, (0, 0, 0)), (1.4, (0.35, 0, 0.35), 'backout'), (2.5, (0.3, 0, 0.3)), (3.0, (0, 0, 0), 'io')])
rings(a, [(0, 0), (1.3, 1), (2.5, 8, 'linear'), (3.0, 8.5, 'out')]); orbit(a, [(0, 0), (1.3, 1), (2.5, 6, 'linear'), (3.0, 6.4, 'out')])
gem_scale(a, [(0, 0), (1.3, 0.6, 'backout'), (2.5, 0.5), (3.0, 0, 'io')]); gem_spin(a, 4)
tremor(a, 'head', 'rotation', (2.5, 2, 2.5), 1.3, 2.5, hz=16, fade=0.3)
tremor(a, 'blade_tip', 'rotation', (4, 0, 0), 1.3, 2.5, hz=11, fade=0.3, seed=3)

# ---------------------------------------------------------------- summon: os estilhaços sobem como espíritos e voltam
a = Anim('summon', 2.2, False)
T = 1.0
for i in range(3):
    K(a, 'shard_%d' % (i + 1), 'position', [(0, (0, 0, 0)), (T, (0, 0, 0)), (T + 0.25 + i * 0.08, (0, 7 + i * 2, 0), 'expoout'), (1.7, (0, 8 + i * 2, 0)), (2.2, (0, 0, 0), 'io')])
    K(a, 'shard_%d' % (i + 1), 'scale', [(0, (0, 0, 0)), (T, (0, 0, 0)), (T + 0.25, (0.6, 0.6, 0.6), 'expoout'), (1.7, (0.4, 0.4, 0.4)), (2.2, (0, 0, 0), 'io')])
orbit(a, [(0, 0), (T, 1, 'in'), (1.7, 4, 'linear'), (2.2, 4.5, 'out')]); rings(a, [(0, 0), (T, 2, 'in'), (2.2, 4, 'out')])
gem_scale(a, [(0, 0), (0.75, 0.3), (T + 0.05, 0.8, 'expoout'), (2.2, 0, 'io')]); gem_spin(a, 2)

# ---------------------------------------------------------------- emerge: a foice se monta sozinha (peças voam até o lugar)
a = Anim('emerge', 3.0, False)
for i, n in enumerate(('ring_1', 'ring_2', 'ring_3')):
    K(a, n, 'position', [(0, (6 - i * 6, -10 - i * 3, 4)), (1.2 + i * 0.2, (3 - i * 3, -4, 2), 'io'), (2.1 + i * 0.08, (0, 0, 0), 'backout'), (3.0, (0, 0, 0))])
rings(a, [(0, 0), (2.3, 6, 'out'), (3.0, 6.5, 'out')])
K(a, 'blade', 'position', [(0, (0, 6, 10)), (1.6, (0, 3, 4), 'io'), (2.3, (0, 0, 0), 'backout'), (3.0, (0, 0, 0))])
K(a, 'blade', 'rotation', [(0, (60, 0, 30)), (1.6, (25, 0, 10), 'io'), (2.3, (0, 0, 0), 'backout'), (3.0, (0, 0, 0))])
K(a, 'spine', 'scale', [(0, (-1, -1, -1)), (2.0, (-1, -1, -1)), (2.4, (0, 0, 0), 'backout'), (3.0, (0, 0, 0))])
K(a, 'gem', 'position', [(0, (0, 12, 0)), (2.2, (0, 3, 0), 'io'), (2.55, (0, 0, 0), 'backout'), (3.0, (0, 0, 0))])
gem_scale(a, [(0, -0.6), (2.4, 0), (2.6, 0.7, 'expoout'), (3.0, 0, 'io')]); gem_spin(a, 4)
K(a, 'orbit', 'scale', [(0, (-1, -1, -1)), (2.5, (-1, -1, -1)), (2.8, (0.2, 0.2, 0.2), 'backout'), (3.0, (0, 0, 0))])
orbit(a, [(0, 0), (3.0, 2, 'out')])

# ---------------------------------------------------------------- death: a gema apaga, os anéis escorregam até o pomo, a lâmina pende
a = Anim('death', 3.0, False)
for i, n in enumerate(('ring_1', 'ring_2', 'ring_3')):
    K(a, n, 'position', [(0, (0, 0, 0)), (0.6 + i * 0.25, (0, 0, 0)), (1.2 + i * 0.25, (0, -(i * 8 + 14), 0), 'in'), (1.35 + i * 0.25, (0, -(i * 8 + 13), 0), 'out'), (1.5 + i * 0.25, (0, -(i * 8 + 14), 0), 'in'), (3.0, (0, -(i * 8 + 14), 0))])
rings(a, [(0, 0), (1.0, 0.8, 'out'), (3.0, 1.0, 'out')])
K(a, 'blade', 'rotation', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (1.6, (-20, 0, 8), 'in'), (1.75, (-15, 0, 6), 'out'), (3.0, (-24, 0, 8), 'io')])
K(a, 'blade_tip', 'rotation', [(0, (0, 0, 0)), (1.6, (-14, 0, 0), 'in'), (3.0, (-18, 0, 0))])
gem_scale(a, [(0, 0), (0.2, 0.4, 'out'), (1.5, -0.3), (2.2, -0.5), (2.35, -0.2), (3.0, -0.9, 'in')])
K(a, 'gem', 'position', [(0, (0, 0, 0)), (1.5, (0, 0, 0)), (3.0, (0, -1.5, 0), 'in')])
K(a, 'orbit', 'scale', [(0, (0, 0, 0)), (0.6, (0, 0, 0)), (1.6, (-1, -1, -1), 'in'), (3.0, (-1, -1, -1))])
for i in range(3):
    K(a, 'shard_%d' % (i + 1), 'position', [(0, (0, 0, 0)), (0.5 + i * 0.2, (0, 0, 0)), (1.5 + i * 0.2, (0, -14, 0), 'in'), (3.0, (0, -14, 0))])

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
