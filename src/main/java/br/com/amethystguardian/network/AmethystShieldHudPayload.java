package br.com.amethystguardian.network;

import br.com.amethystguardian.AmethystGuardianFabric;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.Identifier;

/** Estado autoritativo das duas cargas do Escudo de Ametista enviado pelo servidor. */
public record AmethystShieldHudPayload(int charges, int cooldownTicks) implements CustomPacketPayload {
    public static final Type<AmethystShieldHudPayload> TYPE = new Type<>(
            Identifier.fromNamespaceAndPath(AmethystGuardianFabric.MOD_ID, "amethyst_shield_hud")
    );

    public static final StreamCodec<RegistryFriendlyByteBuf, AmethystShieldHudPayload> CODEC =
            StreamCodec.composite(
                    ByteBufCodecs.VAR_INT, AmethystShieldHudPayload::charges,
                    ByteBufCodecs.VAR_INT, AmethystShieldHudPayload::cooldownTicks,
                    AmethystShieldHudPayload::new
            );

    public static AmethystShieldHudPayload of(int charges, int cooldownTicks) {
        return new AmethystShieldHudPayload(charges, cooldownTicks);
    }

    @Override
    public Type<? extends CustomPacketPayload> type() { return TYPE; }
}
