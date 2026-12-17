package br.com.amethystguardian.client;

import br.com.amethystguardian.entity.AmethystGuardianEntity;
import br.com.amethystguardian.menu.GuardianInventoryMenu;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;

/**
 * Mochila do Guardião no padrão visual do inventário vanilla (176x166): painel cinza chanfrado,
 * slots 18x18 afundados, prévia 3D numa caixa afundada e slots bloqueados com cadeado.
 * Os slots reais continuam sendo os do GuardianInventoryMenu (posições inalteradas).
 */
public final class GuardianInventoryScreen extends AbstractContainerScreen<GuardianInventoryMenu> {
    private static final int PANEL = 0xFFC6C6C6, WHITE = 0xFFFFFFFF, SHADOW = 0xFF555555, BLACK = 0xFF000000;
    private static final int SLOT_BG = 0xFF8B8B8B, SLOT_DARK = 0xFF373737, TEXT = 0xFF404040;

    public GuardianInventoryScreen(GuardianInventoryMenu menu, Inventory inventory, Component title) {
        super(menu, inventory, title);
        this.inventoryLabelY = 72;
        this.titleLabelX = -1000; // título próprio desenhado abaixo
        this.titleLabelY = -1000;
    }

    @Override
    protected void init() {
        super.init();
        int x = (this.width - this.imageWidth) / 2;
        int y = (this.height - this.imageHeight) / 2;
        // Atalho para voltar ao inventário do jogador (fecha a mochila do pet no servidor e abre o inventário normal).
        addRenderableWidget(Button.builder(Component.literal("< Inventário"), button -> {
            Minecraft mc = Minecraft.getInstance();
            if (mc.player != null) {
                mc.player.closeContainer();
                mc.gui.setScreen(new InventoryScreen(mc.player));
            } else {
                onClose();
            }
        }).bounds(x, y + this.imageHeight + 4, 86, 20).build());
    }

    @Override
    public void extractBackground(GuiGraphicsExtractor g, int mouseX, int mouseY, float partialTick) {
        super.extractBackground(g, mouseX, mouseY, partialTick);
        int x = (this.width - this.imageWidth) / 2;
        int y = (this.height - this.imageHeight) / 2;
        int w = this.imageWidth, h = this.imageHeight;

        // painel vanilla com chanfro
        g.fill(x - 1, y - 1, x + w + 1, y + h + 1, BLACK);
        g.fill(x, y, x + w, y + h, PANEL);
        g.fill(x, y, x + w - 1, y + 2, WHITE);
        g.fill(x, y, x + 2, y + h - 1, WHITE);
        g.fill(x + 2, y + h - 2, x + w, y + h, SHADOW);
        g.fill(x + w - 2, y + 2, x + w, y + h, SHADOW);

        // faixa de título em ametista
        for (int i = 0; i < 13; i++) {
            int t = i * 255 / 12;
            int r = 0x38 + (0x5E - 0x38) * t / 255, gg = 0x26 + (0x40 - 0x26) * t / 255, bb = 0x60 + (0x98 - 0x60) * t / 255;
            g.fill(x + 3, y + 3 + i, x + w - 3, y + 4 + i, 0xFF000000 | (r << 16) | (gg << 8) | bb);
        }
        g.fill(x + 3, y + 3, x + w - 3, y + 4, 0xFFB38CFF);
        g.fill(x + 3, y + 15, x + w - 3, y + 16, 0xFF21153F);

        // prévia 3D: caixa afundada com fundo em degradê, chão e estrelinhas
        box(g, x + 8, y + 18, 82, 48);
        for (int i = 0; i < 46; i++) {
            int t = i * 255 / 45;
            int r = 0x1E + (0x4B - 0x1E) * t / 255, gg = 0x16 + (0x32 - 0x16) * t / 255, bb = 0x38 + (0x7A - 0x38) * t / 255;
            g.fill(x + 9, y + 19 + i, x + 89, y + 20 + i, 0xFF000000 | (r << 16) | (gg << 8) | bb);
        }
        g.fill(x + 9, y + 60, x + 89, y + 65, 0x66150E2A);
        g.fill(x + 9, y + 60, x + 89, y + 61, 0x55B38CFF);
        for (int i = 0; i < 9; i++) {
            int sx = x + 12 + (i * 37) % 74, sy = y + 21 + (i * 23) % 30;
            g.fill(sx, sy, sx + 1, sy + 1, i % 2 == 0 ? 0xAAE2B8FF : 0x66FFFFFF);
        }

        // moldura do armazenamento do companheiro
        g.fill(x + 101, y + 16, x + 161, y + 76, 0xFF3B2A63);
        g.fill(x + 102, y + 17, x + 160, y + 75, 0xFF5E4098);
        g.fill(x + 103, y + 18, x + 159, y + 74, PANEL);

        // slots do companheiro (3x3): os bloqueados ficam escuros com cadeado
        int unlocked = menu.unlockedSlots();
        for (int i = 0; i < 9; i++) {
            int sx = x + 104 + (i % 3) * 18, sy = y + 18 + (i / 3) * 18;
            slot(g, sx - 1, sy - 1);
            if (i >= unlocked) {
                g.fill(sx, sy, sx + 16, sy + 16, 0xE0303030);
                lock(g, sx + 5, sy + 4);
            }
        }
        // inventário do jogador (3x9) e hotbar (1x9)
        for (int r = 0; r < 3; r++) for (int c = 0; c < 9; c++) slot(g, x + 7 + c * 18, y + 83 + r * 18);
        for (int c = 0; c < 9; c++) slot(g, x + 7 + c * 18, y + 141);
    }

