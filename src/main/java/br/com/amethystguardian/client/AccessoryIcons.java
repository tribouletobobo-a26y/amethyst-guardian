package br.com.amethystguardian.client;

import net.minecraft.client.gui.GuiGraphicsExtractor;

/** Ícones 16x16 dos acessórios (anel, bracelete, amuleto) para os slots; pixels ARGB gerados das texturas dos itens. */
public final class AccessoryIcons {
    public static final int SIZE = 16;
    private static final String[] DATA = {
        "0,0,0,0,0,0,0,ff3b1753,ff3b1655,ff251535,0,0,0,0,0,0,0,0,0,0,0,0,ff3d1b58,ffc15ed6,fff4a7fb,ffa646c8,ff582774,0,0,0,0,0,0,0,0,0,0,ff634778,ffe7a7ee,fff293fc,fffed3fe,ffd667fb,ffb94ee9,ff847687,ff72667c,0,0,0,0,0,0,0,0,ff6f3f81,ffd753f8,ffe95efd,ffe77cfd,ffb230f7,ffbc37f8,ffe792ee,fff2dcd8,ff7c707c,0,0,0,0,0,0,ff251535,ff9f7b97,ff9521db,ffbf3afb,ffd871fd,ffd070fd,ffb33ef3,ff9c45ca,ffbda3a8,ffcfbbbc,ff7a707a,0,0,0,0,ff867c7f,fff3e2dd,ffbd9ea8,ffab77ad,ffaf34e9,ff7c0ada,ff9e1dec,ff8715d9,ff804d8e,ff9a7c89,ffb19898,ff614f57,0,0,0,ff7b6d71,ffecdcd0,fff7e5d7,ffecd9d1,ffd1b6b3,ffa471a4,ff8a18d1,ffb229f2,ff993fbf,ff251535,ff190e23,ff533f50,ff5b4757,0,0,0,ffa99797,ffac9091,ffe9d8d0,ffc8aea7,ff957677,ff725465,ff4b1d66,ff77418c,0,ff513b57,ff765675,ff251535,ff432953,0,0,ff7d7379,ffe8d0c9,ffdec4bb,ffc5aea9,ff806665,ff57424e,0,0,0,0,ff856f82,ff997595,ff9b758e,ff5a4554,0,0,ff75626a,ffd1b7b5,ffd7c1bd,ff7a6063,ff57424e,0,0,0,0,ff725c70,ffcdaeb9,ffa686a0,ffa78595,ff574256,0,0,ff482d58,ff966a9d,ffbca4a3,ff5a464f,0,0,0,ff251535,ff72616d,ffc1a5b0,ffa9869b,ffccb2ba,ff745c6d,0,0,0,ff6e5b67,ff9d6ea2,ff58395f,ff251535,0,ff746774,ff837578,fff0ddd6,ffdcc6c7,ffc3a8b0,ffbd9faa,ff785f6f,0,0,0,0,ff6e5b68,ffc09ea7,ffaa8899,ff806972,ff998488,ffd6baba,fff3e3da,fff5e2d8,ffe0c9c7,ffbaa1a5,ff967883,ff523d51,0,0,0,0,0,ff675160,ffc3a8ac,ff947687,ffa28290,ffc7acaf,ffe2cfcd,ffd3bdb7,ff9c7e85,ff55414e,ff251535,0,0,0,0,0,0,0,ff251535,ff735969,ff88697a,ff8e707f,ff755d6b,ff68565b,ff251535,0,0,0,0,0,0,0,0,0,0,0,ff4b364d,ff513b4e,0,0,0,0,0,0,0,0,0", // amethyst_ring
        "0,0,0,0,0,0,0,0,0,ff251535,0,0,0,0,0,0,0,0,0,0,ff817a83,ff858189,0,0,ff251535,ffdfd4de,ffb3adb3,ff251535,0,0,0,0,0,ff251535,ff78717c,ff817373,ffd9c3be,ffb69495,ff3b313f,ff797178,ff796d77,ffbd9e9e,ffb79698,ffc5aeb7,ff847b82,ffbfb9bd,ff6e5e6c,0,ff736773,fff2e5da,ffcdbcba,ff9d818e,ff8c6986,ff8c6a86,ff896483,ffb19390,ff97778e,ffa8868f,ff805987,ff745770,ffaa8795,ffbd9da0,ff6b5961,0,ff73676e,ffbfa49c,ff886b7a,ff513d51,ff534150,ff927583,ff190e23,ff251535,ff251535,ff4f3554,ff4c3354,ff190e23,ff9f798e,ffab8b9c,fff4ebeb,ff7c737f,ff7a7079,fff2e8e3,ff4a4048,ff776e7e,ff190e23,ff251535,0,0,0,0,0,ff7f7783,ffe4d9d6,ffe5d2cb,ffe7d1c8,ff756365,ff79717e,ffe4d0c6,fff5e4d8,fff4dfcc,fff8ebe0,ff725e66,0,0,0,ff251535,0,ff6e5c5f,ffcbb1a9,ffd7beb8,ffccafad,ff755a6a,ff664e7b,ffc18cc5,ffe8d0c7,ffd0bcae,ffbd9f93,ff895e84,ff251535,ff251535,ff856a8a,fff1d0f6,ff6f5473,ffb85fd0,ff844d8e,ff906c7d,ffb669be,ff784e7d,ff7d498b,ffc459ee,ffd099c5,ff988282,ff5c227b,ffbb48ec,ffe694f8,ffdc77f4,fff69afc,ffec88fd,ffd07bdf,ff9140bc,ff4b176e,ff571a79,ffa842dd,ff251535,0,ff9746b2,ffad2bec,ff551c80,ff3a125a,ff9530d9,ffa63fe0,ffa13cdd,fff48ffd,ffd957fb,ffcf66ea,ff551b82,ff7f21bc,ff8e26c9,ffd55ff4,ff251535,0,ff251535,ffdc61f6,ff8038a9,ff6c239e,ffa936e0,ff8b2bc7,ff7524b3,ffe069fd,ffe879fe,ffb63deb,ff8926c4,ff7826a9,ff8337ad,ff743b87,0,0,0,ffaf65bd,ff824599,ff431961,ffa241c2,ffa838dc,ff7719bb,ff9010e8,ffb12aef,ff831ccc,ff4c1a6a,0,0,0,0,0,0,0,0,0,0,ff251535,ff190e23,ffbb30f5,ffc643fc,ff8e2bb9,0,0,0,0,0,0,0,0,0,0,0,0,0,ff723287,ffe283f8,ff251535,0,0,0,0,0,0,0,0,0,0,0,0,0,0,ff60476e,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0", // amethyst_bracelet
        "0,0,0,ff787282,ff77707f,ff734b83,0,0,0,ff74607f,ff714e81,ff6f5a7a,ff7f7784,0,0,0,0,0,ff74626b,ffd9c7bf,ff7e5b7d,ff4e1870,ff973fb6,ff603173,ff251535,ff9a43b9,ff511a6f,ff4f3257,ffdecbc6,ff735e67,0,0,0,0,ff726268,ff937c79,ff251535,0,ff251535,ff74269b,ff752599,ff251535,0,0,ff957775,ff746267,0,0,0,0,ffb3a49f,ff584752,0,0,0,0,0,0,0,0,ff6f5e64,ffb6a9a4,0,0,0,0,ffad9992,ff746164,0,0,0,0,0,0,0,ff251535,ffd4c2b3,ff726160,0,0,0,0,ff251535,ffa08d8e,ff7a6b73,0,0,0,0,0,0,ff81767a,ff887171,0,0,0,0,0,0,ff765768,ff765a6e,ff251535,0,0,0,0,ff66427a,ffd5a3c3,ff251535,0,0,0,0,0,0,ff683e78,ffab46d2,ffedded7,ff251535,ff7e7483,0,ff7c7071,ffce98c0,ff60277a,0,0,0,0,0,0,0,0,ff251535,ffa08988,ffa9969c,fff8e5dd,ffb7a0a1,ffc9b4ab,ff624d56,0,0,0,0,0,0,0,0,0,0,0,ff9b7993,ffe683f2,ffbf69c5,ff190e23,0,0,0,0,0,0,0,0,0,0,0,0,ff9134be,ffc057ef,ff911cd2,ff621d84,0,0,0,0,0,0,0,0,0,0,0,ffc099c3,ffe170fc,fffcb7fe,ffc337f5,fff177fc,ff7e6787,0,0,0,0,0,0,0,0,0,0,ff823c8c,ff9e17e6,ffcb42f8,ffa11fe5,ffb52eef,ff723684,0,0,0,0,0,0,0,0,0,0,0,ff6010a3,ffae25f0,ff7f0ec6,ff491173,0,0,0,0,0,0,0,0,0,0,0,0,ff251535,ffe366fb,ff9e35c3,0,0,0,0,0,0,0,0,0,0,0,0,0,0,ff7e6084,0,0,0,0,0,0,0,0", // amethyst_amulet
    };
    private static final int[][] PIXELS = new int[DATA.length][];

    static {
        for (int i = 0; i < DATA.length; i++) {
            String[] parts = DATA[i].split(",");
            PIXELS[i] = new int[parts.length];
            for (int k = 0; k < parts.length; k++) PIXELS[i][k] = (int) Long.parseLong(parts[k], 16);
        }
    }

    private AccessoryIcons() {}

    /**
     * Desenha o ícone do slot. ghost = slot vazio: silhueta translúcida mostrando qual item o slot aceita.
     */
    public static void draw(GuiGraphicsExtractor g, int icon, int x, int y, boolean ghost) {
        if (icon < 0 || icon >= PIXELS.length) return;
        int[] px = PIXELS[icon];
        for (int row = 0; row < SIZE; row++) {
            int col = 0;
            while (col < SIZE) {
                int c = px[row * SIZE + col];
                if (c == 0) { col++; continue; }
                int end = col + 1;
                while (end < SIZE && px[row * SIZE + end] == c) end++;
                if (ghost) c = 0x50202020;
                g.fill(x + col, y + row, x + end, y + row + 1, c);
                col = end;
            }
        }
    }
}
