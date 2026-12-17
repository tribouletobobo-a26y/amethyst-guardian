# Criaturas do Santuário do Geodo (1.8.0): gera os modelos GeckoLib (.geo.json), animações, texturas, glowmasks e prévias.
# Cada criatura é descrita por ossos e cubos com um "material"; a textura é pintada automaticamente no layout de caixa (box UV).
# uso: python3 tools/criaturas/gerar.py
import os, json, math, random
from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
A = os.path.join(RAIZ, 'src/main/resources/assets/amethystguardian')
NS = 'amethystguardian'

# ------------------------------------------------------------------ materiais (cor base, variação, brilha?)
MAT = {
    'osso':     ((214, 206, 222), 14, False), 'osso_esc': ((160, 148, 176), 12, False),
    'cristal':  ((168, 108, 232), 22, True),  'cristal_c': ((214, 170, 255), 18, True),
    'ametista': ((120, 74, 180), 16, False),  'olho': ((240, 200, 255), 6, True),
    'pedra':    ((70, 68, 78), 14, False),    'calcita': ((222, 222, 214), 10, False), 'basalto': ((48, 48, 56), 10, False),
    'geodo':    ((92, 52, 150), 18, True),    'manto': ((58, 34, 92), 12, False), 'manto_c': ((92, 58, 140), 12, False),
    'sombra':   ((18, 12, 28), 6, False),     'metal': ((120, 116, 134), 12, False), 'quitina': ((44, 30, 64), 12, False),
    'quitina_c': ((82, 56, 118), 12, False),
}

def cubo(o, s, mat, **kw): return dict(origin=list(o), size=list(s), mat=mat, **kw)

# ------------------------------------------------------------------ criaturas
def esqueleto():
    return {'nome': 'amethyst_skeleton', 'bounds': (2, 2.4), 'ossos': [
        dict(name='root', pivot=[0, 0, 0], cubes=[]),
        dict(name='body', parent='root', pivot=[0, 12, 0], cubes=[
            cubo((-4, 12, -2), (8, 12, 4), 'osso', costelas=True), cubo((-2, 15, -3), (4, 5, 1), 'cristal'),
            cubo((-5, 22, -2), (2, 3, 4), 'ametista'), cubo((3, 22, -2), (2, 3, 4), 'ametista'),
            cubo((-5, 25, -1), (1, 2, 2), 'cristal_c'), cubo((4, 25, -1), (1, 2, 2), 'cristal_c')]),
        dict(name='head', parent='body', pivot=[0, 24, 0], cubes=[
            cubo((-4, 24, -4), (8, 8, 8), 'osso', rosto='caveira'), cubo((-1, 32, -1), (2, 4, 2), 'cristal'),
            cubo((-3, 32, 1), (1, 2, 1), 'cristal_c'), cubo((2, 32, 0), (1, 3, 1), 'cristal_c')]),
        dict(name='arm_r', parent='body', pivot=[-5, 22, 0], cubes=[cubo((-6, 12, -1), (2, 12, 2), 'osso')]),
        dict(name='sword', parent='arm_r', pivot=[-5, 13, 0], cubes=[
            cubo((-6, 12, -3), (2, 2, 3), 'metal'), cubo((-7, 11, -4), (4, 4, 1), 'ametista'), cubo((-6, 12, -16), (2, 2, 12), 'cristal')]),
        dict(name='arm_l', parent='body', pivot=[5, 22, 0], cubes=[cubo((4, 12, -1), (2, 12, 2), 'osso')]),
        dict(name='leg_r', parent='root', pivot=[-2, 12, 0], cubes=[cubo((-3, 0, -1), (2, 12, 2), 'osso')]),
        dict(name='leg_l', parent='root', pivot=[2, 12, 0], cubes=[cubo((1, 0, -1), (2, 12, 2), 'osso')]),
    ]}

