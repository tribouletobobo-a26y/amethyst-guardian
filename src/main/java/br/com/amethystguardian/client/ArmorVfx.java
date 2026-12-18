package br.com.amethystguardian.client;

import br.com.amethystguardian.config.EfeitosConfig;

import br.com.amethystguardian.AmethystGuardianFabric;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.minecraft.client.Minecraft;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;

/**
 * VFX das armaduras (1.8.8), só no cliente, saindo das partes certas do corpo:
 * capacete = faíscas subindo da coroa/leque; peitoral = brilhos dos cristais dos ombros e da gema do peito;
 * calças = lampejo nas joelheiras; botas = lascas de cristal a cada passo. Cada conjunto tem a sua cor de partícula.
 * (O efeito do conjunto completo continua no servidor, em AmethystItems.)
 */
public final class ArmorVfx {
    private ArmorVfx() {}

    public static void init() {
        ClientTickEvents.END_CLIENT_TICK.register(ArmorVfx::tick);
    }

    private static ParticleOptions brilho(int set) {
        return switch (set) {
            case 1 -> AmethystGuardianFabric.AMETHYST_FLARE;      // prismática
            case 2 -> ParticleTypes.PORTAL;                        // abissal
            case 3 -> ParticleTypes.WAX_ON;                        // régia (dourado)
            default -> AmethystGuardianFabric.AMETHYST_SPARKLE;   // ametista
        };
    }

    private static void tick(Minecraft mc) {
        if (!GuardianClientOptions.vfxArmadura()) return;
        if (mc.level == null || mc.isPaused()) return;
        RandomSource r = mc.level.getRandom();
        for (Player p : mc.level.players()) {
            if (p.isInvisible() || (mc.player != null && p.distanceToSqr(mc.player) > 48 * 48)) continue;
            boolean eu = p == mc.player && mc.options.getCameraType().isFirstPerson();
            double yaw = Math.toRadians(p.yBodyRot);
            Vec3 frente = new Vec3(-Math.sin(yaw), 0, Math.cos(yaw)), direita = new Vec3(-Math.cos(yaw), 0, -Math.sin(yaw));
            Vec3 base = p.position();
            double alt = p.isCrouching() ? 0.85 : 1.0;
            // capacete: faíscas subindo do leque/coroa
            int s = AmethystArmorRenderLayer.wornSet(p, 0);
            if (s >= 0 && !eu && r.nextInt(5) == 0) {
                Vec3 c = base.add(0, 2.15 * alt + r.nextDouble() * 0.3, 0).add(direita.scale((r.nextDouble() - 0.5) * 0.6));
                EfeitosConfig.particula(mc.level, brilho(s), c.x, c.y, c.z, 0, 0.02, 0);
            }
            // peitoral: cristais dos ombros e a gema do peito
            s = AmethystArmorRenderLayer.wornSet(p, 1);
            if (s >= 0 && r.nextInt(4) == 0) {
                double lado = r.nextBoolean() ? 0.42 : -0.42;
                Vec3 c = base.add(0, 1.55 * alt + r.nextDouble() * 0.25, 0).add(direita.scale(lado)).add(frente.scale((r.nextDouble() - 0.5) * 0.2));
                EfeitosConfig.particula(mc.level, brilho(s), c.x, c.y, c.z, direita.x * lado * 0.03, 0.015, direita.z * lado * 0.03);
                if (!eu && r.nextInt(6) == 0) {
                    Vec3 g = base.add(0, 1.2 * alt, 0).add(frente.scale(0.22));
                    EfeitosConfig.particula(mc.level, AmethystGuardianFabric.AMETHYST_GLOW, g.x, g.y, g.z, frente.x * 0.01, 0.005, frente.z * 0.01);
                }
            }
            // calças: lampejo nas joelheiras
            s = AmethystArmorRenderLayer.wornSet(p, 2);
            if (s >= 0 && r.nextInt(14) == 0) {
                Vec3 c = base.add(0, 0.42 * alt, 0).add(frente.scale(0.2)).add(direita.scale(r.nextBoolean() ? 0.12 : -0.12));
                EfeitosConfig.particula(mc.level, brilho(s), c.x, c.y, c.z, 0, 0.01, 0);
            }
            // botas: lascas de cristal quando anda no chão
            s = AmethystArmorRenderLayer.wornSet(p, 3);
            if (s >= 0 && p.onGround() && p.getDeltaMovement().horizontalDistanceSqr() > 0.002 && r.nextInt(3) == 0) {
                Vec3 c = base.add(direita.scale(r.nextBoolean() ? 0.13 : -0.13)).add(0, 0.05, 0);
                EfeitosConfig.particula(mc.level, AmethystGuardianFabric.AMETHYST_SHARD, c.x, c.y, c.z, (r.nextDouble() - 0.5) * 0.04, 0.06, (r.nextDouble() - 0.5) * 0.04);
            }
        }
    }
}
