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

# ==================================================================== RECURSOS DE TERROR
# Movimento "errado" assusta: inclinações lentas de cabeça que voltam num estalo, travadas (quadros parados),
# espasmos, dedos que se mexem sozinhos, cabeça travada no alvo enquanto o corpo balança.

def twitch(a, bone, ch, t, vec, t_in=0.035, t_out=0.2, ease_out='out'):
    """espasmo: chega ao deslocamento quase instantaneamente e volta"""
    K(a, bone, ch, [(0, (0, 0, 0)), (max(0.0, t - 0.001), (0, 0, 0), 'hold'), (t + t_in, vec, 'expoout'), (t + t_in + t_out, (0, 0, 0), ease_out)])

def glitch(a, bone, ch, t0, t1, amp, hz=7.0, seed=0):
    """travadas: valores aleatórios que mudam em degraus (sem interpolação), como quadros faltando"""
    rnd = random.Random(seed)
    steps = [(t0 + i / hz, [rnd.uniform(-1, 1) * amp[k] for k in range(3)]) for i in range(int((t1 - t0) * hz) + 1)]
    def fn(t):
        tt = wrapt(a, t)
        if tt < t0 or tt > t1: return [0, 0, 0]
        i = min(len(steps) - 1, int((tt - t0) * hz))
        return steps[i][1]
    a.add(bone, ch, fn)

def claws(a, side, keys):
    """os 3 dedos de uma mão com a mesma curva, mas defasados (o último chega depois)"""
    for i in range(3):
        d = i * 0.035
        K(a, f'claw_{side}_{i}', 'rotation', [(t + (d if t > 0 else 0), v, *r) for t, v, *r in keys])

def claws_both(a, keys):
    claws(a, 'r', keys)
    claws(a, 'l', [(t, (v[0], -v[1], -v[2]), *r) for t, v, *r in keys])

def finger_wave(a, side, t0, period=0.9, amp=26, cycles=2, seed=0):
    """dedos tamborilando um depois do outro"""
    for i in range(3):
        keys = [(0, (0, 0, 0))]
        for c in range(cycles):
            ts = t0 + c * period + i * 0.12
            keys += [(ts, (0, 0, 0), 'hold'), (ts + 0.1, (amp, 0, 0), 'out'), (ts + 0.3, (0, 0, 0), 'io')]
        K(a, f'claw_{side}_{i}', 'rotation', keys)

def claw_secondary(a, gain=1.0):
    for s in ('r', 'l'):
        for i in range(3):
            hv = (lambda s=s: (lambda t: a.value('hand_' + s, 'rotation', t)[0] + a.value('fore_' + s, 'rotation', t)[0] + a.value('arm_' + s, 'rotation', t)[0]))()
            spring(a, f'claw_{s}_{i}', 'rotation', 0, hv, -0.04 * gain * (1 + i * 0.25), k=130 - i * 15, damp=7, limit=30)

def ribs_breathe(a, inhale_t, exhale_t, depth=0.05):
    K(a, 'chest', 'scale', [(0, (0, 0, 0)), (inhale_t, (depth, depth * 0.4, depth * 1.4), 'sine'), (exhale_t, (0, 0, 0), 'sine')] + ([(a.length, (0, 0, 0))] if a.loop else []))

# ==================================================================== IDLE: respira com chiado, fareja, inclina a cabeça e volta num estalo
a = Anim('idle', 6.0, True)
ribs_breathe(a, 2.2, 5.0, 0.06)
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (2.2, (4, 0, 0), 'sine'), (5.0, (-2, 0, 0), 'sine'), (6.0, (0, 0, 0), 'sine')])
K(a, 'jaw', 'rotation', [(0, (0, 0, 0)), (2.0, (4, 0, 0), 'sine'), (2.6, (-12, 0, 0), 'out'), (4.8, (-8, 0, 0), 'sine'), (6.0, (0, 0, 0), 'sine')])
tremor(a, 'jaw', 'rotation', (2.2, 0, 0.8), 2.6, 4.6, hz=14, fade=0.4)             # expira chiando
noise(a, 'neck', 'rotation', (3, 5, 2), 0.5, seed=1)                                 # fareja
noise(a, 'waist', 'rotation', (0.6, 2.0, 1.2), 0.4)
# inclina a cabeça devagar até um ângulo estranho... e volta num estalo
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (1.6, (0, 0, 0), 'hold'), (3.0, (-6, 8, 38), 'sine'), (3.9, (-8, 10, 42), 'sine'), (3.97, (0, 0, -4), 'expoout'), (4.3, (0, 0, 0), 'out')])
twitch(a, 'head', 'rotation', 5.2, (6, -9, 4), 0.03, 0.15)
twitch(a, 'neck', 'rotation', 5.2, (-5, 4, 0), 0.04, 0.25)
finger_wave(a, 'r', 0.6, 0.8, 30, 2); finger_wave(a, 'l', 3.4, 0.7, 24, 1)
for s in 'rl':
    K(a, f'claw_{s}_1', 'rotation', [(0, (0, 0, 0)), (4.6, (0, 0, 0), 'hold'), (4.64, (-20, 0, 0), 'expoout'), (4.9, (0, 0, 0), 'out')]) if s == 'l' else None
sym(a, 'arm', 'rotation', [(0, (0, 0, 0)), (2.2, (0, 0, -2), 'sine'), (5.0, (0, 0, 1), 'sine'), (6.0, (0, 0, 0), 'sine')])
noise(a, 'hand_r', 'rotation', (4, 0, 3), 0.7, seed=3); noise(a, 'hand_l', 'rotation', (4, 0, 3), 0.6, seed=4)
K(a, 'root', 'position', [(0, (0, 0, 0)), (2.2, (0, 0.3, 0), 'sine'), (5.0, (0, -0.3, 0), 'sine'), (6.0, (0, 0, 0), 'sine')])
heartbeat(a, bpm=36, strength=0.24)
auto_secondary(a, head=0.4)
claw_secondary(a)

