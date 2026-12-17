# As 4 criaturas do Santuário do Geodo, no visual da arte conceitual do autor (1.8.1):
#   Esqueleto de Ametista (arqueiro com arco de cristal), Guardião de Geodo (fera de pedra com chifres e núcleo no peito),
#   Aranha de Cristal (corpo de pedra, pernas de cristal) e Sentinela Fantasma (manto encapuzado com cristais).
# Espaço de design = Blockbench: frente -Z, pés em y=0, lado DIREITO em x<0. Veja a convenção de rotação em motor.py.
import math, random
from motor import Modelo, Anim, P, hx, ramp, rnd, H, pintar_osso, pintar_pedra, pintar_pano, pintar_quitina, pintar_cristal

LADOS = ((-1, 'r'), (1, 'l'))
def x0(s, x, w): return x - w if s < 0 else x          # cubo que cresce para fora a partir de x

# ====================================================================== ESQUELETO DE AMETISTA (arqueiro)
def esqueleto():
    m = Modelo('amethyst_skeleton', 128, 128, bounds=(2, 2.4))
    m.bone('root', None, (0, 0, 0))
    for s, l in LADOS:
        m.bone('leg_' + l, 'root', (s * 2, 12, 0))
        m.cube('leg_' + l, s * 2 - 1, 6, -1, 2, 6, 2, 'osso')
        m.bone('shin_' + l, 'leg_' + l, (s * 2, 6, 0))
        m.cube('shin_' + l, s * 2 - 1, 1, -1, 2, 5, 2, 'osso')
        m.cube('shin_' + l, s * 2 - 1.5, 0, -2.5, 3, 1, 3.5, 'osso_escuro')
        m.cristal('shin_' + l, s * 2, 5, -1, 1.5, 2.5, rx=-70)                      # cristal no joelho
        m.cristal('shin_' + l, s * 2 + s * 1, 1.5, 0, 1, 2, rz=-s * 45)             # e no tornozelo
    m.bone('body', 'root', (0, 12, 0))
    m.cube('body', -4, 11, -1.5, 8, 2, 3, 'osso')                                  # bacia
    m.cube('body', -1, 13, -0.5, 2, 4, 1, 'osso_escuro')                           # coluna
    m.bone('chest', 'body', (0, 17, 0))
    m.cube('chest', -4, 17, -2, 8, 7, 4, 'osso', faces={'north': 'costelas', 'south': 'costas'})
    m.cube('chest', -5, 23.5, -1.5, 10, 1.5, 3, 'osso')                            # clavícula
    for (cx, y, cz, w, h, rx, rz) in ((5.2, 24.5, 0, 2, 5, -10, -35), (6.3, 23.5, -0.8, 1.5, 3.5, -30, -60), (4.6, 24.6, 1.2, 1.5, 3, 30, -15),
                                      (6.2, 23.6, 1.2, 1.2, 2.5, 35, -55)):
        m.cristal('chest', cx, y, cz, w, h, rx=rx, rz=rz)                          # aglomerado no ombro esquerdo
    m.cristal('chest', -5.2, 24.5, 0, 1.5, 3, rx=10, rz=40)                        # ombro direito, menor
    m.bone('head', 'chest', (0, 24, 0))
    m.cube('head', -4, 24.5, -4, 8, 7, 8, 'osso', faces={'north': 'caveira'})
    m.bone('jaw', 'head', (0, 25.5, -1))
    m.cube('jaw', -3, 23.5, -4.3, 6, 1.5, 5, 'osso', faces={'north': 'dentes'})
    for (cx, cz, w, h, rx, rz) in ((0, 0, 2.2, 6, 0, 0), (-2.5, -1.5, 1.6, 4.5, -15, 22), (2.5, -1.2, 1.6, 5, -12, -22), (-1.5, 2, 1.6, 4, 25, 12),
                                   (1.8, 2.2, 1.4, 3.5, 28, -16), (3.4, 0.6, 1.2, 3, 0, -55), (-3.4, 1, 1.2, 2.6, 5, 50), (0, -3, 1.2, 2.5, -40, 0)):
        m.cristal('head', cx, 31.3, cz, w, h, rx=rx, rz=rz)                         # coroa de cristais
    for s, l in LADOS:
        m.bone('arm_' + l, 'chest', (s * 5, 23, 0), (8 if l == 'r' else 0, 0, 0))
        m.cube('arm_' + l, s * 5 - 1, 17, -1, 2, 6, 2, 'osso')
        m.bone('fore_' + l, 'arm_' + l, (s * 5, 17, 0))
        m.cube('fore_' + l, s * 5 - 1, 11.5, -1, 2, 5.5, 2, 'osso')
        m.cube('fore_' + l, s * 5 - 1.5, 13, -1.5, 3, 2, 3, 'cristal')             # bracelete de cristal
        m.cube('fore_' + l, s * 5 - 1.5, 10, -1.5, 3, 1.5, 3, 'osso_escuro')       # mão
    # arco de cristal na mão direita (vertical, barriga para a frente, corda perto do corpo)
    m.bone('bow', 'fore_r', (-5, 10.5, -0.5))
    for (y, z, h, mat) in ((8.5, -3.6, 4, 'cabo'), (12.5, -3.2, 3, 'cristal'), (15.5, -2.4, 3, 'cristal'), (18.5, -1.2, 2.5, 'cristal'),
                           (21, 0, 1.5, 'cristal_ponta'), (5.5, -3.2, 3, 'cristal'), (2.5, -2.4, 3, 'cristal'), (0, -1.2, 2.5, 'cristal'),
                           (-1.5, 0, 1.5, 'cristal_ponta')):
        m.cube('bow', -6, y, z, 2, h, 1.6, mat)
    m.cube('bow', -6.5, 9.5, -4.2, 3, 2, 2, 'ouro')                                  # empunhadura
    m.cristal('bow', -5, 12.5, -3.6, 1.2, 2.5, rx=-60)
    m.cube('bow', -5.15, -0.5, 0.7, 0.3, 22, 0.3, 'corda')                          # corda
    especiais = {'caveira': caveira, 'dentes': dentes, 'costelas': costelas, 'costas': costas, 'corda': corda}
    m.pintar(especiais)
    anim_esqueleto(m)
    return m

