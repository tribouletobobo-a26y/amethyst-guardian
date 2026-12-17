# Slots de Acessórios (Anel · Bracelete · Amuleto) — v0.7.0-alpha

Três slots novos aparecem ao lado do inventário do jogador (tecla **E**). Cada slot aceita **somente o seu item**:

| Slot | Aceita | Efeito enquanto equipado |
|---|---|---|
| 1 — Anel | Anel de Ametista | Pressa I + faíscas nos golpes |
| 2 — Bracelete | Bracelete de Ametista | Força I |
| 3 — Amuleto | Amuleto de Ametista | Resistência I + Absorção a cada 30 s |

> **Mudança:** os acessórios agora **só funcionam equipados no slot**. Carregar no inventário não ativa mais o efeito.

![Posições disponíveis](docs/slots_acessorios_posicoes.png)

## Como equipar
- **Pelo inventário:** pegue o acessório com o cursor e clique no slot dele. Clique de novo (com o cursor vazio) para retirar.
- **Atalho:** segure o acessório na mão e dê **clique direito**: ele vai direto para o slot. Se já houver um, os dois trocam.
- Slot vazio mostra a **silhueta** do item que ele aceita. Passe o mouse para ver nome, estado e efeito.
- Item errado no slot: o servidor recusa e avisa na barra de ação.
- Os acessórios equipados **ficam salvos no personagem** e **não caem ao morrer**.

## Mudar a posição (para não sobrepor outros mods)
`ESC` → **Amethyst Guardian** → **Slots de acessórios...**

| Opção | O que faz |
|---|---|
| Mostrar slots | Esconde/mostra a caixa (os itens equipados continuam funcionando) |
| Posição | À direita (padrão) · À esquerda · Acima · Abaixo (ao lado do botão da mochila) · Livre (canto da tela) |
| Orientação | Vertical ou Horizontal (acima/abaixo são sempre horizontais: na vertical cobririam o inventário) |
| Deslocamento X / Y | Ajuste fino em pixels: botões −10, −1, +1, +10 (até ±400). Mudar a posição zera o deslocamento |
| Restaurar padrão | Volta para "à direita, vertical, sem deslocamento" |

A tela tem uma **prévia ao vivo**: a tela inteira em miniatura com o inventário e os slots na posição final.
A caixa nunca sai da tela, e acompanha o inventário quando o livro de receitas abre ou fecha.

**Dica:** se outro mod já usa o lado direito do inventário (mods de acessórios, mapas, JEI/REI/EMI), escolha
"Acima" ou "Livre" e ajuste com X/Y. Com o livro de receitas aberto, "À esquerda" fica por cima dele.

As opções ficam em `config/amethystguardian-client.properties`
(`slotsVisible`, `slotAnchor` 0–4, `slotVertical`, `slotOffsetX`, `slotOffsetY`). Cada jogador tem as suas.

## Compilar
```powershell
./gradlew build
```

## Arquivos
**Novos**
- `item/AccessorySlots.java`: armazenamento no jogador (Fabric Data Attachment, salvo e mantido na morte), troca com o cursor validada no servidor, equipar com clique direito, sincronização.
- `network/AccessorySlotPayload.java` (clique) e `network/AccessorySyncPayload.java` (estado para o cliente).
- `client/AccessorySlotButton.java`: o slot desenhado no inventário (moldura, ícone, silhueta, dica).
- `client/AccessorySlotLayout.java`: cálculo da posição (âncora, orientação, deslocamento, limite da tela).
- `client/AccessorySlotsSettingsScreen.java`: tela de configuração com prévia.
- `client/AccessoryIcons.java`, `client/AccessoryClientState.java`.

**Alterados**
- `client/GuardianClientOptions.java`: opções dos slots.
- `client/AmethystGuardianSettingsScreen.java`: botão "Slots de acessórios...".
- `client/AmethystGuardianClient.java`: adiciona os slots ao inventário e recebe a sincronização.
- `item/WardenAmethystItems.java`: efeitos dos acessórios agora dependem do slot.
- `AmethystGuardianFabric.java`: chama `AccessorySlots.init()`.

## Limitações
- Os slots aparecem no inventário de sobrevivência/aventura. No inventário do **modo criativo** (abas) eles não aparecem; use o clique direito com o item na mão para equipar.
- Os slots não aceitam **shift+clique** (o inventário vanilla não sabe que eles existem). Use clique normal ou o clique direito com o item na mão.
