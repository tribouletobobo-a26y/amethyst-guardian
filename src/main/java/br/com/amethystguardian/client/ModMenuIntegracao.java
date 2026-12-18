package br.com.amethystguardian.client;

import com.terraformersmc.modmenu.api.ConfigScreenFactory;
import com.terraformersmc.modmenu.api.ModMenuApi;

/** Mod Menu: o botão "Configurar" do mod abre a central de configurações (só é carregado se o Mod Menu estiver instalado). */
public final class ModMenuIntegracao implements ModMenuApi {
    @Override
    public ConfigScreenFactory<?> getModConfigScreenFactory() {
        return ConfigScreen::new;
    }
}
