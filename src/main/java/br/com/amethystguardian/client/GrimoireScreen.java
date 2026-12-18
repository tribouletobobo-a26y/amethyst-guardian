package br.com.amethystguardian.client;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;

/**
 * Grimório de Ametista: livro-guia com índice, capítulos, receitas desenhadas em grade 3x3,
 * ícones reais dos itens, partículas brilhando sobre as páginas e atalho para as conquistas.
 * Abre com clique direito no item Grimório ou com a tecla K.
 */
public final class GrimoireScreen extends Screen {
    private static final int BW = 316, BH = 200, PW = 136, PH = 158;
    private static final int INK = 0xFF2B1A3D, INK_SOFT = 0xFF5A4670, TITLE = 0xFF6A2FB0;
    private static int lastSpread = 0;

    /** Página já paginada (texto quebrado em linhas conforme a fonte). */
    private static final class RPage {
        String title; String[] icons; List<String> lines = new ArrayList<>(); GrimoireData.Page recipe; int chapter = -1;
    }

    private final List<RPage> pages = new ArrayList<>();
    private final int[] chapterStart = new int[GrimoireData.CHAPTERS.size()];
    private int spread;
    private int bx, by;
    private final Random rnd = new Random();
    private final List<float[]> sparks = new ArrayList<>();   // x, y, vy, vida

    public GrimoireScreen() {
        super(Component.literal("Grimório de Ametista"));
    }

    // ------------------------------------------------------------------ paginação
    private void paginate() {
        pages.clear();
        RPage cover = new RPage(); cover.title = "COVER"; pages.add(cover);
        RPage index = new RPage(); index.title = "INDEX"; pages.add(index);
        for (int c = 0; c < GrimoireData.CHAPTERS.size(); c++) {
            GrimoireData.Chapter ch = GrimoireData.CHAPTERS.get(c);
            chapterStart[c] = pages.size();
            for (GrimoireData.Page p : ch.pages()) {
                if (p.recipe()) {
                    RPage r = new RPage(); r.recipe = p; r.chapter = c; r.title = Component.translatable(p.title()).getString(); r.icons = p.icons();
                    pages.add(r);
                    continue;
                }
                List<String> lines = wrap(this.font, p.text(), PW);
                int iconRow = p.icons().length > 0 ? 20 : 0;
                int first = (PH - 14 - iconRow) / 10, rest = (PH - 14) / 10;
                int i = 0; boolean firstPage = true;
                while (i < lines.size() || firstPage) {
                    RPage r = new RPage(); r.chapter = c;
                    r.title = firstPage ? p.title() : p.title() + " (cont.)";
                    r.icons = firstPage ? p.icons() : new String[0];
                    int cap = firstPage ? first : rest;
                    for (int k = 0; k < cap && i < lines.size(); k++) r.lines.add(lines.get(i++));
                    pages.add(r);
                    firstPage = false;
                }
            }
        }
        if (pages.size() % 2 == 1) pages.add(new RPage());
    }

    /** Quebra o texto em linhas pela largura real da fonte, mantendo cores (§) entre linhas. */
    static List<String> wrap(Font font, String text, int width) {
        List<String> out = new ArrayList<>();
        for (String para : text.split("\n", -1)) {
            if (para.isEmpty()) { out.add(""); continue; }
            StringBuilder line = new StringBuilder();
            String carry = "";
            for (String word : para.split(" ")) {
                String tryLine = line.length() == 0 ? carry + word : line + " " + word;
                if (font.width(tryLine) > width && line.length() > 0) {
                    out.add(line.toString());
                    carry = activeCodes(line.toString());
                    line = new StringBuilder(carry + word);
                } else {
                    line = new StringBuilder(tryLine);
                }
            }
            out.add(line.toString());
        }
        return out;
    }

    private static String activeCodes(String s) {
        String color = "", style = "";
        for (int i = 0; i < s.length() - 1; i++) {
            if (s.charAt(i) != '§') continue;
            char c = Character.toLowerCase(s.charAt(i + 1));
            if (c == 'r') { color = ""; style = ""; }
            else if ("0123456789abcdef".indexOf(c) >= 0) { color = "§" + c; style = ""; }
            else if ("lmno".indexOf(c) >= 0) style += "§" + c;
        }
        return color + style;
    }

