# Fichas de cada item, bloco e criatura do mod para a Wiki (usadas por wiki.py).
# Receitas, "usado em" e saque são lidos automaticamente dos arquivos do mod; aqui fica só o texto.
#
# Campos de cada item:
#   cat    categoria (aparece no topo da ficha e no catálogo)
#   desc   descrição em Markdown
#   attrs  lista de (atributo, valor) para a tabela
#   uso    como usar / efeitos (Markdown, opcional)
#   obter  texto extra de "Como obter" (Markdown, opcional; receitas e baús entram sozinhos)
#   ver    lista de (arquivo.html, título) para "Veja também"

VER_MAT = [('santuario.html', 'Santuário do Geodo'), ('criaturas.html', 'Criaturas'), ('guardiao.html', 'O Guardião')]
ARM_BASE = {'helmet': 11, 'chestplate': 16, 'leggings': 15, 'boots': 13}
ARM_SLOT = {'helmet': 'Cabeça', 'chestplate': 'Peito', 'leggings': 'Pernas', 'boots': 'Pés'}
ARM_SETS = {
    # conjunto: (nome, defesa por peça, resistência, repulsão, multiplicador, encantabilidade, bônus, reparo, descrição do visual)
    'amethyst': ('Ametista', {'helmet': 2, 'chestplate': 6, 'leggings': 5, 'boots': 2}, '0,5', '—', 20, 18, 'Espinhos de Cristal (quem bate em você leva 2 de dano)',
                 'Barra de Ametista Refinada', 'Placas de ametista lapidada com cristais saindo dos ombros. A primeira armadura do mod, feita só de fragmentos: um pouco melhor que a de ferro.'),
    'prismatic': ('Prismática', {'helmet': 3, 'chestplate': 7, 'leggings': 5, 'boots': 3}, '1', '—', 25, 24, 'Velocidade I',
                  'Barra de Ametista Refinada', 'Armadura leve de vidro e cristal que reflete a luz. Menos defesa, mais mobilidade e encantabilidade.'),
    'abyssal': ('Abissal', {'helmet': 3, 'chestplate': 8, 'leggings': 6, 'boots': 3}, '2', '0,1', 37, 12, 'Força I',
                'Barra de Ametista Refinada', 'Armadura pesada de ardósia escura com cristais escuros. Nível diamante, e não deixa você ser empurrado tão fácil.'),
    'regalia': ('Regalia', {'helmet': 3, 'chestplate': 8, 'leggings': 6, 'boots': 3}, '4', '0,15', 45, 22, 'Regeneração I + Resistência I',
                'Aglomerado de Ametista Lapidado ou Filigrana Dourada', 'O conjunto régio: capuz com coroa dourada e leque de cristais, manto com asas de cristal e capa roxa.'),
}
ARM_PECA = {'helmet': 'Elmo', 'chestplate': 'Peitoral', 'leggings': 'Calças', 'boots': 'Botas'}

def _armor():
    out = {}
    for s, (nome, dfs, tough, kb, mult, ench, bonus, rep, visual) in ARM_SETS.items():
        for p in ARM_BASE:  # ordem: conjunto por conjunto, da cabeça aos pés
            pagina = ('regalia.html', 'Regalia de Ametista') if s == 'regalia' else ('armaduras.html', 'Armaduras')
            out[f'{s}_{p}'] = dict(
                cat='Armadura',
                desc=f'Peça de **{ARM_SLOT[p].lower()}** do conjunto **{nome}**. {visual} A peça tem modelo 3D próprio quando vestida.',
                attrs=[('Espaço', ARM_SLOT[p]), ('Defesa', dfs[p]), ('Resistência', tough), ('Resistência a repulsão', kb),
                       ('Durabilidade', f'{ARM_BASE[p] * mult:,}'.replace(',', '.')), ('Encantabilidade', ench), ('Reparo', rep), ('Empilha', 'Não')],
                uso=f'Vestindo as **4 peças** do conjunto {nome} você ganha **{bonus}** contínuo, com partículas em volta.',
                ver=[pagina])
    return out

def _sword(dano, vel, dur, ench, efeito, desc):
    return dict(cat='Arma', desc=desc,
                attrs=[('Dano', dano), ('Velocidade de ataque', vel), ('Durabilidade', dur), ('Encantabilidade', ench), ('Empilha', 'Não')],
                uso=efeito, ver=[('armas.html', 'Armas')])

def _tool(tipo, dano, vel, extra=''):
    return dict(cat='Ferramenta',
                desc=f'{tipo} feita de ametista refinada, com nível de mineração de diamante e velocidade acima dele.',
                attrs=[('Dano', dano), ('Velocidade de ataque', vel), ('Velocidade de mineração', 9), ('Nível', 'Diamante'),
                       ('Durabilidade', '1.800'), ('Encantabilidade', 20), ('Reparo', 'Barra de Ametista Refinada'), ('Empilha', 'Não')],
                uso='Solta estilhaços e brilhos de cristal a cada bloco quebrado.' + extra,
                ver=[('magia.html', 'Magia e ferramentas')])

