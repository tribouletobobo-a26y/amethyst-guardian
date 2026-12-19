package br.com.amethystguardian.client;

import br.com.amethystguardian.AmethystGuardianFabric;
import br.com.amethystguardian.entity.AmethystGuardianEntity;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.PauseScreen;
import net.fabricmc.fabric.api.client.screen.v1.ScreenEvents;
import net.fabricmc.fabric.api.client.screen.v1.Screens;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.entity.ThrownItemRenderer;
import net.fabricmc.fabric.api.client.keymapping.v1.KeyMappingHelper;
import net.fabricmc.fabric.api.client.particle.v1.ParticleProviderRegistry;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.rendering.v1.hud.HudElementRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.hud.VanillaHudElements;
import br.com.amethystguardian.network.AmethystShieldHudPayload;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import br.com.amethystguardian.network.GuardianCommandPayload;
import br.com.amethystguardian.network.GuardianSkillPayload;
import br.com.amethystguardian.network.GuardianSkillHudPayload;
import br.com.amethystguardian.entity.GuardianSkills;
import br.com.amethystguardian.menu.GuardianInventoryMenu;
import net.minecraft.client.gui.screens.MenuScreens;
import net.minecraft.client.particle.EndRodParticle;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.rendering.v1.EntityRendererRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.LivingEntityRenderLayerRegistrationCallback;
import net.minecraft.client.renderer.entity.player.AvatarRenderer;

import com.mojang.blaze3d.platform.InputConstants;
import net.minecraft.resources.Identifier;

public final class AmethystGuardianClient implements ClientModInitializer {
    private static final KeyMapping.Category CATEGORY = KeyMapping.Category.register(
            Identifier.fromNamespaceAndPath(AmethystGuardianFabric.MOD_ID, "main")
    );
    private static KeyMapping openGuardianMenu;
    private static KeyMapping openGuardianInventory;
    private static KeyMapping toggleFollowKey;
    private static KeyMapping openGrimoireKey;
    private static KeyMapping openAdvancementsKey;
    private static KeyMapping openConfigKey;
    /** (1.10.0) Abre a árvore de classes do Guardião. Padrão: N (muda em Controles). */
    private static KeyMapping openClassTreeKey;
    private static final java.util.Set<String> DICAS = java.util.Set.of("crystallized_bone", "crystal_silk", "amethyst_dust",
            "phantom_essence", "geode_core", "guardian_whistle", "geode_hammer", "phantom_elixir");
    /** Uma tecla por habilidade (slot 0..4); todas reconfiguráveis em Controles ou no menu do Guardião. */
    private static final KeyMapping[] SKILL_KEYS = new KeyMapping[GuardianSkills.COUNT];
    private static final int[] SKILL_DEFAULT_KEYS = {
            InputConstants.KEY_Z, InputConstants.KEY_X, InputConstants.KEY_C, InputConstants.KEY_V, InputConstants.KEY_B,
            InputConstants.KEY_R, InputConstants.KEY_G
    };

    public static KeyMapping getSkillKey(int slot) {
        return slot >= 0 && slot < SKILL_KEYS.length ? SKILL_KEYS[slot] : null;
    }
    public static KeyMapping getToggleFollowKey() { return toggleFollowKey; }

    /** Todas as teclas do mod, na ordem exibida no menu (nome, tecla). */
    public static java.util.List<KeyMapping> allKeys() {
        java.util.List<KeyMapping> list = new java.util.ArrayList<>();
        for (KeyMapping k : SKILL_KEYS) if (k != null) list.add(k);
        if (toggleFollowKey != null) list.add(toggleFollowKey);
        if (openGuardianMenu != null) list.add(openGuardianMenu);
        if (openGuardianInventory != null) list.add(openGuardianInventory);
        if (openClassTreeKey != null) list.add(openClassTreeKey);
        if (openGrimoireKey != null) list.add(openGrimoireKey);
        if (openAdvancementsKey != null) list.add(openAdvancementsKey);
        if (openConfigKey != null) list.add(openConfigKey);
        return list;
    }

    public static KeyMapping getOpenGuardianMenuKey() { return openGuardianMenu; }
    public static KeyMapping getOpenGuardianInventoryKey() { return openGuardianInventory; }
    public static KeyMapping getOpenClassTreeKey() { return openClassTreeKey; }

