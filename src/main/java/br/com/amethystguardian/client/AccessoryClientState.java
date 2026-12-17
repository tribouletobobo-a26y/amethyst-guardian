package br.com.amethystguardian.client;

/** Quais slots de acessório estão ocupados (enviado pelo servidor). */
public final class AccessoryClientState {
    private static int mask;
    private AccessoryClientState() {}
    public static void update(int m) { mask = m; }
    public static void reset() { mask = 0; }
    public static boolean filled(int slot) { return (mask & (1 << slot)) != 0; }
}
