# GIF das animações das 4 criaturas lado a lado: andar -> ataque -> dano -> morte.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
from motor import assar
from modelos import CRIATURAS, NOMES
SEQ = [('walk', 16), ('attack', 18), ('hit', 8), ('death', 16)]
NOME_ANIM = {'walk': 'andando', 'attack': 'ataque', 'hit': 'dano', 'death': 'morte'}
ms = []
for fn in CRIATURAS:
    m = fn(); assar(m); ms.append(m)
f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
quadros = []
for anim, n in SEQ:
    for i in range(n):
        tela = Image.new('RGB', (4 * 260, 300), (18, 15, 26)); dr = ImageDraw.Draw(tela)
        for k, m in enumerate(ms):
            alt = max(m.bounds[1], 1.6); L = m.ANIMS[anim]['length']
            im = m.render(anim, L * i / (n - 1 if anim != 'walk' else n), 35, 10, size=(260, 260), scale=200 / (alt * 16), center=(0, alt * 8 * 0.95, 0), bg=(18, 15, 26))
            tela.paste(im, (k * 260, 36)); dr.text((k * 260 + 10, 8), NOMES[m.nome], fill=(225, 200, 255), font=f)
        dr.text((4 * 260 - 110, 278), NOME_ANIM[anim], fill=(160, 140, 190), font=f)
        quadros.append(tela)
out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/criaturas.gif'
quadros[0].save(out, save_all=True, append_images=quadros[1:], duration=60, loop=0)
print('gif', len(quadros), 'quadros ->', out)
