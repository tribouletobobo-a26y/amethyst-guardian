# Santuário do Geodo — gera as peças (.nbt), pools, estrutura, conjunto de estruturas, loot e tag de bioma.
# Rode: python3 gerar.py <raiz do projeto>
import sys, os, json, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nbt import write, Byte, Float
ROOT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/src'
DATA = os.path.join(ROOT, 'src/main/resources/data/amethystguardian')
NS = 'amethystguardian'
DATA_VERSION = 3955        # 1.21.1 — o jogo atualiza as peças para a versão atual ao carregar (DataFixer)
POOL = NS + ':geode_sanctuary/'
DOOR = NS + ':sanctuary_door'
LOOT = NS + ':chests/geode_sanctuary'
LOOT_RICH = NS + ':chests/geode_sanctuary_treasury'
SPIRIT_NAME = '{"translate":"entity.amethystguardian.amethyst_spirit"}'

class Piece:
    def __init__(self, name, sx, sy, sz, seed=1):
        self.name, self.size = name, (sx, sy, sz)
        self.b = {}; self.ent = []; self.rng = random.Random(seed)
    def set(self, x, y, z, name, props=None, nbt=None):
        sx, sy, sz = self.size
        if 0 <= x < sx and 0 <= y < sy and 0 <= z < sz: self.b[(x, y, z)] = (name, props or {}, nbt)
    def get(self, x, y, z): return self.b.get((x, y, z), ('minecraft:air', {}, None))[0]
    def box(self, x0, y0, z0, x1, y1, z1, name, props=None):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1): self.set(x, y, z, name, props)
    def shell(self, wall, floor, ceil):
        sx, sy, sz = self.size
        self.box(0, 0, 0, sx - 1, sy - 1, sz - 1, 'minecraft:air')
        self.box(0, 0, 0, sx - 1, 0, sz - 1, floor)
        self.box(0, sy - 1, 0, sx - 1, sy - 1, sz - 1, ceil)
        for y in range(1, sy - 1):
            for x in range(sx):
                self.set(x, y, 0, wall()); self.set(x, y, sz - 1, wall())
            for z in range(sz):
                self.set(0, y, z, wall()); self.set(sx - 1, y, z, wall())
    def door(self, x, z, facing, w=3, h=3, pool=None, entry=False, prio=0):
        """abre a porta na parede e põe o jigsaw no centro do chão da abertura"""
        half = w // 2
        for d in range(-half, half + 1):
            for y in range(1, 1 + h):
                if facing in ('north', 'south'): self.set(x + d, y, z, 'minecraft:air')
                else: self.set(x, y, z + d, 'minecraft:air')
        self.set(x, 1, z, 'minecraft:jigsaw', {'orientation': facing + '_up'},
                 {'id': 'minecraft:jigsaw', 'name': DOOR, 'target': 'minecraft:empty' if entry else DOOR,
                  'pool': 'minecraft:empty' if entry else POOL + pool, 'final_state': 'minecraft:air', 'joint': 'aligned',
                  'placement_priority': prio, 'selection_priority': prio})
    def chest(self, x, y, z, facing, loot=LOOT):
        self.set(x, y, z, 'minecraft:chest', {'facing': facing, 'type': 'single', 'waterlogged': 'false'}, {'id': 'minecraft:chest', 'LootTable': loot})
    def cluster(self, x, y, z, facing='up', kind='amethyst_cluster'):
        self.set(x, y, z, 'minecraft:' + kind, {'facing': facing, 'waterlogged': 'false'})
    def entity(self, x, y, z, nbt):
        self.ent.append({'pos': [x + 0.5, float(y), z + 0.5], 'blockPos': [x, y, z], 'nbt': nbt})
    def spirit(self, x, y, z):
        self.entity(x, y, z, {'id': 'minecraft:vex', 'CustomName': SPIRIT_NAME, 'PersistenceRequired': Byte(1)})
    def guardian(self, x, y, z):
        self.entity(x, y, z, {'id': NS + ':amethyst_guardian', 'SanctuaryWild': Byte(1), 'PersistenceRequired': Byte(1)})
    def save(self):
        palette = []; idx = {}; blocks = []
        for (x, y, z), (name, props, nbt) in sorted(self.b.items()):
            key = (name, tuple(sorted(props.items())))
            if key not in idx:
                idx[key] = len(palette)
                e = {'Name': name}
                if props: e['Properties'] = dict(props)
                palette.append(e)
            bl = {'state': idx[key], 'pos': [x, y, z]}
            if nbt: bl['nbt'] = nbt
            blocks.append(bl)
        ents = [{'pos': [float(p) for p in e['pos']], 'blockPos': e['blockPos'], 'nbt': e['nbt']} for e in self.ent]
        root = {'DataVersion': DATA_VERSION, 'size': list(self.size), 'palette': palette, 'blocks': blocks, 'entities': ents}
        d = os.path.join(DATA, 'structure', 'geode_sanctuary'); os.makedirs(d, exist_ok=True)
        write(os.path.join(d, self.name + '.nbt'), root)
        return self

