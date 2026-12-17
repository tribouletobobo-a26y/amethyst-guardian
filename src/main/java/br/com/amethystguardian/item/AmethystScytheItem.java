package br.com.amethystguardian.item;

import br.com.amethystguardian.AmethystGuardianFabric;
import br.com.amethystguardian.client.AmethystScytheRenderer;
import br.com.amethystguardian.entity.GuardianVfx;
import br.com.amethystguardian.sound.AmethystSounds;
import com.geckolib.animatable.GeoItem;
import com.geckolib.animatable.client.GeoRenderProvider;
import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.animation.AnimationController;
import com.geckolib.animation.RawAnimation;
import com.geckolib.animation.object.PlayState;
import com.geckolib.renderer.GeoItemRenderer;
import com.geckolib.util.GeckoLibUtil;
import com.google.common.base.Suppliers;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.event.player.AttackEntityCallback;
import net.fabricmc.fabric.api.itemgroup.v1.ItemGroupEvents;
import net.minecraft.core.Registry;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.TamableAnimal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.ToolMaterial;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

import java.util.function.Consumer;
import java.util.function.Supplier;

/**
 * Foice de Ametista — item GeckoLib independente, com modelo e animações próprios
 * (geckolib/models|animations/item/amethyst_scythe.*, textures/item/amethyst_scythe(.png|_glowmask.png)).
 * <ul>
 *   <li>O Colosso a empunha: a camada {@code ScytheInHandLayer} desenha este item preso ao osso {@code scythe_socket}
 *       e o chefe dispara as animações da foice junto com os golpes dele ({@link #play}).</li>
 *   <li>O jogador também pode usá-la (cai do Colosso): golpe com a lâmina chicoteando e, no clique direito,
 *       <b>Ceifa de Cristal</b> — giro que fere tudo em volta (recarga de 6 s).</li>
 * </ul>
 * Animações da foice: idle, swing, spin, charge, slam, cast, roar, summon, emerge, death.
 */
