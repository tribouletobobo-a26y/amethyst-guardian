package br.com.amethystguardian.client;

import br.com.amethystguardian.entity.AmethystGuardianEntity;
import br.com.amethystguardian.entity.GuardianSkills;
import br.com.amethystguardian.network.GuardianCommandPayload;
import com.mojang.blaze3d.platform.InputConstants;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.client.input.KeyEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.ai.attributes.Attributes;

import java.util.ArrayList;
import java.util.List;

/**
 * Menu do Guardião, no estilo dos menus vanilla: painel cinza chanfrado, abas com ícones texturizados,
 * quadro interno afundado, caixas de slot, botões padrão e toques de ametista.
 * Páginas: Guardião, Poderes, Mochila, Teclas e Opções (tudo funcional).
 */
public final class AmethystGuardianScreen extends Screen {
    private static final int PANEL = 0xFFC6C6C6, WHITE = 0xFFFFFFFF, SHADOW = 0xFF555555, BLACK = 0xFF000000;
    private static final int SLOT_BG = 0xFF8B8B8B, SLOT_DARK = 0xFF373737;
    private static final int TEXT = 0xFF404040, TEXT_SOFT = 0xFF6B6B6B, TEXT_ERR = 0xFFB02020;
    private static final int AMETHYST = 0xFF9B5DE5, AMETHYST_DARK = 0xFF5B2A94, AMETHYST_LIGHT = 0xFFD9B8FF;

    private enum Page { COMPANION, SKILLS, BACKPACK, KEYS, OPTIONS }
    private static final String[] TAB_LABELS = {"Guardião", "Poderes", "Mochila", "Teclas", "Opções"};
    private static final int[] TAB_ICONS = {GuardianIcons.PET, 0, GuardianIcons.BAG, GuardianIcons.KEYS, GuardianIcons.GEAR};
    private static final int TAB_H = 24;

    private final AmethystGuardianEntity guardian;
    private Page page = Page.COMPANION;
    private boolean renaming = false;
    private EditBox nameInput;
    private KeyMapping rebinding = null;
    private int selectedSkill = 0;
    private int visualTicks;
    private int lastSignature = Integer.MIN_VALUE;

    public AmethystGuardianScreen(AmethystGuardianEntity guardian) {
        super(Component.literal("Amethyst Guardian"));
        this.guardian = guardian;
        playUiChime(0.7F, 0.9F);
    }

    // ------------------------------------------------------------------ layout
    private int pw() { return Math.max(340, Math.min(400, this.width - 12)); }
    private int ph() { return Math.max(240, Math.min(300, this.height - 12)); }
    private int px() { return (this.width - pw()) / 2; }
    private int py() { return (this.height - ph()) / 2; }
    private int tabsY() { return py() + 17; }
    private int frameTop() { return tabsY() + TAB_H - 1; }
    private int footY() { return py() + ph() - 26; }
    private int frameBottom() { return footY() - 4; }
    private int cy() { return frameTop() + 6; }           // topo do conteúdo
    private int cx() { return px() + 12; }                // esquerda do conteúdo
    private int cw() { return pw() - 24; }                // largura do conteúdo
    private int tabW() { return (pw() - 16 - 2 * 4) / 5; }
    private int tabX(int i) { return px() + 8 + i * (tabW() + 2); }

    @Override public boolean isPauseScreen() { return false; }

    private void send(int action) {
        ClientPlayNetworking.send(new GuardianCommandPayload(guardian.getId(), action));
    }

    private Button.Builder btn(String label, Button.OnPress press) {
        return Button.builder(Component.literal(label), press);
    }

    // ------------------------------------------------------------------ widgets
    @Override protected void init() {
        Page[] pages = Page.values();
        for (int i = 0; i < pages.length; i++) {
            final Page target = pages[i];
            addRenderableWidget(btn("", bt -> {
                if (page == target) return;
                page = target; rebinding = null; renaming = false;
                playUiChime(0.4F, 1.2F);
                rebuildWidgets();
            }).bounds(tabX(i), tabsY(), tabW(), TAB_H).build());
        }
        addRenderableWidget(btn("Fechar", bt -> onClose()).bounds(px() + pw() - 78, footY(), 70, 20).build());
        switch (page) {
            case COMPANION -> initCompanion();
            case SKILLS -> initSkills();
            case BACKPACK -> initBackpack();
            case KEYS -> initKeys();
            case OPTIONS -> initOptions();
        }
    }

