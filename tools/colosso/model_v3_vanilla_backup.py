# Colosso de Ametista — chefe no padrão vanilla: cubos simples, 1 pixel de textura por pixel de modelo,
# paleta dos blocos de geodo (basalto liso por fora, calcita no meio, ametista por dentro).
# Frente = -Z, pés em y = 0.
import random, math
from PIL import Image
S = 1.0
TW = TH = 128
BONES = []; B = {}
def bone(name, parent, pivot, rot=(0, 0, 0)):
    b = dict(name=name, parent=parent, pivot=list(pivot), rot=list(rot), cubes=[]); BONES.append(b); B[name] = b; return b
def cube(bn, x, y, z, w, h, d, mat, rot=None, piv=None, faces=None, only=None):
    c = dict(f=[x, y, z], s=[w, h, d], mat=mat, rot=list(rot) if rot else None,
             piv=list(piv) if piv else [x + w / 2, y, z + d / 2], faces=faces or {}, only=only)
    B[bn]['cubes'].append(c); return c

bone('root', None, (0, 0, 0))
# ---------------- pernas (curtas e grossas, como as do golem)
for s, side in ((-1, 'r'), (1, 'l')):
    bone('leg_' + side, 'root', (s * 5, 16, 0))
    cube('leg_' + side, s * 5 - 4, 0, -4, 8, 16, 8, 'basalt', faces={'down': 'basalt_d'})
    cube('leg_' + side, s * 5 - 4.5, 9, -4.5, 9, 3, 9, 'calcite')                       # joelheira
# ---------------- tronco: quadril + peito de geodo rachado
bone('body', 'root', (0, 16, 0))
cube('body', -8, 16, -5.5, 16, 6, 11, 'basalt')
cube('body', -11, 22, -7, 22, 14, 14, 'basalt', faces={'north': 'geode_front', 'up': 'basalt_top'})
bone('core', 'body', (0, 26, -7))
cube('core', -2, 24.5, -8.5, 4, 4, 2.5, 'crystal_glow', rot=(0, 0, 45), piv=(0, 26.5, -7.5))   # cristal central brilhando
cube('core', -5.5, 23, -8, 2, 3, 2, 'crystal', rot=(0, 0, -22.5), piv=(-4.5, 23, -7))
cube('core', 3.5, 24, -8, 2, 3, 2, 'crystal', rot=(0, 0, 22.5), piv=(4.5, 24, -7))
# aglomerados de ametista nas costas (como amethyst clusters)
bone('crystals', 'body', (0, 34, 5))
for (x, y, z, w, h, rx, rz) in [(-6, 35, 2, 3, 8, 22.5, 22.5), (-1.5, 35, 1, 3, 10, 22.5, 0), (3, 35, 2, 3, 8, 22.5, -22.5),
                                 (-4, 30, 6.5, 2, 6, 45, 0), (2, 27, 6.5, 2, 5, 45, 0), (6, 33, 4, 2, 6, 0, -22.5)]:
    cube('crystals', x, y, z, w, h, w, 'crystal', rot=(rx, 0, rz), piv=(x + w / 2, y, z + w / 2), faces={'up': 'crystal_tip'})
# ---------------- cabeça baixa e projetada (golem), com mandíbula (devastador)
bone('head', 'body', (0, 32, -6))
cube('head', -5, 31, -13, 10, 9, 10, 'basalt', faces={'north': 'face', 'up': 'basalt_top'})
cube('head', -5.5, 37, -13.5, 11, 2, 5, 'calcite')                                       # sobrancelha de calcita
cube('head', -1, 40, -9, 2, 4, 2, 'crystal', rot=(-22.5, 0, 0), piv=(0, 40, -8), faces={'up': 'crystal_tip'})
cube('head', -4, 39, -7, 2, 3, 2, 'crystal', rot=(-22.5, 0, 22.5), piv=(-3, 39, -6), faces={'up': 'crystal_tip'})
cube('head', 2, 39, -7, 2, 3, 2, 'crystal', rot=(-22.5, 0, -22.5), piv=(3, 39, -6), faces={'up': 'crystal_tip'})
bone('jaw', 'head', (0, 32, -6))
cube('jaw', -4, 29, -13.5, 8, 3, 8, 'basalt', faces={'north': 'jaw_front', 'up': 'mouth'})
# ---------------- braços longos com punhos de calcita e ametista
for s, side in ((-1, 'r'), (1, 'l')):
    a = 'arm_' + side
    bone(a, 'body', (s * 13.5, 34, 0))
    cube(a, s * 13.5 - 3.5, 15, -3.5, 7, 20, 7, 'basalt')
    cube(a, s * 13.5 - 4.5, 31, -5, 9, 5, 10, 'calcite')                                 # ombreira
    cube(a, s * 13.5 + s * 1 - 1, 36, -1, 2, 5, 2, 'crystal', rot=(0, 0, s * -22.5), piv=(s * 14.5, 36, 0), faces={'up': 'crystal_tip'})
    h = 'hand_' + side
    bone(h, a, (s * 13.5, 15, 0))
    cube(h, s * 13.5 - 4.5, 6, -4.5, 9, 9, 9, 'fist')
    cube(h, s * 13.5 - 4.5, 8, -5.5, 9, 3, 1, 'amethyst')                                  # nós dos dedos de ametista

