package arcanecreatures.entity.custom;

import arcanecreatures.entity.ModEntityTypes;
import com.geckolib.animatable.GeoEntity;
import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.animation.AnimationController;
import com.geckolib.animation.RawAnimation;
import com.geckolib.util.GeckoLibUtil;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * Amethyst Guardian base entity.
 * The current milestone provides synchronized land/fly form selection and GeckoLib animation hooks.
 */
public class AmethystGuardianEntity extends PathfinderMob implements GeoEntity {
    private static final EntityDataAccessor<Boolean> FLYING = SynchedEntityData.defineId(
        AmethystGuardianEntity.class, EntityDataSerializers.BOOLEAN
    );

    private static final RawAnimation LAND_IDLE = RawAnimation.begin().thenLoop("animation.amethyst_guardian.land.idle");
    private static final RawAnimation LAND_WALK = RawAnimation.begin().thenLoop("animation.amethyst_guardian.land.walk");
    private static final RawAnimation FLY_HOVER = RawAnimation.begin().thenLoop("animation.amethyst_guardian.fly.hover");
    private static final RawAnimation FLY_DASH = RawAnimation.begin().thenLoop("animation.amethyst_guardian.fly.dash");

    private final AnimatableInstanceCache geoCache = GeckoLibUtil.createInstanceCache(this);
    private Vec3 flightTarget = Vec3.ZERO;
    private int targetRefreshTicks;

    public AmethystGuardianEntity(EntityType<? extends AmethystGuardianEntity> type, Level level) {
        super(type, level);
        this.setPersistenceRequired();
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(FLYING, true);
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(7, new WaterAvoidingRandomStrollGoal(this, 0.8));
        this.goalSelector.addGoal(8, new LookAtPlayerGoal(this, Player.class, 8.0f));
        this.goalSelector.addGoal(9, new RandomLookAroundGoal(this));
    }

    public static AttributeSupplier.Builder createAttributes() {
        return PathfinderMob.createMobAttributes()
            .add(Attributes.MAX_HEALTH, 24.0)
            .add(Attributes.MOVEMENT_SPEED, 0.24)
            .add(Attributes.FLYING_SPEED, 0.38)
            .add(Attributes.FOLLOW_RANGE, 24.0)
            .add(Attributes.ATTACK_DAMAGE, 3.0);
    }

    public boolean isFlyingForm() {
        return this.entityData.get(FLYING);
    }

    public void setFlyingForm(boolean flying) {
        this.entityData.set(FLYING, flying);
        this.setNoGravity(flying);
        if (!flying) {
            this.setDeltaMovement(Vec3.ZERO);
            this.navigation.stop();
        } else {
            this.flightTarget = this.position().add(0, 1.5, 0);
            this.targetRefreshTicks = 0;
        }
    }

    public void toggleForm() {
        setFlyingForm(!isFlyingForm());
    }

    @Override
    public InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (hand != InteractionHand.MAIN_HAND) {
            return InteractionResult.PASS;
        }
        if (!this.level().isClientSide()) {
            toggleForm();
player.sendSystemMessage(
    net.minecraft.network.chat.Component.translatable(isFlyingForm()
        ? "message.arcane-creatures.guardian_form_flying"
        : "message.arcane-creatures.guardian_form_land")
);
        }
        return InteractionResult.SUCCESS;
    }

    @Override
    public void tick() {
        super.tick();
        boolean flying = isFlyingForm();
        this.setNoGravity(flying);

        if (flying) {
            this.navigation.stop();
        }

        if (!this.level().isClientSide() && flying) {
            if (this.targetRefreshTicks-- <= 0 || this.flightTarget.distanceToSqr(this.position()) < 1.0) {
                this.targetRefreshTicks = 35 + this.random.nextInt(35);
                this.flightTarget = this.position().add(
                    (this.random.nextDouble() - 0.5) * 6.0,
                    (this.random.nextDouble() - 0.5) * 2.5,
                    (this.random.nextDouble() - 0.5) * 6.0
                );
            }
            Vec3 direction = this.flightTarget.subtract(this.position()).normalize();
            Vec3 desired = direction.scale(0.045);
            Vec3 current = this.getDeltaMovement();
            this.setDeltaMovement(
                current.x * 0.80 + desired.x * 0.20,
                current.y * 0.80 + desired.y * 0.20 + Math.sin(this.tickCount * 0.12) * 0.002,
                current.z * 0.80 + desired.z * 0.20
            );
            if (this.getDeltaMovement().horizontalDistanceSqr() > 0.0005) {
                this.setYRot((float)(Math.atan2(this.getDeltaMovement().z, this.getDeltaMovement().x) * (180.0 / Math.PI)) - 90.0f);
            }
        }
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<>(state -> {
            if (isFlyingForm()) {
                return state.setAndContinue(FLY_HOVER);
            }
            return state.isMoving() ? state.setAndContinue(LAND_WALK) : state.setAndContinue(LAND_IDLE);
        }));
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return this.geoCache;
    }
}
