package br.com.amethystguardian.client;

/** Último estado do escudo recebido do servidor: cargas e ticks restantes (o máximo é o maior valor visto). */
public final class AmethystShieldHudState {
    private static int charges = 0;
    private static int remainingTicks = 0;
    private static int maxTicks = 1;

    private AmethystShieldHudState() {}

    public static void update(int newCharges, int newRemainingTicks) {
        charges = Math.max(0, Math.min(4, newCharges));
        remainingTicks = Math.max(0, newRemainingTicks);
        if (remainingTicks <= 0) maxTicks = 1;
        else maxTicks = Math.max(maxTicks, remainingTicks);
    }

    public static int charges() { return charges; }
    public static int remainingTicks() { return remainingTicks; }
    public static int maxTicks() { return maxTicks; }

    public static void reset() {
        charges = 0;
        remainingTicks = 0;
        maxTicks = 1;
    }
}
