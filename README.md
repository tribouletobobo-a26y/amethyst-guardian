<p align="center">
  <img src="docs/img/banner.png" alt="Amethyst Guardian — mod Fabric para Minecraft 26.3" width="100%">
</p>

<p align="center">
  <b>oBobo_kk — Amethyst Guardian</b><br>
  Um companheiro mágico de cristal, um chefe com foice, santuários subterrâneos e mais de 60 itens de ametista.
</p>

<p align="center">
  <img alt="Minecraft" src="https://img.shields.io/badge/Minecraft-26.3-7b4fbf">
  <img alt="Fabric" src="https://img.shields.io/badge/Fabric_Loader-0.20.1%2B-dbb7ff">
  <img alt="GeckoLib" src="https://img.shields.io/badge/GeckoLib-5.5.7%2B-9f6be0">
  <img alt="Java" src="https://img.shields.io/badge/Java-25-5a3d94">
  <img alt="Versão" src="https://img.shields.io/badge/vers%C3%A3o-1.7.0--alpha-c7a5f0">
</p>

<p align="center">
  🌐 <a href="https://tribouletobobo-a26y.github.io/amethyst-guardian/"><b>Site do mod</b></a> ·
  <a href="https://github.com/tribouletobobo-a26y/amethyst-guardian/releases">Downloads</a> ·
  <a href="#-instalação">Instalação</a> ·
  <a href="#-tutorial-primeiros-passos">Tutorial</a> ·
  <a href="#-o-que-tem-no-mod">O que tem no mod</a> ·
  <a href="#-teclas-e-comandos">Teclas</a> ·
  <a href="CHANGELOG.md">Versões</a> ·
  <a href="#-perguntas-frequentes">FAQ</a>
</p>

---

## ✨ Destaques

| | |
|---|---|
| 🐉 **Guardião de Ametista** | Companheiro dragão de cristal que voa, luta ao seu lado, sobe até o nível 50, aprende 7 habilidades e carrega uma mochila. |
| 🗿 **Colosso de Ametista** | Chefe em 3 fases, com rosto expressivo, 16 animações e 5 golpes diferentes, e que **mora num santuário** subterrâneo. |
| 🌙 **Foice de Ametista** | A arma do Colosso: item 3D animado (anéis que giram, gema flutuante, estilhaços em órbita) que cai para o jogador. |
| 🏛️ **Santuário do Geodo** | Estrutura gerada no mundo, montada de um jeito diferente a cada vez, com arena, salas, baús e Guardiões presos para libertar. |
| ⚔️ **+60 itens** | 4 conjuntos de armadura, espadas, arco, besta, cajados, escudo, totem, comida, materiais e blocos decorativos. |
| 💍 **Slots de acessórios** | Anel, bracelete e amuleto em slots próprios, com posição configurável para não brigar com outros mods. |
| 📖 **Grimório + conquistas** | Livro-guia no jogo (com receitas) e uma aba de conquistas "Ametista". |

---

## ⬇️ Downloads

