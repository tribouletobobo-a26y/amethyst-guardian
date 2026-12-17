# Armaduras 3D (1.8.8): modelo completo de cada conjunto, vestido num jogador, com textura pintada face por face.
# Espaço de design = Blockbench (y para cima, frente -Z, lado direito do jogador em x<0), corpo do jogador padrão:
#   cabeça x-4..4 y24..32 | tronco x-4..4 y12..24 z-2..2 | braço dir. x-8..-4 y12..24 | perna dir. x-3.9..0.1 y0..12
# Exporta para o jogo: assets/amethystguardian/armor/<conjunto>.json (quads já girados, no espaço de cada parte do
# modelo do jogador) + textures/entity/armor/<conjunto>.png, além do projeto .bbmodel e das prévias.
# uso: python3 tools/armaduras/armaduras.py
import os, sys, json, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'criaturas'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from motor import Modelo, P, pal, hx, ramp, PINTORES, pintar_cristal, R, M

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
A = os.path.join(RAIZ, 'src/main/resources/assets/amethystguardian')
OSSOS = {'head': (0, 24, 0), 'body': (0, 24, 0), 'arm_r': (-5, 22, 0), 'arm_l': (5, 22, 0), 'leg_r': (-1.9, 12, 0), 'leg_l': (1.9, 12, 0)}
PARTE = {'head': 0, 'body': 1, 'arm_r': 2, 'arm_l': 3, 'leg_r': 4, 'leg_l': 5}
SLOTS = ('head', 'chest', 'legs', 'feet')