def caveira(f):
    pintar_osso(f)
    for (x, y) in ((1, 2), (2, 2), (1, 3), (2, 3), (5, 2), (6, 2), (5, 3), (6, 3)): f.S(x, y, hx('120a1c'))
    for (x, y) in ((2, 3), (5, 3)): f.S(x, y, P['olho'][3], 255)                   # olhos roxos acesos
    for (x, y) in ((1, 3), (6, 3)): f.S(x, y, P['olho'][1], 200)
    f.S(3, 4, hx('2a1f33')); f.S(4, 4, hx('2a1f33')); f.S(3, 5, hx('3d3248'))       # nariz
    for x in range(1, 7): f.S(x, 6, ramp(P['osso'], 5 if x % 2 else 2))               # dentes de cima
    f.S(0, 1, P['osso'][2]); f.S(7, 5, P['osso'][2])

def dentes(f):
    pintar_osso(f)
    for x in range(f.w): f.S(x, 0, ramp(P['osso'], 5 if x % 2 else 1.5))

def costelas(f):
    for y in range(f.h):
        for x in range(f.w):
            costela = y in (0, 2, 4) and x not in (0, f.w - 1) or x in (3, 4)
            if costela:
                v = 4.2 - y * 0.2 + f.ruido(x, y, 0.6, 0.5) + (0.5 if x in (3, 4) else 0)
                f.S(x, y, ramp(P['osso'], v))
            else:
                brilho = 1 - (abs(x - 3.5) / 3.5 + abs(y - 3) / 3) / 2              # coração de cristal brilhando entre as costelas
                f.S(x, y, ramp(P['ametista'], 1 + brilho * 4.5), int(80 + 175 * max(0, brilho)))
    for x in (0, f.w - 1): f.S(x, f.h - 1, P['osso'][2])

def costas(f):
    pintar_osso(f)
    for y in range(f.h):
        f.S(3, y, P['osso'][5]); f.S(4, y, P['osso'][4])                               # coluna nas costas
        if y % 2: f.S(2, y, P['osso'][1]); f.S(5, y, P['osso'][1])

def corda(f):
    for y in range(f.h):
        for x in range(f.w): f.S(x, y, hx('e6ccff'), 180)

def anim_esqueleto(m):
    a = Anim(m, 'idle', 3.0, True)
    a.onda('chest', 'rotation', (1.5, 0, 0), 1); a.onda('body', 'position', (0, 0.25, 0), 1, 1.5)
    a.ruido('head', 'rotation', (4, 10, 2), 0.6, 1); a.onda('jaw', 'rotation', (-4, 0, 0), 2, 0.5)
    a.sym('arm', 'rotation', [(0, (0, 0, -3)), (1.5, (3, 0, -5)), (3, (0, 0, -3))])
    a.K('bow', 'rotation', [(0, (0, 0, 0)), (1.5, (4, 0, 0)), (3, (0, 0, 0))])
    a = Anim(m, 'walk', 1.0, True)
    a.sym('leg', 'rotation', [(0, (28, 0, 0), 'sine'), (0.5, (-28, 0, 0), 'sine'), (1, (28, 0, 0), 'sine')])
    a.K('shin_r', 'rotation', [(0, (-4, 0, 0)), (0.25, (-6, 0, 0)), (0.7, (-38, 0, 0)), (1, (-4, 0, 0))])
    a.K('shin_l', 'rotation', [(0, (-38, 0, 0)), (0.2, (-4, 0, 0)), (0.75, (-6, 0, 0)), (1, (-38, 0, 0))])
    a.K('arm_r', 'rotation', [(0, (-12, 0, 0), 'sine'), (0.5, (14, 0, 0), 'sine'), (1, (-12, 0, 0), 'sine')])
    a.K('arm_l', 'rotation', [(0, (24, 0, 0), 'sine'), (0.5, (-24, 0, 0), 'sine'), (1, (24, 0, 0), 'sine')])
    a.onda('body', 'position', (0, 0.6, 0), 2, 1.2); a.onda('chest', 'rotation', (0, 6, 2), 1)
    a.onda('head', 'rotation', (0, -5, -2), 1); a.onda('jaw', 'rotation', (-5, 0, 0), 2)
    # ataque: ergue o arco, puxa a corda, mira, solta (0,62 s) e recua
    a = Anim(m, 'attack', 1.0, False)
    a.K('arm_r', 'rotation', [(0, (0, 0, 0)), (0.25, (82, 14, 0), 'backout'), (0.62, (84, 14, 0)), (0.7, (92, 14, 0), 'expoout'), (1, (0, 0, 0))])
    a.K('arm_l', 'rotation', [(0, (0, 0, 0)), (0.25, (80, -35, 0), 'out'), (0.6, (84, -60, 0), 'io'), (0.66, (70, -10, -25), 'expoout'), (1, (0, 0, 0))])
    a.K('fore_l', 'rotation', [(0, (0, 0, 0)), (0.25, (0, 0, 0)), (0.6, (0, -55, 0)), (0.66, (0, 0, 0), 'expoout'), (1, (0, 0, 0))])
    a.K('chest', 'rotation', [(0, (0, 0, 0)), (0.25, (0, 25, 0), 'out'), (0.62, (-3, 30, 0)), (0.7, (4, 26, 0), 'expoout'), (1, (0, 0, 0))])
    a.K('head', 'rotation', [(0, (0, 0, 0)), (0.25, (-4, -22, 0), 'out'), (0.62, (-4, -28, 0)), (1, (0, 0, 0))])
    a.K('bow', 'rotation', [(0, (0, 0, 0)), (0.62, (0, 0, 0)), (0.68, (-12, 0, 0), 'expoout'), (0.85, (4, 0, 0)), (1, (0, 0, 0))])
    a.K('jaw', 'rotation', [(0, (0, 0, 0)), (0.62, (0, 0, 0)), (0.7, (-14, 0, 0), 'expoout'), (1, (0, 0, 0))])
    a = Anim(m, 'hit', 0.4, False)
    a.K('chest', 'rotation', [(0, (0, 0, 0)), (0.08, (14, 0, 6), 'expoout'), (0.4, (0, 0, 0))])
    a.K('head', 'rotation', [(0, (0, 0, 0)), (0.1, (16, -8, 0), 'expoout'), (0.4, (0, 0, 0))])
    a.K('jaw', 'rotation', [(0, (0, 0, 0)), (0.1, (-18, 0, 0), 'expoout'), (0.4, (0, 0, 0))])
    a.sym('arm', 'rotation', [(0, (0, 0, 0)), (0.1, (-14, 0, -18), 'expoout'), (0.4, (0, 0, 0))])
    # morte: os joelhos cedem, o corpo desaba de costas e a caveira rola
    a = Anim(m, 'death', 1.0, False)
    a.sym('leg', 'rotation', [(0, (0, 0, 0)), (0.35, (70, 0, -10), 'in'), (1, (70, 0, -10))])
    a.sym('shin', 'rotation', [(0, (0, 0, 0)), (0.35, (-120, 0, 0), 'in'), (1, (-120, 0, 0))])
    a.K('body', 'position', [(0, (0, 0, 0)), (0.35, (0, -7, 1), 'in'), (0.6, (0, -10, 3), 'out'), (1, (0, -10, 3))])
    a.K('chest', 'rotation', [(0, (0, 0, 0)), (0.35, (-20, 0, 0)), (0.65, (60, 0, 10), 'out'), (1, (60, 0, 10))])
    a.K('head', 'position', [(0, (0, 0, 0)), (0.5, (0, 0, 0)), (0.75, (3, -6, -7), 'in'), (0.85, (4, -5, -8), 'out'), (1, (5, -6, -9))])
    a.K('head', 'rotation', [(0, (0, 0, 0)), (0.5, (0, 0, 0)), (1, (-30, 40, 70), 'out')])
    a.sym('arm', 'rotation', [(0, (0, 0, 0)), (0.6, (30, 0, -50), 'out'), (1, (30, 0, -50))])
    a.K('bow', 'position', [(0, (0, 0, 0)), (0.6, (0, 0, 0)), (1, (-3, -6, 0), 'in')])