public class AmethystScytheItem extends Item implements GeoItem {
    public static final String CONTROLLER = "action";
    private static final RawAnimation IDLE = RawAnimation.begin().thenLoop("animation.amethyst_scythe.idle");
    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);

    public AmethystScytheItem(Item.Properties properties) {
        super(properties);
        GeoItem.registerSyncedAnimatable(this);          // permite disparar animações do servidor
    }

    // ------------------------------------------------------------------ GeckoLib
    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<AmethystScytheItem>("idle", 5, state -> state.setAndContinue(IDLE)));
        AnimationController<AmethystScytheItem> action = new AnimationController<>(CONTROLLER, 3, state -> PlayState.STOP);
        for (String anim : new String[]{"swing", "spin", "charge", "slam", "cast", "roar", "summon", "emerge", "death"})
            action.triggerableAnim(anim, RawAnimation.begin().thenPlay("animation.amethyst_scythe." + anim));
        controllers.add(action);
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() { return this.cache; }

    @Override
    public void createGeoRenderer(Consumer<GeoRenderProvider> consumer) {
        consumer.accept(new GeoRenderProvider() {
            private final Supplier<AmethystScytheRenderer> renderer = Suppliers.memoize(AmethystScytheRenderer::new);

            @Override
            public GeoItemRenderer<?> getGeoItemRenderer() { return this.renderer.get(); }
        });
    }

    /** Dispara uma animação da foice que {@code holder} está segurando (servidor; o GeckoLib sincroniza com os clientes). */
    public static void play(LivingEntity holder, ItemStack stack, String anim) {
        if (!(holder.level() instanceof ServerLevel level) || !(stack.getItem() instanceof AmethystScytheItem scythe)) return;
        scythe.triggerAnim(holder, GeoItem.getOrAssignId(stack, level), CONTROLLER, anim);
    }

    /** Ponta da lâmina, aproximada, para partículas e sons (à frente e acima da mão esquerda). */
    public static Vec3 bladePos(LivingEntity holder, double up, double forward, double side) {
        Vec3 fwd = Vec3.directionFromRotation(0.0F, holder.getYRot());
        Vec3 left = new Vec3(fwd.z, 0, -fwd.x);
        return holder.position().add(fwd.scale(forward)).add(left.scale(side)).add(0, up, 0);
    }

    // ------------------------------------------------------------------ Ceifa de Cristal (clique direito)
    @Override
    public InteractionResult use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (level instanceof ServerLevel server) {
            play(player, stack, "spin");
            double x = player.getX(), y = player.getY(), z = player.getZ();
            server.playSound(null, x, y, z, AmethystSounds.SCYTHE_SPIN, SoundSource.PLAYERS, 1.2F, 1.0F);
            GuardianVfx.ring(server, GuardianVfx.flare(), x, y + 1.0D, z, 3.5D, 32);
            GuardianVfx.ring(server, GuardianVfx.shard(), x, y + 0.6D, z, 2.5D, 20);
            server.sendParticles(ParticleTypes.SWEEP_ATTACK, x, y + 1.0D, z, 6, 2.0D, 0.2D, 2.0D, 0.0D);
            for (LivingEntity e : server.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(4.0D, 1.5D, 4.0D),
                    e -> e != player && e.isAlive() && !(e instanceof TamableAnimal t && t.isOwnedBy(player)) && !(e instanceof Player p && (p.isCreative() || p.isSpectator())))) {
                e.hurtServer(server, server.damageSources().playerAttack(player), 10.0F);
                e.knockback(1.2D, x - e.getX(), z - e.getZ());
                GuardianVfx.burst(server, GuardianVfx.shard(), e.getX(), e.getY() + 1.0D, e.getZ(), 8, 0.2D);
            }
            server.playSound(null, x, y, z, AmethystSounds.SCYTHE_IMPACT, SoundSource.PLAYERS, 0.8F, 1.3F);
            player.getCooldowns().addCooldown(stack, 120);
            stack.hurtAndBreak(2, player, hand == InteractionHand.MAIN_HAND ? EquipmentSlot.MAINHAND : EquipmentSlot.OFFHAND);
        }
        return InteractionResult.SUCCESS;
    }

    // ------------------------------------------------------------------ registro
    private static Identifier id(String path) { return Identifier.fromNamespaceAndPath(AmethystGuardianFabric.MOD_ID, path); }

    private static final ToolMaterial MATERIAL = new ToolMaterial(BlockTags.INCORRECT_FOR_NETHERITE_TOOL, 2400, 9.0F, 4.0F, 22,
            WardenAmethystItems.REPAIR);

    public static final Item AMETHYST_SCYTHE;
    static {
        ResourceKey<Item> key = ResourceKey.create(Registries.ITEM, id("amethyst_scythe"));
        AMETHYST_SCYTHE = Registry.register(BuiltInRegistries.ITEM, key, new AmethystScytheItem(new Item.Properties()
                .sword(MATERIAL, 7.0F, -3.0F).rarity(Rarity.EPIC).fireResistant().setId(key)));
    }

    public static void init() {
        ItemGroupEvents.modifyEntriesEvent(ResourceKey.create(Registries.CREATIVE_MODE_TAB, id("warden_amethyst")))
                .register(entries -> entries.accept(AMETHYST_SCYTHE));
        // golpe comum: a lâmina chicoteia, com som e rastro de cristal
        AttackEntityCallback.EVENT.register((player, level, hand, target, hit) -> {
            ItemStack stack = player.getItemInHand(hand);
            if (level instanceof ServerLevel server && stack.is(AMETHYST_SCYTHE) && !player.isSpectator()) {
                play(player, stack, "swing");
                server.playSound(null, player.getX(), player.getY(), player.getZ(), AmethystSounds.SCYTHE_SWING, SoundSource.PLAYERS, 0.9F,
                        0.9F + player.getRandom().nextFloat() * 0.2F);
                GuardianVfx.burst(server, GuardianVfx.shard(), target.getX(), target.getY() + target.getBbHeight() * 0.6D, target.getZ(), 6, 0.15D);
            }
            return InteractionResult.PASS;
        });
        // zumbido e brilho enquanto alguém segura a foice
        ServerTickEvents.END_SERVER_TICK.register(server -> {
            if (server.getTickCount() % 10 != 0) return;
            for (ServerPlayer p : server.getPlayerList().getPlayers()) {
                if (!p.getMainHandItem().is(AMETHYST_SCYTHE)) continue;
                ServerLevel level = (ServerLevel) p.level();
                Vec3 tip = bladePos(p, 2.2D, 0.6D, -0.4D);
                level.sendParticles(GuardianVfx.sparkle(), tip.x, tip.y, tip.z, 2, 0.25D, 0.25D, 0.25D, 0.0D);
                if (server.getTickCount() % 80 == 0)
                    level.playSound(null, p.getX(), p.getY(), p.getZ(), AmethystSounds.SCYTHE_HUM, SoundSource.PLAYERS, 0.35F, 1.0F);
            }
        });
    }

    /** Usado pelo Colosso para garantir que ele esteja empunhando a foice. */
    public static boolean isScythe(ItemStack stack) { return stack.is(AMETHYST_SCYTHE); }
}
