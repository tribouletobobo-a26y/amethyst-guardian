package br.com.amethystguardian.network;

import br.com.amethystguardian.AmethystGuardianFabric;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.Identifier;

/** Cliente → servidor (1.9.12): nível de gráficos (partículas) e volume de cada categoria de som deste jogador. */
public record PrefsPayload(int particulas, float[] volumes) implements CustomPacketPayload {
    public static final Type<PrefsPayload> TYPE = new Type<>(Identifier.fromNamespaceAndPath(AmethystGuardianFabric.MOD_ID, "prefs"));
    public static final StreamCodec<RegistryFriendlyByteBuf, PrefsPayload> CODEC = StreamCodec.of(
            (buf, p) -> { buf.writeVarInt(p.particulas()); buf.writeVarInt(p.volumes().length); for (float v : p.volumes()) buf.writeFloat(v); },
            buf -> { int n = buf.readVarInt(); int k = Math.min(16, buf.readVarInt()); float[] v = new float[k]; for (int i = 0; i < k; i++) v[i] = buf.readFloat(); return new PrefsPayload(n, v); });
    @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
}
