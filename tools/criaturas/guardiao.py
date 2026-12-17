# Guardião de Geodo v3 (1.9.3): cavaleiro de pedra baixo e largo, de armadura de ametista com frisos de ouro em espiral
# (grega), chifres de calcita e um olho de cristal aceso no visor — no estilo da referência do autor. No lugar da marreta:
# um ESCUDO-TORRE DE GEODO no braço esquerdo (aro de basalto, anel de calcita, miolo de ametista com cristais) e uma
# MANOPLA DE CRISTAL no punho direito. Diferente do Colosso (gigante de ardósia com foice): é atarracado e defensivo.
# Espaço de design = Blockbench (frente -Z, pés em y=0, direita em x<0). Convenções em motor.py.
import math, random
from motor import Modelo, Anim, P, hx, ramp, pal, pintar_cristal, pintar_calcita, pintar_pedra

LADOS = ((-1, 'r'), (1, 'l'))
def x0(s, x, w): return x - w if s < 0 else x
PLACA = pal('17111f', '201829', '2b2136', '372a45', '443455', '524066', '614c78', '725a8c')   # pedra-ametista escura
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

def escudo(f):
    """face do escudo: aro de ouro, basalto, anel de calcita e o miolo de ametista rachado e aceso"""
    d = getattr(f, 'd', 1); cx, cy = (f.w - 1) / 2, (f.h - 1) / 2
    for y in range(f.h):
        for x in range(f.w):
            rx, ry = (x - cx) / (f.w * 0.5), (y - cy) / (f.h * 0.5)
            r = math.hypot(rx * 1.0, ry * 0.75)
            b = min(x, y, f.w - 1 - x, f.h - 1 - y)
            if b < d: c, gl = ramp(OURO, 3.8), 0
            elif b < 2 * d: c, gl = ramp(OURO, 2.6), 0
            elif r > 0.62: c, gl = ramp(P['basalto'], 3 + f.ruido(x, y, 0.7, 0.6)), 0
            elif r > 0.48: c, gl = ramp(P['calcita'], 3 + f.ruido(x, y, 0.6, 0.6)), 0
            else: c, gl = ramp(P['ametista'], 6.5 - r * 7 + f.ruido(x, y, 0.8, 0.7)), 230
            f.S(x, y, c, gl)
    for (gx, gy) in ((1.5, 1.5), (f.w / d - 3.5, 1.5), (1.5, f.h / d - 3.5), (f.w / d - 3.5, f.h / d - 3.5)):
        _grega(f, int(gx) + 1, int(gy) + 1, 1)

