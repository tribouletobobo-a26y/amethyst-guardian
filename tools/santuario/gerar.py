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
# (1.8.6) a entrada e as saídas têm nomes diferentes: o jogo só liga uma peça nova pela ENTRADA dela. Antes todas as
# portas tinham o mesmo nome e o jogo podia encaixar uma peça por uma saída — aí escadas subiam em vez de descer,
# o caminho principal se perdia e a arena (com o Colosso) e os andares de baixo não eram gerados.
ENTRADA = NS + ':sanctuary_entrada'; SAIDA = NS + ':sanctuary_saida'
LOOT = NS + ':chests/geode_sanctuary'
LOOT_RICH = NS + ':chests/geode_sanctuary_treasury'
SPIRIT_NAME = '{"translate":"entity.amethystguardian.amethyst_spirit"}'

ANDAR = 'a'                 # andar que está sendo gerado: os pools 'corridors'/'rooms' ganham o sufixo do andar
POR_ANDAR = ('corridors', 'rooms')

def esticar(v):
    """salas desenhadas em 15x15 ficam com 19x19: as bordas (0, 1, 13, 14) vão para a parede; o miolo anda 2 blocos"""
    return v if v <= 1 else v + 4 if v >= 13 else v + 2

class Piece:
    def __init__(self, name, sx, sy, sz, seed=1):
        self.name, self.size = name, (sx, sy, sz)
        self.b = {}; self.ent = []; self.rng = random.Random(seed); self.mapa = False; self.ao_salvar = None
    def set(self, x, y, z, name, props=None, nbt=None):
        if self.mapa: x, z = esticar(x), esticar(z)
        sx, sy, sz = self.size
        if 0 <= x < sx and 0 <= y < sy and 0 <= z < sz: self.b[(x, y, z)] = (name, props or {}, nbt)
    def get(self, x, y, z):
        if self.mapa: x, z = esticar(x), esticar(z)
        return self.b.get((x, y, z), ('minecraft:air', {}, None))[0]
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
    def door(self, x, z, facing, w=3, h=3, pool=None, entry=False, prio=0, y0=1):
        """abre a porta na parede e põe o jigsaw no centro do chão da abertura (y0 = altura do chão da porta + 1)"""
        if pool in POR_ANDAR: pool = pool + '_' + ANDAR
        half = w // 2
        for d in range(-half, half + 1):
            for y in range(y0, y0 + h):
                if facing in ('north', 'south'): self.set(x + d, y, z, 'minecraft:air')
                else: self.set(x, y, z + d, 'minecraft:air')
        self.set(x, y0, z, 'minecraft:jigsaw', {'orientation': facing + '_up'},
                 {'id': 'minecraft:jigsaw', 'name': ENTRADA if entry else SAIDA, 'target': 'minecraft:empty' if entry else ENTRADA,
                  'pool': 'minecraft:empty' if entry else POOL + pool, 'final_state': 'minecraft:air', 'joint': 'aligned',
                  'placement_priority': prio, 'selection_priority': prio})
    def chest(self, x, y, z, facing, loot=None):
        # (1.9.10) cada andar tem o seu saque; a tesouraria do andar de baixo é a mais rica
        if loot is None: loot = LOOT + '_' + ANDAR
        elif loot == LOOT_RICH: loot = LOOT_RICH + '_' + ('c' if ANDAR == 'c' else 'b')
        self.set(x, y, z, 'minecraft:chest', {'facing': facing, 'type': 'single', 'waterlogged': 'false'}, {'id': 'minecraft:chest', 'LootTable': loot})
    def cluster(self, x, y, z, facing='up', kind='amethyst_cluster'):
        self.set(x, y, z, 'minecraft:' + kind, {'facing': facing, 'waterlogged': 'false'})
    def entity(self, x, y, z, nbt):
        if self.mapa: x, z = esticar(x), esticar(z)
        self.ent.append({'pos': [x + 0.5, float(y), z + 0.5], 'blockPos': [x, y, z], 'nbt': nbt})
    def spirit(self, x, y, z):
        self.entity(x, y, z, {'id': 'minecraft:vex', 'CustomName': SPIRIT_NAME, 'PersistenceRequired': Byte(1)})
    def mob(self, x, y, z, kind):
        """criaturas do santuário (1.8.0): amethyst_skeleton, geode_golem, crystal_spider, phantom_sentinel"""
        self.entity(x, y, z, {'id': NS + ':' + kind, 'PersistenceRequired': Byte(1), 'Rotation': [Float(self.rng.uniform(0, 360)), Float(0.0)]})
    def guardian(self, x, y, z):
        self.entity(x, y, z, {'id': NS + ':amethyst_guardian', 'SanctuaryWild': Byte(1), 'PersistenceRequired': Byte(1)})
    def save(self):
        if self.ao_salvar:
            self.mapa = False; f = self.ao_salvar; self.ao_salvar = None; f(self)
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
    for z in range(18, 24): tapete(p, c, z)
    for (x, z) in ((6, 6), (18, 6), (6, 18), (18, 18)):              # lustres altos (correntes longas)
        for y in range(9, 12): corrente(p, x, y, z)
        lanterna(p, x, 8, z, True)
    for (x, z) in ((c - 3, 20), (c + 3, 20)): vela(p, x, 1, z, 4)
    for dx in (-2, 2): p.set(c + dx, 1, 17, STANDARD, {'facing': 'north'})
    p.entity(c, 1, 9, {'id': NS + ':amethyst_colossus', 'ColossusDormant': 1, 'ColossusEmerged': 1, 'ColossusPhase': 1,
                        'PersistenceRequired': Byte(1), 'Rotation': [Float(0.0), Float(0.0)]})
    p.door(c, 0, 'north', pool='corridors'); p.door(c, 24, 'south', entry=True)
    p.door(0, c, 'west', pool='corridors'); p.door(24, c, 'east', pool='corridors')
    for (x, z) in ((c - 2, 0), (c + 2, 0), (c - 2, 24), (c + 2, 24)): p.set(x, 4, z, 'minecraft:chiseled_deepslate')
    arquitetura(p, lampadas=6, pilastras=0, sanca=False, teto=False)
    return p.save()

# ======================================================================= DECORAÇÃO (blocos e enfeites reaproveitados pelas salas)
# Referências: salas temáticas de YUNG's Better Strongholds (biblioteca, prisão, tesouraria) e de TONI's Better Strongholds
# (cripta, capela, arsenal, refeitório): cada sala com uma função clara, móveis, iluminação de parede e de teto, piso de dois tons.
TIJOLO = NS + ':amethyst_bricks'; POLIDA = NS + ':polished_amethyst'; ENTALHADA = NS + ':chiseled_amethyst'; GEODO = NS + ':geode_amethyst'
ESC = NS + ':amethyst_brick_stairs'; LAJE = NS + ':amethyst_brick_slab'; LANT = NS + ':amethyst_lantern'
WL = {'waterlogged': 'false'}

LADRILHO = NS + ':amethyst_tiles'; RACHADO = NS + ':cracked_amethyst_bricks'; MURO = NS + ':amethyst_brick_wall'
PILAR_P = NS + ':polished_amethyst_pillar'; LAMPADA = NS + ':crystal_lamp'; ESTANTE = NS + ':amethyst_bookshelf'
PEDRA_PAREDE = {'minecraft:deepslate_tiles', 'minecraft:cracked_deepslate_tiles', 'minecraft:deepslate_bricks', 'minecraft:polished_deepslate'}

