package br.com.amethystguardian.item;

import br.com.amethystguardian.config.EfeitosConfig;

import br.com.amethystguardian.AmethystGuardianFabric;
import br.com.amethystguardian.block.WardenAmethystBlocks;
import br.com.amethystguardian.entity.AmethystBoltEntity;
import br.com.amethystguardian.entity.GuardianVfx;
import br.com.amethystguardian.sound.AmethystSounds;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.event.player.PlayerBlockBreakEvents;
import net.fabricmc.fabric.api.event.player.UseItemCallback;
import net.minecraft.core.Registry;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.arrow.AbstractArrow;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.ArrowItem;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.CrossbowItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.ToolMaterial;
import net.minecraft.world.item.component.ChargedProjectiles;
import net.minecraft.world.item.component.Consumable;
import net.minecraft.world.item.component.Consumables;
import net.minecraft.world.item.consume_effects.ApplyStatusEffectsConsumeEffect;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;
import java.util.function.Function;

/**
 * "Warden Cosmetics — Conjunto de Ametista": armas, ferramentas, arco/besta/flecha, ferramentas especiais
 * (cajado, orbe, varinha, livro), defesa (escudo, totem, amuleto), acessórios (anel, bracelete),
 * consumíveis (maçã, poção, fragmento) e materiais (barra refinada, cristal arcano).
 * Os blocos (altar, pilar, braseiro, estandarte, trono) ficam em {@link WardenAmethystBlocks}.
 */
public final class WardenAmethystItems {
    private WardenAmethystItems() {}

    private static Identifier id(String path) { return Identifier.fromNamespaceAndPath(AmethystGuardianFabric.MOD_ID, path); }

    /** Reparo de armas/ferramentas: Barra de Ametista Refinada. */
    public static final TagKey<Item> REPAIR = TagKey.create(Registries.ITEM, id("warden_amethyst_repair"));
    private static final ToolMaterial MATERIAL = new ToolMaterial(BlockTags.INCORRECT_FOR_DIAMOND_TOOL, 1800, 9.0F, 3.0F, 20, REPAIR);   // 1.9.11: bônus 3,5 -> 3 (nível diamante)

    /** Ordem da aba criativa. */
    public static final List<Item> ITEMS = new ArrayList<>();

    private static <T extends Item> T register(String name, Function<Item.Properties, T> factory, Item.Properties props) {
        ResourceKey<Item> key = ResourceKey.create(Registries.ITEM, id(name));
        T item = Registry.register(BuiltInRegistries.ITEM, key, factory.apply(props.setId(key)));
        ITEMS.add(item);
        return item;
    }

    private static Item simple(String name, Item.Properties props) { return register(name, Item::new, props); }

    // ================================================================== armas e ferramentas
    public static final Item AMETHYST_SWORD = simple("amethyst_sword", new Item.Properties().sword(MATERIAL, 3.0F, -2.4F));
    public static final Item AMETHYST_PICKAXE = simple("amethyst_pickaxe", new Item.Properties().pickaxe(MATERIAL, 1.0F, -2.8F));
    public static final Item AMETHYST_AXE = register("amethyst_axe", Item::new, new Item.Properties().axe(MATERIAL, 6.0F, -3.0F));
    public static final Item AMETHYST_SHOVEL = register("amethyst_shovel", Item::new, new Item.Properties().shovel(MATERIAL, 1.5F, -3.0F));
    public static final Item AMETHYST_HOE = register("amethyst_hoe", Item::new, new Item.Properties().hoe(MATERIAL, -3.0F, 0.0F));

    // ================================================================== longo alcance
    // O Arco de Ametista já existe (AmethystItems.AMETHYST_BOW) e recebeu a nova textura.
    public static final Item AMETHYST_CROSSBOW = register("amethyst_crossbow", CrossbowItem::new,
            new Item.Properties().durability(620).component(DataComponents.CHARGED_PROJECTILES, ChargedProjectiles.EMPTY));
    public static final Item AMETHYST_ARROW = register("amethyst_arrow", AmethystArrowItem::new, new Item.Properties());

