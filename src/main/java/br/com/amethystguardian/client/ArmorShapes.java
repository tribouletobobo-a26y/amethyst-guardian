package br.com.amethystguardian.client;

import java.util.ArrayList;
import java.util.List;

/**
 * Geometria 3D das armaduras de ametista (sem dependência do Minecraft).
 * Cada peça é uma lista de cubos (em pixels, no espaço local da parte do corpo do modelo de jogador)
 * com rotação opcional; as armaduras ganham ombreiras, chifres, capas, saias e cristais que saem do corpo,
 * fugindo do visual "chapado" da armadura padrão.
 */
public final class ArmorShapes {
    private ArmorShapes() {}

    public static final int HEAD = 0, BODY = 1, RARM = 2, LARM = 3, RLEG = 4, LLEG = 5;
    public static final int SLOT_HEAD = 0, SLOT_CHEST = 1, SLOT_LEGS = 2, SLOT_FEET = 3;

    public static final class Cube {
        public int part;
        public float x, y, z, w, h, d, rx, ry, rz;
        public float px, py, pz;
        public boolean hasPivot, glow, mirror;
        public float sway;
        public int color;

        Cube(int part, float x, float y, float z, float w, float h, float d, int color) {
            this.part = part; this.x = x; this.y = y; this.z = z; this.w = w; this.h = h; this.d = d; this.color = color;
        }
        Cube rot(float rx, float ry, float rz) { this.rx = rx; this.ry = ry; this.rz = rz; return this; }
        Cube at(float px, float py, float pz) { this.px = px; this.py = py; this.pz = pz; this.hasPivot = true; return this; }
        Cube glow() { this.glow = true; return this; }
        Cube sway(float f) { this.sway = f; return this; }
        Cube both() { this.mirror = true; return this; }

        Cube mirrored() {
            int p = part == RARM ? LARM : part == LARM ? RARM : part == RLEG ? LLEG : part == LLEG ? RLEG : part;
            Cube c = new Cube(p, -x - w, y, z, w, h, d, color);
            c.rx = rx; c.ry = -ry; c.rz = -rz;
            c.px = -px; c.py = py; c.pz = pz; c.hasPivot = hasPivot;
            c.glow = glow; c.sway = sway;
            return c;
        }
    }

    public static final class Quad {
        public final float[] v = new float[12];
        public float nx, ny, nz, shade;
        public int color;
        public boolean glow;
    }

    // ---------------------------------------------------------------- paletas
    // Ametista
    private static final int A_D = 0x4A2C85, A_M = 0x8E4DDB, A_L = 0xC08CFF, A_G = 0xE2B8FF, A_K = 0x2B2040;
    // Prismática
    private static final int P_PK = 0xF08FDC, P_CY = 0x86EAF7, P_WH = 0xFFF3FC, P_GO = 0xFFD56E;
    // Abissal
    private static final int B_BK = 0x1C1228, B_VI = 0x55308A, B_GL = 0xC060FF, B_HT = 0x30204A, B_SV = 0x9692AA, B_DK = 0x120B1C;
    // Regalia (manto negro, ouro e aglomerados de cristal)
    private static final int R_K = 0x17121D, R_D = 0x2B2433, R_GD = 0xB8741F, R_G = 0xF0B43C, R_GL = 0xFFE08A,
            R_PD = 0x6A44B0, R_PM = 0xA77BEA, R_PL = 0xD4B8FF, R_PW = 0xF6EEFF, R_C = 0x6B3AA8, R_CD = 0x45246E;

    /** Quantidade de conjuntos com geometria 3D (0 ametista, 1 prismática, 2 abissal, 3 regalia). */
    public static final int SET_COUNT = 4;

    private static final List<Cube>[][] CACHE = newCache();

    @SuppressWarnings("unchecked")
    private static List<Cube>[][] newCache() { return new List[SET_COUNT][4]; }

    public static synchronized List<Cube> cubes(int set, int slot) {
        if (CACHE[set][slot] == null) {
            List<Cube> raw = build(set, slot);
            List<Cube> out = new ArrayList<>();
            for (Cube c : raw) {
                out.add(c);
                if (c.mirror) out.add(c.mirrored());
            }
            CACHE[set][slot] = out;
        }
        return CACHE[set][slot];
    }

    private static Cube cube(List<Cube> l, int part, float x, float y, float z, float w, float h, float d, int color) {
        Cube c = new Cube(part, x, y, z, w, h, d, color);
        l.add(c);
        return c;
    }

    private static List<Cube> build(int set, int slot) {
        List<Cube> l = new ArrayList<>();
        switch (set) {
            case 0 -> amethyst(l, slot);
            case 1 -> prismatic(l, slot);
            case 3 -> regalia(l, slot);
            default -> abyssal(l, slot);
        }
        return l;
    }

