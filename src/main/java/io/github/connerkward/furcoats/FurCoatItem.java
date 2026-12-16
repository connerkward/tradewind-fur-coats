package io.github.connerkward.furcoats;

import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Item;
import top.theillusivec4.curios.api.SlotContext;
import top.theillusivec4.curios.api.type.capability.ICurioItem;

/** A Curios item: right-click equips it into the body slot. No armour attributes. */
public class FurCoatItem extends Item implements ICurioItem {
    public FurCoatItem(Properties props) {
        super(props);
    }

    @Override
    public boolean canEquipFromUse(SlotContext slotContext, ItemStack stack) {
        return true;
    }
}
