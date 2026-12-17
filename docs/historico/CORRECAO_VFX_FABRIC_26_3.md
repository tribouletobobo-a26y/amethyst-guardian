# Correção de compatibilidade dos VFX — Fabric 26.3

A API de partículas foi renomeada no Fabric API moderno:
- antigo: `ParticleFactoryRegistry`
- atual: `ParticleProviderRegistry`

O inicializador cliente agora registra as três partículas personalizadas usando `ParticleProviderRegistry`, mantendo os mesmos tipos, texturas e provedores `EndRodParticle.Provider`.

Compile com `./gradlew build` (Windows: `gradlew.bat build`).
