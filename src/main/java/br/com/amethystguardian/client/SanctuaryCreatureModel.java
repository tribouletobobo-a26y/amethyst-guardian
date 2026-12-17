package br.com.amethystguardian.client;

import br.com.amethystguardian.AmethystGuardianFabric;
import com.geckolib.animatable.GeoEntity;
import com.geckolib.model.GeoModel;
import com.geckolib.renderer.base.GeoRenderState;
import net.minecraft.resources.Identifier;

/** Modelo GeckoLib genérico das criaturas do santuário: entity/&lt;nome&gt; (geo + animação) e textures/entity/&lt;nome&gt;.png. */
public final class SanctuaryCreatureModel<T extends GeoEntity> extends GeoModel<T> {
    private final Identifier model, texture;

    public SanctuaryCreatureModel(String nome) {
        this.model = Identifier.fromNamespaceAndPath(AmethystGuardianFabric.MOD_ID, "entity/" + nome);
        this.texture = Identifier.fromNamespaceAndPath(AmethystGuardianFabric.MOD_ID, "textures/entity/" + nome + ".png");
    }

    @Override public Identifier getModelResource(GeoRenderState renderState) { return model; }
    @Override public Identifier getTextureResource(GeoRenderState renderState) { return texture; }
    @Override public Identifier getAnimationResource(T animatable) { return model; }
}
