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
# ---------------- pernas curtas e grossas: coxa -> canela -> bota
for s, side in ((-1, 'r'), (1, 'l')):
    bone('leg_' + side, 'root', (s * 6, 12, 1))
    cube('leg_' + side, s * 6 - 4, 6, -3, 8, 7, 8, 'armor')
    bone('shin_' + side, 'leg_' + side, (s * 6, 6, 1))
    cube('shin_' + side, s * 6 - 3.5, 2.5, -2.5, 7, 4, 7, 'armor_dark')
    cube('shin_' + side, s * 6 - 4, 4, -3.6, 8, 3, 2, 'plate')                                   # joelheira
    bone('foot_' + side, 'shin_' + side, (s * 6, 2.5, 1))
    cube('foot_' + side, s * 6 - 4.5, 0, -4.5, 9, 3.5, 10, 'armor_dark')
# ---------------- cintura -> tronco largo e curto
bone('waist', 'root', (0, 12, 1))
cube('waist', -8, 11, -4, 16, 6, 10, 'armor_dark')
bone('chest', 'waist', (0, 16, 1), (-10, 0, 0))
cube('chest', -11, 16, -7, 22, 14, 15, 'armor')
cube('chest', -8.5, 18, -8.4, 17, 9, 1.6, 'plate', faces={'north': 'chest_plate'})
cube('chest', -10, 27, -4, 20, 6, 11, 'armor_dark')                                             # corcunda
bone('core', 'chest', (0, 22.5, -8.6))
cube('core', -2.2, 20.3, -9.6, 4.4, 4.4, 2, 'crystal_glow', (0, 0, 45), (0, 22.5, -8.6))
bone('crystals', 'chest', (0, 31, 4))
for (cx, y, cz, w, h, rx, rz) in [(-4, 30, 3, 3.2, 9, 25, 18), (1, 31, 2, 3.6, 11, 18, -6), (5.5, 30, 4, 2.6, 7, 35, -30), (-0.5, 26, 7.5, 2.6, 6, 60, 0)]:
    crystal('crystals', cx, y, cz, w, h, rx, rz)
# ---------------- cabeça projetada: elmo + focinho em bloco + chifres enormes de calcita
bone('head', 'chest', (0, 27, -6), (10, 0, 0))
cube('head', -7, 25, -15.5, 14, 10, 10.5, 'armor', faces={'north': 'face'})
cube('head', -5.5, 23.5, -18.5, 11, 6, 5, 'armor', faces={'north': 'muzzle'})                   # focinho
cube('head', -7.6, 33, -16.2, 15.2, 2.4, 11.4, 'plate')                                           # testa
crystal('head', 0, 35, -9, 2.4, 6, -12, 0)
for s in (-1, 1):
    x0 = lambda x, w: (x - w if s < 0 else x)
    cube('head', x0(s * 6.5, 7), 29.5, -13, 7, 5.5, 5.5, 'horn', (0, 0, s * -12), (s * 6.5, 32, -10))              # sai para o lado
    cube('head', x0(s * 12, 5), 31.5, -13.4, 5, 6.5, 5, 'horn', (-30, 0, s * -30), (s * 14.5, 33, -11))          # curva para cima e para a frente
    cube('head', x0(s * 12.8, 3.6), 37, -13.2, 3.6, 4.5, 3.8, 'horn_tip', (-55, 0, s * -18), (s * 14.6, 37, -11))  # ponta
# ---------------- ombros: dois blocos grandes cada, cristal brotando
for s, side in ((-1, 'r'), (1, 'l')):
    sh = 'shoulder_' + side
    bone(sh, 'chest', (s * 12, 28, 1))
    cube(sh, s * 13 - 6, 23, -6, 12, 10, 14, 'armor', (0, 0, s * -12), (s * 13, 28, 1))
    cube(sh, s * 16 - 3.5, 27, -4, 7, 6, 10, 'plate', (0, 0, s * -35), (s * 16, 30, 1))
    crystal(sh, s * 12, 32.5, 3, 2.8, 7, 18, s * -22)
# ---------------- braços enormes: braço -> antebraço com pulseira -> punho quase no chão
for s, side in ((-1, 'r'), (1, 'l')):
    a = 'arm_' + side
    bone(a, 'chest', (s * 15, 25, 0), (6, 0, s * 24))
    cube(a, s * 15 - 4.5, 15, -4.5, 9, 10, 9, 'armor_dark')
    f = 'fore_' + side
    bone(f, a, (s * 15, 15, 0), (30, 0, s * -14))
    cube(f, s * 15 - 5, 7, -5, 10, 9, 10, 'armor')
    cube(f, s * 15 - 5.6, 7.5, -5.6, 11.2, 4, 11.2, 'band')                                     # pulseira com cristais
    h = 'hand_' + side
    bone(h, f, (s * 15, 7, 0))
    cube(h, s * 15 - 7, -3, -7, 14, 10, 14, 'armor')
    cube(h, s * 15 - 6, -2, -8.8, 12, 7, 2, 'plate')                                            # nós dos dedos
    cube(h, s * 15 + s * 6 - 2.5, -1, -4.5, 5, 7, 9, 'armor_dark', (0, 0, s * 10), (s * 21, 0, 0))
    cube(h, s * 15 - s * 7 - 2, 0, -6, 4, 6, 5, 'armor', (0, 0, s * -14), (s * 8, 1, -4))          # polegar
