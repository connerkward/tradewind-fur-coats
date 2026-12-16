#!/usr/bin/env python3
"""Garment redesign (MM-121, Conner 2026-12-14): "complete redesign ... some of the armor should show through, but the
coat should still feel like it makes sense"; "game of thrones style shoulder pelts"; depth "however other mc clothing
sets gain some depth ... restrained, only to fur parts like especially the mantle"; and a shaded-fur texture variant to
compare (Conner kept the original brush; the shaded one was dropped).

Draws one 64x64 texture per garment per animal per brush, on a box layout (GEOMETRY). Depth comes from geometry:
stepped fur rings on the mantle, shoulder tufts, and fur rolls (collar, cuffs, hem) on the coat and vest. Garments are
open tubes (neck hole on top, nothing underneath). Brush: the original gen_assets fur brush.
Output: tools/coat-viewer/designs/<garment>/<animal>.png + geometry.json. The mod is unchanged until a design
is picked.

Box UV (Minecraft, pixel units, box w x h x d at texOffs u,v): top (u+d, v, w, d), bottom (u+d+w, v, w, d),
-x side (u, v+d, d, h), front/-z (u+d, v+d, w, h), +x side (u+d+w, v+d, d, h), back/+z (u+2d+w, v+d, w, h).
"""
import json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import gen_assets
from gen_assets import A, Pal, mix, fur, COAT, icon_coat, outline
import coat_v1

CLEAR = (0, 0, 0, 0)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', 'tools', 'coat-viewer', 'designs')

# [w,h,d, u,v, boxX,boxY,boxZ, pivotX,pivotY,pivotZ, mirror, inflation or [x,y,z] (CubeDeformation per axis:
# fur rolls stand proud sideways but stay thin, since a scalar inflation also grows the height)]; model space, y down, body origin at the neck.
# Inflations/offsets are spaced so no face is coplanar with the head (8 deep), armour (1.0) or another part.
def _mantle(cape_h):
    # Sits low on the shoulders so the face stays clear (top 0.5 px above the jaw), one slim step, no tufts.
    return [[19, 3, 9, 0, 0, -9.5, -0.5, -4.5, 0, 0, 0, False, 0],      # pelt over the shoulders (wider than armoured arms)
            [20, 1, 10, 0, 34, -10, 2.5, -5, 0, 0, 0, False, 0],        # one thin step below it
            [10, cape_h, 1, 0, 13, -5, 3, 5.6, 0, 0, 0, False, 0]]      # cape
GEOMETRY = {
    'greatcoat': [[8, 19, 4, 0, 0, -4, 0, -2, 0, 0, 0, False, 2.25],          # one long body box, neck to knee
                  [4, 12, 4, 24, 0, -3, -2, -2, -5, 2, 0, False, 2.1],        # sleeves sit inside the body shell
                  [4, 12, 4, 24, 0, -1, -2, -2, 5, 2, 0, True, 2.1],
                  [8, 1, 4, 0, 24, -4, -1.5, -2, 0, 0, 0, False, [2.4, 0.3, 2.4]],    # shawl collar roll round the neck, open at the front
                  [4, 2, 4, 24, 16, -3, 10, -2, -5, 2, 0, False, [2.25, 0.3, 2.25]],  # turned-back fur cuffs at the sleeve ends
                  [4, 2, 4, 24, 16, -1, 10, -2, 5, 2, 0, True, [2.25, 0.3, 2.25]],
                  [8, 1, 4, 0, 30, -4, 20, -2, 0, 0, 0, False, [2.35, 0.3, 2.35]]],   # fur hem band at the knee
    'vest':      [[8, 14, 4, 0, 0, -4, 0, -2, 0, 0, 0, False, 1.75],          # sleeveless, to the hip
                  [8, 1, 4, 0, 24, -4, -1, -2, 0, 0, 0, False, [1.9, 0.3, 1.9]],      # collar roll
                  [8, 1, 4, 0, 30, -4, 15, -2, 0, 0, 0, False, [1.85, 0.3, 1.85]]],   # hem band
    'shoulder_pelt': _mantle(9),
    'pelt_cloak': _mantle(17),
    'closed_coat': None,   # filled below: same boxes as the greatcoat
}