# ---------------- paleta de pedra (variações aleatórias, como nas estruturas do jogo)
def walls(rng):
    def f():
        r = rng.random()
        return 'minecraft:deepslate_tiles' if r < 0.55 else 'minecraft:cracked_deepslate_tiles' if r < 0.68 else 'minecraft:deepslate_bricks' if r < 0.9 else 'minecraft:polished_deepslate'
    return f
FLOOR = 'minecraft:polished_deepslate'; CEIL = 'minecraft:deepslate_tiles'
BRAZIER = NS + ':amethyst_brazier'; PILLAR = NS + ':amethyst_pillar'; ALTAR = NS + ':amethyst_altar'
STANDARD = NS + ':amethyst_standard'; THRONE = NS + ':amethyst_throne'

def bars(p, cells):
    """grade de ferro com conexões calculadas (as peças não recalculam formas ao serem coladas)"""
    s = set(cells)
    for (x, y, z) in cells:
        props = {d: 'true' if n in s else 'false' for d, n in (('north', (x, y, z - 1)), ('south', (x, y, z + 1)), ('east', (x + 1, y, z)), ('west', (x - 1, y, z)))}
        props['waterlogged'] = 'false'
        p.set(x, y, z, 'minecraft:iron_bars', props)

def crystal_wall(p, x, z, facing, y0=1, h=4):
    """aglomerado de cristal crescendo da parede"""
    for y in range(y0, y0 + h):
        p.set(x, y, z, 'minecraft:amethyst_block')
    off = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}[facing]
    for y in range(y0, y0 + h):
        if p.rng.random() < 0.7: p.cluster(x + off[0], y, z + off[1], facing, 'amethyst_cluster' if p.rng.random() < 0.6 else 'large_amethyst_bud')

# ======================================================================= ARENA (fim do caminho principal)
def arena():
    p = Piece('arena', 25, 14, 25, 11); w = walls(p.rng)
    p.shell(w, FLOOR, CEIL)
    c = 12
    for x in range(1, 24):                                   # piso: anel de calcita, centro de ametista
        for z in range(1, 24):
            d = math.hypot(x - c, z - c)
            if 7.5 <= d < 8.6: p.set(x, 0, z, 'minecraft:calcite')
            elif d < 2.6: p.set(x, 0, z, 'minecraft:amethyst_block')
            elif d < 3.4: p.set(x, 0, z, 'minecraft:smooth_basalt')
    for x in range(1, 24):                                   # cúpula: o teto desce nas bordas
        for z in range(1, 24):
            d = max(abs(x - c), abs(z - c))
            for y in range(13 - max(0, d - 8), 13): p.set(x, y, z, w())
    for i in range(4):                                       # pilares com braseiro
        a = math.radians(45 + 90 * i); x, z = round(c + math.cos(a) * 8), round(c + math.sin(a) * 8)
        for y in range(1, 9): p.set(x, y, z, 'minecraft:polished_deepslate_wall' if y > 1 else PILLAR)
        p.set(x, 1, z, PILLAR); p.set(x, 9, z, 'minecraft:chiseled_deepslate'); p.set(x, 10, z, BRAZIER)
    for (x, z, f) in ((1, 5, 'east'), (1, 19, 'east'), (23, 5, 'west'), (23, 19, 'west'), (5, 1, 'south'), (19, 1, 'south'), (5, 23, 'north'), (19, 23, 'north')):
        crystal_wall(p, x, z, f, 1, 5)                       # cristais gigantes nas paredes
    for (x, z) in ((3, 3), (21, 3), (3, 21), (21, 21)): p.set(x, 1, z, BRAZIER)
    p.set(c, 1, 17, ALTAR)                                   # altar (invocar de novo com o Selo do Geodo)
    for dx in (-2, 2): p.set(c + dx, 1, 17, STANDARD, {'facing': 'north'})
    p.entity(c, 1, 9, {'id': NS + ':amethyst_colossus', 'ColossusDormant': 1, 'ColossusEmerged': 1, 'ColossusPhase': 1,
                        'PersistenceRequired': Byte(1), 'Rotation': [Float(0.0), Float(0.0)]})
    p.door(c, 0, 'north', pool='corridors'); p.door(c, 24, 'south', entry=True)
    p.door(0, c, 'west', pool='corridors'); p.door(24, c, 'east', pool='corridors')
    for (x, z) in ((c - 2, 0), (c + 2, 0), (c - 2, 24), (c + 2, 24)): p.set(x, 4, z, 'minecraft:chiseled_deepslate')
    return p.save()

