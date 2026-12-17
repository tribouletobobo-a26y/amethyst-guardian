# Amethyst Guardian v23 — IA, VFX, Buffs e Menu

## Teclas (todas configuráveis no menu > aba "Teclas" ou em Controles)
| Tecla | Habilidade | Tipo |
|---|---|---|
| Z | Nova de Cristal (Nv2) | Ofensiva |
| X | Rajada Prismática (Nv4) | Ofensiva |
| C | Investida Cristalina (Nv6) | Ofensiva |
| V | Bênção de Ametista (Nv8) | Suporte |
| B | Tempestade de Cristais (Nv14) | Ofensiva |
| R | Escudo de Ametista (Nv2) | Suporte — bolha que bloqueia golpes |
| G | Aura Prismática (Nv11) | Suporte — Força/Velocidade/Resistência |
| H | Alterar modo da IA (Agressivo → Defensivo → Ficar) | |
| U | Abrir menu | |
| I | Abrir mochila | |

## IA nova
- Escolhe alvos por ameaça (quem ataca você/ele, creepers, atiradores, chefes, feridos), com histerese e checagem de linha de visão.
- Orbita o alvo à distância ideal por tipo de mob, mantém altura, recua para você com vida baixa.
- Mordida com preparação; skills com mira preditiva (Rajada teleguiada, Investida que ajusta a rota, Tempestade que persegue o alvo).
- Modo automático (liga/desliga no menu): usa Bênção quando você/ele está ferido, Escudo sob ameaça, Aura contra grupos/chefes, Nova com inimigos colados, etc.
- Mesmo com "auto" ligado, você pode usar qualquer habilidade na tecla manualmente.

## VFX / animações
- Novos efeitos: anéis, ondas de choque, espirais, colunas, feixes, runas; partículas animadas (brilho, flare, estilhaço, glow, runa).
- Novas animações: `skill_shield`, `skill_aura`; Nova agora gira. Modelo/animações reexportados (`blockbench/crystal_dragon_v3.bbmodel`).
- Intensidade dos efeitos: Opções > VFX Baixo/Médio/Alto.

## Menu (estilo vanilla)
Abas: Companheiro (prévia 3D, vida/XP, renomear, modo da IA, auto-skills/auto-buffs) · Habilidades (selecionar, rank, "+", tecla, detalhes, redefinir) · Mochila · Teclas (todas, com aviso de tecla repetida e "Restaurar padrão") · Opções.

## Não foi compilado aqui — pontos que podem precisar de ajuste
Se o build acusar erro, os suspeitos são: `MobEffects.STRENGTH/SPEED/RESISTANCE`, constantes `EntityType.SKELETON/STRAY/BLAZE/GHAST/WITCH/PILLAGER`, `getLastHurtMob()/getLastHurtByMob()`, `KeyMapping.getDefaultKey()`, `Button.Builder.bounds`, `Level.getEntity(int)`. Mande o log e eu corrijo.

---
# Atualização v24

## Comandos de operador (`/amethystguardian` ou `/ag`, permissão de operador)
`info [jogador]` · `list` · `summon|remove|tp|heal|cooldown|maxout <jogador>` · `level <jogador> <1-50>` · `xp set|add <jogador> <n>` ·
`skill set <jogador> <1-7> <0-5>` · `skill max|reset <jogador>` · `skill cast <jogador> <1-7>` · `mode <jogador> aggressive|defensive|stay` ·
`auto skills|buffs <jogador> <true|false>` · `rename <jogador> <nome>` · `backpack clear <jogador>` · `invulnerable <jogador> <true|false>`.
`/ag help` lista tudo no jogo.

## Escudo
- Novo modelo: casca geodésica facetada (duas camadas girando em sentidos opostos) + 6 cristais em órbita, textura `amethyst_shield_facets.png`.
- Só aparece em 3ª pessoa. Em 1ª pessoa o jogador vê o indicador na HUD (slot ao lado esquerdo da hotbar com ícone, golpes restantes e barra de tempo).

## Ícones das habilidades
Ícones pixel-art 14x14 (PNGs em `textures/gui/skill/` e a mesma arte desenhada por código em `GuardianIcons`), usados na HUD e no menu. Gerador: `tools/modelo_v3/icons.py`.

## Mochila do Guardião
Redesenhada no padrão do inventário vanilla (painel chanfrado, slots 18x18, cadeados nos bloqueados). O inventário padrão do jogador agora tem o botão **Mochila do Guardião** (canto superior direito); a tecla I continua funcionando.

