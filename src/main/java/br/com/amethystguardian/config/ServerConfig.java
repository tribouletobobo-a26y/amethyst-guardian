package br.com.amethystguardian.config;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import net.fabricmc.loader.api.FabricLoader;

import java.io.Reader;
import java.io.Writer;
import java.nio.file.Files;
import java.nio.file.Path;

/**
 * Regras do jogo do mod (1.9.12), em config/amethystguardian.json. Valem para o servidor (no mundo de um jogador, o
 * próprio jogo é o servidor e a tela de configurações edita direto). Valores em porcentagem (100 = normal).
 */
public final class ServerConfig {
    public int vidaCriaturas = 100;        // vida das criaturas do santuário
    public int danoCriaturas = 100;        // dano das criaturas do santuário (golpes, flechas, rajadas)
    public int vidaColosso = 100;
    public int danoColosso = 100;
    public boolean criaturasDormem = true; // IA para quando não há jogador por perto
    public int raioSono = 48;              // blocos
    public int buscaBussola = 100;         // alcance da Bússola do Santuário, em chunks
    public int esperaBussola = 3;          // segundos entre buscas
    public boolean tracasSomem = true;     // traças invocadas se desfazem depois de ~30 s

    public static ServerConfig ATUAL = new ServerConfig();
    private static final Gson GSON = new GsonBuilder().setPrettyPrinting().create();
    private static Path arquivo() { return FabricLoader.getInstance().getConfigDir().resolve("amethystguardian.json"); }

    public static void carregar() {
        try {
            Path f = arquivo();
            if (Files.exists(f)) try (Reader r = Files.newBufferedReader(f)) { ServerConfig c = GSON.fromJson(r, ServerConfig.class); if (c != null) ATUAL = c; }
            ATUAL.limitar();
            salvar();
        } catch (Exception e) {
            System.err.println("[Amethyst Guardian] não consegui ler config/amethystguardian.json, usando o padrão: " + e);
            ATUAL = new ServerConfig();
        }
    }

    public static void salvar() {
        try {
            Files.createDirectories(arquivo().getParent());
            try (Writer w = Files.newBufferedWriter(arquivo())) { GSON.toJson(ATUAL, w); }
        } catch (Exception e) {
            System.err.println("[Amethyst Guardian] não consegui salvar config/amethystguardian.json: " + e);
        }
    }

    public void limitar() {
        vidaCriaturas = clamp(vidaCriaturas, 25, 400); danoCriaturas = clamp(danoCriaturas, 25, 400);
        vidaColosso = clamp(vidaColosso, 25, 400); danoColosso = clamp(danoColosso, 25, 400);
        raioSono = clamp(raioSono, 16, 128); buscaBussola = clamp(buscaBussola, 20, 200); esperaBussola = clamp(esperaBussola, 0, 60);
    }
    private static int clamp(int v, int a, int b) { return Math.max(a, Math.min(b, v)); }

    /** dano de uma criatura do santuário, já com o multiplicador */
    public static float danoCriatura(float base) { return base * ATUAL.danoCriaturas / 100.0F; }
    public static float danoChefe(float base) { return base * ATUAL.danoColosso / 100.0F; }
}
