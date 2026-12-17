package br.com.amethystguardian.network;

import br.com.amethystguardian.AmethystGuardianFabric;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.Identifier;

/** Servidor → cliente: quais slots de acessório estão ocupados (bit 0 anel, 1 bracelete, 2 amuleto). */
public record AccessorySyncPayload(int mask) implements CustomPacketPayload {
    public static final Type<AccessorySyncPayload> TYPE = new Type<>(
            Identifier.fromNamespaceAndPath(AmethystGuardianFabric.MOD_ID, "accessory_sync"));
    public static final StreamCodec<RegistryFriendlyByteBuf, AccessorySyncPayload> CODEC =
            StreamCodec.composite(ByteBufCodecs.VAR_INT, AccessorySyncPayload::mask, AccessorySyncPayload::new);
    @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
}