# ==================================================================== STARE: para e encara (cabeça torta, boca abrindo, espasmos)
a = Anim('stare', 5.0, False)
K(a, 'neck', 'rotation', [(0, (0, 0, 0)), (1.2, (10, 0, 0), 'io'), (3.6, (14, 0, 0)), (4.6, (0, 0, 0), 'io')])                     # estica o pescoço na sua direção
K(a, 'neck', 'position', [(0, (0, 0, 0)), (1.2, (0, 0, -1.5), 'io'), (3.6, (0, 0, -2)), (4.6, (0, 0, 0), 'io')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.4, (0, 0, 0), 'hold'), (2.6, (-4, 6, 78), 'sine'), (3.5, (-6, 8, 84), 'sine'), (3.56, (2, 0, -6), 'expoout'), (3.9, (0, 0, 0), 'out')])
K(a, 'jaw', 'rotation', [(0, (0, 0, 0)), (0.8, (0, 0, 0), 'hold'), (2.8, (-48, 0, 0), 'sine'), (3.5, (-52, 0, 0)), (3.56, (4, 0, 0), 'expoout'), (3.8, (0, 0, 0), 'out')])   # e fecha de uma vez
glitch(a, 'head', 'rotation', 2.7, 3.45, (3, 3, 4), hz=9, seed=7)
twitch(a, 'chest', 'rotation', 1.4, (-4, 3, 2), 0.03, 0.2); twitch(a, 'chest', 'rotation', 2.1, (3, -4, -2), 0.03, 0.2)
claws_both(a, [(0, (0, 0, 0)), (1.0, (-18, 0, 6), 'io'), (3.5, (-22, 0, 8)), (3.6, (30, 0, 0), 'expoout'), (4.4, (0, 0, 0), 'io')])   # dedos abrem... e fecham
ribs_breathe(a, 1.5, 3.5, 0.07)
K(a, 'root', 'position', [(0, (0, 0, 0)), (1.2, (0, -0.8, -0.8), 'io'), (3.6, (0, -1, -1)), (4.6, (0, 0, 0), 'io')])
heartbeat(a, bpm=30, strength=0.18, t_scale=lambda t: 1 + 1.8 * math.exp(-((t - 3.56) / 0.12) ** 2))
auto_secondary(a, head=0.2)
claw_secondary(a)

# ==================================================================== WALK: espreita (curvado, cabeça travada no alvo, manca de leve)
a = Anim('walk', 2.2, True)
gait(a, stride=20, knee=34, lean=-8, bob=1.4, arm=9, twist=6, heavy=1.4, phase_lag=0.1)
K(a, 'leg_r', 'rotation', [(0, (0, 0, 0)), (0.55, (-4, 0, 0), 'sine'), (1.1, (0, 0, 0), 'sine')])            # manca: passada direita mais curta
K(a, 'neck', 'rotation', [(0, (6, 0, 0))])
K(a, 'head', 'rotation', [(0, (4, 0, 0))])
K(a, 'jaw', 'rotation', [(0, (-6, 0, 0))])
sym(a, 'hand', 'rotation', [(0, (-10, 0, 0))])
claws_both(a, [(0, (-14, 0, 0))])                                                                              # garras arrastando
glitch(a, 'head', 'rotation', 1.5, 1.62, (5, 7, 4), hz=12, seed=3)                                             # tique
noise(a, 'head', 'rotation', (1.0, 1.5, 1.0), 1.2)
heartbeat(a, bpm=60, strength=0.2)
auto_secondary(a, head=1.6, ears=1.3, spikes=1.3)                                                               # cabeça estabilizada = predador
claw_secondary(a, 1.4)

# ==================================================================== RUN: fúria — corre de quatro apoiando nas mãos
a = Anim('run', 0.8, True)
L = a.length; w = 2 * math.pi / L
K(a, 'chest', 'rotation', [(0, (-38, 0, 0))])
K(a, 'neck', 'rotation', [(0, (22, 0, 0))]); K(a, 'head', 'rotation', [(0, (24, 0, 0))]); K(a, 'jaw', 'rotation', [(0, (-26, 0, 0))])
a.add('chest', 'rotation', lambda t: [8 * math.sin(w * t), 0, 3 * math.sin(w * t + 1)])
a.add('waist', 'rotation', lambda t: [-10 + 6 * math.sin(w * t + math.pi), 0, 0])
a.add('root', 'position', lambda t: [0, -3.0 + 1.8 * math.sin(w * t * 2 - 0.4), -1.0])
for s, ph in (('r', 0.0), ('l', 0.35)):                                                                       # braços puxam o chão (galope)
    a.add('arm_' + s, 'rotation', (lambda ph=ph: lambda t: [55 + 48 * math.cos(w * t + ph), 0, 0])())
    a.add('fore_' + s, 'rotation', (lambda ph=ph: lambda t: [-20 + 30 * max(0.0, math.sin(w * t + ph)), 0, 0])())
    a.add('hand_' + s, 'rotation', (lambda ph=ph: lambda t: [-30 - 25 * math.cos(w * t + ph), 0, 0])())
for s, ph in (('r', math.pi), ('l', math.pi + 0.35)):
    a.add('leg_' + s, 'rotation', (lambda ph=ph: lambda t: [10 + 38 * math.cos(w * t + ph), 0, 0])())
    a.add('shin_' + s, 'rotation', (lambda ph=ph: lambda t: [-10 - 40 * max(0.0, math.sin(w * t + ph)), 0, 0])())
    a.add('foot_' + s, 'rotation', (lambda ph=ph: lambda t: [12 * math.sin(w * t + ph), 0, 0])())
claws_both(a, [(0, (-25, 0, 0))])
heartbeat(a, bpm=150, strength=0.25)
auto_secondary(a, head=1.2, ears=1.6, spikes=1.8, hands=0.6)
claw_secondary(a, 0.8)

