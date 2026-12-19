# Histórico de versões — oBobo_kk (Amethyst Guardian)

Todas as versões são para **Minecraft 26.3 · Fabric · GeckoLib 5.5.7+ · Java 25**.
O mod ainda está em **alpha**: as versões marcadas assim ainda precisam ser testadas no jogo.

---

## [1.10.0-alpha] — Árvore de classes do Guardião
### Árvore de classes (tecla N)
Uma árvore nova, separada das habilidades. O Guardião ganha **1 ponto de classe a cada 5 níveis** (10 pontos no nível 50).
Abra pela tecla <kbd>N</kbd> (muda em Opções → Controles → Amethyst Guardian → "Abrir árvore de classes do Guardião")
ou pelo botão **Árvore de classes** no menu do Guardião (aba Guardião).

Três ramos com cinco talentos cada. Cada talento pede o anterior do mesmo ramo e um nível mínimo (5, 10, 20, 30 e 40).
O último de cada ramo é a **Maestria**: só uma por Guardião, e ela define a classe dele. Redefinir é grátis.

| Nível | Bastião (proteção) | Arcano (magia) | Caçador (ataque) |
|:-:|---|---|---|
| 5 | Pele de Geodo: +4 de armadura | Foco Prismático: +15% de dano das habilidades | Garras Afiadas: +2 de dano |
| 10 | Coração de Cristal: +20% de vida | Fluxo Arcano: recarga 10% menor | Asas Ligeiras: +12% de velocidade |
| 20 | Espinhos de Ametista: devolve 25% do golpe corpo a corpo | Projétil Ressonante: +30% no tiro comum | Instinto Predador: 20% de chance de mordida com dano dobrado |
| 30 | Guarda Fiel: você ganha Resistência I perto dele (8 blocos) | Mente Cristalina: recarga mais 15% menor | Sede de Cristal: recupera 10% do dano que causa |
| 40 | **Muralha Viva:** sofre 25% menos dano | **Sobrecarga:** +25% de dano das habilidades e projéteis | **Caçada:** +40% de dano em alvos com menos da metade da vida |

- Os talentos ficam salvos no Guardião ("ClassNodes"). Se o nível dele baixar por comando e a árvore ficar inválida, os pontos voltam.
- A tecla nova também aparece na aba Teclas do menu do Guardião.
- Para testar rápido: `/ag level <seu nome> 50` dá os 10 pontos.

---

## [1.9.18-alpha] — Materiais das criaturas, Infusões do Guardião e itens novos
### Cada criatura do santuário solta um material próprio
Só quando abatida por você. **Pilhagem** aumenta a quantidade.
| Criatura | Material | Chance |
|---|---|:-:|
| Esqueleto de Ametista | Osso Cristalizado | 60% |
| Aranha de Cristal | Seda de Cristal (1 a 2) | 60% |
| Traça de Ametista | Pó de Ametista | 40% |
| Sentinela Fantasma | Essência Fantasma | 50% |
| Guardião de Geodo | Núcleo de Geodo | 35% |

### Infusões do Guardião
Clique direito no seu Guardião com um material. O bônus é para sempre, mas se perde se ele morrer:
- **Núcleo de Geodo:** +4 de vida (até 5 vezes)
- **Essência Fantasma:** +1 de dano (até 5)
- **Seda de Cristal:** +5% de velocidade de andar e voar (até 4)
- **Osso Cristalizado:** +1 de armadura (até 5)

No máximo dá +20 de vida, +5 de dano, +20% de velocidade e +5 de armadura. Uma mensagem mostra quantas infusões de cada tipo ele já tem.

### Itens novos
- **Martelo de Geodo** (2 Núcleos, Barra Refinada, 2 Ossos): 11 de dano, lento. Clique direito no chão faz o **Pisão de Geodo**: uma onda num raio de 4 blocos fere (até 9 de dano) e joga os inimigos para cima. Recarga de 8 s.
- **Apito do Guardião** (4 Ossos e 1 Fragmento): chama o seu Guardião para trás de você, de qualquer distância, se ele estiver carregado na mesma dimensão. Recarga de 30 s, 64 usos.
- **Elixir Fantasma** (Essência, Pó e garrafa): Invisibilidade, Visão Noturna e Queda Lenta por 2 minutos.
- **Pó de Ametista + 4 flechas:** 4 Flechas de Ametista.
- **Seda de Cristal:** vira 3 linhas.

### Outros
- Os 8 itens novos têm ícone próprio e uma dica embaixo do nome explicando para que servem.
- Grimório: páginas "Infusões" e "Apito do Guardião" no capítulo do Guardião, "Materiais das criaturas" e "O que fazer com eles" no capítulo do Santuário, e 5 receitas novas.
- Grimório corrigido: dizia que o Guardião voltava sozinho depois de morrer. Na verdade ele só volta com um novo ritual.
- Textos com "%" (como "+5%") apareciam como código em alguns idiomas. O build agora confere isso.
- Traduzido para os 27 idiomas.

## [1.9.17-alpha] — Escudo de Ametista na mão esquerda
- Na mão esquerda (mão secundária), o escudo aparecia **virado ao contrário**: a frente roxa com o cristal ficava para você e a alça para fora, tanto segurando quanto bloqueando, em primeira e terceira pessoa.
- Causa: os valores da mão esquerda já vinham espelhados, e o jogo espelha a mão esquerda de novo. Agora a mão esquerda usa os mesmos valores da direita, e o próprio jogo faz o espelho.
- Novo `tools/escudo/previa.py` desenha o escudo em primeira pessoa, nas duas mãos, para conferir antes de compilar.

