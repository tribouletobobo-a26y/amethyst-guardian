package br.com.amethystguardian.criatura;

import com.geckolib.animatable.GeoAnimatable;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.animation.AnimationController;
import com.geckolib.animation.RawAnimation;
import com.geckolib.animation.object.PlayState;
import net.minecraft.world.entity.LivingEntity;

/** Controladores comuns às criaturas do santuário: parado/andar/morte e, disparados pelo servidor, ataque e dano. */
final class CreatureAnims {
    private CreatureAnims() {}

    static <T extends LivingEntity & GeoAnimatable> void registrar(T mob, String nome, AnimatableManager.ControllerRegistrar controllers) {
        String p = "animation." + nome + ".";
        RawAnimation idle = RawAnimation.begin().thenLoop(p + "idle");
        RawAnimation walk = RawAnimation.begin().thenLoop(p + "walk");
        RawAnimation attack = RawAnimation.begin().thenPlay(p + "attack");
        RawAnimation hit = RawAnimation.begin().thenPlay(p + "hit");
        RawAnimation death = RawAnimation.begin().thenPlayAndHold(p + "death");
        controllers.add(new AnimationController<T>("movement", state -> {
            if (mob.isDeadOrDying()) return state.setAndContinue(death);
            return state.setAndContinue(state.isMoving() ? walk : idle);
        }).setTransitionTicks(4));
        controllers.add(new AnimationController<T>("attack", 0, state -> PlayState.STOP)
                .triggerableAnim("attack", attack).triggerableAnim("hit", hit));
    }
}
