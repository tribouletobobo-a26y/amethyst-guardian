package br.com.amethystguardian.criatura;

import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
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
 * Guardião de Geodo (1.9.3): cavaleiro de pedra e ametista, baixo e largo, com escudo-torre de geodo e manopla de cristal.
 * <ul>
 *   <li><b>soco</b> com a manopla (forte) alternado com <b>empurrão de escudo</b> (fraco, empurra muito);</li>
 *   <li><b>pancada no chão</b> a cada ~12 s: dano em área de 4 blocos e joga para cima;</li>
 *   <li><b>defesa</b>: ao levar flechas, ou às vezes quando você bate de frente, levanta o escudo por 2 s e
 *       anula tiros e corta 80% do dano que vem pela frente — ataque pelos lados ou por trás;</li>
 *   <li>lento, pesado, não é empurrado.</li>
 * </ul>
 */
public class GeodeGolemEntity extends SanctuaryMob {
    private int defesa = 0;          // ticks restantes com o escudo levantado
    private int esperaDefesa = 0;

    public GeodeGolemEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "geode_golem");
        this.xpReward = 20;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes()
                .add(Attributes.MAX_HEALTH, 90.0D).add(Attributes.ATTACK_DAMAGE, 11.0D).add(Attributes.ATTACK_KNOCKBACK, 1.2D)
                .add(Attributes.ARMOR, 10.0D).add(Attributes.KNOCKBACK_RESISTANCE, 1.0D)
                .add(Attributes.MOVEMENT_SPEED, 0.21D).add(Attributes.FOLLOW_RANGE, 20.0D).add(Attributes.STEP_HEIGHT, 1.0D);
    }

    @Override protected boolean animaGolpe() { return false; }
    @Override protected boolean animaDano() { return defesa <= 0; }
    @Override protected String[] animacoesExtras() { return new String[] {"slam", "bash", "block"}; }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(2, new CombateGoal());
        this.goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.6D));
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 10.0F));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    private boolean pelaFrente(DamageSource fonte) {
        Vec3 de = fonte.getSourcePosition();
        if (de == null) return false;
        Vec3 dir = de.subtract(this.position()).multiply(1, 0, 1);
        if (dir.lengthSqr() < 1.0E-4) return false;
        Vec3 olhar = Vec3.directionFromRotation(0, this.yBodyRot);
        return dir.normalize().dot(olhar) > 0.45D;                  // ~63° para cada lado
    }

    private void levantarEscudo() {
        if (defesa > 0) return;
        defesa = 40; esperaDefesa = 110 + this.getRandom().nextInt(60);
        this.triggerAnim("attack", "block");
        this.playSound(SoundEvents.AMETHYST_BLOCK_CHIME, 1.2F, 0.5F);
    }

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        boolean tiro = source.getDirectEntity() != null && source.getDirectEntity() != source.getEntity();
        if (defesa <= 0 && esperaDefesa <= 0 && this.isAlive() && pelaFrente(source)
                && (tiro || this.getRandom().nextFloat() < 0.3F)) {
            levantarEscudo();
            if (tiro) amount = 0.0F;
        }
        if (defesa > 0 && pelaFrente(source)) {
            amount = tiro ? 0.0F : amount * 0.2F;
            this.playSound(SoundEvents.AMETHYST_BLOCK_HIT, 1.5F, 0.6F);
            level.sendParticles(ParticleTypes.WAX_OFF, getX(), getY() + 1.2D, getZ(), 6, 0.5, 0.4, 0.5, 0.05);
            if (amount <= 0.0F) return false;
        }
        return super.hurtServer(level, source, amount);
    }

    @Override
    public void tick() {
        super.tick();
        if (!this.level().isClientSide()) {
            if (defesa > 0) defesa--;
            if (esperaDefesa > 0) esperaDefesa--;
        }
    }

    private final class CombateGoal extends Goal {
        private int golpe = -1;            // ticks desde que disparou o golpe atual
        private int tipo;                  // 0 soco, 1 empurrão, 2 pancada
        private int recarga = 10, pancada = 100, repath = 0, soco = 0;

        CombateGoal() { this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK)); }

        private boolean valido(LivingEntity t) { return t != null && t.isAlive() && !(t instanceof Player p && (p.isCreative() || p.isSpectator())); }
        @Override public boolean canUse() { return valido(getTarget()); }
        @Override public boolean canContinueToUse() { return valido(getTarget()); }
        @Override public boolean requiresUpdateEveryTick() { return true; }
        @Override public void stop() { golpe = -1; getNavigation().stop(); }

        private double alcance(LivingEntity alvo) { double r = getBbWidth() * 0.5D + alvo.getBbWidth() * 0.5D + 1.3D; return r * r; }

        @Override
        public void tick() {
            LivingEntity alvo = getTarget();
            if (alvo == null) return;
            getLookControl().setLookAt(alvo, 20.0F, 20.0F);
            double d2 = distanceToSqr(alvo);
            if (recarga > 0) recarga--;
            if (pancada > 0) pancada--;

            if (golpe >= 0) {                                      // golpe em andamento: fica parado e acerta na hora certa
                getNavigation().stop();
                golpe++;
                if (tipo == 0 && golpe == 8 && d2 < alcance(alvo) * 1.3D && level() instanceof ServerLevel sl) doHurtTarget(sl, alvo);
                if (tipo == 1 && golpe == 6 && d2 < alcance(alvo) * 1.3D && level() instanceof ServerLevel sl) empurrar(sl, alvo);
                if (tipo == 2 && golpe == 16 && level() instanceof ServerLevel sl) pancada(sl);
                if (golpe >= (tipo == 2 ? 26 : 14)) { golpe = -1; recarga = tipo == 2 ? 20 : 12; }
                return;
            }
            if (defesa > 0) {                                      // de escudo levantado avança devagar
                getNavigation().moveTo(alvo, 0.55D);
                return;
            }
            if (pancada <= 0 && d2 < 5.0D * 5.0D && onGround()) {
                tipo = 2; golpe = 0; pancada = 220 + getRandom().nextInt(60);
                triggerAnim("attack", "slam");
                return;
            }
            if (d2 <= alcance(alvo) && recarga <= 0) {
                tipo = (soco++ % 3 == 2) ? 1 : 0;                   // soco, soco, empurrão
                golpe = 0;
                triggerAnim("attack", tipo == 0 ? "attack" : "bash");
                return;
            }
            if (--repath <= 0) { getNavigation().moveTo(alvo, 1.0D); repath = 6 + getRandom().nextInt(6); }
        }

        private void empurrar(ServerLevel sl, LivingEntity alvo) {
            alvo.hurtServer(sl, damageSources().mobAttack(GeodeGolemEntity.this), 5.0F);
            Vec3 d = alvo.position().subtract(position()).multiply(1, 0, 1).normalize().scale(1.6D);
            alvo.push(d.x, 0.45D, d.z);
            sincronizar(alvo);
            playSound(SoundEvents.AMETHYST_BLOCK_HIT, 1.5F, 0.5F);
        }

        private void pancada(ServerLevel sl) {
            Vec3 c = position().add(Vec3.directionFromRotation(0, yBodyRot).scale(1.2D));
            sl.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.AMETHYST_BLOCK.defaultBlockState()), c.x, getY() + 0.1D, c.z, 60, 1.6, 0.1, 1.6, 0.2);
            sl.sendParticles(ParticleTypes.EXPLOSION, c.x, getY() + 0.3D, c.z, 2, 0.4, 0.1, 0.4, 0.0);
            playSound(SoundEvents.IRON_GOLEM_ATTACK, 1.6F, 0.6F);
            playSound(SoundEvents.AMETHYST_BLOCK_BREAK, 1.6F, 0.6F);
            for (LivingEntity e : sl.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(4.0D, 1.5D, 4.0D),
                    e -> e != GeodeGolemEntity.this && !(e instanceof SanctuaryMob) && e.isAlive())) {
                if (e instanceof Player p && (p.isCreative() || p.isSpectator())) continue;
                double dist = Math.sqrt(e.distanceToSqr(c.x, getY(), c.z));
                if (dist > 4.5D || !e.onGround()) continue;        // pular na hora certa escapa
                e.hurtServer(sl, damageSources().mobAttack(GeodeGolemEntity.this), (float) (9.0D * (1.0D - dist / 6.0D)));
                Vec3 d = e.position().subtract(c).multiply(1, 0, 1);
                if (d.lengthSqr() > 1.0E-4) d = d.normalize().scale(0.6D);
                e.push(d.x, 0.65D, d.z);
                sincronizar(e);
            }
        }
    }

    /** jogadores só veem o empurrão se o servidor mandar a velocidade nova */
    private static void sincronizar(LivingEntity e) {
        if (e instanceof net.minecraft.server.level.ServerPlayer sp)
            sp.connection.send(new net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket(sp));
    }

    @Override public boolean isPushable() { return false; }
    @Override protected void doPush(Entity entity) { }

    @Override protected SoundEvent getAmbientSound() { return SoundEvents.AMETHYST_BLOCK_CHIME; }
    @Override protected SoundEvent getHurtSound(DamageSource source) { return SoundEvents.IRON_GOLEM_HURT; }
    @Override protected SoundEvent getDeathSound() { return SoundEvents.IRON_GOLEM_DEATH; }
}
