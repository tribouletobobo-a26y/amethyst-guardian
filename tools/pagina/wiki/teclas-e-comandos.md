---
titulo: Teclas e comandos
grupo: Referência
ordem: 1
icone: amethyst_wand
resumo: Todos os atalhos de teclado do mod e os comandos de operador /amethystguardian (/ag).
---
## Teclas
Você pode trocar todas elas em **ESC → Amethyst Guardian → Teclas** (funciona mesmo sem ter um Guardião) ou em **Opções → Controles → Atalhos**, na categoria **Amethyst Guardian**. Veja [Configurações](configuracoes.html).

| Tecla | Ação |
|:-:|---|
| <kbd>U</kbd> | Menu do Guardião: estado, habilidades, modo e ajustes |
| <kbd>I</kbd> | Inventário (mochila) do Guardião |
| <kbd>H</kbd> | Seguir ou ficar parado |
| <kbd>K</kbd> | Grimório de Ametista (receitas e guia) |
| <kbd>J</kbd> | Aba de conquistas "Ametista" |
| <kbd>Z</kbd> | Habilidade 1: Nova de Cristal |
| <kbd>X</kbd> | Habilidade 2: Rajada Prismática |
| <kbd>C</kbd> | Habilidade 3: Investida Cristalina |
| <kbd>V</kbd> | Habilidade 4: Bênção de Ametista |
| <kbd>B</kbd> | Habilidade 5: Tempestade de Cristais |
| <kbd>R</kbd> | Habilidade 6: Escudo de Ametista |
| <kbd>G</kbd> | Habilidade 7: Aura Prismática |

> Se alguma tecla bater com a de outro mod, ela aparece **em vermelho** na tela de Controles. É só trocar.

## Comandos de operador
Os comandos exigem permissão de **operador** (nível 2). Num mundo de um jogador só, ative os **cheats** antes. Pode escrever `/amethystguardian` ou o atalho **`/ag`**.

| Comando | O que faz |
|---|---|
| `/ag help` | Lista os comandos |
| `/ag list` | Todos os Guardiões carregados e os donos |
| `/ag info [jogador]` | Resumo do Guardião: nível, XP, vida, modo, habilidades e posição |
| `/ag summon <jogador>` | Cria um Guardião para o jogador, se ele ainda não tiver |
| `/ag remove <jogador>` | Remove o Guardião do jogador |
| `/ag tp <jogador>` | Traz o Guardião até o dono |
| `/ag heal <jogador>` | Cura totalmente e limpa os efeitos |
| `/ag level <jogador> <1-50>` | Define o nível |
| `/ag xp set\|add <jogador> <n>` | Define ou soma XP |
| `/ag skill set <jogador> <1-7> <0-5>` | Define o rank de uma habilidade |
| `/ag skill max\|reset <jogador>` | Todas no máximo, ou devolve os pontos |
| `/ag skill cast <jogador> <1-7>` | Força o uso de uma habilidade, ignorando a recarga |
| `/ag cooldown <jogador>` | Zera as recargas |
| `/ag mode <jogador> aggressive\|defensive\|stay` | Muda o modo da IA |
| `/ag auto skills\|buffs <jogador> <true\|false>` | Liga ou desliga o uso automático |
| `/ag rename <jogador> <nome>` | Renomeia o Guardião |
| `/ag backpack clear <jogador>` | Esvazia a mochila |
| `/ag invulnerable <jogador> <true\|false>` | Deixa o Guardião invulnerável |
| `/ag maxout <jogador>` | Nível 50 e todas as habilidades no máximo |

## Comandos úteis do Minecraft
```
/locate structure amethystguardian:geode_sanctuary
/summon amethystguardian:amethyst_colossus ~ ~ ~
/give @s amethystguardian:geode_seal
/give @s amethystguardian:crystal_essence
```
