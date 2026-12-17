import sys, importlib
from PIL import Image, ImageDraw
def folha(I, saida, S=160, W=6):
    ks = list(I); H = (len(ks) + W - 1) // W
    im = Image.new('RGBA', (W * S, H * (S + 16)), (40, 30, 55, 255)); d = ImageDraw.Draw(im)
    for i, k in enumerate(ks):
        x, y = (i % W) * S, (i // W) * (S + 16)
        d.rectangle([x + 6, y + 6, x + S - 6, y + S - 6], fill=(139, 139, 139, 255))
        t = I[k].resize((128, 128), Image.NEAREST); im.paste(t, (x + 16, y + 16), t)
        s = I[k].resize((32, 32), Image.NEAREST); im.paste(s, (x + S - 44, y + S - 44), s)
        d.text((x + 8, y + S), k[:24], fill=(230, 220, 245, 255))
    im.save(saida)
if __name__ == '__main__':
    m = importlib.import_module(sys.argv[1]); folha(m.gerar(), sys.argv[2])