# ---------------------------------------------------------------- modelo
def guardiao():
    m = Modelo('geode_golem', 512, 512, bounds=(2.4, 2.3))
    m.bone('root', None, (0, 0, 0))
    for s, l in LADOS:
        m.bone('leg_' + l, 'root', (s * 3, 11, 0))
        m.cube('leg_' + l, s * 3 - 2.5, 5, -2.5, 5, 6.5, 5, 'placa')
        m.bone('shin_' + l, 'leg_' + l, (s * 3, 5.5, 0))
        m.cube('shin_' + l, s * 3 - 2.8, 0, -2.8, 5.6, 5.5, 5.6, 'placa')
        m.cube('shin_' + l, s * 3 - 2.9, 0, -4.4, 5.8, 2.2, 1.7, 'placa')                         # biqueira
        m.cube('shin_' + l, s * 3 - 2.2, 3.4, -3.6, 4.4, 4.2, 0.9, 'placa_ouro', faces={'north': 'placa_ouro'})  # joelheira
        m.cube('shin_' + l, s * 3 - 3, 0, -3, 6, 0.6, 6, 'ouro')                                  # sola de ouro
    m.bone('body', 'root', (0, 11, 0))
    m.cube('body', -5.5, 10, -3.6, 11, 3.2, 7.2, 'placa')                                         # quadril
    m.cube('body', -2.2, 10.2, -4.2, 4.4, 2.8, 0.8, 'ouro')                                       # fivela
    m.cube('body', -1.2, 10.8, -4.5, 2.4, 1.6, 0.5, 'cristal_forte')
    for s, l in LADOS:                                                                             # faldas
        m.bone('tasset_' + l, 'body', (s * 3, 10.5, -3.8))
        m.cube('tasset_' + l, s * 3 - 2.3, 5.8, -4.3, 4.6, 4.8, 0.9, 'placa_ouro')
    m.bone('chest', 'body', (0, 13, 0))
    m.cube('chest', -6.5, 13, -4, 13, 10, 8, 'placa', faces={'north': 'peito'})
    m.cube('chest', -4.6, 22.6, -3.3, 9.2, 1.8, 6.6, 'placa')                                     # gola
    m.cube('chest', -5.5, 14, 3.9, 11, 8, 1, 'placa_ouro')                                        # placa das costas
    m.bone('core', 'chest', (0, 18.4, -4.4))
    m.cube('core', -1.4, 17, -5.2, 2.8, 2.8, 1.6, 'cristal_forte', rot=(0, 0, 45), piv=(0, 18.4, -4.4))
    # geodo rachado nas costas, de onde saem cristais
    for (cx, y, cz, w, h, rx, rz) in ((-3, 21.5, 4.5, 2, 5, 35, 15), (-0.5, 22, 5, 2.4, 6.5, 40, 0), (2.5, 21.5, 4.6, 1.8, 4.5, 35, -20),
                                      (1, 19, 5.2, 1.6, 3.5, 70, -10), (-2, 18.5, 5.2, 1.4, 3, 70, 15)):
        m.cristal('chest', cx, y, cz, w, h, rx=rx, rz=rz)
    m.bone('head', 'chest', (0, 23, -0.5))
    m.cube('head', -3.5, 23.2, -4.6, 7, 7, 7, 'placa', faces={'north': 'visor'})
    m.cube('head', -3.9, 29.6, -5, 7.8, 0.9, 7.8, 'ouro')                                         # aro do elmo
    m.cube('head', -3.0, 30.5, -4.1, 6, 0.8, 6, 'placa')
    for s, l in LADOS:                                                                             # chifres de calcita
        m.bone('horn_' + l, 'head', (s * 3.5, 28, -1))
        m.cube('horn_' + l, x0(s, s * 3.5, 3.4), 26.6, -2.3, 3.4, 2.6, 2.6, 'calcita')
        m.cube('horn_' + l, x0(s, s * 6.4, 2.2), 29.2, -2.1, 2.2, 2.6, 2.2, 'calcita')
        m.cube('horn_' + l, x0(s, s * 6.9, 1.5), 31.8, -1.8, 1.5, 1.8, 1.5, 'calcita')
        m.cristal('horn_' + l, s * 7.6, 33.5, -1.05, 1.0, 2.0, rz=-s * 10)
    for s, l in LADOS:
        m.bone('arm_' + l, 'chest', (s * 7.5, 21.5, 0))
        m.cube('arm_' + l, x0(s, s * 5.6, 6), 19.2, -3.8, 6, 5.2, 7.6, 'placa_ouro', faces={'up': 'placa_ouro'})   # ombreira
        m.cube('arm_' + l, x0(s, s * 6.2, 5.6), 18.2, -3.4, 5.6, 1.2, 6.8, 'placa')
        m.cube('arm_' + l, s * 8.8 - 2, 13.5, -2, 4, 6, 4, 'placa')                                # braço
        m.bone('fore_' + l, 'arm_' + l, (s * 8.8, 13.8, 0))
        m.cube('fore_' + l, s * 8.8 - 2.4, 7.6, -2.4, 4.8, 6.4, 4.8, 'placa_ouro')                 # braçadeira
        m.cube('fore_' + l, s * 8.8 - 2.1, 4.4, -2.1, 4.2, 3.4, 4.2, 'placa')                      # punho
        m.cube('fore_' + l, s * 8.8 - 2.6, 7.2, -2.6, 5.2, 0.8, 5.2, 'ouro')
    # manopla de cristal no punho direito: três esporões nos nós dos dedos e cristais no dorso
    for k, y in enumerate((7.0, 5.8, 4.6)):
        m.cristal('fore_r', -8.8 + (k - 1) * 0.3, y, -2.0, 1.3, 2.4 if k != 1 else 3, rx=-90)
    m.cristal('fore_r', -10.8, 6.5, 0, 1.6, 3, rz=60)
    m.cristal('fore_r', -10.8, 9.5, 0.5, 1.3, 2.4, rz=50)
    # escudo-torre de geodo no braço esquerdo (face virada para fora, +X)
    m.bone('shield', 'fore_l', (11.4, 9, 0))
    m.cube('shield', 11.2, 0.5, -5.5, 1.4, 16, 11, 'placa', faces={'east': 'escudo'})
    m.cube('shield', 12.6, 6.4, -2.3, 0.8, 4.2, 4.6, 'calcita')                                    # anel em relevo
    m.cube('shield', 12.6, 7.2, -1.5, 1.4, 2.6, 3, 'cristal_forte')
    for (y, z, h, rz, rx) in ((8.5, 0, 4, -80, 0), (9.6, -1.3, 3, -60, -25), (7.4, 1.2, 3.2, -100, 20), (10.2, 1.0, 2.4, -55, 30), (6.8, -1.2, 2.6, -110, -25)):
        m.cristal('shield', 13.4, y, z, 1.4, h, rz=rz, rx=rx)
    for zz in (-5.8, 5.4): m.cube('shield', 11, 0.2, zz, 1.8, 16.6, 0.4, 'ouro')
    m.cube('shield', 11, 16.3, -5.8, 1.8, 0.5, 11.6, 'ouro'); m.cube('shield', 11, 0.1, -5.8, 1.8, 0.5, 11.6, 'ouro')
    m.pintar({'placa': placa, 'placa_ouro': placa_ouro, 'peito': peito, 'visor': visor, 'escudo': escudo}, densidade=2)
    anim_guardiao(m)
    return m