    @Override
    public void onInitializeClient() {
        ArmorVfx.init();
        ParticleProviderRegistry.getInstance().register(
                AmethystGuardianFabric.AMETHYST_SPARKLE, EndRodParticle.Provider::new
        );
        ParticleProviderRegistry.getInstance().register(
                AmethystGuardianFabric.AMETHYST_FLARE, EndRodParticle.Provider::new
        );
        ParticleProviderRegistry.getInstance().register(
                AmethystGuardianFabric.AMETHYST_SHARD, EndRodParticle.Provider::new
        );
        ParticleProviderRegistry.getInstance().register(
                AmethystGuardianFabric.AMETHYST_GLOW, EndRodParticle.Provider::new
        );
        ParticleProviderRegistry.getInstance().register(
                AmethystGuardianFabric.AMETHYST_RUNE, EndRodParticle.Provider::new
        );
        EntityRendererRegistry.register(
                AmethystGuardianFabric.AMETHYST_GUARDIAN,
                AmethystGuardianRenderer::new
        );
        EntityRendererRegistry.register(
                AmethystGuardianFabric.AMETHYST_BOLT,
                ThrownItemRenderer::new
        );
        EntityRendererRegistry.register(
                br.com.amethystguardian.boss.ColossusBoss.AMETHYST_COLOSSUS,
                AmethystColossusRenderer::new
        );
        // criaturas do Santuário do Geodo (1.8.0)
        EntityRendererRegistry.register(br.com.amethystguardian.criatura.SanctuaryCreatures.AMETHYST_SKELETON,
                ctx -> new SanctuaryCreatureRenderer<>(ctx, "amethyst_skeleton", 0.5F));
        EntityRendererRegistry.register(br.com.amethystguardian.criatura.SanctuaryCreatures.GEODE_GOLEM,
                ctx -> new SanctuaryCreatureRenderer<>(ctx, "geode_golem", 0.85F, 0.78F));
        EntityRendererRegistry.register(br.com.amethystguardian.criatura.SanctuaryCreatures.CRYSTAL_SPIDER,
                ctx -> new SanctuaryCreatureRenderer<>(ctx, "crystal_spider", 0.7F, 0.75F));
        EntityRendererRegistry.register(br.com.amethystguardian.criatura.SanctuaryCreatures.AMETHYST_MITE,
                ctx -> new SanctuaryCreatureRenderer<>(ctx, "amethyst_mite", 0.3F));
        EntityRendererRegistry.register(br.com.amethystguardian.criatura.SanctuaryCreatures.PHANTOM_SENTINEL,
                ctx -> new SanctuaryCreatureRenderer<>(ctx, "phantom_sentinel", 0.35F, 0.82F));
        // Grimório: clique direito no item abre o livro-guia (somente no cliente).
        net.fabricmc.fabric.api.event.player.UseItemCallback.EVENT.register((player, world, hand) -> {
            if (world.isClientSide() && player.getItemInHand(hand).is(br.com.amethystguardian.item.WardenAmethystItems.GRIMOIRE)) {
                Minecraft.getInstance().gui.setScreen(new GrimoireScreen());
                return net.minecraft.world.InteractionResult.SUCCESS;
            }
            return net.minecraft.world.InteractionResult.PASS;
        });
        MenuScreens.register(AmethystGuardianFabric.GUARDIAN_INVENTORY_MENU, GuardianInventoryScreen::new);

        // Camada 3D persistente do Escudo de Ametista nos jogadores.
        // O renderizador consulta o efeito sincronizado pelo servidor e não desenha
        // a esfera na câmera em primeira pessoa do próprio jogador.
        LivingEntityRenderLayerRegistrationCallback.EVENT.register((entityType, renderer, helper, context) -> {
            if (renderer instanceof AvatarRenderer<?> avatarRenderer) {
                helper.register(new AmethystShieldRenderLayer(avatarRenderer));
                helper.register(new AmethystArmorRenderLayer(avatarRenderer));
            }
        });

        // HUD do Escudo de Ametista: desenhada imediatamente antes da hotbar.
        HudElementRegistry.attachElementBefore(
                VanillaHudElements.HOTBAR,
                Identifier.fromNamespaceAndPath(AmethystGuardianFabric.MOD_ID, "amethyst_shield_hud"),
                (graphics, tickCounter) -> AmethystShieldHud.render(graphics)
        );

        // O estado das cargas vem sempre do servidor; o cliente só desenha a HUD.
        ClientPlayNetworking.registerGlobalReceiver(AmethystShieldHudPayload.TYPE, (payload, context) ->
                context.client().execute(() ->
                        AmethystShieldHudState.update(payload.charges(), payload.cooldownTicks())
                )
        );

        openGuardianMenu = KeyMappingHelper.registerKeyMapping(new KeyMapping(
                "key.amethystguardian.open_menu",
                InputConstants.Type.KEYBOARD,
                InputConstants.KEY_U,
                CATEGORY
        ));
        openGuardianInventory = KeyMappingHelper.registerKeyMapping(new KeyMapping(
                "key.amethystguardian.open_inventory",
                InputConstants.Type.KEYBOARD,
                InputConstants.KEY_I,
                CATEGORY
        ));

        for (int i = 0; i < GuardianSkills.COUNT; i++) {
            SKILL_KEYS[i] = KeyMappingHelper.registerKeyMapping(new KeyMapping(
                    "key.amethystguardian.skill_" + (i + 1),
                    InputConstants.Type.KEYBOARD,
                    SKILL_DEFAULT_KEYS[i],
                    CATEGORY
            ));
        }
        openGrimoireKey = KeyMappingHelper.registerKeyMapping(new KeyMapping(
                "key.amethystguardian.open_grimoire",
                InputConstants.Type.KEYBOARD,
                InputConstants.KEY_K,
                CATEGORY
        ));
        openAdvancementsKey = KeyMappingHelper.registerKeyMapping(new KeyMapping(
                "key.amethystguardian.open_advancements",
                InputConstants.Type.KEYBOARD,
                InputConstants.KEY_J,
                CATEGORY
        ));
        openConfigKey = KeyMappingHelper.registerKeyMapping(new KeyMapping(
                "key.amethystguardian.open_config",
                InputConstants.Type.KEYBOARD,
                InputConstants.UNKNOWN.getValue(),
                CATEGORY
        ));
        openClassTreeKey = KeyMappingHelper.registerKeyMapping(new KeyMapping(
                "key.amethystguardian.open_class_tree",
                InputConstants.Type.KEYBOARD,
                InputConstants.KEY_N,
                CATEGORY
        ));
        toggleFollowKey = KeyMappingHelper.registerKeyMapping(new KeyMapping(
                "key.amethystguardian.toggle_follow",
                InputConstants.Type.KEYBOARD,
                InputConstants.KEY_H,
                CATEGORY
        ));

        // HUD das habilidades (ícones com tecla e recarga) e recepção do estado vindo do servidor.
        HudElementRegistry.attachElementBefore(
                VanillaHudElements.HOTBAR,
                Identifier.fromNamespaceAndPath(AmethystGuardianFabric.MOD_ID, "guardian_skill_hud"),
                (graphics, tickCounter) -> GuardianSkillHud.render(graphics)
        );
        ClientPlayNetworking.registerGlobalReceiver(GuardianSkillHudPayload.TYPE, (payload, context) ->
                context.client().execute(() ->
                        GuardianSkillHudState.update(payload.remaining(), payload.maximum(), payload.ranks())
                )
        );

        ClientPlayNetworking.registerGlobalReceiver(br.com.amethystguardian.network.AccessorySyncPayload.TYPE, (payload, context) ->
                context.client().execute(() -> AccessoryClientState.update(payload.mask())));

        net.fabricmc.fabric.api.client.networking.v1.ClientPlayConnectionEvents.DISCONNECT.register((handler, client) -> {
            AccessoryClientState.reset();
            GuardianSkillHudState.reset();
            AmethystShieldHudState.reset();
        });
        // (1.9.12) manda as preferências de partículas/volume ao entrar no mundo
        net.fabricmc.fabric.api.client.networking.v1.ClientPlayConnectionEvents.JOIN.register((handler, sender, client) ->
                client.execute(GuardianClientOptions::sincronizar));
        GuardianClientOptions.sincronizar();
        // (1.9.18) dica de uso nos materiais das criaturas e nos itens feitos com eles
        net.fabricmc.fabric.api.client.item.v1.ItemTooltipCallback.EVENT.register((stack, contexto, tipo, linhas) -> {
            var id = net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(stack.getItem());
            if (!id.getNamespace().equals(AmethystGuardianFabric.MOD_ID) || !DICAS.contains(id.getPath())) return;
            linhas.add(net.minecraft.network.chat.Component.translatable("tooltip.amethystguardian." + id.getPath())
                    .withStyle(net.minecraft.ChatFormatting.GRAY));
        });

        // Integração oficial da Fabric Screen API: sem mixins ou accessors.
        // O botão é adicionado depois da inicialização do menu de pausa.
        ScreenEvents.AFTER_INIT.register((client, screen, scaledWidth, scaledHeight) -> {
            // Atalho (ícone de mochila) para a mochila do Guardião, colado no canto inferior esquerdo do inventário.
            if (screen instanceof net.minecraft.client.gui.screens.inventory.InventoryScreen) {
                PetBagButton petBag = new PetBagButton(() -> openGuardianInventory(client));
                petBag.follow(screen);
                Screens.getWidgets(screen).add(petBag);
                // Slots de acessório (anel, bracelete, amuleto); posição configurável em Configurações → Slots de acessórios.
                for (int i = 0; i < AccessorySlotLayout.COUNT; i++) {
                    AccessorySlotButton slot = new AccessorySlotButton(i);
                    slot.follow(screen);
                    Screens.getWidgets(screen).add(slot);
                }
            }
            if (screen instanceof PauseScreen) {
                int buttonWidth = 200;
                int buttonX = (scaledWidth - buttonWidth) / 2;
                int buttonY = Math.max(8, scaledHeight - 34);
                Button guardianButton = Button.builder(
                        net.minecraft.network.chat.Component.literal("Amethyst Guardian"),
                        button -> client.gui.setScreen(new ConfigScreen(screen))
                ).bounds(buttonX, buttonY, buttonWidth, 20).build();
                Screens.getWidgets(screen).add(guardianButton);
            }
        });

        ClientTickEvents.END_CLIENT_TICK.register(client -> {
            if (client.player == null || client.level == null || client.gui.screen() != null) return;
            while (openGuardianMenu.consumeClick()) openGuardianScreen(client);
            while (openGuardianInventory.consumeClick()) openGuardianInventory(client);
            while (openClassTreeKey.consumeClick()) openClassTree(client);
            while (openGrimoireKey.consumeClick()) client.gui.setScreen(new GrimoireScreen());
            while (openAdvancementsKey.consumeClick()) AdvancementShortcut.open(client);
            while (openConfigKey.consumeClick()) client.gui.setScreen(new ConfigScreen(null));
            while (toggleFollowKey.consumeClick()) ClientPlayNetworking.send(new GuardianSkillPayload(GuardianSkillPayload.TOGGLE_FOLLOW));
            for (int i = 0; i < SKILL_KEYS.length; i++) {
                while (SKILL_KEYS[i].consumeClick()) ClientPlayNetworking.send(new GuardianSkillPayload(i));
            }
        });
    }

