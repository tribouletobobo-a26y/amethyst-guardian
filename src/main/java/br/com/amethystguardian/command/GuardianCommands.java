package br.com.amethystguardian.command;

import br.com.amethystguardian.AmethystGuardianFabric;
import br.com.amethystguardian.entity.AmethystGuardianEntity;
import br.com.amethystguardian.entity.GuardianProgression;
import br.com.amethystguardian.entity.GuardianSkills;
import com.mojang.brigadier.arguments.BoolArgumentType;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.EntityArgument;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.phys.AABB;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * Comandos de operador: /amethystguardian (atalho /ag). Exigem permissão de operador (nível 2 / "gamemaster").
 *
 *   info [jogador]                    resumo do Guardião (nível, XP, vida, modo, habilidades, posição)
 *   list                              todos os Guardiões carregados e seus donos
 *   summon <jogador>                  cria um Guardião para o jogador (falha se já existir)
 *   remove <jogador>                  remove o Guardião do jogador
 *   tp <jogador>                      traz o Guardião até o dono
 *   heal <jogador>                    cura totalmente e limpa efeitos
 *   level <jogador> <1-50>            define o nível
 *   xp set|add <jogador> <n>          define / soma XP
 *   skill set <jogador> <1-7> <0-5>   define o rank de uma habilidade
 *   skill max|reset <jogador>         todas no rank máximo / devolve os pontos
 *   skill cast <jogador> <1-7>        força o uso de uma habilidade (ignora recarga)
 *   cooldown <jogador>                zera as recargas
 *   mode <jogador> aggressive|defensive|stay
 *   auto skills|buffs <jogador> <true|false>
 *   rename <jogador> <nome>
 *   backpack clear <jogador>          esvazia a mochila do Guardião
 *   invulnerable <jogador> <true|false>
 *   maxout <jogador>                  nível 50 + todas as habilidades no máximo
 */
public final class GuardianCommands {
    private GuardianCommands() {}

    public static void register() {
        CommandRegistrationCallback.EVENT.register((dispatcher, registryAccess, environment) -> {
            LiteralArgumentBuilder<CommandSourceStack> root = build("amethystguardian");
            dispatcher.register(root);
            dispatcher.register(build("ag"));
        });
    }

    // ------------------------------------------------------------------ permissão
    /** Permissão de operador (nível 2). Usa reflexão para aguentar a mudança de API de permissões entre versões. */
    private static boolean isOp(CommandSourceStack source) {
        try {
            var m = source.getClass().getMethod("hasPermission", int.class);
            return (boolean) m.invoke(source, 2);
        } catch (Throwable ignored) { }
        try {
            Object perms = source.getClass().getMethod("permissions").invoke(source);
            Class<?> pc = Class.forName("net.minecraft.server.permissions.Permissions");
            Object gm = pc.getField("COMMANDS_GAMEMASTER").get(null);
            for (var m : perms.getClass().getMethods()) {
                if (m.getName().equals("hasPermission") && m.getParameterCount() == 1) return (boolean) m.invoke(perms, gm);
            }
        } catch (Throwable ignored) { }
        return source.getEntity() == null; // último recurso: só console/command block
    }

