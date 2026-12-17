# Blocos de decoração da 1.8.5: ladrilhos, tijolos rachados, muro, pilar polido, lâmpada de cristal e estante de ametista.
# As texturas novas usam as CORES das texturas que o autor desenhou (tijolos, polida, entalhada), para combinar com elas.
# Rodado por tools/blocos/gerar.py (depois dos blocos da 1.7.7).
import os, json, random
from PIL import Image

def gerar_novos(g):
    A, D, NS, wj = g.A, g.D, g.NS, g.wj
    T = lambda n: Image.open(os.path.join(A, 'textures/block', n + '.png')).convert('RGBA')
    tij, pol, ent = T('amethyst_bricks'), T('polished_amethyst'), T('chiseled_amethyst')
    # paleta tirada da arte do autor (escuro -> claro)
    cores = sorted({tij.getpixel((x, y)) for x in range(16) for y in range(16)} | {pol.getpixel((x, y)) for x in range(16) for y in range(16)},
                   key=lambda c: c[0] * 0.3 + c[1] * 0.59 + c[2] * 0.11)
    def tom(t):                                                    # t de 0 (escuro) a 1 (claro)
        return cores[max(0, min(len(cores) - 1, int(round(t * (len(cores) - 1)))))]
    def salvar(nome, im):
        im.save(os.path.join(A, 'textures/block', nome + '.png')); return im

    # ---- ladrilhos: 4 placas 8x8 com chanfro (luz em cima/esquerda)
    im = Image.new('RGBA', (16, 16)); r = random.Random(1)
    for y in range(16):
        for x in range(16):
            lx, ly = x % 8, y % 8
            if lx == 7 or ly == 7: t = 0.08
            elif lx == 0 or ly == 0: t = 0.85
            elif lx == 6 or ly == 6: t = 0.35
            else: t = 0.55 + r.uniform(-0.08, 0.08) + (0.1 if (x // 8 + y // 8) % 2 else 0)
            im.putpixel((x, y), tom(t))
    salvar('amethyst_tiles', im)
    # ---- tijolos rachados: a textura do autor com rachaduras escuras
    im = tij.copy(); r = random.Random(7)
    for (x, y, n) in ((3, 1, 6), (11, 6, 7), (6, 10, 6), (13, 12, 4)):
        for _ in range(n):
            im.putpixel((x % 16, y % 16), tom(0.0)); x += r.choice((-1, 0, 1)); y += 1
    salvar('cracked_amethyst_bricks', im)
    # ---- pilar polido: lateral com caneluras verticais, topo com anéis
    lado = Image.new('RGBA', (16, 16)); r = random.Random(3)
    for y in range(16):
        for x in range(16):
            if x in (0, 15): t = 0.15
            elif x % 4 == 0: t = 0.3
            elif x % 4 == 1: t = 0.85
            else: t = 0.6 + r.uniform(-0.06, 0.06)
            if y in (0, 1, 14, 15): t = 0.2 if y in (0, 15) else 0.9          # aros em cima e embaixo
            lado.putpixel((x, y), tom(t))
    salvar('polished_amethyst_pillar', lado)
    topo = Image.new('RGBA', (16, 16))
    for y in range(16):
        for x in range(16):
            d = max(abs(x - 7.5), abs(y - 7.5))
            t = 0.15 if d > 7 else 0.9 if d > 6 else 0.5 if d > 4 else 0.75 if d > 2 else 0.35
            topo.putpixel((x, y), tom(t))
    salvar('polished_amethyst_pillar_top', topo)
    # ---- lâmpada de cristal: moldura polida + cristal aceso no centro
    im = pol.copy(); r = random.Random(5)
    for y in range(3, 13):
        for x in range(3, 13):
            d = abs(x - 7.5) + abs(y - 7.5)
            if d < 6.5:
                c = (255, 236, 255, 255) if d < 1.6 else (238, 196, 255, 255) if d < 3.2 else (206, 150, 255, 255) if d < 5 else (165, 105, 235, 255)
                im.putpixel((x, y), c)
    for (x, y) in ((6, 4), (9, 5), (5, 9), (10, 10)): im.putpixel((x, y), (255, 250, 255, 255))
    salvar('crystal_lamp', im)
    # ---- estante de ametista: livros lilás/brancos/roxos numa estante de ametista polida
    lado = Image.new('RGBA', (16, 16)); r = random.Random(11)
    capas = [(120, 64, 190, 255), (170, 110, 230, 255), (222, 210, 236, 255), (82, 44, 140, 255), (200, 160, 245, 255), (60, 52, 74, 255)]
    for y in range(16):
        for x in range(16):
            if y in (0, 15) or y in (7, 8) or x in (0, 15): lado.putpixel((x, y), tom(0.75 if y in (0, 8) else 0.25)); continue
            lado.putpixel((x, y), tom(0.05))
    for prat in ((1, 6), (9, 14)):
        x = 1
        while x < 15:
            w = r.choice((1, 2, 2)); h = r.randint(4, 6); c = r.choice(capas)
            for dx in range(w):
                for y in range(prat[1] - h + 1, prat[1] + 1):
                    if x + dx < 15:
                        k = 1.15 if y == prat[1] - h + 1 else (0.85 if dx == w - 1 else 1)
                        lado.putpixel((x + dx, y), tuple(min(255, int(v * k)) for v in c[:3]) + (255,))
            x += w + (1 if r.random() < 0.2 else 0)
    salvar('amethyst_bookshelf', lado)

    # ---- blockstates, modelos, itens, saque, receitas
    def cubo(nome, tex=None):
        wj(A, f'blockstates/{nome}.json', {'variants': {'': {'model': f'{NS}:block/{nome}'}}})
        wj(A, f'models/block/{nome}.json', {'parent': 'minecraft:block/cube_all', 'textures': {'all': f'{NS}:block/{tex or nome}'}})
        g.modelo_item(nome); g.drop(nome)
    for n in ('amethyst_tiles', 'cracked_amethyst_bricks', 'crystal_lamp'): cubo(n)
    wj(A, 'blockstates/amethyst_bookshelf.json', {'variants': {'': {'model': f'{NS}:block/amethyst_bookshelf'}}})
    wj(A, 'models/block/amethyst_bookshelf.json', {'parent': 'minecraft:block/cube_column',
       'textures': {'end': f'{NS}:block/polished_amethyst', 'side': f'{NS}:block/amethyst_bookshelf'}})
    g.modelo_item('amethyst_bookshelf'); g.drop('amethyst_bookshelf')
    # pilar com eixo (como toras)
    n = 'polished_amethyst_pillar'
    wj(A, f'models/block/{n}.json', {'parent': 'minecraft:block/cube_column', 'textures': {'end': f'{NS}:block/{n}_top', 'side': f'{NS}:block/{n}'}})
    wj(A, f'models/block/{n}_horizontal.json', {'parent': 'minecraft:block/cube_column_horizontal', 'textures': {'end': f'{NS}:block/{n}_top', 'side': f'{NS}:block/{n}'}})
    wj(A, f'blockstates/{n}.json', {'variants': {'axis=y': {'model': f'{NS}:block/{n}'},
        'axis=z': {'model': f'{NS}:block/{n}_horizontal', 'x': 90}, 'axis=x': {'model': f'{NS}:block/{n}_horizontal', 'x': 90, 'y': 90}}})
    g.modelo_item(n); g.drop(n)
    # muro de tijolos de ametista (mesmo esquema multipart dos muros vanilla)
    w = 'amethyst_brick_wall'; tw = {'wall': f'{NS}:block/amethyst_bricks'}
    wj(A, f'models/block/{w}_post.json', {'parent': 'minecraft:block/template_wall_post', 'textures': tw})
    wj(A, f'models/block/{w}_side.json', {'parent': 'minecraft:block/template_wall_side', 'textures': tw})
    wj(A, f'models/block/{w}_side_tall.json', {'parent': 'minecraft:block/template_wall_side_tall', 'textures': tw})
    wj(A, f'models/block/{w}_inventory.json', {'parent': 'minecraft:block/wall_inventory', 'textures': tw})
    mp = [{'when': {'up': 'true'}, 'apply': {'model': f'{NS}:block/{w}_post'}}]
    for lado_, rot in (('north', 0), ('east', 90), ('south', 180), ('west', 270)):
        for alt, suf in (('low', '_side'), ('tall', '_side_tall')):
            ap = {'model': f'{NS}:block/{w}{suf}', 'uvlock': True}
            if rot: ap['y'] = rot
            mp.append({'when': {lado_: alt}, 'apply': ap})
    wj(A, f'blockstates/{w}.json', {'multipart': mp})
    g.modelo_item(w, f'{NS}:block/{w}_inventory'); g.drop(w)
    g.receita('amethyst_tiles', ['PP', 'PP'], {'P': f'{NS}:polished_amethyst'}, 4)
    g.receita('polished_amethyst_pillar', ['P', 'P'], {'P': f'{NS}:polished_amethyst'}, 2)
    g.receita('amethyst_brick_wall', ['TTT', 'TTT'], {'T': f'{NS}:amethyst_bricks'}, 6)
    g.receita('crystal_lamp', [' A ', 'APA', ' A '], {'A': 'minecraft:amethyst_shard', 'P': f'{NS}:polished_amethyst'}, 2)
    g.receita('amethyst_bookshelf', ['PPP', 'BBB', 'PPP'], {'P': f'{NS}:polished_amethyst', 'B': 'minecraft:book'}, 1)
    wj(D, 'recipe/cracked_amethyst_bricks.json', {'type': 'minecraft:smelting', 'category': 'blocks', 'ingredient': f'{NS}:amethyst_bricks',
       'result': {'id': f'{NS}:cracked_amethyst_bricks'}, 'experience': 0.1, 'cookingtime': 200})
    novos = {'amethyst_tiles': ('Ladrilhos de Ametista', 'Amethyst Tiles'), 'cracked_amethyst_bricks': ('Tijolos de Ametista Rachados', 'Cracked Amethyst Bricks'),
             'amethyst_brick_wall': ('Muro de Tijolos de Ametista', 'Amethyst Brick Wall'), 'polished_amethyst_pillar': ('Pilar de Ametista Polida', 'Polished Amethyst Pillar'),
             'crystal_lamp': ('Lâmpada de Cristal', 'Crystal Lamp'), 'amethyst_bookshelf': ('Estante de Ametista', 'Amethyst Bookshelf')}
    g.NOMES.update(novos)
    mc = os.path.join(os.path.dirname(D), 'minecraft')
    def tag(rel, vals):
        p = os.path.join(mc, 'tags/block', rel + '.json')
        d = json.load(open(p)) if os.path.exists(p) else {'replace': False, 'values': []}
        for v in vals:
            if v not in d['values']: d['values'].append(v)
        os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, 'w'), indent=2)
    tag('walls', [f'{NS}:amethyst_brick_wall'])
    tag('mineable/pickaxe', [f'{NS}:{n}' for n in novos])
    p = os.path.join(mc, 'tags/item/walls.json'); os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump({'replace': False, 'values': [f'{NS}:amethyst_brick_wall']}, open(p, 'w'), indent=2)
    return novos
