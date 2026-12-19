
package br.com.amethystguardian;

import br.com.amethystguardian.entity.AmethystGuardianEntity;
import br.com.amethystguardian.entity.AmethystBoltEntity;
import br.com.amethystguardian.network.GuardianCommandPayload;
import br.com.amethystguardian.network.GuardianSkillPayload;
import br.com.amethystguardian.network.GuardianSkillHudPayload;
import br.com.amethystguardian.entity.GuardianProgression;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.server.level.ServerPlayer;
import br.com.amethystguardian.menu.GuardianInventoryMenu;
import net.fabricmc.fabric.api.networking.v1.PayloadTypeRegistry;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;

import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.fabricmc.fabric.api.event.player.UseEntityCallback;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.phys.AABB;

import net.minecraft.core.Registry;
import net.minecraft.core.Holder;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.flag.FeatureFlags;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.particles.SimpleParticleType;
import net.fabricmc.fabric.api.particle.v1.FabricParticleTypes;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.network.chat.Component;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public final class AmethystGuardianFabric implements ModInitializer {

    public static final String MOD_ID = "amethystguardian";

    public static final MenuType<GuardianInventoryMenu> GUARDIAN_INVENTORY_MENU = Registry.register(
            BuiltInRegistries.MENU,
            Identifier.fromNamespaceAndPath(MOD_ID, "guardian_inventory"),
            new MenuType<>(GuardianInventoryMenu::new, FeatureFlags.DEFAULT_FLAGS)
    );

    public static final Holder<MobEffect> AMETHYST_SHIELD_EFFECT = Registry.registerForHolder(
            BuiltInRegistries.MOB_EFFECT,
            Identifier.fromNamespaceAndPath(MOD_ID, "amethyst_shield"),
            new AmethystShieldMobEffect()
    );

    /**
     * MobEffect tem construtor protegido no Minecraft 26.3.
     * A subclasse pública permite registrar o efeito customizado corretamente.
     */
    private static final class AmethystShieldMobEffect extends MobEffect {
        private AmethystShieldMobEffect() {
            super(MobEffectCategory.BENEFICIAL, 0xB879E8);
        }
    }

    public static final Logger LOGGER =
            LoggerFactory.getLogger(MOD_ID);

    // Partículas VFX próprias do Amethyst Guardian (não são texturas vanilla).
    public static final SimpleParticleType AMETHYST_SPARKLE = Registry.register(
            BuiltInRegistries.PARTICLE_TYPE,
            Identifier.fromNamespaceAndPath(MOD_ID, "amethyst_sparkle"),
            FabricParticleTypes.simple()
    );
    public static final SimpleParticleType AMETHYST_FLARE = Registry.register(
            BuiltInRegistries.PARTICLE_TYPE,
            Identifier.fromNamespaceAndPath(MOD_ID, "amethyst_flare"),
            FabricParticleTypes.simple()
    );
    public static final SimpleParticleType AMETHYST_SHARD = Registry.register(
            BuiltInRegistries.PARTICLE_TYPE,
            Identifier.fromNamespaceAndPath(MOD_ID, "amethyst_shard"),
            FabricParticleTypes.simple()
    );

    public static final SimpleParticleType AMETHYST_GLOW = Registry.register(
            BuiltInRegistries.PARTICLE_TYPE,
            Identifier.fromNamespaceAndPath(MOD_ID, "amethyst_glow"),
            FabricParticleTypes.simple()
    );
    public static final SimpleParticleType AMETHYST_RUNE = Registry.register(
            BuiltInRegistries.PARTICLE_TYPE,
            Identifier.fromNamespaceAndPath(MOD_ID, "amethyst_rune"),
            FabricParticleTypes.simple()
    );

    public static final EntityType<AmethystGuardianEntity> AMETHYST_GUARDIAN =
            Registry.register(
                    BuiltInRegistries.ENTITY_TYPE,
                    Identifier.fromNamespaceAndPath(
                            MOD_ID,
                            "amethyst_guardian"
                    ),
                    EntityType.Builder.<AmethystGuardianEntity>of(
                            AmethystGuardianEntity::new,
                            MobCategory.CREATURE
                    )
                    .sized(0.50F, 0.85F)
                    .build(
                            ResourceKey.create(
                                    Registries.ENTITY_TYPE,
                                    Identifier.fromNamespaceAndPath(
                                            MOD_ID,
                                            "amethyst_guardian"
                                    )
                            )
                    )
            );

    public static final EntityType<AmethystBoltEntity> AMETHYST_BOLT =
            Registry.register(
                    BuiltInRegistries.ENTITY_TYPE,
                    Identifier.fromNamespaceAndPath(
                            MOD_ID,
                            "amethyst_bolt"
                    ),
                    EntityType.Builder.<AmethystBoltEntity>of(
                            AmethystBoltEntity::new,
                            MobCategory.MISC
                    )
                    .sized(0.25F, 0.25F)
                    .clientTrackingRange(6)
                    .updateInterval(10)
                    .build(
                            ResourceKey.create(
                                    Registries.ENTITY_TYPE,
                                    Identifier.fromNamespaceAndPath(
                                            MOD_ID,
                                            "amethyst_bolt"
                                    )
                            )
                    )
            );

    public static final Block CRYSTAL_ESSENCE = Registry.register(
            BuiltInRegistries.BLOCK,
            Identifier.fromNamespaceAndPath(MOD_ID, "crystal_essence"),
            new br.com.amethystguardian.block.CrystalEssenceBlock(BlockBehaviour.Properties.of()
                    .setId(ResourceKey.create(
                            Registries.BLOCK,
                            Identifier.fromNamespaceAndPath(MOD_ID, "crystal_essence")
                    ))
                    .strength(1.5F)
                    .lightLevel(state -> 11)
                    .noOcclusion())
    );

    public static final Item CRYSTAL_ESSENCE_ITEM = Registry.register(
            BuiltInRegistries.ITEM,
            Identifier.fromNamespaceAndPath(MOD_ID, "crystal_essence"),
            new BlockItem(CRYSTAL_ESSENCE, new Item.Properties().setId(
                    ResourceKey.create(
                            Registries.ITEM,
                            Identifier.fromNamespaceAndPath(MOD_ID, "crystal_essence")
                    )
            ))
    );

    public static boolean validSummoningAltar(Level level, BlockPos essencePos) {
        BlockPos center = essencePos.below();
        if (!level.getBlockState(center).is(Blocks.BUDDING_AMETHYST)) return false;
        int[][] sides = {{1,0},{-1,0},{0,1},{0,-1}};
        for (int[] d : sides) {
            if (!level.getBlockState(center.offset(d[0], 0, d[1])).is(Blocks.AMETHYST_BLOCK)) return false;
        }
        for (int x : new int[]{-1,1}) {
            for (int z : new int[]{-1,1}) {
                if (!level.getBlockState(center.offset(x, 0, z)).is(Blocks.QUARTZ_BLOCK)) return false;
            }
        }
        return true;
    }

    /** Guardião vivo do jogador mais próximo dentro do raio, ou null. */
    public static AmethystGuardianEntity findOwnedGuardian(Player player, double radius) {
        return player.level().getEntitiesOfClass(
                AmethystGuardianEntity.class, player.getBoundingBox().inflate(radius),
                g -> g.isAlive() && g.isOwnedBy(player)
        ).stream().min((a, b) -> Double.compare(a.distanceToSqr(player), b.distanceToSqr(player))).orElse(null);
    }

    public static String modeMessage(int mode) {
        return switch (mode) {
            case AmethystGuardianEntity.MODE_AGGRESSIVE -> "§dAmethyst Guardian: §fAgressivo §7(caça ameaças perto de você).";
            case AmethystGuardianEntity.MODE_DEFENSIVE -> "§dAmethyst Guardian: §fDefensivo §7(só ataca quem ameaça você).";
            default -> "§dAmethyst Guardian: §fFicando §7neste local.";
        };
    }

    @Override
    public void onInitialize() {
        br.com.amethystguardian.command.GuardianCommands.register();
        br.com.amethystguardian.item.AmethystItems.init();
        br.com.amethystguardian.sound.AmethystSounds.init();
        br.com.amethystguardian.block.WardenAmethystBlocks.init();
        br.com.amethystguardian.item.WardenAmethystItems.init();
        br.com.amethystguardian.item.AmethystScytheItem.init();
        br.com.amethystguardian.item.AccessorySlots.init();
        br.com.amethystguardian.boss.ColossusBoss.init();
        br.com.amethystguardian.criatura.SanctuaryCreatures.init();
        br.com.amethystguardian.criatura.SanctuaryTest.init();
        br.com.amethystguardian.item.ToolActions.init();
        net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents.END_SERVER_TICK.register(br.com.amethystguardian.block.SummonCeremony::tickAll);

        // Escudo de Ametista: duas cargas bloqueiam dois golpes completos no dono.
        // O evento é autoritativo no servidor para impedir dessincronização e exploits.
        ServerLivingEntityEvents.ALLOW_DAMAGE.register((living, source, amount) -> {
            if (!(living instanceof net.minecraft.server.level.ServerPlayer player)) return true;
            if (source.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) return true;
            // Somente dano causado por entidades: ataques corpo a corpo e projéteis.
            // Queda, fogo, sufocamento, lava e demais fontes ambientais passam normalmente.
            if (source.getEntity() == null && source.getDirectEntity() == null) return true;
            var nearby = player.level().getEntitiesOfClass(
                    AmethystGuardianEntity.class, player.getBoundingBox().inflate(256.0D),
                    guardian -> guardian.isAlive() && guardian.isOwnedBy(player)
            );
            AmethystGuardianEntity guardian = nearby.stream()
                    .min((a, b) -> Double.compare(a.distanceToSqr(player), b.distanceToSqr(player)))
                    .orElse(null);
            return guardian == null || !guardian.tryConsumeAmethystShieldCharge(player);
        });

        PayloadTypeRegistry.serverboundPlay().register(GuardianCommandPayload.TYPE, GuardianCommandPayload.CODEC);
        PayloadTypeRegistry.clientboundPlay().register(
                br.com.amethystguardian.network.AmethystShieldHudPayload.TYPE,
                br.com.amethystguardian.network.AmethystShieldHudPayload.CODEC
        );
        PayloadTypeRegistry.serverboundPlay().register(GuardianSkillPayload.TYPE, GuardianSkillPayload.CODEC);
        // (1.9.12) preferências de gráficos e sons de cada jogador; regras do jogo em config/amethystguardian.json
        br.com.amethystguardian.config.ServerConfig.carregar();
        PayloadTypeRegistry.serverboundPlay().register(br.com.amethystguardian.network.PrefsPayload.TYPE, br.com.amethystguardian.network.PrefsPayload.CODEC);
        ServerPlayNetworking.registerGlobalReceiver(br.com.amethystguardian.network.PrefsPayload.TYPE, (payload, context) ->
                br.com.amethystguardian.config.EfeitosConfig.definir(context.player().getUUID(), payload.particulas(), payload.volumes(), payload.mapas()));
        net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents.DISCONNECT.register((handler, server) ->
                br.com.amethystguardian.config.EfeitosConfig.esquecer(handler.getPlayer().getUUID()));
        PayloadTypeRegistry.clientboundPlay().register(GuardianSkillHudPayload.TYPE, GuardianSkillHudPayload.CODEC);

        // Habilidades e atalho de seguir/ficar: o servidor localiza o Guardião do jogador (até 64 blocos).
        ServerPlayNetworking.registerGlobalReceiver(GuardianSkillPayload.TYPE, (payload, context) ->
                context.server().execute(() -> {
                    ServerPlayer player = context.player();
                    AmethystGuardianEntity guardian = findOwnedGuardian(player, 64.0D);
                    if (guardian == null) {
                        player.sendSystemMessage(Component.literal("§dAmethyst Guardian: §7nenhum companheiro por perto."));
                        return;
                    }
                    if (payload.slot() == GuardianSkillPayload.TOGGLE_FOLLOW) {
                        guardian.setAiMode((guardian.getAiMode() + 1) % 3);
                        player.sendSystemMessage(Component.literal(modeMessage(guardian.getAiMode())));
                        return;
                    }
                    guardian.tryCastSkill(player, payload.slot());
                }));

        // XP: mortes causadas pelo Guardião (100%) ou pelo dono com o Guardião por perto (50%).
        ServerLivingEntityEvents.AFTER_DEATH.register((entity, source) -> {
            if (entity.level().isClientSide()) return;
            int xp = GuardianProgression.killXp(entity);
            if (xp <= 0) return;
            Entity attacker = source.getEntity();
            if (attacker instanceof AmethystGuardianEntity g && g.isTame()) {
                g.addGuardianXp(xp);
            } else if (attacker instanceof ServerPlayer p && entity instanceof Enemy) {
                AmethystGuardianEntity g = findOwnedGuardian(p, 32.0D);
                if (g != null) g.addGuardianXp(Math.max(1, xp / 2));
            }
        });

        // XP: minerar ametista perto do Guardião.
        net.fabricmc.fabric.api.event.player.PlayerBlockBreakEvents.AFTER.register((world, player, pos, state, be) -> {
            if (world.isClientSide() || !(player instanceof ServerPlayer sp)) return;
            int xp = 0;
            if (state.is(Blocks.AMETHYST_CLUSTER) || state.is(Blocks.BUDDING_AMETHYST)) xp = 5;
            else if (state.is(Blocks.LARGE_AMETHYST_BUD) || state.is(Blocks.MEDIUM_AMETHYST_BUD)
                    || state.is(Blocks.SMALL_AMETHYST_BUD) || state.is(Blocks.AMETHYST_BLOCK)) xp = 2;
            if (xp == 0) return;
            AmethystGuardianEntity g = findOwnedGuardian(sp, 32.0D);
            if (g != null) g.addGuardianXp(xp);
        });

        ServerPlayNetworking.registerGlobalReceiver(GuardianCommandPayload.TYPE, (payload, context) -> {
            // Executa a alteração no thread principal do servidor.
            context.server().execute(() -> {
                var player = context.player();
                if (payload.action() == 3) {
                    br.com.amethystguardian.data.GuardianLocationStore.reportTo(player);
                    return;
                }
                var entity = player.level().getEntity(payload.entityId());
                if (!(entity instanceof AmethystGuardianEntity guardian)) return;
                if (!guardian.isAlive() || !guardian.isOwnedBy(player)) return;
                // (1.10.0) árvore de classes: 60..74 aprende um talento, 80 redefine. Vale a qualquer distância
                // (a tela abre sempre que o Guardião estiver carregado).
                int classe = payload.action() - 60;
                if (classe >= 0 && classe < br.com.amethystguardian.entity.GuardianClassTree.COUNT) {
                    String motivo = guardian.classNodeBlockReason(classe);
                    if (motivo != null || !guardian.tryLearnClassNode(classe)) {
                        player.sendSystemMessage(Component.literal("§dAmethyst Guardian: §7"
                                + (motivo != null ? motivo : "não foi possível aprender esse talento agora.")));
                    } else {
                        var node = br.com.amethystguardian.entity.GuardianClassTree.get(classe);
                        player.sendSystemMessage(Component.literal("§dAmethyst Guardian aprendeu §f" + node.displayName()
                                + "§d. Classe: §f" + guardian.getClassName() + "§d."));
                    }
                    return;
                }
                if (payload.action() == 80) {
                    guardian.resetClassTree();
                    player.sendSystemMessage(Component.literal("§dAmethyst Guardian: pontos de classe redefinidos."));
                    return;
                }
                if (!guardian.closerThan(player, 8.0D)) return;
                if (payload.action() == 4) {
                    player.openMenu(new SimpleMenuProvider(
                            (syncId, inventory, menuPlayer) -> new GuardianInventoryMenu(syncId, inventory, guardian),
                            GuardianInventoryMenu.title()
                    ));
                    return;
                }
                if (payload.action() >= 30 && payload.action() < 30 + br.com.amethystguardian.entity.GuardianSkills.COUNT) {
                    int slot = payload.action() - 30;
                    if (!guardian.tryUpgradeSkill(slot)) {
                        player.sendSystemMessage(Component.literal(
                                "§dAmethyst Guardian: §7não é possível melhorar essa habilidade agora."));
                    }
                    return;
                }
                if (payload.action() >= 50 && payload.action() <= 52) {
                    guardian.setAiMode(payload.action() - 50);
                    player.sendSystemMessage(Component.literal(modeMessage(guardian.getAiMode())));
                    return;
                }
                if (payload.action() == 53) { guardian.setAutoSkills(!guardian.isAutoSkills()); return; }
                if (payload.action() == 54) { guardian.setAutoBuffs(!guardian.isAutoBuffs()); return; }
                if (payload.action() == 40) {
                    guardian.resetSkills();
                    player.sendSystemMessage(Component.literal("§dAmethyst Guardian: pontos de habilidade redefinidos."));
                    return;
                }
                if (payload.action() == 5) {
                    String requestedName = payload.text() == null ? "" : payload.text().strip();
                    if (requestedName.isEmpty()) {
                        guardian.setCustomName(null);
                    } else {
                        if (requestedName.length() > 32) requestedName = requestedName.substring(0, 32);
                        guardian.setCustomName(Component.literal(requestedName));
                    }
                    player.sendSystemMessage(Component.literal("§dNome do Guardião atualizado."));
                    return;
                }
                if (payload.action() == 0) guardian.setFollowProtectMode(true);
                else if (payload.action() == 1) guardian.setFollowProtectMode(false);
                else if (payload.action() == 2) guardian.setFollowProtectMode(!guardian.isFollowProtectMode());
                else return;

                player.sendSystemMessage(Component.literal(
                        guardian.isFollowProtectMode()
                                ? "§dAmethyst Guardian: Seguindo e protegendo você."
                                : "§dAmethyst Guardian: Ficou neste local."
                ));
            });
        });

        UseBlockCallback.EVENT.register((player, level, hand, hit) -> {
            BlockPos clicked = hit.getBlockPos();
            if (!level.getBlockState(clicked).is(CRYSTAL_ESSENCE)) return InteractionResult.PASS;
            if (level.isClientSide()) return InteractionResult.SUCCESS;
            if (!player.getItemInHand(hand).is(Items.AMETHYST_SHARD)) {
                player.sendSystemMessage(Component.literal("§dSegure um fragmento de ametista para ativar a Essência de Cristal."));
                return InteractionResult.FAIL;
            }
            if (!validSummoningAltar(level, clicked)) {
                player.sendSystemMessage(Component.literal("§cO altar está incompleto. Verifique os blocos ao redor da ametista-brotante."));
                return InteractionResult.FAIL;
            }
            var existing = level.getEntitiesOfClass(AmethystGuardianEntity.class, player.getBoundingBox().inflate(256.0D), g -> g.isAlive() && g.isOwnedBy(player));
            if (!existing.isEmpty()) {
                player.sendSystemMessage(Component.literal("§dVocê já possui um Amethyst Guardian vivo."));
                return InteractionResult.FAIL;
            }
            if (br.com.amethystguardian.block.SummonCeremony.isActive(clicked)) return InteractionResult.FAIL;
            if (!(level instanceof ServerLevel serverLevel) || !(player instanceof ServerPlayer serverPlayer)) return InteractionResult.FAIL;
            if (!player.getAbilities().instabuild) player.getItemInHand(hand).shrink(1);
            br.com.amethystguardian.block.SummonCeremony.start(serverLevel, clicked, serverPlayer);
            return InteractionResult.SUCCESS;
        });

        FabricDefaultAttributeRegistry.register(
                AMETHYST_GUARDIAN,
                AmethystGuardianEntity.createAttributes()
        );

        // Quando o proprietário renasce, recupera o Guardião carregado na mesma dimensão.
        // O vínculo/domesticação continua salvo no próprio animal; não criamos duplicatas.
        ServerPlayerEvents.AFTER_RESPAWN.register((oldPlayer, newPlayer, alive) -> {
            var searchBox = newPlayer.getBoundingBox().inflate(256.0D);
            var guardians = newPlayer.level().getEntitiesOfClass(
                    AmethystGuardianEntity.class,
                    searchBox,
                    guardian -> guardian.isAlive() && guardian.isOwnedBy(newPlayer)
            );
            if (!guardians.isEmpty()) {
                AmethystGuardianEntity guardian = guardians.get(0);
                double angle = newPlayer.getYRot() * (Math.PI / 180.0D);
                double x = newPlayer.getX() - Math.sin(angle) * 1.8D;
                double z = newPlayer.getZ() + Math.cos(angle) * 1.8D;
                guardian.getNavigation().stop();
                guardian.teleportTo(x, newPlayer.getY(), z);
                guardian.setDeltaMovement(0.0D, 0.0D, 0.0D);
                guardian.setTarget(null);
            }
        });

        UseEntityCallback.EVENT.register(
                (player, level, hand, entity, hitResult) -> {

                    if (!(entity instanceof AmethystGuardianEntity guardian)) {
                        return InteractionResult.PASS;
                    }

                    if (level.isClientSide()) {
                        return InteractionResult.SUCCESS;
                    }

                    // A criatura não é domesticada com ametista: o vínculo é
                    // criado pelo ritual (bindTo). /summon usa vínculo automático
                    // temporário com o jogador mais próximo para facilitar testes.
                    if (guardian.isOwnedBy(player)) {
                        // A interação não alterna mais formas; a criatura é sempre alada.
                        return InteractionResult.PASS;
                    }

                    return InteractionResult.FAIL;
                }
        );

        LOGGER.info(
                "Amethyst Guardian: entidade, vínculo e forma alada permanente registrados."
        );
    }
}