    // ------------------------------------------------------------------ árvore
    private static LiteralArgumentBuilder<CommandSourceStack> build(String name) {
        return Commands.literal(name).requires(GuardianCommands::isOp)
                .executes(ctx -> help(ctx.getSource()))
                .then(Commands.literal("help").executes(ctx -> help(ctx.getSource())))
                .then(Commands.literal("list").executes(ctx -> list(ctx.getSource())))
                .then(Commands.literal("info")
                        .executes(ctx -> info(ctx.getSource(), ctx.getSource().getPlayerOrException()))
                        .then(Commands.argument("jogador", EntityArgument.player())
                                .executes(ctx -> info(ctx.getSource(), EntityArgument.getPlayer(ctx, "jogador")))))
                .then(Commands.literal("summon").then(Commands.argument("jogador", EntityArgument.player())
                        .executes(ctx -> summon(ctx.getSource(), EntityArgument.getPlayer(ctx, "jogador")))))
                .then(Commands.literal("remove").then(player().executes(ctx -> with(ctx, (g, p) -> {
                    g.discard();
                    return "Guardião de " + p.getName().getString() + " removido.";
                }))))
                .then(Commands.literal("tp").then(player().executes(ctx -> with(ctx, (g, p) -> {
                    g.getNavigation().stop();
                    g.teleportTo(p.getX(), p.getY(), p.getZ());
                    g.setDeltaMovement(0.0D, 0.0D, 0.0D);
                    return "Guardião levado até " + p.getName().getString() + ".";
                }))))
                .then(Commands.literal("heal").then(player().executes(ctx -> with(ctx, (g, p) -> {
                    g.adminHeal();
                    return "Guardião curado.";
                }))))
                .then(Commands.literal("level").then(player()
                        .then(Commands.argument("nivel", IntegerArgumentType.integer(1, GuardianProgression.MAX_LEVEL))
                                .executes(ctx -> {
                                    int n = IntegerArgumentType.getInteger(ctx, "nivel");
                                    return with(ctx, (g, p) -> { g.adminSetLevel(n); return "Nível definido para " + g.getGuardianLevel() + "."; });
                                }))))
                .then(Commands.literal("xp")
                        .then(Commands.literal("set").then(player().then(Commands.argument("xp", IntegerArgumentType.integer(0))
                                .executes(ctx -> {
                                    int n = IntegerArgumentType.getInteger(ctx, "xp");
                                    return with(ctx, (g, p) -> { g.adminSetXp(n); return "XP total = " + g.getGuardianXp() + " (nível " + g.getGuardianLevel() + ")."; });
                                }))))
                        .then(Commands.literal("add").then(player().then(Commands.argument("xp", IntegerArgumentType.integer(1))
                                .executes(ctx -> {
                                    int n = IntegerArgumentType.getInteger(ctx, "xp");
                                    return with(ctx, (g, p) -> { g.addGuardianXp(n); return "+" + n + " XP (nível " + g.getGuardianLevel() + ")."; });
                                })))))
                .then(Commands.literal("skill")
                        .then(Commands.literal("set").then(player()
                                .then(Commands.argument("habilidade", IntegerArgumentType.integer(1, GuardianSkills.COUNT))
                                        .then(Commands.argument("rank", IntegerArgumentType.integer(0, GuardianSkills.MAX_RANK))
                                                .executes(ctx -> {
                                                    int slot = IntegerArgumentType.getInteger(ctx, "habilidade") - 1;
                                                    int rank = IntegerArgumentType.getInteger(ctx, "rank");
                                                    return with(ctx, (g, p) -> {
                                                        g.adminSetSkillRank(slot, rank);
                                                        return GuardianSkills.get(slot).displayName() + " = rank " + g.getSkillRank(slot) + ".";
                                                    });
                                                })))))
                        .then(Commands.literal("max").then(player().executes(ctx -> with(ctx, (g, p) -> {
                            for (int i = 0; i < GuardianSkills.COUNT; i++) g.adminSetSkillRank(i, GuardianSkills.MAX_RANK);
                            return "Todas as habilidades no rank máximo.";
                        }))))
                        .then(Commands.literal("reset").then(player().executes(ctx -> with(ctx, (g, p) -> {
                            g.resetSkills();
                            return "Habilidades redefinidas (pontos devolvidos).";
                        }))))
                        .then(Commands.literal("cast").then(player()
                                .then(Commands.argument("habilidade", IntegerArgumentType.integer(1, GuardianSkills.COUNT))
                                        .executes(ctx -> {
                                            int slot = IntegerArgumentType.getInteger(ctx, "habilidade") - 1;
                                            return with(ctx, (g, p) -> g.adminCast(p, slot)
                                                    ? GuardianSkills.get(slot).displayName() + " lançada."
                                                    : "Não foi possível usar (rank 0 ou ação em andamento).");
                                        })))))
                .then(Commands.literal("cooldown").then(player().executes(ctx -> with(ctx, (g, p) -> {
                    g.adminResetCooldowns();
                    return "Recargas zeradas.";
                }))))
                .then(Commands.literal("mode").then(player()
                        .then(modeArg("aggressive", AmethystGuardianEntity.MODE_AGGRESSIVE))
                        .then(modeArg("defensive", AmethystGuardianEntity.MODE_DEFENSIVE))
                        .then(modeArg("stay", AmethystGuardianEntity.MODE_STAY))))
                .then(Commands.literal("auto")
                        .then(Commands.literal("skills").then(player().then(Commands.argument("ligado", BoolArgumentType.bool())
                                .executes(ctx -> {
                                    boolean on = BoolArgumentType.getBool(ctx, "ligado");
                                    return with(ctx, (g, p) -> { g.setAutoSkills(on); return "Habilidades automáticas: " + (on ? "ligadas" : "desligadas") + "."; });
                                }))))
                        .then(Commands.literal("buffs").then(player().then(Commands.argument("ligado", BoolArgumentType.bool())
                                .executes(ctx -> {
                                    boolean on = BoolArgumentType.getBool(ctx, "ligado");
                                    return with(ctx, (g, p) -> { g.setAutoBuffs(on); return "Buffs automáticos: " + (on ? "ligados" : "desligados") + "."; });
                                })))))
                .then(Commands.literal("rename").then(player().then(Commands.argument("nome", StringArgumentType.greedyString())
                        .executes(ctx -> {
                            String nome = StringArgumentType.getString(ctx, "nome").strip();
                            return with(ctx, (g, p) -> {
                                g.setCustomName(nome.isEmpty() ? null : Component.literal(nome));
                                return nome.isEmpty() ? "Nome removido." : "Renomeado para " + nome + ".";
                            });
                        }))))
                .then(Commands.literal("backpack").then(Commands.literal("clear").then(player().executes(ctx -> with(ctx, (g, p) -> {
                    g.adminClearStorage();
                    return "Mochila esvaziada.";
                })))))
                .then(Commands.literal("invulnerable").then(player().then(Commands.argument("ligado", BoolArgumentType.bool())
                        .executes(ctx -> {
                            boolean on = BoolArgumentType.getBool(ctx, "ligado");
                            return with(ctx, (g, p) -> { g.adminSetInvulnerable(on); return "Invulnerável: " + (on ? "sim" : "não") + "."; });
                        }))))
                .then(Commands.literal("maxout").then(player().executes(ctx -> with(ctx, (g, p) -> {
                    g.adminSetLevel(GuardianProgression.MAX_LEVEL);
                    for (int i = 0; i < GuardianSkills.COUNT; i++) g.adminSetSkillRank(i, GuardianSkills.MAX_RANK);
                    return "Guardião no nível máximo, com tudo no rank 5.";
                }))));
    }

