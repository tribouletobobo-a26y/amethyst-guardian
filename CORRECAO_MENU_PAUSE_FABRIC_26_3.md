# Menu individual no Pause (ESC) - Minecraft 26.3

A integração do botão do Amethyst Guardian no menu de pausa usa a Fabric Screen API:

- `ScreenEvents.AFTER_INIT` detecta a inicialização do `PauseScreen`.
- `Screens.getWidgets(screen)` recebe o botão adicional sem accessor ou mixin.
- O botão `Amethyst Guardian` abre a tela de gerenciamento do companheiro vinculado mais próximo (até 48 blocos).
- A tecla U continua registrada como atalho alternativo.

Não há mixins de tela registrados no `fabric.mod.json`.

Observação: o botão abre o painel quando existe um companheiro invocado e vinculado por perto. Sem companheiro, uma mensagem é enviada ao jogador.
