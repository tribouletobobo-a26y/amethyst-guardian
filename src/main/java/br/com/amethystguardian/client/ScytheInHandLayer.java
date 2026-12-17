package br.com.amethystguardian.client;

import br.com.amethystguardian.boss.AmethystColossusEntity;
import com.geckolib.cache.model.GeoBone;
import com.geckolib.renderer.base.GeoRenderer;
import com.geckolib.renderer.layer.builtin.BlockAndItemGeoLayer;
import com.geckolib.util.RenderUtil;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.client.renderer.item.ItemStackRenderState;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;

import java.util.List;

/**
 * Desenha a Foice de Ametista (o item da mão principal do Colosso) presa ao osso {@code scythe_socket}.
 * A foice é um item GeckoLib independente: as animações dela tocam por conta própria e o chefe as dispara.
 * A foice é girada {@link #YAW} graus para a lâmina apontar para FORA do corpo (assim ela não cruza o rosto nos golpes por cima).
 * <p><b>Ajuste fino:</b> se no jogo a foice aparecer deslocada, girada ou do tamanho errado, mude {@link #YAW}, {@link #SCALE}
 * e {@link #OFFSET_X}/{@link #OFFSET_Y}/{@link #OFFSET_Z} (em blocos, no espaço do osso).
 */
public final class ScytheInHandLayer extends BlockAndItemGeoLayer<AmethystColossusEntity, Void, LivingEntityRenderState> {
    public static final String BONE = "scythe_socket";
    public static final float YAW = 90.0F;
    public static final float SCALE = 1.0F;
    public static final float OFFSET_X = 0.0F, OFFSET_Y = 0.0F, OFFSET_Z = 0.0F;

    public ScytheInHandLayer(EntityRendererProvider.Context context, GeoRenderer<AmethystColossusEntity, Void, LivingEntityRenderState> renderer) {
        super(context, renderer);
    }

    @Override
    protected List<RenderData> getRelevantBones(AmethystColossusEntity animatable, Void relatedObject, LivingEntityRenderState renderState, float partialTick) {
        ItemStack stack = animatable.getMainHandItem();
        if (stack.isEmpty()) return List.of();
        return List.of(RenderData.item(BONE, ItemDisplayContext.NONE,
                RenderUtil.createRenderStateForItem(stack, this.itemModelResolver, ItemDisplayContext.NONE, animatable)));
    }

    @Override
    public void addRenderData(AmethystColossusEntity animatable, Void relatedObject, LivingEntityRenderState renderState, float partialTick) {
        List<RenderData> contents = getRelevantBones(animatable, relatedObject, renderState, partialTick);
        if (!contents.isEmpty()) renderState.addGeckolibData(CONTENTS, contents);
    }

    @Override
    protected void submitItemStackRender(PoseStack poseStack, GeoBone bone, ItemStackRenderState stackState, ItemDisplayContext displayContext,
                                         LivingEntityRenderState renderState, SubmitNodeCollector renderTasks, int packedLight) {
        poseStack.pushPose();
        poseStack.translate(OFFSET_X, OFFSET_Y, OFFSET_Z);
        poseStack.mulPose(new org.joml.Matrix4f().rotation(Axis.YP.rotationDegrees(YAW)));
        poseStack.scale(SCALE, SCALE, SCALE);
        super.submitItemStackRender(poseStack, bone, stackState, displayContext, renderState, renderTasks, packedLight);
        poseStack.popPose();
    }
}
