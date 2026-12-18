package br.com.amethystguardian.criatura;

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
 * Guardião de Geodo (1.9.5): modelo refeito do zero a partir da referência do autor (cabeça com aba e focinho,
 * ombreiras em placa, martelo de cabeça gigante), em ametista.
 * <ul>
 *   <li><b>golpe de lado</b>: varre a frente com o martelo e acerta todo mundo num arco de ~2,8 blocos, jogando para o lado;</li>
 *   <li><b>martelada</b> (a cada 3º golpe): ergue o martelo sobre a cabeça e desce na frente, muito forte;</li>
 *   <li><b>salto com martelada</b> (a cada ~10 s, de 4 a 10 blocos): pula em você e bate no chão; acerta em volta e joga para cima.
 *       Quem estiver no ar na hora escapa. Serve para alcançar quem foge ou atira de longe;</li>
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
    @Override protected String[] animacoesExtras() { return new String[] {"smash", "slam"}; }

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

    private static boolean alvoValido(LivingEntity t) {
        return t != null && t.isAlive() && !(t instanceof Player p && (p.isCreative() || p.isSpectator()));
    }

    /** jogadores só veem o empurrão se o servidor mandar a velocidade nova */
    private static void sincronizar(LivingEntity e) {
        if (e instanceof net.minecraft.server.level.ServerPlayer sp)
            sp.connection.send(new net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket(sp));
    }

    private Vec3 frente() { return Vec3.directionFromRotation(0, this.yBodyRot); }

    private final class CombateGoal extends Goal {
        private static final int SWEEP = 0, SMASH = 1, SLAM = 2;
        private int golpe = -1, tipo, recarga = 10, salto = 80, repath = 0, contagem = 0;

        CombateGoal() { this.setFlags(EnumSet.of(Flag.MOVE, Flag.LOOK, Flag.JUMP)); }

        @Override public boolean canUse() { return alvoValido(getTarget()); }
        @Override public boolean canContinueToUse() { return alvoValido(getTarget()); }
        @Override public boolean requiresUpdateEveryTick() { return true; }
        @Override public void stop() { golpe = -1; getNavigation().stop(); }

        private double alcance(LivingEntity alvo) { double r = getBbWidth() * 0.5D + alvo.getBbWidth() * 0.5D + 1.9D; return r * r; }

        @Override
        public void tick() {
            LivingEntity alvo = getTarget();
            if (alvo == null) return;
            double d2 = distanceToSqr(alvo);
            if (recarga > 0) recarga--;
            if (salto > 0) salto--;

            if (golpe >= 0) {
                getNavigation().stop();
                golpe++;
                if (golpe < (tipo == SLAM ? 8 : 6)) getLookControl().setLookAt(alvo, 30.0F, 30.0F);   // mira até começar a descer
                if (!(level() instanceof ServerLevel sl)) return;
                switch (tipo) {
                    case SWEEP -> { if (golpe == 10) varrer(sl); if (golpe >= 20) fim(14); }
                    case SMASH -> { if (golpe == 12) martelada(sl); if (golpe >= 24) fim(16); }
                    case SLAM -> {
                        if (golpe == 8) {                           // pula na direção do alvo
                            Vec3 d = alvo.position().subtract(position()).multiply(1, 0, 1);
                            double dist = d.length();
                            d = d.normalize().scale(Mth.clamp(dist * 0.105D, 0.3D, 1.0D));
                            setDeltaMovement(d.x, 0.62D, d.z);
                            playSound(SoundEvents.IRON_GOLEM_ATTACK, 1.2F, 0.5F);
                        }
                        if (golpe == 20) pancada(sl);
                        if (golpe >= 34) fim(18);
                    }
                }
                return;
            }

            getLookControl().setLookAt(alvo, 20.0F, 20.0F);
            boolean vendo = getSensing().hasLineOfSight(alvo);
            if (salto <= 0 && onGround() && vendo && d2 > 4.0D * 4.0D && d2 < 10.0D * 10.0D && Math.abs(alvo.getY() - getY()) < 3.0D) {
                comecar(SLAM, "slam"); salto = 200 + getRandom().nextInt(60);
                return;
            }
            if (d2 <= alcance(alvo) && recarga <= 0) {
                if (contagem++ % 3 == 2) comecar(SMASH, "smash"); else comecar(SWEEP, "attack");
                return;
            }
            if (--repath <= 0) { getNavigation().moveTo(alvo, 1.0D); repath = 6 + getRandom().nextInt(6); }
        }

        private void comecar(int t, String anim) { tipo = t; golpe = 0; getNavigation().stop(); triggerAnim("attack", anim); }
        private void fim(int espera) { golpe = -1; recarga = espera; }

        /** golpe de lado: arco de ~120° na frente, até 2,8 blocos */
        private void varrer(ServerLevel sl) {
            Vec3 f = frente();
            Vec3 lado = new Vec3(f.z, 0, -f.x);                     // para a esquerda de quem olha
            for (LivingEntity e : sl.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(3.0D, 1.0D, 3.0D), e -> e != GeodeGolemEntity.this && e.isAlive() && !(e instanceof SanctuaryMob))) {
                if (e instanceof Player p && (p.isCreative() || p.isSpectator())) continue;
                Vec3 d = e.position().subtract(position()).multiply(1, 0, 1);
                double dist = d.length() - e.getBbWidth() * 0.5D;
                if (dist > 2.8D || (d.lengthSqr() > 1.0E-4 && d.normalize().dot(f) < 0.45D)) continue;
                e.hurtServer(sl, damageSources().mobAttack(GeodeGolemEntity.this), (float) getAttributeValue(Attributes.ATTACK_DAMAGE));
                e.push(lado.x * 1.1D + f.x * 0.4D, 0.35D, lado.z * 1.1D + f.z * 0.4D);
                sincronizar(e);
            }
            playSound(SoundEvents.PLAYER_ATTACK_SWEEP, 1.4F, 0.6F);
            Vec3 c = position().add(f.scale(1.8D));
            sl.sendParticles(ParticleTypes.SWEEP_ATTACK, c.x, getY() + 1.0D, c.z, 1, 0, 0, 0, 0);
        }

        /** martelada de cima: acerta forte na frente e espalha um pouco de dano em volta do ponto */
        private void martelada(ServerLevel sl) {
            Vec3 c = position().add(frente().scale(2.3D));
            impacto(sl, c, 30);
            playSound(SoundEvents.IRON_GOLEM_ATTACK, 1.6F, 0.6F);
            for (LivingEntity e : sl.getEntitiesOfClass(LivingEntity.class, new net.minecraft.world.phys.AABB(c, c).inflate(1.8D, 1.5D, 1.8D), e -> e != GeodeGolemEntity.this && e.isAlive() && !(e instanceof SanctuaryMob))) {
                if (e instanceof Player p && (p.isCreative() || p.isSpectator())) continue;
                double dist = Math.sqrt(e.distanceToSqr(c.x, getY(), c.z));
                e.hurtServer(sl, damageSources().mobAttack(GeodeGolemEntity.this), dist < 1.3D ? 14.0F : 7.0F);
                e.push(0, 0.3D, 0);
                sincronizar(e);
            }
        }

        /** salto com martelada: dano em área de 4,5 blocos, joga para cima; quem está no ar escapa */
        private void pancada(ServerLevel sl) {
            Vec3 c = position().add(frente().scale(2.0D));
            impacto(sl, c, 80);
            sl.sendParticles(ParticleTypes.EXPLOSION, c.x, getY() + 0.3D, c.z, 3, 0.8, 0.1, 0.8, 0.0);
            playSound(SoundEvents.IRON_GOLEM_ATTACK, 1.8F, 0.4F);
            for (LivingEntity e : sl.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(5.0D, 1.5D, 5.0D), e -> e != GeodeGolemEntity.this && e.isAlive() && !(e instanceof SanctuaryMob))) {
                if (e instanceof Player p && (p.isCreative() || p.isSpectator())) continue;
                double dist = Math.sqrt(e.distanceToSqr(c.x, getY(), c.z));
                if (dist > 4.5D || !e.onGround()) continue;
                e.hurtServer(sl, damageSources().mobAttack(GeodeGolemEntity.this), (float) (11.0D * (1.0D - dist / 6.5D)));
                Vec3 d = e.position().subtract(c).multiply(1, 0, 1);
                if (d.lengthSqr() > 1.0E-4) d = d.normalize().scale(0.55D);
                e.push(d.x, 0.7D, d.z);
                sincronizar(e);
            }
        }

        private void impacto(ServerLevel sl, Vec3 c, int n) {
            sl.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.AMETHYST_BLOCK.defaultBlockState()), c.x, getY() + 0.1D, c.z, n, 1.2, 0.1, 1.2, 0.2);
            sl.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, sl.getBlockState(net.minecraft.core.BlockPos.containing(c.x, getY() - 0.5D, c.z))), c.x, getY() + 0.1D, c.z, n / 2, 1.0, 0.1, 1.0, 0.2);
            playSound(SoundEvents.AMETHYST_BLOCK_BREAK, 1.6F, 0.6F);
        }
    }

    @Override public boolean isPushable() { return false; }
    @Override protected void doPush(Entity entity) { }
    @Override public boolean causeFallDamage(double dist, float mult, DamageSource source) { return false; }

    @Override protected SoundEvent getAmbientSound() { return SoundEvents.AMETHYST_BLOCK_CHIME; }
    @Override protected SoundEvent getHurtSound(DamageSource source) { return SoundEvents.IRON_GOLEM_HURT; }
    @Override protected SoundEvent getDeathSound() { return SoundEvents.IRON_GOLEM_DEATH; }
}
