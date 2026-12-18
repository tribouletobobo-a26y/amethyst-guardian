"""Gera GrimoireData.java (conteúdo do Grimório de Ametista) a partir do texto abaixo e das receitas JSON do mod."""
import json, glob, os, sys
ROOT=sys.argv[1]
RES=ROOT+'/src/main/resources'; NS='amethystguardian'
TEX_ITEM=RES+'/assets/amethystguardian/textures/item/'
VANILLA_BLOCK_TEX={'amethyst_block':'block/amethyst_block','bone_block':'block/bone_block_side','purple_wool':'block/purple_wool',
    'black_wool':'block/black_wool','glass':'block/glass','crying_obsidian':'block/crying_obsidian','quartz_block':'block/quartz_block_side',
    'budding_amethyst':'block/budding_amethyst'}
BLOCK_IDS={'tripwire_hook','smooth_basalt','calcite','amethyst_block','bone_block','purple_wool','black_wool','glass','crying_obsidian','quartz_block','budding_amethyst',
           'amethyst_altar','amethyst_pillar','amethyst_brazier','amethyst_standard','amethyst_throne','crystal_essence'}
MOD_BLOCKS={os.path.basename(f)[:-5] for f in glob.glob(RES+'/assets/amethystguardian/blockstates/*.json')}
VANILLA_BLOCK_TEX.update({'tripwire_hook':'block/tripwire_hook','smooth_basalt':'block/smooth_basalt','calcite':'block/calcite','compass':'item/compass_16'})
def tex(full):
    ns,n=full.split(':')
    if ns=='minecraft': return f"minecraft:textures/{VANILLA_BLOCK_TEX.get(n,'item/'+n)}.png"
    for cand in (n+'_icon', n):          # ícone próprio (essência, bússola, foice) ou textura do item
        if os.path.exists(TEX_ITEM+cand+'.png'): return f"{NS}:textures/item/{cand}.png"
    if os.path.exists(RES+'/assets/amethystguardian/textures/block/'+n+'.png'): return f"{NS}:textures/block/{n}.png"
    raise SystemExit('sem textura para '+full)
def key(full):
    ns,n=full.split(':')
    bloco = n in BLOCK_IDS if ns=='minecraft' else n in MOD_BLOCKS
    return f"{'block' if bloco else 'item'}.{ns}.{n}"
def I(n): return tex(n if ':' in n else NS+':'+n)
def J(s): return json.dumps(s,ensure_ascii=False)

CH=[]
def chapter(name,icon): c=dict(name=name,icon=I(icon),pages=[]); CH.append(c); return c
def page(c,title,icons,text): c['pages'].append(dict(kind='text',title=title,icons=[I(i) for i in icons],text=text))

c=chapter('Começando','amethyst_grimoire')
page(c,'Bem-vindo',['amethyst_grimoire','minecraft:amethyst_shard'],
 "Este grimório reúne tudo sobre o mundo da §5Ametista§r: o Guardião, armaduras, armas, magia, acessórios, o §5Santuário do Geodo§r e o temido §5Colosso de Ametista§r.\n\nUse as setas para folhear e o §lÍndice§r para pular de capítulo. O botão §lConquistas§r abre a árvore de conquistas do mod, que funciona como um roteiro: cada conquista indica o próximo passo.")
page(c,'Atalhos',[],
 "§lK§r  abre este Grimório\n§lJ§r  abre as conquistas de Ametista\n§lU§r  menu do Guardião\n§lI§r  mochila do Guardião\n§lH§r  modo da IA do Guardião\n§lZ X C V B R G§r  habilidades 1 a 7\n\nPara trocar qualquer tecla, mesmo sem ter um Guardião: §lESC → Amethyst Guardian → Teclas§r.")
page(c,'Primeiros passos',['refined_amethyst_ingot','arcane_crystal'],
 "1. Junte §dfragmentos de ametista§r em geodos.\n2. Faça a §dBarra de Ametista Refinada§r (fragmentos + ferro): é a base de armas e ferramentas.\n3. Faça o §dCristal Arcano§r (fragmentos + lápis + bloco de ametista): é a base da magia.\n4. Monte o ritual e invoque seu §dGuardião§r (capítulo seguinte).\n5. Faça uma §dBússola do Santuário§r e desça ao §5Santuário do Geodo§r.")