## [1.9.16-alpha] — Correções: criaturas presas, brigando entre si e atacando de costas
### Criaturas grandes demais para os corredores
- O **Guardião de Geodo** ficava preso nas paredes: o modelo era mais largo e mais alto que a caixa de colisão. Agora o modelo está 22% menor (cerca de 2,1 blocos de altura) e a caixa tem 1,2 × 2,1.
- A **Aranha de Cristal** (as pernas tinham 3,7 blocos de envergadura) ficou 25% menor, e a **Sentinela Fantasma**, 18% menor (caixa de 2,2 de altura). As três passam pelos corredores de 3 de largura e por baixo dos arcos.
### Criaturas brigando entre si
- Flechas, ondas, giros e projéteis de uma criatura acertavam outra, e a atingida revidava e chamava as outras. Agora as criaturas do santuário e o Colosso são **aliados**: não se ferem e nunca escolhem um aliado como alvo.
- O teste automático confere que um golpe de uma criatura não fere as outras nem o Colosso.
### Ataques de costas
- Só a cabeça virava para o alvo; o corpo demorava a girar, e os golpes e tiros saíam de lado ou de costas. Agora, em combate, o corpo inteiro gira para encarar o alvo (até 25° por tick; o Guardião de Geodo, 14°).
- O Guardião de Geodo para de seguir você depois que a martelada começa, então ainda dá para desviar.

## [1.9.15-alpha] — Sons próprios, ícones novos e bônus da armadura de Ametista
### Sons próprios das criaturas do santuário
- As 5 criaturas deixaram de usar sons do esqueleto, aranha, traça-de-pedra, vex e golem de ferro do jogo. Agora têm **22 sons próprios**, feitos do zero com cristal, osso e pedra:
  - **Esqueleto de Ametista:** ossos chacoalhando com tilintar de cristal, dano, morte e o disparo do arco.
  - **Aranha de Cristal:** chiado de inseto com cristal, dano, morte, mordida e salto.
  - **Traça de Ametista:** piados de vidro bem agudos, dano e morte.
  - **Sentinela Fantasma:** murmúrio oco, dano, morte (se desfaz), teletransporte e conjuração.
  - **Guardião de Geodo:** pedra rangendo, dano, desmoronar, **passos pesados** e a martelada.
- Os sons ambientes têm 3 variações e os de dano 2, para não repetir sempre igual.
- Todos têm legenda (Opções → Legendas) em todos os idiomas e respeitam o volume de "Criaturas do santuário" nas configurações.
### Ícones redesenhados
- **Montante Abissal**, **Gume Estelar**, **Botas Régias de Ametista** e **Livro de Ametista** ganharam ícones novos, com luz, sombra e contorno, no mesmo estilo dos outros itens.
### Bônus do conjunto de Ametista
- Antes era **Pressa I**, o mesmo efeito do Anel de Ametista: com os dois, um bônus anulava o outro.
- Agora é **Espinhos de Cristal**: quem bater em você corpo a corpo leva **2 de dano**, é empurrado e solta cacos de cristal. Não reage a espinhos (nada de ping-pong entre duas armaduras).
### Armadura 3D encantada
- As peças **encantadas** agora mostram o brilho de encantamento no modelo 3D, como as armaduras do jogo.
### Build
- O build também confere se todo arquivo de som do sounds.json existe e se toda legenda tem tradução.

## [1.9.14-alpha] — Grimório atualizado e testes automáticos
### Grimório
- Novo capítulo **Santuário do Geodo**: a fortaleza e os 3 andares, a Bússola do Santuário, as 5 criaturas e como enfrentar cada uma, o saque de cada andar e a arena do Colosso.
- Novo capítulo **Configurações**: onde ficam, gráficos, sons, teclas, interface, regras do mundo e Mod Menu.
- Nova página **Conquistas** no começo e página **Blocos de construção** em Estruturas.
- Textos atualizados: bônus das armaduras e níveis das armas (balanceamento da 1.9.11), troca de teclas pela central de configurações, menu do Guardião a qualquer distância e posição dos slots de acessório.
- **Receitas:** agora são 72. Entraram a Bússola do Santuário, os 13 blocos de construção e os Tijolos Rachados (feitos na fornalha).
- Corrigidos ícones e nomes que estavam errados nas receitas: calcita, basalto liso e gancho de armadilha apareciam com ícone quebrado ou com o código no lugar do nome.
- O índice cabe os 12 capítulos.
### Testes automáticos (a versão só é publicada se todos passarem)
- **Dados:** todas as receitas, conquistas e tabelas de saque do mod precisam carregar. Se o jogo descartar alguma por erro, o teste falha.
- **Baús:** cada baú do santuário é aberto 10 vezes e precisa dar itens.
- **Combate:** cada criatura nasce numa arena de vidro com um alvo. Esqueleto, Aranha, Traça, Sentinela e Guardião de Geodo precisam acertar o alvo em 25 segundos. Depois, todas as criaturas, o Colosso e o Guardião de Ametista levam dano e morrem, sem erro.
- **Grimório:** confere se toda textura e todo nome usado no Grimório existem no mod ou no Minecraft.

## [1.9.13-alpha] — Nomes corrigidos, traduções, Mod Menu e minimapas
### Correção: código no lugar do nome
- 13 blocos de decoração apareciam como código no inventário (ex.: `item.amethystguardian.amethyst_bricks`): tijolos, escada, laje, muro, ladrilhos, tijolos rachados, ametista polida, entalhada, pilar polido, bloco de geodo, lanterna, lâmpada de cristal e estante. Agora mostram o nome do bloco.
- O Guardião de Ametista e o Raio de Ametista também ganharam nome (aparecia o código nas mensagens de morte e no F3).
- Nomes em português corrigidos: "Peitoral de Ametista", "Calças Prismáticas", "Botas Abissais", etc.
- O build agora confere sozinho se algum item, bloco, criatura ou conquista ficou sem nome, em todos os idiomas.
### Traduções
- Nomes de itens, blocos, criaturas, teclas, conquistas, legendas de som e mensagens da bússola em **27 idiomas**: português (Brasil e Portugal), inglês, espanhol (Espanha e 6 da América Latina), francês (França e Canadá), alemão (Alemanha, Áustria e Suíça), italiano, holandês (Holanda e Bélgica), polonês, russo, ucraniano, turco, japonês, coreano e chinês (simplificado, tradicional e Hong Kong).
- As telas do mod (menu do Guardião, configurações) e o Grimório continuam em português.
### Mod Menu
- Com o Mod Menu instalado, o mod aparece com ícone e o botão **Configurar** abre a central de configurações. Sem o Mod Menu, nada muda.
### Minimapas (Xaero's Minimap, JourneyMap, VoxelMap)
- Quando a **Bússola do Santuário** acha um santuário, ou quando você pede a posição do **Guardião**, vem no chat a linha de ponto (waypoint) que o seu minimapa transforma em botão **Adicionar**.
- Só aparece para quem tem um desses mapas instalado. Dá para desligar em ESC → Amethyst Guardian → Interface → "Pontos no minimapa".
- O Guardião e as criaturas já aparecem no radar desses mapas, como qualquer criatura.
### EMI / JEI / REI
- As receitas do mod usam o formato normal do Minecraft, então já aparecem nesses mods sem integração extra.