    /** Flecha de Ametista: +1,5 de dano base, rastro de cristal e estilhaço no impacto. */
    public static final class AmethystArrowItem extends ArrowItem {
        public AmethystArrowItem(Item.Properties p) { super(p); }

        @Override
        public AbstractArrow createArrow(Level level, ItemStack ammo, LivingEntity shooter, ItemStack weapon) {
            AbstractArrow arrow = super.createArrow(level, ammo, shooter, weapon);
            arrow.setBaseDamage(2.0D + 1.5D);   // dano base vanilla da flecha = 2
            track(arrow);
            return arrow;
        }
    }

    // ================================================================== ferramentas especiais
    public static final Item ARCANE_STAFF = simple("arcane_staff", new Item.Properties().durability(900).rarity(Rarity.EPIC));
    public static final Item AMETHYST_ORB = simple("amethyst_orb", new Item.Properties().durability(600).rarity(Rarity.RARE));
    public static final Item AMETHYST_WAND = simple("amethyst_wand", new Item.Properties().durability(700).rarity(Rarity.UNCOMMON));
    public static final Item AMETHYST_TOME = simple("amethyst_tome", new Item.Properties().durability(500).rarity(Rarity.EPIC));

    // ================================================================== defesa
    /** Bloqueio igual ao do escudo vanilla. É montado quando o mundo carrega os dados, porque precisa dos registros do jogo. */
    private static final String BLOQUEIO_DO_ESCUDO = """
            {"block_delay_seconds": 0.25, "disable_cooldown_scale": 1.0,
             "damage_reductions": [{"base": 0.0, "factor": 1.0, "horizontal_blocking_angle": 90.0}],
             "item_damage": {"threshold": 3.0, "base": 1.0, "factor": 1.0},
             "bypassed_by": "#minecraft:bypasses_shield",
             "block_sound": {"sound_id": "minecraft:item.shield.block"},
             "disabled_sound": {"sound_id": "minecraft:item.shield.break"}}""";

    /** Tenta o bloqueio completo; se o formato do jogo mudar, cai para versões mais simples em vez de travar o mundo. */
    private static <T> T bloqueioDoEscudo(net.minecraft.core.component.DataComponentType<T> tipo, net.minecraft.core.HolderLookup.Provider registros) {
        String[] tentativas = {BLOQUEIO_DO_ESCUDO,
                "{\"block_delay_seconds\": 0.25, \"damage_reductions\": [{\"base\": 0.0, \"factor\": 1.0}], \"item_damage\": {\"threshold\": 3.0, \"base\": 1.0, \"factor\": 1.0}}",
                "{}"};
        RuntimeException erro = null;
        for (String json : tentativas) {
            try { return componente(tipo, json, registros); }
            catch (RuntimeException e) { erro = e; br.com.amethystguardian.AmethystGuardianFabric.LOGGER.warn("Escudo de Ametista: bloqueio não leu ({}), tentando versão mais simples", e.getMessage()); }
        }
        throw erro;
    }

    /** Lê o componente do texto JSON na hora em que os registros do jogo já existem (carregamento dos dados do mundo). */
    private static <T> T componente(net.minecraft.core.component.DataComponentType<T> tipo, String json, net.minecraft.core.HolderLookup.Provider registros) {
        var ops = net.minecraft.resources.RegistryOps.create(com.mojang.serialization.JsonOps.INSTANCE, registros);
        return tipo.codecOrThrow().parse(ops, com.google.gson.JsonParser.parseString(json)).getOrThrow();
    }

    /** Escudo de Ametista: mesmo bloqueio do escudo comum + reflexo de cristal no atacante. */
    public static final Item AMETHYST_SHIELD = simple("amethyst_shield", new Item.Properties().durability(820)
            .delayedComponent(DataComponents.BLOCKS_ATTACKS, ctx -> bloqueioDoEscudo(DataComponents.BLOCKS_ATTACKS, ctx)));
    /** Totem de Ametista: funciona como o Totem da Imortalidade, com explosão de cristais. */
    public static final Item AMETHYST_TOTEM = simple("amethyst_totem", new Item.Properties().stacksTo(1).rarity(Rarity.EPIC)
            .component(DataComponents.DEATH_PROTECTION, net.minecraft.world.item.component.DeathProtection.TOTEM_OF_UNDYING));
    public static final Item AMETHYST_AMULET = simple("amethyst_amulet", new Item.Properties().stacksTo(1).rarity(Rarity.RARE));

