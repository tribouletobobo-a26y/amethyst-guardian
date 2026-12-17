package arcanecreatures.client.entity.renderer;

import arcanecreatures.client.entity.model.AmethystGuardianGeoModel;
import arcanecreatures.entity.custom.AmethystGuardianEntity;
import com.geckolib.renderer.GeoEntityRenderer;
import com.geckolib.renderer.base.GeoRenderState;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;

/** GeckoLib renderer that swaps between the land and flight Blockbench rigs. */
public final class AmethystGuardianRenderer extends GeoEntityRenderer<AmethystGuardianEntity, LivingEntityRenderState> {
    public AmethystGuardianRenderer(EntityRendererProvider.Context context) {
        super(context, new AmethystGuardianGeoModel());
        this.shadowRadius = 0.25f;
    }

    @Override
    public void extractRenderState(AmethystGuardianEntity entity, LivingEntityRenderState renderState, float partialTick) {
        super.extractRenderState(entity, renderState, partialTick);
        ((GeoRenderState) renderState).addGeckolibData(AmethystGuardianGeoModel.FLYING_FORM, entity.isFlyingForm());
    }
}
