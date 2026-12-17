# Gera os ícones de itens do mod (32x32, no padrão da imagem de referência aprovada).
#  - referencia/*.png : ícones recortados da imagem de referência (magia, ferramentas, acessórios, consumíveis, blocos)
#                       (recorte feito por referencia/extrair.py a partir de referencia/imagem_de_referencia.png)
#  - v3/armas.py e v3/armaduras.py : armas, armaduras e estados do arco/besta redesenhados à mão nesse padrão
# Uso (da raiz do projeto):  python tools/icones/gerar.py
import os, sys, json, glob, shutil
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, 'v3'))
import armas, armaduras

RAIZ = os.path.abspath(os.path.join(AQUI, '..', '..'))
ASSETS = os.path.join(RAIZ, 'src/main/resources/assets/amethystguardian')
TEX = os.path.join(ASSETS, 'textures/item')

if __name__ == '__main__':
    n = 0
    for f in glob.glob(os.path.join(AQUI, 'referencia', '*.png')):
        if os.path.basename(f) == 'imagem_de_referencia.png': continue
        shutil.copy(f, TEX); n += 1
    novos = {**armas.gerar(), **armaduras.gerar()}
    for k, im in novos.items():
        assert im.size == (32, 32); im.save(os.path.join(TEX, k + '.png'))
    # Foice: ícone 2D no inventário/chão/moldura; modelo 3D animado na mão
    json.dump({'parent': 'minecraft:item/generated', 'textures': {'layer0': 'amethystguardian:item/amethyst_scythe_icon'}},
              open(os.path.join(ASSETS, 'models/item/amethyst_scythe_icon.json'), 'w'), indent=2)
    print(n, 'ícones da referência +', len(novos), 'redesenhados ->', TEX)
