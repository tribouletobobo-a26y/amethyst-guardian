package br.com.amethystguardian.block;

import br.com.amethystguardian.config.EfeitosConfig;

import br.com.amethystguardian.AmethystGuardianFabric;
import br.com.amethystguardian.entity.GuardianVfx;
import br.com.amethystguardian.sound.AmethystSounds;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import java.util.function.Function;

/**
 * Estruturas e Decoração do Conjunto de Ametista: Altar, Pilar, Braseiro, Estandarte e Trono.
 * Modelos 3D em models/block/*.json (projetos editáveis em blockbench/colosso_ametista/*.bbmodel).
 */
public final class WardenAmethystBlocks {
    private WardenAmethystBlocks() {}

    private static Identifier id(String p) { return Identifier.fromNamespaceAndPath(AmethystGuardianFabric.MOD_ID, p); }

    // ------------------------------------------------------------------ tipos de bloco
    /** Tipo de efeito visual contínuo de cada bloco decorativo. */
    public enum Fx { ALTAR, PILLAR, BRAZIER, BANNER, THRONE }

    /** Bloco sem direção (altar, pilar, braseiro). */
    public static class DecorBlock extends Block {
        private final Fx fx;
        private final VoxelShape shape;

        public DecorBlock(Properties p, Fx fx, VoxelShape shape) {
            super(p);
            this.fx = fx;
            this.shape = shape;
        }

        @Override
        protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext ctx) {
            return shape;
        }

