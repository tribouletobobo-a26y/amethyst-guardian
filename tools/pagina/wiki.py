# Gera a Wiki do mod (GitHub Pages) em docs/wiki/ a partir das páginas Markdown de tools/pagina/wiki/.
# Rode da raiz do projeto:  python3 tools/pagina/wiki.py
#
# Cada página começa com um cabeçalho:
#   ---
#   titulo: Guardião de Ametista
#   grupo: Guardião            (seção do menu lateral)
#   ordem: 10                  (ordem dentro do grupo)
#   icone: crystal_essence_icon (ícone do item no menu; opcional)
#   resumo: frase curta para a busca e os cartões
#   ---
# Atalhos dentro do texto:
#   {{receita:item_id}}         grid de fabricação lido de data/amethystguardian/recipe/<item_id>.json
#   {{icone:item_id}}           ícone do item no meio do texto
#   {{itens:id1,id2,...}}       cartões de itens (ícone + nome, com link para a receita)
#   {{todas_receitas}}          todas as receitas, agrupadas
#   {{catalogo}}                catálogo de todos os itens e blocos
import os, re, json, glob, shutil, html
import markdown

ROOT = os.getcwd()
SRC = os.path.join(ROOT, 'tools/pagina/wiki')
OUT = os.environ.get('WIKI_OUT') or os.path.join(ROOT, 'docs/wiki')
# PUBLICO=1: versão para o site público (sem links para o código-fonte, sem a página de desenvolvedores).
PUBLICO = os.environ.get('PUBLICO') == '1'
RES = os.path.join(ROOT, 'src/main/resources')
REC = os.path.join(RES, 'data/amethystguardian/recipe')
TEX = os.path.join(RES, 'assets/amethystguardian/textures/item')
GUI = os.path.join(RES, 'assets/amethystguardian/textures/gui/skill')
LANG = json.load(open(os.path.join(RES, 'assets/amethystguardian/lang/pt_br.json'), encoding='utf-8'))
REPO_FONTE = 'https://github.com/tribouletobobo-a26y/amethyst-guardian'
REPO_PUBLICO = 'https://github.com/tribouletobobo-a26y/amethyst-guardian-wiki'
REPO = REPO_PUBLICO if PUBLICO else REPO_FONTE
GROUPS = ['Começando', 'Guardião', 'Chefe e mundo', 'Itens', 'Referência']

# ingredientes do jogo base: nome em português e cor da plaquinha
VANILLA = {
    'amethyst_shard': ('Fragmento de ametista', '#9a6be0'), 'amethyst_block': ('Bloco de ametista', '#8558c8'),
    'stick': ('Graveto', '#8a6a3c'), 'crying_obsidian': ('Obsidiana chorona', '#3a1460'), 'string': ('Linha', '#e8e8e8'),
    'quartz': ('Quartzo do Nether', '#e9e1d6'), 'iron_ingot': ('Barra de ferro', '#cfcfcf'), 'apple': ('Maçã', '#d5322f'),
    'ink_sac': ('Bolsa de tinta', '#2a2a36'), 'black_wool': ('Lã preta', '#1b1b20'), 'calcite': ('Calcita', '#e0e1dc'),
    'diamond': ('Diamante', '#4fe3d8'), 'bone': ('Osso', '#ece6cf'), 'tripwire_hook': ('Gancho de armadilha', '#9b8566'),
    'lapis_lazuli': ('Lápis-lazúli', '#2c55b8'), 'book': ('Livro', '#7b4a2a'), 'echo_shard': ('Fragmento de eco', '#0f5a66'),
    'glass': ('Vidro', '#bfe6f0'), 'bone_block': ('Bloco de osso', '#dcd6bd'), 'blaze_rod': ('Vara de blaze', '#f3b21c'),
    'purple_wool': ('Lã roxa', '#7a2fb0'), 'glowstone_dust': ('Pó de pedra luminosa', '#f2cf63'),
    'nether_wart': ('Fungo do Nether', '#8c1d22'), 'glass_bottle': ('Frasco de vidro', '#cfe8f2'),
    'gold_nugget': ('Pepita de ouro', '#f5d34a'), 'gold_ingot': ('Barra de ouro', '#f2c936'), 'feather': ('Pena', '#f4f4f4'),
    'totem_of_undying': ('Totem da Imortalidade', '#e6c23c'),
}

def name_of(full):
    ns, k = full.split(':')
    if ns == 'minecraft': return VANILLA.get(k, (k.replace('_', ' '), '#777'))[0]
    for p in ('item.amethystguardian.', 'block.amethystguardian.'):
        if p + k in LANG: return LANG[p + k]
    return k.replace('_', ' ')

