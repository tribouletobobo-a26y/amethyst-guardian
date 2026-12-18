package br.com.amethystguardian.item;

import br.com.amethystguardian.config.EfeitosConfig;

import br.com.amethystguardian.AmethystGuardianFabric;
import br.com.amethystguardian.entity.GuardianVfx;
import br.com.amethystguardian.network.AccessorySlotPayload;
import br.com.amethystguardian.network.AccessorySyncPayload;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.fabricmc.fabric.api.event.player.UseItemCallback;
import net.fabricmc.fabric.api.networking.v1.PayloadTypeRegistry;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

import java.util.ArrayList;
import java.util.List;

/**
 * Slots de acessório do jogador: 0 = Anel, 1 = Bracelete, 2 = Amuleto.
 * Cada slot aceita só o seu item. O conteúdo fica salvo no jogador (Fabric Data Attachment),
 * é mantido ao morrer e só o servidor altera os slots (o cliente apenas pede e desenha).
 */
public final class AccessorySlots {
    private AccessorySlots() {}

    public static final int RING = 0, BRACELET = 1, AMULET = 2, COUNT = 3;

    public static final AttachmentType<List<ItemStack>> SLOTS = AttachmentRegistry.create(
            Identifier.fromNamespaceAndPath(AmethystGuardianFabric.MOD_ID, "accessory_slots"),
            builder -> builder
                    .persistent(ItemStack.OPTIONAL_CODEC.listOf())
                    .copyOnDeath()
                    .initializer(AccessorySlots::empty));

    private static List<ItemStack> empty() {
        List<ItemStack> l = new ArrayList<>(COUNT);
        for (int i = 0; i < COUNT; i++) l.add(ItemStack.EMPTY);
        return l;
    }

    /** Item aceito por cada slot. */
    public static Item itemFor(int slot) {
        return switch (slot) {
            case RING -> WardenAmethystItems.AMETHYST_RING;
            case BRACELET -> WardenAmethystItems.AMETHYST_BRACELET;
            default -> WardenAmethystItems.AMETHYST_AMULET;
        };
    }

    public static int slotFor(ItemStack stack) {
        for (int i = 0; i < COUNT; i++) if (stack.is(itemFor(i))) return i;
        return -1;
    }

    private static AttachmentTarget target(Player p) { return (AttachmentTarget) p; }

    public static ItemStack get(Player p, int slot) {
        List<ItemStack> l = target(p).getAttachedOrCreate(SLOTS);
        return slot >= 0 && slot < l.size() ? l.get(slot) : ItemStack.EMPTY;
    }

    private static void set(Player p, int slot, ItemStack stack) {
        List<ItemStack> l = new ArrayList<>(target(p).getAttachedOrCreate(SLOTS));
        while (l.size() < COUNT) l.add(ItemStack.EMPTY);
        l.set(slot, stack.isEmpty() ? ItemStack.EMPTY : stack);
        target(p).setAttached(SLOTS, List.copyOf(l));
        if (p instanceof ServerPlayer sp && !stack.isEmpty()) {
            br.com.amethystguardian.boss.ColossusBoss.award(sp, "accessory");
            boolean all = true;
            for (ItemStack s : l) all &= !s.isEmpty();
            if (all) br.com.amethystguardian.boss.ColossusBoss.award(sp, "all_accessories");
        }
    }

    /** O efeito do acessório só vale com ele equipado no slot. */
    public static boolean isEquipped(Player p, Item item) {
        for (int i = 0; i < COUNT; i++) if (get(p, i).is(item)) return true;
        return false;
    }

    public static void sync(ServerPlayer p) {
        int mask = 0;
        for (int i = 0; i < COUNT; i++) if (!get(p, i).isEmpty()) mask |= 1 << i;
        ServerPlayNetworking.send(p, new AccessorySyncPayload(mask));
    }

    private static void feedback(ServerPlayer p, boolean equipped) {
        ServerLevel level = (ServerLevel) p.level();
        EfeitosConfig.som(level, null, p.getX(), p.getY(), p.getZ(),
                equipped ? SoundEvents.AMETHYST_BLOCK_RESONATE : SoundEvents.AMETHYST_BLOCK_CHIME,
                SoundSource.PLAYERS, 0.8F, equipped ? 1.3F : 0.9F, EfeitosConfig.Cat.ARMAS);
        if (equipped) GuardianVfx.burst(level, GuardianVfx.sparkle(), p.getX(), p.getY() + 1.0D, p.getZ(), 8, 0.08D);
    }

    /** Clique no slot com o inventário aberto: troca com o item segurado pelo cursor. */
    static void click(ServerPlayer p, int slot) {
        if (slot < 0 || slot >= COUNT) return;
        AbstractContainerMenu menu = p.containerMenu;
        if (menu != p.inventoryMenu) return;
        ItemStack carried = menu.getCarried();
        ItemStack inSlot = get(p, slot);
        if (carried.isEmpty()) {
            if (inSlot.isEmpty()) return;
            set(p, slot, ItemStack.EMPTY);
            menu.setCarried(inSlot);
            feedback(p, false);
        } else {
            if (!carried.is(itemFor(slot))) {
                p.sendSystemMessage(Component.literal("§cEste slot aceita apenas: §f")
                        .append(new ItemStack(itemFor(slot)).getHoverName()), true);
                return;
            }
            if (carried.getCount() > 1 && !inSlot.isEmpty()) return;
            ItemStack one = carried.split(1);
            set(p, slot, one);
            menu.setCarried(inSlot.isEmpty() ? carried : inSlot);
            feedback(p, true);
        }
        menu.broadcastChanges();
        sync(p);
    }

    public static void init() {
        PayloadTypeRegistry.serverboundPlay().register(AccessorySlotPayload.TYPE, AccessorySlotPayload.CODEC);
        PayloadTypeRegistry.clientboundPlay().register(AccessorySyncPayload.TYPE, AccessorySyncPayload.CODEC);
        ServerPlayNetworking.registerGlobalReceiver(AccessorySlotPayload.TYPE, (payload, context) ->
                context.server().execute(() -> click(context.player(), payload.slot())));
        ServerPlayConnectionEvents.JOIN.register((handler, sender, server) -> sync(handler.getPlayer()));
        ServerPlayerEvents.AFTER_RESPAWN.register((oldPlayer, newPlayer, alive) -> sync(newPlayer));

        // Clique direito com o acessório na mão: equipa direto no slot dele (troca se já houver um).
        UseItemCallback.EVENT.register((player, world, hand) -> {
            ItemStack stack = player.getItemInHand(hand);
            int slot = slotFor(stack);
            if (slot < 0) return InteractionResult.PASS;
            if (!(player instanceof ServerPlayer sp)) return InteractionResult.SUCCESS;
            ItemStack old = get(sp, slot);
            set(sp, slot, stack.split(1));
            if (!old.isEmpty()) {
                if (stack.isEmpty()) player.setItemInHand(hand, old);
                else if (!player.getInventory().add(old))
                    player.level().addFreshEntity(new net.minecraft.world.entity.item.ItemEntity(player.level(), player.getX(), player.getY() + 0.5D, player.getZ(), old));
            }
            feedback(sp, true);
            sync(sp);
            return InteractionResult.SUCCESS;
        });
    }
}
