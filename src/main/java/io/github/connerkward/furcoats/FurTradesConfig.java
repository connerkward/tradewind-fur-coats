package io.github.connerkward.furcoats;

import net.neoforged.neoforge.common.ModConfigSpec;

/** config/furcoats-trades.toml: prices are integer currency units (tradewind-currency), by tier and garment. */
public final class FurTradesConfig {
    public static final ModConfigSpec SPEC;
    public static final ModConfigSpec.ConfigValue<String> MONEY_ITEM;
    public static final ModConfigSpec.IntValue MONEY_ITEMS_PER_UNIT;
    public static final ModConfigSpec.BooleanValue ENABLED;
    public static final ModConfigSpec.ConfigValue<String> PROFESSION;
    public static final ModConfigSpec.IntValue MAX_USES;
    public static final ModConfigSpec.IntValue OFFERS_PER_LEVEL;
    private static final ModConfigSpec.IntValue[][] PRICE = new ModConfigSpec.IntValue[4][FurTradeTable.GARMENTS.length];
    private static final String[] TIER_NAMES = {"tier1_common_level2", "tier2_level3", "tier3_big_game_level4", "tier4_rare_level5"};

    static {
        ModConfigSpec.Builder b = new ModConfigSpec.Builder();
        ENABLED = b.comment("Sell finished fur garments (never raw pelts).").define("enabled", true);
        PROFESSION = b.comment("Villager profession that sells them.").define("profession", "minecraft:leatherworker");
        MAX_USES = b.comment("Trades before restock.").defineInRange("maxUses", 4, 1, 64);
        OFFERS_PER_LEVEL = b.comment("Random garment listings per villager level 2-5.").defineInRange("offersPerLevel", 2, 0, 8);
        b.push("prices").comment("Integer currency units per garment, by tier (animal rarity) and garment.");
        for (int t = 0; t < 4; t++) {
            b.push(TIER_NAMES[t]);
            for (int g = 0; g < FurTradeTable.GARMENTS.length; g++)
                PRICE[t][g] = b.defineInRange(FurTradeTable.GARMENTS[g], FurTradeTable.DEFAULT_PRICES[t][g], 1, 100_000);
            b.pop();
        }
        b.pop();
        b.push("money");
        MONEY_ITEM = b.comment("Fallback money, used ONLY when the Tradewind Currency mod is not installed (with it, its currency.json decides).")
                .define("fallbackItem", "minecraft:emerald");
        MONEY_ITEMS_PER_UNIT = b.comment("Fallback money: items that make up 1 price unit. Default 1.")
                .defineInRange("fallbackItemsPerUnit", 1, 1, 64);
        b.pop();
        SPEC = b.build();
    }

    public static int[][] prices() {
        int[][] p = new int[4][FurTradeTable.GARMENTS.length];
        for (int t = 0; t < 4; t++) for (int g = 0; g < p[t].length; g++) p[t][g] = PRICE[t][g].get();
        return p;
    }

    private FurTradesConfig() {}
}
