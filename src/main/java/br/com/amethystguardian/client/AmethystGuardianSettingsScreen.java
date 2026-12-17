package br.com.amethystguardian.client;

import com.mojang.blaze3d.platform.InputConstants;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.KeyEvent;
import net.minecraft.network.chat.Component;

/** Configurações próprias do Amethyst Guardian, acessíveis pelo menu ESC. */
public final class AmethystGuardianSettingsScreen extends Screen {
    private final Screen parent;
    private boolean waitingForKey = false;

    public AmethystGuardianSettingsScreen(Screen parent) {
        super(Component.literal("Configurações - Amethyst Guardian"));
        this.parent = parent;
    }

    @Override
    protected void init() {
        int center = this.width / 2;
        this.addRenderableWidget(Button.builder(
                Component.literal(waitingForKey ? "Pressione uma tecla..." : "Alterar tecla: " + currentKeyName()),
                button -> { waitingForKey = true; }
        ).bounds(center - 105, this.height / 2 - 8, 210, 22).build());
        this.addRenderableWidget(Button.builder(Component.literal("Slots de acessórios..."),
                button -> this.minecraft.gui.setScreen(new AccessorySlotsSettingsScreen(this))
        ).bounds(center - 105, this.height / 2 + 18, 210, 20).build());
        this.addRenderableWidget(Button.builder(Component.literal("Voltar"), button -> this.onClose())
                .bounds(center - 50, this.height / 2 + 42, 100, 20).build());
    }

    private String currentKeyName() {
        KeyMapping mapping = AmethystGuardianClient.getOpenGuardianMenuKey();
        return mapping == null ? "U" : mapping.getTranslatedKeyMessage().getString();
    }

    @Override
    public boolean keyPressed(KeyEvent event) {
        if (waitingForKey) {
            if (event.isEscape()) {
                waitingForKey = false;
                this.rebuildWidgets();
                return true;
            }
            KeyMapping mapping = AmethystGuardianClient.getOpenGuardianMenuKey();
            if (mapping != null) {
                mapping.setKey(InputConstants.getKey(event));
                KeyMapping.resetMapping();
                Minecraft.getInstance().options.save();
            }
            waitingForKey = false;
            this.rebuildWidgets();
            return true;
        }
        return super.keyPressed(event);
    }

    @Override
    public void extractRenderState(GuiGraphicsExtractor graphics, int mouseX, int mouseY, float partialTick) {
        super.extractRenderState(graphics, mouseX, mouseY, partialTick);
        int center = this.width / 2;
        graphics.centeredText(this.font, "AMETHYST GUARDIAN", center, this.height / 2 - 65, 0xFFE4B8FF);
        graphics.centeredText(this.font, "Configurações do companheiro", center, this.height / 2 - 46, 0xFFFFFFFF);
        graphics.centeredText(this.font, "Tecla atual: " + currentKeyName(), center, this.height / 2 + 68, 0xFFD7C7E8);
        if (waitingForKey) {
            graphics.centeredText(this.font, "Pressione a nova tecla (ESC cancela)", center, this.height / 2 + 84, 0xFFFFD477);
        }
    }

    @Override
    public void onClose() {
        this.minecraft.gui.setScreen(parent);
    }
}
