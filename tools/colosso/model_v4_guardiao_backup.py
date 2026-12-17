# Colosso de Ametista v4 — guardião blindado de ametista com cajado.
# Silhueta pesada e curvada, ombros e punhos em aglomerados de blocos, elmo com chifres de calcita e olhos em V,
# textura estilizada: degradê em blocos de tons + borda iluminada. Frente = -Z, pés em y = 0.
import random, math
from PIL import Image
S = 1.0
TW = TH = 256
BONES = []; B = {}
def bone(name, parent, pivot, rot=(0, 0, 0)):
    b = dict(name=name, parent=parent, pivot=list(pivot), rot=list(rot), cubes=[]); BONES.append(b); B[name] = b; return b
def cube(bn, x, y, z, w, h, d, mat, rot=None, piv=None, faces=None, only=None):
    c = dict(f=[x, y, z], s=[w, h, d], mat=mat, rot=list(rot) if rot else None,
             piv=list(piv) if piv else [x + w / 2, y + h / 2, z + d / 2], faces=faces or {}, only=only)
    B[bn]['cubes'].append(c); return c
def crystal(bn, cx, y, cz, w, h, rx=0, rz=0):
    piv = (cx, y, cz); t = max(1, round(h * 0.35))
    cube(bn, cx - w / 2, y, cz - w / 2, w, h - t, w, 'crystal', (rx, 0, rz), piv)
    cube(bn, cx - w * 0.3, y + h - t, cz - w * 0.3, w * 0.6, t, w * 0.6, 'crystal_tip', (rx, 0, rz), piv)

bone('root', None, (0, 0, 0))
# ---------------- pernas curtas e fortes: coxa -> canela -> pé
for s, side in ((-1, 'r'), (1, 'l')):
    bone('leg_' + side, 'root', (s * 5.5, 15, 0.5))
    cube('leg_' + side, s * 5.5 - 3.5, 8, -3, 7, 8, 7, 'armor')
    cube('leg_' + side, s * 5.5 - 4, 6.5, -4.6, 8, 5, 3, 'plate', rot=(-10, 0, 0))          # joelheira
    bone('shin_' + side, 'leg_' + side, (s * 5.5, 8, 0.5))
    cube('shin_' + side, s * 5.5 - 3, 2.5, -2.5, 6, 6, 6, 'armor_dark')
    bone('foot_' + side, 'shin_' + side, (s * 5.5, 3, 0.5))
    cube('foot_' + side, s * 5.5 - 4, 0, -5, 8, 3.5, 10, 'armor')
    cube('foot_' + side, s * 5.5 - 3.5, 0, -6.5, 7, 2.5, 2, 'plate')                          # biqueira
# ---------------- cintura -> peito curvado
bone('waist', 'root', (0, 15, 0.5))
cube('waist', -7, 13.5, -4, 14, 7, 10, 'armor_dark')
cube('waist', -7.5, 15, -4.6, 15, 2.5, 11.2, 'band')
bone('chest', 'waist', (0, 20, 0.5), (-14, 0, 0))
cube('chest', -10, 20, -6, 20, 13, 13, 'armor')
cube('chest', -8, 21.5, -7.3, 16, 9, 1.6, 'plate', faces={'north': 'chest_plate'})
cube('chest', -9, 30, -4, 18, 6, 12, 'armor')                                                 # corcunda dos ombros
bone('core', 'chest', (0, 26, -7.5))
cube('core', -2.2, 23.8, -8.6, 4.4, 4.4, 2, 'crystal_glow', (0, 0, 45), (0, 26, -7.6))
bone('crystals', 'chest', (0, 34, 4))
for (cx, y, cz, w, h, rx, rz) in [(-3, 33, 3, 3, 9, 25, 15), (1.5, 33, 2.5, 3.4, 11, 20, -8), (5, 32, 4, 2.4, 7, 35, -28), (-6, 31, 5, 2.2, 6, 40, 30), (0, 28, 6.5, 2.4, 6, 55, 0)]:
    crystal('crystals', cx, y, cz, w, h, rx, rz)
