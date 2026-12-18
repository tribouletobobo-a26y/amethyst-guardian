#!/usr/bin/env python3
"""Monta os idiomas do mod a partir de traducoes/<lingua>.txt (uma linha por texto, na ordem de en_us.txt).

en_us.txt é gerado do en_us.json (textos únicos, na ordem do arquivo). Ao adicionar uma chave nova no en_us.json:
rode `montar.py --lista` para atualizar en_us.txt e acrescente a tradução na mesma linha de cada <lingua>.txt.
Variantes (es_mx, fr_ca, ...) copiam a língua base. Nomes de marca (categoria de teclas, aba do criativo) ficam
"Amethyst Guardian" em todas as línguas.
"""
import json, os, re, sys, collections
AQUI = os.path.dirname(os.path.abspath(__file__))
LANG = os.path.join(AQUI, '..', '..', '..', 'src', 'main', 'resources', 'assets', 'amethystguardian', 'lang')
MARCA = {'key.category.amethystguardian.main', 'itemGroup.amethystguardian.main'}
VARIANTES = {
    'es_es': ['es_mx', 'es_ar', 'es_cl', 'es_uy', 'es_ve', 'es_ec'],
    'fr_fr': ['fr_ca'], 'de_de': ['de_at', 'de_ch'], 'zh_tw': ['zh_hk'], 'nl_nl': ['nl_be'],
}

def ler(nome):
    return json.load(open(os.path.join(LANG, nome + '.json'), encoding='utf-8'), object_pairs_hook=collections.OrderedDict)

def gravar(nome, d):
    with open(os.path.join(LANG, nome + '.json'), 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=2); f.write('\n')

def main():
    en = ler('en_us')
    unicos = list(dict.fromkeys(en.values()))
    if '--lista' in sys.argv:
        open(os.path.join(AQUI, 'en_us.txt'), 'w', encoding='utf-8').write('\n'.join(unicos) + '\n'); return
    base = open(os.path.join(AQUI, 'en_us.txt'), encoding='utf-8').read().splitlines()
    assert base == unicos, 'en_us.txt desatualizado: rode montar.py --lista e traduza as linhas novas'
    erros = 0
    for arq in sorted(os.listdir(AQUI)):
        if not arq.endswith('.txt') or arq == 'en_us.txt': continue
        lingua = arq[:-4]
        linhas = open(os.path.join(AQUI, arq), encoding='utf-8').read().splitlines()
        if len(linhas) != len(base):
            print(f'ERRO {lingua}: {len(linhas)} linhas, esperado {len(base)}'); erros += 1; continue
        mapa = dict(zip(base, linhas))
        d = collections.OrderedDict()
        for k, v in en.items():
            t = v if k in MARCA else re.sub(r'%(?![s%]|\d+\$s)', '%%', mapa[v])   # % solto vira %% (o jogo exige)
            if v.count('%s') != t.count('%s'):
                print(f'ERRO {lingua}: {k} perdeu o %s'); erros += 1
            d[k] = t
        gravar(lingua, d)
        for var in VARIANTES.get(lingua, []): gravar(var, d)
    # português de Portugal = português do Brasil
    gravar('pt_pt', ler('pt_br'))
    # toda chave do inglês precisa existir no português
    pt = ler('pt_br')
    for k in en:
        if k not in pt: print('ERRO pt_br sem', k); erros += 1
    sys.exit(1 if erros else 0)

main()