# The shipped fur coat is the first-generation coat (Conner: "original fully closed coats"): the 0.2.0 texture verbatim
# (coat_v1.py) in the top half of the 64x64 sheet, the vanilla torso and sleeves, and ONE coat tail to the knee in place
# of the two leg tubes (they overlapped by 4.2 px with coplanar fronts and flickered), textured from the same leg
# panels. Spacing: sleeves 1.5 sit inside the 1.6 torso; tail 1.75 sits outside it; torso 7.2 deep < head 8.
GEOMETRY['closed_coat'] = [[8, 12, 4, 16, 16, -4, 0, -2, 0, 0, 0, False, 1.6],
                           [4, 12, 4, 40, 16, -3, -2, -2, -5, 2, 0, False, 1.5],
                           [4, 12, 4, 40, 16, -1, -2, -2, 5, 2, 0, True, 1.5],
                           [8, 7, 4, 0, 32, -4, 12, -2, 0, 0, 0, False, 1.75]]

def faces(u, v, w, h, d):
    return {'top': (u + d, v, w, d), 'bottom': (u + d + w, v, w, d), 'west': (u, v + d, d, h),
            'front': (u + d, v + d, w, h), 'east': (u + d + w, v + d, d, h), 'back': (u + 2 * d + w, v + d, w, h)}

def lining(pal): return mix(pal.light, (255, 255, 255), .25)
def shade(c, t=.3): return mix(c, (0, 0, 0), t)
def put(im, x, y, c):
    if 0 <= x < 64 and 0 <= y < 64: im.putpixel((x, y), c)

def paint_box(im, u, v, w, h, d, pal, rnd):
    # the original gen_assets fur brush (Conner preferred it over a shaded variant, 2026-12-14)
    for k, r in faces(u, v, w, h, d).items(): fur(im, *r, pal, rnd, k)

def hollow(im, rect):
    x0, y0, a, b = rect
    for y in range(b):
        for x in range(a): put(im, x0 + x, y0 + y, CLEAR)

def neck_hole(im, rect, keep=2):
    """Top face: keep the shoulder strips at each end, open the middle where the neck goes."""
    x0, y0, a, b = rect
    for y in range(b):
        for x in range(keep, a - keep): put(im, x0 + x, y0 + y, CLEAR)

def ring_top(im, rect):
    """Top of a stepped ring: only the outer 1-px lip shows (the inside is covered by the layer above)."""
    x0, y0, a, b = rect
    for y in range(1, b - 1):
        for x in range(1, a - 1): put(im, x0 + x, y0 + y, CLEAR)

