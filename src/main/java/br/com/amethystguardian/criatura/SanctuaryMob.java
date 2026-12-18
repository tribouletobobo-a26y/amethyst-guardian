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

    /** Ao levar dano, toca a animação "hit" (recuo). */
    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        boolean ferido = super.hurtServer(level, source, amount);
        if (ferido && this.isAlive() && animaDano()) this.triggerAnim("attack", "hit");
        return ferido;
    }

    /** Desempenho (1.9.9): sem jogador a até 48 blocos (e sem alvo), a criatura "dorme": a IA para até alguém chegar.
     *  O santuário tem dezenas de criaturas e quase todas ficam longe do jogador. */
    private boolean dormente;
    protected boolean dormente() { return dormente; }

    private void verificarSono() {
        if ((this.tickCount + this.getId()) % 20 != 0) return;
        boolean longe = this.getTarget() == null && this.level().getNearestPlayer(this, 48.0D) == null;
        dormente = longe;
        if (longe != this.isNoAi()) this.setNoAi(longe);          // compara com o que está salvo (vale depois de recarregar o mundo)
    }

    /** Cada golpe corpo a corpo que acerta toca a animação de ataque; a GeckoLib sincroniza com o cliente. */
    @Override
    public void tick() {
        if (!this.level().isClientSide()) verificarSono();
        super.tick();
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
}
