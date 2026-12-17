package br.com.amethystguardian.network;

import br.com.amethystguardian.AmethystGuardianFabric;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.Identifier;

/** Server-authoritative companion command: 0=follow, 1=stay, 3=locate, 4=open inventory, 5=rename. */
public record GuardianCommandPayload(int entityId, int action, String text) implements CustomPacketPayload {
    public GuardianCommandPayload(int entityId, int action) { this(entityId, action, ""); }
    public static final Type<GuardianCommandPayload> TYPE = new Type<>(
            Identifier.fromNamespaceAndPath(AmethystGuardianFabric.MOD_ID, "guardian_command"));
    public static final StreamCodec<RegistryFriendlyByteBuf, GuardianCommandPayload> CODEC =
            StreamCodec.composite(ByteBufCodecs.VAR_INT, GuardianCommandPayload::entityId,
                    ByteBufCodecs.VAR_INT, GuardianCommandPayload::action,
                    ByteBufCodecs.STRING_UTF8, GuardianCommandPayload::text, GuardianCommandPayload::new);
    @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
}
