# VFX personalizados do Amethyst Guardian

Esta versão adiciona três partículas próprias (não são sprites vanilla):
- `amethyst_flare`: brilho concentrado no projétil e no impacto.
- `amethyst_sparkle`: pontos de energia durante a carga e no rastro.
- `amethyst_shard`: fragmentos cristalinos no disparo e impacto.

Os efeitos estão ligados à carga na boca do guardião, ao rastro do projétil e à explosão visual no impacto.

Para testar: compile com `./gradlew build` e instale o JAR gerado. Os arquivos de textura ficam em `assets/amethystguardian/textures/particle` e os descritores em `assets/amethystguardian/particles`.