def pilar(p, x, y, z, eixo='y'): p.set(x, y, z, PILAR_P, {'axis': eixo})

def arquitetura(p, lampadas=5, pilastras=4, sanca=True, rodape=2, teto=True):
    """acabamento de qualquer peça (1.8.5): rodapé de tijolos (alguns rachados), faixa entalhada, lâmpadas de cristal
    embutidas na parede, pilastras de ametista polida, sanca (escadas de cabeça para baixo junto ao teto), batentes nas
    portas e vigas no teto. Só troca pedra de parede e só ocupa espaço vazio — não estraga a decoração de cada sala."""
    sx, sy, sz = p.size; top = sy - 2
    def parede(x, z): return x in (0, sx - 1) or z in (0, sz - 1)
    def dentro(x, z):                                       # célula de dentro encostada na parede (x,z) + direção da parede
        if z == 0: return x, 1, 'north'
        if z == sz - 1: return x, sz - 2, 'south'
        if x == 0: return 1, z, 'west'
        return sx - 2, z, 'east'
    paredes = [(x, z) for x in range(sx) for z in range(sz) if parede(x, z) and not ((x in (0, sx - 1)) and (z in (0, sz - 1)))]
    # 1) revestimento
    for (x, z) in paredes:
        for y in range(1, sy - 1):
            if p.get(x, y, z) not in PEDRA_PAREDE: continue
            if y <= rodape: p.set(x, y, z, RACHADO if p.rng.random() < 0.15 else TIJOLO)
            elif y == rodape + 1: p.set(x, y, z, POLIDA)
            elif y == top and sy >= 8: p.set(x, y, z, TIJOLO)
    # 2) portas: batente de pilares e verga entalhada
    for (x, z) in paredes:
        if p.get(x, 1, z) not in ('minecraft:air', 'minecraft:jigsaw'): continue
        h = 1
        while h < sy - 1 and p.get(x, h + 1, z) == 'minecraft:air': h += 1
        if p.get(x, h + 1, z) in PEDRA_PAREDE | {TIJOLO, POLIDA}: p.set(x, h + 1, z, ENTALHADA)
        for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, nz = x + dx, z + dz
            if parede(nx, nz) and p.get(nx, 1, nz) not in ('minecraft:air', 'minecraft:jigsaw'):
                for y in range(1, h + 1):
                    if p.get(nx, y, nz) in PEDRA_PAREDE | {TIJOLO, POLIDA, RACHADO}: pilar(p, nx, y, nz)
                p.set(nx, h + 1, nz, ENTALHADA)
    # 3) lâmpadas de cristal embutidas e pilastras (só em parede inteira, com espaço livre na frente)
    for (x, z) in paredes:
        ix, iz, f = dentro(x, z); k = x if z in (0, sz - 1) else z
        inteira = all(p.get(x, y, z) not in ('minecraft:air', 'minecraft:jigsaw') for y in range(1, 4))
        if not inteira: continue
        if lampadas and k % lampadas == lampadas // 2 and p.get(ix, 4, iz) == 'minecraft:air' and sy >= 7: p.set(x, 4, z, LAMPADA)
        if pilastras and k % pilastras == 0 and 0 < k < (sx if z in (0, sz - 1) else sz) - 1 and sy >= 8:
            if all(p.get(ix, y, iz) == 'minecraft:air' for y in range(1, top + 1)):
                for y in range(1, top): pilar(p, ix, y, iz)
                p.set(ix, top, iz, ENTALHADA)
    # 4) sanca junto ao teto
    if sanca and sy >= 7:
        for (x, z) in paredes:
            ix, iz, f = dentro(x, z)
            if 0 < ix < sx - 1 and 0 < iz < sz - 1 and p.get(ix, top, iz) == 'minecraft:air' and p.get(x, top, z) != 'minecraft:air':
                escada(p, ix, top, iz, f, 'top')
    # 5) vigas no teto e lâmpada no centro
    if teto and sy >= 8:
        for x in range(1, sx - 1):
            for z in range(1, sz - 1):
                if p.get(x, sy - 1, z) in PEDRA_PAREDE | {CEIL}:
                    if x % 4 == 1: pilar(p, x, sy - 1, z, 'z')
                    elif z % 4 == 1: pilar(p, x, sy - 1, z, 'x')
        cx, cz = sx // 2, sz // 2
        if p.get(cx, sy - 2, cz) == 'minecraft:air': p.set(cx, sy - 1, cz, LAMPADA)

def lanterna(p, x, y, z, pendurada=False): p.set(x, y, z, LANT, {'hanging': 'true' if pendurada else 'false', **WL})
def corrente(p, x, y, z): p.set(x, y, z, 'minecraft:chain', {'axis': 'y', **WL})
def vela(p, x, y, z, n=None, cor='purple'): p.set(x, y, z, 'minecraft:%s_candle' % cor, {'candles': str(n or p.rng.randint(1, 4)), 'lit': 'true', **WL})
def escada(p, x, y, z, facing, half='bottom', bloco=ESC): p.set(x, y, z, bloco, {'facing': facing, 'half': half, 'shape': 'straight', **WL})
def laje(p, x, y, z, tipo='top', bloco=LAJE): p.set(x, y, z, bloco, {'type': tipo, **WL})
def tapete(p, x, z, cor='purple'): p.set(x, 1, z, 'minecraft:%s_carpet' % cor)
def caveira(p, x, y, z): p.set(x, y, z, 'minecraft:skeleton_skull', {'rotation': str(p.rng.randint(0, 15))})
def pote(p, x, y, z): p.set(x, y, z, 'minecraft:decorated_pot', {'facing': p.rng.choice(['north', 'south', 'east', 'west']), 'cracked': 'false', **WL})
def barril(p, x, y, z): p.set(x, y, z, 'minecraft:barrel', {'facing': 'up', 'open': 'false'})

def lustre(p, x, z, voltas=2):
    """lustre: corrente descendo do teto e lanterna pendurada (luz de teto)"""
    top = p.size[1] - 2
    for k in range(voltas): corrente(p, x, top - k, z)
    lanterna(p, x, top - voltas, z, True)

def arandela(p, x, z, facing, y=3):
    """luz de parede: laje presa na parede com lanterna em cima"""
    laje(p, x, y, z, 'top', 'minecraft:polished_deepslate_slab'); lanterna(p, x, y + 1, z)

def faixa(p, y=5, bloco=TIJOLO):
    """faixa de tijolos de ametista contornando as paredes"""
    sx, _, sz = p.size
    for x in range(sx):
        for z in (0, sz - 1):
            if p.get(x, y, z) != 'minecraft:air': p.set(x, y, z, bloco)
    for z in range(sz):
        for x in (0, sx - 1):
            if p.get(x, y, z) != 'minecraft:air': p.set(x, y, z, bloco)

def piso_xadrez(p, x0, z0, x1, z1, a=POLIDA, b='minecraft:polished_deepslate'):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1): p.set(x, 0, z, a if (x + z) % 2 else b)

