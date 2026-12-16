#!/usr/bin/env python3
"""Generates every furcoats asset and data file (textures, models, lang, recipes, advancements, insulators, tags,
loot modifiers) from the table below. Run: python3 -I tools/gen_assets.py  (needs Pillow). Colours were sampled from
the vanilla 1.21.1 entity textures by hand; only our own drawn pixels are written, no Mojang texture is copied.
Keep ANIMALS in step with COATS/PELTS in FurCoatsMod.java."""
import json, os, random, sys
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'main', 'resources')
def H(h): return tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) + (255,)

# name: display, palette(base, light, dark, trim, cuff, accent), pattern, cold, heat, pelt?, tag entries for c:furs/<name>
A = {
 'goat':      ('Goat',       ('e4dccc','f6f2ea','b8aa94','8a7a66','6e5a48','5a4636'), 'plain',  12, 0, False),
 'fox':       ('Fox',        ('d4661c','e8841e','a84418','f2ece4','3a2418','f2ece4'), 'tip',    10, 0, True),
 'snow_fox':  ('Snow Fox',   ('eef2ee','fafaf2','b4cabe','9fb8b4','4a5658','9fb8b4'), 'tip',    16, 0, True),
 'ocelot':    ('Ocelot',     ('f0cc6c','f8dc88','d49a48','f4e8b4','7a5428','4a3018'), 'spots',  3, 4, True),
 'rabbit':    ('Rabbit',     ('8c7458','a48c6c','645038','e8e0d4','4a3c2c','3c3024'), 'plain',   8, 0, False),
 'polar_bear':('Polar Bear', ('f0f0ea','fcfcf8','d0d0c6','c4c0b0','8a867a','1c2420'), 'plain',  16, 0, True),
 'panda':     ('Panda',      ('e6e6e0','f8f8f4','a8a8a4','141414','141414','141414'), 'panda',  10, 0, True),
 'sheep':     ('Sheep',      ('f2f2f0','fcfcfc','cfcfd2','b8aca0','8c7e70','9a9aa2'), 'curl',   10, 0, False),
 'llama':     ('Llama',      ('eed8a4','f8ecc4','d4b478','7a4c1c','7a4c1c','a8702c'), 'tassel', 10, 0, True),
 'horse':     ('Horse',      ('84401a','a05424','5c2810','1e1008','e8dcc8','1e1008'), 'mane',    8, 0, True),
 'donkey':    ('Donkey',     ('7c6654','94806c','584838','e4dcd0','3c3028','3c3028'), 'dorsal',  8, 0, True),
 'camel':     ('Camel',      ('d09a38','e8b458','b07a20','8c5a18','8c5a18','e8c070'), 'hump',    4, 8, True),
 'bear':      ('Bear',       ('6d4834','825d3e','58352a','9d653f','35271c','35271c'), 'plain',  14, 0, True),
 'wolf':      ('Wolf',       ('b4b0a8','d0ccc4','807c76','e0dcd4','4a4640','4a4640'), 'tip',    12, 0, True),
 'deer':      ('Deer',       ('86653f','a07c4c','5e4228','e8dcc0','5e4228','3c2a18'), 'dorsal', 10, 0, True),
 'bison':     ('Bison',      ('3b2e28','5a4a3a','1d1514','77634c','1d1514','5a4a3a'), 'mane',   16, 0, True),
 'big_cat':   ('Big Cat',    ('d27833','e1a766','8a4a1c','e8dcc0','2a1c10','1d2020'), 'tabby',   6, 3, True),
 'hoglin':    ('Hoglin',     ('a86454','c88062','80443a','3c2420','3c2420','ecdcc0'), 'bristle', 8, 0, False),
}
# tag contents for c:furs/<animal> where we do not drop our own pelt (goat tag is Cold Sweat's, not shipped)
TAGS = {'rabbit': ['minecraft:rabbit_hide'], 'sheep': ['#minecraft:wool'],
        'hoglin': [{'id': 'cold_sweat:hoglin_hide', 'required': False}]}