    // ================================================================= AMETISTA (samurai cristalino)
    private static void amethyst(List<Cube> l, int slot) {
        switch (slot) {
            case SLOT_HEAD -> {
                cube(l, HEAD, -1.5F, -14, -1, 3, 7, 2, A_L).rot(-8, 0, 0);
                cube(l, HEAD, -1, -12, 1.5F, 2, 6, 2, A_M).rot(-25, 0, 0);
                cube(l, HEAD, -5.8F, -12, -1, 1.8F, 7, 1.8F, A_L).rot(0, 0, -22).both();
                cube(l, HEAD, -4.7F, -9.2F, -4.7F, 9.4F, 1.2F, 9.4F, A_K);
                cube(l, HEAD, -0.6F, -11F, -5F, 1.2F, 3F, 1.2F, A_G).rot(-20, 0, 0).glow();
                cube(l, HEAD, -3.2F, -10.6F, -4.9F, 1.1F, 2.4F, 1.1F, A_L).rot(-15, 0, -15).both();
                cube(l, HEAD, -2.6F, -9F, 4F, 1.4F, 6, 1.4F, A_M).rot(-30, 0, 12).both();
                cube(l, HEAD, -5.4F, -8.2F, 2.2F, 1.2F, 3, 1.2F, A_L).rot(0, 0, -30).both();
                cube(l, HEAD, -5.2F, -5, -3, 1.4F, 3.4F, 3, A_M).both();
                cube(l, HEAD, -0.8F, -8, 4, 1.6F, 8, 1.6F, A_D).rot(-35, 0, 0);
            }
            case SLOT_CHEST -> {
                cube(l, BODY, -2, 3, -3.4F, 4, 4, 1.2F, A_G).rot(0, 0, 45).glow();
                cube(l, BODY, -4.7F, 0.6F, -2.9F, 4.5F, 3.2F, 1.2F, A_M).both();
                cube(l, BODY, -4.5F, 6, -2.7F, 9, 1.2F, 0.8F, A_D);
                cube(l, BODY, -4.1F, 8.2F, -2.7F, 8.2F, 1.2F, 0.8F, A_D);
                cube(l, BODY, -1, 0, 2.3F, 2, 9, 2, A_L).rot(-12, 0, 0);
                cube(l, BODY, -3.8F, 1, 2.3F, 1.6F, 6, 1.6F, A_M).rot(-12, 0, -15).both();
                cube(l, RARM, -4.8F, -3.6F, -3.7F, 5.8F, 2, 7.4F, A_M).rot(0, 0, -12).both();
                cube(l, RARM, -5.4F, -1.6F, -4, 6.4F, 2, 8, A_D).rot(0, 0, -12).both();
                cube(l, RARM, -6, 0.4F, -4.2F, 7, 2, 8.4F, A_M).rot(0, 0, -12).both();
                cube(l, RARM, -4.4F, -9, -1, 2, 7, 2, A_L).rot(0, 0, -20).both();
                cube(l, RARM, -3.9F, 3.5F, 1.5F, 1.4F, 1.4F, 3.6F, A_L).both();
                cube(l, RARM, -3.6F, 5, -2.6F, 4.7F, 4, 5.2F, A_K).both();
                cube(l, RARM, -2.8F, 9.4F, -2.7F, 3.8F, 1.6F, 5.4F, A_M).both();
                cube(l, RARM, -3.2F, 9.9F, -3.4F, 1, 1, 2, A_L).both();
                cube(l, RARM, -6.4F, -2.6F, -0.8F, 1.2F, 1.4F, 1.6F, A_G).glow().both();
                cube(l, BODY, -3.2F, -3, -2.6F, 1.4F, 3.4F, 1.4F, A_L).rot(0, 0, -10).both();
                cube(l, BODY, -3.2F, -3, 1.2F, 1.4F, 3.4F, 1.4F, A_M).rot(0, 0, -10).both();
                cube(l, BODY, -4.2F, 10, -2.4F, 8.4F, 2, 4.8F, A_D);
            }
            case SLOT_LEGS -> {
                cube(l, BODY, -3.4F, 10.5F, -3, 6.8F, 6, 1, A_D).rot(-8, 0, 0).at(0, 10.5F, -2.5F);
                cube(l, BODY, -3.4F, 10.5F, 2, 6.8F, 5, 1, A_D).rot(8, 0, 0).at(0, 10.5F, 2.5F);
                cube(l, BODY, -5.5F, 9.6F, -2.2F, 1.4F, 6, 4.4F, A_M).rot(0, 0, 8).at(-4.8F, 9.6F, 0).both();
                cube(l, BODY, -4.6F, 9.4F, -2.6F, 9.2F, 1.4F, 5.2F, A_K);
                cube(l, BODY, -1.2F, 9.4F, -3.2F, 2.4F, 1.6F, 1, A_G).glow();
                cube(l, RLEG, -2.6F, 1, -2.6F, 5.2F, 3.5F, 5.2F, A_M).both();
                cube(l, RLEG, -2.5F, 6.4F, -2.6F, 5, 1, 5.2F, A_D).both();
                cube(l, RLEG, -1, 4.6F, -3.8F, 2, 2, 2.6F, A_G).rot(45, 0, 0).glow().both();
                cube(l, RLEG, -3.1F, 0.8F, -1.5F, 1.2F, 4, 3, A_L).rot(0, 0, 8).both();
                cube(l, RLEG, -2.4F, 8F, -2.6F, 4.8F, 1, 5.2F, A_K).both();
                cube(l, RLEG, -0.7F, 7.2F, -3.3F, 1.4F, 3, 0.8F, A_L).both();
            }
            default -> {
                cube(l, RLEG, -2.7F, 8.2F, -2.7F, 5.4F, 1.2F, 5.4F, A_D).both();
                cube(l, RLEG, -0.9F, 9.5F, -5.6F, 1.8F, 1.6F, 3.4F, A_L).rot(-15, 0, 0).both();
                cube(l, RLEG, -4, 7, -0.8F, 1.4F, 4, 1.6F, A_M).rot(0, 0, -20).both();
                cube(l, RLEG, -0.8F, 9.5F, 2.6F, 1.6F, 1.6F, 2.6F, A_M).both();
                cube(l, RLEG, -2.9F, 10F, -2.9F, 5.8F, 2, 5.8F, A_D).both();
                cube(l, RLEG, -3.3F, 9F, -3.3F, 1, 1, 1, A_G).glow().both();
            }
        }
    }

