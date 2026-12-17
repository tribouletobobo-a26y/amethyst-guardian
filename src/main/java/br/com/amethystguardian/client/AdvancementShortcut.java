package br.com.amethystguardian.client;

import br.com.amethystguardian.AmethystGuardianFabric;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.advancements.AdvancementsScreen;
import net.minecraft.client.multiplayer.ClientAdvancements;
import net.minecraft.resources.Identifier;

import java.lang.reflect.Method;

/** Abre a tela de conquistas do Minecraft já na aba "Ametista" (tecla J ou botão do Grimório). */
public final class AdvancementShortcut {
    private AdvancementShortcut() {}

    public static void open(Minecraft mc) {
        if (mc.player == null) return;
        ClientAdvancements adv = mc.player.connection.getAdvancements();
        // Seleciona a aba do mod; feito por reflexão para não quebrar se o nome dos métodos mudar.
        try {
            Identifier root = Identifier.fromNamespaceAndPath(AmethystGuardianFabric.MOD_ID, "ametista/root");
            Object holder = null;
            for (Method m : adv.getClass().getMethods())
                if (m.getName().equals("get") && m.getParameterCount() == 1 && m.getParameterTypes()[0] == Identifier.class)
                    holder = m.invoke(adv, root);
            if (holder != null)
                for (Method m : adv.getClass().getMethods())
                    if (m.getName().equals("setSelectedTab") && m.getParameterCount() == 2) m.invoke(adv, holder, true);
        } catch (Throwable ignored) { }
        mc.gui.setScreen(new AdvancementsScreen(adv));
    }
}
