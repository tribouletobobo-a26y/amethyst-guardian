package br.com.amethystguardian.client;

import br.com.amethystguardian.config.EfeitosConfig;
import br.com.amethystguardian.config.ServerConfig;
import br.com.amethystguardian.entity.AmethystGuardianEntity;
import com.mojang.blaze3d.platform.InputConstants;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.KeyEvent;
import net.minecraft.network.chat.Component;

import java.util.List;
import java.util.function.IntConsumer;

/**
 * Central de configurações do Amethyst Guardian (1.9.12). Abre pelo botão "Amethyst Guardian" do menu ESC (ou pela
 * tecla de configurações), funciona SEM ter um Guardião, e reúne:
 * Gráficos (Baixo/Médio/Alto/Fabuloso), Sons (volume por categoria), Teclas (todas as do mod), Interface,
 * Jogo (regras do servidor; editáveis no mundo de um jogador) e o atalho para o menu do Guardião.
 */
public final class ConfigScreen extends Screen {
    private enum Aba { INICIO, GRAFICOS, SONS, TECLAS, INTERFACE, JOGO }
    private final Screen parent;
    private Aba aba = Aba.INICIO;
    private KeyMapping esperando;
    private int pagina;
    private String aviso = "";

    public ConfigScreen(Screen parent) {
        super(Component.literal("Configurações - Amethyst Guardian"));
        this.parent = parent;
    }

    private static String sn(boolean b) { return b ? "Sim" : "Não"; }
    private Button botao(String txt, Button.OnPress acao, int x, int y, int w) {
        return addRenderableWidget(Button.builder(Component.literal(txt), acao).bounds(x, y, w, 20).build());
    }
    private void ir(Aba a) { aba = a; pagina = 0; esperando = null; aviso = ""; rebuildWidgets(); }

