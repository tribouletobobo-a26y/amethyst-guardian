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
#   {{item:id}}                 ícone + nome do item, com link para a ficha dele
#   {{entidade:id}}             nome da criatura, com link para a ficha dela
#   {{criaturas}}               cartões de todas as criaturas
# Cada item ganha uma ficha automática (item-<id>.html) e cada criatura uma (entidade-<id>.html),
# com o texto de tools/pagina/itens_info.py + receitas, saque e "usado em" lidos do mod.
import os, re, json, glob, shutil, html
import markdown, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from itens_info import ITENS, ENTIDADES, ICONE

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

def item_url(full):
    ns, k = full.split(':')
    if ns == 'amethystguardian': return f'item-{k}.html' if k in ITENS else None
    return 'https://pt.minecraft.wiki/w/Especial:Pesquisar?search=' + urllib.parse.quote(name_of(full))

def icon_html(full, size=32, cls='ic', link=True):
    ns, k = full.split(':')
    nm = html.escape(name_of(full))
    if ns == 'amethystguardian' and icon_file(ICONE.get(k, k)):
        tag = f'<img class="{cls}" src="icones/{icon_file(ICONE.get(k, k))}.png" alt="{nm}" title="{nm}" width="{size}" height="{size}" loading="lazy">'
    else:
        col = VANILLA.get(k, ('', '#777'))[1]
        ab = ''.join(w[0] for w in name_of(full).split()[:2]).upper()
        tag = f'<span class="{cls} van" style="--c:{col};width:{size}px;height:{size}px" title="{nm}">{ab}</span>'
    url = item_url(full) if link else None
    if not url: return tag
    ext = ' target="_blank" rel="noopener"' if url.startswith('http') else ''
    return f'<a class="ilink" href="{url}"{ext}>{tag}</a>'

def item_link(full, size=20):
    """ícone + nome, tudo num link só"""
    url = item_url(full); nm = html.escape(name_of(full))
    inner = f'{icon_html(full, size, "ic sm", link=False)} {nm}'
    if not url: return inner
    ext = ' target="_blank" rel="noopener"' if url.startswith('http') else ''
    return f'<a class="ilink nm" href="{url}"{ext}>{inner}</a>'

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
    if not pat and 'ingredient' in d:                       # fornalha: ingrediente -> resultado
        pat = [' X ']; key = {'X': ing_id(d['ingredient'])}
    if not pat and 'ingredients' in d:                      # sem forma: ingredientes em ordem na grade
        letras = 'ABCDEFGHI'; ings = d['ingredients'][:9]
        key = {letras[i]: ing_id(v) for i, v in enumerate(ings)}
        seq = letras[:len(ings)].ljust(9)
        pat = [seq[0:3], seq[3:6], seq[6:9]]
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
    legend = ''.join(f'<li>{item_link(u)}</li>' for u in used)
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
        link = item_url(full)
        inner = f'{icon_html(full, 48, link=False)}<span>{html.escape(name_of(full))}</span>'
        out += f'<a class="item" href="{link}">{inner}</a>' if link else f'<span class="item">{inner}</span>'
    return f'<div class="items">{out}</div>'

CAT_ORDEM = ['Armadura', 'Arma', 'Arma de longo alcance', 'Munição', 'Arma lendária', 'Arma da Regalia', 'Item mágico', 'Ferramenta',
             'Defesa', 'Acessório', 'Comida', 'Poção', 'Comida e oferenda', 'Troféu do chefe', 'Invocação', 'Invocação (bloco)', 'Guia',
             'Material', 'Material da Regalia', 'Bloco', 'Bloco decorativo']

def item_order():
    pos = {k: i for i, k in enumerate(ITENS)}
    return sorted(ITENS, key=lambda k: (CAT_ORDEM.index(ITENS[k]['cat']) if ITENS[k]['cat'] in CAT_ORDEM else 99, pos[k]))

def catalog():
    out = ''; cur = None
    for k in item_order():
        full = 'amethystguardian:' + k; c = ITENS[k]['cat']
        if c != cur:
            if cur is not None: out += '</tbody></table></div>'
            out += f'<h3 id="cat-{slug(c)}">{html.escape(c)}</h3><div class="scroll"><table class="cat"><tbody>'; cur = c
        how = 'receita' if any(r for r in RECIPES.values() if res_id(r) == full) else ('saque' if LOOT_SRC.get(full) else '—')
        out += (f'<tr><td>{icon_html(full, 32)}</td><td><a href="item-{k}.html"><b>{html.escape(name_of(full))}</b></a>'
                f'<br><small>{html.escape(ITENS[k]["desc"].split(".")[0].replace("**", ""))}.</small></td><td><code>{full}</code></td><td>{how}</td></tr>')
    out += '</tbody></table></div>'
    return out + '<h3 id="criaturas">Criaturas</h3>' + creatures_html()