## [1.9.12-alpha] — Configurações do mod
O botão **Amethyst Guardian** do menu de pausa (ESC) agora abre uma central de configurações. Ela funciona **sem ter um Guardião**.
### Gráficos
- **Qualidade:** Baixo, Médio, Alto e Fabuloso ajustam tudo de uma vez. Se você mudar um item sozinho, a qualidade aparece como "Personalizado".
- **Partículas de todo o mod:** criaturas, chefe, Guardião, armas, ritual e blocos. No Baixo saem cerca de 25% das partículas; no Fabuloso saem mais que o normal.
- **Brilho no escuro:** olhos, cristais e gemas das criaturas, do Colosso, do Guardião e da foice. Pode ser desligado.
- **Brilho da armadura:** pode ficar pulsando, fixo ou desligado.
- **Efeitos das armaduras:** liga ou desliga.
- **Brilhos nas criaturas do santuário:** liga ou desliga (vem ligado no Fabuloso).
- **Efeitos do Guardião:** baixos, médios ou altos.
### Sons
- Volume separado (0 a 100%) para: criaturas do santuário, Colosso, Guardião, armas e magia, rituais e blocos, e interface.
- Funciona também em servidor: o servidor manda cada som com o volume escolhido por cada jogador.
### Teclas
- **Todas** as teclas do mod numa tela só: menu, mochila, habilidades 1 a 7, modo da IA, grimório, conquistas e a nova tecla "Abrir configurações" (vem sem atalho).
- Clique, aperte a tecla nova e pronto. ESC deixa a tecla sem atalho. Conflitos com outras teclas aparecem em vermelho. Dá para restaurar uma tecla ou todas.
### Interface
- Liga ou desliga a barra de habilidades, as cargas do Escudo de Ametista e a prévia animada do menu do Guardião.
- Atalho para os slots de acessórios e um botão para restaurar tudo.
### Jogo (arquivo `config/amethystguardian.json`)
- Vida e dano das criaturas do santuário (25% a 400%), vida e dano do Colosso, criaturas dormindo longe do jogador e a distância para acordarem.
- Alcance e espera da Bússola do Santuário, e se as traças invocadas somem.
- No mundo de um jogador, você muda isso direto pela tela. Num servidor, só o dono do servidor muda, editando o arquivo.
### Correções
- **O menu do Guardião não abria pelo ESC ou pela tecla U** quando ele estava a mais de 8 blocos. Agora abre com o Guardião a qualquer distância, desde que ele esteja carregado. Se não estiver, aparece a posição dele no chat.
- A tela antiga de configurações, que não abria por nenhum caminho, foi trocada pela nova.

## [1.9.11-alpha] — Balanceamento
Cada armadura e arma agora fica no nível do que a receita custa. Antes, itens feitos só de fragmentos de ametista eram tão bons quanto diamante ou netherite.
### Armaduras
- **Ametista** (só fragmentos): de 3/8/6/3 para **2/6/5/2** (nível ferro, com resistência 0,5). Durabilidade multiplicada por 20 em vez de 33. O bônus do conjunto completo passou de Resistência I para **Pressa I**.
- **Prismática** (fragmentos + diamante): mesma defesa 3/7/5/3, resistência de 0,5 para **1**, durabilidade multiplicada por 25 em vez de 28.
- **Abissal** (fragmentos + obsidiana chorona): mesma defesa 3/8/6/3, resistência de 3 para **2** (nível diamante), durabilidade multiplicada por 37 em vez de 44. Continua com repulsão 0,1.
- **Regalia** (material do chefe): resistência de 3 para **4**, repulsão de 0,1 para **0,15** e durabilidade multiplicada por 45 em vez de 40. Agora fica acima da netherite.
### Armas
- **Lâmina de Ametista:** dano de 7 para **6**, durabilidade de 1.700 para **650** (nível ferro).
- **Katana de Cristal:** dano de 7 para **5**, durabilidade de 1.500 para **600**. Continua rápida, a 2,0 por segundo.
- **Sabre Prismático:** velocidade de 2,2 para **1,8**.
- **Gume Estelar:** dano de 9 para **10** (nível netherite).
- **Conjunto Warden** (Barras Refinadas): espada de 7,5 para **7** e machado de 10,5 para **10** (nível diamante, com mais durabilidade).
### Sem mudança
- As criaturas do santuário, o Colosso, a Cimitarra e o Montante já estavam na faixa certa para o lugar onde aparecem.

## [1.9.10-alpha] — Saque por andar e conquistas do santuário
### Adicionado
- **Saque diferente em cada andar do santuário.** Quanto mais fundo, melhor:
  - **Andar de cima:** livros (alguns encantados), papel, velas, comida e frascos de experiência. 10% de chance de Selo do Geodo.
  - **Andar do meio:** ferro, ouro, redstone, pó de pedra luminosa, Barras Refinadas, Cristal Arcano, Poção Arcana e espada de ferro encantada. 25% de chance de Selo.
  - **Andar de baixo:** diamantes, esmeraldas, Cristais Arcanos, maçã dourada e às vezes espada ou peitoral de diamante encantados. 40% de chance de Selo.
  - A **tesouraria do andar de baixo** é mais rica que a do meio, com mais chance de maçã dourada encantada, fragmento de netherita e Essência de Cristal.
- **7 conquistas novas** na aba Ametista (agora são 29):
  - **Agulha de Cristal:** fabricar a Bússola do Santuário.
  - **Três Andares de Tesouro:** saquear baús dos três andares.
  - **Cofre do Geodo:** abrir o baú de uma tesouraria.
  - **Fora, Traças!:** derrotar uma Traça de Ametista.
  - **Pegue o Fantasma:** derrotar uma Sentinela Fantasma com um projétil.
  - **Sob o Martelo:** derrotar um Guardião de Geodo.
  - **Caçador do Santuário:** derrotar todas as criaturas do santuário. É um desafio e dá 150 de XP.
