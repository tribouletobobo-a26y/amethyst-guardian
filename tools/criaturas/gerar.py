# Gera as 4 criaturas do santuário: modelo/animações GeckoLib, texturas, projetos do Blockbench e prévias.
# uso: python3 tools/criaturas/gerar.py
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
from motor import assar
from modelos import CRIATURAS, NOMES

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
A = os.path.join(RAIZ, 'src/main/resources/assets/amethystguardian')
BB = os.path.join(RAIZ, 'blockbench/criaturas')
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
POSE_ATAQUE = {'amethyst_skeleton': 0.6, 'geode_golem': 0.4, 'crystal_spider': 0.22, 'phantom_sentinel': 0.5, 'amethyst_mite': 0.12}

if __name__ == '__main__':
    linhas = []
    for fn in CRIATURAS:
        m = fn(); assar(m); n = m.nome
        cubos = m.exportar(A, BB)
        print('%-18s %3d cubos, %2d ossos, textura %dx%d, animações: %s' % (n, cubos, len(m.BONES), m.TW, m.TH, ', '.join(m.ANIMS)))
        alt = max(m.bounds[1], 1.6) if m.nome != 'amethyst_mite' else 0.9
        esc = 230 / (alt * 16)
        kw = dict(size=(300, 300), scale=esc, center=(0, alt * 8 * 0.95, 0))
        vistas = [m.render(None, 0, 28, 10, **kw), m.render(None, 0, 200, 14, **kw),
                  m.render('walk', m.ANIMS['walk']['length'] * 0.25, 60, 10, **kw), m.render('attack', POSE_ATAQUE[n], 35, 10, **kw)]
        os.makedirs(os.path.join(RAIZ, 'docs/img'), exist_ok=True)
        vistas[0].save(os.path.join(RAIZ, 'docs/img', 'criatura_%s.png' % n))
        ic = m.render(None, 0, 28, 10, size=(128, 128), scale=100 / (alt * 16), center=kw['center'], bg=(0, 0, 0))
        ic = ic.convert('RGBA'); px = ic.load()
        for y in range(ic.height):
            for x in range(ic.width):
                if sum(px[x, y][:3]) < 6: px[x, y] = (0, 0, 0, 0)
        ic.resize((64, 64), Image.LANCZOS).save(os.path.join(A, 'textures/item', n + '_icon.png'))
        linhas.append((n, vistas))
    f1, f2 = ImageFont.truetype(F, 24), ImageFont.truetype(F, 14)
    W = 300 * 4 + 200; Hh = 70 + len(linhas) * 310
    sheet = Image.new('RGB', (W, Hh), (18, 15, 26)); dr = ImageDraw.Draw(sheet)
    dr.text((16, 16), 'Criaturas do Santuário do Geodo — modelos do Blockbench (frente, costas, andando, atacando)', fill=(240, 225, 255), font=f1)
    for i, (n, vs) in enumerate(linhas):
        y = 70 + i * 310
        dr.text((14, y + 130), NOMES[n].replace(' de ', '\nde ').replace(' Fantasma', '\nFantasma'), fill=(220, 190, 255), font=f2)
        for k, v in enumerate(vs): sheet.paste(v, (200 + k * 300, y))
    sheet.save(os.path.join(RAIZ, 'docs/criaturas.png')); print('prévia -> docs/criaturas.png')
