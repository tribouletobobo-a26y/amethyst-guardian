# Guardião de Geodo v4 (1.9.4): formato idêntico à referência do autor, em ametista, com o martelo. (v3 = 1.9.3)
# Guardião de Geodo v3 (1.9.3): cavaleiro de pedra baixo e largo, de armadura de ametista com frisos de ouro em espiral
# (grega), chifres de calcita e um olho de cristal aceso no visor — no estilo da referência do autor. No lugar da marreta:
# um ESCUDO-TORRE DE GEODO no braço esquerdo (aro de basalto, anel de calcita, miolo de ametista com cristais) e uma
# MANOPLA DE CRISTAL no punho direito. Diferente do Colosso (gigante de ardósia com foice): é atarracado e defensivo.
# Espaço de design = Blockbench (frente -Z, pés em y=0, direita em x<0). Convenções em motor.py.
import math, random
import numpy as np
from scipy.optimize import minimize
from motor import Modelo, Anim, P, hx, ramp, pal, pintar_cristal, pintar_calcita, pintar_pedra, R, M

LADOS = ((-1, 'r'), (1, 'l'))
def x0(s, x, w): return x - w if s < 0 else x
PLACA = pal('17111f', '201829', '2b2136', '372a45', '443455', '524066', '614c78', '725a8c')   # pedra-ametista escura
CINZA = pal('2c2636', '3b3348', '4b4259', '5b516b', '6c617d', '7d728f', '8f84a1', 'a297b3')   # placas claras (cinza da referência, puxado para ametista)
OURO = P['ouro']

# ---------------------------------------------------------------- pintores (densidade 2)
def _base(f, v0=3.2):
    for y in range(f.h):
        for x in range(f.w):
            v = v0 + f.luz + f.forma(x, y) + f.ruido(x, y, 0.55, 0.45)
            f.S(x, y, ramp(PLACA, v))

def _moldura(f, m, esp=None):
    """friso de ouro a m pixels da borda, com sombra embaixo e brilho em cima"""
    d = esp or getattr(f, 'd', 1)
    for y in range(f.h):
        for x in range(f.w):
            b = min(x, y, f.w - 1 - x, f.h - 1 - y)
            if m <= b < m + d:
                f.S(x, y, ramp(OURO, 3.6 + (0.8 if y < f.h / 2 else -0.4) + f.ruido(x, y, 0.4, 0.4)))
            elif b == m + d and y > f.h / 2:
                f.S(x, y, ramp(PLACA, 1))

def _espiral(f, x0, y0, x1, y1, passo=2):
    """espiral quadrada de ouro (a 'grega' da referência) dentro do retângulo [x0,x1]x[y0,y1] em unidades de densidade"""
    d = getattr(f, 'd', 1)
    def px(x, y, v):
        for yy in range(d):
            for xx in range(d):
                X, Y = int(x * d + xx), int(y * d + yy)
                if 0 <= X < f.w and 0 <= Y < f.h: f.S(X, Y, ramp(OURO, v if yy == 0 else v - 0.9))
    x, y = x0, y0; l, t, r, b = x0, y0, x1, y1; lado = 0
    while l <= r and t <= b:
        if lado == 0:
            for x in range(l, r + 1): px(x, t, 4.3)
            t += passo
        elif lado == 1:
            for y in range(t - passo, b + 1): px(r, y, 3.8)
            r -= passo
        elif lado == 2:
            for x in range(r + passo, l - 1, -1): px(x, b, 3.4)
            b -= passo
        else:
            for y in range(b + passo, t - 1, -1): px(l, y, 3.8)
            l += passo
        lado = (lado + 1) % 4

def _grega(f, cx, cy, n):
    _espiral(f, cx - 1 - n, cy - 1 - n, cx + 1 + n, cy + 1 + n)

