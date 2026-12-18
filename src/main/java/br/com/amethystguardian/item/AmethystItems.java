package br.com.amethystguardian.item;

import br.com.amethystguardian.config.EfeitosConfig;

import br.com.amethystguardian.AmethystGuardianFabric;
import br.com.amethystguardian.entity.GuardianVfx;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.event.player.UseItemCallback;
import br.com.amethystguardian.entity.AmethystBoltEntity;
import net.minecraft.core.Holder;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.projectile.arrow.AbstractArrow;
import net.minecraft.world.item.BowItem;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.ToolMaterial;
import net.minecraft.world.item.equipment.ArmorMaterial;
import net.minecraft.world.item.equipment.ArmorType;
import net.minecraft.world.item.equipment.EquipmentAsset;
import net.minecraft.world.item.equipment.EquipmentAssets;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.function.Function;

/**
 * Armaduras de ametista (3 variações), 6 espadas e um arco. Também registra os efeitos:
 * bônus de conjunto completo (com partículas), efeitos de golpe de cada arma e rastro/impacto das flechas do arco.
 */
public final class AmethystItems {
    private AmethystItems() {}

    private static Identifier id(String path) { return Identifier.fromNamespaceAndPath(AmethystGuardianFabric.MOD_ID, path); }

    public static final TagKey<Item> REPAIR = TagKey.create(Registries.ITEM, id("amethyst_repair"));
    /** Reparo da Regalia: Aglomerado Lapidado ou Filigrana Dourada. */
    public static final TagKey<Item> REGALIA_REPAIR = TagKey.create(Registries.ITEM, id("regalia_repair"));

    // ---------------------------------------------------------------- materiais
    private static ArmorMaterial armorMaterial(String name, int durability, int helmet, int chest, int legs, int boots,
                                               int enchant, float toughness, float knockback) {
        return armorMaterial(name, durability, helmet, chest, legs, boots, enchant, toughness, knockback, REPAIR);
    }

    private static ArmorMaterial armorMaterial(String name, int durability, int helmet, int chest, int legs, int boots,
                                               int enchant, float toughness, float knockback, TagKey<Item> repair) {
        Map<ArmorType, Integer> defense = new EnumMap<>(ArmorType.class);
        defense.put(ArmorType.HELMET, helmet);
        defense.put(ArmorType.CHESTPLATE, chest);
        defense.put(ArmorType.LEGGINGS, legs);
        defense.put(ArmorType.BOOTS, boots);
        ResourceKey<EquipmentAsset> asset = ResourceKey.create(EquipmentAssets.ROOT_ID, id(name));
        return new ArmorMaterial(durability, defense, enchant, SoundEvents.ARMOR_EQUIP_DIAMOND, toughness, knockback, repair, asset);
    }

    private static ToolMaterial toolMaterial(int durability, float speed, float bonus, int enchant) {
        return new ToolMaterial(BlockTags.INCORRECT_FOR_DIAMOND_TOOL, durability, speed, bonus, enchant, REPAIR);
    }

    /** (1.9.11) armas feitas só de fragmentos de ametista: nível ferro (dano de ferro, durabilidade menor que a de diamante). */
    private static ToolMaterial crystalMaterial(int durability, int enchant) {
        return new ToolMaterial(BlockTags.INCORRECT_FOR_IRON_TOOL, durability, 6.0F, 2.0F, enchant, REPAIR);
    }

    /** (1.9.11) Gume Estelar (fragmento de eco): nível netherite. */
    private static ToolMaterial stellarMaterial(int durability, int enchant) {
        return new ToolMaterial(BlockTags.INCORRECT_FOR_NETHERITE_TOOL, durability, 9.0F, 4.0F, enchant, REPAIR);
    }

    private static ToolMaterial regaliaTool(int durability, float bonus, int enchant) {
        return new ToolMaterial(BlockTags.INCORRECT_FOR_NETHERITE_TOOL, durability, 9.0F, bonus, enchant, REGALIA_REPAIR);
    }

