package br.com.amethystguardian.client;

import net.fabricmc.loader.api.FabricLoader;

import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Properties;

/** Preferências locais da interface do Amethyst Guardian. */
public final class GuardianClientOptions {
    private static final Path FILE = FabricLoader.getInstance().getConfigDir().resolve("amethystguardian-client.properties");
    private static boolean particles = true;
    private static boolean menuSounds = true;
    private static boolean previewAnimation = true;
    private static boolean defaultFollow = true;
    private static boolean skillHud = true;
    private static int vfxLevel = 1;
    // Slots de acessório (anel, bracelete, amuleto) no inventário
    private static boolean slotsVisible = true;
    private static int slotAnchor = 0;        // 0 direita, 1 esquerda, 2 acima, 3 abaixo, 4 livre (canto da tela)
    private static boolean slotVertical = true;
    private static int slotOffsetX = 0, slotOffsetY = 0;
    private static boolean loaded;
    // (1.9.12) Gráficos e sons do mod
    public static final String[] PRESETS = {"Baixo", "Médio", "Alto", "Fabuloso", "Personalizado"};
    private static int preset = 2;
    private static int particulas = 2;          // 0 Baixo .. 3 Fabuloso
    private static boolean brilho = true;       // olhos, cristais e gemas brilham no escuro
    private static boolean pulso = true;        // brilho da armadura pulsa
    private static boolean vfxArmadura = true;  // partículas das peças de armadura
    private static boolean aura = false;        // brilhos em volta das criaturas do santuário
    private static boolean shieldHud = true;
    private static boolean pontosMapa = true;   // (1.9.13) mandar a Bússola/Guardião ao minimapa
    private static final float[] volumes = {1, 1, 1, 1, 1, 1};

    private GuardianClientOptions() {}

    private static void load() {
        if (loaded) return;
        loaded = true;
        if (!Files.exists(FILE)) return;
        Properties p = new Properties();
        try (InputStream in = Files.newInputStream(FILE)) {
            p.load(in);
            particles = Boolean.parseBoolean(p.getProperty("particles", "true"));
            menuSounds = Boolean.parseBoolean(p.getProperty("menuSounds", "true"));
            previewAnimation = Boolean.parseBoolean(p.getProperty("previewAnimation", "true"));
            defaultFollow = Boolean.parseBoolean(p.getProperty("defaultFollow", "true"));
            skillHud = Boolean.parseBoolean(p.getProperty("skillHud", "true"));
            slotsVisible = Boolean.parseBoolean(p.getProperty("slotsVisible", "true"));
            slotVertical = Boolean.parseBoolean(p.getProperty("slotVertical", "true"));
            slotAnchor = clampInt(p.getProperty("slotAnchor"), 0, 0, ANCHOR_COUNT - 1);
            slotOffsetX = clampInt(p.getProperty("slotOffsetX"), 0, -OFFSET_LIMIT, OFFSET_LIMIT);
            slotOffsetY = clampInt(p.getProperty("slotOffsetY"), 0, -OFFSET_LIMIT, OFFSET_LIMIT);
            try { vfxLevel = Math.max(0, Math.min(2, Integer.parseInt(p.getProperty("vfxLevel", "1")))); } catch (NumberFormatException ignored2) { vfxLevel = 1; }
            preset = clampInt(p.getProperty("preset"), 2, 0, 4);
            particulas = clampInt(p.getProperty("particulas"), 2, 0, 3);
            brilho = Boolean.parseBoolean(p.getProperty("brilho", "true"));
            pulso = Boolean.parseBoolean(p.getProperty("pulso", "true"));
            vfxArmadura = Boolean.parseBoolean(p.getProperty("vfxArmadura", "true"));
            aura = Boolean.parseBoolean(p.getProperty("aura", "false"));
            shieldHud = Boolean.parseBoolean(p.getProperty("shieldHud", "true"));
            pontosMapa = Boolean.parseBoolean(p.getProperty("pontosMapa", "true"));
            for (int i = 0; i < volumes.length; i++) volumes[i] = clampInt(p.getProperty("volume" + i), 100, 0, 100) / 100.0F;
        } catch (IOException ignored) { }
    }