def icon_file(k):
    for cand in (k, k + '_icon', k.replace('crystal_essence', 'crystal_essence_icon')):
        if os.path.exists(os.path.join(TEX, cand + '.png')): return cand
    return None

def icon_html(full, size=32, cls='ic'):
    ns, k = full.split(':')
    nm = html.escape(name_of(full))
    if ns == 'amethystguardian' and icon_file(k):
        return f'<img class="{cls}" src="icones/{icon_file(k)}.png" alt="{nm}" title="{nm}" width="{size}" height="{size}">'
    col = VANILLA.get(k, ('', '#777'))[1]
    ab = ''.join(w[0] for w in name_of(full).split()[:2]).upper()
    return f'<span class="{cls} van" style="--c:{col};width:{size}px;height:{size}px" title="{nm}">{ab}</span>'

# ------------------------------------------------------------------ receitas
RECIPES = {}
for f in sorted(glob.glob(os.path.join(REC, '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    RECIPES[os.path.basename(f)[:-5]] = d

def ing_id(v):
    if isinstance(v, str): return v if ':' in v else 'minecraft:' + v
    if isinstance(v, dict): return v.get('item') or v.get('tag', '?')
    if isinstance(v, list): return ing_id(v[0])
    return '?'

def recipe_html(rid):
    d = RECIPES.get(rid)
    if not d: return f'<p class="warn">Receita “{html.escape(rid)}” não encontrada.</p>'
    pat = d.get('pattern', []); key = {k: ing_id(v) for k, v in d.get('key', {}).items()}
    res = d['result']; rfull = res.get('id') or res.get('item'); cnt = res.get('count', 1)
    w = max(len(r) for r in pat); rows = [r.ljust(w) for r in pat]
    while len(rows) < 3: rows.append(' ' * w)
    cells = ''
    for r in rows:
        for c in (r + '   ')[:3]:
            cells += f'<span class="cell">{icon_html(key[c], 32) if c != " " and c in key else ""}</span>'
    used = []
    for r in rows:
        for c in r:
            if c != ' ' and c in key and key[c] not in used: used.append(key[c])
    legend = ''.join(f'<li>{icon_html(u, 20, "ic sm")} {html.escape(name_of(u))}</li>' for u in used)
    out = f'<span class="cell res">{icon_html(rfull, 40)}{f"<b>{cnt}</b>" if cnt > 1 else ""}</span>'
    return (f'<figure class="recipe" id="r-{rid}"><figcaption>{html.escape(name_of(rfull))}'
            f'{f" <small>(rende {cnt})</small>" if cnt > 1 else ""}</figcaption>'
            f'<div class="craft"><div class="grid">{cells}</div><span class="arrow">➜</span>{out}</div>'
            f'<ul class="legend">{legend}</ul></figure>')

REC_GROUPS = [
    ('Materiais', ['refined_amethyst_ingot', 'arcane_crystal', 'golden_filigree', 'cut_amethyst_cluster', 'shadow_silk', 'regal_core', 'crystal_essence', 'geode_seal']),
    ('Armaduras', [f'{s}_{p}' for s in ('amethyst', 'prismatic', 'abyssal', 'regalia') for p in ('helmet', 'chestplate', 'leggings', 'boots')]),
    ('Armas', ['amethyst_blade', 'prismatic_saber', 'abyssal_greatsword', 'crystal_katana', 'geode_scimitar', 'stellar_edge', 'amethyst_sword', 'amethyst_bow', 'amethyst_crossbow', 'amethyst_arrow', 'regal_scepter', 'regal_wand']),
    ('Magia e ferramentas', ['arcane_staff', 'amethyst_orb', 'amethyst_wand', 'amethyst_tome', 'amethyst_pickaxe', 'amethyst_axe', 'amethyst_shovel', 'amethyst_hoe', 'amethyst_grimoire']),
    ('Defesa e acessórios', ['amethyst_shield', 'amethyst_totem', 'amethyst_ring', 'amethyst_bracelet', 'amethyst_amulet']),
    ('Consumíveis', ['amethyst_apple', 'arcane_amethyst_potion', 'amethyst_fragment']),
    ('Blocos', ['amethyst_altar', 'amethyst_pillar', 'amethyst_brazier', 'amethyst_standard', 'amethyst_throne']),
]

def all_recipes():
    seen = set(); out = ''
    for g, ids in REC_GROUPS:
        ids = [i for i in ids if i in RECIPES]; seen |= set(ids)
        out += f'<h2 id="{slug(g)}">{g}</h2><div class="recipes">' + ''.join(recipe_html(i) for i in ids) + '</div>'
    rest = [i for i in RECIPES if i not in seen]
    if rest: out += '<h2 id="outras">Outras</h2><div class="recipes">' + ''.join(recipe_html(i) for i in rest) + '</div>'
    return out

def items_html(ids):
    out = ''
    for i in ids:
        full = 'amethystguardian:' + i
        link = f'receitas.html#r-{i}' if i in RECIPES else None
        inner = f'{icon_html(full, 48)}<span>{html.escape(name_of(full))}</span>'
        out += f'<a class="item" href="{link}">{inner}</a>' if link else f'<span class="item">{inner}</span>'
    return f'<div class="items">{out}</div>'

def catalog():
    keys = sorted({k.split('.')[-1] for k in LANG if k.startswith(('item.amethystguardian.', 'block.amethystguardian.')) and k.count('.') == 2})
    rows = ''
    for k in keys:
        full = 'amethystguardian:' + k
        if not icon_file(k) and k not in RECIPES: continue
        how = f'<a href="receitas.html#r-{k}">receita</a>' if k in RECIPES else '—'
        rows += f'<tr><td>{icon_html(full, 32)}</td><td>{html.escape(name_of(full))}</td><td><code>{full}</code></td><td>{how}</td></tr>'
    return f'<div class="scroll"><table class="cat"><thead><tr><th></th><th>Nome</th><th>ID</th><th>Como obter</th></tr></thead><tbody>{rows}</tbody></table></div>'

# ------------------------------------------------------------------ páginas
def slug(t):
    t = t.lower()
    for a, b in (('ã', 'a'), ('á', 'a'), ('â', 'a'), ('à', 'a'), ('é', 'e'), ('ê', 'e'), ('í', 'i'), ('ó', 'o'), ('ô', 'o'), ('õ', 'o'), ('ú', 'u'), ('ç', 'c')):
        t = t.replace(a, b)
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')

def parse(path):
    txt = open(path, encoding='utf-8').read()
    m = re.match(r'---\n(.*?)\n---\n', txt, re.S)
    meta = dict(l.split(':', 1) for l in m.group(1).splitlines() if ':' in l)
    meta = {k.strip(): v.strip() for k, v in meta.items()}
    meta['ordem'] = int(meta.get('ordem', 99))
    meta['arquivo'] = os.path.basename(path)[:-3] + '.html'
    return meta, txt[m.end():]

def shortcodes(body):
    esc = {}
    def _hold(m):
        k = f'\x00{len(esc)}\x00'; esc[k] = m.group(0)[1:]; return k
    body = re.sub(r'\\\{\{[^}]*\}\}', _hold, body)  # \{{...}} = texto literal
    body = re.sub(r'\{\{receita:([a-z0-9_]+)\}\}', lambda m: recipe_html(m.group(1)), body)
    body = re.sub(r'\{\{icone:([a-z0-9_:]+)\}\}', lambda m: icon_html(m.group(1) if ':' in m.group(1) else 'amethystguardian:' + m.group(1), 20, 'ic sm'), body)
    body = re.sub(r'\{\{itens:([a-z0-9_, ]+)\}\}', lambda m: items_html([x.strip() for x in m.group(1).split(',')]), body)
    body = body.replace('{{todas_receitas}}', all_recipes()).replace('{{catalogo}}', catalog())
    for k, v in esc.items(): body = body.replace(k, v)
    return body

CSS = open(os.path.join(os.path.dirname(__file__), 'wiki.css'), encoding='utf-8').read()
JS = open(os.path.join(os.path.dirname(__file__), 'wiki.js'), encoding='utf-8').read()

def build():
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, 'icones'))
    for f in glob.glob(os.path.join(TEX, '*.png')):
        if not f.endswith('_glowmask.png'): shutil.copy(f, os.path.join(OUT, 'icones'))
    for f in glob.glob(os.path.join(GUI, '*.png')): shutil.copy(f, os.path.join(OUT, 'icones'))
    pages = [parse(p) for p in sorted(glob.glob(os.path.join(SRC, '*.md')))]
    if PUBLICO:
        pages = [(m, re.sub(re.escape(REPO_FONTE) + r'(?![\w-])', REPO_PUBLICO, re.sub(r'<!--fonte-->.*?<!--/fonte-->\n?', '', b, flags=re.S))) for m, b in pages if m['arquivo'] != 'desenvolvedores.html']
    pages.sort(key=lambda p: (GROUPS.index(p[0]['grupo']) if p[0]['grupo'] in GROUPS else 99, p[0]['ordem']))
    order = [p[0] for p in pages]
    index = []
    for i, (meta, body) in enumerate(pages):
        md = markdown.Markdown(extensions=['tables', 'fenced_code', 'toc', 'attr_list', 'md_in_html', 'sane_lists'],
                               extension_configs={'toc': {'slugify': lambda v, s: slug(v), 'toc_depth': '2-3'}})
        content = md.convert(shortcodes(body))
        toc = ''.join(f'<a href="#{t["id"]}">{html.escape(t["name"])}</a>' + ''.join(f'<a class="sub" href="#{c["id"]}">{html.escape(c["name"])}</a>' for c in t.get('children', []))
                      for t in md.toc_tokens)
        # menu lateral
        nav = ''
        for g in GROUPS:
            items = [m for m in order if m['grupo'] == g]
            if not items: continue
            links = ''
            for m in items:
                ic = f'<img src="icones/{icon_file(m["icone"]) or m["icone"]}.png" alt="" width="20" height="20">' if m.get('icone') else ''
                cur = ' aria-current="page"' if m['arquivo'] == meta['arquivo'] else ''
                links += f'<a href="{m["arquivo"]}"{cur}>{ic}<span>{html.escape(m["titulo"])}</span></a>'
            nav += f'<div class="grp"><b>{g}</b>{links}</div>'
        prev = order[i - 1] if i > 0 else None; nxt = order[i + 1] if i + 1 < len(order) else None
        pn = (f'<a class="pn prev" href="{prev["arquivo"]}"><small>Anterior</small>{html.escape(prev["titulo"])}</a>' if prev else '<span></span>') + \
             (f'<a class="pn next" href="{nxt["arquivo"]}"><small>Próxima</small>{html.escape(nxt["titulo"])}</a>' if nxt else '<span></span>')
        title = meta['titulo']
        page = f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · Wiki oBobo_kk</title>
<meta name="description" content="{html.escape(meta.get('resumo', ''))}">
<link rel="icon" href="icones/crystal_essence_icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Pixelify+Sans:wght@500;700&family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body>
<header class="top">
<button class="menu" id="menu" aria-label="Abrir o menu" aria-expanded="false">☰</button>
<a class="brand" href="index.html"><img src="icones/crystal_essence_icon.png" alt="" width="28" height="28"><span>oBobo_kk <em>Wiki</em></span></a>
<div class="search"><input id="q" type="search" placeholder="Buscar na wiki…" autocomplete="off" aria-label="Buscar na wiki"><div id="res" class="results" hidden></div></div>
<nav class="ext"><a href="../index.html">Site</a><a href="{'../index.html#downloads' if PUBLICO else REPO + '/releases'}">Downloads</a>{'' if PUBLICO else f'<a href="{REPO}">GitHub</a>'}</nav>
</header>
<div class="wrap">
<aside class="side" id="side">{nav}</aside>
<main>
<article>
<p class="crumb">{html.escape(meta['grupo'])}</p>
<h1>{html.escape(title)}</h1>
{content}
<nav class="pager">{pn}</nav>
{'' if PUBLICO else f'<p class="edit"><a href="{REPO}/edit/main/tools/pagina/wiki/{meta["arquivo"][:-5]}.md">Editar esta página no GitHub</a> · gerada por <code>tools/pagina/wiki.py</code></p>'}
</article>
{f'<aside class="toc"><b>Nesta página</b>{toc}</aside>' if toc else ''}
</main>
</div>
<script>{JS}</script>
</body>
</html>'''
        open(os.path.join(OUT, meta['arquivo']), 'w', encoding='utf-8').write(page)
        # índice de busca: um registro por seção (h2/h3) e um pela página
        plain = re.sub(r'<[^>]+>', ' ', content)
        index.append({'t': title, 'u': meta['arquivo'], 'g': meta['grupo'], 'x': (meta.get('resumo', '') + ' ' + re.sub(r'\s+', ' ', plain))[:4000]})
        for sec in re.finditer(r'<h([23]) id="([^"]+)">(.*?)</h\1>(.*?)(?=<h[23] |$)', content, re.S):
            index.append({'t': re.sub(r'<[^>]+>', '', sec.group(3)), 'p': title, 'u': f'{meta["arquivo"]}#{sec.group(2)}', 'g': meta['grupo'],
                          'x': re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', sec.group(4)))[:1500]})
    json.dump(index, open(os.path.join(OUT, 'busca.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print(len(pages), 'páginas,', len(RECIPES), 'receitas,', len(index), 'entradas de busca')

if __name__ == '__main__':
    build()