    private static void openGuardianInventory(Minecraft client) {
        if (client.player == null || client.level == null) return;
        AmethystGuardianEntity owned = client.level.getEntitiesOfClass(
                AmethystGuardianEntity.class,
                client.player.getBoundingBox().inflate(4096.0D),
                entity -> entity.isAlive() && entity.isOwnedBy(client.player)
        ).stream().min((a, b) -> Double.compare(
                a.distanceToSqr(client.player), b.distanceToSqr(client.player)
        )).orElse(null);
        if (owned != null) {
            ClientPlayNetworking.send(new GuardianCommandPayload(owned.getId(), 4));
        } else {
            client.player.sendSystemMessage(net.minecraft.network.chat.Component.literal(
                    "§dAmethyst Guardian: §7nenhum companheiro carregado por perto."
            ));
        }
    }

    /** Guardião do jogador carregado no cliente, em qualquer distância (ou, se a posse ainda não sincronizou, o domado mais perto). */
    public static AmethystGuardianEntity guardiaoCarregado(Minecraft client) {
        if (client.player == null || client.level == null) return null;
        var perto = java.util.Comparator.<AmethystGuardianEntity>comparingDouble(e -> e.distanceToSqr(client.player));
        AmethystGuardianEntity meu = client.level.getEntitiesOfClass(AmethystGuardianEntity.class,
                client.player.getBoundingBox().inflate(4096.0D),
                e -> e.isAlive() && e.isOwnedBy(client.player)).stream().min(perto).orElse(null);
        if (meu != null) return meu;
        return client.level.getEntitiesOfClass(AmethystGuardianEntity.class,
                client.player.getBoundingBox().inflate(16.0D),
                e -> e.isAlive() && e.isTame()).stream().min(perto).orElse(null);
    }

    /** Pede ao servidor a posição salva do Guardião (funciona com o chunk descarregado). */
    public static void pedirLocalizacao() {
        try { ClientPlayNetworking.send(new GuardianCommandPayload(-1, 3)); } catch (RuntimeException ignored) { }
    }

    /** (1.10.0) Abre a árvore de classes se o Guardião estiver carregado; senão informa onde ele está. */
    private static void openClassTree(Minecraft client) {
        if (client.player == null || client.level == null) return;
        AmethystGuardianEntity g = guardiaoCarregado(client);
        if (g != null) { client.gui.setScreen(new ClassTreeScreen(g, null)); return; }
        pedirLocalizacao();
    }

    /** Abre o menu do Guardião se ele estiver carregado (qualquer distância); senão informa onde ele está. */
    private static void openGuardianScreen(Minecraft client) {
        if (client.player == null || client.level == null) return;
        AmethystGuardianEntity g = guardiaoCarregado(client);
        if (g != null) { client.gui.setScreen(new AmethystGuardianScreen(g)); return; }
        pedirLocalizacao();
    }
}
