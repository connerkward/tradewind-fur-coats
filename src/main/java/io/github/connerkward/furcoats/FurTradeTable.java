package io.github.connerkward.furcoats;

import java.util.ArrayList;
import java.util.List;

/**
 * Which of our own fur garments the leatherworker sells, at which villager level. Pure Java (unit-tested). Only finished
 * garments are sold, never raw pelts (pelts stay the reward for hunting and the input of the crafting recipes, which
 * are unchanged). The animal sets the tier (villager level = tier + 1); the garment sets the price column. Prices are
 * integer currency units from config and follow the Lowlands scale (tier 1 3/6/5/3 .. tier 4 12/24/18/12).
 */
public final class FurTradeTable {
    private FurTradeTable() {}

    /** Item id suffix of each garment, in price-column order. */
    public static final String[] GARMENTS = {"fur_vest", "shoulder_pelt", "pelt_cloak", "open_fur_coat", "fur_coat"};

    /** Default price [tier-1][garment column]: vest and shoulder pelt = Lowlands helmet/boots, cloak and open coat = leggings, closed coat = chestplate. */
    public static final int[][] DEFAULT_PRICES = {
            {3, 3, 5, 5, 6},
            {5, 5, 8, 8, 10},
            {8, 8, 13, 13, 16},
            {12, 12, 18, 18, 24},
    };

    /** Animal tiers. Tier 4 (level 5) = rare: polar bear, panda, hoglin, snow fox. */
    public static final List<String> TIER1 = List.of("rabbit", "sheep", "goat", "fox", "horse", "donkey");
    public static final List<String> TIER2 = List.of("llama", "ocelot", "camel", "wolf", "deer");
    public static final List<String> TIER3 = List.of("bear", "bison", "big_cat");
    public static final List<String> TIER4 = List.of("polar_bear", "panda", "hoglin", "snow_fox");
    public static final List<List<String>> TIERS = List.of(TIER1, TIER2, TIER3, TIER4);

    public record Piece(String id, int level, int garment) {}

    public static int levelOfTier(int tier) { return tier + 1; }

    /** Every sellable garment at a villager level (the pool that level's random listings draw from). */
    public static List<Piece> piecesAt(int level) {
        List<Piece> out = new ArrayList<>();
        if (level < 2 || level > 5) return out;
        for (String animal : TIERS.get(level - 2))
            for (int g = 0; g < GARMENTS.length; g++) out.add(new Piece(animal + "_" + GARMENTS[g], level, g));
        return out;
    }

    public static int price(int[][] prices, Piece p) {
        return prices[p.level() - 2][p.garment()];
    }
}
