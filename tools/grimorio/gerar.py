"""Gera GrimoireData.java (conteúdo do Grimório de Ametista) a partir do texto abaixo e das receitas JSON do mod."""
import json, glob, os, sys
ROOT=sys.argv[1]
RES=ROOT+'/src/main/resources'; NS='amethystguardian'
TEX_ITEM=RES+'/assets/amethystguardian/textures/item/'
VANILLA_BLOCK_TEX={'amethyst_block':'block/amethyst_block','bone_block':'block/bone_block_side','purple_wool':'block/purple_wool',
    'black_wool':'block/black_wool','glass':'block/glass','crying_obsidian':'block/crying_obsidian','quartz_block':'block/quartz_block_side',
    'budding_amethyst':'block/budding_amethyst'}
BLOCK_IDS={'amethyst_block','bone_block','purple_wool','black_wool','glass','crying_obsidian','quartz_block','budding_amethyst',
           'amethyst_altar','amethyst_pillar','amethyst_brazier','amethyst_standard','amethyst_throne','crystal_essence'}
def tex(full):
    ns,n=full.split(':')
    if ns=='minecraft': return f"minecraft:textures/{VANILLA_BLOCK_TEX.get(n,'item/'+n)}.png"
    if n=='crystal_essence': return f"{NS}:textures/item/crystal_essence_icon.png"
    return f"{NS}:textures/item/{n}.png"
def key(full):
    ns,n=full.split(':'); return f"{'block' if n in BLOCK_IDS else 'item'}.{ns}.{n}"
def I(n): return tex(n if ':' in n else NS+':'+n)
def J(s): return json.dumps(s,ensure_ascii=False)

CH=[]
def chapter(name,icon): c=dict(name=name,icon=I(icon),pages=[]); CH.append(c); return c
def page(c,title,icons,text): c['pages'].append(dict(kind='text',title=title,icons=[I(i) for i in icons],text=text))

c=chapter('Começando','amethyst_grimoire')
page(c,'Bem-vindo',['amethyst_grimoire','minecraft:amethyst_shard'],
 "Este grimório reúne tudo sobre o mundo da §5Ametista§r: o Guardião, armaduras, armas, magia, acessórios, estruturas e o temido §5Colosso de Ametista§r.\n\nUse as setas para folhear e o §lÍndice§r para pular de capítulo. O botão §lConquistas§r abre a árvore de conquistas do mod, que funciona como um roteiro: cada conquista indica o próximo passo.")
page(c,'Atalhos',[],
 "§lK§r  abre este Grimório\n§lJ§r  abre as conquistas de Ametista\n§lU§r  menu do Guardião\n§lI§r  mochila do Guardião\n§lH§r  modo da IA do Guardião\n§lZ X C V B R G§r  habilidades 1 a 7\n\nTodas as teclas podem ser trocadas em Opções → Controles → Amethyst Guardian.")
page(c,'Primeiros passos',['refined_amethyst_ingot','arcane_crystal'],
 "1. Junte §dfragmentos de ametista§r em geodos.\n2. Faça a §dBarra de Ametista Refinada§r (fragmentos + ferro): é a base de armas e ferramentas.\n3. Faça o §dCristal Arcano§r (fragmentos + lápis + bloco de ametista): é a base da magia.\n4. Monte o ritual e invoque seu §dGuardião§r (capítulo seguinte).")

c=chapter('O Guardião','crystal_essence')
page(c,'Ritual de invocação',['crystal_essence','minecraft:budding_amethyst'],
 "Monte no mesmo nível:\n• 1 §dametista brotante§r no centro;\n• 4 §dblocos de ametista§r nas faces;\n• 4 §dblocos de quartzo§r nos cantos.\n\nColoque a §dEssência de Cristal§r sobre a ametista brotante. Segure 1 fragmento de ametista e clique nela com o botão direito: o Guardião surge e fica vinculado a você.")
page(c,'Convivendo',[],
 "O Guardião segue você, ataca monstros, protege você de agressores e ganha experiência lutando.\n\n§lU§r abre o menu (status, habilidades e opções), §lI§r abre a mochila dele e §lH§r alterna o comportamento: agressivo, defensivo ou ficar.\n\nSe ele cair, ele volta depois de algum tempo. Se você morrer, ele reaparece perto de você.")
