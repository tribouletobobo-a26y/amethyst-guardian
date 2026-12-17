# Gera docs/img/itens.png: galeria de todos os itens com os ícones novos.
import os, sys, json
from PIL import Image, ImageDraw, ImageFont
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
A = os.path.join(RAIZ, 'src/main/resources/assets/amethystguardian')
L = json.load(open(os.path.join(A, 'lang/pt_br.json'), encoding='utf-8'))
EXTRA = {'amethyst_bow_pulling_0': 'Arco puxando 1', 'amethyst_bow_pulling_1': 'Arco puxando 2', 'amethyst_bow_pulling_2': 'Arco puxando 3', 'amethyst_crossbow_arrow': 'Besta com flecha', 'amethyst_crossbow_firework': 'Besta com fogos'}
nome = lambda k: EXTRA.get(k) or L.get('item.amethystguardian.' + k) or L.get('block.amethystguardian.' + k) or k
ICONE = {'amethyst_scythe': 'amethyst_scythe_icon', 'crystal_essence': 'crystal_essence_icon'}
SECOES = [
 ('Armaduras', [f'{s}_{p}' for s in ('amethyst', 'prismatic', 'abyssal', 'regalia') for p in ('helmet', 'chestplate', 'leggings', 'boots')]),
 ('Armas', ['amethyst_scythe', 'amethyst_blade', 'prismatic_saber', 'abyssal_greatsword', 'crystal_katana', 'geode_scimitar', 'stellar_edge', 'amethyst_sword',
            'amethyst_bow', 'amethyst_crossbow', 'amethyst_arrow', 'amethyst_shield']),
 ('Magia e ferramentas', ['arcane_staff', 'amethyst_orb', 'amethyst_wand', 'amethyst_tome', 'regal_scepter', 'regal_wand', 'amethyst_pickaxe', 'amethyst_axe',
                          'amethyst_shovel', 'amethyst_hoe', 'amethyst_totem', 'amethyst_grimoire']),
 ('Acessórios, consumíveis e materiais', ['amethyst_ring', 'amethyst_bracelet', 'amethyst_amulet', 'amethyst_apple', 'arcane_amethyst_potion', 'amethyst_fragment',
   'amethyst_heart', 'geode_seal', 'refined_amethyst_ingot', 'arcane_crystal', 'golden_filigree', 'cut_amethyst_cluster', 'shadow_silk', 'regal_core', 'crystal_essence']),
 ('Estados do arco e da besta', ['amethyst_bow_pulling_0', 'amethyst_bow_pulling_1', 'amethyst_bow_pulling_2', 'amethyst_crossbow_arrow', 'amethyst_crossbow_firework']),
 ('Blocos', ['amethyst_altar', 'amethyst_pillar', 'amethyst_brazier', 'amethyst_standard', 'amethyst_throne', 'amethyst_bricks', 'amethyst_brick_stairs', 'amethyst_brick_slab', 'polished_amethyst', 'chiseled_amethyst', 'geode_amethyst', 'amethyst_lantern']),
]
PASTA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(A, 'textures/item')
SAIDA = sys.argv[2] if len(sys.argv) > 2 else os.path.join(RAIZ, 'docs/img/itens.png')
F = '/usr/share/fonts/truetype/dejavu/'
ft_t = ImageFont.truetype(F + 'DejaVuSans-Bold.ttf', 21); ft = ImageFont.truetype(F + 'DejaVuSans.ttf', 12)
W, CW, CH, G, M = 8, 140, 132, 10, 14
alt = sum(44 + ((len(ids) + W - 1) // W) * (CH + G) for _, ids in SECOES) + M
im = Image.new('RGB', (M * 2 + W * CW + (W - 1) * G, alt), (24, 18, 33)); d = ImageDraw.Draw(im)
y = M
for titulo, ids in SECOES:
    d.text((M, y + 6), titulo, font=ft_t, fill=(207, 170, 255)); y += 44
    for i, k in enumerate(ids):
        x = M + (i % W) * (CW + G); yy = y + (i // W) * (CH + G)
        d.rounded_rectangle([x, yy, x + CW, yy + CH], 8, fill=(36, 27, 52), outline=(68, 52, 98))
        # quadradinho no estilo do slot do inventário
        sx, sy = x + CW // 2 - 38, yy + 10
        d.rectangle([sx, sy, sx + 75, sy + 75], fill=(139, 139, 139))
        d.line([sx, sy, sx + 75, sy], fill=(55, 55, 55), width=3); d.line([sx, sy, sx, sy + 75], fill=(55, 55, 55), width=3)
        d.line([sx, sy + 75, sx + 75, sy + 75], fill=(255, 255, 255), width=3); d.line([sx + 75, sy, sx + 75, sy + 75], fill=(255, 255, 255), width=3)
        ic = Image.open(os.path.join(PASTA, ICONE.get(k, k) + '.png')).convert('RGBA').resize((64, 64), Image.NEAREST)
        im.paste(ic, (sx + 6, sy + 6), ic)
        n = nome(k); linhas = [n]
        if d.textlength(n, font=ft) > CW - 10:
            p = n.split(); linhas = [' '.join(p[:len(p) // 2 + 1]), ' '.join(p[len(p) // 2 + 1:])]
        for j, l in enumerate(linhas):
            d.text((x + CW / 2, yy + 94 + j * 14), l, font=ft, fill=(225, 216, 240), anchor='ma')
    y += ((len(ids) + W - 1) // W) * (CH + G)
im.save(SAIDA); print('galeria', im.size)
