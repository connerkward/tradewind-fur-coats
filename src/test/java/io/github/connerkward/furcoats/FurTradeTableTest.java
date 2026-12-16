package io.github.connerkward.furcoats;

import static org.junit.jupiter.api.Assertions.*;

import java.io.IOException;
import java.nio.file.*;
import java.util.*;
import java.util.regex.*;
import org.junit.jupiter.api.Test;

class FurTradeTableTest {
    private static List<String> javaArray(String name) throws IOException {
        String src = Files.readString(Paths.get("src/main/java/io/github/connerkward/furcoats/FurCoatsMod.java"));
        Matcher m = Pattern.compile(name + " = \\{([^}]*)\\}").matcher(src);
        assertTrue(m.find(), name);
        List<String> out = new ArrayList<>();
        Matcher q = Pattern.compile("\"([a-z_]+)\"").matcher(m.group(1));
        while (q.find()) out.add(q.group(1));
        return out;
    }

    @Test void everyCoatAnimalSoldExactlyOnce() throws IOException {
        List<String> sold = new ArrayList<>();
        FurTradeTable.TIERS.forEach(sold::addAll);
        assertEquals(new TreeSet<>(javaArray("COATS")), new TreeSet<>(sold));
        assertEquals(sold.size(), new HashSet<>(sold).size());
    }

    @Test void garmentSuffixesMatchMod() throws IOException {
        // suffixes come from FurCoatsMod.GARMENTS.put(kind, "suffix")
        String src = Files.readString(Paths.get("src/main/java/io/github/connerkward/furcoats/FurCoatsMod.java"));
        Matcher m = Pattern.compile("GARMENTS\\.put\\(\"[a-z_]+\", \"([a-z_]+)\"\\)").matcher(src);
        Set<String> suffixes = new TreeSet<>();
        while (m.find()) suffixes.add(m.group(1));
        assertEquals(suffixes, new TreeSet<>(List.of(FurTradeTable.GARMENTS)));
    }

    @Test void everyPieceReachableAndNoRawPelts() throws IOException {
        Set<String> reach = new HashSet<>();
        for (int l = 2; l <= 5; l++) for (var p : FurTradeTable.piecesAt(l)) { reach.add(p.id()); assertFalse(p.id().endsWith("_pelt") && !p.id().endsWith("shoulder_pelt")); }
        assertEquals(18 * 5, reach.size());
        assertTrue(FurTradeTable.piecesAt(1).isEmpty() && FurTradeTable.piecesAt(6).isEmpty());
    }

    @Test void rareAnimalsAtTopTierAndDefaultsMatchLowlandsScale() {
        for (String a : List.of("polar_bear", "panda", "hoglin", "snow_fox")) assertTrue(FurTradeTable.TIER4.contains(a));
        int[][] d = FurTradeTable.DEFAULT_PRICES;
        int[][] low = LowlandsTradeTable.DEFAULT_PRICES; // helmet, chestplate, leggings, boots
        for (int t = 0; t < 4; t++) {
            assertEquals(low[t][0], d[t][0]); assertEquals(low[t][3], d[t][1]); assertEquals(low[t][2], d[t][2]);
            assertEquals(low[t][2], d[t][3]); assertEquals(low[t][1], d[t][4]);
            if (t > 0) for (int g = 0; g < 5; g++) assertTrue(d[t][g] > d[t - 1][g]);
        }
        assertArrayEquals(new int[]{12, 12, 18, 18, 24}, d[3]);
    }

    @Test void priceByLevelAndGarment() {
        int[][] c = {{1, 2, 3, 4, 5}, {6, 7, 8, 9, 10}, {11, 12, 13, 14, 15}, {16, 17, 18, 19, 20}};
        for (int l = 2; l <= 5; l++) for (var p : FurTradeTable.piecesAt(l)) assertEquals(c[l - 2][p.garment()], FurTradeTable.price(c, p));
    }

    @Test void noEmeraldInSource() throws IOException {
        for (String f : List.of("FurTradeTable", "FurTrades", "FurTradesConfig")) {
            String t = Files.readString(Paths.get("src/main/java/io/github/connerkward/furcoats/" + f + ".java")).toLowerCase()
                    .replace("\"fallbackitem\", \"minecraft:emerald\"", ""); // the explicit [money] fallback when tradewind_currency is absent is the one allowed use
            assertFalse(Pattern.compile("items\\.emerald|minecraft:emerald").matcher(t).find(), f);
        }
    }

    /** Compat modifiers: ids are plain ResourceLocations, never the pack's own vanilla tags; no hostile-boss ids, no Doggy Talents / Lowlands grizzly. */
    @Test void lootModifiersWellFormed() throws IOException {
        Path dir = Paths.get("src/main/resources/data/tradewind_fur_coats/loot_modifiers");
        Set<String> listed = new HashSet<>();
        Matcher gm = Pattern.compile("\"(tradewind_fur_coats:[a-z_]+)\"").matcher(Files.readString(Paths.get("src/main/resources/data/neoforge/loot_modifiers/global_loot_modifiers.json")));
        while (gm.find()) listed.add(gm.group(1));
        int files = 0;
        try (var s = Files.list(dir)) {
            for (Path f : (Iterable<Path>) s::iterator) {
                files++;
                String t = Files.readString(f);
                assertTrue(listed.contains("tradewind_fur_coats:" + f.getFileName().toString().replace(".json", "")), f.toString());
                assertTrue(t.contains("tradewind_fur_coats:pelt_drop"));
                assertFalse(t.contains("doggytalents") || t.contains("lowlands_clothing") || t.contains("clothing_of_the_lowlands"), f.toString());
                Matcher e = Pattern.compile("\"entities\"\\s*:\\s*\\[([^\\]]*)\\]").matcher(t);
                assertTrue(e.find(), f.toString());
                for (String id : e.group(1).split(",")) assertTrue(id.trim().matches("\"[a-z0-9_.-]+:[a-z0-9_./-]+\""), id);
            }
        }
        assertEquals(listed.size(), files);
    }
}