    // ================================================================= PRISMÁTICA (leques e asas)
    private static void prismatic(List<Cube> l, int slot) {
        switch (slot) {
            case SLOT_HEAD -> {
                cube(l, HEAD, -1.3F, -10.6F, -5, 2.6F, 2.6F, 1, P_CY).rot(0, 0, 45).glow();
                cube(l, HEAD, -4.2F, -9.4F, -4.9F, 1.2F, 1.2F, 0.8F, P_WH).both();
                cube(l, HEAD, -2.6F, -9.9F, -4.9F, 1.2F, 1.2F, 0.8F, P_PK).both();
                cube(l, HEAD, -6.2F, -12F, -1F, 1.2F, 5, 1.2F, P_CY).rot(0, 0, -25).both();
                cube(l, HEAD, -8.5F, -7.5F, -0.8F, 4.2F, 1.2F, 1.6F, P_GO).rot(0, 0, 28).both();
                cube(l, HEAD, -8, -5.5F, -0.8F, 3.2F, 1, 1.4F, P_PK).rot(0, 0, 14).both();
                cube(l, HEAD, -0.7F, -12.5F, -1, 1.4F, 5, 1.4F, P_GO).rot(-10, 0, 0);
                for (int i = -1; i <= 1; i++) {
                    cube(l, HEAD, -0.9F, -15, 3.2F, 1.8F, 9, 0.8F, i == 0 ? P_CY : P_PK).rot(-20, 0, i * 25).at(0, -6, 3.6F);
                }
                cube(l, HEAD, -4.7F, -8.9F, -4.7F, 9.4F, 1.2F, 9.4F, P_GO);
            }
            case SLOT_CHEST -> {
                cube(l, BODY, -1.4F, 3.2F, -3.3F, 2.8F, 2.8F, 1, P_CY).rot(0, 0, 45).glow();
                cube(l, BODY, -4, 0.9F, -2.9F, 3.2F, 6.5F, 1, P_WH).rot(0, 0, 12).both();
                cube(l, BODY, -4.3F, 0.3F, -3, 8.6F, 0.9F, 1, P_GO);
                for (int i = -2; i <= 2; i++) {
                    cube(l, BODY, -0.9F, -9, 2.6F, 1.8F, 13, 0.8F, (i & 1) == 0 ? P_CY : P_PK).rot(-10, 0, i * 24).at(0, 5, 3);
                }
                cube(l, RARM, -4.9F, -3.2F, -3.5F, 5.8F, 2.4F, 7, P_WH).rot(0, 0, -8).both();
                cube(l, RARM, -8.5F, -8, -0.6F, 3.4F, 9, 1.2F, P_GO).rot(0, 0, -38).both();
                cube(l, RARM, -6.4F, -6, -3, 2.2F, 6, 1, P_PK).rot(0, 0, -22).both();
                cube(l, RARM, -3.6F, 4.2F, -2.7F, 4.8F, 0.9F, 5.4F, P_GO).both();
                cube(l, RARM, -3.5F, 5.1F, -2.6F, 4.6F, 4, 5.2F, P_WH).both();
                cube(l, RARM, -2.8F, 9.4F, -2.7F, 3.8F, 1.4F, 5.4F, P_PK).both();
                cube(l, RARM, -5.8F, -3.2F, -0.8F, 1.4F, 1.4F, 1.6F, P_CY).glow().both();
                cube(l, RARM, -8.2F, 1F, -0.6F, 2.6F, 6, 1F, P_PK).rot(0, 0, -30).both();
                cube(l, BODY, -4.4F, 6F, -2.8F, 8.8F, 0.8F, 1F, P_GO);
                cube(l, BODY, -4.2F, 8F, -2.7F, 8.4F, 1.6F, 0.8F, P_WH);
                cube(l, BODY, -3.4F, -3F, -2.8F, 1.6F, 3, 1.4F, P_WH).rot(0, 0, -12).both();
            }
            case SLOT_LEGS -> {
                cube(l, BODY, -4.6F, 9.4F, -2.6F, 9.2F, 1.3F, 5.2F, P_GO);
                for (int i = -1; i <= 1; i++) {
                    int col = (i & 1) == 0 ? P_PK : P_WH;
                    float cx = i * 3.2F;
                    cube(l, BODY, cx - 1.6F, 10.6F, -3, 3.2F, 7, 0.8F, col).rot(-22, 0, 0).at(cx, 10.6F, -2.6F);
                    cube(l, BODY, cx - 1.6F, 10.6F, 2.2F, 3.2F, 7, 0.8F, col).rot(22, 0, 0).at(cx, 10.6F, 2.6F);
                }
                cube(l, BODY, -5.6F, 10.4F, -1.6F, 0.8F, 7, 3.2F, P_PK).rot(0, 0, 22).at(-5.2F, 10.4F, 0).both();
                cube(l, RLEG, -2.5F, 1, -2.5F, 5, 3, 5, P_WH).both();
                cube(l, RLEG, -2.6F, 4, -2.6F, 5.2F, 0.7F, 5.2F, P_GO).both();
                cube(l, RLEG, -0.9F, 4.8F, -3.5F, 1.8F, 1.8F, 1, P_CY).rot(0, 0, 45).glow().both();
                cube(l, RLEG, -3.1F, 1F, -1.6F, 1.2F, 4, 3.2F, P_PK).rot(0, 0, 10).both();
                cube(l, RLEG, -2.5F, 6.8F, -2.6F, 5, 0.9F, 5.2F, P_GO).both();
                cube(l, RLEG, -2.5F, 7.7F, -2.6F, 5, 1.6F, 5.2F, P_WH).both();
            }
            default -> {
                cube(l, RLEG, -2.7F, 8, -2.7F, 5.4F, 1.4F, 5.4F, P_GO).both();
                cube(l, RLEG, -5.6F, 6.5F, -0.6F, 3.6F, 1, 1.4F, P_WH).rot(0, 0, 20).both();
                cube(l, RLEG, -5.2F, 8, -0.6F, 3, 0.9F, 1.2F, P_PK).rot(0, 0, 8).both();
                cube(l, RLEG, -1, 9.8F, -5, 2, 1.4F, 2.8F, P_PK).rot(-12, 0, 0).both();
                cube(l, RLEG, -2.9F, 9.6F, -2.9F, 5.8F, 2.4F, 5.8F, P_WH).both();
                cube(l, RLEG, -5.4F, 4.6F, -0.6F, 3F, 0.9F, 1.2F, P_PK).rot(0, 0, 26).both();
                cube(l, RLEG, -1.2F, 7.4F, -3.2F, 2.4F, 2.4F, 0.8F, P_CY).rot(0, 0, 45).glow().both();
            }
        }
    }