# ====================================================================== GUARDIÃO DE GEODO
def guardiao():
    m = Modelo('geode_golem', 256, 256, bounds=(3.4, 3.2))
    m.bone('root', None, (0, 0, 0))
    for s, l in LADOS:
        m.bone('leg_' + l, 'root', (s * 6, 13, 1))
        m.cube('leg_' + l, s * 6 - 4, 7, -2.5, 8, 7, 7, 'pedra')
        m.bone('foot_' + l, 'leg_' + l, (s * 6, 7, 1))
        m.cube('foot_' + l, s * 6 - 4.5, 1, -3.5, 9, 6, 9, 'pedra')
        m.cube('foot_' + l, s * 6 - 4.5, 0, -4.5, 9, 3, 3, 'calcita', faces={'north': 'cascos'})     # cascos de calcita
        m.cube('foot_' + l, s * 6 - 4.5, 0, -1.5, 9, 1, 7, 'calcita')
        for (dx, h, rx, rz) in ((-2.5, 4, -35, 18), (0.3, 5.5, -25, 0), (2.8, 3.5, -35, -18)):
            m.cristal('foot_' + l, s * 6 + dx, 3, -3, 2.2, h, rx=rx, rz=rz)
    m.bone('waist', 'root', (0, 13, 2))
    m.cube('waist', -8, 12, -2.5, 16, 7, 10, 'pedra')
    m.bone('chest', 'waist', (0, 18, 2), (-14, 0, 0))
    m.cube('chest', -12, 18, -7, 24, 14, 15, 'pedra', faces={'north': 'peito_nucleo'})
    m.cube('chest', -10, 31, -4, 20, 6, 12, 'pedra')                             # corcunda
    m.bone('core', 'chest', (0, 23.5, -7.2))
    m.cube('core', -2, 21.5, -8.4, 4, 4, 1.5, 'cristal_forte', rot=(0, 0, 45), piv=(0, 23.5, -7.6))
    m.bone('crystals', 'chest', (0, 34, 2))
    for (cx, y, cz, w, h, rx, rz) in ((0, 35, 1, 5, 15, 8, 0), (-5.5, 34.5, 0, 4, 12, 12, 22), (5.5, 34.5, 0.5, 4, 12, 10, -22),
                                      (-2.5, 34, 5, 3.5, 10, 40, 10), (3, 34, 5, 3.5, 9, 42, -12), (-8.5, 33, 2, 3, 8, 20, 45),
                                      (8.5, 33, 2.5, 3, 8, 18, -45), (0, 33, 8, 3, 7, 65, 0), (-6, 31, 7, 2.5, 6, 60, 25), (6, 31, 7, 2.5, 6, 62, -25)):
        m.cristal('crystals', cx, y, cz, w, h, rx=rx, rz=rz)
    m.bone('head', 'chest', (0, 31, -6), (16, 0, 0))
    m.cube('head', -5, 29, -14, 10, 9, 9, 'pedra_lisa', faces={'north': 'rosto_guardiao'})
    m.cube('head', -5.5, 36, -14.6, 11, 2.5, 5, 'pedra')                        # testa
    for s, l in LADOS:                                                            # chifres de calcita
        m.cube('head', x0(s, s * 5, 4), 35, -12, 4, 3, 3.5, 'calcita', rot=(0, 0, -s * 25), piv=(s * 5, 36.5, -10))
        m.cube('head', x0(s, s * 8.2, 3), 36.5, -11.8, 3, 4, 3, 'calcita', rot=(-15, 0, -s * 45), piv=(s * 9, 37, -10))
        m.cube('head', x0(s, s * 10, 2), 40, -11.5, 2, 3.5, 2, 'calcita', rot=(-35, 0, -s * 25), piv=(s * 10.5, 40, -10.5))
    m.bone('jaw', 'head', (0, 30, -8))
    m.cube('jaw', -4.5, 27.5, -14.4, 9, 2.5, 7, 'pedra_lisa', faces={'north': 'mandibula'})
    for s, l in LADOS:
        m.bone('arm_' + l, 'chest', (s * 15, 29, -1))
        m.cube('arm_' + l, x0(s, s * 11, 10), 23, -6.5, 10, 10, 12, 'pedra')         # ombro de pedra, largo
        for (dx, dz, h, w, rx, rz) in ((3, -2, 8, 3, -10, 20), (6.5, 0, 9, 3.5, 5, 40), (8.5, 3, 6, 2.5, 30, 60), (4, 3.5, 5, 2.5, 40, 25)):
            m.cristal('arm_' + l, s * (11 + dx), 32.5, dz, w, h, rx=rx, rz=-s * rz)
        m.cube('arm_' + l, x0(s, s * 13, 7), 13, -4.5, 7, 11, 8, 'pedra')
        m.bone('fore_' + l, 'arm_' + l, (s * 16.5, 14, -0.5))
        m.cube('fore_' + l, x0(s, s * 12.5, 9), 4.5, -5, 9, 10, 9, 'pedra')
        m.cube('fore_' + l, x0(s, s * 12, 10), -0.5, -6, 10, 6, 11, 'pedra', faces={'down': 'calcita'})
        m.cube('fore_' + l, x0(s, s * 12, 10), -0.5, -7.2, 10, 3, 1.5, 'calcita', faces={'north': 'cascos'})   # nós dos dedos
        for (dx, dz, h, rx, rz) in ((2.2, -5, 5, -50, 0), (5, -4, 4.5, -40, 20), (8, -1.5, 5, -10, 45), (5, 2, 4, 30, 30), (8, 3, 3.5, 35, 55)):
            m.cristal('fore_' + l, s * (12 + dx), 5, dz, 2.6, h, rx=rx, rz=-s * rz)
    m.pintar({'peito_nucleo': peito_nucleo, 'rosto_guardiao': rosto_guardiao, 'mandibula': mandibula, 'cascos': cascos})
    anim_guardiao(m)
    return m

