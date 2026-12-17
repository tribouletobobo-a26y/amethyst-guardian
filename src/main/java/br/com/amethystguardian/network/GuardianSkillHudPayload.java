package br.com.amethystguardian.network;

import br.com.amethystguardian.AmethystGuardianFabric;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.Identifier;

import java.util.ArrayList;
import java.util.List;

/** Servidor → dono: recargas restantes/máximas (ticks) de cada habilidade e os ranks aprendidos (3 bits por slot). */
public record GuardianSkillHudPayload(List<Integer> remaining, List<Integer> maximum, int ranks)
        implements CustomPacketPayload {
    public static final Type<GuardianSkillHudPayload> TYPE = new Type<>(
            Identifier.fromNamespaceAndPath(AmethystGuardianFabric.MOD_ID, "guardian_skill_hud"));
    public static final StreamCodec<RegistryFriendlyByteBuf, GuardianSkillHudPayload> CODEC =
            StreamCodec.composite(
                    ByteBufCodecs.VAR_INT.apply(ByteBufCodecs.list()), GuardianSkillHudPayload::remaining,
                    ByteBufCodecs.VAR_INT.apply(ByteBufCodecs.list()), GuardianSkillHudPayload::maximum,
                    ByteBufCodecs.VAR_INT, GuardianSkillHudPayload::ranks,
                    GuardianSkillHudPayload::new);

    public static GuardianSkillHudPayload of(int[] remaining, int[] maximum, int ranks) {
        List<Integer> r = new ArrayList<>(), m = new ArrayList<>();
        for (int v : remaining) r.add(v);
        for (int v : maximum) m.add(v);
        return new GuardianSkillHudPayload(r, m, ranks);
    }

    @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
}
