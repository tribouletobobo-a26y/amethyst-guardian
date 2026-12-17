# Colosso de Ametista + Grimório + Conquistas — v1.7.0-alpha

## 1. O chefe: Colosso de Ametista
Um **guardião de ardósia e ametista**, baixo e largo, que empunha uma **Foice de Ametista**. O tronco é curto e a cabeça vem projetada
para a frente, com focinho, **chifres enormes de calcita** e um **rosto expressivo**. Os braços são gigantes, com punhos quase no chão
e pulseiras de bloco de ametista. Há aglomerados de ametista nos ombros e nas costas, e o núcleo de cristal fica no peito.

- **Textura no estilo vanilla** (pixel 1:1, paletas curtas tiradas dos blocos do jogo): corpo de **ardósia** (deepslate) com veios,
  placas de **ladrilhos de ardósia**, chifres, presas e sobrancelhas de **calcita**, pulseiras e anéis de **bloco de ametista**
  e cristais como os **brotos de ametista**. Não há contornos: a luz vem de cima, como nos blocos.
  Os olhos, o núcleo, a gema e os cristais brilham no escuro.
- **Rosto expressivo** (5 ossos próprios): **sobrancelhas** que sobem, descem e inclinam; **olhos** que piscam, apertam, arregalam
  e desviam o olhar; e **mandíbula** com presas, que abre. São 12 expressões (calmo, curioso, bravo, furioso, força, grito, rugido, dor,
  tonto, deboche e morto), misturadas ao longo de cada animação.
- **Foice de Ametista**: agora é um **item independente** (veja a seção 1b). O Colosso só tem um encaixe vazio na mão esquerda
  (`scythe_socket`), e o código desenha a foice ali, então ela acompanha o braço, o balanço de mola e as poses de cada golpe.
- 26 ossos, ~2,7 blocos de altura e ~2,9 de largura com os punhos. Caixa de colisão de 2,2 x 2,8.

![Colosso de Ametista](../colosso_ametista_animacoes.png)

Vídeo das animações (com o rosto em destaque): `docs/colosso_ametista_animacoes.mp4`. Expressões: `docs/colosso_expressoes.png`.

| | |
|---|---|
| Vida / Armadura | 400 / 12 (+6 de resistência de armadura), imune a fogo, queda e empurrão |
| Barra de chefe | Roxa (fica vermelha na fase 3) |
| Recompensa | Coração de Ametista, 4–8 Barras Refinadas, 2–4 Cristais Arcanos, blocos de ametista, calcita, maçãs e 500 de XP |

### Onde encontrar: o Santuário do Geodo
O Colosso **mora** num **Santuário do Geodo**, uma estrutura subterrânea gerada com o mundo (veja a seção 1c). Na primeira visita
ele está **adormecido na arena** e acorda quando você chega perto. Depois de vencido, o altar da arena permite invocá-lo de novo.

### Como invocar (altar)
1. Fabrique um **Selo do Geodo**: Cristal Arcano + 2 calcitas + 1 diamante (`· C ·` / `K D K` / `· C ·`).
2. Clique com o selo no **Altar de Ametista**. Por 6 s o chão treme: runas, espirais, pedaços de ametista e sinos de cristal cada vez mais agudos.
   O Colosso **sai da terra** a ~4 blocos do altar, do lado oposto ao seu.
3. Só um Colosso por região (raio de 96 blocos).

### Fases e ataques
| Fase | Ataques |
|---|---|
| Ao te ver | **Desafio:** bate no peito três vezes e ruge |
| 1 (>50%) | **Gancho Ascendente** (de perto: soco de baixo para cima que **lança você para o alto**) · **Redemoinho da Foice** (dois giros, acerta tudo em volta duas vezes, depois **fica tonto**: hora de contra-atacar) · **Trilha de Espinhos** (crava a foice e uma linha de espinhos de cristal corre pelo chão até você, subindo degraus; desvie para o lado) |
| 2 (≤50%) | **Rugido** (bate no peito, ruge e empurra quem estiver perto; invulnerável) + **Investida** (abaixa a cabeça e dispara em linha reta; se **bater numa parede, fica atordoado**) · **Salto Esmagador** (pula em você e cai com uma onda de choque; quanto mais perto do centro, mais dano) · **Chamado dos Espíritos** (soca o chão com os dois punhos e chama vexes por 30 s) |
| 3 (≤20%) | **Fúria**: mais rápido, +25% de dano, **três trilhas de espinhos em leque**, **segunda onda** depois do salto e investida mais veloz |

**Dicas:** fique de lado em relação à trilha de espinhos, atraia a investida para perto de uma parede e bata nele enquanto está tonto depois do redemoinho.