# ======================================================================= VESTÍBULO (peça inicial)
CAMINHO_PASSOS = 4          # quantos trechos do caminho principal até a arena

def vestibulo():
    p = Piece('vestibule', 11, 7, 11, 5); w = walls(p.rng)
    p.shell(w, FLOOR, CEIL)
    for (x, z) in ((2, 2), (8, 2), (2, 8), (8, 8)):
        for y in range(1, 6): p.set(x, y, z, 'minecraft:polished_deepslate_wall')
        p.set(x, 1, z, PILLAR)
    p.set(5, 0, 5, 'minecraft:calcite'); p.set(5, 1, 5, BRAZIER)
    p.chest(9, 1, 5, 'west')
    p.door(5, 0, 'north', pool='caminho_1', prio=10)      # caminho principal: montado antes de tudo
    p.door(10, 5, 'east', pool='corridors'); p.door(0, 5, 'west', pool='corridors'); p.door(5, 10, 'south', pool='corridors')
    return p.save()

# ======================================================================= CAMINHO PRINCIPAL (leva à arena)
def caminho(i):
    nome = 'path_%d' % i
    p = Piece(nome, 7, 7, 21, 100 + i); w = walls(p.rng)
    p.shell(w, FLOOR, CEIL)
    for z in range(1, 20):
        p.set(3, 0, z, 'minecraft:deepslate_tiles' if z % 3 else 'minecraft:calcite')
    for z in (4, 10, 16):                                        # cristais nas paredes
        p.set(0, 3, z, 'minecraft:amethyst_block'); p.cluster(1, 3, z, 'east')
        p.set(6, 3, z, 'minecraft:amethyst_block'); p.cluster(5, 3, z, 'west')
    for z in (7, 13): p.set(3, 6, z, 'minecraft:amethyst_block'); p.cluster(3, 5, z, 'down')
    if p.rng.random() < 0.5: p.spirit(3, 3, 10)
    proximo = 'caminho_%d' % (i + 1) if i < CAMINHO_PASSOS else 'arena'
    p.door(3, 20, 'south', entry=True)
    p.door(3, 0, 'north', pool=proximo, prio=10)
    lado = 'east' if i % 2 else 'west'                           # um desvio para o labirinto em cada trecho
    p.door(6 if lado == 'east' else 0, 10, lado, pool='corridors')
    return p.save()

# ======================================================================= CORREDOR
def corridor():
    p = Piece('corridor', 5, 6, 13, 21); w = walls(p.rng)
    p.shell(w, FLOOR, CEIL)
    p.box(1, 1, 0, 3, 4, 0, 'minecraft:air'); p.box(1, 1, 12, 3, 4, 12, 'minecraft:air')
    for z in (3, 9):
        p.set(0, 3, z, 'minecraft:amethyst_block'); p.cluster(1, 3, z, 'east')
        p.set(4, 3, z, 'minecraft:amethyst_block'); p.cluster(3, 3, z, 'west')
    for z in range(1, 12): p.set(2, 0, z, 'minecraft:deepslate_tiles' if z % 2 else 'minecraft:calcite')
    p.set(2, 5, 6, 'minecraft:amethyst_block'); p.cluster(2, 4, 6, 'down')
    p.door(2, 0, 'north', entry=True); p.door(2, 12, 'south', pool='rooms')
    return p.save()

