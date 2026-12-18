---
titulo: Configurações
grupo: Referência
ordem: 2
icone: amethyst_wand
resumo: Gráficos (Baixo a Fabuloso), volume dos sons, teclas, interface e regras do mundo, numa tela só.
---
## Como abrir
Aperte **ESC** e clique no botão **Amethyst Guardian**, embaixo. Não precisa ter um Guardião. Se quiser, você também pode pôr uma tecla em **Abrir configurações**, que vem sem atalho.

Da mesma tela você abre o **menu do Guardião** (ele precisa estar carregado, mas pode estar a qualquer distância) e o **Grimório**.

## Gráficos
| Qualidade | Partículas | Brilho no escuro | Armadura pulsando | Efeitos da armadura | Brilhos nas criaturas |
|---|:-:|:-:|:-:|:-:|:-:|
| **Baixo** | ~25% | não | não | não | não |
| **Médio** | ~60% | sim | não | sim | não |
| **Alto** (padrão) | 100% | sim | sim | sim | não |
| **Fabuloso** | 140% | sim | sim | sim | sim |

Se você mudar um item sozinho, a qualidade aparece como **Personalizado**. As partículas valem para todo o mod: criaturas, Colosso, Guardião, armas, rituais e blocos.

## Sons
Cada categoria tem seu volume, de 0 a 100%: **criaturas do santuário, Colosso, Guardião, armas e magia, rituais e blocos, interface**. Num servidor, o servidor manda cada som com o volume que cada jogador escolheu.

## Teclas
Todas as teclas do mod ficam numa tela só. Clique na tecla e aperte a nova. **ESC** deixa a tecla sem atalho. Uma tecla em vermelho está em conflito com outra. Você pode restaurar uma tecla ou todas.

## Interface
- Barra de habilidades do Guardião
- Cargas do Escudo de Ametista
- Prévia animada no menu do Guardião
- Slots de acessórios: posição, orientação e ajuste fino

## Jogo
Estas regras ficam no arquivo `config/amethystguardian.json`.
- No **mundo de um jogador**, você muda tudo pela tela.
- Num **servidor**, só o dono do servidor muda, editando o arquivo e reiniciando o servidor.

| Opção | Padrão | Faixa |
|---|:-:|:-:|
| Vida das criaturas do santuário | 100% | 25–400% |
| Dano das criaturas do santuário | 100% | 25–400% |
| Vida do Colosso | 100% | 25–400% |
| Dano do Colosso | 100% | 25–400% |
| Criaturas dormem longe do jogador | sim | — |
| Distância para acordar | 48 blocos | 16–128 |
| Alcance da Bússola do Santuário | 1.600 blocos | 320–3.200 |
| Espera da Bússola | 3 s | 0–60 |
| Traças invocadas somem em ~30 s | sim | — |

A vida nova vale para as criaturas que aparecerem depois da mudança.

## Mod Menu
Com o [Mod Menu](https://modrinth.com/mod/modmenu) instalado, o botão **Configurar** do Amethyst Guardian abre esta mesma tela.

## Minimapas
Funciona com **Xaero's Minimap**, **JourneyMap** e **VoxelMap**, sem instalar nada a mais.
- Quando a **Bússola do Santuário** acha um santuário, aparece no chat um botão para **adicionar o ponto** no seu minimapa.
- O mesmo acontece quando você pede a posição do **Guardião** e ele não está carregado.
- Para desligar: **Interface → Pontos no minimapa**.

## Idiomas
Os nomes de itens, blocos, criaturas, teclas e conquistas estão em 27 idiomas. As telas do mod e o Grimório ainda estão só em português.