page(c,'Conquistas',['minecraft:amethyst_shard'],
 "São §d29 conquistas§r de Ametista. As marcadas com ★ são desafios e a ✦ é a mais difícil: derrotar todas as criaturas do santuário.\n\nAperte §lJ§r para ver a árvore. Se não souber o que fazer, a próxima conquista sem cor mostra o caminho.")

c=chapter('O Guardião','crystal_essence')
page(c,'Ritual de invocação',['crystal_essence','minecraft:budding_amethyst'],
 "Monte no mesmo nível:\n• 1 §dametista brotante§r no centro;\n• 4 §dblocos de ametista§r nas faces;\n• 4 §dblocos de quartzo§r nos cantos.\n\nColoque a §dEssência de Cristal§r sobre a ametista brotante. Segure 1 fragmento de ametista e clique nela com o botão direito: o Guardião surge e fica vinculado a você.")
page(c,'Convivendo',[],
 "O Guardião segue você, ataca monstros, protege você de agressores e ganha experiência lutando.\n\n§lU§r abre o menu (status, habilidades e opções) a qualquer distância, desde que ele esteja carregado. Se não estiver, a posição dele aparece no chat. §lI§r abre a mochila dele e §lH§r alterna o comportamento: agressivo, defensivo ou ficar.\n\nCuide dele: se ele morrer, ele larga a mochila e só volta com um novo ritual, do nível 1.")
page(c,'Habilidades',[],
 "§lZ§r Nova de Cristal\n§lX§r Rajada Prismática\n§lC§r Investida Cristalina\n§lV§r Bênção de Ametista (cura)\n§lB§r Tempestade de Cristais\n§lR§r Escudo de Ametista (2 cargas que bloqueiam golpes)\n§lG§r Aura Prismática\n\nAs habilidades evoluem com o nível do Guardião. O HUD acima da hotbar mostra a recarga de cada uma.")

page(c,'Infusões',['geode_core','phantom_essence','crystal_silk','crystallized_bone'],
 "Dê ao seu Guardião, com clique direito, os materiais das criaturas do santuário. Cada um deixa ele mais forte para sempre:\n\n§dNúcleo de Geodo§r: +4 de vida (até 5)\n§dEssência Fantasma§r: +1 de dano (até 5)\n§dSeda de Cristal§r: +5% de velocidade (até 4)\n§dOsso Cristalizado§r: +1 de armadura (até 5)\n\nNo máximo: +20 de vida, +5 de dano, +20% de velocidade e +5 de armadura. As infusões se perdem se ele morrer.")
page(c,'Apito do Guardião',['guardian_whistle','crystallized_bone'],
 "Feito com 4 §dOssos Cristalizados§r e 1 Fragmento de Ametista.\n\nClique direito: o seu Guardião aparece atrás de você, de qualquer distância, desde que esteja carregado na mesma dimensão. Recarga de 30 s, 64 usos.")

c=chapter('Armaduras','regalia_chestplate')
page(c,'Quatro conjuntos',['amethyst_chestplate','prismatic_chestplate','abyssal_chestplate','regalia_chestplate'],
 "Cada conjunto tem um modelo 3D próprio e um bônus quando você veste as 4 peças:\n\n§dAmetista§r: Espinhos de Cristal (quem bate em você leva 2 de dano), nível ferro\n§dPrismática§r: Velocidade I, leve\n§dAbissal§r: Força I, nível diamante, pesada\n§dRegalia§r: Regeneração I + Resistência I, acima da netherite, com coroa, manto e asas de cristal")
page(c,'Regalia de Ametista',['regalia_helmet','golden_filigree','cut_amethyst_cluster','shadow_silk','regal_core'],
 "A Regalia usa materiais próprios: §dFiligrana Dourada§r, §dAglomerado de Ametista Lapidado§r, §dSeda Sombria§r e o §dNúcleo Régio§r, que leva uma Essência de Cristal.\n\nO conserto na bigorna é feito com Filigrana ou Aglomerado.")

