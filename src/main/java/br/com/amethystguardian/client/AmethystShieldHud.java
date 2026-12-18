package br.com.amethystguardian.client;

import br.com.amethystguardian.entity.GuardianSkills;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;

/**
 * Indicador do Escudo de Ametista: um slot ao lado esquerdo da hotbar (como o slot da mão secundária)
 * com o ícone do escudo, o número de golpes restantes e uma barra com o tempo que falta.
 * Como o escudo 3D não aparece em 1ª pessoa, este indicador é como o jogador sabe que está protegido.
 */
public final class AmethystShieldHud {
    private AmethystShieldHud() {}

    public static void render(GuiGraphicsExtractor g) {
        if (!GuardianClientOptions.shieldHud()) return;
        if (!GuardianClientOptions.skillHud()) return;
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.level == null) return;

        int charges = AmethystShieldHudState.charges();
        int remaining = AmethystShieldHudState.remainingTicks();
        if (charges <= 0 || remaining <= 0) return;

        int sw = mc.getWindow().getGuiScaledWidth();
        int sh = mc.getWindow().getGuiScaledHeight();
        int x = sw / 2 - 91 - 29 - 24;   // à esquerda do slot da mão secundária
        int y = sh - 24;
        int size = 24;
        float max = Math.max(1, AmethystShieldHudState.maxTicks());
        float ratio = Math.min(1.0F, remaining / max);
        boolean ending = remaining < 60 && (mc.level.getGameTime() / 4) % 2 == 0;

        // moldura de slot vanilla com borda de ametista
        g.fill(x, y, x + size, y + size, ending ? 0xFFFF6B6B : 0xFF9B5DE5);
        g.fill(x + 1, y + 1, x + size - 1, y + size - 1, 0xFF373737);
        g.fill(x + 2, y + 2, x + size - 1, y + size - 1, 0xFFFFFFFF);
        g.fill(x + 2, y + 2, x + size - 2, y + size - 2, 0xFF8B8B8B);
        GuardianIcons.draw(g, GuardianSkills.S_SHIELD, x + 4, y + 2, 1, false);

        // barra de tempo no rodapé do slot
        int bw = size - 6, fill = Math.round(bw * ratio);
        g.fill(x + 3, y + size - 4, x + 3 + bw, y + size - 2, 0xFF202020);
        if (fill > 0) g.fill(x + 3, y + size - 4, x + 3 + fill, y + size - 2, ending ? 0xFFFF8A8A : 0xFFD6A5FF);

        // golpes restantes
        String n = Integer.toString(charges);
        g.text(mc.font, n, x + size - 3 - mc.font.width(n), y + 1, 0xFFFFFFFF, true);
    }
}