    // --- Guardião
    private int previewH() { return Math.max(96, (frameBottom() - cy() - 6) - 62); }
    private int rightX() { return cx() + 118; }
    private int rightW() { return cw() - 118; }

    private void initCompanion() {
        int rx = rightX(), rw = rightW(), cy = cy();
        if (renaming) {
            nameInput = new EditBox(this.font, rx, cy + 2, rw, 18, Component.literal("Nome do Guardião"));
            nameInput.setMaxLength(32);
            Component cur = guardian.getCustomName();
            nameInput.setValue(cur == null ? "" : cur.getString());
            nameInput.setHint(Component.literal("Digite um nome..."));
            addRenderableWidget(nameInput);
            setFocused(nameInput);
            addRenderableWidget(btn("Salvar", bt -> {
                ClientPlayNetworking.send(new GuardianCommandPayload(guardian.getId(), 5, nameInput.getValue().strip()));
                playUiChime(0.5F, 1.3F); renaming = false; rebuildWidgets();
            }).bounds(rx, cy + 24, rw / 2 - 2, 20).build());
            addRenderableWidget(btn("Cancelar", bt -> { renaming = false; rebuildWidgets(); })
                    .bounds(rx + rw / 2 + 2, cy + 24, rw / 2 - 2, 20).build());
            return;
        }
        addRenderableWidget(btn("Renomear", bt -> { renaming = true; rebuildWidgets(); })
                .bounds(rx + rw - 58, cy, 58, 14).build());

        int by = cy + previewH() + 16, bw = (cw() - 8) / 3;
        int mode = guardian.getAiMode();
        String[] modeLabels = {"Agressivo", "Defensivo", "Ficar"};
        for (int m = 0; m < 3; m++) {
            final int mm = m;
            Button b = btn(modeLabels[m], bt -> { playUiChime(0.4F, 1.0F + 0.1F * mm); send(50 + mm); })
                    .bounds(cx() + m * (bw + 4), by, bw, 20).build();
            b.active = mode != m;
            addRenderableWidget(b);
        }
        int hw = (cw() - 4) / 2;
        addRenderableWidget(btn("Habilidades auto: " + (guardian.isAutoSkills() ? "Sim" : "Não"), bt -> { playUiChime(0.4F, 1.1F); send(53); })
                .bounds(cx(), by + 22, hw, 20).build());
        addRenderableWidget(btn("Buffs auto: " + (guardian.isAutoBuffs() ? "Sim" : "Não"), bt -> { playUiChime(0.4F, 1.1F); send(54); })
                .bounds(cx() + hw + 4, by + 22, hw, 20).build());
        // (1.10.0) atalho para a árvore de classes (também abre pela tecla, padrão N)
        int classPts = guardian.getClassPoints();
        addRenderableWidget(btn("Árvore de classes" + (classPts > 0 ? " (" + classPts + ")" : ""),
                bt -> Minecraft.getInstance().gui.setScreen(new ClassTreeScreen(guardian, this)))
                .bounds(px() + 8, footY(), 120, 20).build());
    }

    // --- Poderes
    private static final int ROW_H = 18;

