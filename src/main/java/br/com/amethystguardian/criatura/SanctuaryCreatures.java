package br.com.amethystguardian.criatura;

import br.com.amethystguardian.AmethystGuardianFabric;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;

/** Registro das criaturas do Santuário do Geodo (1.8.0). Elas nascem com as salas da estrutura. */
public final class SanctuaryCreatures {
    private SanctuaryCreatures() {}

    private static <T extends net.minecraft.world.entity.Entity> EntityType<T> registrar(String nome, EntityType.Builder<T> builder) {
        Identifier id = Identifier.fromNamespaceAndPath(AmethystGuardianFabric.MOD_ID, nome);
        return Registry.register(BuiltInRegistries.ENTITY_TYPE, id, builder.build(ResourceKey.create(Registries.ENTITY_TYPE, id)));
    }

    public static final EntityType<AmethystSkeletonEntity> AMETHYST_SKELETON = registrar("amethyst_skeleton",
            EntityType.Builder.<AmethystSkeletonEntity>of(AmethystSkeletonEntity::new, MobCategory.MONSTER).sized(0.6F, 2.0F).clientTrackingRange(8));
    public static final EntityType<GeodeGolemEntity> GEODE_GOLEM = registrar("geode_golem",
            EntityType.Builder.<GeodeGolemEntity>of(GeodeGolemEntity::new, MobCategory.MONSTER).sized(1.4F, 2.2F).clientTrackingRange(10));
    public static final EntityType<CrystalSpiderEntity> CRYSTAL_SPIDER = registrar("crystal_spider",
            EntityType.Builder.<CrystalSpiderEntity>of(CrystalSpiderEntity::new, MobCategory.MONSTER).sized(1.5F, 1.0F).clientTrackingRange(8));
    public static final EntityType<AmethystMiteEntity> AMETHYST_MITE = registrar("amethyst_mite",
            EntityType.Builder.<AmethystMiteEntity>of(AmethystMiteEntity::new, MobCategory.MONSTER).sized(0.5F, 0.35F).clientTrackingRange(8));
    public static final EntityType<PhantomSentinelEntity> PHANTOM_SENTINEL = registrar("phantom_sentinel",
            EntityType.Builder.<PhantomSentinelEntity>of(PhantomSentinelEntity::new, MobCategory.MONSTER).sized(0.8F, 2.0F).clientTrackingRange(8));

    /** Regras para nascer sozinhas dentro do santuário (spawn_overrides da estrutura): no chão, com qualquer luz
     *  (as salas são iluminadas), fora do modo Pacífico. A Sentinela flutua, então não precisa de chão. */
    private static void regrasDeNascimento() {
        net.minecraft.world.entity.SpawnPlacements.register(AMETHYST_SKELETON, net.minecraft.world.entity.SpawnPlacementTypes.ON_GROUND,
                net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, net.minecraft.world.entity.monster.Monster::checkAnyLightMonsterSpawnRules);
        net.minecraft.world.entity.SpawnPlacements.register(CRYSTAL_SPIDER, net.minecraft.world.entity.SpawnPlacementTypes.ON_GROUND,
                net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, net.minecraft.world.entity.monster.Monster::checkAnyLightMonsterSpawnRules);
        net.minecraft.world.entity.SpawnPlacements.register(GEODE_GOLEM, net.minecraft.world.entity.SpawnPlacementTypes.ON_GROUND,
                net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, net.minecraft.world.entity.monster.Monster::checkAnyLightMonsterSpawnRules);
        net.minecraft.world.entity.SpawnPlacements.register(PHANTOM_SENTINEL, net.minecraft.world.entity.SpawnPlacementTypes.NO_RESTRICTIONS,
                net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, net.minecraft.world.entity.monster.Monster::checkAnyLightMonsterSpawnRules);
    }

    // ovos de geração (1.8.9)
    private static net.minecraft.world.item.Item ovo(String nome, EntityType<?> tipo) {
        ResourceKey<net.minecraft.world.item.Item> key = ResourceKey.create(Registries.ITEM, Identifier.fromNamespaceAndPath(AmethystGuardianFabric.MOD_ID, nome + "_spawn_egg"));
        return Registry.register(BuiltInRegistries.ITEM, key,
                new net.minecraft.world.item.SpawnEggItem(new net.minecraft.world.item.Item.Properties().setId(key).spawnEgg(tipo)));
    }
    public static final net.minecraft.world.item.Item[] OVOS = {
            ovo("amethyst_skeleton", AMETHYST_SKELETON), ovo("geode_golem", GEODE_GOLEM),
            ovo("crystal_spider", CRYSTAL_SPIDER), ovo("phantom_sentinel", PHANTOM_SENTINEL),
            ovo("amethyst_mite", AMETHYST_MITE)};

    public static void init() {
        regrasDeNascimento();
        FabricDefaultAttributeRegistry.register(AMETHYST_SKELETON, AmethystSkeletonEntity.createAttributes());
        FabricDefaultAttributeRegistry.register(GEODE_GOLEM, GeodeGolemEntity.createAttributes());
        FabricDefaultAttributeRegistry.register(CRYSTAL_SPIDER, CrystalSpiderEntity.createAttributes());
        FabricDefaultAttributeRegistry.register(AMETHYST_MITE, AmethystMiteEntity.createAttributes());
        FabricDefaultAttributeRegistry.register(PHANTOM_SENTINEL, PhantomSentinelEntity.createAttributes());
    }
}