def placa(f):
    _base(f); d = getattr(f, 'd', 1)
    if f.w >= 8 * d and f.h >= 8 * d: _moldura(f, d)
    rng = random.Random(f.k)
    for _ in range(f.w * f.h // (60 * d * d)):                       # arranhões e veios de cristal
        x, y = rng.randrange(f.w), rng.randrange(f.h)
        for _ in range(rng.randint(2, 5) * d):
            f.S(x, y, ramp(P['ametista'], 3.5 + rng.random()), 90); x += rng.choice((-1, 1)); y += rng.choice((0, 1))

def placa_ouro(f):
    """placa com moldura de ouro e a espiral grega no meio"""
    _base(f, 3.0); d = getattr(f, 'd', 1); W, H = f.w // d, f.h // d
    if W >= 4 and H >= 4:
        _moldura(f, 0, 1)
        if W >= 7 and H >= 7: _espiral(f, 2, 2, W - 3, H - 3)
        elif W >= 5 and H >= 5: _espiral(f, 2, 2, W - 3, H - 3, passo=2)
    else:
        for x in range(f.w): f.S(x, 0, ramp(OURO, 4))

def peito(f):
    """peitoral: moldura dupla de ouro, gregas nos cantos e o encaixe do núcleo no meio"""
    _base(f, 3.3); d = getattr(f, 'd', 1); _moldura(f, d)
    W_ = f.w // d
    _espiral(f, 2, 2, 6, 6); _espiral(f, W_ - 7, 2, W_ - 3, 6)
    cx, cy = f.w / 2, f.h * 0.5
    for y in range(f.h):
        for x in range(f.w):
            r = max(abs(x + 0.5 - cx), abs(y + 0.5 - cy)) / d
            if 2.2 < r < 3.0: f.S(x, y, ramp(OURO, 3.8))
            elif r <= 2.2: f.S(x, y, ramp(PLACA, 0.5))
    for x in range(int(f.w * 0.2), int(f.w * 0.8)):                   # cinto de ouro do peito
        for y in range(f.h - 2 * d, f.h - d): f.S(x, y, ramp(OURO, 3))

def visor(f):
    """frente do elmo: viseira em T escura e o olho de cristal aceso no meio"""
    _base(f, 3.1); d = getattr(f, 'd', 1)
    W, H = f.w, f.h
    for x in range(W): f.S(x, H - 1, ramp(OURO, 3.4)); f.S(x, 0, ramp(OURO, 4))
    for y in range(H): f.S(0, y, ramp(OURO, 3.6)); f.S(W - 1, y, ramp(OURO, 3.6))
    for y in range(H):
        for x in range(W):
            fenda = (H * 0.38 <= y < H * 0.52 and W * 0.12 <= x < W * 0.88) or (W * 0.42 <= x < W * 0.58 and H * 0.38 <= y < H * 0.85)
            if fenda: f.S(x, y, hx('0e0814'))
    cx, cy = W / 2, H * 0.45
    for y in range(H):
        for x in range(W):
            r = math.hypot(x + 0.5 - cx, y + 0.5 - cy) / d
            if r < 1.6: f.S(x, y, P['olho'][3] if r < 0.7 else P['olho'][1], 255)
            elif r < 2.4 and (H * 0.38 <= y < H * 0.52): f.S(x, y, P['olho'][0], 160)
    for x in range(int(W * 0.25), int(W * 0.75)):                      # friso de ouro na testa
        f.S(x, int(H * 0.2), ramp(OURO, 4))

def _base_cinza(f):
    for y in range(f.h):
        for x in range(f.w):
            v = 3.4 + f.luz + f.forma(x, y) + f.ruido(x, y, 0.55, 0.45)
            f.S(x, y, ramp(CINZA, v))

def cinza(f):
    _base_cinza(f); d = getattr(f, 'd', 1)
    for x in range(f.w): f.S(x, 0, ramp(CINZA, 6.5))

def cinza_ouro(f):
    """placa clara com moldura de ouro e grega (ombreiras, braços)"""
    _base_cinza(f); d = getattr(f, 'd', 1); W, H = f.w // d, f.h // d
    if W >= 4 and H >= 4:
        _moldura(f, 0, 1)
        if W >= 5 and H >= 5: _espiral(f, 2, 2, W - 3, H - 3)
    else:
        for x in range(f.w): f.S(x, 0, ramp(OURO, 4))

def peito2(f):
    """peitoral da referência: moldura de ouro, duas gregas grandes e uma faixa escura no meio"""
    _base(f, 3.2); d = getattr(f, 'd', 1); W, H = f.w // d, f.h // d
    _moldura(f, d)
    m = W // 2
    _espiral(f, 2, 2, m - 2, H - 3); _espiral(f, m + 1, 2, W - 3, H - 3)
    for y in range(2 * d, f.h - 2 * d):
        for x in range((m - 1) * d, (m + 1) * d): f.S(x, y, ramp(PLACA, 1.2))

def fivela(f):
    _base(f, 2.6); d = getattr(f, 'd', 1); W, H = f.w // d, f.h // d
    _moldura(f, 0, d)
    if W >= 5 and H >= 5: _espiral(f, 2, 2, W - 3, H - 3)

def martelo(f):
    """face da cabeça do martelo: aro escuro, moldura de ouro, painel claro com grega no meio"""
    _base(f, 2.8); d = getattr(f, 'd', 1); W, H = f.w // d, f.h // d
    _moldura(f, d, d)
    for y in range(3 * d, f.h - 3 * d):
        for x in range(3 * d, f.w - 3 * d):
            f.S(x, y, ramp(CINZA, 3.6 + f.ruido(x, y, 0.5, 0.5)))
    if W >= 9 and H >= 9:
        _moldura_int = [(x, y) for y in range(4 * d, f.h - 4 * d) for x in range(4 * d, f.w - 4 * d) if min(x - 4 * d, y - 4 * d, f.w - 4 * d - 1 - x, f.h - 4 * d - 1 - y) < 1]
        for (x, y) in _moldura_int: f.S(x, y, ramp(OURO, 3.8))

def visor2(f):
    """frente do elmo: escura, fenda vertical funda e o olho de cristal aceso (como o olho vermelho da referência)"""
    _base(f, 2.9); d = getattr(f, 'd', 1); W, H = f.w, f.h
    for x in range(W): f.S(x, 0, ramp(OURO, 4)); f.S(x, H - 1, ramp(OURO, 3))
    for y in range(H): f.S(0, y, ramp(OURO, 3.6)); f.S(W - 1, y, ramp(OURO, 3.6))
    for y in range(int(H * 0.22), int(H * 0.8)):
        for x in range(int(W * 0.3), int(W * 0.72)): f.S(x, y, ramp(PLACA, 0.4))
    cx, cy = W * 0.56, H * 0.42
    for y in range(H):
        for x in range(W):
            r = math.hypot(x + 0.5 - cx, y + 0.5 - cy) / d
            if r < 1.5: f.S(x, y, P['olho'][3] if r < 0.6 else P['olho'][1], 255)
            elif r < 2.3: f.S(x, y, P['olho'][0], 140)

# ---------------------------------------------------------------- modelo
MAO = {'r': (-8.8, 6.1, 0.0), 'l': (8.8, 6.1, 0.0)}           # centro do punho, no espaço de design
CABO_MAO_L = 6.5                                               # onde a mão esquerda segura no cabo (a partir da direita)
MARTELO_PIV = (-7.0, 9.6, -5.6)                                # mão direita segura aqui (ponta do cabo)
MARTELO_ROT = (0.0, 0.0, -14.0)                                # cabo quase deitado, cabeça no chão do lado esquerdo

def guardiao():
    m = Modelo('geode_golem', 512, 512, bounds=(2.6, 2.4))
    m.bone('root', None, (0, 0, 0))
    for s, l in LADOS:
        m.bone('leg_' + l, 'root', (s * 3, 11, 0))
        m.cube('leg_' + l, s * 3 - 2.6, 5, -2.6, 5.2, 6.5, 5.2, 'placa_ouro')
        m.bone('shin_' + l, 'leg_' + l, (s * 3, 5.5, 0))
        m.cube('shin_' + l, s * 3 - 2.8, 0.6, -2.8, 5.6, 5, 5.6, 'placa_ouro')
        m.cube('shin_' + l, s * 3 - 3.0, 0, -4.2, 6, 2.0, 7.2, 'placa', faces={'north': 'placa_ouro'})   # bota
        m.cube('shin_' + l, s * 3 - 3.1, 0, -4.3, 6.2, 0.5, 7.4, 'ouro')
    m.bone('body', 'root', (0, 11, 0))
    m.cube('body', -5.4, 9.6, -3.5, 10.8, 3.4, 7, 'placa')
    m.cube('body', -5.7, 11.2, -3.8, 11.4, 1.5, 7.6, 'ouro')                                     # cinto
    m.cube('body', -2.4, 10.2, -4.4, 4.8, 3.2, 0.8, 'fivela')                                    # fivela da grega
    m.bone('chest', 'body', (0, 13, 0))
    m.cube('chest', -6.5, 13, -4, 13, 10, 8, 'placa', faces={'north': 'peito2', 'south': 'placa_ouro'})
    m.cube('chest', -4.8, 22.6, -3.4, 9.6, 1.6, 6.8, 'ouro')                                     # gola de ouro
    m.bone('head', 'chest', (0, 23, -0.6))
    m.cube('head', -3.5, 23.4, -4.4, 7, 8, 7, 'placa', faces={'north': 'visor2'})
    m.cube('head', -4.2, 31.2, -5.1, 8.4, 1, 8.4, 'ouro')                                        # aba de ouro do elmo
    m.cube('head', -3.6, 32.2, -4.5, 7.2, 0.9, 7.2, 'placa')
    for s, l in LADOS:                                                                             # chifres em L, de calcita
        m.bone('horn_' + l, 'head', (s * 3.5, 28.5, -1))
        m.cube('horn_' + l, x0(s, s * 3.5, 3.2), 27.6, -2, 3.2, 2, 2, 'calcita')
        m.cube('horn_' + l, x0(s, s * 5.0, 1.9), 29.6, -1.9, 1.9, 3.6, 1.9, 'calcita')
        m.cube('horn_' + l, x0(s, s * 5.3, 1.4), 33.2, -1.7, 1.4, 1.4, 1.4, 'calcita')
    for s, l in LADOS:
        m.bone('arm_' + l, 'chest', (s * 7.5, 21.5, 0))
        m.cube('arm_' + l, x0(s, s * 5.6, 6.2), 18.6, -3.9, 6.2, 5.6, 7.8, 'cinza_ouro')           # ombreira clara
        m.cube('arm_' + l, x0(s, s * 6.0, 5.8), 17.8, -3.5, 5.8, 1.0, 7.0, 'placa')
        m.cube('arm_' + l, s * 8.8 - 2, 13.5, -2, 4, 5, 4, 'cinza')                                 # braço
        m.bone('fore_' + l, 'arm_' + l, (s * 8.8, 13.8, 0))
        m.cube('fore_' + l, s * 8.8 - 2.4, 8.0, -2.4, 4.8, 6, 4.8, 'cinza_ouro')                   # braçadeira
        m.cube('fore_' + l, s * 8.8 - 2.6, 7.6, -2.6, 5.2, 0.7, 5.2, 'ouro')
        m.cube('fore_' + l, s * 8.8 - 2.1, 4.4, -2.1, 4.2, 3.4, 4.2, 'placa')                       # punho
    # martelo: cabo ao longo de +X a partir da mão direita, cabeça de pé no fim (como na referência)
    px, py, pz = MARTELO_PIV
    m.bone('hammer', 'chest', MARTELO_PIV, MARTELO_ROT)
    m.cube('hammer', px - 2.2, py - 0.7, pz - 0.7, 20.5, 1.4, 1.4, 'cabo')
    for bx in (px - 2.4, px + 5.0, px + 13.2): m.cube('hammer', bx, py - 0.9, pz - 0.9, 0.8, 1.8, 1.8, 'ouro')
    hx_ = px + 17.6
    m.cube('hammer', hx_, py - 5.5, pz - 3.4, 6.8, 11, 6.8, 'placa', faces={'north': 'martelo', 'south': 'martelo', 'east': 'martelo', 'west': 'martelo', 'up': 'placa_ouro', 'down': 'placa_ouro'})
    m.pintar({'placa': placa, 'placa_ouro': placa_ouro, 'cinza': cinza, 'cinza_ouro': cinza_ouro, 'peito2': peito2,
              'fivela': fivela, 'martelo': martelo, 'visor2': visor2}, densidade=2)
    anim_guardiao(m)
    return m

# ---------------------------------------------------------------- mãos no cabo (IK)
def _mat(piv, rot): p = np.array(piv, float); return M(p) @ M(A=R(*rot)) @ M(-p)

def pegada(hpos, hrot):
    """pontos (no espaço do peito) onde as mãos seguram o cabo, com o martelo deslocado hpos e girado hrot (somado ao repouso)"""
    rot = np.array(MARTELO_ROT) + np.array(hrot)
    piv = np.array(MARTELO_PIV) + np.array(hpos)
    mh = M(np.array(hpos, float)) @ _mat(MARTELO_PIV, rot)
    pr = (mh @ np.array([*MARTELO_PIV, 1.0]))[:3]
    pl = (mh @ np.array([MARTELO_PIV[0] + CABO_MAO_L, MARTELO_PIV[1], MARTELO_PIV[2], 1.0]))[:3]
    return {'r': pr, 'l': pl}

def braco(l, alvo, chute=(30, 0, 0, 30)):
    s = -1 if l == 'r' else 1
    ombro, cotovelo = (s * 7.5, 21.5, 0), (s * 8.8, 13.8, 0)
    def mao(v):
        ma = _mat(ombro, v[:3]); mf = _mat(cotovelo, (v[3], 0, 0))
        return (ma @ mf @ np.array([*MAO[l], 1.0]))[:3]
    def custo(v):
        e = mao(v) - alvo
        return float(e @ e) + 0.0004 * float(v[1] ** 2 + v[2] ** 2)
    melhor = None
    for c in (chute, (60, 0, 0, 20), (-60, 0, 0, 40), (150, 0, 0, 10), (90, s * 40, 0, 40), (30, -s * 40, -s * 20, 60)):
        r = minimize(custo, np.array(c, float), bounds=[(-200, 200), (-90, 90), (-80, 80), (0, 135)], method='L-BFGS-B')
        if melhor is None or r.fun < melhor.fun: melhor = r
    return [round(float(x), 2) for x in melhor.x], float(np.sqrt(max(0.0, melhor.fun)))

def golpe(a, chaves):
    """chaves = [(t, hpos, hrot, ease)]: anima o martelo e põe as duas mãos no cabo em cada pose"""
    hk = {'position': [], 'rotation': []}; bk = {('arm', 'r'): [], ('arm', 'l'): [], ('fore', 'r'): [], ('fore', 'l'): []}
    for (t, hpos, hrot, ease) in chaves:
        hk['position'].append((t, tuple(hpos), ease) if ease else (t, tuple(hpos)))
        hk['rotation'].append((t, tuple(hrot), ease) if ease else (t, tuple(hrot)))
        alvos = pegada(hpos, hrot)
        for l in ('r', 'l'):
            v, erro = braco(l, alvos[l])
            if erro > 1.6: print('  aviso: mão', l, 'a', round(erro, 1), 'px do cabo em', a.name, t)
            bk[('arm', l)].append((t, tuple(v[:3]), ease) if ease else (t, tuple(v[:3])))
            bk[('fore', l)].append((t, (v[3], 0, 0), ease) if ease else (t, (v[3], 0, 0)))
    for ch, ks in hk.items(): a.K('hammer', ch, [tuple(k) for k in ks])
    for (b, l), ks in bk.items(): a.K(b + '_' + l, 'rotation', ks)

def segura(a):
    """pose parada segurando o martelo (para animações em que só o corpo mexe)"""
    golpe(a, [(0, (0, 0, 0), (0, 0, 0), None), (a.length, (0, 0, 0), (0, 0, 0), None)])

# repouso dos braços (já segurando o cabo): fica gravado no osso, assim o modelo parado no Blockbench já segura
def _repouso(m):
    alvos = pegada((0, 0, 0), (0, 0, 0))
    for b in m.BONES:
        for l in ('r', 'l'):
            if b['name'] == 'arm_' + l or b['name'] == 'fore_' + l: pass
    return alvos

def anim_guardiao(m):
    W = 2 * math.pi
    a = Anim(m, 'idle', 3.2, True); segura(a)
    a.onda('chest', 'rotation', (1.5, 0, 0), 1); a.onda('body', 'position', (0, 0.25, 0), 1, 1.5)
    a.ruido('head', 'rotation', (3, 14, 2), 0.5, 2)
    a = Anim(m, 'walk', 1.4, True); T = 1.4                       # passos pesados, martelo arrastado ao lado
    golpe(a, [(0, (0, 0.6, 0), (0, 0, 4), None), (0.7, (0, 1.1, 0), (0, 0, 6), None), (1.4, (0, 0.6, 0), (0, 0, 4), None)])
    for s_, l in ((1, 'r'), (-1, 'l')):
        a.add('leg_' + l, 'rotation', (lambda s_=s_: lambda t: [20 * s_ * math.sin(W * t / T), 0, 0])())
        a.add('shin_' + l, 'rotation', (lambda s_=s_: lambda t: [-30 * max(0.0, s_ * math.cos(W * t / T)) ** 1.5, 0, 0])())
    a.add('body', 'position', lambda t: [0, 0.8 * abs(math.cos(W * t / T)) - 0.6, 0])
    a.onda('body', 'rotation', (0, 0, 3), 1); a.onda('chest', 'rotation', (0, 5, 0), 1, math.pi)
    a.onda('head', 'rotation', (0, -4, 0), 1)
    # golpe de lado: arrasta o martelo para trás e varre na frente da direita para a esquerda (acerta em 0,45 s)
    a = Anim(m, 'attack', 0.9, False)
    golpe(a, [(0, (0, 0, 0), (0, 0, 0), None), (0.3, (0, 3, 5), (0, 225, 14), 'out'), (0.45, (4, 3, -1), (0, 90, 14), 'expoin'),
              (0.6, (5, 3, -1), (0, 45, 14), 'out'), (0.9, (0, 0, 0), (0, 0, 0), 'io')])
    a.K('chest', 'rotation', [(0, (0, 0, 0)), (0.3, (0, -35, 0), 'out'), (0.45, (5, 30, 0), 'expoin'), (0.6, (5, 35, 0)), (0.9, (0, 0, 0))])
    a.K('body', 'position', [(0, (0, 0, 0)), (0.3, (0, -0.8, 1)), (0.45, (0, -1, -2), 'expoin'), (0.9, (0, 0, 0))])
    a.K('leg_r', 'rotation', [(0, (0, 0, 0)), (0.45, (-18, 0, 0)), (0.9, (0, 0, 0))])
    a.K('leg_l', 'rotation', [(0, (0, 0, 0)), (0.45, (18, 0, 0)), (0.9, (0, 0, 0))])
    # martelada de cima: ergue o martelo sobre a cabeça e desce na frente (acerta em 0,55 s)
    a = Anim(m, 'smash', 1.1, False)
    golpe(a, [(0, (0, 0, 0), (0, 0, 0), None), (0.4, (7, 12, 5), (0, -50, 104), 'out'), (0.5, (7, 12.5, 5), (0, -55, 104), None),
              (0.58, (7, 1, -2), (0, 128, 104), 'expoin'), (0.85, (7, 1, -2), (0, 128, 104), None), (1.1, (0, 0, 0), (0, 0, 0), 'io')])
    a.K('chest', 'rotation', [(0, (0, 0, 0)), (0.4, (-14, 0, 0), 'out'), (0.58, (24, 0, 0), 'expoin'), (0.85, (22, 0, 0)), (1.1, (0, 0, 0))])
    a.K('body', 'position', [(0, (0, 0, 0)), (0.4, (0, 0.8, 0.5), 'out'), (0.58, (0, -2, -1.5), 'expoin'), (0.85, (0, -2, -1.5)), (1.1, (0, 0, 0))])
    a.sym('leg', 'rotation', [(0, (0, 0, 0)), (0.58, (22, 0, -5), 'expoin'), (0.85, (22, 0, -5)), (1.1, (0, 0, 0))])
    a.sym('shin', 'rotation', [(0, (0, 0, 0)), (0.58, (-35, 0, 0), 'expoin'), (0.85, (-35, 0, 0)), (1.1, (0, 0, 0))])
    # salto com martelada: agacha, pula com o martelo para trás e cai batendo no chão (acerta em 0,95 s)
    a = Anim(m, 'slam', 1.6, False)
    golpe(a, [(0, (0, 0, 0), (0, 0, 0), None), (0.35, (5, 3, -1), (0, 30, 104), 'out'), (0.75, (7, 13, 5), (0, -60, 104), 'out'),
              (0.95, (7, 0, -3), (0, 132, 104), 'expoin'), (1.3, (7, 0, -3), (0, 132, 104), None), (1.6, (0, 0, 0), (0, 0, 0), 'io')])
    a.K('root', 'position', [(0, (0, 0, 0)), (0.35, (0, 0, 0)), (0.65, (0, 9, -2), 'out'), (0.95, (0, 0, -4), 'expoin'), (1.6, (0, 0, -4)), ])
    a.K('body', 'position', [(0, (0, 0, 0)), (0.35, (0, -2.5, 0), 'out'), (0.55, (0, 0.5, 0), 'out'), (0.95, (0, -3, -1), 'expoin'), (1.3, (0, -3, -1)), (1.6, (0, 0, 0))])
    a.K('chest', 'rotation', [(0, (0, 0, 0)), (0.35, (14, 0, 0)), (0.75, (-16, 0, 0), 'out'), (0.95, (30, 0, 0), 'expoin'), (1.3, (28, 0, 0)), (1.6, (0, 0, 0))])
    a.sym('leg', 'rotation', [(0, (0, 0, 0)), (0.35, (35, 0, -6), 'out'), (0.65, (-10, 0, -4)), (0.95, (40, 0, -8), 'expoin'), (1.3, (40, 0, -8)), (1.6, (0, 0, 0))])
    a.sym('shin', 'rotation', [(0, (0, 0, 0)), (0.35, (-60, 0, 0), 'out'), (0.65, (-20, 0, 0)), (0.95, (-65, 0, 0), 'expoin'), (1.3, (-65, 0, 0)), (1.6, (0, 0, 0))])
    a = Anim(m, 'hit', 0.45, False); segura(a)
    a.K('chest', 'rotation', [(0, (0, 0, 0)), (0.1, (-10, 0, 5), 'expoout'), (0.45, (0, 0, 0))])
    a.K('head', 'rotation', [(0, (0, 0, 0)), (0.1, (-12, 6, 0), 'expoout'), (0.45, (0, 0, 0))])
    # morte: cai de joelhos, solta o martelo (que tomba) e desaba para a frente
    a = Anim(m, 'death', 1.6, False)
    a.sym('leg', 'rotation', [(0, (0, 0, 0)), (0.4, (85, 0, -8), 'in'), (1.6, (85, 0, -8))])
    a.sym('shin', 'rotation', [(0, (0, 0, 0)), (0.4, (-90, 0, 0), 'in'), (1.6, (-90, 0, 0))])
    a.K('body', 'position', [(0, (0, 0, 0)), (0.4, (0, -5.5, 0), 'in'), (1.0, (0, -5, 0)), (1.35, (0, -9, -4), 'in'), (1.6, (0, -9.5, -4.5))])
    a.K('body', 'rotation', [(0, (0, 0, 0)), (0.5, (8, 0, 0)), (1.0, (12, 0, 0)), (1.35, (80, 0, 0), 'in'), (1.6, (85, 0, 0))])
    golpe(a, [(0, (0, 0, 0), (0, 0, 0), None), (0.4, (0, 0, 0), (0, 0, 0), None)])
    a.K('hammer', 'position', [(0, (0, 0, 0)), (0.4, (0, 0, 0)), (0.9, (2, -3, -2), 'in')])
    a.K('hammer', 'rotation', [(0, (0, 0, 0)), (0.4, (0, 0, 0)), (0.9, (0, -20, -35), 'in'), (1.0, (0, -20, -30)), (1.6, (0, -20, -32))])
    a.K('arm_l', 'rotation', [(0, (0, 0, 0)), (0.5, (10, 0, 15)), (1.6, (-30, 0, 25))])
    a.K('arm_r', 'rotation', [(0, (0, 0, 0)), (0.5, (10, 0, -10)), (1.35, (-80, 0, -20), 'in'), (1.6, (-85, 0, -20))])
    a.K('fore_l', 'rotation', [(0, (0, 0, 0)), (1.6, (0, 0, 0))]); a.K('fore_r', 'rotation', [(0, (0, 0, 0)), (1.6, (0, 0, 0))])
    a.K('head', 'rotation', [(0, (0, 0, 0)), (0.5, (20, 0, 0)), (1.6, (25, 15, 0))])
