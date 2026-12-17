# Amethyst Guardian — Fabric 26.3

## Base técnica preparada
- Minecraft Java 26.3
- Fabric Loader 0.20.1
- Fabric Loom 1.19-SNAPSHOT
- Gradle 9.6.0
- Java toolchain 25
- Fabric API 0.166.0+26.3
- GeckoLib Fabric 5.5.7 (Curse Maven file 8945630)

## O que foi migrado nesta etapa
- Estrutura limpa exclusivamente Fabric (não inclui Forge na build).
- `fabric.mod.json` atualizado para Minecraft 26.3 e Java 25.
- Modelo V5 terrestre e alado em formato GeckoLib/Bedrock geometry.
- Animações existentes e texturas.
- Projetos `.bbmodel` editáveis.
- Código antigo preservado em `legacy_1.20.1_forge_source/` para consulta, fora do source set compilado.

## O que ainda NÃO está concluído
Esta é a fundação de migração, não um mod pronto para jogar.
A entidade e os sistemas antigos ainda usam APIs de Minecraft 1.20.1 e GeckoLib 4, por isso não foram copiados para `src/main/java` como se fossem compatíveis.
É necessário portar para as APIs 26.3 e GeckoLib 5, implementar registros, entidade, IA, habilidades, ritual, cristal, slot, progressão e interface, e então compilar/testar.

## Próximas etapas técnicas
1. Portar a entidade para as APIs 26.3 + GeckoLib 5 e registrar renderizador/modelo.
2. Reintroduzir comportamento terrestre/voador, alternância e partículas.
3. Implementar combate e habilidades com cooldowns.
4. Implementar vínculo e armazenamento persistente.
5. Ritual e Cristal da Alma.
6. Ressurreição com 120 segundos.
7. Encantamentos e evolução.
8. Interface e testes de mundo/servidor.

## Build
O projeto inclui `gradle/wrapper/gradle-wrapper.properties`, mas não inclui scripts/binário do Gradle Wrapper.
Use Gradle 9.6.0 com JDK 25, ou gere o wrapper no IntelliJ/terminal após instalar Gradle 9.6.0.

## Etapa 03 — primeira entidade registrada

A entidade foi registrada com o ID `amethystguardian:amethyst_guardian`.
Após compilar e iniciar o jogo com o mod, teste com:

`/summon amethystguardian:amethyst_guardian`

A entidade tem atributos e movimento aleatório provisórios, além de renderer GeckoLib 5. O vínculo com o jogador, voo e combate ainda serão adicionados nas próximas etapas. Consulte `design/ETAPA_03_ENTIDADE_BASE.md`.

## Etapa 04 — vínculo e formas

O vínculo inicial é feito com um Fragmento de Ametista: clique direito no Guardião.
Depois, o dono pode clicar com o botão direito para alternar entre terrestre e alado.
A forma alada desliga a gravidade e usa navegação aérea. Veja `design/ETAPA_04_VINCULO_E_FORMAS.md`.

## Etapa 05 — modelos alternados pelo estado da entidade

O renderer GeckoLib 5 agora escolhe entre os arquivos de modelo terrestre e alado usando um DataTicket do RenderState. A textura V5 é compartilhada. Consulte `design/ETAPA_05_RENDERIZACAO_DINAMICA.md`.

## Etapa 06 — animação de voo

O controlador GeckoLib alterna entre `misc.idle`, `move.walk` e `move.fly`. Na forma alada, a animação de voo permanece em loop para animar o bater das asas durante o pairar. Consulte `design/ETAPA_06_ANIMACAO_DE_VOO.md`.

## Etapa 07 — combate básico

Após vinculado, o Guardião passa a usar ataque corpo a corpo e metas de alvo para reagir a monstros hostis, proteger o dono de agressores e auxiliar quando o dono ataca. O dano inicial é 4. Consulte `design/ETAPA_07_COMBATE_CORPO_A_CORPO.md`.

## Etapa 08 — projétil de ametista

A entidade `amethystguardian:amethyst_bolt` é disparada automaticamente pelo Guardião contra o alvo selecionado, com dano de 7, recarga de 40 ticks, rastro de partículas e som de ametista. O visual ainda usa o fragmento vanilla como placeholder. Consulte `design/ETAPA_08_PROJETIL_AMETISTA.md`.


## Etapa — Regalia de Ametista (v0.5.0-alpha)

Novo conjunto com coroa de cristais, manto com asas de cristal, Cetro e Varinha Régios e 4 materiais de fabricação. Receitas, atributos e comandos em `README_REGALIA_AMETISTA.md`.


## Etapa — Warden Cosmetics: Conjunto de Ametista (v0.6.0-alpha)

27 itens (armas, ferramentas, besta, flecha, cajado, orbe, varinha, livro, escudo 3D, totem, amuleto, anel, bracelete, consumíveis, materiais e 5 blocos 3D) com VFX/SFX e receitas. Veja `README_WARDEN_AMETISTA.md`.