    private void initSkills() {
        int x = px(), w = pw(), cy = cy();
        for (int i = 0; i < GuardianSkills.COUNT; i++) {
            final int slot = i;
            GuardianSkills s = GuardianSkills.get(i);
            int ry = cy + i * (ROW_H + 1);
            int rank = guardian.getSkillRank(i);
            boolean unlocked = guardian.getGuardianLevel() >= s.unlockLevel();
            String label = s.displayName() + (unlocked ? "" : "  (Nv. " + s.unlockLevel() + ")");
            Button selB = btn(label, bt -> { selectedSkill = slot; playUiChime(0.3F, 1.4F); })
                    .bounds(cx() + 20, ry, cw() - 20 - 96 - 4, ROW_H).build();
            selB.active = selectedSkill != slot;
            addRenderableWidget(selB);

            KeyMapping km = AmethystGuardianClient.getSkillKey(i);
            String kl = (rebinding != null && rebinding == km) ? "> ? <" : (km == null ? "-" : km.getTranslatedKeyMessage().getString());
            addRenderableWidget(btn(kl, bt -> { rebinding = km; rebuildWidgets(); })
                    .bounds(x + w - 12 - 96, ry, 52, ROW_H).build());
            Button up = btn("+", bt -> { playUiChime(0.5F, 1.6F); send(30 + slot); })
                    .bounds(x + w - 12 - 20, ry, 20, ROW_H).build();
            up.active = guardian.canUpgradeSkill(i);
            addRenderableWidget(up);
        }
        addRenderableWidget(btn("Redefinir pontos", bt -> { playUiChime(0.4F, 0.8F); send(40); })
                .bounds(px() + 8, footY(), 100, 20).build());
    }

    private void initBackpack() {
        addRenderableWidget(btn("Abrir mochila", bt -> { playUiChime(0.4F, 1.2F); send(4); })
                .bounds(px() + 8, footY(), 100, 20).build());
    }

    // --- Teclas
    private List<KeyMapping> keys() { return AmethystGuardianClient.allKeys(); }

    private String keyLabel(KeyMapping k) {
        for (int i = 0; i < GuardianSkills.COUNT; i++) if (AmethystGuardianClient.getSkillKey(i) == k) return GuardianSkills.get(i).displayName();
        if (k == AmethystGuardianClient.getToggleFollowKey()) return "Modo da IA";
        if (k == AmethystGuardianClient.getOpenGuardianMenuKey()) return "Abrir menu";
        if (k == AmethystGuardianClient.getOpenGuardianInventoryKey()) return "Mochila do Guardião";
        if (k == AmethystGuardianClient.getOpenClassTreeKey()) return "Árvore de classes";
        return k.getName();
    }

    private int keyIcon(KeyMapping k) {
        for (int i = 0; i < GuardianSkills.COUNT; i++) if (AmethystGuardianClient.getSkillKey(i) == k) return i;
        if (k == AmethystGuardianClient.getToggleFollowKey()) return GuardianIcons.PET;
        if (k == AmethystGuardianClient.getOpenGuardianMenuKey()) return GuardianIcons.GEAR;
        if (k == AmethystGuardianClient.getOpenClassTreeKey()) return GuardianIcons.PET;
        return GuardianIcons.BAG;
    }

    private static final int KEY_ROW = 24;

    private void initKeys() {
        List<KeyMapping> list = keys();
        int colW = (cw() - 6) / 2, rows = (list.size() + 1) / 2;
        for (int i = 0; i < list.size(); i++) {
            final KeyMapping km = list.get(i);
            int col = i / rows, row = i % rows;
            int bx = cx() + col * (colW + 6) + colW - 56, by = cy() + row * KEY_ROW;
            String kl = rebinding == km ? "> ? <" : km.getTranslatedKeyMessage().getString();
            addRenderableWidget(btn(kl, bt -> { rebinding = km; rebuildWidgets(); }).bounds(bx, by, 56, 20).build());
        }
        addRenderableWidget(btn("Restaurar padrão", bt -> {
            for (KeyMapping k : keys()) k.setKey(k.getDefaultKey());
            KeyMapping.resetMapping();
            Minecraft.getInstance().options.save();
            rebinding = null; playUiChime(0.4F, 0.9F); rebuildWidgets();
        }).bounds(px() + 8, footY(), 110, 20).build());
    }

    // --- Opções
    private static final int OPT_ROW = 22;