    private static void save() {
        Properties p = new Properties();
        p.setProperty("particles", Boolean.toString(particles));
        p.setProperty("menuSounds", Boolean.toString(menuSounds));
        p.setProperty("previewAnimation", Boolean.toString(previewAnimation));
        p.setProperty("defaultFollow", Boolean.toString(defaultFollow));
        p.setProperty("skillHud", Boolean.toString(skillHud));
        p.setProperty("vfxLevel", Integer.toString(vfxLevel));
        p.setProperty("slotsVisible", Boolean.toString(slotsVisible));
        p.setProperty("slotVertical", Boolean.toString(slotVertical));
        p.setProperty("slotAnchor", Integer.toString(slotAnchor));
        p.setProperty("slotOffsetX", Integer.toString(slotOffsetX));
        p.setProperty("slotOffsetY", Integer.toString(slotOffsetY));
        p.setProperty("preset", Integer.toString(preset));
        p.setProperty("particulas", Integer.toString(particulas));
        p.setProperty("brilho", Boolean.toString(brilho));
        p.setProperty("pulso", Boolean.toString(pulso));
        p.setProperty("vfxArmadura", Boolean.toString(vfxArmadura));
        p.setProperty("aura", Boolean.toString(aura));
        p.setProperty("shieldHud", Boolean.toString(shieldHud));
        p.setProperty("pontosMapa", Boolean.toString(pontosMapa));
        for (int i = 0; i < volumes.length; i++) p.setProperty("volume" + i, Integer.toString(Math.round(volumes[i] * 100)));
        try {
            Files.createDirectories(FILE.getParent());
            try (OutputStream out = Files.newOutputStream(FILE)) { p.store(out, "Amethyst Guardian client options"); }
        } catch (IOException ignored) { }
    }

    public static boolean particles() { load(); return particles; }
    public static boolean menuSounds() { load(); return menuSounds; }
    public static boolean previewAnimation() { load(); return previewAnimation; }
    public static boolean defaultFollow() { load(); return defaultFollow; }
    public static boolean skillHud() { load(); return skillHud; }
    /** 0 = baixa, 1 = média, 2 = alta (densidade dos efeitos ambientes do Guardião). */
    public static int vfxLevel() { load(); return vfxLevel; }
    public static void toggleSkillHud() { load(); skillHud = !skillHud; save(); }
    public static void cycleVfxLevel() { load(); vfxLevel = (vfxLevel + 1) % 3; save(); }
    public static void toggleParticles() { load(); particles = !particles; save(); }
    public static void toggleMenuSounds() { load(); menuSounds = !menuSounds; save(); }
    public static void togglePreviewAnimation() { load(); previewAnimation = !previewAnimation; save(); }
    public static void toggleDefaultFollow() { load(); defaultFollow = !defaultFollow; save(); }

    // ------------------------------------------------------------------ gráficos e sons (1.9.12)
    public static int preset() { load(); return preset; }
    public static int particulas() { load(); return particulas; }
    public static boolean brilho() { load(); return brilho; }
    public static boolean pulso() { load(); return pulso; }
    public static boolean vfxArmadura() { load(); return vfxArmadura; }
    public static boolean aura() { load(); return aura; }
    public static boolean shieldHud() { load(); return shieldHud; }
    public static boolean pontosMapa() { load(); return pontosMapa; }
    public static void togglePontosMapa() { load(); pontosMapa = !pontosMapa; save(); sincronizar(); }
    public static float volume(int cat) { load(); return volumes[cat]; }

