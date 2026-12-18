package br.com.amethystguardian.boss;

import br.com.amethystguardian.config.EfeitosConfig;

import br.com.amethystguardian.AmethystGuardianFabric;
import br.com.amethystguardian.entity.GuardianVfx;
import br.com.amethystguardian.sound.AmethystSounds;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.event.player.UseItemCallback;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.minecraft.advancements.AdvancementHolder;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Registry;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;

/** Registro do Colosso de Ametista, ritual de invocação no Altar, Coração de Ametista e conquistas por código. */
public final class ColossusBoss {
    private ColossusBoss() {}

    private static Identifier id(String p) { return Identifier.fromNamespaceAndPath(AmethystGuardianFabric.MOD_ID, p); }

    public static final EntityType<AmethystColossusEntity> AMETHYST_COLOSSUS = Registry.register(
            BuiltInRegistries.ENTITY_TYPE, id("amethyst_colossus"),
            EntityType.Builder.<AmethystColossusEntity>of(AmethystColossusEntity::new, MobCategory.MONSTER)
                    .sized(2.2F, 2.8F)
                    .fireImmune()
                    .clientTrackingRange(10)
                    .build(ResourceKey.create(Registries.ENTITY_TYPE, id("amethyst_colossus"))));

    // ------------------------------------------------------------------ conquistas concedidas por código
    /** Concede o critério "code" da conquista amethystguardian:ametista/&lt;path&gt;. */
    public static void award(ServerPlayer player, String path) {
        MinecraftServer server = ((ServerLevel) player.level()).getServer();
        AdvancementHolder holder = server.getAdvancements().get(id("ametista/" + path));
        if (holder != null) player.getAdvancements().award(holder, "code");
    }

    // ------------------------------------------------------------------ ritual no Altar
    private static final int RITUAL_TICKS = 120;
    private record Ritual(ServerLevel level, BlockPos altar, ServerPlayer player, int[] tick) {}
    private static final List<Ritual> RITUALS = new ArrayList<>();

    /** Chamado pelo Altar de Ametista ao receber um Selo do Geodo. */
    public static boolean startRitual(ServerLevel level, BlockPos altar, ServerPlayer player) {
        for (Ritual r : RITUALS) if (r.altar().equals(altar)) return false;
        if (!level.getEntitiesOfClass(AmethystColossusEntity.class, player.getBoundingBox().inflate(96.0D), AmethystColossusEntity::isAlive).isEmpty()) {
            player.sendSystemMessage(Component.literal("§5Um Colosso de Ametista já está desperto por perto."));
            return false;
        }
        RITUALS.add(new Ritual(level, altar.immutable(), player, new int[]{0}));
        EfeitosConfig.som(level, null, altar, AmethystSounds.COLOSSUS_RITUAL, SoundSource.HOSTILE, 2.0F, 1.0F, EfeitosConfig.Cat.CHEFE);
        player.sendSystemMessage(Component.literal("§5O Selo do Geodo se parte... §do chão treme sob o altar."));
        award(player, "colossus_summon");
        return true;
    }

    private static void tickRituals(MinecraftServer server) {
        Iterator<Ritual> it = RITUALS.iterator();
        while (it.hasNext()) {
            Ritual r = it.next();
            int t = ++r.tick()[0];
            ServerLevel level = r.level();
            double x = r.altar().getX() + 0.5D, y = r.altar().getY() + 1.0D, z = r.altar().getZ() + 0.5D;
            double radius = 1.0D + t / 30.0D;
            if (t % 5 == 0) GuardianVfx.ring(level, GuardianVfx.rune(), x, r.altar().getY() + 0.05D, z, radius, 10 + t / 10);
            if (t % 2 == 0) {
                double a = t * 0.25D;
                for (int k = 0; k < 4; k++) {
                    double b = a + k * Math.PI / 2.0D;
                    EfeitosConfig.particulas(level, GuardianVfx.flare(), x + Math.cos(b) * 2.5D, y + t / 60.0D, z + Math.sin(b) * 2.5D, 1, 0, 0, 0, 0);
                }
                EfeitosConfig.particulas(level, GuardianVfx.glow(), x, y + 0.5D + (t % 20) * 0.15D, z, 2, 0.1D, 0.1D, 0.1D, 0.0D);
            }
            if (t % 10 == 0) EfeitosConfig.particulas(level, new net.minecraft.core.particles.BlockParticleOption(ParticleTypes.BLOCK, net.minecraft.world.level.block.Blocks.AMETHYST_BLOCK.defaultBlockState()), x, y + 0.3D, z, 12, 1.5D, 0.2D, 1.5D, 0.1D);
            if (t % 20 == 0) EfeitosConfig.som(level, null, r.altar(), net.minecraft.sounds.SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.BLOCKS, 1.5F, 0.5F + t / 240.0F, EfeitosConfig.Cat.CHEFE);
            if (t >= RITUAL_TICKS) {
                spawnBoss(level, r.altar(), r.player());
                it.remove();
            }
        }
    }

