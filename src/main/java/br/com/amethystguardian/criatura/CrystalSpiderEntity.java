package br.com.amethystguardian.criatura;

import br.com.amethystguardian.config.EfeitosConfig;

import java.util.EnumSet;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntitySpawnReason;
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
import net.minecraft.world.entity.ai.navigation.PathNavigation;
import net.minecraft.world.entity.ai.navigation.WallClimberNavigation;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * Aranha de Cristal (1.9.0). IA própria em vez do "anda reto e bate":
 * <ul>
 *   <li>persegue correndo e sobe paredes (WallClimberNavigation);</li>
 *   <li>a 3–7 blocos e com o caminho livre, agacha e dá o <b>bote</b> (animação "leap");</li>
 *   <li>depois de morder, <b>recua de lado</b> por ~1 s antes de atacar de novo (não fica grudada levando golpe);</li>
 *   <li>a cada ~15 s de luta, se houver menos de 4 traças por perto, ergue o abdômen e <b>invoca 2–3 Traças de Ametista</b>.</li>
 * </ul>
 */
public class CrystalSpiderEntity extends SanctuaryMob {
    private int esperaInvocar = 100;   // primeira invocação ~5 s depois de começar a luta
    private int esperaBote = 0;

    public CrystalSpiderEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "crystal_spider");
        this.xpReward = 9;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes()
                .add(Attributes.MAX_HEALTH, 24.0D).add(Attributes.ATTACK_DAMAGE, 4.0D)
                .add(Attributes.ARMOR, 3.0D).add(Attributes.MOVEMENT_SPEED, 0.32D).add(Attributes.FOLLOW_RANGE, 24.0D);
    }

    @Override protected boolean corre() { return true; }
    @Override protected String[] animacoesExtras() { return new String[] {"leap", "summon"}; }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(1, new FloatGoal(this));
        this.goalSelector.addGoal(2, new InvocarGoal());
        this.goalSelector.addGoal(3, new CacaGoal());
        this.goalSelector.addGoal(5, new WaterAvoidingRandomStrollGoal(this, 0.8D));
        this.goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, 8.0F));
        this.goalSelector.addGoal(6, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this, SanctuaryMob.class, br.com.amethystguardian.boss.AmethystColossusEntity.class));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    @Override
    protected PathNavigation createNavigation(Level level) { return new WallClimberNavigation(this, level); }

    /** Sobe paredes como a aranha comum: encostou numa parede, escala. */
    @Override
    public boolean onClimbable() { return this.horizontalCollision; }

    @Override
    public void tick() {
        super.tick();
        if (!this.level().isClientSide()) {
            if (esperaInvocar > 0 && this.getTarget() != null) esperaInvocar--;
            if (esperaBote > 0) esperaBote--;
        }
    }

    private static boolean alvoValido(LivingEntity t) {
        return t != null && t.isAlive() && !(t instanceof Player p && (p.isCreative() || p.isSpectator()));
    }

    private double alcance(LivingEntity alvo) {
        double r = this.getBbWidth() * 0.5D + alvo.getBbWidth() * 0.5D + 0.9D;
        return r * r;
    }

    /** Perseguir, dar o bote, morder e recuar. */
    private final class CacaGoal extends Goal {
        private enum Fase { PERSEGUIR, AGACHAR, NO_AR, RECUAR }
        private Fase fase = Fase.PERSEGUIR;
        private int tempo, recarga, lado = 1, repath;

        CacaGoal() { this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP)); }

        @Override public boolean canUse() { return alvoValido(getTarget()); }
        @Override public boolean canContinueToUse() { return alvoValido(getTarget()) && distanceToSqr(getTarget()) < 32 * 32; }
        @Override public boolean requiresUpdateEveryTick() { return true; }
        @Override public void start() { fase = Fase.PERSEGUIR; tempo = 0; repath = 0; }
        @Override public void stop() { getNavigation().stop(); getMoveControl().strafe(0, 0); }

        @Override
        public void tick() {
            LivingEntity alvo = getTarget();
            if (alvo == null) return;
            getLookControl().setLookAt(alvo, 30.0F, 30.0F);
            double d2 = distanceToSqr(alvo);
            if (recarga > 0) recarga--;
            tempo++;
            switch (fase) {
                case PERSEGUIR -> {
                    if (--repath <= 0) { getNavigation().moveTo(alvo, 1.3D); repath = 4 + getRandom().nextInt(5); }
                    if (d2 <= alcance(alvo) && recarga <= 0) morder(alvo);
                    else if (esperaBote <= 0 && onGround() && d2 > 9 && d2 < 49 && hasLineOfSight(alvo)
                            && Math.abs(alvo.getY() - getY()) < 2.5D) {
                        fase = Fase.AGACHAR; tempo = 0; getNavigation().stop(); triggerAnim("attack", "leap");
                    }
                }
                case AGACHAR -> {   // 0,2 s agachada (sincroniza com a animação) e salta
                    if (tempo >= 4) {
                        Vec3 dir = new Vec3(alvo.getX() - getX(), 0, alvo.getZ() - getZ());
                        double dist = dir.length();
                        dir = dir.normalize().scale(Mth.clamp(dist * 0.16D, 0.6D, 1.15D));
                        setDeltaMovement(dir.x, 0.38D + Math.min(0.2D, dist * 0.02D), dir.z);
                        playSound(br.com.amethystguardian.sound.AmethystSounds.SPIDER_LEAP, 1.0F, 0.95F + getRandom().nextFloat() * 0.15F);
                        fase = Fase.NO_AR; tempo = 0; esperaBote = 80 + getRandom().nextInt(40);
                    }
                }
                case NO_AR -> {
                    if (d2 <= alcance(alvo) * 1.6D && recarga <= 0) morder(alvo);
                    else if ((onGround() && tempo > 3) || tempo > 30) { fase = Fase.PERSEGUIR; repath = 0; }
                }
                case RECUAR -> {    // anda de ré e de lado, de olho no alvo
                    getNavigation().stop();
                    getMoveControl().strafe(d2 < 16 ? -0.7F : 0.0F, 0.55F * lado);
                    if (tempo > 14 + getRandom().nextInt(10)) { getMoveControl().strafe(0, 0); fase = Fase.PERSEGUIR; repath = 0; }
                }
            }
        }

        private void morder(LivingEntity alvo) {
            if (level() instanceof ServerLevel sl && doHurtTarget(sl, alvo)) {
                playSound(br.com.amethystguardian.sound.AmethystSounds.SPIDER_BITE, 1.0F, 0.9F + getRandom().nextFloat() * 0.2F);
                recarga = 16;
                lado = getRandom().nextBoolean() ? 1 : -1;
                fase = Fase.RECUAR; tempo = 0;
            } else {
                recarga = 10;
            }
        }
    }

    /** Ergue o abdômen, o saco de geodo pulsa e solta 2–3 traças. */
    private final class InvocarGoal extends Goal {
        private int tempo;

        InvocarGoal() { this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP)); }

        @Override
        public boolean canUse() {
            LivingEntity alvo = getTarget();
            if (esperaInvocar > 0 || !alvoValido(alvo) || !onGround() || distanceToSqr(alvo) > 20 * 20) return false;
            int tracas = level().getEntitiesOfClass(AmethystMiteEntity.class, getBoundingBox().inflate(16), e -> e.isAlive()).size();
            if (tracas >= 4) { esperaInvocar = 60; return false; }
            return true;
        }

        @Override public boolean canContinueToUse() { return tempo < 26 && isAlive(); }
        @Override public boolean requiresUpdateEveryTick() { return true; }

        @Override
        public void start() {
            tempo = 0;
            getNavigation().stop();
            triggerAnim("attack", "summon");
            playSound(SoundEvents.AMETHYST_BLOCK_CHIME, 1.5F, 0.6F);
        }

        @Override
        public void tick() {
            tempo++;
            if (getTarget() != null) getLookControl().setLookAt(getTarget(), 30.0F, 30.0F);
            if (!(level() instanceof ServerLevel sl)) return;
            Vec3 saco = position().add(Vec3.directionFromRotation(0, getYRot()).scale(-0.5D)).add(0, 1.2D, 0);
            if (tempo % 3 == 0) EfeitosConfig.particulas(sl, ParticleTypes.WAX_OFF, saco.x, saco.y, saco.z, 3, 0.25, 0.15, 0.25, 0.02);
            if (tempo == 13) {   // a animação abre o saco em 0,65 s
                int n = 2 + getRandom().nextInt(2);
                for (int i = 0; i < n; i++) {
                    AmethystMiteEntity traca = SanctuaryCreatures.AMETHYST_MITE.create(sl, EntitySpawnReason.MOB_SUMMONED);
                    if (traca == null) continue;
                    traca.setPos(saco.x, saco.y, saco.z);
                    double a = getRandom().nextDouble() * Math.PI * 2;
                    traca.setDeltaMovement(Math.cos(a) * 0.3D, 0.35D, Math.sin(a) * 0.3D);
                    traca.marcarInvocada();
                    if (getTarget() != null) traca.setTarget(getTarget());
                    sl.addFreshEntity(traca);
                }
                EfeitosConfig.particulas(sl, ParticleTypes.END_ROD, saco.x, saco.y, saco.z, 12, 0.3, 0.3, 0.3, 0.08);
                playSound(SoundEvents.AMETHYST_CLUSTER_BREAK, 1.2F, 0.8F);
            }
        }

        @Override public void stop() { esperaInvocar = 260 + getRandom().nextInt(100); }
    }

    @Override protected SoundEvent getAmbientSound() { return br.com.amethystguardian.sound.AmethystSounds.SPIDER_AMBIENT; }
    @Override protected SoundEvent getHurtSound(DamageSource source) { return br.com.amethystguardian.sound.AmethystSounds.SPIDER_HURT; }
    @Override protected SoundEvent getDeathSound() { return br.com.amethystguardian.sound.AmethystSounds.SPIDER_DEATH; }
}
