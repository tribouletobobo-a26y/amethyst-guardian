package br.com.amethystguardian.menu;

import br.com.amethystguardian.AmethystGuardianFabric;
import br.com.amethystguardian.entity.AmethystGuardianEntity;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.inventory.ContainerData;
import net.minecraft.world.inventory.SimpleContainerData;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.Container;
import net.minecraft.network.chat.Component;

/** Server-authoritative menu: real pet storage + vanilla player inventory. */
public final class GuardianInventoryMenu extends AbstractContainerMenu {
    private final AmethystGuardianEntity guardian;
    private final Container guardianInventory;
    private final Player player;
    private final ContainerData data;

    public GuardianInventoryMenu(int syncId, Inventory playerInventory) {
        this(syncId, playerInventory, null, new net.minecraft.world.SimpleContainer(9), new SimpleContainerData(3));
    }

    public GuardianInventoryMenu(int syncId, Inventory playerInventory, AmethystGuardianEntity guardian) {
        this(syncId, playerInventory, guardian, guardian.getGuardianStorage(), new ContainerData() {
            @Override public int get(int index) {
                return switch (index) {
                    case 0 -> guardian.getUnlockedStorageSlots();
                    case 1 -> guardian.getGuardianLevel();
                    case 2 -> guardian.getGuardianXp();
                    default -> 0;
                };
            }
            @Override public void set(int index, int value) { }
            @Override public int getCount() { return 3; }
        });
    }

    private GuardianInventoryMenu(int syncId, Inventory playerInventory, AmethystGuardianEntity guardian,
                                  Container guardianInventory, ContainerData data) {
        super(AmethystGuardianFabric.GUARDIAN_INVENTORY_MENU, syncId);
        this.guardian = guardian;
        this.player = playerInventory.player;
        this.guardianInventory = guardianInventory;
        this.data = data;
        addDataSlots(data);

        // Mochila do Guardian: 9 posições físicas, mas posições bloqueadas pelo nível não aceitam interação.
        for (int i = 0; i < 9; i++) {
            final int slotIndex = i;
            addSlot(new Slot(guardianInventory, i, 104 + (i % 3) * 18, 18 + (i / 3) * 18) {
                @Override public boolean mayPlace(ItemStack stack) {
                    return slotIndex < unlockedSlots();
                }
                @Override public boolean mayPickup(Player player) {
                    return slotIndex < unlockedSlots();
                }
            });
        }

        // Inventário principal (27) e hotbar (9), igual ao inventário vanilla.
        for (int row = 0; row < 3; row++) {
            for (int col = 0; col < 9; col++) {
                addSlot(new Slot(playerInventory, col + row * 9 + 9, 8 + col * 18, 84 + row * 18));
            }
        }
        for (int col = 0; col < 9; col++) {
            addSlot(new Slot(playerInventory, col, 8 + col * 18, 142));
        }
    }

    public AmethystGuardianEntity guardian() { return guardian; }
    public int unlockedSlots() { return data.get(0); }
    public int guardianLevel() { return data.get(1); }
    public int guardianXp() { return data.get(2); }

    @Override
    public ItemStack quickMoveStack(Player player, int index) {
        if (index < 0 || index >= slots.size()) return ItemStack.EMPTY;
        Slot slot = slots.get(index);
        if (slot == null || !slot.hasItem()) return ItemStack.EMPTY;
        ItemStack original = slot.getItem();
        ItemStack copy = original.copy();
        if (index < 9) {
            if (!moveItemStackTo(original, 9, slots.size(), true)) return ItemStack.EMPTY;
        } else {
            if (!moveItemStackTo(original, 0, unlockedSlots(), false)) return ItemStack.EMPTY;
        }
        if (original.isEmpty()) slot.set(ItemStack.EMPTY);
        else slot.setChanged();
        if (original.getCount() == copy.getCount()) return ItemStack.EMPTY;
        slot.onTake(player, original);
        return copy;
    }

    @Override
    public boolean stillValid(Player player) {
        return guardian != null && guardian.isAlive() && guardian.isOwnedBy(player)
                && guardian.distanceToSqr(player) <= 64.0D;
    }

    public static Component title() { return Component.literal("Mochila do Amethyst Guardian"); }
}
