package br.com.amethystguardian.entity;

import java.util.EnumSet;

import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.phys.Vec3;

/**
 * Combate tático do Guardião:
 *  - orbita o alvo a uma distância ideal (muda de sentido de tempos em tempos para dificultar acertos);
 *  - mantém-se acima do alvo (voo), recua de criaturas explosivas e abre espaço de chefes;
 *  - quando a vida cai abaixo de 30% recua para junto do dono;
 *  - se o alvo ficar colado, morde (com wind-up sincronizado com a animação);
 *  - sem linha de visão, contorna obstáculos indo direto ao alvo;
 *  - abandona o alvo se o dono ficar muito longe.
 * Os disparos e habilidades são decididos no "cérebro" da entidade; este goal só cuida do posicionamento.
 */
public final class GuardianCombatGoal extends Goal {
    private final AmethystGuardianEntity guardian;
    private int repath;
    private int orbitDir = 1;
    private int orbitFlip;

    public GuardianCombatGoal(AmethystGuardianEntity guardian) {
        this.guardian = guardian;
        this.setFlags(EnumSet.of(Goal.Flag.MOVE, Goal.Flag.LOOK));
    }

    private boolean hasTarget() {
        LivingEntity t = guardian.getTarget();
        return t != null && t.isAlive() && guardian.isTame() && guardian.isFollowProtectMode();
    }

    @Override public boolean canUse() { return hasTarget(); }
    @Override public boolean canContinueToUse() { return hasTarget(); }

    @Override
    public void start() {
        repath = 0;
        orbitFlip = 30 + guardian.getRandom().nextInt(40);
        orbitDir = guardian.getRandom().nextBoolean() ? 1 : -1;
    }

    @Override
    public void stop() {
        guardian.getNavigation().stop();
    }

    @Override
    public void tick() {
        LivingEntity target = guardian.getTarget();
        if (target == null) return;
        LivingEntity owner = guardian.getOwner();
        guardian.getLookControl().setLookAt(target, 40.0F, 40.0F);

        // Coleira: não persegue inimigos para longe demais do dono.
        if (owner != null && guardian.distanceToSqr(owner) > 26.0D * 26.0D) {
            guardian.setTarget(null);
            return;
        }

        double dist = guardian.distanceTo(target);
        if (dist <= 2.4D) guardian.tryBite(target);

        if (--repath > 0) return;
        repath = 5;

        boolean lowHp = guardian.getHealth() < guardian.getMaxHealth() * 0.30F;
        Vec3 goal;
        double speed = 1.5D;

        if (lowHp && owner != null) {
            // Retirada: volta para perto do dono (acima dele) em velocidade alta.
            goal = owner.position().add(0.0D, 1.6D, 0.0D);
            speed = 2.2D;
        } else if (!guardian.hasLineOfSight(target)) {
            // Sem visão: vai direto ao alvo; o pathfinding contorna o terreno.
            goal = target.position().add(0.0D, target.getBbHeight() + 0.8D, 0.0D);
        } else {
            double ideal = guardian.idealCombatRange(target);
            Vec3 tp = target.position();
            Vec3 me = guardian.position();
            double relX = me.x - tp.x, relZ = me.z - tp.z;
            double angle = Math.atan2(relZ, relX);
            if (--orbitFlip <= 0) {
                orbitFlip = 30 + guardian.getRandom().nextInt(50);
                if (guardian.getRandom().nextFloat() < 0.5F) orbitDir = -orbitDir;
            }
            angle += orbitDir * 0.7D;
            double hover = target.getBbHeight() + 0.7D + Math.sin(guardian.tickCount * 0.12D) * 0.4D;
            goal = new Vec3(tp.x + Math.cos(angle) * ideal, tp.y + hover, tp.z + Math.sin(angle) * ideal);
        }

        boolean ok = guardian.getNavigation().moveTo(goal.x, goal.y, goal.z, speed);
        if (!ok) guardian.getMoveControl().setWantedPosition(goal.x, goal.y, goal.z, speed);
    }
}
