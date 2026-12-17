# Ovos de geração das criaturas do santuário (1.8.9): o ovo do jogo (formato de 26.x) recolorido em 3 faixas por criatura.
import os, colorsys
from PIL import Image
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ovo_base.png')
TEX = os.path.join(RAIZ, 'src/main/resources/assets/amethystguardian/textures/item')
CORES = {'amethyst_skeleton': ('dcd5e6', 'a982e0', '4e4558'), 'geode_golem': ('ebc65e', '372a45', '8d6acc'),
         'crystal_spider': ('8d6acc', '3d3547', 'c7a5f0'), 'phantom_sentinel': ('5a3896', 'd0c8ef', '24133c'),
         'amethyst_mite': ('b48cf0', '2b2535', 'e6d2ff')}
def hx(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def faixa(c):
    h, l, s = colorsys.rgb_to_hls(*[v / 255 for v in c[:3]])
    if c[:3] == (28, 27, 38): return 'contorno'
    if 0.18 < h < 0.42: return 0          # verde (cima)
    if 0.42 <= h < 0.55: return 1         # ciano (meio)
    return 2                              # azul (baixo)
def gerar():
    base = Image.open(BASE).convert('RGBA')
    grupos = {0: set(), 1: set(), 2: set()}
    for c in base.getdata():
        if c[3] and faixa(c) != 'contorno': grupos[faixa(c)].add(c[:3])
    for nome, cores in CORES.items():
        im = base.copy(); px = im.load()
        for y in range(16):
            for x in range(16):
                c = px[x, y]
                if not c[3]: continue
                f = faixa(c)
                if f == 'contorno': px[x, y] = (20, 14, 30, 255); continue
                ordem = sorted(grupos[f], key=sum); t = ordem.index(c[:3]) / max(1, len(ordem) - 1)   # 0 escuro -> 1 claro
                r, g, b = hx(cores[f]); k = 0.55 + 0.75 * t
                px[x, y] = (min(255, int(r * k)), min(255, int(g * k)), min(255, int(b * k)), 255)
        im.save(os.path.join(TEX, nome + '_spawn_egg.png'))
if __name__ == '__main__':
    gerar(); print('ovos gerados')
