package br.com.amethystguardian.entity;

import br.com.amethystguardian.config.EfeitosConfig;

import br.com.amethystguardian.AmethystGuardianFabric;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.phys.Vec3;

import java.util.concurrent.ThreadLocalRandom;

/**
 * Padrões de partículas dos efeitos do Guardião (somente servidor).
 * Convenção do Minecraft: com count = 0, (dx,dy,dz) vira a VELOCIDADE da partícula e speed a multiplica.
 */
public final class GuardianVfx {
    private GuardianVfx() {}

    public static ParticleOptions sparkle() { return AmethystGuardianFabric.AMETHYST_SPARKLE; }
    public static ParticleOptions flare() { return AmethystGuardianFabric.AMETHYST_FLARE; }
    public static ParticleOptions shard() { return AmethystGuardianFabric.AMETHYST_SHARD; }
    public static ParticleOptions glow() { return AmethystGuardianFabric.AMETHYST_GLOW; }
    public static ParticleOptions rune() { return AmethystGuardianFabric.AMETHYST_RUNE; }

    /** Anel parado. */
    public static void ring(ServerLevel s, ParticleOptions p, double x, double y, double z, double r, int n) {
        for (int i = 0; i < n; i++) {
            double a = Math.PI * 2.0D * i / n;
            EfeitosConfig.particulas(s, p, x + Math.cos(a) * r, y, z + Math.sin(a) * r, 1, 0.0D, 0.0D, 0.0D, 0.0D);
        }
    }

    /** Onda de choque: partículas partem do centro e se espalham horizontalmente. */
    public static void shockwave(ServerLevel s, ParticleOptions p, double x, double y, double z, int n, double speed) {
        for (int i = 0; i < n; i++) {
            double a = Math.PI * 2.0D * i / n;
            EfeitosConfig.particulas(s, p, x, y, z, 0, Math.cos(a), 0.02D, Math.sin(a), speed);
        }
    }

    /** Explosão esférica de partículas. */
    public static void burst(ServerLevel s, ParticleOptions p, double x, double y, double z, int n, double speed) {
        ThreadLocalRandom rnd = ThreadLocalRandom.current();
        for (int i = 0; i < n; i++) {
            double dx = rnd.nextGaussian(), dy = rnd.nextGaussian(), dz = rnd.nextGaussian();
            double len = Math.max(1.0E-3D, Math.sqrt(dx * dx + dy * dy + dz * dz));
            EfeitosConfig.particulas(s, p, x, y, z, 0, dx / len, dy / len, dz / len, speed);
        }
    }

    /** Espiral ascendente (hélice). */
    public static void spiral(ServerLevel s, ParticleOptions p, double x, double y, double z,
                              double radius, double height, double turns, int n, double phase) {
        for (int i = 0; i < n; i++) {
            double t = i / (double) Math.max(1, n - 1);
            double a = phase + t * turns * Math.PI * 2.0D;
            EfeitosConfig.particulas(s, p, x + Math.cos(a) * radius, y + t * height, z + Math.sin(a) * radius,
                    1, 0.0D, 0.0D, 0.0D, 0.0D);
        }
    }

    /** Coluna vertical. */
    public static void column(ServerLevel s, ParticleOptions p, double x, double y, double z,
                              double height, int n, double spread) {
        for (int i = 0; i < n; i++) {
            double t = i / (double) Math.max(1, n - 1);
            EfeitosConfig.particulas(s, p, x, y + t * height, z, 1, spread, 0.0D, spread, 0.0D);
        }
    }

    /** Raio entre dois pontos. */
    public static void beam(ServerLevel s, ParticleOptions p, Vec3 a, Vec3 b, double spacing) {
        Vec3 d = b.subtract(a);
        double len = d.length();
        if (len < 1.0E-3D) return;
        Vec3 step = d.scale(spacing / len);
        int n = (int) Math.min(80, len / spacing);
        for (int i = 0; i <= n; i++) {
            EfeitosConfig.particulas(s, p, a.x + step.x * i, a.y + step.y * i, a.z + step.z * i, 1, 0.0D, 0.0D, 0.0D, 0.0D);
        }
    }

    /** Cristais "brotando" do chão num anel: linhas verticais de estilhaços. */
    public static void spikes(ServerLevel s, double x, double y, double z, double radius, int count, double height) {
        for (int i = 0; i < count; i++) {
            double a = Math.PI * 2.0D * i / count + (i % 2) * 0.2D;
            double r = radius * (0.55D + 0.45D * ((i * 37) % 10) / 10.0D);
            double h = height * (0.6D + 0.4D * ((i * 53) % 10) / 10.0D);
            for (int k = 0; k < 4; k++) {
                EfeitosConfig.particulas(s, shard(), x + Math.cos(a) * r, y + h * k / 3.0D, z + Math.sin(a) * r,
                        0, 0.0D, 1.0D, 0.0D, 0.06D);
            }
            EfeitosConfig.particulas(s, flare(), x + Math.cos(a) * r, y + h, z + Math.sin(a) * r, 1, 0.0D, 0.0D, 0.0D, 0.0D);
        }
    }
}
