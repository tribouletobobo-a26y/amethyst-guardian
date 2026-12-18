package br.com.amethystguardian.block;

import br.com.amethystguardian.config.EfeitosConfig;

import br.com.amethystguardian.AmethystGuardianFabric;
import br.com.amethystguardian.entity.AmethystGuardianEntity;
import br.com.amethystguardian.entity.GuardianVfx;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.level.block.Blocks;

import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import java.util.UUID;

/**
 * Cerimônia de invocação (3,5 s): espirais de energia convergem para o altar, runas giram no chão,
 * a coluna de luz cresce e, no final, o cristal explode e o Guardião nasce.
 */
public final class SummonCeremony {
    private static final int DURATION = 70;
    private static final List<SummonCeremony> ACTIVE = new ArrayList<>();

    private final ServerLevel level;
    private final BlockPos pos;
    private final UUID playerId;
    private final float yaw;
    private int tick;

    private SummonCeremony(ServerLevel level, BlockPos pos, ServerPlayer player) {
        this.level = level;
        this.pos = pos;
        this.playerId = player.getUUID();
        this.yaw = player.getYRot();
    }

    public static boolean isActive(BlockPos pos) {
        for (SummonCeremony c : ACTIVE) if (c.pos.equals(pos)) return true;
        return false;
    }

    public static void start(ServerLevel level, BlockPos pos, ServerPlayer player) {
        if (isActive(pos)) return;
        ACTIVE.add(new SummonCeremony(level, pos, player));
        EfeitosConfig.som(level, null, pos, SoundEvents.AMETHYST_BLOCK_RESONATE, SoundSource.BLOCKS, 1.4F, 0.6F, EfeitosConfig.Cat.RITUAL);
        player.sendSystemMessage(Component.literal("§dO altar desperta... a Essência de Cristal começa a brilhar."));
    }

    public static void tickAll(MinecraftServer server) {
        if (ACTIVE.isEmpty()) return;
        Iterator<SummonCeremony> it = ACTIVE.iterator();
        while (it.hasNext()) {
            SummonCeremony c = it.next();
            if (!c.step(server)) it.remove();
        }
    }

    /** @return false quando a cerimônia terminou ou foi cancelada. */
    private boolean step(MinecraftServer server) {
        if (!level.getBlockState(pos).is(AmethystGuardianFabric.CRYSTAL_ESSENCE)) return false;
        ServerPlayer player = server.getPlayerList().getPlayer(playerId);
        if (player == null) return false;

        double cx = pos.getX() + 0.5D, cy = pos.getY(), cz = pos.getZ() + 0.5D;
        double p = tick / (double) DURATION;

        // coluna de luz que cresce
        GuardianVfx.column(level, GuardianVfx.glow(), cx, cy + 0.9D, cz, 0.6D + 3.4D * p, 4, 0.14D);
        // duas hélices convergindo
        double radius = 2.1D * (1.0D - p) + 0.25D;
        double phase = tick * 0.33D;
        GuardianVfx.spiral(level, GuardianVfx.sparkle(), cx, cy + 0.1D, cz, radius, 1.6D + 1.6D * p, 1.6D, 10, phase);
        GuardianVfx.spiral(level, GuardianVfx.flare(), cx, cy + 0.1D, cz, radius, 1.6D + 1.6D * p, 1.6D, 5, phase + Math.PI);
        // runas girando no chão
        if (tick % 5 == 0) GuardianVfx.ring(level, GuardianVfx.rune(), cx, cy + 0.05D, cz, 2.3D - 1.2D * p, 6);
        // estilhaços sendo expelidos na reta final
        if (tick >= 35 && tick % 3 == 0) GuardianVfx.burst(level, GuardianVfx.shard(), cx, cy + 1.0D, cz, 3 + tick / 12, 0.1D);

        if (tick % 10 == 0) {
            EfeitosConfig.som(level, null, pos, SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.BLOCKS, 1.0F, (float) (0.5D + p * 1.3D), EfeitosConfig.Cat.RITUAL);
        }

        tick++;
        if (tick >= DURATION) {
            finish(player);
            return false;
        }
        return true;
    }

    private void finish(ServerPlayer player) {
        double cx = pos.getX() + 0.5D, cy = pos.getY(), cz = pos.getZ() + 0.5D;
        level.setBlock(pos, Blocks.AIR.defaultBlockState(), 3);

        AmethystGuardianEntity guardian = AmethystGuardianFabric.AMETHYST_GUARDIAN.create(level, EntitySpawnReason.TRIGGERED);
        if (guardian != null) {
            guardian.setPos(cx, cy + 0.15D, cz);
            guardian.setYRot(yaw);
            guardian.setXRot(0.0F);
            guardian.tame(player);
            guardian.setPersistenceRequired();
            level.addFreshEntity(guardian);
            guardian.triggerAnim("attack", "levelup");
        }
        // explosão final
        GuardianVfx.burst(level, GuardianVfx.flare(), cx, cy + 0.9D, cz, 40, 0.35D);
        GuardianVfx.burst(level, GuardianVfx.sparkle(), cx, cy + 0.9D, cz, 60, 0.22D);
        GuardianVfx.shockwave(level, GuardianVfx.glow(), cx, cy + 0.2D, cz, 40, 0.5D);
        GuardianVfx.spikes(level, cx, cy, cz, 2.3D, 14, 2.4D);
        GuardianVfx.column(level, GuardianVfx.glow(), cx, cy + 0.2D, cz, 6.0D, 16, 0.2D);
        GuardianVfx.ring(level, GuardianVfx.flare(), cx, cy + 0.1D, cz, 2.6D, 32);
        EfeitosConfig.som(level, null, pos, SoundEvents.AMETHYST_CLUSTER_BREAK, SoundSource.BLOCKS, 1.6F, 0.7F, EfeitosConfig.Cat.RITUAL);
        EfeitosConfig.som(level, null, pos, SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.BLOCKS, 1.6F, 0.6F, EfeitosConfig.Cat.RITUAL);
        player.sendSystemMessage(Component.literal("§dA Essência de Cristal despertou! Seu Amethyst Guardian foi invocado."));
    }
}