# ======================================================================= ENCRUZILHADA
def junction():
    p = Piece('junction', 9, 7, 9, 31); w = walls(p.rng)
    p.shell(w, FLOOR, CEIL)
    for (x, z) in ((2, 2), (6, 2), (2, 6), (6, 6)):
        for y in range(1, 6): p.set(x, y, z, 'minecraft:polished_deepslate_wall')
        p.set(x, 1, z, PILLAR)
    p.set(4, 1, 4, BRAZIER); p.set(4, 0, 4, 'minecraft:calcite')
    p.spirit(4, 3, 4)
    p.door(4, 0, 'north', entry=True)
    p.door(8, 4, 'east', pool='corridors'); p.door(4, 8, 'south', pool='corridors'); p.door(0, 4, 'west', pool='corridors')
    return p.save()

# ======================================================================= SALAS
def room_base(name, seed):
    p = Piece(name, 15, 9, 15, seed); w = walls(p.rng)
    p.shell(w, FLOOR, CEIL)
    for (x, z) in ((2, 2), (12, 2), (2, 12), (12, 12)): p.set(x, 1, z, BRAZIER)
    p.door(7, 0, 'north', entry=True)
    return p

def room_cage():                                             # cela: um cristal de ametista selado atrás das grades
    p = room_base('room_cage', 41)
    p.box(5, 0, 5, 9, 0, 9, 'minecraft:amethyst_block')
    cells = [(x, y, z) for y in range(1, 5) for x in range(5, 10) for z in range(5, 10) if x in (5, 9) or z in (5, 9)]
    bars(p, cells); p.box(5, 5, 5, 9, 5, 9, 'minecraft:polished_deepslate_slab', {'type': 'bottom', 'waterlogged': 'false'})
    p.box(6, 1, 6, 8, 4, 8, 'minecraft:air')
    for y in range(1, 4): p.set(7, y, 7, 'minecraft:amethyst_block')   # o Guardião só nasce no ritual
    p.cluster(7, 4, 7, 'up')
    p.cluster(6, 1, 6); p.cluster(8, 1, 8)
    p.chest(1, 1, 7, 'east')
    p.set(13, 1, 7, 'minecraft:lectern', {'facing': 'west', 'has_book': 'false', 'powered': 'false'})
    p.door(14, 7, 'east', pool='corridors')
    return p.save()

def room_archive():                                          # arquivo: estantes, espíritos de guarda e baús
    p = room_base('room_archive', 51)
    for z in range(2, 13):
        for y in range(1, 5):
            if z not in (7,): p.set(1, y, z, 'minecraft:bookshelf'); p.set(13, y, z, 'minecraft:bookshelf')
    for x in (4, 10):
        for z in range(4, 11, 2):
            for y in range(1, 4): p.set(x, y, z, 'minecraft:bookshelf')
    p.set(7, 1, 11, 'minecraft:lectern', {'facing': 'north', 'has_book': 'false', 'powered': 'false'})
    p.chest(6, 1, 13, 'north'); p.chest(8, 1, 13, 'north')
    p.spirit(5, 3, 7); p.spirit(9, 3, 7)
    p.set(7, 8, 7, 'minecraft:amethyst_block'); p.cluster(7, 7, 7, 'down')
    return p.save()

def room_treasury():                                         # tesouraria: pedestal com baús ricos e espíritos
    p = room_base('room_treasury', 61)
    p.box(5, 0, 5, 9, 0, 9, 'minecraft:calcite'); p.box(6, 1, 6, 8, 1, 8, 'minecraft:polished_deepslate')
    p.chest(7, 2, 7, 'north', LOOT_RICH)
    p.set(6, 2, 7, BRAZIER); p.set(8, 2, 7, BRAZIER)
    for x in (3, 11):
        p.set(x, 1, 3, STANDARD, {'facing': 'south'}); p.set(x, 1, 11, STANDARD, {'facing': 'north'})
    p.chest(1, 1, 4, 'east'); p.chest(13, 1, 10, 'west')
    p.set(7, 1, 13, THRONE, {'facing': 'north'})
    p.spirit(4, 3, 7); p.spirit(10, 3, 7); p.spirit(7, 4, 11)
    p.door(7, 14, 'south', pool='corridors')
    return p.save()

