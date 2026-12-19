
package br.com.amethystguardian.entity;

import br.com.amethystguardian.config.EfeitosConfig;

import com.geckolib.animatable.GeoEntity;
import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.animation.AnimationController;
import com.geckolib.animation.RawAnimation;
import com.geckolib.animation.object.PlayState;
import com.geckolib.util.GeckoLibUtil;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.AgeableMob;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.network.chat.Component;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.TamableAnimal;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.control.FlyingMoveControl;
import net.minecraft.world.entity.ai.control.MoveControl;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.target.OwnerHurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.OwnerHurtTargetGoal;
import net.minecraft.world.entity.ai.navigation.FlyingPathNavigation;
import net.minecraft.world.entity.ai.navigation.GroundPathNavigation;
import net.minecraft.world.entity.ai.navigation.PathNavigation;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.SimpleContainer;
import java.util.List;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;

public final class AmethystGuardianEntity extends TamableAnimal implements GeoEntity {

    private final AnimatableInstanceCache geoCache =
            GeckoLibUtil.createInstanceCache(this);

    private static final EntityDataAccessor<Boolean> FLYING_FORM =
            SynchedEntityData.defineId(AmethystGuardianEntity.class, EntityDataSerializers.BOOLEAN);
    private static final EntityDataAccessor<Boolean> FOLLOW_PROTECT_MODE =
            SynchedEntityData.defineId(AmethystGuardianEntity.class, EntityDataSerializers.BOOLEAN);
    private static final EntityDataAccessor<Integer> GUARDIAN_XP =
            SynchedEntityData.defineId(AmethystGuardianEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> GUARDIAN_LEVEL =
            SynchedEntityData.defineId(AmethystGuardianEntity.class, EntityDataSerializers.INT);
    /** Ranks das 5 habilidades, 3 bits por slot. */
    private static final EntityDataAccessor<Integer> SKILL_RANKS =
            SynchedEntityData.defineId(AmethystGuardianEntity.class, EntityDataSerializers.INT);
    // (1.10.0) talentos aprendidos na árvore de classes (1 bit por talento de GuardianClassTree)
    private static final EntityDataAccessor<Integer> CLASS_NODES =
            SynchedEntityData.defineId(AmethystGuardianEntity.class, EntityDataSerializers.INT);
    /** 0 = agressivo, 1 = defensivo (o "ficar" continua em FOLLOW_PROTECT_MODE). */
    private static final EntityDataAccessor<Integer> AI_STYLE =
            SynchedEntityData.defineId(AmethystGuardianEntity.class, EntityDataSerializers.INT);
    /** Bits: 1 = habilidades automáticas, 2 = buffs automáticos. */
    private static final EntityDataAccessor<Integer> OPTIONS =
            SynchedEntityData.defineId(AmethystGuardianEntity.class, EntityDataSerializers.INT);
    /** Estados visuais persistentes lidos pelo cliente. */
    private static final EntityDataAccessor<Integer> FX_FLAGS =
            SynchedEntityData.defineId(AmethystGuardianEntity.class, EntityDataSerializers.INT);

    private boolean wasOnGroundClient = true;
    private int boltCooldown;
    private int shieldTicks;
    private int shieldMaxTicks = 1;
    private int shieldCharges;
    private int auraTicks;
    private int aiGlobalCooldown;
    private boolean casterIsAi;
    private boolean burstAi;
    private boolean aiDashEscape;
    private int dashTargetId = -1;
    private int stormTargetId = -1;
    private int biteWindup;
    private int biteTargetId = -1;
    private float lastOwnerHealth = 20.0F;
    private int ownerHurtTick = -1000;
    private int shieldHudSyncTicker;
    private int attackAnimationCooldown;
    private int magicChargeTicks;
    private LivingEntity chargingTarget;
    private boolean triedAutomaticOwnerBinding;
    /** Marca dos Guardiões que nasciam nos santuários até a 1.7.4. Hoje eles somem ao carregar: o Guardião só nasce no ritual. */
    private boolean sanctuaryWild;
    private int guardianXp;
    private int guardianLevel = 1;
    // Mochila fixa de 9 posições; somente os espaços liberados pelo nível podem ser usados.
    private boolean guardianInventoryDroppedOnDeath;

    private final SimpleContainer guardianStorage = new SimpleContainer(9) {
        @Override public void setChanged() {
            super.setChanged();
            if (!AmethystGuardianEntity.this.level().isClientSide()
                    && AmethystGuardianEntity.this.level() instanceof ServerLevel serverLevel) {
                
            }
        }
    };

    // ---- Habilidades (estado somente do servidor) ----
    private final int[] skillCooldowns = new int[GuardianSkills.COUNT];
    private final int[] skillCooldownMax = new int[GuardianSkills.COUNT];
    private int skillHudTicker;
    private int dashTicks;
    private Vec3 dashDir = Vec3.ZERO;
    private final java.util.Set<Integer> dashHit = new java.util.HashSet<>();
    private int burstShotsLeft;
    private int burstDelay;
    private float burstScale = 1.0F;
    private int stormTicks;
    private int stormRank;
    private Vec3 stormCenter = Vec3.ZERO;
    private int healTicks;

    private static final RawAnimation IDLE =
            RawAnimation.begin().thenLoop("animation.crystal_dragon.idle");

    private static final RawAnimation WALK =
            RawAnimation.begin().thenLoop("animation.crystal_dragon.run");

    private static final RawAnimation SIT =
            RawAnimation.begin().thenLoop("animation.crystal_dragon.sit");

    private static final RawAnimation HAPPY =
            RawAnimation.begin().thenPlay("animation.crystal_dragon.happy");

    private static final RawAnimation LEVEL_UP =
            RawAnimation.begin().thenPlay("animation.crystal_dragon.levelup");
    private static final RawAnimation SKILL_NOVA =
            RawAnimation.begin().thenPlay("animation.crystal_dragon.skill_nova");
    private static final RawAnimation SKILL_BURST =
            RawAnimation.begin().thenPlay("animation.crystal_dragon.skill_burst");
    private static final RawAnimation SKILL_DASH =
            RawAnimation.begin().thenPlay("animation.crystal_dragon.skill_dash");
    private static final RawAnimation SKILL_HEAL =
            RawAnimation.begin().thenPlay("animation.crystal_dragon.skill_heal");
    private static final RawAnimation SKILL_STORM =
            RawAnimation.begin().thenPlay("animation.crystal_dragon.skill_storm");
    private static final RawAnimation SKILL_SHIELD =
            RawAnimation.begin().thenPlay("animation.crystal_dragon.skill_shield");
    private static final RawAnimation SKILL_AURA =
            RawAnimation.begin().thenPlay("animation.crystal_dragon.skill_aura");

    private static final RawAnimation WING_FLAP =
            RawAnimation.begin().thenLoop("animation.crystal_dragon.wing_flap");

    private static final RawAnimation FLY =
            RawAnimation.begin().thenLoop("animation.crystal_dragon.fly");

    private static final RawAnimation ATTACK =
            RawAnimation.begin().thenPlay("animation.crystal_dragon.attack");

    private static final RawAnimation MAGIC_ATTACK =
            RawAnimation.begin().thenPlay("animation.crystal_dragon.magic_attack");

    public AmethystGuardianEntity(
            EntityType<? extends AmethystGuardianEntity> type,
            Level level
    ) {
        super(type, level);
        this.xpReward = 0;
        this.moveControl = new FlyingMoveControl(this, 10, true);
        this.setNoGravity(true);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return TamableAnimal.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 32.0)
                .add(Attributes.MOVEMENT_SPEED, 0.28)
                .add(Attributes.FLYING_SPEED, 1.80)
                .add(Attributes.FOLLOW_RANGE, 32.0)
                .add(Attributes.ATTACK_DAMAGE, 4.0);
    }

    @Override
    protected PathNavigation createNavigation(Level level) {
        // O Guardião possui somente a forma alada.
        return new FlyingPathNavigation(this, level);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(FLYING_FORM, true);
        builder.define(FOLLOW_PROTECT_MODE, true);
        builder.define(GUARDIAN_XP, 0);
        builder.define(GUARDIAN_LEVEL, 1);
        builder.define(SKILL_RANKS, 0);
        builder.define(CLASS_NODES, 0);
        builder.define(AI_STYLE, 0);
        builder.define(OPTIONS, 3);
        builder.define(FX_FLAGS, 0);
    }

    /** Vincula a criatura ao jogador que ativou o ritual de invocação. */
    public void bindTo(Player owner) {
        if (!this.level().isClientSide()) {
            this.tame(owner);
            this.setOrderedToSit(false);
            this.setTarget(null);
            this.triedAutomaticOwnerBinding = true;
        }
    }

