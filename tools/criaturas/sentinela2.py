# Sentinela Fantasma v2 (1.9.8): espectro encapuzado que flutua. Capuz fundo com olhos acesos e coroa de cristais,
# manto em três camadas que termina em tiras rasgadas (cada camada balança atrasada), mangas largas com mãos de osso,
# um cajado com um orbe de cristal preso num engaste e fragmentos de ametista girando em volta.
# Sem IK: o cajado é filho da mão direita. Espaço de design = Blockbench (frente -Z, direita em x<0).
import math, random
from motor import Modelo, Anim, P, hx, ramp, pal, pintar_pano, pintar_cristal, pintar_calcita

LADOS = ((-1, 'r'), (1, 'l'))
def x0(s, x, w): return x - w if s < 0 else x
Y0 = 7.0                                   # flutua: a ponta das tiras fica a ~1 bloco do chão
PANO = P['pano']; OURO = P['ouro']; CAL = P['calcita']

# ---------------------------------------------------------------- pintura (densidade 2)
def manto(f): pintar_pano(f, barra=False)
def manto_borda(f):
    pintar_pano(f, barra=False)
    for x in range(f.w): f.S(x, f.h - 1, ramp(CAL, 3.0)); f.S(x, f.h - 2, ramp(CAL, 2.2))
def frente_manto(f):
    """frente do tronco: abertura do manto com fecho de cristal e friso de calcita"""
    pintar_pano(f, barra=False); W, H = f.w, f.h; d = getattr(f, 'd', 1)
    cx = W // 2
    for y in range(H):
        for x in (cx - d, cx): f.S(x, y, ramp(PANO, 0.8))
        f.S(cx - d - 1, y, ramp(CAL, 2.6)); f.S(cx + d, y, ramp(CAL, 2.6))
    for y in range(int(H * 0.15), int(H * 0.15) + 3 * d):           # fecho de cristal
        for x in range(cx - 2 * d, cx + 2 * d): f.S(x, y, ramp(P['ametista'], 5.5 + (y % 2)), 255)
def frente_aberta(f):
    pintar_pano(f, barra=False); W, H = f.w, f.h; d = getattr(f, 'd', 1); cx = W // 2
    for y in range(H):
        for x in (cx - d, cx): f.S(x, y, ramp(PANO, 0.8))
        f.S(cx - d - 1, y, ramp(CAL, 2.6)); f.S(cx + d, y, ramp(CAL, 2.6))

def gola(f):
    pintar_pano(f, barra=False)
    for x in range(f.w):
        f.S(x, f.h - 1, ramp(CAL, 3.0)); f.S(x, 0, ramp(CAL, 2.2))
def capuz_rosto(f):
    """abertura do capuz: escuridão funda, dois olhos acesos e um brilho fraco por baixo"""
    pintar_pano(f, barra=False, dobras=False); W, H = f.w, f.h; d = getattr(f, 'd', 1)
    for y in range(H):
        for x in range(W):
            bx, by = min(x, W - 1 - x), y
            if bx >= d and by >= d * 1.5:
                prof = min(bx, by) / d
                f.S(x, y, hx('06030a') if prof > 1.6 else ramp(PANO, 0.6))
            if (bx == d or by == int(d * 1.5)) and by >= d * 1.5 - 1 and bx >= d: f.S(x, y, ramp(CAL, 2.8))
    for cx in (W * 0.33, W * 0.67):
        for y in range(H):
            for x in range(W):
                dx, dy = abs(x + 0.5 - cx) / d, abs(y + 0.5 - H * 0.48) / d
                if dx < 0.9 and dy < 0.6: f.S(x, y, P['olho'][3], 255)
                elif dx < 1.5 and dy < 1.0: f.S(x, y, P['olho'][1], 160)
    for x in range(int(W * 0.3), int(W * 0.7)):
        f.S(x, int(H * 0.8), P['olho'][0], 90)
def cabo(f):
    rng = random.Random(f.k)
    for y in range(f.h):
        for x in range(f.w):
            f.S(x, y, ramp(pal('1c1222', '2a1a30', '3a2540', '4c3252'), 1.6 + f.luz + (rng.random() - 0.5) * 0.8))
    for y in range(0, f.h, 6):
        for x in range(f.w): f.S(x, y, ramp(OURO, 3.2))
