# Guardião de Geodo v5 (1.9.5): refeito do zero, copiando a referência do autor (GIF do cavaleiro com martelo), nas cores
# de ametista. O que define a referência:
#   - cabeça e tronco são UM bloco só, alto; o olho (um só) e as espirais de ouro ficam nele; aba de ouro em volta do topo;
#   - chifres de osso em L saindo dos cantos de cima;
#   - postura agachada e curvada para a frente; pernas curtas e abertas;
#   - ombreiras claras ENORMES, em placa, quase até o topo do tronco, com espiral de ouro;
#   - martelo com cabo grosso e uma CABEÇA GIGANTE (quase da altura das pernas + cintura) arrastada no chão do lado esquerdo;
#   - frisos de ouro FINOS (1 texel), espirais quadradas ("grega"), pedra escura bem granulada.
# Espaço de design = Blockbench (frente -Z, pés em y=0, direita em x<0). Convenções em motor.py.
import math, random
import numpy as np
from scipy.optimize import minimize
from motor import Modelo, Anim, P, hx, ramp, pal, R, M, assar, sample

LADOS = ((-1, 'r'), (1, 'l'))
def x0(s, x, w): return x - w if s < 0 else x

ESCURO = pal('0f0a12', '160f1a', '1d1422', '251a2b', '2e2135', '382940', '43314c')       # pedra granulada (marrom da ref → ametista)
CLARO = pal('3a3346', '4a4258', '5b526b', '6c637d', '7e7490', '9086a2', 'a299b4')        # placas claras (cinza da ref)
OURO = pal('5a3c10', '8a6420', 'b8902f', 'dcb84a', 'f0d672', 'fff0b0')
OSSO = pal('6f6a62', '9a958b', 'c2bdb2', 'dcd8cf', 'eeebe4')

# ---------------------------------------------------------------- pintura
def granito(f, pal_, v0):
    """pedra granulada como a da referência: ruído forte por texel e bordas do cubo mais escuras"""
    rng = random.Random(f.k)
    for y in range(f.h):
        for x in range(f.w):
            borda = min(x, y, f.w - 1 - x, f.h - 1 - y)
            v = v0 + f.luz + (rng.random() - 0.5) * 1.6 + f.ruido(x, y, 0.6, 0.6)
            if borda == 0: v -= 0.9
            f.S(x, y, ramp(pal_, v))

def degrade(f, pal_, v0):
    """placa clara: degradê de cima (claro) para baixo e granulado leve"""
    rng = random.Random(f.k)
    for y in range(f.h):
        for x in range(f.w):
            borda = min(x, y, f.w - 1 - x, f.h - 1 - y)
            v = v0 + f.luz + 1.4 * (1 - y / max(1, f.h - 1)) + (rng.random() - 0.5) * 0.6
            if borda == 0: v -= 0.8
            f.S(x, y, ramp(pal_, v))

def ouro_px(f, x, y, brilho=0.0):
    if 0 <= x < f.w and 0 <= y < f.h:
        f.S(x, y, ramp(OURO, 3.6 + brilho))

def linha_h(f, x0_, x1, y, b=0.0):
    for x in range(min(x0_, x1), max(x0_, x1) + 1): ouro_px(f, x, y, b + 0.6)
def linha_v(f, x, y0_, y1, b=0.0):
    for y in range(min(y0_, y1), max(y0_, y1) + 1): ouro_px(f, x, y, b)

def moldura(f, m=0):
    linha_h(f, m, f.w - 1 - m, m); linha_h(f, m, f.w - 1 - m, f.h - 1 - m, -0.6)
    linha_v(f, m, m, f.h - 1 - m); linha_v(f, f.w - 1 - m, m, f.h - 1 - m)

def grega(f, x0_, y0_, x1, y1, passo=4):
    """espiral quadrada de 1 texel (a 'grega' da referência), de fora para dentro"""
    w, h = x1 - x0_, y1 - y0_
    comps = [w, h, w]; k = 1
    while True:
        a, b = h - k * passo, w - k * passo
        if a <= 0: break
        comps.append(a)
        if b <= 0: break
        comps.append(b); k += 1
    x, y = x0_, y0_; dirs = ((1, 0), (0, 1), (-1, 0), (0, -1))
    pts = {(x, y): 0.6}
    for i, n in enumerate(comps):
        dx, dy = dirs[i % 4]
        for _ in range(n):
            x += dx; y += dy; pts[(x, y)] = 0.6 if dy == 0 and dx > 0 else (-0.6 if dy == 0 else 0)
    for (px_, py_) in pts:                                         # sombrinha embaixo do friso
        if (px_, py_ + 1) not in pts and 0 <= px_ < f.w and py_ + 1 < f.h: f.S(px_, py_ + 1, ramp(ESCURO, 0.3))
    for (px_, py_), b in pts.items(): ouro_px(f, px_, py_, b)