ITENS = {
    **_armor(),
    # ------------------------------------------------------------- espadas de cristal
    'amethyst_blade': _sword(6, '1,6', '650', 18, 'Cada golpe que acerta solta **estilhaços de cristal** no alvo.',
                             'Espada clássica de ametista: equilibrada, sem efeito negativo no alvo, ótima para começar.'),
    'prismatic_saber': _sword(6, '1,8', '1.400', 24, 'Cada golpe aplica **Fraqueza** por 4 s no alvo, com faíscas prismáticas.',
                              'Sabre fino e rápido. Menos dano por golpe, mas ataca muito mais vezes.'),
    'abyssal_greatsword': _sword(10, '0,9', '2.300', 12, 'Cada golpe aplica **Wither** por 3 s e solta uma onda de cristal no chão.',
                                 'Montante pesado e lento, com o maior dano entre as espadas de cristal.'),
    'crystal_katana': _sword(5, '2,0', '600', 20, 'Cada golpe aplica **Veneno** por 5 s, com um corte de brilhos na diagonal.',
                             'Katana leve de lâmina cristalina, rápida e com dano bom.'),
    'geode_scimitar': _sword(8, '1,4', '1.900', 16, '**Rouba vida:** cada golpe cura você em 20% do dano causado (no mínimo meio coração).',
                             'Cimitarra curva lapidada de um geodo. Feita para lutar por muito tempo sem comer.'),
    'stellar_edge': _sword(10, '1,2', '2.000', 22, 'Cada golpe dá **Força I** a **você** por 3 s, com explosão de estrelas.',
                           'Lâmina estelar que fica mais forte a cada acerto: encadeie golpes para manter a Força.'),
    # ------------------------------------------------------------- conjunto Warden
    'amethyst_sword': dict(cat='Arma', desc='A espada do Conjunto Warden de Ametista, feita de Barras Refinadas: nível diamante, com mais durabilidade.',
                           attrs=[('Dano', 7), ('Velocidade de ataque', '1,6'), ('Durabilidade', '1.800'), ('Encantabilidade', 20),
                                  ('Reparo', 'Barra de Ametista Refinada'), ('Empilha', 'Não')],
                           uso='Cada golpe solta estilhaços, brilhos e um som de cristal.', ver=[('armas.html', 'Armas')]),
    'amethyst_pickaxe': _tool('Picareta', 5, '1,2'),
    'amethyst_axe': _tool('Machado', 10, '1,0', ' Como arma, cada golpe dá **Lentidão II** por 2 s e solta uma onda de estilhaços.'),
    'amethyst_shovel': _tool('Pá', '5,5', '1,0'),
    'amethyst_hoe': _tool('Enxada', 1, '4,0'),
    'amethyst_bow': dict(cat='Arma de longo alcance', desc='Arco de ametista com corda brilhante.',
                         attrs=[('Dano extra das flechas', '+1,5'), ('Durabilidade', 560), ('Empilha', 'Não')],
                         uso='Funciona como o arco normal, com qualquer flecha. As flechas deixam um **rastro de brilhos** e explodem em estilhaços no impacto.',
                         ver=[('armas.html', 'Armas')]),
    'amethyst_crossbow': dict(cat='Arma de longo alcance', desc='Besta de ametista. Funciona como a besta normal: carrega flechas e fogos de artifício.',
                              attrs=[('Dano extra das flechas', '+1'), ('Durabilidade', 620), ('Empilha', 'Não')],
                              uso='As flechas disparadas ganham **+1 de dano**, rastro brilhante e estilhaços no impacto.',
                              ver=[('armas.html', 'Armas')]),
    'amethyst_arrow': dict(cat='Munição', desc='Flecha com ponta de ametista.',
                           attrs=[('Dano extra', '+1,5'), ('Empilha', 64)],
                           uso='Serve no **arco** e na **besta** (qualquer um, não só os de ametista). Deixa um rastro brilhante e solta estilhaços no impacto.',
                           ver=[('armas.html', 'Armas')]),
    # ------------------------------------------------------------- magia
    'arcane_staff': dict(cat='Item mágico', desc='Cajado com um cristal arcano na ponta. A arma mágica mais forte do mod.',
                         attrs=[('Magia', '5 projéteis teleguiados'), ('Dano', '7 por projétil'), ('Alcance da mira', '24 blocos'),
                                ('Recarga', '3 s'), ('Durabilidade', 900), ('Raridade', 'Épica')],
                         uso='**Clique direito:** dispara um leque de **5 projéteis de ametista** que perseguem o inimigo mais perto da sua mira. Gasta 1 de durabilidade por uso.',
                         ver=[('magia.html', 'Magia e ferramentas')]),
    'amethyst_orb': dict(cat='Item mágico', desc='Orbe de cura de ametista, para jogar em grupo.',
                         attrs=[('Cura', '3 corações (em você)'), ('Efeito em área', 'Regeneração II por 6 s'), ('Raio', '6 blocos'),
                                ('Recarga', '10 s'), ('Durabilidade', 600), ('Raridade', 'Rara')],
                         uso='**Clique direito:** cura você em 3 corações e dá **Regeneração II** a todos os jogadores num raio de 6 blocos, com anéis de luz.',
                         ver=[('magia.html', 'Magia e ferramentas')]),
    'amethyst_wand': dict(cat='Item mágico', desc='Varinha leve que dispara rápido.',
                          attrs=[('Magia', '1 projétil teleguiado'), ('Dano', 5), ('Recarga', '0,6 s'), ('Durabilidade', 700), ('Raridade', 'Incomum')],
                          uso='**Clique direito:** dispara um **projétil de ametista** rápido que persegue o inimigo mais perto da mira (até 20 blocos).',
                          ver=[('magia.html', 'Magia e ferramentas')]),
    'amethyst_tome': dict(cat='Item mágico', desc='Livro de feitiços que faz o chão explodir em cristais.',
                          attrs=[('Dano', 8), ('Raio', '4,5 blocos'), ('Efeito', 'Lentidão III por 4 s'), ('Recarga', '6 s'),
                                 ('Durabilidade', 500), ('Raridade', 'Épica')],
                          uso='**Clique direito:** espinhos de cristal brotam em volta de você. Cada **monstro** no raio leva 8 de dano mágico, é lançado para cima e fica lento. Não acerta jogadores nem animais.',
                          ver=[('magia.html', 'Magia e ferramentas')]),
    'amethyst_grimoire': dict(cat='Guia', desc='O livro-guia do mod dentro do jogo, com páginas ilustradas sobre o Guardião, o ritual, as armaduras, as armas, o Colosso, o Santuário e todas as receitas.',
                              attrs=[('Abrir', 'Clique direito ou tecla K'), ('Empilha', 'Não'), ('Raridade', 'Incomum')],
                              obter='Você também **ganha um de graça** ao pegar o primeiro fragmento de ametista do mundo.',
                              ver=[('conquistas.html', 'Grimório e conquistas')]),
    # ------------------------------------------------------------- defesa e acessórios
    'amethyst_shield': dict(cat='Defesa', desc='Escudo de ametista com modelo 3D na mão.',
                            attrs=[('Bloqueio', 'Igual ao escudo normal'), ('Dano refletido', 2), ('Durabilidade', 820), ('Empilha', 'Não')],
                            uso='Ao **bloquear** um golpe corpo a corpo, devolve **2 de dano** ao atacante, empurra ele para trás e solta estilhaços.',
                            ver=[('magia.html', 'Magia e ferramentas')]),
    'amethyst_totem': dict(cat='Defesa', desc='Totem de cristal que salva você da morte.',
                           attrs=[('Efeito', 'Igual ao Totem da Imortalidade'), ('Empilha', 'Não'), ('Raridade', 'Épica')],
                           uso='Segure na **mão principal ou secundária**. Ao receber um golpe fatal, você sobrevive com os efeitos do Totem da Imortalidade, uma explosão de cristais e um som próprio. O totem é consumido.',
                           ver=[('magia.html', 'Magia e ferramentas')]),
    'amethyst_ring': dict(cat='Acessório', desc='Anel de prata com uma ametista. Vai no slot de **anel**.',
                          attrs=[('Slot', 'Anel'), ('Efeito', 'Pressa I'), ('Empilha', 'Não'), ('Raridade', 'Rara')],
                          uso='Equipado no slot de anel: **Pressa I** contínua (minera e ataca mais rápido) e, às vezes, faíscas nos seus golpes. **Não funciona** só no inventário.',
                          ver=[('acessorios.html', 'Acessórios')]),
    'amethyst_bracelet': dict(cat='Acessório', desc='Bracelete de ametista. Vai no slot de **bracelete**.',
                              attrs=[('Slot', 'Bracelete'), ('Efeito', 'Força I'), ('Empilha', 'Não'), ('Raridade', 'Rara')],
                              uso='Equipado no slot de bracelete: **Força I** contínua.', ver=[('acessorios.html', 'Acessórios')]),
    'amethyst_amulet': dict(cat='Acessório', desc='Colar com um coração de ametista. Vai no slot de **amuleto**.',
                            attrs=[('Slot', 'Amuleto'), ('Efeito', 'Resistência I + Absorção'), ('Empilha', 'Não'), ('Raridade', 'Rara')],
                            uso='Equipado no slot de amuleto: **Resistência I** contínua e, a cada 30 s, **Absorção** (se você ainda não tiver).',
                            ver=[('acessorios.html', 'Acessórios')]),
    # ------------------------------------------------------------- consumíveis
    'amethyst_apple': dict(cat='Comida', desc='Maçã cristalizada, parecida com a maçã dourada, mas mais defensiva.',
                           attrs=[('Fome', '6 (3 coxinhas)'), ('Saturação', 'Alta'), ('Pode comer de barriga cheia', 'Sim'), ('Raridade', 'Rara')],
                           uso='Ao comer: **Absorção II** (2 min), **Regeneração II** (8 s) e **Resistência I** (2 min).',
                           ver=[('consumiveis.html', 'Consumíveis e materiais')]),
    'arcane_amethyst_potion': dict(cat='Poção', desc='Poção arcana com quatro efeitos de uma vez.',
                                   attrs=[('Empilha', 16), ('Devolve', 'Frasco de vidro'), ('Raridade', 'Rara')],
                                   uso='Ao beber: **Visão noturna** e **Velocidade** (3 min), **Força** (90 s) e **Regeneração** (20 s).',
                                   ver=[('consumiveis.html', 'Consumíveis e materiais')]),
    'amethyst_fragment': dict(cat='Comida e oferenda', desc='Fragmento de ametista encantado. Pequeno, mas com vários usos.',
                              attrs=[('Fome', '2'), ('Tempo para comer', '0,8 s'), ('Pode comer de barriga cheia', 'Sim')],
                              uso='- **Comer:** Velocidade por 15 s e **4 pontos de experiência**.\n'
                                  '- **No Altar de Ametista:** bênção de Força II + Regeneração por 60 s.',
                              ver=[('consumiveis.html', 'Consumíveis e materiais'), ('blocos.html', 'Blocos')]),
    # ---- materiais das criaturas e itens feitos com eles (1.9.18)
    'crystallized_bone': dict(cat='Material', desc='Osso tomado por cristais de ametista. Cai do **Esqueleto de Ametista** (60%, só abatido por jogador).',
                              attrs=[('Infusão no Guardião', '+1 de armadura (até 5)')],
                              uso='- **Clique direito no seu Guardião:** +1 de armadura para sempre (até 5).\n- Faz o **Apito do Guardião** e o cabo do **Martelo de Geodo**.', ver=VER_MAT),
    'crystal_silk': dict(cat='Material', desc='Fio brilhante de cristal. Cai da **Aranha de Cristal** (60%, 1 a 2).',
                         attrs=[('Infusão no Guardião', '+5% de velocidade (até 4)')],
                         uso='- **Clique direito no seu Guardião:** +5% de velocidade de andar e voar (até 4).\n- Sozinha na bancada vira **3 linhas**.', ver=VER_MAT),
    'amethyst_dust': dict(cat='Material', desc='Pó fino de ametista. Cai da **Traça de Ametista** (40%).',
                          uso='- **Pó + 4 flechas:** 4 Flechas de Ametista.\n- Ingrediente do **Elixir Fantasma**.', ver=VER_MAT),
    'phantom_essence': dict(cat='Material', desc='Chama fria da **Sentinela Fantasma** (50%).',
                            attrs=[('Infusão no Guardião', '+1 de dano (até 5)')],
                            uso='- **Clique direito no seu Guardião:** +1 de dano (até 5).\n- Ingrediente do **Elixir Fantasma**.', ver=VER_MAT),
    'geode_core': dict(cat='Material', desc='O coração de pedra e cristal do **Guardião de Geodo** (35%).',
                       attrs=[('Infusão no Guardião', '+4 de vida (até 5)')],
                       uso='- **Clique direito no seu Guardião:** +4 de vida (até 5).\n- Faz o **Martelo de Geodo** (2 núcleos).', ver=VER_MAT),
    'guardian_whistle': dict(cat='Ferramenta', desc='Apito de osso cristalizado que **chama o seu Guardião**.',
                             attrs=[('Usos', 64), ('Recarga', '30 s')],
                             uso='**Clique direito:** o Guardião aparece atrás de você, de qualquer distância, se estiver carregado na mesma dimensão.', ver=VER_MAT),
    'geode_hammer': dict(cat='Arma', desc='O martelo do Guardião de Geodo, feito com dois **Núcleos de Geodo**.',
                         attrs=[('Dano', 11), ('Velocidade', 0.8), ('Durabilidade', 1400)],
                         uso='**Clique direito no chão: Pisão de Geodo.** Uma onda num raio de 4 blocos fere (até 9 de dano) e joga os inimigos para cima. Recarga de 8 s, gasta 3 de durabilidade.', ver=VER_MAT),
    'phantom_elixir': dict(cat='Consumível', desc='Elixir feito com Essência Fantasma e Pó de Ametista.',
                           attrs=[('Duração', '2 min'), ('Empilha', 16)],
                           uso='**Beber:** Invisibilidade, Visão Noturna e Queda Lenta por 2 minutos.', ver=VER_MAT),
    'sanctuary_compass': dict(cat='Ferramenta', desc='Bússola de ouro e ametista que acha o **Santuário do Geodo** mais próximo.',
                              attrs=[('Alcance da busca', '~1600 blocos'), ('Espera entre buscas', '3 s'), ('Funciona em', 'Mundo normal'), ('Empilha', 1)],
                              uso='**Clique direito** para a bússola procurar o santuário mais próximo. A agulha passa a **apontar para ele** '
                                  'e a distância aparece na barra de ação. Ande e clique de novo para atualizar.\n\n'
                                  '**Receita:** uma bússola no meio, 4 [Fragmentos de Ametista](item-amethyst_fragment.html) nos lados e 4 fragmentos de ametista nos cantos.',
                              ver=[('santuario.html', 'Santuário do Geodo'), ('consumiveis.html', 'Consumíveis e materiais')]),
    'amethyst_heart': dict(cat='Troféu do chefe', desc='O coração pulsante do Colosso de Ametista.',
                           attrs=[('Efeito', '+2 corações de vida máxima'), ('Limite', '+6 corações (3 usos)'), ('Empilha', 16), ('Raridade', 'Épica')],
                           uso='**Clique direito** para absorver: sua vida máxima aumenta **2 corações para sempre** (continua depois de morrer), até o limite de +6 corações.',
                           obter='Sempre cai do [Colosso de Ametista](entidade-amethyst_colossus.html).',
                           ver=[('colosso.html', 'Colosso de Ametista')]),
    'amethyst_scythe': dict(cat='Arma lendária', desc='A foice do Colosso: item 3D de ~3,5 blocos, com anéis que giram, gema flutuante e estilhaços em órbita.',
                            attrs=[('Dano', 12), ('Velocidade de ataque', '1,0'), ('Habilidade', 'Ceifa de Cristal'), ('Dano da habilidade', 10),
                                   ('Raio', '4 blocos'), ('Recarga', '6 s'), ('Durabilidade', '2.400'), ('Encantabilidade', 22),
                                   ('Reparo', 'Barra de Ametista Refinada'), ('Raridade', 'Épica · não queima na lava')],
                            uso='**Clique direito — Ceifa de Cristal:** um giro que acerta tudo num raio de 4 blocos (menos você, seus animais e jogadores no criativo). Gasta 2 de durabilidade.',
                            obter='Cai do [Colosso de Ametista](entidade-amethyst_colossus.html) com **50% de chance**. Não tem receita.',
                            ver=[('foice.html', 'Foice de Ametista')]),
    # ------------------------------------------------------------- invocação
    'crystal_essence': dict(cat='Invocação (bloco)', desc='Uma essência de cristal que pode ser colocada no mundo. É o coração do ritual de invocação.',
                            attrs=[('Tipo', 'Bloco'), ('Uso', 'Invocar o Guardião')],
                            uso='1. Coloque em cima da **ametista-brotante** no centro do altar.\n2. Segure um **fragmento de ametista** e dê clique direito.\n3. Depois de ~3,5 s de cerimônia, nasce o **seu Guardião**.\n\nTambém é ingrediente do **Núcleo Régio**.',
                            ver=[('ritual-de-invocacao.html', 'Ritual de invocação'), ('entidade-amethyst_guardian.html', 'Guardião de Ametista')]),
    'geode_seal': dict(cat='Invocação', desc='Selo rúnico que desperta o Colosso de Ametista.',
                       attrs=[('Empilha', 16), ('Raridade', 'Épica')],
                       uso='Dê **clique direito num Altar de Ametista** segurando o selo. Depois de um ritual de 6 s, o Colosso sai do chão. Só pode haver **um Colosso vivo num raio de 96 blocos**.',
                       ver=[('colosso.html', 'Colosso de Ametista'), ('entidade-amethyst_colossus.html', 'Ficha do Colosso')]),
    # ------------------------------------------------------------- materiais
    'refined_amethyst_ingot': dict(cat='Material', desc='Ametista derretida com ferro. É o material base de quase tudo no mod.',
                                   attrs=[('Empilha', 64)],
                                   uso='Usado em armas, ferramentas, armaduras e acessórios, e para **consertar** itens de ametista na bigorna.',
                                   ver=[('consumiveis.html', 'Consumíveis e materiais')]),
    'arcane_crystal': dict(cat='Material', desc='Cristal carregado de magia, feito com ametista e lápis-lazúli.',
                           attrs=[('Empilha', 64), ('Raridade', 'Incomum')],
                           uso='Usado nos itens mágicos, no escudo, no totem, nos acessórios e no Selo do Geodo.',
                           ver=[('consumiveis.html', 'Consumíveis e materiais')]),
    'golden_filigree': dict(cat='Material da Regalia', desc='Fios de ouro trabalhados, para os detalhes dourados da Regalia.',
                            attrs=[('Empilha', 64)], ver=[('regalia.html', 'Regalia de Ametista')]),
    'cut_amethyst_cluster': dict(cat='Material da Regalia', desc='Aglomerado de ametista lapidado, usado na coroa, nas asas e nas armas régias.',
                                 attrs=[('Empilha', 64)], uso='Também conserta as peças da Regalia na bigorna.', ver=[('regalia.html', 'Regalia de Ametista')]),
    'shadow_silk': dict(cat='Material da Regalia', desc='Tecido negro e macio, usado no capuz, no manto e na capa da Regalia.',
                        attrs=[('Empilha', 64)], ver=[('regalia.html', 'Regalia de Ametista')]),
    'regal_core': dict(cat='Material da Regalia', desc='O núcleo de poder da Regalia, feito com uma Essência de Cristal.',
                       attrs=[('Empilha', 16)], uso='Vai na coroa, no manto e no cetro. O conjunto completo usa 3.', ver=[('regalia.html', 'Regalia de Ametista')]),
    'regal_scepter': dict(cat='Arma da Regalia', desc='Cetro dourado com um aglomerado de ametista na ponta.',
                          attrs=[('Dano', 8), ('Velocidade de ataque', '1,4'), ('Magia', '3 projéteis em leque'), ('Dano da magia', '6 por projétil'),
                                 ('Recarga', '2,5 s'), ('Durabilidade', '2.200'), ('Encantabilidade', 22)],
                          uso='- **Golpe:** dá **Lentidão II** (3 s) e **Brilho** (5 s) no alvo.\n- **Clique direito:** dispara **3 projéteis de ametista** em leque.',
                          ver=[('regalia.html', 'Regalia de Ametista')]),
    'regal_wand': dict(cat='Arma da Regalia', desc='Varinha régia leve, para disparos rápidos.',
                       attrs=[('Dano', 4), ('Velocidade de ataque', '2,0'), ('Magia', '1 projétil'), ('Dano da magia', 4),
                              ('Recarga', '0,8 s'), ('Durabilidade', '1.200'), ('Encantabilidade', 25)],
                       uso='**Clique direito:** dispara **1 projétil de ametista** rápido.', ver=[('regalia.html', 'Regalia de Ametista')]),
    # ------------------------------------------------------------- blocos
    'amethyst_altar': dict(cat='Bloco', desc='Altar de ametista com runas e brilhos contínuos. Também aparece no centro da arena de cada Santuário do Geodo.',
                           attrs=[('Quebra e devolve o bloco', 'Sim')],
                           uso='Clique direito segurando:\n\n- **Fragmento de Ametista:** bênção de **Força II + Regeneração** por 60 s.\n- **Selo do Geodo:** invoca o **Colosso de Ametista**.',
                           ver=[('blocos.html', 'Blocos'), ('colosso.html', 'Colosso de Ametista')]),
    'amethyst_pillar': dict(cat='Bloco decorativo', desc='Pilar de ametista com brilho suave, para templos e salões.',
                            attrs=[('Luz', 5)], ver=[('blocos.html', 'Blocos')]),
    'amethyst_brazier': dict(cat='Bloco decorativo', desc='Braseiro com **chama roxa animada**, faíscas e som de crepitar.',
                             attrs=[('Luz', 15)], uso='Ilumina tanto quanto uma tocha forte. Os santuários usam vários.', ver=[('blocos.html', 'Blocos')]),
    'amethyst_standard': dict(cat='Bloco decorativo', desc='Estandarte roxo e dourado com 2 blocos de altura visual.',
                              attrs=[('Altura visual', '2 blocos')], uso='Vira para você ao ser colocado.', ver=[('blocos.html', 'Blocos')]),
    'amethyst_throne': dict(cat='Bloco', desc='Trono de ametista para o seu salão.',
                            attrs=[('Sentar', 'Clique direito'), ('Levantar', 'Agachar')],
                            uso='Ao sentar, você ganha **Regeneração** e ouve a ressonância do cristal. Dá a conquista **Majestade**.',
                            ver=[('blocos.html', 'Blocos')]),
    # blocos de construção (1.7.7)
    'amethyst_bricks': dict(cat='Bloco de construção', desc='Tijolos de ametista. Base das escadas, lajes e da ametista polida.', attrs=[('Ferramenta', 'Picareta'), ('Resistência', '6')], uso='Aparecem nas faixas das paredes e nas bordas do piso dos santuários.', ver=[('blocos.html', 'Blocos'), ('santuario.html', 'Santuário')]),
    'amethyst_brick_stairs': dict(cat='Bloco de construção', desc='Escada de tijolos de ametista.', attrs=[('Ferramenta', 'Picareta')], uso='Nos santuários vira **banco** na capela e no refeitório e degrau do pedestal da tesouraria.', ver=[('blocos.html', 'Blocos'), ('santuario.html', 'Santuário')]),
    'amethyst_brick_slab': dict(cat='Bloco de construção', desc='Laje de tijolos de ametista; duas lajes juntas dão um bloco inteiro.', attrs=[('Ferramenta', 'Picareta')], uso='Nos santuários vira **mesa**, tampa de sarcófago e bancada do laboratório.', ver=[('blocos.html', 'Blocos'), ('santuario.html', 'Santuário')]),
    'polished_amethyst': dict(cat='Bloco de construção', desc='Ametista polida, lisa e clara. Ótima para pisos em xadrez.', attrs=[('Ferramenta', 'Picareta')], ver=[('blocos.html', 'Blocos'), ('santuario.html', 'Santuário')]),
    'chiseled_amethyst': dict(cat='Bloco de construção', desc='Ametista entalhada com um cristal em losango no centro.', attrs=[('Ferramenta', 'Picareta')], uso='Usada na base dos pilares, no centro da estrela das encruzilhadas e no presbitério da capela.', ver=[('blocos.html', 'Blocos'), ('santuario.html', 'Santuário')]),
    'geode_amethyst': dict(cat='Bloco de construção', desc='Bloco de geodo: núcleo de ametista com casca de calcita e basalto.', attrs=[('Ferramenta', 'Picareta')], uso='Fica no fundo da fonte do vestíbulo e no chão da cela do cristal.', ver=[('blocos.html', 'Blocos'), ('santuario.html', 'Santuário')]),
    'amethyst_lantern': dict(cat='Bloco decorativo', desc='Lanterna de ferro com um cristal de ametista aceso dentro.', attrs=[('Luz', 15), ('Pendurar', 'Coloque embaixo de um bloco ou corrente')], uso='Os lustres e arandelas dos santuários usam esta lanterna.', ver=[('blocos.html', 'Blocos'), ('santuario.html', 'Santuário')]),
    # blocos de decoração (1.8.5)
    'amethyst_tiles': dict(cat='Bloco de construção', desc='Ladrilhos de ametista em placas com chanfro. Ótimos para pisos.', attrs=[('Ferramenta', 'Picareta')], uso='Formam o piso das bordas das salas e dos corredores dos santuários.', ver=[('blocos.html', 'Blocos'), ('santuario.html', 'Santuário')]),
    'cracked_amethyst_bricks': dict(cat='Bloco de construção', desc='Tijolos de ametista rachados, para dar ar de ruína.', attrs=[('Ferramenta', 'Picareta'), ('Como fazer', 'Tijolos de Ametista na fornalha')], ver=[('blocos.html', 'Blocos'), ('santuario.html', 'Santuário')]),
    'amethyst_brick_wall': dict(cat='Bloco de construção', desc='Muro de tijolos de ametista. Liga com outros muros, como os do jogo.', attrs=[('Ferramenta', 'Picareta')], ver=[('blocos.html', 'Blocos'), ('santuario.html', 'Santuário')]),
    'polished_amethyst_pillar': dict(cat='Bloco de construção', desc='Pilar de ametista polida com caneluras. Gira conforme o lado em que é colocado, como as toras.', attrs=[('Ferramenta', 'Picareta')], uso='Pilastras, colunas, batentes das portas e vigas do teto dos santuários.', ver=[('blocos.html', 'Blocos'), ('santuario.html', 'Santuário')]),
    'crystal_lamp': dict(cat='Bloco decorativo', desc='Moldura de ametista polida com um cristal aceso no meio.', attrs=[('Luz', 15), ('Ferramenta', 'Picareta')], uso='Fica embutida nas paredes e no centro do teto das salas.', ver=[('blocos.html', 'Blocos'), ('santuario.html', 'Santuário')]),
    'amethyst_bookshelf': dict(cat='Bloco decorativo', desc='Estante de ametista polida cheia de livros lilás, roxos e brancos.', attrs=[('Ferramenta', 'Picareta')], uso='Aparece misturada às estantes comuns nas bibliotecas dos santuários.', ver=[('blocos.html', 'Blocos'), ('santuario.html', 'Santuário')]),
}

