package br.com.amethystguardian.config;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.protocol.game.ClientboundSoundPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import org.jetbrains.annotations.Nullable;

import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Efeitos do mod que respeitam as configurações de CADA jogador (1.9.12):
 * <ul>
 *   <li><b>partículas</b>: o servidor manda para cada jogador a quantidade do nível de gráficos dele
 *       (Baixo 25%, Médio 60%, Alto 100%, Fabuloso 140%);</li>
 *   <li><b>sons</b>: o servidor manda para cada jogador o som com o volume da categoria dele
 *       (criaturas, chefe, guardião, armas e magia, ritual, interface).</li>
 * </ul>
 * O cliente manda as preferências ao entrar e quando muda (PrefsPayload). Jogador sem o mod = Alto, volume 100%.
 */
public final class EfeitosConfig {
    private EfeitosConfig() {}

    public enum Cat {
        CRIATURAS("Criaturas do santuário"), CHEFE("Colosso"), GUARDIAO("Guardião"), ARMAS("Armas e magia"),
        RITUAL("Rituais e blocos"), INTERFACE("Interface");
        public final String nome;
        Cat(String nome) { this.nome = nome; }
    }

    public static final String[] NIVEIS = {"Baixo", "Médio", "Alto", "Fabuloso"};
    private static final float[] FATOR = {0.25F, 0.6F, 1.0F, 1.4F};

    /** Preferências de efeitos de um jogador. */
    public static final class Prefs {
        public int particulas = 2;                            // 0 Baixo .. 3 Fabuloso
        public boolean aura = false;
        public int mapas = 0;                                 // mods de minimapa do jogador (bits de Minimapas)                          // (só no cliente) brilhos em volta das criaturas
        public final float[] volume = new float[Cat.values().length];
        public Prefs() { java.util.Arrays.fill(volume, 1.0F); }
        public float fator() { return FATOR[Math.max(0, Math.min(3, particulas))]; }
        public float volume(Cat c) { return volume[c.ordinal()]; }
    }

    /** Preferências do próprio cliente (usadas nas partículas e sons que nascem no cliente). */
    public static final Prefs CLIENTE = new Prefs();
    private static final Prefs PADRAO = new Prefs();
    private static final Map<UUID, Prefs> JOGADORES = new ConcurrentHashMap<>();
    private static final RandomSource RNG = RandomSource.create();

    public static void definir(UUID jogador, int particulas, float[] volumes, int mapas) {
        Prefs p = new Prefs();
        p.mapas = mapas;
        p.particulas = Math.max(0, Math.min(3, particulas));
        for (int i = 0; i < p.volume.length && i < volumes.length; i++) p.volume[i] = Math.max(0.0F, Math.min(1.0F, volumes[i]));
        JOGADORES.put(jogador, p);
    }
    public static void esquecer(UUID jogador) { JOGADORES.remove(jogador); }
    public static Prefs de(Player p) { return p == null ? PADRAO : JOGADORES.getOrDefault(p.getUUID(), PADRAO); }

    private static int quantos(int count, float fator) {
        float n = count * fator;
        int base = (int) n;
        return base + (RNG.nextFloat() < n - base ? 1 : 0);
    }

    // ---------------------------------------------------------------- partículas
    /** Igual a ServerLevel.sendParticles, mas cada jogador recebe a quantidade do nível de gráficos dele. */
    public static <T extends ParticleOptions> int particulas(ServerLevel sl, T tipo, double x, double y, double z, int count,
                                                             double dx, double dy, double dz, double velocidade) {
        int enviados = 0;
        for (ServerPlayer p : sl.players()) {
            float f = de(p).fator();
            int n = count == 0 ? (RNG.nextFloat() < Math.min(1.0F, f) ? 0 : -1) : quantos(count, f);
            if (n < 0 || (count > 0 && n == 0)) continue;
            if (sl.sendParticles(p, tipo, false, false, x, y, z, n, dx, dy, dz, velocidade)) enviados++;
        }
        return enviados;
    }

    /** Partícula que nasce no cliente (VFX da armadura, ritual, flechas): segue o nível de gráficos do cliente. */
    public static void particula(Level level, ParticleOptions tipo, double x, double y, double z, double dx, double dy, double dz) {
        int n = quantos(1, CLIENTE.fator());
        for (int i = 0; i < n; i++) level.addParticle(tipo, x, y, z, dx, dy, dz);
    }

    // ---------------------------------------------------------------- sons
    public static void som(Level level, @Nullable Player exceto, BlockPos pos, SoundEvent ev, SoundSource fonte, float vol, float tom, Cat c) {
        som(level, exceto, pos.getX() + 0.5D, pos.getY() + 0.5D, pos.getZ() + 0.5D, ev, fonte, vol, tom, c);
    }
    public static void som(Level level, @Nullable Player exceto, BlockPos pos, Holder<SoundEvent> ev, SoundSource fonte, float vol, float tom, Cat c) {
        som(level, exceto, pos, ev.value(), fonte, vol, tom, c);
    }
    public static void som(Level level, @Nullable Player exceto, double x, double y, double z, Holder<SoundEvent> ev, SoundSource fonte, float vol, float tom, Cat c) {
        som(level, exceto, x, y, z, ev.value(), fonte, vol, tom, c);
    }
    /** Igual a level.playSound(exceto, x, y, z, ...), mas cada jogador ouve com o volume da categoria dele. */
    public static void som(Level level, @Nullable Player exceto, double x, double y, double z, SoundEvent ev, SoundSource fonte, float vol, float tom, Cat c) {
        if (!(level instanceof ServerLevel sl)) {
            level.playSound(exceto, x, y, z, ev, fonte, vol * CLIENTE.volume(c), tom);
            return;
        }
        double alcance = ev.getRange(vol);
        Holder<SoundEvent> h = BuiltInRegistries.SOUND_EVENT.wrapAsHolder(ev);
        long semente = sl.getRandom().nextLong();
        for (ServerPlayer p : sl.players()) {
            if (p == exceto) continue;
            if (p.distanceToSqr(x, y, z) > alcance * alcance) continue;
            float v = vol * de(p).volume(c);
            if (v <= 0.001F) continue;
            p.connection.send(new ClientboundSoundPacket(h, fonte, x, y, z, v, tom, semente));
        }
    }
}
