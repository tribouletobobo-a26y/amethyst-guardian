package arcanecreatures.client;

import arcanecreatures.client.entity.renderer.AmethystGuardianRenderer;
import arcanecreatures.entity.ModEntityTypes;
import net.fabricmc.api.ClientModInitializer;
import net.minecraft.client.renderer.entity.EntityRenderers;

public class ArcaneCreaturesClient implements ClientModInitializer {
    @Override
    public void onInitializeClient() {
        EntityRenderers.register(ModEntityTypes.AMETHYST_GUARDIAN, AmethystGuardianRenderer::new);
    }
}
