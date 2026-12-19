package br.com.amethystguardian.client;

import br.com.amethystguardian.entity.AmethystGuardianEntity;
import br.com.amethystguardian.entity.GuardianClassTree;
import br.com.amethystguardian.network.GuardianCommandPayload;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;

import java.util.ArrayList;
import java.util.List;

/**
 * (1.10.0) Árvore de classes do Guardião, no mesmo estilo vanilla do menu do Guardião: painel cinza chanfrado,
 * quadro afundado e caixas de slot. Três colunas (Bastião, Arcano, Caçador) com cinco talentos cada, de cima
 * (nível 5) para baixo (Maestria, nível 40). Passe o mouse num talento para ver os detalhes; clique para aprender.
 * Abre pela tecla "Árvore de classes do Guardião" (padrão N, muda em Controles) ou pelo botão no menu do Guardião.
 */
public final class ClassTreeScreen extends Screen {
    private static final int PANEL = 0xFFC6C6C6, WHITE = 0xFFFFFFFF, SHADOW = 0xFF555555, BLACK = 0xFF000000;
    private static final int SLOT_BG = 0xFF8B8B8B, SLOT_DARK = 0xFF373737;
    private static final int TEXT = 0xFF404040, TEXT_SOFT = 0xFF6B6B6B;
    private static final int AMETHYST = 0xFF9B5DE5, AMETHYST_DARK = 0xFF5B2A94, AMETHYST_LIGHT = 0xFFD9B8FF;
    private static final int GOLD = 0xFFFFC94A, NODE = 22, LABEL_W = 34;

    private final AmethystGuardianEntity guardian;
    private final Screen parent;
    private int hovered = -1;
    private int selected = 0;

    public ClassTreeScreen(AmethystGuardianEntity guardian, Screen parent) {
        super(Component.literal("Árvore de classes"));
        this.guardian = guardian;
        this.parent = parent;
        playUiChime(0.6F, 1.0F);
    }

    // ------------------------------------------------------------------ layout
    private int pw() { return Math.max(340, Math.min(400, this.width - 12)); }
    private int ph() { return Math.max(260, Math.min(300, this.height - 12)); }
    private int px() { return (this.width - pw()) / 2; }
    private int py() { return (this.height - ph()) / 2; }
    private int frameTop() { return py() + 30; }
    private int footY() { return py() + ph() - 26; }
    private int frameBottom() { return footY() - 4; }
    private int treeX() { return px() + 10 + LABEL_W; }
    private int colW() { return (pw() - 20 - LABEL_W) / GuardianClassTree.BRANCHES; }
    private int colCenter(int branch) { return treeX() + branch * colW() + colW() / 2; }
    /** Espaço entre camadas: mais folga (linhas de ligação visíveis) quando a tela é alta. */
    private int row() { return ph() >= 280 ? 29 : 25; }
    private int rowY(int tier) { return frameTop() + 18 + tier * row(); }
    private int nodeX(GuardianClassTree n) { return colCenter(n.branch()) - NODE / 2; }
    private int nodeY(GuardianClassTree n) { return rowY(n.tier()); }
    private int detailTop() { return rowY(GuardianClassTree.TIERS - 1) + NODE + 6; }

    @Override public boolean isPauseScreen() { return false; }

    private void send(int action) {
        ClientPlayNetworking.send(new GuardianCommandPayload(guardian.getId(), action));
    }

    // ------------------------------------------------------------------ widgets
    @Override protected void init() {
        for (GuardianClassTree n : GuardianClassTree.values()) addRenderableWidget(new NodeButton(n));
        addRenderableWidget(Button.builder(Component.literal("Redefinir"), bt -> {
            playUiChime(0.4F, 0.8F);
            send(80);
        }).bounds(px() + 8, footY(), 70, 20).build());
        addRenderableWidget(Button.builder(Component.literal(parent != null ? "Voltar" : "Fechar"), bt -> onClose())
                .bounds(px() + pw() - 78, footY(), 70, 20).build());
    }