def borda_piso(p, bloco=TIJOLO):
    sx, _, sz = p.size
    for x in range(1, sx - 1):
        p.set(x, 0, 1, bloco); p.set(x, 0, sz - 2, bloco)
    for z in range(1, sz - 1):
        p.set(1, 0, z, bloco); p.set(sx - 2, 0, z, bloco)

def prateleira(p, x0, x1, z, y, lado):
    """prateleira na parede (lajes) com velas, potes e livros por cima"""
    for x in range(x0, x1 + 1):
        laje(p, x, y, z, 'top', 'minecraft:polished_deepslate_slab')
        r = p.rng.random()
        if r < 0.35: vela(p, x, y + 1, z)
        elif r < 0.55: pote(p, x, y + 1, z)
        elif r < 0.7: p.set(x, y + 1, z, 'minecraft:amethyst_cluster', {'facing': 'up', **WL})

def coluna(p, x, z, h, base=ENTALHADA):
    p.set(x, 1, z, base)
    for y in range(2, 1 + h): p.set(x, y, z, POLIDA if y % 3 else ENTALHADA)

# ======================================================================= VESTÍBULO (peça inicial)
CAMINHO_PASSOS = 3          # quantos trechos do caminho principal até a arena
# caminho principal com 3 andares: A (vestíbulo, trechos 1-2) -> escadaria -> B (trecho 3) -> escadaria -> C (trecho 4 e arena)
# (1.8.4) o jogo só aceita peças até 116 blocos do centro: o caminho desce por ESCADAS EM CARACOL, que dobram 90° e ocupam
# só 7x7 blocos, então o caminho se dobra em vez de seguir reto e a arena sempre cabe.
ANDAR_DO_CAMINHO = {1: 'a', 2: 'b', 3: 'c'}
PROXIMO = {1: 'escadaria_1', 2: 'escadaria_2', 3: 'arena'}
DESNIVEL = 14               # diferença de altura entre andares

def vestibulo():
    p = Piece('vestibule', 11, 7, 11, 5); w = walls(p.rng)
    p.shell(w, FLOOR, CEIL); faixa(p, 4)
    piso_xadrez(p, 1, 1, 9, 9); borda_piso(p)
    for (x, z) in ((2, 2), (8, 2), (2, 8), (8, 8)): coluna(p, x, z, 4)
    # fonte de cristal no centro: bacia de tijolos com água e um cristal
    for (x, z) in ((4, 4), (5, 4), (6, 4), (4, 5), (6, 5), (4, 6), (5, 6), (6, 6)): laje(p, x, 1, z, 'bottom')
    p.set(5, 1, 5, 'minecraft:water', {'level': '0'}); p.set(5, 0, 5, GEODO)
    lustre(p, 5, 5, 1)
    p.chest(9, 1, 5, 'west'); barril(p, 9, 1, 4); pote(p, 9, 1, 6)
    arandela(p, 1, 3, 'east'); arandela(p, 1, 7, 'east')
    for z in (1, 9): p.set(1, 1, z, STANDARD, {'facing': 'east'})
    p.door(5, 0, 'north', pool='caminho_1', prio=10)      # caminho principal: montado antes de tudo
    p.door(10, 5, 'east', pool='corridors'); p.door(0, 5, 'west', pool='corridors'); p.door(5, 10, 'south', pool='corridors')
    arquitetura(p, lampadas=4, pilastras=0, teto=False)
    return p.save()

# ======================================================================= CAMINHO PRINCIPAL (leva à arena)
def caminho(i):
    nome = 'path_%d' % i
    p = Piece(nome, 7, 7, 21, 100 + i); w = walls(p.rng)
    p.shell(w, FLOOR, CEIL); faixa(p, 4)
    for z in range(1, 20):                                      # passadeira roxa com borda de tijolos
        p.set(1, 0, z, TIJOLO); p.set(5, 0, z, TIJOLO)
        p.set(3, 0, z, POLIDA if z % 4 else ENTALHADA); tapete(p, 3, z, 'purple' if z % 4 else 'magenta')
    for z in (3, 9, 15):                                        # colunas e arandelas alternadas
        coluna(p, 1, z, 4); coluna(p, 5, z, 4)
    for z in (6, 12, 18):
        arandela(p, 1, z, 'east'); arandela(p, 5, z, 'west')
    for z in (4, 10, 16): lustre(p, 3, z, 1)
    for z in (7, 13):
        p.set(0, 3, z, 'minecraft:amethyst_block'); p.cluster(1, 3, z, 'east')
        p.set(6, 3, z, 'minecraft:amethyst_block'); p.cluster(5, 3, z, 'west')
    if p.rng.random() < 0.5: p.spirit(3, 3, 10)
    if p.rng.random() < 0.5: p.mob(3, 1, 14 if i % 2 else 6, 'amethyst_skeleton')
    proximo = PROXIMO[i]
    p.door(3, 20, 'south', entry=True)
    p.door(3, 0, 'north', pool=proximo, prio=10)
    lado = 'east' if i % 2 else 'west'                           # um desvio para o labirinto em cada trecho
    p.door(6 if lado == 'east' else 0, 10, lado, pool='corridors')
    arquitetura(p, lampadas=6, pilastras=0, teto=False)
    return p.save()

# ======================================================================= CORREDOR
def corridor():
    """corredor (1.8.5): abóbada com arcos a cada 4 blocos, piso de ladrilhos com passadeira, lâmpadas nas paredes,
    nichos com potes e ossos, sanca e um pouco de ruína (tijolos rachados, teias)"""
    p = Piece('corridor_' + ANDAR, 5, 6, 13, 21 + ord(ANDAR)); w = walls(p.rng)
    p.shell(w, FLOOR, CEIL)
    p.box(1, 1, 0, 3, 4, 0, 'minecraft:air'); p.box(1, 1, 12, 3, 4, 12, 'minecraft:air')
    for z in range(1, 12):
        p.set(1, 0, z, TIJOLO); p.set(3, 0, z, TIJOLO)
        p.set(2, 0, z, ENTALHADA if z % 4 == 2 else LADRILHO)
        if z % 4 != 2: tapete(p, 2, z, 'purple')
    for z in (2, 6, 10):                                        # arcos: pilares nas paredes e verga entalhada
        for x in (0, 4): pilar(p, x, 1, z); pilar(p, x, 2, z); pilar(p, x, 3, z)
        escada(p, 1, 4, z, 'west', 'top'); escada(p, 3, 4, z, 'east', 'top'); p.set(2, 4, z, ENTALHADA)
    for z in (4, 8):                                             # lâmpadas embutidas (alternando os lados)
        p.set(0 if z == 4 else 4, 3, z, LAMPADA)
    lanterna(p, 2, 3, 6, True) if p.rng.random() < 0.6 else None
    nicho_x = 0 if p.rng.random() < 0.5 else 4                    # nicho na parede com pote/caveira
    nz = p.rng.choice((4, 8)); nicho_x = 4 if nz == 4 else 0
    p.set(nicho_x, 1, nz, 'minecraft:air'); p.set(nicho_x, 2, nz, 'minecraft:air'); p.set(nicho_x, 3, nz, ENTALHADA)
    (pote if p.rng.random() < 0.5 else caveira)(p, nicho_x, 1, nz)
    if p.rng.random() < 0.5: p.set(1, 3, 3, 'minecraft:cobweb')
    if p.rng.random() < 0.4: p.set(3, 3, 9, 'minecraft:cobweb')
    if p.rng.random() < 0.3: caveira(p, 3, 1, 11)
    if p.rng.random() < 0.3: p.set(1, 1, 9, 'minecraft:amethyst_cluster', {'facing': 'up', **WL})
    for z in range(1, 12):                                       # paredes: rodapé de tijolos, alguns rachados
        for x in (0, 4):
            if p.get(x, 1, z) in PEDRA_PAREDE: p.set(x, 1, z, RACHADO if p.rng.random() < 0.25 else TIJOLO)
            if p.get(x, 4, z) in PEDRA_PAREDE: p.set(x, 4, z, POLIDA)
    if p.rng.random() < 0.03: p.mob(2, 1, 8, 'amethyst_skeleton')
    p.door(2, 0, 'north', entry=True); p.door(2, 12, 'south', pool='rooms')
    return p.save()

