# Converte as tabelas de saque para o formato do Minecraft 26.3 (pacote de dados 121):
#   functions -> modifier, function -> type, conditions (lista) -> condition (um só; vários viram all_of),
#   condition -> type nos predicados, block_state_property -> match_block, entrada de tag: name -> items (#tag).
# Uso (da raiz do projeto): python tools/dados/converter_26_3.py
import os, json, glob

def predicado(p):
    p = dict(p)
    if 'condition' in p and isinstance(p['condition'], str):
        p['type'] = p.pop('condition')
    if p.get('type') == 'minecraft:block_state_property':
        p['type'] = 'minecraft:match_block'
        if 'block' in p: p['blocks'] = p.pop('block')
        if 'properties' in p: p['state'] = p.pop('properties')
    if 'terms' in p: p['terms'] = [predicado(t) for t in p['terms']]
    if 'term' in p: p['term'] = predicado(p['term'])
    return p

def junta(lista):
    lista = [predicado(c) for c in lista]
    return lista[0] if len(lista) == 1 else {'type': 'minecraft:all_of', 'terms': lista}

def conv(x):
    if isinstance(x, list): return [conv(v) for v in x]
    if not isinstance(x, dict): return x
    x = {k: conv(v) for k, v in x.items()}
    if 'conditions' in x and isinstance(x['conditions'], list):
        x['condition'] = junta(x.pop('conditions'))
    if 'functions' in x and isinstance(x['functions'], list):
        x['modifier'] = x.pop('functions')
    if 'function' in x and isinstance(x['function'], str):
        x['type'] = x.pop('function')
    if x.get('type') == 'minecraft:tag' and 'name' in x:
        n = x.pop('name'); x['items'] = n if n.startswith('#') else '#' + n
    return x

if __name__ == '__main__':
    raiz = os.path.join(os.path.dirname(__file__), '..', '..', 'src/main/resources/data/amethystguardian/loot_table')
    for f in glob.glob(os.path.join(raiz, '**', '*.json'), recursive=True):
        d = json.load(open(f, encoding='utf-8'))
        json.dump(conv(d), open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
        print('ok', os.path.relpath(f, raiz))