    /** Slot vanilla 18x18: sombra em cima/esquerda, luz embaixo/direita. */
    private static void slot(GuiGraphicsExtractor g, int x, int y) {
        g.fill(x, y, x + 18, y + 18, WHITE);
        g.fill(x, y, x + 17, y + 17, SLOT_DARK);
        g.fill(x + 1, y + 1, x + 17, y + 17, SLOT_BG);
    }

    private static void box(GuiGraphicsExtractor g, int x, int y, int w, int h) {
        g.fill(x, y, x + w, y + h, WHITE);
        g.fill(x, y, x + w - 1, y + h - 1, SLOT_DARK);
        g.fill(x + 1, y + 1, x + w - 1, y + h - 1, 0xFF4A4457);
    }

    private static void lock(GuiGraphicsExtractor g, int x, int y) {
        g.fill(x + 1, y, x + 5, y + 1, 0xFF9A96A2);
        g.fill(x, y + 1, x + 1, y + 4, 0xFF9A96A2);
        g.fill(x + 5, y + 1, x + 6, y + 4, 0xFF9A96A2);
        g.fill(x, y + 4, x + 6, y + 9, 0xFFB9B5BE);
        g.fill(x + 2, y + 5, x + 4, y + 7, 0xFF4A4650);
    }

    @Override
    public void extractRenderState(GuiGraphicsExtractor g, int mouseX, int mouseY, float partialTick) {
        super.extractRenderState(g, mouseX, mouseY, partialTick);
        int x = (this.width - this.imageWidth) / 2;
        int y = (this.height - this.imageHeight) / 2;

        AmethystGuardianEntity pet = findGuardianPreview();
        if (pet != null) {
            float t = animationTime(partialTick);
            InventoryScreen.extractEntityInInventoryFollowsMouse(
                    g, x + 9, y + 19, x + 89, y + 65, 30, 0.0F,
                    x + 49 + (float) Math.sin(t * 0.055F) * 20.0F, y + 36 + (float) Math.cos(t * 0.041F) * 4.0F, pet);
        }
        g.text(this.font, "Mochila do Guardião", x + 8, y + 5, 0xFFF1E4FF, true);
        int lvl = menu.guardian() == null ? menu.guardianLevel() : menu.guardian().getGuardianLevel();
        // etiquetas dentro da prévia
        g.fill(x + 10, y + 52, x + 40, y + 63, 0xAA150E2A);
        g.text(this.font, "Nv. " + lvl, x + 13, y + 54, 0xFFE2B8FF, false);
        String slots = menu.unlockedSlots() + "/9";
        int sw = this.font.width(slots);
        g.fill(x + 87 - sw - 6, y + 52, x + 88, y + 63, 0xAA150E2A);
        g.text(this.font, slots, x + 87 - sw - 3, y + 54, 0xFFFFFFFF, false);
    }

    /** Usa o tempo do mundo: AbstractContainerScreen.tick() é final na 26.3. */
    private static float animationTime(float partialTick) {
        Minecraft client = Minecraft.getInstance();
        return client.level == null ? partialTick : (float) client.level.getGameTime() + partialTick;
    }

    @Override
    public boolean isPauseScreen() { return false; }

    private AmethystGuardianEntity findGuardianPreview() {
        Minecraft client = Minecraft.getInstance();
        if (client.level == null || client.player == null) return null;
        if (menu.guardian() != null && menu.guardian().isAlive()) return menu.guardian();
        return client.level.getEntitiesOfClass(
                AmethystGuardianEntity.class,
                client.player.getBoundingBox().inflate(8.0D),
                entity -> entity.isAlive() && entity.isOwnedBy(client.player)
        ).stream().min((a, b) -> Double.compare(a.distanceToSqr(client.player), b.distanceToSqr(client.player))).orElse(null);
    }
}