# ==================================================================== ATTACK_SLAM: empina, abre as garras e esmaga mordendo (impacto 0,72 s)
a = Anim('attack_slam', 1.7, False)
T = 0.72
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.1, (-8, 0, 0), 'out'), (0.48, (42, 0, 0), 'io'), (T, (-30, 0, 0), 'expoin'), (1.05, (-26, 0, 0)), (1.45, (4, 0, 0), 'backout'), (1.7, (0, 0, 0), 'sine')])
K(a, 'waist', 'rotation', [(0, (0, 0, 0)), (0.48, (14, 0, 0), 'io'), (T, (-10, 0, 0), 'expoin'), (1.7, (0, 0, 0), 'io')])
K(a, 'root', 'position', [(0, (0, 0, 0)), (0.1, (0, -1.4, 0), 'out'), (0.48, (0, 2.2, 1), 'io'), (T, (0, -3.4, -2.5), 'expoin'), (1.05, (0, -3, -2.5)), (1.7, (0, 0, 0), 'io')])
sym(a, 'arm', 'rotation', [(0, (0, 0, 0)), (0.1, (-20, 0, -10), 'out'), (0.48, (120, 0, -55), 'io'), (T, (40, 0, -8), 'expoin'), (1.05, (34, 0, -6)), (1.5, (-6, 0, 0), 'backout'), (1.7, (0, 0, 0), 'sine')])
sym(a, 'fore', 'rotation', [(0, (0, 0, 0)), (0.48, (40, 0, 0), 'io'), (T, (-6, 0, 0), 'expoin'), (1.7, (0, 0, 0), 'io')])
sym(a, 'hand', 'rotation', [(0, (0, 0, 0)), (0.48, (-40, 0, 0), 'io'), (T, (30, 0, 0), 'expoin'), (1.7, (0, 0, 0), 'io')])
claws_both(a, [(0, (0, 0, 0)), (0.48, (-40, 0, 14), 'io'), (T - 0.05, (-35, 0, 10)), (T + 0.03, (40, 0, 0), 'expoout'), (1.4, (0, 0, 0), 'io')])   # garras abertas, cravam no impacto
K(a, 'neck', 'rotation', [(0, (0, 0, 0)), (0.48, (-26, 0, 0), 'io'), (T, (20, 0, 0), 'expoin'), (1.1, (14, 0, 0)), (1.7, (0, 0, 0), 'io')])
K(a, 'neck', 'position', [(0, (0, 0, 0)), (T, (0, 0, -2.5), 'expoin'), (1.1, (0, 0, -2)), (1.7, (0, 0, 0), 'io')])                                      # bote com a cabeça
K(a, 'jaw', 'rotation', [(0, (0, 0, 0)), (0.48, (-55, 0, 0), 'io'), (T - 0.03, (-60, 0, 0)), (T + 0.04, (6, 0, 0), 'expoout'), (1.0, (-10, 0, 0), 'io'), (1.7, (0, 0, 0), 'io')])   # mordida
tremor(a, 'jaw', 'rotation', (4, 0, 2), 0.3, 0.68, hz=12)
sym(a, 'leg', 'rotation', [(0, (0, 0, 0)), (0.1, (10, 0, 0), 'out'), (0.48, (-14, 0, -4), 'io'), (T, (30, 0, -8), 'expoin'), (1.05, (28, 0, -8)), (1.7, (0, 0, 0), 'io')])
sym(a, 'shin', 'rotation', [(0, (0, 0, 0)), (0.1, (-14, 0, 0), 'out'), (0.48, (10, 0, 0), 'io'), (T, (-40, 0, 0), 'expoin'), (1.05, (-36, 0, 0)), (1.7, (0, 0, 0), 'io')])
shake(a, T, 1.8, 0.45)
heartbeat(a, bpm=110, strength=0.2, t_scale=lambda t: 1 + 2.8 * math.exp(-((t - T) / 0.12) ** 2))
auto_secondary(a, spikes=1.8, ears=1.5, head=0.4)
claw_secondary(a)

# ==================================================================== ATTACK_SWIPE: rasga com as garras e dá o bote (impacto 0,45 s)
a = Anim('attack_swipe', 1.2, False)
T = 0.45
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.3, (6, 34, 6), 'io'), (T, (-14, -36, -8), 'expoin'), (0.62, (-16, -48, -8), 'out'), (0.98, (2, 4, 0), 'backout'), (1.2, (0, 0, 0), 'sine')])
K(a, 'waist', 'rotation', [(0, (0, 0, 0)), (0.3, (0, 14, 0), 'io'), (T, (0, -20, 0), 'expoin'), (1.2, (0, 0, 0), 'io')])
K(a, 'neck', 'rotation', [(0, (0, 0, 0)), (0.2, (0, -24, 0), 'out'), (T, (16, 20, 0), 'expoin'), (0.7, (14, 26, 0), 'out'), (1.2, (0, 0, 0), 'io')])
K(a, 'neck', 'position', [(0, (0, 0, 0)), (T, (0, 0, -2.2), 'expoin'), (0.75, (0, 0, -2)), (1.2, (0, 0, 0), 'io')])
K(a, 'jaw', 'rotation', [(0, (0, 0, 0)), (0.3, (-50, 0, 0), 'io'), (T + 0.02, (4, 0, 0), 'expoout'), (0.9, (-8, 0, 0), 'io'), (1.2, (0, 0, 0))])
K(a, 'arm_r', 'rotation', [(0, (0, 0, 0)), (0.3, (30, 0, -100), 'io'), (T, (80, 0, -10), 'expoin'), (0.62, (72, 0, 34), 'out'), (0.95, (-8, 0, 4), 'backout'), (1.2, (0, 0, 0), 'sine')])
K(a, 'fore_r', 'rotation', [(0, (0, 0, 0)), (0.3, (40, 0, 0), 'io'), (T, (4, 0, 0), 'expoin'), (1.2, (0, 0, 0), 'io')])
K(a, 'hand_r', 'rotation', [(0, (0, 0, 0)), (0.3, (-34, 0, 24), 'io'), (T, (24, 0, -30), 'expoin'), (0.9, (0, 0, 0), 'out')])
claws(a, 'r', [(0, (0, 0, 0)), (0.3, (-40, 0, 16), 'io'), (T - 0.02, (-30, 0, 12)), (T + 0.08, (55, 0, 0), 'expoout'), (1.0, (0, 0, 0), 'io')])   # abre, rasga, agarra
K(a, 'arm_l', 'rotation', [(0, (0, 0, 0)), (0.3, (-30, 0, 24), 'io'), (T, (24, 0, 12), 'in'), (1.2, (0, 0, 0), 'io')])
K(a, 'leg_l', 'rotation', [(0, (0, 0, 0)), (0.3, (-8, 0, 0), 'io'), (T, (26, 0, 0), 'out'), (0.8, (22, 0, 0)), (1.2, (0, 0, 0), 'io')])
K(a, 'shin_l', 'rotation', [(0, (0, 0, 0)), (0.32, (-32, 0, 0), 'out'), (T, (-12, 0, 0), 'in'), (1.2, (0, 0, 0), 'io')])
K(a, 'root', 'position', [(0, (0, 0, 0)), (0.3, (0, -1, 1), 'io'), (T, (0, -1.8, -2), 'in'), (0.75, (0, -1.5, -2)), (1.2, (0, 0, 0), 'io')])
shake(a, T, 0.9, 0.3)
heartbeat(a, bpm=110, strength=0.2, t_scale=lambda t: 1 + 1.8 * math.exp(-((t - T) / 0.1) ** 2))
auto_secondary(a, spikes=1.6, ears=1.6, head=0.4)
claw_secondary(a)

