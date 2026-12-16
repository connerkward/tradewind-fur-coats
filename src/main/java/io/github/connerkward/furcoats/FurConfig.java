package io.github.connerkward.furcoats;

import net.neoforged.neoforge.common.ModConfigSpec;

/** Pelt drop tuning (config/tradewind_fur_coats-common.toml). */
public final class FurConfig {
    public static final ModConfigSpec SPEC;
    public static final ModConfigSpec.BooleanValue PELTS_ENABLED;
    public static final ModConfigSpec.DoubleValue PELT_CHANCE;
    public static final ModConfigSpec.DoubleValue LOOTING_BONUS;

    static {
        ModConfigSpec.Builder b = new ModConfigSpec.Builder();
        PELTS_ENABLED = b.comment("Adult furred animals drop their pelt when killed. Babies never do.")
                .define("pelts_enabled", true);
        PELT_CHANCE = b.comment("Chance of a pelt per adult kill with no Looting.")
                .defineInRange("pelt_chance", 0.5, 0.0, 1.0);
        LOOTING_BONUS = b.comment("Extra chance per Looting level.")
                .defineInRange("looting_bonus_per_level", 0.1, 0.0, 1.0);
        SPEC = b.build();
    }

    private FurConfig() {}
}