# ícone usado no catálogo/infobox quando o id do item não tem textura própria
ICONE = {'sanctuary_compass': 'sanctuary_compass_icon', 'crystal_essence': 'crystal_essence_icon', 'amethyst_scythe': 'amethyst_scythe_icon'}

# ------------------------------------------------------------------ criaturas
ENTIDADES = {
    'amethyst_guardian': dict(
        nome='Guardião de Ametista', cat='Companheiro', icone='crystal_essence_icon', img='../img/guardiao.gif',
        desc='Dragão de cristal que voa ao seu lado, luta por você e evolui até o **nível 50**.',
        attrs=[('Vida', '32 → 179 (nível 1 → 50)'), ('Dano da mordida', '4 → 23,6'), ('Projétil', '6 → 15,8 de dano'),
               ('Armadura', '0 → 8'), ('Nível máximo', 50), ('Habilidades', '7 (ranks 1 a 5)'), ('Mochila', '2 a 9 espaços'), ('Um por jogador', 'Sim')],
        corpo='''## Como conseguir
- **Ritual:** coloque uma [Essência de Cristal](item-crystal_essence.html) no altar de ametista-brotante e ative com um fragmento de ametista. Veja o [Ritual de invocação](ritual-de-invocacao.html).
- O ritual é o **único** jeito: o Guardião não nasce sozinho no mundo.

## Comportamento
- Segue o dono voando e **escolhe alvos por ameaça**: quem ataca você, creepers, atiradores, chefes e inimigos feridos.
- Usa mordida e um **projétil de ametista** automático, além das [7 habilidades](habilidades.html).
- **Recua** para perto de você quando está com pouca vida.
- **Nunca** ataca jogadores nem animais de estimação.

## Evolução
A cada nível ganha **+3 de vida**, **+0,4 de dano** e **1 ponto de habilidade**. A armadura sobe a cada 3 níveis e a mochila cresce nos níveis 5, 10, 20 e 30. Detalhes em [Progressão e XP](progressao.html).

## Controles
<kbd>U</kbd> menu · <kbd>I</kbd> mochila · <kbd>H</kbd> seguir/ficar · <kbd>Z X C V B R G</kbd> habilidades.''',
        ver=[('guardiao.html', 'Guardião de Ametista'), ('habilidades.html', 'Habilidades'), ('progressao.html', 'Progressão e XP'), ('menu.html', 'Menu e configurações')]),
    'amethyst_colossus': dict(
        nome='Colosso de Ametista', cat='Chefe', icone='amethyst_heart', img='../img/colosso.gif',
        desc='Guardião gigante de ardósia e ametista, com chifres de calcita e a [Foice de Ametista](item-amethyst_scythe.html). O chefe do mod.',
        attrs=[('Vida', '400 (200 corações)'), ('Armadura', '12 (resistência 6)'), ('Repulsão', 'Imune'), ('Tamanho', '2,2 × 2,8 blocos'),
               ('Fases', '3 (50% e 20% da vida)'), ('Fúria (fase 3)', '+25% de dano'), ('Barra de chefe', 'Sim'), ('Categoria', 'Monstro')],
        corpo='''## Onde encontrar
- **Adormecido** na arena de cada [Santuário do Geodo](santuario.html). Acorda quando um jogador chega a 11 blocos e à vista.
- **Invocado** num [Altar de Ametista](item-amethyst_altar.html) com um [Selo do Geodo](item-geode_seal.html).

## Golpes
| Golpe | Fase | Dano |
|---|:-:|---|
| Gancho Ascendente | 1 | 13 + lança para o alto |
| Redemoinho da Foice | 1 | 9 por giro (2 giros) |
| Trilha de Espinhos | 1 | 10 + Lentidão (3 linhas na fase 3) |
| Investida | 2 | 14 (atordoado ao bater na parede) |
| Salto Esmagador | 2 | 15 no centro (segunda onda de 8 na fase 3) |
| Chamado dos Espíritos | 2 | Invoca 4 [Espíritos](entidade-amethyst_spirit.html) (5 na fase 3) |

Explicação completa e como se defender: [Colosso de Ametista](colosso.html).

## Recompensas
- [Coração de Ametista](item-amethyst_heart.html) (sempre)
- [Foice de Ametista](item-amethyst_scythe.html) (50%)
- Barras de Ametista Refinada, Cristais Arcanos e outros materiais''',
        ver=[('colosso.html', 'Colosso de Ametista'), ('foice.html', 'Foice de Ametista'), ('santuario.html', 'Santuário do Geodo')]),
    'amethyst_spirit': dict(
        nome='Espírito de Ametista', cat='Monstro', icone='amethyst_fragment', img=None,
        desc='Pequeno espírito voador que serve ao Colosso e aparece nos santuários. Atravessa paredes.',
        attrs=[('Vida', 14), ('Dano', '4 (mais, se estiver armado)'), ('Voa e atravessa paredes', 'Sim'), ('Duração', '30 s (quando invocado pelo Colosso)')],
        corpo='''## Onde aparece
- **Chamado dos Espíritos:** o [Colosso](entidade-amethyst_colossus.html) invoca 4 deles na fase 2 e 5 na fase 3. Esses somem sozinhos depois de **30 segundos**.
- **Santuário do Geodo:** ficam de guarda nas bibliotecas, tesourarias, criptas, encruzilhadas e no caminho principal. Esses **não** somem.

## Como lidar
São rápidos, mas têm pouca vida. Fique de costas para uma parede para não ser cercado e acabe com eles antes de voltar para o chefe.

> Por dentro, o Espírito é um *vex* do Minecraft com outro nome.''',
        ver=[('santuario.html', 'Santuário do Geodo'), ('colosso.html', 'Colosso de Ametista')]),
    # criaturas do santuário (1.8.0)
    'amethyst_skeleton': dict(
        nome='Esqueleto de Ametista', cat='Monstro', icone='amethyst_skeleton_icon', img='../img/criatura_amethyst_skeleton.png',
        desc='Esqueleto arqueiro com **coroa de cristais**, **coração de cristal** aceso entre as costelas, capa rasgada, aljava de flechas de cristal e um **arco de cristal**. Mantém distância e atira mirando na sua frente.',
        attrs=[('Vida', 24), ('Dano da flecha', 5), ('Rajada', '3 flechas de 4 a cada ~10 s'), ('Coronhada', '3 e empurra'), ('Distância', 'Fica a 7–14 blocos'), ('Morto-vivo', 'Sim (Julgamento funciona)')],
        corpo='''## Onde aparece
Em todos os andares do [Santuário do Geodo](santuario.html): nas **prisões** e **refeitórios** (1 a 2), no **caminho principal**, às vezes nos **corredores** e no topo das **escadarias**.

## Como ele luta
- **Distância:** fica a uns 7 a 14 blocos. Enquanto recarrega anda de lado, e recua se você se aproxima.
- **Mira na frente:** se você corre em linha reta, a flecha vai onde você vai estar.
- **Rajada:** quando ele pega **três flechas** da aljava e o coração brilha, vem um leque de 3 flechas.
- **Colado nele:** ou **salta para trás** e atira logo em seguida, ou dá uma **coronhada** com o arco que empurra.
- Quando apanha, chama os outros esqueletos por perto.

## Como lidar
- Mude de direção quando ele soltar a corda; correr reto é o pior que dá para fazer.
- Use o escudo na rajada.
- Colunas e estantes cortam a mira e o fazem vir atrás de você: espere atrás de uma e ataque quando ele virar a quina.

## O que solta
0 a 2 ossos, 0 a 2 fragmentos de ametista e, às vezes, um [Fragmento de Ametista](item-amethyst_fragment.html).''',
        ver=[('santuario.html', 'Santuário do Geodo'), ('criaturas.html', 'Criaturas')]),
    'geode_golem': dict(
        nome='Guardião de Geodo', cat='Monstro', icone='geode_golem_icon', img='../img/criatura_geode_golem.png',
        desc='Cavaleiro de pedra **curvado e largo**, de armadura de ametista escura com **frisos de ouro em espiral**. A cabeça tem uma **aba larga** e um **focinho** com um **olho de cristal** na quina, e **chifres de osso**. Tem ombreiras claras enormes e arrasta um **martelo de cabeça gigante**.',
        attrs=[('Vida', 90), ('Golpe ascendente', 9), ('Pancada', 14), ('Giro', '8, em volta'), ('Pisão sísmico', 'até 9, onda de 7 blocos'), ('Armadura', 10), ('Resistência a empurrão', 'Total')],
        corpo='''## Onde aparece
Protege as **tesourarias** e às vezes as **encruzilhadas** do [Santuário do Geodo](santuario.html).

## Como ele luta
- **Golpe ascendente:** varre de baixo para cima na frente e joga você para o alto.
- **Pancada:** a cada três golpes, ergue o martelo com um braço e bate no chão na frente, um pouco para o lado do martelo. É o golpe mais forte.
- **Giro:** se tiver gente dos lados, atrás ou mais de um por perto, ele dá **uma volta inteira** com o martelo e acerta tudo em volta.
- **Pisão sísmico:** quando você está de 4 a 10 blocos, ele **levanta o pé**, pisa e bate o martelo. Uma **onda de cristal** corre pelo chão até 7 blocos.

## Como lidar
- O golpe ascendente e a pancada só acertam **na frente**: fique do lado contrário ao martelo.
- Quando ele **erguer o martelo** acima da cabeça, saia da frente: a pancada demora meio segundo para descer.
- Atacar pelas costas faz ele **girar**: dê um passo para trás quando ele começar.
- Quando ele **levantar o pé**, **pule** na hora em que a onda chegar em você.

## O que solta
2 a 5 fragmentos de ametista, 1 a 3 calcitas, 1 a 2 [Fragmentos de Ametista](item-amethyst_fragment.html) e, às vezes, uma [Barra de Ametista Refinada](item-refined_amethyst_ingot.html).''',
        ver=[('santuario.html', 'Santuário do Geodo'), ('criaturas.html', 'Criaturas')]),
    'crystal_spider': dict(
        nome='Aranha de Cristal', cat='Monstro', icone='crystal_spider_icon', img='../img/criatura_crystal_spider.png',
        desc='Aranha de pedra escura com **patas de cristal articuladas**, 8 olhos acesos e um **saco de geodo** aceso nas costas. **Dá o bote**, **sobe paredes** e **invoca Traças de Ametista**.',
        attrs=[('Vida', 24), ('Dano', 4), ('Armadura', 3), ('Velocidade', 'Alta'), ('Sobe paredes', 'Sim'), ('Invoca', '2–3 traças a cada ~15 s'), ('Artrópode', 'Sim (Ruína dos Artrópodes funciona)')],
        corpo='''## Onde aparece
Nas **criptas**, nos **jardins de cristal** e nos **laboratórios** do [Santuário do Geodo](santuario.html).

## Como ela luta
- **Bote:** de 3 a 7 blocos de distância ela agacha por um instante e salta em você.
- **Morde e recua:** depois de cada mordida, ela se afasta de lado e volta logo em seguida.
- **Traças:** quando ergue o abdômen e o saco nas costas pulsa, vêm aí 2 ou 3 [Traças de Ametista](entidade-amethyst_mite.html).

## Como lidar
- Não fuja em linha reta: ela é mais rápida que você.
- Quando ela **agachar**, dê um passo para o lado e golpeie quando ela cair.
- Mate-a enquanto invoca, porque ela fica parada uns 2 segundos.
- As traças somem sozinhas em ~30 s.

## O que solta
0 a 2 linhas, 1 a 2 fragmentos de ametista e, às vezes, um olho de aranha.''',
        ver=[('entidade-amethyst_mite.html', 'Traça de Ametista'), ('santuario.html', 'Santuário do Geodo'), ('criaturas.html', 'Criaturas')]),
    'amethyst_mite': dict(
        nome='Traça de Ametista', cat='Monstro', icone='amethyst_mite_icon', img='../img/criatura_amethyst_mite.png',
        desc='Bichinho de cristal de 3 segmentos, com espinhos de ametista nas costas. Pequeno e rápido, ataca em grupo.',
        attrs=[('Vida', 6), ('Dano', 2), ('Tamanho', 'Meio bloco'), ('Dura', '~30 s quando invocada'), ('Artrópode', 'Sim')],
        corpo='''## Onde aparece
É invocada pela [Aranha de Cristal](entidade-crystal_spider.html), 2 ou 3 de cada vez. Também tem ovo de geração.

## Como lidar
Um golpe de espada quase mata uma. Golpes que acertam em área, como o da espada com varredura, limpam o grupo. As invocadas se desfazem sozinhas em cristal depois de uns 30 segundos e não dão XP.

## O que solta
Às vezes um fragmento de ametista, se morta por um jogador.''',
        ver=[('entidade-crystal_spider.html', 'Aranha de Cristal'), ('criaturas.html', 'Criaturas')]),
    'phantom_sentinel': dict(
        nome='Sentinela Fantasma', cat='Monstro', icone='phantom_sentinel_icon', img='../img/criatura_phantom_sentinel.png',
        desc='Espectro de **capuz fundo** e olhos acesos, com coroa de cristais, manto em camadas que termina em **tiras rasgadas** e um **cajado com orbe de cristal**. Fragmentos de ametista giram em volta dela. **Flutua**, circula você de longe e **some e reaparece**.',
        attrs=[('Vida', 24), ('Rajada', 5), ('Leque', '3 rajadas de 4, a cada ~9 s'), ('Distância', 'Fica a 6–9 blocos'), ('Voa', 'Sim')],
        corpo='''## Onde aparece
Nas **bibliotecas** e **capelas** do [Santuário do Geodo](santuario.html).

## Como ela luta
- **Rajada:** aponta o cajado e dispara. O **orbe incha** um instante antes, e dá para ver vindo.
- **Leque:** a cada ~9 s ergue o cajado acima da cabeça, carrega e solta **3 rajadas em leque**.
- **Circula:** fica a 6–9 blocos, um pouco acima de você, andando de lado e trocando de sentido.
- **Sumir e reaparecer:** se você chega a menos de 3,5 blocos, ou bate nela duas vezes seguidas, ela **some girando** e reaparece a 7–10 blocos, num lugar de onde ainda te vê.

## Como lidar
- Mire na hora em que ela **para para atirar**, porque nesse momento ela fica quase parada.
- No **leque**, ande de lado: as rajadas abrem para os lados.
- Arco e besta funcionam melhor que correr atrás dela.

## O que solta
Às vezes fragmentos de ametista e um [Fragmento de Ametista](item-amethyst_fragment.html).''',
        ver=[('santuario.html', 'Santuário do Geodo'), ('criaturas.html', 'Criaturas')]),
    'amethyst_bolt': dict(
        nome='Projétil de Ametista', cat='Projétil', icone='arcane_crystal', img=None,
        desc='Bola de cristal brilhante disparada pelo Guardião e pelos itens mágicos. Some depois de 3 segundos de voo.',
        attrs=[('Duração', '3 s'), ('Tamanho', '0,25 bloco'), ('Teleguiado', 'Depende de quem dispara')],
        corpo='''## Quem dispara
| Origem | Dano | Teleguiado |
|---|:-:|:-:|
| [Guardião de Ametista](entidade-amethyst_guardian.html) | 6 a 15,8 (sobe com o nível) | Sim |
| [Cajado Arcano](item-arcane_staff.html) | 7 × 5 projéteis | Sim |
| [Varinha de Ametista](item-amethyst_wand.html) | 5 | Sim |
| [Cetro Régio](item-regal_scepter.html) | 6 × 3 projéteis | Não |
| [Varinha Régia](item-regal_wand.html) | 4 | Não |''',
        ver=[('magia.html', 'Magia e ferramentas')]),
}
