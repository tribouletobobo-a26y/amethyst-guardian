package br.com.amethystguardian.client;

import br.com.amethystguardian.AmethystGuardianFabric;
import br.com.amethystguardian.entity.AmethystGuardianEntity;
import com.geckolib.constant.dataticket.DataTicket;
import com.geckolib.model.GeoModel;
import com.geckolib.renderer.base.GeoRenderState;
import net.minecraft.resources.Identifier;

/**
 * Seleciona os assets pelo estado copiado para o RenderState.
 * Não consulta a entidade diretamente na thread de renderização.
 */
public final class AmethystGuardianModel extends GeoModel<AmethystGuardianEntity> {
    public static final DataTicket<Boolean> FLYING_FORM =
            DataTicket.create("amethystguardian_flying_form", Boolean.class);

    private static final Identifier GROUND_MODEL =
            Identifier.fromNamespaceAndPath(AmethystGuardianFabric.MOD_ID, "entity/crystal_dragon");
    private static final Identifier WINGED_MODEL =
            Identifier.fromNamespaceAndPath(AmethystGuardianFabric.MOD_ID, "entity/crystal_dragon");

    private static final Identifier GROUND_ANIMATION =
            Identifier.fromNamespaceAndPath(AmethystGuardianFabric.MOD_ID, "entity/crystal_dragon");
    private static final Identifier WINGED_ANIMATION =
            Identifier.fromNamespaceAndPath(AmethystGuardianFabric.MOD_ID, "entity/crystal_dragon");

    private static final Identifier TEXTURE =
            Identifier.fromNamespaceAndPath(AmethystGuardianFabric.MOD_ID, "textures/entity/crystal_dragon_v3.png");

    @Override
    public Identifier getModelResource(GeoRenderState renderState) {
        return WINGED_MODEL;
    }

    @Override
    public Identifier getTextureResource(GeoRenderState renderState) {
        return TEXTURE;
    }

    @Override
    public Identifier getAnimationResource(AmethystGuardianEntity animatable) {
        return WINGED_ANIMATION;
    }
}