def creatures_html():
    out = ''
    for k, e in ENTIDADES.items():
        out += (f'<a class="item" href="entidade-{k}.html"><img class="ic" src="icones/{icon_file(e["icone"])}.png" alt="" width="48" height="48">'
                f'<span>{html.escape(e["nome"])}</span><small>{html.escape(e["cat"])}</small></a>')
    return f'<div class="items">{out}</div>'

def res_id(r):
    res = r.get('result', {}); return res.get('id') or res.get('item') if isinstance(res, dict) else res

# ------------------------------------------------------------------ saque (de onde cada item cai)
LOOT_NOMES = {
    'chests/geode_sanctuary': ('Baús do Santuário do Geodo', 'santuario.html#saque'),
    'chests/geode_sanctuary_treasury': ('Baú da tesouraria do Santuário', 'santuario.html#saque'),
    'entities/amethyst_colossus': ('Derrotar o Colosso de Ametista', 'entidade-amethyst_colossus.html'),
    'advancement/grimoire': ('Pegar o primeiro fragmento de ametista (conquista Ametista Arcana)', 'conquistas.html'),
}
LOOT_SRC = {}
for f in glob.glob(os.path.join(RES, 'data/amethystguardian/loot_table/*/*.json')):
    nome = os.path.relpath(f, os.path.join(RES, 'data/amethystguardian/loot_table'))[:-5].replace(os.sep, '/')
    if nome not in LOOT_NOMES: continue
    def _walk(x):
        if isinstance(x, dict):
            if str(x.get('type', '')).endswith('item') and 'name' in x:
                LOOT_SRC.setdefault(x['name'], [])
                if nome not in LOOT_SRC[x['name']]: LOOT_SRC[x['name']].append(nome)
            for v in x.values(): _walk(v)
        elif isinstance(x, list):
            for v in x: _walk(v)
    _walk(json.load(open(f, encoding='utf-8')))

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
    body = re.sub(r'\{\{item:([a-z0-9_]+)\}\}', lambda m: item_link('amethystguardian:' + m.group(1)), body)
    body = re.sub(r'\{\{entidade:([a-z0-9_]+)\}\}', lambda m: f'<a href="entidade-{m.group(1)}.html">{html.escape(ENTIDADES[m.group(1)]["nome"])}</a>', body)
    body = body.replace('{{todas_receitas}}', all_recipes()).replace('{{catalogo}}', catalog()).replace('{{criaturas}}', creatures_html())
    for k, v in esc.items(): body = body.replace(k, v)
    return body

CSS = open(os.path.join(os.path.dirname(__file__), 'wiki.css'), encoding='utf-8').read()
JS = open(os.path.join(os.path.dirname(__file__), 'wiki.js'), encoding='utf-8').read()

MD_EXT = ['tables', 'fenced_code', 'toc', 'attr_list', 'md_in_html', 'sane_lists']

def md_convert(text):
    md = markdown.Markdown(extensions=MD_EXT, extension_configs={'toc': {'slugify': lambda v, s: slug(v), 'toc_depth': '2-3'}})
    content = md.convert(shortcodes(text))
    toc = ''.join(f'<a href="#{t["id"]}">{html.escape(t["name"])}</a>' + ''.join(f'<a class="sub" href="#{c["id"]}">{html.escape(c["name"])}</a>' for c in t.get('children', []))
                  for t in md.toc_tokens)
    return content, toc

def sidebar(order, current):
    nav = ''
    for g in GROUPS:
        items = [m for m in order if m['grupo'] == g]
        if not items: continue
        links = ''
        for m in items:
            ic = f'<img src="icones/{icon_file(m["icone"]) or m["icone"]}.png" alt="" width="20" height="20">' if m.get('icone') else ''
            cur = ' aria-current="page"' if m['arquivo'] == current else ''
            links += f'<a href="{m["arquivo"]}"{cur}>{ic}<span>{html.escape(m["titulo"])}</span></a>'
        nav += f'<div class="grp"><b>{g}</b>{links}</div>'
    return nav

def pager(prev, nxt):
    return (f'<a class="pn prev" href="{prev[0]}"><small>Anterior</small>{html.escape(prev[1])}</a>' if prev else '<span></span>') + \
           (f'<a class="pn next" href="{nxt[0]}"><small>Próxima</small>{html.escape(nxt[1])}</a>' if nxt else '<span></span>')

