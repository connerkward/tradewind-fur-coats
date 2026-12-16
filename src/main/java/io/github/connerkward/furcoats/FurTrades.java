package io.github.connerkward.furcoats;

import java.util.List;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.trading.MerchantOffer;
import net.neoforged.neoforge.event.village.VillagerTradesEvent;

/** The leatherworker sells our finished fur garments, priced through the currency seam (same mechanism as LowlandsTrades). */
public final class FurTrades {
    private FurTrades() {}

    public static void onVillagerTrades(VillagerTradesEvent event) {
        if (!FurTradesConfig.ENABLED.get()) return;
        ResourceLocation prof = BuiltInRegistries.VILLAGER_PROFESSION.getKey(event.getType());
        if (!prof.toString().equals(FurTradesConfig.PROFESSION.get())) return;
        for (int level = 2; level <= 5; level++) {
            final int lvl = level;
            for (int i = 0; i < FurTradesConfig.OFFERS_PER_LEVEL.get(); i++) {
                event.getTrades().get(lvl).add((trader, random) -> {
                    List<FurTradeTable.Piece> pool = FurTradeTable.piecesAt(lvl);
                    FurTradeTable.Piece p = pool.get(random.nextInt(pool.size()));
                    Item item = BuiltInRegistries.ITEM.get(ResourceLocation.fromNamespaceAndPath(FurCoatsMod.MODID, p.id()));
                    if (item == Items.AIR) return null;
                    int price = FurTradeTable.price(FurTradesConfig.prices(), p);
                    return new MerchantOffer(Money.cost(price), new ItemStack(item), FurTradesConfig.MAX_USES.get(), 5 * lvl, 0.05f);
                });
            }
        }
    }
}