    // ================================================================== acessórios (funcionam equipados nos slots de acessório)
    public static final Item AMETHYST_RING = simple("amethyst_ring", new Item.Properties().stacksTo(1).rarity(Rarity.RARE));
    public static final Item AMETHYST_BRACELET = simple("amethyst_bracelet", new Item.Properties().stacksTo(1).rarity(Rarity.RARE));

    // ================================================================== consumíveis
    /** Tipos de consumível (definem o VFX/SFX extra ao terminar de consumir). */
    public enum Kind { APPLE, POTION, FRAGMENT }

    public static final class AmethystConsumableItem extends Item {
        private final Kind kind;

        public AmethystConsumableItem(Item.Properties p, Kind kind) {
            super(p);
            this.kind = kind;
        }

        @Override
        public ItemStack finishUsingItem(ItemStack stack, Level level, LivingEntity entity) {
            if (level instanceof ServerLevel server) {
                double x = entity.getX(), y = entity.getY() + 1.0D, z = entity.getZ();
                switch (kind) {
                    case APPLE -> {
                        GuardianVfx.ring(server, GuardianVfx.flare(), x, entity.getY() + 0.1D, z, 0.9D, 14);
                        GuardianVfx.burst(server, GuardianVfx.sparkle(), x, y, z, 14, 0.12D);
                    }
                    case POTION -> {
                        GuardianVfx.ring(server, GuardianVfx.rune(), x, entity.getY() + 0.05D, z, 1.1D, 8);
                        GuardianVfx.burst(server, GuardianVfx.glow(), x, y, z, 16, 0.1D);
                    }
                    case FRAGMENT -> {
                        GuardianVfx.burst(server, GuardianVfx.shard(), x, y, z, 8, 0.1D);
                        if (entity instanceof Player p) p.giveExperiencePoints(4);
                    }
                }
                EfeitosConfig.som(server, null, entity.getX(), entity.getY(), entity.getZ(), AmethystSounds.AMETHYST_CONSUME,
                        SoundSource.PLAYERS, 0.9F, kind == Kind.FRAGMENT ? 1.4F : 1.0F, EfeitosConfig.Cat.ARMAS);
            }
            return super.finishUsingItem(stack, level, entity);
        }
    }

    private static MobEffectInstance fx(net.minecraft.core.Holder<net.minecraft.world.effect.MobEffect> e, int ticks, int amp) {
        return new MobEffectInstance(e, ticks, amp);
    }

    public static final Item AMETHYST_APPLE = register("amethyst_apple", p -> new AmethystConsumableItem(p, Kind.APPLE),
            new Item.Properties().rarity(Rarity.RARE).food(
                    new FoodProperties.Builder().nutrition(6).saturationModifier(1.2F).alwaysEdible().build(),
                    Consumables.defaultFood().onConsume(new ApplyStatusEffectsConsumeEffect(List.of(
                            fx(MobEffects.ABSORPTION, 2400, 1),
                            fx(MobEffects.REGENERATION, 160, 1),
                            fx(MobEffects.RESISTANCE, 2400, 0)))).build()));

    private static final Consumable POTION_DRINK = Consumables.defaultDrink().onConsume(new ApplyStatusEffectsConsumeEffect(List.of(
            fx(MobEffects.NIGHT_VISION, 3600, 0),
            fx(MobEffects.SPEED, 3600, 0),
            fx(MobEffects.STRENGTH, 1800, 0),
            fx(MobEffects.REGENERATION, 400, 0)))).build();

    public static final Item ARCANE_AMETHYST_POTION = register("arcane_amethyst_potion", p -> new AmethystConsumableItem(p, Kind.POTION),
            new Item.Properties().stacksTo(16).rarity(Rarity.RARE)
                    .component(DataComponents.CONSUMABLE, POTION_DRINK).usingConvertsTo(Items.GLASS_BOTTLE));

