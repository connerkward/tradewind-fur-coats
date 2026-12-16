#!/usr/bin/env python3
"""Lean furcoats test world (Conner 2026-12-14: try the garments walking, on neutral mobs, over armour, look for
z-fighting). Writes a datapack `furcoats_test` into <world>/datapacks:
  furcoats_test:setup  run once from the server console: superflat showroom at spawn with
     - armour stands in rows: each garment over Epic Knights knight / chainmail / gothic and vanilla iron / netherite
     - a fenced pen of zombified piglins (neutral, wander, persistent) and zombification-immune piglins, dressed in
       garments over armour
     - chests holding every garment and every test armour set
  furcoats_test:kit   given on first join (advancement): creative mode, a hotbar of garments and armour
Usage: python3 -I tools/make_test_world.py <world dir>
"""
import json, os, sys

KINDS = ['fur_coat', 'open_fur_coat', 'fur_vest', 'shoulder_pelt', 'pelt_cloak']
ANIMALS = ['goat', 'fox', 'snow_fox', 'ocelot', 'rabbit', 'polar_bear', 'panda', 'sheep', 'llama', 'horse', 'donkey',
           'camel', 'hoglin']
EK = 'magistuarmory:'
ARMOUR = {  # head, chest, legs, feet
    'knight':    [EK + 'armet', EK + 'knight_chestplate', EK + 'knight_leggings', EK + 'knight_boots'],
    'chainmail': [EK + 'chainmail_helmet', EK + 'chainmail_chestplate', EK + 'chainmail_leggings', EK + 'chainmail_boots'],
    'gothic':    [EK + 'barbute', EK + 'gothic_chestplate', EK + 'gothic_leggings', EK + 'gothic_boots'],
    'crusader':  [EK + 'greathelm', EK + 'crusader_chestplate', EK + 'crusader_leggings', EK + 'crusader_boots'],
    'maximilian': [EK + 'maximilian_helmet', EK + 'maximilian_chestplate', EK + 'maximilian_leggings', EK + 'maximilian_boots'],
    'iron':      ['minecraft:iron_helmet', 'minecraft:iron_chestplate', 'minecraft:iron_leggings', 'minecraft:iron_boots'],
    'netherite': ['minecraft:netherite_helmet', 'minecraft:netherite_chestplate', 'minecraft:netherite_leggings', 'minecraft:netherite_boots'],
    'leather':   ['minecraft:leather_helmet', 'minecraft:leather_chestplate', 'minecraft:leather_leggings', 'minecraft:leather_boots'],
}
ROW_ARMOUR = ['knight', 'chainmail', 'gothic', 'iron', 'netherite']
ROW_ANIMAL = ['fox', 'polar_bear', 'horse', 'snow_fox', 'donkey']
Y = -60  # superflat surface

def armour_nbt(a):
    h, c, l, f = ARMOUR[a]
    # ArmorItems order: feet, legs, chest, head
    return 'ArmorItems:[{id:"%s",count:1},{id:"%s",count:1},{id:"%s",count:1},{id:"%s",count:1}]' % (f, l, c, h)

def chest(x, z, items, name):
    its = ','.join('{Slot:%db,id:"%s",count:1}' % (i, it) for i, it in enumerate(items[:27]))
    return f'setblock {x} {Y} {z} minecraft:chest[facing=north]{{CustomName:\'"{name}"\',Items:[{its}]}} replace'