def pattern(im, rects, pat, pal, rnd, back=None):
    """Animal markings on the given face rects (outer faces only)."""
    if pat == 'spots':
        for x0, y0, a, b in rects:
            for _ in range(max(1, a * b // 14)):
                x, y = x0 + rnd.randrange(a), y0 + rnd.randrange(b)
                put(im, x, y, pal.acc); put(im, x + 1, y, pal.cuff)
    elif pat == 'curl':
        for x0, y0, a, b in rects:
            for y in range(b):
                for x in range(a):
                    if (x + 2 * y) % 4 == 0: put(im, x0 + x, y0 + y, pal.light)
                    elif (x + 2 * y) % 4 == 2: put(im, x0 + x, y0 + y, pal.dark)
    elif pat in ('mane', 'dorsal') and back:
        x0, y0, a, b = back
        for y in range(b):
            for dx in (a // 2 - 1, a // 2): put(im, x0 + dx, y0 + y, pal.trim if pat == 'mane' else pal.cuff)
    elif pat in ('tassel', 'hump'):
        for x0, y0, a, b in rects:
            y = y0 + b // 3
            for x in range(a): put(im, x0 + x, y, pal.trim); put(im, x0 + x, y + 1, pal.acc)
    elif pat == 'bristle':
        for x0, y0, a, b in rects:
            for x in range(0, a, 2): put(im, x0 + x, y0, pal.trim); put(im, x0 + x, y0 + 1, pal.trim)
    # 'tip', 'plain', 'panda': handled by colour choices in the painters

def open_front(im, front, pal, top_wide=6):
    """Worn-open front: 4-px opening, fur lining turned back as lapels (2 px at the chest, 1 px below)."""
    x0, y0, a, b = front
    for y in range(b):
        for x in range(2, a - 2): put(im, x0 + x, y0 + y, CLEAR)
        put(im, x0 + 1, y0 + y, lining(pal)); put(im, x0 + a - 2, y0 + y, lining(pal))
        if y < top_wide:
            put(im, x0, y0 + y, lining(pal)); put(im, x0 + a - 1, y0 + y, lining(pal))

def closed_front(im, front, pal):
    """The original closed coat front (furcoats 0.2.0): dark centre seam with toggles down the front."""
    x0, y0, a, b = front
    dk = mix(pal.trim, (0, 0, 0), .35); cx = x0 + a // 2
    for y in range(2, b - 2):
        put(im, cx - 1, y0 + y, dk); put(im, cx, y0 + y, dk)
        put(im, cx - 2 if y % 3 else cx + 1, y0 + y, mix(pal.base, (0, 0, 0), .2))
    for y in range(4, b - 2, 3):
        put(im, cx - 1, y0 + y, mix(pal.light, (255, 255, 255), .4)); put(im, cx, y0 + y, pal.acc)

def pal_of(col, pt):
    """Palette with `col` as its base, the rest from the animal's palette."""
    return Pal(('%02x%02x%02x' % col[:3],) + tuple(pt[1:]))

def body_garment(name, kind):
    disp, pt, pat, *_ = A[name]; pal = Pal(pt); rnd = random.Random(name + kind)
    im = Image.new('RGBA', (64, 64), CLEAR)
    h = 14 if kind == 'vest' else 19
    panda = pat == 'panda'
    pal_dark = Pal(('1c1c1c', '303030', '0c0c0c', '141414', '141414', '141414')) if panda else pal
    paint_box(im, 0, 0, 8, h, 4, pal, rnd)
    f = faces(0, 0, 8, h, 4)
    pattern(im, [f['back'], f['west'], f['east']], pat, pal, rnd, back=f['back'])
    if kind == 'closed_coat': closed_front(im, f['front'], pal)
    else: open_front(im, f['front'], pal_dark)
    neck_hole(im, f['top']); hollow(im, f['bottom'])                       # an open tube, not a closed box
    roll = pal_dark if panda else pal_of(lining(pal), pt)
    hemcol = pal.trim if pat in ('tip', 'mane', 'dorsal') else pal.dark
    closed = kind == 'closed_coat'
    # shawl collar roll 8x1x4 at (0,24): round the back and sides, open at the front unless the coat is closed
    paint_box(im, 0, 24, 8, 1, 4, roll, rnd)
    c = faces(0, 24, 8, 1, 4); neck_hole(im, c['top']); hollow(im, c['bottom'])
    x0, y0, a, b = c['front']
    if not closed:
        for x in range(2, a - 2): put(im, x0 + x, y0, CLEAR)
    # hem band 8x1x4 at (0,30), open underneath (and at the front for open garments)
    paint_box(im, 0, 30, 8, 1, 4, pal_of(hemcol, pt), rnd)
    hb = faces(0, 30, 8, 1, 4); hollow(im, hb['bottom']); ring_top(im, hb['top'])
    x0, y0, a, b = hb['front']
    if not closed:
        for x in range(2, a - 2): put(im, x0 + x, y0, CLEAR)
    if kind in ('greatcoat', 'closed_coat'):
        paint_box(im, 24, 0, 4, 12, 4, pal_dark, rnd)
        sl = faces(24, 0, 4, 12, 4)
        pattern(im, [sl['west'], sl['front'], sl['east'], sl['back']], pat, pal, rnd)
        hollow(im, sl['bottom'])   # sleeve top stays: it pokes above the torso line, i.e. the shoulder
        paint_box(im, 24, 16, 4, 2, 4, Pal(pt) if panda else roll, rnd)    # cuff 4x2x4 at (24,16)
        cf = faces(24, 16, 4, 2, 4); hollow(im, cf['top']); hollow(im, cf['bottom'])
    else:  # vest armholes: darker edge at the top of each side
        for k in ('west', 'east'):
            x0, y0, a, b = f[k]
            for y in range(1, 5):
                for x in range(a): put(im, x0 + x, y0 + y, shade(pal.base, .25))
    return im

def mantle(name, cape_h):
    disp, pt, pat, *_ = A[name]; rnd = random.Random(name + 'mantle')
    if pat == 'panda': pt = ('1c1c1c', '343434', '0c0c0c', 'e6e6e0', '141414', 'e6e6e0')
    pal = Pal(pt)
    im = Image.new('RGBA', (64, 64), CLEAR)
    # pelt 19x3x9 at (0,0): over the shoulders, light tips on top, neck hole, open underneath
    paint_box(im, 0, 0, 19, 3, 9, pal, rnd)
    c = faces(0, 0, 19, 3, 9)
    x0, y0, a, b = c['top']
    for y in range(b):
        for x in range(a):
            if 5 <= x <= 13 and y <= 7: put(im, x0 + x, y0 + y, CLEAR)          # neck hole, open to the front edge
            elif rnd.random() < .3: put(im, x0 + x, y0 + y, pal.light)
    if pat == 'tip':
        for k in ('front', 'back', 'west', 'east'):
            x0, y0, a, b = c[k]
            for x in range(a):
                if rnd.random() < .5: put(im, x0 + x, y0, pal.trim)
    pattern(im, [c['back'], c['west'], c['east']], pat if pat not in ('mane', 'dorsal') else 'plain', pal, rnd)
    hollow(im, c['bottom'])
    # one thin step 20x1x10 at (0,34)
    paint_box(im, 0, 34, 20, 1, 10, pal, rnd)
    r = faces(0, 34, 20, 1, 10); hollow(im, r['bottom']); ring_top(im, r['top'])
    # cape 10 x cape_h x 1 at (0,13): fur outside (+z, 'back'), hide lining inside
    paint_box(im, 0, 13, 10, cape_h, 1, pal, rnd)
    k = faces(0, 13, 10, cape_h, 1)
    x0, y0, a, b = k['front']
    for y in range(b):
        for x in range(a): put(im, x0 + x, y0 + y, shade(pal.dark, .25))
    pattern(im, [k['back']], pat, pal, rnd, back=k['back'])
    return im

# ---------- mod output (python3 -I tools/gen_garments.py --mod) ----------
# garment -> (item id suffix, display name, Curios slot, warmth factor on the animal's cold/heat, recipe pattern)
ITEMS = {
    'closed_coat':   ('fur_coat',      'Fur Coat',      'body', 1.0, ['FWF', 'FFF', 'FLF']),
    'greatcoat':     ('open_fur_coat', 'Open Fur Coat', 'body', 0.8, ['F F', 'FFF', 'FLF']),
    'vest':          ('fur_vest',      'Fur Vest',      'body', 0.5, ['F F', 'FLF']),
    'shoulder_pelt': ('shoulder_pelt', 'Shoulder Pelt', 'back', 0.4, ['FFF', ' L ']),
    'pelt_cloak':    ('pelt_cloak',    'Pelt Cloak',    'back', 0.6, ['FLF', 'FFF', 'F F']),
}

def closed_v1(name):
    """0.2.0 coat texture on top; coat tail (8x7x4 at (0,32)) built from its two leg panels (4x7x4 at (0,16))."""
    v1 = coat_v1.worn(name); im = Image.new('RGBA', (64, 64), CLEAR); im.paste(v1, (0, 0))
    crop = lambda x, y, w, h: v1.crop((x, y, x + w, y + h))
    flip = lambda c: c.transpose(Image.FLIP_LEFT_RIGHT)
    front, back, outer = crop(4, 20, 4, 7), crop(12, 20, 4, 7), crop(0, 20, 4, 7)
    im.paste(front, (4, 36)); im.paste(flip(front), (8, 36))        # front: right leg | left leg (mirrored)
    im.paste(flip(back), (16, 36)); im.paste(back, (20, 36))        # back
    im.paste(outer, (0, 36)); im.paste(flip(outer), (12, 36))       # sides
    return im                                                       # tail top/bottom stay clear: an open hem

def paint(name, kind):
    if kind == 'closed_coat': return closed_v1(name)
    if kind in ('greatcoat', 'vest'): return body_garment(name, kind)
    return mantle(name, 9 if kind == 'shoulder_pelt' else 17)

def icon(name, kind):
    disp, pt, pat, *_ = A[name]; pal = Pal(pt); rnd = random.Random(name + kind + 'icon')
    if kind in ('closed_coat', 'greatcoat', 'vest'):
        im = icon_coat(name)
        if kind != 'closed_coat':
            for y, row in enumerate(COAT):
                for x, ch in enumerate(row):
                    if (kind == 'vest' and ch == 's') or (kind == 'greatcoat' and ch == 'o'): im.putpixel((x, y), CLEAR)
            for y in range(16):        # recut the dark outline around the new silhouette
                for x in range(16):
                    if im.getpixel((x, y)) == (30, 22, 18, 255): im.putpixel((x, y), CLEAR)
            outline(im)
        return im
    if pat == 'panda': pal = Pal(('1c1c1c', '343434', '0c0c0c', 'e6e6e0', '141414', 'e6e6e0'))
    im = Image.new('RGBA', (16, 16), CLEAR)
    rows = ['................', '................', '.....bbbbbb.....', '..bbbb....bbbb..', '.bbbbb....bbbbb.',
            '.bbbbbbbbbbbbbb.', '..bbbbbbbbbbbb..', '...b.bbbbbb.b...']
    rows += (['....bbbbbbbb....'] * 6 + ['....b.bb.b.b....', '................']) if kind == 'pelt_cloak' \
        else (['.....bbbbbb.....', '......b..b......'] + ['................'] * 6)
    for y, row in enumerate(rows[:16]):
        for x, ch in enumerate(row):
            if ch == 'b':
                r = rnd.random(); im.putpixel((x, y), pal.light if r < .22 else (pal.dark if r > .8 else pal.base))
    outline(im)
    return im

def write_mod():
    R = gen_assets.ROOT; w = gen_assets.w
    lang = gen_assets.pelts_and_tags()
    slots = {'body': [], 'back': []}
    w('assets/tradewind_fur_coats/garments.json', {k: GEOMETRY[k] for k in ITEMS})          # the Java model reads this
    for kind, (suffix, disp_g, slot, factor, recipe) in ITEMS.items():
        for n, (disp, pt, pat, cold, heat, pelt) in A.items():
            iid = f'{n}_{suffix}'
            for sub, im in (('entity', paint(n, kind)), ('item', icon(n, kind))):
                p = os.path.join(R, f'assets/tradewind_fur_coats/textures/{sub}/{iid}.png'); os.makedirs(os.path.dirname(p), exist_ok=True); im.save(p)
            w(f'assets/tradewind_fur_coats/models/item/{iid}.json', {'parent': 'minecraft:item/generated', 'textures': {'layer0': f'tradewind_fur_coats:item/{iid}'}})
            lang[f'item.furcoats.{iid}'] = f'{disp} {disp_g}'
            c, h = round(cold * factor), round(heat * factor)
            if cold and not c: c = 1
            w(f'data/tradewind_fur_coats/cold_sweat/item/insulator/{iid}.json', {'required_mods': ['cold_sweat'], 'type': 'curio',
                'item': {'items': [f'furcoats:{iid}']}, 'insulation': {'cold': c, 'heat': h}})
            keys = {'F': {'tag': f'c:furs/{n}'}, 'L': {'item': 'minecraft:leather'}, 'W': {'tag': 'minecraft:wool'}}
            used = {ch for row in recipe for ch in row if ch != ' '}
            w(f'data/tradewind_fur_coats/recipe/{iid}.json', {'type': 'minecraft:crafting_shaped', 'category': 'equipment',
                'pattern': recipe, 'key': {k: v for k, v in keys.items() if k in used}, 'result': {'id': f'furcoats:{iid}', 'count': 1}})
            w(f'data/tradewind_fur_coats/advancement/recipes/{iid}.json', {'parent': 'minecraft:recipes/root', 'criteria': {
                'has_fur': {'trigger': 'minecraft:inventory_changed', 'conditions': {'items': [{'items': f'#c:furs/{n}'}]}},
                'has_the_recipe': {'trigger': 'minecraft:recipe_unlocked', 'conditions': {'recipe': f'furcoats:{iid}'}}},
                'requirements': [['has_fur', 'has_the_recipe']], 'rewards': {'recipes': [f'furcoats:{iid}']}})
            slots[slot].append(f'furcoats:{iid}')
    # the ONE place each garment's Curios slot is chosen; the player is given both slots
    for slot, vals in slots.items(): w(f'data/curios/tags/item/{slot}.json', {'replace': False, 'values': vals})
    # players wear them; armour stands and these humanoid mobs get the slots too, for /furcoats dress (test worlds,
    # in-game showcase shots). Nothing equips mobs on its own.
    w('data/tradewind_fur_coats/curios/entities/furcoats.json', {'entities': ['player', 'minecraft:armor_stand', 'minecraft:zombified_piglin',
        'minecraft:piglin', 'minecraft:zombie'], 'slots': ['body', 'back']})
    w('assets/tradewind_fur_coats/lang/en_us.json', dict(sorted(lang.items())))
    print('mod: wrote', sum(len(v) for v in slots.values()), 'garments')

def main():
    if '--mod' in sys.argv: return write_mod()
    painters = {k: (lambda n, k=k: paint(n, k)) for k in ITEMS}
    for kind, fn in painters.items():
        d = os.path.join(OUT, kind); os.makedirs(d, exist_ok=True)
        for name in A: fn(name).save(os.path.join(d, f'{name}.png'))
    with open(os.path.join(OUT, 'geometry.json'), 'w') as f: json.dump(GEOMETRY, f)
    print('wrote', len(A) * len(painters), 'textures to', os.path.normpath(OUT))

if __name__ == '__main__':
    main()