# ====================================================================== pintores (por conjunto: paleta da placa e do friso)
def pintores(placa, friso, escuro):
    import random as _r
    def bisel(f, x, y, forte=1.0):
        """luz de chanfro: borda de cima/esquerda clara, de baixo/direita escura (2 pixels com densidade 2)"""
        d = getattr(f, 'd', 1); v = 0.0
        if y < d: v += 1.2 * forte
        elif y < 2 * d and f.h > 6 * d: v += 0.4 * forte
        if y >= f.h - d: v -= 1.3 * forte
        elif y >= f.h - 2 * d and f.h > 6 * d: v -= 0.4 * forte
        if x < d: v += 0.6 * forte
        if x >= f.w - d: v -= 0.8 * forte
        return v
    def chapa(f, borda=True, painel=False):
        d = getattr(f, 'd', 1); rng = _r.Random(f.k)
        grande = f.w >= 9 * d and f.h >= 7 * d
        for y in range(f.h):
            for x in range(f.w):
                v = 3.5 + f.luz * 0.9 - (y / max(1, f.h - 1)) * 0.9 + f.ruido(x, y, 0.45, 0.35) + bisel(f, x, y)
                if f.lado and f.h >= 8 * d and (y // d) % 5 == 4: v -= 0.9            # sulcos horizontais (placas sobrepostas)
                if f.lado and f.h >= 8 * d and (y // d) % 5 == 0 and y >= d: v += 0.5
                f.S(x, y, ramp(placa, v))
        if borda and f.lado and f.w >= 5 * d and f.h >= 4 * d:                         # friso embutido a 1 unidade da borda
            i = d
            for x in range(i, f.w - i):
                f.S(x, i, ramp(friso, 3.4 + f.luz * 0.4)); f.S(x, f.h - 1 - i, ramp(friso, 1.6 + f.luz * 0.4))
            for y in range(i, f.h - i):
                f.S(i, y, ramp(friso, 3.0 + f.luz * 0.4)); f.S(f.w - 1 - i, y, ramp(friso, 2.0 + f.luz * 0.4))
        if grande:                                                                    # rebites nos cantos
            for (x, y) in ((2 * d + 1, 2 * d + 1), (f.w - 2 * d - 2, 2 * d + 1), (2 * d + 1, f.h - 2 * d - 2), (f.w - 2 * d - 2, f.h - 2 * d - 2)):
                f.S(x, y, ramp(friso, 4.4)); f.S(x + 1, y + 1, ramp(placa, 0.6))
        if painel and grande:
            for y in range(3 * d, f.h - 3 * d):
                for x in range(3 * d, f.w - 3 * d):
                    if x in (3 * d, f.w - 3 * d - 1) or y in (3 * d, f.h - 3 * d - 1): f.S(x, y, ramp(placa, 1.4 + f.luz * 0.5))
        for _ in range(f.w * f.h // (60 * d * d)):                                    # arranhões claros
            x, y = rng.randrange(f.w), rng.randrange(f.h)
            for k in range(rng.randint(2, 3 * d)):
                if 0 <= x + k < f.w and 0 <= y + k < f.h: f.S(x + k, y + k, ramp(placa, 5.2))
    def faixa(f):
        d = getattr(f, 'd', 1)
        for y in range(f.h):
            for x in range(f.w):
                t = y / max(1, f.h - 1)
                v = 3.6 - 1.8 * t + f.luz * 0.5 + f.ruido(x, y, 0.35, 0.3)                 # metal: claro em cima, escuro embaixo
                if y < d: v += 0.8
                if f.lado and f.w > 6 * d and (x // d) % 4 == 3: v -= 1.1                 # sulcos
                f.S(x, y, ramp(friso, v))
        if f.lado and f.w >= 10 * d and f.h >= 2 * d:                                  # pinos brilhantes
            for x in range(3 * d, f.w - 2 * d, 6 * d): f.S(x, f.h // 2, ramp(friso, 4.6))
    def tecido(f):
        d = getattr(f, 'd', 1)
        for y in range(f.h):
            for x in range(f.w):
                anel = ((x // d) + (y // d)) % 2 == 0                                    # cota de malha
                v = 1.6 + f.luz * 0.6 + (0.9 if anel else -0.2) + f.ruido(x, y, 0.3, 0.3)
                f.S(x, y, ramp(escuro, v))
    def losango(f, glow=True):
        """placa com moldura dupla em losango e a gema facetada no meio (peito)"""
        chapa(f, borda=False)
        cx, cy = (f.w - 1) / 2, (f.h - 1) / 2; Rr = min(f.w, f.h) / 2 - 0.5; dd = getattr(f, 'd', 1)
        for y in range(f.h):
            for x in range(f.w):
                D = abs(x - cx) + abs(y - cy)                                         # distância em losango, em pixels
                if Rr - 1.5 * dd < D <= Rr: f.S(x, y, ramp(friso, 3.8 if (x < cx) else 2.4))
                elif Rr - 2.2 * dd < D <= Rr - 1.5 * dd: f.S(x, y, ramp(placa, 0.6))
                elif Rr - 3.2 * dd < D <= Rr - 2.2 * dd: f.S(x, y, ramp(friso, 2.9 if y < cy else 2.2))
                elif D <= Rr - 3.2 * dd:                                               # gema: 4 facetas
                    t = 6.6 if (x <= cx and y <= cy) else 5.4 if (x > cx and y <= cy) else 4.6 if (x <= cx) else 3.6
                    t -= D / max(1, Rr) * 1.2
                    f.S(x, y, ramp(P['ametista'], t), 255 if glow else 0)
        f.S(int(cx) - 1, int(cy) - 1, (255, 255, 255), 255)
    def costas(f):
        d = getattr(f, 'd', 1)
        chapa(f, borda=False)
        cx = (f.w - 1) / 2
        for y in range(f.h):
            for x in range(f.w):
                if abs(abs(x - cx) - (f.h * 0.55 - y) * 0.55) < 0.7 * d and y < f.h * 0.55:
                    f.S(x, y, ramp(friso, 3.4 if x < cx else 2.4))                      # V do friso
                if abs(x - cx) < 1.3 * d and y >= f.h * 0.45:
                    f.S(x, y, ramp(placa, 4.8 if x < cx else 2.0))                      # faixa central (tabardo)
                    if (y // d) % 3 == 0: f.S(x, y, ramp(friso, 3.2))
    def rosto_aberto(f):
        d = getattr(f, 'd', 1)
        for y in range(f.h):
            for x in range(f.w):
                dentro = d <= x <= f.w - 1 - d and y >= 2 * d
                if dentro: f.S(x, y, None, 0, 0)
                else:
                    v = 3.2 + f.ruido(x, y, 0.4, 0.3) + bisel(f, x, y, 0.6)
                    if y in (2 * d - 1,) or x in (d - 1, f.w - d): v -= 1.2              # sombra junto ao rosto
                    f.S(x, y, ramp(friso, v))
    def clara(f):
        d = getattr(f, 'd', 1)
        for y in range(f.h):
            for x in range(f.w):
                v = 4.8 + f.luz * 0.8 - (y / max(1, f.h - 1)) * 1.6 + f.ruido(x, y, 0.4, 0.3)
                if x < d: v += 0.9
                if x >= f.w - d: v -= 1.3
                if f.w >= 3 * d and x == f.w // 2 and y > f.h * 0.15: v -= 0.6           # nervura no meio da lâmina
                f.S(x, y, ramp(placa, v))
    def rasgado(f, barra=False):
        rng = _r.Random(f.k); d = getattr(f, 'd', 1)
        for y in range(f.h):
            for x in range(f.w):
                v = 1.3 + f.luz * 0.5 + f.ruido(x, y, 0.5, 0.4) + 0.6 * math.sin(x * 1.4 / d)
                f.S(x, y, ramp(friso if not barra else escuro, v if not barra else v + 1))
                if barra and (x < d or x >= f.w - d or f.h - 4 * d <= y < f.h - 3 * d):
                    f.S(x, y, ramp(friso, 3.0 + (0.8 if (x // d + y // d) % 3 == 0 else 0)))
        if f.nome in ('north', 'south') and not barra:
            for x in range(0, f.w, d):
                r = rng.choice((0, 1, 2, 3)) * d
                for xx in range(x, min(f.w, x + d)):
                    for y in range(f.h - r, f.h): f.S(xx, y, None, 0, 0)
    def anel(f):
        faixa(f); d = getattr(f, 'd', 1)
        if f.lado and f.w >= 6 * d:
            for x in range(2 * d, f.w - d, 3 * d):
                for dx in range(d):
                    for dy in range(d): f.S(x + dx, f.h // 2 - d // 2 + dy, ramp(P['ametista'], 6.2 - dx * 0.8), 255)
    def listras(f):
        chapa(f, borda=False); d = getattr(f, 'd', 1)
        if f.lado:
            for y in range(f.h):
                if (y // d) % 3 == 2:
                    for x in range(f.w): f.S(x, y, ramp(friso, 3.2 - (0.8 if x >= f.w - d else 0) + (0.5 if x < d else 0)))
    def tabardo(f):
        d = getattr(f, 'd', 1); cx = (f.w - 1) / 2
        for y in range(f.h):
            for x in range(f.w):
                ponta = y > f.h - (f.w / 2) and abs(x - cx) > (f.h - 1 - y)
                if ponta and f.nome in ('north', 'south'): f.S(x, y, None, 0, 0); continue
                borda = x < d or x >= f.w - d or (f.nome in ('north', 'south') and y > f.h - (f.w / 2) - d and abs(abs(x - cx) - (f.h - 1 - y)) < d)
                v = 3.0 + f.luz * 0.6 - (y / f.h) * 0.6 + f.ruido(x, y, 0.4, 0.3) + (0.8 if abs(x - cx) < d * 0.6 else 0)
                f.S(x, y, ramp(friso, 3.2) if borda else ramp(placa, v + 1.2))
    return {'placa_listras': listras, 'tabardo': tabardo, 'tecido_rasgado': lambda f: rasgado(f), 'manto': lambda f: rasgado(f, True), 'friso_anel': anel, 'placa_clara': clara,
            'placa': lambda f: chapa(f), 'placa_painel': lambda f: chapa(f, painel=True), 'placa_lisa': lambda f: chapa(f, borda=False),
            'friso': faixa, 'tecido': tecido, 'peito_losango': losango, 'costas_v': costas, 'rosto_aberto': rosto_aberto}

def cristais(cor):
    """pintores de cristal (corpo, ponta e gema) numa paleta própria de 8 tons"""
    def cristal(f, ponta=False, forte=False):
        for y in range(f.h):
            for x in range(f.w):
                faceta = 0.9 if (x + (f.h - y) * 0.6) < f.w * 0.55 else -0.2
                v = 4.0 + faceta + f.luz * 0.5 + f.ruido(x, y, 0.8, 0.6)
                if f.w > 2 and (x == 0 or x == f.w - 1): v -= 1.1
                if ponta: v += 0.9 - 1.4 * (y / max(1, f.h))
                if abs(x - f.w // 2) < getattr(f, 'd', 1) and f.w > 2 and (y // getattr(f, 'd', 1)) % 3 == 1: v += 1.0
                f.S(x, y, ramp(cor, v), 255 if forte else (200 if v > 5.2 else 90))
        if f.w * f.h >= 6: f.S(f.w // 3, f.h // 4, cor[7], 255)
    return {'cristal': lambda f: cristal(f), 'cristal_ponta': lambda f: cristal(f, ponta=True), 'cristal_forte': lambda f: cristal(f, forte=True)}

def pele(f):
    for y in range(f.h):
        for x in range(f.w):
            f.S(x, y, ramp(pal('b9b6c2', 'd2d0d8', 'e6e4ea', 'f2f1f5'), 2.4 + f.luz * 0.6 + f.ruido(x, y, 0.3, 0.2)))
    d = getattr(f, 'd', 1)
    if f.nome == 'north' and f.w == 8 * d:
        for (x, y) in ((2, 3), (2, 4), (5, 3), (5, 4)):
            for dx in range(d):
                for dy in range(d): f.S(x * d + dx, y * d + dy, hx('101014'))
def roupa(f):
    for y in range(f.h):
        for x in range(f.w): f.S(x, y, ramp(pal('2a2833', '3a3845', '4a4857'), 1.2 + f.luz * 0.5 + f.ruido(x, y, 0.4, 0.3)))

def jogador(m):
    for b, piv in OSSOS.items(): m.bone(b, 'root', piv)
    m.cube('head', -4, 24, -4, 8, 8, 8, 'pele'); m.cube('body', -4, 12, -2, 8, 12, 4, 'roupa')
    m.cube('arm_r', -8, 12, -2, 4, 12, 4, 'roupa'); m.cube('arm_l', 4, 12, -2, 4, 12, 4, 'roupa')
    m.cube('leg_r', -3.9, 0, -2, 4, 12, 4, 'roupa'); m.cube('leg_l', -0.1, 0, -2, 4, 12, 4, 'roupa')
    for b in m.BONES:
        for c in b['cubes']: c['slot'] = None

def peca(m, slot):
    """função para marcar os próximos cubos com o slot (capacete, peitoral...)"""
    def cube(bn, *a, **k):
        c = m.cube(bn, *a, **k); c['slot'] = slot; return c
    def cristal(bn, cx, y, cz, w, h, **k):
        n0 = len(m.B[bn]['cubes']); m.cristal(bn, cx, y, cz, w, h, **k)
        for c in m.B[bn]['cubes'][n0:]: c['slot'] = slot
    return cube, cristal

# ====================================================================== AMETISTA (a da arte conceitual)
def ametista(m):
    # ---- capacete: casco roxo, coroa com friso lilás e gema, leque de placas pontudas e rosto aberto
    c, cr = peca(m, 'head')
    c('head', -5, 24.5, -5, 10, 8, 10, 'placa', faces={'north': 'rosto_aberto'})
    c('head', -5.4, 29.5, -5.6, 10.8, 2.2, 1.2, 'friso')                         # tiara
    c('head', -5.4, 29.5, -5.6, 1.2, 2.2, 11.2, 'friso'); c('head', 4.2, 29.5, -5.6, 1.2, 2.2, 11.2, 'friso')
    c('head', -1.6, 29.2, -6.4, 3.2, 3.2, 1, 'friso', rot=(0, 0, 45), piv=(0, 30.8, -6))
    c('head', -1, 29.8, -6.9, 2, 2, 1, 'cristal_forte', rot=(0, 0, 45), piv=(0, 30.8, -6.4))
    for (x, w, h, rz, z) in ((0, 2.4, 9, 0, -0.5), (-2.8, 2, 7, 8, -0.5), (2.8, 2, 7, -8, -0.5), (-4.6, 1.8, 6, 18, 0),
                             (4.6, 1.8, 6, -18, 0), (0, 2.4, 7.5, 0, 3.4), (-3.4, 1.8, 5, 14, 3.2), (3.4, 1.8, 5, -14, 3.2)):
        c('head', x - w / 2, 32, z - 0.6, w, h, 1.2, 'placa_clara', rot=(-4 if z < 1 else 12, 0, rz), piv=(x, 32, z))
    # ---- peitoral: couraça com moldura em losango e gema, gola e cinto lilás, ombreiras em camadas com cristais
    c, cr = peca(m, 'chest')
    c('body', -4.8, 12.6, -2.8, 9.6, 11.6, 5.6, 'placa_listras', faces={'south': 'costas_v', 'north': 'placa'})
    c('body', -4, 14.4, -3.4, 8, 8, 0.8, 'peito_losango')
    c('body', -1.4, 17, -4, 2.8, 2.8, 1, 'cristal_forte', rot=(0, 0, 45), piv=(0, 18.4, -3.6))
    c('body', -5, 23.2, -3, 10, 1.6, 6, 'friso')                                  # gola
    c('body', -1.8, 5.5, 3, 3.6, 17.5, 0.7, 'tabardo')                            # tabardo das costas (desce até as pernas)
    c('body', -5.1, 12.2, -3.1, 10.2, 1.6, 6.2, 'friso')                          # cinto
    for s, l in ((-1, 'r'), (1, 'l')):
        b = 'arm_' + l
        x0 = lambda x, w: x - w if s < 0 else x
        c(b, x0(s * 3.6, 6.4), 22, -3.6, 6.4, 2.6, 7.2, 'placa')                  # ombreira (3 camadas)
        c(b, x0(s * 3.9, 6.2), 20.2, -3.4, 6.2, 2, 6.8, 'friso')
        c(b, x0(s * 4.1, 5.8), 18.4, -3.2, 5.8, 2, 6.4, 'placa')
        for (dx, dz, w, h, rx, rz) in ((2.6, 0, 2.4, 7, 0, 22), (4.6, -1.8, 2, 5.5, -18, 45), (1.6, 2.2, 1.8, 5, 25, 15),
                                       (4.8, 2, 1.6, 4, 28, 60), (0.6, -2, 1.6, 4.5, -25, 10)):
            cr(b, s * (4 + dx), 24.4, dz, w, h, rx=rx, rz=-s * rz)
        c(b, x0(s * 3.5, 4.9), 12.6, -2.7, 4.9, 5.4, 5.4, 'placa_listras')         # braçadeira
        c(b, x0(s * 3.45, 5), 17.6, -2.75, 5, 1, 5.5, 'friso'); c(b, x0(s * 3.45, 5), 12.3, -2.75, 5, 1, 5.5, 'friso')
        c(b, x0(s * 3.6, 4.6), 18, -2.4, 4.6, 4, 4.8, 'tecido')
        cr(b, s * 8.4, 15, 0, 1.4, 2.5, rz=-s * 70)                               # cristal no antebraço
    # ---- calças: perneiras com joelheira, saiote de placas na frente e atrás
    c, cr = peca(m, 'legs')
    for s, l in ((-1, 'r'), (1, 'l')):
        b = 'leg_' + l; cx = s * 1.9
        c(b, cx - 2.5, 5.5, -2.6, 5, 6.6, 5.2, 'placa_listras')
        c(b, cx - 2.3, 4.4, -3.3, 4.6, 2.4, 1, 'friso')                           # joelheira
        c(b, cx - 0.7, 4.8, -3.8, 1.4, 1.4, 0.8, 'cristal_forte', rot=(0, 0, 45), piv=(cx, 5.5, -3.6))
        c('body', cx - 1.9, 8.4, -3.2, 3.8, 4, 0.8, 'placa', rot=(-8, 0, 0), piv=(cx, 12.2, -3))   # saiote (frente)
        c('body', cx - 1.9, 8.8, 2.5, 3.8, 3.6, 0.8, 'placa', rot=(8, 0, 0), piv=(cx, 12.2, 2.8))  # saiote (atrás)
    # ---- botas: cano roxo, punho e biqueira lilás, cristais em volta do tornozelo
    c, cr = peca(m, 'feet')
    for s, l in ((-1, 'r'), (1, 'l')):
        b = 'leg_' + l; cx = s * 1.9
        c(b, cx - 2.6, 0, -2.8, 5.2, 5, 5.6, 'placa_listras')
        c(b, cx - 2.8, 4.6, -3, 5.6, 1.6, 6, 'friso')                             # punho
        c(b, cx - 2.6, 0, -4, 5.2, 2, 1.4, 'friso')                               # biqueira
        c(b, cx - 0.9, 1.6, -4.6, 1.8, 1.8, 0.8, 'cristal_forte', rot=(0, 0, 45), piv=(cx, 2.5, -4.2))   # gema na biqueira
        for (dx, dz, w, h, rx, rz) in ((2.4, 0, 1.6, 3.5, 0, 45), (2.2, -1.8, 1.4, 3, -25, 35)):
            cr(b, cx + s * dx, 3.4, dz, w, h, rx=rx, rz=-s * rz)

LADOS = ((-1, 'r'), (1, 'l'))
def x0(s, x, w): return x - w if s < 0 else x

def base(m, gema=True):
    """partes comuns: casco do capacete com rosto aberto, couraça, braçadeiras, perneiras e botas"""
    c, cr = peca(m, 'head'); c('head', -5, 24.5, -5, 10, 8, 10, 'placa', faces={'north': 'rosto_aberto'})
    c, cr = peca(m, 'chest')
    c('body', -4.8, 12.6, -2.8, 9.6, 11.6, 5.6, 'placa', faces={'south': 'costas_v'})
    c('body', -4, 14.4, -3.4, 8, 8, 0.8, 'peito_losango')
    if gema: c('body', -1.4, 17, -4, 2.8, 2.8, 1, 'cristal_forte', rot=(0, 0, 45), piv=(0, 18.4, -3.6))
    c('body', -5, 23.2, -3, 10, 1.6, 6, 'friso'); c('body', -5.1, 12.2, -3.1, 10.2, 1.6, 6.2, 'friso')
    for s_, l in LADOS:
        b = 'arm_' + l
        c(b, x0(s_, s_ * 3.5, 4.9), 12.6, -2.7, 4.9, 5.4, 5.4, 'placa'); c(b, x0(s_, s_ * 3.6, 4.6), 18, -2.4, 4.6, 4, 4.8, 'tecido')
        c(b, x0(s_, s_ * 3.45, 5), 12.3, -2.75, 5, 1, 5.5, 'friso')
    c, cr = peca(m, 'legs')
    for s_, l in LADOS:
        cx = s_ * 1.9; c('leg_' + l, cx - 2.5, 5.5, -2.6, 5, 6.6, 5.2, 'placa'); c('leg_' + l, cx - 2.3, 4.4, -3.3, 4.6, 2.4, 1, 'friso')
    c, cr = peca(m, 'feet')
    for s_, l in LADOS:
        cx = s_ * 1.9; b = 'leg_' + l
        c(b, cx - 2.6, 0, -2.8, 5.2, 5, 5.6, 'placa'); c(b, cx - 2.8, 4.6, -3, 5.6, 1.6, 6, 'friso'); c(b, cx - 2.6, 0, -4, 5.2, 2, 1.4, 'friso')

def prismatica(m):
    """Prismática: perolada (rosa e branco), friso dourado, cristais ciano; leque de lâminas na cabeça e nas costas"""
    base(m)
    c, cr = peca(m, 'head')
    c('head', -5.4, 29.5, -5.6, 10.8, 1.6, 1.2, 'friso')
    c('head', -1.6, 29, -6.4, 3.2, 3.2, 1, 'cristal_forte', rot=(0, 0, 45), piv=(0, 30.6, -6))
    for k in range(-3, 4):                                                       # leque em cima da cabeça
        c('head', -0.8, 32, 0.6, 1.6, 8 - abs(k), 0.8, 'cristal' if k % 2 == 0 else 'placa_clara', rot=(-12, 0, k * 22), piv=(0, 32, 1))
    for s_, l in LADOS:
        c('head', x0(s_, s_ * 5, 4.5), 27, -0.6, 4.5, 1.2, 1.2, 'friso', rot=(0, 0, -s_ * 28), piv=(s_ * 5, 27.6, 0))      # “asinhas”
        c('head', x0(s_, s_ * 5, 3.4), 25.8, -0.5, 3.4, 1, 1, 'cristal', rot=(0, 0, -s_ * 12), piv=(s_ * 5, 26.3, 0))
    c, cr = peca(m, 'chest')
    for k in range(-2, 3):                                                       # leque/asas nas costas
        c('body', -1, 14, 3.2, 2, 13 - abs(k) * 1.5, 0.8, 'cristal' if k % 2 == 0 else 'placa_clara', rot=(-14, 0, k * 26), piv=(0, 17, 3.4))
    for s_, l in LADOS:
        b = 'arm_' + l
        c(b, x0(s_, s_ * 3.6, 6.2), 22, -3.4, 6.2, 2.4, 6.8, 'placa'); c(b, x0(s_, s_ * 3.9, 6), 20.4, -3.2, 6, 1.6, 6.4, 'friso')
        c(b, x0(s_, s_ * 6, 5), 23, -0.6, 5, 1.2, 1.2, 'friso', rot=(0, 0, -s_ * 35), piv=(s_ * 6.5, 23.6, 0))
        cr(b, s_ * 7, 24.2, 0, 1.8, 5, rz=-s_ * 30); cr(b, s_ * 5, 24.4, 1.5, 1.4, 3.5, rx=25, rz=-s_ * 10)
    c, cr = peca(m, 'legs')
    for s_, l in LADOS:
        cx = s_ * 1.9; c('leg_' + l, cx - 0.7, 4.8, -3.8, 1.4, 1.4, 0.8, 'cristal_forte', rot=(0, 0, 45), piv=(cx, 5.5, -3.6))
    c, cr = peca(m, 'feet')
    for s_, l in LADOS:
        cx = s_ * 1.9; c('leg_' + l, x0(s_, cx + s_ * 2.6, 3), 3, -0.6, 3, 1, 1.2, 'friso', rot=(0, 0, -s_ * 30), piv=(cx + s_ * 2.6, 3.5, 0))

def abissal(m):
    """Abissal: placas negras com rachaduras violeta acesas, chifres curvos, ombreiras de espinhos e capa rasgada"""
    base(m)
    c, cr = peca(m, 'head')
    c('head', -5.4, 29.5, -5.6, 10.8, 1.6, 1.2, 'friso'); c('head', -1, 29.6, -6.2, 2, 1.4, 0.8, 'cristal_forte')
    for s_, l in LADOS:                                                          # chifres: 3 segmentos que curvam para trás
        c('head', x0(s_, s_ * 4.5, 3), 30, -2, 3, 2.6, 2.6, 'placa', rot=(0, 0, -s_ * 30), piv=(s_ * 4.5, 31, -0.7))
        c('head', x0(s_, s_ * 6.5, 2.2), 31.6, -1.6, 2.2, 4, 2.2, 'placa', rot=(25, 0, -s_ * 15), piv=(s_ * 7.2, 32, -0.5))
        c('head', x0(s_, s_ * 6.8, 1.4), 35, 0.2, 1.4, 3.5, 1.4, 'friso', rot=(55, 0, -s_ * 5), piv=(s_ * 7.4, 35, 0.9))
    c, cr = peca(m, 'chest')
    c('body', -4.2, 2, 3, 8.4, 21, 0.6, 'tecido_rasgado', rot=(8, 0, 0), piv=(0, 23, 3))   # capa
    for s_, l in LADOS:
        b = 'arm_' + l
        c(b, x0(s_, s_ * 3.6, 6.6), 21.6, -3.6, 6.6, 3, 7.2, 'placa')
        for (dx, dz, h, rx, rz) in ((2.5, -1.8, 5, -15, 25), (4.5, 0, 6.5, 0, 45), (2.5, 1.8, 5, 15, 25), (5.8, 0, 4, 0, 75)):
            c(b, s_ * (3.6 + dx) - 0.7, 24.4, dz - 0.7, 1.4, h, 1.4, 'friso', rot=(rx, 0, -s_ * rz), piv=(s_ * (3.6 + dx), 24.4, dz))
    c, cr = peca(m, 'feet')
    for s_, l in LADOS:
        cx = s_ * 1.9; c('leg_' + l, cx - 0.6, 0.6, -5, 1.2, 1.2, 2.5, 'friso', rot=(20, 0, 0), piv=(cx, 1, -4))

def regia(m):
    """Régia: placas negras com friso de ouro, coroa de ouro e cristais, grandes aglomerados nos ombros e manto longo"""
    base(m)
    c, cr = peca(m, 'head')
    c('head', -5.4, 31, -5.6, 10.8, 2, 11.2, 'friso_anel')                       # coroa
    for (x, z) in ((-4, -5.2), (-1.3, -5.6), (1.3, -5.6), (4, -5.2), (-5, -1), (5, -1), (-4, 4.5), (4, 4.5), (0, 5)):
        c('head', x - 0.6, 33, z - 0.6 if z < 0 else z - 1, 1.2, 2.2, 1.2, 'friso')
    cr('head', 0, 33, -5, 2, 5, rx=-10); cr('head', -2.6, 33, -4.6, 1.5, 3.5, rx=-10, rz=15); cr('head', 2.6, 33, -4.6, 1.5, 3.5, rx=-10, rz=-15)
    c, cr = peca(m, 'chest')
    c('body', -5, 1, 2.9, 10, 22.6, 0.8, 'manto', rot=(6, 0, 0), piv=(0, 23.6, 3))  # manto
    c('body', -5.6, 22.4, -3.4, 11.2, 2, 6.8, 'friso')                          # gola de ouro
    for s_, l in LADOS:
        b = 'arm_' + l
        c(b, x0(s_, s_ * 3.6, 6.6), 21.6, -3.6, 6.6, 2.8, 7.2, 'placa'); c(b, x0(s_, s_ * 3.9, 6.4), 20, -3.4, 6.4, 1.6, 6.8, 'friso')
        for (dx, dz, w, h, rx, rz) in ((2.6, 0, 2.8, 8, 0, 20), (4.8, -2, 2.2, 6, -20, 45), (1.4, 2.4, 2, 5.5, 25, 10),
                                       (5, 2.2, 1.8, 4.5, 28, 62), (0.8, -2.2, 1.8, 5, -25, 8), (3.4, 3.2, 1.6, 4, 40, 30)):
            cr(b, s_ * (4 + dx), 24.3, dz, w, h, rx=rx, rz=-s_ * rz)
    c, cr = peca(m, 'feet')
    for s_, l in LADOS:
        cx = s_ * 1.9; cr('leg_' + l, cx + s_ * 2.4, 2.6, -0.5, 1.6, 3.5, rz=-s_ * 50)

AMETISTA8 = P['ametista']
CONJUNTOS = {
    'amethyst': dict(fn=ametista, nome='Ametista', placa=pal('1d0f36', '2a1750', '3a206f', '4b2b8e', '5e39a9', '7450c2', '8e6dd8'),
                     friso=pal('5e4d8a', '8a7ab8', 'b1a5da', 'd0c8ef', 'eae5fc'), escuro=pal('140a22', '1e1033', '2a1748', '38205e'), cristal=AMETISTA8),
    'prismatic': dict(fn=prismatica, nome='Prismática', placa=pal('8f6c8c', 'b88fb3', 'd9b1d2', 'eccbe5', 'f6e0f1', 'fdf1fa', 'ffffff'),
                      friso=pal('6e4a14', 'a8741f', 'd9a23a', 'f2c95e', 'ffe9a8'), escuro=pal('5a4560', '7a6182', '9a7fa3', 'b89dc0'),
                      cristal=pal('1c4f5e', '2a7487', '3a9db3', '58c4d8', '86e6f2', 'b2f4fb', 'dcfcff', 'ffffff')),
    'abyssal': dict(fn=abissal, nome='Abissal', placa=pal('08060c', '0f0b16', '17111f', '211a2c', '2c2339', '382d48', '463858'),
                    friso=pal('2c174a', '4a2878', '7038ad', '9b55e0', 'c487ff'), escuro=pal('07050a', '0e0a14', '17101f', '211729'),
                    cristal=pal('2a0f4a', '45197a', '6624ad', '8a3ae0', 'a95cf5', 'c48aff', 'dcb8ff', 'f3e6ff')),
    'regalia': dict(fn=regia, nome='Régia', placa=pal('0b090e', '141119', '1d1924', '27222f', '332c3c', '403749', '4e4458'),
                    friso=pal('5c3a0e', '8f5f18', 'c48a28', 'eab446', 'ffe08a'), escuro=pal('0c0a10', '151119', '1e1824', '29202f'), cristal=AMETISTA8),
}

# ====================================================================== montar, pintar, exportar, prévias
def montar(nome):
    cfg = CONJUNTOS[nome]
    m = Modelo('armor_' + nome, 512, 512, bounds=(2, 2.4)); m.bone('root', None, (0, 0, 0))
    jogador(m); cfg['fn'](m)
    esp = pintores(cfg['placa'], cfg['friso'], cfg['escuro']); esp.update({'pele': pele, 'roupa': roupa}); esp.update(cristais(cfg['cristal']))
    m.pintar(esp, densidade=2)
    return m

def exportar(m, nome):
    tex = Image.new('RGBA', m.tex.size, (0, 0, 0, 0)); glow = np.array(m.glow)
    out = {s: [] for s in SLOTS}
    for b in m.BONES:
        if b['name'] == 'root': continue
        p = np.array(OSSOS[b['name']], float)
        for c in b['cubes']:
            if not c.get('slot'): continue
            (x, y, z), (w, h, d) = c['f'], c['s']; X, Y, Z = x + w, y + h, z + d
            F = {'north': [(X, Y, z), (x, Y, z), (x, y, z), (X, y, z)], 'south': [(x, Y, Z), (X, Y, Z), (X, y, Z), (x, y, Z)],
                 'east': [(X, Y, Z), (X, Y, z), (X, y, z), (X, y, Z)], 'west': [(x, Y, z), (x, Y, Z), (x, y, Z), (x, y, z)],
                 'up': [(x, Y, z), (X, Y, z), (X, Y, Z), (x, Y, Z)], 'down': [(x, y, Z), (X, y, Z), (X, y, z), (x, y, z)]}
            cm = np.eye(4)
            if c['rot']: q = np.array(c['piv']); cm = M(q) @ M(A=R(*c['rot'])) @ M(-q)
            for fn, vs in F.items():
                if fn not in c['uv']: continue
                u, v, uw, vh = c['uv'][fn]
                tex.paste(m.tex.crop((u, v, u + uw, v + vh)), (u, v))
                pts = np.array([(cm @ [*vv, 1])[:3] for vv in vs]) - p
                pts[:, 1] *= -1                                                 # espaço da parte do modelo (y para baixo)
                n = np.cross(pts[1] - pts[0], pts[3] - pts[0]); ln = np.linalg.norm(n); n = n / ln if ln > 1e-9 else n
                brilho = glow[v:v + vh, u:u + uw, 3].mean() > 90
                out[c['slot']].append({'p': PARTE[b['name']], 'g': bool(brilho), 'v': [round(float(a), 4) for a in pts.flatten()],
                                       'uv': [u / m.TW, v / m.TH, (u + uw) / m.TW, (v + vh) / m.TH], 'n': [round(float(a), 4) for a in n]})
    os.makedirs(os.path.join(A, 'armor'), exist_ok=True); os.makedirs(os.path.join(A, 'textures/entity/armor'), exist_ok=True)
    json.dump({'texture': 'amethystguardian:textures/entity/armor/%s.png' % nome, 'slots': out},
              open(os.path.join(A, 'armor', nome + '.json'), 'w'), separators=(',', ':'))
    tex.save(os.path.join(A, 'textures/entity/armor', nome + '.png'))
    return sum(len(v) for v in out.values())

def previa(m, titulo, saida):
    alt = 2.4; kw = dict(size=(380, 500), scale=10.5, center=(0, 18, 0), bg=(205, 214, 224))
    vistas = [m.render(None, 0, 0, 6, **kw), m.render(None, 0, 180, 6, **kw), m.render(None, 0, 35, 12, **kw), m.render(None, 0, 215, 12, **kw)]
    W = 380 * 4; sheet = Image.new('RGB', (W, 552), (24, 22, 32)); dr = ImageDraw.Draw(sheet)
    dr.text((14, 12), titulo, fill=(240, 228, 255), font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22))
    for k, v in enumerate(vistas): sheet.paste(v, (k * 380, 48))
    sheet.save(saida)

if __name__ == '__main__':
    for nome in CONJUNTOS:
        m = montar(nome); n = exportar(m, nome)
        m.exportar('/tmp/armaduras_tmp', os.path.join(RAIZ, 'blockbench/armaduras'))   # projeto do Blockbench (com o manequim)
        previa(m, 'Armadura %s — frente, costas e 3/4' % ('de ' + CONJUNTOS[nome]['nome'] if nome == 'amethyst' else CONJUNTOS[nome]['nome']), os.path.join(RAIZ, 'docs/img/armadura_%s.png' % nome))
        print(nome, n, 'faces')