    // ================================================================= ABISSAL (mago sombrio com capa)
    private static void abyssal(List<Cube> l, int slot) {
        switch (slot) {
            case SLOT_HEAD -> {
                cube(l, HEAD, -8.5F, -8.6F, -8.5F, 17, 1, 17, B_HT);
                cube(l, HEAD, -4.7F, -12.6F, -4.7F, 9.4F, 4, 9.4F, B_HT);
                cube(l, HEAD, -3.3F, -16.6F, -3.3F, 6.6F, 4, 6.6F, B_HT);
                cube(l, HEAD, -1.8F, -20.6F, -1.8F, 3.6F, 4, 3.6F, B_HT).rot(-18, 0, 0).at(0, -16.6F, 0);
                cube(l, HEAD, -5, -10.4F, -5, 10, 1.3F, 10, B_SV);
                cube(l, HEAD, -1.2F, -10.6F, -5.7F, 2.4F, 2.4F, 1, B_GL).rot(0, 0, 45).glow();
                cube(l, HEAD, -2F, -10.4F, -5.6F, 4F, 1.8F, 0.6F, B_SV);
                cube(l, HEAD, -9F, -8.1F, -9F, 18, 0.5F, 18, B_VI);
                cube(l, HEAD, -7.8F, -7.6F, -7.8F, 1.2F, 3.4F, 1.2F, B_GL).glow().both();
                cube(l, HEAD, -7.8F, -7.6F, 6.6F, 1.2F, 3.4F, 1.2F, B_GL).glow().both();
                cube(l, HEAD, -4.8F, -4F, 4.4F, 9.6F, 4F, 0.8F, B_DK);
            }
            case SLOT_CHEST -> {
                cube(l, BODY, -5.2F, -1.8F, -3.6F, 10.4F, 2.4F, 7.2F, B_DK);
                cube(l, BODY, -5.3F, -1.9F, -3.7F, 10.6F, 0.7F, 7.4F, B_SV);
                cube(l, BODY, -1.5F, 3, -3.2F, 3, 3, 1, B_GL).rot(0, 0, 45).glow();
                cube(l, BODY, -4.7F, 0.8F, -2.9F, 9.4F, 1.4F, 1, B_SV);
                cube(l, BODY, -4.5F, 6.8F, -2.7F, 9, 1.5F, 0.8F, B_VI);
                cube(l, BODY, -4.4F, 0.5F, 2.6F, 8.8F, 12, 0.9F, B_HT).rot(6, 0, 0).at(0, 0.5F, 2.6F).sway(1.0F);
                cube(l, BODY, -5, 11, 3.3F, 10, 10, 0.9F, B_DK).rot(10, 0, 0).at(0, 11, 3.3F).sway(1.6F);
                cube(l, RARM, -5.4F, -3.8F, -3.9F, 6.4F, 3.2F, 7.8F, B_SV).rot(0, 0, -10).both();
                cube(l, RARM, -6.2F, -1.6F, -4.3F, 7, 2.4F, 8.6F, B_VI).rot(0, 0, -10).both();
                cube(l, RARM, -4.6F, -8, -1, 1.8F, 5, 1.8F, B_SV).rot(0, 0, -18).both();
                cube(l, RARM, -5.9F, -1, -1.5F, 1, 10, 3.4F, B_HT).rot(0, 0, -6).at(-5.4F, -1, 0).both();
                cube(l, RARM, -3.6F, 4.2F, -2.7F, 4.8F, 0.8F, 5.4F, B_VI).both();
                cube(l, RARM, -3.5F, 5, -2.6F, 4.6F, 4.6F, 5.2F, B_SV).both();
                cube(l, RARM, -2.8F, 9.8F, -2.7F, 3.8F, 1.4F, 5.4F, B_VI).both();
                cube(l, RARM, -6.8F, -2.4F, -0.8F, 1.4F, 1.4F, 1.6F, B_GL).glow().both();
                cube(l, RARM, -3.4F, 6F, 2.2F, 1.2F, 1.2F, 3.2F, B_SV).both();
                cube(l, BODY, -4.6F, 3.8F, -2.8F, 9.2F, 0.8F, 0.8F, B_SV);
                cube(l, BODY, -5.2F, -2.4F, -3.6F, 1.4F, 1.4F, 1.2F, B_SV).both();
                cube(l, BODY, -0.8F, 5F, -2.9F, 1.6F, 1.6F, 0.8F, B_GL).glow();
            }
            case SLOT_LEGS -> {
                cube(l, BODY, -4.6F, 9.4F, -2.6F, 9.2F, 1.3F, 5.2F, B_SV);
                cube(l, BODY, -1.1F, 9.3F, -3.2F, 2.2F, 1.8F, 1, B_GL).glow();
                cube(l, BODY, -3.5F, 10.5F, -3.1F, 7, 10, 0.7F, B_DK).rot(-4, 0, 0).at(0, 10.5F, -2.7F).sway(-1.0F);
                cube(l, BODY, -3.5F, 10.5F, 2.4F, 7, 10, 0.7F, B_DK).rot(4, 0, 0).at(0, 10.5F, 2.7F).sway(1.0F);
                cube(l, RLEG, -2.5F, 1, -2.5F, 5, 3, 5, B_HT).both();
                cube(l, RLEG, -0.9F, 4.8F, -3.5F, 1.8F, 1.8F, 1, B_GL).rot(0, 0, 45).glow().both();
                cube(l, RLEG, -2.6F, 5.6F, -2.6F, 5.2F, 0.8F, 5.2F, B_SV).both();
                cube(l, RLEG, -2.4F, 6.6F, -2.5F, 4.8F, 3.4F, 5F, B_HT).both();
                cube(l, RLEG, -2.5F, 2.8F, -2.6F, 5F, 0.9F, 5.2F, B_SV).both();
                cube(l, BODY, -4.7F, 10.7F, -2.7F, 1F, 3, 5.4F, B_SV).both();
            }
            default -> {
                cube(l, RLEG, -2.8F, 7.8F, -2.8F, 5.6F, 1.6F, 5.6F, B_SV).both();
                cube(l, RLEG, -1, 10.2F, -5.2F, 2, 1.6F, 3, B_VI).rot(-12, 0, 0).both();
                cube(l, RLEG, -4, 8.6F, -0.8F, 1.4F, 1.4F, 2, B_SV).rot(0, 0, -15).both();
                cube(l, RLEG, -2.9F, 9.4F, -2.9F, 5.8F, 2.6F, 5.8F, B_HT).both();
                cube(l, RLEG, -0.8F, 8.4F, -3.2F, 1.6F, 1.6F, 0.7F, B_GL).rot(0, 0, 45).glow().both();
            }
        }
    }

