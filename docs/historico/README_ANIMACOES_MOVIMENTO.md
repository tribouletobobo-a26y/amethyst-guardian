# Correções de animação e acompanhamento

- Os arquivos de animação já existiam, mas os tracks estavam dentro de uma propriedade extra `keyframes`. Os timestamps agora ficam diretamente dentro de `rotation`, `position` e `scale`, conforme o formato GeckoLib 5.
- Os clips encontrados incluem `misc.idle`, `move.walk`, `move.fly`, `AG.attack`, `AG.sit`, `AG.sleep`, `AG.happy` e `AG.angry`.
- O controlador principal já alternava idle/walk/fly; a correção dos JSONs permite que os tracks sejam interpretados.
- O `FollowOwnerGoal` foi substituído por `FollowOwnerNoTeleportGoal`, que recalcula caminho a cada 10 ticks e nunca teletransporta.

Ainda é necessário compilar e testar no Minecraft 26.3 com Fabric e GeckoLib 5.5.7.
