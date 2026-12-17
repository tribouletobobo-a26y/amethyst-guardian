# Foice de Ametista — item independente (GeckoLib). Usada pelo Colosso (presa ao osso scythe_socket) e pelo jogador.
# Espaço do item: a PEGA fica na origem (0,0,0), a haste sobe em +Y e a lâmina aponta para a FRENTE (-Z).
# Ossos animáveis: haste, 3 anéis flutuantes, cabeça, lâmina (+ ponta que flexiona), espora, gema e 3 estilhaços orbitando.
import math, importlib.util, os
from PIL import Image
_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('boss_model', os.path.join(_here, '..', 'colosso', 'model.py'))
boss = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(boss)   # reaproveita a pintura vanilla do Colosso

S = 1.0
SC = 0.75            # escala do desenho: ~3,3 blocos de altura na mão do Colosso
TW = TH = 128
BONES = []; B = {}
def _s(v): return [x * SC for x in v]
def bone(name, parent, pivot, rot=(0, 0, 0)):
    b = dict(name=name, parent=parent, pivot=_s(pivot), rot=list(rot), cubes=[]); BONES.append(b); B[name] = b; return b
def cube(bn, x, y, z, w, h, d, mat, rot=None, piv=None):
    piv = piv if piv else (x + w / 2, y + h / 2, z + d / 2)
    c = dict(f=_s((x, y, z)), s=_s((w, h, d)), mat=mat, rot=list(rot) if rot else None, piv=_s(piv), faces={}, only=None)
    B[bn]['cubes'].append(c); return c

bone('root', None, (0, 0, 0))
bone('shaft', 'root', (0, 0, 0))
cube('shaft', -1.1, -14, -1.1, 2.2, 52, 2.2, 'pole')                                   # haste de carvalho escuro
cube('shaft', -1.5, -5, -1.5, 3, 10, 3, 'band')                                       # empunhadura de ametista
for y in (-5.6, 4.6): cube('shaft', -1.9, y, -1.9, 3.8, 1, 3.8, 'horn')                # anéis de calcita da empunhadura
bone('pommel', 'shaft', (0, -14, 0))
cube('pommel', -2, -17.5, -2, 4, 3.5, 4, 'cap')
cube('pommel', -1.2, -23, -1.2, 2.4, 5.5, 2.4, 'crystal', (0, 45, 0), (0, -20, 0))
cube('pommel', -0.7, -25.5, -0.7, 1.4, 2.5, 1.4, 'crystal_tip', (0, 45, 0), (0, -20, 0))
# anéis flutuantes (não encostam na haste): 4 barras formando um quadrado vazado
for i, (y, r) in enumerate(((11, 2.9), (19, 3.4), (27, 2.9))):
    n = 'ring_%d' % (i + 1)
    bone(n, 'shaft', (0, y + 0.8, 0))
    cube(n, -r, y, -r, 2 * r, 1.6, 1, 'band'); cube(n, -r, y, r - 1, 2 * r, 1.6, 1, 'band')
    cube(n, -r, y, -r + 1, 1, 1.6, 2 * r - 2, 'band'); cube(n, r - 1, y, -r + 1, 1, 1.6, 2 * r - 2, 'band')
    cube(n, -0.5, y + 0.3, -r - 0.6, 1, 1, 1, 'crystal_glow')                            # pedrinha brilhante
# cabeça: colar de ardósia + coroa de calcita, lâmina, espora, gema e estilhaços
bone('head', 'shaft', (0, 38, 0))
cube('head', -2.4, 35, -2.4, 4.8, 5, 4.8, 'cap')
cube('head', -2.9, 39.6, -2.9, 5.8, 1.2, 5.8, 'horn')
for ang in (45, 135, 225, 315):
    x, z = math.cos(math.radians(ang)) * 2.4, math.sin(math.radians(ang)) * 2.4
    cube('head', x - 0.5, 40.6, z - 0.5, 1, 2.4, 1, 'crystal_tip', (z * 8, 0, -x * 8), (x, 40.6, z))
