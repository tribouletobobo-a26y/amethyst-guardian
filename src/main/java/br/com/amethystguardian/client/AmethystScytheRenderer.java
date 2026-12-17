package br.com.amethystguardian.client;

import br.com.amethystguardian.item.AmethystScytheItem;
import com.geckolib.renderer.GeoItemRenderer;
import com.geckolib.renderer.layer.builtin.AutoGlowingGeoLayer;

/**
 * Renderer GeckoLib da Foice de Ametista. O modelo, as animações e a textura são encontrados pelo id do item
 * (geckolib/models/item/amethyst_scythe.geo.json, geckolib/animations/item/amethyst_scythe.animation.json,
 * textures/item/amethyst_scythe.png). Lâmina, gema, anéis e estilhaços brilham (amethyst_scythe_glowmask.png).
 */
public final class AmethystScytheRenderer extends GeoItemRenderer<AmethystScytheItem> {
    public AmethystScytheRenderer() {
        super((AmethystScytheItem) AmethystScytheItem.AMETHYST_SCYTHE);
        withRenderLayer(new AutoGlowingGeoLayer<>(this));
    }
}