page(c,'Habilidades',[],
 "§lZ§r Nova de Cristal\n§lX§r Rajada Prismática\n§lC§r Investida Cristalina\n§lV§r Bênção de Ametista (cura)\n§lB§r Tempestade de Cristais\n§lR§r Escudo de Ametista (2 cargas que bloqueiam golpes)\n§lG§r Aura Prismática\n\nAs habilidades evoluem com o nível do Guardião. O HUD acima da hotbar mostra a recarga de cada uma.")

c=chapter('Armaduras','regalia_chestplate')
page(c,'Quatro conjuntos',['amethyst_chestplate','prismatic_chestplate','abyssal_chestplate','regalia_chestplate'],
 "Cada conjunto tem um modelo 3D próprio e um bônus quando você veste as 4 peças:\n\n§dAmetista§r: Resistência I\n§dPrismática§r: Velocidade I, leve\n§dAbissal§r: Força I, a mais resistente\n§dRegalia§r: Regeneração I + Resistência I, nível netherite, com coroa, manto e asas de cristal")
page(c,'Regalia de Ametista',['regalia_helmet','golden_filigree','cut_amethyst_cluster','shadow_silk','regal_core'],
 "A Regalia usa materiais próprios: §dFiligrana Dourada§r, §dAglomerado de Ametista Lapidado§r, §dSeda Sombria§r e o §dNúcleo Régio§r, que leva uma Essência de Cristal.\n\nO conserto na bigorna é feito com Filigrana ou Aglomerado.")

c=chapter('Armas e Ferramentas','amethyst_sword')
page(c,'Conjunto Warden',['amethyst_sword','amethyst_pickaxe','amethyst_axe','amethyst_shovel','amethyst_hoe'],
 "Feitas com Barra Refinada e osso. São mais rápidas que as de diamante e soltam estilhaços ao quebrar blocos.\n\nA §dEspada§r espalha cristais a cada golpe e o §dMachado§r deixa o alvo lento. O conserto é feito com Barra Refinada.")
page(c,'Lâminas antigas',['amethyst_blade','prismatic_saber','abyssal_greatsword','crystal_katana','geode_scimitar','stellar_edge'],
 "§dLâmina§r: estilhaços\n§dSabre Prismático§r: Fraqueza no alvo\n§dMontante Abissal§r: Murchar + onda\n§dKatana de Cristal§r: Veneno\n§dCimitarra de Geodo§r: rouba vida\n§dGume Estelar§r: dá Força a você")
page(c,'Longo alcance',['amethyst_bow','amethyst_crossbow','amethyst_arrow'],
 "O §dArco§r e a §dBesta de Ametista§r deixam um rastro de cristal e estilhaçam no impacto.\n\nA §dFlecha de Ametista§r tem +1,5 de dano e funciona em qualquer arco ou besta.")

c=chapter('Magia','arcane_staff')
page(c,'Clique direito',['arcane_staff','amethyst_orb','amethyst_wand','amethyst_tome'],
 "§dCajado Arcano§r: 5 projéteis teleguiados\n§dOrbe§r: cura você e os aliados próximos\n§dVarinha§r: 1 projétil rápido\n§dLivro de Ametista§r: espinhos de cristal brotam do chão e lançam os monstros para cima\n\nCada um tem recarga própria e gasta durabilidade.")
page(c,'Armas régias',['regal_scepter','regal_wand'],
 "O §dCetro Régio§r dispara 3 projéteis e, no golpe, deixa o alvo lento e brilhando.\n\nA §dVarinha Régia§r dispara 1 projétil, com recarga curta.")

c=chapter('Defesa e Acessórios','amethyst_shield')
page(c,'Escudo e Totem',['amethyst_shield','amethyst_totem'],
 "O §dEscudo de Ametista§r bloqueia como um escudo comum e devolve estilhaços em quem bater nele.\n\nO §dTotem de Ametista§r, segurado na mão, salva você da morte com uma explosão de cristais.")
page(c,'Slots de acessório',['amethyst_ring','amethyst_bracelet','amethyst_amulet'],
 "Ao lado do inventário ficam 3 slots: §dAnel§r (Pressa I), §dBracelete§r (Força I) e §dAmuleto§r (Resistência I + Absorção).\n\nO efeito só funciona com o item §lequipado§r. Para equipar, clique no slot com o item ou dê clique direito com ele na mão.\n\nA posição dos slots pode ser trocada em ESC → Amethyst Guardian → Slots de acessórios.")

