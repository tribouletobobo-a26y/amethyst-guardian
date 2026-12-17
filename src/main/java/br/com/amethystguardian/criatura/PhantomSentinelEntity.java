package br.com.amethystguardian.criatura;

import br.com.amethystguardian.entity.AmethystBoltEntity;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/** Sentinela Fantasma: espírito encapuzado que flutua nas bibliotecas e capelas e dispara rajadas de ametista. */
public class PhantomSentinelEntity extends SanctuaryMob {
    private int recarga = 40;

    public PhantomSentinelEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "phantom_sentinel");
        this.xpReward = 12;
        this.setNoGravity(true);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes()
                .add(Attributes.MAX_HEALTH, 22.0D).add(Attributes.ATTACK_DAMAGE, 4.0D)
                .add(Attributes.MOVEMENT_SPEED, 0.25D).add(Attributes.FOLLOW_RANGE, 24.0D);
    }

    @Override protected boolean animaGolpe() { return false; }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 12.0F));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    @Override
    public void tick() {
        super.tick();
        this.fallDistance = 0;
        if (this.level().isClientSide()) return;
        LivingEntity alvo = this.getTarget();
        Vec3 mov = this.getDeltaMovement().scale(0.85D);
        if (alvo != null && alvo.isAlive()) {
            this.getLookControl().setLookAt(alvo, 30.0F, 30.0F);
            // fica a uns 6 blocos do alvo, 2 acima dele
            Vec3 alvoPos = alvo.position().add(0.0D, 2.0D, 0.0D);
            Vec3 dif = this.position().subtract(alvoPos);
            Vec3 horiz = new Vec3(dif.x, 0.0D, dif.z);
            Vec3 queria = horiz.lengthSqr() < 1.0E-3D ? alvoPos : alvoPos.add(horiz.normalize().scale(6.0D));
            Vec3 ir = queria.subtract(this.position());
            if (ir.lengthSqr() > 0.25D) mov = mov.add(ir.normalize().scale(0.035D));
            if (--recarga <= 0 && this.hasLineOfSight(alvo)) {
                recarga = 45 + this.random.nextInt(20);
                this.triggerAnim("attack", "attack");
                AmethystBoltEntity bolt = new AmethystBoltEntity(this.level(), this);
                bolt.setPos(this.getX(), this.getEyeY() - 0.2D, this.getZ());
                bolt.setPlayerDamage(5.0F);
                Vec3 d = alvo.position().add(0.0D, alvo.getBbHeight() * 0.5D, 0.0D).subtract(bolt.position());
                bolt.shoot(d.x, d.y, d.z, 0.9F, 2.0F);
                this.level().addFreshEntity(bolt);
                this.playSound(SoundEvents.AMETHYST_BLOCK_RESONATE, 1.0F, 1.4F);
            }
        } else {
            // flutua devagar para cima e para baixo
            mov = mov.add(0.0D, Math.sin(this.tickCount * 0.05D) * 0.004D, 0.0D);
        }
        this.setDeltaMovement(mov);
    }

    @Override protected SoundEvent getAmbientSound() { return SoundEvents.VEX_AMBIENT; }
    @Override protected SoundEvent getHurtSound(DamageSource source) { return SoundEvents.VEX_HURT; }
    @Override protected SoundEvent getDeathSound() { return SoundEvents.VEX_DEATH; }
}
