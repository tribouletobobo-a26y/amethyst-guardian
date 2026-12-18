package br.com.amethystguardian.criatura;

import br.com.amethystguardian.config.EfeitosConfig;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;

/** Traça de Ametista (1.9.0): filhote pequeno e rápido que a Aranha de Cristal invoca. As invocadas se desfazem
 *  em cristal depois de ~30 s e não dão XP, para a luta não virar fazenda. */
public class AmethystMiteEntity extends SanctuaryMob {
    private int vida = -1;   // ticks até se desfazer; -1 = traça normal (ovo / comando)

    public AmethystMiteEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "amethyst_mite");
        this.xpReward = 2;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes()
                .add(Attributes.MAX_HEALTH, 6.0D).add(Attributes.ATTACK_DAMAGE, 2.0D)
                .add(Attributes.MOVEMENT_SPEED, 0.3D).add(Attributes.FOLLOW_RANGE, 20.0D);
    }

    void marcarInvocada() { this.vida = br.com.amethystguardian.config.ServerConfig.ATUAL.tracasSomem ? 600 + this.getRandom().nextInt(100) : -1; this.xpReward = 0; }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(1, new FloatGoal(this));
        this.goalSelector.addGoal(3, new MeleeAttackGoal(this, 1.15D, false));
        this.goalSelector.addGoal(5, new WaterAvoidingRandomStrollGoal(this, 0.9D));
        this.goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, 6.0F));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this, SanctuaryMob.class, br.com.amethystguardian.boss.AmethystColossusEntity.class));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    @Override
    public void tick() {
        super.tick();
        if (vida > 0 && --vida == 0 && this.level() instanceof ServerLevel sl) {
            EfeitosConfig.particulas(sl, ParticleTypes.WAX_OFF, getX(), getY() + 0.2, getZ(), 8, 0.2, 0.15, 0.2, 0.02);
            this.playSound(SoundEvents.AMETHYST_CLUSTER_BREAK, 0.6F, 1.6F);
            this.discard();
        }
    }

    @Override protected SoundEvent getAmbientSound() { return br.com.amethystguardian.sound.AmethystSounds.MITE_AMBIENT; }
    @Override protected SoundEvent getHurtSound(DamageSource source) { return br.com.amethystguardian.sound.AmethystSounds.MITE_HURT; }
    @Override protected SoundEvent getDeathSound() { return br.com.amethystguardian.sound.AmethystSounds.MITE_DEATH; }
}