c=chapter('Consumíveis','amethyst_apple')
page(c,'Comidas e poções',['amethyst_apple','arcane_amethyst_potion','amethyst_fragment'],
 "§dMaçã de Ametista§r: Absorção II, Regeneração II e Resistência\n§dPoção Arcana§r: Visão Noturna, Velocidade, Força e Regeneração\n§dFragmento de Ametista§r: lanche rápido com Velocidade e XP. Também é a oferenda do Altar")
page(c,'Coração de Ametista',['amethyst_heart'],
 "Cai apenas do §5Colosso de Ametista§r.\n\nClique direito: §d+2 corações permanentes§r, até +6 no total. O bônus continua mesmo depois de morrer.")

c=chapter('Estruturas','amethyst_altar')
page(c,'Altar de Ametista',['amethyst_altar','amethyst_fragment','geode_seal'],
 "Ofereça um §dFragmento de Ametista§r para receber Força II e Regeneração por 60 s.\n\nOfereça um §5Selo do Geodo§r para iniciar o ritual que desperta o §5Colosso de Ametista§r.")
page(c,'Decoração',['amethyst_pillar','amethyst_brazier','amethyst_standard','amethyst_throne'],
 "§dPilar§r: luz suave\n§dBraseiro§r: chama roxa animada, luz máxima e som de crepitar\n§dEstandarte§r: vira para você ao ser colocado\n§dTrono§r: clique direito para sentar (agache para levantar); dá Regeneração")

c=chapter('Colosso de Ametista','geode_seal')
page(c,'Despertar',['geode_seal','amethyst_altar'],
 "Faça um §5Selo do Geodo§r com Cristal Arcano, calcita e um diamante.\n\nOfereça o selo ao §dAltar de Ametista§r. O chão treme por 6 segundos e o Colosso — um guardião de ametista armado com uma foice — sai da terra do outro lado do altar.\n\n§cPrepare-se antes:§r ele tem 400 de vida e armadura pesada.")
page(c,'Fases',[],
 "§lFase 1§r: §dGancho Ascendente§r (lança para o alto), §dRedemoinho da Foice§r (depois fica tonto) e §dTrilha de Espinhos§r (desvie para o lado).\n\n§lFase 2§r (50%): bate no peito, ruge e libera a §dInvestida§r (bater na parede o atordoa), o §dSalto Esmagador§r e os §dEspíritos de Ametista§r.\n\n§lFase 3§r (20%): fúria. Três trilhas em leque e onda dupla no salto.")
page(c,'Dicas e recompensa',['amethyst_heart','refined_amethyst_ingot','arcane_crystal'],
 "• Fique de lado em relação à §dTrilha de Espinhos§r.\n• Atraia a §dInvestida§r para perto de uma parede: ele fica atordoado.\n• Bata enquanto ele está tonto depois do Redemoinho.\n• Ele fica invulnerável enquanto ruge.\n\nRecompensa: §5Coração de Ametista§r, barras, cristais e, com sorte, a §5Foice de Ametista§r.")
page(c,'Santuário do Geodo',['amethyst_altar','amethyst_fragment'],
 "Nas profundezas (de y 4 até uns -40) existem §5Santuários do Geodo§r: fortalezas de §d3 andares§r ligados por escadarias e escadas em caracol.\n\nSiga o §dcaminho principal§r a partir do vestíbulo, descendo as escadas em caracol, até a arena no andar de baixo, onde dorme o §dColosso§r. Depois de vencido, o altar da arena aceita o Selo para invocá-lo de novo.\n\nNas salas: §dEsqueletos de Ametista§r, §dGuardiões de Geodo§r, §dAranhas de Cristal§r, §dSentinelas Fantasma§r, baús e cristais. O §dGuardião de Ametista§r só nasce no ritual.")
page(c,'Foice de Ametista',['amethyst_scythe'],
 "A arma do Colosso cai dele (50%).\n\n§lGolpe§r: a lâmina chicoteia.\n§lClique direito§r: §dCeifa de Cristal§r, um giro que fere tudo num raio de 4 blocos (recarga de 6 s).\n\nOs anéis giram, a gema flutua e os estilhaços orbitam a lâmina. Repare com Barra de Ametista Refinada.")

