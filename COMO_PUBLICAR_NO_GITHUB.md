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
5. **Compilação automática:** a aba **Actions** compila o mod a cada push (`.github/workflows/build.yml`).
   O `.jar` fica nos *Artifacts* de cada execução.
6. **Lançar uma versão:** em **Releases → Draft a new release**, crie a tag (ex.: `v1.7.0-alpha`), cole o trecho
   da versão do `CHANGELOG.md` e anexe o `.jar` de `build/libs/`.
7. **Opcional:** em **About** (engrenagem na página do repositório), coloque o link do site e os tópicos
   `minecraft`, `fabric`, `minecraft-mod`, `geckolib`.
