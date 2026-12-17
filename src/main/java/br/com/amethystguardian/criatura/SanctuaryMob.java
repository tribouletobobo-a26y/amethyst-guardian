package br.com.amethystguardian.criatura;

import com.geckolib.animatable.GeoEntity;
import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.util.GeckoLibUtil;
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

    private boolean balancava;

    /** O golpe corpo a corpo (início do "swing") toca a animação de ataque; a GeckoLib sincroniza com o cliente. */
    @Override
    public void tick() {
        super.tick();
        if (!this.level().isClientSide()) {
            if (this.swinging && !balancava) this.triggerAnim("attack", "attack");
            balancava = this.swinging;
        }
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) { CreatureAnims.registrar(this, nome, controllers); }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() { return geoCache; }
}
