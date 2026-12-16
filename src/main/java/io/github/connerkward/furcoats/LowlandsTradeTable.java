package io.github.connerkward.furcoats;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Which Clothing of the Lowlands (mod id lowlands_clothing) pieces the leatherworker sells, at which villager level and
 * tier. Pure Java (no Minecraft classes) so it is unit-tested. Kept outfits only (MM-D488): the 22 non-armour items and
 * the Axolotl Knight set are deliberately absent. Prices are integer currency units, read from config by slot and tier.
 */
public final class LowlandsTradeTable {
    private LowlandsTradeTable() {}

    public static final String NAMESPACE = "lowlands_clothing";
    public static final String[] SLOTS = {"helmet", "chestplate", "leggings", "boots"};
    /** Tier of a villager level (2..5 -> 1..4): 1 civilian, 2 trades and costume, 3 guard and soldier, 4 elite. */
    public static int tierOfLevel(int level) { return level - 1; }

    /** Default price in currency units [tier-1][slot index in SLOTS]. Scale: hoofwear shoe 4, farrier shoe 4, inn rest 3. */
    public static final int[][] DEFAULT_PRICES = {
            {3, 6, 5, 3},
            {5, 10, 8, 5},
            {8, 16, 13, 8},
            {12, 24, 18, 12},
    };

    public record Outfit(int level, String name, List<String> pieces) {}
    public record Piece(String id, int level, String slot) {}

    public static final List<Outfit> OUTFITS = List.of(
        outfit(2, "Bret", "bret_clothes_helmet", "bret_clothes_chestplate", "bret_clothes_leggings", "bret_clothes_boots"),
        outfit(2, "Penitent", "penitent_rags_helmet", "penitent_rags_chestplate", "penitent_rags_leggings", "penitent_rags_boots"),
        outfit(2, "Swamplandfolks", "swampland_folks_attires_helmet", "swampland_folks_attires_chestplate", "swampland_folks_attires_leggings"),
        outfit(2, "Mountainmen", "mountainmenclothes_helmet", "mountainmenclothes_chestplate", "mountainmenclothes_leggings", "mountainmenclothes_boots"),
        outfit(2, "Highlander", "highlandslongkilt_helmet", "highlandslongkilt_chestplate", "highlandslongkilt_boots"),
        outfit(2, "Ratcatcher", "ratcatcherrobes_helmet", "ratcatcherrobes_chestplate", "ratcatcherrobes_leggings", "ratcatcherrobes_boots"),
        outfit(3, "Gamekeeper", "gamekeeper_attires_helmet", "gamekeeper_attires_chestplate", "gamekeeper_attires_leggings", "gamekeeper_attires_boots"),
        outfit(3, "Furnace Master", "furnacemasteramor_helmet", "furnacemasteramor_chestplate", "furnacemasteramor_leggings", "furnacemasteramor_boots"),
        outfit(3, "Plague Doctor", "plague_doctor_suit_helmet", "plague_doctor_suit_chestplate", "plague_doctor_suit_leggings", "plague_doctor_suit_boots"),
        outfit(3, "Masquerade", "maskerade_armor_helmet", "maskerade_armor_chestplate", "maskerade_armor_leggings", "maskerade_armor_boots"),
        outfit(3, "Executioner Cowl", "executorarmor_helmet", "executorarmor_chestplate", "executorarmor_leggings", "executorarmor_boots"),
        outfit(3, "Snow Tiger", "snowtigerarmor_helmet", "snowtigerarmor_chestplate", "snowtigerarmor_leggings", "snowtigerarmor_boots"),
        outfit(4, "Gate Sentry", "gatesentry_armor_helmet", "gatesentry_armor_chestplate", "gatesentry_armor_leggings", "gatesentry_armor_boots"),
        outfit(4, "Guard's Captain", "guard_captain_armor_helmet", "guard_captain_armor_chestplate", "guard_captain_armor_leggings", "guard_captain_armor_boots"),
        outfit(4, "Mercenary Swordsman", "mercenary_swordman_helmet", "mercenary_swordman_chestplate", "mercenary_swordman_leggings", "mercenary_swordman_boots"),
        outfit(4, "Bret Corsair", "bret_corsair_armor_helmet", "bret_corsair_armor_chestplate", "bret_corsair_armor_leggings", "bret_corsair_armor_boots"),
        outfit(4, "Siege Armor", "siege_armor_helmet", "siege_armor_chestplate", "siege_armor_leggings", "siege_armor_boots"),
        outfit(4, "Wald Knight", "wald_knight_armor_helmet", "wald_knight_armor_chestplate", "wald_knight_armor_leggings", "wald_knight_armor_boots"),
        outfit(5, "Norsian Knight", "norsian_armor_helmet", "norsian_armor_chestplate", "norsian_armor_leggings", "norsian_armor_boots"),
        outfit(5, "Depth Scaphander", "depth_scaphander_helmet", "depth_scaphander_chestplate", "depth_scaphander_leggings", "depth_scaphander_boots"),
        outfit(5, "Winged Cavalery", "wingedcavaleryarmor_helmet", "wingedcavaleryarmor_chestplate", "wingedcavaleryarmor_leggings", "wingedcavaleryarmor_boots"),
        outfit(5, "Netherborn Pirate", "netherborn_pirate_helmet", "netherborn_pirate_chestplate", "netherborn_pirate_leggings", "netherborn_pirate_boots")
    );

    private static Outfit outfit(int level, String name, String... pieces) {
        return new Outfit(level, name, List.of(pieces));
    }

    public static String slotOf(String pieceId) {
        for (String s : SLOTS) if (pieceId.endsWith("_" + s)) return s;
        throw new IllegalArgumentException("no slot in " + pieceId);
    }

    /** Every sellable piece at a villager level (the pool the level's two random listings draw from). */
    public static List<Piece> piecesAt(int level) {
        List<Piece> out = new ArrayList<>();
        for (Outfit o : OUTFITS) if (o.level() == level) for (String p : o.pieces()) out.add(new Piece(p, level, slotOf(p)));
        return out;
    }

    public static Map<Integer, List<Piece>> byLevel() {
        Map<Integer, List<Piece>> m = new LinkedHashMap<>();
        for (int l = 2; l <= 5; l++) m.put(l, piecesAt(l));
        return m;
    }

    /** Price of a piece from a [tier-1][slot] table (config values or the defaults). */
    public static int price(int[][] prices, Piece p) {
        int slot = List.of(SLOTS).indexOf(p.slot());
        return prices[tierOfLevel(p.level()) - 1][slot];
    }
}