def peito_nucleo(f):
    pintar_pedra(f, P['pedra'], 3.6, veios=0)
    cx, cy = (f.w - 1) / 2, f.h - 1 - 4.5
    for y in range(f.h):
        for x in range(f.w):
            d = abs(x - cx) / 5.5 + abs(y - cy) / 4.2
            if d < 0.55: f.S(x, y, ramp(P['ametista'], 7 - d * 4), 255)
            elif d < 0.85: f.S(x, y, ramp(P['ametista'], 4.8 - d * 2 + f.ruido(x, y, 0.6, 0.5)), 220)
            elif d < 1.05: f.S(x, y, ramp(P['calcita'], 3 + f.ruido(x, y, 1, 0.8)))
    rng = random.Random(5)                                                        # rachaduras acesas saindo do núcleo
    for ang in (0.3, 1.2, 2.2, 3.4, 4.3, 5.4):
        for k in range(6, 13):
            x = int(round(cx + math.cos(ang) * k * 1.1)); y = int(round(cy + math.sin(ang) * k * 0.75 + rng.choice((0, 0, 1))))
            f.S(x, y, ramp(P['ametista'], 5.5 - k * 0.25), 200)

def rosto_guardiao(f):
    pintar_pedra(f, P['pedra'], 4.0)
    for x in range(f.w): f.S(x, 0, P['pedra'][1]); f.S(x, 1, P['pedra'][2])   # sombra da testa
    for (x, y) in ((1, 3), (2, 3), (3, 4), (8, 3), (7, 3), (6, 4)): f.S(x, y, P['olho'][2], 255)   # olhos bravos em V
    for (x, y) in ((2, 4), (7, 4)): f.S(x, y, P['olho'][3], 255)
    for (x, y) in ((4, 6), (5, 6)): f.S(x, y, P['pedra'][0])                      # narinas
    for x in range(1, f.w - 1): f.S(x, f.h - 1, hx('0e0912'))

def mandibula(f):
    pintar_pedra(f, P['pedra'], 3.6)
    for x in range(f.w): f.S(x, 0, hx('0e0912') if x % 3 else P['calcita'][4])      # presas

def cascos(f):
    for y in range(f.h):
        for x in range(f.w):
            v = 3.4 + f.ruido(x, y, 0.8, 0.6) - (1.6 if x % 3 == 2 else 0) - (0.6 if y == f.h - 1 else 0)
            f.S(x, y, ramp(P['calcita'], v))

