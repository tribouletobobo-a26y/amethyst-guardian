# Pré-visualização isométrica das peças (sem teto), lendo os próprios .nbt gerados.
import gzip, struct, sys, os, math
from PIL import Image, ImageDraw
def read(path):
    d = gzip.open(path).read(); i = [0]
    def rd(fmt): v = struct.unpack_from('>' + fmt, d, i[0]); i[0] += struct.calcsize('>' + fmt); return v[0]
    def rs(): n = rd('H'); s = d[i[0]:i[0] + n].decode(); i[0] += n; return s
    def pl(t):
        if t == 1: return rd('b')
        if t == 2: return rd('h')
        if t == 3: return rd('i')
        if t == 4: return rd('q')
        if t == 5: return rd('f')
        if t == 6: return rd('d')
        if t == 8: return rs()
        if t == 9:
            et = rd('b'); n = rd('i'); return [pl(et) for _ in range(n)]
        if t == 10:
            o = {}
            while True:
                tt = rd('b')
                if tt == 0: return o
                k = rs(); o[k] = pl(tt)
        if t == 11: n = rd('i'); return [rd('i') for _ in range(n)]
    rd('b'); rs(); return pl(10)
COL = {'deepslate_tiles': (58, 58, 64), 'cracked_deepslate_tiles': (50, 50, 55), 'deepslate_bricks': (70, 70, 76), 'polished_deepslate': (82, 82, 88),
       'chiseled_deepslate': (95, 95, 100), 'polished_deepslate_wall': (90, 90, 96), 'polished_deepslate_slab': (90, 90, 96), 'calcite': (222, 223, 218),
       'amethyst_block': (140, 100, 205), 'amethyst_cluster': (200, 160, 245), 'large_amethyst_bud': (190, 150, 240), 'medium_amethyst_bud': (180, 140, 235),
       'smooth_basalt': (45, 45, 50), 'iron_bars': (160, 160, 165), 'chest': (160, 110, 50), 'bookshelf': (150, 100, 60), 'lectern': (170, 120, 70),
       'moss_block': (90, 130, 50), 'jigsaw': (255, 60, 60), 'amethyst_brazier': (255, 190, 90), 'amethyst_pillar': (170, 140, 220),
       'amethyst_altar': (220, 120, 255), 'amethyst_standard': (130, 60, 200), 'amethyst_throne': (110, 80, 160),
       'amethyst_bricks': (118, 84, 170), 'amethyst_brick_stairs': (118, 84, 170), 'amethyst_brick_slab': (118, 84, 170),
       'polished_amethyst': (160, 120, 215), 'chiseled_amethyst': (135, 95, 190), 'geode_amethyst': (95, 70, 140),
       'amethyst_lantern': (255, 225, 140), 'lantern': (255, 210, 120), 'chain': (70, 70, 80), 'purple_carpet': (130, 50, 170),
       'magenta_carpet': (190, 70, 180), 'purple_candle': (190, 90, 230), 'purple_candle_cake': (240, 230, 230), 'cobweb': (225, 225, 230),
       'bone_block': (225, 220, 195), 'skeleton_skull': (215, 215, 205), 'decorated_pot': (170, 95, 60), 'barrel': (125, 90, 55),
       'chiseled_bookshelf': (140, 95, 55), 'enchanting_table': (160, 40, 60), 'brewing_stand': (200, 180, 90),
       'water_cauldron': (70, 110, 200), 'water': (60, 100, 210), 'furnace': (110, 110, 110), 'smoker': (100, 85, 70),
       'crafting_table': (150, 110, 65), 'purple_stained_glass': (150, 70, 200), 'gold_block': (245, 205, 60), 'raw_gold_block': (215, 165, 60),
       'azalea': (95, 140, 55), 'flowering_azalea': (190, 120, 190), 'moss_carpet': (100, 140, 55), 'spore_blossom': (220, 120, 170),
       'potted_azalea_bush': (120, 90, 60), 'potted_flowering_azalea_bush': (170, 110, 170)}
