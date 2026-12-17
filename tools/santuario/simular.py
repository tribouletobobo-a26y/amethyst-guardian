# Simula a montagem por jigsaw (como o jogo): confere se as portas se alinham e mostra um santuário inteiro visto de cima.
import os, sys, random, json
from preview import read, COL
from PIL import Image, ImageDraw
D = '/home/claude/src/src/main/resources/data/amethystguardian/'
DIRS = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}
ROT = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}     # 90° horário (visto de cima)
OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}
def load(n):
    t = read(D + 'structure/geode_sanctuary/%s.nbt' % n); pal = t['palette']; jig = []
    for b in t['blocks']:
        if pal[b['state']]['Name'] == 'minecraft:jigsaw':
            jig.append((tuple(b['pos']), pal[b['state']]['Properties']['orientation'].split('_')[0], b['nbt']['pool'], int(b['nbt'].get('selection_priority', 0))))
    return t, jig
_PD = D + 'worldgen/template_pool/geode_sanctuary/'
POOLS = {f[:-5]: [(e['element']['location'].split('/')[-1], e['weight']) for e in json.load(open(_PD + f))['elements']] for f in os.listdir(_PD)}
_ST = json.load(open(D + 'worldgen/structure/geode_sanctuary.json'))
FALL = {k: json.load(open(D + 'worldgen/template_pool/geode_sanctuary/%s.json' % k))['fallback'].split('/')[-1] for k in POOLS}
PIECES = {n: load(n) for k in POOLS for n, _ in POOLS[k]}
def rot_pt(p, size, r):          # gira (x,z) r vezes 90° horário dentro da caixa
    x, y, z = p; sx, sy, sz = size
    for _ in range(r): x, z, sx, sz = sz - 1 - z, x, sz, sx
    return (x, y, z)
def rot_dir(d, r):
    for _ in range(r): d = ROT[d]
    return d
