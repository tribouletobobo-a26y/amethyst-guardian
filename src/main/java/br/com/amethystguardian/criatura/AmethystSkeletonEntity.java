package br.com.amethystguardian.criatura;

import br.com.amethystguardian.entity.AmethystBoltEntity;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.damagesource.DamageSource;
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
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;

/** Esqueleto de Ametista: arqueiro com um arco de cristal; atira flechas de ametista de longe. */
public class AmethystSkeletonEntity extends SanctuaryMob {
    public AmethystSkeletonEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "amethyst_skeleton");
        this.xpReward = 8;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes()
                .add(Attributes.MAX_HEALTH, 24.0D).add(Attributes.ATTACK_DAMAGE, 3.0D)
                .add(Attributes.ARMOR, 3.0D).add(Attributes.MOVEMENT_SPEED, 0.25D).add(Attributes.FOLLOW_RANGE, 24.0D);
    }

    @Override protected boolean animaGolpe() { return false; }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(2, new ArcoGoal(this));
        this.goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.8D));
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 10.0F));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    /** Atira uma flecha de ametista no alvo (chamado no momento em que a animação solta a corda). */
    void atirar(LivingEntity alvo) {
        AmethystBoltEntity flecha = new AmethystBoltEntity(this.level(), this);
        flecha.setPos(this.getX(), this.getEyeY() - 0.25D, this.getZ());
        flecha.setPlayerDamage(5.0F);
        Vec3 d = alvo.position().add(0.0D, alvo.getBbHeight() * 0.45D, 0.0D).subtract(flecha.position());
        flecha.shoot(d.x, d.y + d.horizontalDistance() * 0.06D, d.z, 1.4F, 3.0F);
        this.level().addFreshEntity(flecha);
        this.playSound(SoundEvents.SKELETON_SHOOT, 1.0F, 1.2F);
    }

    /** Chega perto até ~12 blocos e com o alvo à vista; então para, puxa o arco (animação) e solta a flecha. */
    static final class ArcoGoal extends Goal {
        private final AmethystSkeletonEntity mob;
        private int recarga = 20, puxando = -1;

        ArcoGoal(AmethystSkeletonEntity mob) { this.mob = mob; this.setFlags(EnumSet.of(Goal.Flag.MOVE, Goal.Flag.LOOK)); }

        @Override public boolean canUse() { LivingEntity t = mob.getTarget(); return t != null && t.isAlive(); }
        @Override public boolean canContinueToUse() { return canUse(); }
        @Override public boolean requiresUpdateEveryTick() { return true; }
        @Override public void stop() { puxando = -1; mob.getNavigation().stop(); }

        @Override
        public void tick() {
            LivingEntity alvo = mob.getTarget();
            if (alvo == null) return;
            mob.getLookControl().setLookAt(alvo, 30.0F, 30.0F);
            double dist = mob.distanceToSqr(alvo);
            boolean vendo = mob.hasLineOfSight(alvo);
            if (dist > 144.0D || !vendo) mob.getNavigation().moveTo(alvo, 1.0D);
            else mob.getNavigation().stop();
            if (puxando >= 0) {
                if (++puxando >= 12) {                 // a animação solta a corda em ~0,62 s
                    if (vendo) mob.atirar(alvo);
                    puxando = -1; recarga = 30 + mob.getRandom().nextInt(15);
                }
            } else if (--recarga <= 0 && vendo && dist < 256.0D) {
                puxando = 0;
                mob.triggerAnim("attack", "attack");
            }
        }
    }

    @Override protected SoundEvent getAmbientSound() { return SoundEvents.SKELETON_AMBIENT; }
    @Override protected SoundEvent getHurtSound(DamageSource source) { return SoundEvents.SKELETON_HURT; }
    @Override protected SoundEvent getDeathSound() { return SoundEvents.SKELETON_DEATH; }
}
