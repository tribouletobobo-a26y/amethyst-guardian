# Colosso de Ametista v6 — guardião de ardósia e ametista com foice, rosto expressivo e textura no estilo vanilla.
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
# ---------------- cabeça projetada: elmo + focinho + chifres de calcita; rosto expressivo (olhos, sobrancelhas, mandíbula)
bone('head', 'chest', (0, 27, -6), (10, 0, 0))
cube('head', -7, 25, -15.5, 14, 10, 10.5, 'armor', faces={'north': 'face'})
cube('head', -5.5, 26.5, -18.5, 11, 3, 5, 'armor', faces={'north': 'muzzle'})                  # focinho (parte de cima)
cube('head', -4.5, 25, -17.5, 9, 1.6, 3.5, 'mouth')                                              # céu da boca (escuro)
for s in (-1, 1):
    cube('head', s * 3.2 - 0.6, 25.4, -18.3, 1.2, 1.6, 1.2, 'tooth')                              # presas de cima
cube('head', -7.6, 33.6, -16.2, 15.2, 2, 11.4, 'plate')                                           # testa
crystal('head', 0, 35.4, -9, 2.4, 6, -12, 0)
for s in (-1, 1):
    x0 = lambda x, w: (x - w if s < 0 else x)
    cube('head', x0(s * 6.5, 7), 29.5, -13, 7, 5.5, 5.5, 'horn', (0, 0, s * -12), (s * 6.5, 32, -10))
    cube('head', x0(s * 12, 5), 31.5, -13.4, 5, 6.5, 5, 'horn', (-30, 0, s * -30), (s * 14.5, 33, -11))
    cube('head', x0(s * 12.8, 3.6), 37, -13.2, 3.6, 4.5, 3.8, 'horn_tip', (-55, 0, s * -18), (s * 14.6, 37, -11))
bone('jaw', 'head', (0, 26.5, -13.5))                                                            # mandíbula: abre para baixo
cube('jaw', -5.5, 23, -18.5, 11, 3.5, 5, 'armor', faces={'north': 'chin'})
cube('jaw', -4.5, 25.8, -17.5, 9, 0.8, 3.5, 'mouth')
for s in (-1, 1):
    cube('jaw', s * 4 - 0.6, 26.2, -18.3, 1.2, 2, 1.2, 'tooth')                                   # presas de baixo
for s, side in ((-1, 'r'), (1, 'l')):
    bone('eye_' + side, 'head', (s * 3.2, 31.3, -15.6))
    cube('eye_' + side, s * 3.2 - 1.6, 30.5, -16.1, 3.2, 1.6, 0.8, 'eye')
    bone('brow_' + side, 'head', (s * 3.2, 33, -16.2), (0, 0, s * 14))                           # inclinação brava de repouso
    cube('brow_' + side, s * 3.2 - 2.4, 32.3, -17, 4.8, 1.4, 1.6, 'brow')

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
# ---------------- Foice de Ametista (mão esquerda). A pega fica no centro do punho; a rotação de repouso é calculada
# para compensar braço/antebraço/peito, então a haste fica quase vertical no mundo (topo levemente à frente e para fora).
import numpy as _np
def _R(rx, ry, rz):
    a_, b_, c_ = _np.radians([rx, ry, rz])
    X = _np.array([[1, 0, 0], [0, math.cos(a_), -math.sin(a_)], [0, math.sin(a_), math.cos(a_)]])
    Y = _np.array([[math.cos(b_), 0, math.sin(b_)], [0, 1, 0], [-math.sin(b_), 0, math.cos(b_)]])
    Z = _np.array([[math.cos(c_), -math.sin(c_), 0], [math.sin(c_), math.cos(c_), 0], [0, 0, 1]])
    return Z @ Y @ X
def _euler(Rm):
    b_ = -math.asin(max(-1, min(1, Rm[2, 0])))
    return [round(math.degrees(math.atan2(Rm[2, 1], Rm[2, 2])), 2), round(math.degrees(b_), 2), round(math.degrees(math.atan2(Rm[1, 0], Rm[0, 0])), 2)]
def _world(name):
    m = _np.eye(3); n = name
    chain = []
    while n: chain.append(B[n]['rot']); n = B[n]['parent']
    for r_ in reversed(chain): m = m @ _R(*r_)
    return m