    /** Baixo / Médio / Alto / Fabuloso ajustam tudo de uma vez; mexer num item vira "Personalizado". */
    public static void aplicarPreset(int p) {
        load();
        preset = p;
        switch (p) {
            case 0 -> { particulas = 0; brilho = false; pulso = false; vfxArmadura = false; aura = false; vfxLevel = 0; particles = false; }
            case 1 -> { particulas = 1; brilho = true; pulso = false; vfxArmadura = true; aura = false; vfxLevel = 1; particles = true; }
            case 2 -> { particulas = 2; brilho = true; pulso = true; vfxArmadura = true; aura = false; vfxLevel = 1; particles = true; }
            case 3 -> { particulas = 3; brilho = true; pulso = true; vfxArmadura = true; aura = true; vfxLevel = 2; particles = true; }
            default -> { }
        }
        save(); sincronizar();
    }
    private static void personalizado() { preset = 4; save(); sincronizar(); }
    public static void cycleParticulas() { load(); particulas = (particulas + 1) % 4; personalizado(); }
    public static void toggleBrilho() { load(); brilho = !brilho; personalizado(); }
    public static void togglePulso() { load(); pulso = !pulso; personalizado(); }
    public static void toggleVfxArmadura() { load(); vfxArmadura = !vfxArmadura; personalizado(); }
    public static void toggleAura() { load(); aura = !aura; personalizado(); }
    public static void cycleVfxGuardiao() { load(); vfxLevel = (vfxLevel + 1) % 3; personalizado(); }
    public static void toggleShieldHud() { load(); shieldHud = !shieldHud; save(); }
    public static void cycleVolume(int cat, int passo) {
        load();
        int v = Math.round(volumes[cat] * 100) + passo;
        if (v > 100) v = 0; if (v < 0) v = 100;
        volumes[cat] = v / 100.0F; save(); sincronizar();
    }
    public static void restaurarTudo() {
        load();
        java.util.Arrays.fill(volumes, 1.0F); shieldHud = true; skillHud = true; menuSounds = true; previewAnimation = true;
        aplicarPreset(2);
    }

    /** Copia as preferências para os efeitos do cliente e manda ao servidor (se conectado). */
    public static void sincronizar() {
        load();
        var c = br.com.amethystguardian.config.EfeitosConfig.CLIENTE;
        c.particulas = particulas; c.aura = aura;
        System.arraycopy(volumes, 0, c.volume, 0, Math.min(volumes.length, c.volume.length));
        try {
            if (net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking.canSend(br.com.amethystguardian.network.PrefsPayload.TYPE))
                net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking.send(new br.com.amethystguardian.network.PrefsPayload(particulas, volumes.clone(), pontosMapa ? br.com.amethystguardian.integracao.Minimapas.instalados() : 0));
        } catch (RuntimeException ignored) { }
    }

    // ------------------------------------------------------------------ slots de acessório
    public static final int ANCHOR_COUNT = 5;
    public static final int OFFSET_LIMIT = 400;

    private static int clampInt(String v, int def, int min, int max) {
        if (v == null) return def;
        try { return Math.max(min, Math.min(max, Integer.parseInt(v.trim()))); } catch (NumberFormatException e) { return def; }
    }

    public static boolean slotsVisible() { load(); return slotsVisible; }
    public static int slotAnchor() { load(); return slotAnchor; }
    public static boolean slotVertical() { load(); return slotVertical; }
    public static int slotOffsetX() { load(); return slotOffsetX; }
    public static int slotOffsetY() { load(); return slotOffsetY; }
    public static void toggleSlotsVisible() { load(); slotsVisible = !slotsVisible; save(); }
    public static void cycleSlotAnchor() { load(); slotAnchor = (slotAnchor + 1) % ANCHOR_COUNT; slotOffsetX = 0; slotOffsetY = 0; save(); }
    public static void toggleSlotVertical() { load(); slotVertical = !slotVertical; save(); }
    public static void moveSlots(int dx, int dy) {
        load();
        slotOffsetX = Math.max(-OFFSET_LIMIT, Math.min(OFFSET_LIMIT, slotOffsetX + dx));
        slotOffsetY = Math.max(-OFFSET_LIMIT, Math.min(OFFSET_LIMIT, slotOffsetY + dy));
        save();
    }
    public static void resetSlots() {
        load(); slotsVisible = true; slotAnchor = 0; slotVertical = true; slotOffsetX = 0; slotOffsetY = 0; save();
    }
}