Pontos novos a verificar no build: reflexão de permissão em `GuardianCommands.isOp`, `CommandRegistrationCallback` (fabric command v2), `EntitySelector` (pacote `...arguments.selector`), `ServerPlayer.level()` com cast.

---
# Atualização v25
- **Escudo**: a esfera estava centrada na barriga porque as camadas de render partem de 1,501 bloco acima dos pés com o eixo Y invertido. Agora é centrada no meio do corpo e maior (cobre dos pés à cabeça, com folga nos braços).
- **Ícones**: 11 ícones 16x16 texturizados (sombreamento 3D, facetas, ruído, brilho): 7 habilidades + Guardião, mochila, teclas e opções (`textures/gui/skill|icon`, `GuardianIcons`). Gerador: `tools/modelo_v3/icons.py`.
- **Atalho da mochila**: botão 22x22 com ícone de mochila colado no canto inferior esquerdo do inventário do jogador (acompanha o livro de receitas), com dica ao passar o mouse.
- **Menus**: abas com ícones e aba ativa "aberta" para o quadro interno; página Guardião maior e com cartões de atributos; Poderes com ícones, pips de rank e detalhes com ícone ampliado; Teclas com ícones e texto que quebra linha; Opções com seções; Mochila com marcadores de expansão.
- Riscos de compilação: `PetBagButton` (construtor protegido de `Button` e `DEFAULT_NARRATION`). `PetBagButton` implementa `extractContents`.

## v26 – Bloco de invocação, armaduras, espadas e arco
- **Bloco Essência de Cristal**: novo modelo/textura animada, luz, partículas contínuas (brilhos, orbes orbitando, runa) e coluna de luz quando o altar está completo. Clique com Fragmento de Ametista inicia uma **cerimônia de ~3,5 s** (espirais convergentes, runas, sons crescentes) que termina em explosão e no nascimento do Guardião (`block/SummonCeremony`).
- **3 armaduras**: Ametista (Resistência I), Prismática (Velocidade I), Abissal (Força I) — bônus com conjunto completo + partículas. Receitas em `data/.../recipe`.
- **6 espadas**: Lâmina de Ametista, Sabre Prismático (Fraqueza), Montante Abissal (Wither), Katana de Cristal (Veneno), Cimitarra de Geodo (rouba vida), Gume Estelar (Força).
- **Arco de Ametista**: +1,5 dano, rastro de partículas e impacto de estilhaços. Aba criativa "Amethyst Guardian".
- **Photon**: não foi possível incluir (sem rede / compatibilidade 26.3 desconhecida); o sistema próprio de partículas foi usado.
- Riscos de compilação: `Item.Properties.sword/humanoidArmor`, construtores `ToolMaterial`/`ArmorMaterial`, `EquipmentAssets.ROOT_ID`, `ArmorType`, `FabricItemGroup`, `ServerLivingEntityEvents.AFTER_DAMAGE`, `ServerEntityEvents.ENTITY_LOAD`, `AbstractArrow.setBaseDamage`, `BowItem::new`, `lightLevel`, `Block.animateTick`.

## v26.1
- Corrigidos erros de build: aba criativa agora usa `CreativeModeTab.builder()` e a flecha usa `setBaseDamage(3.5)` (sem `getBaseDamage`).
- **Mochila do Guardião** refeita: faixa de título em ametista, prévia com degradê/chão, moldura roxa nos slots do pet, etiquetas "Nv." e "x/9" dentro da prévia; botão "Menu" removido; botão **"< Inventário"** abaixo do painel (fecha a mochila e reabre o inventário do jogador).
- **Armaduras 3D** (`client/ArmorShapes` + `AmethystArmorRenderLayer`): cubos extras presos aos ossos do jogador (chifres, ombreiras em camadas, leque nas costas, saias, capa balançando, chapéu de bruxo). Riscos: `ModelPart.getChild/translateAndRotate`, `RenderLayer.getParentModel().root()`, `player.getItemBySlot`.

## v26.3
- Capacetes não cobrem mais o rosto (textura com testeira + bochechas; peças 3D removidas da frente do rosto).
- Armaduras 3D com muito mais detalhes (cristais, placas, luvas, joelheiras, botas) e textura chanfrada/facetada + degradê nas peças 3D.
- Texturas das camadas de armadura refeitas (placas segmentadas, rebites, gemas, frisos).
- 6 espadas e arco redesenhados em 32x32 (facetas, veios, guardas distintas, flecha de cristal ao puxar o arco). Geradores: tools/modelo_v3/weapons2.py e armor2.py.
