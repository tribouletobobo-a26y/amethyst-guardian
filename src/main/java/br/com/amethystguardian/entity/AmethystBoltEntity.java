package br.com.amethystguardian.entity;

import br.com.amethystguardian.config.EfeitosConfig;

import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.projectile.throwableitemprojectile.ThrowableItemProjectile;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;

public final class AmethystBoltEntity extends ThrowableItemProjectile {

    /** Multiplicador do dano base do Guardião (habilidades como a Rajada usam < 1). */
    private float damageScale = 1.0F;

    public void setDamageScale(float scale) { this.damageScale = Math.max(0.0F, scale); }

    /** Dano fixo quando o projétil é disparado por um jogador (Cetro/Varinha Régia). */
    private float playerDamage = 0.0F;

    public void setPlayerDamage(float damage) { this.playerDamage = Math.max(0.0F, damage); }

    /** Id do alvo perseguido (-1 = sem teleguiamento). */
    private int homingId = -1;
    public void setHoming(net.minecraft.world.entity.LivingEntity target) { this.homingId = target == null ? -1 : target.getId(); }

    public AmethystBoltEntity(EntityType<? extends AmethystBoltEntity> type, Level level) {
        super(type, level);
        this.setNoGravity(true);
    }

    public AmethystBoltEntity(Level level, LivingEntity owner) {
        super(br.com.amethystguardian.AmethystGuardianFabric.AMETHYST_BOLT,
                owner, level, new ItemStack(Items.AMETHYST_SHARD));
        this.setNoGravity(true);
    }

    @Override
    protected Item getDefaultItem() {
        return Items.AMETHYST_SHARD;
    }

    @Override
    public void tick() {
        super.tick();
        if (level().isClientSide()) {
            EfeitosConfig.particula(level(), br.com.amethystguardian.AmethystGuardianFabric.AMETHYST_FLARE,
                    getX(), getY(), getZ(), 0.0D, 0.008D, 0.0D);
            if (tickCount % 2 == 0) {
                EfeitosConfig.particula(level(), br.com.amethystguardian.AmethystGuardianFabric.AMETHYST_SPARKLE,
                        getX(), getY(), getZ(), 0.0D, 0.0D, 0.0D);
            }
            net.minecraft.world.phys.Vec3 back = getDeltaMovement().scale(-0.35D);
            EfeitosConfig.particula(level(), br.com.amethystguardian.AmethystGuardianFabric.AMETHYST_GLOW,
                    getX() + back.x, getY() + back.y, getZ() + back.z, 0.0D, 0.0D, 0.0D);
        }
        // Teleguiamento suave: corrige a trajetória em direção ao alvo, sem mudar a velocidade.
        if (!level().isClientSide() && homingId >= 0 && tickCount >= 2) {
            net.minecraft.world.entity.Entity e = level().getEntity(homingId);
            if (e instanceof LivingEntity t && t.isAlive()) {
                net.minecraft.world.phys.Vec3 current = getDeltaMovement();
                double speed = current.length();
                net.minecraft.world.phys.Vec3 want = t.position().add(0.0D, t.getBbHeight() * 0.55D, 0.0D)
                        .subtract(position());
                if (speed > 0.05D && want.lengthSqr() > 0.01D) {
                    net.minecraft.world.phys.Vec3 blended = current.normalize().scale(0.72D)
                            .add(want.normalize().scale(0.28D));
                    if (blended.lengthSqr() > 1.0E-4D) setDeltaMovement(blended.normalize().scale(speed));
                }
            }
        }
        // Evita que projéteis perdidos permaneçam no mundo indefinidamente.
        if (tickCount > 60) discard();
    }

    @Override
    protected void onHitEntity(EntityHitResult hitResult) {
        super.onHitEntity(hitResult);
        if (level().isClientSide()) return;

        if (getOwner() instanceof AmethystGuardianEntity guardian
                && hitResult.getEntity() instanceof LivingEntity target
                && target != guardian
                && target != guardian.getOwner()
                && !target.isAlliedTo(guardian)
                && guardian.canAttack(target)) {
            target.hurt(guardian.damageSources().mobProjectile(this, guardian),
                    guardian.getAmethystBoltDamage() * damageScale);
        } else if (getOwner() instanceof LivingEntity shooter
                && playerDamage > 0.0F
                && hitResult.getEntity() instanceof LivingEntity target
                && target != shooter
                && !target.isAlliedTo(shooter)
                && !(shooter instanceof br.com.amethystguardian.boss.AmethystColossusEntity
                     && target instanceof net.minecraft.world.entity.monster.Vex)) {
            // Cetro/varinha/cajado do jogador ou projéteis do Colosso de Ametista
            target.hurt(shooter.damageSources().mobProjectile(this, shooter), playerDamage);
        }
    }

    @Override
    protected void onHit(net.minecraft.world.phys.HitResult hitResult) {
        super.onHit(hitResult);
        if (level().isClientSide()) return;

        if (level() instanceof ServerLevel server) {
            EfeitosConfig.particulas(server, br.com.amethystguardian.AmethystGuardianFabric.AMETHYST_FLARE,
                    getX(), getY(), getZ(), 5, 0.12D, 0.12D, 0.12D, 0.025D);
            EfeitosConfig.particulas(server, br.com.amethystguardian.AmethystGuardianFabric.AMETHYST_SHARD,
                    getX(), getY(), getZ(), 9, 0.20D, 0.20D, 0.20D, 0.09D);
            EfeitosConfig.particulas(server, br.com.amethystguardian.AmethystGuardianFabric.AMETHYST_SPARKLE,
                    getX(), getY(), getZ(), 7, 0.16D, 0.16D, 0.16D, 0.025D);
        }
        EfeitosConfig.som(level(), null, getX(), getY(), getZ(),
                SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.NEUTRAL, 0.55F, 1.55F, EfeitosConfig.Cat.ARMAS);
        discard();
    }
}
