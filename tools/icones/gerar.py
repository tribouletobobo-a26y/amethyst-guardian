# Gera todos os ícones de itens (16x16, estilo vanilla) a partir dos desenhos dos lotes 1 a 6.
# Uso (da raiz do projeto):  python tools/icones/gerar.py
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lote1, lote2, lote3, lote4, lote5, lote6

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
ASSETS = os.path.join(RAIZ, 'src/main/resources/assets/amethystguardian')
TEX = os.path.join(ASSETS, 'textures/item')

def todos():
    ic = {}
    for m in (lote1, lote2, lote3, lote4, lote5, lote6):
        for k, v in m.ICONES.items():
            assert k not in ic or k == 'amethyst_sword', f'ícone repetido: {k}'
            ic[k] = v
    return ic

if __name__ == '__main__':
    ic = todos()
    for k, im in ic.items():
        assert im.size == (16, 16)
        im.save(os.path.join(TEX, k + '.png'))
    # Foice: ícone 2D no inventário/chão/moldura (como o tridente vanilla); modelo 3D animado na mão
    json.dump({'parent': 'minecraft:item/generated', 'textures': {'layer0': 'amethystguardian:item/amethyst_scythe_icon'}},
              open(os.path.join(ASSETS, 'models/item/amethyst_scythe_icon.json'), 'w'), indent=2)
    json.dump({'model': {'type': 'minecraft:select', 'property': 'minecraft:display_context',
                         'cases': [{'when': ['gui', 'ground', 'fixed'], 'model': {'type': 'minecraft:model', 'model': 'amethystguardian:item/amethyst_scythe_icon'}}],
                         'fallback': {'type': 'minecraft:special', 'base': 'amethystguardian:item/amethyst_scythe', 'model': {'type': 'geckolib:geckolib'}}}},
              open(os.path.join(ASSETS, 'items/amethyst_scythe.json'), 'w'), indent=2)
    print(len(ic), 'ícones gravados em', TEX)
