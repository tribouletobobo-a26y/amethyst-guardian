# Modelo crystal_dragon v3 (baseado na imagem de referência)

- Estilo vanilla: cubos, textura 256x256 pintada pixel a pixel, sem curvas.
- Novo: asas de cristal (2 segmentos cada, membrana recortada em pontas), crista de cristais, barbatanas laterais,
  peitoral com gema luminosa, cristais nas costas e cauda enrolada com cristal na ponta.
- Textura: `textures/entity/crystal_dragon_v3.png` + `crystal_dragon_v3_glowmask.png` (brilho de olhos, gema, cristais e faixas).
- Blockbench: `blockbench/crystal_dragon_v3.bbmodel` (formato Bedrock, já com as animações).

## Animações (animation.crystal_dragon.*)
idle (no chão, respira, balança cauda, pisca) | run (andando) | wing_flap (pairando) | fly (voando) |
sit (modo Ficar, no chão) | happy (ao clicar no pet) | attack | magic_attack (orbe de cristal carrega na boca).
Expressões (olho fechado, feliz, bravo, boca aberta) ficam escondidas dentro da cabeça e saem só durante a animação.

## Efeitos (AmethystGuardianEntity)
Brilho na crista, pulso na gema do peito, poeira de cristal nas asas ao voar, fragmentos na cauda ao se mover, explosão de fragmentos ao pousar.

## Não testado
Não foi possível compilar no Minecraft 26.3 / Java 25 neste ambiente. Hitbox passou de 0.39x0.50 para 0.50x0.85.
Backup do modelo antigo: legacy_reference/crystal_dragon_v2_backup. Scripts geradores: tools/modelo_v3.