    public static final Item AMETHYST_FRAGMENT = register("amethyst_fragment", p -> new AmethystConsumableItem(p, Kind.FRAGMENT),
            new Item.Properties().food(
                    new FoodProperties.Builder().nutrition(2).saturationModifier(0.3F).alwaysEdible().build(),
                    Consumables.defaultFood().consumeSeconds(0.8F)
                            .onConsume(new ApplyStatusEffectsConsumeEffect(fx(MobEffects.SPEED, 300, 0))).build()));

    /** Bússola do Santuário (1.9.9): aponta para o Santuário do Geodo mais próximo. */
    public static final Item SANCTUARY_COMPASS = register("sanctuary_compass", SanctuaryCompassItem::new,
            new Item.Properties().stacksTo(1).rarity(Rarity.UNCOMMON));

    // ================================================================== materiais especiais
    public static final Item REFINED_AMETHYST_INGOT = simple("refined_amethyst_ingot", new Item.Properties());
    public static final Item ARCANE_CRYSTAL = simple("arcane_crystal", new Item.Properties().rarity(Rarity.UNCOMMON));

    // ================================================================== chefe e guia
    /** Selo do Geodo: oferecido ao Altar de Ametista, invoca o Colosso de Ametista. */
    public static final Item GEODE_SEAL = simple("geode_seal", new Item.Properties().stacksTo(16).rarity(Rarity.EPIC));
    /** Coração de Ametista (drop do Colosso): clique direito = +2 corações permanentes (até +6). */
    public static final Item AMETHYST_HEART = simple("amethyst_heart", new Item.Properties().stacksTo(16).rarity(Rarity.EPIC));
    /** Grimório de Ametista: livro-guia do mod (abre com clique direito ou tecla K). */
    public static final Item GRIMOIRE = simple("amethyst_grimoire", new Item.Properties().stacksTo(1).rarity(Rarity.UNCOMMON));

    // ================================================================== materiais das criaturas do santuário (1.9.18)
    /** Esqueleto de Ametista. Infusão: +1 de armadura no Guardião. Faz o Apito. */
    public static final Item CRYSTALLIZED_BONE = simple("crystallized_bone", new Item.Properties());
    /** Aranha de Cristal. Infusão: +5% de velocidade no Guardião. Vira linha. */
    public static final Item CRYSTAL_SILK = simple("crystal_silk", new Item.Properties());
    /** Traça de Ametista. Faz Flechas de Ametista e o Elixir Fantasma. */
    public static final Item AMETHYST_DUST = simple("amethyst_dust", new Item.Properties());
    /** Sentinela Fantasma. Infusão: +1 de dano no Guardião. Faz o Elixir Fantasma. */
    public static final Item PHANTOM_ESSENCE = simple("phantom_essence", new Item.Properties().rarity(Rarity.UNCOMMON));
    /** Guardião de Geodo. Infusão: +4 de vida no Guardião. Faz o Martelo de Geodo. */
    public static final Item GEODE_CORE = simple("geode_core", new Item.Properties().rarity(Rarity.RARE));

    /** Apito de Osso Cristalizado: chama o Guardião para perto. */
    public static final Item GUARDIAN_WHISTLE = register("guardian_whistle", GuardianWhistleItem::new,
            new Item.Properties().durability(64).rarity(Rarity.UNCOMMON));
    /** Martelo de Geodo: arma pesada com o Pisão de Geodo no clique direito. */
    public static final Item GEODE_HAMMER = register("geode_hammer", GeodeHammerItem::new,
            new Item.Properties().sword(MATERIAL, 7.0F, -3.2F).durability(1400).rarity(Rarity.RARE));
    /** Elixir Fantasma: Invisibilidade, Visão Noturna e Queda Lenta por 2 minutos. */
    public static final Item PHANTOM_ELIXIR = register("phantom_elixir", Item::new,
            new Item.Properties().stacksTo(16).rarity(Rarity.UNCOMMON).usingConvertsTo(Items.GLASS_BOTTLE)
                    .component(DataComponents.CONSUMABLE, Consumables.defaultDrink().onConsume(new ApplyStatusEffectsConsumeEffect(List.of(
                            fx(MobEffects.INVISIBILITY, 2400, 0),
                            fx(MobEffects.NIGHT_VISION, 2400, 0),
                            fx(MobEffects.SLOW_FALLING, 2400, 0)))).build()));