ENTITIES = {'fox': ['minecraft:fox'], 'snow_fox': ['minecraft:fox'], 'ocelot': ['minecraft:ocelot'],
            'polar_bear': ['minecraft:polar_bear'], 'panda': ['minecraft:panda'], 'llama': ['minecraft:llama', 'minecraft:trader_llama'],
            'horse': ['minecraft:horse'], 'donkey': ['minecraft:donkey', 'minecraft:mule'], 'camel': ['minecraft:camel']}
ENTITIES.update({'bear': ['alexsmobs:grizzly_bear', 'naturalist:bear', 'naturalist:black_bear'],
                 'wolf': ['minecraft:wolf'],
                 'deer': ['naturalist:deer', 'alexsmobs:moose', 'alexsmobs:gazelle'],
                 'bison': ['alexsmobs:bison', 'alexsmobs:tusklin', 'naturalist:mammoth'],
                 'big_cat': ['alexsmobs:tiger', 'naturalist:tiger', 'naturalist:lion']})
# Optional compat (0.5.0): modded animals for pelts that already existed. Ids of mods that are not installed never match.
# Written as a second modifier <pelt>_mods.json so the vanilla modifier (and its fox variant rule) is untouched.
MOD_ENTITIES = {
    'fox': ['alexsmobs:raccoon', 'alexsmobs:maned_wolf', 'crittersandcompanions:red_panda'],
    'ocelot': ['alexsmobs:snow_leopard'],
    'horse': ['naturalist:zebra'] + ['icys-better-horses:' + b for b in (
        'american_paint_horse', 'andalusian_horse', 'appaloosa_horse', 'arabian_horse', 'belgian_horse', 'clydesdale_horse',
        'friesian_horse', 'haflinger_horse', 'icelandic_horse', 'morgan_horse', 'mustang_horse', 'percheron_horse',
        'quarter_horse', 'shire_horse', 'thoroughbred_horse')],
}
VARIANT = {'fox': 'red', 'snow_fox': 'snow'}

def w(path, data):
    p = os.path.join(ROOT, path); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w') as f: f.write(data if isinstance(data, str) else json.dumps(data, indent=2) + '\n')

class Pal:
    def __init__(s, t): s.base, s.light, s.dark, s.trim, s.cuff, s.acc = [H(x) for x in t]
def mix(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)

def fur(im, x0, y0, wd, ht, pal, rnd, kind):
    """Fill a face with fur noise (short vertical strokes)."""
    for x in range(wd):
        for y in range(ht):
            r = rnd.random()
            c = pal.base
            if r < 0.22: c = pal.light
            elif r > 0.80: c = pal.dark
            # vertical streaks
            if y > 0 and rnd.random() < 0.45 and im.getpixel((x0+x, y0+y-1)) != (0, 0, 0, 0):
                c = im.getpixel((x0+x, y0+y-1))
            im.putpixel((x0+x, y0+y), c)

def band(im, x0, y0, wd, y_from, y_to, col, col2, rnd, jag=False):
    for y in range(y_from, y_to):
        for x in range(wd):
            c = col if rnd.random() < 0.7 else col2
            im.putpixel((x0+x, y0+y), c)
    if jag:  # ragged hem fringe row
        y = y_to
        for x in range(wd):
            if rnd.random() < 0.55: im.putpixel((x0+x, y0+y), col)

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
    # hem fringe only at the knee (bottom of the leg panels): no belt or waist hem, so the coat reads as one
    # garment to the knee instead of a jacket over a skirt (Conner 2026-12-14)
    for x in (0, 4, 8, 12): band(im, x, 20, 4, 5, 7, pal.trim, mix(pal.trim, pal.dark, .4), rnd)
    # sleeves: cuff rows
    for x, y in arms: band(im, x, 20, 4, 9, 12, pal.cuff, mix(pal.cuff, pal.light, .25), rnd)
    # shoulder seam line on the arms
    for x, y in arms:
        for dx in range(4): im.putpixel((x + dx, 23), mix(pal.dark, (0, 0, 0), .2))
    pattern(im, name, pat, pal, rnd)
    coat_tail(im, pal, rnd)
    open_front(im, pal)
    return im

