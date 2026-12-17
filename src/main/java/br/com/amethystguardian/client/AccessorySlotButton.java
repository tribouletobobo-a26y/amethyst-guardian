package br.com.amethystguardian.client;

import br.com.amethystguardian.network.AccessorySlotPayload;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

/**
 * Um slot de acessório (20x20) desenhado ao lado do inventário. Clique troca o conteúdo com o item do cursor
 * (o servidor valida: cada slot aceita só o seu item). Posição definida em {@link AccessorySlotLayout}.
 */
public final class AccessorySlotButton extends Button {
    private static final String[] NAMES = {"Slot do Anel", "Slot do Bracelete", "Slot do Amuleto"};
    private static final String[] ITEMS = {"Anel de Ametista", "Bracelete de Ametista", "Amuleto de Ametista"};
    private static final String[] EFFECTS = {"Pressa I + faíscas nos golpes", "Força I", "Resistência I + Absorção"};
    private final int index;

    public AccessorySlotButton(int index) {
        super(0, 0, AccessorySlotLayout.STEP, AccessorySlotLayout.STEP, Component.empty(),
                b -> ClientPlayNetworking.send(new AccessorySlotPayload(index)), DEFAULT_NARRATION);
        this.index = index;
    }

    public void follow(Screen s) {
        int[] p = PetBagButton.panelPos(s);
        int[] xy = AccessorySlotLayout.current(p[0], p[1], s.width, s.height, index);
        this.setPosition(xy[0], xy[1]);
        this.visible = GuardianClientOptions.slotsVisible();
    }

    public void extractContents(GuiGraphicsExtractor g, int mouseX, int mouseY, float partialTick) {
        Screen s = Minecraft.getInstance().gui.screen();
        if (s != null) follow(s);
        if (!this.visible) return;
        int x = this.getX(), y = this.getY(), w = this.getWidth(), h = this.getHeight();
        boolean hover = mouseX >= x && mouseY >= y && mouseX < x + w && mouseY < y + h;
        boolean filled = AccessoryClientState.filled(index);
        // moldura no estilo do inventário
        g.fill(x, y, x + w, y + h, 0xFF000000);
        g.fill(x + 1, y + 1, x + w - 1, y + h - 1, 0xFFC6C6C6);
        // slot rebaixado 18x18
        g.fill(x + 1, y + 1, x + 19, y + 19, 0xFF373737);
        g.fill(x + 2, y + 2, x + 19, y + 19, 0xFFFFFFFF);
        g.fill(x + 2, y + 2, x + 18, y + 18, 0xFF8B8B8B);
        AccessoryIcons.draw(g, index, x + 2, y + 2, !filled);
        if (filled) g.fill(x + 16, y + 2, x + 18, y + 4, 0xFFB86BFF); // marcador "equipado"
        if (hover) {
            g.fill(x + 2, y + 2, x + 18, y + 18, 0x80FFFFFF);
            g.fill(x, y, x + w, y + 1, 0xFF9B5DE5);
            g.fill(x, y + h - 1, x + w, y + h, 0xFF9B5DE5);
            g.fill(x, y, x + 1, y + h, 0xFF9B5DE5);
            g.fill(x + w - 1, y, x + w, y + h, 0xFF9B5DE5);
            tooltip(g, s, x, y, filled);
        }
    }

    private void tooltip(GuiGraphicsExtractor g, Screen s, int x, int y, boolean filled) {
        var font = Minecraft.getInstance().font;
        String[] lines = filled
                ? new String[]{NAMES[index], "§d" + ITEMS[index] + " §7(equipado)", "§7" + EFFECTS[index], "§8Clique para retirar"}
                : new String[]{NAMES[index], "§7Vazio — aceita: §f" + ITEMS[index], "§8Clique com o item no cursor", "§8ou clique direito com ele na mão"};
        int tw = 0;
        for (String l : lines) tw = Math.max(tw, font.width(l));
        int th = lines.length * 10;
        int tx = x + 24, ty = y;
        if (s != null) {
            if (tx + tw + 4 > s.width) tx = x - tw - 8;
            if (ty + th + 4 > s.height) ty = s.height - th - 4;
        }
        g.fill(tx - 3, ty - 3, tx + tw + 3, ty + th + 1, 0xF0100010);
        g.fill(tx - 2, ty - 2, tx + tw + 2, ty + th, 0xFF2A1048);
        g.fill(tx - 2, ty - 2, tx + tw + 2, ty - 1, 0xFF9B5DE5);
        for (int i = 0; i < lines.length; i++) g.text(font, lines[i], tx, ty + i * 10, 0xFFFFFFFF, true);
    }
}
