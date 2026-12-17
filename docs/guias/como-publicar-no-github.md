# Como colocar o mod no GitHub (com a página)

1. Crie um repositório novo em https://github.com/new (ex.: `amethyst-guardian`). Não marque "Add a README".
2. Na pasta do projeto, no PowerShell:
   ```powershell
   git init
   git add .
   git commit -m "oBobo_kk 1.7.0-alpha"
   git branch -M main
   git remote add origin https://github.com/tribouletobobo-a26y/amethyst-guardian.git
   git push -u origin main
   ```
3. **Página do repositório:** o `README.md` aparece sozinho na página inicial do repositório.
4. **Site (GitHub Pages):** no repositório, vá em **Settings → Pages**. Em *Build and deployment*, escolha
   **Deploy from a branch**, branch **main** e pasta **/docs**, e clique em **Save**.
   Em 1 ou 2 minutos o site fica em `https://tribouletobobo-a26y.github.io/amethyst-guardian/`.
5. **Compilar:** a aba **Actions** compila sozinha a cada envio. Para compilar quando quiser: **Actions → Build →
   Run workflow → Run workflow**. O `.jar` fica em *Artifacts*, no fim da página da execução.
6. **Lançar uma versão (automático):** suba o `mod_version` no `gradle.properties`, escreva a versão no `CHANGELOG.md`
   e envie para a `main`. Se a compilação passar, a versão `v<mod_version>` é publicada sozinha em **Releases**
   (e aparece na aba **Downloads** do site).
   **Lançar manualmente:** **Actions → Build → Run workflow**, marque **"Publicar versão em Releases"** e clique em
   **Run workflow**. A versão `v<mod_version>` é criada em **Releases** com o `.jar` e o texto daquela versão do `CHANGELOG.md`.
   Antes, atualize `mod_version` no `gradle.properties` e escreva a versão nova no `CHANGELOG.md`.
7. **Opcional:** em **About** (engrenagem na página do repositório), coloque o link do site e os tópicos
   `minecraft`, `fabric`, `minecraft-mod`, `geckolib`.
