package br.com.amethystguardian.criatura;

import br.com.amethystguardian.boss.ColossusBoss;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.phys.AABB;

/**
 * Teste automático do Santuário do Geodo, usado só pelo servidor de teste do GitHub (variável AG_TESTE_SANTUARIO=1).
 * Coloca 3 santuários com /place structure e conta o que nasceu: Colosso (arena) e criaturas. O GitHub lê o registro
 * e não publica a versão se algum santuário vier sem a arena.
 */
public final class SanctuaryTest {
    private SanctuaryTest() {}

    public static void init() {
        if (System.getenv("AG_TESTE_SANTUARIO") == null) return;
        ServerLifecycleEvents.SERVER_STARTED.register(SanctuaryTest::rodar);
    }

    private static void rodar(MinecraftServer server) {
        ServerLevel level = server.overworld();
        int[][] lugares = {{2000, 2000}, {-3000, 1500}, {800, -2500}};
        var chave = net.minecraft.resources.ResourceKey.create(net.minecraft.core.registries.Registries.STRUCTURE,
                net.minecraft.resources.Identifier.fromNamespaceAndPath("amethystguardian", "geode_sanctuary"));
        var estrutura = level.registryAccess().lookupOrThrow(net.minecraft.core.registries.Registries.STRUCTURE).getOrThrow(chave);
        for (int i = 0; i < lugares.length; i++) {
            int x = lugares[i][0], z = lugares[i][1];
            // não coloca em cima de um santuário natural (sobrepor dá avisos de bloco DUMMY e conta criaturas em dobro)
            for (int tentativa = 0; tentativa < 6; tentativa++) {
                var perto = level.getChunkSource().getGenerator().findNearestMapStructure(level, net.minecraft.core.HolderSet.direct(estrutura),
                        new net.minecraft.core.BlockPos(x, 0, z), 40, false);
                if (perto == null || perto.getFirst().distSqr(new net.minecraft.core.BlockPos(x, perto.getFirst().getY(), z)) > 520 * 520) break;
                x += 300;
            }
            // o /place só funciona em chunks carregados: carrega (e gera) a área toda antes
            for (int cx = (x - 176) >> 4; cx <= (x + 176) >> 4; cx++)
                for (int cz = (z - 176) >> 4; cz <= (z + 176) >> 4; cz++) level.getChunk(cx, cz);
            System.out.println("[TESTE SANTUARIO] area carregada " + (i + 1));
            server.getCommands().performPrefixedCommand(server.createCommandSourceStack(),
                    "place structure amethystguardian:geode_sanctuary " + x + " 0 " + z);
            AABB area = new AABB(x - 160, -64, z - 160, x + 160, 120, z + 160);
            int colossos = level.getEntities(ColossusBoss.AMETHYST_COLOSSUS, area, e -> true).size();
            int esqueletos = level.getEntities(SanctuaryCreatures.AMETHYST_SKELETON, area, e -> true).size();
            int guardioes = level.getEntities(SanctuaryCreatures.GEODE_GOLEM, area, e -> true).size();
            int aranhas = level.getEntities(SanctuaryCreatures.CRYSTAL_SPIDER, area, e -> true).size();
            int sentinelas = level.getEntities(SanctuaryCreatures.PHANTOM_SENTINEL, area, e -> true).size();
            System.out.println("[TESTE SANTUARIO] lugar " + (i + 1) + " em " + x + "," + z + " colossos=" + colossos + " esqueletos=" + esqueletos
                    + " guardioes=" + guardioes + " aranhas=" + aranhas + " sentinelas=" + sentinelas
                    + " total=" + (esqueletos + guardioes + aranhas + sentinelas));
        }
        // santuários gerados NATURALMENTE (como num mundo normal): acha os mais próximos e gera os chunks em volta
        try {
            var key = net.minecraft.resources.ResourceKey.create(net.minecraft.core.registries.Registries.STRUCTURE,
                    net.minecraft.resources.Identifier.fromNamespaceAndPath("amethystguardian", "geode_sanctuary"));
            var holder = level.registryAccess().lookupOrThrow(net.minecraft.core.registries.Registries.STRUCTURE).getOrThrow(key);
            int[][] buscas = {{0, 0}, {6000, -6000}, {-7000, 7000}};
            for (int i = 0; i < buscas.length; i++) {
                var achado = level.getChunkSource().getGenerator().findNearestMapStructure(level, net.minecraft.core.HolderSet.direct(holder),
                        new net.minecraft.core.BlockPos(buscas[i][0], 0, buscas[i][1]), 100, false);
                if (achado == null) { System.out.println("[TESTE SANTUARIO] natural " + (i + 1) + " nao encontrado"); continue; }
                int x = achado.getFirst().getX(), z = achado.getFirst().getZ();
                for (int cx = (x - 176) >> 4; cx <= (x + 176) >> 4; cx++)
                    for (int cz = (z - 176) >> 4; cz <= (z + 176) >> 4; cz++) level.getChunk(cx, cz);
                AABB area = new AABB(x - 176, -64, z - 176, x + 176, 120, z + 176);
                int colossos = level.getEntities(ColossusBoss.AMETHYST_COLOSSUS, area, e -> true).size();
                int criaturas = level.getEntities(SanctuaryCreatures.AMETHYST_SKELETON, area, e -> true).size()
                        + level.getEntities(SanctuaryCreatures.CRYSTAL_SPIDER, area, e -> true).size();
                String onde = level.getEntities(ColossusBoss.AMETHYST_COLOSSUS, area, e -> true).stream()
                        .map(e -> e.blockPosition().toShortString()).reduce("", (a, b) -> a + " [" + b + "]");
                System.out.println("[TESTE SANTUARIO] natural " + (i + 1) + " em " + x + "," + z + " colossos=" + colossos + " criaturas=" + criaturas + onde);
            }
        } catch (Throwable t) {
            System.out.println("[TESTE SANTUARIO] natural erro " + t);
        }
        System.out.println("[TESTE SANTUARIO] fim");
        ModTest.iniciar(server);   // dados, saque e combate (termina com "[TESTE] fim")
    }
}
