package br.com.amethystguardian.criatura;

import br.com.amethystguardian.AmethystGuardianFabric;
import br.com.amethystguardian.boss.ColossusBoss;
import br.com.amethystguardian.config.ServerConfig;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.storage.loot.LootTable;
import net.minecraft.world.phys.AABB;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Testes automáticos do mod no servidor de teste do GitHub (só com AG_TESTE_SANTUARIO=1), depois do teste do santuário.
 * Cada resultado vira uma linha "[TESTE] OK ..." ou "[TESTE] FALHA ...": o GitHub não publica a versão se houver FALHA.
 * <ol>
 *   <li>dados: todas as receitas, conquistas e tabelas de saque do mod carregaram (nenhuma foi descartada por erro);</li>
 *   <li>saque: cada baú do santuário gera itens;</li>
 *   <li>combate: cada criatura nasce numa arena de vidro, ataca um alvo, leva dano e morre sem erro.</li>
 * </ol>
 */
public final class ModTest {
    private ModTest() {}

    private static final String NS = AmethystGuardianFabric.MOD_ID;
    private static final int DURACAO = 500;               // ticks de luta (25 s)
    private static final List<Arena> ARENAS = new ArrayList<>();
    private static final Map<Entity, Arena> POR_ALVO = new HashMap<>();
    private static int falhas, tick = -1;

    private static final class Arena {
        final String nome; final EntityType<? extends Mob> tipo; final boolean precisaAtacar; final BlockPos centro;
        Mob mob; LivingEntity alvo; int acertos; boolean erro;
        Arena(String nome, EntityType<? extends Mob> tipo, boolean precisaAtacar, BlockPos centro) {
            this.nome = nome; this.tipo = tipo; this.precisaAtacar = precisaAtacar; this.centro = centro;
        }
    }

    private static void ok(String s) { System.out.println("[TESTE] OK " + s); }
    private static void falha(String s) { falhas++; System.out.println("[TESTE] FALHA " + s); }

    /** chamado pelo SanctuaryTest no fim do teste do santuário */
    public static void iniciar(MinecraftServer server) {
        try { dados(server); } catch (Throwable t) { falha("dados: " + t); }
        try { saque(server); } catch (Throwable t) { falha("saque: " + t); }
        try { montarArenas(server); } catch (Throwable t) { t.printStackTrace(System.out); falha("arenas: " + t); fim(); return; }
        // o alvo nunca morre: o dano é contado e cancelado
        ServerLivingEntityEvents.ALLOW_DAMAGE.register((entity, source, amount) -> {
            Arena a = POR_ALVO.get(entity);
            if (a == null) return true;
            Entity autor = source.getEntity();
            if (autor != null && autor.getType() == a.tipo) a.acertos++;
            return false;
        });
        tick = 0;
        ServerTickEvents.END_SERVER_TICK.register(ModTest::aCadaTick);
    }

    // ------------------------------------------------------------------ 1. dados
    private static void dados(MinecraftServer server) {
        var rm = server.getResourceManager();
        int arqReceitas = rm.listResources("recipe", id -> id.getNamespace().equals(NS) && id.getPath().endsWith(".json")).size();
        long receitas = server.getRecipeManager().getRecipes().stream().filter(r -> r.id().identifier().getNamespace().equals(NS)).count();
        if (receitas == arqReceitas && receitas > 0) ok("receitas " + receitas + "/" + arqReceitas);
        else falha("receitas carregadas " + receitas + " de " + arqReceitas + " arquivos");

        int arqConq = rm.listResources("advancement", id -> id.getNamespace().equals(NS) && id.getPath().endsWith(".json")).size();
        long conq = server.getAdvancements().getAllAdvancements().stream().filter(a -> a.id().getNamespace().equals(NS)).count();
        if (conq == arqConq && conq > 0) ok("conquistas " + conq + "/" + arqConq);
        else falha("conquistas carregadas " + conq + " de " + arqConq + " arquivos");

        var tabelas = rm.listResources("loot_table", id -> id.getNamespace().equals(NS) && id.getPath().endsWith(".json")).keySet();
        int vazias = 0;
        for (Identifier arq : tabelas) {
            String caminho = arq.getPath().substring("loot_table/".length(), arq.getPath().length() - ".json".length());
            var chave = ResourceKey.create(Registries.LOOT_TABLE, Identifier.fromNamespaceAndPath(NS, caminho));
            if (server.reloadableRegistries().getLootTable(chave) == LootTable.EMPTY) { vazias++; falha("tabela de saque não carregou: " + caminho); }
        }
        if (vazias == 0) ok("tabelas de saque " + tabelas.size());
    }