def anim_guardiao(m):
    a = Anim(m, 'idle', 4.0, True)
    a.onda('chest', 'rotation', (2.5, 0, 0), 1); a.onda('waist', 'position', (0, 0.4, 0), 1, 1.6)
    a.ruido('head', 'rotation', (4, 12, 3), 0.5, 2); a.onda('jaw', 'rotation', (-5, 0, 0), 2, 1)
    a.sym('arm', 'rotation', [(0, (0, 0, 0)), (2, (-3, 0, -2)), (4, (0, 0, 0))])
    a.K('core', 'scale', [(0, (0, 0, 0)), (0.3, (0.25, 0.25, 0.25), 'out'), (0.7, (0, 0, 0)), (1.0, (0.15, 0.15, 0.15), 'out'), (1.5, (0, 0, 0)), (4, (0, 0, 0))])
    a.onda('crystals', 'rotation', (1.5, 0, 1), 1, 2)
    a = Anim(m, 'walk', 1.6, True)                                               # passada pesada, braços apoiam como gorila
    a.sym('leg', 'rotation', [(0, (22, 0, 0), 'sine'), (0.8, (-22, 0, 0), 'sine'), (1.6, (22, 0, 0), 'sine')])
    a.K('foot_r', 'rotation', [(0, (-6, 0, 0)), (0.8, (8, 0, 0)), (1.2, (-24, 0, 0)), (1.6, (-6, 0, 0))])
    a.K('foot_l', 'rotation', [(0, (8, 0, 0)), (0.4, (-24, 0, 0)), (0.8, (-6, 0, 0)), (1.6, (8, 0, 0))])
    a.K('arm_r', 'rotation', [(0, (-26, 0, 0), 'sine'), (0.8, (26, 0, 0), 'sine'), (1.6, (-26, 0, 0), 'sine')])
    a.K('arm_l', 'rotation', [(0, (26, 0, 0), 'sine'), (0.8, (-26, 0, 0), 'sine'), (1.6, (26, 0, 0), 'sine')])
    a.K('fore_r', 'rotation', [(0, (-10, 0, 0)), (0.8, (-28, 0, 0)), (1.6, (-10, 0, 0))])
    a.K('fore_l', 'rotation', [(0, (-28, 0, 0)), (0.8, (-10, 0, 0)), (1.6, (-28, 0, 0))])
    a.onda('waist', 'position', (0, 0.9, 0), 2, 1.3); a.onda('waist', 'rotation', (0, 6, 4), 1)
    a.onda('chest', 'rotation', (2, -7, -4), 1); a.onda('head', 'rotation', (0, 5, 3), 1)
    a.onda('crystals', 'rotation', (2.5, 0, 0), 2, 0.6)
    # ataque: ergue os dois punhos e esmaga o chão à frente (impacto em 0,55 s)
    a = Anim(m, 'attack', 1.2, False)
    a.sym('arm', 'rotation', [(0, (0, 0, 0)), (0.4, (165, 0, -12), 'backout'), (0.55, (55, 0, -5), 'expoin'), (0.85, (55, 0, -5)), (1.2, (0, 0, 0))])
    a.sym('fore', 'rotation', [(0, (0, 0, 0)), (0.4, (-35, 0, 0)), (0.55, (0, 0, 0), 'expoin'), (1.2, (0, 0, 0))])
    a.K('chest', 'rotation', [(0, (0, 0, 0)), (0.4, (18, 0, 0), 'out'), (0.55, (-28, 0, 0), 'expoin'), (0.85, (-24, 0, 0)), (1.2, (0, 0, 0))])
    a.K('waist', 'position', [(0, (0, 0, 0)), (0.4, (0, 1.5, 1), 'out'), (0.55, (0, -2.5, -1.5), 'expoin'), (0.85, (0, -2, -1)), (1.2, (0, 0, 0))])
    a.K('head', 'rotation', [(0, (0, 0, 0)), (0.4, (-20, 0, 0), 'out'), (0.55, (12, 0, 0), 'expoin'), (1.2, (0, 0, 0))])
    a.K('jaw', 'rotation', [(0, (0, 0, 0)), (0.35, (-30, 0, 0), 'out'), (0.6, (-12, 0, 0)), (1.2, (0, 0, 0))])
    a.K('crystals', 'rotation', [(0, (0, 0, 0)), (0.55, (0, 0, 0)), (0.62, (-8, 0, 3), 'expoout'), (0.75, (4, 0, -2)), (1.0, (0, 0, 0))])
    a.K('core', 'scale', [(0, (0, 0, 0)), (0.4, (0.4, 0.4, 0.4), 'out'), (0.6, (0, 0, 0)), (1.2, (0, 0, 0))])
    a = Anim(m, 'hit', 0.5, False)
    a.K('chest', 'rotation', [(0, (0, 0, 0)), (0.1, (10, 0, -5), 'expoout'), (0.5, (0, 0, 0))])
    a.K('head', 'rotation', [(0, (0, 0, 0)), (0.1, (14, 10, 0), 'expoout'), (0.5, (0, 0, 0))])
    a.K('jaw', 'rotation', [(0, (0, 0, 0)), (0.1, (-22, 0, 0), 'expoout'), (0.5, (0, 0, 0))])
    a = Anim(m, 'death', 1.0, False)                                             # cai de joelhos e tomba para a frente
    a.sym('leg', 'rotation', [(0, (0, 0, 0)), (0.4, (75, 0, 0), 'in'), (1, (75, 0, 0))])
    a.sym('foot', 'rotation', [(0, (0, 0, 0)), (0.4, (-90, 0, 0), 'in'), (1, (-90, 0, 0))])
    a.K('waist', 'position', [(0, (0, 0, 0)), (0.4, (0, -6, 0), 'in'), (0.55, (0, -5.5, 0), 'out'), (1, (0, -9, -4), 'in')])
    a.K('chest', 'rotation', [(0, (0, 0, 0)), (0.4, (10, 0, 0)), (1, (-60, 0, 8), 'in')])
    a.sym('arm', 'rotation', [(0, (0, 0, 0)), (0.4, (20, 0, -15)), (1, (70, 0, -35), 'in')])
    a.K('head', 'rotation', [(0, (0, 0, 0)), (0.4, (-20, 0, 0)), (1, (20, 0, 10))])
    a.K('core', 'scale', [(0, (0, 0, 0)), (0.6, (0.3, 0.3, 0.3)), (1, (-0.8, -0.8, -0.8), 'in')])