# ======================================================================= ENCRUZILHADA
def junction():
    p = Piece('junction_' + ANDAR, 9, 7, 9, 31 + ord(ANDAR)); w = walls(p.rng)
    p.shell(w, FLOOR, CEIL); faixa(p, 4)
    for x in range(1, 8):                                       # estrela de ametista no piso
        for z in range(1, 8):
            d = abs(x - 4) + abs(z - 4)
            p.set(x, 0, z, ENTALHADA if d == 0 else POLIDA if d <= 2 else TIJOLO if d == 3 else FLOOR)
    for (x, z) in ((2, 2), (6, 2), (2, 6), (6, 6)): coluna(p, x, z, 5)
    p.set(4, 1, 4, BRAZIER)
    lustre(p, 2, 4, 1); lustre(p, 6, 4, 1)
    if p.rng.random() < 0.5: p.spirit(4, 3, 4)
    if p.rng.random() < 0.15: p.mob(4, 1, 6, 'geode_golem')
    p.door(4, 0, 'north', entry=True)
    p.door(8, 4, 'east', pool='corridors'); p.door(4, 8, 'south', pool='corridors'); p.door(0, 4, 'west', pool='corridors')
    arquitetura(p, lampadas=4, pilastras=0, teto=False)
    return p.save()

# ======================================================================= SALAS
SALA_ALTURA = 11

# criaturas de cada tipo de sala: (tipo, quantidade mín, máx)
CRIATURAS = {'room_cage': [('amethyst_skeleton', 1, 1)], 'room_archive': [('phantom_sentinel', 0, 1)],
             'room_treasury': [('geode_golem', 1, 1)], 'room_garden': [('crystal_spider', 0, 1)],
             'room_chapel': [('phantom_sentinel', 1, 1)], 'room_crypt': [('crystal_spider', 1, 1), ('amethyst_skeleton', 0, 1)],
             'room_alchemy': [('crystal_spider', 0, 1)], 'room_dining': [('amethyst_skeleton', 0, 1)]}

def anel(p):
    """decora a faixa nova entre a parede e o miolo da sala (19x19): colunas nos cantos, arandelas, teias e as criaturas"""
    sx, sy, sz = p.size
    def livre(x, z, h=4): return all(p.get(x, y, z) == 'minecraft:air' for y in range(1, 1 + h))
    for x in range(2, sx - 2):                                # piso da faixa nova em ladrilhos de ametista
        for z in range(2, sz - 2):
            if (x in (2, 3, sx - 4, sx - 3) or z in (2, 3, sz - 4, sz - 3)) and p.get(x, 0, z) in ('minecraft:deepslate_tiles', 'minecraft:polished_deepslate'):
                p.set(x, 0, z, LADRILHO)
    for (x, z) in ((3, 3), (15, 3), (3, 15), (15, 15)):       # colunas de pilar polido com capitel entalhado
        if livre(x, z, sy - 2):
            for y in range(1, sy - 2): pilar(p, x, y, z)
            p.set(x, sy - 2, z, ENTALHADA); p.set(x, 1, z, ENTALHADA)
    arquitetura(p, lampadas=6, pilastras=0)
    for (x, z) in ((2, 2), (16, 2), (2, 16), (16, 16)):
        if p.rng.random() < 0.5 and p.get(x, sy - 2, z) == 'minecraft:air': p.set(x, sy - 2, z, 'minecraft:cobweb')
    base = p.name.rsplit('_', 1)[0]
    lugares = [(x, z) for x in range(4, 15) for z in range(4, 15) if livre(x, z, 3) and p.get(x, 0, z) != 'minecraft:water']
    p.rng.shuffle(lugares)
    for (kind, lo, hi) in CRIATURAS.get(base, []):
        for _ in range(p.rng.randint(lo, hi)):
            if lugares:
                x, z = lugares.pop(); p.mob(x, 2 if kind == 'phantom_sentinel' else 1, z, kind)

def room_base(name, seed, piso=True):
    """sala de 19x11x19; o conteúdo é desenhado no plano antigo de 15x15 e esticado (ver esticar)"""
    nome = name + '_' + ANDAR
    p = Piece(nome, 19, SALA_ALTURA, 19, seed + {'a': 0, 'b': 1000, 'c': 2000}[ANDAR]); w = walls(p.rng)
    p.shell(w, FLOOR, CEIL)
    if piso:
        piso_xadrez(p, 2, 2, 16, 16, 'minecraft:deepslate_tiles', 'minecraft:polished_deepslate'); borda_piso(p)
    p.mapa = True; p.ao_salvar = anel
    for (x, z) in ((2, 2), (12, 2), (2, 12), (12, 12)): p.set(x, 1, z, BRAZIER)
    p.door(7, 0, 'north', entry=True)
    return p

def room_cage():                                             # prisão: celas com correntes, ossos e um cristal selado no meio
    p = room_base('room_cage', 41)
    piso_xadrez(p, 2, 2, 12, 12, 'minecraft:polished_deepslate', 'minecraft:cracked_deepslate_tiles')
    # cela central com o cristal selado
    p.box(5, 0, 5, 9, 0, 9, GEODO)
    cells = [(x, y, z) for y in range(1, 5) for x in range(5, 10) for z in range(5, 10) if x in (5, 9) or z in (5, 9)]
    bars(p, cells); p.box(5, 5, 5, 9, 5, 9, LAJE, {'type': 'bottom', **WL})
    p.box(6, 1, 6, 8, 4, 8, 'minecraft:air')
    for y in range(1, 4): p.set(7, y, 7, 'minecraft:amethyst_block')
    p.cluster(7, 4, 7, 'up'); p.cluster(6, 1, 6); p.cluster(8, 1, 8)
    # celas pequenas nas paredes laterais (3 de cada lado)
    for zc in (3, 7, 11):
        for (xw, xb) in ((1, 3), (13, 11)):
            if zc == 7 and xw == 13: continue                      # porta leste
            cel = [(xb, y, z) for y in range(1, 4) for z in range(zc - 1, zc + 2)]
            bars(p, cel)
            p.set(xw, 1, zc, 'minecraft:bone_block', {'axis': 'y'}) if p.rng.random() < 0.5 else caveira(p, xw, 1, zc)
            if p.rng.random() < 0.6: p.set(xw, 2, zc - 1, 'minecraft:cobweb')
            for y in (4, 5): corrente(p, xw + (1 if xw == 1 else -1), y, zc)
    lustre(p, 4, 4, 1); lustre(p, 10, 10, 1)
    p.chest(7, 1, 12, 'north')
    p.set(4, 1, 12, 'minecraft:lectern', {'facing': 'north', 'has_book': 'false', 'powered': 'false'})
    barril(p, 10, 1, 12)
    p.door(14, 7, 'east', pool='corridors')
    return p.save()