c=chapter('Armas e Ferramentas','amethyst_sword')
page(c,'Conjunto Warden',['amethyst_sword','amethyst_pickaxe','amethyst_axe','amethyst_shovel','amethyst_hoe'],
 "Feitas com Barra Refinada e osso, no nível do diamante e com mais durabilidade. Soltam estilhaços ao quebrar blocos.\n\nA §dEspada§r espalha cristais a cada golpe e o §dMachado§r deixa o alvo lento. O conserto é feito com Barra Refinada.")
page(c,'Lâminas antigas',['amethyst_blade','prismatic_saber','abyssal_greatsword','crystal_katana','geode_scimitar','stellar_edge'],
 "§dLâmina§r: estilhaços (nível ferro)\n§dSabre Prismático§r: Fraqueza no alvo\n§dMontante Abissal§r: Murchar + onda\n§dKatana de Cristal§r: Veneno, a mais rápida\n§dCimitarra de Geodo§r: rouba vida\n§dGume Estelar§r: dá Força a você (nível netherite)")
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
 "Ao lado do inventário ficam 3 slots: §dAnel§r (Pressa I), §dBracelete§r (Força I) e §dAmuleto§r (Resistência I + Absorção).\n\nO efeito só funciona com o item §lequipado§r. Para equipar, clique no slot com o item ou dê clique direito com ele na mão.\n\nA posição dos slots muda em §lESC → Amethyst Guardian → Interface → Slots de acessórios§r.")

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
page(c,'Blocos de construção',['amethyst_bricks','polished_amethyst','chiseled_amethyst','amethyst_tiles','crystal_lamp','amethyst_bookshelf'],
 "Os blocos do santuário também podem ser fabricados: §dTijolos de Ametista§r (com escada, laje e muro), §dTijolos Rachados§r (tijolos na fornalha), §dAmetista Polida§r, §dEntalhada§r, §dPilar Polido§r, §dLadrilhos§r, §dBloco de Geodo§r, §dLanterna§r, §dLâmpada de Cristal§r e §dEstante de Ametista§r.\n\nAs receitas estão no fim do Grimório.")

c=chapter('Santuário do Geodo','sanctuary_compass')
page(c,'A fortaleza',['amethyst_bricks','amethyst_altar'],
 "Nas profundezas existem §5Santuários do Geodo§r: labirintos de §d3 andares§r, como uma fortaleza. O andar de cima fica entre y 4 e -12; cada andar seguinte fica 14 blocos abaixo.\n\nTudo começa no §dvestíbulo§r. O §dcaminho principal§r (passadeira roxa) desce por duas escadas em caracol até a §5arena do Colosso§r, no fundo. Os corredores levam a capelas, bibliotecas, prisões, laboratórios, jardins, criptas e tesourarias.\n\nSó aparecem em chunks novos.")
page(c,'Bússola do Santuário',['sanctuary_compass','amethyst_fragment','minecraft:compass'],
 "Faça com uma §dbússola§r, 4 §dFragmentos de Ametista§r e 4 fragmentos de ametista.\n\nClique direito: a agulha passa a apontar para o santuário mais próximo e a distância aparece na tela. Só funciona na Superfície.\n\nCom §dXaero's Minimap§r, §dJourneyMap§r ou §dVoxelMap§r, vem no chat um botão para marcar o santuário no seu mapa.")
page(c,'Criaturas',['amethyst_skeleton','crystal_spider','amethyst_mite','phantom_sentinel','geode_golem'],
 "§dEsqueleto de Ametista§r: arqueiro que recua, mira à frente do seu passo, dispara rajadas e desvia.\n§dAranha de Cristal§r: salta, morde, recua e invoca §dTraças de Ametista§r.\n§dSentinela Fantasma§r: flutua em círculos acima de você, atira cristais em leque e se teleporta.\n§dGuardião de Geodo§r: gigante de martelo. Golpe para cima, martelada, giro e pisão com onda.\n\nElas dormem longe dos jogadores e renascem nas salas depois de mortas.")
page(c,'Como enfrentar',['geode_golem','phantom_sentinel'],
 "• Contra o §dEsqueleto§r, chegue perto pelas laterais: de longe ele leva vantagem.\n• Mate as §dTraças§r logo, antes que cerquem você.\n• Use arco ou besta na §dSentinela§r: ela fica no alto. Enquanto some, não leva dano.\n• O §dGuardião de Geodo§r avisa antes de cada golpe. Afaste-se da martelada e pule a onda do pisão. Se estiver cercado, ele gira.")
