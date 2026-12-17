package br.com.amethystguardian.sound;

import br.com.amethystguardian.AmethystGuardianFabric;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.sounds.SoundEvent;

/** SFX próprios do Conjunto de Ametista (arquivos .ogg em assets/amethystguardian/sounds). */
public final class AmethystSounds {
    private AmethystSounds() {}

    private static SoundEvent register(String name) {
        Identifier id = Identifier.fromNamespaceAndPath(AmethystGuardianFabric.MOD_ID, name);
        return Registry.register(BuiltInRegistries.SOUND_EVENT, id, SoundEvent.createVariableRangeEvent(id));
    }

    public static final SoundEvent ARCANE_CAST = register("arcane_cast");
    public static final SoundEvent CRYSTAL_HIT = register("crystal_hit");
    public static final SoundEvent ORB_HEAL = register("orb_heal");
    public static final SoundEvent TOME_SPIKES = register("tome_spikes");
    public static final SoundEvent TOTEM_SHATTER = register("totem_shatter");
    public static final SoundEvent BRAZIER_AMBIENT = register("brazier_ambient");
    public static final SoundEvent THRONE_SIT = register("throne_sit");
    public static final SoundEvent AMETHYST_CONSUME = register("amethyst_consume");
    public static final SoundEvent SHIELD_BLOCK = register("shield_block");

    // Colosso de Ametista (chefe) — os demais sons dele são do próprio Minecraft (golem de ferro, devastador, ametista)
    public static final SoundEvent COLOSSUS_SLAM = register("colossus_slam");
    public static final SoundEvent COLOSSUS_SWIPE = register("colossus_swipe");
    public static final SoundEvent COLOSSUS_CAST = register("colossus_cast");
    public static final SoundEvent CRYSTAL_FALL = register("crystal_fall");
    public static final SoundEvent COLOSSUS_SHATTER = register("colossus_shatter");
    public static final SoundEvent COLOSSUS_SUMMON = register("colossus_summon");
    public static final SoundEvent COLOSSUS_EMERGE = register("colossus_emerge");
    public static final SoundEvent COLOSSUS_RITUAL = register("colossus_ritual");

    // Foice de Ametista
    public static final SoundEvent SCYTHE_SWING = register("scythe_swing");
    public static final SoundEvent SCYTHE_SPIN = register("scythe_spin");
    public static final SoundEvent SCYTHE_HUM = register("scythe_hum");
    public static final SoundEvent SCYTHE_IMPACT = register("scythe_impact");
    public static final SoundEvent SCYTHE_RESONANCE = register("scythe_resonance");
    public static final SoundEvent SCYTHE_ASSEMBLE = register("scythe_assemble");
    public static final SoundEvent SCYTHE_BREAK = register("scythe_break");

    /** Carrega a classe (registra os sons). */
    public static void init() {}
}
