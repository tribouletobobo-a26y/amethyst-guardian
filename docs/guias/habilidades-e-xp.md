# Habilidades, teclas e novo sistema de XP (v22)

## Teclas (todas reconfiguráveis em Opções > Controles > Amethyst Guardian, ou no menu do Guardião > Habilidades)
| Tecla | Ação |
|---|---|
| U | Abrir menu do Guardião |
| I | Abrir mochila |
| H | Alternar seguir / ficar |
| Z | Habilidade 1 – Nova de Cristal (Nv. 2) |
| X | Habilidade 2 – Rajada Prismática (Nv. 4) |
| C | Habilidade 3 – Investida Cristalina (Nv. 6) |
| V | Habilidade 4 – Bênção de Ametista (Nv. 9) |
| B | Habilidade 5 – Tempestade de Cristais (Nv. 14) |
As teclas de habilidade só funcionam sem nenhuma tela aberta. O servidor acha o seu Guardião (até 64 blocos).

## Habilidades
Cada uma precisa ser aprendida com 1 ponto no menu (aba Habilidades, botão "+") e melhora até o rank 5.
Cada rank: +22% de dano e -6% de recarga. Ranks e recargas aparecem como ícones acima da barra de vida.
- Nova (recarga 10s): onda ao redor; dano + empurrão. Raio 4 a 6 blocos.
- Rajada (8s): 3 a 5 projéteis de ametista na direção do alvo mirado (ou da mira).
- Investida (12s): o Guardião avança na direção da mira ferindo quem atravessa.
- Bênção (30s): cura você (+6 a +14 vida) e o Guardião; Regeneração II; rank 3+ limpa veneno/fraqueza; rank 5 limpa Wither.
- Tempestade (60s): chuva de estilhaços por 4 a 6 s sobre o alvo mirado (ou 7 blocos à frente).
Só atingem inimigos (monstros), o alvo do Guardião ou quem ataca o dono. Nunca jogadores nem pets.

## XP e níveis
- Nível máx. 50. Custo para sair do nível L: 40 + 25*(L-1) + 2*(L-1)^2 (Nv1→2: 40 XP; Nv10→11: 427; Nv49→50: 5848).
- XP por morte = 1,2 × vida máxima do alvo (mín. 3, máx. 400). Monstros 100%, outros seres 25%.
- Fontes: mortes causadas pelo Guardião (100%) · mortes causadas por você com o Guardião a até 32 blocos (50%) ·
  minerar ametista perto dele (cacho/budding 5 XP, brotos/bloco 2 XP) · dar fragmento de ametista a ele (clique direito, +12 XP e cura 4).
- Cada nível: +1 ponto de habilidade, +3 vida máx., +0,4 ataque, +0,5 armadura a cada 3 níveis, +0,01 velocidade de voo; cura 25% da vida.
- Mochila: 2 espaços (Nv1), 3 (Nv5), 5 (Nv10), 7 (Nv20), 9 (Nv30).
- Saves antigos: o XP total é mantido e o nível salvo nunca diminui. Pontos são derivados (nível-1 - ranks), então nada se perde.
- "Redefinir" no menu devolve todos os pontos de graça.

## Animações novas (modelo crystal_dragon, GeckoLib)
skill_nova, skill_burst, skill_dash, skill_heal, skill_storm, levelup (+ as anteriores). Disparadas pelo controlador "attack".
Blockbench: blockbench/crystal_dragon_v3.bbmodel. Scripts geradores: tools/modelo_v3.

## Pontos a conferir ao compilar (não foi possível compilar aqui)
Minecraft 26.3 + Java 25 não estão disponíveis neste ambiente. Os trechos que mais dependem da API do 26.3:
- AmethystGuardianEntity.dealSkillDamage → `target.hurt(...)` (mesma chamada que o projétil já usa).
- Imports novos: net.minecraft.world.entity.monster.Enemy, PlayerBlockBreakEvents, ClientPlayConnectionEvents.DISCONNECT, ByteBufCodecs.list().
