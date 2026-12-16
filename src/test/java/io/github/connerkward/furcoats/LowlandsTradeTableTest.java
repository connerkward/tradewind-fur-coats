package io.github.connerkward.furcoats;

import static org.junit.jupiter.api.Assertions.*;

import java.io.IOException;
import java.nio.file.*;
import java.util.*;
import java.util.regex.*;
import org.junit.jupiter.api.Test;

class LowlandsTradeTableTest {
    static final Set<String> BANNED_PREFIX = Set.of("axolotl_armor_");

    @Test void twentyTwoOutfitsOnlyKeptIds() throws IOException {
        assertEquals(22, LowlandsTradeTable.OUTFITS.size());
        Set<String> names = new HashSet<>();
        for (var o : LowlandsTradeTable.OUTFITS) {
            assertTrue(names.add(o.name()));
            assertTrue(o.level() >= 2 && o.level() <= 5);
            for (String p : o.pieces()) {
                for (String b : BANNED_PREFIX) assertFalse(p.startsWith(b), p);
                assertTrue(p.matches(".+_(helmet|chestplate|leggings|boots)"), p);
            }
        }
        assertFalse(names.contains("Axolotl Knight"));
        // cut non-armour items must never appear
        for (String cut : List.of("axolotliron", "blacksmith_hammer", "cloth_fabric", "furpelt", "needle_and_string", "treatedleather", "grizzly"))
            for (var o : LowlandsTradeTable.OUTFITS) for (String p : o.pieces()) assertFalse(p.contains(cut), p);
    }

    @Test void everyKeptOutfitReachable() {
        Set<String> reachable = new HashSet<>();
        for (var e : LowlandsTradeTable.byLevel().entrySet())
            for (var p : e.getValue()) reachable.add(p.id());
        Set<String> all = new HashSet<>();
        for (var o : LowlandsTradeTable.OUTFITS) all.addAll(o.pieces());
        assertEquals(all, reachable);
        assertEquals(22, LowlandsTradeTable.OUTFITS.stream().map(o -> o.name()).distinct().count());
    }

    @Test void pricesFromConfigTableBySlotAndTier() {
        int[][] custom = {{1, 2, 3, 4}, {5, 6, 7, 8}, {9, 10, 11, 12}, {13, 14, 15, 16}};
        for (int lvl = 2; lvl <= 5; lvl++)
            for (var p : LowlandsTradeTable.piecesAt(lvl)) {
                int slot = List.of(LowlandsTradeTable.SLOTS).indexOf(p.slot());
                assertEquals(custom[lvl - 2][slot], LowlandsTradeTable.price(custom, p));
            }
    }

    @Test void defaultsSaneAndChestDearest() {
        int[][] d = LowlandsTradeTable.DEFAULT_PRICES;
        for (int t = 0; t < 4; t++) {
            assertTrue(d[t][1] > d[t][2] && d[t][2] > d[t][0] && d[t][0] >= d[t][3]);
            if (t > 0) for (int s = 0; s < 4; s++) assertTrue(d[t][s] > d[t - 1][s]);
        }
    }

    /** The source must not hardcode emeralds. */
    @Test void noEmeraldInSource() throws IOException {
        Path dir = Paths.get("src/main/java/io/github/connerkward/furcoats");
        try (var s = Files.list(dir)) {
            for (Path f : (Iterable<Path>) s.filter(x -> x.getFileName().toString().startsWith("Lowlands"))::iterator) {
                String t = Files.readString(f).toLowerCase();
                assertFalse(Pattern.compile("items\\.emerald|minecraft:emerald").matcher(t).find(), f.toString());
            }
        }
    }
}
