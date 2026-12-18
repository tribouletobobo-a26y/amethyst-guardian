#!/usr/bin/env python3
"""Falha se algum item, bloco, criatura ou conquista do mod ficar sem nome traduzido (apareceria o código no jogo)."""
import json, glob, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src', 'main')
A = os.path.join(R, 'resources', 'assets', 'amethystguardian')
D = os.path.join(R, 'resources', 'data', 'amethystguardian')
J = os.path.join(R, 'java')
falta = []
langs = {os.path.basename(f)[:-5]: json.load(open(f, encoding='utf-8')) for f in glob.glob(os.path.join(A, 'lang', '*.json'))}
en, pt = langs['en_us'], langs['pt_br']
precisa = set()
for f in glob.glob(os.path.join(A, 'blockstates', '*.json')):
    precisa.add('block.amethystguardian.' + os.path.basename(f)[:-5])
# itens: blocos registrados com useBlockDescriptionPrefix usam a chave do bloco
fonte = ''.join(open(f, encoding='utf-8').read() for f in glob.glob(os.path.join(J, '**', '*.java'), recursive=True))
for f in glob.glob(os.path.join(A, 'items', '*.json')):
    i = os.path.basename(f)[:-5]
    if 'block.amethystguardian.' + i in precisa and 'item.amethystguardian.' + i not in en: continue
    precisa.add('item.amethystguardian.' + i)
for m in re.finditer(r'ResourceKey\.create\(Registries\.ENTITY_TYPE,\s*(?:id\()?(?:Identifier\.fromNamespaceAndPath\([^,]+,\s*)?"?([a-z_]+)', fonte):
    pass
for nome in re.findall(r'"([a-z_]+)"\s*\)?\s*,?\s*\n?\s*EntityType\.Builder', fonte) + re.findall(r'registrar\("([a-z_]+)"', fonte) + ['amethyst_guardian', 'amethyst_bolt']:
    precisa.add('entity.amethystguardian.' + nome)
for f in glob.glob(os.path.join(D, 'advancement', '**', '*.json'), recursive=True):
    precisa.update(re.findall(r'"translate"\s*:\s*"([^"]+)"', open(f, encoding='utf-8').read()))
for k in sorted(precisa):
    if k.startswith(('block.', 'item.', 'entity.', 'advancements.')):
        if k not in en: falta.append('en_us: ' + k)
        if k not in pt: falta.append('pt_br: ' + k)
for l, d in langs.items():
    for k in en:
        if k not in d: falta.append(f'{l}: {k}')
# sons: todo arquivo do sounds.json existe e toda legenda tem tradução
sons = json.load(open(os.path.join(A, 'sounds.json'), encoding='utf-8'))
for nome, d in sons.items():
    for som in d.get('sounds', []):
        n = som['name'] if isinstance(som, dict) else som
        if n.startswith('amethystguardian:') and not os.path.exists(os.path.join(A, 'sounds', n.split(':', 1)[1] + '.ogg')):
            falta.append('arquivo de som não existe: ' + n)
    if 'subtitle' in d and d['subtitle'] not in en: falta.append('en_us: ' + d['subtitle'])
# % solto (sem ser %s ou %%) faz o jogo mostrar o código no lugar do texto
for l, d in langs.items():
    for k, v in d.items():
        if re.search(r'%(?![s%]|\d+\$s)', v.replace('%%', '')): falta.append(f'{l}: % solto em {k} (use %%)')
for x in falta: print('SEM NOME', x)
print(f'{len(precisa)} nomes conferidos em {len(langs)} idiomas')
sys.exit(1 if falta else 0)