    private static void spawnBoss(ServerLevel level, BlockPos altar, ServerPlayer player) {
        // sai do chão a ~4 blocos do altar, do lado oposto ao jogador
        double dx = altar.getX() + 0.5D - player.getX(), dz = altar.getZ() + 0.5D - player.getZ();
        double len = Math.max(0.01D, Math.sqrt(dx * dx + dz * dz));
        BlockPos guess = BlockPos.containing(altar.getX() + 0.5D + dx / len * 4.0D, altar.getY(), altar.getZ() + 0.5D + dz / len * 4.0D);
        BlockPos spot = findGround(level, guess);
        if (spot == null) spot = findGround(level, altar.above());
        if (spot == null) spot = altar.above();
        AmethystColossusEntity boss = AMETHYST_COLOSSUS.create(level, EntitySpawnReason.EVENT);
        if (boss == null) return;
        boss.setPos(spot.getX() + 0.5D, spot.getY(), spot.getZ() + 0.5D);
        boss.setYRot((float) (Math.toDegrees(Math.atan2(-(player.getX() - spot.getX()), player.getZ() - spot.getZ()))));
        boss.setTarget(player);
        level.addFreshEntity(boss);
        GuardianVfx.shockwave(level, GuardianVfx.shard(), spot.getX() + 0.5D, spot.getY() + 0.2D, spot.getZ() + 0.5D, 40, 0.4D);
        EfeitosConfig.particulas(level, ParticleTypes.EXPLOSION, spot.getX() + 0.5D, spot.getY() + 0.5D, spot.getZ() + 0.5D, 2, 0.6D, 0.2D, 0.6D, 0.0D);
    }

    /** Chão firme com 4 blocos livres acima (procura de y+3 até y-6). */
    private static BlockPos findGround(Level level, BlockPos start) {
        for (int dy = 3; dy >= -6; dy--) {
            BlockPos feet = start.offset(0, dy, 0);
            if (!level.getBlockState(feet.below()).isSolid()) continue;
            boolean free = true;
            for (int h = 0; h < 4 && free; h++) free = level.getBlockState(feet.above(h)).isAir();
            if (free) return feet;
        }
        return null;
    }

    // ------------------------------------------------------------------ Coração de Ametista
    private static final Identifier HEART_MODIFIER = id("amethyst_heart_bonus");
    private static final double HEART_STEP = 4.0D, HEART_MAX = 12.0D;

    private static double heartBonus(Player p) {
        AttributeInstance inst = p.getAttribute(Attributes.MAX_HEALTH);
        if (inst == null) return 0.0D;
        AttributeModifier mod = inst.getModifier(HEART_MODIFIER);
        return mod == null ? 0.0D : mod.amount();
    }

    private static void setHeartBonus(Player p, double value) {
        AttributeInstance inst = p.getAttribute(Attributes.MAX_HEALTH);
        if (inst == null) return;
        inst.removeModifier(HEART_MODIFIER);
        if (value > 0.0D) inst.addPermanentModifier(new AttributeModifier(HEART_MODIFIER, value, AttributeModifier.Operation.ADD_VALUE));
    }

    public static void init() {
        FabricDefaultAttributeRegistry.register(AMETHYST_COLOSSUS, AmethystColossusEntity.createAttributes());
        ServerTickEvents.END_SERVER_TICK.register(ColossusBoss::tickRituals);

        // Coração de Ametista: +2 corações permanentes (até +6)
        UseItemCallback.EVENT.register((player, world, hand) -> {
            ItemStack stack = player.getItemInHand(hand);
            if (!stack.is(br.com.amethystguardian.item.WardenAmethystItems.AMETHYST_HEART)) return InteractionResult.PASS;
            if (!(player instanceof ServerPlayer sp)) return InteractionResult.SUCCESS;
            double cur = heartBonus(sp);
            if (cur >= HEART_MAX) {
                sp.sendSystemMessage(Component.literal("§dSeu coração já ressoa com o máximo de ametista (+6 corações)."), true);
                return InteractionResult.FAIL;
            }
            setHeartBonus(sp, cur + HEART_STEP);
            sp.heal((float) HEART_STEP);
            if (!sp.getAbilities().instabuild) stack.shrink(1);
            ServerLevel level = (ServerLevel) sp.level();
            GuardianVfx.shockwave(level, GuardianVfx.flare(), sp.getX(), sp.getY() + 0.2D, sp.getZ(), 28, 0.3D);
            GuardianVfx.burst(level, GuardianVfx.sparkle(), sp.getX(), sp.getY() + 1.2D, sp.getZ(), 24, 0.15D);
            EfeitosConfig.som(level, null, sp.getX(), sp.getY(), sp.getZ(), AmethystSounds.TOTEM_SHATTER, SoundSource.PLAYERS, 1.0F, 1.2F, EfeitosConfig.Cat.CHEFE);
            sp.sendSystemMessage(Component.literal("§d+2 corações permanentes §7(" + (int) ((cur + HEART_STEP) / 2) + "/6)"), true);
            award(sp, "amethyst_heart");
            return InteractionResult.SUCCESS;
        });
        // o bônus do coração continua depois de morrer
        ServerPlayerEvents.AFTER_RESPAWN.register((oldPlayer, newPlayer, alive) -> {
            double bonus = heartBonus(oldPlayer);
            if (bonus > 0.0D) setHeartBonus(newPlayer, bonus);
        });
    }
}
