package arcanecreatures.entity;

import arcanecreatures.ArcaneCreatures;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.EntityType;

public final class ModEntityTypeIds {
    public static final ResourceKey<EntityType<?>> AMETHYST_GUARDIAN = ResourceKey.create(Registries.ENTITY_TYPE, ArcaneCreatures.id("amethyst_guardian"));
    private ModEntityTypeIds() {}
}