    // Balanceamento (1.9.11), pelo custo da receita:
    // 0 = Ametista (só fragmentos): nível ferro, um pouco melhor; bônus Espinhos de Cristal (devolve 2 de dano a quem bate corpo a corpo)
    // 1 = Prismática (fragmentos + 1 diamante por peça): entre ferro e diamante, leve; bônus Velocidade I
    // 2 = Abissal (fragmentos + obsidiana chorona): nível diamante, pesada (resistência a repulsão); bônus Força I
    // 3 = Regalia (materiais do chefe): acima da netherite; bônus Regeneração I + Resistência I
    private static final ArmorMaterial[] MATERIALS = {
            armorMaterial("amethyst", 20, 2, 6, 5, 2, 18, 0.5F, 0.0F),
            armorMaterial("prismatic", 25, 3, 7, 5, 3, 24, 1.0F, 0.0F),
            armorMaterial("abyssal", 37, 3, 8, 6, 3, 12, 2.0F, 0.1F),
            armorMaterial("regalia", 45, 3, 8, 6, 3, 22, 4.0F, 0.15F, REGALIA_REPAIR)
    };
    private static final String[] SET_NAMES = {"amethyst", "prismatic", "abyssal", "regalia"};
    public static final int SET_COUNT = MATERIALS.length;
    public static final int REGALIA = 3;

    // ---------------------------------------------------------------- registro
    private static <T extends Item> T register(String name, Function<Item.Properties, T> factory, Item.Properties props) {
        ResourceKey<Item> key = ResourceKey.create(Registries.ITEM, id(name));
        return Registry.register(BuiltInRegistries.ITEM, key, factory.apply(props.setId(key)));
    }

    private static Item armor(int set, String part, ArmorType type) {
        return register(SET_NAMES[set] + "_" + part, Item::new, new Item.Properties().humanoidArmor(MATERIALS[set], type));
    }

    public static final Item[] HELMETS = new Item[SET_COUNT], CHESTPLATES = new Item[SET_COUNT],
            LEGGINGS = new Item[SET_COUNT], BOOTS = new Item[SET_COUNT];
    static {
        for (int s = 0; s < SET_COUNT; s++) {
            HELMETS[s] = armor(s, "helmet", ArmorType.HELMET);
            CHESTPLATES[s] = armor(s, "chestplate", ArmorType.CHESTPLATE);
            LEGGINGS[s] = armor(s, "leggings", ArmorType.LEGGINGS);
            BOOTS[s] = armor(s, "boots", ArmorType.BOOTS);
        }
    }

    public static final Item AMETHYST_BLADE = register("amethyst_blade", Item::new,
            new Item.Properties().sword(crystalMaterial(650, 18), 3.0F, -2.4F));                 // 6 de dano, 1,6/s (ferro)
    public static final Item PRISMATIC_SABER = register("prismatic_saber", Item::new,
            new Item.Properties().sword(toolMaterial(1400, 8.0F, 3.0F, 24), 2.0F, -2.2F));     // 6 de dano, 1,8/s
    public static final Item ABYSSAL_GREATSWORD = register("abyssal_greatsword", Item::new,
            new Item.Properties().sword(toolMaterial(2300, 8.0F, 3.0F, 12), 6.0F, -3.1F));
    public static final Item CRYSTAL_KATANA = register("crystal_katana", Item::new,
            new Item.Properties().sword(crystalMaterial(600, 20), 2.0F, -2.0F));                 // 5 de dano, 2,0/s (rápida e fraca)
    public static final Item GEODE_SCIMITAR = register("geode_scimitar", Item::new,
            new Item.Properties().sword(toolMaterial(1900, 8.0F, 3.0F, 16), 4.0F, -2.6F));
    public static final Item STELLAR_EDGE = register("stellar_edge", Item::new,
            new Item.Properties().sword(stellarMaterial(2000, 22), 5.0F, -2.8F));                // 10 de dano, 1,2/s (netherite)

