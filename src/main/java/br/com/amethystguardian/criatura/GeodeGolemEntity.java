package br.com.amethystguardian.criatura;

import br.com.amethystguardian.config.EfeitosConfig;

import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

/**
 * Guardião de Geodo (1.9.7): golpes novos, feitos só com chaves de animação (o martelo é preso à mão da ponta do cabo).
 * <ul>
 *   <li><b>golpe ascendente</b>: varre de baixo para cima na frente e joga o alvo para o alto;</li>
 *   <li><b>pancada</b> (a cada 3º golpe): ergue o martelo com um braço e bate no chão na frente, muito forte;</li>
 *   <li><b>giro</b>: quando tem gente dos lados ou atrás (ou 2+ por perto), dá uma volta inteira com o martelo e acerta tudo em volta;</li>
 *   <li><b>pisão sísmico</b> (a cada ~10 s, de 4 a 10 blocos): pisa e bate o martelo, e uma onda corre pelo chão até 7 blocos.
 *       Quem estiver no ar quando a onda passar escapa;</li>
 *   <li>lento, pesado, não é empurrado.</li>
 * </ul>
 */
public class GeodeGolemEntity extends SanctuaryMob {
    public GeodeGolemEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "geode_golem");
        this.xpReward = 20;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes()
                .add(Attributes.MAX_HEALTH, 90.0D).add(Attributes.ATTACK_DAMAGE, 9.0D).add(Attributes.ATTACK_KNOCKBACK, 1.0D)
                .add(Attributes.ARMOR, 10.0D).add(Attributes.KNOCKBACK_RESISTANCE, 1.0D)
                .add(Attributes.MOVEMENT_SPEED, 0.21D).add(Attributes.FOLLOW_RANGE, 24.0D).add(Attributes.STEP_HEIGHT, 1.0D);
    }

    @Override protected boolean animaGolpe() { return false; }
    @Override protected String[] animacoesExtras() { return new String[] {"smash", "spin", "stomp"}; }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        ataque = new CombateGoal();
        this.goalSelector.addGoal(2, ataque);
        this.goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.6D));
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 10.0F));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this, SanctuaryMob.class, br.com.amethystguardian.boss.AmethystColossusEntity.class));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    private static boolean alvoValido(LivingEntity t) {
        return t != null && t.isAlive() && !(t instanceof Player p && (p.isCreative() || p.isSpectator()));
    }

    /** jogadores só veem o empurrão se o servidor mandar a velocidade nova */
    private static void sincronizar(LivingEntity e) {
        if (e instanceof net.minecraft.server.level.ServerPlayer sp)
            sp.connection.send(new net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket(sp));
    }

    /** depois que a martelada começa (tick 6), ele não segue mais o alvo: dá para desviar */
    private CombateGoal ataque;   // criado em registerGoals (que roda dentro do construtor do Mob, antes dos campos)
    @Override protected boolean miraTravada() { return ataque != null && ataque.golpe >= 6; }
    @Override protected float giroMaximo() { return 14.0F; }

    private Vec3 frente() { return Vec3.directionFromRotation(0, this.yBodyRot); }

    private final class CombateGoal extends Goal {
        private static final int ASCENDENTE = 0, PANCADA = 1, GIRO = 2, PISAO = 3;
        private int golpe = -1, tipo, recarga = 10, pisao = 80, giro = 0, repath = 0, contagem = 0;
        private final java.util.Set<LivingEntity> acertados = new java.util.HashSet<>();
        private Vec3 centroOnda = Vec3.ZERO;

        CombateGoal() { this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP)); }

        @Override public boolean canUse() { return alvoValido(getTarget()); }
        @Override public boolean canContinueToUse() { return alvoValido(getTarget()); }
        @Override public boolean requiresUpdateEveryTick() { return true; }
        @Override public void stop() { golpe = -1; getNavigation().stop(); }

        private double alcance(LivingEntity alvo) { double r = getBbWidth() * 0.5D + alvo.getBbWidth() * 0.5D + 1.9D; return r * r; }

        /** quantos inimigos perto, e se algum está dos lados ou atrás */
        private boolean cercado(ServerLevel sl, LivingEntity alvo) {
            Vec3 f = frente(); int n = 0; boolean atras = false;
            for (LivingEntity e : sl.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(3.0D, 1.0D, 3.0D), e -> e != GeodeGolemEntity.this && e.isAlive() && !(e instanceof SanctuaryMob))) {
                if (e instanceof Player p && (p.isCreative() || p.isSpectator())) continue;
                n++;
                Vec3 d = e.position().subtract(position()).multiply(1, 0, 1);
                if (d.lengthSqr() > 1.0E-4 && d.normalize().dot(f) < 0.1D) atras = true;
            }
            return n >= 2 || atras;
        }

        @Override
        public void tick() {
            LivingEntity alvo = getTarget();
            if (alvo == null) return;
            double d2 = distanceToSqr(alvo);
            if (recarga > 0) recarga--;
            if (pisao > 0) pisao--;
            if (giro > 0) giro--;

            if (golpe >= 0) {
                getNavigation().stop();
                golpe++;
                if (tipo != GIRO && golpe < 6) getLookControl().setLookAt(alvo, 30.0F, 30.0F);   // mira até começar o golpe
                if (!(level() instanceof ServerLevel sl)) return;
                switch (tipo) {
                    case ASCENDENTE -> { if (golpe == 9) ascendente(sl); if (golpe >= 20) fim(14); }
                    case PANCADA -> { if (golpe == 14) pancada(sl); if (golpe >= 24) fim(16); }
                    case GIRO -> { if (golpe >= 7 && golpe <= 16) girar(sl); if (golpe >= 22) fim(14); }
                    case PISAO -> {
                        if (golpe == 12) { centroOnda = position(); impacto(sl, position().add(frente().scale(1.0D)), 50); playSound(SoundEvents.IRON_GOLEM_ATTACK, 1.8F, 0.4F); }
                        if (golpe >= 12 && golpe <= 21) onda(sl, (golpe - 11) * 0.75D);
                        if (golpe >= 24) fim(18);
                    }
                }
                return;
            }

            getLookControl().setLookAt(alvo, 20.0F, 20.0F);
            boolean vendo = getSensing().hasLineOfSight(alvo);
            if (level() instanceof ServerLevel sl && giro <= 0 && d2 < 3.5D * 3.5D && cercado(sl, alvo)) {
                comecar(GIRO, "spin"); giro = 160;
                return;
            }
            if (pisao <= 0 && onGround() && vendo && d2 > 4.0D * 4.0D && d2 < 10.0D * 10.0D && Math.abs(alvo.getY() - getY()) < 3.0D) {
                comecar(PISAO, "stomp"); pisao = 200 + getRandom().nextInt(60);
                return;
            }
            if (d2 <= alcance(alvo) && recarga <= 0) {
                if (contagem++ % 3 == 2) comecar(PANCADA, "smash"); else comecar(ASCENDENTE, "attack");
                return;
            }
            if (--repath <= 0) { getNavigation().moveTo(alvo, 1.0D); repath = 6 + getRandom().nextInt(6); }
        }

        private void comecar(int t, String anim) { tipo = t; golpe = 0; acertados.clear(); getNavigation().stop(); triggerAnim("attack", anim); }
        private void fim(int espera) { golpe = -1; recarga = espera; }

        private boolean valido(LivingEntity e) {
            return e != GeodeGolemEntity.this && e.isAlive() && !(e instanceof SanctuaryMob) && !(e instanceof Player p && (p.isCreative() || p.isSpectator()));
        }

        /** golpe ascendente: arco de ~120° na frente, até 2,8 blocos; joga para o alto */
        private void ascendente(ServerLevel sl) {
            Vec3 f = frente();
            for (LivingEntity e : sl.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(3.0D, 1.5D, 3.0D), this::valido)) {
                Vec3 d = e.position().subtract(position()).multiply(1, 0, 1);
                double dist = d.length() - e.getBbWidth() * 0.5D;
                if (dist > 2.8D || (d.lengthSqr() > 1.0E-4 && d.normalize().dot(f) < 0.45D)) continue;
                e.hurtServer(sl, damageSources().mobAttack(GeodeGolemEntity.this), (float) getAttributeValue(Attributes.ATTACK_DAMAGE));
                e.push(f.x * 0.4D, 0.75D, f.z * 0.4D);
                sincronizar(e);
            }
            playSound(SoundEvents.PLAYER_ATTACK_SWEEP, 1.4F, 0.6F);
        }

        /** pancada: acerta forte onde a cabeça do martelo cai (na frente, um pouco para a direita) */
        private void pancada(ServerLevel sl) {
            Vec3 f = frente(); Vec3 dir = new Vec3(-f.z, 0, f.x);           // direita de quem olha
            Vec3 c = position().add(f.scale(1.6D)).add(dir.scale(0.9D));
            impacto(sl, c, 30);
            playSound(br.com.amethystguardian.sound.AmethystSounds.GOLEM_SMASH, 1.6F, 0.95F + getRandom().nextFloat() * 0.1F);
            for (LivingEntity e : sl.getEntitiesOfClass(LivingEntity.class, new net.minecraft.world.phys.AABB(c, c).inflate(1.9D, 1.5D, 1.9D), this::valido)) {
                double dist = Math.sqrt(e.distanceToSqr(c.x, getY(), c.z));
                e.hurtServer(sl, damageSources().mobAttack(GeodeGolemEntity.this), br.com.amethystguardian.config.ServerConfig.danoCriatura(dist < 1.3D ? 14.0F : 7.0F));
                e.push(0, 0.3D, 0);
                sincronizar(e);
            }
        }

        /** giro: acerta cada um uma vez, em volta, até 3,2 blocos; empurra para fora */
        private void girar(ServerLevel sl) {
            if (golpe == 7) playSound(SoundEvents.PLAYER_ATTACK_SWEEP, 1.6F, 0.5F);
            for (LivingEntity e : sl.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(3.4D, 1.0D, 3.4D), this::valido)) {
                if (acertados.contains(e)) continue;
                Vec3 d = e.position().subtract(position()).multiply(1, 0, 1);
                if (d.length() - e.getBbWidth() * 0.5D > 3.2D) continue;
                acertados.add(e);
                e.hurtServer(sl, damageSources().mobAttack(GeodeGolemEntity.this), br.com.amethystguardian.config.ServerConfig.danoCriatura(8.0F));
                if (d.lengthSqr() > 1.0E-4) d = d.normalize().scale(1.0D);
                e.push(d.x, 0.35D, d.z);
                sincronizar(e);
            }
            if (golpe % 2 == 0) EfeitosConfig.particulas(sl, ParticleTypes.SWEEP_ATTACK, getX(), getY() + 1.0D, getZ(), 2, 1.6, 0.1, 1.6, 0);
        }

        /** onda do pisão: um anel que cresce; acerta uma vez quem estiver no chão na faixa do anel */
        private void onda(ServerLevel sl, double raio) {
            int pontos = (int) (raio * 10);
            for (int i = 0; i < pontos; i++) {
                double a = Math.PI * 2 * i / pontos;
                double x = centroOnda.x + Math.cos(a) * raio, z = centroOnda.z + Math.sin(a) * raio;
                EfeitosConfig.particulas(sl, new BlockParticleOption(ParticleTypes.BLOCK, Blocks.AMETHYST_BLOCK.defaultBlockState()), x, centroOnda.y + 0.1D, z, 1, 0.05, 0.05, 0.05, 0.05);
            }
            for (LivingEntity e : sl.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(raio + 1.0D, 1.5D, raio + 1.0D), this::valido)) {
                if (acertados.contains(e) || !e.onGround()) continue;
                double dist = Math.sqrt(e.distanceToSqr(centroOnda.x, e.getY(), centroOnda.z));
                if (Math.abs(dist - raio) > 0.9D) continue;
                acertados.add(e);
                e.hurtServer(sl, damageSources().mobAttack(GeodeGolemEntity.this), br.com.amethystguardian.config.ServerConfig.danoCriatura((float) Math.max(4.0D, 10.0D - raio)));
                Vec3 d = e.position().subtract(centroOnda).multiply(1, 0, 1);
                if (d.lengthSqr() > 1.0E-4) d = d.normalize().scale(0.4D);
                e.push(d.x, 0.6D, d.z);
                sincronizar(e);
            }
        }

        private void impacto(ServerLevel sl, Vec3 c, int n) {
            EfeitosConfig.particulas(sl, new BlockParticleOption(ParticleTypes.BLOCK, Blocks.AMETHYST_BLOCK.defaultBlockState()), c.x, getY() + 0.1D, c.z, n, 1.2, 0.1, 1.2, 0.2);
            EfeitosConfig.particulas(sl, new BlockParticleOption(ParticleTypes.BLOCK, sl.getBlockState(net.minecraft.core.BlockPos.containing(c.x, getY() - 0.5D, c.z))), c.x, getY() + 0.1D, c.z, n / 2, 1.0, 0.1, 1.0, 0.2);
            playSound(SoundEvents.AMETHYST_BLOCK_BREAK, 1.6F, 0.6F);
        }
    }

    @Override public boolean isPushable() { return false; }
    @Override protected void playStepSound(net.minecraft.core.BlockPos pos, net.minecraft.world.level.block.state.BlockState state) {
        this.playSound(br.com.amethystguardian.sound.AmethystSounds.GOLEM_STEP, 0.9F, 0.9F + this.random.nextFloat() * 0.2F);
    }
    @Override protected void doPush(Entity entity) { }
    @Override public boolean causeFallDamage(double dist, float mult, DamageSource source) { return false; }

    @Override protected SoundEvent getAmbientSound() { return br.com.amethystguardian.sound.AmethystSounds.GOLEM_AMBIENT; }
    @Override protected SoundEvent getHurtSound(DamageSource source) { return br.com.amethystguardian.sound.AmethystSounds.GOLEM_HURT; }
    @Override protected SoundEvent getDeathSound() { return br.com.amethystguardian.sound.AmethystSounds.GOLEM_DEATH; }
}
