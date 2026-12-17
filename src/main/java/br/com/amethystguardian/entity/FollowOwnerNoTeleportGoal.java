package br.com.amethystguardian.entity;

import java.util.EnumSet;

import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.entity.ai.goal.Goal;

/** Acompanha o proprietário usando apenas navegação; nunca teletransporta. */
public final class FollowOwnerNoTeleportGoal extends Goal {
    private final AmethystGuardianEntity guardian;
    private final double speed;
    private LivingEntity owner;
    private int recalcPath;
    private int rescueCooldown;
    private int ownerStillTicks;
    private int personalityTicks;
    private static final double FOLLOW_START_DISTANCE_SQR = 12.25D; // 3,5 blocos
    private static final double FOLLOW_STOP_DISTANCE_SQR = 3.24D; // 1,8 bloco
    private static final double OWNER_MOVING_THRESHOLD_SQR = 0.0025D;

    public FollowOwnerNoTeleportGoal(AmethystGuardianEntity guardian, double speed) {
        this.guardian = guardian;
        this.speed = speed;
        this.setFlags(EnumSet.of(Goal.Flag.MOVE, Goal.Flag.LOOK));
    }

    @Override
    public boolean canUse() {
        if (!guardian.isTame() || !guardian.isFollowProtectMode() || guardian.isOrderedToSit()) return false;
        LivingEntity candidate = guardian.getOwner();
        if (candidate == null || !candidate.isAlive()) return false;
        double distance = guardian.distanceToSqr(candidate);
        boolean ownerMoving = candidate.getDeltaMovement().horizontalDistanceSqr()
                > OWNER_MOVING_THRESHOLD_SQR;
        // Mantém o objetivo ativo perto do dono para executar comportamentos
        // de companhia, inclusive posicionar-se à frente após 2 s parado.
        if (distance <= FOLLOW_STOP_DISTANCE_SQR && ownerMoving) return false;
        this.owner = candidate;
        return true;
    }

    @Override
    public boolean canContinueToUse() {
        // Mantém o objetivo ativo mesmo quando o guardião já está perto e o
        // jogador está parado. Antes, o goal era encerrado antes de completar
        // 40 ticks; ao reiniciar, o contador voltava a zero e a posição frontal
        // nunca era alcançada de forma consistente.
        return owner != null && owner.isAlive() && guardian.isTame()
                && guardian.isFollowProtectMode() && !guardian.isOrderedToSit();
    }

    @Override
    public void start() {
        recalcPath = 0;
        // Não zerar ownerStillTicks aqui: o contador precisa sobreviver a
        // reinicializações/interrupções do goal para cumprir os 2 segundos.
        personalityTicks = 0;
    }

    @Override
    public void stop() {
        owner = null;
        guardian.getNavigation().stop();
    }

