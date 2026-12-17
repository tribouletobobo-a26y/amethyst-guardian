package br.com.amethystguardian.network;

import br.com.amethystguardian.AmethystGuardianFabric;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.Identifier;

/** Cliente → servidor: clique num slot de acessório (0 anel, 1 bracelete, 2 amuleto). */
public record AccessorySlotPayload(int slot) implements CustomPacketPayload {
    public static final Type<AccessorySlotPayload> TYPE = new Type<>(
            Identifier.fromNamespaceAndPath(AmethystGuardianFabric.MOD_ID, "accessory_slot_click"));
    public static final StreamCodec<RegistryFriendlyByteBuf, AccessorySlotPayload> CODEC =
            StreamCodec.composite(ByteBufCodecs.VAR_INT, AccessorySlotPayload::slot, AccessorySlotPayload::new);
    @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
}
