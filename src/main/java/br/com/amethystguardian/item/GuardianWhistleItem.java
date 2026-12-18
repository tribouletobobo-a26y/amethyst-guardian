package br.com.amethystguardian.item;

import br.com.amethystguardian.config.EfeitosConfig;
import br.com.amethystguardian.entity.AmethystGuardianEntity;
import br.com.amethystguardian.entity.GuardianVfx;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * Apito de Osso Cristalizado (1.9.18): chama o seu Guardião de Ametista para perto de você, de qualquer distância,
 * desde que ele esteja na mesma dimensão e carregado. Recarga de 30 s, 64 usos.
 */
public class GuardianWhistleItem extends Item {
    public GuardianWhistleItem(Properties properties) { super(properties); }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (!(level instanceof ServerLevel server) || !(player instanceof ServerPlayer sp)) return InteractionResult.SUCCESS;
        EfeitosConfig.som(server, null, player.getX(), player.getY(), player.getZ(), SoundEvents.AMETHYST_BLOCK_RESONATE,
                SoundSource.PLAYERS, 1.4F, 1.8F, EfeitosConfig.Cat.GUARDIAO);
        AmethystGuardianEntity guardiao = null;
        double melhor = Double.MAX_VALUE;
        for (var e : server.getAllEntities()) {
            if (e instanceof AmethystGuardianEntity g && g.isAlive() && g.isOwnedBy(player)) {
                double d = g.distanceToSqr(player);
                if (d < melhor) { melhor = d; guardiao = g; }
            }
        }
        if (guardiao == null) {
            sp.sendSystemMessage(Component.translatable("item.amethystguardian.guardian_whistle.nada").withStyle(ChatFormatting.GRAY), true);
            player.getCooldowns().addCooldown(stack, 20);
            return InteractionResult.SUCCESS;
        }
        GuardianVfx.burst(server, GuardianVfx.shard(), guardiao.getX(), guardiao.getY() + 1.0D, guardiao.getZ(), 16, 0.3D);
        Vec3 atras = player.position().add(player.getLookAngle().multiply(-1.5D, 0.0D, -1.5D)).add(0.0D, 0.5D, 0.0D);
        guardiao.teleportTo(atras.x, atras.y, atras.z);
        guardiao.getNavigation().stop();
        GuardianVfx.burst(server, GuardianVfx.shard(), atras.x, atras.y + 1.0D, atras.z, 16, 0.3D);
        EfeitosConfig.som(server, null, atras.x, atras.y, atras.z, SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.NEUTRAL, 1.0F, 1.3F, EfeitosConfig.Cat.GUARDIAO);
        sp.sendSystemMessage(Component.translatable("item.amethystguardian.guardian_whistle.veio").withStyle(ChatFormatting.LIGHT_PURPLE), true);
        player.getCooldowns().addCooldown(stack, 600);
        stack.hurtAndBreak(1, player, hand == InteractionHand.MAIN_HAND ? EquipmentSlot.MAINHAND : EquipmentSlot.OFFHAND);
        return InteractionResult.SUCCESS;
    }
}
