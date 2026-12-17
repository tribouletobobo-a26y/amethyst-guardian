package br.com.amethystguardian.client;

import br.com.amethystguardian.entity.GuardianSkills;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;

/** Fileira de "slots" (estilo vanilla) das habilidades aprendidas, acima da barra de vida: cor, tecla e recarga. */
public final class GuardianSkillHud {
    private static final int SIZE = 18;
    private static final int GAP = 3;

    private GuardianSkillHud() {}

    public static void render(GuiGraphicsExtractor g) {
        if (!GuardianClientOptions.skillHud()) return;
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.level == null) return;

        int x0 = mc.getWindow().getGuiScaledWidth() / 2 - 91;
        int y0 = mc.getWindow().getGuiScaledHeight() - 74;
        for (int i = 0; i < GuardianSkills.COUNT; i++) {
            if (GuardianSkillHudState.rank(i) <= 0) continue;
            GuardianSkills skill = GuardianSkills.get(i);
            int x = x0 + i * (SIZE + GAP);
            int rem = GuardianSkillHudState.remaining(i);
            int max = GuardianSkillHudState.max(i);
            boolean ready = rem <= 0;

            // Moldura de slot vanilla (sombra escura em cima/esquerda, luz embaixo/direita).
            g.fill(x - 1, y0 - 1, x + SIZE + 1, y0 + SIZE + 1, 0xFF373737);
            g.fill(x, y0, x + SIZE + 1, y0 + SIZE + 1, 0xFFFFFFFF);
            g.fill(x, y0, x + SIZE, y0 + SIZE, 0xFF8B8B8B);
            GuardianIcons.draw(g, i, x + 1, y0 + 1, 1, !ready);
            if (skill.isSupport()) g.fill(x + SIZE - 5, y0 + 1, x + SIZE - 1, y0 + 5, 0xFF7DF0A0);

            if (!ready) {
                int h = Math.min(SIZE, Math.round(SIZE * (rem / (float) max)));
                g.fill(x, y0, x + SIZE, y0 + h, 0xAA101010);
                String secs = Integer.toString((rem + 19) / 20);
                g.text(mc.font, secs, x + (SIZE - mc.font.width(secs)) / 2, y0 + 5, 0xFFFFFFFF, true);
            }

            KeyMapping key = AmethystGuardianClient.getSkillKey(i);
            if (key != null) {
                String label = key.getTranslatedKeyMessage().getString();
                if (label.length() > 3) label = label.substring(0, 3);
                g.text(mc.font, label, x + 2, y0 + SIZE - 9, 0xFFFFFFFF, true);
            }
        }
    }
}