# ---------------- cabeça afundada entre os ombros: elmo, viseira, chifres curvos de calcita
bone('head', 'chest', (0, 32, -4), (14, 0, 0))
cube('head', -5, 30, -12.5, 10, 9, 9, 'armor', faces={'north': 'face'})
cube('head', -5.6, 36.5, -13.2, 11.2, 2, 9.8, 'plate')                                       # aba do elmo
cube('head', -4, 28.5, -13.2, 8, 3, 3, 'armor_dark')                                         # queixeira
crystal('head', 0, 38.5, -8, 2, 5, -10, 0)
for s in (-1, 1):
    x0 = lambda x, w: (x - w if s < 0 else x)          # cresce para fora a partir de x
    cube('head', x0(s * 4.6, 6.5), 34, -10.4, 6.5, 3.6, 4.2, 'horn')                                           # sai para o lado
    cube('head', x0(s * 10.4, 3.8), 35.5, -10.2, 3.8, 6.5, 3.8, 'horn', (0, 0, s * -24), (s * 12.3, 35.5, -8.3))  # curva para cima
    cube('head', x0(s * 11.4, 2.8), 41.5, -10, 2.8, 5.5, 3.2, 'horn_tip', (0, 0, s * 14), (s * 12.8, 41.5, -8.3))  # ponta volta para dentro
# ---------------- ombros: aglomerados de blocos girados + cristais (molas próprias)
for s, side in ((-1, 'r'), (1, 'l')):
    sh = 'shoulder_' + side
    bone(sh, 'chest', (s * 11, 33, 0))
    cube(sh, s * 11 - 5, 30, -6, 10, 7, 12, 'armor', (0, 0, s * -14), (s * 11, 33, 0))
    cube(sh, s * 13 - 3.5, 32, -4.5, 7, 6, 9, 'plate', (18, 0, s * -30), (s * 13, 34, 0))
    cube(sh, s * 9 - 3, 35, -3, 6, 4, 7, 'armor_dark', (-15, 0, s * 10), (s * 9, 36, 0))
    cube(sh, s * 14 - 2.5, 28, -5.5, 5, 5, 5, 'armor', (25, 20, s * -20), (s * 14, 30, -3))
    crystal(sh, s * 13, 37, 1, 2.6, 7, 15, s * -25)
# ---------------- braços: braço -> antebraço -> punho em aglomerado
for s, side in ((-1, 'r'), (1, 'l')):
    a = 'arm_' + side
    bone(a, 'chest', (s * 12.5, 30, 0), (16, 0, s * 12))
    cube(a, s * 12.5 - 3, 20, -3, 6, 10, 6, 'armor_dark')
    cube(a, s * 12.5 - 3.6, 18.5, -3.6, 7.2, 4, 7.2, 'armor', (0, 45, 0), (s * 12.5, 20.5, 0))   # cotovelo
    f = 'fore_' + side
    bone(f, a, (s * 12.5, 20, 0), (10, 0, 0))
    cube(f, s * 12.5 - 3.5, 11, -3.5, 7, 9, 7, 'armor')
    cube(f, s * 12.5 - 4, 14.5, -4, 8, 3, 8, 'band')
    h = 'hand_' + side
    bone(h, f, (s * 12.5, 11, 0))
    cube(h, s * 12.5 - 5, 2.5, -5, 10, 8.5, 10, 'armor', faces={'down': 'armor_dark'})
    cube(h, s * 12.5 - 4.5, 3.5, -7.5, 9, 5, 3, 'plate', (-12, 0, 0), (s * 12.5, 6, -5))       # nós dos dedos
    cube(h, s * 12.5 + s * 4.5 - 2, 3, -4, 4, 6, 7, 'armor_dark', (0, 0, s * 12), (s * 16.5, 6, 0))
    cube(h, s * 12.5 - s * 5.5 - 1.5, 5, -6, 3, 4, 4, 'armor', (0, 0, s * -20), (s * 7.5, 7, -4))   # polegar
    crystal(h, s * 12.5 + s * 2, 11, 2, 1.8, 4, 25, s * -30)
# ---------------- Cajado de Ametista (na mão esquerda)
bone('staff', 'hand_l', (12.5, 6, -1), (-28, 0, -16))
cube('staff', 11.5, -6, -2, 2, 38, 2, 'pole')
for y in (2, 12, 22): cube('staff', 11, y, -2.5, 3, 2, 3, 'crystal_glow')                     # anéis brilhantes
cube('staff', 11, 30, -2.5, 3, 3, 3, 'band')
cube('staff', 10.5, 32, -3, 4, 3, 4, 'crystal_glow')                                           # gema
cube('staff', 12.2, 34, -1.6, 1.6, 6, 1.6, 'pole')
cube('staff', 9.5, 37, -2, 7, 2, 2, 'crystal', (0, 0, 10), (12.5, 38, -1))                    # lâmina em meia-lua
cube('staff', 6.5, 34.5, -1.8, 4, 3.5, 1.6, 'crystal', (0, 0, 40), (8.5, 36.5, -1))
cube('staff', 4.5, 31, -1.6, 3, 4, 1.2, 'crystal_tip', (0, 0, 15), (6, 33, -1))
cube('staff', 15.5, 36.5, -1.6, 2.5, 3, 1.2, 'crystal_tip', (0, 0, -30), (16.5, 37, -1))
cube('staff', 12, -9, -1.5, 1, 3, 1, 'crystal_tip')                                             # ponta de baixo

