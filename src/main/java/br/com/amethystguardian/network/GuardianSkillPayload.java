package br.com.amethystguardian.network;

import br.com.amethystguardian.AmethystGuardianFabric;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.Identifier;

/** Cliente → servidor: usar a habilidade do slot (0..4) ou, com slot 15, alternar o modo da IA. */
public record GuardianSkillPayload(int slot) implements CustomPacketPayload {
    public static final int TOGGLE_FOLLOW = 15;
    public static final Type<GuardianSkillPayload> TYPE = new Type<>(
            Identifier.fromNamespaceAndPath(AmethystGuardianFabric.MOD_ID, "guardian_skill"));
    public static final StreamCodec<RegistryFriendlyByteBuf, GuardianSkillPayload> CODEC =
            StreamCodec.composite(ByteBufCodecs.VAR_INT, GuardianSkillPayload::slot, GuardianSkillPayload::new);
    @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
}
