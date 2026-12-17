# Correção do menu para Minecraft 26.3 / Fabric

Esta versão adapta as telas à API gráfica 26.3:
- `GuiGraphics` foi substituído por `GuiGraphicsExtractor`.
- `render` foi substituído por `extractRenderState`.
- A tela é aberta/fechada por `Minecraft.gui.setScreen` e consultada por `Minecraft.gui.screen()`.
- A entrada no menu ESC usa `Screens.getButtons(screen)`, evitando chamar diretamente o método protegido `addRenderableWidget`.
- A captura de tecla usa `KeyEvent` e `InputConstants.getKey(event)`.
- A tecla escolhida é exibida por `KeyMapping.getTranslatedKeyMessage()` e salva em `options.txt`.

Tecla padrão: U.

A compilação precisa ser confirmada no ambiente do usuário com JDK 25 e Gradle 9.8, pois este ambiente não conseguiu baixar a distribuição do Gradle (sem acesso DNS a services.gradle.org).