# ---------------------------------------------------------------- animações
BLOQ_L = (30, 90, 15); BLOQ_F = (-30, 0, 0)       # pose do escudo levantado na frente (ajustada no preview)

def anim_guardiao(m):
    W = 2 * math.pi
    a = Anim(m, 'idle', 3.2, True)
    a.onda('chest', 'rotation', (1.5, 0, 0), 1); a.onda('body', 'position', (0, 0.25, 0), 1, 1.5)
    a.ruido('head', 'rotation', (3, 12, 2), 0.5, 2)
    a.sym('arm', 'rotation', [(0, (0, 0, -2)), (1.6, (2, 0, -4)), (3.2, (0, 0, -2))])
    a.K('core', 'scale', [(0, (0, 0, 0)), (0.25, (0.25, 0.25, 0.25), 'out'), (0.6, (0, 0, 0)), (3.2, (0, 0, 0))])
    a = Anim(m, 'walk', 1.4, True)                                 # passos pesados, pernas alternadas
    T = 1.4
    for s_, l in ((1, 'r'), (-1, 'l')):
        a.add('leg_' + l, 'rotation', (lambda s_=s_: lambda t: [20 * s_ * math.sin(W * t / T), 0, 0])())
        a.add('shin_' + l, 'rotation', (lambda s_=s_: lambda t: [-30 * max(0.0, s_ * math.cos(W * t / T)) ** 1.5, 0, 0])())
        a.add('arm_' + l, 'rotation', (lambda s_=s_: lambda t: [-14 * s_ * math.sin(W * t / T), 0, 0])())
        a.add('tasset_' + l, 'rotation', (lambda s_=s_: lambda t: [-12 * max(0.0, s_ * math.sin(W * t / T)), 0, 0])())
    a.add('body', 'position', lambda t: [0, 0.8 * abs(math.cos(W * t / T)) - 0.6, 0])
    a.onda('body', 'rotation', (0, 0, 3), 1); a.onda('chest', 'rotation', (0, 7, 0), 1, math.pi)
    a.onda('head', 'rotation', (0, -5, 0), 1)
    # soco com a manopla: puxa o braço para trás e soca em 0,4 s
    a = Anim(m, 'attack', 0.8, False)
    a.K('arm_r', 'rotation', [(0, (0, 0, 0)), (0.28, (-40, 20, -15), 'out'), (0.4, (95, -10, 0), 'expoin'), (0.55, (90, -10, 0)), (0.8, (0, 0, 0))])
    a.K('fore_r', 'rotation', [(0, (0, 0, 0)), (0.28, (-50, 0, 0), 'out'), (0.4, (0, 0, 0), 'expoin'), (0.8, (0, 0, 0))])
    a.K('chest', 'rotation', [(0, (0, 0, 0)), (0.28, (-5, -30, 0), 'out'), (0.4, (10, 25, 0), 'expoin'), (0.55, (8, 22, 0)), (0.8, (0, 0, 0))])
    a.K('body', 'position', [(0, (0, 0, 0)), (0.28, (0, -0.5, 1.5)), (0.4, (0, -0.8, -2.5), 'expoin'), (0.8, (0, 0, 0))])
    a.K('leg_r', 'rotation', [(0, (0, 0, 0)), (0.4, (-20, 0, 0)), (0.8, (0, 0, 0))])
    a.K('leg_l', 'rotation', [(0, (0, 0, 0)), (0.4, (20, 0, 0)), (0.8, (0, 0, 0))])
    # pancada no chão: ergue os dois punhos e desce com tudo em 0,8 s
    a = Anim(m, 'slam', 1.4, False)
    a.sym('arm', 'rotation', [(0, (0, 0, 0)), (0.55, (-165, 0, -15), 'out'), (0.68, (-170, 0, -15)), (0.8, (-40, 0, -5), 'expoin'), (1.05, (-40, 0, -5)), (1.4, (0, 0, 0))])
    a.sym('fore', 'rotation', [(0, (0, 0, 0)), (0.55, (-20, 0, 0)), (0.8, (0, 0, 0), 'expoin'), (1.4, (0, 0, 0))])
    a.K('chest', 'rotation', [(0, (0, 0, 0)), (0.55, (-18, 0, 0), 'out'), (0.8, (35, 0, 0), 'expoin'), (1.05, (32, 0, 0)), (1.4, (0, 0, 0))])
    a.K('body', 'position', [(0, (0, 0, 0)), (0.55, (0, 1.2, 0), 'out'), (0.8, (0, -3, 0), 'expoin'), (1.05, (0, -3, 0)), (1.4, (0, 0, 0))])
    a.sym('leg', 'rotation', [(0, (0, 0, 0)), (0.8, (35, 0, -6), 'expoin'), (1.05, (35, 0, -6)), (1.4, (0, 0, 0))])
    a.sym('shin', 'rotation', [(0, (0, 0, 0)), (0.8, (-55, 0, 0), 'expoin'), (1.05, (-55, 0, 0)), (1.4, (0, 0, 0))])
    a.K('core', 'scale', [(0, (0, 0, 0)), (0.7, (0.6, 0.6, 0.6), 'in'), (0.85, (0, 0, 0), 'expoout'), (1.4, (0, 0, 0))])
    # empurrão com o escudo
    a = Anim(m, 'bash', 0.7, False)
    a.K('arm_l', 'rotation', [(0, (0, 0, 0)), (0.2, BLOQ_L, 'out'), (0.32, (BLOQ_L[0] + 25, BLOQ_L[1], BLOQ_L[2]), 'expoin'), (0.45, BLOQ_L), (0.7, (0, 0, 0))])
    a.K('fore_l', 'rotation', [(0, (0, 0, 0)), (0.2, BLOQ_F), (0.7, (0, 0, 0))])
    a.K('chest', 'rotation', [(0, (0, 0, 0)), (0.2, (0, 25, 0), 'out'), (0.32, (8, -15, 0), 'expoin'), (0.7, (0, 0, 0))])
    a.K('body', 'position', [(0, (0, 0, 0)), (0.2, (0, 0, 1)), (0.32, (0, 0, -3), 'expoin'), (0.7, (0, 0, 0))])
    # defesa: levanta o escudo, segura e baixa (2 s)
    a = Anim(m, 'block', 2.0, False)
    a.K('arm_l', 'rotation', [(0, (0, 0, 0)), (0.2, BLOQ_L, 'backout'), (1.75, BLOQ_L), (2.0, (0, 0, 0))])
    a.K('fore_l', 'rotation', [(0, (0, 0, 0)), (0.2, BLOQ_F), (1.75, BLOQ_F), (2.0, (0, 0, 0))])
    a.K('chest', 'rotation', [(0, (0, 0, 0)), (0.2, (6, 18, 0), 'out'), (1.75, (6, 18, 0)), (2.0, (0, 0, 0))])
    a.K('head', 'rotation', [(0, (0, 0, 0)), (0.2, (6, -14, 0)), (1.75, (6, -14, 0)), (2.0, (0, 0, 0))])
    a.K('body', 'position', [(0, (0, 0, 0)), (0.2, (0, -1, 0)), (1.75, (0, -1, 0)), (2.0, (0, 0, 0))])
    a.sym('leg', 'rotation', [(0, (0, 0, 0)), (0.2, (12, 0, -6)), (1.75, (12, 0, -6)), (2.0, (0, 0, 0))])
    a.sym('shin', 'rotation', [(0, (0, 0, 0)), (0.2, (-20, 0, 0)), (1.75, (-20, 0, 0)), (2.0, (0, 0, 0))])
    a = Anim(m, 'hit', 0.45, False)
    a.K('chest', 'rotation', [(0, (0, 0, 0)), (0.1, (-10, 0, 5), 'expoout'), (0.45, (0, 0, 0))])
    a.K('head', 'rotation', [(0, (0, 0, 0)), (0.1, (-12, 6, 0), 'expoout'), (0.45, (0, 0, 0))])
    a.K('core', 'scale', [(0, (0, 0, 0)), (0.08, (0.4, 0.4, 0.4), 'expoout'), (0.45, (0, 0, 0))])
    # morte: cai de joelhos, o escudo tomba e ele desaba para a frente; o núcleo se apaga
    a = Anim(m, 'death', 1.5, False)
    a.sym('leg', 'rotation', [(0, (0, 0, 0)), (0.4, (85, 0, -8), 'in'), (1.5, (85, 0, -8))])
    a.sym('shin', 'rotation', [(0, (0, 0, 0)), (0.4, (-90, 0, 0), 'in'), (1.5, (-90, 0, 0))])
    a.K('body', 'position', [(0, (0, 0, 0)), (0.4, (0, -5.5, 0), 'in'), (0.5, (0, -5, 0)), (1.0, (0, -5, 0)), (1.3, (0, -9, -4), 'in'), (1.5, (0, -9.5, -4.5))])
    a.K('body', 'rotation', [(0, (0, 0, 0)), (0.5, (8, 0, 0)), (1.0, (12, 0, 0)), (1.3, (80, 0, 0), 'in'), (1.5, (85, 0, 0))])
    a.K('arm_l', 'rotation', [(0, (0, 0, 0)), (0.5, (0, 0, 15)), (1.0, (0, 0, 30), 'out'), (1.5, (-30, 0, 30))])
    a.K('arm_r', 'rotation', [(0, (0, 0, 0)), (0.5, (10, 0, -10)), (1.3, (-80, 0, -20), 'in'), (1.5, (-85, 0, -20))])
    a.K('head', 'rotation', [(0, (0, 0, 0)), (0.5, (20, 0, 0)), (1.5, (25, 15, 0))])
    a.K('core', 'scale', [(0, (0, 0, 0)), (0.3, (0.4, 0.4, 0.4)), (1.4, (-0.85, -0.85, -0.85), 'in'), (1.5, (-0.85, -0.85, -0.85))])
