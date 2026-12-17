# Prévia isométrica "com texturas" das salas do santuário (paredes da frente cortadas).
# Blocos do mod usam as texturas reais; blocos vanilla usam uma textura simples gerada pela cor.
# uso: python3 tools/santuario/preview_texturas.py <saida.png>
import os, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from preview import read, COL

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
EST = os.path.join(RAIZ, 'src/main/resources/data/amethystguardian/structure/geode_sanctuary')
TEX = os.path.join(RAIZ, 'src/main/resources/assets/amethystguardian/textures/block')
FONTE = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
S = 22

MOD_TEX = {'amethyst_bricks': 'amethyst_bricks', 'amethyst_brick_stairs': 'amethyst_bricks', 'amethyst_brick_slab': 'amethyst_bricks',
           'polished_amethyst': 'polished_amethyst', 'chiseled_amethyst': 'chiseled_amethyst', 'geode_amethyst': 'geode_amethyst',
           'amethyst_pillar': 'amethyst_crystal_block', 'amethyst_tiles': 'amethyst_tiles', 'cracked_amethyst_bricks': 'cracked_amethyst_bricks',
           'polished_amethyst_pillar': 'polished_amethyst_pillar', 'crystal_lamp': 'crystal_lamp', 'amethyst_bookshelf': 'amethyst_bookshelf', 'amethyst_altar': 'amethyst_panel', 'amethyst_throne': 'amethyst_cushion'}
EXTRA = {'deepslate_tiles': (62, 62, 70), 'cracked_deepslate_tiles': (52, 52, 58), 'polished_deepslate': (84, 84, 92),
         'tuff': (100, 100, 92), 'stone_bricks': (110, 110, 110)}
_cache = {}