    // ------------------------------------------------------------------ widgets
    @Override
    protected void init() {
        paginate();
        bx = (this.width - BW) / 2;
        by = Math.max(4, (this.height - BH) / 2 - 8);
        spread = Math.max(0, Math.min(lastSpread, pages.size() - 2));
        addRenderableWidget(new BookWidget());
        int ny = by + BH + 4;
        addRenderableWidget(Button.builder(Component.literal("<"), b -> turn(-2)).bounds(bx + 4, ny, 24, 20).build());
        addRenderableWidget(Button.builder(Component.literal("Índice"), b -> go(0)).bounds(bx + 32, ny, 60, 20).build());
        addRenderableWidget(Button.builder(Component.literal("Conquistas"), b -> AdvancementShortcut.open(this.minecraft)).bounds(bx + BW / 2 - 40, ny, 80, 20).build());
        addRenderableWidget(Button.builder(Component.literal("Fechar"), b -> this.onClose()).bounds(bx + BW - 92, ny, 60, 20).build());
        addRenderableWidget(Button.builder(Component.literal(">"), b -> turn(2)).bounds(bx + BW - 28, ny, 24, 20).build());
        // índice clicável (página direita do primeiro par)
        if (spread == 0) {
            int x = bx + BW / 2 + 12, y = by + 30;
            int passo = GrimoireData.CHAPTERS.size() > 10 ? 12 : 14;   // 12 capítulos cabem na página
            for (int c = 0; c < GrimoireData.CHAPTERS.size(); c++) {
                int target = chapterStart[c];
                addRenderableWidget(new LinkButton(x, y + c * passo, PW, 12, GrimoireData.CHAPTERS.get(c).name(),
                        GrimoireData.CHAPTERS.get(c).icon(), () -> go(target)));
            }
        }
    }

    private void turn(int delta) { go(spread + delta); }