def escuro(f): granito(f, ESCURO, 3.0)
def claro(f): degrade(f, CLARO, 2.6)
def osso(f):
    rng = random.Random(f.k)
    for y in range(f.h):
        for x in range(f.w):
            v = 2.7 + f.luz + (rng.random() - 0.5) * 0.7
            if min(x, y, f.w - 1 - x, f.h - 1 - y) == 0: v -= 0.7
            f.S(x, y, ramp(OSSO, v))
    if f.nome == 'west':                                           # faixa escura num lado (como na referência)
        for y in range(f.h // 5, f.h):
            for x in range(f.w // 3, f.w // 3 + max(1, f.w // 4)): f.S(x, y, ramp(ESCURO, 1.2))

def escuro_ouro(f):
    """placa escura com moldura e grega (joelhos, braçadeiras)"""
    escuro(f)
    if f.w >= 8 and f.h >= 8: moldura(f, 1); grega(f, 3, 3, f.w - 4, f.h - 4)
    elif f.w >= 4: linha_h(f, 0, f.w - 1, 0)

def claro_ouro(f):
    """ombreira: placa clara com moldura de ouro e grega grande"""
    claro(f)
    if f.w >= 8 and f.h >= 8: moldura(f, 1); grega(f, 3, 3, f.w - 4, f.h - 4)
    else: linha_h(f, 0, f.w - 1, f.h - 1, -0.4)

def claro_borda(f):
    claro(f); linha_h(f, 0, f.w - 1, 0, 0.6)

def ombreira_fora(f):
    """lado de fora da ombreira: friso de ouro em cima e na frente, espiral grande na metade de baixo"""
    claro(f); linha_h(f, 0, f.w - 1, 0, 0.6); linha_v(f, 0, 0, f.h - 1)
    grega(f, 3, f.h // 3, f.w - 4, f.h - 4)

def tronco_frente(f):
    """frente do bloco cabeça+tronco: aba de ouro em cima, espiral vertical à direita dele, olho aceso,
    e o grande 'U' em espiral no peito"""
    escuro(f); W, H = f.w, f.h; d = getattr(f, 'd', 1)
    linha_h(f, 0, W - 1, 0, 0.6); linha_h(f, 0, W - 1, 1)
    # espiral vertical (lado direito do personagem = esquerda da imagem)
    # peito: U em espiral (a parte de cima fica atrás do focinho)
    y0_ = int(H * 0.3)
    linha_v(f, 3, y0_, H - 4); linha_h(f, 3, W - 4, H - 4, -0.6); linha_v(f, W - 4, y0_, H - 4)
    linha_v(f, 6, y0_, H - 7); linha_h(f, 6, W - 7, H - 7, -0.6); linha_v(f, W - 7, y0_ + 3, H - 7)
    linha_h(f, W - 10, W - 7, y0_ + 3)
    return
    cx, cy = W * 0.66, H * 0.3
    for y in range(H):
        for x in range(W):
            dx, dy = abs(x + 0.5 - cx) / d, abs(y + 0.5 - cy) / d
            if max(dx, dy) < 1.9: f.S(x, y, ramp(ESCURO, 0.2))
            if max(dx, dy) < 1.3: f.S(x, y, P['olho'][1], 255)
            if max(dx, dy) < 0.6: f.S(x, y, P['olho'][3], 255)

def focinho_frente(f):
    """frente do focinho: espiral de ouro (o 'S' da referência) e a ponta do olho, que dobra a quina"""
    escuro(f); d = getattr(f, 'd', 1)
    grega(f, 1, 1, int(f.w * 0.62), f.h - 2, passo=3)
    cx, cy = f.w, f.h * 0.5                           # quina do lado do olho (a face 'west' fica à direita desta)
    for y in range(f.h):
        for x in range(f.w):
            dx, dy = abs(x + 0.5 - cx) / d, abs(y + 0.5 - cy) / d
            if dx < 2.0 and dy < 2.4: f.S(x, y, ramp(ESCURO, 0.2))
            if dx < 1.4 and dy < 1.8: f.S(x, y, P['olho'][1], 255)
            if dx < 0.6 and dy < 0.8: f.S(x, y, P['olho'][3], 255)

def focinho_lado(f):
    escuro(f); grega(f, 1, 1, f.w - 2, f.h - 2, passo=3)

def focinho_olho(f):
    """lateral do focinho com o olho (perto da ponta), como na referência"""
    escuro(f); d = getattr(f, 'd', 1)
    cx, cy = 0, f.h * 0.5                              # o olho dobra a quina da frente
    for y in range(f.h):
        for x in range(f.w):
            dx, dy = abs(x + 0.5 - cx) / d, abs(y + 0.5 - cy) / d
            if dx < 2.2 and dy < 2.4: f.S(x, y, ramp(ESCURO, 0.2))
            if dx < 1.6 and dy < 1.8: f.S(x, y, P['olho'][1], 255)
            if dx < 0.7 and dy < 0.8: f.S(x, y, P['olho'][3], 255)
    for x in range(int(f.w * 0.45), f.w - 1): ouro_px(f, x, 1, 0.4)

def aba_topo(f):
    escuro(f); moldura(f, 0)

def tronco_lado(f):
    escuro(f); linha_h(f, 0, f.w - 1, 0, 0.6)
    if f.w >= 10: grega(f, 2, 4, f.w - 3, f.h // 2)

def tronco_topo(f):
    escuro(f); moldura(f, 0)

def cinto(f):
    degrade(f, CLARO, 2.2)
    linha_h(f, 0, f.w - 1, 0); linha_h(f, 0, f.w - 1, f.h - 1, -0.6)

def fivela(f):
    escuro(f); moldura(f, 0); moldura(f, 2)

def martelo_lado(f):
    """face da cabeça do martelo como na referência: dois anéis de ouro (em cima e embaixo), quadro de ouro com painel
    claro no meio e linhas ligando o quadro aos anéis"""
    escuro(f); W, H = f.w, f.h
    a1, a2 = int(H * 0.16), int(H * 0.86)
    linha_h(f, 0, W - 1, a1); linha_h(f, 0, W - 1, a2)
    q0, q1 = int(W * 0.24), int(W * 0.76); v0_, v1 = int(H * 0.36), int(H * 0.68)
    for y in range(v0_ + 2, v1 - 1):
        for x in range(q0 + 2, q1 - 1): f.S(x, y, ramp(CLARO, 2.8 + (random.Random(x * 31 + y).random() - 0.5) * 0.5))
    linha_h(f, q0, q1, v0_); linha_h(f, q0, q1, v1, -0.6); linha_v(f, q0, v0_, v1); linha_v(f, q1, v0_, v1)
    linha_h(f, q0 + 1, q1 - 1, v0_ + 1, -1); linha_v(f, q0 + 1, v0_ + 1, v1 - 1, -1)
    meio = W // 2
    linha_v(f, meio, a1, v0_); linha_v(f, meio, v1, a2)
    linha_v(f, q0 - 3, a1, a2, -0.8) if False else None

def martelo_topo(f):
    escuro(f)
    for x in range(f.w):
        for y in (0, 1, f.h - 2, f.h - 1): f.S(x, y, ramp(CLARO, 2.5))
    for y in range(f.h):
        for x in (0, 1, f.w - 2, f.w - 1): f.S(x, y, ramp(CLARO, 2.5))

def cabo(f):
    granito(f, ESCURO, 2.4)

# ---------------------------------------------------------------- medidas e pose de repouso (agachado)
QUADRIL_Y = 13.0
INCLINA = -14.0                       # tronco curvado para a frente
COXA = 10.0; CANELA = -18.0           # joelhos dobrados
MAO = {'r': (-9.3, 10.2, 0.0), 'l': (9.3, 10.2, 0.0)}     # centro do punho no espaço do braço
OMBRO = {'r': (-7.4, 26.0, -0.5), 'l': (7.4, 26.0, -0.5)}
COTOVELO = {'r': (-9.3, 19.0, 0.0), 'l': (9.3, 19.0, 0.0)}
MARTELO_PIV = (9.0, 14.2, -6.0)       # mão esquerda (ponta do cabo)
MARTELO_ROT = (0.0, -20.0, 0.0)       # cabo vai para a frente-direita (para -X)
CABO = 24.0                           # do punho até a cabeça
CABO_MAO_L = 17.0
CAB = (12.0, 18.0, 12.0)              # cabeça do martelo (largura no sentido do cabo, altura, profundidade)

def guardiao():
    m = Modelo('geode_golem', 512, 512, bounds=(2.6, 2.4))
    m.bone('root', None, (0, 0, 0))
    m.bone('body', 'root', (0, QUADRIL_Y, 0))
    for s, l in LADOS:
        m.bone('leg_' + l, 'body', (s * 3.6, QUADRIL_Y, 0), (COXA, 0, s * 14))
        m.cube('leg_' + l, s * 3.6 - 3.0, QUADRIL_Y - 7, -3.0, 6.0, 7.5, 6.0, 'escuro', faces={'east' if s > 0 else 'west': 'claro'})
        m.bone('shin_' + l, 'leg_' + l, (s * 3.6, QUADRIL_Y - 6.5, 0), (CANELA, 0, 0))
        m.cube('shin_' + l, s * 3.6 - 3.2, QUADRIL_Y - 12.6, -3.2, 6.4, 6.4, 6.4, 'escuro', faces={'north': 'escuro_ouro', 'east' if s > 0 else 'west': 'claro'})
        m.bone('foot_' + l, 'shin_' + l, (s * 3.6, QUADRIL_Y - 12.2, 0), (-COXA - CANELA, 0, 0))
        m.cube('foot_' + l, s * 3.6 - 3.1, QUADRIL_Y - 13.6, -4.6, 6.2, 2.2, 7.6, 'escuro', faces={'north': 'escuro_ouro'})
        m.cube('foot_' + l, s * 3.6 - 3.2, QUADRIL_Y - 13.8, -4.7, 6.4, 0.5, 7.8, 'claro')
    m.cube('body', -5.8, QUADRIL_Y - 0.5, -4.0, 11.6, 3.5, 8.0, 'escuro')                        # bacia
    m.cube('body', -6.3, QUADRIL_Y + 1.6, -4.5, 12.6, 1.9, 9.0, 'cinto')
    m.cube('body', -2.0, QUADRIL_Y + 0.9, -5.1, 4.0, 3.3, 0.8, 'fivela')
    for sx in (-4.6, 3.0): m.cube('body', sx, QUADRIL_Y + 1.2, -4.9, 1.6, 2.6, 0.5, 'fivela')
    # bloco cabeça+tronco
    T0 = QUADRIL_Y + 3.4
    m.bone('torso', 'body', (0, T0, 0), (INCLINA, 0, 0))
    m.cube('torso', -5.8, T0, -4.6, 11.6, 13.0, 9.2, 'escuro',
           faces={'north': 'tronco_frente', 'east': 'tronco_lado', 'west': 'tronco_lado', 'up': 'escuro', 'south': 'tronco_lado'})
    H0 = T0 + 11.4                                                  # cabeça afundada entre as ombreiras
    m.bone('head', 'torso', (0, H0, -1.5))
    m.cube('head', -4.0, H0, -8.6, 8.0, 5.6, 10.0, 'escuro',
           faces={'north': 'focinho_frente', 'west': 'focinho_olho', 'east': 'focinho_lado', 'up': 'escuro'})        # focinho
    m.cube('head', -6.0, H0 + 5.6, -7.8, 12.0, 1.5, 12.0, 'escuro',
           faces={'up': 'aba_topo', 'north': 'ouro_aba', 'south': 'ouro_aba', 'east': 'ouro_aba', 'west': 'ouro_aba', 'down': 'escuro'})  # aba
    m.cube('head', -5.1, H0 + 7.1, -6.9, 10.2, 0.6, 10.2, 'escuro', faces={'up': 'aba_topo'})
    m.bone('eye', 'head', (-4.1, H0 + 2.8, -6.6))
    for s, l in LADOS:                                                 # chifres de osso em L nos lados da aba
        m.bone('horn_' + l, 'head', (s * 6.0, H0 + 6.0, 0.0))
        m.cube('horn_' + l, x0(s, s * 6.0, 2.6), H0 + 5.2, -1.2, 2.6, 2.4, 2.4, 'osso')
        m.cube('horn_' + l, x0(s, s * 7.2, 2.5), H0 + 7.6, -1.1, 2.5, 4.6, 2.2, 'osso')
    for s, l in LADOS:
        m.bone('arm_' + l, 'torso', OMBRO[l])
        ox = s * 6.0
        m.cube('arm_' + l, x0(s, ox - s * 0.2, 5.8), T0 + 3.6, -5.0, 5.8, 10.4, 9.6, 'claro',
               faces={'east' if s > 0 else 'west': 'ombreira_fora', 'north': 'claro_borda', 'up': 'claro_borda'})       # ombreira em placa
        m.cube('arm_' + l, s * 9.3 - 1.8, 18.6, -1.8, 3.6, 3.6, 3.6, 'escuro')                                   # braço
        m.bone('fore_' + l, 'arm_' + l, COTOVELO[l])
        m.cube('fore_' + l, s * 9.3 - 2.2, 12.0, -2.2, 4.4, 6.6, 4.4, 'escuro',
               faces={'east' if s > 0 else 'west': 'escuro_ouro', 'north': 'escuro_ouro'})                        # braçadeira
        m.cube('fore_' + l, s * 9.3 - 2.4, 11.8, -2.4, 4.8, 0.6, 4.8, 'ouro_aba')
        m.cube('fore_' + l, s * 9.3 - 1.9, 8.6, -1.9, 3.8, 3.4, 3.8, 'escuro')                                   # punho
    # martelo preso no punho esquerdo (mão da ponta do cabo): mão e martelo se movem como uma peça só, sem IK
    repouso()
    for b in m.BONES:
        for l in ('r', 'l'):
            if b['name'] == 'arm_' + l: b['rot'] = [round(float(x), 3) for x in REPOUSO[l][:3]]
            if b['name'] == 'fore_' + l: b['rot'] = [round(float(REPOUSO[l][3]), 3), 0, 0]
    Q, rot_h = martelo_no_punho()
    P = np.array(MARTELO_PIV); dq = Q - P
    px, py, pz = MARTELO_PIV
    m.bone('hammer', 'fore_l', tuple(float(x) for x in Q), tuple(float(x) for x in rot_h))
    def cubo(x, y, z, w, h, d, mat, **kw): m.cube('hammer', x + dq[0], y + dq[1], z + dq[2], w, h, d, mat, **kw)
    cubo(px - CABO - 0.5, py - 1.1, pz - 1.1, CABO + 3.5, 2.2, 2.2, 'cabo')
    cw, ch, cd = CAB; hx0 = px - CABO - cw
    cubo(hx0, 0.0, pz - cd / 2, cw, ch, cd, 'escuro',
         faces={'north': 'martelo_lado', 'south': 'martelo_lado', 'east': 'martelo_lado', 'west': 'martelo_lado', 'up': 'martelo_topo', 'down': 'martelo_topo'})
    cubo(hx0 - 0.3, -0.1, pz - cd / 2 - 0.3, cw + 0.6, 1.0, cd + 0.6, 'claro')                  # base clara
    m.pintar({'escuro': escuro, 'claro': claro, 'osso': osso, 'escuro_ouro': escuro_ouro, 'claro_ouro': claro_ouro,
              'tronco_frente': tronco_frente, 'tronco_lado': tronco_lado, 'tronco_topo': tronco_topo, 'cinto': cinto,
              'fivela': fivela, 'claro_borda': claro_borda, 'ombreira_fora': ombreira_fora, 'focinho_frente': focinho_frente, 'focinho_lado': focinho_lado, 'focinho_olho': focinho_olho, 'aba_topo': aba_topo, 'martelo_lado': martelo_lado, 'martelo_topo': martelo_topo, 'cabo': cabo,
              'ouro_aba': lambda f: [f.S(x, y, ramp(OURO, 3.4 + (0.8 if y == 0 else 0))) for y in range(f.h) for x in range(f.w)]},
             densidade=2)
    anim_guardiao(m)
    corrigir_chao(m)
    return m

def _matrizes(m, an, t, extra=None):
    out = {}
    for b in m.BONES:
        ch = m.ANIMS[an]['bones'].get(b['name'], {})
        rot = np.array(b['rot'] if b.get('rot') else (0, 0, 0), float) + (sample(ch['rotation'], t) if 'rotation' in ch else 0)
        if extra and b['name'] in extra: rot = rot + np.array(extra[b['name']])
        p = np.array(b['pivot'], float); ps = sample(ch['position'], t) if 'position' in ch else np.zeros(3)
        mm = M(p + ps) @ M(A=R(*rot)) @ M(-p)
        if b['parent']: mm = out[b['parent']] @ mm
        out[b['name']] = mm
    return out

def corrigir_chao(m, folga=0.15):
    """se o corpo abaixa e a cabeça do martelo entraria no chão, levanta o braço do martelo só o necessário naquele
    quadro (suavizado), para a cabeça parar em cima do chão"""
    assar(m)
    hb = [b for b in m.BONES if b['name'] == 'hammer'][0]
    c = max(hb['cubes'], key=lambda c: c['s'][1])
    o = np.array(c['f'], float); sz = np.array(c['s'], float)
    cantos = [np.array([*(o + sz * np.array([i, j, k])), 1.0]) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    def piso(an, t, d):
        mm = _matrizes(m, an, t, {'arm_l': (d, 0, 0)})['hammer']
        return min(float((mm @ q)[1]) for q in cantos)
    for an, obj in m._anims_obj.items():
        L = obj.length; n = max(2, int(round(L * 30))); ts = [L * i / n for i in range(n + 1)]; corr = []
        for t in ts:
            if piso(an, t, 0.0) >= folga: corr.append(0.0); continue
            lo, hi = 0.0, 80.0
            for _ in range(18):
                mid = (lo + hi) / 2
                if piso(an, t, mid) >= folga: hi = mid
                else: lo = mid
            corr.append(hi)
        if max(corr) <= 0: continue
        cs = np.array(corr)                                      # suaviza sem baixar abaixo do necessário
        sm = np.maximum(cs, np.convolve(np.pad(cs, 2, mode='edge'), np.ones(5) / 5, mode='valid'))
        if obj.loop: sm[-1] = sm[0] = max(sm[0], sm[-1])
        obj.add('arm_l', 'rotation', (lambda ts=ts, sm=sm: lambda t: [float(np.interp(t, ts, sm)), 0, 0])())
    assar(m)

# ---------------------------------------------------------------- IK das mãos no cabo
def _mat(piv, rot): p = np.array(piv, float); return M(p) @ M(A=R(*rot)) @ M(-p)

def pegada(hpos, hrot, body_pos=(0, 0, 0), body_rot=(0, 0, 0), dist_r=None, hrot2=(0, 0, 0)):
    mb = M(np.array(body_pos, float)) @ _mat((0, QUADRIL_Y, 0), body_rot)
    mh = mb @ M(np.array(hpos, float)) @ _mat(MARTELO_PIV, np.array(MARTELO_ROT) + np.array(hrot)) @ _mat(MARTELO_PIV, hrot2)
    px, py, pz = MARTELO_PIV
    return {'l': (mh @ np.array([px, py, pz, 1.0]))[:3], 'r': (mh @ np.array([px - (dist_r or CABO_MAO_L), py, pz, 1.0]))[:3]}

def braco(l, alvo, torso_rot=(0, 0, 0), body_pos=(0, 0, 0), body_rot=(0, 0, 0), anterior=None):
    """IK do braço até o ponto do cabo. Com 'anterior', escolhe a solução mais perto do quadro anterior
    (sem isso o braço pode pular para outra solução equivalente e dar uma volta inteira entre dois quadros)."""
    s = -1 if l == 'r' else 1
    T0 = QUADRIL_Y + 3.4
    mt = M(np.array(body_pos, float)) @ _mat((0, QUADRIL_Y, 0), body_rot) @ _mat((0, T0, 0), np.array((INCLINA, 0, 0)) + np.array(torso_rot))
    def mao(v):
        return (mt @ _mat(OMBRO[l], v[:3]) @ _mat(COTOVELO[l], (v[3], 0, 0)) @ np.array([*MAO[l], 1.0]))[:3]
    ref = None if anterior is None else np.array(anterior, float)
    def custo(v):
        e = mao(v) - alvo
        c = float(e @ e) + 0.0005 * float(v[1] ** 2 + v[2] ** 2) + 0.0002 * float(v[3] ** 2)
        if ref is not None: c += 0.004 * float(((v - ref) ** 2).sum())
        return c
    chutes = [] if ref is None else [tuple(ref)]
    if ref is None: chutes += [(40, 0, 0, 40), (70, s * 30, 0, 30), (-40, 0, 0, 60), (140, 0, 0, 20), (60, -s * 40, -s * 20, 70), (20, s * 50, s * 20, 50)]
    melhor = None
    for c in chutes:
        r = minimize(custo, np.array(c, float), bounds=[(-200, 200), (-90, 90), (-80, 80), (0, 140)], method='L-BFGS-B')
        if melhor is None or r.fun < melhor.fun: melhor = r
    e = mao(melhor.x) - alvo
    return np.array(melhor.x), float(np.sqrt(float(e @ e)))

REPOUSO = {}
def repouso():
    alvos = pegada((0, 0, 0), (0, 0, 0))
    for l in ('r', 'l'): REPOUSO[l] = braco(l, alvos[l])[0]

def cadeia_punho_l():
    T0 = QUADRIL_Y + 3.4
    return _mat((0, T0, 0), (INCLINA, 0, 0)) @ _mat(OMBRO['l'], REPOUSO['l'][:3]) @ _mat(COTOVELO['l'], (REPOUSO['l'][3], 0, 0))

def martelo_no_punho():
    """pivô e rotação do osso do martelo, filho do punho esquerdo, para o martelo ficar no mesmo lugar do repouso"""
    C = cadeia_punho_l()
    P = np.array([*MARTELO_PIV, 1.0])
    Q = (np.linalg.inv(C) @ P)[:3]
    R_rel = C[:3, :3].T @ R(*MARTELO_ROT)
    return Q, _euler(R_rel)

def pose_repouso(m):
    """grava nos ossos dos braços a pose segurando o cabo (assim o modelo parado no Blockbench já segura o martelo)"""
    alvos = pegada((0, 0, 0), (0, 0, 0))
    for l in ('r', 'l'):
        v, erro = braco(l, alvos[l])
        REPOUSO[l] = v
        for b in m.BONES:
            if b['name'] == 'arm_' + l: b['rot'] = [round(float(x), 2) for x in v[:3]]
            if b['name'] == 'fore_' + l: b['rot'] = [round(float(v[3]), 2), 0, 0]

def golpe(a, chaves, torso=None, body=None):
    """chaves = [(t, hpos, hrot, ease)]; torso/body = listas [(t, rot)] / [(t, pos, rot)] usadas no IK.
    Anima o martelo e põe as duas mãos no cabo em cada chave (ângulos gravados como diferença do repouso)."""
    def amostra(lst, t, n):
        if not lst: return [(0, 0, 0)] * n
        ks = sorted(lst, key=lambda k: k[0])
        if t <= ks[0][0]: return ks[0][1:]
        for k0, k1 in zip(ks, ks[1:]):
            if t <= k1[0]:
                f = (t - k0[0]) / ((k1[0] - k0[0]) or 1)
                return tuple(tuple(np.array(k0[i]) * (1 - f) + np.array(k1[i]) * f) for i in range(1, n + 1))
        return ks[-1][1:]
    hk = {'position': [], 'rotation': []}; h2 = []; bk = {('arm', 'r'): [], ('arm', 'l'): [], ('fore', 'r'): [], ('fore', 'l'): []}
    ant = {l: REPOUSO[l].copy() for l in ('r', 'l')}; dist_ant = CABO_MAO_L
    for chave in chaves:
        t, hpos, hrot, ease = chave[:4]; hrot2 = chave[4] if len(chave) > 4 else (0, 0, 0)
        tr = amostra(torso, t, 1)[0]
        bp, br = amostra(body, t, 2) if body else ((0, 0, 0), (0, 0, 0))
        def k(v): return (t, tuple(round(float(x), 2) for x in v), ease) if ease else (t, tuple(round(float(x), 2) for x in v))
        hk['position'].append(k(hpos)); hk['rotation'].append(k(hrot)); h2.append(k(hrot2))
        for l in ('l', 'r'):
            if l == 'l':
                v, erro = braco(l, pegada(hpos, hrot, bp, br, None, hrot2)['l'], tr, bp, br, ant[l])
            else:
                # a mão de baixo escorrega pelo cabo devagar (no máx. 2 px por quadro) até onde alcança, sem pular
                melhor = None
                for dist in sorted({max(5.0, min(CABO_MAO_L, dist_ant + d)) for d in (-2.0, -1.0, 0.0, 1.0, 2.0)}):
                    v2, e2 = braco(l, pegada(hpos, hrot, bp, br, dist, hrot2)['r'], tr, bp, br, ant[l])
                    nota = e2 + 0.15 * abs(dist - CABO_MAO_L) / 2.0
                    if melhor is None or nota < melhor[0]: melhor = (nota, v2, e2, dist)
                _, v, erro, dist_ant = melhor
            ant[l] = v
            if erro > 1.5: print('  aviso: mão', l, 'a', round(erro, 1), 'px do cabo em', a.name, t)
            dv = v - REPOUSO[l]
            bk[('arm', l)].append(k(dv[:3])); bk[('fore', l)].append(k((dv[3], 0, 0)))
    for ch, ks in hk.items(): a.K('hammer', ch, ks)
    if any(any(abs(x) > 1e-6 for x in k_[1]) for k_ in h2): a.K('martelo', 'rotation', h2)
    for (b, l), ks in bk.items(): a.K(b + '_' + l, 'rotation', ks)
    if torso: a.K('torso', 'rotation', [(k[0], k[1]) + ((k[2],) if len(k) > 2 else ()) for k in torso])
    if body:
        a.K('body', 'position', [(k[0], k[1]) for k in body]); a.K('body', 'rotation', [(k[0], k[2]) for k in body])

# ---------------------------------------------------------------- animações
def anim_guardiao(m):
    """animações v6 (1.9.7): só chaves, sem IK. O martelo é preso ao punho esquerdo; nos golpes a mão direita solta o cabo."""
    W = 2 * math.pi
    # parado: respira curvado, passa o peso de uma perna para a outra, olha em volta
    T = 4.0
    a = Anim(m, 'idle', T, True)
    a.add('torso', 'rotation', lambda t: [-1.5 * math.sin(2 * W * t / T + 0.6), 2 * math.sin(W * t / T), 1.2 * math.sin(W * t / T + 0.4)])
    a.add('body', 'position', lambda t: [0.3 * math.sin(W * t / T), -0.2 + 0.2 * math.cos(2 * W * t / T), 0])
    a.add('body', 'rotation', lambda t: [0, 0, 1.2 * math.sin(W * t / T)])
    a.add('arm_r', 'rotation', lambda t: [1.5 * math.sin(2 * W * t / T + 1.0), 0, 0])
    a.K('head', 'rotation', [(0, (0, 0, 0)), (0.6, (3, 18, 0), 'io'), (1.6, (3, 18, 0)), (2.2, (-2, -14, -2), 'io'), (3.2, (-2, -14, -2)), (4.0, (0, 0, 0), 'io')])
    # andando: passos pesados, sobe e desce, rebola; o martelo arrasta e quica de leve
    T = 1.3
    a = Anim(m, 'walk', T, True)
    for s_, l in ((1, 'r'), (-1, 'l')):
        a.add('leg_' + l, 'rotation', (lambda s_=s_: lambda t: [24 * s_ * math.sin(W * t / T), -5 * s_ * math.sin(W * t / T), 0])())
        a.add('shin_' + l, 'rotation', (lambda s_=s_: lambda t: [-36 * max(0.0, s_ * math.cos(W * t / T)) ** 1.3, 0, 0])())
        a.add('foot_' + l, 'rotation', (lambda s_=s_: lambda t: [14 * max(0.0, s_ * math.cos(W * t / T)) - 8 * s_ * math.sin(W * t / T), 0, 0])())
    a.add('body', 'position', lambda t: [0.4 * math.sin(W * t / T), 0.8 * abs(math.cos(W * t / T)) - 0.6, 0])
    a.add('body', 'rotation', lambda t: [0, 4 * math.sin(W * t / T), 3 * math.sin(W * t / T)])
    a.add('torso', 'rotation', lambda t: [-1.5 + 1.5 * math.cos(2 * W * t / T), -4 * math.sin(W * t / T + 0.4), -2 * math.sin(W * t / T + 0.3)])
    a.add('head', 'rotation', lambda t: [2.5 * math.cos(2 * W * t / T + 0.8), 4 * math.sin(W * t / T + 1.2), 1.5 * math.sin(W * t / T + 1.0)])
    a.add('arm_l', 'rotation', lambda t: [2.5 + 2.5 * math.sin(2 * W * t / T + 0.5), 0, 0])          # martelo quica no chão
    a.add('arm_r', 'rotation', lambda t: [2.5 + 2.5 * math.sin(2 * W * t / T + 0.5), 0, 0])
    golpe_ascendente(m); pancada(m); giro(m); pisao(m)
    a = Anim(m, 'hit', 0.45, False)
    a.K('torso', 'rotation', [(0, (0, 0, 0)), (0.1, (8, -6, 4), 'expoout'), (0.45, (0, 0, 0), 'io')])
    a.K('head', 'rotation', [(0, (0, 0, 0)), (0.1, (-10, 8, 0), 'expoout'), (0.45, (0, 0, 0), 'io')])
    a.K('body', 'position', [(0, (0, 0, 0)), (0.1, (0, 0, 1.2), 'expoout'), (0.45, (0, 0, 0), 'io')])
    # morte: solta o martelo, cai de joelhos e tomba de lado
    a = Anim(m, 'death', 1.6, False)
    a.K('arm_r', 'rotation', [(0, (0, 0, 0)), (0.3, (-10, 0, 15), 'out'), (1.6, (-15, 0, 20))])
    a.K('arm_l', 'rotation', [(0, (0, 0, 0)), (0.3, (12, 0, 0), 'out'), (0.6, (10, 0, 0)), (1.6, (10, 0, 0))])
    a.sym('leg', 'rotation', [(0, (0, 0, 0)), (0.45, (40, 0, 0), 'in'), (1.6, (40, 0, 0))])
    a.sym('shin', 'rotation', [(0, (0, 0, 0)), (0.45, (-45, 0, 0), 'in'), (1.6, (-45, 0, 0))])
    a.K('body', 'position', [(0, (0, 0, 0)), (0.45, (0, -3, 0), 'in'), (1.0, (0, -3, 0)), (1.4, (0, -4, 1), 'in'), (1.6, (0, -4.2, 1))])
    a.K('body', 'rotation', [(0, (0, 0, 0)), (1.0, (0, 0, 0)), (1.4, (0, 0, 30), 'in'), (1.6, (0, 0, 32))])
    a.K('torso', 'rotation', [(0, (0, 0, 0)), (0.5, (-10, 0, 0), 'out'), (1.0, (-14, 0, 0)), (1.6, (-18, 0, 0))])
    a.K('head', 'rotation', [(0, (0, 0, 0)), (0.5, (15, 0, 0)), (1.6, (25, 10, 0))])

def golpe_ascendente(m):
    """golpe ascendente (1,0 s, acerta em 0,45): recolhe o martelo, gira a cintura e varre de baixo para cima na frente,
    jogando o alvo para o alto; a mão direita solta o cabo e abre para equilibrar"""
    a = Anim(m, 'attack', 1.0, False)
    a.K('arm_l', 'rotation', [(0, (0, 0, 0)), (0.3, (-12, 0, 0), 'io'), (0.45, (95, 0, 0), 'in'), (0.6, (108, 0, 0), 'out'), (0.75, (100, 0, 0), 'io'), (1.0, (0, 0, 0), 'io')])
    a.K('fore_l', 'rotation', [(0, (0, 0, 0)), (0.3, (10, 0, 0), 'io'), (0.45, (-10, 0, 0), 'in'), (0.75, (-6, 0, 0), 'io'), (1.0, (0, 0, 0), 'io')])
    a.K('arm_r', 'rotation', [(0, (0, 0, 0)), (0.15, (-20, 0, 25), 'out'), (0.45, (-35, 0, 35), 'io'), (0.8, (-25, 0, 25), 'io'), (1.0, (0, 0, 0), 'io')])
    a.K('fore_r', 'rotation', [(0, (0, 0, 0)), (0.15, (-30, 0, 0), 'out'), (0.8, (-30, 0, 0)), (1.0, (0, 0, 0), 'io')])
    a.K('torso', 'rotation', [(0, (0, 0, 0)), (0.3, (-6, 22, 0), 'io'), (0.45, (12, -18, 0), 'in'), (0.6, (14, -22, 0), 'out'), (1.0, (0, 0, 0), 'io')])
    a.K('body', 'position', [(0, (0, 0, 0)), (0.3, (0, -1.2, 0.8), 'io'), (0.45, (0, 0.4, -1.2), 'in'), (0.6, (0, 0.5, -1.4), 'out'), (1.0, (0, 0, 0), 'io')])
    a.K('leg_r', 'rotation', [(0, (0, 0, 0)), (0.3, (10, 0, 0), 'io'), (0.45, (-14, 0, 0), 'in'), (1.0, (0, 0, 0), 'io')])
    a.K('leg_l', 'rotation', [(0, (0, 0, 0)), (0.3, (-10, 0, 0), 'io'), (0.45, (14, 0, 0), 'in'), (1.0, (0, 0, 0), 'io')])
    a.K('head', 'rotation', [(0, (0, 0, 0)), (0.3, (6, -10, 0), 'io'), (0.5, (-10, 8, 0), 'in'), (1.0, (0, 0, 0), 'io')])

def pancada(m):
    """pancada (1,2 s, acerta em 0,7): ergue o martelo com um braço até em cima, segura um instante e desce com tudo,
    batendo a cabeça do martelo no chão bem onde ela fica apoiada; o martelo quica e o corpo sente o impacto"""
    a = Anim(m, 'smash', 1.2, False)
    a.K('arm_l', 'rotation', [(0, (0, 0, 0)), (0.5, (150, 0, 0), 'out'), (0.58, (154, 0, 0), 'io'), (0.7, (0, 0, 0), 'in'), (0.77, (9, 0, 0), 'out'),
                              (0.85, (0, 0, 0), 'in'), (0.9, (3, 0, 0), 'out'), (0.95, (0, 0, 0), 'in'), (1.2, (0, 0, 0))])
    a.K('fore_l', 'rotation', [(0, (0, 0, 0)), (0.5, (-25, 0, 0), 'out'), (0.58, (-28, 0, 0)), (0.7, (0, 0, 0), 'in'), (1.2, (0, 0, 0))])
    a.K('arm_r', 'rotation', [(0, (0, 0, 0)), (0.2, (-15, 0, 20), 'out'), (0.58, (-25, 0, 30), 'io'), (0.7, (-5, 0, 15), 'in'), (1.2, (0, 0, 0), 'io')])
    a.K('fore_r', 'rotation', [(0, (0, 0, 0)), (0.2, (-35, 0, 0), 'out'), (0.7, (-35, 0, 0)), (1.2, (0, 0, 0), 'io')])
    a.K('torso', 'rotation', [(0, (0, 0, 0)), (0.5, (14, -10, 0), 'out'), (0.58, (16, -12, 0), 'io'), (0.7, (-14, 6, 0), 'in'), (0.8, (-11, 4, 0), 'out'), (1.2, (0, 0, 0), 'io')])
    a.K('body', 'position', [(0, (0, 0, 0)), (0.5, (0, 0.6, 0.8), 'out'), (0.7, (0, -2.2, -0.8), 'in'), (0.78, (0, -1.5, -0.8), 'out'), (0.9, (0, -1.8, -0.8), 'io'), (1.2, (0, 0, 0), 'io')])
    a.sym('shin', 'rotation', [(0, (0, 0, 0)), (0.7, (-16, 0, 0), 'in'), (0.9, (-14, 0, 0), 'io'), (1.2, (0, 0, 0), 'io')])
    a.sym('leg', 'rotation', [(0, (0, 0, 0)), (0.7, (10, 0, 0), 'in'), (0.9, (9, 0, 0), 'io'), (1.2, (0, 0, 0), 'io')])
    a.K('head', 'rotation', [(0, (0, 0, 0)), (0.5, (-10, 0, 0), 'out'), (0.7, (12, 0, 0), 'in'), (1.2, (0, 0, 0), 'io')])

def giro(m):
    """giro (1,1 s, acerta de 0,35 a 0,75): ergue o martelo do chão e dá uma volta inteira no lugar com ele esticado,
    acertando tudo em volta; termina na mesma posição de antes (sem desfazer a volta)"""
    a = Anim(m, 'spin', 1.1, False)
    a.K('root', 'rotation', [(0, (0, 0, 0)), (0.25, (0, 25, 0), 'io'), (0.8, (0, -360, 0), 'io'), (1.1, (0, -360, 0))])   # -360 = mesma pose (o controle zera sem transição)
    a.K('arm_l', 'rotation', [(0, (0, 0, 0)), (0.25, (30, 0, 0), 'out'), (0.8, (36, 0, 0)), (1.1, (0, 0, 0), 'io')])
    a.K('arm_r', 'rotation', [(0, (0, 0, 0)), (0.2, (-20, 0, 30), 'out'), (0.8, (-25, 0, 35)), (1.1, (0, 0, 0), 'io')])
    a.K('fore_r', 'rotation', [(0, (0, 0, 0)), (0.2, (-30, 0, 0), 'out'), (0.8, (-30, 0, 0)), (1.1, (0, 0, 0), 'io')])
    a.K('torso', 'rotation', [(0, (0, 0, 0)), (0.25, (-6, 15, 0), 'io'), (0.5, (6, -12, 5), 'io'), (0.8, (4, -8, 0), 'io'), (1.1, (0, 0, 0), 'io')])
    a.K('body', 'position', [(0, (0, 0, 0)), (0.25, (0, -1.4, 0), 'io'), (0.5, (0, -0.6, 0), 'io'), (0.8, (0, -1.2, 0), 'io'), (1.1, (0, 0, 0), 'io')])
    a.sym('shin', 'rotation', [(0, (0, 0, 0)), (0.25, (-16, 0, 0), 'io'), (0.8, (-14, 0, 0)), (1.1, (0, 0, 0), 'io')])
    a.sym('leg', 'rotation', [(0, (0, 0, 0)), (0.25, (10, 0, 0), 'io'), (0.8, (9, 0, 0)), (1.1, (0, 0, 0), 'io')])

def pisao(m):
    """pisão sísmico (1,2 s, acerta em 0,62): levanta o pé direito bem alto, ergue o martelo um pouco e desce os dois ao
    mesmo tempo; sai uma onda pelo chão (quem pula na hora escapa)"""
    a = Anim(m, 'stomp', 1.2, False)
    a.K('leg_r', 'rotation', [(0, (0, 0, 0)), (0.45, (62, 0, -6), 'out'), (0.52, (64, 0, -6)), (0.62, (-2, 0, 0), 'in'), (0.9, (0, 0, 0)), (1.2, (0, 0, 0))])
    a.K('shin_r', 'rotation', [(0, (0, 0, 0)), (0.45, (-68, 0, 0), 'out'), (0.52, (-70, 0, 0)), (0.62, (0, 0, 0), 'in'), (1.2, (0, 0, 0))])
    a.K('foot_r', 'rotation', [(0, (0, 0, 0)), (0.45, (10, 0, 0), 'out'), (0.62, (0, 0, 0), 'in'), (1.2, (0, 0, 0))])
    a.K('leg_l', 'rotation', [(0, (0, 0, 0)), (0.45, (6, 0, 6), 'out'), (0.62, (14, 0, 0), 'in'), (0.9, (12, 0, 0), 'io'), (1.2, (0, 0, 0), 'io')])
    a.K('shin_l', 'rotation', [(0, (0, 0, 0)), (0.45, (-8, 0, 0), 'out'), (0.62, (-22, 0, 0), 'in'), (0.9, (-18, 0, 0), 'io'), (1.2, (0, 0, 0), 'io')])
    a.K('body', 'position', [(0, (0, 0, 0)), (0.45, (1.2, 1.2, 0), 'out'), (0.62, (0, -2.4, 0), 'in'), (0.7, (0, -1.6, 0), 'out'), (0.9, (0, -2, 0), 'io'), (1.2, (0, 0, 0), 'io')])
    a.K('body', 'rotation', [(0, (0, 0, 0)), (0.45, (0, 0, -7), 'out'), (0.62, (0, 0, 2), 'in'), (1.2, (0, 0, 0), 'io')])
    a.K('torso', 'rotation', [(0, (0, 0, 0)), (0.45, (8, 0, 4), 'out'), (0.62, (-12, 0, -2), 'in'), (0.72, (-9, 0, 0), 'out'), (1.2, (0, 0, 0), 'io')])
    a.K('arm_l', 'rotation', [(0, (0, 0, 0)), (0.45, (38, 0, 0), 'out'), (0.62, (0, 0, 0), 'in'), (0.69, (7, 0, 0), 'out'), (0.78, (0, 0, 0), 'in'), (1.2, (0, 0, 0))])
    a.K('arm_r', 'rotation', [(0, (0, 0, 0)), (0.3, (-15, 0, 25), 'out'), (0.62, (-5, 0, 20), 'in'), (1.2, (0, 0, 0), 'io')])
    a.K('fore_r', 'rotation', [(0, (0, 0, 0)), (0.3, (-30, 0, 0), 'out'), (0.9, (-30, 0, 0)), (1.2, (0, 0, 0), 'io')])
    a.K('head', 'rotation', [(0, (0, 0, 0)), (0.45, (-8, 0, 0), 'out'), (0.62, (10, 0, 0), 'in'), (1.2, (0, 0, 0), 'io')])

# ---------------------------------------------------------------- trajetórias dos golpes
def _Rx(a): a = math.radians(a); return np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
def _Ry(b): b = math.radians(b); return np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
def _Rz(c): c = math.radians(c); return np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])

def _euler(Rm):
    """ângulos (rx, ry, rz) no formato do motor (R = Z·Y·X)"""
    b = math.asin(max(-1.0, min(1.0, -Rm[2, 0])))
    a = math.atan2(Rm[2, 1], Rm[2, 2]); c = math.atan2(Rm[1, 0], Rm[0, 0])
    return np.degrees([a, b, c])

def _cantos_cabeca():
    px, py, pz = MARTELO_PIV; cw, ch, cd = CAB; hx0 = px - CABO - cw
    return [np.array([x, y, z]) for x in (hx0, hx0 + cw) for y in (0.0, ch) for z in (pz - cd / 2, pz + cd / 2)]

def _ease(u, tipo):
    u = min(max(u, 0.0), 1.0)
    if tipo == 'io': return u * u * (3 - 2 * u)
    if tipo == 'in': return u ** 3
    if tipo == 'out': return 1 - (1 - u) ** 3
    if tipo == 'back': s_ = 1.6; v = u - 1; return 1 + (s_ + 1) * v ** 3 + s_ * v ** 2
    return u

def curva(chaves, t):
    """chaves = [(t, valor, ease)] com valor escalar ou vetor; interpola com a curva da chave de chegada"""
    if t <= chaves[0][0]: return np.array(chaves[0][1], float)
    for (t0, v0, _), (t1, v1, e) in zip(chaves, chaves[1:]):
        if t <= t1:
            u = _ease((t - t0) / ((t1 - t0) or 1), e)
            return np.array(v0, float) * (1 - u) + np.array(v1, float) * u
    return np.array(chaves[-1][1], float)

def trajetoria(a, dur, pegador, rotacao, torso=None, corpo=None, raiz=None, fps=30, giro=None):
    """pegador(t) -> ponto da mão da ponta do cabo (espaço do corpo); rotacao(t) -> matriz 3x3 do martelo (absoluta);
    torso(t)/corpo(t) -> ângulos e (pos, rot); raiz(t) -> deslocamento do personagem inteiro (pulo).
    Gera chaves densas do martelo (com a cabeça sempre acima do chão) e das mãos por IK."""
    rest = np.array(MARTELO_ROT); P = np.array(MARTELO_PIV)
    n = int(round(dur * fps)); chaves = []; tor = []; bod = []
    ant = None
    for i in range(n + 1):
        t = round(dur * i / n, 4)
        Rm = rotacao(t); g = np.array(pegador(t), float)
        psi = float(giro(t)) if giro else float(rest[1])
        e = _euler(_Ry(-psi) @ Rm)                                       # balanço, relativo ao giro no chão
        if ant is not None: e = ant + ((e - ant + 180) % 360 - 180)      # sem saltos de 360°
        ant = e
        # cabeça do martelo nunca abaixo do chão (conta o pulo e o corpo)
        dy = (raiz(t)[1] if raiz else 0) + (corpo(t)[0][1] if corpo else 0)
        piso = min(float((Rm @ (c - P))[1] + g[1]) for c in _cantos_cabeca()) + dy
        if piso < 0.2: g = g + np.array([0, 0.2 - piso, 0])
        chaves.append((t, tuple(g - P), (0.0, psi - float(rest[1]), 0.0), None, tuple(e)))
        if torso: tor.append((t, tuple(torso(t))))
        if corpo: p_, r_ = corpo(t); bod.append((t, tuple(p_), tuple(r_)))
    golpe(a, chaves, torso=tor or None, body=bod or None)
    if raiz: a.K('root', 'position', [(round(dur * i / n, 4), tuple(float(x) for x in raiz(dur * i / n))) for i in range(n + 1)])

def _dir(Rm): return Rm @ np.array([-1.0, 0, 0])

def golpe_de_lado(m):
    """golpe de lado (1,0 s, acerta em 0,5): leva o martelo para trás pela direita, gira a cintura e varre na frente
    da direita para a esquerda, com o martelo deitado na altura da cintura; depois volta a apoiar no chão"""
    a = Anim(m, 'attack', 1.0, False)
    az = [(0, -20, None), (0.32, 55, 'out'), (0.42, 40, 'in'), (0.52, -95, 'in'), (0.66, -160, 'out'), (1.0, -20, 'io')]
    el = [(0, -10, None), (0.32, -6, 'out'), (0.42, -4, None), (0.52, 0, None), (0.66, 4, 'out'), (1.0, -10, 'io')]
    rol = [(0, 0, None), (0.32, 20, 'out'), (0.52, 0, 'in'), (0.66, -15, 'out'), (1.0, 0, 'io')]
    centro = [(0, (9, 14.2, -6), None), (0.32, (2, 15.5, 2), 'out'), (0.52, (1, 15, -6), 'in'), (0.66, (5, 15, -3), 'out'), (1.0, (9, 14.2, -6), 'io')]
    rot = lambda t: _Ry(float(curva(az, t))) @ _Rz(-float(curva(el, t))) @ _Rx(float(curva(rol, t)))
    tw = [(0, (0, 0, 0), None), (0.32, (4, 38, 0), 'out'), (0.42, (3, 30, 0), None), (0.52, (-6, -25, 0), 'in'), (0.66, (-6, -42, 0), 'out'), (1.0, (0, 0, 0), 'io')]
    bd = [(0, (0, 0, 0), None), (0.32, (0, -0.6, 1), 'out'), (0.52, (0, -1.2, -1.5), 'in'), (0.66, (0, -1.2, -2), 'out'), (1.0, (0, 0, 0), 'io')]
    trajetoria(a, 1.0, lambda t: curva(centro, t), rot, torso=lambda t: curva(tw, t),
               corpo=lambda t: (curva(bd, t), np.array([0, float(curva(tw, t)[1]) * 0.35, 0])), giro=lambda t: curva(az, t))
    a.K('leg_r', 'rotation', [(0, (0, 0, 0)), (0.32, (8, 0, 0)), (0.52, (-16, 0, 0), 'expoin'), (1.0, (0, 0, 0))])
    a.K('leg_l', 'rotation', [(0, (0, 0, 0)), (0.32, (-8, 0, 0)), (0.52, (16, 0, 0), 'expoin'), (1.0, (0, 0, 0))])

def martelada(m):
    """martelada (1,2 s, acerta em 0,62): vira o martelo para a frente, ergue por cima da cabeça até as costas e desce
    com tudo na frente, cravando no chão; segura um instante e volta"""
    a = Anim(m, 'smash', 1.2, False)
    gira = [(0, -20, None), (0.2, -90, 'io'), (0.92, -90, None), (1.2, -20, 'io')]
    ang = [(0, 0, None), (0.2, 15, 'io'), (0.48, 150, 'out'), (0.54, 155, None), (0.62, -28, 'in'), (0.69, -21, 'out'), (0.77, -28, 'in'), (0.92, -27, None), (1.2, 0, 'io')]
    volta = [(0, 0, None), (0.92, 0, None), (1.2, 1, 'io')]
    centro = [(0, (9, 14.2, -6), None), (0.2, (2, 16, -6), 'io'), (0.48, (0, 31, -1), 'out'), (0.54, (0, 31.5, 0), None), (0.62, (0, 14, -7), 'in'),
              (0.92, (0, 14, -7), None), (1.2, (9, 14.2, -6), 'io')]
    def rot(t):
        g = float(curva(gira, t))
        return _Ry(g) @ _Rz(-float(curva(ang, t)))                    # ergue no plano do giro
    tw = [(0, (0, 0, 0), None), (0.48, (16, 0, 0), 'out'), (0.54, (18, 0, 0), None), (0.62, (-26, 0, 0), 'in'), (0.92, (-24, 0, 0), None), (1.2, (0, 0, 0), 'io')]
    bd = [(0, (0, 0, 0), None), (0.48, (0, 0.8, 1), 'out'), (0.62, (0, -2.6, -1.5), 'in'), (0.7, (0, -1.8, -1.5), 'out'), (0.92, (0, -2.1, -1.5), 'io'), (1.2, (0, 0, 0), 'io')]
    trajetoria(a, 1.2, lambda t: curva(centro, t), rot, torso=lambda t: curva(tw, t), corpo=lambda t: (curva(bd, t), np.zeros(3)),
               giro=lambda t: curva(gira, t))
    a.sym('leg', 'rotation', [(0, (0, 0, 0)), (0.62, (14, 0, 0), 'expoin'), (0.92, (14, 0, 0)), (1.2, (0, 0, 0))])
    a.sym('shin', 'rotation', [(0, (0, 0, 0)), (0.62, (-22, 0, 0), 'expoin'), (0.92, (-22, 0, 0)), (1.2, (0, 0, 0))])

def salto(m):
    """salto com martelada (1,7 s, acerta em 1,0): agacha com o martelo para trás, pula erguendo o martelo por cima
    da cabeça e cai batendo no chão na frente; o impacto abaixa o corpo; depois levanta"""
    a = Anim(m, 'slam', 1.7, False)
    gira = [(0, -20, None), (0.3, -90, 'io'), (1.38, -90, None), (1.7, -20, 'io')]
    ang = [(0, 0, None), (0.3, -40, 'io'), (0.42, -42, None), (0.78, 160, 'out'), (0.86, 165, None), (1.0, -30, 'in'), (1.08, -22, 'out'), (1.17, -30, 'in'), (1.38, -29, None), (1.7, 0, 'io')]
    centro = [(0, (9, 14.2, -6), None), (0.3, (2, 11, 2), 'io'), (0.42, (2, 11, 2.5), None), (0.78, (0, 32, -1), 'out'), (0.86, (0, 32.5, 0), None),
              (1.0, (0, 13, -8), 'in'), (1.38, (0, 13, -8), None), (1.7, (9, 14.2, -6), 'io')]
    def rot(t):
        return _Ry(float(curva(gira, t))) @ _Rz(-float(curva(ang, t)))
    tw = [(0, (0, 0, 0), None), (0.3, (-18, 0, 0), 'io'), (0.42, (-20, 0, 0), None), (0.78, (16, 0, 0), 'out'), (1.0, (-30, 0, 0), 'in'), (1.38, (-28, 0, 0), None), (1.7, (0, 0, 0), 'io')]
    bd = [(0, (0, 0, 0), None), (0.3, (0, -3, 0), 'io'), (0.42, (0, -3.2, 0), None), (0.6, (0, 0.5, 0), 'out'), (1.0, (0, -3.6, -1), 'in'), (1.1, (0, -2.6, -1), 'out'), (1.38, (0, -3, -1), 'io'), (1.7, (0, 0, 0), 'io')]
    pulo = [(0, (0, 0, 0), None), (0.42, (0, 0, 0), None), (0.7, (0, 11, 0), 'out'), (1.0, (0, 0, 0), 'in'), (1.7, (0, 0, 0), None)]
    trajetoria(a, 1.7, lambda t: curva(centro, t), rot, torso=lambda t: curva(tw, t), corpo=lambda t: (curva(bd, t), np.zeros(3)),
               raiz=lambda t: curva(pulo, t), giro=lambda t: curva(gira, t))
    a.sym('leg', 'rotation', [(0, (0, 0, 0)), (0.3, (34, 0, 0), 'io'), (0.42, (36, 0, 0)), (0.65, (-12, 0, 0), 'out'), (1.0, (30, 0, 0), 'in'), (1.38, (30, 0, 0)), (1.7, (0, 0, 0), 'io')])
    a.sym('shin', 'rotation', [(0, (0, 0, 0)), (0.3, (-52, 0, 0), 'io'), (0.42, (-55, 0, 0)), (0.65, (6, 0, 0), 'out'), (1.0, (-48, 0, 0), 'in'), (1.38, (-48, 0, 0)), (1.7, (0, 0, 0), 'io')])
    a.sym('foot', 'rotation', [(0, (0, 0, 0)), (0.3, (18, 0, 0), 'io'), (0.42, (19, 0, 0)), (0.65, (6, 0, 0)), (1.0, (18, 0, 0), 'in'), (1.38, (18, 0, 0)), (1.7, (0, 0, 0), 'io')])
