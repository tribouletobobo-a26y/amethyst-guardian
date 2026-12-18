package br.com.amethystguardian.boss;

import br.com.amethystguardian.config.EfeitosConfig;

import br.com.amethystguardian.entity.GuardianVfx;
import br.com.amethystguardian.item.AmethystScytheItem;
import br.com.amethystguardian.sound.AmethystSounds;
import com.geckolib.animatable.GeoEntity;
import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.animation.AnimationController;
import com.geckolib.animation.RawAnimation;
import com.geckolib.animation.object.PlayState;
import com.geckolib.util.GeckoLibUtil;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.BossEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EntityTypes;
import br.com.amethystguardian.util.Empurrao;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.monster.Vex;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;

/**
 * Colosso de Ametista — chefe em 3 fases: um guardião de pedra de geodo e ametista com chifres de calcita e uma Foice de Ametista.
 * Fase 1 (>50% de vida): Gancho Ascendente, Redemoinho da Foice e Trilha de Espinhos.
 * Fase 2 (≤50%): bate no peito e ruge, e libera Investida, Salto Esmagador e Chamado dos Espíritos.
 * Fase 3 (≤20%): fúria — mais rápido, três trilhas de espinhos em leque e salto com onda dupla.
 * Santuário do Geodo: nasce ADORMECIDO na arena (NBT "ColossusDormant": 1) e acorda quando um jogador chega a 11 blocos e à vista.
 * Modelo/animações GeckoLib: geckolib/models|animations/entity/amethyst_colossus.*; projeto em blockbench/amethyst_colossus.bbmodel.
 */
