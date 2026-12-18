#!/usr/bin/env python3
"""Confere o Grimório: toda textura e todo nome usado existe (no mod ou no Minecraft).
Procura o .jar do cliente do Minecraft no cache do Gradle (baixado pelo build). Sem ele, confere só o que é do mod."""
import glob, json, os, re, sys, zipfile
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.join(AQUI, '..', '..')
A = os.path.join(RAIZ, 'src', 'main', 'resources', 'assets', 'amethystguardian')
java = open(os.path.join(RAIZ, 'src/main/java/br/com/amethystguardian/client/GrimoireData.java'), encoding='utf-8').read()
texturas = set(re.findall(r'"((?:minecraft|amethystguardian):textures/[^"]+\.png)"', java))
nomes = set(re.findall(r'"((?:item|block)\.(?:minecraft|amethystguardian)\.[a-z0-9_.]+)"', java))
lang = json.load(open(os.path.join(A, 'lang', 'pt_br.json'), encoding='utf-8'))
erros = []
mc_arquivos, mc_lang = None, None
cand = sorted({j for pad in ('~/.gradle/caches/fabric-loom/**/*.jar', '~/.gradle/caches/**/*minecraft*.jar')
               for j in glob.glob(os.path.expanduser(pad), recursive=True) if 'minecraft' in os.path.basename(j).lower()}
              | set(glob.glob(os.path.join(RAIZ, '.gradle', '**', '*minecraft*.jar'), recursive=True)), key=os.path.getsize, reverse=True)
for j in cand:
    try:
        z = zipfile.ZipFile(j)
        n = set(z.namelist())
        if 'assets/minecraft/lang/en_us.json' in n:
            mc_arquivos, mc_lang = n, json.loads(z.read('assets/minecraft/lang/en_us.json')); print('Minecraft:', j); break
    except Exception: pass
for t in sorted(texturas):
    ns, caminho = t.split(':', 1)
    if ns == 'amethystguardian':
        if not os.path.exists(os.path.join(A, caminho)): erros.append('textura do mod não existe: ' + t)
    elif mc_arquivos is not None and 'assets/minecraft/' + caminho not in mc_arquivos:
        erros.append('textura do Minecraft não existe: ' + t)
for k in sorted(nomes):
    if '.amethystguardian.' in k:
        if k not in lang: erros.append('nome do mod sem tradução: ' + k)
    elif mc_lang is not None and k not in mc_lang:
        erros.append('nome do Minecraft não existe: ' + k)
if mc_arquivos is None: print('aviso: jar do Minecraft não encontrado; conferi só o mod')
for e in erros: print('::error title=Grimório::' + e)
print(f'Grimório: {len(texturas)} texturas e {len(nomes)} nomes conferidos, {len(erros)} erro(s)')
sys.exit(1 if erros else 0)