# lâmina em crescente: segmentos sobrepostos ao longo de uma curva de Bézier, afinando até a ponta
def _bez(t, p0, p1, p2): return tuple((1 - t) ** 2 * p0[i] + 2 * (1 - t) * t * p1[i] + t ** 2 * p2[i] for i in range(2))
P0, P1, P2 = (45, -1.5), (47, -24), (20, -25)          # (y, z): sai do topo, avança e desce
N, SPLIT = 9, 5
JOINT = _bez(SPLIT / N, P0, P1, P2)
bone('blade', 'head', (0, P0[0], P0[1]))
bone('blade_tip', 'blade', (0, JOINT[0], JOINT[1]))
for i in range(N):
    t0, t1 = i / N, (i + 1) / N
    (y0, z0), (y1, z1) = _bez(t0, P0, P1, P2), _bez(t1, P0, P1, P2)
    cy, cz = (y0 + y1) / 2, (z0 + z1) / 2
    length = math.hypot(y1 - y0, z1 - z0) + 1.6                                  # sobreposição: sem frestas
    width = 7.5 - 5.5 * (i / (N - 1)) ** 1.3                                     # largura da lâmina afinando
    thick = 1.9 - 0.9 * i / (N - 1)
    ang = -math.degrees(math.atan2(-(y1 - y0), -(z1 - z0)))                      # rx que alinha o cubo à tangente
    bn = 'blade' if i < SPLIT else 'blade_tip'
    mat = 'crystal_tip' if i >= N - 2 else 'crystal'
    # o corpo da lâmina fica ACIMA/por fora da curva; o fio (de baixo/dentro) brilha
    cube(bn, -thick / 2, cy - 0.6, cz - length / 2, thick, width, length, mat, (ang, 0, 0), (0, cy, cz))
    cube(bn, -thick / 2 + 0.25, cy - 1.4, cz - length / 2 + 0.3, max(0.6, thick - 0.5), 1.0, length - 0.6, 'crystal_glow', (ang, 0, 0), (0, cy, cz))
bone('spine', 'head', (0, 41, 2))                                                      # espora de trás
cube('spine', -0.7, 40, 2, 1.4, 3, 6, 'crystal', (22, 0, 0), (0, 41, 2))
cube('spine', -0.5, 42, 7, 1, 2, 4, 'crystal_tip', (40, 0, 0), (0, 42, 7))
bone('gem', 'head', (0, 49.5, 0))
cube('gem', -1.8, 47.7, -1.8, 3.6, 3.6, 3.6, 'crystal_glow', (45, 0, 45), (0, 49.5, 0))
bone('orbit', 'head', (0, 44, 0))
for i in range(3):
    a = math.radians(90 + i * 120); x, z = math.cos(a) * 6.5, math.sin(a) * 6.5
    n = 'shard_%d' % (i + 1)
    bone(n, 'orbit', (x, 44, z))
    cube(n, x - 0.7, 42.5, z - 0.7, 1.4, 3, 1.4, 'crystal_glow', (25, i * 40, 15), (x, 44, z))

# ---------------- textura (mesma pintura vanilla do Colosso: carvalho escuro, bloco de ametista, ardósia, calcita, brotos)
paint = boss.paint
tex = Image.new('RGBA', (TW, TH), (0, 0, 0, 0)); glow = Image.new('RGBA', (TW, TH), (0, 0, 0, 0))
reqs = []
def fsize(name, s):
    w, h, d = s
    a, b = {'north': (w, h), 'south': (w, h), 'east': (d, h), 'west': (d, h), 'up': (w, d), 'down': (w, d)}[name]
    return max(1, math.ceil(a - 1e-6)), max(1, math.ceil(b - 1e-6))
for b in BONES:
    for c in b['cubes']:
        c['uv'] = {}
        for fn in ('north', 'south', 'east', 'west', 'up', 'down'):
            w, h = fsize(fn, c['s']); reqs.append((h, w, len(reqs), c['mat'], c, fn))
x = y = row = 0
for h, w, k, mat, c, fn in sorted(reqs, key=lambda r: (-r[0], -r[1], r[2])):
    if x + w > TW: x = 0; y += row; row = 0
    row = max(row, h); assert y + h <= TH, 'textura cheia'
    p, g = paint(mat, w, h, fn, k + 500)
    for j in range(h):
        for i in range(w):
            tex.putpixel((x + i, y + j), p[j][i])
            if g[j][i]: glow.putpixel((x + i, y + j), p[j][i][:3] + (min(255, g[j][i]),))
    c['uv'][fn] = (x, y, w, h); x += w