# ---------------- pintura estilizada
def hx(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
ARMOR = [hx('120a1c'), hx('1f1330'), hx('2d1c46'), hx('3f2862'), hx('573886'), hx('7550ad'), hx('9a78d2')]
RIM = hx('d8c2ff')
HORN = [hx('6e604c'), hx('9d8b6c'), hx('c8b792'), hx('ebdfc2'), hx('fff6e0')]
CRY = [hx('4a2290'), hx('7036c8'), hx('9a5cf0'), hx('c29aff'), hx('eedcff')]
def H(x, y, k): return ((x * 73856093) ^ (y * 19349663) ^ (k * 83492791)) & 1023
def ramp(pal, t): return pal[max(0, min(len(pal) - 1, int(round(t))))]

def paint(mat, w, h, face, key):
    p = [[None] * w for _ in range(h)]; g = [[0] * w for _ in range(h)]
    def S_(x, y, c, gl=0):
        if 0 <= x < w and 0 <= y < h: p[y][x] = c + (255,); g[y][x] = gl
    up, down = face == 'up', face == 'down'
    if mat in ('armor', 'plate', 'armor_dark', 'face', 'chest_plate', 'band'):
        base = {'armor': 3.6, 'plate': 4.6, 'armor_dark': 2.4, 'face': 3.4, 'chest_plate': 4.2, 'band': 1.2}[mat]
        if up: base += 1.0
        if down: base -= 1.2
        for y in range(h):
            for x in range(w):
                grad = 1.8 * (1 - y / max(1, h - 1)) - 0.9                                   # degradê: claro em cima, escuro embaixo
                camo = (H(x // 3, y // 3, key) % 3) - 1                                     # blocos de tom 3x3
                v = base + grad + camo * 0.6
                S_(x, y, ramp(ARMOR, v))
        if mat != 'band' and not down:
            for x in range(w): S_(x, 0, RIM if mat in ('plate', 'chest_plate') or up else ramp(ARMOR, base + 2.4))   # borda iluminada
        if not up and h > 2:
            for x in range(w): S_(x, h - 1, ARMOR[0])                                       # sombra na base
        if mat == 'band':
            for x in range(1, w - 1, 3): S_(x, h // 2, CRY[3], 255)                           # rebites de cristal
        if mat == 'chest_plate':
            cx, cy = (w - 1) / 2, (h - 1) / 2
            for y in range(h):
                for x in range(w):
                    d = abs(x - cx) / 4.5 + abs(y - cy) / 3.6
                    if 0.95 < d < 1.25: S_(x, y, HORN[2])
                    elif d <= 0.95: S_(x, y, ramp(CRY, 3.5 - d * 2.5), 200)
        if mat == 'face':
            cx = w // 2
            for x in range(w):
                for y in range(3, 7): S_(x, y, ARMOR[0])                                      # fenda da viseira
            for s in (-1, 1):                                                                  # olhos em V (bravos)
                for i in range(4):
                    ex = cx + s * (1 + i) - (1 if s < 0 else 0)
                    S_(ex, 3 + i // 2, CRY[4], 255)
                    S_(ex, 4 + i // 2, CRY[3], 255)
            for x in range(cx - 1, cx + 1):
                for y in range(7, h): S_(x, y, ARMOR[4])                                      # nariz do elmo
    elif mat in ('horn', 'horn_tip'):
        for y in range(h):
            for x in range(w):
                v = (3.3 if mat == 'horn_tip' else 2.4) + 1.2 * (1 - y / max(1, h - 1)) - 0.6 + ((H(x, y, key) % 3) - 1) * 0.4
                S_(x, y, ramp(HORN, v))
        for x in range(w): S_(x, 0, HORN[4])
    elif mat == 'pole':
        for y in range(h):
            for x in range(w): S_(x, y, ARMOR[1 + (y // 2 + x) % 2])
    elif mat in ('crystal', 'crystal_tip', 'crystal_glow'):
        for y in range(h):
            for x in range(w):
                v = 2 + (1 - y / max(1, h - 1)) * 1.4 + (1 if (x + y) % 4 == 0 else 0) - (0.8 if x == w - 1 else 0)
                if mat == 'crystal_tip' or up: v += 0.8
                if mat == 'crystal_glow': v += 0.6
                S_(x, y, ramp(CRY, v), 255 if mat == 'crystal_glow' else 150)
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
            if fn != 'north' and mat in ('face', 'chest_plate'): mat = 'armor' if mat == 'face' else 'plate'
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
