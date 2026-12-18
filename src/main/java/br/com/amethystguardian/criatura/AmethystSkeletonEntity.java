package br.com.amethystguardian.criatura;

import br.com.amethystguardian.entity.AmethystBoltEntity;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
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

/**
 * Esqueleto de Ametista (1.9.1): arqueiro de verdade.
 * <ul>
 *   <li>mantém distância (7 a 14 blocos): anda de lado enquanto recarrega e recua se você chega perto;</li>
 *   <li>mira <b>na frente</b> de quem está correndo;</li>
 *   <li>a cada ~10 s solta uma <b>rajada de 3 flechas</b> em leque (o coração de cristal brilha antes);</li>
 *   <li>colado nele: <b>salta para trás</b> ou dá uma <b>coronhada</b> com o arco que empurra;</li>
 *   <li>sem linha de visão, contorna até achar você; avisa os outros esqueletos quando é atacado.</li>
 * </ul>
 */
public class AmethystSkeletonEntity extends SanctuaryMob {
    public AmethystSkeletonEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "amethyst_skeleton");
        this.xpReward = 8;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes()
                .add(Attributes.MAX_HEALTH, 24.0D).add(Attributes.ATTACK_DAMAGE, 3.0D).add(Attributes.ATTACK_KNOCKBACK, 1.4D)
                .add(Attributes.ARMOR, 3.0D).add(Attributes.MOVEMENT_SPEED, 0.26D).add(Attributes.FOLLOW_RANGE, 28.0D);
    }

    @Override protected boolean animaGolpe() { return false; }
    @Override protected String[] animacoesExtras() { return new String[] {"volley", "bash", "dodge"}; }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(2, new ArqueiroGoal(this));
        this.goalSelector.addGoal(6, new WaterAvoidingRandomStrollGoal(this, 0.8D));
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 10.0F));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this, SanctuaryMob.class, br.com.amethystguardian.boss.AmethystColossusEntity.class).setAlertOthers());
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    /** Atira uma flecha de ametista mirando onde o alvo VAI estar; desvio = graus para o lado (rajada). */
    void atirar(LivingEntity alvo, float dano, float desvio) {
        AmethystBoltEntity flecha = new AmethystBoltEntity(this.level(), this);
        flecha.setPos(this.getX(), this.getEyeY() - 0.25D, this.getZ());
        flecha.setPlayerDamage(br.com.amethystguardian.config.ServerConfig.danoCriatura(dano));
        Vec3 mira = alvo.position().add(0.0D, alvo.getBbHeight() * 0.45D, 0.0D);
        double tempo = Mth.clamp(mira.subtract(flecha.position()).horizontalDistance() / 1.5D, 0.0D, 14.0D);
        Vec3 vel = alvo.getDeltaMovement();
        mira = mira.add(vel.x * tempo, 0.0D, vel.z * tempo);                  // leva em conta para onde você está correndo
        Vec3 d = mira.subtract(flecha.position());
        if (desvio != 0.0F) d = d.yRot(desvio * Mth.DEG_TO_RAD);
        flecha.shoot(d.x, d.y + d.horizontalDistance() * 0.06D, d.z, 1.55F, 2.0F);
        this.level().addFreshEntity(flecha);
    }

    static final class ArqueiroGoal extends Goal {
        private static final int SOLTA_TIRO = 11, SOLTA_RAJADA = 18, GOLPE_CORONHADA = 6;
        private final AmethystSkeletonEntity mob;
        private int recarga = 20, rajada = 120, esquiva = 0, coronhada = 0, golpeEm = -1;
        private int puxando = -1, soltaEm;
        private boolean ehRajada;
        private int lado = 1, trocaLado = 0, semVer = 0;

        ArqueiroGoal(AmethystSkeletonEntity mob) { this.mob = mob; this.setFlags(EnumSet.of(Goal.Flag.MOVE, Goal.Flag.LOOK, Goal.Flag.JUMP)); }

        private boolean valido(LivingEntity t) {
            return t != null && t.isAlive() && !(t instanceof Player p && (p.isCreative() || p.isSpectator()));
        }

        @Override public boolean canUse() { return valido(mob.getTarget()); }
        @Override public boolean canContinueToUse() { return canUse(); }
        @Override public boolean requiresUpdateEveryTick() { return true; }
        @Override public void stop() { puxando = -1; golpeEm = -1; mob.getNavigation().stop(); mob.getMoveControl().strafe(0, 0); }

        @Override
        public void tick() {
            LivingEntity alvo = mob.getTarget();
            if (alvo == null) return;
            mob.getLookControl().setLookAt(alvo, 30.0F, 30.0F);
            double d2 = mob.distanceToSqr(alvo);
            boolean vendo = mob.getSensing().hasLineOfSight(alvo);
            semVer = vendo ? 0 : semVer + 1;
            if (recarga > 0) recarga--;
            if (rajada > 0) rajada--;
            if (esquiva > 0) esquiva--;
            if (coronhada > 0) coronhada--;

            // --- coronhada (já disparada): o golpe acerta no meio da animação
            if (golpeEm >= 0 && ++golpeEm >= GOLPE_CORONHADA) {
                golpeEm = -1;
                if (d2 < 3.6D * 3.6D && mob.level() instanceof ServerLevel sl) mob.doHurtTarget(sl, alvo);
            }

            // --- movimento
            if (semVer > 10 || d2 > 14.0D * 14.0D) {
                mob.getNavigation().moveTo(alvo, 1.05D);                         // vai atrás / contorna até ter visão
            } else {
                mob.getNavigation().stop();
                if (--trocaLado <= 0) { lado = mob.getRandom().nextBoolean() ? 1 : -1; trocaLado = 20 + mob.getRandom().nextInt(30); }
                float frente = d2 < 6.0D * 6.0D ? -0.75F : d2 > 11.0D * 11.0D ? 0.35F : 0.0F;
                float deLado = (puxando >= 0 ? 0.25F : 0.55F) * lado;
                if (mob.horizontalCollision) { lado = -lado; trocaLado = 25; }
                mob.getMoveControl().strafe(frente, deLado);
            }

            // --- muito perto: salta para trás ou dá coronhada
            if (d2 < 3.2D * 3.2D && puxando < 0 && golpeEm < 0) {
                if (esquiva <= 0 && mob.onGround() && mob.getRandom().nextInt(3) != 0) {
                    Vec3 fora = mob.position().subtract(alvo.position()).multiply(1, 0, 1).normalize().scale(0.75D);
                    mob.setDeltaMovement(fora.x, 0.42D, fora.z);
                    mob.triggerAnim("attack", "dodge");
                    esquiva = 70 + mob.getRandom().nextInt(30);
                    recarga = Math.min(recarga, 6);                              // atira logo depois de se afastar
                    return;
                }
                if (coronhada <= 0) {
                    mob.triggerAnim("attack", "bash");
                    golpeEm = 0; coronhada = 30;
                    return;
                }
            }

            // --- arco
            if (puxando >= 0) {
                if (++puxando == 1 && ehRajada) mob.playSound(SoundEvents.AMETHYST_BLOCK_RESONATE, 1.0F, 1.3F);
                if (puxando >= soltaEm) {
                    if (vendo) {
                        if (ehRajada) { for (float g : new float[] {-9.0F, 0.0F, 9.0F}) mob.atirar(alvo, 4.0F, g); }
                        else mob.atirar(alvo, 5.0F, 0.0F);
                        mob.playSound(br.com.amethystguardian.sound.AmethystSounds.SKELETON_SHOOT, 1.0F, ehRajada ? 0.85F : 1.0F + mob.getRandom().nextFloat() * 0.15F);
                    }
                    puxando = -1;
                    recarga = 28 + mob.getRandom().nextInt(16);
                }
            } else if (recarga <= 0 && vendo && d2 < 20.0D * 20.0D && d2 > 2.8D * 2.8D) {
                ehRajada = rajada <= 0 && d2 > 4.5D * 4.5D;
                if (ehRajada) rajada = 180 + mob.getRandom().nextInt(80);
                soltaEm = ehRajada ? SOLTA_RAJADA : SOLTA_TIRO;
                puxando = 0;
                mob.triggerAnim("attack", ehRajada ? "volley" : "attack");
            }
        }
    }

    @Override protected SoundEvent getAmbientSound() { return br.com.amethystguardian.sound.AmethystSounds.SKELETON_AMBIENT; }
    @Override protected SoundEvent getHurtSound(DamageSource source) { return br.com.amethystguardian.sound.AmethystSounds.SKELETON_HURT; }
    @Override protected SoundEvent getDeathSound() { return br.com.amethystguardian.sound.AmethystSounds.SKELETON_DEATH; }
}