def room_archive():                                          # biblioteca: estantes, mesas de leitura com velas e um tapete central
    p = room_base('room_archive', 51)
    piso_xadrez(p, 2, 2, 12, 12, POLIDA, 'minecraft:polished_deepslate')
    for z in range(2, 13):                                       # estantes nas paredes (com estantes entalhadas misturadas)
        for y in range(1, 8):
            if z == 7: continue
            for x, f in ((1, 'east'), (13, 'west')):
                if p.rng.random() < 0.25: p.set(x, y, z, 'minecraft:chiseled_bookshelf', {'facing': f, **{'slot_%d_occupied' % k: 'true' if p.rng.random() < 0.6 else 'false' for k in range(6)}})
                else: p.set(x, y, z, ESTANTE if p.rng.random() < 0.4 else 'minecraft:bookshelf')
    for x in (4, 10):                                            # estantes centrais
        for z in range(4, 11, 2):
            for y in range(1, 4): p.set(x, y, z, ESTANTE if (y + z) % 2 else 'minecraft:bookshelf')
            vela(p, x, 4, z)
    for z in range(2, 13): tapete(p, 7, z)
    for (x, z) in ((6, 5), (8, 9)):                              # mesas de leitura
        laje(p, x, 1, z, 'top'); vela(p, x, 2, z, 2)
        escada(p, x, 1, z - 1, 'south'); escada(p, x, 1, z + 1, 'north')
    p.set(7, 1, 11, 'minecraft:lectern', {'facing': 'north', 'has_book': 'false', 'powered': 'false'})
    p.set(7, 1, 3, 'minecraft:enchanting_table')
    p.chest(6, 1, 13, 'north'); p.chest(8, 1, 13, 'north')
    p.spirit(5, 3, 7); p.spirit(9, 3, 7)
    lustre(p, 7, 5, 2); lustre(p, 7, 9, 2)
    p.set(7, 9, 7, 'minecraft:amethyst_block'); p.cluster(7, 8, 7, 'down')
    return p.save()

def room_treasury():                                         # tesouraria: pedestal com baú rico, montes de ouro, potes e estandartes
    p = room_base('room_treasury', 61)
    piso_xadrez(p, 2, 2, 12, 12, POLIDA, 'minecraft:calcite')
    p.box(5, 0, 5, 9, 0, 9, 'minecraft:calcite'); p.box(6, 1, 6, 8, 1, 8, ENTALHADA)
    for (x, z, f) in ((7, 5, 'south'), (7, 9, 'north'), (5, 7, 'east'), (9, 7, 'west')): escada(p, x, 1, z, f)
    p.chest(7, 2, 7, 'north', LOOT_RICH)
    p.set(6, 2, 6, BRAZIER); p.set(8, 2, 8, BRAZIER)
    for (x, z) in ((2, 5), (2, 9), (12, 5), (12, 9)):            # montes de ouro e potes
        p.set(x, 1, z, 'minecraft:raw_gold_block' if p.rng.random() < 0.5 else 'minecraft:gold_block')
        pote(p, x, 2, z)
    for x in (4, 10):
        pote(p, x, 1, 2); pote(p, x, 1, 12)
    for x in (3, 11):
        p.set(x, 1, 3, STANDARD, {'facing': 'south'}); p.set(x, 1, 11, STANDARD, {'facing': 'north'})
    p.chest(1, 1, 4, 'east'); p.chest(13, 1, 10, 'west')
    p.set(7, 1, 13, THRONE, {'facing': 'north'})
    for z in range(10, 13): tapete(p, 7, z, 'magenta')
    p.spirit(4, 3, 7); p.spirit(10, 3, 7); p.spirit(7, 4, 11)
    lustre(p, 4, 4, 2); lustre(p, 10, 4, 2); lustre(p, 4, 10, 2); lustre(p, 10, 10, 2)
    p.door(7, 14, 'south', pool='corridors')
    return p.save()

def room_garden():                                           # jardim de cristal: musgo, azaleias, lago e cristal gigante
    p = room_base('room_garden', 71, piso=False)
    for x in range(1, 14):
        for z in range(1, 14):
            r = p.rng.random()
            if r < 0.16: p.set(x, 0, z, 'minecraft:amethyst_block'); p.cluster(x, 1, z, 'up', 'amethyst_cluster' if p.rng.random() < 0.5 else 'medium_amethyst_bud')
            elif r < 0.26: p.set(x, 0, z, 'minecraft:calcite')
            elif r < 0.6:
                p.set(x, 0, z, 'minecraft:moss_block')
                q = p.rng.random()
                if q < 0.35: p.set(x, 1, z, 'minecraft:moss_carpet')
                elif q < 0.45: p.set(x, 1, z, 'minecraft:azalea' if p.rng.random() < 0.5 else 'minecraft:flowering_azalea')
            if p.rng.random() < 0.1: p.set(x, 9, z, 'minecraft:amethyst_block'); p.cluster(x, 8, z, 'down')
            elif p.rng.random() < 0.04: p.set(x, 9, z, 'minecraft:spore_blossom')
    for x in range(9, 12):                                       # laguinho
        for z in range(9, 12):
            p.set(x, 0, z, 'minecraft:water', {'level': '0'}); p.set(x, 1, z, 'minecraft:air')
    for (x, z) in ((8, 10), (12, 10), (10, 8), (10, 12)): p.set(x, 0, z, GEODO)
    for (x, z) in ((7, 7),):                                     # cristal gigante no centro
        for y in range(1, 5): p.set(x, y, z, 'minecraft:amethyst_block')
        for (dx, dz, f) in ((1, 0, 'east'), (-1, 0, 'west'), (0, 1, 'south'), (0, -1, 'north')): p.cluster(x + dx, 3, z + dz, f)
        p.cluster(x, 5, z, 'up')
    p.box(6, 1, 1, 8, 4, 2, 'minecraft:air')                     # caminho livre da porta
    for z in range(1, 3):
        for x in range(6, 9): p.set(x, 0, z, POLIDA)
    lustre(p, 4, 4, 1); lustre(p, 10, 4, 1)
    p.set(2, 1, 10, 'minecraft:potted_flowering_azalea_bush'); p.set(3, 1, 12, 'minecraft:potted_azalea_bush')
    p.chest(12, 1, 2, 'west')
    p.door(0, 7, 'west', pool='corridors')
    return p.save()