page(c,'Materiais das criaturas',['crystallized_bone','crystal_silk','amethyst_dust','phantom_essence','geode_core'],
 "Abatidas por você, as criaturas podem soltar um material próprio (Pilhagem aumenta a quantidade):\n\n§dEsqueleto§r: Osso Cristalizado (60%)\n§dAranha§r: Seda de Cristal (60%)\n§dTraça§r: Pó de Ametista (40%)\n§dSentinela§r: Essência Fantasma (50%)\n§dGuardião de Geodo§r: Núcleo de Geodo (35%)\n\nUse nas §dInfusões§r do Guardião e nos itens da próxima página.")
page(c,'O que fazer com eles',['geode_hammer','guardian_whistle','phantom_elixir','amethyst_arrow'],
 "§dMartelo de Geodo§r (2 Núcleos, Barra Refinada, 2 Ossos): arma pesada; clique direito no chão faz o §dPisão de Geodo§r, uma onda que fere e joga para cima (recarga de 8 s).\n§dApito do Guardião§r (Ossos): chama o Guardião.\n§dElixir Fantasma§r (Essência, Pó, garrafa): Invisibilidade, Visão Noturna e Queda Lenta por 2 min.\n§dPó + 4 flechas§r: 4 Flechas de Ametista.\n§dSeda§r: 3 linhas.")
page(c,'Saque',['refined_amethyst_ingot','arcane_crystal','geode_seal'],
 "Quanto mais fundo, melhor o baú:\n§dAndar de cima§r: livros, velas, comida, fragmentos. 10% de Selo do Geodo.\n§dAndar do meio§r: ferro, ouro, Barras Refinadas, Cristal Arcano, Poção Arcana. 25% de Selo.\n§dAndar de baixo§r: diamantes, esmeraldas, maçãs e equipamento encantado. 40% de Selo.\n\nO baú do pedestal das §5tesourarias§r tem um §5Selo do Geodo garantido§r e, no andar de baixo, chance de netherita e Essência de Cristal.")
page(c,'A arena',['amethyst_altar','geode_seal'],
 "No fundo do caminho principal dorme o §5Colosso de Ametista§r. Ele acorda quando você chega a uns 11 blocos.\n\nDepois de vencido, ele não renasce: ofereça um §5Selo do Geodo§r ao altar da arena para invocá-lo de novo.\n\nO §dGuardião de Ametista§r nunca aparece no santuário: ele só nasce no ritual.")

c=chapter('Colosso de Ametista','geode_seal')
page(c,'Despertar',['geode_seal','amethyst_altar'],
 "Faça um §5Selo do Geodo§r com Cristal Arcano, calcita e um diamante, ou ache um nos baús do santuário.\n\nOfereça o selo ao §dAltar de Ametista§r. O chão treme por 6 segundos e o Colosso — um guardião de ametista armado com uma foice — sai da terra do outro lado do altar.\n\n§cPrepare-se antes:§r ele tem 400 de vida e armadura pesada.")
page(c,'Fases',[],
 "§lFase 1§r: §dGancho Ascendente§r (lança para o alto), §dRedemoinho da Foice§r (depois fica tonto) e §dTrilha de Espinhos§r (desvie para o lado).\n\n§lFase 2§r (50%): bate no peito, ruge e libera a §dInvestida§r (bater na parede o atordoa), o §dSalto Esmagador§r e os §dEspíritos de Ametista§r.\n\n§lFase 3§r (20%): fúria. Três trilhas em leque e onda dupla no salto.")
page(c,'Dicas e recompensa',['amethyst_heart','refined_amethyst_ingot','arcane_crystal'],
 "• Fique de lado em relação à §dTrilha de Espinhos§r.\n• Atraia a §dInvestida§r para perto de uma parede: ele fica atordoado.\n• Bata enquanto ele está tonto depois do Redemoinho.\n• Ele fica invulnerável enquanto ruge.\n\nRecompensa: §5Coração de Ametista§r, barras, cristais e, com sorte, a §5Foice de Ametista§r.")