    @Override
    protected void init() {
        int cx = this.width / 2, y = 44, w = 230, x = cx - w / 2;
        switch (aba) {
            case INICIO -> {
                botao("Gráficos...", b -> ir(Aba.GRAFICOS), x, y, w); y += 24;
                botao("Sons...", b -> ir(Aba.SONS), x, y, w); y += 24;
                botao("Teclas...", b -> ir(Aba.TECLAS), x, y, w); y += 24;
                botao("Interface...", b -> ir(Aba.INTERFACE), x, y, w); y += 24;
                botao("Jogo (regras do mundo)...", b -> ir(Aba.JOGO), x, y, w); y += 30;
                botao("Abrir menu do Guardião", b -> abrirGuardiao(), x, y, w); y += 24;
                botao("Abrir Grimório", b -> this.minecraft.gui.setScreen(new GrimoireScreen()), x, y, w); y += 30;
                botao("Pronto", b -> onClose(), cx - 50, y, 100);
            }
            case GRAFICOS -> {
                botao("Qualidade: " + GuardianClientOptions.PRESETS[GuardianClientOptions.preset()],
                        b -> { GuardianClientOptions.aplicarPreset((Math.min(3, GuardianClientOptions.preset()) + 1) % 4); rebuildWidgets(); }, x, y, w); y += 30;
                botao("Partículas: " + EfeitosConfig.NIVEIS[GuardianClientOptions.particulas()], b -> { GuardianClientOptions.cycleParticulas(); rebuildWidgets(); }, x, y, w); y += 22;
                botao("Brilho no escuro: " + sn(GuardianClientOptions.brilho()), b -> { GuardianClientOptions.toggleBrilho(); rebuildWidgets(); }, x, y, w); y += 22;
                botao("Brilho da armadura pulsando: " + sn(GuardianClientOptions.pulso()), b -> { GuardianClientOptions.togglePulso(); rebuildWidgets(); }, x, y, w); y += 22;
                botao("Efeitos das armaduras: " + sn(GuardianClientOptions.vfxArmadura()), b -> { GuardianClientOptions.toggleVfxArmadura(); rebuildWidgets(); }, x, y, w); y += 22;
                botao("Brilhos nas criaturas: " + sn(GuardianClientOptions.aura()), b -> { GuardianClientOptions.toggleAura(); rebuildWidgets(); }, x, y, w); y += 22;
                String[] nv = {"Baixos", "Médios", "Altos"};
                botao("Efeitos do Guardião: " + nv[Math.max(0, Math.min(2, GuardianClientOptions.vfxLevel()))], b -> { GuardianClientOptions.cycleVfxGuardiao(); rebuildWidgets(); }, x, y, w); y += 30;
                botao("Voltar", b -> ir(Aba.INICIO), cx - 50, y, 100);
            }
            case SONS -> {
                for (EfeitosConfig.Cat c : EfeitosConfig.Cat.values()) {
                    int i = c.ordinal();
                    botao("-", b -> { GuardianClientOptions.cycleVolume(i, -10); rebuildWidgets(); }, x, y, 20);
                    botao(c.nome + ": " + Math.round(GuardianClientOptions.volume(i) * 100) + "%", b -> { GuardianClientOptions.cycleVolume(i, 10); rebuildWidgets(); }, x + 22, y, w - 44);
                    botao("+", b -> { GuardianClientOptions.cycleVolume(i, 10); rebuildWidgets(); }, x + w - 20, y, 20);
                    y += 22;
                }
                y += 4;
                botao("Sons do menu do Guardião: " + sn(GuardianClientOptions.menuSounds()), b -> { GuardianClientOptions.toggleMenuSounds(); rebuildWidgets(); }, x, y, w); y += 30;
                botao("Voltar", b -> ir(Aba.INICIO), cx - 50, y, 100);
            }
            case TECLAS -> {
                List<KeyMapping> teclas = AmethystGuardianClient.allKeys();
                int porPagina = Math.max(4, (this.height - 110) / 22);
                int paginas = Math.max(1, (teclas.size() + porPagina - 1) / porPagina);
                pagina = Math.min(pagina, paginas - 1);
                int largura = Math.min(360, this.width - 20), lx = cx - largura / 2;
                for (int k = pagina * porPagina; k < Math.min(teclas.size(), (pagina + 1) * porPagina); k++) {
                    KeyMapping m = teclas.get(k);
                    boolean conflito = !m.isUnbound() && teclas.stream().anyMatch(o -> o != m && o.same(m))
                            || !m.isUnbound() && java.util.Arrays.stream(this.minecraft.options.keyMappings).anyMatch(o -> o != m && !teclas.contains(o) && o.same(m));
                    String nome = (m == esperando) ? "> pressione uma tecla <" : (conflito ? "§c" : "") + m.getTranslatedKeyMessage().getString();
                    botao(nome, b -> { esperando = m; rebuildWidgets(); }, lx + largura - 150, y, 104);
                    botao("Padrão", b -> { m.setKey(m.getDefaultKey()); salvarTeclas(); }, lx + largura - 44, y, 44);
                    y += 22;
                }
                y += 6;
                if (paginas > 1) {
                    botao("<", b -> { pagina = (pagina + paginas - 1) % paginas; rebuildWidgets(); }, cx - 120, y, 30);
                    botao(">", b -> { pagina = (pagina + 1) % paginas; rebuildWidgets(); }, cx + 90, y, 30);
                }
                botao("Restaurar todas", b -> { for (KeyMapping m : teclas) m.setKey(m.getDefaultKey()); salvarTeclas(); }, cx - 85, y, 80);
                botao("Voltar", b -> ir(Aba.INICIO), cx + 5, y, 80);
            }
            case INTERFACE -> {
                botao("Barra de habilidades do Guardião: " + sn(GuardianClientOptions.skillHud()), b -> { GuardianClientOptions.toggleSkillHud(); rebuildWidgets(); }, x, y, w); y += 22;
                botao("Cargas do Escudo de Ametista: " + sn(GuardianClientOptions.shieldHud()), b -> { GuardianClientOptions.toggleShieldHud(); rebuildWidgets(); }, x, y, w); y += 22;
                botao("Prévia animada no menu do Guardião: " + sn(GuardianClientOptions.previewAnimation()), b -> { GuardianClientOptions.togglePreviewAnimation(); rebuildWidgets(); }, x, y, w); y += 22;
                int mapas = br.com.amethystguardian.integracao.Minimapas.instalados();
                Button bm = botao("Pontos no minimapa: " + (mapas == 0 ? "nenhum minimapa instalado" : sn(GuardianClientOptions.pontosMapa())),
                        b -> { GuardianClientOptions.togglePontosMapa(); rebuildWidgets(); }, x, y, w);
                bm.active = mapas != 0; y += 22;
                botao("Slots de acessórios...", b -> this.minecraft.gui.setScreen(new AccessorySlotsSettingsScreen(this)), x, y, w); y += 30;
                botao("Restaurar tudo (gráficos, sons, interface)", b -> { GuardianClientOptions.restaurarTudo(); rebuildWidgets(); }, x, y, w); y += 30;
                botao("Voltar", b -> ir(Aba.INICIO), cx - 50, y, 100);
            }
            case JOGO -> {
                ServerConfig c = ServerConfig.ATUAL;
                boolean pode = this.minecraft.hasSingleplayerServer();
                y = linha(x, y, w, pode, "Vida das criaturas do santuário", c.vidaCriaturas, "%", v -> c.vidaCriaturas = v, 25, 400, 25);
                y = linha(x, y, w, pode, "Dano das criaturas do santuário", c.danoCriaturas, "%", v -> c.danoCriaturas = v, 25, 400, 25);
                y = linha(x, y, w, pode, "Vida do Colosso", c.vidaColosso, "%", v -> c.vidaColosso = v, 25, 400, 25);
                y = linha(x, y, w, pode, "Dano do Colosso", c.danoColosso, "%", v -> c.danoColosso = v, 25, 400, 25);
                Button dorme = botao("Criaturas dormem longe do jogador: " + sn(c.criaturasDormem), b -> { c.criaturasDormem = !c.criaturasDormem; salvarJogo(); }, x, y, w);
                dorme.active = pode; y += 22;
                y = linha(x, y, w, pode, "Distância para acordar", c.raioSono, " blocos", v -> c.raioSono = v, 16, 128, 8);
                y = linha(x, y, w, pode, "Alcance da Bússola", c.buscaBussola * 16, " blocos", v -> c.buscaBussola = v / 16, 320, 3200, 320);
                y = linha(x, y, w, pode, "Espera da Bússola", c.esperaBussola, " s", v -> c.esperaBussola = v, 0, 60, 1);
                Button tracas = botao("Traças invocadas somem em ~30 s: " + sn(c.tracasSomem), b -> { c.tracasSomem = !c.tracasSomem; salvarJogo(); }, x, y, w);
                tracas.active = pode; y += 28;
                botao("Voltar", b -> ir(Aba.INICIO), cx - 50, y, 100);
            }
        }
    }

