---
titulo: Instalação
grupo: Começando
ordem: 2
icone: geode_seal
resumo: Como instalar o mod: Fabric Loader, Fabric API, GeckoLib, Java 25 e o .jar.
---
## Passo a passo

1. **Instale o Fabric Loader.** Baixe o instalador em [fabricmc.net/use](https://fabricmc.net/use/), escolha **Minecraft 26.3** e clique em *Install*. Isso cria um perfil "fabric-loader-26.3" no launcher.
2. **Baixe as dependências** e coloque na pasta `mods`:
    - **Fabric API**, versão para 26.3;
    - **GeckoLib**, versão Fabric 5.5.7 ou mais nova, para 26.3;
    - o **.jar do oBobo_kk**, que fica na [aba Releases do GitHub](https://github.com/tribouletobobo-a26y/amethyst-guardian/releases).
3. **Abra a pasta `mods`.** No Windows, aperte <kbd>Win</kbd>+<kbd>R</kbd>, digite `%appdata%\.minecraft` e abra a pasta `mods`. Se ela não existir, crie.
4. **Abra o jogo** com o perfil do Fabric. O launcher oficial já instala o **Java 25**.

> Se o jogo fechar ao abrir, quase sempre falta a Fabric API ou o GeckoLib, ou um deles está numa versão errada.

<!--fonte-->
## Compilar a partir do código

Com o **JDK 25** instalado, abra a pasta do projeto e rode no PowerShell:

```powershell
./gradlew build
```

O `.jar` fica em `build/libs/`. Quem tem acesso ao repositório também pode compilar pelo GitHub: aba **Actions → Build → Run workflow**.
<!--/fonte-->

## Servidores

O mod precisa estar **no servidor e em todos os jogadores**, porque adiciona criaturas, itens, blocos e uma estrutura. Os comandos `/ag` exigem permissão de operador.