    public static final Item AMETHYST_BOW = register("amethyst_bow", BowItem::new, new Item.Properties().durability(560));

    // ---------------------------------------------------------------- Regalia: armas e materiais
    /** Cetro Régio: arma corpo a corpo; clique direito dispara um leque de 3 projéteis teleguiados. */
    public static final Item REGAL_SCEPTER = register("regal_scepter", Item::new,
            new Item.Properties().sword(regaliaTool(2200, 4.0F, 22), 3.0F, -2.6F));
    /** Varinha Régia: leve; clique direito dispara 1 projétil de ametista. */
    public static final Item REGAL_WAND = register("regal_wand", Item::new,
            new Item.Properties().sword(regaliaTool(1200, 2.0F, 25), 1.0F, -2.0F));

    /** Materiais intermediários das receitas da Regalia. */
    public static final Item GOLDEN_FILIGREE = register("golden_filigree", Item::new, new Item.Properties());
    public static final Item CUT_AMETHYST_CLUSTER = register("cut_amethyst_cluster", Item::new, new Item.Properties());
    public static final Item SHADOW_SILK = register("shadow_silk", Item::new, new Item.Properties());
    public static final Item REGAL_CORE = register("regal_core", Item::new, new Item.Properties().stacksTo(16));

    public static final CreativeModeTab TAB = Registry.register(BuiltInRegistries.CREATIVE_MODE_TAB,
            ResourceKey.create(Registries.CREATIVE_MODE_TAB, id("main")),
            CreativeModeTab.builder(CreativeModeTab.Row.TOP, 0)
                    .title(Component.translatable("itemGroup.amethystguardian.main"))
                    .icon(() -> new ItemStack(AmethystGuardianFabric.CRYSTAL_ESSENCE_ITEM))
                    .displayItems((params, output) -> {
                        output.accept(AmethystGuardianFabric.CRYSTAL_ESSENCE_ITEM);
                        for (int s = 0; s < SET_COUNT; s++) {
                            output.accept(HELMETS[s]);
                            output.accept(CHESTPLATES[s]);
                            output.accept(LEGGINGS[s]);
                            output.accept(BOOTS[s]);
                        }
                        output.accept(AMETHYST_BLADE);
                        output.accept(PRISMATIC_SABER);
                        output.accept(ABYSSAL_GREATSWORD);
                        output.accept(CRYSTAL_KATANA);
                        output.accept(GEODE_SCIMITAR);
                        output.accept(STELLAR_EDGE);
                        output.accept(AMETHYST_BOW);
                        output.accept(REGAL_SCEPTER);
                        output.accept(REGAL_WAND);
                        output.accept(GOLDEN_FILIGREE);
                        output.accept(CUT_AMETHYST_CLUSTER);
                        output.accept(SHADOW_SILK);
                        output.accept(REGAL_CORE);
                    })
                    .build());

    /** Chamado no onInitialize: carrega a classe (registra os itens) e liga os eventos. */
    public static void init() {
        ServerTickEvents.END_SERVER_TICK.register(AmethystItems::tick);
        ServerLivingEntityEvents.AFTER_DAMAGE.register(AmethystItems::afterDamage);
        UseItemCallback.EVENT.register(AmethystItems::useRegalWeapon);
        ServerEntityEvents.ENTITY_LOAD.register((entity, world) -> {
            if (entity instanceof AbstractArrow arrow && arrow.getOwner() instanceof LivingEntity owner
                    && (owner.getMainHandItem().is(AMETHYST_BOW) || owner.getOffhandItem().is(AMETHYST_BOW))) {
                arrow.setBaseDamage(3.5D);
                ARROWS.add(new Tracked(arrow));
            }
        });
    }

    // ---------------------------------------------------------------- conjuntos de armadura
    private static boolean fullSet(LivingEntity e, int s) {
        return e.getItemBySlot(EquipmentSlot.HEAD).is(HELMETS[s])
                && e.getItemBySlot(EquipmentSlot.CHEST).is(CHESTPLATES[s])
                && e.getItemBySlot(EquipmentSlot.LEGS).is(LEGGINGS[s])
                && e.getItemBySlot(EquipmentSlot.FEET).is(BOOTS[s]);
    }