def room_garden():                                           # jardim de cristal
    p = room_base('room_garden', 71)
    for x in range(1, 14):
        for z in range(1, 14):
            r = p.rng.random()
            if r < 0.18: p.set(x, 0, z, 'minecraft:amethyst_block'); p.cluster(x, 1, z, 'up', 'amethyst_cluster' if p.rng.random() < 0.5 else 'medium_amethyst_bud')
            elif r < 0.3: p.set(x, 0, z, 'minecraft:calcite')
            elif r < 0.36: p.set(x, 0, z, 'minecraft:moss_block')
            if p.rng.random() < 0.12: p.set(x, 8, z, 'minecraft:amethyst_block'); p.cluster(x, 7, z, 'down')
    for (x, z) in ((7, 7),):                                 # cristal gigante no centro
        for y in range(1, 5): p.set(x, y, z, 'minecraft:amethyst_block')
        for (dx, dz, f) in ((1, 0, 'east'), (-1, 0, 'west'), (0, 1, 'south'), (0, -1, 'north')): p.cluster(x + dx, 3, z + dz, f)
        p.cluster(x, 5, z, 'up')
    p.box(6, 1, 1, 8, 4, 2, 'minecraft:air')                 # caminho livre da porta
    p.chest(12, 1, 12, 'west')
    p.door(0, 7, 'west', pool='corridors')
    return p.save()

def rubble_end():                                            # fim de corredor desmoronado
    p = Piece('rubble_end', 5, 6, 4, 81); w = walls(p.rng)
    p.shell(w, FLOOR, CEIL); p.box(1, 1, 0, 3, 4, 0, 'minecraft:air')
    for x in range(1, 4):
        for z in range(1, 3):
            h = 1 + (2 - z) + p.rng.randint(0, 2)
            for y in range(4 - h + 1 if False else 1, 1 + max(0, 4 - (z == 1) - p.rng.randint(0, 1))):
                if y <= 1 + z + p.rng.randint(0, 1): p.set(x, y, z, 'minecraft:cobbled_deepslate' if p.rng.random() < 0.6 else 'minecraft:gravel')
    p.set(2, 1, 1, 'minecraft:amethyst_block'); p.cluster(2, 2, 1, 'up')
    p.door(2, 0, 'north', entry=True)
    return p.save()

def alcove():                                                # pequeno santuário no fim do caminho
    p = Piece('alcove', 7, 6, 6, 91); w = walls(p.rng)
    p.shell(w, FLOOR, CEIL); p.box(2, 1, 0, 4, 3, 0, 'minecraft:air')
    p.set(3, 0, 3, 'minecraft:calcite'); p.chest(3, 1, 4, 'north')
    p.set(1, 1, 4, BRAZIER); p.set(5, 1, 4, BRAZIER)
    crystal_wall(p, 3, 5, 'north', 2, 2)
    p.door(3, 0, 'north', entry=True)
    return p.save()

PIECES = [vestibulo()] + [caminho(i) for i in range(1, CAMINHO_PASSOS + 1)] + [arena(), corridor(), junction(), room_cage(), room_archive(), room_treasury(), room_garden(), rubble_end(), alcove()]

# ======================================================================= pools, estrutura, conjunto, loot, tag
def wj(path, obj):
    path = os.path.join(DATA, path); os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(obj, open(path, 'w'), indent=2, ensure_ascii=False)
def pool(name, elems, fallback='minecraft:empty'):
    wj('worldgen/template_pool/geode_sanctuary/%s.json' % name, {'fallback': fallback, 'elements': [
        {'weight': w, 'element': {'element_type': 'minecraft:single_pool_element', 'location': NS + ':geode_sanctuary/' + loc,
                                  'projection': 'rigid', 'processors': 'minecraft:empty'}} for loc, w in elems]})
