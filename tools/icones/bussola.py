"""Bússola do Santuário (1.9.9): recolore os 32 quadros da bússola do jogo (tools/icones/bussola_base) — aro de ouro,
mostrador de ametista escura e agulha de cristal clara — e escreve o modelo do item (aponta pelo rastreador de magnetita)."""
import json, os
from PIL import Image
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(os.path.dirname(AQUI))
A = os.path.join(RAIZ, 'src/main/resources/assets/amethystguardian')
OURO = [(90, 60, 16), (138, 100, 32), (184, 144, 47), (220, 184, 74), (240, 214, 114)]
ROXO = [(29, 16, 44), (48, 26, 72), (70, 40, 104), (98, 62, 140), (130, 92, 178)]
AGULHA = [(150, 90, 220), (196, 140, 255), (232, 200, 255), (255, 245, 255)]
def tom(lista, v): return lista[max(0, min(len(lista) - 1, int(v * len(lista))))]
def recolor(src, dst):
    im = Image.open(src).convert('RGBA'); px = im.load(); W, H = im.size
    def opaco(x, y): return 0 <= x < W and 0 <= y < H and px[x, y][3] > 0
    def borda(x, y, r):                                   # a até r pixels da borda do desenho
        return any(not opaco(x + dx, y + dy) for dx in range(-r, r + 1) for dy in range(-r, r + 1) if abs(dx) + abs(dy) <= r)
    out = Image.new('RGBA', im.size)
    for y in range(H):
        for x in range(W):
            r, g, b, a = px[x, y]
            if a == 0: continue
            lum = (r * 0.3 + g * 0.59 + b * 0.11) / 255
            if r > g + 40 and r > b + 40: c = tom(AGULHA, 0.45 + lum)                  # ponta vermelha -> cristal aceso
            elif borda(x, y, 1): c = tom(OURO, 0.15 + lum * 1.1)                       # aro -> ouro
            elif lum < 0.3: c = tom(ROXO, 0.0)                                         # outra metade da agulha
            else: c = tom(ROXO, 0.1 + lum * 0.85)                                      # mostrador -> ametista
            out.putpixel((x, y), (*c, a))
    out.save(dst)
os.makedirs(os.path.join(A, 'textures/item/sanctuary_compass'), exist_ok=True)
os.makedirs(os.path.join(A, 'models/item/sanctuary_compass'), exist_ok=True)
for i in range(32):
    n = '%02d' % i
    recolor(os.path.join(AQUI, 'bussola_base/compass_%s.png' % n), os.path.join(A, 'textures/item/sanctuary_compass/%s.png' % n))
    json.dump({'parent': 'minecraft:item/generated', 'textures': {'layer0': 'amethystguardian:item/sanctuary_compass/%s' % n}},
              open(os.path.join(A, 'models/item/sanctuary_compass/%s.json' % n), 'w'), indent=2)
def girando(alvo):
    ents = [{'model': {'type': 'minecraft:model', 'model': 'amethystguardian:item/sanctuary_compass/16'}, 'threshold': 0.0}]
    for k in range(1, 32):
        ents.append({'model': {'type': 'minecraft:model', 'model': 'amethystguardian:item/sanctuary_compass/%02d' % ((16 + k) % 32)}, 'threshold': k - 0.5})
    ents.append({'model': {'type': 'minecraft:model', 'model': 'amethystguardian:item/sanctuary_compass/16'}, 'threshold': 31.5})
    return {'type': 'minecraft:range_dispatch', 'property': 'minecraft:compass', 'scale': 32.0, 'target': alvo, 'entries': ents}
json.dump({'model': {'type': 'minecraft:condition', 'component': 'minecraft:lodestone_tracker', 'property': 'minecraft:has_component',
                     'on_true': girando('lodestone'), 'on_false': girando('none')}},
          open(os.path.join(A, 'items/sanctuary_compass.json'), 'w'), indent=2)
# ícone grande para a wiki
Image.open(os.path.join(A, 'textures/item/sanctuary_compass/16.png')).resize((64, 64), Image.NEAREST).save(os.path.join(A, 'textures/item/sanctuary_compass_icon.png'))
print('bússola: 32 quadros')
