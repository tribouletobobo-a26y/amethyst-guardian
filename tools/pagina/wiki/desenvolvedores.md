---
titulo: Para desenvolvedores
grupo: Referência
ordem: 5
icone: refined_amethyst_ingot
resumo: Como compilar o mod, a estrutura do projeto, os IDs e as ferramentas Python que geram modelos, animações e estruturas.
---
## Compilar
Requisitos: **JDK 25** e **Git**. No PowerShell (Windows):

```powershell
git clone https://github.com/tribouletobobo-a26y/amethyst-guardian.git
cd amethyst-guardian
./gradlew build
```

O `.jar` sai em `build/libs/`. Para testar no jogo, use `./gradlew runClient`.

O repositório também compila sozinho pelo **GitHub Actions**: a cada push na `main`, ou pelo botão **Run workflow**. Quando a versão do `gradle.properties` ainda não existe, ele publica uma **release** automaticamente.

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `src/main/java/br/com/amethystguardian/` | Código: `entity`, `boss`, `item`, `block`, `client`, `command`, `sound` |
| `src/main/resources/assets/amethystguardian/` | Modelos GeckoLib (`geckolib/models`, `geckolib/animations`), texturas, sons e traduções |
| `src/main/resources/data/amethystguardian/` | Receitas, tabelas de saque, conquistas, estruturas (`structure`, `worldgen`) e tags |
| `tools/` | Scripts Python que geram modelos, texturas, animações, sons e estruturas |
| `docs/` | O site e esta wiki (GitHub Pages) |

## IDs principais

| Coisa | ID |
|---|---|
| Guardião | `amethystguardian:amethyst_guardian` |
| Colosso | `amethystguardian:amethyst_colossus` |
| Estrutura | `amethystguardian:geode_sanctuary` |
| Tag de biomas do santuário | `#amethystguardian:has_geode_sanctuary` |
| Saque do santuário | `amethystguardian:chests/geode_sanctuary` e `…_treasury` |

Para tirar o santuário de algum bioma, ou colocar em outro, um **datapack** pode substituir a tag `has_geode_sanctuary`.

## Ferramentas (`tools/`)

| Pasta | O que gera |
|---|---|
| `colosso/` | Modelo, textura e animações do Colosso (motor de animação procedural) |
| `foice/` | Modelo, animações e sons da Foice |
| `santuario/` | Peças `.nbt` do santuário (`gerar.py`), pré-visualização e simulador de montagem |
| `modelo_v3/` | Modelo e animações do Guardião |
| `grimorio/` | Páginas do Grimório |
| `pagina/` | Imagens do site, cabeçalhos do README e **esta wiki** (`wiki.py`) |

### Editar a wiki
As páginas ficam em `tools/pagina/wiki/*.md`, em Markdown, com um cabeçalho (`titulo`, `grupo`, `ordem`, `icone`, `resumo`). Para gerar a wiki em `docs/wiki/`:

```powershell
python tools/pagina/wiki.py
```

Atalhos que dá para usar no texto:

- `\{{receita:id}}`: grid de uma receita;
- `\{{itens:a,b}}`: fila de ícones;
- `\{{icone:id}}`: um ícone;
- `\{{todas_receitas}}` e `\{{catalogo}}`.

As receitas e os ícones vêm direto dos arquivos do mod.