    private static void tick(MinecraftServer server) {
        int t = server.getTickCount();
        if (t % 5 == 0) {
            for (ServerPlayer player : server.getPlayerList().getPlayers()) {
                for (int s = 0; s < SET_COUNT; s++) {
                    if (!fullSet(player, s)) continue;
                    ServerLevel level = (ServerLevel) player.level();
                    double x = player.getX(), y = player.getY(), z = player.getZ();
                    if (t % 40 == 0 && s != 0) {            // Ametista: Espinhos de Cristal (em afterDamage), sem efeito de poção
                        Holder<net.minecraft.world.effect.MobEffect> effect = switch (s) {
                            case 1 -> MobEffects.SPEED;
                            case 2 -> MobEffects.STRENGTH;
                            default -> MobEffects.REGENERATION;
                        };
                        player.addEffect(new MobEffectInstance(effect, 100, 0, true, false, true));
                        if (s == REGALIA) player.addEffect(new MobEffectInstance(MobEffects.RESISTANCE, 100, 0, true, false, true));
                    }
                    double a = t * 0.12D;
                    switch (s) {
                        case 0 -> { // Ametista: brilhos subindo em volta
                            EfeitosConfig.particulas(level, GuardianVfx.sparkle(), x + Math.cos(a) * 0.55D, y + 0.2D + (t % 40) * 0.04D, z + Math.sin(a) * 0.55D, 1, 0.0D, 0.0D, 0.0D, 0.0D);
                        }
                        case 1 -> { // Prismática: duas faíscas girando em alturas diferentes
                            EfeitosConfig.particulas(level, GuardianVfx.flare(), x + Math.cos(a) * 0.6D, y + 1.6D, z + Math.sin(a) * 0.6D, 1, 0.0D, 0.0D, 0.0D, 0.0D);
                            EfeitosConfig.particulas(level, GuardianVfx.sparkle(), x + Math.cos(a + Math.PI) * 0.6D, y + 0.5D, z + Math.sin(a + Math.PI) * 0.6D, 1, 0.0D, 0.0D, 0.0D, 0.0D);
                        }
                        case REGALIA -> { // Regalia: auréola dourada girando sobre a coroa + brilhos caindo das asas
                            EfeitosConfig.particulas(level, GuardianVfx.flare(), x + Math.cos(a * 1.6D) * 0.45D, y + 2.35D, z + Math.sin(a * 1.6D) * 0.45D, 1, 0.0D, 0.0D, 0.0D, 0.0D);
                            double back = Math.toRadians(player.getYRot());
                            double bx = x + Math.sin(back) * 0.35D, bz = z - Math.cos(back) * 0.35D;
                            EfeitosConfig.particulas(level, GuardianVfx.sparkle(), bx, y + 1.9D, bz, 1, 0.45D, 0.25D, 0.15D, 0.0D);
                            if (t % 20 == 0) EfeitosConfig.particulas(level, GuardianVfx.rune(), x, y + 0.05D, z, 1, 0.0D, 0.0D, 0.0D, 0.0D);
                        }
                        default -> { // Abissal: runas no chão e fumaça de cristal
                            EfeitosConfig.particulas(level, GuardianVfx.glow(), x, y + 0.05D, z, 1, 0.3D, 0.0D, 0.3D, 0.0D);
                            if (t % 20 == 0) EfeitosConfig.particulas(level, GuardianVfx.rune(), x, y + 0.05D, z, 1, 0.0D, 0.0D, 0.0D, 0.0D);
                        }
                    }
                }
            }
        }
        tickArrows();
    }

