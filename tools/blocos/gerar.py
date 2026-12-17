# Blocos decorativos de ametista (texturas 16x16 no estilo vanilla + blockstates, modelos, itens, saque, receitas, tags e traduções).
# Uso (da raiz do projeto): python tools/blocos/gerar.py
import os, json, random
from PIL import Image
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
A = os.path.join(RAIZ, 'src/main/resources/assets/amethystguardian')
D = os.path.join(RAIZ, 'src/main/resources/data/amethystguardian')
NS = 'amethystguardian'

def hx(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
AM = [hx(c) for c in ('#2a1250', '#4a2588', '#6a3bb4', '#8c5bd6', '#b386ef', '#d9bcff')]   # escuro -> claro
CAL = [hx(c) for c in ('#8f8b84', '#b9b5ad', '#d7d4cc', '#ecebe5')]
BAS = [hx(c) for c in ('#26232b', '#36323d', '#48434f')]
FERRO = [hx(c) for c in ('#1d1b22', '#3a3742', '#5f5b68')]

def tex(nome, f, size=16, pasta='block'):
    im = Image.new('RGBA', (size, size))
    rng = random.Random(nome)
    for y in range(size):
        for x in range(size):
            im.putpixel((x, y), f(x, y, rng))
    os.makedirs(os.path.join(A, 'textures', pasta), exist_ok=True)
    im.save(os.path.join(A, 'textures', pasta, nome + '.png')); return im

def tijolos(x, y, r):
    linha = y // 4; off = 4 if linha % 2 else 0
    bx = (x + off) % 8; by = y % 4
    if by == 3 or bx == 7: return AM[0] if r.random() < 0.7 else AM[1]          # rejunte
    t = 3
    if by == 0 or bx == 0: t = 4                                               # brilho em cima/esquerda
    if by == 2 and bx >= 5: t = 2                                              # sombra embaixo/direita
    if r.random() < 0.18: t += r.choice((-1, 1))
    return AM[max(1, min(5, t))]

def polida(x, y, r):
    if x in (0, 15) or y in (0, 15): return AM[1]
    if x == 1 or y == 1: return AM[4]
    if x == 14 or y == 14: return AM[2]
    t = 3 + (1 if r.random() < 0.08 else 0) - (1 if r.random() < 0.08 else 0)
    if (x + y) % 11 == 0 and 3 < x < 12: t = 4
    return AM[t]

def entalhada(x, y, r):
    if x in (0, 15) or y in (0, 15): return AM[1]
    if x == 1 or y == 1: return AM[4]
    if x == 14 or y == 14: return AM[2]
    d = abs(x - 7.5) + abs(y - 7.5)
    if 4.5 <= d < 5.5: return AM[1]                                            # losango entalhado
    if 3.5 <= d < 4.5: return AM[4] if x < 8 else AM[2]
    if d < 2.1: return AM[5] if (x + y) % 2 else AM[4]                         # gema no centro
    if x in (3, 12) and y in (3, 12): return AM[0]
    return AM[3] if r.random() > 0.1 else AM[2]

def geodo(x, y, r):
    d = ((x - 7.5) ** 2 + (y - 7.5) ** 2) ** 0.5
    v = d + r.uniform(-0.9, 0.9)
    if v > 7.4: return BAS[r.randint(0, 2)]                                    # casca de basalto
    if v > 5.6: return CAL[r.randint(1, 3)]                                    # calcita
    if v > 4.6: return AM[1]
    return AM[r.choice((2, 3, 3, 4, 5))]                                       # miolo de cristal

def lanterna(x, y, r):
    # folha da lanterna (UV própria): 0-5 x 0-7 = lado (6x8), 6-11 x 0-5 = tampa, 12-14 x 0-9 = corrente, 0-3 x 9-12 = alça
    if x < 6 and y < 8:
        if x in (0, 5) or y in (0, 7): return FERRO[1] if (x + y) % 3 else FERRO[2]
        return AM[5] if (x, y) in ((2, 2), (3, 3)) else (AM[4] if y < 4 else AM[3])
    if 6 <= x < 12 and y < 6:
        if x in (6, 11) or y in (0, 5): return FERRO[0]
        return FERRO[1] if (x + y) % 2 else FERRO[2]
    if 12 <= x < 15 and y < 10:
        if x == 13: return FERRO[2] if y % 3 else FERRO[1]
        return FERRO[0] if y % 3 == 1 else (0, 0, 0, 0)
    return (0, 0, 0, 0)

CUBOS = {'amethyst_bricks': tijolos, 'polished_amethyst': polida, 'chiseled_amethyst': entalhada, 'geode_amethyst': geodo}
NOMES = {
    'amethyst_bricks': ('Tijolos de Ametista', 'Amethyst Bricks'),
    'amethyst_brick_stairs': ('Escada de Tijolos de Ametista', 'Amethyst Brick Stairs'),
    'amethyst_brick_slab': ('Laje de Tijolos de Ametista', 'Amethyst Brick Slab'),
    'polished_amethyst': ('Ametista Polida', 'Polished Amethyst'),
    'chiseled_amethyst': ('Ametista Entalhada', 'Chiseled Amethyst'),
    'geode_amethyst': ('Bloco de Geodo', 'Geode Block'),
    'amethyst_lantern': ('Lanterna de Ametista', 'Amethyst Lantern'),
}

def wj(base, rel, obj):
    p = os.path.join(base, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(obj, open(p, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)

def modelo_item(nome, modelo=None):
    wj(A, f'items/{nome}.json', {'model': {'type': 'minecraft:model', 'model': modelo or f'{NS}:block/{nome}'}})

def drop(nome, dobra_laje=False):
    entry = {'type': 'minecraft:item', 'name': f'{NS}:{nome}'}
    if dobra_laje:
        entry['modifier'] = [{'type': 'minecraft:set_count', 'count': 2.0, 'condition': {'type': 'minecraft:match_block', 'blocks': f'{NS}:{nome}', 'state': {'type': 'double'}}}]
    wj(D, f'loot_table/blocks/{nome}.json', {'type': 'minecraft:block', 'pools': [{'rolls': 1.0, 'bonus_rolls': 0.0, 'entries': [entry], 'condition': {'type': 'minecraft:survives_explosion'}}]})

def receita(nome, padrao, chave, qtd):
    wj(D, f'recipe/{nome}.json', {'type': 'minecraft:crafting_shaped', 'category': 'building', 'pattern': padrao, 'key': chave, 'result': {'id': f'{NS}:{nome}', 'count': qtd}})

def gerar():
    for nome, f in CUBOS.items():
        tex(nome, f)
        wj(A, f'blockstates/{nome}.json', {'variants': {'': {'model': f'{NS}:block/{nome}'}}})
        wj(A, f'models/block/{nome}.json', {'parent': 'minecraft:block/cube_all', 'textures': {'all': f'{NS}:block/{nome}'}})
        modelo_item(nome); drop(nome)
    # escada e laje de tijolos (modelos vanilla de escada/laje com a textura dos tijolos)
    t = {'bottom': f'{NS}:block/amethyst_bricks', 'top': f'{NS}:block/amethyst_bricks', 'side': f'{NS}:block/amethyst_bricks'}
    for sfx, par in (('', 'stairs'), ('_inner', 'inner_stairs'), ('_outer', 'outer_stairs')):
        wj(A, f'models/block/amethyst_brick_stairs{sfx}.json', {'parent': f'minecraft:block/{par}', 'textures': t})
    wj(A, 'models/block/amethyst_brick_slab.json', {'parent': 'minecraft:block/slab', 'textures': t})
    wj(A, 'models/block/amethyst_brick_slab_top.json', {'parent': 'minecraft:block/slab_top', 'textures': t})
    wj(A, 'blockstates/amethyst_brick_slab.json', {'variants': {
        'type=bottom': {'model': f'{NS}:block/amethyst_brick_slab'}, 'type=top': {'model': f'{NS}:block/amethyst_brick_slab_top'},
        'type=double': {'model': f'{NS}:block/amethyst_bricks'}}})
    wj(A, 'blockstates/amethyst_brick_stairs.json', {'variants': escada_variantes(f'{NS}:block/amethyst_brick_stairs')})
    modelo_item('amethyst_brick_stairs'); modelo_item('amethyst_brick_slab')
    drop('amethyst_brick_stairs'); drop('amethyst_brick_slab', dobra_laje=True)
    # lanterna (modelo próprio, em pé e pendurada)
    tex('amethyst_lantern', lanterna)
    wj(A, 'models/block/amethyst_lantern.json', lanterna_modelo(False))
    wj(A, 'models/block/amethyst_lantern_hanging.json', lanterna_modelo(True))
    wj(A, 'blockstates/amethyst_lantern.json', {'variants': {'hanging=false': {'model': f'{NS}:block/amethyst_lantern'}, 'hanging=true': {'model': f'{NS}:block/amethyst_lantern_hanging'}}})
    modelo_item('amethyst_lantern'); drop('amethyst_lantern')
    # blocos da 1.8.5 (texturas com as cores da arte do autor)
    import sys, novos; novos.gerar_novos(sys.modules[__name__])
    # receitas
    receita('amethyst_bricks', ['AA', 'AA'], {'A': 'minecraft:amethyst_block'}, 4)
    receita('polished_amethyst', ['TT', 'TT'], {'T': f'{NS}:amethyst_bricks'}, 4)
    receita('chiseled_amethyst', ['L', 'L'], {'L': f'{NS}:amethyst_brick_slab'}, 1)
    receita('geode_amethyst', ['BCB', 'CAC', 'BCB'], {'B': 'minecraft:smooth_basalt', 'C': 'minecraft:calcite', 'A': 'minecraft:amethyst_block'}, 4)
    receita('amethyst_brick_stairs', ['T  ', 'TT ', 'TTT'], {'T': f'{NS}:amethyst_bricks'}, 4)
    receita('amethyst_brick_slab', ['TTT'], {'T': f'{NS}:amethyst_bricks'}, 6)
    receita('amethyst_lantern', ['NNN', 'NSN', 'NNN'], {'N': 'minecraft:iron_nugget', 'S': 'minecraft:amethyst_shard'}, 1)
    # tags e traduções
    tag = os.path.join(RAIZ, 'src/main/resources/data/minecraft/tags/block/mineable/pickaxe.json')
    d = json.load(open(tag)); vals = d['values']
    for n in NOMES:
        if f'{NS}:{n}' not in vals: vals.append(f'{NS}:{n}')
    json.dump(d, open(tag, 'w'), indent=2)
    wj(os.path.join(RAIZ, 'src/main/resources/data/minecraft'), 'tags/block/stairs.json', {'replace': False, 'values': [f'{NS}:amethyst_brick_stairs']})
    wj(os.path.join(RAIZ, 'src/main/resources/data/minecraft'), 'tags/block/slabs.json', {'replace': False, 'values': [f'{NS}:amethyst_brick_slab']})
    for lang, i in (('pt_br', 0), ('en_us', 1)):
        p = os.path.join(A, f'lang/{lang}.json'); L = json.load(open(p, encoding='utf-8'))
        for n, nm in NOMES.items(): L[f'block.{NS}.{n}'] = nm[i]
        json.dump(L, open(p, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
    icones()

def escada_variantes(m):
    """blockstate de escada no mesmo esquema das escadas vanilla"""
    base = {'east': 0, 'south': 90, 'west': 180, 'north': 270}
    out = {}
    for facing, b in base.items():
        for half in ('bottom', 'top'):
            for shape in ('straight', 'inner_left', 'inner_right', 'outer_left', 'outer_right'):
                model = m + ('' if shape == 'straight' else ('_inner' if shape.startswith('inner') else '_outer'))
                esq, dir_ = shape.endswith('left'), shape.endswith('right')
                if half == 'bottom': y = (b - 90) % 360 if esq else b
                else: y = (b + 90) % 360 if dir_ else b
                v = {'model': model}
                if half == 'top': v['x'] = 180
                if y: v['y'] = y
                if y or half == 'top': v['uvlock'] = True
                out[f'facing={facing},half={half},shape={shape}'] = v
    return out

def lanterna_modelo(pendurada):
    t = f'{NS}:block/amethyst_lantern'
    dy = 1 if pendurada else 0
    def caixa(f, to, uv_lado, uv_topo):
        return {'from': f, 'to': to, 'faces': {
            'north': {'uv': uv_lado, 'texture': '#l'}, 'south': {'uv': uv_lado, 'texture': '#l'},
            'east': {'uv': uv_lado, 'texture': '#l'}, 'west': {'uv': uv_lado, 'texture': '#l'},
            'up': {'uv': uv_topo, 'texture': '#l'}, 'down': {'uv': uv_topo, 'texture': '#l'}}}
    el = [caixa([5, 0 + dy, 5], [11, 7 + dy, 11], [0, 0, 6, 8], [6, 0, 12, 6]),
          caixa([6, 7 + dy, 6], [10, 9 + dy, 10], [6, 0, 10, 2], [6, 0, 10, 4])]
    if pendurada:
        el.append({'from': [6.5, 10, 8], 'to': [9.5, 16, 8], 'rotation': {'angle': 45, 'axis': 'y', 'origin': [8, 8, 8]},
                   'faces': {'north': {'uv': [12, 0, 15, 6], 'texture': '#l'}, 'south': {'uv': [12, 0, 15, 6], 'texture': '#l'}}})
        el.append({'from': [8, 10, 6.5], 'to': [8, 16, 9.5], 'rotation': {'angle': 45, 'axis': 'y', 'origin': [8, 8, 8]},
                   'faces': {'east': {'uv': [12, 0, 15, 6], 'texture': '#l'}, 'west': {'uv': [12, 0, 15, 6], 'texture': '#l'}}})
    return {'parent': 'minecraft:block/block', 'ambientocclusion': False, 'textures': {'l': t, 'particle': t}, 'elements': el}

USUARIO = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'usuario')   # arte enviada pelo autor: usada sem alterar
ICONES_USUARIO = {'amethyst_bricks': 'icone_bricks', 'polished_amethyst': 'icone_polished', 'chiseled_amethyst': 'icone_chiseled',
                  'geode_amethyst': 'icone_geode', 'amethyst_brick_slab': 'icone_slab', 'amethyst_lantern': 'icone_lantern',
                  'amethyst_standard': 'icone_standard'}

def texturas_usuario():
    import shutil
    for n in ('amethyst_bricks', 'polished_amethyst', 'chiseled_amethyst', 'geode_amethyst'):
        f = os.path.join(USUARIO, n + '.png')
        if os.path.exists(f): shutil.copy(f, os.path.join(A, 'textures/block', n + '.png'))

def icones_usuario():
    import shutil
    for n, f in ICONES_USUARIO.items():
        f = os.path.join(USUARIO, f + '.png')
        if os.path.exists(f): shutil.copy(f, os.path.join(A, 'textures/item', n + '.png'))
    # lanterna: no inventário aparece o desenho 2D (como a lanterna vanilla); na mão/no chão, o modelo 3D
    wj(A, 'models/item/amethyst_lantern_icon.json', {'parent': 'minecraft:item/generated', 'textures': {'layer0': NS + ':item/amethyst_lantern'}})
    wj(A, 'items/amethyst_lantern.json', {'model': {'type': 'minecraft:select', 'property': 'minecraft:display_context',
        'cases': [{'when': ['gui', 'ground', 'fixed'], 'model': {'type': 'minecraft:model', 'model': NS + ':item/amethyst_lantern_icon'}}],
        'fallback': {'type': 'minecraft:model', 'model': NS + ':block/amethyst_lantern'}}})

def icones():
    """ícones isométricos (só para a wiki/site) em textures/item/<bloco>.png"""
    texturas_usuario()
    def iso(face_top, face_side, nome, meia=False, escada=False):
        S = 64; out = Image.new('RGBA', (S, S))
        top = face_top.resize((16, 16)); side = face_side.resize((16, 16))
        h = 8 if meia else 16
        def put(px, py, c):
            if 0 <= px < S and 0 <= py < S and c[3]: out.putpixel((px, py), c)
        def esc(c, k): return (int(c[0] * k), int(c[1] * k), int(c[2] * k), c[3])
        ox, oy = 32, 6 + (16 if meia else 0)
        for v in range(16):
            for u in range(16):
                c = top.getpixel((u, v)); x = ox + (u - v) * 1.0; y = oy + (u + v) * 0.5
                for a in range(2):
                    for b in range(2): put(int(x * 1 + a - 1), int(y + b), c)
        for v in range(h):
            for u in range(16):
                c = side.getpixel((u, v + (16 - h if meia else 0)))
                xl = ox - 16 + u; yl = oy + 8 + u * 0.5 + v
                xr = ox + u; yr = oy + 16 - u * 0.5 + v
                put(int(xl), int(yl), esc(c, 0.82)); put(int(xr), int(yr), esc(c, 0.62))
        out.save(os.path.join(A, 'textures/item', nome + '.png'))
    T = lambda n: Image.open(os.path.join(A, 'textures/block', n + '.png')).convert('RGBA')
    for n in CUBOS: iso(T(n), T(n), n)
    iso(T('amethyst_bricks'), T('amethyst_bricks'), 'amethyst_brick_slab', meia=True)
    iso(T('amethyst_bricks'), T('amethyst_bricks'), 'amethyst_brick_stairs')
    for n in ('amethyst_tiles', 'cracked_amethyst_bricks', 'crystal_lamp'): iso(T(n), T(n), n)
    iso(T('polished_amethyst'), T('amethyst_bookshelf'), 'amethyst_bookshelf')
    iso(T('polished_amethyst_pillar_top'), T('polished_amethyst_pillar'), 'polished_amethyst_pillar')
    iso(T('amethyst_bricks'), T('amethyst_bricks'), 'amethyst_brick_wall', meia=True)
    lt = T('amethyst_lantern'); ic = Image.new('RGBA', (16, 16)); ic.paste(lt.crop((0, 0, 6, 8)).resize((8, 10), Image.NEAREST), (4, 5))
    ic.paste(lt.crop((6, 0, 12, 2)).resize((6, 2), Image.NEAREST), (5, 3)); ic.paste(lt.crop((12, 0, 15, 4)), (6, 0))
    ic.save(os.path.join(A, 'textures/item', 'amethyst_lantern.png'))
    icones_usuario()

if __name__ == '__main__':
    gerar(); print('blocos decorativos gerados:', ', '.join(NOMES))