page(c,'Foice de Ametista',['amethyst_scythe'],
 "A arma do Colosso cai dele (50%).\n\n§lGolpe§r: a lâmina chicoteia.\n§lClique direito§r: §dCeifa de Cristal§r, um giro que fere tudo num raio de 4 blocos (recarga de 6 s).\n\nOs anéis giram, a gema flutua e os estilhaços orbitam a lâmina. Repare com Barra de Ametista Refinada.")

c=chapter('Configurações','minecraft:comparator')
page(c,'Onde fica',[],
 "Aperte §lESC§r e clique em §lAmethyst Guardian§r. Não precisa ter um Guardião. Com o §dMod Menu§r, o botão §lConfigurar§r abre a mesma tela.\n\n§lGráficos§r: Baixo, Médio, Alto ou Fabuloso. Ajustam partículas, brilho no escuro, brilho das armaduras e efeitos.\n§lSons§r: volume de cada tipo de som do mod.\n§lTeclas§r: todas as teclas do mod.\n§lInterface§r: barra de habilidades, escudo, slots e pontos no minimapa.")
page(c,'Regras do mundo',[],
 "Em §lJogo§r ficam a vida e o dano das criaturas e do Colosso (25% a 400%), se as criaturas dormem longe dos jogadores, o alcance e a espera da Bússola e se as Traças somem.\n\nNo mundo de um jogador você muda direto na tela. Num servidor, só o dono muda, no arquivo §oconfig/amethystguardian.json§r.")

# ---------------- receitas
order=['refined_amethyst_ingot','arcane_crystal','amethyst_fragment','amethyst_grimoire','geode_seal','sanctuary_compass','crystal_essence',
 'golden_filigree','cut_amethyst_cluster','shadow_silk','regal_core',
 'amethyst_helmet','amethyst_chestplate','amethyst_leggings','amethyst_boots','prismatic_helmet','prismatic_chestplate','prismatic_leggings','prismatic_boots',
 'abyssal_helmet','abyssal_chestplate','abyssal_leggings','abyssal_boots','regalia_helmet','regalia_chestplate','regalia_leggings','regalia_boots',
 'amethyst_sword','amethyst_pickaxe','amethyst_axe','amethyst_shovel','amethyst_hoe','amethyst_blade','prismatic_saber','abyssal_greatsword','crystal_katana',
 'geode_scimitar','stellar_edge','amethyst_bow','amethyst_crossbow','amethyst_arrow','arcane_staff','amethyst_orb','amethyst_wand','amethyst_tome',
 'regal_scepter','regal_wand','amethyst_shield','amethyst_totem','amethyst_amulet','amethyst_ring','amethyst_bracelet','amethyst_apple',
 'arcane_amethyst_potion','amethyst_altar','amethyst_pillar','amethyst_brazier','amethyst_standard','amethyst_throne',
 'guardian_whistle','geode_hammer','phantom_elixir','amethyst_arrow_from_dust','string_from_crystal_silk']
files={os.path.basename(f)[:-5]:f for f in glob.glob(RES+'/data/amethystguardian/recipe/*.json')}
missing=[k for k in files if k not in order]; order+=missing
rc=chapter('Receitas','minecraft:crafting_table' if False else 'amethyst_grimoire')
rc['icon']='minecraft:textures/block/crafting_table_front.png'
for n in order:
    if n not in files: continue
    r=json.load(open(files[n],encoding='utf-8'))
    if r['type']=='minecraft:smelting':     # fornalha: ingrediente em cima, fornalha no meio
        res=r['result']['id']
        rc['pages'].append(dict(kind='recipe',title=key(res),icons=[tex(res)],
            grid=[None,tex(r['ingredient']),None,None,'minecraft:textures/block/furnace_front.png',None,None,None,None],
            legend=[key(r['ingredient']),'block.minecraft.furnace'],count=r['result'].get('count',1)))
        continue
    if r['type']=='minecraft:crafting_shapeless':   # sem forma: ingredientes em ordem na grade
        ing=r['ingredients']; res=r['result']['id']
        grid=[tex(i) for i in ing]+[None]*(9-len(ing))
        legend=list(dict.fromkeys(key(i) for i in ing))
        rc['pages'].append(dict(kind='recipe',title=key(res),icons=[tex(res)],grid=grid,legend=legend,count=r['result'].get('count',1)))
        continue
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