def main(world):
    dp = os.path.join(world, 'datapacks', 'furcoats_test'); fn = os.path.join(dp, 'data', 'furcoats_test', 'function')
    adv = os.path.join(dp, 'data', 'furcoats_test', 'advancement')
    os.makedirs(fn, exist_ok=True); os.makedirs(adv, exist_ok=True)
    json.dump({'pack': {'pack_format': 48, 'description': 'furcoats test showroom'}}, open(os.path.join(dp, 'pack.mcmeta'), 'w'))
    s = ['setworldspawn 0 %d 18 180' % Y,  # south of the rows, facing them (north) 'gamerule doDaylightCycle false', 'gamerule doWeatherCycle false',
         'gamerule doMobSpawning false', 'gamerule doInsomnia false', 'time set 6000', 'weather clear',
         'difficulty easy', 'forceload add -32 -32 32 32',
         'fill -24 %d -6 24 %d -6 minecraft:white_concrete' % (Y, Y + 8)]  # pale wall behind the stands
    # armour stand rows: row r = armour set, column c = garment kind (animal varies per column)
    for r, arm in enumerate(ROW_ARMOUR):
        z = -3 + r * 3
        for c, kind in enumerate(KINDS):
            x = -12 + c * 6
            tag = f'fc_{r}_{c}'
            s.append(f'summon minecraft:armor_stand {x} {Y} {z} {{Tags:["{tag}"],ShowArms:1b,Rotation:[0f,0f],{armour_nbt(arm)}}}')
            s.append(f'furcoats dress @e[type=minecraft:armor_stand,tag={tag}] furcoats:{ROW_ANIMAL[c]}_{kind}')
    # pen of neutral humanoid mobs wandering in garments over armour
    s.append('fill 8 %d 8 24 %d 24 minecraft:oak_fence hollow' % (Y, Y))
    s.append('fill 9 %d 9 23 %d 23 minecraft:air' % (Y, Y))
    mobs = [('zombified_piglin', 'knight', 'polar_bear_pelt_cloak'), ('zombified_piglin', 'chainmail', 'fox_open_fur_coat'),
            ('zombified_piglin', 'gothic', 'horse_fur_coat'), ('piglin', 'iron', 'snow_fox_fur_vest'),
            ('piglin', 'netherite', 'panda_shoulder_pelt'), ('zombified_piglin', 'crusader', 'llama_fur_coat')]
    for i, (mob, arm, g) in enumerate(mobs):
        extra = ',IsImmuneToZombification:1b' if mob == 'piglin' else ''
        s.append(f'summon minecraft:{mob} {12 + (i % 3) * 4} {Y} {12 + (i // 3) * 6} {{Tags:["fcmob{i}"],PersistenceRequired:1b{extra},'
                 f'HandItems:[{{}},{{}}],{armour_nbt(arm)},ArmorDropChances:[0f,0f,0f,0f]}}')
        s.append(f'furcoats dress @e[tag=fcmob{i}] furcoats:{g}')
    # chests: every garment by kind, then armour
    for k, kind in enumerate(KINDS):
        s.append(chest(-14 + k * 2, 14, [f'furcoats:{a}_{kind}' for a in ANIMALS], kind.replace('_', ' ')))
    allarm = [it for a in ARMOUR for it in ARMOUR[a]]
    s.append(chest(-2, 14, allarm[:27], 'armour 1')); s.append(chest(0, 14, allarm[27:], 'armour 2'))
    s.append('say furcoats_test: showroom built (5 garments x 5 armour rows, mob pen at 8..24, chests at z=14)')
    open(os.path.join(fn, 'setup.mcfunction'), 'w').write('\n'.join(s) + '\n')
    kit = ['gamemode creative @s', 'clear @s']
    hot = ['tradewind_fur_coats:fox_fur_coat', 'tradewind_fur_coats:polar_bear_open_fur_coat', 'tradewind_fur_coats:horse_fur_vest',
           'tradewind_fur_coats:snow_fox_shoulder_pelt', 'tradewind_fur_coats:donkey_pelt_cloak']
    kit += [f'give @s {it}' for it in hot]
    kit += [f'give @s {it}' for a in ('knight', 'gothic', 'chainmail', 'iron') for it in ARMOUR[a]]
    kit.append('tellraw @s {"text":"Fur test kit: garments in the hotbar (right-click to wear; pelts/cloaks go in the back slot), armour in the inventory; every garment and armour set in the chests at z=14; mob pen to the south-east.","color":"gold"}')
    open(os.path.join(fn, 'kit.mcfunction'), 'w').write('\n'.join(kit) + '\n')
    json.dump({'criteria': {'join': {'trigger': 'minecraft:tick'}}, 'rewards': {'function': 'furcoats_test:kit'}},
              open(os.path.join(adv, 'kit.json'), 'w'))
    print('datapack written to', dp)

if __name__ == '__main__':
    main(sys.argv[1])
