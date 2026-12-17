# Histórico de versões — oBobo_kk (Amethyst Guardian)

Todas as versões são para **Minecraft 26.3 · Fabric · GeckoLib 5.5.7+ · Java 25**.
O mod ainda está em **alpha**: as versões marcadas assim ainda precisam ser testadas no jogo.

---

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
- **A foice cai do Colosso (50%):** 7 de dano, e o clique direito usa a **Ceifa de Cristal**.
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

Detalhes em [HISTORICO_DE_DESENVOLVIMENTO.md](HISTORICO_DE_DESENVOLVIMENTO.md) e nos arquivos `README_*.md`.
