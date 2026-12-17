# Aranha de Cristal v2 (1.9.0) + Traça de Ametista (filhote que ela invoca).
# Pernas com 3 ossos (coxa -> fêmur -> tíbia) para animar de verdade; abdômen com um "saco de geodo" aceso de onde saem
# as traças; 8 olhos; palpos e presas de cristal. Textura com densidade 2 (2 pixels por unidade).
# Espaço de design = Blockbench (frente -Z, pés em y=0, lado direito em x<0). Convenções em motor.py.
import math, random
from motor import Modelo, Anim, P, hx, ramp, pal, pintar_pedra, pintar_quitina, pintar_cristal

LADOS = ((-1, 'r'), (1, 'l'))
def x0(s, x, w): return x - w if s < 0 else x
PEDRA = pal('16131c', '201b28', '2b2535', '373043', '453c53', '544a64', '655a77', '786c8c')

# ---------------------------------------------------------------- pintores
def casco(f):
    """placa de quitina pétrea: segmentos, brilho de verniz, veios de cristal"""
    d = getattr(f, 'd', 1); rng = random.Random(f.k)
    for y in range(f.h):
        for x in range(f.w):
            v = 3.4 + f.luz + f.forma(x, y) + f.ruido(x, y, 0.6, 0.45)
            if f.lado and f.h >= 4 * d and (y // d) % 3 == 2: v -= 0.9
            if f.nome == 'up' and (x // d) % 4 == 3: v -= 0.5
            if y < d and f.lado: v += 0.7
            f.S(x, y, ramp(PEDRA, v))
    for _ in range(max(0, f.w * f.h // (90 * d * d))):
        x, y = rng.randrange(f.w), rng.randrange(f.h)
        for _ in range(rng.randint(3, 7) * d):
            f.S(x, y, ramp(P['ametista'], 4.6 + rng.random()), 170); x += rng.choice((-1, 0, 1)); y += rng.choice((-1, 1))

def dorso(f):
    """costas do abdômen: faixas em V de cristal e o anel de calcita em volta do saco de geodo"""
    casco(f); d = getattr(f, 'd', 1); cx, cy = (f.w - 1) / 2, (f.h - 1) * 0.45
    for y in range(f.h):
        for x in range(f.w):
            r = math.hypot((x - cx) / (f.w * 0.3), (y - cy) / (f.h * 0.3))
            if 0.95 < r < 1.15: f.S(x, y, ramp(P['calcita'], 3.4 - (r - 1) * 4))
            if y > f.h * 0.72 and abs(abs(x - cx) - (y - f.h * 0.72) * 1.2) < 0.6 * d: f.S(x, y, ramp(P['ametista'], 5), 200)

def saco(f):
    """saco de geodo: miolo de ametista aceso, com cristaizinhos"""
    cx, cy = (f.w - 1) / 2, (f.h - 1) / 2
    for y in range(f.h):
        for x in range(f.w):
            r = math.hypot((x - cx) / max(1, f.w / 2), (y - cy) / max(1, f.h / 2))
            t = 7 - r * 4 + f.ruido(x, y, 1.0, 0.8)
            f.S(x, y, ramp(P['ametista'], t), 255)
    rng = random.Random(f.k)
    for _ in range(f.w * f.h // 12): f.S(rng.randrange(f.w), rng.randrange(f.h), (255, 245, 255), 255)

def rosto(f):
    """8 olhos: 2 grandes, 2 médios em cima e 4 pequenos dos lados; quelíceras escuras"""
    casco(f); d = getattr(f, 'd', 1)
    def olho(cx, cy, r, gl=255):
        for y in range(f.h):
            for x in range(f.w):
                dd = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
                if dd < r: f.S(x, y, P['olho'][3] if dd < r * 0.45 else P['olho'][2] if dd < r * 0.8 else P['olho'][1], gl)
    W, H = f.w, f.h
    olho(W * 0.33, H * 0.38, 1.3 * d); olho(W * 0.67, H * 0.38, 1.3 * d)
    olho(W * 0.42, H * 0.14, 0.8 * d); olho(W * 0.58, H * 0.14, 0.8 * d)
    for cx_ in (0.1, 0.9): olho(W * cx_, H * 0.3, 0.6 * d); olho(W * cx_, H * 0.55, 0.55 * d)
    for x in range(int(W * 0.3), int(W * 0.7)):
        for y in range(int(H * 0.78), H): f.S(x, y, hx('0b0810'))

def perna_cristal(f):
    pintar_cristal(f)
    d = getattr(f, 'd', 1)
    if f.lado and f.w > f.h:                                   # anéis escuros nos segmentos
        for x in range(0, f.w, 4 * d):
            for y in range(f.h): f.S(x, y, ramp(P['ametista'], 1.5))

# ---------------------------------------------------------------- Aranha
def aranha():
    m = Modelo('crystal_spider', 512, 256, bounds=(3, 1.9))
    m.bone('root', None, (0, 0, 0))
    m.bone('body', 'root', (0, 8, 0))
    m.cube('body', -5, 5, -7, 10, 6, 10, 'casco')
    m.cube('body', -4, 10.6, -6.5, 8, 1, 8, 'casco')                            # placa de cima
    for (x, z, h, rx, rz) in ((-2.5, -5, 2.5, -20, 15), (2.5, -5, 2.5, -20, -15), (0, -3, 3, -10, 0)):
        m.cristal('body', x, 11, z, 1.4, h, rx=rx, rz=rz)
    m.bone('head', 'body', (0, 8, -7))
    m.cube('head', -4, 4, -12, 8, 6, 5, 'casco', faces={'north': 'rosto'})
    for s, l in LADOS:
        m.bone('palp_' + l, 'head', (s * 3, 5, -12))                            # palpos
        m.cube('palp_' + l, s * 3 - 0.6, 2.5, -14.5, 1.2, 1.2, 3, 'casco', rot=(30, 0, 0), piv=(s * 3, 5, -12))
        m.bone('fang_' + l, 'head', (s * 1.6, 4.5, -11.8))                      # presas de cristal (2 segmentos)
        m.cube('fang_' + l, s * 1.6 - 0.8, 2.2, -12.8, 1.6, 2.5, 1.6, 'cristal')
        m.cube('fang_' + l, s * 1.6 - 0.5, 0.8, -13.6, 1, 1.8, 1, 'cristal_ponta', rot=(-25, 0, 0), piv=(s * 1.6, 2.4, -12.4))
    m.bone('abdomen', 'body', (0, 9, 3))
    m.cube('abdomen', -7, 4.5, 2, 14, 10, 14, 'casco', faces={'up': 'dorso'})
    m.cube('abdomen', -5.5, 4, 15.5, 11, 8, 2, 'casco')                        # traseira
    for s in (-1, 1):
        m.cube('abdomen', s * 1.5 - 0.75, 5, 17, 1.5, 1.5, 1.5, 'cristal')     # fiandeiras
    m.bone('saco', 'abdomen', (0, 14.5, 7.5))
    m.cube('saco', -3, 14, 4.5, 6, 1.6, 6, 'casco', faces={'up': 'saco'})
    m.bone('crystals', 'abdomen', (0, 14.5, 8))
    for k in range(8):                                                           # coroa de cristais em volta do saco
        a = k * math.pi / 4; cx, cz = math.sin(a) * 4.6, 7.5 + math.cos(a) * 4.6
        m.cristal('crystals', cx, 14.2, cz, 2 if k % 2 else 2.4, 6 if k % 2 else 8, rx=math.cos(a) * 30, rz=-math.sin(a) * 30)
    m.cristal('crystals', 0, 14.2, 14, 2, 5, rx=55)
    for i, (z, yaw) in enumerate(((-5.5, 40), (-3, 14), (-0.5, -12), (2, -38)), 1):
        for s, l in LADOS:
            n = '%s%d' % (l, i)
            m.bone('leg_' + n, 'body', (s * 4.5, 8, z), (0, yaw if s < 0 else -yaw, 0))
            m.cube('leg_' + n, x0(s, s * 4.5, 3.2), 7.2, z - 0.8, 3.2, 1.6, 1.6, 'casco')                  # coxa
            m.bone('femur_' + n, 'leg_' + n, (s * 7.5, 8, z), (0, 0, s * 40))
            m.cube('femur_' + n, x0(s, s * 7.5, 8), 7.25, z - 0.75, 8, 1.5, 1.5, 'perna_cristal')
            m.cube('femur_' + n, x0(s, s * 15, 1.8), 7.1, z - 0.9, 1.8, 1.8, 1.8, 'casco')               # joelho
            m.bone('tibia_' + n, 'femur_' + n, (s * 15.5, 8, z), (0, 0, -s * 110))
            m.cube('tibia_' + n, x0(s, s * 15.5, 12), 7.3, z - 0.7, 12, 1.4, 1.4, 'perna_cristal')
            m.cube('tibia_' + n, x0(s, s * 27.5, 2.2), 7.5, z - 0.5, 2.2, 1, 1, 'cristal_ponta')
    m.pintar({'casco': casco, 'dorso': dorso, 'saco': saco, 'rosto': rosto, 'perna_cristal': perna_cristal}, densidade=2)
    anim_aranha(m)
    return m

PERNAS = [('%s%d' % (l, i), s, i) for i in range(1, 5) for s, l in LADOS]
def grupo_a(s, i): return (i % 2 == 1) == (s < 0)                              # tétrade: d1, e2, d3, e4

def anim_aranha(m):
    a = Anim(m, 'idle', 3.0, True)
    a.onda('body', 'position', (0, 0.3, 0), 1); a.K('abdomen', 'scale', [(0, (0, 0, 0)), (1.5, (0.04, 0.05, 0.04)), (3, (0, 0, 0))])
    a.K('saco', 'scale', [(0, (0, 0, 0)), (0.5, (0.12, 0.3, 0.12), 'out'), (1.2, (0, 0, 0)), (3, (0, 0, 0))])
    a.onda('palp_r', 'rotation', (12, 0, 0), 3); a.onda('palp_l', 'rotation', (12, 0, 0), 3, 1.3)
    a.onda('fang_r', 'rotation', (6, 0, 4), 2); a.onda('fang_l', 'rotation', (6, 0, -4), 2, 0.7)
    a.ruido('head', 'rotation', (3, 10, 2), 0.6, 1)
    for n, s, i in PERNAS: a.ruido('femur_' + n, 'rotation', (0, 0, 3), 0.7, i * 3 + s)
    a.onda('crystals', 'rotation', (1.5, 0, 1), 1, 2)
    for nome, T, amp, lev in (('walk', 0.7, 16, 14), ('run', 0.42, 22, 20)):
        a = Anim(m, nome, T, True)
        for n, s, i in PERNAS:
            ph = 0 if grupo_a(s, i) else math.pi
            a.onda('leg_' + n, 'rotation', (0, -s * amp, 0), 1, ph)                 # balança para frente e para trás
            a.add('femur_' + n, 'rotation', (lambda ph=ph, s=s: (lambda t: [0, 0, s * lev * max(0.0, math.sin(2 * math.pi * t / T + ph + math.pi / 2))]))())
            a.add('tibia_' + n, 'rotation', (lambda ph=ph, s=s: (lambda t: [0, 0, s * lev * 0.6 * max(0.0, math.sin(2 * math.pi * t / T + ph + math.pi / 2))]))())
        a.onda('body', 'position', (0, 0.5 if nome == 'walk' else 0.8, 0), 2); a.onda('body', 'rotation', (0, 3, 2), 1)
        a.onda('abdomen', 'rotation', (3, -5, 0), 1, 0.8); a.onda('head', 'rotation', (0, -3, 0), 1)
        if nome == 'run': a.add('body', 'position', lambda t: [0, -1.2, 0]); a.add('abdomen', 'rotation', lambda t: [-6, 0, 0])
    # ataque: empina, ergue as patas da frente e crava as presas
    a = Anim(m, 'attack', 0.6, False)
    a.K('body', 'rotation', [(0, (0, 0, 0)), (0.22, (22, 0, 0), 'backout'), (0.34, (-10, 0, 0), 'expoin'), (0.6, (0, 0, 0))])
    a.K('body', 'position', [(0, (0, 0, 0)), (0.22, (0, 1.5, 1.5), 'out'), (0.34, (0, -0.6, -3), 'expoin'), (0.6, (0, 0, 0))])
    for s, l in LADOS:
        a.K('femur_%s1' % l, 'rotation', [(0, (0, 0, 0)), (0.22, (0, 0, s * 45), 'backout'), (0.34, (0, 0, -s * 15), 'expoin'), (0.6, (0, 0, 0))])
        a.K('leg_%s1' % l, 'rotation', [(0, (0, 0, 0)), (0.22, (0, -s * 15, 0)), (0.34, (0, s * 8, 0)), (0.6, (0, 0, 0))])
        a.K('femur_%s2' % l, 'rotation', [(0, (0, 0, 0)), (0.22, (0, 0, s * 20)), (0.34, (0, 0, 0), 'expoin'), (0.6, (0, 0, 0))])
        a.K('fang_' + l, 'rotation', [(0, (0, 0, 0)), (0.25, (-40, 0, s * 18), 'out'), (0.34, (30, 0, -s * 10), 'expoin'), (0.6, (0, 0, 0))])
    a.K('abdomen', 'rotation', [(0, (0, 0, 0)), (0.22, (16, 0, 0), 'out'), (0.34, (-8, 0, 0)), (0.6, (0, 0, 0))])
    # bote: agacha, salta com as patas abertas e cai
    a = Anim(m, 'leap', 0.9, False)
    a.K('body', 'position', [(0, (0, 0, 0)), (0.2, (0, -2.5, 1), 'out'), (0.35, (0, 1, -1), 'expoout'), (0.75, (0, 0.5, 0)), (0.9, (0, 0, 0))])
    a.K('body', 'rotation', [(0, (0, 0, 0)), (0.2, (-8, 0, 0)), (0.35, (18, 0, 0), 'expoout'), (0.7, (-6, 0, 0)), (0.9, (0, 0, 0))])
    for n, s, i in PERNAS:
        a.K('femur_' + n, 'rotation', [(0, (0, 0, 0)), (0.2, (0, 0, -s * 15), 'out'), (0.35, (0, 0, s * 30), 'expoout'), (0.75, (0, 0, s * 10)), (0.9, (0, 0, 0))])
        a.K('tibia_' + n, 'rotation', [(0, (0, 0, 0)), (0.35, (0, 0, s * 25), 'expoout'), (0.75, (0, 0, 0)), (0.9, (0, 0, 0))])
    for s, l in LADOS: a.K('fang_' + l, 'rotation', [(0, (0, 0, 0)), (0.35, (-35, 0, s * 15)), (0.6, (25, 0, 0), 'expoin'), (0.9, (0, 0, 0))])
    # invocar traças: ergue o abdômen, o saco pulsa e abre, as pernas firmam
    a = Anim(m, 'summon', 1.3, False)
    a.K('abdomen', 'rotation', [(0, (0, 0, 0)), (0.35, (-28, 0, 0), 'backout'), (0.9, (-28, 0, 0)), (1.3, (0, 0, 0))])
    a.K('saco', 'scale', [(0, (0, 0, 0)), (0.35, (0.3, 0.8, 0.3), 'out'), (0.5, (0.1, 0.2, 0.1)), (0.65, (0.5, 1.4, 0.5), 'backout'), (0.8, (0.2, 0.4, 0.2)), (1.3, (0, 0, 0))])
    a.K('crystals', 'rotation', [(0, (0, 0, 0)), (0.65, (0, 0, 0)), (0.7, (-6, 0, 4), 'expoout'), (0.85, (5, 0, -3)), (1.1, (0, 0, 0))])
    a.K('body', 'position', [(0, (0, 0, 0)), (0.35, (0, -1.5, 0), 'out'), (1.0, (0, -1.5, 0)), (1.3, (0, 0, 0))])
    for n, s, i in PERNAS: a.K('femur_' + n, 'rotation', [(0, (0, 0, 0)), (0.35, (0, 0, -s * 10), 'out'), (1.0, (0, 0, -s * 10)), (1.3, (0, 0, 0))])
    a = Anim(m, 'hit', 0.4, False)
    a.K('body', 'rotation', [(0, (0, 0, 0)), (0.08, (-10, 0, 8), 'expoout'), (0.4, (0, 0, 0))])
    for n, s, i in PERNAS: a.K('femur_' + n, 'rotation', [(0, (0, 0, 0)), (0.08, (0, 0, s * 18), 'expoout'), (0.4, (0, 0, 0))])
    a = Anim(m, 'death', 1.0, False)                                             # vira de costas e encolhe as patas
    a.K('body', 'rotation', [(0, (0, 0, 0)), (0.5, (0, 0, 170), 'backout'), (1, (0, 0, 180))])
    a.K('body', 'position', [(0, (0, 0, 0)), (0.25, (0, 5, 0), 'out'), (0.5, (0, 3, 0), 'in'), (1, (0, 4, 0))])
    for n, s, i in PERNAS:
        a.K('femur_' + n, 'rotation', [(0, (0, 0, 0)), (0.5, (0, 0, s * 40), 'out'), (1, (0, 0, s * 50))])
        a.K('tibia_' + n, 'rotation', [(0, (0, 0, 0)), (0.5, (0, 0, -s * 40), 'out'), (1, (0, 0, -s * 55))])
    a.K('saco', 'scale', [(0, (0, 0, 0)), (1, (-0.6, -0.8, -0.6), 'in')])

# ---------------------------------------------------------------- Traça de Ametista (filhote invocado)
def traca():
    m = Modelo('amethyst_mite', 128, 64, bounds=(1, 0.6))
    m.bone('root', None, (0, 0, 0))
    m.bone('body', 'root', (0, 2, 0))
    m.cube('body', -2, 0.8, -2.5, 4, 2.6, 4, 'casco')
    m.bone('head', 'body', (0, 2, -2.5))
    m.cube('head', -1.5, 0.8, -5, 3, 2.2, 2.5, 'casco', faces={'north': 'rosto_traca'})
    for s, l in LADOS:
        m.bone('ant_' + l, 'head', (s * 0.8, 2.8, -4.8))
        m.cube('ant_' + l, s * 0.8 - 0.25, 2.8, -7.5, 0.5, 0.5, 3, 'cristal', rot=(-25, -s * 20, 0), piv=(s * 0.8, 2.8, -4.8))
    m.bone('tail1', 'body', (0, 2, 1.5))
    m.cube('tail1', -1.7, 0.8, 1.5, 3.4, 2.3, 3, 'casco')
    m.bone('tail2', 'tail1', (0, 2, 4.5))
    m.cube('tail2', -1.2, 0.8, 4.5, 2.4, 1.8, 2.5, 'casco')
    m.cube('tail2', -0.4, 1, 7, 0.8, 0.8, 1.5, 'cristal')
    for (x, z, h, rx, rz) in ((0, -1, 2.5, -10, 0), (-1.2, 0.5, 2, 0, 25), (1.2, 0.5, 2, 0, -25), (0, 1.5, 2.2, 20, 0)):
        m.cristal('body', x, 3.3, z, 1.2, h, rx=rx, rz=rz)
    for (x, z, h) in ((0, 3, 1.8, ), (0, 5.5, 1.4)):
        m.cristal('tail1' if z < 4.5 else 'tail2', x, 3.0 if z < 4.5 else 2.5, z, 1, h, rx=25)
    for i, z in enumerate((-1.5, 0.5, 2.5), 1):
        for s, l in LADOS:
            m.bone('leg_%s%d' % (l, i), 'body', (s * 2, 1.5, z))
            m.cube('leg_%s%d' % (l, i), x0(s, s * 2, 2), 0, z - 0.4, 0.8 if False else 2, 0.8, 0.8, 'perna_cristal', rot=(0, 0, s * 35), piv=(s * 2, 1.5, z))
    m.pintar({'casco': casco, 'rosto_traca': rosto_traca, 'perna_cristal': perna_cristal}, densidade=2)
    anim_traca(m)
    return m

def rosto_traca(f):
    casco(f); d = getattr(f, 'd', 1)
    for cx in (0.25, 0.75):
        for dy in range(d):
            for dx in range(d): f.S(int(f.w * cx) + dx - d // 2, int(f.h * 0.35) + dy, P['olho'][3], 255)

def anim_traca(m):
    pernas = [('%s%d' % (l, i), s, i) for i in range(1, 4) for s, l in LADOS]
    a = Anim(m, 'idle', 1.6, True)
    a.onda('tail1', 'rotation', (0, 8, 0), 1); a.onda('tail2', 'rotation', (0, 12, 0), 1, 0.8)
    a.onda('ant_r', 'rotation', (10, 0, 0), 2); a.onda('ant_l', 'rotation', (10, 0, 0), 2, 1)
    a = Anim(m, 'walk', 0.35, True)
    for n, s, i in pernas: a.onda('leg_' + n, 'rotation', (0, -s * 25, s * 10), 1, 0 if (i % 2 == 1) == (s < 0) else math.pi)
    a.onda('body', 'rotation', (0, 6, 0), 1); a.onda('tail1', 'rotation', (0, -14, 0), 1, 0.6); a.onda('tail2', 'rotation', (0, -20, 0), 1, 1.2)
    a.onda('body', 'position', (0, 0.25, 0), 2)
    a = Anim(m, 'attack', 0.4, False)
    a.K('head', 'rotation', [(0, (0, 0, 0)), (0.12, (-25, 0, 0), 'out'), (0.22, (20, 0, 0), 'expoin'), (0.4, (0, 0, 0))])
    a.K('body', 'position', [(0, (0, 0, 0)), (0.12, (0, 0, 1)), (0.22, (0, 0, -1.5), 'expoin'), (0.4, (0, 0, 0))])
    a = Anim(m, 'hit', 0.3, False)
    a.K('body', 'rotation', [(0, (0, 0, 0)), (0.06, (0, 0, 15), 'expoout'), (0.3, (0, 0, 0))])
    a = Anim(m, 'death', 0.8, False)
    a.K('body', 'rotation', [(0, (0, 0, 0)), (0.4, (0, 0, 180), 'backout'), (0.8, (0, 0, 180))])
    a.K('body', 'position', [(0, (0, 0, 0)), (0.2, (0, 2, 0), 'out'), (0.4, (0, 2.5, 0)), (0.8, (0, 2.5, 0))])
    for n, s, i in pernas: a.K('leg_' + n, 'rotation', [(0, (0, 0, 0)), (0.4, (0, 0, s * 50)), (0.8, (0, 0, s * 60))])
