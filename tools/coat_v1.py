"""The first-generation fur coat texture (furcoats 0.2.0, commit 1fca24b1), kept verbatim so the shipped closed coat
looks exactly like the coats Conner first approved ("fur coats look great", 2026-12-14). Do not restyle here: gen_garments
reuses it and only re-lays the leg panels into one coat tail (the two overlapping leg tubes z-fought)."""
import random
from PIL import Image
from gen_assets import A, Pal, mix, fur, band

def worn(name):
    disp, pt, pat, cold, heat, pelt = A[name]; pal = Pal(pt)
    rnd = random.Random(name)
    im = Image.new('RGBA', (64, 32), (0, 0, 0, 0))
    dk = mix(pal.trim, (0, 0, 0), .35)
    # body faces (8x12): front (20,20) back (32,20) right (16,20) left (28,20) top (20,16) bottom (28,16)
    faces = {'front': (20, 20, 8, 12), 'back': (32, 20, 8, 12), 'rs': (16, 20, 4, 12), 'ls': (28, 20, 4, 12),
             'top': (20, 16, 8, 4), 'bot': (28, 16, 8, 4)}
    for k, (x, y, a, b) in faces.items(): fur(im, x, y, a, b, pal, rnd, k)
    # arms 4x12: outer (40,20) front (44,20) inner (48,20) back (52,20); top (44,16) bottom (48,16)
    arms = [(40, 20), (44, 20), (48, 20), (52, 20)]
    for x, y in arms: fur(im, x, y, 4, 12, pal, rnd, 'arm')
    fur(im, 44, 16, 4, 4, pal, rnd, 'top'); fur(im, 48, 16, 4, 4, pal, rnd, 'bot')
    # legs 4x7 (0,16): right(0,20) front(4,20) left(8,20) back(12,20)
    for x in (0, 4, 8, 12): fur(im, x, 20, 4, 7, pal, rnd, 'leg')
    fur(im, 4, 16, 4, 4, pal, rnd, 'top'); fur(im, 8, 16, 4, 4, pal, rnd, 'bot')
    # collar: thick trim at the top of the torso, V-shaped on the front
    for fx in (20, 32, 16, 28):
        wd = 8 if fx in (20, 32) else 4
        band(im, fx, 20, wd, 0, 3, pal.trim, mix(pal.trim, pal.light, .5), rnd, jag=True)
    for i in range(3):  # V dip on front
        for dx in range(3 - i):
            im.putpixel((20 + 3 - dx, 23 + i - (2 - i) * 0 if False else 23 + i), pal.trim); im.putpixel((20 + 4 + dx, 23 + i), pal.trim)
    for x in range(20, 28): im.putpixel((x, 16 + 0), pal.trim)
    band(im, 20, 16, 8, 0, 4, pal.trim, mix(pal.trim, pal.light, .5), rnd)  # top (shoulder yoke)
    # front opening: lining strip down the centre with button toggles
    for y in range(23, 32):
        im.putpixel((23, y), dk); im.putpixel((24, y), dk)
    for y in range(23, 32): im.putpixel((22 if y % 3 else 25, y), mix(pal.base, (0, 0, 0), .2))
    for y in (25, 28, 31): im.putpixel((23, y), mix(pal.light, (255, 255, 255), .4)); im.putpixel((24, y), pal.acc)
    # belt hint (dark line) across the waist
    for fx, wd in ((20, 8), (32, 8), (16, 4), (28, 4)):
        for x in range(wd): im.putpixel((fx + x, 28), mix(pal.dark, (0, 0, 0), .25))
    # hem fringe: bottom 2 rows trim colour on body, legs
    for fx, wd in ((20, 8), (32, 8), (16, 4), (28, 4)):
        band(im, fx, 20, wd, 10, 12, pal.trim, mix(pal.trim, pal.dark, .4), rnd)
    for x in (0, 4, 8, 12): band(im, x, 20, 4, 5, 7, pal.trim, mix(pal.trim, pal.dark, .4), rnd)
    # sleeves: cuff rows
    for x, y in arms: band(im, x, 20, 4, 9, 12, pal.cuff, mix(pal.cuff, pal.light, .25), rnd)
    # shoulder seam line on the arms
    for x, y in arms:
        for dx in range(4): im.putpixel((x + dx, 23), mix(pal.dark, (0, 0, 0), .2))
    pattern(im, name, pat, pal, rnd)
    # keep top faces' alpha solid, outline pass: darken single outer edge of the front body for definition
    return im

def px(im, x, y, c):
    if 0 <= x < 64 and 0 <= y < 32: im.putpixel((x, y), c)

