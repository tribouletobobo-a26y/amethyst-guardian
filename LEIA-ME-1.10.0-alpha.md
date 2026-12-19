# Amethyst Guardian 1.10.0-alpha — Árvore de classes do Guardião

Minecraft 26.3 · Fabric · GeckoLib 5.5.7+ · Java 25

## Como compilar (PowerShell, na pasta do projeto)

```powershell
./gradlew build
```

O .jar sai em `build/libs/amethystguardian-1.10.0-alpha.jar` (use esse, não o `-sources`).

## O que mudou

### Árvore de classes (tecla N)
- **Tecla padrão: N.** Para trocar: Opções → Controles → Amethyst Guardian → "Abrir árvore de classes do Guardião".
  Ela também aparece na aba **Teclas** do menu do Guardião (U).
- Também abre pelo botão **Árvore de classes** no rodapé da aba Guardião do menu (U). O número entre parênteses é quantos pontos sobram.
- O Guardião ganha **1 ponto de classe a cada 5 níveis** (10 pontos no nível 50). São pontos separados dos pontos de habilidade.
- Três ramos, cinco talentos cada. Cada talento pede o anterior do mesmo ramo e um nível mínimo (5, 10, 20, 30, 40).
- O último talento de cada ramo é a **Maestria** (moldura dourada). Só uma Maestria por Guardião, e ela define a classe dele.
- Passe o mouse num talento para ver o que ele faz e por que ainda não dá para aprender. Clique para aprender.
- **Redefinir** devolve todos os pontos de classe, de graça.

| Nível | Bastião (proteção) | Arcano (magia) | Caçador (ataque) |
|:-:|---|---|---|
| 5 | Pele de Geodo: +4 de armadura | Foco Prismático: +15% de dano das habilidades | Garras Afiadas: +2 de dano |
| 10 | Coração de Cristal: +20% de vida | Fluxo Arcano: recarga 10% menor | Asas Ligeiras: +12% de velocidade |
| 20 | Espinhos de Ametista: devolve 25% do golpe corpo a corpo | Projétil Ressonante: +30% no tiro comum | Instinto Predador: 20% de chance de mordida com dano dobrado |
| 30 | Guarda Fiel: você ganha Resistência I perto dele (8 blocos) | Mente Cristalina: recarga mais 15% menor | Sede de Cristal: recupera 10% do dano que causa |
| 40 | Muralha Viva (Maestria): sofre 25% menos dano | Sobrecarga (Maestria): +25% de dano das habilidades e projéteis | Caçada (Maestria): +40% de dano em alvos com menos da metade da vida |

### Outros detalhes
- Os talentos ficam salvos no Guardião. Se o nível dele baixar por comando e a árvore ficar inválida, os pontos voltam.
- A mensagem de subir de nível avisa quando ele ganha ponto de classe.
- Tecla nova traduzida nos 27 idiomas do mod; README e CHANGELOG atualizados.

## Teste rápido
1. Entre num mundo com cheats e com o seu Guardião por perto.
2. `/ag level <seu nome> 50` (dá os 10 pontos de classe).
3. Aperte **N** e aprenda os talentos. Os números de Ataque e Armadura na aba Guardião (U) mudam na hora.

## Arquivos novos ou alterados
- novo: `entity/GuardianClassTree.java` (regras e lista de talentos)
- novo: `client/ClassTreeScreen.java` (tela da árvore)
- `entity/AmethystGuardianEntity.java` (salvar talentos, efeitos nos atributos, dano, recargas, espinhos)
- `AmethystGuardianFabric.java` (ações 60 a 74 aprendem um talento, 80 redefine)
- `client/AmethystGuardianClient.java` (tecla N)
- `client/AmethystGuardianScreen.java` (botão no menu e tecla na aba Teclas)
- `lang/*.json`, `tools/dados/traducoes/*.txt`, `gradle.properties` (1.10.0-alpha), `CHANGELOG.md`, `README.md`