# ---------------- pixel art (paleta dos blocos vanilla)
def hx(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
BAS = [hx('3b3a42'), hx('45444d'), hx('4d4c56'), hx('57565f'), hx('64636b')]
CAL = [hx('bfbfb8'), hx('cfd0ca'), hx('dcddd7'), hx('e8e9e3')]
AME = [hx('4d2f8a'), hx('6544a8'), hx('8060c4'), hx('9b7ed8'), hx('c3a6f2'), hx('e8d8ff')]
DARK = hx('1e1d22')
def H(x, y, k): return ((x * 73856093) ^ (y * 19349663) ^ (k * 83492791)) & 1023

def paint(mat, w, h, face, key):
    p = [[None] * w for _ in range(h)]; g = [[0] * w for _ in range(h)]
    def S_(x, y, c, gl=0):
        if 0 <= x < w and 0 <= y < h: p[y][x] = c + (255,); g[y][x] = gl
    up = face == 'up'; down = face == 'down'
    if mat.startswith('basalt') or mat in ('face', 'geode_front', 'jaw_front', 'fist', 'mouth'):
        base = 3 if up or mat == 'basalt_top' else (1 if down or mat == 'basalt_d' else 2)
        for y in range(h):
            for x in range(w):
                r = H(x // 2, y // 2, key) % 7
                i = base + (1 if r == 0 else -1 if r in (1, 2) else 0)
                if H(x, y, key + 1) % 13 == 0: i -= 1
                S_(x, y, BAS[max(0, min(4, i))])
        if not (up or down):
            for x in range(w): S_(x, 0, BAS[min(4, base + 1)])                       # aresta de cima mais clara
        if mat == 'fist':
            for x in range(w):
                for y in range(h - 3, h): S_(x, y, CAL[1 + (x + y) % 2])
        if mat == 'mouth':
            for y in range(h):
                for x in range(w): S_(x, y, hx('2a1f3a'))
            for x in range(1, w - 1, 2): S_(x, 0, CAL[3])
        if mat == 'jaw_front':
            for x in range(1, w - 1, 2): S_(x, 0, CAL[3])                            # dentes de calcita
        if mat == 'face':
            cx = w // 2
            for (ex, ey) in ((cx - 3, 3), (cx + 1, 3)):
                for dx in range(2):
                    S_(ex + dx, ey - 1, DARK); S_(ex + dx, ey + 1, DARK)
                    S_(ex + dx, ey, AME[5], 255)                                      # olhos brilhando
                S_(ex - 1, ey, DARK); S_(ex + 2, ey, DARK)
            for x in range(cx - 1, cx + 1):
                for y in range(4, 7): S_(x, y, BAS[3])                                # "nariz" de pedra
            for x in range(1, w - 1): S_(x, h - 1, BAS[0])
        if mat == 'geode_front':
            cx, cy = (w - 1) / 2, 9.0
            for y in range(h):
                for x in range(w):
                    d = ((x - cx) / 7.2) ** 2 + ((y - cy) / 4.6) ** 2
                    if d < 0.62:
                        k = (x + y + (x - y) // 3) % 5
                        i = 2 + (1 if k == 0 else -1 if k == 3 else 0) + (1 if y < cy - 1 else 0)
                        S_(x, y, AME[max(0, min(5, i))], 140 if d < 0.35 else 60)
                    elif d < 0.8: S_(x, y, CAL[1 + (x + y) % 3 // 2])
                    elif d < 0.95: S_(x, y, CAL[0])
    elif mat == 'calcite':
        for y in range(h):
            for x in range(w):
                r = H(x // 2, y, key) % 6
                S_(x, y, CAL[(3 if up else 1) + (1 if r == 0 and not up else -1 if r == 1 else 0)])
        if not up:
            for x in range(w): S_(x, h - 1, CAL[0])
    elif mat in ('amethyst', 'crystal', 'crystal_glow', 'crystal_tip'):
        for y in range(h):
            for x in range(w):
                k = (x + y) % 4; j = (x - y) % 6
                i = 2 + (1 if k == 0 else 0) + (1 if j == 0 else 0) - (1 if x == w - 1 else 0)
                if mat == 'crystal_tip' or up: i += 1
                if mat == 'crystal_glow': i += 1
                gl = 255 if mat == 'crystal_glow' else 90 if mat in ('crystal', 'crystal_tip') else 0
                S_(x, y, AME[max(0, min(5, i))], gl)
    else:
        raise ValueError(mat)
    return p, g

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
            if c['only'] and fn not in c['only']: continue
            mat = c['faces'].get(fn, c['mat'])
            w, h = fsize(fn, c['s']); reqs.append((h, w, len(reqs), mat, c, fn))
x = y = row = 0
for h, w, k, mat, c, fn in sorted(reqs, key=lambda r: (-r[0], -r[1], r[2])):
    if x + w > TW: x = 0; y += row; row = 0
    row = max(row, h); assert y + h <= TH, 'textura cheia'
    p, g = paint(mat, w, h, fn, k)
    for j in range(h):
        for i in range(w):
            tex.putpixel((x + i, y + j), p[j][i])
            if g[j][i]: glow.putpixel((x + i, y + j), p[j][i][:3] + (min(255, g[j][i]),))
    c['uv'][fn] = (x, y, w, h); x += w