### Corrigido
- A conquista **Santuário do Geodo** usava o formato antigo da condição de lugar e não era concedida ao entrar no santuário.
### Observação
- O saque novo vale para santuários gerados a partir desta versão. Os baús de santuários que já existiam no mundo continuam com o saque antigo.

## [1.9.9-alpha] — Bússola do Santuário e desempenho
### Adicionado
- **Bússola do Santuário:**
  - Clique com o botão direito e ela acha o **Santuário do Geodo mais próximo** (até ~1600 blocos).
  - A agulha passa a **apontar para ele** e a distância aparece na barra de ação.
  - Tem aro de ouro, mostrador de ametista e agulha de cristal.
  - Receita: bússola no meio, 4 Fragmentos de Ametista nos lados e 4 fragmentos de ametista nos cantos.
  - Espera 3 s entre as buscas, porque a busca é pesada para o servidor. Só funciona no mundo normal.
### Desempenho
- **As criaturas do santuário "dormem"** quando não tem jogador a até 48 blocos e elas não estão perseguindo ninguém: a IA para até alguém chegar. Como quase todas ficam longe do jogador, o servidor faz bem menos trabalho.
- **Menos criaturas fixas:** o caminho principal tem esqueleto só em metade dos trechos, a cripta tem 1 aranha em vez de 1 a 2, e os corredores têm metade da chance de ter esqueleto. As criaturas continuam voltando a nascer.
### Corrigido
- Os avisos de bloco "DUMMY" no teste automático vinham de um santuário de teste colocado em cima de um santuário natural. O teste agora escolhe lugares livres.
- Tags de item sem tradução, que geravam aviso no registro.
- A Traça de Ametista não soltava nada: a tabela de drops dela estava no formato antigo. Foi convertida para o formato do 26.3.

## [1.9.8-alpha] — Sentinela Fantasma nova
### Alterado
- **A Sentinela Fantasma foi refeita:**
  - Capuz fundo com olhos acesos e uma coroa de cristais.
  - Manto em três camadas que termina em tiras rasgadas, com cada camada balançando atrasada.
  - Mangas em sino com mãos de osso.
  - **Cajado com orbe de cristal** que pulsa.
  - Fragmentos de ametista girando em volta dela.
  - A caixa de colisão agora tem 1 × 2,6 blocos.
- **Animações:** parada, deslizando, rajada, **leque de 3 rajadas**, **sumir e reaparecer**, dano e morte (afunda girando e some). São feitas só com chaves, sem cálculo de braço.
- **IA nova:**
  - Circula a 6–9 blocos, um pouco acima do alvo, de lado e trocando de sentido.
  - O orbe incha antes de cada rajada, e a rajada mira um pouco à frente de quem corre.
  - A cada ~9 s solta um leque de 3 rajadas.
  - Se você chegar perto ou bater nela duas vezes seguidas, some girando e reaparece longe, num lugar de onde ainda te vê.

## [1.9.7-alpha] — Guardião de Geodo com golpes novos
### Alterado
- **Os golpes do Guardião foram trocados e a animação reformulada.** Martelada, golpe de lado e salto com martelada saíram.
  - O martelo agora fica preso à mão da ponta do cabo: mão e martelo se movem como uma peça só, sem cálculo de braço quadro a quadro. Isso acaba de vez com os giros das mãos e do martelo.
  - Nos golpes a outra mão solta o cabo e abre para equilibrar.
  - Uma correção automática levanta o braço só o necessário para a cabeça do martelo nunca entrar no chão.
- **Golpes novos:**
  - **Golpe ascendente:** varre de baixo para cima na frente e joga o alvo para o alto.
  - **Pancada:** a cada três golpes, ergue o martelo com um braço e bate no chão. O martelo quica e o corpo sente o impacto.
  - **Giro:** quando tem gente dos lados ou atrás, ou dois ou mais por perto, dá uma volta inteira com o martelo e acerta tudo em volta.
  - **Pisão sísmico:** a cada ~10 s, de 4 a 10 blocos, levanta o pé, pisa e bate o martelo. Uma onda de cristal corre pelo chão até 7 blocos, e quem pular na hora escapa.
- Parado, andando, dano e morte foram refeitos no mesmo sistema.

## [1.9.6-alpha] — Golpes do Guardião polidos
### Corrigido
- **Martelada e salto com martelada:** as mãos e o martelo davam voltas sem parar no meio do golpe. Havia duas causas:
  - Com o martelo de pé, os ângulos de rotação dele se confundiam (travamento de eixos). Agora o martelo tem dois ossos, um só para girar no chão e outro para o balanço.
  - Em cada quadro, o braço podia pular para outra posição que alcançava o mesmo ponto do cabo. Agora cada quadro parte da posição do anterior, e a mão de baixo escorrega pelo cabo devagar, sem pular.
### Alterado
- O martelo dá um pequeno **quique** depois de bater no chão, e o corpo afunda e volta com o impacto.
- Na martelada e no salto, o martelo volta ao lugar girando suave, sem mudar de posição de uma vez no fim.

## [1.9.5-alpha] — Guardião de Geodo refeito do zero
### Alterado
- **O Guardião de Geodo foi remodelado do zero, copiando a referência do autor**, nas cores de ametista:
  - A cabeça é um bloco separado, com uma **aba larga** de ouro em cima e um **focinho** que sai para a frente. O focinho tem uma espiral de ouro e um **olho de cristal** na quina.
  - **Chifres de osso** em L nos lados da aba.
  - Tronco com o grande **"U" em espiral** no peito, cinto claro com fivelas de grega.
  - **Ombreiras claras em placa**, enormes, com espiral na metade de baixo. Braços finos com braçadeiras de grega.
  - **Postura curvada**, pernas abertas com placas de grega nos joelhos.
  - **Martelo de cabeça gigante** apoiado no chão do lado do corpo, com anéis de ouro e quadro com painel claro. Uma mão segura na ponta do cabo e a outra perto da cabeça.
  - Frisos de ouro finos e pedra granulada. A caixa de colisão agora tem 1,5 × 2,4 blocos.