    private static com.mojang.brigadier.builder.RequiredArgumentBuilder<CommandSourceStack, net.minecraft.commands.arguments.selector.EntitySelector> player() {
        return Commands.argument("jogador", EntityArgument.player());
    }

    private static LiteralArgumentBuilder<CommandSourceStack> modeArg(String literal, int mode) {
        return Commands.literal(literal).executes(ctx -> with(ctx, (g, p) -> {
            g.setAiMode(mode);
            return "Modo da IA: " + literal + ".";
        }));
    }

    // ------------------------------------------------------------------ utilitários
    private interface Action { String run(AmethystGuardianEntity guardian, ServerPlayer owner); }

    /** Resolve o jogador e o Guardião dele, executa a ação e responde com a mensagem devolvida. */
    private static int with(CommandContext<CommandSourceStack> ctx, Action action) throws CommandSyntaxException {
        CommandSourceStack src = ctx.getSource();
        ServerPlayer target = EntityArgument.getPlayer(ctx, "jogador");
        AmethystGuardianEntity guardian = find(target);
        if (guardian == null) {
            src.sendFailure(Component.literal("§c" + target.getName().getString() + " não tem um Guardião carregado. Use /ag summon."));
            return 0;
        }
        String msg = action.run(guardian, target);
        src.sendSuccess(() -> Component.literal("§dAmethyst Guardian: §f" + msg), true);
        return 1;
    }

    private static final AABB WORLD = new AABB(-3.0E7D, -2048.0D, -3.0E7D, 3.0E7D, 2048.0D, 3.0E7D);

    /** Guardião vivo do jogador: primeiro na dimensão dele, depois nas demais. */
    private static AmethystGuardianEntity find(ServerPlayer player) {
        ServerLevel home = (ServerLevel) player.level();
        var server = home.getServer();
        List<ServerLevel> levels = new ArrayList<>();
        levels.add(home);
        if (server != null) for (ServerLevel l : server.getAllLevels()) if (l != home) levels.add(l);
        for (ServerLevel level : levels) {
            var list = level.getEntitiesOfClass(AmethystGuardianEntity.class, WORLD, g -> g.isAlive() && g.isOwnedBy(player));
            if (!list.isEmpty()) return list.get(0);
        }
        return null;
    }

