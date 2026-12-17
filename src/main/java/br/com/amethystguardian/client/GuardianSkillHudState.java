package br.com.amethystguardian.client;

import br.com.amethystguardian.entity.GuardianSkills;
import net.minecraft.client.Minecraft;

import java.util.List;

/** Último estado de habilidades recebido do servidor; a recarga é interpolada pelo relógio do mundo. */
public final class GuardianSkillHudState {
    private static final int[] remaining = new int[GuardianSkills.COUNT];
    private static final int[] maximum = new int[GuardianSkills.COUNT];
    private static int ranks = 0;
    private static long receivedAt = 0L;

    private GuardianSkillHudState() {}

    public static void update(List<Integer> newRemaining, List<Integer> newMaximum, int newRanks) {
        for (int i = 0; i < GuardianSkills.COUNT; i++) {
            remaining[i] = i < newRemaining.size() ? Math.max(0, newRemaining.get(i)) : 0;
            maximum[i] = i < newMaximum.size() ? Math.max(1, newMaximum.get(i)) : 1;
        }
        ranks = newRanks;
        Minecraft mc = Minecraft.getInstance();
        receivedAt = mc.level == null ? 0L : mc.level.getGameTime();
    }

    public static int rank(int slot) { return GuardianSkills.rankOf(ranks, slot); }
    public static int max(int slot) { return maximum[slot]; }

    public static int remaining(int slot) {
        Minecraft mc = Minecraft.getInstance();
        long now = mc.level == null ? receivedAt : mc.level.getGameTime();
        return (int) Math.max(0L, remaining[slot] - (now - receivedAt));
    }

    public static void reset() {
        for (int i = 0; i < GuardianSkills.COUNT; i++) { remaining[i] = 0; maximum[i] = 1; }
        ranks = 0;
    }
}
