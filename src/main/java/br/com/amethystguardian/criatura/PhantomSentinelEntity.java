package br.com.amethystguardian.criatura;

import br.com.amethystguardian.config.EfeitosConfig;

import br.com.amethystguardian.entity.AmethystBoltEntity;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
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
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/**
 * Sentinela Fantasma (1.9.8): espectro encapuzado com cajado e orbe de cristal, que flutua.
 * <ul>
 *   <li>fica a 6–9 blocos do alvo e ~2 acima, circulando de lado (troca de sentido de vez em quando);</li>
 *   <li><b>rajada</b>: aponta o cajado e dispara (o orbe incha antes — dá para ver vindo);</li>
 *   <li><b>leque</b> a cada ~9 s: ergue o cajado, carrega e solta 3 rajadas em leque;</li>
 *   <li><b>sumir e reaparecer</b>: se o alvo chega a menos de 3,5 blocos (ou depois de levar 2 golpes seguidos),
 *       some girando e reaparece a 7–10 blocos, num lugar livre de onde ainda vê o alvo.</li>
 * </ul>
 */
public class PhantomSentinelEntity extends SanctuaryMob {
    private static final int SOLTA_RAJADA = 9, SOLTA_LEQUE = 14, SOME = 7, REAPARECE = 9;
    private int recarga = 40, leque = 120, sumir = 0, acao = -1, tipoAcao, lado = 1, trocaLado = 60, golpesSeguidos = 0, ultimoGolpe = 0;
    private Vec3 destino = null;

