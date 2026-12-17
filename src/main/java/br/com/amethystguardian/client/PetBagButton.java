package br.com.amethystguardian.client;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;

import java.lang.reflect.Field;

/**
 * Atalho (22x22) colado no canto inferior esquerdo do inventário do jogador: ícone de mochila que abre a
 * mochila do Guardião. Acompanha a posição do painel (muda quando o livro de receitas abre/fecha).
 */
public final class PetBagButton extends Button {
    private static Field leftField, topField;
    private static boolean fieldsTried;

    public PetBagButton(Runnable onClick) {
        super(0, 0, 22, 22, Component.empty(), b -> onClick.run(), DEFAULT_NARRATION);
    }

    /** Posição do painel do inventário (leftPos, topPos), com reserva caso o campo não esteja acessível. */
    public static int[] panelPos(Screen s) {
        if (!fieldsTried) {
            fieldsTried = true;
            try {
                leftField = AbstractContainerScreen.class.getDeclaredField("leftPos");
                topField = AbstractContainerScreen.class.getDeclaredField("topPos");
                leftField.setAccessible(true);
                topField.setAccessible(true);
            } catch (Throwable t) { leftField = null; topField = null; }
        }
        try {
            if (leftField != null) return new int[]{leftField.getInt(s), topField.getInt(s)};
        } catch (Throwable ignored) { }
        return new int[]{(s.width - 176) / 2, (s.height - 166) / 2};
    }

    public void follow(Screen s) {
        int[] p = panelPos(s);
        this.setPosition(p[0] + 2, p[1] + 167);
    }

    /** Desenho próprio do botão (cobre o sprite padrão do botão): moldura vanilla + ícone da mochila. */
    public void extractContents(GuiGraphicsExtractor g, int mouseX, int mouseY, float partialTick) {
        Screen s = Minecraft.getInstance().gui.screen();
        if (s != null) follow(s);
        int x = this.getX(), y = this.getY(), w = this.getWidth(), h = this.getHeight();
        boolean hover = mouseX >= x && mouseY >= y && mouseX < x + w && mouseY < y + h;
        g.fill(x, y, x + w, y + h, 0xFF000000);
        g.fill(x + 1, y + 1, x + w - 1, y + h - 1, hover ? 0xFFE0D0F5 : 0xFFC6C6C6);
        g.fill(x + 1, y + 1, x + w - 2, y + 2, 0xFFFFFFFF);
        g.fill(x + 1, y + 1, x + 2, y + h - 2, 0xFFFFFFFF);
        g.fill(x + 2, y + h - 2, x + w - 1, y + h - 1, 0xFF555555);
        g.fill(x + w - 2, y + 2, x + w - 1, y + h - 1, 0xFF555555);
        if (hover) {
            g.fill(x, y, x + w, y + 1, 0xFF9B5DE5);
            g.fill(x, y + h - 1, x + w, y + h, 0xFF9B5DE5);
            g.fill(x, y, x + 1, y + h, 0xFF9B5DE5);
            g.fill(x + w - 1, y, x + w, y + h, 0xFF9B5DE5);
        }
        GuardianIcons.draw(g, GuardianIcons.BAG, x + 3, y + 3, 1, false);
        if (hover) {
            var font = Minecraft.getInstance().font;
            String tip = "Mochila do Guardião";
            int tw = font.width(tip);
            int tx = x, ty = y + h + 4;
            g.fill(tx - 3, ty - 3, tx + tw + 3, ty + 11, 0xF0100010);
            g.fill(tx - 2, ty - 2, tx + tw + 2, ty + 10, 0xFF2A1048);
            g.fill(tx - 2, ty - 2, tx + tw + 2, ty - 1, 0xFF9B5DE5);
            g.text(font, tip, tx, ty, 0xFFFFFFFF, true);
        }
    }
}