def rsize(size, r): return (size[2], size[1], size[0]) if r % 2 else size
def assemble(seed, depth_max=_ST['size']):
    rng = random.Random(seed)
    placed = []; boxes = []; queue = []
    MAXD = _ST['max_distance_from_center']; centro = []
    def place(name, r, origin, depth):
        t, jig = PIECES[name]; sz = rsize(tuple(t['size']), r)
        box = (origin[0], origin[1], origin[2], origin[0] + sz[0] - 1, origin[1] + sz[1] - 1, origin[2] + sz[2] - 1)
        if not centro: centro.append((origin[0] + sz[0] // 2, origin[2] + sz[2] // 2))
        cx, cz = centro[0]                                   # o jogo recusa peças fora de centro ± max_distance_from_center
        if box[0] < cx - MAXD or box[3] > cx + MAXD or box[2] < cz - MAXD or box[5] > cz + MAXD: return False
        for b in boxes:
            if not (box[3] < b[0] or box[0] > b[3] or box[5] < b[2] or box[2] > b[5] or box[4] < b[1] or box[1] > b[4]): return False
        boxes.append(box); placed.append((name, r, origin))
        for (p, f, pool, pr) in jig:
            if pool == 'minecraft:empty': continue
            q = rot_pt(p, t['size'], r); queue.append(((origin[0] + q[0], origin[1] + q[1], origin[2] + q[2]), rot_dir(f, r), pool.split('/')[-1], depth, pr))
        queue.sort(key=lambda e: -e[4])     # prioridade maior primeiro (como selection_priority no jogo)
        return True
    place(POOLS['start'][0][0], 0, (0, 0, 0), 0); bad = 0; ok = 0
    while queue:
        (pos, f, pool, depth, _) = queue.pop(0)
        if depth > depth_max: continue
        cands = [n for n, w in POOLS[pool] for _ in range(w)] if depth < depth_max else []
        rng.shuffle(cands)
        if FALL[pool] in POOLS: cands += [n for n, w in POOLS[FALL[pool]]]      # reserva (sempre tentada por último; única no limite)
        done = False
        for n in dict.fromkeys(cands):
            t, jig = PIECES[n]
            entry = [j for j in jig if j[2] == 'minecraft:empty'][0][:2]
            for r in range(4):
                if rot_dir(entry[1], r) != OPP[f]: continue
                q = rot_pt(entry[0], t['size'], r)
                tgt = (pos[0] + DIRS[f][0], pos[1], pos[2] + DIRS[f][1])
                origin = (tgt[0] - q[0], tgt[1] - q[1], tgt[2] - q[2])
                if place(n, r, origin, depth + 1): done = True; ok += 1; break
            if done: break
        if not done: bad += 1
    return placed, boxes, ok, bad
COR_MOB = {'amethyst_colossus': (255, 80, 80), 'vex': (120, 200, 255), 'amethyst_skeleton': (235, 235, 245),
           'geode_golem': (255, 170, 60), 'crystal_spider': (200, 90, 255), 'phantom_sentinel': (90, 255, 200)}
NOME_ANDAR = {0: 'Andar de cima', 1: 'Andar do meio', 2: 'Andar de baixo'}
if __name__ == '__main__':
    stats = []; mobs = {}
    for seed in range(40):
        placed, boxes, ok, bad = assemble(seed)
        rooms = sum(1 for p in placed if p[0].startswith('room'))
        stats.append((rooms, len(placed), len({round(-o[1] / 14) for n, r, o in placed if n.startswith('room')})))
        assert any(p[0] == 'arena' for p in placed), 'semente %d sem arena' % seed
        for n, r, o in placed:
            for e in PIECES[n][0]['entities']:
                k = e['nbt']['id'].split(':')[1]; mobs[k] = mobs.get(k, 0) + 1
    print('salas por santuário (40 sementes): mín %d, média %.1f, máx %d; peças média %.1f; andares com salas: mín %d' % (
        min(s[0] for s in stats), sum(s[0] for s in stats) / 40, max(s[0] for s in stats), sum(s[1] for s in stats) / 40, min(s[2] for s in stats)))
    print('criaturas por santuário (média):', {k: round(v / 40, 1) for k, v in mobs.items()})
    placed, boxes, ok, bad = assemble(int(sys.argv[1]) if len(sys.argv) > 1 else 3)
    xs = [b[0] for b in boxes] + [b[3] for b in boxes]; zs = [b[2] for b in boxes] + [b[5] for b in boxes]
    mx, mz = min(xs), min(zs); S = 5; Wp = (max(xs) - mx + 3) * S; Hp = (max(zs) - mz + 3) * S
    from PIL import ImageFont; _f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 16)
    im = Image.new('RGB', (Wp * 3 + 40, Hp + 60), (20, 20, 26)); dr = ImageDraw.Draw(im)
    def andar(y): return max(0, min(2, round(-y / 14)))
    for (name, r, o) in placed:
        t, _ = PIECES[name]; pal = t['palette']; sy = t['size'][1]
        andares = {andar(o[1])} | ({andar(o[1] + 14)} if name.startswith(('stairs', 'spiral')) else set())
        for A in andares:
            ox = A * (Wp + 20); top = {}
            for b in t['blocks']:
                nm = pal[b['state']]['Name'].split(':')[1]
                x, y, z = rot_pt(tuple(b['pos']), t['size'], r)
                if andar(o[1] + y) != A and name.startswith(('stairs', 'spiral')): continue
                if nm != 'air' and y < sy - 1 and y >= 1: top[(x, z)] = max(top.get((x, z), ('', -1)), (nm, y), key=lambda v: v[1])
                elif nm == 'air' and (x, z) not in top: top[(x, z)] = ('floor', 0)
            for (x, z), (nm, y) in top.items():
                c = (88, 88, 96) if nm == 'floor' else COL.get(nm, (120, 120, 120))
                if name.startswith(('stairs', 'spiral')) and nm == 'floor': c = (150, 120, 60)
                X, Z = ox + (o[0] + x - mx + 1) * S, (o[2] + z - mz + 1) * S + 50
                dr.rectangle((X, Z, X + S - 1, Z + S - 1), fill=c)
            for e in t['entities']:
                x, y, z = rot_pt(tuple(e['blockPos']), t['size'], r); nm = e['nbt']['id'].split(':')[1]
                X, Z = ox + (o[0] + x - mx + 1) * S + S / 2, (o[2] + z - mz + 1) * S + S / 2 + 50; rr = 7 if 'colossus' in nm else 4
                dr.ellipse((X - rr, Z - rr, X + rr, Z + rr), fill=COR_MOB.get(nm, (255, 255, 255)), outline=(0, 0, 0))
    for A in range(3): dr.text((A * (Wp + 20) + 8, 24), NOME_ANDAR[A], fill=(230, 210, 255), font=_f)
    dr.text((8, 3), 'Santuário do Geodo — os 3 andares vistos de cima (marrom: escadas)', fill=(255, 255, 255), font=_f)
    im.save(sys.argv[2] if len(sys.argv) > 2 else '/tmp/sanctuary.png'); print('peças:', len(placed), 'portas sem encaixe:', bad)
