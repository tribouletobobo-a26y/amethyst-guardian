# Amethyst Guardian — revisão de compatibilidade (Minecraft 26.3)

Esta cópia foi preparada a partir do ZIP enviado pelo usuário.

## O que foi corrigido nesta revisão
- O projétil foi atualizado para o pacote real de `ThrowableItemProjectile` da distribuição Minecraft 26.3 incluída no projeto: `net.minecraft.world.entity.projectile.throwableitemprojectile`.
- O registro das entidades agora fornece `ResourceKey<EntityType<?>>` ao método `EntityType.Builder.build`.
- O método de mensagem do jogador foi atualizado para `sendSystemMessage`.
- A entidade implementa `isFood(ItemStack)` usando fragmento de ametista.
- O `FollowOwnerGoal` usa a assinatura de quatro argumentos da versão 26.3.
- Os acessos de dados do GeckoLib foram atualizados para `addGeckolibData` e `getOrDefaultGeckolibData`.
- O código de exemplo antigo `arcanecreatures` foi movido para `legacy_reference/`, fora dos source sets, sem apagar os arquivos.
- Os modelos, animações e texturas do namespace `amethystguardian` foram preservados.

## Importante sobre validação
Este ZIP é uma revisão de código, não um build certificado. O ambiente usado para preparar o arquivo tem Java 21, mas o projeto requer Java 25. Portanto, não foi possível executar `gradlew build` neste ambiente. A compilação final precisa ser confirmada no computador do usuário com JDK 25. Não instalar este projeto na pasta `mods`; primeiro compile-o e use o JAR gerado em `build/libs`.
