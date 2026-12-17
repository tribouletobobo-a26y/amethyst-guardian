# Monta a versão PÚBLICA do site + wiki (sem nada do código-fonte) numa pasta separada.
# Uso: python tools/pagina/publico.py [pasta_destino]   (padrão: ../site_publico)
import os, re, shutil, subprocess, sys, glob
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DEST = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, '..', 'site_publico'))
FONTE = 'tribouletobobo-a26y/amethyst-guardian'
PUB = 'tribouletobobo-a26y/amethyst-guardian-wiki'

# limpa o destino, mas preserva .git (para dar push direto no repositório público)
os.makedirs(DEST, exist_ok=True)
for n in os.listdir(DEST):
    if n in ('.git', 'downloads'): continue   # downloads/ guarda os .jar publicados (tools/pagina/publicar_versao.py)
    p = os.path.join(DEST, n); shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)

D = os.path.join(ROOT, 'docs')
for f in glob.glob(os.path.join(D, '*.png')) + glob.glob(os.path.join(D, '*.mp4')) + [os.path.join(D, '.nojekyll')]:
    shutil.copy(f, DEST)
shutil.copytree(os.path.join(D, 'img'), os.path.join(DEST, 'img'))
shutil.copy(os.path.join(ROOT, 'CHANGELOG.md'), DEST)
shutil.copy(os.path.join(ROOT, 'LICENSE.txt'), DEST)
shutil.copytree(os.path.join(ROOT, '.github', 'ISSUE_TEMPLATE'), os.path.join(DEST, '.github', 'ISSUE_TEMPLATE'))

# página inicial: troca o repositório e tira o botão do código
s = open(os.path.join(D, 'index.html'), encoding='utf-8').read()
s = re.sub(r'<h3[^>]*>Compilar a partir do código</h3>.*?</pre>\n?', '', s, flags=re.S)
s = re.sub(r'<a class="btn s" href="https://github\.com/' + re.escape(FONTE) + r'">[^<]*</a>', '', s)
s = re.sub(r'<a href="https://github\.com/' + re.escape(FONTE) + r'">GitHub</a>', '', s)
s = s.replace('Quando a compilação no GitHub terminar, a versão aparece aqui. Acompanhe em <a href="https://github.com/${REPO}/actions">Actions</a>',
              'Assim que a primeira versão sair, ela aparece aqui. Veja também <a href="https://github.com/${REPO}/releases">Releases</a>')
s = re.sub(re.escape(FONTE) + r'(?![\w-])', PUB, s)
# aba Downloads: lê downloads/versoes.json deste site (o repositório do código é privado)
s = s.replace('fetch(`https://api.github.com/repos/${REPO}/releases?per_page=30`)', "fetch('downloads/versoes.json',{cache:'no-store'})")
s = s.replace('<small>${mb(a.size)} · ${a.download_count} downloads</small>', '<small>${mb(a.size)}</small>')
s = s.replace('<a href="${esc(r.html_url)}" class="meta">Ver no GitHub</a>', '<a href="${esc(r.html_url)}" class="meta">O que mudou (LEIA-ME)</a>')
assert FONTE + '"' not in s and FONTE + '/' not in s.replace(PUB, '')
open(os.path.join(DEST, 'index.html'), 'w', encoding='utf-8').write(s)

# wiki em modo público
env = dict(os.environ, PUBLICO='1', WIKI_OUT=os.path.join(DEST, 'wiki'))
subprocess.run([sys.executable, os.path.join(ROOT, 'tools/pagina/wiki.py')], check=True, env=env)

open(os.path.join(DEST, 'README.md'), 'w', encoding='utf-8').write(f"""# oBobo_kk — Amethyst Guardian

Site e wiki oficiais do mod **Amethyst Guardian** para Minecraft (Fabric).

- 🌐 **Site:** https://tribouletobobo-a26y.github.io/amethyst-guardian-wiki/
- 📖 **Wiki:** https://tribouletobobo-a26y.github.io/amethyst-guardian-wiki/wiki/
- ⬇️ **Baixar:** [Downloads](https://tribouletobobo-a26y.github.io/amethyst-guardian-wiki/#downloads) (pasta [`downloads/`](downloads/))
- 🐛 **Bugs e ideias:** [Issues](https://github.com/{PUB}/issues/new/choose)

Todos os direitos reservados. Veja [LICENSE.txt](LICENSE.txt).
""")
print('site público em', DEST)
