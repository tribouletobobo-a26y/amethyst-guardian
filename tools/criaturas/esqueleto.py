# Esqueleto de Ametista v2 (1.9.1): arqueiro de osso com coroa e coração de cristal, capa rasgada, aljava de flechas
# de cristal e um arco de cristal de verdade (corda em duas metades que é puxada, flecha que aparece na hora de atirar).
# Espaço de design = Blockbench (frente -Z, pés em y=0, direita em x<0). Convenções em motor.py.
import math, random
from motor import Modelo, Anim, P, hx, ramp, pintar_osso, pintar_pano

LADOS = ((-1, 'r'), (1, 'l'))
def x0(s, x, w): return x - w if s < 0 else x

# ---------------------------------------------------------------- pintores (densidade 2)
def caveira(f):
    """rosto da caveira: órbitas fundas com olhos roxos acesos, nariz em coração invertido, rachadura com cristal"""
    pintar_osso(f); d = getattr(f, 'd', 1); W, H = f.w, f.h
    def ret(x0_, y0_, x1, y1, c, gl=0):
        for y in range(int(y0_ * H), int(y1 * H)):
            for x in range(int(x0_ * W), int(x1 * W)): f.S(x, y, c, gl)
    for cx in (0.27, 0.73):                                         # órbitas
        for y in range(H):
            for x in range(W):
                dx, dy = (x + 0.5) / W - cx, (y + 0.5) / H - 0.42
                r = math.hypot(dx / 0.15, dy / 0.17)
                if r < 1: f.S(x, y, hx('140b1e') if r > 0.45 else P['olho'][3], 0 if r > 0.45 else 255)
                elif r < 1.25 and dy < 0: f.S(x, y, ramp(P['osso'], 1.5))
                if 0.45 < r < 0.7: f.S(x, y, P['olho'][1], 150)
    for y in range(int(H * 0.6), int(H * 0.74)):                     # nariz
        meio = int(W * 0.5); larg = int((y - H * 0.6) / (H * 0.14) * W * 0.07) + 1
        for x in range(meio - larg, meio + larg): f.S(x, y, hx('2a1f33'))
    ret(0.14, 0.86, 0.86, 1.0, ramp(P['osso'], 4.5))                 # dentes de cima
    for x in range(int(W * 0.14), int(W * 0.86), max(1, d)):
        if (x // d) % 2: ret(x / W, 0.88, (x + 1) / W, 1.0, ramp(P['osso'], 1.5))
    x = int(W * 0.62)                                                # rachadura da testa com veio de cristal
    for y in range(0, int(H * 0.25)):
        f.S(x, y, P['ametista'][5], 200); x += random.Random(y + f.k).choice((-1, 0, 1)) if y % 2 else 0

def dentes(f):
    pintar_osso(f); d = getattr(f, 'd', 1)
    for x in range(f.w):
        for y in range(min(f.h, d + 1)): f.S(x, y, ramp(P['osso'], 5 if (x // d) % 2 else 1.5))

def coracao(f):
    """cristal do coração, aceso por inteiro"""
    cx, cy = (f.w - 1) / 2, (f.h - 1) / 2
    for y in range(f.h):
        for x in range(f.w):
            r = math.hypot(x - cx, y - cy) / max(1, f.w / 2)
            f.S(x, y, ramp(P['ametista'], 7.2 - r * 3.2), 255)

def corda(f):
    for y in range(f.h):
        for x in range(f.w): f.S(x, y, hx('eedcff'), 200)

def capa(f):
    pintar_pano(f, rasgado=True)
    d = getattr(f, 'd', 1)
    if f.nome in ('north', 'south'):                                 # bordado de ametista na barra
        for x in range(f.w):
            y = int(f.h * 0.2) + (1 if (x // d) % 4 < 2 else 0)
            f.S(x, y, P['ametista'][5], 120)

def aljava(f):
    for y in range(f.h):
        for x in range(f.w):
            v = 2.6 + f.luz + f.forma(x, y) + f.ruido(x, y, 0.5, 0.5)
            if (y // max(1, getattr(f, 'd', 1))) % 5 == 0: v += 1.4          # tiras de couro
            f.S(x, y, ramp(P['madeira'], v))

# ---------------------------------------------------------------- modelo
def esqueleto():
    m = Modelo('amethyst_skeleton', 256, 256, bounds=(2, 2.4))
    m.bone('root', None, (0, 0, 0))
    for s, l in LADOS:
        m.bone('leg_' + l, 'root', (s * 2, 12, 0))
        m.cube('leg_' + l, s * 2 - 1.2, 10.8, -1.2, 2.4, 1.6, 2.4, 'osso')                   # cabeça do fêmur
        m.cube('leg_' + l, s * 2 - 0.7, 6.5, -0.7, 1.4, 4.5, 1.4, 'osso')
        m.bone('shin_' + l, 'leg_' + l, (s * 2, 6.5, 0))
        m.cube('shin_' + l, s * 2 - 1, 5.6, -1.3, 2, 1.6, 2.2, 'osso')                       # joelho
        m.cube('shin_' + l, s * 2 - 0.65, 1.2, -0.65, 1.3, 4.6, 1.3, 'osso')                 # tíbia
        m.cube('shin_' + l, s * 2 + s * 0.4 - 0.25, 1.6, 0.1, 0.5, 4, 0.5, 'osso_escuro')    # fíbula
        m.cube('shin_' + l, s * 2 - 1.2, 0, -2.6, 2.4, 1.2, 3.6, 'osso')                     # pé
        for k in range(3): m.cube('shin_' + l, s * 2 - 1.1 + k * 0.8, 0, -3.4, 0.6, 0.8, 0.9, 'osso_escuro')
        m.cristal('shin_' + l, s * 2, 6, -1.2, 1.4, 2.6, rx=-65)                             # cristal no joelho
        m.cristal('shin_' + l, s * 2 + s * 0.9, 1.4, 0.2, 1, 1.8, rz=-s * 50)
    m.bone('body', 'root', (0, 12, 0))
    m.cube('body', -3.6, 11, -1.6, 7.2, 2, 3.2, 'osso')                                     # bacia
    m.cube('body', -2.6, 10.4, -1.2, 5.2, 0.8, 2.4, 'osso_escuro')
    for k in range(4): m.cube('body', -0.75, 13 + k * 1.05, -0.5, 1.5, 0.85, 1.5, 'osso' if k % 2 else 'osso_escuro')   # vértebras
    m.bone('pano', 'body', (0, 11.5, -1.8))                                                 # tanga rasgada
    m.cube('pano', -2.8, 6.5, -2.1, 5.6, 5, 0.4, 'pano_rasgado')
    m.bone('pano_t', 'body', (0, 11.5, 1.8))
    m.cube('pano_t', -3.2, 5.5, 1.7, 6.4, 6, 0.4, 'pano_rasgado')
    m.bone('chest', 'body', (0, 17, 0))
    m.cube('chest', -0.75, 17, 0.6, 1.5, 7, 1.2, 'osso_escuro')                             # coluna
    m.cube('chest', -0.7, 17.6, -2.3, 1.4, 5.6, 0.6, 'osso')                                # esterno
    for k, y in enumerate((22.4, 21, 19.6, 18.2)):                                          # costelas (frente, lados e costas)
        larg = 4 - k * 0.25
        for s in (-1, 1):
            m.cube('chest', x0(s, s * 0.7, larg - 0.7), y, -2.2, larg - 0.7, 0.75, 0.6, 'osso')
            m.cube('chest', x0(s, s * (larg - 0.1), 0.7), y, -2.2, 0.7, 0.75, 3.2, 'osso')
            m.cube('chest', x0(s, s * 0.75, larg - 0.85), y, 0.8, larg - 0.85, 0.75, 0.5, 'osso_escuro')
    m.bone('heart', 'chest', (0, 20.3, -0.4))
    m.cube('heart', -1.1, 19.2, -1.5, 2.2, 2.2, 2.2, 'coracao', rot=(45, 0, 45), piv=(0, 20.3, -0.4))
    m.cube('chest', -5, 23.3, -1.2, 10, 1.2, 2.4, 'osso')                                    # clavículas
    for s in (-1, 1): m.cube('chest', x0(s, s * 1.2, 3.2), 19.5, 1.2, 3.2, 3.8, 0.6, 'osso')  # omoplatas
    for (cx, y, cz, w, h, rx, rz) in ((5.2, 24.4, 0, 2, 5.5, -10, -35), (6.4, 23.4, -0.8, 1.5, 3.8, -30, -60), (4.6, 24.5, 1.2, 1.5, 3.2, 30, -15),
                                      (6.2, 23.5, 1.3, 1.2, 2.6, 35, -55), (3.8, 24.4, -1, 1, 2.2, -35, -10)):
        m.cristal('chest', cx, y, cz, w, h, rx=rx, rz=rz)                                    # aglomerado no ombro esquerdo
    m.cristal('chest', -5.2, 24.4, 0, 1.5, 3.2, rx=10, rz=40)
    # capa rasgada presa nos ombros
    m.bone('cape', 'chest', (0, 23.6, 2))
    m.cube('cape', -4.2, 13.5, 1.9, 8.4, 10, 0.45, 'capa')
    m.cube('cape', -4.6, 23, 0.2, 9.2, 1.4, 2.2, 'pano_liso')                                # gola
    # aljava nas costas com flechas de cristal
    m.bone('quiver', 'chest', (1.5, 20, 2.8), (0, 0, -22))
    m.cube('quiver', 0.3, 15.5, 2.5, 2.4, 7.5, 2.4, 'aljava')
    m.cube('quiver', 0.1, 22.6, 2.3, 2.8, 0.7, 2.8, 'ouro')
    for k, (dx, dz, h) in enumerate(((0.9, 3.1, 3), (1.7, 3.7, 2.4), (1.1, 4.1, 2.7))):
        m.cube('quiver', dx, 23.2, dz, 0.5, h, 0.5, 'cristal_ponta' if k == 1 else 'cristal')
    m.cube('chest', -4.3, 15.8, -2.45, 0.5, 0.5, 0.5, 'couro')                              # alça (fita diagonal no peito)
    m.cube('chest', -4.2, 17, -2.45, 8.6, 0.6, 0.35, 'couro', rot=(0, 0, 38), piv=(0, 19.5, -2.3))
    m.cube('chest', -0.75, 24, -0.5, 1.5, 1, 1.5, 'osso_escuro')                            # pescoço
    m.bone('head', 'chest', (0, 24.5, 0))
    m.cube('head', -3.8, 25.4, -3.8, 7.6, 6.4, 7.6, 'osso', faces={'north': 'caveira'})
    m.cube('head', -3.9, 28.7, -4.1, 7.8, 0.7, 0.6, 'osso')                                 # arcada da sobrancelha
    for s in (-1, 1): m.cube('head', x0(s, s * 3.6, 0.7), 25.6, -3.4, 0.7, 1.4, 2, 'osso')  # maçãs do rosto
    m.bone('jaw', 'head', (0, 25.5, 0))
    m.cube('jaw', -3, 23.7, -4.1, 6, 1.7, 4.6, 'osso', faces={'north': 'dentes'})
    for (cx, cz, w, h, rx, rz) in ((0, 0, 2.2, 6.5, 0, 0), (-2.5, -1.5, 1.6, 4.8, -15, 22), (2.5, -1.2, 1.6, 5.2, -12, -22), (-1.5, 2, 1.6, 4.2, 25, 12),
                                   (1.8, 2.2, 1.4, 3.8, 28, -16), (3.4, 0.6, 1.2, 3.2, 0, -55), (-3.4, 1, 1.2, 2.8, 5, 50), (0, -3, 1.2, 2.6, -40, 0)):
        m.cristal('head', cx, 31.6, cz, w, h, rx=rx, rz=rz)                                  # coroa
    for s, l in LADOS:
        m.bone('arm_' + l, 'chest', (s * 5, 23, 0), (6 if l == 'r' else 0, 0, 0))
        m.cube('arm_' + l, s * 5 - 1.2, 21.6, -1.2, 2.4, 1.8, 2.4, 'osso')                   # ombro
        m.cube('arm_' + l, s * 5 - 0.65, 17.5, -0.65, 1.3, 4.5, 1.3, 'osso')                 # úmero
        m.bone('fore_' + l, 'arm_' + l, (s * 5, 17.5, 0))
        m.cube('fore_' + l, s * 5 - 0.9, 16.6, -0.9, 1.8, 1.3, 1.8, 'osso')                  # cotovelo
        m.cube('fore_' + l, s * 5 - 0.8, 12.4, -0.6, 0.6, 4.4, 0.6, 'osso')                  # rádio
        m.cube('fore_' + l, s * 5 + 0.2, 12.4, -0.3, 0.6, 4.4, 0.6, 'osso_escuro')           # ulna
        m.cube('fore_' + l, s * 5 - 1.3, 13.6, -1.3, 2.6, 1.5, 2.6, 'cristal')               # bracelete
        m.cube('fore_' + l, s * 5 - 0.95, 10.9, -0.95, 1.9, 1.5, 1.9, 'osso')                # mão
        for k in range(3): m.cube('fore_' + l, s * 5 - 0.85 + k * 0.65, 9.4, -0.85, 0.45, 1.6, 0.45, 'osso_escuro')
    # arco de cristal na mão direita: vertical, barriga para a frente
    m.bone('bow', 'fore_r', (-5, 11.5, 0))
    for (y, z, h, mat) in ((9.5, -1.9, 4, 'cabo'), (13.5, -1.6, 3, 'cristal'), (16.5, -0.9, 3, 'cristal'), (19.5, 0.1, 2.5, 'cristal'),
                           (22, 1.3, 1.5, 'cristal_ponta'), (6.5, -1.6, 3, 'cristal'), (3.5, -0.9, 3, 'cristal'), (1, 0.1, 2.5, 'cristal'),
                           (-0.5, 1.3, 1.5, 'cristal_ponta')):
        m.cube('bow', -5.8, y, z, 1.6, h, 1.4, mat)
    m.cube('bow', -6.3, 10.5, -2.4, 2.6, 2, 1.9, 'ouro')                                      # empunhadura
    m.cristal('bow', -5, 13.5, -2.2, 1.1, 2.4, rx=-60)
    m.cristal('bow', -5, 9.3, -2.2, 1.1, 2.4, rx=-120)
    # corda em duas metades (giram ao puxar) e flecha (escondida até puxar)
    m.bone('string_t', 'bow', (-5, 23, 1.9))
    m.cube('string_t', -5.15, 11.5, 1.75, 0.3, 11.5, 0.3, 'corda')
    m.bone('string_b', 'bow', (-5, 0, 1.9))
    m.cube('string_b', -5.15, 0, 1.75, 0.3, 11.5, 0.3, 'corda')
    m.bone('arrow', 'bow', (-5, 11.5, 1.9))
    m.cube('arrow', -5.25, 11.25, -7.5, 0.5, 0.5, 9.4, 'cabo')
    m.cube('arrow', -5.5, 11, -9.3, 1, 1, 1.9, 'cristal_ponta')
    m.cube('arrow', -5.4, 11.1, 1, 0.8, 0.8, 0.9, 'cristal')
    m.pintar({'caveira': caveira, 'dentes': dentes, 'coracao': coracao, 'corda': corda, 'capa': capa, 'aljava': aljava,
              'couro': lambda f: aljava(f)}, densidade=2)
    anim_esqueleto(m)
    return m

# ---------------------------------------------------------------- animações
POSE_R = (85, 35, 0); POSE_L = (85, 70, 0); FORE_L = (0, 60, 0); CH = -35
def puxar(a, t0, t1, t2, solta=True):
    """mira e puxa entre t0 e t1, segura até t2 e (se solta) solta a flecha em t2"""
    fim = a.length
    pose_r = POSE_R; pose_l = POSE_L
    a.K('arm_r', 'rotation', [(0, (0, 0, 0)), (t0, pose_r, 'backout'), (t2, pose_r), (t2 + 0.06, (pose_r[0] + 8, pose_r[1], 0), 'expoout'), (fim, (0, 0, 0))])
    a.K('bow', 'rotation', [(0, (0, 0, 0)), (t0, (-82, 0, -8), 'backout'), (t2, (-82, 0, -8)), (t2 + 0.06, (-92, 0, -8), 'expoout'), (fim, (0, 0, 0))])
    a.K('arm_l', 'rotation', [(0, (0, 0, 0)), (t0, (84, 20, 0), 'out'), (t1, pose_l, 'io'), (t2, pose_l), (t2 + 0.06, (70, 5, 25), 'expoout'), (fim, (0, 0, 0))])
    a.K('fore_l', 'rotation', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t1, FORE_L, 'io'), (t2, FORE_L), (t2 + 0.06, (0, 0, 0), 'expoout'), (fim, (0, 0, 0))])
    a.K('string_t', 'rotation', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t1, (-24, 0, 0), 'io'), (t2, (-24, 0, 0)), (t2 + 0.04, (6, 0, 0), 'expoout'), (t2 + 0.15, (0, 0, 0))])
    a.K('string_b', 'rotation', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t1, (24, 0, 0), 'io'), (t2, (24, 0, 0)), (t2 + 0.04, (-6, 0, 0), 'expoout'), (t2 + 0.15, (0, 0, 0))])
    some = (-1, -1, -1)
    a.K('arrow', 'scale', [(0, some), (t0 - 0.05, some), (t0, (0, 0, 0)), (t2, (0, 0, 0)), (t2 + 0.01, some), (fim, some)])
    a.K('arrow', 'position', [(0, (0, 0, 0)), (t0, (0, 0, 0)), (t1, (0, 0, 4.6), 'io'), (t2, (0, 0, 4.6))])
    a.K('chest', 'rotation', [(0, (0, 0, 0)), (t0, (0, CH * 0.8, 0), 'out'), (t2, (-3, CH, 0)), (t2 + 0.08, (5, CH * 0.85, 0), 'expoout'), (fim, (0, 0, 0))])
    a.K('head', 'rotation', [(0, (0, 0, 0)), (t0, (-4, -CH * 0.75, 0), 'out'), (t2, (-4, -CH * 0.9, 0)), (fim, (0, 0, 0))])
    a.K('jaw', 'rotation', [(0, (0, 0, 0)), (t2, (0, 0, 0)), (t2 + 0.08, (-14, 0, 0), 'expoout'), (fim, (0, 0, 0))])
    a.K('cape', 'rotation', [(0, (0, 0, 0)), (t2, (0, 0, 0)), (t2 + 0.08, (14, 0, 0), 'expoout'), (fim, (0, 0, 0))])

def esconde_flecha(a): a.K('arrow', 'scale', [(0, (-1, -1, -1)), (a.length, (-1, -1, -1))])

def anim_esqueleto(m):
    a = Anim(m, 'idle', 3.0, True); esconde_flecha(a)
    a.onda('chest', 'rotation', (1.5, 0, 0), 1); a.onda('body', 'position', (0, 0.25, 0), 1, 1.5)
    a.ruido('head', 'rotation', (4, 12, 2), 0.6, 1); a.onda('jaw', 'rotation', (-4, 0, 0), 2, 0.5)
    a.sym('arm', 'rotation', [(0, (0, 0, -3)), (1.5, (3, 0, -5)), (3, (0, 0, -3))])
    a.onda('cape', 'rotation', (4, 0, 1), 1, 0.7); a.onda('pano', 'rotation', (-3, 0, 0), 1, 1.1); a.onda('pano_t', 'rotation', (3, 0, 0), 1, 1.4)
    a.K('heart', 'scale', [(0, (0, 0, 0)), (0.2, (0.18, 0.18, 0.18), 'out'), (0.45, (0, 0, 0)), (0.65, (0.1, 0.1, 0.1), 'out'), (0.9, (0, 0, 0)), (3, (0, 0, 0))])
    a = Anim(m, 'walk', 1.0, True); esconde_flecha(a)
    W = 2 * math.pi
    for s_, l in ((1, 'r'), (-1, 'l')):                      # pernas alternadas (a esquerda meio ciclo atrás)
        a.add('leg_' + l, 'rotation', (lambda s_=s_: lambda t: [26 * s_ * math.sin(W * t), 0, 0])())
        # o joelho dobra enquanto a perna vai para a frente (fase de balanço) e quase estica no apoio
        a.add('shin_' + l, 'rotation', (lambda s_=s_: lambda t: [-6 - 42 * max(0.0, s_ * math.cos(W * t)) ** 1.5, 0, 0])())
        # braço oposto à perna do mesmo lado; o do arco balança menos
        amp = 12 if l == 'r' else 22
        a.add('arm_' + l, 'rotation', (lambda s_=s_, amp=amp: lambda t: [-amp * s_ * math.sin(W * t), 0, 0])())
        a.add('fore_' + l, 'rotation', (lambda s_=s_: lambda t: [-8 - 8 * max(0.0, -s_ * math.sin(W * t)), 0, 0])())
    a.add('body', 'position', lambda t: [0, 0.6 * abs(math.cos(W * t)) - 0.4, 0]); a.onda('chest', 'rotation', (0, 6, 0), 1, math.pi)
    a.onda('body', 'rotation', (0, 0, 2.5), 1)
    a.onda('head', 'rotation', (0, -5, -2), 1); a.onda('jaw', 'rotation', (-5, 0, 0), 2)
    a.onda('cape', 'rotation', (10, 0, 2), 2, 0.6); a.add('cape', 'rotation', lambda t: [8, 0, 0])
    a.onda('pano', 'rotation', (-10, 0, 0), 2, 0.4); a.onda('pano_t', 'rotation', (8, 0, 0), 2, 0.9)
    a.onda('quiver', 'rotation', (0, 0, 4), 2, 0.5)
    # tiro: ergue o arco, puxa a corda (a flecha aparece), solta em 0,55 s
    a = Anim(m, 'attack', 0.9, False); puxar(a, 0.18, 0.45, 0.55)
    # rajada: tira 3 flechas da aljava, puxa mais forte, o coração brilha e solta em 0,9 s
    a = Anim(m, 'volley', 1.3, False); puxar(a, 0.4, 0.75, 0.9)
    a.K('fore_l', 'rotation', [(0, (0, 0, 0)), (0.15, (-60, 30, 0), 'out'), (0.3, (-70, 30, 0)), (0.4, (0, 0, 0), 'io'), (0.75, FORE_L, 'io'), (0.9, FORE_L), (0.96, (0, 0, 0), 'expoout'), (1.3, (0, 0, 0))])
    a.K('arm_l', 'rotation', [(0, (0, 0, 0)), (0.15, (-150, 0, -20), 'out'), (0.3, (-160, 0, -20)), (0.4, (84, 20, 0), 'io'), (0.75, POSE_L, 'io'), (0.9, POSE_L), (0.96, (70, 5, 25), 'expoout'), (1.3, (0, 0, 0))])
    a.K('heart', 'scale', [(0, (0, 0, 0)), (0.4, (0.1, 0.1, 0.1)), (0.85, (0.6, 0.6, 0.6), 'in'), (0.95, (0, 0, 0), 'expoout'), (1.3, (0, 0, 0))])
    a.K('arrow', 'scale', [(0, (-1, -1, -1)), (0.35, (-1, -1, -1)), (0.4, (0.4, 0.4, 0)), (0.9, (0.4, 0.4, 0)), (0.91, (-1, -1, -1)), (1.3, (-1, -1, -1))])
    # coronhada: gira o arco e bate com ele de lado (quando o alvo chega perto demais)
    a = Anim(m, 'bash', 0.6, False); esconde_flecha(a)
    a.K('arm_r', 'rotation', [(0, (0, 0, 0)), (0.18, (60, -30, 40), 'out'), (0.3, (70, 40, -10), 'expoin'), (0.6, (0, 0, 0))])
    a.K('bow', 'rotation', [(0, (0, 0, 0)), (0.18, (-60, 0, 30), 'out'), (0.3, (-80, 0, -20), 'expoin'), (0.6, (0, 0, 0))])
    a.K('chest', 'rotation', [(0, (0, 0, 0)), (0.18, (0, 35, 0), 'out'), (0.3, (6, -30, 0), 'expoin'), (0.6, (0, 0, 0))])
    a.K('body', 'position', [(0, (0, 0, 0)), (0.18, (0, 0, 1)), (0.3, (0, 0, -1.5), 'expoin'), (0.6, (0, 0, 0))])
    a.K('leg_r', 'rotation', [(0, (0, 0, 0)), (0.3, (-20, 0, 0)), (0.6, (0, 0, 0))])
    a.K('jaw', 'rotation', [(0, (0, 0, 0)), (0.3, (-18, 0, 0), 'expoout'), (0.6, (0, 0, 0))])
    # salto para trás (recua quando você chega perto)
    a = Anim(m, 'dodge', 0.5, False); esconde_flecha(a)
    a.K('body', 'position', [(0, (0, 0, 0)), (0.1, (0, -1.5, 0), 'out'), (0.3, (0, 1.5, 0), 'out'), (0.5, (0, 0, 0), 'in')])
    a.K('chest', 'rotation', [(0, (0, 0, 0)), (0.1, (12, 0, 0)), (0.3, (-12, 0, 0)), (0.5, (0, 0, 0))])
    a.sym('leg', 'rotation', [(0, (0, 0, 0)), (0.1, (30, 0, 0)), (0.3, (-25, 0, 0)), (0.5, (0, 0, 0))])
    a.sym('shin', 'rotation', [(0, (0, 0, 0)), (0.1, (-50, 0, 0)), (0.3, (-10, 0, 0)), (0.5, (0, 0, 0))])
    a.sym('arm', 'rotation', [(0, (0, 0, 0)), (0.3, (-20, 0, -25)), (0.5, (0, 0, 0))])
    a.K('cape', 'rotation', [(0, (0, 0, 0)), (0.3, (-25, 0, 0)), (0.5, (0, 0, 0))])
    a = Anim(m, 'hit', 0.4, False); esconde_flecha(a)
    a.K('chest', 'rotation', [(0, (0, 0, 0)), (0.08, (14, 0, 6), 'expoout'), (0.4, (0, 0, 0))])
    a.K('head', 'rotation', [(0, (0, 0, 0)), (0.1, (16, -8, 0), 'expoout'), (0.4, (0, 0, 0))])
    a.K('jaw', 'rotation', [(0, (0, 0, 0)), (0.1, (-18, 0, 0), 'expoout'), (0.4, (0, 0, 0))])
    a.sym('arm', 'rotation', [(0, (0, 0, 0)), (0.1, (-14, 0, -18), 'expoout'), (0.4, (0, 0, 0))])
    a.K('cape', 'rotation', [(0, (0, 0, 0)), (0.1, (20, 0, 0), 'expoout'), (0.4, (0, 0, 0))])
    # morte: os joelhos cedem, desaba de costas, a caveira rola e o coração se apaga
    a = Anim(m, 'death', 1.2, False); esconde_flecha(a)
    a.sym('leg', 'rotation', [(0, (0, 0, 0)), (0.35, (70, 0, -10), 'in'), (1.2, (70, 0, -10))])
    a.sym('shin', 'rotation', [(0, (0, 0, 0)), (0.35, (-120, 0, 0), 'in'), (1.2, (-120, 0, 0))])
    a.K('body', 'position', [(0, (0, 0, 0)), (0.35, (0, -7, 1), 'in'), (0.6, (0, -10, 3), 'out'), (1.2, (0, -10, 3))])
    a.K('chest', 'rotation', [(0, (0, 0, 0)), (0.35, (-20, 0, 0)), (0.65, (60, 0, 10), 'out'), (1.2, (60, 0, 10))])
    a.K('head', 'position', [(0, (0, 0, 0)), (0.5, (0, 0, 0)), (0.75, (3, -6, -7), 'in'), (0.85, (4, -5, -8), 'out'), (1.2, (5, -6, -9))])
    a.K('head', 'rotation', [(0, (0, 0, 0)), (0.5, (0, 0, 0)), (1.2, (-30, 40, 70), 'out')])
    a.sym('arm', 'rotation', [(0, (0, 0, 0)), (0.6, (30, 0, -50), 'out'), (1.2, (30, 0, -50))])
    a.K('bow', 'position', [(0, (0, 0, 0)), (0.6, (0, 0, 0)), (1.2, (-3, -6, 0), 'in')])
    a.K('heart', 'scale', [(0, (0, 0, 0)), (0.3, (0.4, 0.4, 0.4), 'out'), (1.0, (-0.9, -0.9, -0.9), 'in'), (1.2, (-0.9, -0.9, -0.9))])
    a.K('cape', 'rotation', [(0, (0, 0, 0)), (0.6, (-40, 0, 0), 'out'), (1.2, (-50, 0, 0))])