- **Animações refeitas:**
  - **Parado:** respira e passa o peso de uma perna para a outra.
  - **Andando:** sobe e desce, rebola e arrasta o martelo, que quica no chão.
  - **Golpes:** o caminho do martelo é calculado quadro a quadro. A cabeça nunca atravessa o chão nem o corpo, e a mão de baixo escorrega pelo cabo.
    - **Golpe de lado:** leva o martelo para trás pela direita, gira a cintura e varre na frente.
    - **Martelada:** ergue o martelo por cima da cabeça até as costas e crava no chão na frente.
    - **Salto com martelada:** agacha, pula erguendo o martelo e cai batendo.
- A IA foi ajustada ao tempo das animações novas.

## [1.9.4-alpha] — Guardião de Geodo idêntico à referência, com martelo
### Alterado
- **O Guardião de Geodo foi refeito no formato da referência do autor, nas cores de ametista:**
  - Elmo alto com aba de ouro, fenda escura e um **olho de cristal** aceso.
  - **Chifres de calcita** em L.
  - Peitoral com **duas gregas de ouro**, cinto de ouro com fivela de grega.
  - **Ombreiras e braçadeiras claras** com frisos de ouro, pernas curtas com placas de grega e botas de ouro.
  - Saíram o escudo e a manopla. Agora ele segura com as duas mãos um **martelo enorme**: cabo escuro com anéis de ouro e cabeça de pedra com moldura de ouro e painel claro. Parado, a cabeça do martelo fica apoiada no chão, como na imagem.
- **7 animações:** parado, andando (arrastando o martelo), **golpe de lado**, **martelada**, **salto com martelada**, dano e morte (cai de joelhos e solta o martelo). As duas mãos acompanham o cabo em todos os golpes.
- **IA nova:**
  - O **golpe de lado** varre a frente e acerta todo mundo num arco de quase 3 blocos.
  - A cada três golpes vem uma **martelada** de cima (14 de dano).
  - A cada ~10 s, de 4 a 10 blocos de distância, ele **pula em você** e bate no chão: acerta em volta e joga para cima. Quem está no ar na hora escapa.
  - Não leva dano de queda e não é empurrado.

## [1.9.3-alpha] — Guardião de Geodo novo
### Alterado
- **O Guardião de Geodo ganhou visual novo**, no estilo da referência do autor:
  - Cavaleiro de pedra **baixo e largo**, com armadura de ametista escura e **frisos de ouro em espiral**.
  - **Chifres de calcita** com ponta de cristal e um **olho de cristal** aceso no visor.
  - **Núcleo de cristal** no peito e um geodo rachado nas costas, de onde saem cristais.
  - No lugar de uma marreta: um **escudo-torre de geodo** no braço esquerdo e uma **manopla de cristal** no punho direito.
  - A caixa de colisão mudou para 1,4 × 2,2 blocos.
- **8 animações:** parado, andando (passos pesados alternados), soco, **pancada no chão**, **empurrão de escudo**, **defesa**, dano e morte (cai de joelhos e tomba para a frente, e o núcleo se apaga).
- **IA nova:**
  - Soca duas vezes e na terceira **empurra com o escudo**.
  - A cada ~12 s dá uma **pancada no chão** que acerta em volta e joga para cima. Quem pula na hora escapa.
  - **Defende com o escudo** ao levar flechas, ou às vezes ao apanhar de frente: por 2 s os tiros de frente não fazem nada e os golpes de frente perdem 80%. Pelos lados e por trás leva o dano inteiro.
  - Não é empurrado.
- Ovo de geração com as cores novas.

## [1.9.2-alpha] — Esqueleto anda direito
### Corrigido
- O Esqueleto de Ametista andava com as **duas pernas juntas**, como se pulasse. Agora dá passos alternados: o joelho dobra quando a perna vai para a frente, os braços balançam ao contrário das pernas e o corpo sobe e desce a cada passo.

## [1.9.1-alpha] — Esqueleto de Ametista novo
### Alterado
- **O Esqueleto de Ametista foi refeito:**
  - Ossos detalhados: costelas uma a uma, vértebras, rádio e ulna, dedos e caveira com órbitas fundas.
  - **Coração de cristal** aceso que pulsa, capa e tanga rasgadas que balançam, e **aljava** com flechas de cristal nas costas.
  - **Arco de cristal de verdade:** a corda é puxada até o rosto e a flecha aparece na hora de atirar.
  - Textura com o dobro de detalhe.
- **8 animações:** parado, andando, tiro, **rajada** (pega 3 flechas da aljava), **coronhada**, **salto para trás**, dano e morte. Na morte a caveira rola e o coração se apaga.
- **IA nova:**
  - Mantém distância de 7 a 14 blocos.
  - Anda de lado enquanto recarrega e recua se você se aproxima.
  - **Mira na frente** de quem corre.
  - A cada ~10 s solta uma **rajada de 3 flechas** em leque.
  - Colado nele: **salta para trás** ou dá uma **coronhada** que empurra.
  - Sem visão de você, contorna até achar. Quando apanha, chama os outros esqueletos.

## [1.9.0-alpha] — Aranha de Cristal nova e Traça de Ametista
### Alterado
- **A Aranha de Cristal foi refeita do zero:**
  - Patas com 3 articulações (coxa, fêmur e tíbia de cristal), que dobram ao andar.
  - 8 olhos acesos, palpos e presas de cristal.
  - Nas costas, um **saco de geodo aceso** cercado por uma coroa de cristais.
  - Textura com o dobro de detalhe.
- **8 animações:** parada, andando (patas alternadas como numa aranha de verdade), **correndo**, mordida (empina e crava as presas), **bote**, **invocar traças**, dano e morte.
- **IA nova (ela era burra):**
  - Persegue correndo e sobe paredes.
  - A 3–7 blocos, agacha e dá um **bote** em você.
  - Depois de morder, **recua de lado** por um instante antes de voltar, em vez de ficar grudada levando golpe.
  - Vida 24 (era 20), armadura 3.
### Adicionado
- **Traça de Ametista:** bichinho de cristal pequeno e rápido (vida 6, dano 2).
  - A Aranha de Cristal **invoca 2 ou 3** a cada ~15 s de luta, se houver menos de 4 por perto.
  - As traças invocadas se desfazem em cristal depois de ~30 s e não dão XP, para a luta não virar fazenda.
  - Tem ovo de geração na aba do mod e conta como artrópode (Ruína dos Artrópodes funciona).