    public PhantomSentinelEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level, "phantom_sentinel");
        this.xpReward = 12;
        this.setNoGravity(true);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes()
                .add(Attributes.MAX_HEALTH, 24.0D).add(Attributes.ATTACK_DAMAGE, 4.0D)
                .add(Attributes.MOVEMENT_SPEED, 0.25D).add(Attributes.FOLLOW_RANGE, 26.0D);
    }

    @Override protected boolean animaGolpe() { return false; }
    @Override protected String[] animacoesExtras() { return new String[] {"volley", "blink"}; }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 12.0F));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this, SanctuaryMob.class, br.com.amethystguardian.boss.AmethystColossusEntity.class));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (acao >= 0 && tipoAcao == 2 && acao >= SOME && acao < REAPARECE) return false;     // no meio do sumiço
        boolean ferido = super.hurtServer(level, source, amount);
        if (ferido) {
            golpesSeguidos = (this.tickCount - ultimoGolpe < 50) ? golpesSeguidos + 1 : 1;
            ultimoGolpe = this.tickCount;
        }
        return ferido;
    }

    private static boolean valido(LivingEntity t) {
        return t != null && t.isAlive() && !(t instanceof Player p && (p.isCreative() || p.isSpectator()));
    }

    @Override
    public void tick() {
        super.tick();
        this.fallDistance = 0;
        if (!(this.level() instanceof ServerLevel sl) || this.dormente()) return;
        if (recarga > 0) recarga--;
        if (leque > 0) leque--;
        if (sumir > 0) sumir--;
        LivingEntity alvo = this.getTarget();
        Vec3 mov = this.getDeltaMovement().scale(0.85D);

        if (acao >= 0) {                                       // ação em andamento: quase parada
            acao++;
            if (valido(alvo)) this.getLookControl().setLookAt(alvo, 30.0F, 30.0F);
            switch (tipoAcao) {
                case 0 -> { if (acao == SOLTA_RAJADA && valido(alvo)) atirar(alvo, 5.0F, 0.0F); if (acao >= 18) acao = -1; }
                case 1 -> {
                    if (valido(alvo) && acao >= SOLTA_LEQUE && acao <= SOLTA_LEQUE + 2) atirar(alvo, 4.0F, (acao - SOLTA_LEQUE - 1) * 14.0F);
                    if (acao >= 28) acao = -1;
                }
                case 2 -> {
                    if (acao == SOME) {
                        EfeitosConfig.particulas(sl, ParticleTypes.REVERSE_PORTAL, getX(), getY() + 1.2D, getZ(), 30, 0.4, 0.8, 0.4, 0.05);
                        this.playSound(br.com.amethystguardian.sound.AmethystSounds.SENTINEL_BLINK, 1.0F, 1.0F);
                    }
                    if (acao == REAPARECE && destino != null) {
                        this.teleportTo(destino.x, destino.y, destino.z);
                        EfeitosConfig.particulas(sl, ParticleTypes.REVERSE_PORTAL, destino.x, destino.y + 1.2D, destino.z, 30, 0.4, 0.8, 0.4, 0.05);
                        this.playSound(SoundEvents.AMETHYST_BLOCK_CHIME, 1.2F, 1.2F);
                    }
                    if (acao >= 16) { acao = -1; recarga = Math.min(recarga, 10); }
                }
            }
            this.setDeltaMovement(mov.scale(0.5D));
            return;
        }

        if (valido(alvo)) {
            this.getLookControl().setLookAt(alvo, 30.0F, 30.0F);
            double d2 = this.distanceToSqr(alvo);
            // muito perto (ou apanhando seguido): some e reaparece longe
            if (sumir <= 0 && (d2 < 3.5D * 3.5D || golpesSeguidos >= 2)) {
                destino = acharLugar(sl, alvo);
                if (destino != null) { comecar(2, "blink"); sumir = 100; golpesSeguidos = 0; return; }
            }
            // circula a 6–9 blocos, ~2 acima do alvo
            if (--trocaLado <= 0) { lado = -lado; trocaLado = 50 + this.random.nextInt(60); }
            Vec3 alvoPos = alvo.position().add(0.0D, 2.2D, 0.0D);
            Vec3 dif = this.position().subtract(alvoPos);
            Vec3 horiz = new Vec3(dif.x, 0.0D, dif.z);
            if (horiz.lengthSqr() < 1.0E-3D) horiz = new Vec3(1, 0, 0);
            double dist = horiz.length();
            Vec3 radial = horiz.normalize();
            Vec3 tangente = new Vec3(-radial.z, 0, radial.x).scale(lado);
            double querDist = Mth.clamp(dist, 6.0D, 9.0D);
            Vec3 queria = alvoPos.add(radial.scale(querDist)).add(tangente.scale(1.5D));
            Vec3 ir = queria.subtract(this.position());
            if (ir.lengthSqr() > 0.2D) mov = mov.add(ir.normalize().scale(0.03D));
            if (this.horizontalCollision) { lado = -lado; trocaLado = 40; }
            boolean vendo = this.hasLineOfSight(alvo);
            if (vendo && leque <= 0 && d2 > 4.0D * 4.0D) { comecar(1, "volley"); leque = 170 + this.random.nextInt(60); recarga = 40; }
            else if (vendo && recarga <= 0) { comecar(0, "attack"); recarga = 40 + this.random.nextInt(20); }
        } else {
            mov = mov.add(0.0D, Math.sin(this.tickCount * 0.05D) * 0.004D, 0.0D);
        }
        this.setDeltaMovement(mov);
    }

    private void comecar(int tipo, String anim) {
        tipoAcao = tipo; acao = 0;
        this.triggerAnim("attack", anim);
        if (tipo == 0) this.playSound(br.com.amethystguardian.sound.AmethystSounds.SENTINEL_CAST, 0.8F, 1.2F);
        if (tipo == 1) this.playSound(br.com.amethystguardian.sound.AmethystSounds.SENTINEL_CAST, 1.2F, 0.85F);
    }

    private void atirar(LivingEntity alvo, float dano, float desvio) {
        AmethystBoltEntity bolt = new AmethystBoltEntity(this.level(), this);
        Vec3 orbe = this.position().add(0.0D, 2.0D, 0.0D);
        bolt.setPos(orbe.x, orbe.y, orbe.z);
        bolt.setPlayerDamage(br.com.amethystguardian.config.ServerConfig.danoCriatura(dano));
        Vec3 mira = alvo.position().add(0.0D, alvo.getBbHeight() * 0.5D, 0.0D);
        double tempo = Mth.clamp(mira.subtract(orbe).length() / 0.9D, 0.0D, 12.0D) * 0.5D;    // adianta um pouco
        Vec3 v = alvo.getDeltaMovement();
        Vec3 d = mira.add(v.x * tempo, 0.0D, v.z * tempo).subtract(orbe);
        if (desvio != 0.0F) d = d.yRot(desvio * Mth.DEG_TO_RAD);
        bolt.shoot(d.x, d.y, d.z, 0.95F, 1.5F);
        this.level().addFreshEntity(bolt);
        this.playSound(SoundEvents.AMETHYST_CLUSTER_BREAK, 0.8F, 1.6F);
    }

    /** um lugar livre a 7–10 blocos do alvo, de onde ainda dá para vê-lo */
    private Vec3 acharLugar(ServerLevel sl, LivingEntity alvo) {
        for (int i = 0; i < 16; i++) {
            double a = this.random.nextDouble() * Math.PI * 2, r = 7.0D + this.random.nextDouble() * 3.0D;
            Vec3 p = alvo.position().add(Math.cos(a) * r, 1.5D + this.random.nextDouble() * 1.5D, Math.sin(a) * r);
            if (!sl.noCollision(this, this.getBoundingBox().move(p.subtract(this.position())))) continue;
            Vec3 olho = p.add(0.0D, this.getEyeHeight(), 0.0D);
            if (sl.clip(new ClipContext(olho, alvo.getEyePosition(), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this)).getType() != HitResult.Type.MISS) continue;
            return p;
        }
        return null;
    }

    @Override protected SoundEvent getAmbientSound() { return br.com.amethystguardian.sound.AmethystSounds.SENTINEL_AMBIENT; }
    @Override protected SoundEvent getHurtSound(DamageSource source) { return br.com.amethystguardian.sound.AmethystSounds.SENTINEL_HURT; }
    @Override protected SoundEvent getDeathSound() { return br.com.amethystguardian.sound.AmethystSounds.SENTINEL_DEATH; }
}
