# Warden de Ametista — versão "vanilla" (mesma linguagem visual dos mobs do Minecraft)
# Blocos retos com medidas inteiras, 1 pixel de textura = 1 pixel de modelo, poucos ossos, proporções do Warden.
# Coordenadas em pixels; frente = -Z; pés em y = 0.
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
# ---------------- pernas
for s, side in ((-1, 'r'), (1, 'l')):
    bone('leg_' + side, 'root', (s * 5.5, 13, 0))
    cube('leg_' + side, s * 5.5 - 3, 0, -3, 6, 13, 6, 'leg')
# ---------------- corpo (com a caixa torácica pintada na frente)
bone('body', 'root', (0, 13, 0))
cube('body', -9, 13, -5.5, 18, 21, 11, 'skin', faces={'north': 'chest'})
bone('core', 'body', (0, 25, -5.5))
cube('core', -2, 23, -6.5, 4, 4, 1, 'core')
# aglomerados de cristal nas costas (blocos retos; a inclinação vem do osso)
bone('crystals_c', 'body', (0, 29, 5.5), (28, 0, 0))
cube('crystals_c', -1.5, 29, 4, 3, 11, 3, 'crystal')
cube('crystals_c', -4.5, 29, 4.5, 2, 7, 2, 'crystal')
cube('crystals_c', 2.5, 29, 4.5, 2, 6, 2, 'crystal')
bone('crystals_r', 'body', (-6, 31, 4.5), (22, 0, -24))
cube('crystals_r', -7.5, 31, 3.5, 3, 9, 3, 'crystal')
cube('crystals_r', -4.5, 31, 4, 2, 6, 2, 'crystal')
bone('crystals_l', 'body', (6, 31, 4.5), (22, 0, 24))
cube('crystals_l', 4.5, 31, 3.5, 3, 7, 3, 'crystal')
cube('crystals_l', 7.5, 31, 4, 2, 5, 2, 'crystal')
# ---------------- cabeça grande + mandíbula + gavinhas de cristal (planos, como no Warden original)
bone('head', 'body', (0, 34, 0))
cube('head', -8, 38, -5, 16, 12, 10, 'skin', faces={'north': 'face'})
cube('head', -1.5, 50, -1.5, 3, 5, 3, 'crystal')
cube('head', 2, 50, 0, 2, 3, 2, 'crystal')
bone('jaw', 'head', (0, 38, 4))
cube('jaw', -7, 34, -4.5, 14, 4, 9, 'skin', faces={'north': 'mouth', 'up': 'mouth_in'})
for s, side in ((-1, 'r'), (1, 'l')):
    bone('ear_' + side, 'head', (s * 8, 45, 0))
    cube('ear_' + side, s * 8 + (0 if s > 0 else -12), 42, 0, 12, 14, 0, 'ear', only=('north', 'south'))
# ---------------- braços longos (braço + antebraço) com cristais nos ombros e nos nós dos dedos
for s, side in ((-1, 'r'), (1, 'l')):
    a = 'arm_' + side
    bone(a, 'body', (s * 13, 32, 0))
    cube(a, s * 13 - 4, 19, -4, 8, 13, 8, 'skin')
    if s < 0:
        cube(a, -16, 32, -2, 3, 6, 3, 'crystal'); cube(a, -12.5, 32, 0, 2, 4, 2, 'crystal'); cube(a, -15, 32, 2, 2, 3, 2, 'crystal')
    else:
        cube(a, 12, 32, -1, 3, 4, 3, 'crystal'); cube(a, 15, 32, 1, 2, 3, 2, 'crystal')
    f = 'fore_' + side
    bone(f, a, (s * 13, 19, 0))
    cube(f, s * 13 - 4, 3, -4, 8, 16, 8, 'skin', faces={'north': 'fist'})
    cube(f, s * 13 - 3, 4, -5, 2, 2, 1, 'crystal'); cube(f, s * 13 + 1, 4, -5, 2, 2, 1, 'crystal')