# ==================================================================== HIT: espasmo violento e volta devagar o olhar
a = Anim('hit', 0.9, False)
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.035, (14, -28, 22), 'expoout'), (0.25, (10, -24, 18), 'out'), (0.9, (0, 0, 0), 'sine')])   # volta lentamente encarando
K(a, 'neck', 'rotation', [(0, (0, 0, 0)), (0.04, (12, -10, 8), 'expoout'), (0.9, (0, 0, 0), 'sine')])
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.05, (10, 8, -6), 'expoout'), (0.6, (0, 0, 0), 'elastic')])
K(a, 'jaw', 'rotation', [(0, (0, 0, 0)), (0.05, (-34, 0, 0), 'expoout'), (0.3, (-28, 0, 0)), (0.36, (2, 0, 0), 'expoout'), (0.6, (0, 0, 0), 'out')])
claws_both(a, [(0, (0, 0, 0)), (0.05, (-35, 0, 10), 'expoout'), (0.5, (0, 0, 0), 'elastic')])
glitch(a, 'head', 'rotation', 0.3, 0.55, (3, 4, 3), hz=12, seed=11)
heartbeat(a, bpm=200, strength=0.1, t_scale=lambda t: 1 + 3 * math.exp(-((t - 0.05) / 0.08) ** 2))
auto_secondary(a, spikes=1.8, ears=1.8, head=0.0)
claw_secondary(a)

# ==================================================================== ROAR: grito desencaixado (onda em 0,5 s)
a = Anim('roar', 2.8, False)
T = 0.5
K(a, 'root', 'position', [(0, (0, 0, 0)), (0.42, (0, -1.8, 1), 'io'), (T, (0, 1.2, -0.6), 'expoout'), (2.0, (0, 0.8, -0.4)), (2.5, (0, -0.3, 0), 'io'), (2.8, (0, 0, 0))])
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.42, (-14, 0, 0), 'io'), (T + 0.06, (30, 0, 0), 'backout'), (2.0, (26, 0, 0)), (2.5, (-4, 0, 0), 'io'), (2.8, (0, 0, 0), 'sine')])
K(a, 'chest', 'scale', [(0, (0, 0, 0)), (0.42, (-0.04, 0, -0.05), 'io'), (T + 0.06, (0.12, 0.04, 0.16), 'backout'), (2.0, (0.1, 0.03, 0.14)), (2.5, (0, 0, 0), 'io')])   # costelas se abrem
K(a, 'neck', 'rotation', [(0, (0, 0, 0)), (0.42, (-30, 0, 0), 'io'), (T + 0.08, (34, 0, 0), 'backout'), (2.0, (28, 0, 0)), (2.5, (-10, 0, 0), 'io'), (2.8, (0, 0, 0), 'sine')])
K(a, 'neck', 'position', [(0, (0, 0, 0)), (T + 0.08, (0, 0.5, -3), 'backout'), (2.0, (0, 0.5, -2.6)), (2.6, (0, 0, 0), 'io')])
K(a, 'jaw', 'rotation', [(0, (0, 0, 0)), (0.42, (-8, 0, 0), 'io'), (T + 0.05, (-78, 0, 0), 'expoout'), (2.0, (-74, 0, 0)), (2.06, (6, 0, 0), 'expoout'), (2.3, (0, 0, 0), 'out')])   # desencaixa... e fecha num estalo
tremor(a, 'jaw', 'rotation', (7, 0, 4), T + 0.1, 2.0, hz=10)
tremor(a, 'head', 'rotation', (4, 6, 5), T + 0.1, 2.0, hz=14, seed=5)
glitch(a, 'head', 'rotation', 0.9, 1.9, (4, 8, 10), hz=6, seed=21)
tremor(a, 'chest', 'rotation', (2, 1.5, 1.5), T, 2.0, hz=12, seed=6)
sym(a, 'arm', 'rotation', [(0, (0, 0, 0)), (0.42, (20, 0, 16), 'io'), (T + 0.1, (40, 0, -88), 'backout'), (2.0, (44, 0, -84)), (2.5, (-6, 0, 4), 'io'), (2.8, (0, 0, 0), 'sine')])
sym(a, 'fore', 'rotation', [(0, (0, 0, 0)), (0.42, (60, 0, 0), 'io'), (T + 0.12, (30, 0, 0), 'backout'), (2.8, (0, 0, 0), 'io')])
sym(a, 'hand', 'rotation', [(0, (0, 0, 0)), (T + 0.1, (-40, 0, -20), 'backout'), (2.0, (-36, 0, -18)), (2.8, (0, 0, 0), 'io')])
claws_both(a, [(0, (0, 0, 0)), (0.42, (40, 0, 0), 'io'), (T + 0.1, (-50, 0, 22), 'backout'), (2.0, (-46, 0, 20)), (2.6, (0, 0, 0), 'io')])   # dedos esticados e tremendo
tremor(a, 'claw_r_0', 'rotation', (8, 0, 4), T, 2.0, hz=11, seed=1); tremor(a, 'claw_l_2', 'rotation', (8, 0, 4), T, 2.0, hz=11, seed=2)
for g, sc in (('c', 0.42), ('r', 0.36), ('l', 0.38)):
    K(a, 'spikes_' + g, 'scale', [(0, (0, 0, 0)), (0.42, (-0.1, -0.12, -0.1), 'io'), (T + 0.06, (sc, sc + 0.08, sc), 'backout2'), (2.0, (sc - 0.04, sc, sc - 0.04)), (2.6, (0, 0, 0), 'elastic')])