def orbe(f):
    cx, cy = (f.w - 1) / 2, (f.h - 1) / 2
    for y in range(f.h):
        for x in range(f.w):
            r = math.hypot(x - cx, y - cy) / max(1, f.w / 2)
            f.S(x, y, ramp(P['ametista'], 7.4 - r * 3), 255)
def osso(f):
    pintar_calcita(f)

# ---------------------------------------------------------------- modelo
def sentinela():
    m = Modelo('phantom_sentinel', 512, 256, bounds=(2.6, 2.7))
    m.bone('root', None, (0, 0, 0))
    m.bone('body', 'root', (0, Y0 + 14, 0))
    m.cube('body', -5.0, Y0 + 13, -3.6, 10, 10, 7.2, 'manto', faces={'north': 'frente_manto'})
    m.bone('saia1', 'body', (0, Y0 + 13, 0))
    m.cube('saia1', -6.0, Y0 + 7, -4.4, 12, 6.2, 8.8, 'manto', faces={'north': 'frente_aberta'})
    m.bone('saia2', 'saia1', (0, Y0 + 7, 0))
    m.cube('saia2', -5.4, Y0 + 1.4, -4.0, 10.8, 5.8, 8.0, 'manto_borda', faces={'north': 'frente_aberta'})
    m.bone('saia3', 'saia2', (0, Y0 + 1.5, 0))
    rng = random.Random(7)
    for k in range(10):                                         # tiras rasgadas de comprimentos diferentes
        a = k / 10 * 2 * math.pi; cx, cz = math.sin(a) * 4.2, math.cos(a) * 3.4
        h = 4.5 + rng.random() * 3.5
        m.cube('saia3', cx - 1.2, Y0 + 1.6 - h, cz - 0.6, 2.4, h, 1.2, 'manto', rot=(-math.cos(a) * 8, 0, math.sin(a) * 8), piv=(cx, Y0 + 1.6, cz))
    m.cube('body', -7.6, Y0 + 20.4, -5.0, 15.2, 3.6, 10, 'gola')                   # capa dos ombros
    for s, l in LADOS:
        for (dx, dz, h, rx, rz) in ((0, 0, 5.5, 0, 28), (2.0, -1.6, 4.0, -18, 55), (1.4, 1.8, 3.6, 22, 48)):
            m.cristal('body', s * (6.2 + dx), Y0 + 23.6, dz, 2.0, h, rx=rx, rz=-s * rz)
    m.bone('head', 'body', (0, Y0 + 23.5, 0))
    m.cube('head', -4.6, Y0 + 23.6, -5.4, 9.2, 9.2, 9.6, 'manto', faces={'north': 'capuz_rosto'})
    m.cube('head', -3.4, Y0 + 32.6, -3.4, 6.8, 1.8, 7.4, 'manto')                    # ponta do capuz
    m.cube('head', -2.2, Y0 + 34.2, -0.6, 4.4, 1.6, 4.6, 'manto')
    m.bone('coroa', 'head', (0, Y0 + 33, 1))
    for (cx, cz, w, h, rx, rz) in ((0, 1.5, 2.2, 6.5, 20, 0), (-2.6, 1.0, 1.7, 4.8, 15, 28), (2.6, 1.0, 1.7, 5.0, 15, -28),
                                   (-4.2, 0.2, 1.4, 3.6, 5, 55), (4.2, 0.2, 1.4, 3.6, 5, -55)):
        m.cristal('coroa', cx, Y0 + 32.6, cz, w, h, rx=rx, rz=rz)
    for s, l in LADOS:                                                              # mangas largas e mãos de osso
        m.bone('arm_' + l, 'body', (s * 6.4, Y0 + 21.5, 0), (0, 0, s * 12) if l == 'r' else (0, 0, 0))
        m.cube('arm_' + l, x0(s, s * 5.4, 3.6), Y0 + 16, -2.2, 3.6, 6.4, 4.4, 'manto')
        m.bone('fore_' + l, 'arm_' + l, (s * 7.2, Y0 + 16.2, 0))
        m.cube('fore_' + l, s * 7.2 - 2.6, Y0 + 9.6, -2.8, 5.2, 6.8, 5.6, 'manto_borda')   # manga em sino
        m.cube('fore_' + l, s * 7.2 - 1.2, Y0 + 7.4, -1.3, 2.4, 2.4, 2.6, 'osso')
        for k in range(3): m.cube('fore_' + l, s * 7.2 - 1.1 + k * 0.8, Y0 + 5.6, -1.4, 0.5, 2.0, 0.5, 'osso')
    # cajado na mão direita: cabo escuro com anéis de ouro, engaste de cristal e o orbe aceso
    hx_, hy, hz = -7.2, Y0 + 8.6, -0.2
    m.bone('staff', 'fore_r', (hx_, hy, hz), (0, 0, 12))           # desfaz a inclinação do braço: cajado de pé
    m.cube('staff', hx_ - 0.7, hy - 8, hz - 0.7, 1.4, 28, 1.4, 'cabo')
    for (dx, dz, rz, rx) in ((-1.4, 0, 25, 0), (1.4, 0, -25, 0), (0, -1.4, 0, -25), (0, 1.4, 0, 25)):
        m.cristal('staff', hx_ + dx * 0.6, hy + 19.4, hz + dz * 0.6, 1.0, 4.6, rx=rx, rz=rz)
    m.bone('orb', 'staff', (hx_, hy + 22.0, hz))
    m.cube('orb', hx_ - 1.6, hy + 20.4, hz - 1.6, 3.2, 3.2, 3.2, 'orbe')
    m.cristal('staff', hx_, hy - 8, hz, 1.2, 2.6, rx=180)
    # fragmentos girando em volta
    m.bone('orbita', 'root', (0, Y0 + 14, 0))
    for k in range(4):
        a = k / 4 * 2 * math.pi
        m.cristal('orbita', math.sin(a) * 11, Y0 + 12 + (k % 2) * 4, math.cos(a) * 11, 1.6, 3.4, rx=math.cos(a) * 25, rz=-math.sin(a) * 25)
    m.pintar({'manto': manto, 'manto_borda': manto_borda, 'frente_manto': frente_manto, 'frente_aberta': frente_aberta, 'gola': gola, 'capuz_rosto': capuz_rosto,
              'cabo': cabo, 'orbe': orbe, 'osso': osso}, densidade=2)
    anim_sentinela(m)
    return m

