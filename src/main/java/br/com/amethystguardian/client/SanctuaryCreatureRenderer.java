package br.com.amethystguardian.client;

import com.geckolib.animatable.GeoEntity;
import com.geckolib.renderer.GeoEntityRenderer;
import com.geckolib.renderer.layer.builtin.AutoGlowingGeoLayer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.world.entity.Mob;

/** Renderer GeckoLib das criaturas do santuário; olhos e cristais brilham no escuro (&lt;nome&gt;_glowmask.png). */
public final class SanctuaryCreatureRenderer<T extends Mob & GeoEntity> extends GeoEntityRenderer<T, LivingEntityRenderState> {
    public SanctuaryCreatureRenderer(EntityRendererProvider.Context context, String nome, float sombra) {
        this(context, nome, sombra, 1.0F);
    }

    /** escala: (1.9.16) o Guardião de Geodo, a Aranha e a Sentinela ficaram menores para caber nos corredores (3 de largura) */
    public SanctuaryCreatureRenderer(EntityRendererProvider.Context context, String nome, float sombra, float escala) {
        super(context, new SanctuaryCreatureModel<>(nome));
        if (escala != 1.0F) withScale(escala);
        withRenderLayer(new BrilhoGeoLayer<>(this));
        this.shadowRadius = sombra;
    }
}