    private void go(int page) {
        int s = Math.max(0, Math.min(pages.size() - 2, page - (page % 2)));
        if (s != spread) {
            Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.BOOK_PAGE_TURN, 1.0F));
            for (int i = 0; i < 12; i++) sparks.add(new float[]{bx + BW / 2f + rnd.nextInt(40) - 20, by + 20 + rnd.nextInt(BH - 40), -0.4f - rnd.nextFloat(), 40});
        }
        spread = s;
        lastSpread = s;
        rebuildWidgets();
    }

    @Override
    public boolean isPauseScreen() { return false; }

    // ------------------------------------------------------------------ desenho
    /** Desenha o livro inteiro; fica atrás dos botões por ser o primeiro widget. */
    private final class BookWidget extends Button {
        BookWidget() {
            super(bx, by, BW, BH, Component.empty(), b -> { }, DEFAULT_NARRATION);
            this.active = false;
        }

        public void extractContents(GuiGraphicsExtractor g, int mouseX, int mouseY, float partialTick) {
            drawBook(g);
        }
    }

    private void drawBook(GuiGraphicsExtractor g) {
        long t = System.currentTimeMillis();
        // capa
        g.fill(bx - 6, by - 6, bx + BW + 6, by + BH + 6, 0xFF140A22);
        g.fill(bx - 5, by - 5, bx + BW + 5, by + BH + 5, 0xFF3A1B66);
        g.fill(bx - 3, by - 3, bx + BW + 3, by + BH + 3, 0xFF542A8F);
        for (int[] c : new int[][]{{bx - 6, by - 6}, {bx + BW - 2, by - 6}, {bx - 6, by + BH - 2}, {bx + BW - 2, by + BH - 2}}) {
            g.fill(c[0], c[1], c[0] + 8, c[1] + 8, 0xFFE3D6C0);
            g.fill(c[0] + 2, c[1] + 2, c[0] + 6, c[1] + 6, 0xFFB98CF4);
        }
        // páginas
        g.fill(bx, by, bx + BW / 2 - 1, by + BH, 0xFFEFE5D2);
        g.fill(bx + BW / 2 + 1, by, bx + BW, by + BH, 0xFFF3EADA);
        g.fill(bx + BW / 2 - 4, by, bx + BW / 2 + 4, by + BH, 0x30200A30);
        g.fill(bx + BW / 2 - 1, by, bx + BW / 2 + 1, by + BH, 0xFF8A6BB0);
        for (int y = by + 6; y < by + BH - 4; y += 10) {           // linhas leves do papel
            g.fill(bx + 8, y, bx + BW / 2 - 10, y + 1, 0x0C5A3A80);
            g.fill(bx + BW / 2 + 10, y, bx + BW - 8, y + 1, 0x0C5A3A80);
        }
        drawPage(g, spread, bx + 10, by + 10);
        drawPage(g, spread + 1, bx + BW / 2 + 12, by + 10);
        // números de página
        g.centeredText(this.font, String.valueOf(spread + 1), bx + BW / 4, by + BH - 12, INK_SOFT);
        g.centeredText(this.font, String.valueOf(spread + 2), bx + 3 * BW / 4, by + BH - 12, INK_SOFT);
        // partículas: brilhos que sobem pela lombada e faíscas de virar a página
        if (rnd.nextInt(4) == 0) sparks.add(new float[]{bx + BW / 2f + rnd.nextInt(9) - 4, by + BH - 4, -0.3f - rnd.nextFloat() * 0.4f, 90});
        if (rnd.nextInt(9) == 0) sparks.add(new float[]{bx + 6 + rnd.nextInt(BW - 12), by + BH - 2, -0.15f - rnd.nextFloat() * 0.2f, 70});
        for (int i = sparks.size() - 1; i >= 0; i--) {
            float[] s = sparks.get(i);
            s[1] += s[2]; s[0] += (float) Math.sin((t / 300.0) + i) * 0.15f; s[3] -= 1;
            if (s[3] <= 0 || s[1] < by) { sparks.remove(i); continue; }
            int a = (int) Math.min(255, s[3] * 4), col = (a << 24) | ((i % 3 == 0) ? 0xF3E8FF : 0xB98CF4);
            g.fill((int) s[0], (int) s[1], (int) s[0] + (i % 4 == 0 ? 2 : 1), (int) s[1] + (i % 4 == 0 ? 2 : 1), col);
        }
    }

    private void drawPage(GuiGraphicsExtractor g, int idx, int x, int y) {
        if (idx < 0 || idx >= pages.size()) return;
        RPage p = pages.get(idx);
        if ("COVER".equals(p.title)) { drawCover(g, x, y); return; }
        if ("INDEX".equals(p.title)) {
            g.text(this.font, "§lÍndice", x, y, TITLE, false);
            g.fill(x, y + 11, x + PW, y + 12, 0x606A2FB0);
            return;
        }
        if (p.title == null) return;
        if (p.chapter >= 0)
            g.text(this.font, "§o" + GrimoireData.CHAPTERS.get(p.chapter).name(), x, y - 1, INK_SOFT, false);
        if (p.recipe != null) { drawRecipe(g, p, x, y + 10); return; }
        g.text(this.font, "§l" + p.title, x, y + 10, TITLE, false);
        int ly = y + 24;
        if (p.icons.length > 0) {
            for (int i = 0; i < p.icons.length && i < 7; i++) {
                g.fill(x + i * 19, ly, x + i * 19 + 18, ly + 18, 0x22000000);
                PngIcons.draw(g, p.icons[i], x + i * 19 + 1, ly + 1, 16);
            }
            ly += 22;
        }
        for (String line : p.lines) { g.text(this.font, line, x, ly, INK, false); ly += 10; }
    }

    private void drawCover(GuiGraphicsExtractor g, int x, int y) {
        int cx = x + PW / 2;
        g.centeredText(this.font, "§lGRIMÓRIO", cx, y + 8, TITLE);
        g.centeredText(this.font, "§lDE AMETISTA", cx, y + 20, TITLE);
        long t = System.currentTimeMillis();
        int pulse = (int) (Math.sin(t / 400.0) * 3);
        g.fill(cx - 26 - pulse, y + 40 - pulse, cx + 26 + pulse, y + 92 + pulse, 0x30B98CF4);
        PngIcons.draw(g, "amethystguardian:textures/item/arcane_crystal.png", cx - 24, y + 42, 48);
        String[] lines = {"Guia completo do mundo", "da Ametista: Guardião,", "equipamento, magia,", "estruturas e o Colosso."};
        for (int i = 0; i < lines.length; i++) g.centeredText(this.font, lines[i], cx, y + 100 + i * 10, INK);
        g.centeredText(this.font, "§o→ escolha um capítulo", cx, y + 148, INK_SOFT);
    }

    private void drawRecipe(GuiGraphicsExtractor g, RPage p, int x, int y) {
        GrimoireData.Page r = p.recipe;
        g.text(this.font, "§lReceita", x, y, TITLE, false);
        List<String> name = wrap(this.font, p.title, PW - 26);
        PngIcons.draw(g, r.icons()[0], x + PW - 22, y - 2, 20);
        for (int i = 0; i < name.size() && i < 2; i++) g.text(this.font, name.get(i), x, y + 11 + i * 10, INK, false);
        int gx = x + 4, gy = y + 36;
        g.fill(gx - 3, gy - 3, gx + 3 * 19 + 2, gy + 3 * 19 + 2, 0xFF8B7AA0);
        for (int i = 0; i < 9; i++) {
            int sx = gx + (i % 3) * 19, sy = gy + (i / 3) * 19;
            g.fill(sx, sy, sx + 18, sy + 18, 0xFF373737);
            g.fill(sx + 1, sy + 1, sx + 18, sy + 18, 0xFFFFFFFF);
            g.fill(sx + 1, sy + 1, sx + 17, sy + 17, 0xFF8B8B8B);
            PngIcons.draw(g, r.grid()[i], sx + 1, sy + 1, 16);
        }
        int ax = gx + 3 * 19 + 6, ay = gy + 22;
        g.fill(ax, ay + 3, ax + 12, ay + 6, INK_SOFT);
        g.fill(ax + 10, ay + 1, ax + 12, ay + 8, INK_SOFT); g.fill(ax + 12, ay + 2, ax + 14, ay + 7, INK_SOFT); g.fill(ax + 14, ay + 3, ax + 15, ay + 6, INK_SOFT);
        int rx = ax + 20, ry = gy + 15;
        g.fill(rx - 3, ry - 3, rx + 25, ry + 25, 0xFF8B7AA0);
        g.fill(rx - 2, ry - 2, rx + 24, ry + 24, 0xFF8B8B8B);
        PngIcons.draw(g, r.icons()[0], rx + 1, ry + 1, 20);
        if (r.count() > 1) g.text(this.font, "x" + r.count(), rx + 14, ry + 16, 0xFFFFFFFF, true);
        int ly = gy + 3 * 19 + 6;
        g.text(this.font, "§oIngredientes:", x, ly, INK_SOFT, false);
        ly += 10;
        for (String key : r.legend()) {
            if (ly > y + PH - 22) break;
            String n = Component.translatable(key).getString();
            g.text(this.font, "• " + this.font.plainSubstrByWidth(n, PW - 8), x, ly, INK, false);
            ly += 9;
        }
    }

    // ------------------------------------------------------------------ link do índice
    private final class LinkButton extends Button {
        private final String label, icon;

        LinkButton(int x, int y, int w, int h, String label, String icon, Runnable action) {
            super(x, y, w, h, Component.literal(label), b -> action.run(), DEFAULT_NARRATION);
            this.label = label;
            this.icon = icon;
        }

        public void extractContents(GuiGraphicsExtractor g, int mouseX, int mouseY, float partialTick) {
            int x = getX(), y = getY();
            boolean hover = mouseX >= x && mouseY >= y && mouseX < x + getWidth() && mouseY < y + getHeight();
            if (hover) g.fill(x - 2, y - 1, x + getWidth(), y + getHeight(), 0x30B98CF4);
            PngIcons.draw(g, icon, x, y, 12);
            g.text(font, (hover ? "§n" : "") + label, x + 16, y + 2, hover ? TITLE : INK, false);
        }
    }
}