### Animações (14, com peso, inércia, expressões e foice animada)
As animações são geradas por um motor procedural (`tools/colosso/anim.py`): poses-chave com antecipação e curvas de aceleração,
passada com troca de peso e contra-rotação do tronco, respiração, tremores e **física de mola**. Ombros, cristais, cabeça, punhos e a foice
reagem ao corpo com atraso e balanço. Cada animação tem também uma camada de **expressões faciais** (com piscadas e olhares).
A foice tem as **animações próprias** dela (seção 1b), disparadas junto. Os momentos de impacto batem com os ticks do Java.

| Animação | |
|---|---|
| `emerge` | Os cristais das costas brotam do chão, as mãos agarram a borda e ele se puxa para fora |
| `idle` | Curvado, transfere o peso de um pé para o outro, fecha os punhos e olha em volta |
| `idle_alt` | Bate os punhos um no outro (os cristais faíscam) e apoia a foice no ombro |
| `walk` / `run` | Passada de gorila, com os punhos balançando largos; na fúria, corre inclinado e de cabeça baixa |
| `attack_uppercut` | Gira o tronco, arma o punho baixo e sobe com tudo (impacto em 0,5 s) |
| `attack_spin` | Abre os braços e gira duas vezes com passinhos (acertos em 0,65 e 1,15 s); depois cambaleia tonto |
| `attack_charge` | Raspa os pés, abaixa a cabeça, arrasta a foice, dispara (0,6–1,4 s) e freia derrapando |
| `attack_leap` | Agacha, salta, se encolhe no ar com os braços erguidos e cai com os punhos (1,35 s) |
| `cast_spikes` | Ergue a foice e crava no chão (0,7 s); a foice treme enquanto a trilha corre |
| `hit` | Torce o tronco e dá meio passo para trás |
| `roar` | Bate no peito alternando os punhos (0,4/0,7/1,0 s) e ruge de braços abertos |
| `summon` | Ergue os dois punhos e soca o chão (1,0 s); olha para cima enquanto os espíritos sobem |
| `dormant` / `awaken` | Ajoelhado como estátua no santuário, respirando devagar e de olhos fechados / acorda, levanta e ruge |
| `death` | Cambaleia, a foice pende, os joelhos cedem e ele desaba sobre os punhos. O núcleo pisca e apaga |

### Sons e partículas
- **Sons do próprio Minecraft:** passos do Golem de Ferro (mais graves), rugido do Devastador, ressonância e quebra de ametista, e a morte do Golem.
- **Sons próprios do mod:** impacto, golpe, conjuração, explosão, invocação, emergir e ritual. Batidas no peito com o som de dano do Golem de Ferro, espinhos com o som de cristal de ametista.
- **Partículas:** pedaços de **bloco de ametista** e do bloco do chão nos impactos, mais as partículas de ametista do mod.

### Coração de Ametista
Clique direito: **+2 corações permanentes**, até **+6** no total. O bônus continua depois de morrer.

## 1b. Foice de Ametista (item independente)
![Foice de Ametista](../foice_ametista.png)

Vídeo só da foice: `docs/foice_ametista_animacoes.mp4`.

Tem **~3,5 blocos de altura**: haste de carvalho escuro com empunhadura de ametista, pomo de cristal, **três anéis flutuantes**,
colar de ardósia com coroa de calcita, **lâmina em crescente** com fio brilhante e **ponta que flexiona**, espora nas costas,
**gema flutuante** e **três estilhaços orbitando** a cabeça. A lâmina, a gema, os anéis e os estilhaços brilham no escuro.
São 15 ossos e 52 cubos (`geckolib/models/item/amethyst_scythe.geo.json`, projeto em `blockbench/amethyst_scythe.bbmodel`).

**Como funciona no código**
- `AmethystScytheItem`: item GeckoLib (`GeoItem`) com dois controladores. O `idle` fica sempre em loop e o `action`
  toca as animações disparadas pelo servidor (`triggerAnim`).
- O Colosso segura a foice na **mão principal**. A camada `ScytheInHandLayer` (uma `BlockAndItemGeoLayer` do GeckoLib)
  desenha o item preso ao osso `scythe_socket`, girado 90° para a lâmina apontar para fora do corpo.
- A cada golpe, o Colosso dispara a animação correspondente da foice:

| Golpe do Colosso | Animação da foice |
|---|---|
| Surgir do chão | `emerge`: as peças voam até o lugar e a foice se monta sozinha |
| Parado / andando | `idle`: anéis girando, gema flutuando, estilhaços em órbita, a ponta da lâmina "respira" |
| Gancho Ascendente | `swing`: a lâmina recua e chicoteia |
| Redemoinho | `spin`: a lâmina se abre, os anéis disparam e os estilhaços se afastam |
| Investida | `charge`: os anéis sobem até a cabeça e a lâmina se estica como uma lança |
| Salto Esmagador | `slam`: os estilhaços se juntam e explodem na queda |
| Trilha de Espinhos | `cast`: a gema sobe girando, os anéis se separam e despencam no golpe |
| Rugido | `roar`: a foice ressoa a cada batida no peito e depois vibra inteira |
| Chamado dos Espíritos | `summon`: os estilhaços sobem como espíritos e voltam |
| Morte | `death`: a gema apaga, os anéis escorregam até o pomo e a lâmina pende |

- **Sons próprios:** corte, giro, zumbido, impacto, ressonância, montagem e quebra (`sounds/scythe_*.ogg`).
- **Efeitos:** a lâmina cintila sem parar; deixa rastro no Redemoinho e na Investida; a gema acumula energia na Trilha
  de Espinhos; e uma coluna de luz sobe no Chamado dos Espíritos.
- **Para o jogador:** cai do Colosso (**50% de chance**) e é uma arma de 12 de dano (velocidade 1,0) (reparo com Barra de Ametista Refinada),
  com o mesmo modelo e as mesmas animações. Atacar faz a lâmina chicotear. O **clique direito** usa a **Ceifa de Cristal**:
  um giro que causa 10 de dano em tudo num raio de 4 blocos e empurra, com recarga de 6 s. Segurá-la faz a lâmina cintilar e zumbir.

**Ajuste fino** (se no jogo a foice aparecer deslocada, girada ou do tamanho errado): mude `YAW`, `SCALE` e `OFFSET_*` em
`client/ScytheInHandLayer.java`. Para o jogador, mude as transformações `display` em `models/item/amethyst_scythe.json`
(mão, primeira pessoa, inventário, chão e moldura).

## 1c. Santuário do Geodo (estrutura)
![Mapa de um santuário](../santuario_mapa.png)

Estrutura **subterrânea** gerada com o mundo, no estilo de uma stronghold: **vários santuários espalhados pelo mapa**
(um a cada ~32 chunks, ou ~500 blocos, em qualquer bioma da superfície), entre **y −20 e −42**, nas camadas de ardósia.
Cada santuário é montado peça por peça pelo jogo (sistema jigsaw, o mesmo das vilas e cidades antigas), então todos são diferentes.
Tamanho médio: arena + **4 a 10 salas** (média 6), ligadas por corredores e encruzilhadas.

![Peças](../santuario_pecas.png)

| Peça | O que tem |
|---|---|
| **Arena** (centro, 25×14×25) | Cúpula de ladrilhos de ardósia, anel de calcita, pilares com braseiros, cristais gigantes nas paredes. O **Colosso adormecido**, ajoelhado com a foice, e o **Altar de Ametista** com estandartes |
| **Corredor** | Cristais nas paredes e no teto, piso alternando calcita e ladrilhos |
| **Encruzilhada** | Quatro pilares, braseiro e um **Espírito de Ametista** de guarda; abre três caminhos |
| **Cela** | Um **Guardião de Ametista preso** atrás de grades de ferro, baú e atril |
| **Arquivo** | Estantes, atril, 2 baús e 2 **Espíritos** |
| **Tesouraria** | Pedestal com o **baú rico** (sempre tem um Selo do Geodo), trono, estandartes, 2 baús e 3 **Espíritos** |
| **Jardim de Cristal** | Brotos e aglomerados de ametista, cristal gigante no centro, musgo e um **Guardião livre** |
| **Pequeno santuário** / **desmoronamento** | Finais de caminho (com baú / com entulho e cristal) |

**Os mobs do mod no santuário**
- **Colosso:** nasce **adormecido**. Fica ajoelhado como estátua, sem barra de chefe e invulnerável (o `/kill` ainda funciona).
  Quando um jogador chega a **11 blocos e à vista**, ele **acorda** (animação `awaken`): abre os olhos, ergue a cabeça,
  se apoia nos punhos e levanta rugindo, enquanto a foice se monta. Aí a luta começa normalmente.
- **Guardiões de Ametista:** nascem **sem dono e não se vinculam sozinhos**. Use um **Fragmento de Ametista** (ou um fragmento
  de ametista do jogo) para **libertar** o Guardião, que passa a ser seu. Isso dá a conquista **Libertação**.
- **Espíritos de Ametista:** guardam o arquivo, a tesouraria e as encruzilhadas.
- **Saque:** `loot_table/chests/geode_sanctuary.json` (fragmentos, barras, cristais, livros encantados e chance de Selo do Geodo)
  e `geode_sanctuary_treasury.json` (diamantes, maçãs, poção arcana e Selo do Geodo garantido).