    // ================================================================== aba criativa
    public static final CreativeModeTab TAB = Registry.register(BuiltInRegistries.CREATIVE_MODE_TAB,
            ResourceKey.create(Registries.CREATIVE_MODE_TAB, id("warden_amethyst")),
            CreativeModeTab.builder(CreativeModeTab.Row.TOP, 1)
                    .title(Component.translatable("itemGroup.amethystguardian.warden_amethyst"))
                    .icon(() -> new ItemStack(ARCANE_CRYSTAL))
                    .displayItems((params, output) -> {
                        for (Item i : ITEMS) {
                            output.accept(i);
                            if (i == AMETHYST_HOE) output.accept(AmethystItems.AMETHYST_BOW);
                        }
                        output.accept(AmethystScytheItem.AMETHYST_SCYTHE);
                        for (Item i : WardenAmethystBlocks.ITEMS) output.accept(i);
                        for (Item i : br.com.amethystguardian.criatura.SanctuaryCreatures.OVOS) output.accept(i);
                    })
                    .build());

    // ================================================================== eventos
    public static void init() {
        UseItemCallback.EVENT.register(WardenAmethystItems::use);
        ServerLivingEntityEvents.AFTER_DAMAGE.register(WardenAmethystItems::afterDamage);
        ServerLivingEntityEvents.ALLOW_DEATH.register((entity, source, amount) -> {
            if (entity.level() instanceof ServerLevel server
                    && (entity.getMainHandItem().is(AMETHYST_TOTEM) || entity.getOffhandItem().is(AMETHYST_TOTEM))) {
                double x = entity.getX(), y = entity.getY() + 1.0D, z = entity.getZ();
                GuardianVfx.shockwave(server, GuardianVfx.flare(), x, entity.getY() + 0.2D, z, 32, 0.35D);
                GuardianVfx.burst(server, GuardianVfx.shard(), x, y, z, 30, 0.3D);
                GuardianVfx.ring(server, GuardianVfx.rune(), x, entity.getY() + 0.05D, z, 1.6D, 12);
                EfeitosConfig.som(server, null, x, y, z, AmethystSounds.TOTEM_SHATTER, SoundSource.PLAYERS, 1.2F, 1.0F, EfeitosConfig.Cat.ARMAS);
            }
            return true; // o componente de proteção contra a morte faz o resto
        });
        ServerTickEvents.END_SERVER_TICK.register(WardenAmethystItems::tick);
        ServerEntityEvents.ENTITY_LOAD.register((entity, world) -> {
            if (entity instanceof AbstractArrow arrow && arrow.getOwner() instanceof LivingEntity owner
                    && (owner.getMainHandItem().is(AMETHYST_CROSSBOW) || owner.getOffhandItem().is(AMETHYST_CROSSBOW))) {
                if (!isTracked(arrow)) arrow.setBaseDamage(2.0D + 1.0D);
                track(arrow);
            }
        });
        PlayerBlockBreakEvents.AFTER.register((world, player, pos, state, blockEntity) -> {
            if (!(world instanceof ServerLevel server)) return;
            ItemStack hand = player.getMainHandItem();
            if (hand.is(AMETHYST_PICKAXE) || hand.is(AMETHYST_AXE) || hand.is(AMETHYST_SHOVEL) || hand.is(AMETHYST_HOE)) {
                GuardianVfx.burst(server, GuardianVfx.shard(), pos.getX() + 0.5D, pos.getY() + 0.5D, pos.getZ() + 0.5D, 6, 0.1D);
                GuardianVfx.burst(server, GuardianVfx.sparkle(), pos.getX() + 0.5D, pos.getY() + 0.5D, pos.getZ() + 0.5D, 4, 0.06D);
            }
        });
    }