    /** linha com "-  Nome: valor  +" para um número do config do servidor */
    private int linha(int x, int y, int w, boolean pode, String nome, int valor, String un, IntConsumer muda, int min, int max, int passo) {
        Button menos = botao("-", b -> { muda.accept(Math.max(min, valor - passo)); salvarJogo(); }, x, y, 20);
        Button meio = botao(nome + ": " + valor + un, b -> { muda.accept(valor + passo > max ? min : valor + passo); salvarJogo(); }, x + 22, y, w - 44);
        Button mais = botao("+", b -> { muda.accept(Math.min(max, valor + passo)); salvarJogo(); }, x + w - 20, y, 20);
        menos.active = meio.active = mais.active = pode;
        return y + 22;
    }

    private void salvarJogo() { ServerConfig.ATUAL.limitar(); ServerConfig.salvar(); rebuildWidgets(); }
    private void salvarTeclas() { KeyMapping.resetMapping(); this.minecraft.options.save(); esperando = null; rebuildWidgets(); }

    private void abrirGuardiao() {
        Minecraft mc = this.minecraft;
        if (mc.player == null || mc.level == null) { aviso = "Entre num mundo para abrir o menu do Guardião."; return; }
        AmethystGuardianEntity g = AmethystGuardianClient.guardiaoCarregado(mc);
        if (g != null) { mc.gui.setScreen(new AmethystGuardianScreen(g)); return; }
        aviso = "Seu Guardião não está por perto (ou você ainda não tem um). A posição dele aparece no chat.";
        AmethystGuardianClient.pedirLocalizacao();
    }

