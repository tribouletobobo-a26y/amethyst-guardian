package arcanecreatures.client.entity.model;

import arcanecreatures.ArcaneCreatures;
import arcanecreatures.entity.custom.AmethystGuardianEntity;
import com.geckolib.constant.dataticket.DataTicket;
import com.geckolib.model.GeoModel;
import com.geckolib.renderer.base.GeoRenderState;
import net.minecraft.resources.Identifier;

/** Selects one of the two independent Blockbench rigs using synchronized render-state data. */
public final class AmethystGuardianGeoModel extends GeoModel<AmethystGuardianEntity> {
    public static final DataTicket<Boolean> FLYING_FORM = DataTicket.create("arcane_creatures_flying_form", Boolean.class);

    private static final Identifier LAND_MODEL = ArcaneCreatures.id("entity/amethyst_guardian_land");
    private static final Identifier FLY_MODEL = ArcaneCreatures.id("entity/amethyst_guardian_fly");
    private static final Identifier LAND_ANIMATIONS = ArcaneCreatures.id("entity/amethyst_guardian_land");
    private static final Identifier FLY_ANIMATIONS = ArcaneCreatures.id("entity/amethyst_guardian_fly");
    private static final Identifier TEXTURE = ArcaneCreatures.id("textures/entity/amethyst_guardian.png");

    @Override
    public Identifier getModelResource(GeoRenderState renderState) {
        return renderState.getOrDefaultGeckolibData(FLYING_FORM, true) ? FLY_MODEL : LAND_MODEL;
    }

    @Override
    public Identifier getTextureResource(GeoRenderState renderState) {
        return TEXTURE;
    }

    @Override
    public Identifier getAnimationResource(AmethystGuardianEntity animatable) {
        return animatable.isFlyingForm() ? FLY_ANIMATIONS : LAND_ANIMATIONS;
    }
}
