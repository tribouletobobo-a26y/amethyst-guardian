package br.com.amethystguardian.client;

import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

/**
 * Configuração da caixa de slots de acessório: mostrar/ocultar, posição, orientação e deslocamento fino.
 * Serve para evitar sobreposição com outros mods que também desenham coisas ao lado do inventário.
 * A prévia à direita mostra a tela inteira em miniatura, com o inventário e os slots na posição final.
 */
public final class AccessorySlotsSettingsScreen extends Screen {
    private final Screen parent;

    public AccessorySlotsSettingsScreen(Screen parent) {
        super(Component.literal("Slots de Acessórios"));
        this.parent = parent;
    }

    private static String yesNo(boolean b) { return b ? "Sim" : "Não"; }

    @Override
    protected void init() {
        int x = 12, y = 34, w = 200, row = 22;
        addRenderableWidget(Button.builder(Component.literal("Mostrar slots: " + yesNo(GuardianClientOptions.slotsVisible())),
                b -> { GuardianClientOptions.toggleSlotsVisible(); rebuildWidgets(); }).bounds(x, y, w, 20).build());
        y += row;
        addRenderableWidget(Button.builder(Component.literal("Posição: " + AccessorySlotLayout.ANCHOR_NAMES[GuardianClientOptions.slotAnchor()]),
                b -> { GuardianClientOptions.cycleSlotAnchor(); rebuildWidgets(); }).bounds(x, y, w, 20).build());
        y += row;
        boolean canVertical = AccessorySlotLayout.verticalAllowed(GuardianClientOptions.slotAnchor());
        Button orient = Button.builder(Component.literal("Orientação: " + (!canVertical ? "Horizontal (fixa aqui)"
                        : GuardianClientOptions.slotVertical() ? "Vertical" : "Horizontal")),
                b -> { GuardianClientOptions.toggleSlotVertical(); rebuildWidgets(); }).bounds(x, y, w, 20).build();
        orient.active = canVertical;
        addRenderableWidget(orient);
        y += row;
        offsetRow(x, y, true);
        y += row;
        offsetRow(x, y, false);
        y += row + 6;
        addRenderableWidget(Button.builder(Component.literal("Restaurar padrão"),
                b -> { GuardianClientOptions.resetSlots(); rebuildWidgets(); }).bounds(x, y, 98, 20).build());
        addRenderableWidget(Button.builder(Component.literal("Voltar"), b -> this.onClose()).bounds(x + 102, y, 98, 20).build());
    }

    /** [-10] [-1]  X: n  [+1] [+10] */
    private void offsetRow(int x, int y, boolean horizontal) {
        int[] steps = {-10, -1, 1, 10};
        int[] xs = {x, x + 32, x + 138, x + 170};
        for (int i = 0; i < 4; i++) {
            int d = steps[i];
            String label = (d > 0 ? "+" : "") + d;
            addRenderableWidget(Button.builder(Component.literal(label), b -> {
                if (horizontal) GuardianClientOptions.moveSlots(d, 0); else GuardianClientOptions.moveSlots(0, d);
                rebuildWidgets();
            }).bounds(xs[i], y, 30, 20).build());
        }
    }

    @Override
    public void extractRenderState(GuiGraphicsExtractor g, int mouseX, int mouseY, float partialTick) {
        super.extractRenderState(g, mouseX, mouseY, partialTick);
        g.text(this.font, "§lSLOTS DE ACESSÓRIOS", 12, 12, 0xFFE4B8FF, true);
        g.text(this.font, "Anel · Bracelete · Amuleto", 12, 22, 0xFFB9A6CF, false);
        // rótulos das linhas de deslocamento (entre os botões)
        int rowX = 12 + 64, rowY = 34 + 22 * 3 + 6;
        g.text(this.font, "X: " + GuardianClientOptions.slotOffsetX(), rowX + 4, rowY, 0xFFFFFFFF, true);
        g.text(this.font, "Y: " + GuardianClientOptions.slotOffsetY(), rowX + 4, rowY + 22, 0xFFFFFFFF, true);
        drawPreview(g);
        g.text(this.font, "§7Use para não sobrepor outros mods", 12, this.height - 22, 0xFFFFFFFF, false);
        g.text(this.font, "§7(ex.: mods de acessórios, mapas, receitas).", 12, this.height - 12, 0xFFFFFFFF, false);
    }

    /** Miniatura da tela inteira: moldura, painel do inventário e a caixa de slots. */
    private void drawPreview(GuiGraphicsExtractor g) {
        int areaX = 224, areaW = this.width - areaX - 12;
        if (areaW < 80) return;
        float sc = (float) areaW / this.width;
        int areaH = Math.round(this.height * sc);
        int areaY = Math.max(30, (this.height - areaH) / 2);
        g.fill(areaX - 1, areaY - 1, areaX + areaW + 1, areaY + areaH + 1, 0xFF9B5DE5);
        g.fill(areaX, areaY, areaX + areaW, areaY + areaH, 0xFF1A1226);
        g.text(this.font, "Prévia", areaX, areaY - 11, 0xFFE4B8FF, true);
        // painel do inventário na posição real (centralizado), em escala
        int left = (this.width - AccessorySlotLayout.PANEL_W) / 2, top = (this.height - AccessorySlotLayout.PANEL_H) / 2;
        rect(g, areaX, areaY, sc, left, top, AccessorySlotLayout.PANEL_W, AccessorySlotLayout.PANEL_H, 0xFFC6C6C6);
        rect(g, areaX, areaY, sc, left + 7, top + 83, 162, 54, 0xFF8B8B8B);   // inventário
        rect(g, areaX, areaY, sc, left + 7, top + 141, 162, 18, 0xFF8B8B8B);  // hotbar
        rect(g, areaX, areaY, sc, left + 26, top + 8, 49, 70, 0xFF000000);    // boneco do jogador
        rect(g, areaX, areaY, sc, left + 2, top + 167, 22, 22, 0xFFB08B5A);   // botão da mochila do Guardião
        if (!GuardianClientOptions.slotsVisible()) {
            g.text(this.font, "§7(slots ocultos)", areaX + 4, areaY + 4, 0xFFFFFFFF, false);
            return;
        }
        int[] colors = {0xFFD98BFF, 0xFFB86BFF, 0xFF9B4DE0};
        for (int i = 0; i < AccessorySlotLayout.COUNT; i++) {
            int[] p = AccessorySlotLayout.current(left, top, this.width, this.height, i);
            rect(g, areaX, areaY, sc, p[0], p[1], AccessorySlotLayout.STEP, AccessorySlotLayout.STEP, 0xFF000000);
            rect(g, areaX, areaY, sc, p[0] + 2, p[1] + 2, AccessorySlotLayout.STEP - 4, AccessorySlotLayout.STEP - 4, colors[i]);
        }
    }

    private static void rect(GuiGraphicsExtractor g, int ax, int ay, float sc, int x, int y, int w, int h, int color) {
        int x0 = ax + Math.round(x * sc), y0 = ay + Math.round(y * sc);
        int x1 = Math.max(x0 + 1, ax + Math.round((x + w) * sc)), y1 = Math.max(y0 + 1, ay + Math.round((y + h) * sc));
        g.fill(x0, y0, x1, y1, color);
    }

    @Override
    public void onClose() {
        this.minecraft.gui.setScreen(parent);
    }
}
