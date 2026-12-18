# Coloca no mod os ícones da imagem do usuário (final/), sem redesenhar: só recorte, fundo transparente e 128x128.
# Itens que não estavam na imagem usam os desenhos de v3/.
# Uso (da raiz do projeto):  python tools/icones/gerar.py
import os, sys, json, shutil
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'v3'))
from mapa_final import MAPA
import armas, armaduras

RAIZ = os.path.abspath(os.path.join(AQUI, '..', '..'))
ASSETS = os.path.join(RAIZ, 'src/main/resources/assets/amethystguardian')
TEX = os.path.join(ASSETS, 'textures/item')

if __name__ == '__main__':
    for item, cel in MAPA.items():
        if item == 'amethyst_standard': continue        # o estandarte usa o desenho novo de tools/blocos/usuario (1.7.7)
        shutil.copy(os.path.join(AQUI, 'final', cel + '.png'), os.path.join(TEX, item + '.png'))
    v3 = {**armas.gerar(), **armaduras.gerar()}
    faltam = ['abyssal_greatsword', 'stellar_edge', 'regalia_boots']
    for k in faltam: v3[k].save(os.path.join(TEX, k + '.png'))
    json.dump({'parent': 'minecraft:item/generated', 'textures': {'layer0': 'amethystguardian:item/amethyst_scythe_icon'}},
              open(os.path.join(ASSETS, 'models/item/amethyst_scythe_icon.json'), 'w'), indent=2)
    print(len(MAPA), 'ícones da imagem +', len(faltam), 'de v3 (+ amethyst_tome mantido) ->', TEX)

# quadros do arco e da besta por cima do desenho do autor
import subprocess as _sp, sys as _sys
_sp.run([_sys.executable, os.path.join(AQUI, 'arcos.py')], check=True)
# (1.9.15) os 4 ícones que eram simples foram redesenhados: substituem os de v3
_sp.run([_sys.executable, os.path.join(AQUI, 'detalhes', 'desenhar.py')], check=True)
_sp.run([_sys.executable, os.path.join(AQUI, 'detalhes', 'materiais.py')], check=True)   # (1.9.18) materiais das criaturas
