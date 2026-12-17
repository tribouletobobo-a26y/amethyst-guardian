# Motor das criaturas do Santuário do Geodo — mesmo método do Colosso (tools/colosso):
#   * modelo em "espaço de design" = espaço do Blockbench (frente = -Z, pés em y = 0, lado direito em x < 0);
#   * textura pintada à mão por código, face por face (UV por face), no estilo vanilla: pixels 1:1, paletas curtas,
#     luz vindo de cima, borda iluminada em cima e sombra embaixo, ruído em duas escalas;
#   * animações por poses-chave com curvas de aceleração + ruído suave, "assadas" a 24 qps;
#   * exporta .geo.json + .animation.json (GeckoLib), .png + _glowmask.png e o projeto .bbmodel do Blockbench;
#   * renderizador próprio (com rotações e animação) para as prévias.
# Convenção de rotação (graus, espaço de design): +rx leva um membro pendurado para FRENTE e inclina para TRÁS o que
# aponta para cima; -rx dobra o joelho (canela para trás). Lado direito em x<0: abrir o braço direito para fora = rz negativo.
import math, random, json, uuid, base64, io, os
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont

# ====================================================================== paletas (escuro -> claro)
def hx(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def pal(*hs): return [hx(h) for h in hs]
P = {
    'osso':    pal('4e4558', '6b6178', '887d96', 'a59bb2', 'c1b9cc', 'd9d3e2', 'ece8f2'),
    'ametista': pal('2a1a4a', '3f2a6b', '5a3d94', '7552b4', '8d6acc', 'a982e0', 'c7a5f0', 'e6ccff'),
    'ardosia': pal('17171c', '1f1f25', '28282f', '323239', '3d3d45', '4a4a53', '595963'),
    'basalto': pal('141418', '1b1b21', '23232a', '2c2c34', '36363f', '42424c', '50505b'),
    'pedra':   pal('1d1923', '28232f', '342e3c', '413a4a', '4f4759', '5e556a', '6e647b', '7f7590'),
    'calcita': pal('7f807c', '9e9f9b', 'b9bab5', 'd1d2cd', 'e0e1dc', 'eeefeb'),
    'pano':    pal('140a22', '1e1033', '2a1748', '38205e', '472a76', '58368f', '6b45a8'),
    'ouro':    pal('4a2f0c', '75501a', 'a37528', 'cf9f3c', 'ebc65e', 'fae590'),
    'quitina': pal('0d0814', '150d20', '1f132f', '2a1a40', '372353', '462e68', '583b80'),
    'ferro':   pal('2a2a30', '3d3d45', '55555e', '6e6e78', '8a8a94', 'a8a8b2'),
    'madeira': pal('22160c', '2f1f12', '3d2a19', '4d3621', '5e432a'),
    'olho':    pal('8e3fe0', 'b36bff', 'd9a6ff', 'f7ecff'),
}
def H(x, y, k): return ((x * 73856093) ^ (y * 19349663) ^ (k * 83492791)) & 1023
def rnd(x, y, k): return H(x, y, k) / 1023.0
def ramp(p, t): return p[max(0, min(len(p) - 1, int(round(t))))]
LUZ = {'up': 1.0, 'north': 0.0, 'south': -0.35, 'east': -0.45, 'west': -0.45, 'down': -1.3}

class Face:
    """tela de uma face: w x h pixels; S(x,y,cor,brilho)"""
    def __init__(self, w, h, nome, chave):
        self.w, self.h, self.nome, self.k = w, h, nome, chave
        self.p = [[None] * w for _ in range(h)]; self.g = [[0] * w for _ in range(h)]
        self.luz = LUZ[nome]; self.lado = nome not in ('up', 'down')
    def S(self, x, y, c, gl=0, a=255):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.p[y][x] = (c + (a,)) if c is not None else (0, 0, 0, 0); self.g[y][x] = gl
    def forma(self, x, y):
        """luz da forma: borda de cima clara, base escura, laterais um pouco escuras (dá volume a cada cubo)"""
        v = 0.0
        if self.lado:
            v += 0.45 * (1 - 2 * y / max(1, self.h - 1)) if self.h > 2 else 0
            if y == 0 and self.h > 2: v += 0.5
            if y == self.h - 1 and self.h > 2: v -= 0.7
            if (x == 0 or x == self.w - 1) and self.w > 2: v -= 0.25
        elif self.nome == 'up':
            if (x in (0, self.w - 1) or y in (0, self.h - 1)) and min(self.w, self.h) > 2: v += 0.35
        return v
    def ruido(self, x, y, a=1.0, b=0.8):
        return (rnd(x // 2, y // 2, self.k) - 0.5) * a + (rnd(x, y, self.k + 1) - 0.5) * b

# ====================================================================== pintores de material
def risco(f, pal_, n, escuro=0.6, comp=(3, 7), base=None):
    """rachaduras finas (passeio aleatório)"""
    rng = random.Random(f.k * 7 + 3)
    for _ in range(n):
        x, y = rng.randrange(f.w), rng.randrange(f.h)
        for _ in range(rng.randint(*comp)):
            if base is not None: f.S(x, y, ramp(pal_, base))
            x += rng.choice((-1, 0, 1)); y += rng.choice((0, 1, 1))

def pintar_osso(f, escuro=False):
    b = 3.6 - (1.0 if escuro else 0)
    for y in range(f.h):
        for x in range(f.w):
            v = b + f.luz + f.forma(x, y) + f.ruido(x, y, 1.0, 0.7)
            if f.lado and f.h >= 5 and (y in (0, f.h - 1)): v -= 0.4          # juntas nas pontas
            f.S(x, y, ramp(P['osso'], v))
    if f.w * f.h >= 16: risco(f, P['osso'], 1 + f.w * f.h // 60, base=1.2 + f.luz)

def pintar_cristal(f, ponta=False, forte=False):
    for y in range(f.h):
        for x in range(f.w):
            # duas facetas na diagonal, aresta clara no meio e borda escura: lembra o broto de ametista do jogo
            faceta = 0.9 if (x + (f.h - y) * 0.6) < f.w * 0.55 else -0.2
            v = 4.0 + faceta + f.luz * 0.5 + f.ruido(x, y, 0.8, 0.6)
            if f.w > 2 and (x == 0 or x == f.w - 1): v -= 1.1
            if ponta: v += 0.9 - 1.4 * (y / max(1, f.h))
            if x == f.w // 2 and f.w > 2 and y % 3 == 1: v += 1.0                 # veio de luz
            gl = 255 if forte else (200 if v > 5.2 else 90)
            f.S(x, y, ramp(P['ametista'], v), gl)
    if f.w * f.h >= 4:
        rng = random.Random(f.k); f.S(rng.randrange(f.w), rng.randrange(f.h), P['ametista'][7], 255)   # faísca

def pintar_pedra(f, p_, base, veios=0, colunas=False):
    for y in range(f.h):
        for x in range(f.w):
            v = base + f.luz + f.forma(x, y) + f.ruido(x, y, 1.2, 0.8)
            if colunas and f.lado: v += 0.5 if (x // 2) % 3 == 0 else (-0.4 if (x // 2) % 3 == 2 else 0)   # colunas do basalto
            if colunas and f.lado and H(x // 2, y // 3, f.k) % 9 == 0: v -= 0.8
            f.S(x, y, ramp(p_, v))
    rng = random.Random(f.k * 13)
    for _ in range(veios if f.w * f.h > 30 else 0):                              # veios de ametista que brilham
        x, y = rng.randrange(f.w), rng.randrange(f.h)
        for _ in range(rng.randint(3, 8)):
            f.S(x, y, ramp(P['ametista'], 4.5 + rng.random()), 150)
            x += rng.choice((-1, 0, 1)); y += rng.choice((-1, 1, 1))

def pintar_calcita(f):
    for y in range(f.h):
        for x in range(f.w):
            v = 3.2 + f.luz * 0.8 + f.forma(x, y) + f.ruido(x, y, 0.9, 0.7)
            if H(x, y, f.k + 9) % 11 == 0: v -= 1.6                               # pintinhas cinza
            f.S(x, y, ramp(P['calcita'], v))

def pintar_pano(f, rasgado=False, barra=True, dobras=True):
    for y in range(f.h):
        for x in range(f.w):
            v = 3.3 + f.luz * 0.8 + f.forma(x, y) * 0.8 + f.ruido(x, y, 0.6, 0.5)
            if dobras and f.lado: v += 0.55 * math.sin(2 * math.pi * x / 4 + (f.k % 3))   # dobras verticais
            f.S(x, y, ramp(P['pano'], v))
            if barra and f.lado and f.h >= 5 and y == f.h - 1 and not rasgado:
                f.S(x, y, ramp(P['calcita'], 2.4 + f.luz * 0.6 + (0.6 if x % 2 else 0)))
    if rasgado and f.lado:                                                       # barra rasgada (transparente)
        rng = random.Random(f.k)
        for x in range(f.w):
            r = rng.choice((0, 0, 1, 1, 2, 3)) if f.h > 4 else rng.choice((0, 1))
            for y in range(f.h - r, f.h): f.S(x, y, None, 0, 0)
            if r < f.h: f.S(x, f.h - r - 1, ramp(P['calcita'], 2.2 + (x % 2) * 0.6))

def pintar_quitina(f, base=3.0):
    for y in range(f.h):
        for x in range(f.w):
            v = base + f.luz + f.forma(x, y) + f.ruido(x, y, 0.7, 0.6)
            if f.lado and f.h >= 4 and y % 3 == 2: v -= 0.9                      # placas segmentadas
            if f.nome == 'up' and f.w >= 4 and x % 4 == 1 and f.h >= 4: v -= 0.6
            if (x + y) % 9 == 0 and v > 3: v += 1.2                              # brilho de verniz
            f.S(x, y, ramp(P['quitina'], v))

def pintar_ferro(f, faixas=False):
    for y in range(f.h):
        for x in range(f.w):
            v = 3 + f.luz + f.forma(x, y) * 0.6 + f.ruido(x, y, 0.5, 0.5)
            if faixas and (x + y) % 3 == 0: v -= 1.2                              # couro enrolado no cabo
            f.S(x, y, ramp(P['ferro'] if not faixas else P['madeira'], v - (0.5 if faixas else 0)))

def pintar_ouro(f):
    for y in range(f.h):
        for x in range(f.w):
            v = 3 + f.luz * 0.7 + f.forma(x, y) + f.ruido(x, y, 0.6, 0.5)
            f.S(x, y, ramp(P['ouro'], v))

PINTORES = {}
def material(nome):
    def reg(fn): PINTORES[nome] = fn; return fn
    return reg
material('osso')(lambda f: pintar_osso(f))
material('osso_escuro')(lambda f: pintar_osso(f, True))
material('cristal')(lambda f: pintar_cristal(f))
material('cristal_ponta')(lambda f: pintar_cristal(f, ponta=True))
material('cristal_forte')(lambda f: pintar_cristal(f, forte=True))
material('basalto')(lambda f: pintar_pedra(f, P['basalto'], 3.4, veios=2, colunas=True))
material('basalto_liso')(lambda f: pintar_pedra(f, P['basalto'], 3.6))
material('pedra')(lambda f: pintar_pedra(f, P['pedra'], 3.6, veios=2))
material('pedra_lisa')(lambda f: pintar_pedra(f, P['pedra'], 3.9))
material('ardosia')(lambda f: pintar_pedra(f, P['ardosia'], 3.3))
material('calcita')(pintar_calcita)
material('pano')(lambda f: pintar_pano(f))
material('pano_liso')(lambda f: pintar_pano(f, barra=False))
material('pano_rasgado')(lambda f: pintar_pano(f, rasgado=True))
material('quitina')(lambda f: pintar_quitina(f))
material('quitina_clara')(lambda f: pintar_quitina(f, 4.0))
material('ferro')(lambda f: pintar_ferro(f))
material('cabo')(lambda f: pintar_ferro(f, True))
material('ouro')(pintar_ouro)

@material('olho')
def _olho(f):
    for y in range(f.h):
        for x in range(f.w):
            borda = (x in (0, f.w - 1) or y in (0, f.h - 1)) and f.w > 2 and f.h > 2
            f.S(x, y, P['olho'][1 if borda else 3], 255)

@material('sombra')
def _sombra(f):
    for y in range(f.h):
        for x in range(f.w): f.S(x, y, hx('0c0814') if (x + y) % 4 else hx('160e24'), 40)

# ====================================================================== modelo
class Modelo:
    def __init__(self, nome, tw=128, th=128, bounds=(2, 2.5), tamanho=1.0):
        self.nome, self.TW, self.TH, self.bounds, self.S = nome, tw, th, bounds, tamanho
        self.BONES, self.B = [], {}
        self.ANIMS = {}
    def bone(self, name, parent, pivot, rot=(0, 0, 0)):
        b = dict(name=name, parent=parent, pivot=list(pivot), rot=list(rot), cubes=[]); self.BONES.append(b); self.B[name] = b; return b
    def cube(self, bn, x, y, z, w, h, d, mat, rot=None, piv=None, faces=None, only=None):
        c = dict(f=[x, y, z], s=[w, h, d], mat=mat, rot=list(rot) if rot else None,
                 piv=list(piv) if piv else [x + w / 2, y + h / 2, z + d / 2], faces=faces or {}, only=only)
        self.B[bn]['cubes'].append(c); return c
    def cristal(self, bn, cx, y, cz, w, h, rx=0, rz=0, ry=0, forte=False):
        """cristal = corpo + ponta mais fina, girados juntos a partir da base"""
        piv = (cx, y, cz); t = max(1, round(h * 0.35))
        self.cube(bn, cx - w / 2, y, cz - w / 2, w, h - t, w, 'cristal_forte' if forte else 'cristal', (rx, ry, rz), piv, only=None)
        tw_ = max(1, round(w * 0.6))
        self.cube(bn, cx - tw_ / 2, y + h - t, cz - tw_ / 2, tw_, t, tw_, 'cristal_ponta', (rx, ry, rz), piv)

    # ---------------------------------------------------------------- textura
    def pintar(self, especiais, densidade=1):
        """especiais: {nome_material: fn(Face)} só deste modelo (rostos, padrões). densidade = pixels por unidade"""
        tex = Image.new('RGBA', (self.TW, self.TH), (0, 0, 0, 0)); glow = Image.new('RGBA', (self.TW, self.TH), (0, 0, 0, 0))
        reqs = []
        def fsize(name, s):
            w, h, d = s
            a, b = {'north': (w, h), 'south': (w, h), 'east': (d, h), 'west': (d, h), 'up': (w, d), 'down': (w, d)}[name]
            return max(1, math.ceil(a * densidade - 1e-6)), max(1, math.ceil(b * densidade - 1e-6))
        for b in self.BONES:
            for c in b['cubes']:
                c['uv'] = {}
                for fn in ('north', 'south', 'east', 'west', 'up', 'down'):
                    if c['only'] and fn not in c['only']: continue
                    mat = c['faces'].get(fn, c['mat'])
                    w, h = fsize(fn, c['s']); reqs.append((h, w, len(reqs), mat, c, fn))
        x = y = row = 0
        for h, w, k, mat, c, fn in sorted(reqs, key=lambda r: (-r[0], -r[1], r[2])):
            if x + w > self.TW: x = 0; y += row; row = 0
            row = max(row, h); assert y + h <= self.TH, 'textura cheia: ' + self.nome
            f = Face(w, h, fn, k + 17 * len(self.nome)); f.d = densidade
            (especiais.get(mat) or PINTORES[mat])(f)
            for j in range(h):
                for i in range(w):
                    px = f.p[j][i] or (255, 0, 255, 255)
                    tex.putpixel((x + i, y + j), px)
                    if f.g[j][i] and px[3]: glow.putpixel((x + i, y + j), px[:3] + (min(255, f.g[j][i]),))
            c['uv'][fn] = (x, y, w, h); x += w
        self.tex, self.glow = tex, glow
        return tex, glow

    # ---------------------------------------------------------------- exportação
    def exportar(self, pasta_assets, pasta_bb):
        n, S = self.nome, self.S
        r = lambda v: round(v * S, 4)
        fl = lambda rot: [-rot[0], -rot[1], rot[2]]
        def geouv(c):
            d = {}
            for fn, (u, v, w, h) in c['uv'].items():
                if fn == 'up': d[fn] = {'uv': [u + w, v + h], 'uv_size': [-w, -h]}
                elif fn == 'down': d[fn] = {'uv': [u + w, v], 'uv_size': [-w, h]}
                else: d[fn] = {'uv': [u, v], 'uv_size': [w, h]}
            return d
        bones = []
        for b in self.BONES:
            o = {'name': b['name']}
            if b['parent']: o['parent'] = b['parent']
            o['pivot'] = [-r(b['pivot'][0]), r(b['pivot'][1]), r(b['pivot'][2])]
            if any(b['rot']): o['rotation'] = fl(b['rot'])
            cs = []
            for c in b['cubes']:
                x, y, z = c['f']; w, h, d = c['s']
                k = {'origin': [r(-(x + w)), r(y), r(z)], 'size': [r(w), r(h), r(d)]}
                if c['rot'] and any(c['rot']):
                    k['pivot'] = [-r(c['piv'][0]), r(c['piv'][1]), r(c['piv'][2])]; k['rotation'] = fl(c['rot'])
                k['uv'] = geouv(c); cs.append(k)
            if cs: o['cubes'] = cs
            bones.append(o)
        geo = {'format_version': '1.12.0', 'minecraft:geometry': [{'description': {'identifier': 'geometry.' + n,
               'texture_width': self.TW, 'texture_height': self.TH, 'visible_bounds_width': self.bounds[0],
               'visible_bounds_height': self.bounds[1], 'visible_bounds_offset': [0, self.bounds[1] / 2, 0]}, 'bones': bones}]}
        def conv(ch, v):
            if ch == 'rotation': return [-v[0], -v[1], v[2]]
            if ch == 'position': return [-v[0] * S, v[1] * S, v[2] * S]
            return list(v)
        ga = {'format_version': '1.8.0', 'animations': {}}
        for an, a in self.ANIMS.items():
            bo = {}
            for bn, chs in a['bones'].items():
                bo[bn] = {ch: {str(t): {'vector': [round(x, 3) for x in conv(ch, v)], 'easing': 'linear'} for t, v in keys} for ch, keys in chs.items()}
            d = {'animation_length': a['length'], 'bones': bo}
            if a['loop']: d['loop'] = True
            ga['animations']['animation.%s.%s' % (n, an)] = d
        for sub in ('geckolib/models/entity', 'geckolib/animations/entity', 'textures/entity'): os.makedirs(os.path.join(pasta_assets, sub), exist_ok=True)
        json.dump(geo, open(os.path.join(pasta_assets, 'geckolib/models/entity', n + '.geo.json'), 'w'), indent=1)
        json.dump(ga, open(os.path.join(pasta_assets, 'geckolib/animations/entity', n + '.animation.json'), 'w'), indent=1)
        self.tex.save(os.path.join(pasta_assets, 'textures/entity', n + '.png'))
        self.glow.save(os.path.join(pasta_assets, 'textures/entity', n + '_glowmask.png'))
        # ---- projeto do Blockbench (.bbmodel), editável: ossos, cubos, textura embutida e todas as animações
        U = lambda: str(uuid.uuid4())
        buf = io.BytesIO(); self.tex.save(buf, 'PNG'); b64 = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
        elements, groups = [], {}
        for b in self.BONES:
            groups[b['name']] = dict(name=b['name'], origin=[r(v) for v in b['pivot']], rotation=b['rot'], color=3, uuid=U(), export=True,
                                     isOpen=True, visibility=True, locked=False, autouv=0, children=[])
        for b in self.BONES:
            g = groups[b['name']]
            for i, c in enumerate(b['cubes']):
                x, y, z = c['f']; w, h, d = c['s']; eu = U(); faces = {}
                for fn in ('north', 'east', 'south', 'west', 'up', 'down'):
                    if fn in c['uv']:
                        u, v, fw, fh = c['uv'][fn]; faces[fn] = {'uv': [u, v, u + fw, v + fh], 'texture': 0}
                    else: faces[fn] = {'uv': [0, 0, 0, 0], 'texture': None}
                e = {'name': '%s_%d' % (b['name'], i), 'box_uv': False, 'rescale': False, 'locked': False, 'light_emission': 0,
                     'render_order': 'default', 'allow_mirror_modeling': True, 'from': [r(x), r(y), r(z)], 'to': [r(x + w), r(y + h), r(z + d)],
                     'autouv': 0, 'color': i % 8, 'origin': [r(p) for p in c['piv']], 'faces': faces, 'type': 'cube', 'uuid': eu}
                if c['rot'] and any(c['rot']): e['rotation'] = c['rot']
                elements.append(e); g['children'].append(eu)
        def arvore(name):
            g = groups[name]; filhos = [arvore(b['name']) for b in self.BONES if b['parent'] == name]
            o = {k: v for k, v in g.items() if k != 'children'}; o['children'] = g['children'] + filhos; return o
        outliner = [arvore(b['name']) for b in self.BONES if not b['parent']]
        anims = []
        for an, a in self.ANIMS.items():
            ans = {}
            for bn, chs in a['bones'].items():
                kfs = []
                for ch, keys in chs.items():
                    for t, v in keys:
                        cv = conv(ch, v)
                        kfs.append(dict(channel=ch, data_points=[dict(x=round(cv[0], 3), y=round(cv[1], 3), z=round(cv[2], 3))], uuid=U(), time=t, color=-1, interpolation='linear'))
                ans[groups[bn]['uuid']] = dict(name=bn, type='bone', keyframes=kfs)
            anims.append(dict(uuid=U(), name='animation.%s.%s' % (n, an), loop='loop' if a['loop'] else ('hold' if an == 'death' else 'once'), override=False,
                              length=a['length'], snapping=24, selected=False, anim_time_update='', blend_weight='', start_delay='', loop_delay='', animators=ans))
        bb = dict(meta=dict(format_version='4.10', model_format='bedrock', box_uv=False), name=n, model_identifier=n,
                  visible_box=[self.bounds[0], self.bounds[1], 0], variable_placeholders='', bedrock_animation_mode='entity', timeline_setups=[],
                  unhandled_root_fields={}, resolution=dict(width=self.TW, height=self.TH), elements=elements, outliner=outliner,
                  textures=[dict(path=n + '.png', name=n + '.png', folder='', namespace='', id='0', width=self.TW, height=self.TH, uv_width=self.TW,
                                 uv_height=self.TH, particle=False, use_as_default=True, layers_enabled=False, sync_to_project='', render_mode='default',
                                 render_sides='auto', frame_time=1, frame_order_type='loop', frame_order='', frame_interpolate=False, visible=True,
                                 internal=True, saved=True, uuid=U(), source=b64)],
                  animations=anims)
        os.makedirs(pasta_bb, exist_ok=True)
        json.dump(bb, open(os.path.join(pasta_bb, n + '.bbmodel'), 'w'))
        return len(elements)

    # ---------------------------------------------------------------- renderizador (prévia)
    def render(self, anim=None, t=0.0, yaw=30, pitch=12, size=(420, 460), scale=9, center=None, bg=(26, 22, 36)):
        TEX = np.array(self.tex).astype(float); GLOW = np.array(self.glow).astype(float)
        center = center or (0, self.bounds[1] * 8, 0)
        W, Hh = size; ss = 2; W *= ss; Hh *= ss; scale *= ss
        img = np.zeros((Hh, W, 3)) + bg; zb = np.full((Hh, W), -1e9); em = np.zeros((Hh, W, 3))
        V = R(pitch, 0, 0) @ R(0, 180 + yaw, 0)
        L = np.array([0.35, 0.8, 0.5]); L /= np.linalg.norm(L)
        for pts, fn, (u, v, uw, vh) in self.quads(anim, t):
            Pp = (pts - np.array(center)) @ V.T
            sx = W / 2 + Pp[:, 0] * scale; sy = Hh / 2 - Pp[:, 1] * scale; sz = Pp[:, 2]
            nrm = np.cross(Pp[1] - Pp[0], Pp[3] - Pp[0]); ln = np.linalg.norm(nrm)
            if ln < 1e-9: continue
            shade = 0.62 + 0.42 * abs(np.dot(nrm / ln, L))
            uvs = np.array([(u, v), (u + uw, v), (u + uw, v + vh), (u, v + vh)], float)
            for tri in ((0, 1, 2), (0, 2, 3)):
                xs, ys, zs = sx[list(tri)], sy[list(tri)], sz[list(tri)]; q = uvs[list(tri)]
                x0, x1 = max(0, int(xs.min())), min(W - 1, int(xs.max()) + 1); y0, y1 = max(0, int(ys.min())), min(Hh - 1, int(ys.max()) + 1)
                if x1 < x0 or y1 < y0: continue
                gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
                den = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
                if abs(den) < 1e-6: continue
                a = ((ys[1] - ys[2]) * (gx - xs[2]) + (xs[2] - xs[1]) * (gy - ys[2])) / den
                b = ((ys[2] - ys[0]) * (gx - xs[2]) + (xs[0] - xs[2]) * (gy - ys[2])) / den
                c = 1 - a - b; ins = (a >= -1e-4) & (b >= -1e-4) & (c >= -1e-4)
                if not ins.any(): continue
                z = a * zs[0] + b * zs[1] + c * zs[2]
                tu = np.clip((a * q[0, 0] + b * q[1, 0] + c * q[2, 0]).astype(int), u, u + uw - 1)
                tv = np.clip((a * q[0, 1] + b * q[1, 1] + c * q[2, 1]).astype(int), v, v + vh - 1)
                col = TEX[tv, tu]; reg = zb[y0:y1 + 1, x0:x1 + 1]
                m = ins & (col[..., 3] > 10) & (z > reg)
                reg[m] = z[m]
                gl = GLOW[tv, tu]; ga = gl[..., 3:] / 255
                lit = col[..., :3] * shade * (1 - ga) + col[..., :3] * ga
                img[y0:y1 + 1, x0:x1 + 1][m] = lit[m]
                em[y0:y1 + 1, x0:x1 + 1][m] = (gl[..., :3] * ga)[m]
        bloom = np.array(Image.fromarray(em.astype(np.uint8)).filter(ImageFilter.GaussianBlur(6 * ss))).astype(float)
        img = 255 - (255 - np.clip(img, 0, 255)) * (255 - bloom * 0.55) / 255
        return Image.fromarray(img.astype(np.uint8)).resize(size, Image.LANCZOS)

    def quads(self, anim, t):
        mats = {}; out = []
        for b in self.BONES:
            ch = self.ANIMS[anim]['bones'].get(b['name'], {}) if anim else {}
            rot = np.array(b['rot'], float); pos = np.zeros(3); sc = np.ones(3)
            if 'rotation' in ch: rot = rot + sample(ch['rotation'], t)
            if 'position' in ch: pos = sample(ch['position'], t)
            if 'scale' in ch: sc = sample(ch['scale'], t)
            p = np.array(b['pivot'], float)
            m = M(p + pos) @ M(A=R(*rot)) @ M(A=np.diag(sc)) @ M(-p)
            if b['parent']: m = mats[b['parent']] @ m
            mats[b['name']] = m
            for c in b['cubes']:
                (x, y, z), (w, h, d) = c['f'], c['s']; X, Y, Z = x + w, y + h, z + d
                F = {'north': [(X, Y, z), (x, Y, z), (x, y, z), (X, y, z)], 'south': [(x, Y, Z), (X, Y, Z), (X, y, Z), (x, y, Z)],
                     'east': [(X, Y, Z), (X, Y, z), (X, y, z), (X, y, Z)], 'west': [(x, Y, z), (x, Y, Z), (x, y, Z), (x, y, z)],
                     'up': [(x, Y, z), (X, Y, z), (X, Y, Z), (x, Y, Z)], 'down': [(x, y, Z), (X, y, Z), (X, y, z), (x, y, z)]}
                cm = m
                if c['rot']:
                    q = np.array(c['piv']); cm = m @ M(q) @ M(A=R(*c['rot'])) @ M(-q)
                for fn, vs in F.items():
                    if fn not in c['uv']: continue
                    pts = np.array([(cm @ [*v, 1])[:3] for v in vs])
                    out.append((pts, fn, c['uv'][fn]))
        return out

def R(rx, ry, rz):
    a, b, c = np.radians([rx, ry, rz])
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Z @ Y @ X
def M(T=None, A=None):
    m = np.eye(4)
    if A is not None: m[:3, :3] = A
    if T is not None: m[:3, 3] = T
    return m
def sample(keys, t):
    if t <= keys[0][0]: return np.array(keys[0][1], float)
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1: f = (t - t0) / (t1 - t0 or 1); return np.array(v0, float) * (1 - f) + np.array(v1, float) * f
    return np.array(keys[-1][1], float)

# ====================================================================== animação (poses-chave, ruído, assar)
FPS = 24
def _back(t, s=1.70158): return 1 + (s + 1) * (t - 1) ** 3 + s * (t - 1) ** 2
EASE = {'lin': lambda t: t, 'in': lambda t: t ** 3, 'out': lambda t: 1 - (1 - t) ** 3,
        'io': lambda t: 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2, 'sine': lambda t: -(math.cos(math.pi * t) - 1) / 2,
        'backout': lambda t: _back(t), 'backin': lambda t: 2.70158 * t ** 3 - 1.70158 * t * t,
        'expoout': lambda t: 1 if t == 1 else 1 - 2 ** (-10 * t), 'expoin': lambda t: 0 if t == 0 else 2 ** (10 * t - 10),
        'elastic': lambda t: 0 if t == 0 else 1 if t == 1 else 2 ** (-10 * t) * math.sin((t * 10 - .75) * (2 * math.pi / 3)) + 1}

class Anim:
    def __init__(self, modelo, name, length, loop):
        self.m, self.name, self.length, self.loop = modelo, name, length, loop
        self.layers = {}; modelo._anims_obj = getattr(modelo, '_anims_obj', {}); modelo._anims_obj[name] = self
    def add(self, bone, ch, fn):
        assert bone in self.m.B, bone
        self.layers.setdefault((bone, ch), []).append(fn)
    def value(self, bone, ch, t):
        v = [0.0, 0.0, 0.0]
        for fn in self.layers.get((bone, ch), []):
            d = fn(t); v = [v[i] + d[i] for i in range(3)]
        return v
    def wt(self, t): return t % self.length if self.loop else min(max(t, 0.0), self.length)
    def K(self, bone, ch, keys):
        """poses-chave [(tempo, (x,y,z), curva)]; a curva vale para o trecho que TERMINA naquela pose"""
        ks = [(t, list(v), e) for t, v, *rest in keys for e in [rest[0] if rest else 'io']]
        if self.loop and ks[-1][0] < self.length: ks.append((self.length, ks[0][1], ks[0][2]))
        def fn(t, ks=ks):
            t = self.wt(t)
            if t <= ks[0][0]: return ks[0][1]
            for (t0, v0, _), (t1, v1, e) in zip(ks, ks[1:]):
                if t <= t1:
                    f = EASE[e]((t - t0) / (t1 - t0) if t1 > t0 else 1.0)
                    return [v0[i] + (v1[i] - v0[i]) * f for i in range(3)]
            return ks[-1][1]
        self.add(bone, ch, fn)
    def sym(self, bone, ch, keys, sufixos=('_r', '_l')):
        """mesma pose nos dois lados (o esquerdo espelhado)"""
        self.K(bone + sufixos[0], ch, keys)
        if ch == 'position': self.K(bone + sufixos[1], ch, [(t, (-v[0], v[1], v[2]), *r) for t, v, *r in keys])
        else: self.K(bone + sufixos[1], ch, [(t, (v[0], -v[1], -v[2]), *r) for t, v, *r in keys])
    def onda(self, bone, ch, amp, ciclos=1, fase=0.0):
        """seno em ciclos inteiros (emenda sem salto no loop)"""
        def fn(t):
            w = 2 * math.pi * ciclos / self.length
            return [a * math.sin(w * self.wt(t) + fase) for a in amp]
        self.add(bone, ch, fn)
    def ruido(self, bone, ch, amp, vel=1.0, seed=0):
        rng = random.Random(hash((self.name, bone, ch, seed)) & 0xffffffff); comps = []
        for ax in range(3):
            if not amp[ax]: continue
            for k in range(3):
                cyc = max(1, round(vel * self.length * (1 + k * 1.37))) if self.loop else vel * (1 + k * 1.37)
                comps.append((ax, amp[ax] / (k + 1.6), cyc, rng.random() * 6.283))
        def fn(t):
            v = [0.0, 0.0, 0.0]; tt = self.wt(t)
            for ax, am, cyc, ph in comps:
                w = cyc / self.length if self.loop else cyc
                v[ax] += am * math.sin(2 * math.pi * w * tt + ph)
            return v
        self.add(bone, ch, fn)
    def mola(self, bone, ch, eixo, fonte, ganho, k=80.0, amort=8.0, limite=40.0):
        """parte solta (capa, mandíbula, cristais): segue a VELOCIDADE de fonte(t) com atraso e balanço"""
        dt = 1 / 240; n = int(round(self.length / dt)); voltas = 3 if self.loop else 1
        x = v = 0.0; prev = fonte(0.0); out = []
        for Lp in range(voltas):
            out = []
            for i in range(n + 1):
                t = i * dt; cur = fonte(t); vel = (cur - prev) / dt if (i or Lp) else 0.0; prev = cur
                alvo = max(-limite, min(limite, ganho * vel)); acc = k * (alvo - x) - amort * v
                v += acc * dt; x += v * dt; out.append(x)
        def fn(t, out=out):
            i = min(len(out) - 1, int(round(self.wt(t) / dt))); r = [0.0, 0.0, 0.0]; r[eixo] = out[i]; return r
        self.add(bone, ch, fn)

def _decimar(keys, tol):
    if len(keys) <= 2: return keys
    out = [keys[0]]; i = 0
    while i < len(keys) - 1:
        j = i + 1
        while j + 1 < len(keys):
            (t0, v0), (t1, v1) = keys[i], keys[j + 1]; ok = True
            for k in range(i + 1, j + 1):
                tk, vk = keys[k]; f = (tk - t0) / (t1 - t0)
                if any(abs(v0[c] + (v1[c] - v0[c]) * f - vk[c]) > tol for c in range(3)): ok = False; break
            if not ok: break
            j += 1
        out.append(keys[j]); i = j
    return out

def assar(modelo):
    for name, a in modelo._anims_obj.items():
        n = max(2, int(round(a.length * FPS))); bones = {}
        for (bone, ch) in a.layers:
            keys = []
            for i in range(n + 1):
                t = a.length * i / n; v = a.value(bone, ch, t)
                if ch == 'scale': v = [1 + x for x in v]
                keys.append((round(t, 4), [round(x, 3) for x in v]))
            keys = _decimar(keys, 0.004 if ch == 'scale' else 0.04 if ch == 'position' else 0.35)
            base = 1 if ch == 'scale' else 0
            if all(abs(x - base) < 1e-3 for _, v in keys for x in v): continue
            bones.setdefault(bone, {})[ch] = keys
        modelo.ANIMS[name] = dict(length=a.length, loop=a.loop, bones=bones)