- **Conquistas novas:** **Santuário do Geodo** (entrar num santuário) e **Libertação** (libertar um Guardião).

**Para achar:** `/locate structure amethystguardian:geode_sanctuary`. Ele só aparece em **chunks novos**: num mundo
já existente, explore áreas que você ainda não visitou.

**Arquivos (todos gerados por `tools/santuario/gerar.py`):** peças em `data/amethystguardian/structure/geode_sanctuary/*.nbt`,
pools em `worldgen/template_pool/geode_sanctuary/`, estrutura em `worldgen/structure/geode_sanctuary.json`,
espalhamento em `worldgen/structure_set/geode_sanctuary.json` (mude `spacing` e `separation` para mais ou menos santuários)
e biomas em `tags/worldgen/biome/has_geode_sanctuary.json`. As peças podem ser abertas e editadas no jogo com um
**Bloco de Estrutura** (nome `amethystguardian:geode_sanctuary/arena` etc.). `tools/santuario/simular.py` mostra um santuário montado.

## 2. Grimório de Ametista (livro-guia)
Abre com **clique direito no item** ou com a **tecla K**. Você **ganha o Grimório** ao pegar o primeiro fragmento de ametista
(recompensa da conquista inicial). Também dá para fabricar: fragmento de ametista em cima de um livro.

- **10 capítulos:** Começando, O Guardião, Armaduras, Armas e Ferramentas, Magia, Defesa e Acessórios, Consumíveis, Estruturas, Colosso de Ametista e **Receitas**.
- **58 receitas** desenhadas em grade 3x3 com os **ícones reais** dos itens (do mod e do Minecraft) e a lista de ingredientes no idioma do jogo.
- Índice clicável, botões de folhear com **som de página**, brilhos subindo pela lombada e faíscas ao virar a página.
- O livro lembra a última página aberta.
- O botão **Conquistas** abre a árvore do mod.

## 3. Conquistas (aba "Ametista")
21 conquistas que funcionam como roteiro, abertas pela **tecla J**, pelo botão do Grimório ou pela tela normal de conquistas (L):

Ametista Arcana → Saber é Poder · Essência Pura → **Laço de Cristal** (Guardião) · Forja Arcana → Ferramentas Cristalinas / Mira de Cristal / Muralha Violeta ·
Coração da Magia → Arcanista / Bem Equipado → **Joias Completas** / **Imortal Cristalino** / Fruto Violeta / Santuário → Majestade · Selo Proibido → **O Despertar** → **Quebrador de Cristais** → **Coração Pulsante** · **Realeza** (Regalia completa)

## Testar rápido
```
/summon amethystguardian:amethyst_colossus
/give @s amethystguardian:geode_seal
/give @s amethystguardian:amethyst_altar
/give @s amethystguardian:amethyst_grimoire
/give @s amethystguardian:amethyst_heart
```
Com `/summon` ele também sai do chão. Teclas novas: **K** abre o Grimório e **J** abre as Conquistas (configuráveis em Controles).

## Compilar
```powershell
./gradlew build
```

## Editar no Blockbench
`blockbench/amethyst_colossus.bbmodel` (formato *Bedrock Entity / GeckoLib*) traz o modelo (21 ossos), a textura e as 13 animações.
Depois de editar, use **File → Export → Export Bedrock Geometry** e **Export Animations** e salve em
`assets/amethystguardian/geckolib/models|animations/entity/`.
Para regenerar tudo por código: `tools/colosso/` (`model.py` = cubos e pintura, `anim.py` = animações, `export.py` = saída, `render.py` = prévia).

## Arquivos
**Java novo:** `boss/AmethystColossusEntity.java` (IA em fases), `boss/ColossusBoss.java` (registro, ritual, coração, conquistas por código),
`client/AmethystColossusModel.java`, `client/AmethystColossusRenderer.java`, `client/GrimoireScreen.java`, `client/GrimoireData.java` (gerado por `tools/grimorio/gerar.py`),
`client/PngIcons.java` (lê os ícones PNG), `client/AdvancementShortcut.java`.
**Alterado:** `AmethystSounds` (+8 sons do Colosso), `WardenAmethystItems` (selo, coração, grimório), `WardenAmethystBlocks` (ritual no altar),
`AccessorySlots` e trono (conquistas), `AmethystBoltEntity` (projéteis do chefe), `AmethystGuardianClient` (renderer e teclas K/J), `AmethystGuardianFabric`.
**Recursos:** modelo, animação, textura e glowmask do Colosso; 13 `.ogg`; 21 conquistas; loot do chefe e do Grimório; 2 receitas; 3 ícones; idiomas.