def golem():
    return {'nome': 'geode_golem', 'bounds': (3, 3.2), 'ossos': [
        dict(name='root', pivot=[0, 0, 0], cubes=[]),
        dict(name='body', parent='root', pivot=[0, 16, 0], cubes=[
            cubo((-9, 16, -6), (18, 16, 12), 'basalto', veios=True), cubo((-5, 20, -7), (10, 9, 1), 'geodo'),
            cubo((-7, 31, -5), (14, 3, 10), 'calcita'),
            cubo((-6, 34, 0), (3, 6, 3), 'cristal'), cubo((2, 34, -1), (3, 8, 3), 'cristal'), cubo((-1, 34, 2), (2, 5, 2), 'cristal_c'),
            cubo((-8, 26, 6), (4, 5, 2), 'cristal'), cubo((4, 22, 6), (3, 6, 2), 'cristal_c')]),
        dict(name='head', parent='body', pivot=[0, 30, -4], cubes=[
            cubo((-4, 29, -11), (8, 8, 7), 'calcita', rosto='golem'), cubo((-1, 37, -9), (2, 3, 2), 'cristal')]),
        dict(name='arm_r', parent='body', pivot=[-11, 30, 0], cubes=[
            cubo((-15, 8, -3), (6, 24, 6), 'basalto', veios=True), cubo((-16, 4, -4), (8, 6, 8), 'calcita'),
            cubo((-14, 32, -1), (3, 4, 3), 'cristal')]),
        dict(name='arm_l', parent='body', pivot=[11, 30, 0], cubes=[
            cubo((9, 8, -3), (6, 24, 6), 'basalto', veios=True), cubo((8, 4, -4), (8, 6, 8), 'calcita'),
            cubo((11, 32, -1), (3, 4, 3), 'cristal')]),
        dict(name='leg_r', parent='root', pivot=[-4, 16, 0], cubes=[cubo((-8, 0, -3), (6, 16, 6), 'basalto', veios=True)]),
        dict(name='leg_l', parent='root', pivot=[4, 16, 0], cubes=[cubo((2, 0, -3), (6, 16, 6), 'basalto', veios=True)]),
    ]}

def aranha():
    ossos = [dict(name='root', pivot=[0, 0, 0], cubes=[]),
             dict(name='body', parent='root', pivot=[0, 6, 0], cubes=[cubo((-4, 4, -4), (8, 6, 7), 'quitina')]),
             dict(name='head', parent='body', pivot=[0, 7, -4], cubes=[cubo((-3, 4, -9), (6, 5, 5), 'quitina_c', rosto='aranha')]),
             dict(name='abdomen', parent='body', pivot=[0, 7, 3], cubes=[
                 cubo((-5, 3, 3), (10, 8, 11), 'quitina', veios=True), cubo((-2, 11, 5), (2, 4, 2), 'cristal'), cubo((1, 11, 8), (2, 5, 2), 'cristal_c'),
                 cubo((-3, 11, 10), (2, 3, 2), 'cristal'), cubo((2, 10, 4), (1, 3, 1), 'cristal_c'), cubo((-1, 10, 12), (2, 2, 2), 'cristal')])]
    for i, z in enumerate((-3, -1, 1, 3)):
        for lado, sx in (('r', -1), ('l', 1)):
            x0 = 4 if sx > 0 else -14
            ossos.append(dict(name='leg_%s%d' % (lado, i + 1), parent='body', pivot=[4 * sx, 7, z], cubes=[
                cubo((x0, 6, z), (10, 2, 1), 'quitina_c'), cubo((13 if sx > 0 else -15, 0, z), (2, 8, 1), 'quitina' if i % 2 else 'cristal')]))
    return {'nome': 'crystal_spider', 'bounds': (2.5, 1.5), 'ossos': ossos}

def sentinela():
    return {'nome': 'phantom_sentinel', 'bounds': (2.5, 2.6), 'ossos': [
        dict(name='root', pivot=[0, 0, 0], cubes=[]),
        dict(name='body', parent='root', pivot=[0, 14, 0], cubes=[
            cubo((-5, 10, -3), (10, 12, 6), 'manto', manto=True), cubo((-4, 4, -2), (8, 6, 4), 'manto', manto=True),
            cubo((-2, 0, -1), (4, 4, 2), 'manto_c', manto=True), cubo((-1, 15, -4), (2, 4, 1), 'cristal')]),
        dict(name='head', parent='body', pivot=[0, 22, 0], cubes=[
            cubo((-5, 22, -5), (10, 9, 10), 'manto_c', rosto='capuz'), cubo((-1, 31, -1), (2, 3, 2), 'cristal_c')]),
        dict(name='arm_r', parent='body', pivot=[-6, 21, 0], cubes=[cubo((-8, 11, -2), (3, 11, 4), 'manto', manto=True), cubo((-8, 9, -1), (3, 2, 2), 'cristal')]),
        dict(name='arm_l', parent='body', pivot=[6, 21, 0], cubes=[cubo((5, 11, -2), (3, 11, 4), 'manto', manto=True), cubo((5, 9, -1), (3, 2, 2), 'cristal')]),
        dict(name='orbit', parent='root', pivot=[0, 16, 0], cubes=[
            cubo((-12, 15, -1), (2, 4, 2), 'cristal'), cubo((9, 17, 4), (2, 4, 2), 'cristal_c'), cubo((3, 13, -12), (2, 4, 2), 'cristal')]),
    ]}