### Corrigido
- Os LEIA-ME das versões 1.8.3 a 1.8.9 saíram sem notas; o histórico foi completado.

## [1.8.9-alpha] — Pendências
### Adicionado
- **Ferramentas de ametista** descascam toras (machado), fazem caminho (pá) e aram a terra (enxada).
- **Ovos de geração** das 4 criaturas do santuário na aba do mod.
- Quadros de puxar do **Arco de Ametista** e da besta carregada (flecha e fogos).

## [1.8.8-alpha] — Armaduras novas em 3D
### Alterado
- **As 4 armaduras** (Ametista, Prismática, Abissal e Regalia) foram remodeladas em 3D, no visual da arte conceitual, com textura detalhada.
- **Efeitos visuais:** brilho pulsando nos cristais e partículas por peça (faíscas no elmo, brilho nos ombros e no peito, lascas nas botas ao andar).

## [1.8.7-alpha] — Criaturas voltam a nascer
### Corrigido
- Os andares do santuário não ficam mais vazios: as criaturas **voltam a nascer** dentro da estrutura depois de mortas (com um jogador por perto e fora do modo Pacífico).

## [1.8.6-alpha] — Santuário completo de verdade
### Corrigido
- Alguns santuários nasciam só com a entrada, sem salas nem chefe: as peças se encaixavam pela porta errada. Agora cada peça entra pela porta certa e o santuário sai inteiro, com os 3 andares e a arena.
- Teste automático que gera santuários num mundo de verdade a cada versão.

## [1.8.5-alpha] — Decoração nova dos corredores e salas
### Adicionado
- 6 blocos novos: ladrilhos, tijolos rachados, muro de tijolos, pilar polido, lâmpada de cristal e estante de ametista.
### Alterado
- Corredores e salas redecorados com pilastras, lâmpadas, rodapés e tetos trabalhados.

## [1.8.4-alpha] — Chefe e andares de volta
### Corrigido
- A arena do Colosso e os andares de baixo voltaram: o caminho agora dobra com escadas em caracol para caber no limite de tamanho do jogo.

## [1.8.3-alpha] — Corrige o erro do pacote de dados
### Corrigido
- O mundo não abria por causa do tamanho da estrutura ("Horizontal structure size... 128").

## [1.8.2-alpha] — Guardião de Geodo novo
### Alterado
- **O Guardião de Geodo foi redesenhado** para não parecer o Colosso: agora é uma **fera de quatro patas**, baixa e larga, que carrega um **geodo aberto nas costas** (basalto liso por fora, anel de calcita e um aglomerado de cristais de ametista no meio). Tem bico e placa de calcita na cabeça, olhos roxos e patas com cascos de calcita.
- Animações novas: anda de quatro em diagonal, **empina e pisa** com força no ataque, recolhe a cabeça quando apanha e, ao morrer, as patas cedem e o casco afunda.
- A caixa de colisão ficou mais baixa e larga (1,9 × 1,7 blocos).

## [1.8.1-alpha] — Criaturas refeitas no Blockbench
### Alterado
- **As 4 criaturas do santuário foram refeitas do zero no visual da arte conceitual**, com modelos, texturas e animações novos:
  - **Esqueleto de Ametista** agora é **arqueiro**: coroa de cristais, olhos roxos, coração de cristal entre as costelas, cristais no ombro, nos joelhos e nos braços, e um **arco de cristal**. Ele para, puxa a corda e atira flechas de ametista (dano 5).
  - **Golem de Geodo** virou **Guardião de Geodo**: fera de pedra corcunda com **chifres de calcita**, **núcleo de ametista** no peito, espinhos de cristal nas costas e nos ombros, punhos e pés com cristais e cascos de calcita. Ficou maior.
  - **Aranha de Cristal**: corpo de pedra, **pernas de cristal** com juntas de pedra, presas de cristal e um aglomerado de cristais nas costas.
  - **Sentinela Fantasma**: capuz com rosto escuro e olhos acesos, cruz de cristal no peito, cristais nos ombros e na cabeça e barra rasgada que **pinga cristais**.
- **5 animações para cada criatura:** parada, andando, ataque, dano (recuo ao apanhar) e **morte** (o esqueleto desmonta e a caveira rola, o guardião cai de joelhos, a aranha vira de barriga para cima, a sentinela gira e some).
- Texturas pintadas face por face no estilo vanilla, com luz de cima, cristais e olhos que brilham no escuro.
- Os **projetos do Blockbench** (`.bbmodel`, com textura e todas as animações) estão na pasta `blockbench/criaturas` do projeto.
- Wiki e grimório atualizados.

## [1.8.0-alpha] — Santuário de 3 andares e criaturas novas
### Adicionado
- **O Santuário do Geodo agora tem 3 andares**, como uma fortaleza de verdade:
  - **Andar de cima:** vestíbulo, biblioteca, capela, refeitório e jardim.
  - **Andar do meio:** prisão, laboratório, tesouraria, biblioteca e refeitório.
  - **Andar de baixo:** cripta, prisão, tesouraria, jardim, capela e a **arena do Colosso**.
- **Escadarias retas** e **escadas em caracol** (em volta de um pilar de ametista) ligam os corredores de um andar ao de cima ou ao de baixo.
- O **caminho principal** atravessa o andar de cima, desce uma **grande escadaria**, cruza o andar do meio, desce outra e chega à arena, no fundo.
- **4 criaturas novas**, que nascem nas salas do santuário e não somem sozinhas:
  - **Esqueleto de Ametista** (26 de vida): ossos lilás e espada de cristal. Prisões, refeitórios, caminho principal, escadarias e corredores.
  - **Golem de Geodo** (90 de vida): lento, com soco que joga longe. Tesourarias e encruzilhadas.
  - **Aranha de Cristal** (20 de vida): rápida, pula no alvo e sobe paredes. Criptas, jardins e laboratórios.
  - **Sentinela Fantasma** (22 de vida): flutua e dispara rajadas de ametista de longe. Bibliotecas, capelas e laboratórios.
  - Cada uma tem modelo e animações próprias (andar, parada e ataque), olhos e cristais que brilham no escuro e saque próprio.