sym(a, 'ear', 'rotation', [(0, (0, 0, 0)), (0.42, (0, 0, 16), 'io'), (T + 0.06, (0, 0, -40), 'backout'), (2.0, (0, 0, -36)), (2.6, (0, 0, 0), 'elastic')])
sym(a, 'leg', 'rotation', [(0, (0, 0, 0)), (0.42, (16, 0, -4), 'io'), (T + 0.1, (-6, 0, -10), 'out'), (2.0, (-6, 0, -10)), (2.8, (0, 0, 0), 'io')])
sym(a, 'shin', 'rotation', [(0, (0, 0, 0)), (0.42, (-26, 0, 0), 'io'), (T + 0.1, (6, 0, 0), 'out'), (2.8, (0, 0, 0))])
twitch(a, 'head', 'rotation', 2.35, (0, 14, 26), 0.04, 0.4, 'sine')
heartbeat(a, bpm=120, strength=0.3, t_scale=lambda t: 0.5 if t < 0.42 else (1 + 3.4 * max(0.0, min(1.0, (t - 0.42) / 0.1)) * (1 if t < 2.0 else max(0.0, 1 - (t - 2.0) / 0.5))))
auto_secondary(a, spikes=1.2, ears=0.6, head=0.0)
claw_secondary(a, 0.6)

# ==================================================================== CAST_RAIN: empina, garras para o céu, convulsiona (marcas em 0,5 s)
a = Anim('cast_rain', 2.2, False)
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.15, (-8, 0, 0), 'out'), (0.55, (46, 0, 0), 'backout'), (1.55, (48, 0, 0)), (1.78, (-20, 0, 0), 'expoin'), (2.2, (0, 0, 0), 'backout')])
K(a, 'waist', 'rotation', [(0, (0, 0, 0)), (0.55, (12, 0, 0), 'io'), (1.55, (12, 0, 0)), (1.78, (-6, 0, 0), 'expoin'), (2.2, (0, 0, 0), 'io')])
sym(a, 'arm', 'rotation', [(0, (0, 0, 0)), (0.15, (-25, 0, -10), 'out'), (0.55, (150, 0, -34), 'backout'), (1.55, (146, 0, -30)), (1.78, (60, 0, -10), 'expoin'), (2.2, (0, 0, 0), 'io')])
sym(a, 'hand', 'rotation', [(0, (0, 0, 0)), (0.55, (-44, 0, -12), 'out'), (1.55, (-48, 0, -14)), (1.78, (30, 0, 0), 'expoin'), (2.2, (0, 0, 0), 'io')])
claws_both(a, [(0, (0, 0, 0)), (0.55, (-55, 0, 24), 'backout'), (1.55, (-50, 0, 22)), (1.78, (45, 0, 0), 'expoin'), (2.2, (0, 0, 0), 'io')])
K(a, 'neck', 'rotation', [(0, (0, 0, 0)), (0.35, (0, 0, 0), 'hold'), (0.75, (40, 0, 0), 'out'), (1.55, (42, 0, 0)), (1.85, (-10, 0, 0), 'in'), (2.2, (0, 0, 0), 'io')])
K(a, 'jaw', 'rotation', [(0, (0, 0, 0)), (0.7, (-66, 0, 0), 'out'), (1.55, (-62, 0, 0)), (1.6, (4, 0, 0), 'expoout'), (2.2, (0, 0, 0), 'io')])
tremor(a, 'chest', 'rotation', (3, 2, 3), 0.6, 1.55, hz=9, fade=0.3, seed=3)                     # convulsões
glitch(a, 'head', 'rotation', 0.8, 1.5, (5, 6, 8), hz=7, seed=4)
tremor(a, 'arm_r', 'rotation', (3, 3, 3), 0.55, 1.55, hz=10, seed=2); tremor(a, 'arm_l', 'rotation', (3, 3, 3), 0.55, 1.55, hz=10, seed=3)
K(a, 'root', 'position', [(0, (0, 0, 0)), (0.15, (0, -1, 0), 'out'), (0.55, (0, 2.0, 1), 'io'), (1.55, (0, 1.8, 1)), (1.78, (0, -1.6, -1.5), 'expoin'), (2.2, (0, 0, 0), 'io')])
shake(a, 1.78, 1.0, 0.3)
heartbeat(a, bpm=130, strength=0.25, t_scale=lambda t: 1 + 3.0 * min(1.0, max(0.0, (t - 0.3) / 1.2)) * (1 if t < 1.78 else max(0.0, 1 - (t - 1.78) / 0.3)))
auto_secondary(a, head=0.3)
claw_secondary(a, 0.6)

