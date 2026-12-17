package br.com.amethystguardian.client;

import br.com.amethystguardian.AmethystGuardianFabric;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.EntityModel;
import net.minecraft.util.LightCoordsUtil;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.SubmitNodeCollector;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;

/**
 * Renderiza a esfera texturizada em volta do corpo do jogador.
 *
 * A geometria é submetida ao pipeline de entidades translúcidas (compatível
 * com a transparência aprimorada/OIT do Minecraft 26.3). A malha é gerada
 * por frame para permitir pulsação e rotação suaves sem entidades auxiliares.
 */
public final class AmethystShieldRenderLayer<M extends EntityModel<AvatarRenderState>>
        extends RenderLayer<AvatarRenderState, M> {

    private static final Identifier TEXTURE = Identifier.fromNamespaceAndPath(
            AmethystGuardianFabric.MOD_ID,
            "textures/entity/amethyst_shield_facets.png"
    );

    private static final RenderType RENDER_TYPE = RenderTypes.entityTranslucentEmissive(TEXTURE);

    /** Geodésica de 80 faces (icosaedro subdividido 1x): triângulos de 9 floats (3 vértices xyz). */
    private static final float[][] SHELL = buildGeodesic();
    /** Cristal em losango (octaedro alongado) que orbita o jogador. */
    private static final float[][] SHARD = buildShard();
    private static final int SHARD_COUNT = 6;

    public AmethystShieldRenderLayer(RenderLayerParent<AvatarRenderState, M> parent) {
        super(parent);
    }

    @Override
    public void submit(PoseStack poseStack,
                       SubmitNodeCollector collector,
                       int lightCoords,
                       AvatarRenderState state,
                       float yRot,
                       float xRot) {
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft.level == null || state.isInvisible || state.isSpectator) {
            return;
        }

        Entity renderedEntity = minecraft.level.getEntity(state.id);
        if (!(renderedEntity instanceof Player player)
                || !player.hasEffect(AmethystGuardianFabric.AMETHYST_SHIELD_EFFECT)) {
            return;
        }

        // O escudo só existe em 3ª pessoa: nunca desenha para o próprio jogador na visão de 1ª pessoa
        // (a HUD mostra o estado do escudo nesse caso).
        if (minecraft.player != null
                && (minecraft.player == player || minecraft.player.getId() == state.id)
                && minecraft.options.getCameraType().isFirstPerson()) {
            return;
        }

        float time = state.ageInTicks;
        float playerHeight = Math.max(1.0F, state.boundingBoxHeight);
        float playerWidth = player.getBbWidth();
        // Cobre o corpo inteiro (cabeça aos pés) com folga para ombros e braços.
        float radiusXZ = Math.max(0.74F, playerWidth * 1.25F);
        float radiusY = playerHeight * 0.64F;

        float pulse = 1.0F + 0.02F * (float) Math.sin(time * 0.14F);
        var shieldEffect = player.getEffect(AmethystGuardianFabric.AMETHYST_SHIELD_EFFECT);
        float hit = 0.0F;
        if (shieldEffect != null && shieldEffect.getAmplifier() >= 1) {
            // Golpe absorvido: a casca expande e recolhe numa onda curta.
            float progress = 1.0F - Math.max(0.0F, Math.min(8.0F, shieldEffect.getDuration())) / 8.0F;
            hit = (float) Math.sin(progress * Math.PI);
            pulse += 0.17F * hit;
        }
        final float fHit = hit;
        final float fTime = time;

        poseStack.pushPose();
        // Nas camadas de render a origem fica 1,501 bloco ACIMA dos pés e o eixo Y é invertido
        // (a entidade é desenhada de cabeça para baixo). Para centrar no meio do corpo: 1,501 - metade da altura.
        poseStack.translate(0.0F, 1.501F - playerHeight * 0.50F, 0.0F);
        poseStack.scale(radiusXZ * pulse, radiusY * pulse, radiusXZ * pulse);

        collector.submitCustomGeometry(poseStack, RENDER_TYPE, (pose, buffer) -> {
            // Casca externa (gira devagar) e casca interna (gira ao contrário) criam profundidade.
            drawShell(buffer, pose, 1.00F, fTime * 0.012F, 175 + (int) (60 * fHit));
            drawShell(buffer, pose, 0.90F, -fTime * 0.018F + 0.5F, 95 + (int) (60 * fHit));
            // Cristais em órbita.
            for (int i = 0; i < SHARD_COUNT; i++) {
                float a = fTime * 0.05F + i * (float) (Math.PI * 2.0 / SHARD_COUNT);
                float bob = (float) Math.sin(fTime * 0.09F + i * 1.7F) * 0.34F;
                float ox = (float) Math.cos(a) * 1.16F, oz = (float) Math.sin(a) * 1.16F;
                drawShard(buffer, pose, ox, bob, oz, 0.13F, a * 2.0F, 235);
            }
        });

        poseStack.popPose();
    }

    private static void drawShell(VertexConsumer buffer, PoseStack.Pose pose, float scale, float rot, int alpha) {
        float cs = (float) Math.cos(rot), sn = (float) Math.sin(rot);
        for (float[] t : SHELL) {
            tri(buffer, pose, t, scale, cs, sn, 0, 0, 0, alpha, false);
            tri(buffer, pose, t, scale, cs, sn, 0, 0, 0, alpha, true); // dupla face: visível por dentro e por fora
        }
    }

    private static void drawShard(VertexConsumer buffer, PoseStack.Pose pose, float ox, float oy, float oz,
                                  float scale, float rot, int alpha) {
        float cs = (float) Math.cos(rot), sn = (float) Math.sin(rot);
        for (float[] t : SHARD) {
            tri(buffer, pose, t, scale, cs, sn, ox, oy, oz, alpha, false);
            tri(buffer, pose, t, scale, cs, sn, ox, oy, oz, alpha, true);
        }
    }

    private static final float[][] UV = {{0.0F, 0.0F}, {1.0F, 0.0F}, {0.5F, 1.0F}};

    private static void tri(VertexConsumer buffer, PoseStack.Pose pose, float[] t, float scale, float cs, float sn,
                            float ox, float oy, float oz, int alpha, boolean reverse) {
        for (int k = 0; k < 3; k++) {
            int i = reverse ? 2 - k : k;
            float x = t[i * 3], y = t[i * 3 + 1], z = t[i * 3 + 2];
            float rx = (x * cs - z * sn) * scale + ox;
            float rz = (x * sn + z * cs) * scale + oz;
            float ry = y * scale + oy;
            float nx = x, ny = y, nz = z;
            float len = (float) Math.sqrt(nx * nx + ny * ny + nz * nz);
            if (len > 0.0001F) { nx /= len; ny /= len; nz /= len; }
            if (reverse) { nx = -nx; ny = -ny; nz = -nz; }
            buffer.addVertex(pose, rx, ry, rz)
                    .setColor(255, 255, 255, alpha)
                    .setUv(UV[i][0], UV[i][1])
                    .setOverlay(OverlayTexture.NO_OVERLAY)
                    .setLight(LightCoordsUtil.FULL_BRIGHT)
                    .setNormal(pose, nx, ny, nz);
        }
    }

    // ---------------------------------------------------------------- geometria
    private static float[][] buildGeodesic() {
        float p = (1.0F + (float) Math.sqrt(5.0)) / 2.0F;
        float[][] v = {
                {-1, p, 0}, {1, p, 0}, {-1, -p, 0}, {1, -p, 0},
                {0, -1, p}, {0, 1, p}, {0, -1, -p}, {0, 1, -p},
                {p, 0, -1}, {p, 0, 1}, {-p, 0, -1}, {-p, 0, 1}
        };
        int[][] f = {
                {0, 11, 5}, {0, 5, 1}, {0, 1, 7}, {0, 7, 10}, {0, 10, 11},
                {1, 5, 9}, {5, 11, 4}, {11, 10, 2}, {10, 7, 6}, {7, 1, 8},
                {3, 9, 4}, {3, 4, 2}, {3, 2, 6}, {3, 6, 8}, {3, 8, 9},
                {4, 9, 5}, {2, 4, 11}, {6, 2, 10}, {8, 6, 7}, {9, 8, 1}
        };
        java.util.List<float[]> out = new java.util.ArrayList<>();
        for (int[] face : f) {
            float[] a = norm(v[face[0]]), b = norm(v[face[1]]), c = norm(v[face[2]]);
            float[] ab = norm(mid(a, b)), bc = norm(mid(b, c)), ca = norm(mid(c, a));
            addTri(out, a, ab, ca);
            addTri(out, b, bc, ab);
            addTri(out, c, ca, bc);
            addTri(out, ab, bc, ca);
        }
        return out.toArray(new float[0][]);
    }

    private static float[][] buildShard() {
        float[] top = {0, 1.7F, 0}, bot = {0, -1.7F, 0};
        float[][] eq = {{0.8F, 0, 0}, {0, 0, 0.8F}, {-0.8F, 0, 0}, {0, 0, -0.8F}};
        java.util.List<float[]> out = new java.util.ArrayList<>();
        for (int i = 0; i < 4; i++) {
            float[] a = eq[i], b = eq[(i + 1) % 4];
            addTri(out, top, b, a);
            addTri(out, bot, a, b);
        }
        return out.toArray(new float[0][]);
    }

    private static void addTri(java.util.List<float[]> out, float[] a, float[] b, float[] c) {
        out.add(new float[]{a[0], a[1], a[2], b[0], b[1], b[2], c[0], c[1], c[2]});
    }

    private static float[] mid(float[] a, float[] b) {
        return new float[]{(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2};
    }

    private static float[] norm(float[] a) {
        float l = (float) Math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]);
        return new float[]{a[0] / l, a[1] / l, a[2] / l};
    }
}