def coat_tail(im, pal, rnd):
    """Coat tail box 8x7x4 at UV (0,0) (head area, unused by this layer): faces -x (0,4) front (4,4) +x (12,4)
    back (16,4), each 7 tall; top (4,0) bottom (12,0). Same fur as the torso, knee hem at the bottom."""
    for x, y, wd, ht in ((0, 4, 4, 7), (4, 4, 8, 7), (12, 4, 4, 7), (16, 4, 8, 7), (4, 0, 8, 4), (12, 0, 8, 4)):
        fur(im, x, y, wd, ht, pal, rnd, 'front')
    for x, wd in ((0, 4), (4, 8), (12, 4), (16, 8)):
        band(im, x, 4, wd, 5, 7, pal.trim, mix(pal.trim, pal.dark, .4), rnd)

def open_front(im, pal):
    """Narrow open front + cross straps (Conner 2026-12-14: armour shows down the centre, smaller slit, cross straps,
    one cohesive coat). Slit: 2 px down the torso front and 1 px on each leg panel's inner edge (2 px total), with a
    shadowed fur edge rather than a bright lapel. Small toggle straps in the coat's own colours bridge the slit."""
    clear = (0, 0, 0, 0)
    shade = lambda c: mix(c, (0, 0, 0), .28)
    for y in range(22, 32):                       # torso front x 20..27; collar rows 20-21 stay closed
        im.putpixel((23, y), clear); im.putpixel((24, y), clear)
        for x in (22, 25): im.putpixel((x, y), shade(im.getpixel((x, y))))
    for y in range(4, 9):                         # coat tail front (x 4..11): slit continues, stops at the hem
        im.putpixel((7, y), clear); im.putpixel((8, y), clear)
        for x in (6, 9): im.putpixel((x, y), shade(im.getpixel((x, y))))
    # toggle fastenings across the slit (Conner 2026-12-14: small, coat-themed, not big leather straps): short
    # straps in the coat's own dark shade bridging the opening, each with a light toggle bead in the middle
    strap = mix(pal.dark, (0, 0, 0), .2)
    bead = mix(pal.light, (255, 255, 255), .35)
    for y in (24, 27, 30):                        # torso front
        for x in (22, 23, 24, 25): im.putpixel((x, y), strap)
        im.putpixel((23, y), bead)
    for x in (6, 7, 8, 9): im.putpixel((x, 6), strap)   # one on the coat tail
    im.putpixel((7, 6), bead)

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
def icon_coat(name):
    disp, pt, pat, *_ = A[name]; pal = Pal(pt); rnd = random.Random(name + 'i')
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    for y, row in enumerate(COAT):
        for x, ch in enumerate(row):
            if ch == '.': continue
            c = {'c': pal.trim, 'b': pal.base, 's': pal.base, 'o': mix(pal.dark, (0, 0, 0), .3), 'h': pal.trim}[ch]
            if ch in 'bs': c = pal.light if rnd.random() < .2 else (pal.dark if rnd.random() < .2 else pal.base)
            if ch == 's' and y >= 6 or ch == 'h' and x in (1, 14): c = pal.cuff
            if ch == 'o' and x == 8: c = mix(pal.light, (255, 255, 255), .3) if y % 3 == 0 else c
            im.putpixel((x, y), c)
    # pattern hints
    def dot(x, y, c):
        if im.getpixel((x, y))[3]: im.putpixel((x, y), c)
    if pat in ('spots',):
        for x, y in [(3, 5), (5, 8), (10, 6), (12, 9), (4, 11), (11, 11)]: dot(x, y, pal.acc)
    if pat == 'tabby':
        for y in (6, 8, 10): 
            for x in (3, 4, 10, 11, 12): dot(x, y, pal.acc)
    if pat == 'panda':
        for y in range(4, 11):
            for x in (1, 2, 13, 14): dot(x, y, pal.trim)
        for y in (5, 6, 7):
            for x in (3, 4, 5, 6, 10, 11, 12): dot(x, y, pal.trim)
    if pat == 'curl':
        for x, y in [(3, 5), (5, 7), (11, 5), (12, 8), (4, 10), (10, 10)]: dot(x, y, pal.acc)
    if pat == 'tassel':
        for x in range(2, 14): dot(x, 11, pal.acc)
    if pat in ('mane', 'dorsal'):
        for y in range(3, 12): dot(8, y, pal.trim if False else mix(pal.trim, (0,0,0), .3)) if False else None
    if pat == 'hump':
        for x in range(2, 14): dot(x, 11, pal.acc)
    if pat == 'bristle':
        for x in (3, 5, 11, 13): dot(x, 4, pal.trim)
    if pat == 'tip':
        for x in range(1, 3): dot(x, 8, pal.cuff)
    outline(im)
    return im

