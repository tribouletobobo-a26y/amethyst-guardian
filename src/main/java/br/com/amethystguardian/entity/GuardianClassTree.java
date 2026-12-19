package br.com.amethystguardian.entity;

/**
 * (1.10.0) Árvore de classes do Guardião: três ramos (Bastião, Arcano e Caçador) com cinco talentos cada.
 * A ordem do enum define o bit salvo (1 bit por talento, "ClassNodes"), então só acrescente no fim.
 *
 * Regras:
 * - 1 ponto de classe a cada 5 níveis do Guardião (nível 50 = 10 pontos), separado dos pontos de habilidade.
 * - Cada talento pede o anterior do mesmo ramo e um nível mínimo (5, 10, 20, 30 e 40).
 * - O último talento de cada ramo é a Maestria; só uma Maestria por Guardião, e ela define a classe dele.
 * - Redefinir é gratuito.
 */
public enum GuardianClassTree {
    // Bastião: protetor resistente
    PELE_DE_GEODO(0, 0, "Pele de Geodo", "+4 de armadura para o Guardião.", 5),
    CORACAO_DE_CRISTAL(0, 1, "Coração de Cristal", "+20% de vida máxima.", 3),
    ESPINHOS_DE_AMETISTA(0, 2, "Espinhos de Ametista", "Quem golpeia o Guardião de perto leva 25% do dano de volta.", 5),
    GUARDA_FIEL(0, 3, "Guarda Fiel", "Você ganha Resistência I enquanto estiver a até 8 blocos do Guardião.", 7),
    MURALHA_VIVA(0, 4, "Muralha Viva", "Maestria do Bastião: o Guardião sofre 25% menos dano.", 5),
    // Arcano: magias mais fortes e mais frequentes
    FOCO_PRISMATICO(1, 0, "Foco Prismático", "+15% de dano das habilidades.", 1),
    FLUXO_ARCANO(1, 1, "Fluxo Arcano", "Recarga das habilidades 10% menor.", 4),
    PROJETIL_RESSONANTE(1, 2, "Projétil Ressonante", "+30% de dano do projétil de ametista (tiro comum).", 1),
    MENTE_CRISTALINA(1, 3, "Mente Cristalina", "Recarga das habilidades mais 15% menor.", 4),
    SOBRECARGA(1, 4, "Sobrecarga", "Maestria do Arcano: +25% de dano das habilidades e dos projéteis.", 1),
    // Caçador: ataque rápido e corpo a corpo
    GARRAS_AFIADAS(2, 0, "Garras Afiadas", "+2 de dano de ataque (mordida e habilidades).", 2),
    ASAS_LIGEIRAS(2, 1, "Asas Ligeiras", "+12% de velocidade de voo e de movimento.", 2),
    INSTINTO_PREDADOR(2, 2, "Instinto Predador", "Mordidas têm 20% de chance de causar dano dobrado.", 0),
    SEDE_DE_CRISTAL(2, 3, "Sede de Cristal", "O Guardião recupera 10% do dano que causa.", 3),
    CACADA(2, 4, "Caçada", "Maestria do Caçador: +40% de dano contra alvos com menos da metade da vida.", 2);

    public static final int COUNT = values().length;
    public static final int BRANCHES = 3, TIERS = 5;
    /** Nível mínimo do Guardião para cada camada da árvore. */
    public static final int[] TIER_LEVEL = {5, 10, 20, 30, 40};
    /** Níveis por ponto de classe. */
    public static final int LEVELS_PER_POINT = 5;
    public static final int ALL_MASK = (1 << COUNT) - 1;

    public static final String[] BRANCH_NAME = {"Bastião", "Arcano", "Caçador"};
    public static final String[] BRANCH_ROLE = {"Proteção", "Magia", "Ataque"};
    public static final int[] BRANCH_COLOR = {0xFF9FA8FF, 0xFFE070FF, 0xFFFFD36B};

    private final int branch;
    private final int tier;
    private final String displayName;
    private final String description;
    private final int icon;

    GuardianClassTree(int branch, int tier, String displayName, String description, int icon) {
        this.branch = branch;
        this.tier = tier;
        this.displayName = displayName;
        this.description = description;
        this.icon = icon;
    }