    /** Talento clicável: desenho próprio (caixa de slot, ícone e moldura na cor do ramo). */
    private final class NodeButton extends Button {
        private final GuardianClassTree node;

        NodeButton(GuardianClassTree node) {
            super(nodeX(node), nodeY(node), NODE, NODE, Component.empty(), b -> learn(node), DEFAULT_NARRATION);
            this.node = node;
        }

        public void extractContents(GuiGraphicsExtractor g, int mouseX, int mouseY, float partialTick) {
            drawNode(g, node, mouseX, mouseY);
        }
    }

    private void learn(GuardianClassTree node) {
        selected = node.ordinal();
        int mask = guardian.getClassNodes();
        if (GuardianClassTree.has(mask, node)) { playUiChime(0.3F, 1.4F); return; }
        String reason = GuardianClassTree.blockReason(mask, guardian.getGuardianLevel(), node);
        if (reason != null) { playUiChime(0.35F, 0.6F); return; }
        playUiChime(0.6F, node.isMastery() ? 1.8F : 1.5F);
        send(60 + node.ordinal());
    }

    // ------------------------------------------------------------------ render
    @Override public void extractBackground(GuiGraphicsExtractor g, int mouseX, int mouseY, float partialTick) {
        super.extractBackground(g, mouseX, mouseY, partialTick);
        int x = px(), y = py(), w = pw(), h = ph();
        g.fill(x - 1, y - 1, x + w + 1, y + h + 1, BLACK);
        g.fill(x, y, x + w, y + h, PANEL);
        g.fill(x, y, x + w - 1, y + 2, WHITE);
        g.fill(x, y, x + 2, y + h - 1, WHITE);
        g.fill(x + 2, y + h - 2, x + w, y + h, SHADOW);
        g.fill(x + w - 2, y + 2, x + w, y + h, SHADOW);
        int fx0 = x + 6, fx1 = x + w - 6, fy0 = frameTop(), fy1 = frameBottom();
        g.fill(fx0, fy0, fx1, fy1, WHITE);
        g.fill(fx0, fy0, fx1 - 1, fy1 - 1, SHADOW);
        g.fill(fx0 + 1, fy0 + 1, fx1 - 1, fy1 - 1, 0xFFB8B8BD);
        gem(g, x + 9, y + 6);
        drawConnectors(g);
    }

    @Override public void extractRenderState(GuiGraphicsExtractor g, int mouseX, int mouseY, float partialTick) {
        hovered = -1;
        for (GuardianClassTree n : GuardianClassTree.values()) {
            int nx = nodeX(n), ny = nodeY(n);
            if (mouseX >= nx && mouseY >= ny && mouseX < nx + NODE && mouseY < ny + NODE) hovered = n.ordinal();
        }
        super.extractRenderState(g, mouseX, mouseY, partialTick);
        int x = px(), y = py(), w = pw();
        int mask = guardian.getClassNodes();
        g.text(this.font, "Árvore de classes", x + 22, y + 6, TEXT, false);
        String lv = "Nv. " + guardian.getGuardianLevel();
        g.text(this.font, lv, x + w - 10 - this.font.width(lv), y + 6, AMETHYST_DARK, false);
        String cls = "Classe: ";
        g.text(this.font, cls, x + 10, y + 18, TEXT_SOFT, false);
        g.text(this.font, GuardianClassTree.className(mask), x + 10 + this.font.width(cls), y + 18,
                darker(GuardianClassTree.classColor(mask)), false);
        String pts = "Pontos de classe: " + guardian.getClassPoints();
        g.text(this.font, pts, x + w - 10 - this.font.width(pts), y + 18, guardian.getClassPoints() > 0 ? AMETHYST_DARK : TEXT_SOFT, false);

        // cabeçalhos das colunas e níveis das camadas
        for (int b = 0; b < GuardianClassTree.BRANCHES; b++) {
            String name = GuardianClassTree.BRANCH_NAME[b];
            int c = colCenter(b);
            int count = GuardianClassTree.countInBranch(mask, b);
            g.centeredText(this.font, name, c, frameTop() + 5, count > 0 ? GuardianClassTree.BRANCH_COLOR[b] : 0xFFFFFFFF);
        }
        for (int t = 0; t < GuardianClassTree.TIERS; t++) {
            String tl = "Nv " + GuardianClassTree.TIER_LEVEL[t];
            boolean reached = guardian.getGuardianLevel() >= GuardianClassTree.TIER_LEVEL[t];
            g.text(this.font, tl, px() + 11, rowY(t) + 7, reached ? TEXT : 0xFF8A8A8A, false);
        }
        drawDetails(g);
        g.text(this.font, "1 ponto a cada " + GuardianClassTree.LEVELS_PER_POINT + " níveis", px() + 84, footY() + 6, TEXT_SOFT, false);
    }