def outline(im):
    w_, h_ = im.size; src = im.copy()
    for x in range(w_):
        for y in range(h_):
            if src.getpixel((x, y))[3] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w_ and 0 <= ny < h_ and src.getpixel((nx, ny))[3]:
                        im.putpixel((x, y), (30, 22, 18, 255)); break
    # darken is from outline of the silhouette only

PELT = [
 "................",
 "..bb........bb..",
 ".bbbb.bbbb.bbbb.",
 ".bbbbbbbbbbbbbb.",
 "..bbbbbbbbbbbb..",
 "...bbbbbbbbbb...",
 "..bbbbbbbbbbbb..",
 "..bbbbbbbbbbbb..",
 "..bbbbbbbbbbbb..",
 "...bbbbbbbbbb...",
 "..bbbbbbbbbbbb..",
 ".bbbb.bbbb.bbb..",
 ".bbb...bb...bb..",
 "..b.........b...",
 "................",
 "................"]
def icon_pelt(name):
    disp, pt, pat, *_ = A[name]; pal = Pal(pt); rnd = random.Random(name + 'p')
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    for y, row in enumerate(PELT):
        for x, ch in enumerate(row):
            if ch == '.': continue
            r = rnd.random()
            c = pal.light if r < .2 else (pal.dark if r > .78 else pal.base)
            if x in (0, 1, 14, 15) or y >= 11: c = pal.dark if r > .3 else pal.base
            im.putpixel((x, y), c)
    for x in range(3, 13):  # darker spine
        if im.getpixel((x, 7))[3] and pat in ('dorsal', 'mane', 'tabby', 'hump'): im.putpixel((x, 7), pal.acc)
    if pat in ('spots', 'tabby'):
        for x, y in [(4, 4), (9, 5), (6, 8), (11, 9), (5, 10)]: im.putpixel((x, y), pal.acc)
    if pat == 'panda':
        for x, y in [(3, 2), (11, 2), (2, 11), (3, 11), (11, 11), (12, 11), (2, 12), (13, 12)]: im.putpixel((x, y), pal.trim)
    if pat == 'tip':
        for x, y in [(1, 12), (2, 12), (3, 12), (7, 12), (8, 12), (12, 12), (12, 13), (5, 2), (11, 2)]: im.putpixel((x, y), pal.cuff)
    outline(im)
    return im

def front_view(im):
    """Flat composite of the worn texture (front faces) for the contact sheet."""
    v = Image.new('RGBA', (16, 19), (0, 0, 0, 0))
    v.paste(im.crop((44, 20, 48, 32)), (0, 0)); v.paste(im.crop((20, 20, 28, 32)), (4, 0)); v.paste(im.crop((44, 20, 48, 32)).transpose(Image.FLIP_LEFT_RIGHT), (12, 0))
    v.paste(im.crop((4, 20, 8, 27)), (4, 12)); v.paste(im.crop((4, 20, 8, 27)), (8, 12))
    return v

