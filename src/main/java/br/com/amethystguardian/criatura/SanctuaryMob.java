package br.com.amethystguardian.criatura;

import com.geckolib.animatable.GeoEntity;
import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.util.GeckoLibUtil;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;

/** Base das criaturas do Santuário do Geodo (modelo GeckoLib em geckolib/models/entity/&lt;nome&gt;.geo.json). */
public abstract class SanctuaryMob extends Monster implements GeoEntity {
    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);
    private final String nome;

    protected SanctuaryMob(EntityType<? extends Monster> type, Level level, String nome) {
        super(type, level);
        this.nome = nome;
    }

    private int ultimoGolpe;

    /** false para quem ataca de longe e dispara a animação na hora do tiro (esqueleto, sentinela). */
    protected boolean animaGolpe() { return true; }

    /** (1.9.16) criaturas do santuário e o Colosso são aliados: flechas, ondas e giros de um não ferem o outro. */
    public static boolean aliado(net.minecraft.world.entity.Entity e) {
        return e instanceof SanctuaryMob || e instanceof br.com.amethystguardian.boss.AmethystColossusEntity;
    }

    /** Ao levar dano, toca a animação "hit" (recuo). */
    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (aliado(source.getEntity())) return false;
        boolean ferido = super.hurtServer(level, source, amount);
        if (ferido && this.isAlive() && animaDano()) this.triggerAnim("attack", "hit");
        return ferido;
    }

    private boolean configAplicado;
    /** (1.9.12) vida e dano pelo config/amethystguardian.json, uma vez por criatura (o modificador fica salvo nela) */
    private void aplicarConfig() {
        configAplicado = true;
        var cfg = br.com.amethystguardian.config.ServerConfig.ATUAL;
        var id = net.minecraft.resources.Identifier.fromNamespaceAndPath("amethystguardian", "config");
        var vida = this.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.MAX_HEALTH);
        if (vida != null && vida.getModifier(id) == null && cfg.vidaCriaturas != 100) {
            boolean cheio = this.getHealth() >= this.getMaxHealth() - 0.01F;
            vida.addPermanentModifier(new net.minecraft.world.entity.ai.attributes.AttributeModifier(id, cfg.vidaCriaturas / 100.0D - 1.0D,
                    net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
            if (cheio) this.setHealth(this.getMaxHealth());
        }
        var dano = this.getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.ATTACK_DAMAGE);
        if (dano != null && dano.getModifier(id) == null && cfg.danoCriaturas != 100)
            dano.addPermanentModifier(new net.minecraft.world.entity.ai.attributes.AttributeModifier(id, cfg.danoCriaturas / 100.0D - 1.0D,
                    net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation.ADD_MULTIPLIED_BASE));
    }

    /** Desempenho (1.9.9): sem jogador a até 48 blocos (e sem alvo), a criatura "dorme": a IA para até alguém chegar.
     *  O santuário tem dezenas de criaturas e quase todas ficam longe do jogador. */
    private boolean dormente;

    // ------------------------------------------------------------------ (1.9.16) encarar o alvo
    /** em combate (sincronizado): o cliente vira o corpo junto com a cabeça, para os golpes saírem de frente */
    private static final net.minecraft.network.syncher.EntityDataAccessor<Boolean> COMBATE =
            net.minecraft.network.syncher.SynchedEntityData.defineId(SanctuaryMob.class, net.minecraft.network.syncher.EntityDataSerializers.BOOLEAN);

    @Override
    protected void defineSynchedData(net.minecraft.network.syncher.SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(COMBATE, false);
    }

    /** true enquanto o golpe já foi "decidido" e não deve seguir o alvo (ex.: o Guardião de Geodo no meio da martelada). */
    protected boolean miraTravada() { return false; }
    /** quantos graus por tick o corpo gira para encarar o alvo */
    protected float giroMaximo() { return 25.0F; }

    private static float aproximar(float atual, float alvo, float max) {
        float d = net.minecraft.util.Mth.wrapDegrees(alvo - atual);
        return atual + net.minecraft.util.Mth.clamp(d, -max, max);
    }

    /** Antes, só a cabeça olhava para o alvo e outros objetivos (olhar em volta) giravam o corpo: os golpes saíam de costas. */
    private void encararAlvo() {
        var alvo = this.getTarget();
        if (alvo != null && aliado(alvo)) { this.setTarget(null); alvo = null; }
        boolean combate = alvo != null && alvo.isAlive() && this.distanceToSqr(alvo) < 24.0D * 24.0D;
        if (this.entityData.get(COMBATE) != combate) this.entityData.set(COMBATE, combate);
        if (!combate || miraTravada()) return;
        double dx = alvo.getX() - this.getX(), dz = alvo.getZ() - this.getZ();
        if (dx * dx + dz * dz < 1.0E-4D) return;
        float yaw = (float) (net.minecraft.util.Mth.atan2(dz, dx) * net.minecraft.util.Mth.RAD_TO_DEG) - 90.0F;
        float novo = aproximar(this.yBodyRot, yaw, giroMaximo());
        this.setYRot(novo); this.yBodyRot = novo; this.yHeadRot = aproximar(this.yHeadRot, yaw, 40.0F);
        this.getLookControl().setLookAt(alvo, 40.0F, 40.0F);
    }
    protected boolean dormente() { return dormente; }

    private void verificarSono() {
        if ((this.tickCount + this.getId()) % 20 != 0) return;
        var cfg = br.com.amethystguardian.config.ServerConfig.ATUAL;
        boolean longe = cfg.criaturasDormem && this.getTarget() == null && this.level().getNearestPlayer(this, cfg.raioSono) == null;
        dormente = longe;
        if (longe != this.isNoAi()) this.setNoAi(longe);          // compara com o que está salvo (vale depois de recarregar o mundo)
    }

    /** Cada golpe corpo a corpo que acerta toca a animação de ataque; a GeckoLib sincroniza com o cliente. */
    @Override
    public void tick() {
        if (!this.level().isClientSide()) { if (!configAplicado) aplicarConfig(); verificarSono(); }
        else if (br.com.amethystguardian.config.EfeitosConfig.CLIENTE.aura && this.random.nextInt(14) == 0 && !this.isNoAi())
            this.level().addParticle(net.minecraft.core.particles.ParticleTypes.WAX_OFF,                    // gráficos Fabuloso: brilhos em volta
                    this.getRandomX(0.6D), this.getRandomY(), this.getRandomZ(0.6D), 0.0D, 0.02D, 0.0D);
        super.tick();
        if (!this.level().isClientSide()) encararAlvo();
        else if (this.entityData.get(COMBATE)) this.yBodyRot = aproximar(this.yBodyRot, this.yHeadRot, giroMaximo());
        if (!this.level().isClientSide()) {
            int golpe = this.getLastHurtMobTimestamp();
            if (golpe != ultimoGolpe && golpe > 0 && animaGolpe()) this.triggerAnim("attack", "attack");
            if (golpe != ultimoGolpe) ultimoGolpe = golpe;
        }
    }

    /** false enquanto a criatura não deve tocar "hit" ao levar dano (ex.: segurando o escudo). */
    protected boolean animaDano() { return true; }

    /** true para quem tem a animação "run" (correndo). */
    protected boolean corre() { return false; }

    /** Animações a mais que o servidor dispara com triggerAnim("attack", nome). */
    protected String[] animacoesExtras() { return new String[0]; }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        CreatureAnims.registrar(this, nome, controllers, corre(), animacoesExtras());
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() { return geoCache; }

    /** (1.9.12) cada jogador ouve esta criatura com o volume da categoria dele (Configurações → Sons). */
    @Override
    public void playSound(net.minecraft.sounds.SoundEvent som, float volume, float tom) {
        if (!this.isSilent()) br.com.amethystguardian.config.EfeitosConfig.som(this.level(), null, this.getX(), this.getY(), this.getZ(),
                som, this.getSoundSource(), volume, tom, br.com.amethystguardian.config.EfeitosConfig.Cat.CRIATURAS);
    }
}
