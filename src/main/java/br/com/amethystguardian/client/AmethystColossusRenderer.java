package br.com.amethystguardian.client;

import br.com.amethystguardian.boss.AmethystColossusEntity;
import com.geckolib.renderer.GeoEntityRenderer;
import com.geckolib.renderer.layer.builtin.AutoGlowingGeoLayer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;

/** Renderer do chefe: olhos, núcleo e cristais brilham no escuro (amethyst_colossus_glowmask.png); a foice vem do item na mão. */
public final class AmethystColossusRenderer extends GeoEntityRenderer<AmethystColossusEntity, LivingEntityRenderState> {
    public AmethystColossusRenderer(EntityRendererProvider.Context context) {
        super(context, new AmethystColossusModel());
        withRenderLayer(new AutoGlowingGeoLayer<>(this));
        withRenderLayer(new ScytheInHandLayer(context, this));     // a Foice de Ametista (item independente) na mão esquerda
        this.shadowRadius = 1.4F;
    }
}
