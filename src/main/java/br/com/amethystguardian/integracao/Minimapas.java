package br.com.amethystguardian.integracao;

import br.com.amethystguardian.config.EfeitosConfig;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.Level;

/**
 * Mods de minimapa (1.9.13), sem depender deles: o servidor manda no chat a linha de "compartilhar ponto" no formato
 * que cada mapa reconhece e transforma em botão de adicionar ponto (waypoint).
 * <ul>
 *   <li>Xaero's Minimap: {@code xaero-waypoint:Nome:N:x:y:z:cor:false:0:Internal-overworld-waypoints}</li>
 *   <li>JourneyMap e VoxelMap: {@code [name:"Nome", x:1, y:2, z:3, dim:minecraft:overworld]}</li>
 * </ul>
 * Só manda o formato dos mapas que o jogador tem (o cliente avisa ao entrar), para não sujar o chat de quem não usa.
 * As criaturas e o Guardião já aparecem no radar desses mapas sozinhos, como qualquer criatura.
 */
public final class Minimapas {
    public static final int XAERO = 1, JOURNEYMAP = 2, VOXELMAP = 4;
    private Minimapas() {}

    /** (cliente) quais mods de minimapa estão instalados */
    public static int instalados() {
        FabricLoader f = FabricLoader.getInstance();
        int m = 0;
        if (f.isModLoaded("xaerominimap") || f.isModLoaded("xaerominimapfair") || f.isModLoaded("xaeroworldmap")) m |= XAERO;
        if (f.isModLoaded("journeymap")) m |= JOURNEYMAP;
        if (f.isModLoaded("voxelmap")) m |= VOXELMAP;
        return m;
    }

    /** nome do ponto no idioma do jogador (português ou inglês; o resto usa inglês) */
    public static String nome(ServerPlayer jogador, String pt, String en) {
        String lingua = jogador.clientInformation().language();
        return lingua != null && lingua.startsWith("pt") ? pt : en;
    }

    /** Manda o ponto ao jogador, se ele tiver algum mapa. cor: 0-15 (paleta do Xaero; 13 = roxo). */
    public static void enviarPonto(ServerPlayer jogador, String nome, BlockPos pos, ResourceKey<Level> dim, int cor) {
        int m = EfeitosConfig.de(jogador).mapas;
        if (m == 0) return;
        String limpo = nome.replace(":", "").replace("\"", "").replace("]", "");
        if ((m & XAERO) != 0) {
            String sufixo = dim == Level.NETHER ? "the-nether" : dim == Level.END ? "the-end" : "overworld";
            String inicial = limpo.isEmpty() ? "A" : limpo.substring(0, 1).toUpperCase();
            jogador.sendSystemMessage(Component.literal("xaero-waypoint:" + limpo + ":" + inicial + ":" + pos.getX() + ":" + pos.getY() + ":" + pos.getZ()
                    + ":" + cor + ":false:0:Internal-" + sufixo + "-waypoints").withStyle(ChatFormatting.GRAY));
        }
        if ((m & (JOURNEYMAP | VOXELMAP)) != 0) {
            jogador.sendSystemMessage(Component.literal("[name:\"" + limpo + "\", x:" + pos.getX() + ", y:" + pos.getY() + ", z:" + pos.getZ()
                    + ", dim:" + dim.identifier() + "]").withStyle(ChatFormatting.GRAY));
        }
    }
}