# ==================================================================== SHATTER: se encolhe convulsionando e explode (0,8 s)
a = Anim('shatter', 1.9, False)
T = 0.8
K(a, 'root', 'position', [(0, (0, 0, 0)), (0.7, (0, -5.5, 0), 'io'), (T, (0, 1.6, 0), 'expoout'), (1.0, (0, 0.6, 0), 'out'), (1.9, (0, 0, 0), 'elastic')])
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.7, (-30, 0, 0), 'io'), (T, (36, 0, 0), 'expoout'), (1.9, (0, 0, 0), 'elastic')])
K(a, 'chest', 'scale', [(0, (0, 0, 0)), (0.7, (-0.06, 0, -0.08), 'io'), (T, (0.16, 0.05, 0.2), 'expoout'), (1.9, (0, 0, 0), 'elastic')])
K(a, 'neck', 'rotation', [(0, (0, 0, 0)), (0.7, (-34, 0, 0), 'io'), (T, (40, 0, 0), 'expoout'), (1.9, (0, 0, 0), 'elastic')])
K(a, 'jaw', 'rotation', [(0, (0, 0, 0)), (0.7, (0, 0, 0)), (T, (-80, 0, 0), 'expoout'), (1.35, (-60, 0, 0)), (1.42, (4, 0, 0), 'expoout'), (1.9, (0, 0, 0), 'out')])
sym(a, 'arm', 'rotation', [(0, (0, 0, 0)), (0.7, (86, 0, 44), 'io'), (T, (40, 0, -108), 'expoout'), (1.1, (34, 0, -100)), (1.9, (0, 0, 0), 'elastic')])
sym(a, 'fore', 'rotation', [(0, (0, 0, 0)), (0.7, (80, 0, 0), 'io'), (T, (0, 0, 0), 'expoout'), (1.9, (0, 0, 0))])
claws_both(a, [(0, (0, 0, 0)), (0.7, (50, 0, 0), 'io'), (T, (-60, 0, 26), 'expoout'), (1.9, (0, 0, 0), 'elastic')])
sym(a, 'leg', 'rotation', [(0, (0, 0, 0)), (0.7, (42, 0, -8), 'io'), (T, (-8, 0, -12), 'expoout'), (1.9, (0, 0, 0), 'elastic')])
sym(a, 'shin', 'rotation', [(0, (0, 0, 0)), (0.7, (-66, 0, 0), 'io'), (T, (6, 0, 0), 'expoout'), (1.9, (0, 0, 0))])
tremor(a, 'root', 'position', (0.5, 0.2, 0.5), 0.15, 0.76, hz=18, fade=0.55)
tremor(a, 'chest', 'rotation', (3, 3, 3), 0.15, 0.76, hz=16, fade=0.55, seed=4)
glitch(a, 'head', 'rotation', 0.3, 0.75, (6, 8, 10), hz=10, seed=5)
for g, sc in (('c', 0.55), ('r', 0.5), ('l', 0.52)):
    K(a, 'spikes_' + g, 'scale', [(0, (0, 0, 0)), (0.7, (-0.18, -0.22, -0.18), 'io'), (T, (sc, sc + 0.12, sc), 'expoout'), (1.9, (0, 0, 0), 'elastic')])
shake(a, T, 2.0, 0.5)
heartbeat(a, bpm=170, strength=0.25, t_scale=lambda t: (1 - 0.6 * min(1.0, t / 0.7)) if t < T else 1 + 3.6 * math.exp(-((t - T) / 0.18) ** 2))
auto_secondary(a, spikes=1.4, ears=1.6, head=0.0)
claw_secondary(a, 0.6)

# ==================================================================== SUMMON: crava as garras no chão e "chama" (espíritos em 1,1 s)
a = Anim('summon', 2.4, False)
T = 1.1
K(a, 'root', 'position', [(0, (0, 0, 0)), (0.6, (0, -6, 1), 'io'), (0.95, (0, -5.4, 1), 'sine'), (T, (0, -7, 1), 'expoin'), (1.5, (0, -6.4, 1)), (2.1, (0, 0.4, 0), 'io'), (2.4, (0, 0, 0), 'sine')])
sym(a, 'leg', 'rotation', [(0, (0, 0, 0)), (0.6, (58, 0, -10), 'io'), (1.6, (58, 0, -10)), (2.2, (0, 0, 0), 'io')])
sym(a, 'shin', 'rotation', [(0, (0, 0, 0)), (0.6, (-80, 0, 0), 'io'), (1.6, (-80, 0, 0)), (2.2, (0, 0, 0), 'io')])
sym(a, 'foot', 'rotation', [(0, (0, 0, 0)), (0.6, (26, 0, 0), 'io'), (1.6, (26, 0, 0)), (2.2, (0, 0, 0), 'io')])
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.6, (-30, 0, 0), 'io'), (T, (-38, 0, 0), 'expoin'), (1.35, (-10, 0, 0), 'backout'), (2.4, (0, 0, 0), 'io')])
sym(a, 'arm', 'rotation', [(0, (0, 0, 0)), (0.6, (60, 0, -14), 'io'), (0.95, (56, 0, -14), 'sine'), (T, (48, 0, -12), 'expoin'), (1.35, (110, 0, -40), 'backout'), (1.7, (100, 0, -36)), (2.3, (0, 0, 0), 'io')])
sym(a, 'hand', 'rotation', [(0, (0, 0, 0)), (0.6, (-50, 0, 0), 'io'), (T, (-60, 0, 0), 'expoin'), (1.35, (-20, 0, 0), 'out'), (2.3, (0, 0, 0), 'io')])
claws_both(a, [(0, (0, 0, 0)), (0.6, (-30, 0, 12), 'io'), (T, (40, 0, 0), 'expoin'), (1.35, (-50, 0, 20), 'backout'), (2.3, (0, 0, 0), 'io')])   # crava e arranca
K(a, 'neck', 'rotation', [(0, (0, 0, 0)), (0.6, (-24, 0, 0), 'io'), (T, (-30, 0, 0), 'in'), (1.3, (36, 0, 0), 'backout'), (1.9, (20, 0, 0)), (2.4, (0, 0, 0), 'io')])
K(a, 'jaw', 'rotation', [(0, (0, 0, 0)), (0.6, (-10, 0, 0), 'io'), (T, (-10, 0, 0)), (1.25, (-70, 0, 0), 'expoout'), (1.8, (-60, 0, 0)), (2.2, (0, 0, 0), 'io')])
tremor(a, 'jaw', 'rotation', (4, 0, 2), 0.6, 1.05, hz=13)                         # murmura
tremor(a, 'jaw', 'rotation', (6, 0, 3), 1.25, 1.8, hz=10, seed=3)
glitch(a, 'head', 'rotation', 0.65, 1.05, (3, 4, 5), hz=8, seed=9)
for g in 'crl': K(a, 'spikes_' + g, 'scale', [(0, (0, 0, 0)), (T, (0, 0, 0), 'hold'), (1.18, (0.34, 0.4, 0.34), 'backout2'), (2.2, (0, 0, 0), 'elastic')])
shake(a, T, 1.2, 0.35)
heartbeat(a, bpm=100, strength=0.22, t_scale=lambda t: 1 + 2.8 * math.exp(-((t - T) / 0.2) ** 2))
auto_secondary(a, head=0.3)
claw_secondary(a, 0.6)

