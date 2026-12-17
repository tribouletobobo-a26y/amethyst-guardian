package br.com.amethystguardian.client;

import br.com.amethystguardian.AmethystGuardianFabric;
import br.com.amethystguardian.item.AmethystItems;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.Identifier;
import net.minecraft.util.LightCoordsUtil;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;

import java.util.ArrayList;
import java.util.List;

/**
 * Desenha a parte 3D das armaduras de ametista (chifres, ombreiras, capa, saias, cristais...) por cima da
 * armadura padrão, presa aos ossos do modelo do jogador. A geometria vem de {@link ArmorShapes}.
 */
public final class AmethystArmorRenderLayer<M extends EntityModel<AvatarRenderState>>
        extends RenderLayer<AvatarRenderState, M> {

    private static final Identifier TEXTURE = Identifier.fromNamespaceAndPath(
            AmethystGuardianFabric.MOD_ID, "textures/entity/armor_solid.png");
    private static final RenderType RENDER_TYPE = RenderTypes.entityTranslucentEmissive(TEXTURE);
    private static final String[] PART_NAMES = {"head", "body", "right_arm", "left_arm", "right_leg", "left_leg"};

    public AmethystArmorRenderLayer(RenderLayerParent<AvatarRenderState, M> parent) {
        super(parent);
    }

    private static Item[] items(int slot) {
        return switch (slot) {
            case ArmorShapes.SLOT_HEAD -> AmethystItems.HELMETS;
            case ArmorShapes.SLOT_CHEST -> AmethystItems.CHESTPLATES;
            case ArmorShapes.SLOT_LEGS -> AmethystItems.LEGGINGS;
            default -> AmethystItems.BOOTS;
        };
    }

    private static EquipmentSlot equipmentSlot(int slot) {
        return switch (slot) {
            case ArmorShapes.SLOT_HEAD -> EquipmentSlot.HEAD;
            case ArmorShapes.SLOT_CHEST -> EquipmentSlot.CHEST;
            case ArmorShapes.SLOT_LEGS -> EquipmentSlot.LEGS;
            default -> EquipmentSlot.FEET;
        };
    }

    @Override
    public void submit(PoseStack poseStack, SubmitNodeCollector collector, int lightCoords,
                       AvatarRenderState state, float yRot, float xRot) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null || state.isInvisible || state.isSpectator) return;
        Entity entity = mc.level.getEntity(state.id);
        if (!(entity instanceof Player player)) return;

        // cubos de todas as peças vestidas, agrupados por osso
        List<List<ArmorShapes.Cube>> byPart = new ArrayList<>();
        for (int i = 0; i < 6; i++) byPart.add(new ArrayList<>());
        boolean any = false;
        for (int slot = 0; slot < 4; slot++) {
            Item[] set = items(slot);
            var stack = player.getItemBySlot(equipmentSlot(slot));
            if (stack.isEmpty()) continue;
            for (int s = 0; s < set.length && s < ArmorShapes.SET_COUNT; s++) {
                if (stack.is(set[s])) {
                    for (ArmorShapes.Cube c : ArmorShapes.cubes(s, slot)) byPart.get(c.part).add(c);
                    any = true;
                }
            }
        }
        if (!any) return;

        float sway = (float) Math.sin(state.ageInTicks * 0.07F) * 3.0F + 2.0F;
        float sky = (lightCoords >> 20) & 15, block = (lightCoords >> 4) & 15;
        float light = 0.32F + 0.68F * Math.max(sky, block) / 15.0F;

        ModelPart root = getParentModel().root();
        for (int p = 0; p < 6; p++) {
            List<ArmorShapes.Cube> cubes = byPart.get(p);
            if (cubes.isEmpty()) continue;
            ModelPart part;
            try {
                part = root.getChild(PART_NAMES[p]);
            } catch (RuntimeException ex) {
                continue;
            }
            List<ArmorShapes.Quad> quads = new ArrayList<>();
            for (ArmorShapes.Cube c : cubes) quads.addAll(ArmorShapes.quads(c, sway));

            poseStack.pushPose();
            part.translateAndRotate(poseStack);
            collector.submitCustomGeometry(poseStack, RENDER_TYPE, (pose, buffer) -> {
                for (ArmorShapes.Quad q : quads) emit(buffer, pose, q, light);
            });
            poseStack.popPose();
        }
    }

    private static final float[][] UVS = {{0.0F, 0.0F}, {1.0F, 0.0F}, {1.0F, 1.0F}, {0.0F, 1.0F}};

    private static void emit(VertexConsumer buffer, PoseStack.Pose pose, ArmorShapes.Quad q, float light) {
        int cr = (q.color >> 16) & 255, cg = (q.color >> 8) & 255, cb = q.color & 255;
        // dupla face: visível de qualquer lado; textura chanfrada/facetada tingida pela cor do vértice
        for (int side = 0; side < 2; side++) {
            float s = side == 0 ? 1.0F : -1.0F;
            for (int i = 0; i < 4; i++) {
                int idx = side == 0 ? i : 3 - i;
                float vy = q.v[idx * 3 + 1];
                // degradê vertical: partes mais altas ficam mais claras
                float grad = Math.max(0.82F, Math.min(1.18F, 1.0F + (6.0F - vy) * 0.010F));
                float k = q.glow ? 1.0F : q.shade * light * grad;
                buffer.addVertex(pose, q.v[idx * 3] / 16.0F, vy / 16.0F, q.v[idx * 3 + 2] / 16.0F)
                        .setColor(Math.min(255, (int) (cr * k)), Math.min(255, (int) (cg * k)), Math.min(255, (int) (cb * k)), 255)
                        .setUv(UVS[idx][0], UVS[idx][1])
                        .setOverlay(OverlayTexture.NO_OVERLAY)
                        .setLight(LightCoordsUtil.FULL_BRIGHT)
                        .setNormal(pose, q.nx * s, q.ny * s, q.nz * s);
            }
        }
    }
}