    private void initOptions() {
        int bx = cx() + cw() - 90, bw = 90;

        addRenderableWidget(btn(onOff(GuardianClientOptions.particles()), bt -> { GuardianClientOptions.toggleParticles(); click(); })
                .bounds(bx, optY(0), bw, 18).build());
        addRenderableWidget(btn(onOff(GuardianClientOptions.menuSounds()), bt -> { GuardianClientOptions.toggleMenuSounds(); click(); })
                .bounds(bx, optY(1), bw, 18).build());
        addRenderableWidget(btn(onOff(GuardianClientOptions.previewAnimation()), bt -> { GuardianClientOptions.togglePreviewAnimation(); click(); })
                .bounds(bx, optY(2), bw, 18).build());
        addRenderableWidget(btn(onOff(GuardianClientOptions.skillHud()), bt -> { GuardianClientOptions.toggleSkillHud(); click(); })
                .bounds(bx, optY(3), bw, 18).build());
        String[] lv = {"Baixo", "Médio", "Alto"};
        addRenderableWidget(btn(lv[Math.max(0, Math.min(2, GuardianClientOptions.vfxLevel()))], bt -> { GuardianClientOptions.cycleVfxLevel(); click(); })
                .bounds(bx, optY(4), bw, 18).build());
        addRenderableWidget(btn(GuardianClientOptions.defaultFollow() ? "Seguir" : "Ficar", bt -> {
            GuardianClientOptions.toggleDefaultFollow();
            send(GuardianClientOptions.defaultFollow() ? 0 : 1);
            click();
        }).bounds(bx, optY(5), bw, 18).build());
    }

