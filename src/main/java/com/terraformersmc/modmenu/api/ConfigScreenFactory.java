package com.terraformersmc.modmenu.api;

import net.minecraft.client.gui.screens.Screen;

/** Cópia mínima da API do Mod Menu só para compilar; NÃO vai para o .jar (ver build.gradle). */
@FunctionalInterface
public interface ConfigScreenFactory<S extends Screen> {
    S create(Screen parent);
}