def room_chapel():                                           # capela: bancos virados para o altar, vitrais e velas
    p = room_base('room_chapel', 81)
    piso_xadrez(p, 2, 2, 12, 12, POLIDA, 'minecraft:polished_deepslate')
    for z in range(1, 14): tapete(p, 7, z)
    for z in range(4, 11, 2):                                    # fileiras de bancos (escadas viradas para o sul)
        for x in list(range(3, 6)) + list(range(9, 12)): escada(p, x, 1, z, 'north')
    p.box(4, 0, 11, 10, 0, 13, ENTALHADA)                       # presbitério
    p.set(7, 1, 12, ALTAR)
    for x in (5, 9): p.set(x, 1, 12, STANDARD, {'facing': 'north'})
    for x in (4, 6, 8, 10): vela(p, x, 1, 13, 4)
    for z in (3, 6, 9):                                          # vitrais roxos nas paredes laterais
        for y in (2, 3, 4):
            p.set(0, y, z, 'minecraft:purple_stained_glass'); p.set(14, y, z, 'minecraft:purple_stained_glass')
    for z in (4, 8): arandela(p, 1, z, 'east'); arandela(p, 13, z, 'west')
    lustre(p, 7, 5, 2); lustre(p, 7, 9, 2)
    p.chest(13, 1, 12, 'west')
    p.door(14, 2, 'east', pool='corridors')
    return p.save()

def room_crypt():                                            # cripta: sarcófagos de ametista, ossos, teias e velas
    p = room_base('room_crypt', 91)
    piso_xadrez(p, 2, 2, 12, 12, 'minecraft:cracked_deepslate_tiles', 'minecraft:polished_deepslate')
    for (x0, z0) in ((3, 3), (3, 9), (9, 3), (9, 9)):           # sarcófago: base polida, tampa de laje e velas na cabeceira
        for dz in range(3):
            p.set(x0, 1, z0 + dz, POLIDA); p.set(x0 + 1, 1, z0 + dz, POLIDA)
            laje(p, x0, 2, z0 + dz, 'bottom'); laje(p, x0 + 1, 2, z0 + dz, 'bottom')
        p.set(x0, 2, z0, ENTALHADA); p.set(x0 + 1, 2, z0, ENTALHADA)
        vela(p, x0, 3, z0); vela(p, x0 + 1, 3, z0)
    for _ in range(8):
        x, z = p.rng.randint(2, 12), p.rng.randint(2, 12)
        if p.get(x, 1, z) == 'minecraft:air': p.set(x, 1, z, p.rng.choice(['minecraft:cobweb', 'minecraft:bone_block', 'minecraft:skeleton_skull']))
    for (x, z) in ((1, 4), (1, 10), (13, 4), (13, 10)):          # nichos com caveiras
        caveira(p, x, 2, z); p.set(x, 1, z, 'minecraft:bone_block', {'axis': 'y'})
    for y in range(7, 10): p.set(2, y, 7, 'minecraft:cobweb'); p.set(12, y, 7, 'minecraft:cobweb')
    lustre(p, 7, 7, 2)
    p.chest(7, 1, 13, 'north')
    p.spirit(7, 3, 4)
    p.door(0, 7, 'west', pool='corridors')
    return p.save()

def room_alchemy():                                          # laboratório: suportes de poção, caldeirões, barris e prateleiras
    p = room_base('room_alchemy', 101)
    piso_xadrez(p, 2, 2, 12, 12, 'minecraft:polished_deepslate', 'minecraft:deepslate_tiles')
    for x in range(3, 12):                                       # bancada central
        laje(p, x, 1, 7, 'top')
        r = p.rng.random()
        if r < 0.35: p.set(x, 2, 7, 'minecraft:brewing_stand', {'has_bottle_0': 'false', 'has_bottle_1': 'false', 'has_bottle_2': 'false'})
        elif r < 0.6: vela(p, x, 2, 7)
        elif r < 0.75: pote(p, x, 2, 7)
    for (x, z) in ((3, 3), (11, 3), (3, 11), (11, 11)): p.set(x, 1, z, 'minecraft:water_cauldron', {'level': '3'})
    for x in range(2, 13): barril(p, x, 1, 13) if p.rng.random() < 0.5 else None
    prateleira(p, 2, 12, 1, 3, 'south'); prateleira(p, 2, 6, 13, 3, 'north'); prateleira(p, 8, 12, 13, 3, 'north')
    for z in (4, 10): p.set(1, 1, z, 'minecraft:bookshelf'); p.set(1, 2, z, 'minecraft:bookshelf')
    p.set(13, 1, 7, 'minecraft:enchanting_table') if p.rng.random() < 0.5 else p.set(13, 1, 7, 'minecraft:crafting_table')
    p.cluster(4, 2, 3, 'up'); p.cluster(10, 2, 11, 'up')
    lustre(p, 5, 7, 2); lustre(p, 9, 7, 2)
    p.chest(2, 1, 7, 'east')
    p.door(7, 14, 'south', pool='corridors')
    return p.save()

def room_dining():                                           # refeitório: mesa comprida, bancos, fornos e barris
    p = room_base('room_dining', 111)
    piso_xadrez(p, 2, 2, 12, 12, POLIDA, 'minecraft:polished_deepslate')
    for z in range(3, 12):                                       # mesa comprida no meio, com bancos dos dois lados
        laje(p, 7, 1, z, 'top'); escada(p, 6, 1, z, 'east'); escada(p, 8, 1, z, 'west')
        r = p.rng.random()
        if r < 0.3: vela(p, 7, 2, z)
        elif r < 0.4: p.set(7, 2, z, 'minecraft:purple_candle_cake', {'lit': 'true'})
        elif r < 0.55: pote(p, 7, 2, z)
    for z in (3, 5, 9, 11):
        p.set(1, 1, z, 'minecraft:smoker' if z % 4 == 1 else 'minecraft:furnace', {'facing': 'east', 'lit': 'false'})
    for z in range(3, 12):
        if p.rng.random() < 0.5: barril(p, 13, 1, z)
        if p.rng.random() < 0.3: barril(p, 13, 2, z)
    prateleira(p, 3, 11, 13, 3, 'north')
    lustre(p, 7, 4, 2); lustre(p, 7, 7, 2); lustre(p, 7, 10, 2)
    p.chest(3, 1, 13, 'north')
    p.door(14, 7, 'east', pool='corridors')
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



# ======================================================================= ESCADARIAS (ligam os andares)
def escada_reta(nome, de_cima, para, prio=0, seed=7):
    """escadaria reta de 7 x 21 x 22: patamar de cima (chão y=14), rampa de 14 degraus, patamar de baixo (chão y=0).
    de_cima=True: entra por cima e o próximo pool fica embaixo (desce); False: entra por baixo (sobe)."""
    p = Piece(nome, 7, DESNIVEL + 7, 22, seed); w = walls(p.rng); H = DESNIVEL + 7
    p.box(0, 0, 0, 6, H - 1, 21, 'minecraft:deepslate_tiles')
    for x in range(7):
        for y in range(H):
            for z in range(22): p.set(x, y, z, w())
    def chao(z): return DESNIVEL if z <= 3 else 0 if z >= 18 else DESNIVEL - (z - 3)
    for z in range(1, 21):
        f = chao(z)
        for x in range(1, 6):
            if 4 <= z <= 17: escada(p, x, f, z, 'north', bloco=ESC if x in (1, 5) else 'minecraft:polished_deepslate_stairs')
            else: p.set(x, f, z, POLIDA if (x + z) % 2 else 'minecraft:polished_deepslate')
            for y in range(f + 1, f + 6): p.set(x, y, z, 'minecraft:air')
        for x in (0, 6):
            if p.get(x, f + 4, z) != 'minecraft:air': p.set(x, f + 4, z, TIJOLO)
    for z in (2, 7, 12, 17, 20):
        f = chao(z); lanterna(p, 3, f + 5, z, True)
    for z in (6, 11, 16):
        f = chao(z); p.set(0, f + 2, z, 'minecraft:amethyst_block'); p.cluster(1, f + 2, z, 'east')
    if p.rng.random() < 0.15: p.mob(3, DESNIVEL + 1, 2, 'amethyst_skeleton')
    topo = dict(x=3, z=0, facing='north', y0=DESNIVEL + 1); baixo = dict(x=3, z=21, facing='south', y0=1)
    entrada, saida = (topo, baixo) if de_cima else (baixo, topo)
    p.door(entrada['x'], entrada['z'], entrada['facing'], entry=True, y0=entrada['y0'])
    p.door(saida['x'], saida['z'], saida['facing'], pool=para, prio=prio, y0=saida['y0'])
    return p.save()

