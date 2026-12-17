# Regalia de Ametista — novo conjunto (v0.5.0-alpha)

Conjunto inspirado na arte "Amethyst Cosmetics": capuz negro com **coroa dourada e leque de cristais**,
**manto negro com gola dourada e medalhão**, **asas de aglomerados de cristal** nas costas,
**capa roxa com borda dourada**, além de **Cetro** e **Varinha** que disparam projéteis de ametista.

![Prévia](docs/regalia_preview.png)

---

## 1. Itens novos

| Item | ID | Tipo |
|---|---|---|
| Coroa Régia de Ametista | `amethystguardian:regalia_helmet` | Elmo |
| Manto Régio de Ametista | `amethystguardian:regalia_chestplate` | Peitoral (asas de cristal + capa) |
| Túnica Régia de Ametista | `amethystguardian:regalia_leggings` | Calças (cinto + tabardo) |
| Botas Régias de Ametista | `amethystguardian:regalia_boots` | Botas |
| Cetro Régio | `amethystguardian:regal_scepter` | Arma |
| Varinha Régia | `amethystguardian:regal_wand` | Arma leve |
| Filigrana Dourada | `amethystguardian:golden_filigree` | Material |
| Aglomerado de Ametista Lapidado | `amethystguardian:cut_amethyst_cluster` | Material |
| Seda Sombria | `amethystguardian:shadow_silk` | Material |
| Núcleo Régio | `amethystguardian:regal_core` | Material (empilha 16) |

Todos aparecem na aba criativa **Amethyst Guardian**.

---

## 2. Como fabricar (passo a passo)

A ordem é: **materiais básicos → Núcleo Régio → armadura e armas.**
Nas grades abaixo, `·` é espaço vazio. Use a bancada de trabalho (3x3).

### Passo 1 — Filigrana Dourada (rende 2)
```
·  N  ·        N = Pepita de ouro
N  I  N        I = Barra de ouro
·  N  ·
```

### Passo 2 — Aglomerado de Ametista Lapidado (rende 1)
```
S  A  S        S = Fragmento de ametista
A  Q  A        A = Bloco de ametista
S  A  S        Q = Quartzo do Nether
```

### Passo 3 — Seda Sombria (rende 3)
```
S  I  S        S = Linha
I  W  I        I = Bolsa de tinta
S  I  S        W = Lã preta
```

### Passo 4 — Núcleo Régio (rende 1)
```
F  C  F        F = Filigrana Dourada
C  E  C        C = Aglomerado de Ametista Lapidado
F  C  F        E = Essência de Cristal (receita já existente do mod)
```
> Essência de Cristal: `Q A Q / A B A / Q A Q` (Q = quartzo, A = fragmento de ametista, B = bloco de ametista).

### Passo 5 — Armadura

**Coroa Régia**
```
C  R  C        C = Aglomerado Lapidado
F  ·  F        R = Núcleo Régio   F = Filigrana
```

**Manto Régio**
```
C  ·  C        C = Aglomerado Lapidado
S  R  S        S = Seda Sombria   R = Núcleo Régio
F  S  F        F = Filigrana
```

**Túnica Régia**
```
F  F  F        F = Filigrana
S  ·  S        S = Seda Sombria
C  ·  C        C = Aglomerado Lapidado
```

**Botas Régias**
```
S  ·  S        S = Seda Sombria
F  ·  F        F = Filigrana
```

### Passo 6 — Armas

**Cetro Régio**
```
C  C  C        C = Aglomerado Lapidado
F  R  F        F = Filigrana   R = Núcleo Régio
·  B  ·        B = Vara de Blaze
```

**Varinha Régia**
```
·  ·  C        C = Aglomerado Lapidado
·  F  ·        F = Filigrana
B  ·  ·        B = Vara de Blaze
```

### Custo total do conjunto completo (4 peças + cetro + varinha)
- 3 Núcleos Régios (coroa, manto, cetro) → cada um pede 4 Filigranas, 4 Aglomerados e 1 Essência de Cristal.
- No total: **24 Filigranas** (12 receitas = 12 barras de ouro + 48 pepitas), **22 Aglomerados Lapidados**,
  **7 Sedas Sombrias** (3 receitas), **3 Essências de Cristal** e **2 Varas de Blaze**.

---

## 3. Atributos e efeitos

**Armadura (nível netherite):** defesa 3 / 8 / 6 / 3, resistência 3.0, repulsão 0.1, durabilidade 40, encantabilidade 22.
Reparo na bigorna com **Aglomerado de Ametista Lapidado** ou **Filigrana Dourada**.

**Bônus do conjunto completo:** Regeneração I + Resistência I contínuas, auréola de brilhos girando
sobre a coroa, faíscas caindo das asas de cristal e runas no chão.

**Cetro Régio** — dano corpo a corpo alto, aplica Lentidão II e Brilho no alvo, onda de choque de cristal.
**Clique direito:** leque de 3 projéteis de ametista (6 de dano cada), recarga de 2,5 s, gasta 1 de durabilidade.

**Varinha Régia** — leve e rápida. **Clique direito:** 1 projétil de ametista (4 de dano), recarga de 0,8 s.

---

## 4. Testar rápido no jogo (comandos)

Precisa de cheats ativos (ou ser operador):
```
/give @s amethystguardian:regalia_helmet
/give @s amethystguardian:regalia_chestplate
/give @s amethystguardian:regalia_leggings
/give @s amethystguardian:regalia_boots
/give @s amethystguardian:regal_scepter
/give @s amethystguardian:regal_wand
/give @s amethystguardian:regal_core 16
/give @s amethystguardian:golden_filigree 64
/give @s amethystguardian:cut_amethyst_cluster 64
/give @s amethystguardian:shadow_silk 64
```
Para ver as receitas no Livro de Receitas sem precisar desbloquear: `/recipe give @s *`

---

## 5. Compilar o mod

No PowerShell, dentro da pasta do projeto:
```powershell
./gradlew build
```
O `.jar` sai em `build/libs/amethystguardian-0.5.0-alpha.jar`. Copie para a pasta `mods` (Fabric Loader + Fabric API + GeckoLib).

---

## 6. Arquivos alterados / criados

**Java**
- `item/AmethystItems.java` — 4º material de armadura (`regalia`), cetro, varinha, 4 materiais, bônus do conjunto, efeitos de golpe e clique direito (`UseItemCallback`).
- `client/ArmorShapes.java` — geometria 3D da Regalia (coroa, leque de cristais, gola, medalhão, asas de cristal, capa, tabardo, botas) e `SET_COUNT = 4`.
- `client/AmethystArmorRenderLayer.java` — passa a desenhar todos os conjuntos (não só 3).
- `entity/AmethystBoltEntity.java` — projétil agora causa dano quando disparado por um jogador (`setPlayerDamage`).

**Recursos**
- `textures/item/` — 10 ícones novos (16x16).
- `textures/entity/equipment/humanoid/regalia.png` e `humanoid_leggings/regalia.png` — capuz, manto, mangas, botas e calças.
- `equipment/regalia.json`, `items/*.json`, `models/item/*.json`.
- `data/amethystguardian/recipe/` — 10 receitas novas.
- `data/amethystguardian/tags/item/regalia_repair.json`.
- `lang/pt_br.json` e `lang/en_us.json`.

**Ajustar a aparência:** os cubos 3D ficam no método `regalia(...)` de `ArmorShapes.java`
(cada `crystal(...)` é um cristal: posição da base, comprimento, largura e inclinação X/Z).
As cores ficam nas constantes `R_*` no topo da classe.
