package io.github.connerkward.furcoats;

import static org.junit.jupiter.api.Assertions.*;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonParser;
import java.io.InputStreamReader;
import org.junit.jupiter.api.Test;

class UnderPeltTest {
    @Test
    void nothingOfACoatOrVestStandsAboveThePelt() throws Exception {
        try (var in = new InputStreamReader(UnderPeltTest.class.getResourceAsStream("/assets/tradewind_fur_coats/garments.json"))) {
            var all = JsonParser.parseReader(in).getAsJsonObject();
            float pelt = all.getAsJsonArray("shoulder_pelt").get(0).getAsJsonArray().get(6).getAsFloat();
            for (String kind : new String[] {"closed_coat", "greatcoat", "vest"}) for (JsonElement el : all.getAsJsonArray(kind)) {
                JsonArray b = el.getAsJsonArray();
                boolean sleeve = Math.abs(b.get(8).getAsFloat()) > 1;
                float h = b.get(1).getAsFloat(), y = b.get(6).getAsFloat() + b.get(9).getAsFloat();
                float inf = b.get(12).isJsonArray() ? b.get(12).getAsJsonArray().get(1).getAsFloat() : b.get(12).getAsFloat();
                int cut = UnderPelt.cut(sleeve, y, h, inf);
                if (cut < 0) continue;
                assertTrue(cut < h, kind + " box vanishes: " + b);
                assertTrue(y + cut - inf > pelt, kind + " pokes out: " + b);
                if (sleeve && cut > 0) assertTrue(y + cut - inf <= 3.5F, kind + " leaves a bare gap under the pelt: " + b);
            }
        }
    }

    @Test
    void collarsGoAndHemsStay() {
        assertEquals(-1, UnderPelt.cut(false, -1, 1, 0.3F));
        assertEquals(-1, UnderPelt.cut(false, -1.5F, 1, 0.3F));
        assertEquals(0, UnderPelt.cut(false, 15, 1, 0.3F));
        assertEquals(2, UnderPelt.cut(false, 0, 14, 1.75F));
    }
}