ANEL = [(1, 1), (2, 1), (3, 1), (4, 1), (5, 1), (5, 2), (5, 3), (5, 4), (5, 5), (4, 5), (3, 5), (2, 5), (1, 5), (1, 4), (1, 3), (1, 2)]
def escada_caracol(nome, de_cima, para, seed=9, prio=0):
    """escada em caracol num poço de 7 x 21 x 7: uma volta em torno de um pilar de ametista, de y=0 até y=14"""
    H = DESNIVEL + 7; p = Piece(nome, 7, H, 7, seed); w = walls(p.rng)
    for x in range(7):
        for y in range(H):
            for z in range(7): p.set(x, y, z, w())
    for (x, z) in ANEL:
        for y in range(1, H - 1): p.set(x, y, z, 'minecraft:air')
    for y in range(0, H - 1):
        for x in range(2, 5):
            for z in range(2, 5): p.set(x, y, z, ENTALHADA if y % 4 == 0 else POLIDA)
    for i, (x, z) in enumerate(ANEL):
        h = 0 if i == 0 else DESNIVEL if i == 15 else i
        for y in range(0, h): p.set(x, y, z, 'minecraft:polished_deepslate')
        if 1 <= i <= 14:
            nx, nz = ANEL[i + 1]; f = 'east' if nx > x else 'west' if nx < x else 'south' if nz > z else 'north'
            escada(p, x, h, z, f)
        else: p.set(x, h, z, POLIDA)
    for (x, z, y) in ((3, 0, 5), (6, 3, 10), (3, 6, 15), (0, 3, 18)): p.set(x, y, z, 'minecraft:amethyst_block')
    for (x, y, z) in ((2, 6, 2), (4, 11, 4), (2, 16, 4)): p.set(x, y, z, 'minecraft:amethyst_block')
    for (x, z) in ((1, 1), (5, 5)): lanterna(p, x, H - 2, z, True)
    lanterna(p, 5, H - 2, 1, True); lanterna(p, 1, H - 2, 5, True)
    baixo = dict(x=1, z=0, facing='north', y0=1); topo = dict(x=0, z=2, facing='west', y0=DESNIVEL + 1)
    entrada, saida = (topo, baixo) if de_cima else (baixo, topo)
    p.door(entrada['x'], entrada['z'], entrada['facing'], w=1, entry=True, y0=entrada['y0'])
    p.door(saida['x'], saida['z'], saida['facing'], w=1, pool=para, y0=saida['y0'], prio=prio)
    return p.save()

# ======================================================================= montagem das peças de todos os andares
SALAS = {'a': [('room_archive', 3), ('room_chapel', 3), ('room_dining', 3), ('room_garden', 2), ('junction', 3)],
         'b': [('room_cage', 3), ('room_alchemy', 3), ('room_treasury', 2), ('room_archive', 1), ('room_dining', 1), ('junction', 3)],
         'c': [('room_crypt', 3), ('room_cage', 2), ('room_treasury', 2), ('room_garden', 1), ('room_chapel', 1), ('junction', 3)]}
FUNCOES = {'room_cage': lambda: room_cage(), 'room_archive': lambda: room_archive(), 'room_treasury': lambda: room_treasury(),
           'room_garden': lambda: room_garden(), 'room_chapel': lambda: room_chapel(), 'room_crypt': lambda: room_crypt(),
           'room_alchemy': lambda: room_alchemy(), 'room_dining': lambda: room_dining(), 'junction': lambda: junction()}
PIECES = []
ANDAR = 'a'; PIECES.append(vestibulo())
for i in range(1, CAMINHO_PASSOS + 1):
    ANDAR = ANDAR_DO_CAMINHO[i]; PIECES.append(caminho(i))
ANDAR = 'c'; PIECES.append(arena())
for ANDAR in 'abc':
    PIECES.append(corridor())
    for n, _ in SALAS[ANDAR]: PIECES.append(FUNCOES[n]())
PIECES += [escada_caracol('stairs_main_1', True, 'caminho_2', prio=10, seed=201), escada_caracol('stairs_main_2', True, 'caminho_3', prio=10, seed=202)]
DESCE = {'a': 'b', 'b': 'c'}; SOBE = {'b': 'a', 'c': 'b'}
for de, para in DESCE.items():
    PIECES += [escada_reta('stairs_down_%s%s' % (de, para), True, 'corridors_' + para, seed=210 + ord(de)),
               escada_caracol('spiral_down_%s%s' % (de, para), True, 'corridors_' + para, seed=220 + ord(de))]
for de, para in SOBE.items():
    PIECES += [escada_reta('stairs_up_%s%s' % (de, para), False, 'corridors_' + para, seed=230 + ord(de)),
               escada_caracol('spiral_up_%s%s' % (de, para), False, 'corridors_' + para, seed=240 + ord(de))]
PIECES += [rubble_end(), alcove()]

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
pool('escadaria_1', [('stairs_main_1', 1)]); pool('escadaria_2', [('stairs_main_2', 1)])
pool('arena', [('arena', 1)])
pool('ends', [('rubble_end', 1)])
pool('alcoves', [('alcove', 1)])
for a in 'abc':                                          # cada andar tem os seus corredores (com escadas para cima/baixo) e salas
    esc = []
    if a in DESCE: esc += [('stairs_down_%s%s' % (a, DESCE[a]), 1), ('spiral_down_%s%s' % (a, DESCE[a]), 1)]
    if a in SOBE: esc += [('stairs_up_%s%s' % (a, SOBE[a]), 1), ('spiral_up_%s%s' % (a, SOBE[a]), 1)]
    pool('corridors_' + a, [('corridor_' + a, 5)] + esc, POOL + 'ends')     # no limite de profundidade o jogo usa a reserva
    pool('rooms_' + a, [(n + '_' + a, w) for n, w in SALAS[a]], POOL + 'alcoves')
for velho in ('corridors', 'rooms'):
    f = os.path.join(DATA, 'worldgen/template_pool/geode_sanctuary/%s.json' % velho)
    if os.path.exists(f): os.remove(f)