# ====================================================================== ARANHA DE CRISTAL
def aranha():
    m = Modelo('crystal_spider', 256, 128, bounds=(3, 1.8))
    m.bone('root', None, (0, 0, 0))
    m.bone('body', 'root', (0, 8, 0))
    m.cube('body', -5, 5, -6, 10, 6, 9, 'pedra')
    m.bone('head', 'body', (0, 8, -6))
    m.cube('head', -4, 4, -11, 8, 6, 5, 'pedra_lisa', faces={'north': 'rosto_aranha'})
    for s, l in LADOS:
        m.bone('fang_' + l, 'head', (s * 2, 4.5, -10.5))
        m.cube('fang_' + l, s * 2 - 0.75, 1.5, -11.8, 1.5, 3, 1.5, 'cristal')
        m.cube('fang_' + l, s * 2 - 0.5, 0.5, -12.6, 1, 1.5, 1, 'cristal_ponta')
    m.bone('abdomen', 'body', (0, 9, 3))
    m.cube('abdomen', -7, 5, 2, 14, 10, 13, 'pedra', faces={'south': 'fiandeira'})
    m.bone('crystals', 'abdomen', (0, 15, 8))
    for (cx, y, cz, w, h, rx, rz) in ((0, 14.5, 7, 3.5, 10, 18, 0), (-3.5, 14, 8, 3, 8, 22, 22), (3.5, 14, 8.5, 3, 8, 24, -22),
                                      (-2, 14, 12, 2.5, 6.5, 50, 12), (2.5, 14, 12, 2.5, 6.5, 52, -14), (-1, 14, 3.5, 2.5, 5.5, -18, 10),
                                      (2, 14, 4, 2, 5, -22, -14), (-5.5, 12.5, 5, 2, 5, 5, 55), (5.5, 12.5, 5, 2, 5, 5, -55),
                                      (-5, 12.5, 11, 2, 4, 35, 45), (5, 12.5, 11, 2, 4, 35, -45), (0, 12, 14, 2, 4, 75, 0)):
        m.cristal('crystals', cx, y, cz, w, h, rx=rx, rz=rz)
    for i, (z, yaw) in enumerate(((-4.5, -38), (-2, -13), (0.5, 13), (3, 38)), 1):
        for s, l in LADOS:
            nome = 'leg_%s%d' % (l, i)
            m.bone(nome, 'body', (s * 5, 8.5, z), (0, -yaw if s < 0 else yaw, 0))
            # coxa sobe para fora, canela desce até o chão (pernas de cristal, juntas de pedra)
            m.cube(nome, x0(s, s * 5, 9), 7.75, z - 0.75, 9, 1.5, 1.5, 'cristal', rot=(0, 0, s * 40), piv=(s * 5, 8.5, z))
            kx, ky = s * (5 + 9 * math.cos(math.radians(40))), 8.5 + 9 * math.sin(math.radians(40))
            m.cube(nome, kx - 1, ky - 1, z - 1, 2, 2, 2, 'pedra_lisa')                          # joelho de pedra
            m.cube(nome, kx - 0.75, ky - 7, z - 0.75, 1.5, 6, 1.5, 'cristal', rot=(0, 0, s * 22), piv=(kx, ky, z))
            m.cube(nome, kx - 1, ky - 8, z - 1, 2, 1.5, 2, 'pedra_lisa', rot=(0, 0, s * 22), piv=(kx, ky, z))   # tornozelo
            m.cube(nome, kx - 0.75, ky - 14, z - 0.75, 1.5, 6, 1.5, 'cristal', rot=(0, 0, s * 22), piv=(kx, ky, z))
            m.cube(nome, kx - 0.5, ky - 16, z - 0.5, 1, 2, 1, 'cristal_ponta', rot=(0, 0, s * 22), piv=(kx, ky, z))
    m.pintar({'rosto_aranha': rosto_aranha, 'fiandeira': fiandeira})
    anim_aranha(m)
    return m

def rosto_aranha(f):
    pintar_pedra(f, P['pedra'], 3.8)
    for (x, y) in ((1, 1), (2, 1), (1, 2), (2, 2), (5, 1), (6, 1), (5, 2), (6, 2)): f.S(x, y, P['olho'][2], 255)   # 2 olhos grandes
    for (x, y) in ((2, 1), (5, 1)): f.S(x, y, P['olho'][3], 255)
    for (x, y) in ((3, 3), (4, 3), (0, 3), (7, 3)): f.S(x, y, P['olho'][1], 230)                             # olhos pequenos
    for x in range(2, 6): f.S(x, 5, hx('0e0912'))

def fiandeira(f):
    pintar_pedra(f, P['pedra'], 3.4)
    cx = f.w // 2
    for (x, y) in ((cx - 1, f.h - 3), (cx, f.h - 3), (cx - 1, f.h - 2), (cx, f.h - 2)): f.S(x, y, P['ametista'][5], 220)

