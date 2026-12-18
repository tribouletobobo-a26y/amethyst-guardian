"""Prévia do escudo em primeira pessoa (como o jogo posiciona o item na mão), para conferir os 'display' do modelo.
Simula ItemInHandRenderer: braço (±0,56, -0,52, -0,72) → transformação do display (na mão esquerda o jogo espelha:
translação X, rotações Y e Z com sinal trocado) → modelo deslocado em -0,5. Desenha faces com cor por textura."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw

A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src/main/resources/assets/amethystguardian/models/item/')
COR = {'#face': (150, 70, 210), '#bone': (225, 215, 185), '#crystal': (255, 140, 240)}
NORMAIS = {'north': (0, 0, -1), 'south': (0, 0, 1), 'east': (1, 0, 0), 'west': (-1, 0, 0), 'up': (0, 1, 0), 'down': (0, -1, 0)}

def rot(eixo, g):
    c, s = math.cos(math.radians(g)), math.sin(math.radians(g))
    if eixo == 'x': return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if eixo == 'y': return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])

def cantos(f, t, lado):
    x0, y0, z0 = f; x1, y1, z1 = t
    return {'north': [(x1, y1, z0), (x0, y1, z0), (x0, y0, z0), (x1, y0, z0)], 'south': [(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)],
            'east': [(x1, y1, z1), (x1, y1, z0), (x1, y0, z0), (x1, y0, z1)], 'west': [(x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (x0, y0, z0)],
            'up': [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], 'down': [(x0, y0, z1), (x1, y0, z1), (x1, y0, z0), (x0, y0, z0)]}[lado]

def carregar(nome):
    m = json.load(open(A + nome + '.json'))
    if 'elements' not in m:
        base = carregar(m['parent'].split('/')[-1]); base['display'] = {**base.get('display', {}), **m.get('display', {})}; return base
    return m

def desenhar(m, ctx, esquerda, W=360, H=300):
    d = m['display'][ctx]; tr = np.array(d.get('translation', [0, 0, 0]), float) / 16; r = list(d.get('rotation', [0, 0, 0])); sc = np.array(d.get('scale', [1, 1, 1]), float)
    if esquerda: tr[0] = -tr[0]; r[1] = -r[1]; r[2] = -r[2]
    R = rot('x', r[0]) @ rot('y', r[1]) @ rot('z', r[2])
    braco = np.array([(-1 if esquerda else 1) * 0.56, -0.52, -0.72])
    polys = []
    for e in m['elements']:
        for lado, face in e['faces'].items():
            pts = np.array(cantos(e['from'], e['to'], lado), float) / 16 - 0.5
            pts = (R @ (pts * sc).T).T + tr + braco
            n = R @ np.array(NORMAIS[lado], float)
            centro = pts.mean(0)
            if np.dot(n, -centro) <= 0: continue                       # face de costas para a câmera
            luz = 0.55 + 0.45 * max(0, np.dot(n, np.array([0.3, 0.8, 0.5]) / np.linalg.norm([0.3, 0.8, 0.5])))
            cor = tuple(int(c * luz) for c in COR[face['texture']])
            f = H / (2 * math.tan(math.radians(35)))
            p2 = [(W / 2 + f * x / -z, H / 2 - f * y / -z) for x, y, z in pts]
            polys.append((np.linalg.norm(centro), p2, cor, face['texture']))
    img = Image.new('RGB', (W, H), (40, 44, 52)); dr = ImageDraw.Draw(img)
    for _, p2, cor, _ in sorted(polys, key=lambda p: -p[0]): dr.polygon(p2, fill=cor, outline=(20, 20, 20))
    return img

if __name__ == '__main__':
    saida = sys.argv[1]
    views = [('amethyst_shield_3d', 'firstperson_righthand', False, 'mão direita'), ('amethyst_shield_3d', 'firstperson_lefthand', True, 'mão esquerda'),
             ('amethyst_shield_blocking', 'firstperson_righthand', False, 'direita bloqueando'), ('amethyst_shield_blocking', 'firstperson_lefthand', True, 'esquerda bloqueando')]
    W, H = 480, 270; folha = Image.new('RGB', (W * 4, H + 22), (25, 25, 30)); dr = ImageDraw.Draw(folha)
    for i, (mod, ctx, esq, rot_) in enumerate(views):
        folha.paste(desenhar(carregar(mod), ctx, esq, W, H), (i * W, 22)); dr.text((i * W + 8, 5), rot_, fill=(230, 220, 255))
    folha.save(saida)