def textura(nome):
    if nome in _cache: return _cache[nome]
    if nome in MOD_TEX and os.path.exists(os.path.join(TEX, MOD_TEX[nome] + '.png')):
        t = Image.open(os.path.join(TEX, MOD_TEX[nome] + '.png')).convert('RGBA').crop((0, 0, 16, 16))
    else:
        c = EXTRA.get(nome) or COL.get(nome, (120, 120, 120)); rng = random.Random(nome)
        t = Image.new('RGBA', (16, 16))
        for y in range(16):
            for x in range(16):
                k = 1 + rng.uniform(-0.12, 0.12)
                if 'tiles' in nome or 'bricks' in nome or 'bookshelf' in nome:
                    if y % 8 == 7 or (x + (4 if y // 8 % 2 else 0)) % 8 == 0: k *= 0.72
                if 'bookshelf' in nome and 2 < y % 8 < 7: k *= rng.choice([0.6, 1.2, 0.8, 1.3])
                t.putpixel((x, y), tuple(max(0, min(255, int(v * k))) for v in c) + (255,))
    _cache[nome] = t; return t

def forma(nome, props):
    """(x0, y0, z0, x1, y1, z1) do bloco dentro da célula"""
    if 'stairs' in nome:
        f = props.get('facing', 'north'); alto = {'north': (0, .5, 0, 1, 1, .5), 'south': (0, .5, .5, 1, 1, 1), 'west': (0, .5, 0, .5, 1, 1), 'east': (.5, .5, 0, 1, 1, 1)}[f]
        return [(0, 0, 0, 1, .5, 1), alto]
    if nome.endswith('carpet'): return (0, 0, 0, 1, .07, 1)
    if 'slab' in nome: return (0, .5, 0, 1, 1, 1) if props.get('type') == 'top' else (0, 0, 0, 1, 1, 1) if props.get('type') == 'double' else (0, 0, 0, 1, .5, 1)
    if 'candle_cake' in nome: return (.1, 0, .1, .9, .55, .9)
    if 'candle' in nome: return (.35, 0, .35, .65, .45, .65)
    if 'lantern' in nome: return (.3, 0, .3, .7, .6, .7)
    if nome == 'chain': return (.44, 0, .44, .56, 1, .56)
    if 'skull' in nome: return (.25, 0, .25, .75, .5, .75)
    if 'pot' in nome or 'cauldron' in nome: return (.1, 0, .1, .9, .9, .9)
    if 'amethyst_cluster' in nome or 'bud' in nome: return (.25, 0, .25, .75, .7, .75)
    if nome in ('azalea', 'flowering_azalea', 'brewing_stand', 'spore_blossom', 'cobweb'): return (.15, 0, .15, .85, .85, .85)
    if nome == 'iron_bars': return (.4, 0, .4, .6, 1, .6)
    if nome.endswith('_wall'): return (.25, 0, .25, .75, 1, .75)
    if nome == 'water': return (0, 0, 0, 1, .88, 1)
    return (0, 0, 0, 1, 1, 1)

def face(img, tex, o, a, b, luz):
    """desenha a textura no paralelogramo o + u*a + v*b (u, v de 0 a 1)"""
    xs = [o[0], o[0] + a[0], o[0] + b[0], o[0] + a[0] + b[0]]; ys = [o[1], o[1] + a[1], o[1] + b[1], o[1] + a[1] + b[1]]
    x0, y0, x1, y1 = int(min(xs)) - 1, int(min(ys)) - 1, int(max(xs)) + 2, int(max(ys)) + 2
    det = a[0] * b[1] - a[1] * b[0]
    if abs(det) < 1e-6: return
    # inversa: (u, v) = M^-1 * (X - o); em texels (x16)
    ia, ib, ic, id_ = b[1] / det, -b[0] / det, -a[1] / det, a[0] / det
    ox, oy = o[0] - x0, o[1] - y0
    coef = (16 * ia, 16 * ib, -16 * (ia * ox + ib * oy), 16 * ic, 16 * id_, -16 * (ic * ox + id_ * oy))
    t = tex if luz == 1 else ImageEnhance.Brightness(tex).enhance(luz)
    f = t.transform((x1 - x0, y1 - y0), Image.AFFINE, coef, resample=Image.NEAREST)
    img.alpha_composite(f, (x0, y0))

def render(n, titulo):
    t = read(os.path.join(EST, n + '.nbt')); sx, sy, sz = t['size']; pal = t['palette']
    cut = min(sy - 1, 10 if n.startswith('room') else 22 if n.startswith(('stairs', 'spiral')) else sy - 1)
    W = int((sx + sz) * S * 0.87) + 60; H = int((sx + sz) * S * 0.5 + cut * S) + 90
    im = Image.new('RGBA', (W, H), (24, 24, 32, 255))
    def P(x, y, z): return (W / 2 + (x - z) * S * 0.87, 70 + (x + z) * S * 0.5 - y * S + cut * S)
    def V(dx, dy, dz): p0 = P(0, 0, 0); p1 = P(dx, dy, dz); return (p1[0] - p0[0], p1[1] - p0[1])
    bl = sorted(t['blocks'], key=lambda b: (b['pos'][0] + b['pos'][2], b['pos'][1]))
    for b in bl:
        x, y, z = b['pos']; st = pal[b['state']]; nome = st['Name'].split(':')[1]; props = st.get('Properties', {})
        if nome in ('air', 'jigsaw', 'structure_void') or y >= cut: continue
        if y > 0 and (x == sx - 1 or z == sz - 1): continue
        if y >= sy - 2 and (x >= sx - 2 or z >= sz - 2): continue
        tex = textura(nome); caixas = forma(nome, props)
        for (a0, b0, c0, a1, b1, c1) in (caixas if isinstance(caixas, list) else [caixas]):
            X0, Y0, Z0, X1, Y1, Z1 = x + a0, y + b0, z + c0, x + a1, y + b1, z + c1
            brilho = 1.25 if any(k in nome for k in ('lantern', 'brazier', 'candle')) else 1
        # face esquerda (z+), face direita (x+), topo
            o = P(X0, Y1, Z1); face(im, tex, o, V(X1 - X0, 0, 0), V(0, -(Y1 - Y0), 0), 0.72 * brilho)
            o = P(X1, Y1, Z1); face(im, tex, o, V(0, 0, -(Z1 - Z0)), V(0, -(Y1 - Y0), 0), 0.88 * brilho)
            o = P(X0, Y1, Z0); face(im, tex, o, V(X1 - X0, 0, 0), V(0, 0, Z1 - Z0), 1.0 * brilho)
    dr = ImageDraw.Draw(im); fp = ImageFont.truetype(FONTE, 13)
    for e in t['entities']:
        x, y, z = e['pos']; px, py = P(x, y + 1, z); nm = e['nbt']['id'].split(':')[1]
        cor, txt = {'amethyst_colossus': ((255, 90, 90), 'Colosso'), 'vex': ((130, 205, 255), 'Espírito'), 'amethyst_skeleton': ((240, 240, 250), 'Esqueleto'),
                    'geode_golem': ((255, 175, 70), 'Golem'), 'crystal_spider': ((215, 120, 255), 'Aranha'), 'phantom_sentinel': ((100, 255, 210), 'Sentinela')}.get(nm, ((90, 255, 160), nm))
        r = 9 if 'colossus' in nm else 6
        dr.ellipse((px - r, py - r, px + r, py + r), fill=cor, outline=(0, 0, 0)); dr.text((px + r + 3, py - 8), txt, fill=cor, font=fp, stroke_width=2, stroke_fill=(0, 0, 0))
    dr.text((16, 14), titulo, fill=(235, 215, 255), font=ImageFont.truetype(FONTE, 24))
    return im

SALAS = [('room_archive_a', 'Biblioteca'), ('room_chapel_a', 'Capela'), ('room_dining_a', 'Refeitório'),
         ('room_cage_b', 'Prisão'), ('room_alchemy_b', 'Laboratório'), ('room_treasury_b', 'Tesouraria'),
         ('room_crypt_c', 'Cripta'), ('room_garden_a', 'Jardim de Cristal'), ('vestibule', 'Vestíbulo'),
         ('corridor_a', 'Corredor'), ('path_1', 'Caminho principal'), ('junction_a', 'Encruzilhada')]

if __name__ == '__main__':
    ims = [render(n, t) for n, t in SALAS]
    col = 3; cw = max(i.width for i in ims); linhas = [ims[k:k + col] for k in range(0, len(ims), col)]
    H = sum(max(i.height for i in l) for l in linhas) + 70
    sheet = Image.new('RGBA', (cw * col, H), (24, 24, 32, 255)); dr = ImageDraw.Draw(sheet)
    dr.text((20, 18), 'Santuário do Geodo 1.8.5 — decoração nova das salas e corredores (paredes da frente cortadas)', fill=(255, 255, 255), font=ImageFont.truetype(FONTE, 30))
    y = 70
    for l in linhas:
        for k, i in enumerate(l): sheet.paste(i, (k * cw + (cw - i.width) // 2, y))
        y += max(i.height for i in l)
    sheet.convert('RGB').save(sys.argv[1])
    for (n, tt), i in zip(SALAS, ims): i.convert('RGB').save(os.path.join(os.path.dirname(sys.argv[1]), 'sala_%s.png' % n))
