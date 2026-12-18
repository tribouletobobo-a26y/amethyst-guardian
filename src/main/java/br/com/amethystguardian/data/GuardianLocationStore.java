package br.com.amethystguardian.data;

import br.com.amethystguardian.entity.AmethystGuardianEntity;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.storage.LevelResource;

import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Properties;
import java.util.UUID;

/** Persiste a última posição conhecida do companheiro fora dos dados do chunk. */
public final class GuardianLocationStore {
    private static final String FILE_NAME = "amethystguardian_locations.properties";
    private static final Properties CACHE = new Properties();
    private static Path loadedFor;

    private GuardianLocationStore() {}

    private static Path file(MinecraftServer server) {
        return server.getWorldPath(LevelResource.ROOT).resolve("data").resolve(FILE_NAME);
    }

    private static synchronized Properties load(MinecraftServer server) {
        Path path = file(server);
        if (loadedFor != null && loadedFor.equals(path)) return CACHE;
        CACHE.clear();
        try {
            Files.createDirectories(path.getParent());
            if (Files.exists(path)) {
                try (InputStream in = Files.newInputStream(path)) { CACHE.load(in); }
            }
            loadedFor = path;
        } catch (IOException exception) {
            loadedFor = path;
            System.err.println("[Amethyst Guardian] Não foi possível ler a localização salva: " + exception.getMessage());
        }
        return CACHE;
    }

    public static synchronized void save(AmethystGuardianEntity guardian) {
        if (!(guardian.level() instanceof net.minecraft.server.level.ServerLevel level)) return;
        if (!(guardian.getOwner() instanceof Player owner)) return;
        MinecraftServer server = level.getServer();
        Properties properties = load(server);
        String value = level.dimension().identifier() + "," + guardian.blockPosition().getX() + ","
                + guardian.blockPosition().getY() + "," + guardian.blockPosition().getZ();
        properties.setProperty(owner.getUUID().toString(), value);
        Path path = file(server);
        Path temp = path.resolveSibling(FILE_NAME + ".tmp");
        try {
            Files.createDirectories(path.getParent());
            try (OutputStream out = Files.newOutputStream(temp)) {
                properties.store(out, "Última localização conhecida dos Amethyst Guardians");
            }
            try {
                Files.move(temp, path, java.nio.file.StandardCopyOption.REPLACE_EXISTING,
                        java.nio.file.StandardCopyOption.ATOMIC_MOVE);
            } catch (IOException atomicFailure) {
                Files.move(temp, path, java.nio.file.StandardCopyOption.REPLACE_EXISTING);
            }
        } catch (IOException exception) {
            System.err.println("[Amethyst Guardian] Não foi possível salvar a localização: " + exception.getMessage());
        }
    }

    public static synchronized void reportTo(ServerPlayer player) {
        // Em Minecraft 26.3, obtenha o servidor pelo ServerLevel do jogador.
        if (!(player.level() instanceof net.minecraft.server.level.ServerLevel serverLevel)) return;
        Properties properties = load(serverLevel.getServer());
        String value = properties.getProperty(player.getUUID().toString());
        if (value == null || value.isBlank()) {
            player.sendSystemMessage(net.minecraft.network.chat.Component.literal(
                    "§dAmethyst Guardian: ainda não existe uma localização salva. Aguarde alguns segundos perto dele para registrar a posição."));
            return;
        }
        String[] parts = value.split(",", -1);
        if (parts.length != 4) {
            player.sendSystemMessage(net.minecraft.network.chat.Component.literal(
                    "§cAmethyst Guardian: o registro de localização está inválido."));
            return;
        }
        player.sendSystemMessage(net.minecraft.network.chat.Component.literal(
                "§dAmethyst Guardian — última posição salva (pode estar desatualizada):\n§fDimensão: "
                        + parts[0] + "\nX: " + parts[1] + " Y: " + parts[2] + " Z: " + parts[3]));
        try {
            var dim = net.minecraft.resources.ResourceKey.create(net.minecraft.core.registries.Registries.DIMENSION, net.minecraft.resources.Identifier.parse(parts[0]));
            var pos = new net.minecraft.core.BlockPos(Integer.parseInt(parts[1].trim()), Integer.parseInt(parts[2].trim()), Integer.parseInt(parts[3].trim()));
            br.com.amethystguardian.integracao.Minimapas.enviarPonto(player, br.com.amethystguardian.integracao.Minimapas.nome(player, "Guardião de Ametista", "Amethyst Guardian"), pos, dim, 13);
        } catch (RuntimeException ignored) { }
    }
}