# ==================================================================== EMERGE: as garras rompem o chão e ele se arrasta para fora, aos trancos
a = Anim('emerge', 3.4, False)
K(a, 'root', 'position', [(0, (0, -54, 0)), (0.5, (0, -40, 0), 'out'), (0.95, (0, -38, 0), 'sine'), (1.25, (0, -30, -1), 'expoout'), (1.55, (0, -28, -1)),
                          (1.85, (0, -18, -1), 'expoout'), (2.15, (0, -16, -1)), (2.5, (0, -4, -1), 'expoout'), (2.8, (0, 0.6, 0), 'backout'), (3.4, (0, 0, 0), 'sine')])
K(a, 'root', 'rotation', [(0, (-30, 0, 0)), (1.25, (-34, 0, 8), 'expoout'), (1.85, (-28, 0, -10), 'expoout'), (2.5, (-10, 0, 4), 'expoout'), (2.8, (2, 0, 0), 'backout'), (3.4, (0, 0, 0), 'sine')])
tremor(a, 'root', 'position', (0.5, 0.2, 0.5), 0.0, 2.5, hz=12, fade=0.3)
sym(a, 'arm', 'rotation', [(0, (178, 0, -12)), (0.5, (170, 0, -24), 'out'), (0.95, (100, 0, -30), 'backin'), (1.55, (80, 0, -28), 'io'), (2.15, (60, 0, -20), 'io'), (2.6, (-6, 0, -4), 'io'), (3.4, (0, 0, 0), 'io')])
sym(a, 'hand', 'rotation', [(0, (-30, 0, 0)), (0.95, (-70, 0, 0), 'backin'), (2.15, (-60, 0, 0)), (2.6, (0, 0, 0), 'io')])
claws_both(a, [(0, (-50, 0, 20)), (0.9, (-50, 0, 20)), (1.0, (50, 0, 0), 'expoout'), (2.2, (45, 0, 0)), (2.6, (0, 0, 0), 'io')])   # rompe e agarra o chão
K(a, 'leg_r', 'rotation', [(0, (40, 0, 0)), (2.1, (55, 0, 0), 'io'), (2.4, (70, 0, 0), 'out'), (2.8, (0, 0, 0), 'io')])
K(a, 'shin_r', 'rotation', [(0, (-60, 0, 0)), (2.1, (-70, 0, 0), 'io'), (2.4, (-88, 0, 0), 'out'), (2.8, (0, 0, 0), 'io')])
K(a, 'neck', 'rotation', [(0, (-30, 0, 0)), (1.9, (-10, 0, 0), 'io'), (2.8, (26, 0, 0), 'backout'), (3.4, (0, 0, 0), 'io')])
# a cabeça vem por último, girando em ângulos errados, e "encaixa" no lugar com um estalo
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (1.25, (10, 20, -70), 'expoout'), (1.85, (-6, -10, 60), 'expoout'), (2.5, (4, 6, -40), 'expoout'), (2.9, (0, 4, -36), 'sine'), (2.95, (0, 0, 4), 'expoout'), (3.2, (0, 0, 0), 'out')])
K(a, 'jaw', 'rotation', [(0, (0, 0, 0)), (2.4, (0, 0, 0), 'hold'), (2.65, (-70, 0, 0), 'expoout'), (2.92, (-60, 0, 0)), (2.96, (4, 0, 0), 'expoout'), (3.2, (0, 0, 0), 'out')])
tremor(a, 'jaw', 'rotation', (6, 0, 3), 2.65, 2.92, hz=10)
glitch(a, 'chest', 'rotation', 0.95, 2.5, (4, 4, 5), hz=5, seed=12)
for g in 'crl': K(a, 'spikes_' + g, 'scale', [(0, (-0.3, -0.4, -0.3)), (2.5, (-0.1, -0.1, -0.1), 'io'), (2.7, (0.28, 0.34, 0.28), 'backout2'), (3.4, (0, 0, 0), 'elastic')])
shake(a, 2.7, 1.4, 0.4)
heartbeat(a, bpm=90, strength=0.22, t_scale=lambda t: 0.3 + 0.7 * min(1.0, t / 2.5) + 2.2 * math.exp(-((t - 2.7) / 0.15) ** 2))
auto_secondary(a, head=0.0)
claw_secondary(a, 0.5)

# ==================================================================== DEATH: convulsões, desaba e os dedos ainda se mexem
a = Anim('death', 4.0, False)
K(a, 'chest', 'rotation', [(0, (0, 0, 0)), (0.1, (26, 10, -8), 'expoout'), (0.6, (12, -8, 10), 'io'), (1.0, (-8, 0, -8), 'io'), (1.6, (-26, 0, 4), 'io'),
                           (2.1, (-22, 0, 6), 'sine'), (2.85, (-34, 0, 2), 'in'), (4.0, (-36, 0, 0), 'out')])