# max_distance_from_center: 116 + 12 do 'bury' = 128, o máximo que o jogo aceita
wj('worldgen/structure/geode_sanctuary.json', {
    'type': 'minecraft:jigsaw', 'biomes': '#' + NS + ':has_geode_sanctuary', 'step': 'underground_structures',
    # (1.8.7) as criaturas voltam a nascer dentro das peças do santuário (como os blazes na fortaleza do Nether):
    # o jogo usa esta lista no lugar dos monstros normais. As que nascem assim somem quando o jogador vai para longe.
    'spawn_overrides': {'monster': {'bounding_box': 'piece', 'spawns': [
        {'type': NS + ':amethyst_skeleton', 'weight': 40, 'count': {'type': 'minecraft:uniform', 'min_inclusive': 1, 'max_inclusive': 2}},
        {'type': NS + ':crystal_spider', 'weight': 25, 'count': {'type': 'minecraft:uniform', 'min_inclusive': 1, 'max_inclusive': 2}},
        {'type': NS + ':phantom_sentinel', 'weight': 15, 'count': 1},
        {'type': NS + ':geode_golem', 'weight': 6, 'count': 1}]}},
    'terrain_adaptation': 'bury', 'start_pool': POOL + 'start', 'size': 16,
    'start_height': {'type': 'minecraft:uniform', 'min_inclusive': {'absolute': -12}, 'max_inclusive': {'absolute': 4}},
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
def baus(nome, rolls, itens, selo):
    pools = [{'rolls': {'type': 'minecraft:uniform', 'min': rolls[0], 'max': rolls[1]}, 'entries': itens}]
    if selo: pools.append({'rolls': 1, 'conditions': [{'condition': 'minecraft:random_chance', 'chance': selo}], 'entries': [item(NS + ':geode_seal', 1)]})
    wj('loot_table/chests/' + nome + '.json', {'type': 'minecraft:chest', 'pools': pools})
arma = [{'function': 'minecraft:enchant_randomly'}, {'function': 'minecraft:set_damage', 'damage': {'type': 'minecraft:uniform', 'min': 0.4, 'max': 0.9}}]
# andar de cima (biblioteca, capela, refeitório, jardim): livros, velas, mantimentos e pouco metal
baus('geode_sanctuary_a', (4, 7), [
    item('minecraft:amethyst_shard', 20, 3, 9), item(NS + ':amethyst_fragment', 12, 1, 3), item('minecraft:book', 12, 1, 4),
    item('minecraft:book', 6, 1, 1, ench), item('minecraft:paper', 8, 2, 6), item('minecraft:candle', 8, 1, 4),
    item('minecraft:bread', 10, 2, 5), item('minecraft:baked_potato', 6, 2, 5), item('minecraft:calcite', 8, 2, 8),
    item('minecraft:iron_ingot', 5, 1, 3), item('minecraft:experience_bottle', 4, 1, 3), item(NS + ':amethyst_apple', 1)], 0.1)
# andar do meio (prisão, laboratório, arquivo): metal, redstone, pó de luz, poções e cristais
baus('geode_sanctuary_b', (4, 8), [
    item('minecraft:amethyst_shard', 14, 3, 9), item(NS + ':amethyst_fragment', 12, 1, 4), item('minecraft:iron_ingot', 12, 2, 6),
    item('minecraft:gold_ingot', 8, 1, 4), item('minecraft:redstone', 8, 3, 9), item('minecraft:glowstone_dust', 6, 2, 6),
    item(NS + ':refined_amethyst_ingot', 6, 1, 2), item(NS + ':arcane_crystal', 4, 1, 1), item(NS + ':arcane_amethyst_potion', 3),
    item('minecraft:book', 4, 1, 1, ench), item('minecraft:diamond', 2, 1, 2), item('minecraft:iron_sword', 3, 1, 1, arma)], 0.25)
# andar de baixo (cripta, tesouraria, capela): diamante, esmeralda, cristais arcanos e equipamento encantado
baus('geode_sanctuary_c', (5, 8), [
    item('minecraft:amethyst_shard', 10, 4, 10), item(NS + ':amethyst_fragment', 10, 2, 5), item(NS + ':refined_amethyst_ingot', 10, 1, 3),
    item(NS + ':arcane_crystal', 8, 1, 2), item('minecraft:diamond', 6, 1, 3), item('minecraft:emerald', 6, 2, 5),
    item('minecraft:gold_ingot', 6, 2, 5), item('minecraft:bone', 6, 2, 6), item(NS + ':amethyst_apple', 4, 1, 2),
    item('minecraft:book', 5, 1, 1, ench), item('minecraft:diamond_sword', 2, 1, 1, arma), item('minecraft:diamond_chestplate', 1, 1, 1, arma),
    item('minecraft:golden_apple', 3)], 0.4)
# a tabela antiga continua existindo (baús de mundos gerados antes desta versão apontam para ela)
baus('geode_sanctuary', (4, 8), [
    item('minecraft:amethyst_shard', 20, 3, 9), item(NS + ':amethyst_fragment', 12, 1, 4), item('minecraft:iron_ingot', 10, 2, 6),
    item('minecraft:gold_ingot', 6, 1, 4), item('minecraft:book', 6, 1, 3), item(NS + ':refined_amethyst_ingot', 5, 1, 2),
    item(NS + ':arcane_crystal', 3), item('minecraft:diamond', 2, 1, 2), item('minecraft:book', 3, 1, 1, ench), item(NS + ':amethyst_apple', 2)], 0.25)
tesouro = [item(NS + ':refined_amethyst_ingot', 10, 2, 4), item(NS + ':arcane_crystal', 8, 1, 3), item('minecraft:diamond', 8, 1, 4),
           item('minecraft:emerald', 8, 2, 6), item('minecraft:golden_apple', 5, 1, 2), item(NS + ':amethyst_apple', 5, 1, 2),
           item(NS + ':arcane_amethyst_potion', 4), item('minecraft:book', 5, 1, 1, ench), item(NS + ':amethyst_fragment', 10, 2, 5)]
for nome, extra in (('geode_sanctuary_treasury', [item('minecraft:enchanted_golden_apple', 1)]),
                    ('geode_sanctuary_treasury_b', [item('minecraft:enchanted_golden_apple', 1)]),
                    ('geode_sanctuary_treasury_c', [item('minecraft:enchanted_golden_apple', 3), item('minecraft:netherite_scrap', 2), item(NS + ':crystal_essence', 3)])):
    wj('loot_table/chests/' + nome + '.json', {'type': 'minecraft:chest', 'pools': [
        {'rolls': {'type': 'minecraft:uniform', 'min': 5, 'max': 9 if nome[-1] != 'c' else 10}, 'entries': tesouro + extra},
        {'rolls': 1, 'entries': [item(NS + ':geode_seal', 1)]}]})
print('peças:', ', '.join(p.name for p in PIECES))
_d = os.path.join(DATA, 'structure', 'geode_sanctuary'); _vivas = {p.name + '.nbt' for p in PIECES}
for _f in os.listdir(_d):
    if _f.endswith('.nbt') and _f not in _vivas: os.remove(os.path.join(_d, _f))      # peças antigas que não existem mais

# tabelas de saque no formato do Minecraft 26.3
import subprocess, sys as _sys
subprocess.run([_sys.executable, os.path.join(ROOT, 'tools/dados/converter_26_3.py')], check=True, stdout=subprocess.DEVNULL)