    // ---------------------------------------------------------------- efeitos das armas
    private static void afterDamage(LivingEntity victim, net.minecraft.world.damagesource.DamageSource source,
                                    float baseDamage, float damageTaken, boolean blocked) {
        if (blocked || damageTaken <= 0.0F) return;
        if (!(source.getEntity() instanceof LivingEntity attacker) || source.getDirectEntity() != attacker) return;
        if (!(victim.level() instanceof ServerLevel level)) return;
        // (1.9.15) bônus do conjunto de Ametista: Espinhos de Cristal (quem bate corpo a corpo leva 2 de dano e é empurrado)
        if (victim != attacker && fullSet(victim, 0) && !source.is(net.minecraft.tags.DamageTypeTags.AVOIDS_GUARDIAN_THORNS)
                && !source.is(net.minecraft.world.damagesource.DamageTypes.THORNS)) {
            if (attacker.hurtServer(level, level.damageSources().thorns(victim), 2.0F)) {
                double dx = attacker.getX() - victim.getX(), dz = attacker.getZ() - victim.getZ();
                attacker.knockback(0.35D, -dx, -dz);
                GuardianVfx.burst(level, GuardianVfx.shard(), attacker.getX(), attacker.getY() + attacker.getBbHeight() * 0.5D, attacker.getZ(), 6, 0.14D);
                EfeitosConfig.som(level, null, victim.blockPosition(), SoundEvents.AMETHYST_CLUSTER_BREAK, net.minecraft.sounds.SoundSource.PLAYERS, 0.6F, 1.4F, EfeitosConfig.Cat.ARMAS);
            }
        }
        ItemStack hand = attacker.getMainHandItem();
        double x = victim.getX(), y = victim.getY() + victim.getBbHeight() * 0.5D, z = victim.getZ();
        if (hand.is(AMETHYST_BLADE)) {
            GuardianVfx.burst(level, GuardianVfx.shard(), x, y, z, 8, 0.12D);
        } else if (hand.is(PRISMATIC_SABER)) {
            victim.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 80, 0));
            GuardianVfx.burst(level, GuardianVfx.sparkle(), x, y, z, 12, 0.18D);
            GuardianVfx.burst(level, GuardianVfx.flare(), x, y, z, 3, 0.1D);
        } else if (hand.is(ABYSSAL_GREATSWORD)) {
            victim.addEffect(new MobEffectInstance(MobEffects.WITHER, 60, 0));
            GuardianVfx.shockwave(level, GuardianVfx.glow(), x, victim.getY() + 0.2D, z, 14, 0.3D);
            GuardianVfx.burst(level, GuardianVfx.shard(), x, y, z, 10, 0.16D);
        } else if (hand.is(CRYSTAL_KATANA)) {
            victim.addEffect(new MobEffectInstance(MobEffects.POISON, 100, 0));
            GuardianVfx.beam(level, GuardianVfx.sparkle(), new Vec3(x - 0.6D, y + 0.5D, z), new Vec3(x + 0.6D, y - 0.5D, z), 0.15D);
        } else if (hand.is(GEODE_SCIMITAR)) {
            attacker.heal(Math.max(1.0F, damageTaken * 0.2F));
            GuardianVfx.burst(level, GuardianVfx.glow(), attacker.getX(), attacker.getY() + 1.0D, attacker.getZ(), 6, 0.1D);
            GuardianVfx.burst(level, GuardianVfx.shard(), x, y, z, 8, 0.12D);
        } else if (hand.is(REGAL_SCEPTER)) {
            victim.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 60, 1));
            victim.addEffect(new MobEffectInstance(MobEffects.GLOWING, 100, 0));
            GuardianVfx.shockwave(level, GuardianVfx.flare(), x, victim.getY() + 0.2D, z, 12, 0.25D);
            GuardianVfx.burst(level, GuardianVfx.shard(), x, y, z, 12, 0.18D);
        } else if (hand.is(REGAL_WAND)) {
            GuardianVfx.burst(level, GuardianVfx.sparkle(), x, y, z, 10, 0.16D);
        } else if (hand.is(STELLAR_EDGE)) {
            attacker.addEffect(new MobEffectInstance(MobEffects.STRENGTH, 60, 0));
            GuardianVfx.burst(level, GuardianVfx.flare(), x, y, z, 8, 0.25D);
            GuardianVfx.burst(level, GuardianVfx.sparkle(), x, y, z, 14, 0.2D);
        }
    }

    // ---------------------------------------------------------------- cetro e varinha (clique direito)
    private static InteractionResult useRegalWeapon(Player player, Level world, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        boolean scepter = stack.is(REGAL_SCEPTER);
        if (!scepter && !stack.is(REGAL_WAND)) return InteractionResult.PASS;
        if (player.getCooldowns().isOnCooldown(stack)) return InteractionResult.PASS;
        if (!(world instanceof ServerLevel level)) return InteractionResult.SUCCESS;

        Vec3 look = player.getLookAngle();
        int shots = scepter ? 3 : 1;
        for (int i = 0; i < shots; i++) {
            double spread = (i - (shots - 1) / 2.0D) * 0.22D;
            double cos = Math.cos(spread), sin = Math.sin(spread);
            AmethystBoltEntity bolt = new AmethystBoltEntity(level, player);
            bolt.setPlayerDamage(scepter ? 6.0F : 4.0F);
            bolt.shoot(look.x * cos - look.z * sin, look.y, look.x * sin + look.z * cos, scepter ? 1.6F : 1.9F, 0.0F);
            level.addFreshEntity(bolt);
        }
        Vec3 tip = player.getEyePosition().add(look.scale(0.8D));
        GuardianVfx.burst(level, scepter ? GuardianVfx.flare() : GuardianVfx.sparkle(), tip.x, tip.y, tip.z, scepter ? 10 : 5, 0.12D);
        EfeitosConfig.som(level, null, player.getX(), player.getY(), player.getZ(),
                SoundEvents.AMETHYST_BLOCK_RESONATE, SoundSource.PLAYERS, 0.9F, scepter ? 0.9F : 1.5F, EfeitosConfig.Cat.ARMAS);
        player.getCooldowns().addCooldown(stack, scepter ? 50 : 16);
        if (!player.getAbilities().instabuild) stack.hurtAndBreak(1, player, hand == InteractionHand.MAIN_HAND ? EquipmentSlot.MAINHAND : EquipmentSlot.OFFHAND);
        return InteractionResult.SUCCESS;
    }

    // ---------------------------------------------------------------- flechas do arco
    private static final class Tracked {
        final AbstractArrow arrow;
        Vec3 last;
        Tracked(AbstractArrow arrow) { this.arrow = arrow; this.last = arrow.position(); }
    }

    private static final List<Tracked> ARROWS = new ArrayList<>();

    private static void tickArrows() {
        Iterator<Tracked> it = ARROWS.iterator();
        while (it.hasNext()) {
            Tracked t = it.next();
            AbstractArrow a = t.arrow;
            if (!(a.level() instanceof ServerLevel level)) { it.remove(); continue; }
            boolean stopped = a.getDeltaMovement().lengthSqr() < 1.0E-4D;
            if (a.isRemoved() || stopped) {
                Vec3 at = a.isRemoved() ? t.last : a.position();
                GuardianVfx.burst(level, GuardianVfx.shard(), at.x, at.y, at.z, 10, 0.14D);
                GuardianVfx.burst(level, GuardianVfx.flare(), at.x, at.y, at.z, 4, 0.1D);
                GuardianVfx.shockwave(level, GuardianVfx.sparkle(), at.x, at.y, at.z, 10, 0.18D);
                it.remove();
                continue;
            }
            t.last = a.position();
            Vec3 v = a.getDeltaMovement();
            EfeitosConfig.particulas(level, GuardianVfx.sparkle(), t.last.x, t.last.y, t.last.z, 0, -v.x * 0.1D, -v.y * 0.1D, -v.z * 0.1D, 0.4D);
            EfeitosConfig.particulas(level, GuardianVfx.glow(), t.last.x, t.last.y, t.last.z, 1, 0.04D, 0.04D, 0.04D, 0.0D);
        }
    }
}
