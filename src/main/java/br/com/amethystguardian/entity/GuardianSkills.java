package br.com.amethystguardian.entity;

/**
 * Catálogo das habilidades do Guardião. A ordem define o slot (0..6), a tecla e o formato dos ranks salvos
 * (3 bits por slot). Slots 0-4 são ofensivos/curativo originais; 5-6 são buffs de suporte.
 */
public enum GuardianSkills {
    NOVA("Nova de Cristal", "Ofensiva", "Onda de cristal que fere e afasta inimigos ao redor.", 2, 200, 0xFFB46CF0, "skill_nova", false),
    BURST("Rajada Prismática", "Ofensiva", "Projéteis teleguiados de ametista contra o alvo.", 4, 160, 0xFFE070FF, "skill_burst", false),
    DASH("Investida Cristalina", "Ofensiva", "Avança contra o alvo mirado ferindo o caminho.", 6, 240, 0xFF70C8FF, "skill_dash", false),
    HEAL("Bênção de Ametista", "Suporte", "Cura você e o Guardião e limpa efeitos ruins.", 8, 600, 0xFF7DF0A0, "skill_heal", true),
    STORM("Tempestade de Cristais", "Ofensiva", "Chuva de estilhaços que persegue o alvo.", 14, 1200, 0xFFFFD36B, "skill_storm", false),
    SHIELD("Escudo de Ametista", "Suporte", "Bolha que bloqueia golpes inteiros em você.", 2, 600, 0xFF9FA8FF, "skill_shield", true),
    AURA("Aura Prismática", "Suporte", "Força, velocidade e resistência para vocês dois.", 11, 900, 0xFFFF8FD0, "skill_aura", true);

    public static final int COUNT = values().length;
    public static final int MAX_RANK = 5;
    // Índices nomeados (evitam números mágicos no código).
    public static final int S_NOVA = 0, S_BURST = 1, S_DASH = 2, S_HEAL = 3, S_STORM = 4, S_SHIELD = 5, S_AURA = 6;

    private final String displayName;
    private final String category;
    private final String description;
    private final int unlockLevel;
    private final int baseCooldownTicks;
    private final int color;
    private final String animationTrigger;
    private final boolean support;

    GuardianSkills(String displayName, String category, String description, int unlockLevel,
                   int baseCooldownTicks, int color, String animationTrigger, boolean support) {
        this.displayName = displayName;
        this.category = category;
        this.description = description;
        this.unlockLevel = unlockLevel;
        this.baseCooldownTicks = baseCooldownTicks;
        this.color = color;
        this.animationTrigger = animationTrigger;
        this.support = support;
    }

    public String displayName() { return displayName; }
    public String category() { return category; }
    public String description() { return description; }
    public int unlockLevel() { return unlockLevel; }
    public int color() { return color; }
    public String animationTrigger() { return animationTrigger; }
    public boolean isSupport() { return support; }

    /** Cada rank acima do primeiro reduz a recarga em 6% (mínimo de 2 segundos). */
    public int cooldownFor(int rank) {
        double factor = 1.0D - 0.06D * (Math.max(1, rank) - 1);
        return (int) Math.max(40, Math.round(baseCooldownTicks * factor));
    }

    /** Texto curto com os números reais do rank informado (usado nas dicas do menu). */
    public String stats(int rank) {
        int r = Math.max(1, rank);
        String cd = String.format(java.util.Locale.ROOT, "%.0fs", cooldownFor(r) / 20.0D);
        double dmg = 1.0D + 0.22D * (r - 1);
        return switch (this) {
            case NOVA -> String.format(java.util.Locale.ROOT, "Raio %.1f blocos · dano x%.2f · recarga %s", 3.5D + 0.5D * r, 1.4D * dmg, cd);
            case BURST -> (3 + (r >= 3 ? 1 : 0) + (r >= 5 ? 1 : 0)) + " projéteis · dano x" + String.format(java.util.Locale.ROOT, "%.2f", 0.55D + 0.07D * r) + " cada · recarga " + cd;
            case DASH -> String.format(java.util.Locale.ROOT, "~%d blocos · dano x%.2f · recarga %s", 9 + r, 1.2D * dmg, cd);
            case HEAL -> "Cura " + (4 + 2 * r) / 2 + " corações" + (r >= 3 ? " e limpa venenos" : "") + " · recarga " + cd;
            case STORM -> String.format(java.util.Locale.ROOT, "%.1fs · raio %.1f · dano x%.2f por golpe · recarga %s", (80 + 10 * r) / 20.0D, 2.0D + 0.4D * r, 0.9D * dmg, cd);
            case SHIELD -> (2 + (r >= 3 ? 1 : 0) + (r >= 5 ? 1 : 0)) + " golpes bloqueados · dura " + (10 + 2 * r) + "s · recarga " + cd;
            case AURA -> "Força" + (r >= 3 ? " II" : " I") + ", Velocidade" + (r >= 4 ? " II" : " I") + (r >= 5 ? ", Resistência" : "") + " por " + (12 + 3 * r) + "s · recarga " + cd;
        };
    }

    public static GuardianSkills get(int slot) { return values()[slot]; }
    public static int rankOf(int packed, int slot) { return (packed >> (3 * slot)) & 7; }

    public static int withRank(int packed, int slot, int rank) {
        int cleared = packed & ~(7 << (3 * slot));
        return cleared | ((Math.max(0, Math.min(MAX_RANK, rank)) & 7) << (3 * slot));
    }

    public static int totalRanks(int packed) {
        int sum = 0;
        for (int i = 0; i < COUNT; i++) sum += rankOf(packed, i);
        return sum;
    }
}