    private int optY(int i) { return cy() + 12 + (i >= 4 ? 12 : 0) + (i >= 5 ? 12 : 0) + i * OPT_ROW; }
    private static String onOff(boolean b) { return b ? "Ligado" : "Desligado"; }
    private void click() { playUiChime(0.38F, 1.1F); rebuildWidgets(); }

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
        // quadro interno afundado onde fica o conteúdo da aba
        int fx0 = x + 6, fx1 = x + w - 6, fy0 = frameTop(), fy1 = frameBottom();
        g.fill(fx0, fy0, fx1, fy1, WHITE);
        g.fill(fx0, fy0, fx1 - 1, fy1 - 1, SHADOW);
        g.fill(fx0 + 1, fy0 + 1, fx1 - 1, fy1 - 1, 0xFFB8B8BD);
        gem(g, x + 9, y + 6);
    }

    @Override public void extractRenderState(GuiGraphicsExtractor g, int mouseX, int mouseY, float partialTick) {
        super.extractRenderState(g, mouseX, mouseY, partialTick);
        int x = px(), y = py(), w = pw();
        g.text(this.font, "Amethyst Guardian", x + 22, y + 6, TEXT, false);
        String lv = "Nv. " + guardian.getGuardianLevel() + (guardian.isMaxLevel() ? " (MÁX)" : "");
        g.text(this.font, lv, x + w - 10 - this.font.width(lv), y + 6, AMETHYST_DARK, false);
        drawTabs(g, mouseX, mouseY);
        switch (page) {
            case COMPANION -> drawCompanion(g);
            case SKILLS -> drawSkills(g);
            case BACKPACK -> drawBackpack(g);
            case KEYS -> drawKeys(g);
            case OPTIONS -> drawOptions(g);
        }
        if (rebinding != null) {
            g.centeredText(this.font, "Pressione uma tecla para \"" + keyLabel(rebinding) + "\"  (ESC cancela)",
                    this.width / 2, footY() - 14, AMETHYST_DARK);
        }
    }

    /** Ícone + nome em cada aba; a aba ativa é redesenhada "aberta" para o quadro, com faixa de ametista. */
    private void drawTabs(GuiGraphicsExtractor g, int mouseX, int mouseY) {
        Page[] pages = Page.values();
        for (int i = 0; i < pages.length; i++) {
            int tx = tabX(i), ty = tabsY(), tw = tabW();
            boolean sel = pages[i] == page;
            if (sel) {
                g.fill(tx - 1, ty - 2, tx + tw + 1, ty + TAB_H + 1, BLACK);
                g.fill(tx, ty - 1, tx + tw, ty + TAB_H + 1, PANEL);
                g.fill(tx, ty - 1, tx + tw - 1, ty, WHITE);
                g.fill(tx, ty - 1, tx + 1, ty + TAB_H, WHITE);
                g.fill(tx + tw - 1, ty, tx + tw, ty + TAB_H, SHADOW);
                g.fill(tx + 1, ty, tx + tw - 1, ty + 2, AMETHYST);
                g.fill(tx + 1, ty + 2, tx + tw - 1, ty + 3, AMETHYST_LIGHT);
                g.fill(tx + 1, ty + TAB_H - 1, tx + tw - 1, ty + TAB_H + 1, 0xFFB8B8BD); // emenda com o quadro
            }
            int icon = TAB_ICONS[i];
            int iy = ty + (TAB_H - 16) / 2 + (sel ? 1 : 0);
            GuardianIcons.draw(g, icon, tx + 4, iy, 1, false);
            String label = TAB_LABELS[i];
            int lx = tx + 4 + 16 + 3;
            int ly = ty + (TAB_H - 8) / 2 + (sel ? 1 : 0);
            if (sel) g.text(this.font, label, lx, ly, TEXT, false);
            else g.text(this.font, label, lx, ly, 0xFFFFFFFF, true);
        }
    }

    // --- Guardião
    private void drawCompanion(GuiGraphicsExtractor g) {
        int cx = cx(), cy = cy(), rx = rightX(), rw = rightW(), ph = previewH();
        slotBox(g, cx, cy, 112, ph);
        float mx = cx + 56 + 14, my = cy + ph * 0.35F;
        if (GuardianClientOptions.previewAnimation()) {
            mx += (float) Math.sin(visualTicks * 0.045F) * 16.0F;
            my += (float) Math.cos(visualTicks * 0.035F) * 4.0F;
        }
        InventoryScreen.extractEntityInInventoryFollowsMouse(g, cx + 1, cy + 1, cx + 111, cy + ph - 1,
                Math.max(34, ph / 2 - 6), 0.0F, mx, my, guardian);
        if (renaming) {
            g.text(this.font, "Escolha um nome (até 32 letras).", rx, cy + 52, TEXT_SOFT, false);
            return;
        }
        Component cn = guardian.getCustomName();
        String name = cn == null ? "Guardião" : cn.getString();
        int maxName = rw - 66;
        while (name.length() > 1 && this.font.width(name) > maxName) name = name.substring(0, name.length() - 1);
        g.text(this.font, name, rx, cy + 3, TEXT, false);

        double hp = guardian.getHealth(), max = Math.max(1.0, guardian.getMaxHealth());
        g.text(this.font, "Vida", rx, cy + 20, TEXT_SOFT, false);
        String hv = fmt(hp) + " / " + fmt(max);
        g.text(this.font, hv, rx + rw - this.font.width(hv), cy + 20, TEXT, false);
        bar(g, rx, cy + 30, rw, hp / max, 0xFFD43B3B, 0xFFFF8A8A);

        String xl = guardian.isMaxLevel() ? "XP (máximo)"
                : "XP  " + guardian.getCurrentLevelProgressXp() + " / " + guardian.getXpToNextLevel();
        g.text(this.font, xl, rx, cy + 44, TEXT_SOFT, false);
        double xp = guardian.isMaxLevel() ? 1.0 : guardian.getCurrentLevelProgressXp() / (double) Math.max(1, guardian.getXpToNextLevel());
        bar(g, rx, cy + 54, rw, xp, AMETHYST, AMETHYST_LIGHT);

        // três cartões de atributos
        int cardW = (rw - 8) / 3, cardY = cy + 70;
        card(g, rx, cardY, cardW, "Ataque", fmt(guardian.getAttributeValue(Attributes.ATTACK_DAMAGE)));
        card(g, rx + cardW + 4, cardY, cardW, "Armadura", fmt(guardian.getAttributeValue(Attributes.ARMOR)));
        card(g, rx + 2 * (cardW + 4), cardY, cardW, "Voo", fmt(guardian.getAttributeValue(Attributes.FLYING_SPEED)));
        if (cardY + 24 < cy + ph - 2) {
            String pts = guardian.getSkillPoints() > 0 ? guardian.getSkillPoints() + " ponto(s) de habilidade!" : "Sem pontos de habilidade";
            g.text(this.font, pts, rx, cardY + 30, guardian.getSkillPoints() > 0 ? AMETHYST_DARK : TEXT_SOFT, false);
        }

        // comportamento
        int ly = cy + ph + 4;
        String[] desc = {"Caça ativamente tudo que ameaça você.", "Fica perto e só reage a ameaças.", "Parado no lugar, defende a si mesmo."};
        int m = Math.max(0, Math.min(2, guardian.getAiMode()));
        g.text(this.font, "Comportamento:", cx, ly, TEXT, false);
        g.text(this.font, desc[m], cx + this.font.width("Comportamento:") + 5, ly, TEXT_SOFT, false);
    }

    private void card(GuiGraphicsExtractor g, int x, int y, int w, String label, String value) {
        slotBox(g, x, y, w, 24);
        g.text(this.font, label, x + 4, y + 3, 0xFFD0D0D0, false);
        g.text(this.font, value, x + 4, y + 13, 0xFFFFFFFF, true);
    }

    // --- Poderes
    private void drawSkills(GuiGraphicsExtractor g) {
        int cx = cx(), cy = cy(), cw = cw();
        for (int i = 0; i < GuardianSkills.COUNT; i++) {
            GuardianSkills s = GuardianSkills.get(i);
            int ry = cy + i * (ROW_H + 1);
            boolean ok = guardian.getGuardianLevel() >= s.unlockLevel();
            slotBox(g, cx, ry, 18, 18);
            GuardianIcons.draw(g, i, cx + 1, ry + 1, 1, !ok);
            if (s.isSupport()) g.fill(cx + 14, ry + 1, cx + 17, ry + 4, 0xFF7DF0A0);
            // pips de rank sobre o botão de nome (à direita)
            int rank = guardian.getSkillRank(i);
            int pipsX = cx + cw - 96 - 4 - 5 * 5 - 5;
            for (int p = 0; p < GuardianSkills.MAX_RANK; p++) {
                int px0 = pipsX + p * 5;
                g.fill(px0, ry + 7, px0 + 4, ry + 11, 0xFF202020);
                g.fill(px0 + 1, ry + 8, px0 + 3, ry + 10, p < rank ? s.color() : 0xFF5A5A5A);
            }
        }
        // detalhes
        int dy = cy + GuardianSkills.COUNT * (ROW_H + 1) + 3;
        int dh = frameBottom() - 4 - dy;
        slotBox(g, cx, dy, cw, dh);
        GuardianSkills s = GuardianSkills.get(selectedSkill);
        int rank = guardian.getSkillRank(selectedSkill);
        boolean unlocked = guardian.getGuardianLevel() >= s.unlockLevel();
        GuardianIcons.draw(g, selectedSkill, cx + 5, dy + 5, 2, !unlocked);
        int tx = cx + 42, maxW = cw - 48;
        g.text(this.font, s.displayName(), tx, dy + 5, 0xFFFFFFFF, true);
        g.text(this.font, s.category() + (rank > 0 ? "  ·  rank " + rank + "/" + GuardianSkills.MAX_RANK : ""), tx, dy + 16, s.isSupport() ? 0xFF9FE8A8 : 0xFFE8B0FF, false);
        int ty = dy + 30;
        for (String line : wrap(s.description(), maxW)) { if (ty + 8 > dy + dh) break; g.text(this.font, line, tx, ty, 0xFFE0E0E0, false); ty += 10; }
        String cur = rank > 0 ? "Agora: " + s.stats(rank)
                : (unlocked ? "Sem pontos investidos. Use o + ao lado." : "Desbloqueia no nível " + s.unlockLevel() + ".");
        for (String line : wrap(cur, maxW)) { if (ty + 8 > dy + dh) break; g.text(this.font, line, tx, ty, AMETHYST_LIGHT, false); ty += 10; }
        if (rank > 0 && rank < GuardianSkills.MAX_RANK) {
            for (String line : wrap("Próximo: " + s.stats(rank + 1), maxW)) { if (ty + 8 > dy + dh) break; g.text(this.font, line, tx, ty, 0xFF9FE8A8, false); ty += 10; }
        }
        g.text(this.font, "Pontos: " + guardian.getSkillPoints(), px() + 116, footY() + 6, AMETHYST_DARK, false);
    }

    // --- Mochila
    private void drawBackpack(GuiGraphicsExtractor g) {
        int cx = cx(), cy = cy();
        int unlocked = guardian.getUnlockedStorageSlots();
        g.text(this.font, "Mochila do Guardião", cx, cy, TEXT, false);
        g.text(this.font, unlocked + " de 9 espaços desbloqueados", cx, cy + 12, TEXT_SOFT, false);
        int slot = 26, gap = 2, gx = cx, gy = cy + 28;
        for (int i = 0; i < 9; i++) {
            int sx = gx + (i % 3) * (slot + gap), sy = gy + (i / 3) * (slot + gap);
            slotBox(g, sx, sy, slot, slot);
            if (i < unlocked) {
                GuardianIcons.draw(g, GuardianIcons.BAG, sx + 5, sy + 5, 1, false);
            } else {
                g.fill(sx + 1, sy + 1, sx + slot - 1, sy + slot - 1, 0xE0303030);
                lock(g, sx + 10, sy + 8);
            }
        }
        int ix = gx + 3 * (slot + gap) + 14;
        g.text(this.font, "Expansões:", ix, gy, TEXT, false);
        int[][] tiers = {{2, 1}, {3, 5}, {5, 10}, {7, 20}, {9, 30}};
        for (int i = 0; i < tiers.length; i++) {
            boolean got = unlocked >= tiers[i][0];
            int ry = gy + 14 + i * 14;
            slotBox(g, ix, ry, 10, 10);
            if (got) g.fill(ix + 3, ry + 3, ix + 7, ry + 7, AMETHYST_LIGHT);
            g.text(this.font, tiers[i][0] + " espaços  ·  nível " + tiers[i][1], ix + 15, ry + 1, got ? AMETHYST_DARK : TEXT_SOFT, false);
        }
    }

    private static void lock(GuiGraphicsExtractor g, int x, int y) {
        g.fill(x + 2, y, x + 8, y + 1, 0xFF9A96A2);
        g.fill(x + 1, y + 1, x + 2, y + 6, 0xFF9A96A2);
        g.fill(x + 8, y + 1, x + 9, y + 6, 0xFF9A96A2);
        g.fill(x, y + 6, x + 10, y + 13, 0xFFB9B5BE);
        g.fill(x + 4, y + 8, x + 6, y + 11, 0xFF4A4650);
    }

    // --- Teclas
    private void drawKeys(GuiGraphicsExtractor g) {
        List<KeyMapping> list = keys();
        int colW = (cw() - 6) / 2, rows = (list.size() + 1) / 2;
        for (int i = 0; i < list.size(); i++) {
            KeyMapping k = list.get(i);
            int col = i / rows, row = i % rows;
            int lx = cx() + col * (colW + 6), ly = cy() + row * KEY_ROW;
            boolean conflict = conflicts(k, list);
            slotBox(g, lx, ly + 1, 18, 18);
            GuardianIcons.draw(g, keyIcon(k), lx + 1, ly + 2, 1, false);
            String lab = keyLabel(k) + (conflict ? " !" : "");
            int maxW = colW - 56 - 24;
            while (lab.length() > 3 && this.font.width(lab) > maxW) lab = lab.substring(0, lab.length() - 1);
            g.text(this.font, lab, lx + 23, ly + 6, conflict ? TEXT_ERR : TEXT, false);
        }
        int ty = cy() + rows * KEY_ROW + 2;
        String hint = "Clique numa tecla para alterá-la; vale na hora e também aparece em Controles do Minecraft. \"!\" = a mesma tecla em duas ações.";
        for (String line : wrap(hint, cw())) { g.text(this.font, line, cx(), ty, TEXT_SOFT, false); ty += 10; }
    }

    private boolean conflicts(KeyMapping k, List<KeyMapping> list) {
        String me = k.getTranslatedKeyMessage().getString();
        for (KeyMapping o : list) if (o != k && o.getTranslatedKeyMessage().getString().equals(me)) return true;
        return false;
    }

    // --- Opções
    private void drawOptions(GuiGraphicsExtractor g) {
        String[] labels = {"Partículas decorativas do menu", "Sons do menu", "Prévia 3D animada", "Barra de habilidades (HUD)",
                "Intensidade dos efeitos (VFX)", "Modo ao invocar o companheiro"};
        header(g, "Interface", cy() + 1);
        for (int i = 0; i < 4; i++) g.text(this.font, labels[i], cx() + 4, optY(i) + 5, TEXT, false);
        header(g, "Efeitos e comportamento", optY(3) + OPT_ROW + 1);
        g.text(this.font, labels[4], cx() + 4, optY(4) + 5, TEXT, false);
        g.text(this.font, labels[5], cx() + 4, optY(5) + 5, TEXT, false);
        g.text(this.font, "VFX Baixo reduz partículas e melhora o desempenho.", cx() + 4, optY(5) + OPT_ROW + 2, TEXT_SOFT, false);
    }

    private void header(GuiGraphicsExtractor g, String text, int y) {
        g.text(this.font, text, cx() + 2, y, AMETHYST_DARK, false);
        g.fill(cx() + 4 + this.font.width(text), y + 4, cx() + cw() - 2, y + 5, 0xFF9A9AA2);
    }

    // ------------------------------------------------------------------ desenho
    private static void slotBox(GuiGraphicsExtractor g, int x, int y, int w, int h) {
        g.fill(x, y, x + w, y + h, WHITE);
        g.fill(x, y, x + w - 1, y + h - 1, SLOT_DARK);
        g.fill(x + 1, y + 1, x + w - 1, y + h - 1, SLOT_BG);
    }

    private static void bar(GuiGraphicsExtractor g, int x, int y, int w, double ratio, int color, int shine) {
        g.fill(x, y, x + w, y + 9, SLOT_DARK);
        g.fill(x + 1, y + 1, x + w - 1, y + 8, 0xFF2B2B2B);
        int f = (int) ((w - 2) * Math.max(0.0, Math.min(1.0, ratio)));
        if (f > 0) {
            g.fill(x + 1, y + 1, x + 1 + f, y + 8, color);
            g.fill(x + 1, y + 1, x + 1 + f, y + 3, shine);
        }
    }

    private static void gem(GuiGraphicsExtractor g, int x, int y) {
        g.fill(x + 3, y, x + 7, y + 1, AMETHYST_LIGHT);
        g.fill(x + 1, y + 1, x + 9, y + 3, AMETHYST);
        g.fill(x, y + 3, x + 10, y + 5, AMETHYST);
        g.fill(x + 1, y + 5, x + 9, y + 7, AMETHYST_DARK);
        g.fill(x + 3, y + 7, x + 7, y + 8, AMETHYST_DARK);
        g.fill(x + 2, y + 1, x + 4, y + 3, 0xFFFFFFFF);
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

    private static String fmt(double v) {
        return Math.abs(v - Math.rint(v)) < 0.05 ? String.format(java.util.Locale.ROOT, "%.0f", v)
                : String.format(java.util.Locale.ROOT, "%.1f", v);
    }

    // ------------------------------------------------------------------ lógica
    @Override public void tick() {
        super.tick();
        visualTicks++;
        int sig = java.util.Objects.hash(guardian.getSkillRanksPacked(), guardian.getGuardianLevel(),
                guardian.getAiMode(), guardian.isAutoSkills(), guardian.isAutoBuffs(), guardian.getClassNodes());
        if (sig != lastSignature) {
            lastSignature = sig;
            if (!renaming && rebinding == null) rebuildWidgets();
        }
    }

    private void playUiChime(float volume, float pitch) {
        if (!GuardianClientOptions.menuSounds()) return;
        Minecraft mc = Minecraft.getInstance();
        if (mc.level != null) {
            mc.level.playLocalSound(guardian.getX(), guardian.getY(), guardian.getZ(),
                    SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.PLAYERS, volume * GuardianClientOptions.volume(br.com.amethystguardian.config.EfeitosConfig.Cat.INTERFACE.ordinal()), pitch, false);
        }
    }

    @Override public void onClose() {
        playUiChime(0.3F, 0.75F);
        super.onClose();
    }

    @Override public boolean keyPressed(KeyEvent event) {
        if (rebinding != null) {
            if (!event.isEscape()) {
                rebinding.setKey(InputConstants.getKey(event));
                KeyMapping.resetMapping();
                Minecraft.getInstance().options.save();
                playUiChime(0.5F, 1.4F);
            }
            rebinding = null;
            rebuildWidgets();
            return true;
        }
        if (renaming && event.isEscape()) { renaming = false; rebuildWidgets(); return true; }
        return super.keyPressed(event);
    }
}