    private void drawConnectors(GuiGraphicsExtractor g) {
        int mask = guardian.getClassNodes();
        for (GuardianClassTree n : GuardianClassTree.values()) {
            GuardianClassTree pre = n.prerequisite();
            if (pre == null) continue;
            int cx = colCenter(n.branch());
            int y0 = nodeY(pre) + NODE, y1 = nodeY(n);
            boolean lit = GuardianClassTree.has(mask, n);
            boolean next = !lit && GuardianClassTree.has(mask, pre);
            int color = lit ? n.color() : (next ? AMETHYST_LIGHT : 0xFF6E6E74);
            g.fill(cx - 2, y0, cx + 2, y1, SLOT_DARK);
            g.fill(cx - 1, y0, cx + 1, y1, color);
        }
    }

    private void drawNode(GuiGraphicsExtractor g, GuardianClassTree n, int mouseX, int mouseY) {
        int mask = guardian.getClassNodes();
        int x = nodeX(n), y = nodeY(n);
        boolean learned = GuardianClassTree.has(mask, n);
        boolean available = !learned && GuardianClassTree.blockReason(mask, guardian.getGuardianLevel(), n) == null;
        boolean hover = n.ordinal() == hovered;
        int frame = learned ? n.color() : (available ? AMETHYST_LIGHT : SLOT_DARK);
        if (n.isMastery()) {
            g.fill(x - 2, y - 2, x + NODE + 2, y + NODE + 2, learned ? GOLD : 0xFF7A6A3A);
        }
        g.fill(x - 1, y - 1, x + NODE + 1, y + NODE + 1, hover ? WHITE : frame);
        slotBox(g, x, y, NODE, NODE);
        if (learned) g.fill(x + 1, y + 1, x + NODE - 1, y + NODE - 1, (n.color() & 0x00FFFFFF) | 0x66000000);
        else if (available && (System.currentTimeMillis() / 400) % 2 == 0) g.fill(x + 1, y + 1, x + NODE - 1, y + 2, AMETHYST_LIGHT);
        GuardianIcons.draw(g, n.icon(), x + 3, y + 3, 1, !learned && !available);
        if (learned) {
            g.fill(x + NODE - 6, y + NODE - 6, x + NODE - 1, y + NODE - 1, BLACK);
            g.fill(x + NODE - 5, y + NODE - 5, x + NODE - 2, y + NODE - 2, 0xFF7DF0A0);
        }
    }