STAFF_REST = _euler(_world('hand_l').T @ _R(-6, 0, -20))
GRIP = (15, 2, 0)
bone('staff', 'hand_l', GRIP, STAFF_REST)
cube('staff', 14, -6, -1, 2, 36, 2, 'pole')                                                        # haste de madeira escura
cube('staff', 13.6, -8, -1.4, 2.8, 2.4, 2.8, 'cap')                                                 # ponteira de baixo
for i, y in enumerate((10, 17, 24)):                                                             # anéis de ametista (giram)
    bone('staff_ring_%d' % (i + 1), 'staff', (15, y + 1, 0))
    cube('staff_ring_%d' % (i + 1), 13.4, y, -1.6, 3.2, 2, 3.2, 'band')
bone('staff_head', 'staff', (15, 30, 0))                                                         # cabeça: colar + lâmina + gema
cube('staff_head', 13.2, 29, -1.8, 3.6, 3.4, 3.6, 'cap')
bone('staff_blade', 'staff_head', (15, 31.5, -1.5))                                              # lâmina curva para a frente
cube('staff_blade', 14.3, 30.5, -11, 1.4, 4, 10, 'crystal', (-6, 0, 0), (15, 32, -1.5))         # lâmina curva para a frente
cube('staff_blade', 14.4, 25.5, -15, 1.2, 6.5, 3.5, 'crystal', (-28, 0, 0), (15, 31, -11))
cube('staff_blade', 14.5, 20.5, -16.5, 1, 5.5, 2.4, 'crystal_tip', (-48, 0, 0), (15, 26, -14.5))
cube('staff_blade', 14.5, 31, 1.5, 1, 2.4, 3.5, 'crystal_tip', (20, 0, 0), (15, 32, 1.5))         # espora de trás
bone('staff_gem', 'staff_head', (15, 34.2, 0))
cube('staff_gem', 13.8, 33, -1.2, 2.4, 2.4, 2.4, 'crystal_glow', (45, 0, 45), (15, 34.2, 0))

