package br.com.amethystguardian.client;

/**
 * Posição da caixa de slots de acessório. Calculada a partir do painel do inventário (176x166) e das opções:
 * âncora (direita, esquerda, acima, abaixo ou livre), orientação e deslocamento X/Y. Sempre fica dentro da tela.
 * Serve tanto para o inventário real quanto para a prévia da tela de configuração.
 */
public final class AccessorySlotLayout {
    private AccessorySlotLayout() {}

    public static final int COUNT = 3, STEP = 20, PANEL_W = 176, PANEL_H = 166;
    public static final String[] ANCHOR_NAMES = {
            "À direita do inventário", "À esquerda do inventário", "Acima do inventário",
            "Abaixo do inventário", "Livre (canto da tela)"};

    public static int stripW(boolean vertical) { return vertical ? STEP : STEP * COUNT; }
    public static int stripH(boolean vertical) { return vertical ? STEP * COUNT : STEP; }

    /** Acima/abaixo do inventário sempre ficam na horizontal (na vertical não cabem sem cobrir o painel). */
    public static boolean verticalAllowed(int anchor) { return anchor != 2 && anchor != 3; }

    public static boolean effectiveVertical() {
        return GuardianClientOptions.slotVertical() && verticalAllowed(GuardianClientOptions.slotAnchor());
    }

    /** Canto superior esquerdo da caixa de slots. */
    public static int[] origin(int left, int top, int screenW, int screenH,
                               int anchor, boolean vertical, int offX, int offY) {
        int w = stripW(vertical), h = stripH(vertical);
        int x, y;
        switch (anchor) {
            case 1 -> { x = left - w - 4; y = top + 6; }
            case 2 -> { x = left + PANEL_W - w - 6; y = top - h - 4; }
            case 3 -> { x = left + 28; y = top + PANEL_H + 2; }   // ao lado do botão da mochila do Guardião
            case 4 -> { x = 2; y = 2; }
            default -> { x = left + PANEL_W + 4; y = top + 6; }
        }
        x += offX;
        y += offY;
        x = Math.max(0, Math.min(screenW - w, x));
        y = Math.max(0, Math.min(screenH - h, y));
        return new int[]{x, y};
    }

    public static int[] slot(int[] origin, boolean vertical, int index) {
        return vertical ? new int[]{origin[0], origin[1] + index * STEP} : new int[]{origin[0] + index * STEP, origin[1]};
    }

    /** Posição de um slot usando as opções salvas. */
    public static int[] current(int left, int top, int screenW, int screenH, int index) {
        boolean v = effectiveVertical();
        int[] o = origin(left, top, screenW, screenH, GuardianClientOptions.slotAnchor(), v,
                GuardianClientOptions.slotOffsetX(), GuardianClientOptions.slotOffsetY());
        return slot(o, v, index);
    }
}