    // ================================================================= REGALIA (manto negro, coroa e asas de cristal)
    /**
     * Cristal pontudo em 4 segmentos que afinam (raiz escura, corpo, parte clara e ponta brilhante).
     * Todos giram no mesmo pivô (a base), então o cristal se inclina inteiro.
     */
    private static void crystal(List<Cube> l, int part, float bx, float by, float bz, float len, float w,
                                float rx, float rz, boolean both) {
        float h0 = len * 0.16F, h1 = len * 0.38F, h2 = len * 0.28F, h3 = len * 0.18F;
        float w0 = w * 1.08F, w2 = w * 0.7F, w3 = w * 0.38F;
        float y = by;
        Cube[] cs = {
                cube(l, part, bx - w0 / 2, y - h0, bz - w0 / 2, w0, h0, w0, R_PD),
                cube(l, part, bx - w / 2, y - h0 - h1, bz - w / 2, w, h1, w, R_PM),
                cube(l, part, bx - w2 / 2, y - h0 - h1 - h2, bz - w2 / 2, w2, h2, w2, R_PL),
                cube(l, part, bx - w3 / 2, y - len, bz - w3 / 2, w3, h3, w3, R_PW).glow()
        };
        for (Cube c : cs) {
            c.rot(rx, 0, rz).at(bx, by, bz);
            if (both) c.both();
        }
    }

    /** Aro de 4 paredes finas (coroa, golas, braceletes) centrado em (cx, cz). */
    private static void band(List<Cube> l, int part, float cx, float y, float cz, float half, float h, float t, int color) {
        cube(l, part, cx - half, y, cz - half, half * 2, h, t, color);
        cube(l, part, cx - half, y, cz + half - t, half * 2, h, t, color);
        cube(l, part, cx - half, y, cz - half + t, t, h, half * 2 - t * 2, color);
        cube(l, part, cx + half - t, y, cz - half + t, t, h, half * 2 - t * 2, color);
    }