def pattern(im, name, pat, pal, rnd):
    body = [(20, 20, 8), (32, 20, 8), (16, 20, 4), (28, 20, 4)]
    arms = [40, 44, 48, 52]
    if pat == 'tip':  # white/pale socks: tip on sleeves and hem handled by trim; dark lower legs
        for x in (0, 4, 8, 12):
            for y in range(23, 27): px(im, x + rnd.randint(0, 3), y, pal.cuff)
        for x in arms:
            for y in range(26, 29):
                for dx in range(4): px(im, x + dx, y, pal.cuff if rnd.random() < .85 else pal.base)
        for y in range(24, 28):  # pale chest blaze beside the opening
            for dx in (2, 5): px(im, 20 + dx, y, mix(pal.trim, pal.light, .4))
    elif pat == 'tabby':
        for fx, y0, wd in [(20, 24, 8), (32, 24, 8), (16, 24, 4), (28, 24, 4)] + [(a, 24, 4) for a in arms]:
            for y in range(y0, y0 + 8, 2):
                for dx in range(wd):
                    if (dx + y) % 5 != 0 and not (fx == 20 and dx in (3, 4)): px(im, fx + dx, y, pal.acc)
        for dx in range(2, 6): px(im, 32 + dx, 21, pal.acc); px(im, 32 + dx, 22 , pal.acc)
    elif pat == 'spots':
        for _ in range(26):
            f = rnd.choice(body + [(a, 20, 4) for a in arms])
            x = f[0] + rnd.randint(0, f[2] - 2); y = rnd.randint(24, 30)
            if f[0] == 20 and x in (22, 23, 24, 25): continue
            c = pal.acc if rnd.random() < .6 else pal.cuff
            for dx in range(2): px(im, x + dx, y, c); px(im, x + dx, y + 1, c)
    elif pat == 'panda':
        for x in arms:  # black sleeves, whole arm
            for y in range(20, 32):
                for dx in range(4): px(im, x + dx, y, pal.trim if rnd.random() < .9 else pal.dark)
        for y in range(23, 27):  # black shoulder band across chest/back
            for fx in (20, 32, 16, 28):
                wd = 8 if fx in (20, 32) else 4
                for dx in range(wd):
                    if not (fx == 20 and dx in (3, 4)): px(im, fx + dx, y, pal.trim)
        for x in (0, 4, 8, 12):
            for y in range(20, 27): px(im, x + (0), y, pal.trim); px(im, x + 1, y, pal.trim); px(im, x + 2, y, pal.trim); px(im, x + 3, y, pal.trim)
    elif pat == 'curl':  # wool curls: pale rings with grey shading
        for fx, wd in [(20, 8), (32, 8), (16, 4), (28, 4)] + [(a, 4) for a in arms]:
            for y in range(23, 30, 3):
                for dx in range(0, wd, 3):
                    px(im, fx + dx, y, pal.acc); px(im, fx + dx + 1, y + 1, pal.acc)
                    px(im, fx + dx + 1, y, pal.light)
    elif pat == 'tassel':  # llama: coloured woven stripes at the hem and wrists, pom-pom dots
        for fx, wd in [(20, 8), (32, 8), (16, 4), (28, 4)]:
            for dx in range(wd):
                px(im, fx + dx, 26, pal.acc); px(im, fx + dx, 27, pal.trim if dx % 2 else pal.acc)
        for x in arms:
            for dx in range(4): px(im, x + dx, 25, pal.acc)
    elif pat == 'mane':  # dark mane down the back
        for y in range(20, 32):
            for dx in (3, 4): px(im, 32 + dx, y, pal.trim)
            if y % 2: px(im, 32 + 2, y, pal.trim); px(im, 32 + 5, y, pal.trim)
        for x in (0, 4, 8, 12):
            for y in range(23, 25): 
                for dx in range(4): px(im, x + dx, y, pal.cuff)
    elif pat == 'dorsal':  # dark stripe down the back, shoulder cross
        for y in range(20, 32):
            for dx in (3, 4): px(im, 32 + dx, y, pal.cuff)
        for dx in range(8): px(im, 32 + dx, 24, pal.cuff)
        for x in arms[1:3]:
            for y in range(24, 28):
                for dx in range(4): px(im, x + dx, y, pal.light if rnd.random() < .5 else pal.base)
    elif pat == 'hump':  # sand coat with woven darker stripes
        for fx, wd in [(20, 8), (32, 8), (16, 4), (28, 4)]:
            for dx in range(wd): px(im, fx + dx, 25, pal.trim); px(im, fx + dx, 26, pal.acc)
        for x in arms:
            for dx in range(4): px(im, x + dx, 24, pal.trim)
    elif pat == 'bristle':  # dark bristle crest on the shoulders and tusk-cream buttons
        for fx, wd in [(20, 8), (32, 8), (16, 4), (28, 4)]:
            for dx in range(wd):
                if dx % 2 == 0: px(im, fx + dx, 23, pal.trim); px(im, fx + dx, 24, pal.trim)
        for x in arms:
            for dx in (0, 2): px(im, x + dx, 27, pal.acc); px(im, x + dx, 28, pal.acc)
    # 'plain': nothing extra

# ---------- icons ----------
COAT = [  # 16x16 coat silhouette: 'c' collar, 'b' body, 's' sleeve, 'o' opening, 'h' hem/cuff
 "................",
 "....cc....cc....",
 "...cccc..cccc...",
 "..sccccooccccs..",
 ".ssbbbbooobbbss.",
 ".ssbbbbooobbbss.",
 ".ssbbbbooobbbss.",
 ".sbbbbbooobbbbs.",
 ".sbbbbbooobbbbs.",
 ".hbbbbbooobbbbh.",
 ".hbbbbbooobbbbh.",
 "..bbbbbooobbbb..",
 "..bbbbbooobbbb..",
 "..hhhhhooohhhh..",
 "................",
 "................"]
