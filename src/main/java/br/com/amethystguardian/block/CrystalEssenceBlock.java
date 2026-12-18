package br.com.amethystguardian.block;

import br.com.amethystguardian.config.EfeitosConfig;

import br.com.amethystguardian.AmethystGuardianFabric;
import net.minecraft.core.BlockPos;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;

/** Bloco de invocação: emite luz e partículas contínuas; com o altar montado, libera uma coluna de energia. */
public class CrystalEssenceBlock extends Block {
    public CrystalEssenceBlock(Properties properties) {
        super(properties);
    }

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
        double cx = pos.getX() + 0.5D, cy = pos.getY(), cz = pos.getZ() + 0.5D;
        long t = level.getGameTime();

        // brilhos subindo do cristal central
        if (random.nextInt(2) == 0) {
            EfeitosConfig.particula(level, AmethystGuardianFabric.AMETHYST_SPARKLE,
                    cx + (random.nextDouble() - 0.5D) * 0.45D, cy + 0.85D + random.nextDouble() * 0.3D,
                    cz + (random.nextDouble() - 0.5D) * 0.45D, 0.0D, 0.02D + random.nextDouble() * 0.02D, 0.0D);
        }
        // três orbes de energia orbitando o cristal
        for (int k = 0; k < 3; k++) {
            double a = t * 0.09D + k * (Math.PI * 2.0D / 3.0D);
            EfeitosConfig.particula(level, AmethystGuardianFabric.AMETHYST_FLARE,
                    cx + Math.cos(a) * 0.62D, cy + 0.55D + Math.sin(t * 0.07D + k * 2.0D) * 0.18D,
                    cz + Math.sin(a) * 0.62D, 0.0D, 0.0D, 0.0D);
        }
        // runa girando no chão
        if (t % 20 == 0) {
            EfeitosConfig.particula(level, AmethystGuardianFabric.AMETHYST_RUNE, cx, cy + 0.05D, cz, 0.0D, 0.0D, 0.0D);
        }

        // altar completo: coluna de luz, estilhaços subindo dos cantos e dos lados
        if (AmethystGuardianFabric.validSummoningAltar(level, pos)) {
            EfeitosConfig.particula(level, AmethystGuardianFabric.AMETHYST_GLOW,
                    cx + (random.nextDouble() - 0.5D) * 0.2D, cy + 1.0D + random.nextDouble() * 0.6D,
                    cz + (random.nextDouble() - 0.5D) * 0.2D, 0.0D, 0.08D, 0.0D);
            if (t % 3 == 0) {
                int sx = random.nextBoolean() ? 1 : -1, sz = random.nextBoolean() ? 1 : -1;
                EfeitosConfig.particula(level, AmethystGuardianFabric.AMETHYST_SHARD,
                        cx + sx * 1.0D, cy - 0.45D + 0.1D, cz + sz * 1.0D, 0.0D, 0.06D, 0.0D);
            }
            if (t % 10 == 0) {
                for (int i = 0; i < 8; i++) {
                    double a = t * 0.05D + i * (Math.PI / 4.0D);
                    EfeitosConfig.particula(level, AmethystGuardianFabric.AMETHYST_SPARKLE,
                            cx + Math.cos(a) * 1.25D, cy - 0.4D, cz + Math.sin(a) * 1.25D, 0.0D, 0.04D, 0.0D);
                }
            }
        }
    }
}
