package br.com.amethystguardian.item;

import br.com.amethystguardian.config.EfeitosConfig;

import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.GlobalPos;
import net.minecraft.core.HolderSet;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.LodestoneTracker;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.structure.Structure;

import java.util.Optional;

/**
 * Bússola do Santuário (1.9.9): clique com o botão direito para ela procurar o Santuário do Geodo mais próximo
 * (até ~1600 blocos) e passar a apontar para ele, como uma bússola de magnetita. Diz a distância na barra de ação.
 * Só funciona no mundo normal. Espera 3 s entre uma busca e outra (a busca é pesada para o servidor).
 */
public class SanctuaryCompassItem extends Item {
    private static final ResourceKey<Structure> SANTUARIO = ResourceKey.create(Registries.STRUCTURE,
            Identifier.fromNamespaceAndPath("amethystguardian", "geode_sanctuary"));

    public SanctuaryCompassItem(Properties props) { super(props); }

    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (!(level instanceof ServerLevel sl) || !(player instanceof ServerPlayer sp)) return InteractionResult.SUCCESS;
        int espera = br.com.amethystguardian.config.ServerConfig.ATUAL.esperaBussola * 20;
        if (espera > 0) sp.getCooldowns().addCooldown(stack, espera);
        if (level.dimension() != Level.OVERWORLD) {
            sp.sendSystemMessage(Component.translatable("item.amethystguardian.sanctuary_compass.dimensao").withStyle(ChatFormatting.LIGHT_PURPLE), true);
            return InteractionResult.SUCCESS;
        }
        var holder = sl.registryAccess().lookupOrThrow(Registries.STRUCTURE).get(SANTUARIO);
        if (holder.isEmpty()) return InteractionResult.SUCCESS;
        var achado = sl.getChunkSource().getGenerator().findNearestMapStructure(sl, HolderSet.direct(holder.get()), player.blockPosition(), br.com.amethystguardian.config.ServerConfig.ATUAL.buscaBussola, false);
        if (achado == null) {
            stack.remove(DataComponents.LODESTONE_TRACKER);
            sp.sendSystemMessage(Component.translatable("item.amethystguardian.sanctuary_compass.nada").withStyle(ChatFormatting.LIGHT_PURPLE), true);
            EfeitosConfig.som(level, null, player.blockPosition(), SoundEvents.AMETHYST_BLOCK_HIT, SoundSource.PLAYERS, 1.0F, 0.6F, EfeitosConfig.Cat.ARMAS);
            return InteractionResult.SUCCESS;
        }
        BlockPos alvo = achado.getFirst();
        stack.set(DataComponents.LODESTONE_TRACKER, new LodestoneTracker(Optional.of(GlobalPos.of(level.dimension(), alvo)), false));
        int dist = (int) Math.sqrt(player.blockPosition().distSqr(new BlockPos(alvo.getX(), player.getBlockY(), alvo.getZ())));
        sp.sendSystemMessage(Component.translatable("item.amethystguardian.sanctuary_compass.achou", dist).withStyle(ChatFormatting.LIGHT_PURPLE), true);
        br.com.amethystguardian.integracao.Minimapas.enviarPonto(sp, br.com.amethystguardian.integracao.Minimapas.nome(sp, "Santuário do Geodo", "Geode Sanctuary"),
                alvo, level.dimension(), 13);
        EfeitosConfig.som(level, null, player.blockPosition(), SoundEvents.AMETHYST_BLOCK_RESONATE, SoundSource.PLAYERS, 1.0F, 1.2F, EfeitosConfig.Cat.ARMAS);
        return InteractionResult.SUCCESS;
    }
}