# ---------------- receitas
order=['refined_amethyst_ingot','arcane_crystal','amethyst_fragment','amethyst_grimoire','geode_seal','crystal_essence',
 'golden_filigree','cut_amethyst_cluster','shadow_silk','regal_core',
 'amethyst_helmet','amethyst_chestplate','amethyst_leggings','amethyst_boots','prismatic_helmet','prismatic_chestplate','prismatic_leggings','prismatic_boots',
 'abyssal_helmet','abyssal_chestplate','abyssal_leggings','abyssal_boots','regalia_helmet','regalia_chestplate','regalia_leggings','regalia_boots',
 'amethyst_sword','amethyst_pickaxe','amethyst_axe','amethyst_shovel','amethyst_hoe','amethyst_blade','prismatic_saber','abyssal_greatsword','crystal_katana',
 'geode_scimitar','stellar_edge','amethyst_bow','amethyst_crossbow','amethyst_arrow','arcane_staff','amethyst_orb','amethyst_wand','amethyst_tome',
 'regal_scepter','regal_wand','amethyst_shield','amethyst_totem','amethyst_amulet','amethyst_ring','amethyst_bracelet','amethyst_apple',
 'arcane_amethyst_potion','amethyst_altar','amethyst_pillar','amethyst_brazier','amethyst_standard','amethyst_throne']
files={os.path.basename(f)[:-5]:f for f in glob.glob(RES+'/data/amethystguardian/recipe/*.json')}
missing=[k for k in files if k not in order]; order+=missing
rc=chapter('Receitas','minecraft:crafting_table' if False else 'amethyst_grimoire')
rc['icon']='minecraft:textures/block/crafting_table_front.png'
for n in order:
    if n not in files: continue
    r=json.load(open(files[n],encoding='utf-8'))
    rows=[row.ljust(3) for row in r['pattern']]+['   ']*(3-len(r['pattern']))
    grid=[]; keys=[]
    for row in rows:
        for ch in row.ljust(3)[:3]:
            if ch==' ': grid.append(None)
            else: grid.append(tex(r['key'][ch]))
    legend=[]
    for ch,v in r['key'].items(): legend.append(key(v))
    res=r['result']['id']
    rc['pages'].append(dict(kind='recipe',title=key(res),icons=[tex(res)],grid=grid,legend=legend,count=r['result'].get('count',1)))

# ---------------- Java
def jarr(xs): return 'new String[]{'+','.join('null' if x is None else J(x) for x in xs)+'}'
out=[]
for c in CH:
    pages=[]
    for p in c['pages']:
        if p['kind']=='text':
            pages.append(f"GrimoireData.Page.text({J(p['title'])}, {jarr(p['icons'])}, {J(p['text'])})")
        else:
            pages.append(f"GrimoireData.Page.recipe({J(p['title'])}, {J(p['icons'][0])}, {jarr(p['grid'])}, {jarr(p['legend'])}, {p['count']})")
    out.append(f"        new Chapter({J(c['name'])}, {J(c['icon'])}, List.of(\n            "+",\n            ".join(pages)+"))")
java=f'''package br.com.amethystguardian.client;

import java.util.List;

/** Conteúdo do Grimório de Ametista. GERADO por tools/grimorio/gerar.py (as receitas vêm dos JSONs do mod). */
public final class GrimoireData {{
    private GrimoireData() {{}}

    /** Página: texto (title = título) ou receita (title = chave de tradução do resultado). */
    public record Page(boolean recipe, String title, String[] icons, String text, String[] grid, String[] legend, int count) {{
        static Page text(String title, String[] icons, String text) {{ return new Page(false, title, icons, text, null, null, 0); }}
        static Page recipe(String key, String icon, String[] grid, String[] legend, int count) {{
            return new Page(true, key, new String[]{{icon}}, "", grid, legend, count);
        }}
    }}

    public record Chapter(String name, String icon, List<Page> pages) {{}}

    public static final List<Chapter> CHAPTERS = List.of(
{",\n".join(out)}
    );
}}
'''
open(ROOT+'/src/main/java/br/com/amethystguardian/client/GrimoireData.java','w',encoding='utf-8').write(java)
# conferência: texturas do mod existem
bad=[t for c in CH for p in c['pages'] for t in (p.get('icons',[])+[g for g in p.get('grid',[]) if g]) if t.startswith(NS) and not os.path.exists(RES+'/assets/'+NS+'/'+t.split(':')[1])]
print('capitulos',len(CH),'paginas',sum(len(c['pages']) for c in CH),'receitas',len(rc['pages']),'faltando',sorted(set(bad)))