    private static void regalia(List<Cube> l, int slot) {
        switch (slot) {
            case SLOT_HEAD -> {
                // coroa dourada: aro duplo + medalhão de ametista na testa
                band(l, HEAD, 0, -10.0F, 0, 5.35F, 1.7F, 0.7F, R_G);
                band(l, HEAD, 0, -10.5F, 0, 5.55F, 0.55F, 0.5F, R_GL);
                band(l, HEAD, 0, -8.4F, 0, 5.45F, 0.45F, 0.5F, R_GD);
                cube(l, HEAD, -2.0F, -12.2F, -6.1F, 4.0F, 4.0F, 1.0F, R_G).rot(0, 0, 45);
                cube(l, HEAD, -1.3F, -11.5F, -6.5F, 2.6F, 2.6F, 0.8F, R_PL).rot(0, 0, 45).glow();
                cube(l, HEAD, -0.45F, -15.0F, -5.9F, 0.9F, 2.6F, 0.8F, R_GL);
                cube(l, HEAD, -0.35F, -8.6F, -6.0F, 0.7F, 1.4F, 0.7F, R_GL);
                // volutas douradas nas laterais do medalhão
                cube(l, HEAD, -4.6F, -11.4F, -5.9F, 2.4F, 0.8F, 0.7F, R_G).rot(0, 0, -20).both();
                cube(l, HEAD, -5.2F, -12.6F, -5.9F, 0.8F, 1.6F, 0.7F, R_GL).both();
                cube(l, HEAD, -3.4F, -12.0F, -5.95F, 0.9F, 1.8F, 0.7F, R_GL).rot(0, 0, 25).both();
                // pontas da coroa
                cube(l, HEAD, -0.5F, -11.6F, 4.8F, 1.0F, 1.8F, 0.8F, R_GL).both();
                cube(l, HEAD, -5.6F, -11.6F, -0.5F, 0.8F, 1.8F, 1.0F, R_GL).both();
                // leque de cristais saindo da coroa (mais altos atrás, abrindo para os lados)
                crystal(l, HEAD, 0.0F, -10.2F, 3.2F, 11.0F, 2.0F, -16, 0, false);
                crystal(l, HEAD, -2.4F, -10.2F, 3.4F, 9.5F, 1.8F, -14, -16, true);
                crystal(l, HEAD, -4.2F, -10.2F, 2.2F, 8.5F, 1.7F, -10, -30, true);
                crystal(l, HEAD, -4.9F, -10.0F, -0.2F, 7.0F, 1.5F, -4, -44, true);
                crystal(l, HEAD, -4.6F, -10.0F, -2.6F, 5.0F, 1.3F, 6, -52, true);
                crystal(l, HEAD, -1.2F, -10.2F, 1.0F, 8.0F, 1.4F, -6, -8, true);
                crystal(l, HEAD, -3.2F, -10.2F, -3.6F, 3.6F, 1.1F, 12, -24, true);
                // capuz: dobra traseira caindo sobre a nuca
                cube(l, HEAD, -4.8F, -7.0F, 4.6F, 9.6F, 7.2F, 0.9F, R_K).rot(8, 0, 0).at(0, -7.0F, 4.6F);
            }
            case SLOT_CHEST -> {
                // gola alta dourada emoldurando o capuz
                cube(l, BODY, -4.8F, -5.0F, 2.6F, 9.6F, 5.4F, 0.9F, R_G).rot(-14, 0, 0).at(0, 0.4F, 3.0F);
                cube(l, BODY, -4.4F, -5.6F, 2.5F, 8.8F, 0.7F, 0.9F, R_GL).rot(-14, 0, 0).at(0, 0.4F, 3.0F);
                cube(l, BODY, -5.9F, -3.6F, -2.6F, 0.9F, 4.2F, 5.8F, R_G).rot(0, 0, -12).at(-5.4F, 0.4F, 0).both();
                cube(l, BODY, -6.0F, -4.1F, -2.6F, 0.9F, 0.6F, 5.8F, R_GL).rot(0, 0, -12).at(-5.4F, 0.4F, 0).both();
                cube(l, BODY, -5.0F, -0.6F, -3.5F, 10.0F, 1.3F, 1.0F, R_G);
                // faixas em V descendo até o medalhão
                cube(l, BODY, -4.0F, 0.4F, -3.45F, 1.0F, 5.4F, 0.9F, R_GD).rot(0, 0, -30).at(-3.5F, 0.4F, -3.0F).both();
                // medalhão central
                cube(l, BODY, -2.1F, 2.6F, -3.9F, 4.2F, 4.2F, 1.0F, R_G).rot(0, 0, 45);
                cube(l, BODY, -1.4F, 3.3F, -4.35F, 2.8F, 2.8F, 0.9F, R_PL).rot(0, 0, 45).glow();
                cube(l, BODY, -0.5F, 7.6F, -3.7F, 1.0F, 2.2F, 0.7F, R_GL);
                cube(l, BODY, -4.6F, 11.6F, -3.3F, 9.2F, 0.9F, 0.8F, R_GD);
                // placa de fixação dos cristais nas costas
                cube(l, BODY, -4.4F, 0.6F, 2.95F, 8.8F, 5.6F, 0.8F, R_GD);
                cube(l, BODY, -1.0F, 2.4F, 3.6F, 2.0F, 2.0F, 0.6F, R_PL).rot(0, 0, 45).glow();
                // asas de cristal: aglomerados atrás dos ombros, abrindo para cima e para fora
                crystal(l, BODY, -2.4F, 2.2F, 3.6F, 15.0F, 2.6F, -12, -12, true);
                crystal(l, BODY, -3.6F, 2.8F, 3.7F, 13.0F, 2.4F, -18, -28, true);
                crystal(l, BODY, -4.2F, 3.8F, 3.5F, 11.0F, 2.2F, -10, -46, true);
                crystal(l, BODY, -4.4F, 5.2F, 3.3F, 8.5F, 1.9F, -4, -64, true);
                crystal(l, BODY, -1.2F, 2.6F, 3.8F, 10.0F, 1.8F, -26, -4, true);
                crystal(l, BODY, -3.0F, 4.2F, 4.0F, 7.5F, 1.6F, -34, -38, true);
                crystal(l, BODY, -4.4F, 7.0F, 3.1F, 6.0F, 1.4F, 0, -84, true);
                crystal(l, BODY, -2.0F, 5.0F, 4.0F, 5.0F, 1.3F, -48, -20, true);
                // capa roxa com bordas douradas (balança ao andar)
                cube(l, BODY, -4.9F, 0.4F, 3.0F, 9.8F, 13.2F, 0.7F, R_C).rot(5, 0, 0).at(0, 0.4F, 3.0F).sway(1.0F);
                cube(l, BODY, -5.1F, 0.4F, 2.9F, 0.8F, 13.2F, 0.95F, R_G).rot(5, 0, 0).at(0, 0.4F, 3.0F).sway(1.0F).both();
                cube(l, BODY, -5.3F, 13.4F, 4.0F, 10.6F, 9.0F, 0.7F, R_C).rot(10, 0, 0).at(0, 13.4F, 4.0F).sway(1.6F);
                cube(l, BODY, -5.5F, 13.4F, 3.9F, 0.8F, 9.0F, 0.95F, R_G).rot(10, 0, 0).at(0, 13.4F, 4.0F).sway(1.6F).both();
                cube(l, BODY, -5.5F, 21.6F, 3.9F, 11.0F, 0.9F, 0.95F, R_GL).rot(10, 0, 0).at(0, 13.4F, 4.0F).sway(1.6F);
                cube(l, BODY, -1.0F, 18.0F, 4.6F, 2.0F, 2.0F, 0.5F, R_PL).rot(10, 0, 45).at(0, 13.4F, 4.0F).sway(1.6F).glow();
                // ombreiras negras com aro dourado e gema
                cube(l, RARM, -4.8F, -3.6F, -3.5F, 5.8F, 2.2F, 7.0F, R_D).rot(0, 0, -12).both();
                cube(l, RARM, -5.2F, -1.6F, -3.7F, 6.2F, 0.8F, 7.4F, R_G).rot(0, 0, -12).both();
                cube(l, RARM, -5.4F, -3.4F, -0.9F, 1.0F, 1.8F, 1.8F, R_PL).glow().both();
                crystal(l, RARM, -3.4F, -3.4F, 1.6F, 4.5F, 1.2F, -20, -30, true);
                // mangas: punho roxo entre aros dourados
                cube(l, RARM, -4.3F, 7.4F, -3.3F, 6.6F, 0.6F, 6.6F, R_G).both();
                cube(l, RARM, -4.2F, 8.0F, -3.2F, 6.4F, 2.4F, 6.4F, R_C).both();
                cube(l, RARM, -4.3F, 10.4F, -3.3F, 6.6F, 0.6F, 6.6F, R_GL).both();
                cube(l, RARM, -1.6F, 8.5F, -3.6F, 1.4F, 1.4F, 0.6F, R_PL).rot(0, 0, 45).glow().both();
            }
            case SLOT_LEGS -> {
                // cinto dourado com gema
                cube(l, BODY, -4.9F, 9.6F, -2.9F, 9.8F, 1.4F, 5.8F, R_G);
                cube(l, BODY, -1.0F, 9.3F, -3.5F, 2.0F, 2.0F, 0.8F, R_PL).rot(0, 0, 45).glow();
                // tabardo roxo frontal e traseiro
                cube(l, BODY, -2.6F, 11.0F, -3.1F, 5.2F, 10.0F, 0.7F, R_C).rot(-4, 0, 0).at(0, 11.0F, -2.8F).sway(-1.0F);
                cube(l, BODY, -2.8F, 11.0F, -3.2F, 0.6F, 10.0F, 0.9F, R_G).rot(-4, 0, 0).at(0, 11.0F, -2.8F).sway(-1.0F).both();
                cube(l, BODY, -2.8F, 20.4F, -3.2F, 5.6F, 0.7F, 0.9F, R_GL).rot(-4, 0, 0).at(0, 11.0F, -2.8F).sway(-1.0F);
                cube(l, BODY, -0.7F, 15.0F, -3.5F, 1.4F, 1.4F, 0.5F, R_PL).rot(-4, 0, 45).at(0, 11.0F, -2.8F).sway(-1.0F).glow();
                cube(l, BODY, -3.4F, 11.0F, 2.4F, 6.8F, 8.0F, 0.7F, R_CD).rot(4, 0, 0).at(0, 11.0F, 2.7F).sway(1.0F);
                // abas laterais
                cube(l, BODY, -5.2F, 11.0F, -2.6F, 0.7F, 8.0F, 5.2F, R_CD).rot(0, 0, 6).at(-4.9F, 11.0F, 0).both();
                cube(l, BODY, -5.3F, 11.0F, -2.7F, 0.8F, 0.7F, 5.4F, R_G).rot(0, 0, 6).at(-4.9F, 11.0F, 0).both();
                // joelheiras
                cube(l, RLEG, -2.8F, 3.6F, -2.9F, 5.6F, 2.2F, 5.8F, R_D).both();
                cube(l, RLEG, -2.85F, 3.4F, -2.95F, 5.7F, 0.5F, 5.9F, R_G).both();
                cube(l, RLEG, -0.8F, 4.0F, -3.4F, 1.6F, 1.6F, 0.6F, R_PL).rot(0, 0, 45).glow().both();
            }
            default -> {
                cube(l, RLEG, -3.3F, 7.0F, -3.3F, 6.6F, 1.0F, 6.6F, R_G).both();
                cube(l, RLEG, -3.25F, 8.0F, -3.25F, 6.5F, 4.4F, 6.5F, R_K).both();
                cube(l, RLEG, -1.6F, 10.4F, -4.3F, 3.2F, 1.8F, 1.4F, R_G).both();
                cube(l, RLEG, -0.6F, 10.9F, -4.6F, 1.2F, 0.9F, 0.5F, R_PL).glow().both();
                cube(l, RLEG, -3.4F, 12.3F, -3.7F, 6.8F, 0.8F, 7.1F, R_D).both();
                crystal(l, RLEG, -3.3F, 9.0F, 0.0F, 3.4F, 1.0F, 0, -42, true);
            }
        }
    }