def render(title, resumo, crumb, content, toc, nav, pn, edit=''):
    return f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · Wiki oBobo_kk</title>
<meta name="description" content="{html.escape(resumo)}">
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
<p class="crumb">{crumb}</p>
<h1>{html.escape(title)}</h1>
{content}
<nav class="pager">{pn}</nav>
{edit}
</article>
{f'<aside class="toc"><b>Nesta página</b>{toc}</aside>' if toc else ''}
</main>
</div>
<script>{JS}</script>
</body>
</html>'''

def search_entries(title, url, group, resumo, content):
    plain = re.sub(r'<[^>]+>', ' ', content)
    out = [{'t': title, 'u': url, 'g': group, 'x': (resumo + ' ' + re.sub(r'\s+', ' ', plain))[:4000]}]
    for sec in re.finditer(r'<h([23]) id="([^"]+)">(.*?)</h\1>(.*?)(?=<h[23] |$)', content, re.S):
        out.append({'t': re.sub(r'<[^>]+>', '', sec.group(3)), 'p': title, 'u': f'{url}#{sec.group(2)}', 'g': group,
                    'x': re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', sec.group(4)))[:1500]})
    return out

def infobox(img_html, nome, cat, attrs, ident=None):
    rows = ''.join(f'<tr><th>{html.escape(str(a))}</th><td>{html.escape(str(v))}</td></tr>' for a, v in attrs)
    idt = f'<p class="ibid"><code>{ident}</code></p>' if ident else ''
    return (f'<aside class="infobox"><div class="ibimg">{img_html}</div><b class="ibname">{html.escape(nome)}</b>'
            f'<span class="ibcat">{html.escape(cat)}</span>{idt}<table>{rows}</table></aside>')

def see_also(ver):
    if not ver: return ''
    return '\n\n## Veja também\n' + ''.join(f'- [{t}]({u})\n' for u, t in ver)

def item_page_md(k):
    full = 'amethystguardian:' + k; it = ITENS[k]
    md = it['desc'] + '\n'
    if it.get('uso'): md += '\n## Efeitos e uso\n' + it['uso'] + '\n'
    md += '\n## Como obter\n'
    if it.get('obter'): md += it['obter'] + '\n\n'
    makes = [rid for rid, r in RECIPES.items() if res_id(r) == full]
    if makes:
        md += 'Fabricado na **bancada de trabalho**:\n\n<div class="recipes" markdown="0">' + ''.join(recipe_html(r) for r in makes) + '</div>\n\n'
    loot = LOOT_SRC.get(full, [])
    if loot:
        md += 'Pode ser encontrado em:\n\n' + ''.join(f'- [{LOOT_NOMES[l][0]}]({LOOT_NOMES[l][1]})\n' for l in loot) + '\n'
    if not makes and not loot and not it.get('obter'):
        md += 'Disponível no modo criativo, na aba do mod.\n'
    uses = []
    for rid, r in RECIPES.items():
        ings = {ing_id(v) for v in r.get('key', {}).values()}
        if full in ings and res_id(r) not in uses: uses.append(res_id(r))
    if uses:
        md += '\n## Usado para fabricar\n' + items_html([u.split(':')[1] for u in uses]) + '\n'
    md += f'\n## Comando\n```\n/give @s {full}\n```\n'
    md += see_also(it.get('ver'))
    return md

def entity_page_md(k):
    e = ENTIDADES[k]
    md = e['desc'] + '\n\n'
    if e.get('img'): md += f'<img class="shot" src="{e["img"]}" alt="{html.escape(e["nome"])}">\n\n'
    md += e['corpo'] + '\n'
    if k != 'amethyst_bolt': md += f'\n## Comando\n```\n/summon amethystguardian:{k} ~ ~ ~\n```\n' if k != 'amethyst_spirit' else ''
    md += see_also(e.get('ver'))
    return md

def build():
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, 'icones'))
    for f in glob.glob(os.path.join(TEX, '*.png')):
        if not f.endswith('_glowmask.png'): shutil.copy(f, os.path.join(OUT, 'icones'))
    for f in glob.glob(os.path.join(GUI, '*.png')): shutil.copy(f, os.path.join(OUT, 'icones'))
    # ícones grandes (128x128) viram 64x64 para a página ficar leve e nítida
    from PIL import Image
    for f in glob.glob(os.path.join(OUT, 'icones', '*.png')):
        im = Image.open(f)
        if im.size[0] > 64: im.convert('RGBA').resize((64, 64), Image.LANCZOS).save(f)
    pages = [parse(p) for p in sorted(glob.glob(os.path.join(SRC, '*.md')))]
    if PUBLICO:
        pages = [(m, re.sub(re.escape(REPO_FONTE) + r'(?![\w-])', REPO_PUBLICO, re.sub(r'<!--fonte-->.*?<!--/fonte-->\n?', '', b, flags=re.S))) for m, b in pages if m['arquivo'] != 'desenvolvedores.html']
    pages.sort(key=lambda p: (GROUPS.index(p[0]['grupo']) if p[0]['grupo'] in GROUPS else 99, p[0]['ordem']))
    order = [p[0] for p in pages]
    index = []
    def write(name, page): open(os.path.join(OUT, name), 'w', encoding='utf-8').write(page)

    for i, (meta, body) in enumerate(pages):
        content, toc = md_convert(body)
        prev = order[i - 1] if i > 0 else None; nxt = order[i + 1] if i + 1 < len(order) else None
        pn = pager((prev['arquivo'], prev['titulo']) if prev else None, (nxt['arquivo'], nxt['titulo']) if nxt else None)
        edit = '' if PUBLICO else f'<p class="edit"><a href="{REPO}/edit/main/tools/pagina/wiki/{meta["arquivo"][:-5]}.md">Editar esta página no GitHub</a> · gerada por <code>tools/pagina/wiki.py</code></p>'
        write(meta['arquivo'], render(meta['titulo'], meta.get('resumo', ''), html.escape(meta['grupo']), content, toc, sidebar(order, meta['arquivo']), pn, edit))
        index += search_entries(meta['titulo'], meta['arquivo'], meta['grupo'], meta.get('resumo', ''), content)

    # fichas dos itens
    nav_itens = sidebar(order, 'catalogo.html')
    ids = item_order()
    for i, k in enumerate(ids):
        full = 'amethystguardian:' + k; it = ITENS[k]; nm = name_of(full)
        content, toc = md_convert(item_page_md(k))
        box = infobox(icon_html(full, 96, 'ic big', link=False), nm, it['cat'], it.get('attrs', []), full)
        prev = ids[i - 1] if i > 0 else None; nxt = ids[i + 1] if i + 1 < len(ids) else None
        pn = pager((f'item-{prev}.html', name_of('amethystguardian:' + prev)) if prev else None,
                   (f'item-{nxt}.html', name_of('amethystguardian:' + nxt)) if nxt else None)
        crumb = f'<a href="catalogo.html">Itens</a> › <a href="catalogo.html#cat-{slug(it["cat"])}">{html.escape(it["cat"])}</a>'
        resumo = re.sub(r'[*\[\]]|\([^)]*\.html[^)]*\)', '', it['desc'])
        write(f'item-{k}.html', render(nm, resumo, crumb, box + content, toc, nav_itens, pn))
        index += search_entries(nm, f'item-{k}.html', 'Item · ' + it['cat'], resumo + ' ' + full, content)

    # fichas das criaturas
    nav_cri = sidebar(order, 'criaturas.html')
    ek = list(ENTIDADES)
    for i, k in enumerate(ek):
        e = ENTIDADES[k]
        content, toc = md_convert(entity_page_md(k))
        img = f'<img class="ic big" src="icones/{icon_file(e["icone"])}.png" alt="" width="96" height="96">'
        box = infobox(img, e['nome'], e['cat'], e.get('attrs', []), f'amethystguardian:{k}' if k != 'amethyst_spirit' else 'minecraft:vex')
        prev = ek[i - 1] if i > 0 else None; nxt = ek[i + 1] if i + 1 < len(ek) else None
        pn = pager((f'entidade-{prev}.html', ENTIDADES[prev]['nome']) if prev else None, (f'entidade-{nxt}.html', ENTIDADES[nxt]['nome']) if nxt else None)
        resumo = re.sub(r'[*\[\]]|\([^)]*\.html[^)]*\)', '', e['desc'])
        write(f'entidade-{k}.html', render(e['nome'], resumo, '<a href="criaturas.html">Criaturas</a>', box + content, toc, nav_cri, pn))
        index += search_entries(e['nome'], f'entidade-{k}.html', 'Criatura · ' + e['cat'], resumo, content)

    json.dump(index, open(os.path.join(OUT, 'busca.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print(len(pages), 'páginas,', len(ids), 'fichas de itens,', len(ek), 'fichas de criaturas,', len(RECIPES), 'receitas,', len(index), 'entradas de busca')

if __name__ == '__main__':
    build()
