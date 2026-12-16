package io.github.connerkward.furcoats;

import net.neoforged.neoforge.common.ModConfigSpec;

/** config/furcoats-lowlands-trades.toml: prices are integer currency units (tradewind-currency), by tier and slot. */
public final class LowlandsTradesConfig {
    public static final ModConfigSpec SPEC;
    public static final ModConfigSpec.BooleanValue ENABLED;
    public static final ModConfigSpec.ConfigValue<String> PROFESSION;
    public static final ModConfigSpec.IntValue MAX_USES;
    private static final ModConfigSpec.IntValue[][] PRICE = new ModConfigSpec.IntValue[4][4];
    private static final String[] TIER_NAMES = {"tier1_civilian_level2", "tier2_trades_and_costume_level3",
            "tier3_guard_and_soldier_level4", "tier4_elite_level5"};

    static {
        ModConfigSpec.Builder b = new ModConfigSpec.Builder();
        ENABLED = b.comment("Sell Clothing of the Lowlands outfits (only if lowlands_clothing is installed).")
                .define("enabled", true);
        PROFESSION = b.comment("Villager profession that sells them.").define("profession", "minecraft:leatherworker");
        MAX_USES = b.comment("Trades before restock.").defineInRange("maxUses", 4, 1, 64);
        b.push("prices").comment("Integer currency units per piece, by tier and slot.");
        for (int t = 0; t < 4; t++) {
            b.push(TIER_NAMES[t]);
            for (int s = 0; s < 4; s++)
                PRICE[t][s] = b.defineInRange(LowlandsTradeTable.SLOTS[s], LowlandsTradeTable.DEFAULT_PRICES[t][s], 1, 100_000);
            b.pop();
        }
        b.pop();
        SPEC = b.build();
    }

    public static int[][] prices() {
        int[][] p = new int[4][4];
        for (int t = 0; t < 4; t++) for (int s = 0; s < 4; s++) p[t][s] = PRICE[t][s].get();
        return p;
    }

    private LowlandsTradesConfig() {}
}