### Alterado
- **Salas maiores:** de 15×15×9 para **19×19×11** blocos, com colunas nos cantos, arandelas nas paredes e teias no teto.
- Santuários bem maiores: de **15 a 38 salas** (média de 25) e uns 140 trechos.
- O santuário começa mais alto (andar de cima entre y −12 e 4) para os 3 andares caberem acima do fundo do mundo.
- Grimório, wiki (fichas das 4 criaturas, página do Santuário) e mapa atualizados.
### Observação
- Só os santuários gerados em **chunks novos** têm o formato novo.
- As criaturas ainda não têm ovo de geração; para testar, use `/summon amethystguardian:amethyst_skeleton` (ou `geode_golem`, `crystal_spider`, `phantom_sentinel`).

## [1.7.7-alpha] — Salas decoradas e blocos de ametista
### Adicionado
- **7 blocos de construção novos** (com as texturas e ícones enviados pelo autor): Tijolos de Ametista, Escada e Laje de Tijolos de Ametista, Ametista Polida, Ametista Entalhada, Bloco de Geodo e **Lanterna de Ametista** (luz 15, pode ficar pendurada). Todos têm receita, ficam na aba do mod e soltam o próprio bloco com picareta.
- **4 salas novas no Santuário do Geodo:** **Capela** (bancos, vitrais roxos, altar com velas), **Cripta** (sarcófagos de ametista, nichos com caveiras, teias), **Laboratório** (suportes de poção, caldeirões, prateleiras) e **Refeitório** (mesa comprida, bancos, fornos, barris).
### Alterado
- **Todas as salas foram redecoradas**, no estilo das masmorras de mods como YUNG's Better Strongholds: pisos em xadrez com borda de tijolos, faixas nas paredes, colunas entalhadas, **lustres** de corrente, **arandelas**, velas, tapetes, potes decorados e barris.
  - Vestíbulo com **fonte de geodo**; caminho principal com passadeira roxa; encruzilhada com uma estrela de ametista no piso; arena com lustres de corrente longa e tapete até o altar.
  - A Cela virou **Prisão** (celas pequenas nas paredes, correntes e ossos) e o Arquivo virou **Biblioteca** (estantes entalhadas, mesas de leitura, mesa de encantamento).
  - Tesouraria com montes de ouro e potes; Jardim com azaleias, flor de esporos e um laguinho.
- O **Estandarte de Ametista** ganhou o ícone novo.
- No inventário, a Lanterna de Ametista aparece como desenho (igual à lanterna vanilla); na mão, o modelo 3D.
- Wiki atualizada (página Blocos e salas do Santuário).
### Observação
- Só os santuários gerados em **chunks novos** têm a decoração nova.

## [1.7.6-alpha] — Santuário do Geodo bem maior
### Alterado
- **O Santuário do Geodo virou um labirinto grande:** de 13 a 30 salas (média 20, antes eram 6), com uns 80 trechos entre corredores, encruzilhadas e salas.
- **A arena do Colosso fica escondida:** o santuário começa num **vestíbulo** novo, e um **caminho principal** de 4 trechos longos leva até a arena, uns 100 blocos à frente. Cada trecho abre um desvio para o labirinto. O caminho é montado antes do resto, então a arena sempre existe.
- Santuários mais raros e mais espaçados (um a cada ~44 chunks, antes ~32), para caberem sem se sobrepor.
- Grimório, wiki, site e mapa do santuário atualizados.
### Observação
- Só os santuários gerados em **chunks novos** têm o formato novo. Os que já existem no seu mundo continuam como estavam.

## [1.7.5-alpha] — O Guardião só nasce no ritual
### Alterado
- **O Guardião de Ametista não aparece mais nos Santuários do Geodo.** Ele só pode ser invocado no ritual da Essência de Cristal.
  - A cela agora guarda um cristal de ametista atrás das grades, e o Jardim de Cristal ficou só com os cristais.
  - Guardiões sem dono que já tinham nascido em santuários de mundos antigos somem ao carregar. Guardiões que já são seus não mudam.
- Removida a conquista *Libertação* (agora são 22 conquistas).
- Grimório, wiki e site atualizados.

## [1.7.4-alpha] — Corrige o fechamento ao abrir o jogo (1.7.3)
### Corrigido
- **A 1.7.3 fechava ao abrir o jogo** ("Registries are not available in this context"). O bloqueio do Escudo de Ametista agora é montado quando o mundo carrega os dados do jogo, sem depender do escudo vanilla. Se o formato do jogo mudar no futuro, o escudo usa uma versão mais simples do bloqueio em vez de travar.

## [1.7.3-alpha] — Corrige o erro ao entrar no mundo
### Corrigido
- **O jogo dava erro ao criar ou abrir um mundo** ("Components not bound yet"): o Escudo de Ametista copiava o bloqueio do escudo vanilla antes de ele existir. Agora o bloqueio está escrito no próprio mod, com os mesmos valores do escudo vanilla: 0,25 s para levantar, bloqueia 100% de frente e toma dano de durabilidade a partir de 3 de dano.

## [1.7.2-alpha] — Mundo volta a carregar
### Corrigido
- **"Erros nos pacotes de dados" ao criar ou abrir um mundo.** O Minecraft 26.3 mudou o formato dos arquivos de dados, e o mod foi atualizado:
  - Conquistas *Santuário*, *Quebrador de Cristais*, *Laço de Cristal* e *Santuário do Geodo* no formato novo de condições.
  - Todas as tabelas de saque (baús do santuário, drops do Colosso, blocos e recompensa do Grimório) no formato novo. Sem isso, as quantidades e a chance de 50% da Foice seriam ignoradas.
- **Escudo de Ametista 3D** não aparecia na mão: o modelo misturava texturas de bloco e de item.
### Para desenvolvedores
- Novo script `tools/dados/converter_26_3.py`, que converte tabelas de saque para o formato do 26.3.