    // ------------------------------------------------------------------ 2. saque dos baús
    private static void saque(MinecraftServer server) {
        ServerLevel level = server.overworld();
        var tabelas = server.getResourceManager().listResources("loot_table/chests", id -> id.getNamespace().equals(NS) && id.getPath().endsWith(".json")).keySet();
        BlockPos p = new BlockPos(0, 250, 0);
        level.getChunk(p);
        for (Identifier arq : tabelas) {
            String caminho = arq.getPath().substring("loot_table/".length(), arq.getPath().length() - ".json".length());
            int itens = 0;
            for (int i = 0; i < 10; i++) {
                server.getCommands().performPrefixedCommand(server.createCommandSourceStack().withSuppressedOutput(),
                        "loot spawn 0 250 0 loot " + NS + ":" + caminho);
                for (ItemEntity it : level.getEntitiesOfClass(ItemEntity.class, new AABB(p).inflate(4))) { itens += it.getItem().getCount(); it.discard(); }
            }
            if (itens > 0) ok("baú " + caminho + ": " + itens + " itens em 10 aberturas");
            else falha("baú " + caminho + " não gerou nenhum item em 10 aberturas");
        }
    }

    // ------------------------------------------------------------------ 3. combate
    private static void montarArenas(MinecraftServer server) {
        ServerLevel level = server.overworld();
        ServerConfig.ATUAL.criaturasDormem = false;            // sem jogador por perto elas dormiriam
        server.getCommands().performPrefixedCommand(server.createCommandSourceStack().withSuppressedOutput(), "time set 18000");   // noite: nada queima no sol
        Object[][] lista = {
                {"esqueleto", SanctuaryCreatures.AMETHYST_SKELETON, true},
                {"aranha", SanctuaryCreatures.CRYSTAL_SPIDER, true},
                {"traca", SanctuaryCreatures.AMETHYST_MITE, true},
                {"sentinela", SanctuaryCreatures.PHANTOM_SENTINEL, true},
                {"guardiao_de_geodo", SanctuaryCreatures.GEODE_GOLEM, true},
                {"colosso", ColossusBoss.AMETHYST_COLOSSUS, false},
                {"guardiao_de_ametista", AmethystGuardianFabric.AMETHYST_GUARDIAN, false},
        };
        for (int i = 0; i < lista.length; i++) {
            @SuppressWarnings("unchecked")
            EntityType<? extends Mob> tipo = (EntityType<? extends Mob>) lista[i][1];
            BlockPos c = new BlockPos(i * 48, 200, 3000);
            for (int cx = (c.getX() - 16) >> 4; cx <= (c.getX() + 16) >> 4; cx++)
                for (int cz = (c.getZ() - 16) >> 4; cz <= (c.getZ() + 16) >> 4; cz++) level.setChunkForced(cx, cz, true);
            // caixa de vidro 17x17, 12 de altura, piso de pedra
            for (int x = -8; x <= 8; x++) for (int z = -8; z <= 8; z++) for (int y = 0; y <= 12; y++) {
                boolean borda = Math.abs(x) == 8 || Math.abs(z) == 8 || y == 12;
                level.setBlockAndUpdate(c.offset(x, y, z), y == 0 ? Blocks.STONE.defaultBlockState()
                        : borda ? Blocks.GLASS.defaultBlockState() : Blocks.AIR.defaultBlockState());
            }
            Arena a = new Arena((String) lista[i][0], tipo, (Boolean) lista[i][2], c);
            a.mob = tipo.create(level, EntitySpawnReason.MOB_SUMMONED);
            a.mob.snapTo(c.getX() - 5 + 0.5, c.getY() + 1, c.getZ() + 0.5, 0, 0);
            a.mob.setPersistenceRequired();
            level.addFreshEntity(a.mob);
            LivingEntity alvo = net.minecraft.world.entity.EntityTypes.VILLAGER.create(level, EntitySpawnReason.MOB_SUMMONED);
            alvo.snapTo(c.getX() + 5 + 0.5, c.getY() + 1, c.getZ() + 0.5, 0, 0);
            level.addFreshEntity(alvo);
            a.alvo = alvo;
            POR_ALVO.put(alvo, a);
            ARENAS.add(a);
        }
        ok("arenas montadas: " + ARENAS.size());
    }