K(a, 'neck', 'rotation', [(0, (0, 0, 0)), (0.1, (36, 0, 0), 'expoout'), (1.0, (-6, 0, 6), 'io'), (2.1, (-24, 0, 10), 'io'), (2.85, (-10, 0, 0), 'in'), (3.1, (-14, 0, 18), 'out'), (4.0, (-12, 0, 22), 'sine')])
K(a, 'head', 'rotation', [(0, (0, 0, 0)), (0.1, (0, 20, 30), 'expoout'), (0.5, (0, -10, -20), 'expoout'), (1.6, (0, 6, 30), 'io'), (3.1, (0, 10, 50), 'out'), (4.0, (0, 10, 54))])
K(a, 'jaw', 'rotation', [(0, (0, 0, 0)), (0.1, (-70, 0, 0), 'expoout'), (0.9, (-40, 0, 0), 'io'), (2.1, (-24, 0, 0)), (3.1, (-46, 0, 0), 'io'), (4.0, (-44, 0, 0))])
tremor(a, 'jaw', 'rotation', (8, 0, 4), 0.15, 1.2, hz=11)
glitch(a, 'head', 'rotation', 0.2, 1.5, (8, 12, 14), hz=6, seed=31)                     # convulsões
glitch(a, 'chest', 'rotation', 0.3, 1.5, (5, 5, 6), hz=5, seed=32)
K(a, 'root', 'position', [(0, (0, 0, 0)), (0.6, (0.6, -0.8, 2.0), 'io'), (1.0, (-0.4, -0.4, 3.2), 'io'), (1.6, (0, -8, 3.2), 'in'), (1.72, (0, -7.2, 3.2), 'out'),
                          (2.1, (0, -7.8, 3.2), 'sine'), (2.55, (0, -8, 3.0), 'sine'), (2.9, (0, -1.6, 2.0), 'expoin'), (3.05, (0, -0.6, 2.0), 'out'), (3.25, (0, -1.4, 2.0), 'io'), (4.0, (0, -1.2, 2.0), 'out')])
K(a, 'leg_l', 'rotation', [(0, (0, 0, 0)), (0.6, (-24, 0, 0), 'io'), (1.0, (-4, 0, 0), 'io'), (1.6, (72, 0, 0), 'in'), (4.0, (72, 0, 0))])
K(a, 'shin_l', 'rotation', [(0, (0, 0, 0)), (0.45, (-30, 0, 0), 'out'), (1.0, (-6, 0, 0), 'io'), (1.6, (-84, 0, 0), 'in'), (4.0, (-84, 0, 0))])
K(a, 'leg_r', 'rotation', [(0, (0, 0, 0)), (0.6, (6, 0, 0), 'io'), (1.0, (-20, 0, 0), 'io'), (1.6, (70, 0, 0), 'in'), (4.0, (70, 0, 0))])
K(a, 'shin_r', 'rotation', [(0, (0, 0, 0)), (0.85, (-28, 0, 0), 'out'), (1.6, (-82, 0, 0), 'in'), (4.0, (-82, 0, 0))])
K(a, 'arm_l', 'rotation', [(0, (0, 0, 0)), (0.15, (-30, 0, 46), 'expoout'), (1.0, (10, 0, 20), 'io'), (1.6, (-5, 0, 8), 'io'), (2.85, (20, 0, 10), 'in'), (3.1, (130, 0, 22), 'out'), (4.0, (130, 0, 22))])
K(a, 'arm_r', 'rotation', [(0, (0, 0, 0)), (0.15, (-34, 0, -50), 'expoout'), (1.0, (6, 0, -18), 'io'), (1.65, (60, 0, -10), 'io'), (2.1, (56, 0, -10)), (2.6, (62, 0, -10)),
                           (2.85, (20, 0, -12), 'in'), (3.1, (128, 0, -20), 'out'), (4.0, (128, 0, -20))])
K(a, 'hand_r', 'rotation', [(0, (0, 0, 0)), (1.65, (-55, 0, 0), 'io'), (2.6, (-58, 0, 0)), (2.85, (10, 0, 0), 'in'), (4.0, (0, 0, 0))])
claws(a, 'r', [(0, (0, 0, 0)), (1.65, (40, 0, 0), 'io'), (2.6, (44, 0, 0)), (2.85, (-10, 0, 0), 'in'), (4.0, (-10, 0, 0))])
tremor(a, 'arm_r', 'rotation', (4, 1, 3), 1.7, 2.75, hz=9, fade=0.3)
K(a, 'root', 'rotation', [(0, (0, 0, 0)), (1.6, (0, 0, 0)), (2.55, (-6, 0, 0), 'sine'), (2.9, (-80, 0, 3), 'expoin'), (3.05, (-74, 0, 3), 'out'), (3.25, (-79, 0, 3), 'io'), (4.0, (-78, 0, 3), 'out')])
shake(a, 2.9, 2.0, 0.5)
# depois de cair: os dedos ainda se mexem... e param
twitch(a, 'claw_l_0', 'rotation', 3.35, (-40, 0, 0), 0.05, 0.25); twitch(a, 'claw_l_1', 'rotation', 3.42, (-36, 0, 0), 0.05, 0.25)
twitch(a, 'claw_l_2', 'rotation', 3.5, (-30, 0, 0), 0.05, 0.3); twitch(a, 'claw_r_1', 'rotation', 3.7, (-20, 0, 0), 0.05, 0.25)
twitch(a, 'head', 'rotation', 3.6, (0, 0, -8), 0.04, 0.3)
for g, rx in (('c', -10), ('r', -18), ('l', -14)):
    K(a, 'spikes_' + g, 'rotation', [(0, (0, 0, 0)), (2.9, (0, 0, 0)), (3.35, (rx, 0, 0), 'backout'), (4.0, (rx, 0, 0))])
    K(a, 'spikes_' + g, 'scale', [(0, (0, 0, 0)), (2.0, (-0.08, -0.08, -0.08), 'io'), (4.0, (-0.22, -0.24, -0.22), 'io')])
sym(a, 'ear', 'rotation', [(0, (0, 0, 0)), (1.6, (0, 0, 20), 'io'), (3.1, (0, 0, 34), 'in'), (4.0, (0, 0, 32), 'elastic')])
def core_death(t):
    if t < 0.15: return 1.0 + 4 * t
    if t < 2.9: return max(0.25, (1.6 - (t - 0.15) * 0.45)) * (0.7 + 0.3 * math.sin(t * 37) * math.sin(t * 13))
    if t < 3.1: return 1.8 * (1 - (t - 2.9) / 0.2) + 0.05
    return 0.05
a.add('core', 'scale', lambda t: [core_death(wrapt(a, t)) - 1] * 3)
auto_secondary(a, head=0.0)
claw_secondary(a, 0.5)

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