    @Override
    public boolean keyPressed(KeyEvent event) {
        if (esperando != null) {
            if (event.isEscape()) esperando.setKey(InputConstants.UNKNOWN);   // ESC deixa a tecla sem atalho
            else esperando.setKey(InputConstants.getKey(event));
            salvarTeclas();
            return true;
        }
        return super.keyPressed(event);
    }

    @Override
    public void extractRenderState(GuiGraphicsExtractor g, int mouseX, int mouseY, float partialTick) {
        super.extractRenderState(g, mouseX, mouseY, partialTick);
        int cx = this.width / 2;
        String titulo = switch (aba) {
            case INICIO -> "AMETHYST GUARDIAN"; case GRAFICOS -> "GRÁFICOS"; case SONS -> "SONS"; case TECLAS -> "TECLAS";
            case INTERFACE -> "INTERFACE"; case JOGO -> "JOGO";
        };
        g.centeredText(this.font, "§l" + titulo, cx, 14, 0xFFE4B8FF);
        String sub = switch (aba) {
            case INICIO -> "Configurações do mod (não precisa ter um Guardião)";
            case GRAFICOS -> "Baixo / Médio / Alto / Fabuloso ajustam tudo; mexer num item vira Personalizado";
            case SONS -> "Volume dos sons do mod para você (clique: +10%, volta a 0 depois de 100%)";
            case TECLAS -> "Clique na tecla e aperte a nova (ESC deixa sem atalho). Vermelho = conflito";
            case INTERFACE -> "O que aparece na tela";
            case JOGO -> this.minecraft.hasSingleplayerServer() ? "Regras deste mundo (config/amethystguardian.json)"
                    : "Só o dono do servidor muda isto (config/amethystguardian.json no servidor)";
        };
        g.centeredText(this.font, sub, cx, 28, 0xFFB9A6CF);
        if (aba == Aba.TECLAS) {
            List<KeyMapping> teclas = AmethystGuardianClient.allKeys();
            int porPagina = Math.max(4, (this.height - 110) / 22);
            int largura = Math.min(360, this.width - 20), lx = cx - largura / 2, y = 44;
            for (int k = pagina * porPagina; k < Math.min(teclas.size(), (pagina + 1) * porPagina); k++) {
                String nome = Component.translatable(teclas.get(k).getName()).getString();
                if (this.font.width(nome) > largura - 156) nome = this.font.plainSubstrByWidth(nome, largura - 164) + "...";
                g.text(this.font, nome, lx, y + 6, 0xFFFFFFFF, true);
                y += 22;
            }
        }
        if (aba == Aba.JOGO && !this.minecraft.hasSingleplayerServer() && this.minecraft.player != null)
            g.centeredText(this.font, "Você está num servidor: os valores acima são os do seu arquivo local.", cx, this.height - 24, 0xFFFFD477);
        if (!aviso.isEmpty()) g.centeredText(this.font, aviso, cx, this.height - 14, 0xFFFFD477);
    }

    @Override
    public void onClose() {
        if (aba != Aba.INICIO) { ir(Aba.INICIO); return; }
        this.minecraft.gui.setScreen(parent);
    }
}
