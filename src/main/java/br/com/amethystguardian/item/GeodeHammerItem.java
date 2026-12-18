package br.com.amethystguardian.item;

import br.com.amethystguardian.config.EfeitosConfig;
import br.com.amethystguardian.entity.GuardianVfx;
import br.com.amethystguardian.sound.AmethystSounds;
import br.com.amethystguardian.util.Empurrao;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.TamableAnimal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;

/**
 * Martelo de Geodo (1.9.18): feito com Núcleos de Geodo, a arma do Guardião de Geodo nas mãos do jogador.
 * Golpe pesado e lento; clique direito = Pisão de Geodo (como o do Guardião): uma onda que fere e joga para cima
 * tudo num raio de 4 blocos. Recarga de 8 s, gasta 3 de durabilidade.
 */
public class GeodeHammerItem extends Item {
    public GeodeHammerItem(Properties properties) { super(properties); }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (!player.onGround()) return InteractionResult.PASS;            // o pisão precisa de chão
        if (level instanceof ServerLevel server) {
            double x = player.getX(), y = player.getY(), z = player.getZ();
            EfeitosConfig.som(server, null, x, y, z, AmethystSounds.GOLEM_SMASH, SoundSource.PLAYERS, 1.3F, 1.1F, EfeitosConfig.Cat.ARMAS);
            for (int anel = 1; anel <= 4; anel++) {
                GuardianVfx.ring(server, GuardianVfx.shard(), x, y + 0.15D, z, anel, 10 + anel * 6);
            }
            EfeitosConfig.particulas(server, new BlockParticleOption(ParticleTypes.BLOCK, Blocks.AMETHYST_BLOCK.defaultBlockState()),
                    x, y + 0.1D, z, 60, 2.0D, 0.1D, 2.0D, 0.2D);
            for (LivingEntity e : server.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(4.0D, 1.5D, 4.0D),
                    e -> e != player && e.isAlive() && e.onGround()
                            && !(e instanceof TamableAnimal t && t.isOwnedBy(player))
                            && !(e instanceof Player p && (p.isCreative() || p.isSpectator())))) {
                double dist = Math.sqrt(e.distanceToSqr(x, y, z));
                e.hurtServer(server, server.damageSources().playerAttack(player), (float) Math.max(4.0D, 9.0D - dist * 1.2D));
                Empurrao.afastar(e, 0.6D, x, z);
                e.setDeltaMovement(e.getDeltaMovement().add(0.0D, 0.55D, 0.0D));
                Empurrao.sincronizar(e);
            }
            player.getCooldowns().addCooldown(stack, 160);
            stack.hurtAndBreak(3, player, hand == InteractionHand.MAIN_HAND ? EquipmentSlot.MAINHAND : EquipmentSlot.OFFHAND);
        }
        return InteractionResult.SUCCESS;
    }
}