# ---------------- pintura no estilo vanilla: pixels 1:1, paletas curtas de blocos do jogo, ruído por pixel, luz de cima
def hx(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
DEEP = [hx('1c1c21'), hx('26262c'), hx('303036'), hx('3b3b42'), hx('47474f'), hx('55555e'), hx('646470')]      # ardósia (deepslate)
TILE = [hx('1d1d22'), hx('2c2c33'), hx('38383f'), hx('45454d'), hx('51515a')]                                    # ladrilhos de ardósia
CALC = [hx('9e9f9b'), hx('b9bab5'), hx('d1d2cd'), hx('e0e1dc'), hx('eeefeb')]                                    # calcita
AME = [hx('3f2a6b'), hx('5a3d94'), hx('7552b4'), hx('8d6acc'), hx('a982e0'), hx('c7a5f0'), hx('e6ccff')]         # bloco de ametista
WOOD = [hx('2b1d10'), hx('3a2817'), hx('4a331e'), hx('5a3f26')]                                                   # carvalho escuro
EYE = [hx('b36bff'), hx('d9a6ff'), hx('f7ecff')]
def H(x, y, k): return ((x * 73856093) ^ (y * 19349663) ^ (k * 83492791)) & 1023
def rnd(x, y, k): return H(x, y, k) / 1023.0
def ramp(pal, t): return pal[max(0, min(len(pal) - 1, int(round(t))))]

def paint(mat, w, h, face, key):
    p = [[None] * w for _ in range(h)]; g = [[0] * w for _ in range(h)]
    def S_(x, y, c, gl=0):
        if 0 <= x < w and 0 <= y < h: p[y][x] = c + (255,); g[y][x] = gl
    up, down = face == 'up', face == 'down'
    light = 1.0 if up else (-1.0 if down else (0.0 if face in ('north', 'south') else -0.4))
    if mat in ('armor', 'armor_dark', 'face', 'muzzle', 'chin', 'brow'):
        base = {'armor': 3.5, 'armor_dark': 2.4, 'face': 3.0, 'muzzle': 3.2, 'chin': 2.8, 'brow': 2.0}[mat] + light
        for y in range(h):
            for x in range(w):
                streak = 0.7 if H(x // 3, y, key) % 7 == 0 else 0.0                        # veios horizontais da ardósia
                v = base + (rnd(x // 2, y // 2, key) - 0.5) * 1.6 + (rnd(x, y, key + 1) - 0.5) * 1.0 - streak
                if y == h - 1 and not up and not down: v -= 0.8                            # sombra na base da face
                S_(x, y, ramp(DEEP, v))
        if mat == 'face':                                                                  # cavidade escura dos olhos
            cx = w // 2
            for s_ in (-1, 1):
                for x in range(cx + (s_ * 1 if s_ > 0 else -5), cx + (5 if s_ > 0 else -1)):
                    for y in range(2, 6): S_(x, y, DEEP[0])
        if mat == 'muzzle':
            for x in (2, w - 3): S_(x, 1, DEEP[0])                                         # narinas
        if mat == 'brow':                                                                  # sobrancelhas de calcita: leem bem no rosto escuro
            for y in range(h):
                for x in range(w): S_(x, y, ramp(CALC, 1.6 + light * 0.6 + (rnd(x, y, key) - 0.5) * 1.2))
    elif mat in ('plate', 'chest_plate'):
        for y in range(h):
            for x in range(w):
                tx, ty = x % 4, (y + (2 if (x // 4) % 2 else 0)) % 4
                v = 2.6 + light + (rnd(x, y, key) - 0.5) * 1.0 + (0.6 if ty == 0 else 0)
                if tx == 3 or ty == 3: v = 0.4 + light * 0.5                               # rejunte dos ladrilhos
                S_(x, y, ramp(TILE, v))
        if mat == 'chest_plate':
            cx, cy = (w - 1) / 2, (h - 1) / 2
            for y in range(h):
                for x in range(w):
                    dd = abs(x - cx) / 4.5 + abs(y - cy) / 3.6
                    if 0.95 < dd < 1.3: S_(x, y, ramp(CALC, 2 + (rnd(x, y, key) - 0.5) * 2))
                    elif dd <= 0.95: S_(x, y, ramp(AME, 5 - dd * 3 + (rnd(x, y, key) - 0.5)), 170)
    elif mat in ('horn', 'horn_tip', 'tooth', 'cap'):
        pal = CALC if mat != 'cap' else TILE
        for y in range(h):
            for x in range(w):
                v = (3.0 if mat != 'cap' else 2.6) + light * 0.6 + (rnd(x, y, key) - 0.5) * 1.4
                if mat == 'horn_tip': v += 0.6
                if mat != 'cap' and H(x, y, key + 7) % 9 == 0: v -= 2                       # pintinhas cinza da calcita
                S_(x, y, ramp(pal, v))
    elif mat == 'pole':
        for y in range(h):
            for x in range(w):
                v = 1.6 + (0.8 if x % 2 == 0 else 0) + (rnd(x, y // 3, key) - 0.5) * 1.2 + (light * 0.5)
                if up or down: v = 1.2 + ((x + y) % 2) * 1.2                               # anéis do tronco
                S_(x, y, ramp(WOOD, v))
    elif mat == 'band':
        for y in range(h):
            for x in range(w):
                v = 3 + light * 0.6 + (rnd(x, y, key) - 0.5) * 2.2
                if (x + y) % 5 == 0: v += 1.4                                              # facetas claras do bloco de ametista
                if (x - y) % 7 == 0: v -= 1.4
                S_(x, y, ramp(AME, v), 110 if v > 4.2 else 0)
    elif mat in ('crystal', 'crystal_tip', 'crystal_glow'):
        for y in range(h):
            for x in range(w):
                edge = x == 0 or x == w - 1
                v = 3.6 + (0.0 if edge else 1.2) + light * 0.5 + (rnd(x, y, key) - 0.5) * 1.2
                if mat == 'crystal_tip': v += 0.8
                if mat == 'crystal_glow': v += 0.8
                if x == w // 2 and not edge: v += 0.8                                       # brilho no centro, como o broto de ametista
                S_(x, y, ramp(AME, v), 255 if mat == 'crystal_glow' else (160 if v > 4.5 else 60))
    elif mat == 'eye':
        for y in range(h):
            for x in range(w):
                v = 2 if (0 < x < w - 1 and 0 < y < h - 1) or h <= 2 else 1
                if x == 0 or x == w - 1: v = 0
                S_(x, y, EYE[v], 255)
    elif mat == 'mouth':
        for y in range(h):
            for x in range(w):
                S_(x, y, hx('120b1a') if (x + y) % 3 else hx('2a1640'), 70)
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
            if fn != 'north' and mat in ('face', 'chest_plate', 'muzzle', 'chin'): mat = 'plate' if mat == 'chest_plate' else 'armor'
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
