package br.com.amethystguardian.criatura;

import com.geckolib.animatable.GeoEntity;
import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.util.GeckoLibUtil;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Spider;
import net.minecraft.world.level.Level;

/** Aranha de Cristal: rápida, sobe paredes como a aranha comum; aparece nas criptas, jardins e laboratórios. */
public class CrystalSpiderEntity extends Spider implements GeoEntity {
    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);

    public CrystalSpiderEntity(EntityType<? extends Spider> type, Level level) {
        super(type, level);
        this.xpReward = 7;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Spider.createAttributes()
                .add(Attributes.MAX_HEALTH, 20.0D).add(Attributes.ATTACK_DAMAGE, 4.0D)
                .add(Attributes.ARMOR, 2.0D).add(Attributes.MOVEMENT_SPEED, 0.34D);
    }

    @Override
    public void swing(InteractionHand hand) {
        super.swing(hand);
        if (!this.level().isClientSide()) this.triggerAnim("attack", "attack");
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) { CreatureAnims.registrar(this, "crystal_spider", controllers); }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() { return geoCache; }
}