BAIXO = ('carpet', 'slab', 'candle', 'skull', 'pot', 'stairs', 'cobweb')
def render(path, out, cut=None):
    t = read(path); sx, sy, sz = t['size']; pal = t['palette']
    cut = cut if cut is not None else sy - 1
    S = 16; W = int((sx + sz) * S * 0.87) + 40; H = int((sx + sz) * S * 0.5 + cut * S) + 60
    im = Image.new('RGB', (W, H), (25, 26, 34)); dr = ImageDraw.Draw(im)
    def P(x, y, z): return (W / 2 + (x - z) * S * 0.87, 40 + (x + z) * S * 0.5 - y * S + cut * S)
    bl = sorted(t['blocks'], key=lambda b: (b['pos'][0] + b['pos'][2], b['pos'][1]))
    for b in bl:
        x, y, z = b['pos']; name = pal[b['state']]['Name'].split(':')[1]
        if name == 'air' or y >= cut: continue
        if y > 0 and (x == sx - 1 or z == sz - 1) and sx > 6: continue      # paredes da frente cortadas para ver o interior
        c = COL.get(name, (120, 120, 120))
        h = 0.3 if any(k in name for k in BAIXO) and 'slab' not in name or name.endswith('carpet') else 1
        if name.endswith('carpet'): h = 0.1
        elif 'slab' in name: h = 0.5
        y0 = y + (0.5 if 'slab' in name and pal[b['state']].get('Properties', {}).get('type') == 'top' else 0)
        y1 = y0 + h
        top = [P(x, y1, z), P(x + 1, y1, z), P(x + 1, y1, z + 1), P(x, y1, z + 1)]
        left = [P(x, y1, z + 1), P(x + 1, y1, z + 1), P(x + 1, y0, z + 1), P(x, y0, z + 1)]
        right = [P(x + 1, y1, z), P(x + 1, y1, z + 1), P(x + 1, y0, z + 1), P(x + 1, y0, z)]
        dr.polygon(left, fill=tuple(int(v * 0.7) for v in c)); dr.polygon(right, fill=tuple(int(v * 0.85) for v in c)); dr.polygon(top, fill=c)
    for e in t['entities']:
        x, y, z = e['pos']; px, py = P(x, y + 1, z); nm = e['nbt']['id'].split(':')[1]
        col = {'amethyst_colossus': (255, 80, 80), 'amethyst_guardian': (80, 255, 160), 'vex': (120, 200, 255)}[nm]
        r = 9 if nm == 'amethyst_colossus' else 6
        dr.ellipse((px - r, py - r, px + r, py + r), fill=col, outline=(0, 0, 0)); dr.text((px + r + 2, py - 6), nm.replace('amethyst_', ''), fill=col)
    dr.text((8, 8), os.path.basename(path), fill=(230, 210, 255))
    im.save(out); return im
if __name__ == '__main__':
    d = sys.argv[1]
    nomes = sys.argv[3].split(',') if len(sys.argv) > 3 else ['vestibule', 'path_1', 'junction', 'room_cage', 'room_archive', 'room_treasury', 'room_garden', 'room_chapel', 'room_crypt', 'room_alchemy', 'room_dining', 'arena']
    ims = [render(os.path.join(d, n + '.nbt'), '/tmp/p_%s.png' % n, 5 if n != 'arena' else 6) for n in nomes]
    col = 3; cw = max(i.width for i in ims); linhas = [ims[k:k + col] for k in range(0, len(ims), col)]
    H = sum(max(i.height for i in l) for l in linhas)
    sheet = Image.new('RGB', (cw * col, H), (25, 26, 34)); y = 0
    for l in linhas:
        for k, i in enumerate(l): sheet.paste(i, (k * cw + (cw - i.width) // 2, y))
        y += max(i.height for i in l)
    sheet.save(sys.argv[2])
