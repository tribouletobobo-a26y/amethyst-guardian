# Publica uma versão compilada no site público: copia o .jar e o LEIA-ME para downloads/ e atualiza downloads/versoes.json.
# Uso: python tools/pagina/publicar_versao.py <arquivo.jar> <pasta do repositório do site>
import os, re, sys, json, shutil, datetime
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
jar, site = sys.argv[1], sys.argv[2]
v = re.search(r'-(\d[^/\\]*?)\.jar$', jar).group(1)
D = os.path.join(site, 'downloads'); os.makedirs(D, exist_ok=True)
shutil.copy(jar, D)
# texto da versão vem do CHANGELOG.md
log = open(os.path.join(RAIZ, 'CHANGELOG.md'), encoding='utf-8').read()
m = re.search(r'^## \[' + re.escape(v) + r'\][^\n]*\n(.*?)(?=^## |\Z)', log, re.S | re.M)
notas = (m.group(1).strip() if m else 'Sem notas.') + '\n\n---\n**Requisitos:** Minecraft 26.3 · Fabric Loader 0.20.1+ · Fabric API · GeckoLib 5.5.7+ · Java 25\n'
leia = f'LEIA-ME-{v}.md'
open(os.path.join(D, leia), 'w', encoding='utf-8').write(f'# oBobo_kk — Amethyst Guardian {v}\n\n## O que mudou nesta versão\n\n{notas}')
idx = os.path.join(D, 'versoes.json')
lista = json.load(open(idx, encoding='utf-8')) if os.path.exists(idx) else []
lista = [r for r in lista if r['tag_name'] != 'v' + v]
lista.insert(0, {'name': f'oBobo_kk {v}', 'tag_name': 'v' + v, 'draft': False, 'prerelease': 'alpha' in v or 'beta' in v,
                 'published_at': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'html_url': f'downloads/{leia}', 'body': notas,
                 'assets': [{'name': os.path.basename(jar), 'size': os.path.getsize(jar), 'browser_download_url': f'downloads/{os.path.basename(jar)}'}]})
json.dump(lista, open(idx, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('publicado', v, '->', D)
