package io.github.connerkward.furcoats;

import java.util.List;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.trading.MerchantOffer;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.event.village.VillagerTradesEvent;

/** Soft dependency on lowlands_clothing: if absent nothing is registered. Two random pieces per level 2-5, priced through the currency seam. */
public final class LowlandsTrades {
    private LowlandsTrades() {}

    public static void onVillagerTrades(VillagerTradesEvent event) {
        if (!LowlandsTradesConfig.ENABLED.get() || !ModList.get().isLoaded(LowlandsTradeTable.NAMESPACE)) return;
        ResourceLocation prof = BuiltInRegistries.VILLAGER_PROFESSION.getKey(event.getType());
        if (!prof.toString().equals(LowlandsTradesConfig.PROFESSION.get())) return;
        for (int level = 2; level <= 5; level++) {
            final int lvl = level;
            for (int i = 0; i < 2; i++) {
                event.getTrades().get(lvl).add((trader, random) -> {
                    List<LowlandsTradeTable.Piece> pool = LowlandsTradeTable.piecesAt(lvl);
                    LowlandsTradeTable.Piece p = pool.get(random.nextInt(pool.size()));
                    Item item = BuiltInRegistries.ITEM.get(ResourceLocation.fromNamespaceAndPath(LowlandsTradeTable.NAMESPACE, p.id()));
                    if (item == net.minecraft.world.item.Items.AIR) return null;
                    int price = LowlandsTradeTable.price(LowlandsTradesConfig.prices(), p);
                    return new MerchantOffer(Money.cost(price), new ItemStack(item), LowlandsTradesConfig.MAX_USES.get(), 5 * lvl, 0.05f);
                });
            }
        }
    }
}
