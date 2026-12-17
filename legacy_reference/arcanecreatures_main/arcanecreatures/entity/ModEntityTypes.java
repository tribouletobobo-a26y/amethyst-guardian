package arcanecreatures.entity;

import arcanecreatures.entity.custom.AmethystGuardianEntity;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;

public final class ModEntityTypes {
    public static final EntityType<AmethystGuardianEntity> AMETHYST_GUARDIAN = register(
        ModEntityTypeIds.AMETHYST_GUARDIAN,
        EntityType.Builder.<AmethystGuardianEntity>of(AmethystGuardianEntity::new, MobCategory.CREATURE)
            .sized(0.85f, 0.9f)
            .clientTrackingRange(8)
            .updateInterval(2),
        AmethystGuardianEntity.createAttributes()
    );

    private static <T extends Entity> EntityType<T> register(ResourceKey<EntityType<?>> key, EntityType.Builder<T> builder) {
        return Registry.register(BuiltInRegistries.ENTITY_TYPE, key, builder.build(key));
    }

    private static <T extends LivingEntity> EntityType<T> register(ResourceKey<EntityType<?>> key, EntityType.Builder<T> builder, AttributeSupplier.Builder attributes) {
        EntityType<T> type = register(key, builder);
        FabricDefaultAttributeRegistry.register(type, attributes);
        return type;
    }

    public static void initialize() {}
    private ModEntityTypes() {}
}