def anim_aranha(m):
    pernas = [('leg_%s%d' % (l, i), s, i) for i in range(1, 5) for s, l in LADOS]
    a = Anim(m, 'idle', 2.4, True)
    a.onda('abdomen', 'rotation', (-3, 0, 0), 1); a.onda('body', 'position', (0, 0.3, 0), 1, 1)
    a.onda('fang_r', 'rotation', (8, 0, 0), 3); a.onda('fang_l', 'rotation', (8, 0, 0), 3, 0.6)
    a.ruido('head', 'rotation', (3, 8, 0), 0.8, 3)
    for n, s, i in pernas: a.ruido(n, 'rotation', (0, 3, 3), 1.0, i * 7 + s)
    a.onda('crystals', 'rotation', (1.5, 0, 0), 1, 2)
    # andar: duas tétrades alternadas (1 e 3 de um lado com 2 e 4 do outro)
    a = Anim(m, 'walk', 0.6, True)
    for n, s, i in pernas:
        grupo = (i % 2 == 1) == (s < 0)
        ph = 0 if grupo else math.pi
        a.onda(n, 'rotation', (0, 16, 0), 1, ph)                                  # balanço para frente/trás
        a.onda(n, 'rotation', (0, 0, -s * 12), 1, ph + math.pi / 2)              # levanta enquanto avança
    a.onda('body', 'position', (0, 0.5, 0), 2); a.onda('body', 'rotation', (0, 3, 2), 1)
    a.onda('abdomen', 'rotation', (2, -4, 0), 1, 0.8); a.onda('head', 'rotation', (0, -3, 0), 1)
    # ataque: empina, ergue as patas da frente e morde
    a = Anim(m, 'attack', 0.7, False)
    a.K('body', 'rotation', [(0, (0, 0, 0)), (0.25, (24, 0, 0), 'backout'), (0.4, (-8, 0, 0), 'expoin'), (0.7, (0, 0, 0))])
    a.K('body', 'position', [(0, (0, 0, 0)), (0.25, (0, 1.5, 1.5), 'out'), (0.4, (0, -0.5, -3), 'expoin'), (0.7, (0, 0, 0))])
    for s, l in LADOS:
        a.K('leg_%s1' % l, 'rotation', [(0, (0, 0, 0)), (0.25, (0, s * 10, s * 45), 'backout'), (0.42, (0, -s * 10, -s * 5), 'expoin'), (0.7, (0, 0, 0))])
        a.K('leg_%s2' % l, 'rotation', [(0, (0, 0, 0)), (0.25, (0, 0, s * 25), 'backout'), (0.42, (0, 0, 0), 'expoin'), (0.7, (0, 0, 0))])
        a.K('fang_' + l, 'rotation', [(0, (0, 0, 0)), (0.3, (-35, 0, s * 15), 'out'), (0.42, (25, 0, -s * 10), 'expoin'), (0.7, (0, 0, 0))])
    a.K('abdomen', 'rotation', [(0, (0, 0, 0)), (0.25, (-18, 0, 0), 'out'), (0.42, (8, 0, 0)), (0.7, (0, 0, 0))])
    a = Anim(m, 'hit', 0.4, False)
    a.K('body', 'rotation', [(0, (0, 0, 0)), (0.08, (-10, 0, 8), 'expoout'), (0.4, (0, 0, 0))])
    for n, s, i in pernas: a.K(n, 'rotation', [(0, (0, 0, 0)), (0.08, (0, 0, s * 18), 'expoout'), (0.4, (0, 0, 0))])
    a = Anim(m, 'death', 1.0, False)                                             # vira de barriga para cima e encolhe as patas
    a.K('body', 'rotation', [(0, (0, 0, 0)), (0.5, (0, 0, 170), 'backout'), (1, (0, 0, 180))])
    a.K('body', 'position', [(0, (0, 0, 0)), (0.25, (0, 5, 0), 'out'), (0.5, (0, 2, 0), 'in'), (1, (0, 3, 0))])
    for n, s, i in pernas: a.K(n, 'rotation', [(0, (0, 0, 0)), (0.5, (0, 0, s * 60), 'out'), (0.75, (0, 0, s * 75)), (1, (0, 0, s * 80))])

# ====================================================================== SENTINELA FANTASMA
def sentinela():
    m = Modelo('phantom_sentinel', 256, 128, bounds=(2.4, 2.6))
    m.bone('root', None, (0, 0, 0))
    m.bone('body', 'root', (0, 16, 0))
    m.cube('body', -6, 14, -4, 12, 9, 8, 'pano_liso', faces={'north': 'manto_frente'})
    m.cube('body', -7, 8, -4.5, 14, 6, 9, 'pano_liso', faces={'north': 'manto_meio'})
    m.bone('hem', 'body', (0, 8, 0))                                              # barra solta (balança atrasada)
    m.cube('hem', -8.5, 0, -5.5, 17, 8, 11, 'pano_rasgado', only=('north', 'south', 'east', 'west'))
    m.cube('hem', -8.4, 7.9, -5.4, 16.8, 0.6, 10.8, 'sombra', only=('down',))
    for (x, z, h) in ((-6.5, -5.5, 4.5), (-2.5, -5.7, 6.5), (1.5, -5.6, 4), (5.5, -5.5, 5.5), (7.8, -1.5, 5), (-8, 1.5, 4.5), (6.5, 4, 6), (1, 5.3, 5), (-4, 5.2, 4)):
        m.cristal('hem', x, 1.2, z, 1.6, h, rx=180)                                  # cristais pingando da barra
    m.cube('body', -9, 19.5, -5.5, 18, 4, 11, 'pano', faces={'north': 'gola', 'south': 'gola', 'east': 'gola', 'west': 'gola'})   # capa dos ombros
    for s, l in LADOS:
        for (dx, dz, h, rx, rz) in ((0, 0, 6, 0, 30), (2.2, -1.5, 4.5, -15, 55), (1.5, 2, 4, 25, 45), (-1.5, 1, 3.5, 20, 15)):
            m.cristal('body', s * (7.5 + dx), 23, dz, 2.2, h + 1, rx=rx, rz=-s * rz)
    m.bone('head', 'body', (0, 23, 0))
    m.cube('head', -5, 23, -5, 10, 10, 10, 'pano_liso', faces={'north': 'capuz_rosto'})
    m.cube('head', -3, 33, -2, 6, 2, 6, 'pano_liso')
    for (cx, cz, w, h, rx, rz) in ((0, 0, 2.6, 7, 0, 0), (-2.8, -0.5, 2, 5, -5, 25), (2.8, -0.5, 2, 5, -5, -25), (-1.5, 2.5, 1.6, 4, 30, 15),
                                   (1.8, 2.5, 1.6, 3.5, 32, -15), (-4.5, 1, 1.5, 3.5, 5, 60), (4.5, 1, 1.5, 3.5, 5, -60)):
        m.cristal('head', cx, 34.5 if abs(cx) < 3 else 32, cz, w, h, rx=rx, rz=rz)
    for s, l in LADOS:                                                            # mangas escondidas sob a capa (aparecem no feitiço)
        m.bone('arm_' + l, 'body', (s * 6, 21, 0))
        m.cube('arm_' + l, x0(s, s * 5.5, 3.5), 12, -2.5, 3.5, 9, 5, 'pano_liso')
        m.cristal('arm_' + l, s * 7.2, 12, -0.5, 2, 3.5, rx=180)
    m.pintar({'manto_frente': manto_frente, 'manto_meio': manto_meio, 'capuz_rosto': capuz_rosto, 'gola': gola})
    anim_sentinela(m)
    return m

