package br.com.amethystguardian.client;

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
import net.minecraft.util.LightCoordsUtil;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;

import java.util.ArrayList;
import java.util.List;

/**
 * Desenha as armaduras 3D (1.8.8) presas aos ossos do modelo do jogador: placas texturizadas com a luz do ambiente e,
 * por cima, os cristais e gemas acesos, pulsando devagar. A armadura "chapada" do jogo fica transparente.
 * Geometria e textura vêm de {@link ArmorModels}.
 */
public final class AmethystArmorRenderLayer<M extends EntityModel<AvatarRenderState>>
        extends RenderLayer<AvatarRenderState, M> {

    private static final String[] PART_NAMES = {"head", "body", "right_arm", "left_arm", "right_leg", "left_leg"};

    public AmethystArmorRenderLayer(RenderLayerParent<AvatarRenderState, M> parent) {
        super(parent);
    }

    static Item[] items(int slot) {
        return switch (slot) {
            case 0 -> AmethystItems.HELMETS;
            case 1 -> AmethystItems.CHESTPLATES;
            case 2 -> AmethystItems.LEGGINGS;
            default -> AmethystItems.BOOTS;
        };
    }

    static EquipmentSlot equipmentSlot(int slot) {
        return switch (slot) {
            case 0 -> EquipmentSlot.HEAD;
            case 1 -> EquipmentSlot.CHEST;
            case 2 -> EquipmentSlot.LEGS;
            default -> EquipmentSlot.FEET;
        };
    }

    /** Conjunto (0-3) da peça vestida no slot, ou -1. */
    static int wornSet(Player player, int slot) {
        var stack = player.getItemBySlot(equipmentSlot(slot));
        if (stack.isEmpty()) return -1;
        Item[] set = items(slot);
        for (int s = 0; s < set.length && s < ArmorModels.SETS.length; s++) if (stack.is(set[s])) return s;
        return -1;
    }

    @Override
    public void submit(PoseStack poseStack, SubmitNodeCollector collector, int lightCoords,
                       AvatarRenderState state, float yRot, float xRot) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null || state.isInvisible || state.isSpectator) return;
        Entity entity = mc.level.getEntity(state.id);
        if (!(entity instanceof Player player)) return;

        for (int set = 0; set < ArmorModels.SETS.length; set++) {
            // faces das peças deste conjunto, agrupadas por osso
            List<List<ArmorModels.Face>> byPart = new ArrayList<>();
            for (int i = 0; i < 6; i++) byPart.add(new ArrayList<>());
            List<List<ArmorModels.Face>> encantadas = new ArrayList<>();   // (1.9.15) peças encantadas brilham como a armadura do jogo
            for (int i = 0; i < 6; i++) encantadas.add(new ArrayList<>());
            boolean any = false;
            ArmorModels.Set model = null;
            for (int slot = 0; slot < 4; slot++) {
                if (wornSet(player, slot) != set) continue;
                if (model == null) model = ArmorModels.get(set);
                boolean foil = player.getItemBySlot(equipmentSlot(slot)).hasFoil();
                for (ArmorModels.Face f : model.slots.get(slot)) { byPart.get(f.part).add(f); if (foil) encantadas.get(f.part).add(f); }
                any = true;
            }
            if (!any) continue;

            RenderType base = RenderTypes.entityTranslucent(model.texture);
            RenderType glow = RenderTypes.entityTranslucentEmissive(model.texture);
            RenderType brilhoEncanto = RenderTypes.armorCutoutNoCullGlint(model.texture);   // textura + brilho de encantamento
            float pulse = !GuardianClientOptions.brilho() ? 0.0F : GuardianClientOptions.pulso() ? 0.78F + 0.22F * (float) Math.sin(state.ageInTicks * 0.12F) : 0.9F;
            ModelPart root = getParentModel().root();
            for (int p = 0; p < 6; p++) {
                List<ArmorModels.Face> faces = byPart.get(p);
                if (faces.isEmpty()) continue;
                ModelPart part;
                try {
                    part = root.getChild(PART_NAMES[p]);
                } catch (RuntimeException ex) {
                    continue;
                }
                poseStack.pushPose();
                part.translateAndRotate(poseStack);
                List<ArmorModels.Face> foil = encantadas.get(p);
                collector.submitCustomGeometry(poseStack, base, (pose, buffer) -> {
                    for (ArmorModels.Face f : faces) if (!foil.contains(f)) emit(buffer, pose, f, lightCoords, 1.0F);
                });
                if (!foil.isEmpty()) collector.submitCustomGeometry(poseStack, brilhoEncanto, (pose, buffer) -> {
                    for (ArmorModels.Face f : foil) emit(buffer, pose, f, lightCoords, 1.0F);
                });
                collector.submitCustomGeometry(poseStack, glow, (pose, buffer) -> {
                    if (pulse > 0) for (ArmorModels.Face f : faces) if (f.glow) emit(buffer, pose, f, LightCoordsUtil.FULL_BRIGHT, pulse);
                });
                poseStack.popPose();
            }
        }
    }

    private static void emit(VertexConsumer buffer, PoseStack.Pose pose, ArmorModels.Face f, int light, float k) {
        float[][] uv = {{f.u0, f.v0}, {f.u1, f.v0}, {f.u1, f.v1}, {f.u0, f.v1}};
        int c = Math.min(255, (int) (255 * k));
        for (int side = 0; side < 2; side++) {                        // dupla face: aparece de qualquer lado
            float s = side == 0 ? 1.0F : -1.0F;
            for (int j = 0; j < 4; j++) {
                int i = side == 0 ? j : 3 - j;
                buffer.addVertex(pose, f.v[i * 3] / 16.0F, f.v[i * 3 + 1] / 16.0F, f.v[i * 3 + 2] / 16.0F)
                        .setColor(c, c, c, 255)
                        .setUv(uv[i][0], uv[i][1])
                        .setOverlay(OverlayTexture.NO_OVERLAY)
                        .setLight(light)
                        .setNormal(pose, f.nx * s, f.ny * s, f.nz * s);
            }
        }
    }
}
