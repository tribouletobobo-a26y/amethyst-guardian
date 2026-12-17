package br.com.amethystguardian.client;

import br.com.amethystguardian.entity.AmethystGuardianEntity;
import com.geckolib.renderer.GeoEntityRenderer;
import com.geckolib.renderer.layer.builtin.AutoGlowingGeoLayer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;

public final class AmethystGuardianRenderer extends GeoEntityRenderer<AmethystGuardianEntity, LivingEntityRenderState> {
    public AmethystGuardianRenderer(EntityRendererProvider.Context context) {
        super(context, new AmethystGuardianModel());
        // Glow mask is deliberately translucent so the original wing texture remains visible.
        withRenderLayer(new AutoGlowingGeoLayer<>(this));
    }

    @Override
    public void addRenderData(AmethystGuardianEntity animatable, Void relatedObject,
                              LivingEntityRenderState renderState, float partialTick) {
        renderState.addGeckolibData(AmethystGuardianModel.FLYING_FORM, animatable.isFlyingForm());
    }
}