def manto_frente(f):
    pintar_pano(f, barra=False)
    cx = f.w // 2
    for y in range(f.h):
        f.S(cx - 1, y, ramp(P['pano'], 1.2)); f.S(cx, y, ramp(P['pano'], 1.2))   # abertura do manto
        f.S(cx - 2, y, ramp(P['calcita'], 2.4)); f.S(cx + 1, y, ramp(P['calcita'], 2.4))
    for (x, y) in ((cx - 1, 1), (cx, 1), (cx - 3, 2), (cx - 2, 2), (cx - 1, 2), (cx, 2), (cx + 1, 2), (cx + 2, 2), (cx - 1, 3), (cx, 3), (cx - 1, 4), (cx, 4), (cx - 1, 5), (cx, 5)):
        f.S(x, y, P['ametista'][6], 255)                                          # cruz de cristal
    f.S(cx - 1, 2, P['ametista'][7], 255); f.S(cx, 2, P['ametista'][7], 255)

def manto_meio(f):
    pintar_pano(f, barra=False)
    cx = f.w // 2
    for y in range(f.h):
        f.S(cx - 1, y, ramp(P['pano'], 1.2)); f.S(cx, y, ramp(P['pano'], 1.2))
        f.S(cx - 2, y, ramp(P['calcita'], 2.4)); f.S(cx + 1, y, ramp(P['calcita'], 2.4))

def capuz_rosto(f):
    pintar_pano(f, barra=False, dobras=False)
    for y in range(1, f.h):
        for x in range(1, f.w - 1):
            borda = x in (1, f.w - 2) or y == 1
            f.S(x, y, ramp(P['calcita'], 2.6 + f.ruido(x, y, 0.6, 0.6)) if borda else hx('07040c'))
    for (x, y) in ((3, 4), (3, 5), (6, 4), (6, 5)): f.S(x, y, P['olho'][3], 255)
    for (x, y) in ((2, 4), (2, 5), (7, 4), (7, 5)): f.S(x, y, P['olho'][1], 120)

def gola(f):
    pintar_pano(f, barra=False)
    for x in range(f.w): f.S(x, f.h - 1, ramp(P['calcita'], 2.8 + (0.6 if x % 2 else 0)))   # barra clara da capa

def anim_sentinela(m):
    a = Anim(m, 'idle', 3.0, True)
    a.onda('root', 'position', (0, 1.4, 0), 1); a.onda('body', 'rotation', (2.5, 0, 1.5), 1, 0.7)
    a.onda('hem', 'rotation', (-4, 0, -2.5), 1, 1.6); a.ruido('head', 'rotation', (4, 12, 3), 0.6, 4)
    a.sym('arm', 'rotation', [(0, (2, 0, 0)), (1.5, (-2, 0, -2)), (3, (2, 0, 0))])
    a = Anim(m, 'walk', 2.0, True)
    a.onda('root', 'position', (0, 1.0, 0), 1); a.add('body', 'rotation', lambda t: [-14, 0, 0])
    a.onda('body', 'rotation', (2, 0, 3), 1); a.add('hem', 'rotation', lambda t: [18, 0, 0])
    a.onda('hem', 'rotation', (5, 0, 4), 2, 1.2); a.add('head', 'rotation', lambda t: [10, 0, 0])
    # ataque: abre a capa, ergue as mãos e lança a rajada (disparo em ~0,45 s)
    a = Anim(m, 'attack', 0.9, False)
    a.sym('arm', 'rotation', [(0, (0, 0, 0)), (0.35, (40, 0, -55), 'backout'), (0.45, (105, 0, -12), 'expoin'), (0.6, (100, 0, -10)), (0.9, (0, 0, 0))])
    a.K('body', 'rotation', [(0, (0, 0, 0)), (0.35, (12, 0, 0), 'out'), (0.45, (-12, 0, 0), 'expoin'), (0.9, (0, 0, 0))])
    a.K('head', 'rotation', [(0, (0, 0, 0)), (0.35, (-18, 0, 0), 'out'), (0.45, (10, 0, 0), 'expoin'), (0.9, (0, 0, 0))])
    a.K('hem', 'rotation', [(0, (0, 0, 0)), (0.45, (0, 0, 0)), (0.55, (18, 0, 0), 'expoout'), (0.9, (0, 0, 0))])
    a.K('root', 'position', [(0, (0, 0, 0)), (0.35, (0, 2, 0), 'out'), (0.45, (0, 1, -1.5), 'expoin'), (0.9, (0, 0, 0))])
    a = Anim(m, 'hit', 0.45, False)
    a.K('body', 'rotation', [(0, (0, 0, 0)), (0.08, (16, 0, -6), 'expoout'), (0.45, (0, 0, 0))])
    a.K('hem', 'rotation', [(0, (0, 0, 0)), (0.12, (-20, 0, 6), 'expoout'), (0.45, (0, 0, 0))])
    a.K('root', 'position', [(0, (0, 0, 0)), (0.08, (0, 0, 2), 'expoout'), (0.45, (0, 0, 0))])
    a = Anim(m, 'death', 1.0, False)                                             # gira, afunda e some
    a.K('root', 'rotation', [(0, (0, 0, 0)), (1, (0, 540, 0), 'in')])
    a.K('root', 'position', [(0, (0, 0, 0)), (0.3, (0, 3, 0), 'out'), (1, (0, -4, 0), 'in')])
    a.K('root', 'scale', [(0, (0, 0, 0)), (0.3, (0.1, 0.1, 0.1), 'out'), (1, (-0.97, -0.97, -0.97), 'in')])
    a.sym('arm', 'rotation', [(0, (0, 0, 0)), (0.3, (60, 0, -60), 'out'), (1, (60, 0, -80))])

CRIATURAS = [esqueleto, guardiao, aranha, sentinela]
NOMES = {'amethyst_skeleton': 'Esqueleto de Ametista', 'geode_golem': 'Guardião de Geodo', 'crystal_spider': 'Aranha de Cristal', 'phantom_sentinel': 'Sentinela Fantasma'}