def pelts_and_tags():
    """Pelt items, c:furs tags and loot modifiers (garments themselves come from gen_garments.py). Returns pelt lang."""
    lang = {}; glms = []
    for n in A:
        disp, pt, pat, cold, heat, pelt = A[n]
        if pelt:
            pid = f'{n}_pelt'; lang[f'item.furcoats.{pid}'] = f'{disp} Pelt'
            p = os.path.join(ROOT, f'assets/tradewind_fur_coats/textures/item/{pid}.png'); os.makedirs(os.path.dirname(p), exist_ok=True); icon_pelt(n).save(p)
            w(f'assets/tradewind_fur_coats/models/item/{pid}.json', {'parent': 'minecraft:item/generated', 'textures': {'layer0': f'tradewind_fur_coats:item/{pid}'}})
            w(f'data/c/tags/item/furs/{n}.json', {'replace': False, 'values': [f'furcoats:{pid}']})
            g = {'type': 'tradewind_fur_coats:pelt_drop', 'conditions': [], 'entities': ENTITIES[n], 'pelt': f'furcoats:{pid}'}
            if n in VARIANT: g['variant'] = VARIANT[n]
            w(f'data/tradewind_fur_coats/loot_modifiers/{pid}.json', g); glms.append(f'furcoats:{pid}')
            if n in MOD_ENTITIES:
                w(f'data/tradewind_fur_coats/loot_modifiers/{pid}_mods.json', {'type': 'tradewind_fur_coats:pelt_drop', 'conditions': [],
                    'entities': MOD_ENTITIES[n], 'pelt': f'furcoats:{pid}'}); glms.append(f'furcoats:{pid}_mods')
        elif n in TAGS:
            w(f'data/c/tags/item/furs/{n}.json', {'replace': False, 'values': TAGS[n]})
    w('data/neoforge/loot_modifiers/global_loot_modifiers.json', {'replace': False, 'entries': glms})
    return lang

def main():
    print('Garments, lang and slot tags are written by tools/gen_garments.py --mod (it calls pelts_and_tags()).')

def sheet(tex, out):
    from PIL import ImageDraw
    names = list(A); cols = 5; cw, ch = 280, 330
    rows = (len(names) + cols - 1) // cols
    S = Image.new('RGBA', (cols * cw, rows * ch), (46, 46, 52, 255)); d = ImageDraw.Draw(S)
    for i, n in enumerate(names):
        x0, y0 = (i % cols) * cw, (i // cols) * ch
        d.text((x0 + 8, y0 + 6), f'{A[n][0]}  cold {A[n][3]} heat {A[n][4]}', fill=(255, 255, 255, 255))
        icon = icon_coat(n).resize((96, 96), Image.NEAREST); S.paste(icon, (x0 + 8, y0 + 22), icon)
        if A[n][5]:
            pl = icon_pelt(n).resize((96, 96), Image.NEAREST); S.paste(pl, (x0 + 120, y0 + 22), pl)
        fv = front_view(tex[n]).resize((96, 114), Image.NEAREST); S.paste(fv, (x0 + 190, y0 + 22 ), fv) if False else None
        fv = front_view(tex[n]).resize((128, 152), Image.NEAREST); S.paste(fv, (x0 + 140, y0 + 126), fv)
        wt = tex[n].resize((128, 64), Image.NEAREST); S.paste(wt, (x0 + 8, y0 + 126), wt)
        back = tex[n].crop((32, 20, 40, 32)).resize((64, 96), Image.NEAREST); S.paste(back, (x0 + 8, y0 + 200), back)
    S.convert('RGB').save(out)

if __name__ == '__main__': main()
