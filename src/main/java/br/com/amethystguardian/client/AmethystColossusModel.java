package br.com.amethystguardian.client;

import br.com.amethystguardian.AmethystGuardianFabric;
import br.com.amethystguardian.boss.AmethystColossusEntity;
import com.geckolib.model.GeoModel;
import com.geckolib.renderer.base.GeoRenderState;
import net.minecraft.resources.Identifier;

/** Modelo GeckoLib do Colosso de Ametista (geo + animações + textura com glowmask). */
public final class AmethystColossusModel extends GeoModel<AmethystColossusEntity> {
    private static final Identifier MODEL = Identifier.fromNamespaceAndPath(AmethystGuardianFabric.MOD_ID, "entity/amethyst_colossus");
    private static final Identifier ANIMATION = Identifier.fromNamespaceAndPath(AmethystGuardianFabric.MOD_ID, "entity/amethyst_colossus");
    private static final Identifier TEXTURE = Identifier.fromNamespaceAndPath(AmethystGuardianFabric.MOD_ID, "textures/entity/amethyst_colossus.png");

    @Override public Identifier getModelResource(GeoRenderState renderState) { return MODEL; }
    @Override public Identifier getTextureResource(GeoRenderState renderState) { return TEXTURE; }
    @Override public Identifier getAnimationResource(AmethystColossusEntity animatable) { return ANIMATION; }
}