        @Override
        public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
            decorParticles(fx, level, pos, random);
        }
    }

    /** Bloco que vira para o jogador ao ser colocado (estandarte, trono). */
    public static class FacingDecorBlock extends HorizontalDirectionalBlock {
        private final Fx fx;
        private final VoxelShape shape;

        public FacingDecorBlock(Properties p, Fx fx, VoxelShape shape) {
            super(p);
            this.fx = fx;
            this.shape = shape;
            registerDefaultState(this.stateDefinition.any().setValue(FACING, Direction.NORTH));
        }

        @Override
        protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
            builder.add(FACING);
        }

        @Override
        public BlockState getStateForPlacement(BlockPlaceContext ctx) {
            return defaultBlockState().setValue(FACING, ctx.getHorizontalDirection().getOpposite());
        }

        @Override
        protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext ctx) {
            return shape;
        }

        @Override
        public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
            decorParticles(fx, level, pos, random);
        }
    }

    // ------------------------------------------------------------------ registro
    public static final List<Item> ITEMS = new ArrayList<>();

    private static <B extends Block> B register(String name, Function<BlockBehaviour.Properties, B> factory, BlockBehaviour.Properties props) {
        ResourceKey<Block> key = ResourceKey.create(Registries.BLOCK, id(name));
        B block = Registry.register(BuiltInRegistries.BLOCK, key, factory.apply(props.setId(key)));
        ResourceKey<Item> itemKey = ResourceKey.create(Registries.ITEM, id(name));
        Item item = Registry.register(BuiltInRegistries.ITEM, itemKey,
                new BlockItem(block, new Item.Properties().setId(itemKey).useBlockDescriptionPrefix()));
        ITEMS.add(item);
        return block;
    }

    private static BlockBehaviour.Properties base(int light) {
        return BlockBehaviour.Properties.of().strength(2.0F, 6.0F).sound(SoundType.AMETHYST)
                .lightLevel(s -> light).noOcclusion();
    }

    public static final Block ALTAR = register("amethyst_altar",
            p -> new DecorBlock(p, Fx.ALTAR, Block.box(0, 0, 0, 16, 14, 16)), base(9));
    public static final Block PILLAR = register("amethyst_pillar",
            p -> new DecorBlock(p, Fx.PILLAR, Block.box(1, 0, 1, 15, 16, 15)), base(5));
    public static final Block BRAZIER = register("amethyst_brazier",
            p -> new DecorBlock(p, Fx.BRAZIER, Block.box(2, 0, 2, 14, 12, 14)), base(15));
    public static final Block STANDARD = register("amethyst_standard",
            p -> new FacingDecorBlock(p, Fx.BANNER, Block.box(5, 0, 5, 11, 16, 11)), base(6));
    public static final Block THRONE = register("amethyst_throne",
            p -> new FacingDecorBlock(p, Fx.THRONE, Block.box(0, 0, 0, 16, 16, 16)), base(7));

    // ------------------------------------------------------------------ blocos de construção (decoração dos santuários)
    private static BlockBehaviour.Properties pedra() {
        return BlockBehaviour.Properties.of().strength(1.5F, 6.0F).sound(SoundType.AMETHYST).requiresCorrectToolForDrops();
    }

    public static final Block BRICKS = register("amethyst_bricks", Block::new, pedra());
    public static final Block BRICK_STAIRS = register("amethyst_brick_stairs",
            p -> new net.minecraft.world.level.block.StairBlock(BRICKS.defaultBlockState(), p), pedra());
    public static final Block BRICK_SLAB = register("amethyst_brick_slab", net.minecraft.world.level.block.SlabBlock::new, pedra());
    public static final Block POLISHED = register("polished_amethyst", Block::new, pedra());
    public static final Block CHISELED = register("chiseled_amethyst", Block::new, pedra());
    public static final Block GEODE = register("geode_amethyst", Block::new, pedra());
    public static final Block LANTERN = register("amethyst_lantern", net.minecraft.world.level.block.LanternBlock::new,
            BlockBehaviour.Properties.of().strength(3.5F).sound(SoundType.LANTERN).lightLevel(s -> 15).noOcclusion());
    // 1.8.5: mais blocos para a decoração das salas e corredores
    public static final Block TILES = register("amethyst_tiles", Block::new, pedra());
    public static final Block CRACKED_BRICKS = register("cracked_amethyst_bricks", Block::new, pedra());
    public static final Block BRICK_WALL = register("amethyst_brick_wall", net.minecraft.world.level.block.WallBlock::new, pedra().forceSolidOn());
    public static final Block POLISHED_PILLAR = register("polished_amethyst_pillar", net.minecraft.world.level.block.RotatedPillarBlock::new, pedra());
    public static final Block CRYSTAL_LAMP = register("crystal_lamp", Block::new,
            BlockBehaviour.Properties.of().strength(1.5F).sound(SoundType.AMETHYST).lightLevel(s -> 15));
    public static final Block BOOKSHELF = register("amethyst_bookshelf", Block::new,
            BlockBehaviour.Properties.of().strength(1.5F).sound(SoundType.AMETHYST));

    // ------------------------------------------------------------------ VFX/SFX contínuos (cliente)
    static void decorParticles(Fx fx, Level level, BlockPos pos, RandomSource r) {
        double cx = pos.getX() + 0.5D, cy = pos.getY(), cz = pos.getZ() + 0.5D;
        long t = level.getGameTime();
        switch (fx) {
            case ALTAR -> {
                if (r.nextInt(2) == 0)
                    EfeitosConfig.particula(level, AmethystGuardianFabric.AMETHYST_SPARKLE, cx + (r.nextDouble() - 0.5D) * 0.5D,
                            cy + 1.0D + r.nextDouble() * 0.4D, cz + (r.nextDouble() - 0.5D) * 0.5D, 0.0D, 0.03D, 0.0D);
                double a = t * 0.08D;
                EfeitosConfig.particula(level, AmethystGuardianFabric.AMETHYST_FLARE, cx + Math.cos(a) * 0.75D, cy + 1.1D, cz + Math.sin(a) * 0.75D, 0, 0, 0);
                if (t % 30 == 0) EfeitosConfig.particula(level, AmethystGuardianFabric.AMETHYST_RUNE, cx, cy + 0.9D, cz, 0, 0, 0);
            }
            case PILLAR -> {
                if (r.nextInt(6) == 0)
                    EfeitosConfig.particula(level, AmethystGuardianFabric.AMETHYST_GLOW, cx + (r.nextDouble() - 0.5D) * 0.7D,
                            cy + r.nextDouble(), cz + (r.nextDouble() - 0.5D) * 0.7D, 0.0D, 0.015D, 0.0D);
            }
            case BRAZIER -> {
                for (int i = 0; i < 2; i++)
                    EfeitosConfig.particula(level, AmethystGuardianFabric.AMETHYST_FLARE, cx + (r.nextDouble() - 0.5D) * 0.4D,
                            cy + 0.85D, cz + (r.nextDouble() - 0.5D) * 0.4D, 0.0D, 0.05D + r.nextDouble() * 0.04D, 0.0D);
                if (r.nextInt(3) == 0)
                    EfeitosConfig.particula(level, AmethystGuardianFabric.AMETHYST_SPARKLE, cx, cy + 1.3D, cz,
                            (r.nextDouble() - 0.5D) * 0.04D, 0.08D, (r.nextDouble() - 0.5D) * 0.04D);
                if (r.nextInt(50) == 0)
                    level.playLocalSound(cx, cy + 0.7D, cz, AmethystSounds.BRAZIER_AMBIENT, SoundSource.BLOCKS,
                            0.6F, 0.9F + r.nextFloat() * 0.2F, false);
            }
            case BANNER -> {
                if (r.nextInt(5) == 0)
                    EfeitosConfig.particula(level, AmethystGuardianFabric.AMETHYST_SPARKLE, cx + (r.nextDouble() - 0.5D) * 0.8D,
                            cy + 0.5D + r.nextDouble() * 1.2D, cz + (r.nextDouble() - 0.5D) * 0.3D, 0.0D, -0.01D, 0.0D);
            }
            case THRONE -> {
                if (r.nextInt(3) == 0)
                    EfeitosConfig.particula(level, AmethystGuardianFabric.AMETHYST_SPARKLE, cx + (r.nextDouble() - 0.5D) * 0.8D,
                            cy + 1.8D + r.nextDouble() * 0.2D, cz + (r.nextDouble() - 0.5D) * 0.8D, 0.0D, 0.02D, 0.0D);
            }
        }
    }

    // ------------------------------------------------------------------ interação (servidor)
    /** Assentos invisíveis criados pelo trono; removidos quando o jogador levanta. */
    private static final List<Display.ItemDisplay> SEATS = new ArrayList<>();

    public static void init() {
        UseBlockCallback.EVENT.register((player, level, hand, hit) -> {
            BlockPos pos = hit.getBlockPos();
            BlockState state = level.getBlockState(pos);
            if (state.is(THRONE)) return sit(player, level, pos);
            if (state.is(ALTAR)) return offer(player, level, pos, player.getItemInHand(hand));
            return InteractionResult.PASS;
        });
        ServerTickEvents.END_SERVER_TICK.register(WardenAmethystBlocks::tickSeats);
    }

    private static InteractionResult sit(Player player, Level level, BlockPos pos) {
        if (player.isShiftKeyDown() || player.isPassenger()) return InteractionResult.PASS;
        if (!(level instanceof ServerLevel server)) return InteractionResult.SUCCESS;
        Display.ItemDisplay seat = new Display.ItemDisplay(net.minecraft.world.entity.EntityTypes.ITEM_DISPLAY, server);
        seat.setPos(pos.getX() + 0.5D, pos.getY() + 0.45D, pos.getZ() + 0.5D);
        server.addFreshEntity(seat);
        if (!player.startRiding(seat)) {
            seat.discard();
            return InteractionResult.FAIL;
        }
        SEATS.add(seat);
        if (player instanceof net.minecraft.server.level.ServerPlayer sp) br.com.amethystguardian.boss.ColossusBoss.award(sp, "throne");
        EfeitosConfig.som(server, null, pos, AmethystSounds.THRONE_SIT, SoundSource.BLOCKS, 1.0F, 1.0F, EfeitosConfig.Cat.RITUAL);
        GuardianVfx.ring(server, GuardianVfx.flare(), pos.getX() + 0.5D, pos.getY() + 1.8D, pos.getZ() + 0.5D, 0.6D, 12);
        player.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 200, 0, true, true, true));
        return InteractionResult.SUCCESS;
    }

    private static void tickSeats(MinecraftServer server) {
        Iterator<Display.ItemDisplay> it = SEATS.iterator();
        while (it.hasNext()) {
            Display.ItemDisplay seat = it.next();
            boolean onThrone = seat.level().getBlockState(seat.blockPosition()).is(THRONE);
            if (seat.isRemoved() || seat.getPassengers().isEmpty() || !onThrone) {
                seat.ejectPassengers();
                seat.discard();
                it.remove();
            } else if (seat.level() instanceof ServerLevel s && s.getGameTime() % 20 == 0) {
                EfeitosConfig.particulas(s, GuardianVfx.sparkle(), seat.getX(), seat.getY() + 1.6D, seat.getZ(), 2, 0.3D, 0.2D, 0.3D, 0.0D);
            }
        }
    }

    /** Altar: oferecer um Fragmento de Ametista concede Força II e Regeneração por 60 s. */
    private static InteractionResult offer(Player player, Level level, BlockPos pos, ItemStack held) {
        if (held.is(br.com.amethystguardian.item.WardenAmethystItems.GEODE_SEAL)) {
            if (!(level instanceof ServerLevel server) || !(player instanceof net.minecraft.server.level.ServerPlayer sp)) return InteractionResult.SUCCESS;
            if (br.com.amethystguardian.boss.ColossusBoss.startRitual(server, pos, sp) && !player.getAbilities().instabuild) held.shrink(1);
            return InteractionResult.SUCCESS;
        }
        if (!held.is(br.com.amethystguardian.item.WardenAmethystItems.AMETHYST_FRAGMENT)) {
            if (!level.isClientSide() && held.isEmpty())
                player.sendSystemMessage(Component.literal("§dOfereça um §fFragmento de Ametista§d (bênção) ou um §5Selo do Geodo§d (invoca o Colosso)."));
            return InteractionResult.PASS;
        }
        if (!(level instanceof ServerLevel server)) return InteractionResult.SUCCESS;
        if (!player.getAbilities().instabuild) held.shrink(1);
        player.addEffect(new MobEffectInstance(MobEffects.STRENGTH, 1200, 1));
        player.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 1200, 0));
        double x = pos.getX() + 0.5D, y = pos.getY() + 1.0D, z = pos.getZ() + 0.5D;
        GuardianVfx.shockwave(server, GuardianVfx.flare(), x, y, z, 24, 0.25D);
        GuardianVfx.burst(server, GuardianVfx.shard(), x, y + 0.5D, z, 20, 0.2D);
        GuardianVfx.ring(server, GuardianVfx.rune(), x, pos.getY() + 0.05D, z, 1.4D, 10);
        EfeitosConfig.som(server, null, pos, AmethystSounds.ARCANE_CAST, SoundSource.BLOCKS, 1.0F, 0.8F, EfeitosConfig.Cat.RITUAL);
        player.sendSystemMessage(Component.literal("§dO altar aceita sua oferenda: §fForça II §de §fRegeneração§d por 60 s."));
        return InteractionResult.SUCCESS;
    }
}
