package br.com.amethystguardian.client;

import com.geckolib.animatable.GeoAnimatable;
import com.geckolib.renderer.base.GeoRenderState;
import com.geckolib.renderer.base.GeoRenderer;
import com.geckolib.renderer.layer.builtin.AutoGlowingGeoLayer;
import net.minecraft.client.renderer.rendertype.RenderType;
import org.jspecify.annotations.Nullable;

/** Brilho no escuro (texturas _glowmask) que respeita a opção "Brilho no escuro" das configurações. */
public class BrilhoGeoLayer<T extends GeoAnimatable, O, R extends GeoRenderState> extends AutoGlowingGeoLayer<T, O, R> {
    public BrilhoGeoLayer(GeoRenderer<T, O, R> renderer) { super(renderer); }

    @Override
    protected @Nullable RenderType getRenderType(R renderState) {
        return GuardianClientOptions.brilho() ? super.getRenderType(renderState) : null;
    }
}