# ---------------- Foice de Ametista (mão esquerda): haste, pulseiras brilhantes e lâmina de cristal
bone('staff', 'hand_l', (15, 2, -1), (-26, 0, -10))
cube('staff', 13.75, -5, -2.25, 2.5, 39, 2.5, 'pole')
for y in (0, 10, 20): cube('staff', 13, y, -3, 4, 4, 4, 'band')
cube('staff', 12.5, 31, -3.5, 5, 5, 5, 'band')                                                  # cabeça
cube('staff', 13, 35, -3, 4, 9, 4, 'pole', (0, 0, -20), (15, 35, -1))                           # gancho que dobra
cube('staff', 14, 41.5, -3.5, 14, 6, 3, 'crystal', (0, 0, -32), (15, 42, -2))                    # lâmina
cube('staff', 25, 41, -3, 6, 4, 2, 'crystal_tip', (0, 0, -55), (25, 41, -2))
cube('staff', 13, 30, -2.6, 2, 3, 3, 'crystal_glow')
cube('staff', 14.25, -8, -1.75, 1.5, 3, 1.5, 'crystal_tip')

# ---------------- pintura estilizada
def hx(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
ARMOR = [hx('121319'), hx('1d1f27'), hx('2a2d38'), hx('3a3e4c'), hx('505667'), hx('6c7386'), hx('9198ab')]   # pedra de geodo
RIM = hx('d8c2ff')
OUT = hx('c7a8ff'); OUT_D = hx('0a0b10')
BAND = [hx('231537'), hx('2f1d4a')]
HORN = [hx('7d7c78'), hx('a9a8a1'), hx('cfcec6'), hx('e9e8e1'), hx('ffffff')]   # calcita
CRY = [hx('5a1fa8'), hx('8233e0'), hx('a95cff'), hx('cf9dff'), hx('f4e4ff')]
def H(x, y, k): return ((x * 73856093) ^ (y * 19349663) ^ (k * 83492791)) & 1023
def ramp(pal, t): return pal[max(0, min(len(pal) - 1, int(round(t))))]

def paint(mat, w, h, face, key):
    p = [[None] * w for _ in range(h)]; g = [[0] * w for _ in range(h)]
    def S_(x, y, c, gl=0):
        if 0 <= x < w and 0 <= y < h: p[y][x] = c + (255,); g[y][x] = gl
    up, down = face == 'up', face == 'down'
    if mat in ('armor', 'plate', 'armor_dark', 'face', 'chest_plate', 'muzzle'):
        base = {'armor': 3.6, 'plate': 4.2, 'armor_dark': 2.2, 'face': 3.0, 'chest_plate': 4.0, 'muzzle': 3.4}[mat]
        if up: base += 0.9
        if down: base -= 1.2
        for y in range(h):
            for x in range(w):
                grad = 1.4 * (1 - y / max(1, h - 1)) - 0.7
                d = (x + y + (H(x // 4, y // 4, key) % 2)) // 3                                   # faixas diagonais irregulares
                camo = (H(d, (x - y + 40) // 7, key) % 4) - 1.5
                S_(x, y, ramp(ARMOR, base + grad + camo * 1.05))
        if not down:
            for x in range(w): S_(x, 0, OUT); S_(x, h - 1, OUT_D)
            for y in range(h): S_(0, y, OUT); S_(w - 1, y, OUT_D)                              # contorno claro nas arestas
        if mat == 'chest_plate':
            cx, cy = (w - 1) / 2, (h - 1) / 2
            for y in range(h):
                for x in range(w):
                    dd = abs(x - cx) / 4.5 + abs(y - cy) / 3.6
                    if 0.95 < dd < 1.25: S_(x, y, HORN[2])
                    elif dd <= 0.95: S_(x, y, ramp(CRY, 3.5 - dd * 2.5), 200)
        if mat == 'face':
            cx = w // 2
            for x in range(1, w - 1):
                for y in range(3, 7): S_(x, y, ARMOR[0])                                          # fenda da viseira
            for s_ in (-1, 1):                                                                    # olhos em V bravos
                for i in range(4):
                    ex = cx + s_ * (1 + i) - (1 if s_ < 0 else 0)
                    S_(ex, 3 + (3 - i) // 2, CRY[4], 255); S_(ex, 4 + (3 - i) // 2, CRY[3], 255)
        if mat == 'muzzle':
            for x in range(2, w - 2):
                for y in (2, 3): S_(x, y, ARMOR[0])                                               # grade do focinho
            for x in (2, w - 3): S_(x, 2, CRY[3], 200)
    elif mat == 'band':
        for y in range(h):
            for x in range(w): S_(x, y, BAND[(x + y) % 2])
        for x in range(w): S_(x, 0, OUT); S_(x, h - 1, OUT_D)
        for i in range(1, w - 2, 4):                                                                # quadrados de cristal brilhando
            for yy in range(1, min(h - 1, 3)):
                S_(i, yy, CRY[4], 255); S_(i + 1, yy, CRY[3], 255)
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
