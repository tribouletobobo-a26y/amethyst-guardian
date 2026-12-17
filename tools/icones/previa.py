import sys, importlib
from PIL import Image, ImageDraw
sys.path.insert(0, '/home/claude/src/tools/icones')
def folha(icones, saida, S=96, W=6):
    nomes = list(icones)
    H = (len(nomes) + W - 1) // W
    im = Image.new('RGBA', (W * S, H * (S + 14)), (139, 139, 139, 255))  # cinza do slot do inventário
    d = ImageDraw.Draw(im)
    for i, n in enumerate(nomes):
        x, y = (i % W) * S, (i // W) * (S + 14)
        d.rectangle([x + 2, y + 2, x + S - 3, y + S - 3], fill=(198, 198, 198, 255))
        t = icones[n].resize((S - 16, S - 16), Image.NEAREST); im.paste(t, (x + 8, y + 8), t)
        # tamanho real ao lado
        im.paste(icones[n].resize((32,32), Image.NEAREST), (x + S - 36, y + S - 36), icones[n].resize((32,32), Image.NEAREST))
        d.text((x + 4, y + S - 1), n[:16], fill=(20, 20, 20, 255))
    im.save(saida)
if __name__ == '__main__':
    m = importlib.import_module(sys.argv[1]); folha(m.ICONES, sys.argv[2])