    private void applyMovementMode() {
        this.navigation.stop();
        this.moveControl = new FlyingMoveControl(this, 10, true);
        this.navigation = new FlyingPathNavigation(this, this.level());
        this.setNoGravity(true);
        if (!this.isFlyingForm()) {
            this.entityData.set(FLYING_FORM, true);
        }
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        // Combate tático: orbita o alvo a uma distância ideal, recua quando ferido e morde de perto.
        this.goalSelector.addGoal(1, new GuardianCombatGoal(this));
        this.goalSelector.addGoal(2, new FollowOwnerNoTeleportGoal(this, 5.5D));
        this.goalSelector.addGoal(7, new LookAtPlayerGoal(this, Player.class, 8.0F));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));
        // A escolha de alvos é feita por pontuação de ameaça em updateThreatTarget() (sem os goals vanilla de dono).
    }

    @Override
    public void tick() {
        // A forma alada é permanente: não deixa gravidade nem acúmulo de queda
        // interferirem entre atualizações do controle de voo.
        this.setNoGravity(true);
        this.fallDistance = 0.0F;
        if (!this.level().isClientSide() && dashTicks > 0) applyDashMotion();
        super.tick();
        // Registra a última posição no arquivo do mundo, mesmo que o chunk descarregue depois.
        if (!this.level().isClientSide() && this.tickCount % 40 == 0) {
            br.com.amethystguardian.data.GuardianLocationStore.save(this);
        }
        // O modo Ficar bloqueia também a seleção/continuação de alvos de combate.
        if (!isFollowProtectMode() && dashTicks <= 0) {
            this.setTarget(null);
            this.getNavigation().stop();
            this.setDeltaMovement(this.getDeltaMovement().scale(0.35D));
        }
        this.setNoGravity(true);
        this.fallDistance = 0.0F;

        // Ao tocar o chão, zera o impulso vertical residual. O controle de voo
        // pode acumular uma correção vertical ao tentar alcançar um ponto no ar;
        // sem este limite, o contato com o solo pode virar um salto exagerado.
        if (this.onGround()) {
            net.minecraft.world.phys.Vec3 motion = this.getDeltaMovement();
            this.setDeltaMovement(motion.x * 0.82D, 0.0D, motion.z * 0.82D);
            this.fallDistance = 0.0F;
        } else if (this.getDeltaMovement().y > 0.42D) {
            // Limita impulsos ascendentes anormais sem impedir a subida normal.
            net.minecraft.world.phys.Vec3 motion = this.getDeltaMovement();
            this.setDeltaMovement(motion.x, 0.42D, motion.z);
        }

        if (boltCooldown > 0) {
            boltCooldown--;
        }

        if (!this.level().isClientSide() && this.isTame()
                && this.getOwner() instanceof Player shieldHudOwner) {
            shieldHudSyncTicker++;
            int syncInterval = shieldTicks > 0 ? 10 : 40;
            if (shieldHudSyncTicker >= syncInterval) {
                shieldHudSyncTicker = 0;
                syncShieldHud(shieldHudOwner);
            }
            skillHudTicker++;
            boolean anyCooldown = false;
            for (int cd : skillCooldowns) if (cd > 0) { anyCooldown = true; break; }
            if (skillHudTicker >= (anyCooldown ? 10 : 40)) {
                skillHudTicker = 0;
                syncSkillHud(shieldHudOwner);
            }
            boolean shieldEffectActive = shieldCharges > 0 && shieldTicks > 0;
            // (1.10.0) Guarda Fiel: Resistência I para o dono a até 8 blocos (sem partículas de poção).
            if (this.tickCount % 40 == 0 && hasClassNode(GuardianClassTree.GUARDA_FIEL)
                    && shieldHudOwner.distanceToSqr(this) <= 8.0D * 8.0D) {
                shieldHudOwner.addEffect(new MobEffectInstance(MobEffects.RESISTANCE, 60, 0, true, false, true));
            }

            // Mantém o ícone no painel de efeitos do inventário (E), sem partículas de poção.
            if (shieldEffectActive && this.tickCount % 10 == 0) {
                shieldHudOwner.addEffect(new MobEffectInstance(
                        br.com.amethystguardian.AmethystGuardianFabric.AMETHYST_SHIELD_EFFECT,
                        60, 0, false, false, true
                ));
            } else if (!shieldEffectActive
                    && shieldHudOwner.hasEffect(br.com.amethystguardian.AmethystGuardianFabric.AMETHYST_SHIELD_EFFECT)) {
                shieldHudOwner.removeEffect(br.com.amethystguardian.AmethystGuardianFabric.AMETHYST_SHIELD_EFFECT);
            }
        }
        if (attackAnimationCooldown > 0) {
            attackAnimationCooldown--;
        }

        // Facilita o teste por /summon. No ritual real, o próprio ritual
        // deve chamar bindTo(jogador), registrando quem o ativou.
        // O Guardião só existe pelo ritual: os "Guardiões presos" de santuários gerados em versões antigas somem.
        if (!this.level().isClientSide() && this.sanctuaryWild && !this.isTame()) {
            this.discard();
            return;
        }
        if (!this.level().isClientSide() && !triedAutomaticOwnerBinding) {
            triedAutomaticOwnerBinding = true;
            if (!this.isTame() && !this.sanctuaryWild) {
                Player nearest = this.level().getNearestPlayer(this, 16.0D);
                if (nearest != null) {
                    bindTo(nearest);
                }
            }
        }

        LivingEntity target = this.getTarget();

        // Escudo de Ametista: protege automaticamente o dono quando ele sofre dano.
        // A lógica roda somente no servidor; o efeito vanilla é sincronizado ao cliente.


        // Efeitos visuais (somente cliente). Tudo discreto: o rosto nunca fica coberto.
        if (this.level().isClientSide()) {
            spawnClientEffects();
            return;
        }
        tickSkills();

        // Projétil de Ametista: modo automático com prioridade de proteção.
        // OwnerHurtByTargetGoal (prioridade 1) seleciona primeiro quem feriu o dono;
        // OwnerHurtTargetGoal (prioridade 2) só apoia um alvo escolhido pelo jogador.
        if (magicChargeTicks > 0) {
            if (!isValidAmethystTarget(chargingTarget)
                    || this.distanceToSqr(chargingTarget) > 400.0D
                    || !this.hasLineOfSight(chargingTarget)) {
                magicChargeTicks = 0;
                chargingTarget = null;
                boltCooldown = Math.max(boltCooldown, 10);
            } else {
                this.lookAt(chargingTarget, 30.0F, 30.0F);
                spawnMouthChargeParticles();
                magicChargeTicks--;
                if (magicChargeTicks == 0) {
                    LivingEntity shotTarget = chargingTarget;
                    chargingTarget = null;
                    if (isValidAmethystTarget(shotTarget)) {
                        fireAmethystBolt(shotTarget);
                        boltCooldown = 36; // 1,8 segundo
                    }
                }
            }
        }

        // Ataque físico fica como resposta de curta distância; o disparo mágico
        // só é preparado quando o alvo está fora do alcance corpo a corpo.

        // Alcance efetivo de 3 a 20 blocos. A preparação dura 18 ticks (0,9 s).
        if (magicChargeTicks <= 0
                && boltCooldown <= 0
                && isValidAmethystTarget(target)
                && this.distanceToSqr(target) > 9.0D
                && this.distanceToSqr(target) <= 400.0D
                && this.hasLineOfSight(target)) {
            chargingTarget = target;
            magicChargeTicks = 18;
            this.lookAt(target, 30.0F, 30.0F);
            this.triggerAnim("attack", "magic_attack");
            EfeitosConfig.som(this.level(), null, this.getX(), this.getY(), this.getZ(),
                    SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.NEUTRAL, 0.42F, 0.78F, EfeitosConfig.Cat.GUARDIAO);
        }
    }

    /** Posição aproximada da boca/orbe de carga do modelo novo (já em blocos). */
    private net.minecraft.world.phys.Vec3 mouthPos() {
        net.minecraft.world.phys.Vec3 look = this.getLookAngle();
        double hx = look.x, hz = look.z;
        double len = Math.sqrt(hx * hx + hz * hz);
        if (len < 1.0E-4D) { hx = 0.0D; hz = 1.0D; len = 1.0D; }
        hx /= len; hz /= len;
        return new net.minecraft.world.phys.Vec3(
                this.getX() + hx * 0.52D,
                this.getY() + 0.64D + look.y * 0.10D,
                this.getZ() + hz * 0.52D);
    }

    /** Partículas do cliente: ambiente discreto + estados persistentes (escudo, aura, tempestade, cura, combate). */
    private void spawnClientEffects() {
        int vfx = br.com.amethystguardian.client.GuardianClientOptions.vfxLevel();   // 0 baixa, 1 média, 2 alta
        int div = vfx == 0 ? 3 : 1;                                                    // quanto maior, mais raro
        double yaw = Math.toRadians(this.yBodyRot);
        double fx = -Math.sin(yaw), fz = Math.cos(yaw);
        double sx = Math.cos(yaw), sz = Math.sin(yaw);
        boolean airborne = !this.onGround();
        double speedSq = this.getDeltaMovement().horizontalDistanceSqr();
        int flags = getFxFlags();
        var level = this.level();
        var SPARK = br.com.amethystguardian.AmethystGuardianFabric.AMETHYST_SPARKLE;
        var FLARE = br.com.amethystguardian.AmethystGuardianFabric.AMETHYST_FLARE;
        var SHARD = br.com.amethystguardian.AmethystGuardianFabric.AMETHYST_SHARD;
        var GLOW = br.com.amethystguardian.AmethystGuardianFabric.AMETHYST_GLOW;
        var RUNE = br.com.amethystguardian.AmethystGuardianFabric.AMETHYST_RUNE;

        // Brilho no cristal da testa e pulso da gema do peito.
        if (this.tickCount % (23 * div) == 0) {
            EfeitosConfig.particula(level, FLARE, this.getX() + fx * 0.20D + (this.random.nextDouble() - 0.5D) * 0.16D,
                    this.getY() + 0.92D + this.random.nextDouble() * 0.2D,
                    this.getZ() + fz * 0.20D + (this.random.nextDouble() - 0.5D) * 0.16D, 0.0D, 0.004D, 0.0D);
        }
        if (this.tickCount % (40 * div) == 0) {
            EfeitosConfig.particula(level, GLOW, this.getX() + fx * 0.30D, this.getY() + 0.36D, this.getZ() + fz * 0.30D,
                    fx * 0.01D, 0.008D, fz * 0.01D);
        }
        // Poeira de cristal nas pontas das asas ao voar.
        if (airborne && this.tickCount % (3 * div) == 0) {
            double side = this.random.nextBoolean() ? 1.0D : -1.0D;
            EfeitosConfig.particula(level, SPARK, this.getX() + sx * side * (0.50D + this.random.nextDouble() * 0.28D) - fx * 0.10D,
                    this.getY() + 0.66D + this.random.nextDouble() * 0.22D,
                    this.getZ() + sz * side * (0.50D + this.random.nextDouble() * 0.28D) - fz * 0.10D, 0.0D, -0.012D, 0.0D);
        }
        // Rastro de fragmentos da ponta da cauda em movimento.
        if (speedSq > 0.004D && this.tickCount % (4 * div) == 0) {
            EfeitosConfig.particula(level, SHARD, this.getX() - fx * 0.52D, this.getY() + 0.42D, this.getZ() - fz * 0.52D,
                    -fx * 0.010D, 0.006D, -fz * 0.010D);
        }
        // Pouso: explosão de fragmentos + anel de runa.
        if (this.onGround() && !wasOnGroundClient) {
            for (int i = 0; i < 6 + 2 * vfx; i++) {
                double a = this.random.nextDouble() * Math.PI * 2.0D;
                EfeitosConfig.particula(level, SHARD, this.getX(), this.getY() + 0.05D, this.getZ(),
                        Math.cos(a) * 0.04D, 0.02D, Math.sin(a) * 0.04D);
            }
            EfeitosConfig.particula(level, RUNE, this.getX(), this.getY() + 0.05D, this.getZ(), 0.0D, 0.0D, 0.0D);
        }
        wasOnGroundClient = this.onGround();

        // ---- estados persistentes ----
        double t = this.tickCount * 0.22D;
        if ((flags & FX_SHIELD) != 0 && this.tickCount % (2 * div) == 0) {
            // Dois cristais orbitando o Guardião enquanto o escudo do dono está armado.
            for (int k = 0; k < 2; k++) {
                double a = t + k * Math.PI;
                EfeitosConfig.particula(level, FLARE, this.getX() + Math.cos(a) * 0.75D, this.getY() + 0.55D + Math.sin(t * 1.7D + k) * 0.15D,
                        this.getZ() + Math.sin(a) * 0.75D, 0.0D, 0.0D, 0.0D);
            }
        }
        if ((flags & FX_AURA) != 0) {
            if (this.tickCount % (6 * div) == 0) {
                EfeitosConfig.particula(level, RUNE, this.getX(), this.getY() + 0.06D, this.getZ(), 0.0D, 0.0D, 0.0D);
            }
            if (this.tickCount % (2 * div) == 0) {
                double a = this.random.nextDouble() * Math.PI * 2.0D;
                EfeitosConfig.particula(level, SPARK, this.getX() + Math.cos(a) * 0.6D, this.getY() + 0.1D, this.getZ() + Math.sin(a) * 0.6D,
                        0.0D, 0.05D, 0.0D);
            }
        }
        if ((flags & FX_STORM) != 0) {
            // Coluna de luz subindo da cabeça enquanto canaliza a tempestade.
            if (this.tickCount % div == 0) {
                EfeitosConfig.particula(level, GLOW, this.getX() + (this.random.nextDouble() - 0.5D) * 0.2D, this.getY() + 1.0D,
                        this.getZ() + (this.random.nextDouble() - 0.5D) * 0.2D, 0.0D, 0.12D, 0.0D);
                double a = t * 2.0D;
                EfeitosConfig.particula(level, FLARE, this.getX() + Math.cos(a) * 0.5D, this.getY() + 1.2D + (this.tickCount % 20) * 0.04D,
                        this.getZ() + Math.sin(a) * 0.5D, 0.0D, 0.03D, 0.0D);
            }
        }
        if ((flags & FX_HEAL) != 0 && this.tickCount % (3 * div) == 0) {
            EfeitosConfig.particula(level, SPARK, this.getX() + (this.random.nextDouble() - 0.5D) * 0.7D, this.getY() + 0.2D,
                    this.getZ() + (this.random.nextDouble() - 0.5D) * 0.7D, 0.0D, 0.06D, 0.0D);
        }
        if ((flags & FX_COMBAT) != 0 && vfx > 0 && this.tickCount % 4 == 0) {
            // Em combate os olhos/gema ficam "carregados": faíscas curtas à frente.
            EfeitosConfig.particula(level, SPARK, this.getX() + fx * 0.42D, this.getY() + 0.66D, this.getZ() + fz * 0.42D,
                    fx * 0.02D, 0.01D, fz * 0.02D);
        }
    }

    private void syncShieldHud(Player owner) {
        if (owner instanceof net.minecraft.server.level.ServerPlayer serverPlayer) {
            net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking.send(
                    serverPlayer,
                    br.com.amethystguardian.network.AmethystShieldHudPayload.of(shieldCharges, shieldTicks)
            );
        }
    }

    private void syncShieldHudToOwner() {
        if (this.getOwner() instanceof Player owner) syncShieldHud(owner);
    }

    public int getAmethystShieldCharges() { return shieldCharges; }
    public int getAmethystShieldTicks() { return shieldTicks; }

    private void spawnAmethystShieldVisuals(Player owner, int chargesLeft) {
        if (!(this.level() instanceof ServerLevel server)) return;

        // Pulso curto sincronizado pelo efeito de status. O amplificador 1
        // sinaliza ao renderizador que deve executar a expansão forte da esfera.
        owner.addEffect(new MobEffectInstance(
                br.com.amethystguardian.AmethystGuardianFabric.AMETHYST_SHIELD_EFFECT,
                8, 1, false, false, true
        ));

        // Mini explosão discreta: poucos fragmentos e brilhos próximos ao corpo,
        // sem nuvem grande nem rastro persistente.
        double centerY = owner.getY() + owner.getBbHeight() * 0.52D;
        EfeitosConfig.particulas(server, 
                br.com.amethystguardian.AmethystGuardianFabric.AMETHYST_SHARD,
                owner.getX(), centerY, owner.getZ(),
                6, 0.34D, 0.42D, 0.34D, 0.035D
        );
        EfeitosConfig.particulas(server, 
                br.com.amethystguardian.AmethystGuardianFabric.AMETHYST_SPARKLE,
                owner.getX(), centerY, owner.getZ(),
                7, 0.30D, 0.38D, 0.30D, 0.012D
        );

        EfeitosConfig.som(this.level(), null, owner.getX(), owner.getY(), owner.getZ(),
                SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.PLAYERS,
                0.75F, chargesLeft == 0 ? 0.70F : 1.30F, EfeitosConfig.Cat.GUARDIAO);
    }

    private boolean isValidAmethystTarget(LivingEntity target) {
        if (!this.isTame() || !this.isFollowProtectMode() || target == null
                || !target.isAlive() || target == this || target.isInvulnerable()
                || !this.canAttack(target) || this.isAlliedTo(target)) {
            return false;
        }
        LivingEntity owner = this.getOwner() instanceof LivingEntity living ? living : null;
        return owner == null || (target != owner && !target.isAlliedTo(owner));
    }

    /** Dano cresce com o nível sem ultrapassar o teto do balanceamento. */
    public float getAmethystBoltDamage() {
        double dano = GuardianProgression.boltDamage(this.getGuardianLevel());
        // (1.10.0) Projétil Ressonante e Sobrecarga
        if (hasClassNode(GuardianClassTree.PROJETIL_RESSONANTE)) dano *= 1.30D;
        if (hasClassNode(GuardianClassTree.SOBRECARGA)) dano *= 1.25D;
        return (float) dano;
    }

    private void spawnMouthChargeParticles() {
        net.minecraft.world.phys.Vec3 mouth = mouthPos();
        double mouthX = mouth.x;
        double mouthY = mouth.y;
        double mouthZ = mouth.z;

        if (this.level() instanceof ServerLevel server) {
            EfeitosConfig.particulas(server, br.com.amethystguardian.AmethystGuardianFabric.AMETHYST_SPARKLE,
                    mouthX, mouthY, mouthZ, 3, 0.045D, 0.045D, 0.045D, 0.006D);
            if (this.tickCount % 3 == 0) {
                EfeitosConfig.particulas(server, br.com.amethystguardian.AmethystGuardianFabric.AMETHYST_FLARE,
                        mouthX, mouthY, mouthZ, 1, 0.012D, 0.012D, 0.012D, 0.0D);
            }
            if (this.tickCount % 4 == 0) {
                EfeitosConfig.particulas(server, br.com.amethystguardian.AmethystGuardianFabric.AMETHYST_SHARD,
                        mouthX, mouthY, mouthZ, 1, 0.025D, 0.025D, 0.025D, 0.015D);
            }
        }
    }

    private void fireAmethystBolt(LivingEntity target) {
        if (!(this.level() instanceof ServerLevel server) || !isValidAmethystTarget(target)) return;

        net.minecraft.world.phys.Vec3 mouth = mouthPos();
        double mouthX = mouth.x;
        double mouthY = mouth.y;
        double mouthZ = mouth.z;
        AmethystBoltEntity bolt = new AmethystBoltEntity(this.level(), this);
        bolt.setPos(mouthX, mouthY, mouthZ);

        // Mira com antecipação do movimento do alvo + leve teleguiamento no projétil.
        Vec3 aimPoint = leadPoint(new Vec3(mouthX, mouthY, mouthZ), target, 1.48D);
        bolt.setHoming(target);
        bolt.shoot(aimPoint.x - mouthX, aimPoint.y - mouthY, aimPoint.z - mouthZ, 1.48F, 0.05F);
        if (!server.addFreshEntity(bolt)) return;

        EfeitosConfig.som(this.level(), null, this.getX(), this.getY(), this.getZ(),
                SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.NEUTRAL, 0.68F, 1.32F, EfeitosConfig.Cat.GUARDIAO);
        EfeitosConfig.particulas(server, br.com.amethystguardian.AmethystGuardianFabric.AMETHYST_SHARD,
                mouthX, mouthY, mouthZ, 7, 0.10D, 0.10D, 0.10D, 0.035D);
        EfeitosConfig.particulas(server, br.com.amethystguardian.AmethystGuardianFabric.AMETHYST_FLARE,
                mouthX, mouthY, mouthZ, 2, 0.045D, 0.045D, 0.045D, 0.01D);
    }

    @Override
    public boolean isFood(ItemStack stack) {
        return stack.is(Items.AMETHYST_SHARD);
    }

    @Override
    public AgeableMob getBreedOffspring(
            ServerLevel level,
            AgeableMob otherParent
    ) {
        return new AmethystGuardianEntity(
                br.com.amethystguardian.AmethystGuardianFabric.AMETHYST_GUARDIAN,
                level
        );
    }

    public boolean isFlyingForm() {
        return true;
    }

    /** Compatibilidade com chamadas antigas: a forma alada é permanente. */
    public void toggleForm() {
        if (!this.level().isClientSide()) {
            this.entityData.set(FLYING_FORM, true);
            applyMovementMode();
        }
    }

    /**
     * Clique com o botão direito do proprietário alterna entre acompanhar/proteger
     * e permanecer no local. O estado é alterado somente no servidor.
     */
    @Override
    public InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (!this.isOwnedBy(player)) {
            return super.mobInteract(player, hand);
        }
        ItemStack held = player.getItemInHand(hand);
        int infusao = tipoInfusao(held);
        if (infusao >= 0) {
            if (!this.level().isClientSide()) infundir(player, held, infusao);
            return InteractionResult.SUCCESS;
        }
        if (held.is(Items.AMETHYST_SHARD)) {
            if (!this.level().isClientSide()) {
                if (isMaxLevel()) {
                    player.sendSystemMessage(Component.literal("§dAmethyst Guardian já está no nível máximo."));
                } else {
                    if (!player.getAbilities().instabuild) held.shrink(1);
                    addGuardianXp(12);
                    this.heal(4.0F);
                    this.triggerAnim("attack", "happy");
                    EfeitosConfig.som(this.level(), null, this.getX(), this.getY(), this.getZ(),
                            SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.NEUTRAL, 0.8F, 1.4F, EfeitosConfig.Cat.GUARDIAO);
                    if (this.level() instanceof ServerLevel server) {
                        EfeitosConfig.particulas(server, br.com.amethystguardian.AmethystGuardianFabric.AMETHYST_SPARKLE,
                                this.getX(), this.getY() + 0.7D, this.getZ(), 8, 0.3D, 0.3D, 0.3D, 0.02D);
                    }
                }
            }
            return InteractionResult.SUCCESS;
        }
        if (!this.level().isClientSide()) {
            this.triggerAnim("attack", "happy");
            this.setFollowProtectMode(!this.isFollowProtectMode());
            player.sendSystemMessage(
                    net.minecraft.network.chat.Component.literal(
                            this.isFollowProtectMode()
                                    ? "§dAmethyst Guardian: seguindo e protegendo."
                                    : "§dAmethyst Guardian: ficando neste local."
                    )
            );
        }
        return InteractionResult.SUCCESS;
    }

    /**
     * Descarta o conteúdo da mochila quando o Guardian morre.
     * O inventário é limpo somente depois de cada pilha ser entregue ao mundo,
     * evitando que os itens desapareçam ou sejam descartados duas vezes.
     */
    @Override
    protected void dropEquipment(ServerLevel serverLevel) {
        super.dropEquipment(serverLevel);
        if (guardianInventoryDroppedOnDeath) {
            return;
        }

        guardianInventoryDroppedOnDeath = true;
        for (int slot = 0; slot < guardianStorage.getContainerSize(); slot++) {
            ItemStack stack = guardianStorage.getItem(slot);
            if (!stack.isEmpty()) {
                ItemStack drop = stack.copy();
                // Na API 26.3, ServerLevel deve ser informado explicitamente.
                if (this.spawnAtLocation(serverLevel, drop) != null) {
                    guardianStorage.setItem(slot, ItemStack.EMPTY);
                }
            }
        }
        guardianStorage.setChanged();
    }

    // ------------------------------------------------------------------ infusões (1.9.18)
    /** Materiais das criaturas do santuário dados ao Guardião deixam ele mais forte para sempre (até morrer). */
    public static final String[] INFUSOES = {"geode_core", "phantom_essence", "crystal_silk", "crystallized_bone"};
    public static final int[] INFUSAO_MAX = {5, 5, 4, 5};
    private final int[] infusoes = new int[4];

    public int infusao(int tipo) { return infusoes[tipo]; }

    private static int tipoInfusao(ItemStack stack) {
        if (stack.is(br.com.amethystguardian.item.WardenAmethystItems.GEODE_CORE)) return 0;
        if (stack.is(br.com.amethystguardian.item.WardenAmethystItems.PHANTOM_ESSENCE)) return 1;
        if (stack.is(br.com.amethystguardian.item.WardenAmethystItems.CRYSTAL_SILK)) return 2;
        if (stack.is(br.com.amethystguardian.item.WardenAmethystItems.CRYSTALLIZED_BONE)) return 3;
        return -1;
    }

    private void infundir(Player player, ItemStack held, int tipo) {
        if (infusoes[tipo] >= INFUSAO_MAX[tipo]) {
            avisar(player, Component.translatable("message.amethystguardian.infusao.max",
                    Component.translatable("message.amethystguardian.infusao." + INFUSOES[tipo])));
            return;
        }
        if (!player.getAbilities().instabuild) held.shrink(1);
        infusoes[tipo]++;
        applyLevelAttributes();
        if (tipo == 0) this.heal(4.0F);
        this.triggerAnim("attack", "happy");
        EfeitosConfig.som(this.level(), null, this.getX(), this.getY(), this.getZ(),
                SoundEvents.AMETHYST_BLOCK_RESONATE, SoundSource.NEUTRAL, 1.0F, 1.2F, EfeitosConfig.Cat.GUARDIAO);
        if (this.level() instanceof ServerLevel server) {
            EfeitosConfig.particulas(server, br.com.amethystguardian.AmethystGuardianFabric.AMETHYST_SPARKLE,
                    this.getX(), this.getY() + 0.8D, this.getZ(), 24, 0.4D, 0.5D, 0.4D, 0.05D);
        }
        avisar(player, Component.translatable("message.amethystguardian.infusao.feita",
                Component.translatable("message.amethystguardian.infusao." + INFUSOES[tipo]), infusoes[tipo], INFUSAO_MAX[tipo]));
    }

    private static void avisar(Player player, Component texto) {
        if (player instanceof ServerPlayer sp) sp.sendSystemMessage(texto, true);   // na barra de ação
    }

    @Override
    protected void addAdditionalSaveData(ValueOutput output) {
        super.addAdditionalSaveData(output);
        output.putInt("Infusoes", infusoes[0] | infusoes[1] << 4 | infusoes[2] << 8 | infusoes[3] << 12);
        output.putBoolean("FlyingForm", this.isFlyingForm());
        output.putBoolean("SanctuaryWild", this.sanctuaryWild);
        output.putInt("GuardianXp", guardianXp);
        output.putInt("GuardianLevel", guardianLevel);
        output.putInt("SkillRanks", getSkillRanksPacked());
        output.putInt("ClassNodes", getClassNodes());
        output.putBoolean("FollowProtectMode", isFollowProtectMode());
        output.putInt("AiStyle", this.entityData.get(AI_STYLE));
        output.putInt("GuardianOptions", this.entityData.get(OPTIONS));
        output.store("GuardianInventory", net.minecraft.world.item.ItemStack.CODEC.listOf(),
                guardianStorage.getItems());
    }

    @Override
    protected void readAdditionalSaveData(ValueInput input) {
        super.readAdditionalSaveData(input);
        this.sanctuaryWild = input.getBooleanOr("SanctuaryWild", false);
        if (this.sanctuaryWild) this.triedAutomaticOwnerBinding = true;

        // Salvações antigas que registravam forma terrestre são migradas
        // automaticamente para a forma alada permanente.
        this.entityData.set(FLYING_FORM, true);
        guardianXp = Math.max(0, input.getInt("GuardianXp").orElse(0));
        guardianXp = Math.min(GuardianProgression.maxXp(), guardianXp);
        guardianLevel = GuardianProgression.levelForXp(guardianXp);
        // Migração: saves antigos (curva anterior) nunca perdem nível; o XP sobe para o piso do nível salvo.
        int savedLevel = Math.max(1, Math.min(GuardianProgression.MAX_LEVEL, input.getInt("GuardianLevel").orElse(1)));
        if (savedLevel > guardianLevel) {
            guardianLevel = savedLevel;
            guardianXp = GuardianProgression.totalXpForLevel(savedLevel);
        }
        this.entityData.set(GUARDIAN_XP, guardianXp);
        this.entityData.set(GUARDIAN_LEVEL, guardianLevel);
        this.entityData.set(SKILL_RANKS, input.getInt("SkillRanks").orElse(0));
        int classNodes = input.getInt("ClassNodes").orElse(0) & GuardianClassTree.ALL_MASK;
        this.entityData.set(CLASS_NODES, GuardianClassTree.isValid(classNodes, guardianLevel) ? classNodes : 0);
        int inf = input.getInt("Infusoes").orElse(0);
        for (int i = 0; i < 4; i++) infusoes[i] = Math.min(INFUSAO_MAX[i], (inf >> (4 * i)) & 15);
        applyLevelAttributes();
        this.setHealth(Math.min(this.getHealth(), this.getMaxHealth()));
        this.entityData.set(FOLLOW_PROTECT_MODE, input.getBooleanOr("FollowProtectMode", true));
        this.entityData.set(AI_STYLE, Math.max(0, Math.min(1, input.getInt("AiStyle").orElse(0))));
        this.entityData.set(OPTIONS, input.getInt("GuardianOptions").orElse(3));
        this.setOrderedToSit(!isFollowProtectMode());
        guardianStorage.clearContent();
        input.read("GuardianInventory", net.minecraft.world.item.ItemStack.CODEC.listOf()).ifPresent(saved -> {
            for (int i = 0; i < Math.min(saved.size(), guardianStorage.getContainerSize()); i++) {
                guardianStorage.setItem(i, saved.get(i));
            }
        });
        recalculateLevel(false);
        applyMovementMode();
    }

    public boolean isFollowProtectMode() {
        return this.entityData.get(FOLLOW_PROTECT_MODE);
    }

    public void setFollowProtectMode(boolean follow) {
        if (this.level().isClientSide()) return;
        this.entityData.set(FOLLOW_PROTECT_MODE, follow);
        this.setOrderedToSit(!follow);
        this.setTarget(null);
        this.navigation.stop();
        if (!follow) this.setDeltaMovement(this.getDeltaMovement().scale(0.25D));
    }

    public int getGuardianXp() { return this.entityData.get(GUARDIAN_XP); }
    public int getGuardianLevel() { return this.entityData.get(GUARDIAN_LEVEL); }
    public boolean isMaxLevel() { return getGuardianLevel() >= GuardianProgression.MAX_LEVEL; }
    public int getNextLevelXp() { return GuardianProgression.totalXpForLevel(getGuardianLevel() + 1); }
    public int getCurrentLevelProgressXp() {
        if (isMaxLevel()) return 1;
        return Math.max(0, getGuardianXp() - GuardianProgression.totalXpForLevel(getGuardianLevel()));
    }
    public int getXpToNextLevel() {
        if (isMaxLevel()) return 1;
        return GuardianProgression.costForLevel(getGuardianLevel());
    }
    public int getUnlockedStorageSlots() { return GuardianProgression.storageSlots(getGuardianLevel()); }

    // ------------------------------------------------------------------ habilidades: ranks e pontos
    public int getSkillRanksPacked() { return this.entityData.get(SKILL_RANKS); }
    public int getSkillRank(int slot) {
        return slot < 0 || slot >= GuardianSkills.COUNT ? 0 : GuardianSkills.rankOf(getSkillRanksPacked(), slot);
    }
    /** 1 ponto por nível acima do 1, menos os já gastos. Derivado: nunca precisa ser salvo. */
    public int getSkillPoints() {
        return Math.max(0, (getGuardianLevel() - 1) - GuardianSkills.totalRanks(getSkillRanksPacked()));
    }
    public boolean canUpgradeSkill(int slot) {
        if (slot < 0 || slot >= GuardianSkills.COUNT) return false;
        return getSkillPoints() > 0 && getSkillRank(slot) < GuardianSkills.MAX_RANK
                && getGuardianLevel() >= GuardianSkills.get(slot).unlockLevel();
    }
    public boolean tryUpgradeSkill(int slot) {
        if (this.level().isClientSide() || !canUpgradeSkill(slot)) return false;
        this.entityData.set(SKILL_RANKS, GuardianSkills.withRank(getSkillRanksPacked(), slot, getSkillRank(slot) + 1));
        syncSkillHudToOwner();
        EfeitosConfig.som(this.level(), null, this.getX(), this.getY(), this.getZ(),
                SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.NEUTRAL, 0.7F, 1.6F, EfeitosConfig.Cat.GUARDIAO);
        return true;
    }
    /** Devolve todos os pontos gastos (gratuito). */
    public void resetSkills() {
        if (this.level().isClientSide()) return;
        this.entityData.set(SKILL_RANKS, 0);
        java.util.Arrays.fill(skillCooldowns, 0);
        syncSkillHudToOwner();
    }

    // ------------------------------------------------------------------ (1.10.0) árvore de classes
    public int getClassNodes() { return this.entityData.get(CLASS_NODES); }
    public boolean hasClassNode(GuardianClassTree node) { return GuardianClassTree.has(getClassNodes(), node); }
    public int getClassPoints() { return GuardianClassTree.freePoints(getClassNodes(), getGuardianLevel()); }
    public String getClassName() { return GuardianClassTree.className(getClassNodes()); }

    /** Motivo de não poder aprender agora, ou null se pode. */
    public String classNodeBlockReason(int index) {
        if (index < 0 || index >= GuardianClassTree.COUNT) return "Talento desconhecido.";
        return GuardianClassTree.blockReason(getClassNodes(), getGuardianLevel(), GuardianClassTree.get(index));
    }

    public boolean tryLearnClassNode(int index) {
        if (this.level().isClientSide() || classNodeBlockReason(index) != null) return false;
        GuardianClassTree node = GuardianClassTree.get(index);
        this.entityData.set(CLASS_NODES, getClassNodes() | node.bit());
        applyLevelAttributes();
        this.triggerAnim("attack", node.isMastery() ? "levelup" : "happy");
        EfeitosConfig.som(this.level(), null, this.getX(), this.getY(), this.getZ(),
                node.isMastery() ? SoundEvents.PLAYER_LEVELUP : SoundEvents.AMETHYST_BLOCK_RESONATE,
                SoundSource.NEUTRAL, 0.8F, node.isMastery() ? 1.4F : 1.2F, EfeitosConfig.Cat.GUARDIAO);
        if (this.level() instanceof ServerLevel server) {
            GuardianVfx.ring(server, GuardianVfx.rune(), this.getX(), this.getY() + 0.1D, this.getZ(), 1.0D, 12);
            GuardianVfx.burst(server, GuardianVfx.sparkle(), this.getX(), this.getY() + 1.0D, this.getZ(), node.isMastery() ? 24 : 10, 0.25D);
        }
        return true;
    }

    /** Devolve todos os pontos de classe (gratuito). */
    public void resetClassTree() {
        if (this.level().isClientSide()) return;
        this.entityData.set(CLASS_NODES, 0);
        applyLevelAttributes();
    }

    /** Multiplicador de dano das habilidades vindo da árvore (Foco Prismático e Sobrecarga). */
    private double classSkillDamageFactor() {
        double f = 1.0D;
        if (hasClassNode(GuardianClassTree.FOCO_PRISMATICO)) f *= 1.15D;
        if (hasClassNode(GuardianClassTree.SOBRECARGA)) f *= 1.25D;
        return f;
    }

    /** Multiplicador das recargas vindo da árvore (Fluxo Arcano e Mente Cristalina). */
    private double classCooldownFactor() {
        double f = 1.0D;
        if (hasClassNode(GuardianClassTree.FLUXO_ARCANO)) f *= 0.90D;
        if (hasClassNode(GuardianClassTree.MENTE_CRISTALINA)) f *= 0.85D;
        return f;
    }

    /** Inventário real do companheiro. Deve ser alterado somente no servidor. */
    public SimpleContainer getGuardianStorage() {
        return guardianStorage;
    }

    public boolean canUseGuardianStorageSlot(int slot) {
        return slot >= 0 && slot < getUnlockedStorageSlots();
    }

    /** Recusa depósitos em posições ainda bloqueadas, sem substituir itens. */
    public boolean tryStoreItem(int slot, ItemStack stack) {
        if (this.level().isClientSide() || !canUseGuardianStorageSlot(slot)
                || stack == null || stack.isEmpty()) return false;
        ItemStack current = guardianStorage.getItem(slot);
        if (!current.isEmpty() && (!ItemStack.isSameItemSameComponents(current, stack)
                || current.getCount() >= current.getMaxStackSize())) return false;
        if (current.isEmpty()) {
            int moved = Math.min(stack.getCount(), stack.getMaxStackSize());
            guardianStorage.setItem(slot, stack.copyWithCount(moved));
            stack.shrink(moved);
        } else {
            int moved = Math.min(stack.getCount(), current.getMaxStackSize() - current.getCount());
            current.grow(moved);
            stack.shrink(moved);
        }
        guardianStorage.setChanged();
        return true;
    }
    // ------------------------------------------------------------------ XP e níveis
    public void addGuardianXp(int amount) {
        if (this.level().isClientSide() || amount <= 0) return;
        int cap = GuardianProgression.maxXp();
        if (guardianXp >= cap) return;
        guardianXp = Math.min(cap, guardianXp + amount);
        this.entityData.set(GUARDIAN_XP, guardianXp);
        recalculateLevel(true);
    }

    /**
     * Atributos por nível: +3 vida, +0,4 ataque, +0,5 armadura a cada 3 níveis,
     * +0,01 velocidade de voo. O nível 1 preserva os atributos-base.
     */
    private void applyLevelAttributes() {
        int level = Math.max(1, Math.min(GuardianProgression.MAX_LEVEL, getGuardianLevel()));
        // infusões: Núcleo de Geodo +4 vida, Essência Fantasma +1 dano, Seda de Cristal +5% velocidade, Osso Cristalizado +1 armadura
        int[] infusoes = this.infusoes != null ? this.infusoes : new int[4];   // pode rodar antes dos campos existirem
        double rapidez = 1.0D + 0.05D * infusoes[2];
        // (1.10.0) talentos da árvore de classes que mexem em atributos
        int nodes = this.entityData.get(CLASS_NODES);
        double vidaClasse = GuardianClassTree.has(nodes, GuardianClassTree.CORACAO_DE_CRISTAL) ? 1.20D : 1.0D;
        double armaduraClasse = GuardianClassTree.has(nodes, GuardianClassTree.PELE_DE_GEODO) ? 4.0D : 0.0D;
        double ataqueClasse = GuardianClassTree.has(nodes, GuardianClassTree.GARRAS_AFIADAS) ? 2.0D : 0.0D;
        if (GuardianClassTree.has(nodes, GuardianClassTree.ASAS_LIGEIRAS)) rapidez *= 1.12D;
        setBaseAttribute(Attributes.MAX_HEALTH, (GuardianProgression.maxHealth(level) + 4.0D * infusoes[0]) * vidaClasse);
        setBaseAttribute(Attributes.ATTACK_DAMAGE, GuardianProgression.attackDamage(level) + 1.0D * infusoes[1] + ataqueClasse);
        setBaseAttribute(Attributes.ARMOR, GuardianProgression.armor(level) + 1.0D * infusoes[3] + armaduraClasse);
        setBaseAttribute(Attributes.FLYING_SPEED, GuardianProgression.flyingSpeed(level) * rapidez);
        setBaseAttribute(Attributes.MOVEMENT_SPEED, GuardianProgression.moveSpeed(level) * rapidez);
        this.setHealth(Math.min(this.getHealth(), this.getMaxHealth()));
    }

    private void setBaseAttribute(net.minecraft.core.Holder<net.minecraft.world.entity.ai.attributes.Attribute> attribute,
                                 double value) {
        net.minecraft.world.entity.ai.attributes.AttributeInstance instance = this.getAttribute(attribute);
        if (instance != null) instance.setBaseValue(value);
    }

    private void recalculateLevel(boolean announce) {
        int oldLevel = guardianLevel;
        int newLevel = GuardianProgression.levelForXp(guardianXp);
        guardianLevel = newLevel;
        this.entityData.set(GUARDIAN_LEVEL, guardianLevel);
        applyLevelAttributes();
        if (announce && newLevel > oldLevel) onLevelUp(oldLevel, newLevel);
    }

    private void onLevelUp(int oldLevel, int newLevel) {
        this.setHealth(Math.min(this.getMaxHealth(), this.getHealth() + this.getMaxHealth() * 0.25F));
        this.triggerAnim("attack", "levelup");
        EfeitosConfig.som(this.level(), null, this.getX(), this.getY(), this.getZ(),
                SoundEvents.PLAYER_LEVELUP, SoundSource.NEUTRAL, 0.8F, 1.25F, EfeitosConfig.Cat.GUARDIAO);
        if (this.level() instanceof ServerLevel server) {
            GuardianVfx.ring(server, GuardianVfx.rune(), this.getX(), this.getY() + 0.1D, this.getZ(), 1.2D, 16);
            GuardianVfx.spiral(server, GuardianVfx.flare(), this.getX(), this.getY(), this.getZ(), 0.9D, 2.6D, 2.0D, 26, 0.0D);
            GuardianVfx.shockwave(server, GuardianVfx.glow(), this.getX(), this.getY() + 0.5D, this.getZ(), 18, 0.3D);
            GuardianVfx.burst(server, GuardianVfx.sparkle(), this.getX(), this.getY() + 1.0D, this.getZ(), 24, 0.3D);
        }
        if (this.getOwner() instanceof Player owner) {
            StringBuilder msg = new StringBuilder("§dAmethyst Guardian alcançou o nível " + newLevel + "! §7+"
                    + (newLevel - oldLevel) + " ponto(s) de habilidade.");
            for (GuardianSkills skill : GuardianSkills.values()) {
                if (skill.unlockLevel() > oldLevel && skill.unlockLevel() <= newLevel) {
                    msg.append(" §fNova habilidade: ").append(skill.displayName()).append(".");
                }
            }
            int novosPontosClasse = GuardianClassTree.pointsForLevel(newLevel) - GuardianClassTree.pointsForLevel(oldLevel);
            if (novosPontosClasse > 0) {
                msg.append(" §f+").append(novosPontosClasse).append(" ponto(s) de classe (árvore de classes).");
            }
            if (GuardianProgression.storageSlots(newLevel) > GuardianProgression.storageSlots(oldLevel)) {
                msg.append(" §7Mochila: ").append(getUnlockedStorageSlots()).append(" espaços.");
            }
            owner.sendSystemMessage(Component.literal(msg.toString()));
        }
        syncSkillHudToOwner();
    }

    // ------------------------------------------------------------------ habilidades
    private void syncSkillHud(Player owner) {
        if (owner instanceof ServerPlayer serverPlayer) {
            net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking.send(serverPlayer,
                    br.com.amethystguardian.network.GuardianSkillHudPayload.of(
                            skillCooldowns, skillCooldownMax, getSkillRanksPacked()));
        }
    }

    private void syncSkillHudToOwner() {
        if (this.getOwner() instanceof Player owner) syncSkillHud(owner);
    }

    // ---- modo da IA e opções (sincronizados) ----
    public static final int MODE_AGGRESSIVE = 0, MODE_DEFENSIVE = 1, MODE_STAY = 2;
    private static final int OPT_AUTO_SKILLS = 1, OPT_AUTO_BUFFS = 2;

    /** 0 = agressivo (caça ameaças perto do dono), 1 = defensivo (só quem ataca), 2 = ficar. */
    public int getAiMode() { return isFollowProtectMode() ? this.entityData.get(AI_STYLE) : MODE_STAY; }
    public void setAiMode(int mode) {
        if (this.level().isClientSide()) return;
        if (mode == MODE_STAY) { setFollowProtectMode(false); return; }
        this.entityData.set(AI_STYLE, mode == MODE_DEFENSIVE ? MODE_DEFENSIVE : MODE_AGGRESSIVE);
        setFollowProtectMode(true);
    }
    public boolean isAutoSkills() { return (this.entityData.get(OPTIONS) & OPT_AUTO_SKILLS) != 0; }
    public boolean isAutoBuffs() { return (this.entityData.get(OPTIONS) & OPT_AUTO_BUFFS) != 0; }
    public void setAutoSkills(boolean on) { setOption(OPT_AUTO_SKILLS, on); }
    public void setAutoBuffs(boolean on) { setOption(OPT_AUTO_BUFFS, on); }
    private void setOption(int bit, boolean on) {
        if (this.level().isClientSide()) return;
        int v = this.entityData.get(OPTIONS);
        this.entityData.set(OPTIONS, on ? (v | bit) : (v & ~bit));
    }

    // ---- efeitos persistentes (bits lidos pelo cliente) ----
    public static final int FX_SHIELD = 1, FX_AURA = 2, FX_STORM = 4, FX_HEAL = 8, FX_DASH = 16, FX_COMBAT = 32;
    public int getFxFlags() { return this.entityData.get(FX_FLAGS); }
    private void updateFxFlags() {
        int f = 0;
        if (shieldTicks > 0) f |= FX_SHIELD;
        if (auraTicks > 0) f |= FX_AURA;
        if (stormTicks > 0) f |= FX_STORM;
        if (healTicks > 0) f |= FX_HEAL;
        if (dashTicks > 0) f |= FX_DASH;
        if (this.getTarget() != null) f |= FX_COMBAT;
        if (f != getFxFlags()) this.entityData.set(FX_FLAGS, f);
    }

    // ---- alvos ----
    private static boolean isCreeper(LivingEntity e) { return e.getType().getDescriptionId().equals("entity.minecraft.creeper"); }
    private static boolean isRangedType(LivingEntity e) {
        String id = e.getType().getDescriptionId();
        return id.equals("entity.minecraft.skeleton") || id.equals("entity.minecraft.stray") || id.equals("entity.minecraft.blaze")
                || id.equals("entity.minecraft.ghast") || id.equals("entity.minecraft.witch") || id.equals("entity.minecraft.pillager");
    }

    private boolean isSkillTarget(LivingEntity t) {
        if (t == null || !t.isAlive() || t == this || t == this.getOwner() || t instanceof Player
                || t instanceof AmethystGuardianEntity || t.isInvulnerable()
                || this.isAlliedTo(t) || !this.canAttack(t)) return false;
        return t instanceof Enemy || t == this.getTarget()
                || (t instanceof Mob mob && (mob.getTarget() == this.getOwner() || mob.getTarget() == this));
    }

    /** Distância de combate preferida: criaturas explosivas e chefes pedem mais espaço; arqueiros, menos. */
    public double idealCombatRange(LivingEntity target) {
        if (isCreeper(target)) return 11.0D;
        if (target.getMaxHealth() >= 80.0F) return 10.0D;
        if (isRangedType(target)) return 5.5D;
        return 7.5D;
    }

    private double threatScore(LivingEntity e, Player owner) {
        boolean aggressive = getAiMode() == MODE_AGGRESSIVE;
        boolean attacksUs = e instanceof Mob m && (m.getTarget() == owner || m.getTarget() == this);
        boolean engaged = attacksUs || e == owner.getLastHurtMob() || e == owner.getLastHurtByMob();
        double distOwner = Math.sqrt(e.distanceToSqr(owner));
        if (!aggressive && !engaged) return -1.0D;
        if (distOwner > 18.0D || (!engaged && distOwner > 12.0D)) return -1.0D;
        double s = 20.0D - distOwner;
        if (attacksUs) s += 45.0D;
        if (e == owner.getLastHurtByMob()) s += 25.0D;
        if (e == owner.getLastHurtMob()) s += 15.0D;
        if (isCreeper(e)) s += 30.0D;
        else if (isRangedType(e)) s += 22.0D;
        s += (1.0D - e.getHealth() / Math.max(1.0F, e.getMaxHealth())) * 14.0D;
        if (e == this.getTarget()) s += 10.0D;
        if (!this.hasLineOfSight(e)) s -= 8.0D;
        return s;
    }

    /** Escolhe o alvo mais perigoso/prioritário; troca só se o novo for claramente melhor (evita oscilar). */
    private void updateThreatTarget() {
        if (!(this.getOwner() instanceof Player owner) || !this.isFollowProtectMode()) return;
        LivingEntity current = this.getTarget();
        LivingEntity best = null;
        double bestScore = 0.0D;
        for (LivingEntity e : this.level().getEntitiesOfClass(LivingEntity.class,
                owner.getBoundingBox().inflate(18.0D), this::isSkillTarget)) {
            double sc = threatScore(e, owner);
            if (sc > bestScore) { bestScore = sc; best = e; }
        }
        boolean currentOk = isSkillTarget(current) && current.distanceToSqr(owner) <= 22.0D * 22.0D;
        if (best != null) {
            if (!currentOk || (best != current && bestScore > threatScore(current, owner) + 8.0D)) this.setTarget(best);
        } else if (!currentOk && current != null) {
            this.setTarget(null);
        }
    }

    /** Alvo da habilidade: IA usa o alvo de combate; jogador usa a mira (cone ~40°) com apoio do alvo atual. */
    private LivingEntity pickSkillTarget(Player owner, double range, boolean ai) {
        LivingEntity current = this.getTarget();
        if (ai && isSkillTarget(current) && this.distanceToSqr(current) <= range * range) return current;
        Vec3 eye = owner.getEyePosition();
        Vec3 look = owner.getLookAngle();
        LivingEntity best = null;
        double bestDot = 0.76D;
        for (LivingEntity t : this.level().getEntitiesOfClass(LivingEntity.class,
                owner.getBoundingBox().inflate(range), this::isSkillTarget)) {
            Vec3 to = t.position().add(0.0D, t.getBbHeight() * 0.5D, 0.0D).subtract(eye);
            double dist = to.length();
            if (dist < 0.5D || dist > range) continue;
            double dot = to.scale(1.0D / dist).dot(look) + (t == current ? 0.05D : 0.0D);
            if (dot > bestDot) { bestDot = dot; best = t; }
        }
        if (best == null && isSkillTarget(current) && current.distanceToSqr(owner) <= range * range) best = current;
        return best;
    }

    /** Ponto de mira com antecipação do movimento do alvo. */
    private Vec3 leadPoint(Vec3 from, LivingEntity t, double projectileSpeed) {
        Vec3 center = t.position().add(0.0D, t.getBbHeight() * 0.55D, 0.0D);
        double ticks = Math.min(18.0D, center.distanceTo(from) / Math.max(0.1D, projectileSpeed));
        Vec3 v = t.getDeltaMovement();
        return center.add(v.x * ticks, Math.max(-0.1D, v.y) * ticks * 0.3D, v.z * ticks);
    }

    private void dealSkillDamage(LivingEntity target, float amount) {
        // (1.10.0) Caçada: +40% contra alvos com menos da metade da vida.
        if (hasClassNode(GuardianClassTree.CACADA) && target.getHealth() < target.getMaxHealth() * 0.5F) amount *= 1.4F;
        // Fonte "mobAttack": o Guardião é a causa, então a morte rende XP integral a ele (evento AFTER_DEATH).
        boolean feriu = false;
        if (this.level() instanceof ServerLevel serverLevel) {
            feriu = target.hurtServer(serverLevel, this.damageSources().mobAttack(this), amount);
        } else {
            target.hurt(this.damageSources().mobAttack(this), amount);
        }
        // (1.10.0) Sede de Cristal: recupera 10% do dano causado.
        if (feriu && hasClassNode(GuardianClassTree.SEDE_DE_CRISTAL)) this.heal(amount * 0.10F);
    }

    private float skillDamage(double multiplier, int rank) {
        return (float) (this.getAttributeValue(Attributes.ATTACK_DAMAGE) * multiplier * (1.0D + 0.22D * (rank - 1))
                * classSkillDamageFactor());
    }

    /** (1.10.0) Muralha Viva reduz o dano recebido; Espinhos de Ametista devolve parte do golpe corpo a corpo. */
    @Override
    public boolean hurtServer(ServerLevel level, net.minecraft.world.damagesource.DamageSource source, float amount) {
        if (hasClassNode(GuardianClassTree.MURALHA_VIVA)) amount *= 0.75F;
        boolean ferido = super.hurtServer(level, source, amount);
        if (ferido && amount > 0.0F && hasClassNode(GuardianClassTree.ESPINHOS_DE_AMETISTA)
                && source.getEntity() instanceof LivingEntity atacante && source.getDirectEntity() == atacante
                && atacante != this && atacante != this.getOwner() && atacante.isAlive()) {
            atacante.hurtServer(level, this.damageSources().mobAttack(this), amount * 0.25F);
        }
        return ferido;
    }

    // ---- mordida (corpo a corpo) com "wind-up" sincronizado com a animação ----
    public void tryBite(LivingEntity target) {
        if (this.level().isClientSide() || attackAnimationCooldown > 0 || biteWindup > 0) return;
        if (this.distanceToSqr(target) > 6.25D) return;
        attackAnimationCooldown = 22;
        biteWindup = 7;
        biteTargetId = target.getId();
        this.triggerAnim("attack", "attack");
    }

    private void tickBite() {
        if (biteWindup <= 0) return;
        if (--biteWindup > 0) return;
        Entity e = this.level().getEntity(biteTargetId);
        if (e instanceof LivingEntity t && isSkillTarget(t) && this.distanceToSqr(t) <= 9.0D) {
            float mordida = (float) this.getAttributeValue(Attributes.ATTACK_DAMAGE);
            // (1.10.0) Instinto Predador: 20% de chance de dano dobrado.
            boolean critico = hasClassNode(GuardianClassTree.INSTINTO_PREDADOR) && this.getRandom().nextFloat() < 0.20F;
            if (critico) mordida *= 2.0F;
            dealSkillDamage(t, mordida);
            if (critico && this.level() instanceof ServerLevel serverCrit) {
                EfeitosConfig.particulas(serverCrit, ParticleTypes.CRIT, t.getX(), t.getY() + t.getBbHeight() * 0.6D, t.getZ(), 10, 0.3D, 0.3D, 0.3D, 0.2D);
            }
            Vec3 away = t.position().subtract(this.position());
            away = new Vec3(away.x, 0.0D, away.z);
            if (away.lengthSqr() > 1.0E-4D) { away = away.normalize().scale(0.35D); t.push(away.x, 0.18D, away.z); }
            if (this.level() instanceof ServerLevel server) {
                GuardianVfx.burst(server, GuardianVfx.shard(), t.getX(), t.getY() + t.getBbHeight() * 0.5D, t.getZ(), 6, 0.12D);
            }
        }
    }

    // ---- ferramentas de administração (comandos /amethystguardian) ----
    public void adminSetLevel(int level) {
        if (this.level().isClientSide()) return;
        level = Math.max(1, Math.min(GuardianProgression.MAX_LEVEL, level));
        guardianXp = GuardianProgression.totalXpForLevel(level);
        this.entityData.set(GUARDIAN_XP, guardianXp);
        recalculateLevel(true);
        if (GuardianSkills.totalRanks(getSkillRanksPacked()) > getGuardianLevel() - 1) resetSkills();
        if (!GuardianClassTree.isValid(getClassNodes(), getGuardianLevel())) resetClassTree();
        this.setHealth(this.getMaxHealth());
    }
    public void adminSetXp(int xp) {
        if (this.level().isClientSide()) return;
        guardianXp = Math.max(0, Math.min(GuardianProgression.maxXp(), xp));
        this.entityData.set(GUARDIAN_XP, guardianXp);
        recalculateLevel(true);
        if (GuardianSkills.totalRanks(getSkillRanksPacked()) > getGuardianLevel() - 1) resetSkills();
        if (!GuardianClassTree.isValid(getClassNodes(), getGuardianLevel())) resetClassTree();
    }
    public void adminSetSkillRank(int slot, int rank) {
        if (this.level().isClientSide() || slot < 0 || slot >= GuardianSkills.COUNT) return;
        rank = Math.max(0, Math.min(GuardianSkills.MAX_RANK, rank));
        this.entityData.set(SKILL_RANKS, GuardianSkills.withRank(getSkillRanksPacked(), slot, rank));
        syncSkillHudToOwner();
    }
    public void adminResetCooldowns() {
        if (this.level().isClientSide()) return;
        java.util.Arrays.fill(skillCooldowns, 0);
        aiGlobalCooldown = 0;
        syncSkillHudToOwner();
    }
    public boolean adminCast(Player owner, int slot) {
        if (slot < 0 || slot >= GuardianSkills.COUNT) return false;
        skillCooldowns[slot] = 0;
        return castSkill(owner, slot, false);
    }
    private boolean adminInvulnerable;
    public void adminSetInvulnerable(boolean on) { adminInvulnerable = on; if (on) this.setHealth(this.getMaxHealth()); }
    public void adminHeal() {
        if (this.level().isClientSide()) return;
        this.setHealth(this.getMaxHealth());
        this.removeAllEffects();
    }
    public void adminClearStorage() {
        guardianStorage.clearContent();
        guardianStorage.setChanged();
    }

    // ---- uso de habilidades ----
    public boolean isSkillReady(int slot) {
        return slot >= 0 && slot < GuardianSkills.COUNT && getSkillRank(slot) > 0 && skillCooldowns[slot] <= 0;
    }

    /** Servidor: jogador pediu a habilidade (tecla). */
    public boolean tryCastSkill(Player owner, int slot) { return castSkill(owner, slot, false); }

    private boolean castSkill(Player owner, int slot, boolean ai) {
        if (this.level().isClientSide() || !this.isTame() || !this.isOwnedBy(owner)
                || !this.isAlive() || slot < 0 || slot >= GuardianSkills.COUNT) return false;
        GuardianSkills skill = GuardianSkills.get(slot);
        int rank = getSkillRank(slot);
        if (rank <= 0) {
            if (!ai) {
                boolean unlocked = getGuardianLevel() >= skill.unlockLevel();
                owner.sendSystemMessage(Component.literal(unlocked
                        ? "§d" + skill.displayName() + "§7: gaste um ponto no menu (aba Habilidades)."
                        : "§d" + skill.displayName() + "§7: desbloqueia no nível " + skill.unlockLevel() + "."));
            }
            return false;
        }
        if (skillCooldowns[slot] > 0 || dashTicks > 0) return false;

        boolean ok;
        casterIsAi = ai;
        try {
            ok = switch (slot) {
                case GuardianSkills.S_NOVA -> castNova(owner, rank);
                case GuardianSkills.S_BURST -> castBurst(owner, rank, ai);
                case GuardianSkills.S_DASH -> castDash(owner, rank, ai);
                case GuardianSkills.S_HEAL -> castHeal(owner, rank);
                case GuardianSkills.S_STORM -> castStorm(owner, rank, ai);
                case GuardianSkills.S_SHIELD -> castShield(owner, rank);
                case GuardianSkills.S_AURA -> castAura(owner, rank);
                default -> false;
            };
        } finally {
            casterIsAi = false;
        }
        if (!ok) return false;
        int cd = (int) Math.max(40, Math.round(skill.cooldownFor(rank) * classCooldownFactor()));
        skillCooldowns[slot] = cd;
        skillCooldownMax[slot] = cd;
        this.triggerAnim("attack", skill.animationTrigger());
        if (ai) aiGlobalCooldown = 14;
        syncSkillHud(owner);
        return true;
    }

    private boolean castNova(Player owner, int rank) {
        if (!(this.level() instanceof ServerLevel server)) return false;
        double radius = 3.5D + 0.5D * rank;
        float dmg = skillDamage(1.4D, rank);
        AABB box = this.getBoundingBox().inflate(radius, 1.8D, radius);
        for (LivingEntity t : server.getEntitiesOfClass(LivingEntity.class, box, this::isSkillTarget)) {
            if (this.distanceToSqr(t) > radius * radius) continue;
            dealSkillDamage(t, dmg);
            Vec3 away = t.position().subtract(this.position());
            away = new Vec3(away.x, 0.0D, away.z);
            away = away.lengthSqr() < 1.0E-4D ? new Vec3(1.0D, 0.0D, 0.0D) : away.normalize();
            t.push(away.x * (0.9D + 0.1D * rank), 0.38D, away.z * (0.9D + 0.1D * rank));
            GuardianVfx.burst(server, GuardianVfx.shard(), t.getX(), t.getY() + t.getBbHeight() * 0.5D, t.getZ(), 8, 0.16D);
        }
        double x = this.getX(), y = this.getY() + 0.12D, z = this.getZ();
        // Onda: runas no chão, anel de brilho se expandindo e cristais brotando.
        GuardianVfx.ring(server, GuardianVfx.rune(), x, y, z, radius * 0.5D, 10);
        GuardianVfx.ring(server, GuardianVfx.rune(), x, y, z, radius, 18);
        GuardianVfx.shockwave(server, GuardianVfx.flare(), x, y + 0.2D, z, 28, 0.55D);
        GuardianVfx.shockwave(server, GuardianVfx.glow(), x, y + 0.5D, z, 16, 0.32D);
        GuardianVfx.spikes(server, x, y, z, radius * 0.85D, 12, 1.6D);
        GuardianVfx.burst(server, GuardianVfx.sparkle(), x, y + 0.7D, z, 22, 0.35D);
        EfeitosConfig.som(this.level(), null, x, y, z, SoundEvents.AMETHYST_CLUSTER_BREAK, SoundSource.NEUTRAL, 1.1F, 0.7F, EfeitosConfig.Cat.GUARDIAO);
        EfeitosConfig.som(this.level(), null, x, y, z, SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.NEUTRAL, 1.0F, 0.55F, EfeitosConfig.Cat.GUARDIAO);
        return true;
    }

    private boolean castBurst(Player owner, int rank, boolean ai) {
        burstShotsLeft = 3 + (rank >= 3 ? 1 : 0) + (rank >= 5 ? 1 : 0);
        burstDelay = 6;                        // espera a boca carregar na animação
        burstScale = 0.55F + 0.07F * rank;     // fração do dano do projétil por tiro
        burstAi = ai;
        EfeitosConfig.som(this.level(), null, this.getX(), this.getY(), this.getZ(),
                SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.NEUTRAL, 0.8F, 0.9F, EfeitosConfig.Cat.GUARDIAO);
        return true;
    }

    private void tickBurst() {
        if (burstShotsLeft <= 0) return;
        if (burstDelay-- > 0) {
            spawnMouthChargeParticles();
            if (this.level() instanceof ServerLevel s && burstDelay % 2 == 0) {
                Vec3 m = mouthPos();
                GuardianVfx.burst(s, GuardianVfx.sparkle(), m.x, m.y, m.z, 3, -0.06D);
            }
            return;
        }
        burstDelay = 3;
        burstShotsLeft--;
        if (!(this.level() instanceof ServerLevel server) || !(this.getOwner() instanceof Player owner)) {
            burstShotsLeft = 0;
            return;
        }
        LivingEntity target = pickSkillTarget(owner, 28.0D, burstAi);
        Vec3 mouth = mouthPos();
        Vec3 aim;
        if (target != null) {
            Vec3 p = leadPoint(mouth, target, 1.55D);
            aim = p.subtract(mouth);
            this.lookAt(target, 40.0F, 40.0F);
        } else {
            aim = owner.getLookAngle();
        }
        double jitter = (this.random.nextDouble() - 0.5D) * (burstAi ? 0.16D : 0.24D);
        double cos = Math.cos(jitter), sin = Math.sin(jitter);
        AmethystBoltEntity bolt = new AmethystBoltEntity(this.level(), this);
        bolt.setPos(mouth.x, mouth.y, mouth.z);
        bolt.setDamageScale(burstScale);
        if (target != null) bolt.setHoming(target);
        bolt.shoot(aim.x * cos - aim.z * sin, aim.y, aim.x * sin + aim.z * cos, 1.55F, 0.2F);
        server.addFreshEntity(bolt);
        GuardianVfx.burst(server, GuardianVfx.shard(), mouth.x, mouth.y, mouth.z, 4, 0.12D);
        GuardianVfx.burst(server, GuardianVfx.flare(), mouth.x, mouth.y, mouth.z, 2, 0.05D);
        EfeitosConfig.som(this.level(), null, this.getX(), this.getY(), this.getZ(),
                SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.NEUTRAL, 0.6F, 1.5F + this.random.nextFloat() * 0.3F, EfeitosConfig.Cat.GUARDIAO);
    }

    private boolean castDash(Player owner, int rank, boolean ai) {
        Vec3 dir;
        dashTargetId = -1;
        if (ai && aiDashEscape) {
            dir = owner.position().add(0.0D, 1.4D, 0.0D).subtract(this.position());
        } else {
            LivingEntity t = pickSkillTarget(owner, 22.0D, ai);
            if (t != null) {
                dir = t.position().add(0.0D, t.getBbHeight() * 0.5D, 0.0D)
                        .subtract(this.position().add(0.0D, this.getBbHeight() * 0.5D, 0.0D));
                dashTargetId = t.getId();
            } else if (ai) {
                return false;
            } else {
                Vec3 look = owner.getLookAngle();
                dir = new Vec3(look.x, Math.max(-0.2D, Math.min(0.3D, look.y)), look.z);
            }
        }
        if (dir.lengthSqr() < 1.0E-4D) return false;
        dashDir = dir.normalize();
        dashTicks = 9 + rank;
        dashHit.clear();
        this.navigation.stop();
        float yaw = (float) Math.toDegrees(Math.atan2(-dashDir.x, dashDir.z));
        this.setYRot(yaw);
        this.yBodyRot = yaw;
        this.setYHeadRot(yaw);
        if (this.level() instanceof ServerLevel server) {
            GuardianVfx.burst(server, GuardianVfx.flare(), this.getX(), this.getY() + 0.5D, this.getZ(), 10, 0.2D);
            GuardianVfx.ring(server, GuardianVfx.rune(), this.getX(), this.getY() + 0.1D, this.getZ(), 0.9D, 10);
        }
        EfeitosConfig.som(this.level(), null, this.getX(), this.getY(), this.getZ(),
                SoundEvents.AMETHYST_CLUSTER_BREAK, SoundSource.NEUTRAL, 0.9F, 1.3F, EfeitosConfig.Cat.GUARDIAO);
        return true;
    }

    /** Início do tick: mantém a velocidade da investida, persegue o alvo e fere o que atravessa. */
    private void applyDashMotion() {
        dashTicks--;
        if (dashTargetId >= 0 && this.level().getEntity(dashTargetId) instanceof LivingEntity t && t.isAlive()) {
            Vec3 want = t.position().add(0.0D, t.getBbHeight() * 0.5D, 0.0D)
                    .subtract(this.position().add(0.0D, this.getBbHeight() * 0.5D, 0.0D));
            if (want.lengthSqr() > 1.0E-4D) dashDir = dashDir.scale(0.6D).add(want.normalize().scale(0.4D)).normalize();
        }
        this.setDeltaMovement(dashDir.scale(1.05D));
        float yaw = (float) Math.toDegrees(Math.atan2(-dashDir.x, dashDir.z));
        this.setYRot(yaw);
        this.yBodyRot = yaw;
        if (this.level() instanceof ServerLevel server) {
            int rank = Math.max(1, getSkillRank(GuardianSkills.S_DASH));
            float dmg = skillDamage(1.2D, rank);
            for (LivingEntity t : server.getEntitiesOfClass(LivingEntity.class,
                    this.getBoundingBox().inflate(1.1D), this::isSkillTarget)) {
                if (!dashHit.add(t.getId())) continue;
                dealSkillDamage(t, dmg);
                t.push(dashDir.x * 0.9D, 0.3D, dashDir.z * 0.9D);
                GuardianVfx.burst(server, GuardianVfx.shard(), t.getX(), t.getY() + t.getBbHeight() * 0.5D, t.getZ(), 10, 0.2D);
                GuardianVfx.burst(server, GuardianVfx.flare(), t.getX(), t.getY() + t.getBbHeight() * 0.5D, t.getZ(), 3, 0.05D);
                EfeitosConfig.som(this.level(), null, t.getX(), t.getY(), t.getZ(), SoundEvents.AMETHYST_CLUSTER_BREAK,
                        SoundSource.NEUTRAL, 0.8F, 1.4F, EfeitosConfig.Cat.GUARDIAO);
            }
            // Rastro: fita luminosa atrás do corpo.
            for (int i = 0; i < 3; i++) {
                EfeitosConfig.particulas(server, GuardianVfx.flare(), this.getX() - dashDir.x * (0.4D + i * 0.45D),
                        this.getY() + 0.55D - dashDir.y * (0.4D + i * 0.45D), this.getZ() - dashDir.z * (0.4D + i * 0.45D),
                        1, 0.04D, 0.04D, 0.04D, 0.0D);
            }
            EfeitosConfig.particulas(server, GuardianVfx.shard(), this.getX(), this.getY() + 0.5D, this.getZ(), 1, 0.2D, 0.2D, 0.2D, 0.02D);
        }
        if (this.horizontalCollision) dashTicks = 0;
        if (dashTicks <= 0) {
            this.setDeltaMovement(this.getDeltaMovement().scale(0.25D));
            if (this.level() instanceof ServerLevel server) {
                GuardianVfx.shockwave(server, GuardianVfx.glow(), this.getX(), this.getY() + 0.4D, this.getZ(), 10, 0.25D);
            }
        }
    }

    private boolean castHeal(Player owner, int rank) {
        if (owner.distanceToSqr(this) > 40.0D * 40.0D) return false;
        float amount = 4.0F + 2.0F * rank;
        owner.heal(amount);
        owner.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 60 + 20 * rank, 1, false, true, true));
        if (rank >= 3) {
            owner.removeEffect(MobEffects.POISON);
            owner.removeEffect(MobEffects.WEAKNESS);
        }
        if (rank >= 5) owner.removeEffect(MobEffects.WITHER);
        this.heal(amount * 1.5F);
        healTicks = 50;
        EfeitosConfig.som(this.level(), null, owner.getX(), owner.getY(), owner.getZ(),
                SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.PLAYERS, 1.0F, 1.7F, EfeitosConfig.Cat.GUARDIAO);
        if (this.level() instanceof ServerLevel server) {
            GuardianVfx.burst(server, GuardianVfx.flare(), owner.getX(), owner.getY() + 1.0D, owner.getZ(), 14, 0.12D);
            GuardianVfx.ring(server, GuardianVfx.rune(), owner.getX(), owner.getY() + 0.1D, owner.getZ(), 1.2D, 14);
        }
        return true;
    }

    private void tickHeal() {
        if (healTicks <= 0) return;
        healTicks--;
        if (!(this.level() instanceof ServerLevel server) || !(this.getOwner() instanceof Player owner)) return;
        if (healTicks % 2 != 0) return;
        double phase = (50 - healTicks) * 0.35D;
        GuardianVfx.spiral(server, GuardianVfx.sparkle(), owner.getX(), owner.getY() + 0.05D, owner.getZ(),
                0.75D, 1.9D, 1.25D, 9, phase);
        EfeitosConfig.particulas(server, GuardianVfx.glow(), this.getX(), this.getY() + 0.7D, this.getZ(), 1, 0.25D, 0.15D, 0.25D, 0.01D);
    }

    private boolean castStorm(Player owner, int rank, boolean ai) {
        LivingEntity target = pickSkillTarget(owner, 26.0D, ai);
        if (ai && target == null) return false;
        stormTargetId = target != null ? target.getId() : -1;
        if (target != null) {
            stormCenter = target.position();
        } else {
            Vec3 look = owner.getLookAngle();
            Vec3 flat = new Vec3(look.x, 0.0D, look.z);
            flat = flat.lengthSqr() < 1.0E-4D ? new Vec3(0.0D, 0.0D, 1.0D) : flat.normalize();
            stormCenter = owner.position().add(flat.scale(7.0D));
        }
        stormTicks = 80 + 10 * rank;
        stormRank = rank;
        this.navigation.stop();
        EfeitosConfig.som(this.level(), null, this.getX(), this.getY(), this.getZ(),
                SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.NEUTRAL, 1.0F, 0.5F, EfeitosConfig.Cat.GUARDIAO);
        return true;
    }

    private void tickStorm() {
        if (stormTicks <= 0) return;
        stormTicks--;
        if (!(this.level() instanceof ServerLevel server)) return;
        // Persegue o alvo (com antecipação); se ele morreu, procura outro perto da área.
        if (stormTargetId >= 0) {
            if (this.level().getEntity(stormTargetId) instanceof LivingEntity t && t.isAlive()) {
                Vec3 v = t.getDeltaMovement();
                stormCenter = t.position().add(v.x * 4.0D, 0.0D, v.z * 4.0D);
            } else if (stormTicks % 10 == 0) {
                LivingEntity next = null;
                double bestD = 64.0D;
                for (LivingEntity e : server.getEntitiesOfClass(LivingEntity.class,
                        new AABB(stormCenter.x - 8, stormCenter.y - 4, stormCenter.z - 8,
                                 stormCenter.x + 8, stormCenter.y + 5, stormCenter.z + 8), this::isSkillTarget)) {
                    double d = e.position().distanceToSqr(stormCenter);
                    if (d < bestD) { bestD = d; next = e; }
                }
                stormTargetId = next == null ? -1 : next.getId();
            }
        }
        double radius = 2.0D + 0.4D * stormRank;
        // Marca da área + coluna de luz no centro.
        if (stormTicks % 5 == 0) {
            GuardianVfx.ring(server, GuardianVfx.rune(), stormCenter.x, stormCenter.y + 0.12D, stormCenter.z, radius, 14);
            GuardianVfx.column(server, GuardianVfx.glow(), stormCenter.x, stormCenter.y, stormCenter.z, 6.0D, 7, 0.1D);
        }
        // Feixe de energia do Guardião até a área (mostra a conexão).
        if (stormTicks % 4 == 0) {
            GuardianVfx.beam(server, GuardianVfx.sparkle(),
                    this.position().add(0.0D, this.getBbHeight() + 0.5D, 0.0D), stormCenter.add(0.0D, 5.5D, 0.0D), 1.2D);
        }
        if (stormTicks % 3 != 0) return;
        float dmg = skillDamage(0.9D, stormRank);
        for (int n = 0; n < 2; n++) {
            double x, z;
            if (n == 0 && stormTargetId >= 0) {         // 1 golpe sempre sobre o alvo perseguido
                x = stormCenter.x + (this.random.nextDouble() - 0.5D) * 0.8D;
                z = stormCenter.z + (this.random.nextDouble() - 0.5D) * 0.8D;
            } else {
                double ang = this.random.nextDouble() * Math.PI * 2.0D;
                double dist = Math.sqrt(this.random.nextDouble()) * radius;
                x = stormCenter.x + Math.cos(ang) * dist;
                z = stormCenter.z + Math.sin(ang) * dist;
            }
            double y = stormCenter.y;
            for (int h = 6; h >= 0; h--) {
                EfeitosConfig.particulas(server, GuardianVfx.shard(), x, y + h * 0.85D, z, 0, 0.0D, -1.0D, 0.0D, 0.25D);
            }
            GuardianVfx.burst(server, GuardianVfx.flare(), x, y + 0.2D, z, 4, 0.1D);
            GuardianVfx.shockwave(server, GuardianVfx.glow(), x, y + 0.15D, z, 8, 0.18D);
            for (LivingEntity t : server.getEntitiesOfClass(LivingEntity.class,
                    new AABB(x - 1.6D, y - 1.0D, z - 1.6D, x + 1.6D, y + 2.6D, z + 1.6D), this::isSkillTarget)) {
                dealSkillDamage(t, dmg);
            }
            EfeitosConfig.som(this.level(), null, x, y, z, SoundEvents.AMETHYST_CLUSTER_BREAK, SoundSource.NEUTRAL, 0.6F,
                    0.9F + this.random.nextFloat() * 0.5F, EfeitosConfig.Cat.GUARDIAO);
        }
    }

    // ---- buffs ----
    private boolean castShield(Player owner, int rank) {
        if (owner.distanceToSqr(this) > 40.0D * 40.0D) return false;
        shieldCharges = 2 + (rank >= 3 ? 1 : 0) + (rank >= 5 ? 1 : 0);
        shieldMaxTicks = (10 + 2 * rank) * 20;
        shieldTicks = shieldMaxTicks;
        owner.addEffect(new MobEffectInstance(br.com.amethystguardian.AmethystGuardianFabric.AMETHYST_SHIELD_EFFECT,
                60, 0, false, false, true));
        if (this.level() instanceof ServerLevel server) {
            GuardianVfx.ring(server, GuardianVfx.rune(), owner.getX(), owner.getY() + 0.1D, owner.getZ(), 1.3D, 16);
            GuardianVfx.spiral(server, GuardianVfx.flare(), owner.getX(), owner.getY(), owner.getZ(), 1.0D, 2.2D, 1.5D, 18, 0.0D);
            GuardianVfx.shockwave(server, GuardianVfx.glow(), owner.getX(), owner.getY() + 0.9D, owner.getZ(), 14, 0.2D);
        }
        EfeitosConfig.som(this.level(), null, owner.getX(), owner.getY(), owner.getZ(),
                SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.PLAYERS, 1.0F, 1.2F, EfeitosConfig.Cat.GUARDIAO);
        syncShieldHud(owner);
        return true;
    }

    private void endShield() {
        shieldTicks = 0;
        shieldCharges = 0;
        if (this.getOwner() instanceof Player owner) {
            owner.removeEffect(br.com.amethystguardian.AmethystGuardianFabric.AMETHYST_SHIELD_EFFECT);
            syncShieldHud(owner);
            if (this.level() instanceof ServerLevel server) {
                GuardianVfx.burst(server, GuardianVfx.sparkle(), owner.getX(), owner.getY() + 1.0D, owner.getZ(), 10, 0.15D);
            }
        }
    }

    private boolean castAura(Player owner, int rank) {
        if (owner.distanceToSqr(this) > 40.0D * 40.0D) return false;
        int dur = (12 + 3 * rank) * 20;
        int strength = rank >= 3 ? 1 : 0;
        int speed = rank >= 4 ? 1 : 0;
        owner.addEffect(new MobEffectInstance(MobEffects.STRENGTH, dur, strength, false, true, true));
        owner.addEffect(new MobEffectInstance(MobEffects.SPEED, dur, speed, false, true, true));
        this.addEffect(new MobEffectInstance(MobEffects.STRENGTH, dur, strength, false, false, false));
        this.addEffect(new MobEffectInstance(MobEffects.SPEED, dur, speed, false, false, false));
        if (rank >= 5) {
            owner.addEffect(new MobEffectInstance(MobEffects.RESISTANCE, dur, 0, false, true, true));
        }
        auraTicks = dur;
        if (this.level() instanceof ServerLevel server) {
            GuardianVfx.shockwave(server, GuardianVfx.flare(), owner.getX(), owner.getY() + 0.3D, owner.getZ(), 24, 0.4D);
            GuardianVfx.ring(server, GuardianVfx.rune(), owner.getX(), owner.getY() + 0.1D, owner.getZ(), 1.6D, 18);
            GuardianVfx.column(server, GuardianVfx.glow(), owner.getX(), owner.getY(), owner.getZ(), 2.6D, 8, 0.2D);
        }
        EfeitosConfig.som(this.level(), null, owner.getX(), owner.getY(), owner.getZ(),
                SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.PLAYERS, 1.0F, 0.8F, EfeitosConfig.Cat.GUARDIAO);
        return true;
    }

    private void tickAura() {
        if (auraTicks <= 0) return;
        auraTicks--;
        if (!(this.level() instanceof ServerLevel server) || auraTicks % 6 != 0) return;
        if (this.getOwner() instanceof Player owner) {
            double a = auraTicks * 0.25D;
            EfeitosConfig.particulas(server, GuardianVfx.sparkle(), owner.getX() + Math.cos(a) * 0.7D, owner.getY() + 0.2D,
                    owner.getZ() + Math.sin(a) * 0.7D, 0, 0.0D, 1.0D, 0.0D, 0.08D);
            EfeitosConfig.particulas(server, GuardianVfx.sparkle(), owner.getX() - Math.cos(a) * 0.7D, owner.getY() + 0.2D,
                    owner.getZ() - Math.sin(a) * 0.7D, 0, 0.0D, 1.0D, 0.0D, 0.08D);
        }
    }

    // ---- escudo: consumo ----
    /** Bloqueia um golpe no dono. Se o escudo não estiver armado, a opção "buffs automáticos" pode armá-lo na hora. */
    public boolean tryConsumeAmethystShieldCharge(Player owner) {
        if (this.level().isClientSide() || !this.isTame() || owner == null || !this.isOwnedBy(owner)) return false;
        if (shieldTicks <= 0 && isAutoBuffs() && isSkillReady(GuardianSkills.S_SHIELD)) {
            castSkill(owner, GuardianSkills.S_SHIELD, true);
        }
        if (shieldTicks <= 0 || shieldCharges <= 0) return false;
        shieldCharges--;
        spawnAmethystShieldVisuals(owner, shieldCharges);
        if (shieldCharges == 0) endShield(); else syncShieldHud(owner);
        return true;
    }

    // ---- cérebro: decide sozinho quando usar cada habilidade ----
    private int countSkillTargets(double radius) {
        return this.level().getEntitiesOfClass(LivingEntity.class, this.getBoundingBox().inflate(radius, 3.0D, radius),
                this::isSkillTarget).size();
    }

    private void tickSkillBrain() {
        if (aiGlobalCooldown > 0) { aiGlobalCooldown--; return; }
        if (this.tickCount % 4 != 0 || !this.isTame() || !this.isAlive()
                || dashTicks > 0 || burstShotsLeft > 0 || stormTicks > 0 || biteWindup > 0) return;
        if (!(this.getOwner() instanceof Player owner) || owner.distanceToSqr(this) > 30.0D * 30.0D) return;

        // Detecta que o dono apanhou (queda de vida) para reagir mesmo sem ver quem bateu.
        if (owner.getHealth() < lastOwnerHealth - 0.5F) ownerHurtTick = this.tickCount;
        lastOwnerHealth = owner.getHealth();
        boolean ownerHurtRecently = this.tickCount - ownerHurtTick < 60;

        LivingEntity target = this.getTarget();
        boolean hasTarget = isSkillTarget(target);

        // 1) Buffs automáticos (opção do menu).
        if (isAutoBuffs()) {
            boolean ownerLow = owner.getHealth() < owner.getMaxHealth() * 0.45F;
            boolean selfLow = this.getHealth() < this.getMaxHealth() * 0.35F;
            if ((ownerLow || selfLow) && isSkillReady(GuardianSkills.S_HEAL)
                    && castSkill(owner, GuardianSkills.S_HEAL, true)) return;

            boolean threat = ownerHurtRecently;
            if (!threat) {
                for (LivingEntity e : this.level().getEntitiesOfClass(LivingEntity.class,
                        owner.getBoundingBox().inflate(12.0D), this::isSkillTarget)) {
                    if (e instanceof Mob m && m.getTarget() == owner) { threat = true; break; }
                }
            }
            if (threat && shieldTicks <= 0 && isSkillReady(GuardianSkills.S_SHIELD)
                    && castSkill(owner, GuardianSkills.S_SHIELD, true)) return;

            if (hasTarget && auraTicks <= 0 && isSkillReady(GuardianSkills.S_AURA)
                    && (countSkillTargets(10.0D) >= 3 || target.getMaxHealth() >= 80.0F)
                    && castSkill(owner, GuardianSkills.S_AURA, true)) return;
        }

        // 2) Habilidades de ataque automáticas.
        if (!isAutoSkills() || !hasTarget || !this.isFollowProtectMode()) return;
        double dist = this.distanceTo(target);
        boolean los = this.hasLineOfSight(target);
        boolean lowHp = this.getHealth() < this.getMaxHealth() * 0.30F;

        // Fuga: investida de volta ao dono quando ferido com inimigo colado.
        if (lowHp && dist < 5.0D && isSkillReady(GuardianSkills.S_DASH)) {
            aiDashEscape = true;
            boolean ok = castSkill(owner, GuardianSkills.S_DASH, true);
            aiDashEscape = false;
            if (ok) return;
        }

        int rankNova = getSkillRank(GuardianSkills.S_NOVA);
        double novaRadius = 3.5D + 0.5D * Math.max(1, rankNova);
        if (isSkillReady(GuardianSkills.S_NOVA)) {
            int near = countSkillTargets(novaRadius - 0.4D);
            if (near >= 2 || (near >= 1 && dist <= 3.4D)) {
                if (castSkill(owner, GuardianSkills.S_NOVA, true)) return;
            }
        }
        if (isSkillReady(GuardianSkills.S_STORM) && los && dist <= 22.0D) {
            int cluster = this.level().getEntitiesOfClass(LivingEntity.class, target.getBoundingBox().inflate(5.0D),
                    this::isSkillTarget).size();
            if (cluster >= 3 || target.getMaxHealth() >= 80.0F) {
                if (castSkill(owner, GuardianSkills.S_STORM, true)) return;
            }
        }
        if (isSkillReady(GuardianSkills.S_DASH) && los && dist >= 7.0D && dist <= 18.0D && !lowHp) {
            if (castSkill(owner, GuardianSkills.S_DASH, true)) return;
        }
        if (isSkillReady(GuardianSkills.S_BURST) && los && dist > 3.5D && dist <= 26.0D) {
            castSkill(owner, GuardianSkills.S_BURST, true);
        }
    }

    private void tickSkills() {
        if (adminInvulnerable && this.getHealth() < this.getMaxHealth()) this.setHealth(this.getMaxHealth());
        for (int i = 0; i < skillCooldowns.length; i++) if (skillCooldowns[i] > 0) skillCooldowns[i]--;
        if (shieldTicks > 0 && --shieldTicks == 0) endShield();
        if (attackAnimationCooldown < 0) attackAnimationCooldown = 0;
        tickBite();
        tickBurst();
        tickHeal();
        tickStorm();
        tickAura();
        if (this.tickCount % 8 == 0 && this.isTame()) updateThreatTarget();
        tickSkillBrain();
        if (this.tickCount % 4 == 0) updateFxFlags();
    }

    @Override
    public void registerControllers(
            AnimatableManager.ControllerRegistrar controllers
    ) {
        controllers.add(
                new AnimationController<AmethystGuardianEntity>(
                        "movement",
                        state -> {
                            AmethystGuardianEntity entity = AmethystGuardianEntity.this;
                            boolean grounded = entity.onGround();
                            double horizontal = entity.getDeltaMovement().horizontalDistanceSqr();

                            // No chão: sentado (modo Ficar), parado ou andando.
                            if (grounded) {
                                if (!entity.isFollowProtectMode()) return state.setAndContinue(SIT);
                                return state.setAndContinue(horizontal > 1.0E-4D ? WALK : IDLE);
                            }
                            // No ar: voo em movimento ou pairando com batida de asas.
                            boolean moving = state.isMoving() || horizontal > 1.0E-5D
                                    || Math.abs(entity.getDeltaMovement().y) > 1.0E-3D;
                            return state.setAndContinue(moving ? FLY : WING_FLAP);
                        }
                ).setTransitionTicks(5)
        );

        controllers.add(
                new AnimationController<AmethystGuardianEntity>(
                        "attack", 0, state -> PlayState.STOP
                ).triggerableAnim("attack", ATTACK)
                 .triggerableAnim("magic_attack", MAGIC_ATTACK)
                 .triggerableAnim("happy", HAPPY)
                 .triggerableAnim("levelup", LEVEL_UP)
                 .triggerableAnim("skill_nova", SKILL_NOVA)
                 .triggerableAnim("skill_burst", SKILL_BURST)
                 .triggerableAnim("skill_dash", SKILL_DASH)
                 .triggerableAnim("skill_heal", SKILL_HEAL)
                 .triggerableAnim("skill_storm", SKILL_STORM)
                 .triggerableAnim("skill_shield", SKILL_SHIELD)
                 .triggerableAnim("skill_aura", SKILL_AURA)
        );
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.geoCache;
    }

    /** (1.9.12) cada jogador ouve esta criatura com o volume da categoria dele (Configurações → Sons). */
    @Override
    public void playSound(net.minecraft.sounds.SoundEvent som, float volume, float tom) {
        if (!this.isSilent()) br.com.amethystguardian.config.EfeitosConfig.som(this.level(), null, this.getX(), this.getY(), this.getZ(),
                som, this.getSoundSource(), volume, tom, br.com.amethystguardian.config.EfeitosConfig.Cat.GUARDIAO);
    }
}
