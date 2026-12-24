package io.github.connerkward.furcoats;

/**
 * How a coat or vest box is drawn under a shoulder pelt or pelt cloak (MM-264). The pelt's top lies 0.5 px above the shoulders and it is
 * 19 px wide with a 20 px fur ring from 2.5 to 3.5 px down, so a body box is cut to start just under the pelt's top and a sleeve to start
 * behind the ring. The texture offset moves with the cut, so what stays visible looks the same. Heights are px down from the shoulders.
 */
final class UnderPelt {
    static final float BODY_TOP = -0.4F, SLEEVE_TOP = 2.5F, COLLAR_BOTTOM = 0.5F;

    private UnderPelt() {}

    /** Rows to cut from the top of a box, 0 = leave it, -1 = leave the box out (a collar roll). {@code y} counts from the shoulders. */
    static int cut(boolean sleeve, float y, float height, float inflate) {
        if (y + height + inflate <= COLLAR_BOTTOM) return -1;
        float want = sleeve ? SLEEVE_TOP : BODY_TOP;
        return Math.max(0, (int) Math.ceil(want - (y - inflate) - 1e-4));
    }
}