## Etapa — Slots de Acessórios (v0.7.0-alpha)

Três slots próprios (anel, bracelete, amuleto) ao lado do inventário, com posição configurável em ESC → Amethyst Guardian → Slots de acessórios. Veja `README_SLOTS_ACESSORIOS.md`.


## Etapa — Colosso de Ametista, Grimório e Conquistas (v0.8.0-alpha)

Chefe em 3 fases (GeckoLib, 11 animações, VFX/SFX), invocado no Altar com o Selo do Geodo; livro-guia Grimório (tecla K) com 58 receitas; 21 conquistas na aba Ametista (tecla J). Veja `README_COLOSSO_E_GRIMORIO.md`.


## Etapa — Animações orgânicas do Colosso (v0.9.0-alpha)

Esqueleto com 26 ossos e 13 animações geradas por motor procedural (antecipação, curvas de aceleração, molas nas partes soltas, passada com troca de peso, respiração e tremores). Vídeo: `docs/colosso_ametista_animacoes.mp4`.


## Etapa — Colosso medonho (v1.0.0-alpha)

Modelo novo de predador (crânio com presas, costelas abertas, garras articuladas, assimetria), animações de terror (encarar, cabeça que tomba e estala, corrida de quatro, espasmos) e clima de medo (guincho, batimento, névoa, Escuridão, sussurros). Veja `README_COLOSSO_E_GRIMORIO.md`.


## Etapa — Colosso de Ametista, chefe no padrão vanilla (v1.1.0-alpha)

O chefe virou um mob próprio: um golem de geodo (basalto liso, calcita e ametista) com cubos simples, textura 1:1 e animações no jeito do jogo. Saíram os efeitos de terror; entraram sons e partículas do próprio Minecraft. O selo agora é o Selo do Geodo (sem fragmento de eco). Veja `README_COLOSSO_E_GRIMORIO.md`.


## Etapa — Colosso redesenhado, guardião de ametista com cajado (v1.2.0-alpha)

Modelo novo inspirado em um guardião blindado: ombros e punhos em blocos sobrepostos, elmo com olhos em V e chifres de calcita, textura estilizada em degradê e um Cajado de Ametista. São 13 animações com peso e inércia (molas nos ombros, cristais e cajado), golpes de cajado e morte de joelhos. Veja `README_COLOSSO_E_GRIMORIO.md`.


## Etapa — Colosso com proporções de guardião (v1.3.0-alpha)

O Colosso ficou baixo e largo: cabeça projetada com focinho, chifres enormes de calcita, braços gigantes com punhos quase no chão, pulseiras de cristal e a Foice de Ametista. A textura ganhou camuflagem em faixas e contorno claro nas arestas. As animações foram reajustadas ao novo corpo. Veja `README_COLOSSO_E_GRIMORIO.md`.


## Etapa — Colosso de geodo com ataques novos (v1.4.0-alpha)

Nova cor: rocha de geodo com contorno e cristais de ametista e chifres de calcita. Combate refeito: Gancho Ascendente, Redemoinho da Foice, Trilha de Espinhos, Investida (fica atordoado se bater em parede), Salto Esmagador, rugido batendo no peito e Chamado dos Espíritos socando o chão. As 14 animações foram refeitas. Veja `README_COLOSSO_E_GRIMORIO.md`.


## Etapa — Foice consertada, rosto expressivo e textura vanilla (v1.5.0-alpha)

A foice foi reposicionada, com a pega no centro do punho e reta no mundo, e ganhou anéis, gema e lâmina animados. O Colosso ganhou sobrancelhas, olhos e mandíbula animáveis, com 12 expressões misturadas em todas as animações. A textura foi refeita no estilo vanilla: ardósia, ladrilhos, calcita e bloco de ametista. Veja `README_COLOSSO_E_GRIMORIO.md`.


## Etapa — Foice de Ametista independente (v1.6.0-alpha)

A foice saiu do modelo do Colosso e virou um item GeckoLib próprio, grande (~3,5 blocos), com 10 animações (montagem, parado, golpe, giro, investida, salto, espinhos, ressonância, espíritos e morte), 7 sons e efeitos. O Colosso a segura pelo código, preso ao osso `scythe_socket`, e dispara as animações dela a cada golpe. Ela cai do Colosso (50%), e o jogador pode usá-la, com a Ceifa de Cristal no clique direito. Veja `README_COLOSSO_E_GRIMORIO.md`, seção 1b.


## Etapa — Santuário do Geodo (v1.7.0-alpha)

Estrutura subterrânea gerada com o mundo, com vários santuários espalhados pelo mapa. Uma arena central guarda o Colosso adormecido, que acorda quando você chega perto, e o altar para invocá-lo de novo. Há 4 a 10 salas (cela com Guardião preso, arquivo, tesouraria, jardim de cristal), corredores, encruzilhadas, Espíritos de Ametista de guarda, baús com saque próprio e duas conquistas novas. Veja `README_COLOSSO_E_GRIMORIO.md`, seção 1c.