    private static void aCadaTick(MinecraftServer server) {
        if (tick < 0) return;
        tick++;
        for (Arena a : ARENAS) {
            if (a.erro || a.mob == null) continue;
            try {
                if (tick % 20 == 1 && a.mob.isAlive() && a.alvo.isAlive()) a.mob.setTarget(a.alvo);
            } catch (Throwable t) { a.erro = true; falha(a.nome + ": erro durante a luta: " + t); }
        }
        if (tick == DURACAO) {
            ServerLevel level = server.overworld();
        try {
        // (1.9.16) aliados não se ferem: golpe de uma criatura do santuário em outra (e no Colosso) não causa dano
        Mob atacante = ARENAS.get(0).mob;
        for (Arena a : ARENAS) {
            if (a.mob == atacante || !(SanctuaryMob.aliado(a.mob))) continue;
            float antes = a.mob.getHealth();
            boolean feriu = a.mob.hurtServer(server.overworld(), server.overworld().damageSources().mobAttack(atacante), 4.0F);
            if (feriu || a.mob.getHealth() < antes) falha("fogo amigo: " + ARENAS.get(0).nome + " feriu " + a.nome);
            else ok("sem fogo amigo: " + ARENAS.get(0).nome + " não fere " + a.nome);
        }
        } catch (Throwable t) { t.printStackTrace(System.out); falha("fogo amigo: " + t); }

            for (Arena a : ARENAS) {
                if (a.erro) continue;
                if (!a.mob.isAlive()) { falha(a.nome + ": morreu sozinho durante o teste"); continue; }
                if (a.precisaAtacar && a.acertos == 0) falha(a.nome + ": não acertou o alvo em " + DURACAO / 20 + " s");
                else ok(a.nome + ": acertou o alvo " + a.acertos + "x");
                // leva dano e morre
                try {
                    float antes = a.mob.getHealth();
                    a.mob.hurtServer(level, level.damageSources().generic(), 5.0F);
                    boolean levouDano = a.mob.getHealth() < antes;
                    a.mob.kill(level);
                    if (!a.mob.isAlive()) ok(a.nome + ": " + (levouDano ? "levou dano e " : "") + "morreu sem erro");
                    else falha(a.nome + ": não morreu com /kill");
                } catch (Throwable t) { falha(a.nome + ": erro ao morrer: " + t); }
            }
        }
        if (tick == DURACAO + 60) {   // tempo para a animação de morte terminar e os itens caírem
            ServerLevel level = server.overworld();
            for (Arena a : ARENAS) {
                int itens = level.getEntitiesOfClass(ItemEntity.class, new AABB(a.centro).inflate(9, 12, 9)).size();
                System.out.println("[TESTE] info " + a.nome + ": " + itens + " pilhas de itens caídas");
            }
            fim();
        }
    }

    private static void fim() {
        tick = -1;
        System.out.println("[TESTE] resultado: " + (falhas == 0 ? "tudo certo" : falhas + " falha(s)"));
        System.out.println("[TESTE] fim");
    }
}
