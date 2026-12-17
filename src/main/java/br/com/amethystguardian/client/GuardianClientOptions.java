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