    // ================================================================= geração de faces
    private static final int[][] FACES = {
            {0, 1, 3, 2}, {4, 6, 7, 5}, {0, 2, 6, 4}, {1, 5, 7, 3}, {0, 4, 5, 1}, {2, 3, 7, 6}
    };
    private static final float LX = 0.35F, LY = -0.85F, LZ = -0.4F;

    public static List<Quad> quads(Cube c, float swayDeg) {
        float[][] p = new float[8][3];
        float pcx = c.hasPivot ? c.px : c.x + c.w / 2, pcy = c.hasPivot ? c.py : c.y + c.h / 2, pcz = c.hasPivot ? c.pz : c.z + c.d / 2;
        float rx = (float) Math.toRadians(c.rx + c.sway * swayDeg), ry = (float) Math.toRadians(c.ry), rz = (float) Math.toRadians(c.rz);
        float cxr = (float) Math.cos(rx), sxr = (float) Math.sin(rx);
        float cyr = (float) Math.cos(ry), syr = (float) Math.sin(ry);
        float czr = (float) Math.cos(rz), szr = (float) Math.sin(rz);
        float ccx = c.x + c.w / 2, ccy = c.y + c.h / 2, ccz = c.z + c.d / 2;
        float[] center = rotate(ccx, ccy, ccz, pcx, pcy, pcz, cxr, sxr, cyr, syr, czr, szr);
        for (int i = 0; i < 8; i++) {
            float x = c.x + ((i & 1) != 0 ? c.w : 0), y = c.y + ((i & 2) != 0 ? c.h : 0), z = c.z + ((i & 4) != 0 ? c.d : 0);
            p[i] = rotate(x, y, z, pcx, pcy, pcz, cxr, sxr, cyr, syr, czr, szr);
        }
        float ll = (float) Math.sqrt(LX * LX + LY * LY + LZ * LZ);
        List<Quad> out = new ArrayList<>(6);
        for (int[] f : FACES) {
            Quad q = new Quad();
            float mx = 0, my = 0, mz = 0;
            for (int k = 0; k < 4; k++) {
                float[] v = p[f[k]];
                q.v[k * 3] = v[0]; q.v[k * 3 + 1] = v[1]; q.v[k * 3 + 2] = v[2];
                mx += v[0] / 4; my += v[1] / 4; mz += v[2] / 4;
            }
            float ax = q.v[3] - q.v[0], ay = q.v[4] - q.v[1], az = q.v[5] - q.v[2];
            float bx = q.v[9] - q.v[0], by = q.v[10] - q.v[1], bz = q.v[11] - q.v[2];
            float nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx;
            float len = (float) Math.sqrt(nx * nx + ny * ny + nz * nz);
            if (len > 1.0E-6F) { nx /= len; ny /= len; nz /= len; }
            if (nx * (mx - center[0]) + ny * (my - center[1]) + nz * (mz - center[2]) < 0) { nx = -nx; ny = -ny; nz = -nz; }
            q.nx = nx; q.ny = ny; q.nz = nz;
            float d = Math.max(0.0F, (nx * LX + ny * LY + nz * LZ) / ll);
            q.shade = 0.50F + 0.50F * d;
            q.color = c.color;
            q.glow = c.glow;
            out.add(q);
        }
        return out;
    }

    private static float[] rotate(float x, float y, float z, float px, float py, float pz,
                                  float cx, float sx, float cy, float sy, float cz, float sz) {
        x -= px; y -= py; z -= pz;
        float y1 = y * cx - z * sx, z1 = y * sx + z * cx; y = y1; z = z1;
        float x2 = x * cy + z * sy, z2 = -x * sy + z * cy; x = x2; z = z2;
        float x3 = x * cz - y * sz, y3 = x * sz + y * cz; x = x3; y = y3;
        return new float[]{x + px, y + py, z + pz};
    }
}