Baixe o `.jar` em **[Releases](https://github.com/tribouletobobo-a26y/amethyst-guardian/releases)**, ou na aba
**[Downloads do site](https://tribouletobobo-a26y.github.io/amethyst-guardian/#downloads)**, que lista todas as versões compiladas.
Cada versão é compilada e publicada automaticamente pelo GitHub Actions.

---

## 📦 Instalação

1. Instale o **[Fabric Loader](https://fabricmc.net/use/)** para **Minecraft 26.3** (Loader 0.20.1 ou mais novo).
2. Coloque na pasta `mods`:
   - **Fabric API** para 26.3;
   - **GeckoLib** 5.5.7 ou mais novo (versão Fabric para 26.3);
   - o **.jar deste mod**.
3. Use **Java 25**. O launcher oficial já instala.
4. Abra o jogo com o perfil do Fabric.

> **Compilar a partir do código:** com o JDK 25 instalado, rode na pasta do projeto, no PowerShell:
> ```powershell
> ./gradlew build
> ```
> O .jar sai em `build/libs/`.

---

## 🧭 Tutorial: primeiros passos

### 1. Invoque o seu Guardião
1. Fabrique a **Essência de Cristal** na bancada:
   ```
   Q A Q      Q = quartzo do Nether
   A B A      A = fragmento de ametista
   Q A Q      B = bloco de ametista
   ```
2. Monte o **altar de invocação** no chão (tudo no mesmo nível):
   ```
   Q  A  Q      Q = bloco de quartzo (cantos)
   A  ⬢  A      A = bloco de ametista (lados)
   Q  A  Q      ⬢ = ametista-brotante (centro)
   ```
3. Coloque a **Essência de Cristal em cima da ametista-brotante**.
4. Com um **fragmento de ametista** na mão, dê **clique direito na Essência**. Vem uma cerimônia de uns 3,5 s e o **Guardião nasce vinculado a você**.

<p align="center"><img src="docs/img/guardiao.gif" alt="Guardião de Ametista voando e usando habilidades" width="360"></p>

### 2. Cuide dele e evolua
- **U** abre o menu do Guardião: atributos, modo da IA, habilidades, mochila, teclas e opções.
- Ele ganha XP com o que derrota, com o que você derrota perto dele, com a ametista minerada por perto e com **fragmentos de ametista** que você dá a ele (clique direito, +12 XP e cura).
- A cada nível: **+1 ponto de habilidade**, mais vida, ataque, armadura e velocidade. A mochila cresce até **9 espaços**.

### 3. Faça o Grimório
Um **livro + um fragmento de ametista** dão o **Grimório de Ametista** (tecla **K**). Ele explica tudo e mostra todas as receitas.
Você também ganha um na primeira conquista.

### 4. Equipe-se
Monte uma armadura (Ametista, Prismática, Abissal ou Régia), fabrique a **Barra de Ametista Refinada** e o **Cristal Arcano**
e faça armas, cajados e acessórios. As receitas completas estão no Grimório e nos guias abaixo.

### 5. Encontre um Santuário do Geodo
Explore as **profundezas (y −20 a −42)**: há **vários santuários espalhados pelo mundo**. Lá dentro:
- liberte **Guardiões presos** com um fragmento de ametista;
- saqueie os baús (a tesouraria sempre tem um **Selo do Geodo**);
- desperte o **Colosso** que dorme na arena.

> Dica: `/locate structure amethystguardian:geode_sanctuary`

### 6. Derrote o Colosso
<p align="center"><img src="docs/img/colosso.gif" alt="Colosso de Ametista com a Foice" width="360"></p>

- **Fase 1:** Gancho Ascendente, Redemoinho da Foice (depois ele fica **tonto**) e Trilha de Espinhos (**fique de lado**).
- **Fase 2 (50%):** bate no peito, ruge e libera a Investida (se bater numa parede, fica **atordoado**), o Salto Esmagador e os Espíritos.
- **Fase 3 (20%):** fúria — mais rápido, três trilhas em leque e onda dupla no salto.
- **Recompensas:** Coração de Ametista (+2 corações permanentes), barras, cristais, blocos e 50% de chance da **Foice de Ametista**.
- Para lutar de novo, leve um **Selo do Geodo** ao **Altar de Ametista** da arena (ou a qualquer altar seu).

---

## 📚 O que tem no mod

<p align="center"><img src="docs/img/itens.png" alt="Todos os itens do mod" width="100%"></p>

### 🐉 Guardião de Ametista (companheiro)
- **Forma alada:** voa, orbita o alvo, recua quando está ferido e volta para você.
- **IA por ameaça:** prioriza quem ataca você, creepers, atiradores e chefes. Tem três modos: **Agressivo**, **Defensivo** e **Ficar**.
- **7 habilidades** com ranks de 1 a 5:

  | Habilidade | Nível | O que faz |
  |---|---|---|
  | Nova de Cristal | 2 | Onda em volta: dano e empurrão |
  | Escudo de Ametista | 2 | Bolha que bloqueia golpes |
  | Rajada Prismática | 4 | 3 a 5 projéteis teleguiados |
  | Investida Cristalina | 6 | Avança pela mira ferindo quem atravessa |
  | Bênção de Ametista | 8 | Cura você e ele, dá Regeneração e limpa efeitos |
  | Aura Prismática | 11 | Força, Velocidade e Resistência |
  | Tempestade de Cristais | 14 | Chuva de estilhaços no alvo |

- **Uso automático opcional:** cura quando alguém está ferido, escudo sob ameaça, aura contra grupos.
- **Outros recursos:** mochila de até 9 espaços, nível máximo 50, posição salva (o menu mostra onde ele está) e menu completo no estilo do jogo.

### 🗿 Colosso de Ametista (chefe)
- Guardião de ardósia e ametista com chifres de calcita, **400 de vida**, 3 fases e barra de chefe.
- **Rosto expressivo:** sobrancelhas, olhos e mandíbula animados, com 12 expressões (calmo, bravo, grito, dor, tonto, morto...).
- **16 animações** com peso, inércia e física de mola: despertar, emergir, ataques, rugido, morte e outras.
- Detalhes completos em [README_COLOSSO_E_GRIMORIO.md](README_COLOSSO_E_GRIMORIO.md).

<p align="center"><img src="docs/colosso_expressoes.png" alt="Expressões faciais do Colosso" width="100%"></p>

### 🌙 Foice de Ametista
<p align="center"><img src="docs/img/foice.gif" alt="Animações da Foice de Ametista" width="300"></p>

- Item 3D com **10 animações** próprias e **7 sons**: corte, giro, zumbido, impacto, ressonância, montagem e quebra.
- **Para o jogador:** 7 de dano. O **clique direito** usa a **Ceifa de Cristal**, um giro que fere tudo num raio de 4 blocos (recarga de 6 s).

### 🏛️ Santuário do Geodo
<p align="center"><img src="docs/santuario_mapa.png" alt="Mapa de um Santuário do Geodo" width="520"></p>

- **Estrutura subterrânea**, um santuário a cada ~500 blocos, montada de um jeito diferente a cada vez.
- **Peças:**
  - **Arena** com o Colosso adormecido;
  - **Corredores** e **encruzilhadas**;
  - **Cela** com um Guardião preso;
  - **Arquivo** e **Tesouraria**;
  - **Jardim de Cristal**;
  - **Finais de caminho:** pequeno santuário ou desmoronamento.
- **Espíritos de Ametista** de guarda e **saque próprio** nos baús.

### ⚔️ Equipamentos
| Conjunto | Bônus com o conjunto completo |
|---|---|
| Armadura de Ametista | Resistência I |
| Armadura Prismática | Velocidade I |
| Armadura Abissal | Força I |
| **Regalia de Ametista** (coroa com leque de cristais, manto, asas de cristal, capa) | Regeneração + Resistência |

- **Espadas:** Lâmina de Ametista, Sabre Prismático (Fraqueza), Montante Abissal (Wither), Katana de Cristal (Veneno), Cimitarra de Geodo (rouba vida) e Gume Estelar (Força).
- **Conjunto Warden de Ametista (27 itens):**
  - espada e ferramentas, arco, besta e flechas;
  - Cajado Arcano, Orbe, Varinha e Livro (magias no clique direito);
  - Escudo (devolve dano), Totem, Maçã, Poção Arcana e Fragmento;
  - blocos: Altar, Pilar, Braseiro, Estandarte e Trono (dá para sentar).
- **Cetro e Varinha Régios:** disparam projéteis de ametista.
- **As armaduras têm peças 3D:** chifres, ombreiras, asas de cristal, capas que balançam.

<p align="center">
  <img src="docs/regalia_preview.png" alt="Regalia de Ametista" width="49%">
  <img src="docs/warden_ametista_preview.png" alt="Conjunto Warden de Ametista" width="49%">
</p>

### 💍 Acessórios
**Anel** (Pressa I), **Bracelete** (Força I) e **Amuleto** (Resistência I + Absorção) ficam em **slots próprios** ao lado do inventário.
A posição dos slots é configurável (direita, esquerda, acima, abaixo ou livre), para não sobrepor outros mods.

<p align="center"><img src="docs/slots_acessorios_posicoes.png" alt="Posições dos slots de acessórios" width="70%"></p>

---

## ⌨️ Teclas e comandos

Todas as teclas podem ser trocadas em **Opções → Controles → Amethyst Guardian** ou no menu do Guardião, na aba Teclas.

| Tecla | Ação | Tecla | Ação |
|---|---|---|---|
| **U** | Menu do Guardião | **Z** | Nova de Cristal |
| **I** | Mochila do Guardião | **X** | Rajada Prismática |
| **H** | Modo da IA (Agressivo / Defensivo / Ficar) | **C** | Investida Cristalina |
| **K** | Grimório de Ametista | **V** | Bênção de Ametista |
| **J** | Conquistas de Ametista | **B** | Tempestade de Cristais |
| | | **R** | Escudo de Ametista |
| | | **G** | Aura Prismática |

**Comandos de operador** (`/amethystguardian` ou `/ag`):
- **Consulta:** `info`, `list`.
- **Guardião:** `summon`, `remove`, `tp`, `heal`, `cooldown`, `maxout`, `invulnerable`, `rename`.
- **Progresso:** `level`, `xp set|add`, `skill set|max|reset|cast`.
- **Comportamento:** `mode aggressive|defensive|stay`, `auto skills|buffs`.
- **Mochila:** `backpack clear`.

`/ag help` mostra tudo no jogo.

---

## 🗂️ Versões

O histórico completo está em **[CHANGELOG.md](CHANGELOG.md)**. Resumo das últimas:

| Versão | Novidade |
|---|---|
| **1.7.0-alpha** | Santuário do Geodo (estrutura), Colosso adormecido, Guardiões presos para libertar |
| 1.6.0-alpha | Foice de Ametista como item independente, com animações, sons e Ceifa de Cristal |
| 1.5.0-alpha | Rosto expressivo do Colosso e textura no estilo vanilla |
| 1.4.0-alpha | Ataques novos do Colosso (Gancho, Redemoinho, Investida, Salto, Espinhos) |
| 0.8.0-alpha | Colosso de Ametista, Grimório e conquistas |
| 0.7.0-alpha | Slots de acessórios |
| 0.6.0-alpha | Conjunto Warden de Ametista (27 itens) |
| 0.5.0-alpha | Regalia de Ametista |

> ⚠️ **Alpha:** algumas partes ainda precisam de teste no jogo. Se encontrar um erro, [abra uma *issue*](https://github.com/tribouletobobo-a26y/amethyst-guardian/issues/new/choose) com o `latest.log`.

---

## ❓ Perguntas frequentes

**Não acho o Santuário do Geodo.**
Ele só aparece em **chunks novos**. Num mundo antigo, explore áreas que você ainda não visitou, ou use `/locate structure amethystguardian:geode_sanctuary`.

**Meu Guardião sumiu.**
Aperte **U**: se ele estiver longe, o chat mostra a última posição conhecida.

**O Colosso não leva dano.**
Ele fica invulnerável enquanto dorme, acorda, sai do chão e ruge. Espere a animação terminar.

**Os slots de acessórios ficam em cima de outro mod.**
Vá em `ESC` → **Amethyst Guardian** → **Slots de acessórios...** e escolha outra posição.

**Posso usar num modpack?**
Pode, desde que seja gratuito e com os créditos (veja a [licença](LICENSE.txt)).

---

## 📖 Documentação detalhada

- [Colosso, Foice, Santuário, Grimório e conquistas](README_COLOSSO_E_GRIMORIO.md)
- [Conjunto Warden de Ametista: itens e receitas](README_WARDEN_AMETISTA.md)
- [Regalia de Ametista: itens e receitas](README_REGALIA_AMETISTA.md)
- [Slots de acessórios](README_SLOTS_ACESSORIOS.md)
- [Habilidades e XP do Guardião](README_HABILIDADES_XP.md) · [IA, VFX e menu](README_IA_VFX_MENU.md)
- [Ritual de invocação](RITUAL_DE_INVOCACAO.md)
- [Histórico de desenvolvimento](HISTORICO_DE_DESENVOLVIMENTO.md)

**Para quem quer mexer nos modelos:** os projetos do Blockbench ficam em `blockbench/`. Os geradores de modelo, animações, sons
e estrutura (Python) ficam em `tools/`: `colosso/`, `foice/`, `santuario/`, `modelo_v3/` e `grimorio/`.

---

## 📜 Licença e créditos

**Mod:** oBobo_kk · **Criador:** Triboulet o Bobo · © 2026, todos os direitos reservados.

- **Pode:** usar de graça, compartilhar o link oficial, gravar vídeos e lives (com crédito) e incluir em modpacks gratuitos.
- **Não pode:** redistribuir em outro site, vender, reutilizar código ou arte em outro projeto sem autorização, ou remover os créditos.

Leia a [licença completa](LICENSE.txt).

Feito com [Fabric](https://fabricmc.net/) e [GeckoLib](https://github.com/bernie-g/geckolib).