public class AmethystColossusEntity extends Monster implements GeoEntity {
    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);

    private static final EntityDataAccessor<Integer> PHASE =
            SynchedEntityData.defineId(AmethystColossusEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Boolean> EMERGED =
            SynchedEntityData.defineId(AmethystColossusEntity.class, EntityDataSerializers.BOOLEAN);
    /** Adormecido (Santuário do Geodo): ajoelhado como estátua até um jogador chegar perto. */
    private static final EntityDataAccessor<Boolean> DORMANT =
            SynchedEntityData.defineId(AmethystColossusEntity.class, EntityDataSerializers.BOOLEAN);

    private static final String P = "animation.amethyst_colossus.";
    private static final RawAnimation IDLE = RawAnimation.begin().thenLoop(P + "idle");
    /** De vez em quando, parado: bate os punhos um no outro e apoia a foice no ombro, depois volta à respiração. */
    private static final RawAnimation IDLE_ALT = RawAnimation.begin().thenPlay(P + "idle_alt").thenLoop(P + "idle");
    private static final RawAnimation HIT = RawAnimation.begin().thenPlay(P + "hit");
    private static final RawAnimation WALK = RawAnimation.begin().thenLoop(P + "walk");
    private static final RawAnimation RUN = RawAnimation.begin().thenLoop(P + "run");
    private static final RawAnimation EMERGE = RawAnimation.begin().thenPlay(P + "emerge");
    private static final RawAnimation DEATH = RawAnimation.begin().thenPlayAndHold(P + "death");
    private static final RawAnimation DORMANT_ANIM = RawAnimation.begin().thenLoop(P + "dormant");
    private static final RawAnimation AWAKEN = RawAnimation.begin().thenPlay(P + "awaken");
    private static final RawAnimation UPPERCUT = RawAnimation.begin().thenPlay(P + "attack_uppercut");
    private static final RawAnimation SPIN = RawAnimation.begin().thenPlay(P + "attack_spin");
    private static final RawAnimation CHARGE = RawAnimation.begin().thenPlay(P + "attack_charge");
    private static final RawAnimation LEAP = RawAnimation.begin().thenPlay(P + "attack_leap");
    private static final RawAnimation SPIKES = RawAnimation.begin().thenPlay(P + "cast_spikes");
    private static final RawAnimation ROAR = RawAnimation.begin().thenPlay(P + "roar");
    private static final RawAnimation SUMMON = RawAnimation.begin().thenPlay(P + "summon");

    /** Ataques (máquina de estados no servidor). */
    private enum Move { NONE, UPPERCUT, SPIN, CHARGE, LEAP, SPIKES, SUMMON, ROAR, INTRO, AWAKEN }

    private static final BlockParticleOption AMETHYST_BLOCK = new BlockParticleOption(ParticleTypes.BLOCK, Blocks.AMETHYST_BLOCK.defaultBlockState());
    private static final int EMERGE_TICKS = 60, DEATH_TICKS = 64;

    private final ServerBossEvent bossEvent = new ServerBossEvent(java.util.UUID.randomUUID(),
            Component.translatable("entity.amethystguardian.amethyst_colossus"),
            BossEvent.BossBarColor.PURPLE, BossEvent.BossBarOverlay.NOTCHED_10);

    private Move move = Move.NONE;
    /** último tique em que cada entidade levou espinho (evita acertos repetidos) */
    private final java.util.Map<Integer, Integer> espinhoAcerto = new java.util.HashMap<>();
    private int hitAnimCooldown;
    private boolean hadTarget;
    private int moveTick, cooldown = 40, chargeCd = 120, leapCd = 160, spikesCd = 80, summonCd = 300, emergeTick, deathTicks;
    private boolean landed, wallStun;
    private Vec3 dashDir = Vec3.ZERO;
    private final java.util.Set<Integer> dashHits = new java.util.HashSet<>();
    private final List<SpikeTrail> trails = new ArrayList<>();

    /** Trilha de Espinhos: avança um bloco a cada 2 ticks a partir de start, na direção dir. */
    private static final class SpikeTrail {
        Vec3 pos; final Vec3 dir; int left; int delay;
        SpikeTrail(Vec3 pos, Vec3 dir, int length) { this.pos = pos; this.dir = dir; this.left = length; }
    }

    public AmethystColossusEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level);
        this.xpReward = 500;
        this.setPersistenceRequired();
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes()
                .add(Attributes.MAX_HEALTH, 400.0D)
                .add(Attributes.ARMOR, 12.0D)
                .add(Attributes.ARMOR_TOUGHNESS, 6.0D)
                .add(Attributes.ATTACK_DAMAGE, 14.0D)
                .add(Attributes.MOVEMENT_SPEED, 0.27D)
                .add(Attributes.FOLLOW_RANGE, 48.0D)
                .add(Attributes.KNOCKBACK_RESISTANCE, 1.0D)
                .add(Attributes.STEP_HEIGHT, 1.5D);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(PHASE, 1);
        builder.define(EMERGED, false);
        builder.define(DORMANT, false);
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(7, new WaterAvoidingRandomStrollGoal(this, 0.7D));
        this.goalSelector.addGoal(8, new LookAtPlayerGoal(this, Player.class, 16.0F));
        this.goalSelector.addGoal(9, new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this, br.com.amethystguardian.criatura.SanctuaryMob.class));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    public int getPhase() { return this.entityData.get(PHASE); }
    public boolean isEmerged() { return this.entityData.get(EMERGED); }
    public boolean isDormant() { return this.entityData.get(DORMANT); }
    private boolean busy() { return move != Move.NONE; }

    // ------------------------------------------------------------------ salvar
    @Override
    protected void addAdditionalSaveData(ValueOutput output) {
        super.addAdditionalSaveData(output);
        output.putInt("ColossusPhase", getPhase());
        output.putInt("ColossusEmerged", isEmerged() ? 1 : 0);
        output.putInt("ColossusDormant", isDormant() ? 1 : 0);
    }

    @Override
    protected void readAdditionalSaveData(ValueInput input) {
        super.readAdditionalSaveData(input);
        this.entityData.set(PHASE, Math.max(1, Math.min(3, input.getInt("ColossusPhase").orElse(1))));
        // um chefe carregado do disco não "sai do chão" de novo
        this.entityData.set(EMERGED, input.getInt("ColossusEmerged").orElse(1) == 1);
        // gerado dentro de um Santuário do Geodo: dorme na arena até alguém chegar
        boolean dormant = input.getInt("ColossusDormant").orElse(0) == 1;
        this.entityData.set(DORMANT, dormant);
        if (dormant) this.entityData.set(EMERGED, true);
        if (this.hasCustomName()) this.bossEvent.setName(this.getDisplayName());
    }

    // ------------------------------------------------------------------ barra de chefe
    @Override
    public void startSeenByPlayer(ServerPlayer player) {
        super.startSeenByPlayer(player);
        this.bossEvent.addPlayer(player);
        this.bossEvent.setVisible(!isDormant());
    }

    @Override
    public void stopSeenByPlayer(ServerPlayer player) {
        super.stopSeenByPlayer(player);
        this.bossEvent.removePlayer(player);
    }

    @Override
    public boolean removeWhenFarAway(double distance) { return false; }

    // ------------------------------------------------------------------ dano
    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (source.is(DamageTypes.GENERIC_KILL)) return super.hurtServer(level, source, amount);   // /kill sempre funciona
        if (!isEmerged() || isDormant() || move == Move.ROAR || move == Move.AWAKEN) return false;   // invulnerável saindo do chão, dormindo, acordando e rugindo
        if (source.is(DamageTypes.IN_WALL) || source.is(DamageTypes.FALL)) return false;
        if (source.getEntity() instanceof br.com.amethystguardian.criatura.SanctuaryMob) return false;   // (1.9.16) sem fogo amigo
        boolean hurt = super.hurtServer(level, source, Math.min(amount, 40.0F));
        // estremece com o golpe (só quando não está no meio de um ataque, para não cortar a animação)
        if (hurt && move == Move.NONE && hitAnimCooldown <= 0 && !this.isDeadOrDying()) {
            this.triggerAnim("attack", "hit");
            hitAnimCooldown = 18;
        }
        return hurt;
    }

    // ------------------------------------------------------------------ sons
    // sons do próprio Minecraft: ressonância de ametista, cristal quebrando, golem de ferro
    @Override protected SoundEvent getAmbientSound() { return SoundEvents.AMETHYST_BLOCK_RESONATE; }
    @Override protected SoundEvent getHurtSound(DamageSource source) { return SoundEvents.AMETHYST_CLUSTER_BREAK; }
    @Override protected SoundEvent getDeathSound() { return SoundEvents.IRON_GOLEM_DEATH; }
    @Override public float getVoicePitch() { return 0.6F + this.random.nextFloat() * 0.15F; }
    @Override protected float getSoundVolume() { return 2.0F; }

    @Override
    protected void playStepSound(BlockPos pos, BlockState state) {
        this.playSound(SoundEvents.IRON_GOLEM_STEP, 1.4F, 0.6F + this.random.nextFloat() * 0.1F);
    }

    // ------------------------------------------------------------------ morte com animação (sem o tombo padrão)
    @Override
    protected void tickDeath() {
        deathTicks++;
        if (this.level() instanceof ServerLevel s) {
            double x = getX(), y = getY() + 1.5D, z = getZ();
            if (deathTicks == 1) scythe("death");
            if (deathTicks == 34) {                              // a foice racha quando ele desaba
                Vec3 b = AmethystScytheItem.bladePos(this, 1.6D, 1.2D, 1.4D);
                EfeitosConfig.som(s, null, b.x, b.y, b.z, AmethystSounds.SCYTHE_BREAK, SoundSource.HOSTILE, 1.6F, 0.9F, EfeitosConfig.Cat.CHEFE);
                GuardianVfx.burst(s, GuardianVfx.shard(), b.x, b.y, b.z, 24, 0.25D);
            }
            if (deathTicks % 4 == 0) GuardianVfx.burst(s, GuardianVfx.shard(), x, y, z, 6, 0.15D);
            if (deathTicks % 6 == 0) EfeitosConfig.particulas(s, AMETHYST_BLOCK, x, y, z, 12, 0.8D, 0.8D, 0.8D, 0.1D);
            if (deathTicks >= DEATH_TICKS && !this.isRemoved()) {
                GuardianVfx.shockwave(s, GuardianVfx.flare(), x, getY() + 0.3D, z, 48, 0.45D);
                GuardianVfx.burst(s, GuardianVfx.shard(), x, y, z, 60, 0.4D);
                EfeitosConfig.particulas(s, ParticleTypes.EXPLOSION, x, y, z, 3, 0.8D, 0.8D, 0.8D, 0.0D);
                EfeitosConfig.som(s, null, x, y, z, AmethystSounds.COLOSSUS_SHATTER, SoundSource.HOSTILE, 2.0F, 0.8F, EfeitosConfig.Cat.CHEFE);
                this.level().broadcastEntityEvent(this, (byte) 60);
                this.remove(Entity.RemovalReason.KILLED);
            }
        }
    }

    // ------------------------------------------------------------------ IA
    private boolean configAplicado;
    /** (1.9.12) vida e dano corpo a corpo pelo config/amethystguardian.json (uma vez, quando o Colosso aparece) */
    private void aplicarConfig() {
        configAplicado = true;
        var cfg = br.com.amethystguardian.config.ServerConfig.ATUAL;
        var id = net.minecraft.resources.Identifier.fromNamespaceAndPath("amethystguardian", "config");
        var vida = this.getAttribute(Attributes.MAX_HEALTH);
        if (vida != null && vida.getModifier(id) == null && cfg.vidaColosso != 100) {
            boolean cheio = this.getHealth() >= this.getMaxHealth() - 0.01F;
            vida.addPermanentModifier(new net.minecraft.world.entity.ai.attributes.AttributeModifier(id, cfg.vidaColosso / 100.0D - 1.0D,
                    net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
            if (cheio) this.setHealth(this.getMaxHealth());
        }
        var dano = this.getAttribute(Attributes.ATTACK_DAMAGE);
        if (dano != null && dano.getModifier(id) == null && cfg.danoColosso != 100)
            dano.addPermanentModifier(new net.minecraft.world.entity.ai.attributes.AttributeModifier(id, cfg.danoColosso / 100.0D - 1.0D,
                    net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
    }

    @Override
    public void tick() {
        if (!configAplicado && !this.level().isClientSide()) aplicarConfig();
        super.tick();
        if (!(this.level() instanceof ServerLevel level) || this.isDeadOrDying()) return;
        this.bossEvent.setProgress(this.getHealth() / this.getMaxHealth());
        equipScythe(level);
        if (isDormant()) { tickDormant(level); return; }

        if (!isEmerged()) {
            emergeTick++;
            this.getNavigation().stop();
            this.setDeltaMovement(Vec3.ZERO);
            if (emergeTick == 1) EfeitosConfig.som(level, null, getX(), getY(), getZ(), AmethystSounds.COLOSSUS_EMERGE, SoundSource.HOSTILE, 2.5F, 1.0F, EfeitosConfig.Cat.CHEFE);
            if (emergeTick == 2) scythe("emerge");                  // a foice se monta sozinha enquanto ele sai do chão
            if (emergeTick == 44) {
                Vec3 b = AmethystScytheItem.bladePos(this, 3.0D, 0.8D, 1.4D);
                EfeitosConfig.som(level, null, b.x, b.y, b.z, AmethystSounds.SCYTHE_ASSEMBLE, SoundSource.HOSTILE, 1.6F, 1.0F, EfeitosConfig.Cat.CHEFE);
                GuardianVfx.burst(level, GuardianVfx.flare(), b.x, b.y, b.z, 20, 0.15D);
            }
            if (emergeTick % 3 == 0) {
                EfeitosConfig.particulas(level, new BlockParticleOption(ParticleTypes.BLOCK, level.getBlockState(blockPosition().below())), getX(), getY() + 0.2D, getZ(), 10, 1.0D, 0.1D, 1.0D, 0.15D);
                GuardianVfx.burst(level, GuardianVfx.shard(), getX(), getY() + 0.2D, getZ(), 6, 0.2D);
            }
            if (emergeTick >= EMERGE_TICKS) {
                this.entityData.set(EMERGED, true);
                GuardianVfx.shockwave(level, GuardianVfx.flare(), getX(), getY() + 0.2D, getZ(), 36, 0.4D);
                EfeitosConfig.som(level, null, getX(), getY(), getZ(), SoundEvents.RAVAGER_ROAR, SoundSource.HOSTILE, 2.5F, 0.7F, EfeitosConfig.Cat.CHEFE);
            }
            return;
        }

        tickTrails(level);
        if (hitAnimCooldown > 0) hitAnimCooldown--;
        if (cooldown > 0) cooldown--;
        if (chargeCd > 0) chargeCd--;
        if (leapCd > 0) leapCd--;
        if (spikesCd > 0) spikesCd--;
        if (summonCd > 0) summonCd--;

        // ambiente: núcleo pulsando e estilhaços caindo das costas
        if (this.tickCount % 4 == 0) {                                 // a lâmina da foice cintila
            Vec3 b = AmethystScytheItem.bladePos(this, 3.0D, 0.9D, 1.4D);
            EfeitosConfig.particulas(level, GuardianVfx.sparkle(), b.x, b.y, b.z, 1, 0.3D, 0.3D, 0.3D, 0.0D);
        }
        if (this.tickCount % 120 == 0 && !busy())
            EfeitosConfig.som(level, null, getX(), getY() + 2.0D, getZ(), AmethystSounds.SCYTHE_HUM, SoundSource.HOSTILE, 0.8F, 0.8F, EfeitosConfig.Cat.CHEFE);
        if (this.tickCount % 6 == 0) {
            EfeitosConfig.particulas(level, GuardianVfx.sparkle(), getX(), getY() + 2.6D, getZ(), 2, 0.5D, 0.4D, 0.5D, 0.0D);
            if (getPhase() >= 3) EfeitosConfig.particulas(level, GuardianVfx.flare(), getX(), getY() + 1.8D, getZ(), 3, 0.7D, 0.9D, 0.7D, 0.02D);
        }

        // mudança de fase -> rugido
        float ratio = this.getHealth() / this.getMaxHealth();
        int want = ratio > 0.5F ? 1 : ratio > 0.2F ? 2 : 3;
        if (want > getPhase() && move != Move.ROAR) {
            this.entityData.set(PHASE, want);
            if (want == 3) {
                var speed = this.getAttribute(Attributes.MOVEMENT_SPEED);
                if (speed != null) speed.setBaseValue(0.34D);
                this.bossEvent.setColor(BossEvent.BossBarColor.RED);
            }
            start(Move.ROAR, "roar");
        }

        LivingEntity target = this.getTarget();
        if (busy()) {
            if (target != null) this.getLookControl().setLookAt(target, 30.0F, 30.0F);
            this.getNavigation().stop();
            runMove(level, target);
            return;
        }
        if (target == null || !target.isAlive()) { hadTarget = false; return; }
        double dist = this.distanceTo(target);
        if (!hadTarget) {                                   // te viu: ruge desafiando
            hadTarget = true;
            start(Move.INTRO, "roar");
            return;
        }
        if (this.tickCount % 10 == 0) this.getNavigation().moveTo(target, getPhase() >= 3 ? 1.25D : 1.0D);
        this.getLookControl().setLookAt(target, 30.0F, 30.0F);
        if (cooldown > 0) return;

        int phase = getPhase();
        float r = this.random.nextFloat();
        if (phase >= 2 && summonCd <= 0 && r < 0.15F) start(Move.SUMMON, "summon");
        else if (phase >= 2 && leapCd <= 0 && dist > 6.0D && dist < 18.0D && r < 0.45F) start(Move.LEAP, "leap");
        else if (phase >= 2 && chargeCd <= 0 && dist > 5.0D && dist < 22.0D && r < 0.7F) start(Move.CHARGE, "charge");
        else if (spikesCd <= 0 && dist > 5.0D && dist < 20.0D) start(Move.SPIKES, "spikes");
        else if (dist < 4.6D) start(r < 0.55F ? Move.UPPERCUT : Move.SPIN, r < 0.55F ? "uppercut" : "spin");
    }

    /** Dormindo no santuário: imóvel, cristais pulsando devagar; acorda quando um jogador chega perto e à vista. */
    private void tickDormant(ServerLevel level) {
        this.getNavigation().stop();
        this.setDeltaMovement(0.0D, this.getDeltaMovement().y, 0.0D);
        this.setTarget(null);
        if (this.tickCount % 20 == 0)
            EfeitosConfig.particulas(level, GuardianVfx.sparkle(), getX(), getY() + 1.6D, getZ(), 3, 0.8D, 0.6D, 0.8D, 0.0D);
        if (this.tickCount % 100 == 0)
            EfeitosConfig.som(level, null, getX(), getY(), getZ(), SoundEvents.AMETHYST_BLOCK_RESONATE, SoundSource.HOSTILE, 1.0F, 0.4F, EfeitosConfig.Cat.CHEFE);
        if (this.tickCount % 10 != 0) return;
        Player p = level.getNearestPlayer(getX(), getY(), getZ(), 11.0D,
                e -> e instanceof Player pl && !pl.isCreative() && !pl.isSpectator());
        if (p != null && this.hasLineOfSight(p)) {
            this.entityData.set(DORMANT, false);
            this.bossEvent.setVisible(true);
            this.setTarget(p);
            this.hadTarget = true;                                    // o despertar já faz o papel do rugido de desafio
            this.lookAt(p, 360.0F, 360.0F);
            start(Move.AWAKEN, "awaken");
        }
    }

    /** Coloca o Colosso para dormir (usado pelas estruturas e por comandos). */
    public void setDormant(boolean dormant) {
        this.entityData.set(DORMANT, dormant);
        if (dormant) this.entityData.set(EMERGED, true);
        this.bossEvent.setVisible(!dormant);
    }

    /** Garante que o Colosso esteja empunhando a Foice de Ametista (sem cair como equipamento: o drop vem da loot table). */
    private void equipScythe(ServerLevel level) {
        ItemStack hand = this.getMainHandItem();
        if (!AmethystScytheItem.isScythe(hand)) {
            hand = new ItemStack(AmethystScytheItem.AMETHYST_SCYTHE);
            this.setItemSlot(EquipmentSlot.MAINHAND, hand);
            this.setDropChance(EquipmentSlot.MAINHAND, 0.0F);
        }
        com.geckolib.animatable.GeoItem.getOrAssignId(hand, level);
    }

    /** Toca uma animação da foice (item independente) junto com o golpe do chefe. */
    private void scythe(String anim) {
        if (this.level() instanceof ServerLevel level) {
            equipScythe(level);
            AmethystScytheItem.play(this, this.getMainHandItem(), anim);
        }
    }

    private void start(Move m, String anim) {
        this.move = m;
        this.moveTick = 0;
        this.landed = false;
        this.wallStun = false;
        this.dashHits.clear();
        this.getNavigation().stop();
        this.triggerAnim("attack", anim);
        scythe(switch (m) {                                      // a foice tem as próprias animações para cada golpe
            case UPPERCUT -> "swing";
            case SPIN -> "spin";
            case CHARGE -> "charge";
            case LEAP -> "slam";
            case SPIKES -> "cast";
            case SUMMON -> "summon";
            case ROAR, INTRO -> "roar";
            case AWAKEN -> "emerge";
            default -> "swing";
        });
    }

    private void finish(int baseCooldown) {
        this.move = Move.NONE;
        int phase = getPhase();
        this.cooldown = phase == 1 ? baseCooldown : phase == 2 ? (baseCooldown * 3) / 4 : baseCooldown / 2;
    }

    private float dmg(float base) { return br.com.amethystguardian.config.ServerConfig.danoChefe(base * (getPhase() == 3 ? 1.25F : 1.0F)); }

    private void runMove(ServerLevel level, LivingEntity target) {
        moveTick++;
        double x = getX(), y = getY(), z = getZ();
        Vec3 fwd = Vec3.directionFromRotation(0.0F, this.getYRot());
        switch (move) {
            case UPPERCUT -> {                               // 26 t: arma o punho, impacto em 10, lança para o alto
                if (moveTick == 4) EfeitosConfig.som(level, null, x, y, z, AmethystSounds.COLOSSUS_SWIPE, SoundSource.HOSTILE, 1.6F, 0.7F, EfeitosConfig.Cat.CHEFE);
                if (moveTick == 9) EfeitosConfig.som(level, null, x, y, z, AmethystSounds.SCYTHE_SWING, SoundSource.HOSTILE, 1.2F, 0.8F, EfeitosConfig.Cat.CHEFE);
                if (moveTick == 10) {
                    Vec3 c = position().add(fwd.scale(2.2D)).add(0, 1.2D, 0);
                    GuardianVfx.burst(level, GuardianVfx.shard(), c.x, c.y, c.z, 24, 0.35D);
                    GuardianVfx.column(level, GuardianVfx.flare(), c.x, y, c.z, 3.5D, 16, 0.3D);
                    EfeitosConfig.particulas(level, AMETHYST_BLOCK, c.x, c.y, c.z, 20, 0.6D, 0.6D, 0.6D, 0.2D);
                    EfeitosConfig.som(level, null, c.x, c.y, c.z, AmethystSounds.COLOSSUS_SLAM, SoundSource.HOSTILE, 1.8F, 1.3F, EfeitosConfig.Cat.CHEFE);
                    for (LivingEntity e : victims(level, c, 2.8D)) {
                        e.hurtServer(level, this.damageSources().mobAttack(this), dmg(13.0F));
                        e.setDeltaMovement(e.getDeltaMovement().add(fwd.scale(0.4D)).add(0, 1.15D, 0));
                        Empurrao.sincronizar(e);
                    }
                }
                if (moveTick >= 26) finish(26);
            }
            case SPIN -> {                                   // 40 t: dois giros, acertos em 13 e 23, depois tonto até 40
                if (moveTick == 8 || moveTick == 18) EfeitosConfig.som(level, null, x, y, z, AmethystSounds.COLOSSUS_SWIPE, SoundSource.HOSTILE, 2.0F, 0.85F + moveTick * 0.01F, EfeitosConfig.Cat.CHEFE);
                if (moveTick == 8) EfeitosConfig.som(level, null, x, y, z, AmethystSounds.SCYTHE_SPIN, SoundSource.HOSTILE, 2.0F, 0.7F, EfeitosConfig.Cat.CHEFE);
                if (moveTick >= 8 && moveTick <= 28) {                 // rastro da lâmina girando
                    double a2 = moveTick * 0.62D + Math.toRadians(this.getYRot()) + Math.PI;
                    EfeitosConfig.particulas(level, GuardianVfx.flare(), x + Math.cos(a2) * 3.6D, y + 2.2D, z + Math.sin(a2) * 3.6D, 2, 0.1D, 0.3D, 0.1D, 0.0D);
                }
                if (moveTick >= 8 && moveTick <= 28 && moveTick % 2 == 0) {
                    double a = moveTick * 0.62D + Math.toRadians(this.getYRot());
                    EfeitosConfig.particulas(level, GuardianVfx.shard(), x + Math.cos(a) * 3.2D, y + 1.3D, z + Math.sin(a) * 3.2D, 4, 0.2D, 0.2D, 0.2D, 0.02D);
                }
                if (moveTick == 13 || moveTick == 23) {
                    GuardianVfx.ring(level, GuardianVfx.flare(), x, y + 1.2D, z, 4.0D, 28);
                    for (LivingEntity e : victims(level, position().add(0, 1, 0), 4.4D)) {
                        e.hurtServer(level, this.damageSources().mobAttack(this), dmg(9.0F));
                        Empurrao.afastar(e, 1.6D, x, z);
                        Empurrao.sincronizar(e);
                    }
                }
                if (moveTick == 29) EfeitosConfig.particulas(level, ParticleTypes.CRIT, x, y + 3.0D, z, 10, 0.5D, 0.2D, 0.5D, 0.0D);  // tonto: janela de contra-ataque
                if (moveTick >= 40) finish(34);
            }
            case CHARGE -> {                                 // 44 t: prepara até 12, corre de 12 a 28, freia até 44
                if (moveTick == 1 && target != null) {
                    Vec3 d = target.position().subtract(position());
                    dashDir = new Vec3(d.x, 0, d.z).normalize();
                    EfeitosConfig.som(level, null, x, y, z, SoundEvents.RAVAGER_ROAR, SoundSource.HOSTILE, 2.0F, 0.9F, EfeitosConfig.Cat.CHEFE);
                }
                if (moveTick < 12) {
                    if (dashDir.lengthSqr() > 0) this.setYRot((float) Math.toDegrees(Math.atan2(-dashDir.x, dashDir.z)));
                    EfeitosConfig.particulas(level, new BlockParticleOption(ParticleTypes.BLOCK, level.getBlockState(blockPosition().below())), x, y + 0.1D, z, 4, 0.8D, 0.0D, 0.8D, 0.1D);
                }
                if (moveTick == 6) EfeitosConfig.som(level, null, x, y, z, AmethystSounds.SCYTHE_RESONANCE, SoundSource.HOSTILE, 1.4F, 1.4F, EfeitosConfig.Cat.CHEFE);
                if (moveTick >= 12 && moveTick <= 28 && moveTick % 2 == 0) {   // a lâmina esticada deixa um rastro
                    Vec3 b = AmethystScytheItem.bladePos(this, 2.4D, 1.6D, 1.2D);
                    EfeitosConfig.particulas(level, GuardianVfx.flare(), b.x, b.y, b.z, 3, 0.2D, 0.2D, 0.2D, 0.0D);
                }
                if (moveTick >= 12 && moveTick <= 28 && !wallStun) {
                    double speed = getPhase() >= 3 ? 1.0D : 0.85D;
                    this.setDeltaMovement(dashDir.x * speed, this.getDeltaMovement().y, dashDir.z * speed);
                    this.setYRot((float) Math.toDegrees(Math.atan2(-dashDir.x, dashDir.z)));
                    this.yBodyRot = this.getYRot();
                    if (moveTick % 2 == 0) {
                        EfeitosConfig.particulas(level, AMETHYST_BLOCK, x, y + 0.2D, z, 6, 0.8D, 0.1D, 0.8D, 0.1D);
                        this.playStepSound(blockPosition(), level.getBlockState(blockPosition().below()));
                    }
                    for (LivingEntity e : victims(level, position().add(dashDir.scale(1.2D)).add(0, 1, 0), 1.9D)) {
                        if (!dashHits.add(e.getId())) continue;
                        e.hurtServer(level, this.damageSources().mobAttack(this), dmg(14.0F));
                        e.setDeltaMovement(dashDir.scale(1.6D).add(0, 0.6D, 0));
                        Empurrao.sincronizar(e);
                        EfeitosConfig.som(level, null, e.getX(), e.getY(), e.getZ(), AmethystSounds.COLOSSUS_SLAM, SoundSource.HOSTILE, 1.6F, 1.1F, EfeitosConfig.Cat.CHEFE);
                    }
                    if (moveTick > 14 && this.horizontalCollision) {      // bateu na parede: fica atordoado
                        wallStun = true;
                        this.setDeltaMovement(Vec3.ZERO);
                        GuardianVfx.burst(level, GuardianVfx.shard(), x, y + 1.5D, z, 30, 0.35D);
                        EfeitosConfig.som(level, null, x, y, z, SoundEvents.ANVIL_LAND, SoundSource.HOSTILE, 1.5F, 0.5F, EfeitosConfig.Cat.CHEFE);
                        this.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 60, 4));
                        moveTick = Math.max(moveTick, 28) - 20;           // estende a freada (mais tempo vulnerável)
                    }
                }
                if (wallStun && moveTick % 4 == 0) EfeitosConfig.particulas(level, ParticleTypes.CRIT, x, y + 3.0D, z, 6, 0.5D, 0.2D, 0.5D, 0.0D);
                if (moveTick > 28) this.setDeltaMovement(this.getDeltaMovement().multiply(0.5D, 1.0D, 0.5D));
                if (moveTick >= 44) { chargeCd = wallStun ? 240 : 180; finish(28); }
            }
            case LEAP -> {                                   // 48 t: agacha, salta em 10, cai ~27, onda de choque
                if (moveTick == 10) {
                    Vec3 to = target != null ? target.position() : position().add(fwd.scale(6));
                    Vec3 d = to.subtract(position());
                    double reach = 8.5D;                                    // no ar o atrito horizontal é 0,91 por tick: ~17 ticks de voo
                    this.setDeltaMovement(d.x / reach, 0.78D, d.z / reach);
                    this.setYRot((float) Math.toDegrees(Math.atan2(-d.x, d.z)));
                    EfeitosConfig.particulas(level, new BlockParticleOption(ParticleTypes.BLOCK, level.getBlockState(blockPosition().below())), x, y + 0.1D, z, 30, 1.2D, 0.1D, 1.2D, 0.2D);
                    EfeitosConfig.som(level, null, x, y, z, SoundEvents.RAVAGER_STEP, SoundSource.HOSTILE, 2.0F, 0.6F, EfeitosConfig.Cat.CHEFE);
                }
                if (moveTick > 10 && !landed) {
                    if (moveTick % 2 == 0) EfeitosConfig.particulas(level, GuardianVfx.shard(), x, y + 1.5D, z, 3, 0.6D, 0.6D, 0.6D, 0.0D);
                    if ((moveTick > 14 && this.onGround()) || moveTick >= 36) {
                        landed = true;
                        if (moveTick < 27) moveTick = 27;                 // casa com o quadro da aterrissagem na animação
                        landShock(level, getX(), getY(), getZ(), 5.0D, dmg(15.0F));
                        EfeitosConfig.som(level, null, getX(), getY(), getZ(), AmethystSounds.SCYTHE_IMPACT, SoundSource.HOSTILE, 2.2F, 0.8F, EfeitosConfig.Cat.CHEFE);
                    }
                }
                if (landed && getPhase() >= 3 && moveTick == 35) landShock(level, getX(), getY(), getZ(), 8.0D, dmg(8.0F));  // fúria: segunda onda
                if (moveTick >= 48) { leapCd = 200; finish(30); }
            }
            case SPIKES -> {                                 // 36 t: crava a foice em 14
                if (moveTick == 4) EfeitosConfig.som(level, null, x, y, z, AmethystSounds.COLOSSUS_CAST, SoundSource.HOSTILE, 1.8F, 0.8F, EfeitosConfig.Cat.CHEFE);
                if (moveTick >= 4 && moveTick < 14) {                   // a gema sobe e acumula energia
                    Vec3 b = AmethystScytheItem.bladePos(this, 3.6D + moveTick * 0.05D, 0.6D, 1.4D);
                    EfeitosConfig.particulas(level, GuardianVfx.glow(), b.x, b.y, b.z, 2, 0.15D, 0.15D, 0.15D, 0.0D);
                }
                if (moveTick == 14) EfeitosConfig.som(level, null, x, y, z, AmethystSounds.SCYTHE_RESONANCE, SoundSource.HOSTILE, 2.0F, 0.9F, EfeitosConfig.Cat.CHEFE);
                if (moveTick == 14) {
                    Vec3 to = target != null ? target.position().subtract(position()) : fwd;
                    Vec3 dir = new Vec3(to.x, 0, to.z).normalize();
                    int n = getPhase() >= 3 ? 3 : 1;
                    for (int i = 0; i < n; i++) {
                        double a = (i - (n - 1) / 2.0D) * 0.38D, c = Math.cos(a), sn = Math.sin(a);
                        Vec3 d = new Vec3(dir.x * c - dir.z * sn, 0, dir.x * sn + dir.z * c);
                        trails.add(new SpikeTrail(position().add(d.scale(2.0D)), d, 16));
                    }
                    GuardianVfx.shockwave(level, GuardianVfx.shard(), x, y + 0.2D, z, 20, 0.25D);
                    EfeitosConfig.som(level, null, x, y, z, AmethystSounds.COLOSSUS_SLAM, SoundSource.HOSTILE, 1.8F, 0.8F, EfeitosConfig.Cat.CHEFE);
                }
                if (moveTick >= 36) { spikesCd = getPhase() >= 2 ? 90 : 120; finish(24); }
            }
            case SUMMON -> {                                 // 44 t: soca o chão com os dois punhos em 20, espíritos sobem
                if (moveTick == 6) EfeitosConfig.som(level, null, x, y, z, AmethystSounds.COLOSSUS_SUMMON, SoundSource.HOSTILE, 2.0F, 1.0F, EfeitosConfig.Cat.CHEFE);
                if (moveTick == 20) {
                    GuardianVfx.shockwave(level, GuardianVfx.shard(), x, y + 0.2D, z, 30, 0.3D);
                    EfeitosConfig.som(level, null, x, y, z, AmethystSounds.COLOSSUS_SLAM, SoundSource.HOSTILE, 2.0F, 0.6F, EfeitosConfig.Cat.CHEFE);
                    Vec3 b = AmethystScytheItem.bladePos(this, 3.2D, 0.8D, 1.4D);  // os estilhaços da foice sobem como espíritos
                    GuardianVfx.column(level, GuardianVfx.flare(), b.x, b.y, b.z, 3.0D, 18, 0.25D);
                    for (int i = 0; i < 2 + getPhase(); i++) {
                        Vex vex = EntityTypes.VEX.create(level, EntitySpawnReason.MOB_SUMMONED);
                        if (vex == null) continue;
                        double a = i * Math.PI * 2.0D / 3.0D;
                        vex.setPos(x + Math.cos(a) * 2.0D, y + 1.5D, z + Math.sin(a) * 2.0D);
                        vex.setOwner(this);
                        vex.setLimitedLife(20 * 30);
                        vex.setCustomName(Component.translatable("entity.amethystguardian.amethyst_spirit"));
                        level.addFreshEntity(vex);
                        GuardianVfx.burst(level, GuardianVfx.shard(), vex.getX(), vex.getY(), vex.getZ(), 10, 0.15D);
                        EfeitosConfig.particulas(level, AMETHYST_BLOCK, vex.getX(), vex.getY(), vex.getZ(), 8, 0.3D, 0.3D, 0.3D, 0.1D);
                    }
                    GuardianVfx.ring(level, GuardianVfx.rune(), x, y + 0.05D, z, 2.0D, 12);
                }
                if (moveTick >= 44) { summonCd = 600; finish(30); }
            }
            case ROAR -> {                                   // 60 t: bate no peito (8/14/20), ruge em 26
                if (moveTick == 8 || moveTick == 14 || moveTick == 20) {
                    EfeitosConfig.som(level, null, x, y, z, SoundEvents.IRON_GOLEM_HURT, SoundSource.HOSTILE, 1.8F, 0.5F + moveTick * 0.01F, EfeitosConfig.Cat.CHEFE);
                    EfeitosConfig.particulas(level, AMETHYST_BLOCK, x + fwd.x, y + 2.0D, z + fwd.z, 10, 0.4D, 0.4D, 0.4D, 0.15D);
                }
                if (moveTick == 26) EfeitosConfig.som(level, null, x, y, z, AmethystSounds.SCYTHE_RESONANCE, SoundSource.HOSTILE, 2.2F, 0.6F, EfeitosConfig.Cat.CHEFE);
                if (moveTick == 24) EfeitosConfig.som(level, null, x, y, z, SoundEvents.RAVAGER_ROAR, SoundSource.HOSTILE, 3.0F, getPhase() == 3 ? 0.8F : 0.65F, EfeitosConfig.Cat.CHEFE);
                if (moveTick == 26 || moveTick == 36 || moveTick == 46) {
                    Vec3 head = position().add(fwd.scale(1.2D)).add(0, 2.8D, 0);
                    for (int i = 0; i < 6; i++) {
                        Vec3 p = head.add(fwd.scale(i * 1.2D));
                        EfeitosConfig.particulas(level, AMETHYST_BLOCK, p.x, p.y, p.z, 6, 0.3D, 0.3D, 0.3D, 0.15D);
                    }
                    GuardianVfx.shockwave(level, GuardianVfx.flare(), x, y + 0.3D, z, 32, 0.45D);
                }
                if (moveTick == 26) {
                    for (Player p : level.getEntitiesOfClass(Player.class, getBoundingBox().inflate(24.0D), Player::isAlive)) {
                        if (p.distanceTo(this) < 7.0F) {
                            Empurrao.afastar(p, 2.0D, x, z);
                            Empurrao.sincronizar(p);
                        }
                    }
                }
                if (moveTick >= 60) finish(20);
            }
            case AWAKEN -> {                                 // 52 t: abre os olhos (6), levanta (24), ruge (34)
                if (moveTick == 6) {
                    EfeitosConfig.som(level, null, x, y, z, SoundEvents.AMETHYST_BLOCK_RESONATE, SoundSource.HOSTILE, 3.0F, 0.5F, EfeitosConfig.Cat.CHEFE);
                    EfeitosConfig.particulas(level, GuardianVfx.flare(), x, y + 2.6D, z, 12, 0.4D, 0.2D, 0.4D, 0.02D);
                }
                if (moveTick == 16 || moveTick == 22) EfeitosConfig.som(level, null, x, y, z, SoundEvents.DEEPSLATE_BREAK, SoundSource.HOSTILE, 2.0F, 0.6F, EfeitosConfig.Cat.CHEFE);
                if (moveTick == 24) {
                    EfeitosConfig.particulas(level, new BlockParticleOption(ParticleTypes.BLOCK, Blocks.DEEPSLATE.defaultBlockState()), x, y + 1.5D, z, 60, 1.0D, 1.0D, 1.0D, 0.15D);
                    GuardianVfx.shockwave(level, GuardianVfx.shard(), x, y + 0.2D, z, 36, 0.4D);
                }
                if (moveTick == 34) {
                    EfeitosConfig.som(level, null, x, y, z, SoundEvents.RAVAGER_ROAR, SoundSource.HOSTILE, 3.0F, 0.6F, EfeitosConfig.Cat.CHEFE);
                    GuardianVfx.shockwave(level, GuardianVfx.flare(), x, y + 0.3D, z, 40, 0.45D);
                }
                if (moveTick >= 52) finish(30);
            }
            case INTRO -> {                                  // bate no peito e ruge ao avistar o jogador (sem invulnerabilidade), 60 t
                if (moveTick == 8 || moveTick == 14 || moveTick == 20)
                    EfeitosConfig.som(level, null, x, y, z, SoundEvents.IRON_GOLEM_HURT, SoundSource.HOSTILE, 1.8F, 0.5F + moveTick * 0.01F, EfeitosConfig.Cat.CHEFE);
                if (moveTick == 24) {
                    EfeitosConfig.som(level, null, x, y, z, SoundEvents.RAVAGER_ROAR, SoundSource.HOSTILE, 3.0F, 0.65F, EfeitosConfig.Cat.CHEFE);
                    EfeitosConfig.som(level, null, x, y, z, SoundEvents.AMETHYST_BLOCK_RESONATE, SoundSource.HOSTILE, 2.0F, 0.5F, EfeitosConfig.Cat.CHEFE);
                    GuardianVfx.shockwave(level, GuardianVfx.flare(), x, y + 0.3D, z, 24, 0.35D);
                }
                if (moveTick >= 60) finish(20);
            }
            default -> finish(20);
        }
    }


    /** Inimigos (jogadores e criaturas, exceto o próprio chefe e seus espíritos) dentro do raio. */
    private List<LivingEntity> victims(ServerLevel level, Vec3 c, double r) {
        return level.getEntitiesOfClass(LivingEntity.class, new net.minecraft.world.phys.AABB(c, c).inflate(r, 2.5D, r),
                e -> e != this && e.isAlive() && !(e instanceof Vex) && !(e instanceof AmethystColossusEntity)
                        && !(e instanceof Player pl && (pl.isCreative() || pl.isSpectator())));
    }

    /** Onda de choque da aterrissagem do Salto Esmagador. */
    private void landShock(ServerLevel level, double x, double y, double z, double r, float damage) {
        GuardianVfx.shockwave(level, GuardianVfx.flare(), x, y + 0.2D, z, 48, 0.5D);
        GuardianVfx.spikes(level, x, y, z, r * 0.7D, 14, 1.8D);
        EfeitosConfig.particulas(level, ParticleTypes.EXPLOSION, x, y + 0.5D, z, 2, 0.6D, 0.2D, 0.6D, 0.0D);
        EfeitosConfig.particulas(level, new BlockParticleOption(ParticleTypes.BLOCK, level.getBlockState(BlockPos.containing(x, y - 0.5D, z))), x, y + 0.2D, z, 50, r * 0.5D, 0.1D, r * 0.5D, 0.25D);
        EfeitosConfig.som(level, null, x, y, z, AmethystSounds.COLOSSUS_SLAM, SoundSource.HOSTILE, 2.5F, 0.7F, EfeitosConfig.Cat.CHEFE);
        for (LivingEntity e : victims(level, new Vec3(x, y, z), r)) {
            double d = Math.max(0.5D, e.distanceToSqr(x, y, z));
            float scale = (float) Math.max(0.4D, 1.0D - Math.sqrt(d) / (r + 1.0D));
            e.hurtServer(level, this.damageSources().mobAttack(this), br.com.amethystguardian.config.ServerConfig.danoChefe(damage * scale));
            Empurrao.afastar(e, 1.8D * scale, x, z);
            e.push(0.0D, 0.5D * scale, 0.0D);
            Empurrao.sincronizar(e);
        }
    }

    /** Trilha de Espinhos: avança pelo chão, seguindo o relevo, e fere quem estiver em cima. */
    private void tickTrails(ServerLevel level) {
        Iterator<SpikeTrail> it = trails.iterator();
        while (it.hasNext()) {
            SpikeTrail t = it.next();
            if (++t.delay % 2 != 0) continue;
            BlockPos bp = BlockPos.containing(t.pos);
            for (int dy = 2; dy >= -3; dy--) {                     // acompanha degraus e descidas
                BlockPos test = bp.offset(0, dy, 0);
                if (!level.getBlockState(test.below()).isAir() && level.getBlockState(test).isAir()) { t.pos = new Vec3(t.pos.x, test.getY(), t.pos.z); break; }
            }
            if (!level.getBlockState(BlockPos.containing(t.pos)).isAir()) { it.remove(); continue; }   // bateu numa parede
            GuardianVfx.spikes(level, t.pos.x, t.pos.y, t.pos.z, 0.6D, 3, 1.6D);
            EfeitosConfig.particulas(level, AMETHYST_BLOCK, t.pos.x, t.pos.y + 0.3D, t.pos.z, 8, 0.3D, 0.3D, 0.3D, 0.1D);
            if (t.left % 3 == 0) EfeitosConfig.som(level, null, t.pos.x, t.pos.y, t.pos.z, SoundEvents.AMETHYST_CLUSTER_PLACE, SoundSource.HOSTILE, 1.2F, 0.6F + this.random.nextFloat() * 0.3F, EfeitosConfig.Cat.CHEFE);
            for (LivingEntity e : victims(level, t.pos, 1.1D)) {
                Integer ultimo = espinhoAcerto.get(e.getId());
                if (ultimo != null && this.tickCount - ultimo < 10) continue;
                espinhoAcerto.put(e.getId(), this.tickCount);
                e.hurtServer(level, this.damageSources().mobAttack(this), dmg(10.0F));
                e.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 50, 2));
                e.push(0.0D, 0.7D, 0.0D);
                Empurrao.sincronizar(e);
            }
            t.pos = t.pos.add(t.dir);
            if (--t.left <= 0) it.remove();
        }
    }

    // ------------------------------------------------------------------ GeckoLib
    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<AmethystColossusEntity>("movement", state -> {
            AmethystColossusEntity w = AmethystColossusEntity.this;
            if (w.isDeadOrDying()) return state.setAndContinue(DEATH);
            if (!w.isEmerged()) return state.setAndContinue(EMERGE);
            if (w.isDormant()) return state.setAndContinue(DORMANT_ANIM);
            if (state.isMoving()) return state.setAndContinue(w.getPhase() >= 3 ? RUN : WALK);
            // a cada ~30 s parado sem alvo, uma variação de espera (dura 5 s = 100 ticks)
            if (w.getTarget() == null && w.tickCount > 200 && w.tickCount % 600 < 100) return state.setAndContinue(IDLE_ALT);
            return state.setAndContinue(IDLE);
        }).setTransitionTicks(4));
        controllers.add(new AnimationController<AmethystColossusEntity>("attack", 0, state -> PlayState.STOP)
                .triggerableAnim("uppercut", UPPERCUT)
                .triggerableAnim("spin", SPIN)
                .triggerableAnim("charge", CHARGE)
                .triggerableAnim("leap", LEAP)
                .triggerableAnim("spikes", SPIKES)
                .triggerableAnim("roar", ROAR)
                .triggerableAnim("summon", SUMMON)
                .triggerableAnim("awaken", AWAKEN)
                .triggerableAnim("hit", HIT));
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() { return this.geoCache; }

    /** (1.9.12) cada jogador ouve esta criatura com o volume da categoria dele (Configurações → Sons). */
    @Override
    public void playSound(net.minecraft.sounds.SoundEvent som, float volume, float tom) {
        if (!this.isSilent()) br.com.amethystguardian.config.EfeitosConfig.som(this.level(), null, this.getX(), this.getY(), this.getZ(),
                som, this.getSoundSource(), volume, tom, br.com.amethystguardian.config.EfeitosConfig.Cat.CHEFE);
    }
}
