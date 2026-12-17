package br.com.amethystguardian.item;

import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Machado, pá e enxada de ametista (1.8.9): descascar troncos, fazer caminho e arar a terra, como as ferramentas do jogo.
 * Na 26.3 as ferramentas criadas com Item.Properties.axe/shovel/hoe não fazem isso sozinhas.
 */
public final class ToolActions {
    private ToolActions() {}

    public static void init() {
        UseBlockCallback.EVENT.register((player, level, hand, hit) -> {
            ItemStack stack = player.getItemInHand(hand);
            boolean machado = stack.is(WardenAmethystItems.AMETHYST_AXE), pa = stack.is(WardenAmethystItems.AMETHYST_SHOVEL),
                    enxada = stack.is(WardenAmethystItems.AMETHYST_HOE);
            if (!machado && !pa && !enxada) return InteractionResult.PASS;
            BlockPos pos = hit.getBlockPos();
            BlockState atual = level.getBlockState(pos);
            BlockState novo = null; SoundEvent som = null;
            if (machado) { novo = descascado(atual); som = SoundEvents.AXE_STRIP.value(); }
            else if (pa) {
                if (hit.getDirection() != Direction.DOWN && level.getBlockState(pos.above()).isAir() && (atual.is(Blocks.GRASS_BLOCK) || atual.is(Blocks.DIRT)
                        || atual.is(Blocks.COARSE_DIRT) || atual.is(Blocks.PODZOL) || atual.is(Blocks.MYCELIUM) || atual.is(Blocks.ROOTED_DIRT))) {
                    novo = Blocks.DIRT_PATH.defaultBlockState(); som = SoundEvents.SHOVEL_FLATTEN.value();
                }
            } else {
                if (hit.getDirection() != Direction.DOWN && level.getBlockState(pos.above()).isAir()) {
                    if (atual.is(Blocks.GRASS_BLOCK) || atual.is(Blocks.DIRT) || atual.is(Blocks.DIRT_PATH)) novo = Blocks.FARMLAND.defaultBlockState();
                    else if (atual.is(Blocks.COARSE_DIRT) || atual.is(Blocks.ROOTED_DIRT)) novo = Blocks.DIRT.defaultBlockState();
                    som = SoundEvents.HOE_TILL.value();
                }
            }
            if (novo == null) return InteractionResult.PASS;
            level.playSound(player, pos, som, SoundSource.BLOCKS, 1.0F, 1.0F);
            if (!level.isClientSide()) {
                level.setBlock(pos, novo, Block.UPDATE_ALL_IMMEDIATE);
                stack.hurtAndBreak(1, player, hand == net.minecraft.world.InteractionHand.MAIN_HAND ? net.minecraft.world.entity.EquipmentSlot.MAINHAND : net.minecraft.world.entity.EquipmentSlot.OFFHAND);
            }
            return InteractionResult.SUCCESS;
        });
    }

    /** tronco/madeira/caule/hifas -> versão descascada (mesmo eixo), procurando "stripped_" + nome no registro */
    private static BlockState descascado(BlockState atual) {
        Identifier id = BuiltInRegistries.BLOCK.getKey(atual.getBlock());
        String p = id.getPath();
        if (p.startsWith("stripped_") || !(p.endsWith("_log") || p.endsWith("_wood") || p.endsWith("_stem") || p.endsWith("_hyphae") || p.equals("bamboo_block")))
            return null;
        Identifier alvo = Identifier.fromNamespaceAndPath(id.getNamespace(), "stripped_" + p);
        if (!BuiltInRegistries.BLOCK.containsKey(alvo)) return null;
        BlockState novo = BuiltInRegistries.BLOCK.getValue(alvo).defaultBlockState();
        if (atual.hasProperty(RotatedPillarBlock.AXIS) && novo.hasProperty(RotatedPillarBlock.AXIS))
            novo = novo.setValue(RotatedPillarBlock.AXIS, atual.getValue(RotatedPillarBlock.AXIS));
        return novo;
    }
}