# ---------------------------------------------------------------- animações (só chaves e ondas, sem IK)
def anim_sentinela(m):
    W = 2 * math.pi
    # parada: flutua, o manto ondula em camadas atrasadas, os fragmentos giram, o orbe pulsa
    T = 3.0
    a = Anim(m, 'idle', T, True)
    a.add('root', 'position', lambda t: [0, 1.3 * math.sin(W * t / T), 0])
    a.add('body', 'rotation', lambda t: [2 * math.sin(W * t / T + 0.6), 0, 1.4 * math.sin(W * t / T + 1.1)])
    for k, b in enumerate(('saia1', 'saia2', 'saia3')):
        a.add(b, 'rotation', (lambda k=k: lambda t: [-(3 + 2 * k) * math.sin(W * t / T + 1.0 + 0.6 * k), 0, -(2 + k) * math.sin(W * t / T + 1.6 + 0.6 * k)])())
    a.add('head', 'rotation', lambda t: [3 * math.sin(W * t / T + 1.4), 12 * math.sin(W * t / (T * 2) * 2 + 0.3), 0])
    a.add('arm_r', 'rotation', lambda t: [4 + 2 * math.sin(W * t / T + 0.8), 0, 0])
    a.add('arm_l', 'rotation', lambda t: [2 * math.sin(W * t / T + 1.2), 0, -3 + 2 * math.sin(W * t / T + 1.2)])
    a.add('orbita', 'rotation', lambda t: [0, -360 * t / T, 0])
    a.add('orb', 'scale', lambda t: [0.12 * max(0.0, math.sin(W * t / T * 2)), 0.12 * max(0.0, math.sin(W * t / T * 2)), 0.12 * max(0.0, math.sin(W * t / T * 2))])
    a.add('coroa', 'rotation', lambda t: [0, 4 * math.sin(W * t / T), 0])
    # deslizando: inclina para a frente, o manto e as tiras arrastam para trás
    T = 2.0
    a = Anim(m, 'walk', T, True)
    a.add('root', 'position', lambda t: [0, 1.0 * math.sin(W * t / T), 0])
    a.add('body', 'rotation', lambda t: [-12 + 1.5 * math.sin(W * t / T), 0, 2 * math.sin(W * t / T + 0.5)])
    for k, b in enumerate(('saia1', 'saia2', 'saia3')):
        a.add(b, 'rotation', (lambda k=k: lambda t: [8 + 4 * k + (3 + k) * math.sin(W * t / T * 2 + 0.7 * k), 0, (2 + k) * math.sin(W * t / T + 0.6 * k)])())
    a.add('head', 'rotation', lambda t: [10, 0, 0])
    a.add('arm_r', 'rotation', lambda t: [10, 0, 0]); a.add('arm_l', 'rotation', lambda t: [-6 + 3 * math.sin(W * t / T), 0, -6])
    a.add('orbita', 'rotation', lambda t: [0, -360 * t / T, 0])
    # rajada: ergue o cajado para a frente, o orbe incha e solta a rajada em 0,45 s
    a = Anim(m, 'attack', 0.9, False)
    a.K('arm_r', 'rotation', [(0, (0, 0, 0)), (0.3, (-25, 0, 10), 'out'), (0.45, (70, 0, 0), 'expoin'), (0.6, (64, 0, 0), 'out'), (0.9, (0, 0, 0), 'io')])
    a.K('staff', 'rotation', [(0, (0, 0, 0)), (0.3, (10, 0, 0), 'out'), (0.45, (-55, 0, 0), 'expoin'), (0.6, (-50, 0, 0)), (0.9, (0, 0, 0), 'io')])
    a.K('arm_l', 'rotation', [(0, (0, 0, 0)), (0.3, (30, 0, -25), 'out'), (0.45, (55, 0, -10), 'expoin'), (0.9, (0, 0, 0), 'io')])
    a.K('orb', 'scale', [(0, (0, 0, 0)), (0.42, (0.7, 0.7, 0.7), 'in'), (0.48, (-0.2, -0.2, -0.2), 'expoout'), (0.9, (0, 0, 0), 'io')])
    a.K('body', 'rotation', [(0, (0, 0, 0)), (0.3, (8, 15, 0), 'out'), (0.45, (-10, -8, 0), 'expoin'), (0.9, (0, 0, 0), 'io')])
    a.K('saia1', 'rotation', [(0, (0, 0, 0)), (0.45, (0, 0, 0)), (0.6, (14, 0, 0), 'expoout'), (0.9, (0, 0, 0), 'io')])
    a.K('saia2', 'rotation', [(0, (0, 0, 0)), (0.5, (0, 0, 0)), (0.66, (12, 0, 0), 'expoout'), (0.9, (0, 0, 0), 'io')])
    a.K('root', 'position', [(0, (0, 0, 0)), (0.3, (0, 1.5, 1), 'out'), (0.45, (0, 0.5, -1.5), 'expoin'), (0.9, (0, 0, 0), 'io')])
    # leque: ergue o cajado acima da cabeça, carrega, e varre da direita para a esquerda soltando 3 rajadas (0,7 s)
    a = Anim(m, 'volley', 1.4, False)
    a.K('arm_r', 'rotation', [(0, (0, 0, 0)), (0.5, (-150, 0, -10), 'out'), (0.62, (-155, 0, -10)), (0.7, (60, 0, 25), 'expoin'), (0.85, (70, 0, -25), 'io'), (1.4, (0, 0, 0), 'io')])
    a.K('staff', 'rotation', [(0, (0, 0, 0)), (0.5, (20, 0, 0), 'out'), (0.7, (-50, 0, 0), 'expoin'), (0.85, (-50, 0, 0)), (1.4, (0, 0, 0), 'io')])
    a.K('arm_l', 'rotation', [(0, (0, 0, 0)), (0.5, (-120, 0, 20), 'out'), (0.7, (40, 0, -30), 'expoin'), (1.4, (0, 0, 0), 'io')])
    a.K('orb', 'scale', [(0, (0, 0, 0)), (0.6, (1.0, 1.0, 1.0), 'in'), (0.7, (0.6, 0.6, 0.6), 'out'), (0.75, (0.8, 0.8, 0.8)), (0.8, (0.5, 0.5, 0.5)), (0.85, (0.6, 0.6, 0.6)), (1.0, (0, 0, 0), 'io')])
    a.K('body', 'rotation', [(0, (0, 0, 0)), (0.5, (14, 0, 0), 'out'), (0.7, (-12, 20, 0), 'expoin'), (0.85, (-12, -20, 0), 'io'), (1.4, (0, 0, 0), 'io')])
    a.K('head', 'rotation', [(0, (0, 0, 0)), (0.5, (-20, 0, 0), 'out'), (0.7, (10, 0, 0), 'expoin'), (1.4, (0, 0, 0), 'io')])
    a.K('root', 'position', [(0, (0, 0, 0)), (0.6, (0, 3, 1.5), 'out'), (0.7, (0, 1.5, -1), 'expoin'), (1.4, (0, 0, 0), 'io')])
    a.K('orbita', 'rotation', [(0, (0, 0, 0)), (0.65, (0, -540, 0), 'in'), (1.4, (0, -720, 0), 'out')])
    # sumir e reaparecer: se dobra no manto girando até sumir (0,35 s), o servidor teletransporta, e ela abre de novo
    a = Anim(m, 'blink', 0.8, False)
    a.K('root', 'scale', [(0, (0, 0, 0)), (0.1, (0.12, -0.08, 0.12), 'out'), (0.35, (-0.97, -0.97, -0.97), 'in'), (0.45, (-0.97, -0.97, -0.97)), (0.7, (0.08, 0.06, 0.08), 'out'), (0.8, (0, 0, 0), 'io')])
    a.K('root', 'rotation', [(0, (0, 0, 0)), (0.35, (0, 300, 0), 'in'), (0.45, (0, 300, 0)), (0.8, (0, 720, 0), 'out')])
    a.K('saia3', 'rotation', [(0, (0, 0, 0)), (0.3, (-25, 0, 0), 'in'), (0.6, (20, 0, 0), 'out'), (0.8, (0, 0, 0), 'io')])
    a = Anim(m, 'hit', 0.45, False)
    a.K('body', 'rotation', [(0, (0, 0, 0)), (0.08, (16, 0, -6), 'expoout'), (0.45, (0, 0, 0), 'io')])
    a.K('saia2', 'rotation', [(0, (0, 0, 0)), (0.12, (-18, 0, 6), 'expoout'), (0.45, (0, 0, 0), 'io')])
    a.K('root', 'position', [(0, (0, 0, 0)), (0.08, (0, 0, 2), 'expoout'), (0.45, (0, 0, 0), 'io')])
    a.K('orb', 'scale', [(0, (0, 0, 0)), (0.08, (-0.4, -0.4, -0.4), 'expoout'), (0.45, (0, 0, 0), 'io')])
    # morte: o cajado cai, ela se encolhe no manto, afunda girando devagar e some
    a = Anim(m, 'death', 1.4, False)
    a.K('staff', 'rotation', [(0, (0, 0, 0)), (0.5, (30, 0, -40), 'in'), (1.4, (40, 0, -60))])
    a.K('arm_r', 'rotation', [(0, (0, 0, 0)), (0.4, (-20, 0, 10), 'out'), (1.4, (-10, 0, 0))])
    a.K('head', 'rotation', [(0, (0, 0, 0)), (0.5, (25, 0, 0), 'out'), (1.4, (35, 0, 0))])
    a.K('root', 'position', [(0, (0, 0, 0)), (0.5, (0, 2, 0), 'out'), (1.4, (0, -6, 0), 'in')])
    a.K('root', 'rotation', [(0, (0, 0, 0)), (1.4, (0, 180, 0), 'in')])
    a.K('root', 'scale', [(0, (0, 0, 0)), (0.6, (0, 0, 0)), (1.4, (-0.95, -0.95, -0.95), 'in')])