    public int branch() { return branch; }
    public int tier() { return tier; }
    public String displayName() { return displayName; }
    public String description() { return description; }
    /** Índice do ícone em GuardianIcons (os ícones das habilidades). */
    public int icon() { return icon; }
    public int color() { return BRANCH_COLOR[branch]; }
    public int requiredLevel() { return TIER_LEVEL[tier]; }
    public boolean isMastery() { return tier == TIERS - 1; }
    public int bit() { return 1 << ordinal(); }

    public static GuardianClassTree get(int index) { return values()[index]; }

    public static GuardianClassTree at(int branch, int tier) {
        for (GuardianClassTree n : values()) if (n.branch == branch && n.tier == tier) return n;
        return null;
    }

    /** Talento que precisa vir antes deste (null na primeira camada). */
    public GuardianClassTree prerequisite() { return tier == 0 ? null : at(branch, tier - 1); }

    public static boolean has(int mask, GuardianClassTree node) { return (mask & node.bit()) != 0; }

    public static int pointsForLevel(int level) { return Math.max(0, level) / LEVELS_PER_POINT; }

    public static int spent(int mask) { return Integer.bitCount(mask & ALL_MASK); }

    public static int freePoints(int mask, int level) { return Math.max(0, pointsForLevel(level) - spent(mask)); }

    public static int countInBranch(int mask, int branch) {
        int n = 0;
        for (GuardianClassTree node : values()) if (node.branch == branch && has(mask, node)) n++;
        return n;
    }

    /** Ramo da Maestria aprendida, ou -1. */
    public static int masteryBranch(int mask) {
        for (GuardianClassTree node : values()) if (node.isMastery() && has(mask, node)) return node.branch;
        return -1;
    }

    /** Motivo de não poder aprender o talento agora, ou null se pode. Usado pelo servidor e pela tela. */
    public static String blockReason(int mask, int level, GuardianClassTree node) {
        if (has(mask, node)) return "Já aprendido.";
        if (level < node.requiredLevel()) return "Requer o Guardião no nível " + node.requiredLevel() + ".";
        GuardianClassTree pre = node.prerequisite();
        if (pre != null && !has(mask, pre)) return "Aprenda antes: " + pre.displayName() + ".";
        if (node.isMastery() && masteryBranch(mask) >= 0) return "Só uma Maestria por Guardião.";
        if (freePoints(mask, level) <= 0) return "Sem pontos de classe (1 a cada " + LEVELS_PER_POINT + " níveis).";
        return null;
    }

    /** Talentos aprendidos continuam válidos? (usado quando o nível do Guardião baixa por comando) */
    public static boolean isValid(int mask, int level) {
        if (spent(mask) > pointsForLevel(level)) return false;
        int masteries = 0;
        for (GuardianClassTree node : values()) {
            if (!has(mask, node)) continue;
            if (level < node.requiredLevel()) return false;
            GuardianClassTree pre = node.prerequisite();
            if (pre != null && !has(mask, pre)) return false;
            if (node.isMastery()) masteries++;
        }
        return masteries <= 1;
    }

    /** Nome da classe: o ramo da Maestria; sem Maestria, o ramo com mais talentos ("aprendiz"). */
    public static String className(int mask) {
        int m = masteryBranch(mask);
        if (m >= 0) return BRANCH_NAME[m];
        int best = -1, bestCount = 0;
        for (int b = 0; b < BRANCHES; b++) {
            int c = countInBranch(mask, b);
            if (c > bestCount) { best = b; bestCount = c; }
        }
        return best < 0 ? "Sem classe" : BRANCH_NAME[best] + " (aprendiz)";
    }

    /** Cor do nome da classe (cinza sem classe). */
    public static int classColor(int mask) {
        int m = masteryBranch(mask);
        if (m >= 0) return BRANCH_COLOR[m];
        int best = -1, bestCount = 0;
        for (int b = 0; b < BRANCHES; b++) {
            int c = countInBranch(mask, b);
            if (c > bestCount) { best = b; bestCount = c; }
        }
        return best < 0 ? 0xFFB0B0B0 : BRANCH_COLOR[best];
    }
}