    private void drawDetails(GuiGraphicsExtractor g) {
        int dx = px() + 10, dy = detailTop(), dw = pw() - 20, dh = frameBottom() - 4 - dy;
        if (dh < 20) return;
        slotBox(g, dx, dy, dw, dh);
        GuardianClassTree n = GuardianClassTree.get(hovered >= 0 ? hovered : selected);
        int mask = guardian.getClassNodes();
        int tx = dx + 5, ty = dy + 4, maxW = dw - 10;
        String head = n.displayName() + (n.isMastery() ? "  (Maestria)" : "");
        g.text(this.font, head, tx, ty, n.color(), true);
        String sub = GuardianClassTree.BRANCH_NAME[n.branch()] + " (" + GuardianClassTree.BRANCH_ROLE[n.branch()] + ") · nível " + n.requiredLevel();
        if (this.font.width(head) + 12 + this.font.width(sub) <= maxW) {
            g.text(this.font, sub, tx + maxW - this.font.width(sub), ty, 0xFFD0D0D0, false);
        } else {
            ty += 10;
            g.text(this.font, sub, tx, ty, 0xFFD0D0D0, false);
        }
        ty += 11;
        for (String line : wrap(n.description(), maxW)) {
            if (ty + 8 > dy + dh) return;
            g.text(this.font, line, tx, ty, 0xFFE0E0E0, false);
            ty += 10;
        }
        String reason = GuardianClassTree.blockReason(mask, guardian.getGuardianLevel(), n);
        String status;
        int color;
        if (GuardianClassTree.has(mask, n)) { status = "Aprendido."; color = 0xFF9FE8A8; }
        else if (reason == null) { status = "Clique para aprender (1 ponto de classe)."; color = AMETHYST_LIGHT; }
        else { status = reason; color = 0xFFFF9A9A; }
        if (ty + 8 <= dy + dh) g.text(this.font, status, tx, ty, color, true);
    }

    // ------------------------------------------------------------------ desenho
    private static void slotBox(GuiGraphicsExtractor g, int x, int y, int w, int h) {
        g.fill(x, y, x + w, y + h, WHITE);
        g.fill(x, y, x + w - 1, y + h - 1, SLOT_DARK);
        g.fill(x + 1, y + 1, x + w - 1, y + h - 1, SLOT_BG);
    }

    private static void gem(GuiGraphicsExtractor g, int x, int y) {
        g.fill(x + 3, y, x + 7, y + 1, AMETHYST_LIGHT);
        g.fill(x + 1, y + 1, x + 9, y + 3, AMETHYST);
        g.fill(x, y + 3, x + 10, y + 5, AMETHYST);
        g.fill(x + 1, y + 5, x + 9, y + 7, AMETHYST_DARK);
        g.fill(x + 3, y + 7, x + 7, y + 8, AMETHYST_DARK);
        g.fill(x + 2, y + 1, x + 4, y + 3, 0xFFFFFFFF);
    }

    /** Escurece a cor do ramo para ler bem no cinza do painel. */
    private static int darker(int argb) {
        int r = ((argb >> 16) & 0xFF) * 55 / 100, gr = ((argb >> 8) & 0xFF) * 55 / 100, b = (argb & 0xFF) * 55 / 100;
        return 0xFF000000 | (r << 16) | (gr << 8) | b;
    }

    private List<String> wrap(String text, int maxW) {
        List<String> out = new ArrayList<>();
        StringBuilder cur = new StringBuilder();
        for (String word : text.split(" ")) {
            String test = cur.length() == 0 ? word : cur + " " + word;
            if (this.font.width(test) > maxW && cur.length() > 0) { out.add(cur.toString()); cur = new StringBuilder(word); }
            else { cur = new StringBuilder(test); }
        }
        if (cur.length() > 0) out.add(cur.toString());
        return out;
    }

    // ------------------------------------------------------------------ lógica
    @Override public void tick() {
        super.tick();
        if (!guardian.isAlive()) onClose();
    }

    private void playUiChime(float volume, float pitch) {
        if (!GuardianClientOptions.menuSounds()) return;
        Minecraft mc = Minecraft.getInstance();
        if (mc.level != null) {
            mc.level.playLocalSound(guardian.getX(), guardian.getY(), guardian.getZ(),
                    SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.PLAYERS,
                    volume * GuardianClientOptions.volume(br.com.amethystguardian.config.EfeitosConfig.Cat.INTERFACE.ordinal()), pitch, false);
        }
    }

    @Override public void onClose() {
        playUiChime(0.3F, 0.75F);
        if (parent != null) Minecraft.getInstance().gui.setScreen(parent);
        else super.onClose();
    }
}
