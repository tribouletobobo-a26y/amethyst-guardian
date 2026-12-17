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
        registrar(mob, nome, controllers, false);
    }

    /** extras=true: a criatura tem "run" (correndo rápido) e as disparáveis "leap" e "summon" (Aranha de Cristal, 1.9.0). */
    static <T extends LivingEntity & GeoAnimatable> void registrar(T mob, String nome, AnimatableManager.ControllerRegistrar controllers, boolean extras) {
        String p = "animation." + nome + ".";
        RawAnimation idle = RawAnimation.begin().thenLoop(p + "idle");
        RawAnimation walk = RawAnimation.begin().thenLoop(p + "walk");
        RawAnimation attack = RawAnimation.begin().thenPlay(p + "attack");
        RawAnimation hit = RawAnimation.begin().thenPlay(p + "hit");
        RawAnimation run = RawAnimation.begin().thenLoop(p + (extras ? "run" : "walk"));
        RawAnimation death = RawAnimation.begin().thenPlayAndHold(p + "death");
        controllers.add(new AnimationController<T>("movement", state -> {
            if (mob.isDeadOrDying()) return state.setAndContinue(death);
            if (!state.isMoving()) return state.setAndContinue(idle);
            if (extras && mob.getDeltaMovement().horizontalDistanceSqr() > 0.045D) return state.setAndContinue(run);
            return state.setAndContinue(walk);
        }).setTransitionTicks(4));
        AnimationController<T> golpes = new AnimationController<T>("attack", 0, state -> PlayState.STOP)
                .triggerableAnim("attack", attack).triggerableAnim("hit", hit);
        if (extras) golpes.triggerableAnim("leap", RawAnimation.begin().thenPlay(p + "leap"))
                .triggerableAnim("summon", RawAnimation.begin().thenPlay(p + "summon"));
        controllers.add(golpes);
    }
}