pool('start', [('vestibule', 1)])
for i in range(1, CAMINHO_PASSOS + 1): pool('caminho_%d' % i, [('path_%d' % i, 1)])
pool('arena', [('arena', 1)])
pool('corridors', [('corridor', 1)], POOL + 'ends')     # no limite de profundidade o jogo usa a reserva
pool('ends', [('rubble_end', 1)])
pool('alcoves', [('alcove', 1)])
pool('rooms', [('room_cage', 2), ('room_archive', 3), ('room_treasury', 2), ('room_garden', 3), ('junction', 3)], POOL + 'alcoves')
wj('worldgen/structure/geode_sanctuary.json', {
    'type': 'minecraft:jigsaw', 'biomes': '#' + NS + ':has_geode_sanctuary', 'step': 'underground_structures',
    'spawn_overrides': {}, 'terrain_adaptation': 'bury', 'start_pool': POOL + 'start', 'size': 10,
    'start_height': {'type': 'minecraft:uniform', 'min_inclusive': {'absolute': -42}, 'max_inclusive': {'absolute': -20}},
    'max_distance_from_center': 116, 'use_expansion_hack': False})
wj('worldgen/structure_set/geode_sanctuary.json', {
    'structures': [{'structure': NS + ':geode_sanctuary', 'weight': 1}],
    'placement': {'type': 'minecraft:random_spread', 'spacing': 44, 'separation': 18, 'salt': 740192381}})
wj('tags/worldgen/biome/has_geode_sanctuary.json', {'values': ['#minecraft:is_overworld']})
def item(name, w, lo=1, hi=1, extra=None):
    e = {'type': 'minecraft:item', 'name': name, 'weight': w}
    f = [] if lo == hi == 1 else [{'function': 'minecraft:set_count', 'count': {'type': 'minecraft:uniform', 'min': lo, 'max': hi}}]
    if extra: f += extra
    if f: e['functions'] = f
    return e
ench = [{'function': 'minecraft:enchant_randomly'}]
wj('loot_table/chests/geode_sanctuary.json', {'type': 'minecraft:chest', 'pools': [
    {'rolls': {'type': 'minecraft:uniform', 'min': 4, 'max': 8}, 'entries': [
        item('minecraft:amethyst_shard', 20, 3, 9), item(NS + ':amethyst_fragment', 12, 1, 4), item('minecraft:calcite', 8, 2, 8),
        item('minecraft:iron_ingot', 10, 2, 6), item('minecraft:gold_ingot', 6, 1, 4), item('minecraft:redstone', 6, 3, 9),
        item('minecraft:book', 6, 1, 3), item('minecraft:candle', 5, 1, 3), item('minecraft:bread', 6, 2, 5),
        item(NS + ':refined_amethyst_ingot', 5, 1, 2), item(NS + ':arcane_crystal', 3), item('minecraft:diamond', 2, 1, 2),
        item('minecraft:book', 3, 1, 1, ench), item(NS + ':amethyst_apple', 2)]},
    {'rolls': 1, 'conditions': [{'condition': 'minecraft:random_chance', 'chance': 0.25}], 'entries': [item(NS + ':geode_seal', 1)]}]})
wj('loot_table/chests/geode_sanctuary_treasury.json', {'type': 'minecraft:chest', 'pools': [
    {'rolls': {'type': 'minecraft:uniform', 'min': 5, 'max': 9}, 'entries': [
        item(NS + ':refined_amethyst_ingot', 10, 2, 4), item(NS + ':arcane_crystal', 8, 1, 3), item('minecraft:diamond', 8, 1, 4),
        item('minecraft:emerald', 8, 2, 6), item('minecraft:golden_apple', 5, 1, 2), item(NS + ':amethyst_apple', 5, 1, 2),
        item(NS + ':arcane_amethyst_potion', 4), item('minecraft:book', 5, 1, 1, ench), item('minecraft:enchanted_golden_apple', 1),
        item(NS + ':amethyst_fragment', 10, 2, 5)]},
    {'rolls': 1, 'entries': [item(NS + ':geode_seal', 1)]}]})
print('peças:', ', '.join(p.name for p in PIECES))

# tabelas de saque no formato do Minecraft 26.3
import subprocess, sys as _sys
subprocess.run([_sys.executable, os.path.join(ROOT, 'tools/dados/converter_26_3.py')], check=True, stdout=subprocess.DEVNULL)