CRIATURAS = [esqueleto(), golem(), aranha(), sentinela()]

# ------------------------------------------------------------------ textura (box UV) e pintura
def pintar(cr):
    rng = random.Random(cr['nome'])
    rects = []
    for b in cr['ossos']:
        for c in b['cubes']:
            w, h, d = (int(math.ceil(v)) for v in c['size']); rects.append((2 * (w + d), d + h, c))
    W = 64
    while True:                                   # empacota em prateleiras; dobra a largura até caber
        x = y = alt = 0; ok = True
        for rw, rh, c in sorted(rects, key=lambda r: -r[1]):
            if x + rw > W: x = 0; y += alt; alt = 0
            if rw > W: ok = False; break
            c['uv'] = [x, y]; x += rw; alt = max(alt, rh)
        H = 1 << max(5, (y + alt - 1).bit_length())
        if ok and H <= W * 2: break
        W *= 2
    tex = Image.new('RGBA', (W, max(H, W // 2)), (0, 0, 0, 0)); glow = Image.new('RGBA', tex.size, (0, 0, 0, 0))
    for b in cr['ossos']:
        for c in b['cubes']:
            w, h, d = (int(math.ceil(v)) for v in c['size']); u, v = c['uv']
            faces = {'top': (u + d, v, w, d), 'bottom': (u + d + w, v, w, d), 'east': (u, v + d, d, h),
                     'north': (u + d, v + d, w, h), 'west': (u + d + w, v + d, d, h), 'south': (u + 2 * d + w, v + d, w, h)}
            base, var, brilha = MAT[c['mat']]
            for fn, (fx, fy, fw, fh) in faces.items():
                luz = {'top': 1.12, 'bottom': 0.7, 'north': 1.0, 'south': 0.9, 'east': 0.95, 'west': 0.95}[fn]
                for j in range(fh):
                    for i in range(fw):
                        k = luz * (1 + rng.uniform(-var, var) / 255)
                        borda = i in (0, fw - 1) or j in (0, fh - 1)
                        if c['mat'].startswith('cristal'):
                            k *= 1.25 if (i + j) % 4 == 0 else 0.85 if borda else 1
                        elif borda and fw > 2 and fh > 2: k *= 0.8
                        if c.get('veios') and rng.random() < 0.07: col = MAT['cristal'][0]; k = 1
                        else: col = base
                        if c.get('costelas') and fn in ('north', 'south') and j % 3 == 1 and 1 <= i <= fw - 2: col = MAT['sombra'][0]
                        if c.get('manto') and j >= fh - 2 and (i + j) % 3 == 0: col = MAT['manto_c'][0]
                        px = tuple(max(0, min(255, int(q * k))) for q in col) + (255,)
                        tex.putpixel((fx + i, fy + j), px)
                        if brilha: glow.putpixel((fx + i, fy + j), px)
                if c.get('rosto') and fn == 'north': rosto(tex, glow, c['rosto'], fx, fy, fw, fh)
    return tex, glow

def rosto(tex, glow, tipo, x, y, w, h):
    def p(i, j, mat, brilha=None):
        col = MAT[mat][0] + (255,); tex.putpixel((x + i, y + j), col)
        if brilha if brilha is not None else MAT[mat][2]: glow.putpixel((x + i, y + j), col)
    if tipo == 'caveira':
        for (i, j) in ((1, 3), (2, 3), (1, 4), (2, 4), (5, 3), (6, 3), (5, 4), (6, 4)): p(i, j, 'sombra')
        p(2, 3, 'olho'); p(5, 3, 'olho'); p(3, 5, 'sombra'); p(4, 5, 'sombra')
        for i in range(1, 7, 2): p(i, 6, 'osso_esc')
    elif tipo == 'golem':
        for i in range(1, w - 1): p(i, 2, 'basalto')
        for (i, j) in ((1, 3), (2, 3), (5, 3), (6, 3)): p(i, j, 'olho')
        for i in range(2, 6): p(i, 6, 'basalto')
    elif tipo == 'aranha':
        for (i, j) in ((1, 1), (4, 1), (2, 2), (3, 2), (1, 3), (4, 3)): p(i, j, 'olho')
    elif tipo == 'capuz':
        for j in range(2, h):
            for i in range(1, w - 1): p(i, j, 'sombra')
        for (i, j) in ((3, 4), (6, 4)): p(i, j, 'olho'); p(i, j + 1, 'cristal')

# ------------------------------------------------------------------ geo.json
def geo(cr, tex):
    bones = []
    for b in cr['ossos']:
        e = {'name': b['name'], 'pivot': b['pivot']}
        if b.get('parent'): e['parent'] = b['parent']
        if b['cubes']: e['cubes'] = [{'origin': c['origin'], 'size': c['size'], 'uv': c['uv']} for c in b['cubes']]
        bones.append(e)
    return {'format_version': '1.12.0', 'minecraft:geometry': [{'description': {
        'identifier': 'geometry.' + cr['nome'], 'texture_width': tex.width, 'texture_height': tex.height,
        'visible_bounds_width': cr['bounds'][0], 'visible_bounds_height': cr['bounds'][1], 'visible_bounds_offset': [0, cr['bounds'][1] / 2, 0]},
        'bones': bones}]}

# ------------------------------------------------------------------ animações
def kf(pares): return {('%.4g' % t if t != int(t) else '%.1f' % t): v for t, v in pares}
def rot(*pares): return {'rotation': kf(pares)}
def anims(cr):
    n = cr['nome']; P = 'animation.%s.' % n; an = {}
    tem = {b['name'] for b in cr['ossos']}
    if n == 'crystal_spider':
        pernas = {}
        for i in range(1, 5):
            for lado, s in (('r', 1), ('l', -1)):
                f = s * (1 if i % 2 else -1)
                pernas['leg_%s%d' % (lado, i)] = rot((0, [0, 18 * f, 0]), (0.15, [0, 0, 10 * s]), (0.3, [0, -18 * f, 0]), (0.45, [0, 0, -10 * s]), (0.6, [0, 18 * f, 0]))
        an[P + 'walk'] = {'loop': True, 'animation_length': 0.6, 'bones': pernas}
        an[P + 'idle'] = {'loop': True, 'animation_length': 2.0, 'bones': {'abdomen': rot((0, [0, 0, 0]), (1, [-4, 0, 0]), (2, [0, 0, 0]))}}
        an[P + 'attack'] = {'animation_length': 0.4, 'bones': {'head': rot((0, [0, 0, 0]), (0.15, [-25, 0, 0]), (0.25, [15, 0, 0]), (0.4, [0, 0, 0])),
                                                               'leg_r1': rot((0, [0, 0, 0]), (0.15, [0, 0, -40]), (0.4, [0, 0, 0])),
                                                               'leg_l1': rot((0, [0, 0, 0]), (0.15, [0, 0, 40]), (0.4, [0, 0, 0]))}}
        return {'format_version': '1.8.0', 'animations': an}
    if n == 'phantom_sentinel':
        an[P + 'idle'] = {'loop': True, 'animation_length': 3.0, 'bones': {
            'root': {'position': kf([(0, [0, 0, 0]), (1.5, [0, 1.5, 0]), (3, [0, 0, 0])])},
            'orbit': rot((0, [0, 0, 0]), (1.5, [0, 180, 0]), (3, [0, 360, 0])),
            'arm_r': rot((0, [5, 0, 0]), (1.5, [-5, 0, 0]), (3, [5, 0, 0])), 'arm_l': rot((0, [5, 0, 0]), (1.5, [-5, 0, 0]), (3, [5, 0, 0])),
            'body': rot((0, [6, 0, 0]), (1.5, [10, 0, 0]), (3, [6, 0, 0]))}}
        an[P + 'walk'] = {'loop': True, 'animation_length': 3.0, 'bones': dict(an[P + 'idle']['bones'], body=rot((0, [18, 0, 0]), (3, [18, 0, 0])))}
        an[P + 'attack'] = {'animation_length': 0.6, 'bones': {
            'arm_r': rot((0, [0, 0, 0]), (0.25, [-110, 0, 0]), (0.45, [-90, 0, 0]), (0.6, [0, 0, 0])),
            'arm_l': rot((0, [0, 0, 0]), (0.25, [-110, 0, 0]), (0.45, [-90, 0, 0]), (0.6, [0, 0, 0])),
            'head': rot((0, [0, 0, 0]), (0.25, [-12, 0, 0]), (0.6, [0, 0, 0]))}}
        return {'format_version': '1.8.0', 'animations': an}
    braco = 40 if n == 'amethyst_skeleton' else 25; perna = 35 if n == 'amethyst_skeleton' else 22; t = 1.0 if n == 'amethyst_skeleton' else 1.4
    an[P + 'walk'] = {'loop': True, 'animation_length': t, 'bones': {
        'leg_r': rot((0, [perna, 0, 0]), (t / 2, [-perna, 0, 0]), (t, [perna, 0, 0])),
        'leg_l': rot((0, [-perna, 0, 0]), (t / 2, [perna, 0, 0]), (t, [-perna, 0, 0])),
        'arm_r': rot((0, [-braco, 0, 0]), (t / 2, [braco, 0, 0]), (t, [-braco, 0, 0])),
        'arm_l': rot((0, [braco, 0, 0]), (t / 2, [-braco, 0, 0]), (t, [braco, 0, 0])),
        'body': {'position': kf([(0, [0, 0, 0]), (t / 4, [0, 0.6, 0]), (t / 2, [0, 0, 0]), (3 * t / 4, [0, 0.6, 0]), (t, [0, 0, 0])])}}}
    an[P + 'idle'] = {'loop': True, 'animation_length': 3.0, 'bones': {
        'head': rot((0, [0, 0, 0]), (1.5, [4, 0, 0]), (3, [0, 0, 0])),
        'arm_r': rot((0, [0, 0, 3]), (1.5, [0, 0, 6]), (3, [0, 0, 3])), 'arm_l': rot((0, [0, 0, -3]), (1.5, [0, 0, -6]), (3, [0, 0, -3]))}}
    if n == 'amethyst_skeleton':
        an[P + 'attack'] = {'animation_length': 0.5, 'bones': {
            'arm_r': rot((0, [0, 0, 0]), (0.15, [-140, 0, 0]), (0.3, [20, 0, 0]), (0.5, [0, 0, 0])),
            'body': rot((0, [0, 0, 0]), (0.15, [0, 15, 0]), (0.3, [0, -20, 0]), (0.5, [0, 0, 0]))}}
    else:
        an[P + 'attack'] = {'animation_length': 0.8, 'bones': {
            'arm_r': rot((0, [0, 0, 0]), (0.3, [-150, 0, 0]), (0.45, [-20, 0, 0]), (0.8, [0, 0, 0])),
            'arm_l': rot((0, [0, 0, 0]), (0.3, [-150, 0, 0]), (0.45, [-20, 0, 0]), (0.8, [0, 0, 0])),
            'body': rot((0, [0, 0, 0]), (0.3, [-10, 0, 0]), (0.45, [12, 0, 0]), (0.8, [0, 0, 0]))}}
    return {'format_version': '1.8.0', 'animations': an}

# ------------------------------------------------------------------ prévia (pose de descanso, vista 3/4 de frente)
def previa(cr, tex, S=9):
    yaw = math.radians(35); pitch = math.radians(20)
    def proj(p):
        x, y, z = p; x2 = x * math.cos(yaw) - z * math.sin(yaw); z2 = x * math.sin(yaw) + z * math.cos(yaw)
        y2 = y * math.cos(pitch) - z2 * math.sin(pitch); z3 = y * math.sin(pitch) + z2 * math.cos(pitch)
        return (-x2 * S, -y2 * S, z3)
    quads = []
    for b in cr['ossos']:
        for c in b['cubes']:
            (x0, y0, z0), (w, h, d) = c['origin'], c['size']; x1, y1, z1 = x0 + w, y0 + h, z0 + d
            W, H, D = (int(math.ceil(v)) for v in c['size']); u, v = c['uv']
            F = {'north': ([(x1, y1, z0), (x0, y1, z0), (x0, y0, z0), (x1, y0, z0)], (u + D, v + D, W, H), (0, 0, -1)),
                 'east': ([(x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (x0, y0, z0)], (u, v + D, D, H), (-1, 0, 0)),
                 'west': ([(x1, y1, z1), (x1, y1, z0), (x1, y0, z0), (x1, y0, z1)], (u + D + W, v + D, D, H), (1, 0, 0)),
                 'top': ([(x1, y1, z1), (x0, y1, z1), (x0, y1, z0), (x1, y1, z0)], (u + D, v, W, D), (0, 1, 0))}
            for fn, (pts, r, nrm) in F.items():
                pp = [proj(q) for q in pts]; quads.append((sum(q[2] for q in pp) / 4, pp, r, fn))
    xs = [q[0] for _, pp, _, _ in quads for q in pp]; ys = [q[1] for _, pp, _, _ in quads for q in pp]
    pad = 30; W = int(max(xs) - min(xs)) + 2 * pad; H = int(max(ys) - min(ys)) + 2 * pad + 30
    im = Image.new('RGBA', (W, H), (24, 24, 32, 255)); ox, oy = pad - min(xs), pad + 30 - min(ys)
    for _, pp, (fx, fy, fw, fh), fn in sorted(quads, key=lambda q: -q[0]):
        sub = tex.crop((fx, fy, fx + fw, fy + fh))
        if fn == 'top': sub = sub.transpose(Image.ROTATE_180)
        for j in range(fh):
            for i in range(fw):
                c = sub.getpixel((i, j))
                if c[3] == 0: continue
                def L(a, b2):
                    (x0, y0), (x1, y1), (x3, y3) = pp[0][:2], pp[1][:2], pp[3][:2]
                    return (ox + x0 + (x1 - x0) * a + (x3 - x0) * b2, oy + y0 + (y1 - y0) * a + (y3 - y0) * b2)
                poly = [L(i / fw, j / fh), L((i + 1) / fw, j / fh), L((i + 1) / fw, (j + 1) / fh), L(i / fw, (j + 1) / fh)]
                ImageDraw.Draw(im).polygon(poly, fill=c[:3])
    return im

NOMES = {'amethyst_skeleton': 'Esqueleto de Ametista', 'geode_golem': 'Golem de Geodo', 'crystal_spider': 'Aranha de Cristal', 'phantom_sentinel': 'Sentinela Fantasma'}
if __name__ == '__main__':
    prev = []
    for cr in CRIATURAS:
        tex, glow = pintar(cr); n = cr['nome']
        for pasta in ('geckolib/models/entity', 'geckolib/animations/entity', 'textures/entity'): os.makedirs(os.path.join(A, pasta), exist_ok=True)
        json.dump(geo(cr, tex), open(os.path.join(A, 'geckolib/models/entity', n + '.geo.json'), 'w'), indent=1)
        json.dump(anims(cr), open(os.path.join(A, 'geckolib/animations/entity', n + '.animation.json'), 'w'), indent=1)
        tex.save(os.path.join(A, 'textures/entity', n + '.png')); glow.save(os.path.join(A, 'textures/entity', n + '_glowmask.png'))
        im = previa(cr, tex); prev.append((n, im))
        os.makedirs(os.path.join(RAIZ, 'docs/img'), exist_ok=True); im.convert('RGB').save(os.path.join(RAIZ, 'docs/img', 'criatura_%s.png' % n))
        # ícone 64x64 (fundo transparente) para a wiki
        bg = im.getpixel((0, 0)); ic = im.copy(); px = ic.load()
        for y in range(ic.height):
            for x in range(ic.width):
                if px[x, y][:3] == bg[:3]: px[x, y] = (0, 0, 0, 0)
        ic = ic.crop(ic.getbbox()); lado = max(ic.size); q = Image.new('RGBA', (lado, lado)); q.paste(ic, ((lado - ic.width) // 2, (lado - ic.height) // 2))
        q.resize((64, 64), Image.LANCZOS).save(os.path.join(A, 'textures/item', n + '_icon.png'))
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
    prev = [(n, i if i.width >= 280 else (lambda c: (c.paste(i, ((280 - i.width) // 2, 0)), c)[1])(Image.new('RGBA', (280, i.height), (24, 24, 32, 255)))) for n, i in prev]
    W = sum(i.width for _, i in prev) + 20 * len(prev); H = max(i.height for _, i in prev) + 20
    sheet = Image.new('RGB', (W, H), (24, 24, 32)); x = 10
    for n, i in prev:
        sheet.paste(i, (x, H - i.height - 10)); ImageDraw.Draw(sheet).text((x + 6, 8), NOMES[n], fill=(235, 215, 255), font=f); x += i.width + 20
    out = os.path.join(RAIZ, 'docs/criaturas.png'); sheet.save(out); print('criaturas geradas ->', out)
