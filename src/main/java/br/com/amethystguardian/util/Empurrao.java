package br.com.amethystguardian.util;

import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;

/**
 * Empurrões no lugar do antigo LivingEntity#knockback(força, x, z) e do campo hurtMarked,
 * que mudaram/sumiram no Minecraft 26.3.
 */
public final class Empurrao {
    private Empurrao() {}

    /** Joga a entidade para longe do ponto (deX, deZ), como o knockback vanilla. */
    public static void afastar(LivingEntity e, double forca, double deX, double deZ) {
        double dx = e.getX() - deX, dz = e.getZ() - deZ;
        double len = Math.sqrt(dx * dx + dz * dz);
        if (len < 1.0E-4D) { dx = 0.0D; dz = 0.0D; } else { dx /= len; dz /= len; }
        Vec3 v = e.getDeltaMovement();
        double y = e.onGround() ? Math.min(0.4D, v.y / 2.0D + forca) : v.y;
        e.setDeltaMovement(v.x / 2.0D + dx * forca, y, v.z / 2.0D + dz * forca);
        sincronizar(e);
    }

    /** Jogadores precisam receber o movimento novo na hora (mobs já são sincronizados pelo servidor). */
    public static void sincronizar(Entity e) {
        if (e instanceof ServerPlayer sp) sp.connection.send(new ClientboundSetEntityMotionPacket(sp));
    }
}