## [1.7.1-alpha] — Compila e abre no Minecraft 26.3
### Corrigido
- **O mod não compilava no Minecraft 26.3** (29 erros). Ajustado para as mudanças do jogo:
  - Machado, pá e enxada de ametista agora usam as propriedades de ferramenta do 26.3 (as classes antigas foram removidas do jogo).
  - Empurrões dos golpes do Colosso e da Ceifa de Cristal refeitos (o empurrão antigo do jogo mudou).
  - Barra de vida do Colosso, invocação dos Espíritos e assento do Trono atualizados.
  - A Foice entra direto na aba criativa do mod.
  - Dano das flechas de ametista, acessório que cai quando o inventário está cheio e rotação da foice na mão do Colosso.
- **O jogo fechava ao abrir** ("Components not bound yet"): o Escudo e o Totem de Ametista liam dados de itens vanilla cedo demais.
### Alterado
- **Ícones novos de todos os itens**, no padrão da imagem de referência (128×128).
- Foice com ícone 2D no inventário; na mão continua o modelo 3D animado.
### Limitações conhecidas
- Machado, pá e enxada de ametista ainda não tiram casca de tronco, não fazem caminho e não aram a terra (no 26.3 isso virou um componente separado).
- Montante Abissal, Gume Estelar, Livro de Ametista e Botas Régias ainda usam os ícones antigos.

## [1.7.0-alpha] — Santuário do Geodo
### Adicionado
- **Santuário do Geodo:** estrutura subterrânea gerada com o mundo, entre y −20 e −42, um santuário a cada ~32 chunks.
  É montada peça por peça (jigsaw), com 4 a 10 salas.
- **Peças:**
  - arena com cúpula;
  - corredor e encruzilhada;
  - cela, arquivo, tesouraria e jardim de cristal;
  - finais de caminho: pequeno santuário e desmoronamento.
- **Colosso adormecido:** nasce ajoelhado na arena e acorda quando um jogador chega perto. Animações novas: `dormant` e `awaken`.
- **Guardiões presos:** nascem sem dono e são libertados com um fragmento de ametista.
- **Espíritos de Ametista** de guarda nas salas.
- **Saque:** `chests/geode_sanctuary` e `chests/geode_sanctuary_treasury` (esta sempre com um Selo do Geodo).
- **Conquistas:** *Santuário do Geodo* e *Libertação*.
- **Página no Grimório** e ferramentas `tools/santuario` (gerador, pré-visualização e simulador de montagem).

## [1.6.0-alpha] — Foice de Ametista independente
### Adicionado
- **Foice de Ametista** como item GeckoLib próprio, de ~3,5 blocos.
- **10 animações:** montagem, parado, golpe, giro, investida, salto, espinhos, ressonância, espíritos e morte.
- **7 sons novos** e efeitos de rastro, brilho e energia.
- **O Colosso segura a foice pelo código** (camada `ScytheInHandLayer`) e dispara as animações dela a cada golpe.
- **A foice cai do Colosso (50%):** 12 de dano (velocidade 1,0), e o clique direito usa a **Ceifa de Cristal**.
### Removido
- A foice embutida no modelo do Colosso.

## [1.5.0-alpha] — Rosto expressivo e textura vanilla
### Adicionado
- **Sobrancelhas, olhos e mandíbula animados no Colosso:** 12 expressões, com piscadas e olhares.
### Alterado
- **Textura no estilo vanilla:** ardósia, ladrilhos, calcita e bloco de ametista.

## [1.4.0-alpha] — Golpes novos do Colosso
### Adicionado
- **Golpes:** Gancho Ascendente, Redemoinho da Foice, Investida (atordoado ao bater na parede), Salto Esmagador e Trilha de Espinhos.
- **Rugido batendo no peito** e Chamado dos Espíritos socando o chão.
### Alterado
- **Cor:** pedra de geodo com ametista.
- **Animações:** as 14 foram refeitas.
### Removido
- Esmagar, Golpe Lateral, Rajada, Chuva de Cristais e Explosão de Estilhaços.

## [1.3.0-alpha]
### Alterado
- **Proporções do Colosso:** mais baixo e largo, focinho, chifres grandes, punhos gigantes e pulseiras de cristal.

## [1.2.0-alpha]
### Alterado
- **Colosso redesenhado** como guardião blindado com arma, e animações com peso e inércia.

## [1.1.0-alpha]
### Alterado
- **Chefe renomeado** para **Colosso de Ametista**, num estilo vanilla e único.

## [1.0.0-alpha] e [0.9.0-alpha]
### Alterado
- **Animações orgânicas do chefe:** motor procedural com antecipação, molas e respiração.

## [0.8.0-alpha] — Chefe, Grimório e conquistas
### Adicionado
- **Primeiro chefe de ametista:** 3 fases, ritual no Altar com o **Selo do Geodo** e Coração de Ametista (+2 corações permanentes).
- **Grimório de Ametista:** livro-guia com receitas, tecla K.
- **Aba de conquistas "Ametista":** 21 conquistas, atalho na tecla J.

## [0.7.0-alpha] — Slots de acessórios
### Adicionado
- **Slots de anel, bracelete e amuleto** com posição configurável.

## [0.6.0-alpha] — Conjunto Warden de Ametista
### Adicionado
- **27 itens:** ferramentas, armas, magias, escudo, totem, comida, materiais e blocos decorativos.
- **Extras:** 9 sons e receitas na bancada.

## [0.5.0-alpha] — Regalia de Ametista
### Adicionado
- **Regalia de Ametista:** coroa com leque de cristais, manto com asas de cristal e capa, mais o Cetro e a Varinha Régios.

---

## Versões de desenvolvimento do Guardião (v10 a v26.3)
Antes da numeração 0.x, o mod passou por builds internas focadas no **Guardião de Ametista**:
- **Base:** entidade com forma alada, vínculo, combate corpo a corpo e projétil de ametista.
- **Progressão:** XP e níveis até 50, mochila persistente e localização salva.
- **Habilidades:** as 7 com ranks; Escudo de Ametista com esfera 3D e HUD própria.
- **IA e efeitos:** IA por ameaça, uso automático de habilidades, VFX e menu RPG no estilo vanilla.
- **Ferramentas:** comandos `/ag` para operadores.
- **Invocação:** Essência de Cristal com cerimônia.
- **Equipamentos:** armaduras Ametista, Prismática e Abissal com peças 3D, 6 espadas e o Arco de Ametista.

Detalhes em [docs/historico](docs/historico/).