    private static int help(CommandSourceStack src) {
        String[] lines = {
                "§d=== Amethyst Guardian (/ag) ===",
                "§finfo [jogador] §7· §flist §7· §fsummon|remove|tp|heal|cooldown|maxout <jogador>",
                "§flevel <jogador> <1-50> §7· §fxp set|add <jogador> <n>",
                "§fskill set <jogador> <1-7> <0-5> §7· §fskill max|reset <jogador> §7· §fskill cast <jogador> <1-7>",
                "§fmode <jogador> aggressive|defensive|stay §7· §fauto skills|buffs <jogador> <true|false>",
                "§frename <jogador> <nome> §7· §fbackpack clear <jogador> §7· §finvulnerable <jogador> <true|false>"
        };
        for (String l : lines) src.sendSuccess(() -> Component.literal(l), false);
        return 1;
    }

    private static int list(CommandSourceStack src) {
        int count = 0;
        for (ServerLevel level : src.getServer().getAllLevels()) {
            for (AmethystGuardianEntity g : level.getEntitiesOfClass(AmethystGuardianEntity.class, WORLD, e -> e.isAlive())) {
                count++;
                String owner = g.getOwner() == null ? "(sem dono carregado)" : g.getOwner().getName().getString();
                String line = String.format(Locale.ROOT, "§d%s §7Nv.%d · %.0f/%.0f PV · %.0f %.0f %.0f",
                        owner, g.getGuardianLevel(), g.getHealth(), g.getMaxHealth(), g.getX(), g.getY(), g.getZ());
                src.sendSuccess(() -> Component.literal(line), false);
            }
        }
        final int total = count;
        src.sendSuccess(() -> Component.literal("§7Guardiões carregados: " + total), false);
        return count;
    }

    private static int info(CommandSourceStack src, ServerPlayer target) {
        AmethystGuardianEntity g = find(target);
        if (g == null) {
            src.sendFailure(Component.literal("§c" + target.getName().getString() + " não tem um Guardião carregado."));
            return 0;
        }
        String[] modes = {"Agressivo", "Defensivo", "Ficar"};
        StringBuilder sk = new StringBuilder();
        for (int i = 0; i < GuardianSkills.COUNT; i++) sk.append(g.getSkillRank(i)).append(i + 1 < GuardianSkills.COUNT ? "/" : "");
        String l1 = String.format(Locale.ROOT, "§dGuardião de %s §7— Nv.%d, XP total %d, pontos livres %d",
                target.getName().getString(), g.getGuardianLevel(), g.getGuardianXp(), g.getSkillPoints());
        String l2 = String.format(Locale.ROOT, "§7Vida %.0f/%.0f · Modo %s · Auto-skills %s · Auto-buffs %s",
                g.getHealth(), g.getMaxHealth(), modes[Math.max(0, Math.min(2, g.getAiMode()))],
                g.isAutoSkills() ? "sim" : "não", g.isAutoBuffs() ? "sim" : "não");
        String l3 = String.format(Locale.ROOT, "§7Ranks (Nova/Rajada/Investida/Bênção/Tempestade/Escudo/Aura): %s · Mochila %d/9 · Pos %.0f %.0f %.0f",
                sk, g.getUnlockedStorageSlots(), g.getX(), g.getY(), g.getZ());
        src.sendSuccess(() -> Component.literal(l1), false);
        src.sendSuccess(() -> Component.literal(l2), false);
        src.sendSuccess(() -> Component.literal(l3), false);
        return 1;
    }

    private static int summon(CommandSourceStack src, ServerPlayer target) {
        if (find(target) != null) {
            src.sendFailure(Component.literal("§c" + target.getName().getString() + " já possui um Guardião vivo."));
            return 0;
        }
        ServerLevel level = (ServerLevel) target.level();
        AmethystGuardianEntity guardian = AmethystGuardianFabric.AMETHYST_GUARDIAN.create(level, EntitySpawnReason.TRIGGERED);
        if (guardian == null) {
            src.sendFailure(Component.literal("§cNão foi possível criar o Guardião."));
            return 0;
        }
        guardian.setPos(target.getX(), target.getY() + 0.2D, target.getZ());
        guardian.setYRot(target.getYRot());
        guardian.tame(target);
        guardian.setPersistenceRequired();
        level.addFreshEntity(guardian);
        src.sendSuccess(() -> Component.literal("§dAmethyst Guardian: §fGuardião criado para " + target.getName().getString() + "."), true);
        return 1;
    }
}
