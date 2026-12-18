package com.terraformersmc.modmenu.api;

/** Cópia mínima da API do Mod Menu só para compilar; NÃO vai para o .jar (ver build.gradle). */
public interface ModMenuApi {
    default ConfigScreenFactory<?> getModConfigScreenFactory() { return screen -> null; }
}