    private static void sound(ServerLevel level, LivingEntity at, SoundEvent s, float volume, float pitch) {
        EfeitosConfig.som(level, null, at.getX(), at.getY(), at.getZ(), s, SoundSource.PLAYERS, volume, pitch, EfeitosConfig.Cat.ARMAS);
    }

    // ------------------------------------------------------------------ clique direito: cajado, orbe, varinha, livro
    private static InteractionResult use(Player player, Level world, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        boolean staff = stack.is(ARCANE_STAFF), orb = stack.is(AMETHYST_ORB), wand = stack.is(AMETHYST_WAND), tome = stack.is(AMETHYST_TOME);
        if (!staff && !orb && !wand && !tome) return InteractionResult.PASS;
        if (player.getCooldowns().isOnCooldown(stack)) return InteractionResult.PASS;
        if (!(world instanceof ServerLevel level)) return InteractionResult.SUCCESS;

        Vec3 look = player.getLookAngle();
        Vec3 tip = player.getEyePosition().add(look.scale(0.9D));
        int cooldown;
        if (staff) {
            // Cajado Arcano: 5 projéteis teleguiados em leque
            LivingEntity target = aimTarget(level, player, 24.0D);
            for (int i = 0; i < 5; i++) {
                double spread = (i - 2) * 0.16D, c = Math.cos(spread), s = Math.sin(spread);
                AmethystBoltEntity bolt = new AmethystBoltEntity(level, player);
                bolt.setPlayerDamage(7.0F);
                bolt.setHoming(target);
                bolt.shoot(look.x * c - look.z * s, look.y + 0.05D, look.x * s + look.z * c, 1.5F, 0.0F);
                level.addFreshEntity(bolt);
            }
            GuardianVfx.burst(level, GuardianVfx.flare(), tip.x, tip.y, tip.z, 14, 0.15D);
            GuardianVfx.ring(level, GuardianVfx.rune(), player.getX(), player.getY() + 0.05D, player.getZ(), 1.0D, 8);
            sound(level, player, AmethystSounds.ARCANE_CAST, 1.0F, 0.85F);
            cooldown = 60;
        } else if (orb) {
            // Orbe de Ametista: cura em área para o dono e jogadores próximos
            player.heal(6.0F);
            for (Player p : level.getEntitiesOfClass(Player.class, player.getBoundingBox().inflate(6.0D), LivingEntity::isAlive)) {
                p.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 120, 1));
                GuardianVfx.burst(level, GuardianVfx.glow(), p.getX(), p.getY() + 1.0D, p.getZ(), 10, 0.08D);
            }
            GuardianVfx.ring(level, GuardianVfx.flare(), player.getX(), player.getY() + 0.1D, player.getZ(), 2.5D, 28);
            GuardianVfx.ring(level, GuardianVfx.sparkle(), player.getX(), player.getY() + 1.2D, player.getZ(), 1.4D, 18);
            sound(level, player, AmethystSounds.ORB_HEAL, 1.0F, 1.0F);
            cooldown = 200;
        } else if (wand) {
            // Varinha de Ametista: 1 projétil teleguiado rápido
            AmethystBoltEntity bolt = new AmethystBoltEntity(level, player);
            bolt.setPlayerDamage(5.0F);
            bolt.setHoming(aimTarget(level, player, 20.0D));
            bolt.shoot(look.x, look.y, look.z, 1.9F, 0.0F);
            level.addFreshEntity(bolt);
            GuardianVfx.burst(level, GuardianVfx.sparkle(), tip.x, tip.y, tip.z, 6, 0.1D);
            sound(level, player, AmethystSounds.ARCANE_CAST, 0.6F, 1.5F);
            cooldown = 12;
        } else {
            // Livro de Ametista: espinhos de cristal brotam do chão em volta
            double x = player.getX(), y = player.getY(), z = player.getZ();
            GuardianVfx.spikes(level, x, y, z, 4.5D, 14, 1.6D);
            GuardianVfx.shockwave(level, GuardianVfx.shard(), x, y + 0.2D, z, 30, 0.3D);
            DamageSource src = player.damageSources().indirectMagic(player, player);
            for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(4.5D, 2.0D, 4.5D),
                    e -> e.isAlive() && e instanceof Enemy)) {
                e.hurtServer(level, src, 8.0F);
                e.push(0.0D, 0.55D, 0.0D);
                e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 80, 2));
            }
            sound(level, player, AmethystSounds.TOME_SPIKES, 1.1F, 1.0F);
            cooldown = 120;
        }
        player.getCooldowns().addCooldown(stack, cooldown);
        if (!player.getAbilities().instabuild)
            stack.hurtAndBreak(1, player, hand == InteractionHand.MAIN_HAND ? EquipmentSlot.MAINHAND : EquipmentSlot.OFFHAND);
        return InteractionResult.SUCCESS;
    }

    /** Inimigo mais alinhado com a mira (para teleguiar projéteis). */
    private static LivingEntity aimTarget(ServerLevel level, Player player, double range) {
        Vec3 eye = player.getEyePosition(), look = player.getLookAngle();
        LivingEntity best = null;
        double bestScore = 0.9D;
        for (LivingEntity e : level.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(range),
                e -> e.isAlive() && e instanceof Enemy)) {
            Vec3 to = e.position().add(0.0D, e.getBbHeight() * 0.5D, 0.0D).subtract(eye);
            double dot = to.normalize().dot(look);
            if (dot > bestScore) { bestScore = dot; best = e; }
        }
        return best;
    }

    // ------------------------------------------------------------------ golpes e bloqueio
    private static void afterDamage(LivingEntity victim, DamageSource source, float baseDamage, float damageTaken, boolean blocked) {
        if (!(victim.level() instanceof ServerLevel level)) return;
        // Escudo de Ametista: bloqueio devolve estilhaços no atacante
        if (blocked && victim.isUsingItem() && victim.getUseItem().is(AMETHYST_SHIELD)) {
            Vec3 f = victim.getLookAngle();
            double x = victim.getX() + f.x * 0.7D, y = victim.getY() + 1.1D, z = victim.getZ() + f.z * 0.7D;
            GuardianVfx.burst(level, GuardianVfx.shard(), x, y, z, 12, 0.2D);
            GuardianVfx.burst(level, GuardianVfx.flare(), x, y, z, 4, 0.08D);
            sound(level, victim, AmethystSounds.SHIELD_BLOCK, 1.0F, 0.9F + level.getRandom().nextFloat() * 0.2F);
            if (source.getDirectEntity() instanceof LivingEntity attacker && attacker != victim) {
                attacker.hurtServer(level, victim.damageSources().thorns(victim), 2.0F);
                attacker.push(f.x * 0.4D, 0.15D, f.z * 0.4D);
            }
            return;
        }
        if (blocked || damageTaken <= 0.0F) return;
        if (!(source.getEntity() instanceof LivingEntity attacker) || source.getDirectEntity() != attacker) return;
        ItemStack hand = attacker.getMainHandItem();
        double x = victim.getX(), y = victim.getY() + victim.getBbHeight() * 0.5D, z = victim.getZ();
        if (hand.is(AMETHYST_SWORD)) {
            GuardianVfx.burst(level, GuardianVfx.shard(), x, y, z, 10, 0.16D);
            GuardianVfx.burst(level, GuardianVfx.sparkle(), x, y, z, 6, 0.12D);
            sound(level, victim, AmethystSounds.CRYSTAL_HIT, 0.8F, 1.0F + level.getRandom().nextFloat() * 0.2F);
        } else if (hand.is(AMETHYST_AXE)) {
            victim.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 40, 1));
            GuardianVfx.shockwave(level, GuardianVfx.shard(), x, victim.getY() + 0.2D, z, 14, 0.25D);
            sound(level, victim, AmethystSounds.CRYSTAL_HIT, 0.9F, 0.7F);
        } else if (hand.is(AMETHYST_PICKAXE) || hand.is(AMETHYST_SHOVEL) || hand.is(AMETHYST_HOE)) {
            GuardianVfx.burst(level, GuardianVfx.shard(), x, y, z, 5, 0.1D);
        }
        // anel: golpes com qualquer arma soltam faíscas
        if (attacker instanceof Player p && has(p, AMETHYST_RING) && level.getRandom().nextInt(3) == 0) {
            GuardianVfx.burst(level, GuardianVfx.flare(), x, y, z, 3, 0.08D);
        }
    }

    // ------------------------------------------------------------------ acessórios e flechas
    /** Acessórios só funcionam equipados no slot próprio (ver {@link AccessorySlots}). */
    private static boolean has(Player p, Item item) {
        return AccessorySlots.isEquipped(p, item);
    }

    private static void tick(MinecraftServer server) {
        int t = server.getTickCount();
        if (t % 40 == 0) {
            for (ServerPlayer p : server.getPlayerList().getPlayers()) {
                ServerLevel level = (ServerLevel) p.level();
                boolean any = false;
                if (has(p, AMETHYST_RING)) { p.addEffect(new MobEffectInstance(MobEffects.HASTE, 100, 0, true, false, true)); any = true; }
                if (has(p, AMETHYST_BRACELET)) { p.addEffect(new MobEffectInstance(MobEffects.STRENGTH, 100, 0, true, false, true)); any = true; }
                if (has(p, AMETHYST_AMULET)) {
                    p.addEffect(new MobEffectInstance(MobEffects.RESISTANCE, 100, 0, true, false, true));
                    if (t % 600 == 0 && !p.hasEffect(MobEffects.ABSORPTION))
                        p.addEffect(new MobEffectInstance(MobEffects.ABSORPTION, 600, 0, true, false, true));
                    any = true;
                }
                if (any) EfeitosConfig.particulas(level, GuardianVfx.sparkle(), p.getX(), p.getY() + 1.0D, p.getZ(), 2, 0.3D, 0.4D, 0.3D, 0.0D);
            }
        }
        tickArrows();
    }

    private static final class Tracked {
        final AbstractArrow arrow;
        Vec3 last;
        Tracked(AbstractArrow a) { this.arrow = a; this.last = a.position(); }
    }

    private static final List<Tracked> ARROWS = new ArrayList<>();

    private static boolean isTracked(AbstractArrow a) {
        for (Tracked t : ARROWS) if (t.arrow == a) return true;
        return false;
    }

    static void track(AbstractArrow a) {
        if (!isTracked(a)) ARROWS.add(new Tracked(a));
    }

    private static void tickArrows() {
        Iterator<Tracked> it = ARROWS.iterator();
        while (it.hasNext()) {
            Tracked tr = it.next();
            AbstractArrow a = tr.arrow;
            if (!(a.level() instanceof ServerLevel level)) { it.remove(); continue; }
            boolean stopped = a.getDeltaMovement().lengthSqr() < 1.0E-4D;
            if (a.isRemoved() || stopped) {
                Vec3 at = a.isRemoved() ? tr.last : a.position();
                GuardianVfx.burst(level, GuardianVfx.shard(), at.x, at.y, at.z, 10, 0.14D);
                GuardianVfx.shockwave(level, GuardianVfx.sparkle(), at.x, at.y, at.z, 8, 0.15D);
                EfeitosConfig.som(level, null, at.x, at.y, at.z, AmethystSounds.CRYSTAL_HIT, SoundSource.NEUTRAL, 0.7F, 1.2F, EfeitosConfig.Cat.ARMAS);
                it.remove();
                continue;
            }
            tr.last = a.position();
            Vec3 v = a.getDeltaMovement();
            EfeitosConfig.particulas(level, GuardianVfx.sparkle(), tr.last.x, tr.last.y, tr.last.z, 0, -v.x * 0.1D, -v.y * 0.1D, -v.z * 0.1D, 0.4D);
            EfeitosConfig.particulas(level, GuardianVfx.glow(), tr.last.x, tr.last.y, tr.last.z, 1, 0.03D, 0.03D, 0.03D, 0.0D);
        }
    }
}
