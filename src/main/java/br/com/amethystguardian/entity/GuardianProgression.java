package br.com.amethystguardian.entity;

import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;

/**
 * Regras de progressão do Guardião (XP, níveis, atributos).
 * XP guardado é sempre o TOTAL acumulado; o nível é derivado dele.
 *
 * Custo para sair do nível L: 40 + 25*(L-1) + 2*(L-1)^2.
 *   Nv1→2: 40 XP | Nv10→11: 427 | Nv30→31: 2447 | Nv49→50: 5848. Nível máximo: 50.
 * Cada nível dá 1 ponto de habilidade (gasto em aprender/melhorar habilidades).
 */
public final class GuardianProgression {
    public static final int MAX_LEVEL = 50;

    private GuardianProgression() {}

    public static int costForLevel(int level) {
        int k = Math.max(0, level - 1);
        return 40 + 25 * k + 2 * k * k;
    }

    /** XP total necessário para ALCANÇAR o nível dado. */
    public static int totalXpForLevel(int level) {
        long sum = 0;
        for (int l = 1; l < Math.min(level, MAX_LEVEL + 1); l++) sum += costForLevel(l);
        return (int) Math.min(Integer.MAX_VALUE, sum);
    }

    public static int maxXp() { return totalXpForLevel(MAX_LEVEL); }

    public static int levelForXp(int xp) {
        int level = 1;
        int remaining = Math.max(0, xp);
        while (level < MAX_LEVEL) {
            int cost = costForLevel(level);
            if (remaining < cost) break;
            remaining -= cost;
            level++;
        }
        return level;
    }

    /** XP por morte: proporcional à vida do alvo. Inimigos valem 100%, outros seres 25%. */
    public static int killXp(LivingEntity victim) {
        if (victim instanceof Player || victim instanceof AmethystGuardianEntity) return 0;
        int base = Math.max(3, Math.min(400, Math.round(victim.getMaxHealth() * 1.2F)));
        return victim instanceof Enemy ? base : Math.max(1, base / 4);
    }

    public static int storageSlots(int level) {
        if (level >= 30) return 9;
        if (level >= 20) return 7;
        if (level >= 10) return 5;
        if (level >= 5) return 3;
        return 2;
    }

    public static double maxHealth(int level) { return 32.0D + (level - 1) * 3.0D; }
    public static double attackDamage(int level) { return 4.0D + (level - 1) * 0.4D; }
    public static double armor(int level) { return Math.floor((level - 1) / 3.0D) * 0.5D; }
    public static double flyingSpeed(int level) { return 1.80D + (level - 1) * 0.01D; }
    public static double moveSpeed(int level) { return 0.28D + (level - 1) * 0.003D; }
    public static double boltDamage(int level) { return Math.min(16.0D, 6.0D + (level - 1) * 0.2D); }
}