    @Override
    public void tick() {
        if (owner == null) return;
        guardian.getLookControl().setLookAt(owner, 10.0F, 10.0F);

        if (rescueCooldown > 0) rescueCooldown--;
        if (personalityTicks > 0) personalityTicks--;

        boolean ownerMovingNow = owner.getDeltaMovement().horizontalDistanceSqr()
                > OWNER_MOVING_THRESHOLD_SQR;
        if (ownerMovingNow) ownerStillTicks = 0;
        else ownerStillTicks++;

        double distanceSqr = guardian.distanceToSqr(owner);

        // Comportamento de companhia: depois de 2 segundos com o jogador
        // parado, ocupa um ponto à frente da câmera, ligeiramente acima,
        // para ficar visível sem bloquear a mira do jogador.
        if (ownerStillTicks >= 40 && guardian.getTarget() == null) {
            Vec3 look = owner.getLookAngle();
            Vec3 forward = new Vec3(look.x, 0.0D, look.z);
            if (forward.lengthSqr() < 1.0E-4D) forward = new Vec3(0, 0, 1);
            forward = forward.normalize();
            Vec3 frontSpot = owner.position().add(forward.scale(2.6D)).add(0.0D, 1.45D, 0.0D);
            double frontDistanceSqr = guardian.position().distanceToSqr(frontSpot);
            if (frontDistanceSqr > 0.75D) {
                if (--recalcPath <= 0) {
                    recalcPath = 2;
                    guardian.getNavigation().moveTo(frontSpot.x, frontSpot.y, frontSpot.z, 1.65D);
                }
            } else {
                guardian.getNavigation().stop();
                // Pequena oscilação de flutuação para não parecer congelado.
                if (personalityTicks == 0) {
                    personalityTicks = 12 + guardian.getRandom().nextInt(18);
                    guardian.setDeltaMovement(guardian.getDeltaMovement().x * 0.45D,
                            0.0D,
                            guardian.getDeltaMovement().z * 0.45D);
                }
            }
            return;
        }

        // Primeiro tenta sempre alcançar o proprietário caminhando/voando.
        if (--recalcPath <= 0) {
            // Recalcula com frequência para acompanhar mudanças bruscas de velocidade
            // do jogador, inclusive quando ele começa a correr ou voar.
            recalcPath = 1;
            double ownerSpeed = owner.getDeltaMovement().length();
            double followMultiplier = 5.5D + (ownerSpeed * 12.0D);
            if (owner.isSprinting()) {
                followMultiplier = Math.max(followMultiplier, 6.5D);
            }
            followMultiplier = Math.min(followMultiplier, 8.0D);
            boolean ownerMoving = owner.getDeltaMovement().horizontalDistanceSqr()
                    > OWNER_MOVING_THRESHOLD_SQR;
            if (distanceSqr > FOLLOW_STOP_DISTANCE_SQR
                    && (ownerMoving || distanceSqr > FOLLOW_START_DISTANCE_SQR)) {
                // Persegue um ponto acima do jogador, não os pés dele. Isso
                // evita mergulhos repetidos e a sensação de que está caindo.
                Vec3 ownerVelocity = owner.getDeltaMovement();
                double lead = Math.min(0.8D, ownerVelocity.length() * 2.0D);
                double targetX = owner.getX() + ownerVelocity.x * lead;
                double targetY = owner.getY() + 1.35D + ownerVelocity.y * lead;
                double targetZ = owner.getZ() + ownerVelocity.z * lead;
                guardian.getNavigation().moveTo(targetX, targetY, targetZ, Math.max(speed, followMultiplier));
            } else {
                guardian.getNavigation().stop();
                guardian.setDeltaMovement(
                        guardian.getDeltaMovement().x * 0.25D,
                        guardian.getDeltaMovement().y,
                        guardian.getDeltaMovement().z * 0.25D
                );
            }
        }

        // Recuperação de emergência: só teletransporta quando realmente ficou
        // para trás, nunca como substituto da navegação normal.
        if (distanceSqr >= 12.0D * 12.0D && rescueCooldown == 0
                && guardian.getTarget() == null) {
            if (trySafeRescueTeleport()) {
                rescueCooldown = 60; // 3 segundos entre tentativas
                recalcPath = 0;
            } else {
                rescueCooldown = 40;  // tenta novamente após 2 segundos
            }
        }
    }

    private boolean trySafeRescueTeleport() {
        BlockPos ownerPos = owner.blockPosition();
        int[][] offsets = {
                {2, 0}, {-2, 0}, {0, 2}, {0, -2},
                {3, 2}, {-3, 2}, {3, -2}, {-3, -2},
                {4, 0}, {-4, 0}, {0, 4}, {0, -4}
        };

        for (int[] offset : offsets) {
            for (int yOffset = 0; yOffset <= 2; yOffset++) {
                double x = ownerPos.getX() + 0.5D + offset[0];
                double y = ownerPos.getY() + yOffset;
                double z = ownerPos.getZ() + 0.5D + offset[1];

                BlockPos feet = BlockPos.containing(x, y, z);
                BlockPos head = feet.above();
                BlockPos floor = feet.below();

                if (!guardian.isFlyingForm()
                        && guardian.level().getBlockState(floor).getCollisionShape(guardian.level(), floor).isEmpty()) {
                    continue;
                }

                if (!guardian.level().getFluidState(feet).isEmpty()
                        || !guardian.level().getFluidState(head).isEmpty()) {
                    continue;
                }

                double dx = x - guardian.getX();
                double dy = y - guardian.getY();
                double dz = z - guardian.getZ();
                AABB destinationBox = guardian.getBoundingBox().move(dx, dy, dz);

                if (guardian.level().noCollision(guardian, destinationBox)) {
                    guardian.getNavigation().stop();
                    guardian.teleportTo(x, y, z);
                    guardian.setDeltaMovement(0.0D, 0.0D, 0.0D);
                    guardian.getNavigation().stop();
                    return true;
                }
            }
        }
        return false;
    }
}