# ==================================================================== pintura no estilo vanilla
rnd = random.Random(7)
def hx(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
SKIN = [hx('0b0919'), hx('120f27'), hx('1a1636'), hx('231e47'), hx('2d2759')]          # índigo escuro (o Warden é verde-azulado; o nosso é ametista)
CRY = [hx('3a1a6e'), hx('5a2a9e'), hx('7a3ec6'), hx('9c62e2'), hx('c39af5'), hx('e6d2ff')]
RIB = [hx('5d567a'), hx('7c7499'), hx('9d96b8'), hx('c0b9d6')]
SOUL = [hx('5a1fa0'), hx('8b3ee0'), hx('c37bff'), hx('f0d6ff')]

def vnoise(w, h, cell=3, seed=0):
    """ruído de valor suave (manchas grandes) — o mesmo tipo de variação usado nas texturas do jogo"""
    r = random.Random(seed)
    gw, gh = w // cell + 2, h // cell + 2
    grid = [[r.random() for _ in range(gw)] for _ in range(gh)]
    out = []
    for y in range(h):
        row = []
        for x in range(w):
            gx, gy = x / cell, y / cell; x0, y0 = int(gx), int(gy); fx, fy = gx - x0, gy - y0
            a = grid[y0][x0] * (1 - fx) + grid[y0][x0 + 1] * fx
            b = grid[y0 + 1][x0] * (1 - fx) + grid[y0 + 1][x0 + 1] * fx
            row.append(a * (1 - fy) + b * fy)
        out.append(row)
    return out

def shade_index(fn, y, h, base):
    """sombreamento vanilla: topo mais claro, base da face mais escura, face de cima clara e de baixo escura"""
    i = base
    if fn == 'up': i += 1
    elif fn == 'down': i -= 1
    else:
        if y == 0: i += 1
        if y >= h - 2: i -= 1
    return i

def paint(mat, w, h, fn):
    p = [[(0, 0, 0, 0)] * w for _ in range(h)]
    g = [[0] * w for _ in range(h)]
    def put(x, y, c, gl=0):
        if 0 <= x < w and 0 <= y < h: p[y][x] = c + (255,); g[y][x] = max(g[y][x], gl)
    seed = rnd.randrange(10 ** 6)
    if mat in ('skin', 'leg', 'chest', 'face', 'mouth', 'fist', 'mouth_in'):
        n = vnoise(w, h, 3, seed)
        for y in range(h):
            for x in range(w):
                v = n[y][x]
                base = 1 if v < 0.33 else 2 if v < 0.72 else 3
                put(x, y, SKIN[max(0, min(4, shade_index(fn, y, h, base)))])
        # veias de ametista finas (poucas, retas, como as do Warden)
        if mat in ('skin', 'leg') and w * h >= 40:
            for _ in range(max(1, (w * h) // 180)):
                x, y = rnd.randrange(w), rnd.randrange(h)
                for k in range(rnd.randint(2, 4)):
                    put(x, y, SOUL[1], 140); y += 1
                    if rnd.random() < 0.4: x += rnd.choice((-1, 1))
        if mat == 'chest':
            # caixa torácica: esterno + 4 pares de costelas; entre elas a "alma" de ametista brilha
            cx = w // 2
            for y in range(2, h - 3):
                for x in range(2, w - 2):
                    d = abs(x - (w - 1) / 2) / (w / 2)
                    if d < 0.78:
                        c = SOUL[2] if d < 0.25 else SOUL[1] if d < 0.5 else SOUL[0]
                        put(x, y, c if (x * 7 + y * 3) % 5 else SOUL[0], 230 if d < 0.5 else 170)
            for ry in (3, 7, 11, 15):
                for x in range(2, w - 2):
                    dx = abs(x - (w - 1) / 2)
                    if dx < 1.5: continue
                    put(x, ry + int(dx / 4), RIB[2] if dx < 5 else RIB[1])
            for y in range(2, h - 3):
                put(cx - 1, y, RIB[1]); put(cx, y, RIB[2])
            for y in range(h - 3, h):
                for x in range(w): put(x, y, SKIN[1])
        if mat == 'face':
            for x in range(w): put(x, 0, SKIN[3]); put(x, 1, SKIN[2])
            for s in (-1, 1):                                       # olhos de ametista
                ex = w // 2 + s * 4 - (1 if s < 0 else 0)
                for dx in (0, 1):
                    put(ex + dx * s, 5, SOUL[3], 255); put(ex + dx * s, 6, SOUL[2], 255)
                put(ex - s, 4, SKIN[0]); put(ex + 2 * s, 4, SKIN[0])
            for x in range(2, w - 2): put(x, 3, SKIN[0])           # sobrancelha funda
            for x in range(3, w - 3): put(x, h - 1, SKIN[0])
        if mat == 'mouth':
            for x in range(1, w - 1):
                put(x, 0, CRY[4] if x % 2 else CRY[3], 160)         # dentes de cristal
            for x in range(1, w - 1): put(x, 1, SKIN[0])
        if mat == 'mouth_in':
            for y in range(h):
                for x in range(w): put(x, y, SOUL[0] if (x + y) % 2 else hx('2a0b4a'), 120)
        if mat == 'fist':
            for x in range(w): put(x, h - 1, SKIN[0])
            for x in range(1, w - 1, 3): put(x, h - 3, SKIN[0])     # dedos
    elif mat == 'crystal':
        for y in range(h):
            for x in range(w):
                band = ((x + (h - y)) // 2) % 3
                base = 2 + (1 if band == 0 else 0) - (1 if band == 2 else 0)
                if fn == 'up': base = 4
                if y == 0 and fn != 'up': base += 1
                put(x, y, CRY[max(0, min(5, base))], 110 + base * 25)
    elif mat == 'ear':
        # gavinha: aglomerado de cristais recortado (fundo transparente)
        cols = [(1, 9), (3, 13), (5, 7), (7, 11), (9, 14), (11, 8)]
        for cx, hh in cols:
            for y in range(h - hh, h):
                for x in (cx, cx + 1):
                    if x >= w: continue
                    t = (y - (h - hh)) / max(1, hh)
                    base = 4 if t < 0.15 else 3 if t < 0.45 else 2 if t < 0.8 else 1
                    if x == cx + 1: base -= 1
                    put(x, y, CRY[max(0, base)], 170 if base >= 3 else 110)
        for x in range(w): put(x, h - 1, CRY[0], 60)
    elif mat == 'core':
        for y in range(h):
            for x in range(w):
                edge = x in (0, w - 1) or y in (0, h - 1)
                put(x, y, SOUL[2] if edge else SOUL[3], 255)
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
            if fn != 'north' and mat in ('chest', 'face', 'fist'): mat = c['mat']
            w, h = fsize(fn, c['s']); reqs.append((h, w, len(reqs), mat, c, fn))
x = y = row = 0
for h, w, _, mat, c, fn in sorted(reqs, key=lambda r: (-r[0], -r[1], r[2])):
    if x + w > TW: x = 0; y += row; row = 0
    row = max(row, h); assert y + h <= TH, 'textura cheia'
    p, g = paint(mat, w, h, fn)
    for j in range(h):
        for i in range(w):
            tex.putpixel((x + i, y + j), p[j][i])
            if g[j][i] and p[j][i][3]: glow.putpixel((x + i, y + j), p[j][i][:3] + (min(255, g[j][i]),))
    c['uv'][fn] = (x, y, w, h); x += w
