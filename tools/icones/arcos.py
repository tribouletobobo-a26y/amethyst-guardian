# Quadros de puxar do Arco de Ametista e besta carregada (1.8.9), feitos POR CIMA do desenho do autor (r0c5 / r0c6):
# o arco ganha a corda puxada e uma flecha de cristal em 3 estágios; a besta ganha o virote de cristal ou o foguete.
# Rodado por tools/icones/gerar.py depois de copiar os ícones do autor.
import os, math
from PIL import Image, ImageDraw
AQUI = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(AQUI, '..', '..', 'src/main/resources/assets/amethystguardian/textures/item')

def linha(dr, a, b, cor, larg): dr.line([a, b], fill=cor, width=larg)

def flecha(dr, cauda, ponta, corpo=(96, 60, 40, 255)):
    """flecha de cristal: haste, penas lilás na cauda e ponta de ametista"""
    linha(dr, cauda, ponta, (40, 22, 18, 255), 7); linha(dr, cauda, ponta, corpo, 4)
    dx, dy = ponta[0] - cauda[0], ponta[1] - cauda[1]; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L; px, py = -uy, ux
    for k in (0, 7):                                                           # penas
        bx, by = cauda[0] + ux * k, cauda[1] + uy * k
        for s in (-1, 1): linha(dr, (bx, by), (bx - ux * 7 + px * 7 * s, by - uy * 7 + py * 7 * s), (216, 190, 255, 255), 3)
    tip = (ponta[0] + ux * 12, ponta[1] + uy * 12)                             # ponta de cristal
    pts = [tip, (ponta[0] + px * 6, ponta[1] + py * 6), (ponta[0] - ux * 3, ponta[1] - uy * 3), (ponta[0] - px * 6, ponta[1] - py * 6)]
    dr.polygon(pts, fill=(176, 110, 245, 255), outline=(60, 20, 110, 255))
    dr.line([tip, (ponta[0] + px * 2, ponta[1] + py * 2)], fill=(240, 220, 255, 255), width=2)

def arco():
    base = Image.open(os.path.join(TEX, 'amethyst_bow.png')).convert('RGBA')
    topo, baixo = (106, 26), (26, 102)                                       # pontas do arco (onde a corda prende)
    mx, my = (topo[0] + baixo[0]) / 2, (topo[1] + baixo[1]) / 2
    cor_corda = (224, 182, 179, 255)
    for i, puxa in enumerate((9, 15, 21)):
        im = base.copy(); px = im.load()
        for y in range(128):                                                  # apaga a corda reta
            for x in range(128):
                d = abs((baixo[1] - topo[1]) * x - (baixo[0] - topo[0]) * y + baixo[0] * topo[1] - baixo[1] * topo[0]) / math.hypot(baixo[1] - topo[1], baixo[0] - topo[0])
                fim = min(math.hypot(x - topo[0], y - topo[1]), math.hypot(x - baixo[0], y - baixo[1]))
                c = px[x, y]
                if d < 3.2 and fim > 9 and c[3] and c[0] > 150 and c[1] > 140: px[x, y] = (0, 0, 0, 0)
        dr = ImageDraw.Draw(im)
        pux = (mx + puxa * 0.707, my + puxa * 0.707)                          # corda puxada para baixo/direita
        linha(dr, topo, pux, cor_corda, 3); linha(dr, baixo, pux, cor_corda, 3)
        flecha(dr, pux, (mx - (30 - puxa * 0.4) * 0.707, my - (30 - puxa * 0.4) * 0.707))
        im.save(os.path.join(TEX, 'amethyst_bow_pulling_%d.png' % i))

def besta():
    base = Image.open(os.path.join(TEX, 'amethyst_crossbow.png')).convert('RGBA')
    a = base.copy(); flecha(ImageDraw.Draw(a), (34, 92), (94, 32)); a.save(os.path.join(TEX, 'amethyst_crossbow_arrow.png'))
    f = base.copy(); dr = ImageDraw.Draw(f)                                   # foguete: tubo vermelho e branco
    linha(dr, (34, 92), (92, 34), (40, 20, 20, 255), 11); linha(dr, (34, 92), (92, 34), (200, 50, 50, 255), 7)
    for k in range(0, 60, 12): linha(dr, (40 + k * 0.7, 86 - k * 0.7), (44 + k * 0.7, 82 - k * 0.7), (240, 240, 240, 255), 7)
    dr.polygon([(92, 34), (104, 22), (98, 38)], fill=(240, 240, 240, 255)); f.save(os.path.join(TEX, 'amethyst_crossbow_firework.png'))
    for i, k in enumerate((0.25, 0.5, 0.8)):                                   # puxando: o virote vai aparecendo
        p = base.copy(); flecha(ImageDraw.Draw(p), (34 + 60 * (1 - k), 92 - 60 * (1 - k)), (94, 32)) if k > 0.3 else None
        p.save(os.path.join(TEX, 'amethyst_crossbow_pulling_%d.png' % i))

if __name__ == '__main__':
    arco(); besta(); print('quadros do arco e da besta gerados')
