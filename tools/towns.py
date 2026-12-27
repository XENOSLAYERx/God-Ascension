"""Villages that grow out of the ground: a square, streets that follow the terrain, and houses with somebody's life in them.
Pieces are joined by jigsaw blocks, so no two villages are alike."""
import math
import numpy as np
from structs import S, st, A, GR, L, TL, M, G, FEN, LAN, TAU, altar
from nbt import Byte
mc = lambda n: 'minecraft:'+n
PAL = {  # wall, frame, plank, roof, foundation, path, accent wool, leaf
 'vale': dict(wall=mc('white_terracotta'), wall2=mc('stripped_oak_log'), frame=mc('spruce_log'), plank=mc('spruce_planks'), roof='dark_oak', base=mc('cobblestone'), base2=mc('mossy_cobblestone'), path=mc('grass_path'), ground=GR, wool=('red_wool', 'white_wool', 'blue_wool', 'yellow_wool'), leaf=mc('oak_leaves'), log=mc('oak_log'), fence=mc('spruce_fence'), stone='stone_brick', pave=mc('stone_bricks')),
 'dune': dict(wall=mc('smooth_sandstone'), wall2=mc('cut_sandstone'), frame=mc('stripped_acacia_log'), plank=mc('acacia_planks'), roof='brick', base=mc('sandstone'), base2=mc('chiseled_sandstone'), path=mc('smooth_red_sandstone'), ground=mc('sand'), wool=('cyan_wool', 'orange_wool', 'magenta_wool', 'lime_wool'), leaf=mc('acacia_leaves'), log=mc('acacia_log'), fence=mc('acacia_fence'), stone='sandstone', pave=mc('cut_red_sandstone')),
}
SOLIDROOF = {'dark_oak': mc('dark_oak_planks'), 'brick': mc('brick_block')}
SLAB = {'dark_oak': mc('dark_oak_slab'), 'brick': mc('brick_slab')}
class T(S):
    def __init__(s, w, h, l, pal, seed=1): super().__init__(w, h, l, seed); s.p = PAL[pal]; s.jig = []; s.ground = 1
    def join(s, x, y, z, face, name, target, pool, final): s.set(x, y, z, (mc('jigsaw'), (('facing_direction', {'n': 2, 's': 3, 'w': 4, 'e': 5}[face]), ('rotation', 0)))); s.be[(x, y, z)] = {'id': 'JigsawBlock', 'final_state': final, 'joint': 'rollable', 'name': name, 'target': target, 'target_pool': pool, 'isMovable': Byte(1)}
    def lamp(s, x, y, z, h=3): s.set(x, y, z, s.p['base']); s.box(x, y+1, z, x, y+h-1, z, s.p['fence']); s.set(x, y+h, z, s.p['frame']); [s.set(x+a, y+h-1, z+c, (LANT, (('hanging', True),))) or s.set(x+a, y+h, z+c, s.p['fence']) for a, c in ((1, 0), (-1, 0))]
    def bed(s, x, y, z, d, color=14):
        dx, dz = ((0, 1), (-1, 0), (0, -1), (1, 0))[d]
        for q, hd in (((x, y, z), False), ((x+dx, y, z+dz), True)): s.set(*q, (mc('bed'), (('direction', d), ('head_piece_bit', hd)))); s.be[q] = {'id': 'Bed', 'color': Byte(color), 'isMovable': Byte(1)}
    def table(s, x, y, z): s.set(x, y, z, s.p['fence']); s.set(x, y+1, z, mc('white_carpet'))
    def chair(s, x, y, z, d): s.set(x, y, z, st(mc(s.p['roof']+'_stairs'), d))
    def gable(s, x0, y, z0, x1, z1, along='x'):
        """stairs up both sides, an overhang, and closed ends"""
        r = mc(s.p['roof']+'_stairs'); f = SOLIDROOF[s.p['roof']]
        if along == 'x':  # the ridge runs along x
            a, b, i = z0-1, z1+1, 0
            while a < b: s.box(x0-1, y+i, a, x1+1, y+i, a, st(r, 2)); s.box(x0-1, y+i, b, x1+1, y+i, b, st(r, 3)); [s.box(x, y+i, a+1, x, y+i, b-1, s.p['wall2']) for x in (x0, x1)] if b-a > 1 else None; a, b, i = a+1, b-1, i+1
            if a == b: s.box(x0-1, y+i, a, x1+1, y+i, a, f if i == 0 else SLAB[s.p['roof']]); s.box(x0, y+i-1, a, x1, y+i-1, a, s.p['frame'])
        else:
            a, b, i = x0-1, x1+1, 0
            while a < b: s.box(a, y+i, z0-1, a, y+i, z1+1, st(r, 0)); s.box(b, y+i, z0-1, b, y+i, z1+1, st(r, 1)); [s.box(a+1, y+i, z, b-1, y+i, z, s.p['wall2']) for z in (z0, z1)] if b-a > 1 else None; a, b, i = a+1, b-1, i+1
            if a == b: s.box(a, y+i, z0-1, a, y+i, z1+1, SLAB[s.p['roof']]); s.box(a, y+i-1, z0, a, y+i-1, z1, s.p['frame'])
        return y+i
    def shell(s, x0, z0, x1, z1, h, y=2, door=None, floor=None):
        """a timber-framed box on a stone footing, with windows between the posts"""
        p = s.p; s.box(x0, 0, z0, x1, y-1, z1, p['base']); s.box(x0, y, z0, x1, y+h, z1, A); s.box(x0+1, y-1, z0+1, x1-1, y-1, z1-1, floor or p['plank']); s.walls(x0, y, z0, x1, y+h-1, z1, p['wall']); s.walls(x0, y, z0, x1, y, z1, p['base2'] if s.r.random() < .3 else p['base'])
        px = sorted({x0, x1, *range(x0, x1+1, max(3, (x1-x0)//max(1, round((x1-x0)/4))))}); pz = sorted({z0, z1, *range(z0, z1+1, max(3, (z1-z0)//max(1, round((z1-z0)/4))))})
        for x in px: [s.box(x, y, z, x, y+h-1, z, p['frame']) for z in (z0, z1)]
        for z in pz: [s.box(x, y, z, x, y+h-1, z, p['frame']) for x in (x0, x1)]
        s.walls(x0, y+h-1, z0, x1, y+h-1, z1, (p['frame'], (('pillar_axis', 'x'),)))
        W = mc('glass_pane')
        for a, b in zip(px, px[1:]):
            if b-a >= 3: [s.box(a+1+(b-a > 3), y+1, z, b-1-(b-a > 3), y+2 if h > 4 else y+1, z, W) for z in (z0, z1)]
        for a, b in zip(pz, pz[1:]):
            if b-a >= 3: [s.box(x, y+1, a+1+(b-a > 3), x, y+2 if h > 4 else y+1, b-1-(b-a > 3), W) for x in (x0, x1)]
        if door: s.box(door, y, z0, door+(x1-x0 > 9), y+1, z0, A); s.set(door, y-1, z0, p['plank']); s.set(door+(x1-x0 > 9), y-1, z0, p['plank']); [s.set(door+i, y-1, z0-1, st(mc(p['stone']+'_stairs'), 2)) for i in range(1+(x1-x0 > 9))] if z0 > 0 else None
    def chimney(s, x, y0, z, y1): s.box(x, y0, z, x, y1, z, mc('brick_block')); s.set(x, y1+1, z, (mc('campfire'), (('extinguished', False),)))
    def yard(s, x0, z0, x1, z1, y=1): s.box(x0, 0, z0, x1, y-1, z1, mc('dirt') if s.p['ground'] == GR else s.p['base']); s.box(x0, y, z0, x1, y, z1, s.p['ground'])
    def bushes(s, x0, z0, x1, z1, y, n): 
        if s.p['ground'] == GR: s.flowers(x0, z0, x1, z1, y, n)
        else: [s.set(int(s.r.integers(x0, x1+1)), y, int(s.r.integers(z0, z1+1)), mc('deadbush')) for _ in range(0)]
    def flowerpotrow(s, x0, x1, y, z): [s.set(x, y, z, s.p['leaf'] if (x-x0) % 2 else mc('potted') if False else s.p['leaf']) for x in range(x0, x1+1)]
LANT = mc('lantern')
def center(p, seed=3):
    """The square: a fountain with the heart of the village, stalls, a notice board, a bell, and four roads out."""
    s = T(33, 16, 33, p, seed); q = s.p; c = 16; s.disc(c, 0, c, 16, mc('dirt')); s.disc(c, 1, c, 16, q['ground']); s.disc(c, 1, c, 13, lambda x, z: q['pave'] if (x*3+z*5) % 7 < 5 else q['base2']); s.disc(c, 1, c, 13, q['base'], 12.5)
    for a, b in ((c-2, 0), (c-2, 30)): s.box(a, 1, b, a+4, 1, b+2, q['path']); s.box(b, 1, a, b+2, 1, a+4, q['path'])
    # fountain and heart
    s.disc(c, 2, c, 4, q['base'], 3.4); s.disc(c, 1, c, 3, L); s.disc(c, 2, c, 3, mc('water'), 1); s.box(c-1, 2, c-1, c+1, 2, c+1, q['base']); s.box(c, 3, c, c, 4, c, TL); s.set(c, 5, c, 'gs:town_heart'); [s.set(c+a, 3, c+b, st(mc(q['stone']+'_stairs'), d)) for a, b, d in ((-1, 0, 0), (1, 0, 1), (0, -1, 2), (0, 1, 3))]
    for (x, z), w in zip(((6, 7), (22, 6), (7, 23), (22, 23)), q['wool']):  # market stalls
        [s.box(x+a, 2, z+b, x+a, 4, z+b, q['fence']) for a in (0, 4) for b in (0, 3)]; [s.box(x+i, 5, z, x+i, 5, z+3, mc(w) if i % 2 == 0 else mc('white_wool')) for i in range(5)]; s.box(x+1, 2, z, x+3, 2, z, (mc('barrel'), (('facing_direction', 1),))); s.set(x+1, 2, z+3, mc('composter')); s.set(x+2, 4, z+1, (LANT, (('hanging', True),))); s.set(x+3, 2, z+3, (mc('hay_block'), (('pillar_axis', 'y'),))); s.set(x+2, 3, z, mc('melon_block') if x < 10 else mc('pumpkin'))
    for x, z in ((c-7, c), (c+7, c)): s.box(x, 1, z-1, x, 1, z+1, q['base']); s.set(x, 2, z-1, st(mc(q['roof']+'_stairs'), 3)); s.set(x, 2, z, SLAB[q['roof']]); s.set(x, 2, z+1, st(mc(q['roof']+'_stairs'), 2))
    s.box(c-1, 2, c-8, c+1, 3, c-8, q['plank']); [s.box(c+a, 2, c-8, c+a, 4, c-8, q['fence']) for a in (-2, 2)]; s.box(c-2, 5, c-8, c+2, 5, c-8, SLAB[q['roof']])  # notice board
    [s.lamp(x, 2, z, 4) for x, z in ((c-9, c-5), (c+9, c-5), (c-9, c+5), (c+9, c+5), (c-3, c-12), (c+3, c+12), (c+3, c-12), (c-3, c+12))]
    pool = f'gs:town_{p}/streets'
    for x, z, f in ((c, 0, 'n'), (c, 32, 's'), (0, c, 'w'), (32, c, 'e')): s.join(x, 1, z, f, 'gs:road', 'gs:road', pool, q['path'])
    return s
def street(p, n=0):
    s = T(7, 8, [16, 22][n % 2], p, 20+n); q = s.p; l = s.d[2]; s.box(1, 0, 0, 5, 0, l-1, mc('dirt') if p == 'vale' else q['base']); s.box(1, 1, 0, 5, 1, l-1, q['path']); [s.set(int(s.r.integers(1, 6)), 1, int(s.r.integers(0, l)), q['base'] if p == 'vale' else q['base2']) for _ in range(l//2)]
    for z in range(3, l, 7): x = 0 if (z//7) % 2 else 6; s.set(x, 1, z, q['base']); s.box(x, 2, z, x, 4, z, q['fence']); s.set(x, 5, z, (LANT, (('hanging', False),)))
    H = f'gs:town_{p}/houses'; s.join(3, 1, 0, 'n', 'gs:road', 'gs:road', 'minecraft:empty', q['path']); s.join(3, 1, l-1, 's', 'gs:road', 'gs:road', f'gs:town_{p}/streets', q['path'])
    for z in ((8,) if l < 20 else (5, 16)): s.set(0, 1, z, q['path']); s.set(6, 1, z, q['path']); s.join(0, 1, z, 'w', 'gs:side', 'gs:door', H, q['path']); s.join(6, 1, z, 'e', 'gs:side', 'gs:door', H, q['path'])
    return s
def door(s, x): s.join(x, 1, 0, 'n', 'gs:door', 'gs:side', 'minecraft:empty', s.p['path'])
def cottage(p, k):
    s = T(13, 14, 14, p, 40+k); q = s.p; s.yard(0, 0, 12, 13); s.shell(2, 3, 10, 10, 4, door=5+k % 2); s.box(5+k % 2, 1, 0, 5+k % 2, 1, 2, q['path']); t = s.gable(2, 6, 3, 10, 10, 'x' if k % 2 else 'z'); s.chimney(9, 2, 9, t+1)
    s.bed(3, 2, 9, 3, (14, 11, 13)[k % 3]); s.table(8, 2, 5); s.chair(9, 2, 5, 0); s.set(9, 2, 8, (mc('furnace'), (('minecraft:cardinal_direction', 'north'),))); s.set(3, 2, 4, mc('crafting_table')); s.set(3, 2, 5, (mc('barrel'), (('facing_direction', 1),))); s.box(5, 2, 6, 7, 2, 8, mc(('red_carpet', 'blue_carpet', 'green_carpet')[k % 3])); s.set(6, 4, 6, (LANT, (('hanging', True),))); s.set(3, 3, 5, mc('flower_pot'))
    s.flowerpotrow(3, 4, 2, 2); s.flowerpotrow(8, 9, 2, 2); [s.set(x, 2, z, q['fence']) for x in range(13) for z in (0, 13) if not 4 <= x <= 8 or z]; [s.set(x, 2, z, q['fence']) for z in range(14) for x in (0, 12)]
    if k == 2: s.box(1, 1, 11, 11, 1, 12, (mc('farmland'), (('moisturized_amount', 7),))); s.box(1, 2, 11, 11, 2, 12, (mc('carrots'), (('growth', 7),))); s.set(6, 1, 12, mc('water')); s.set(6, 2, 12, A)
    else: s.tree(11, 2, 12, 3, q['leaf']) if p == 'vale' else None; s.bushes(1, 1, 11, 12, 2, 24)
    door(s, 5+k % 2); return s
def smithy(p):
    s = T(17, 13, 14, p, 60); q = s.p; s.yard(0, 0, 16, 13); s.shell(8, 3, 15, 11, 4, door=11); s.gable(8, 6, 3, 15, 11, 'z'); s.box(1, 1, 3, 7, 1, 11, q['base']); [s.box(x, 2, z, x, 5, z, q['frame']) for x in (1, 7) for z in (3, 11)]; s.box(0, 6, 2, 8, 6, 12, SLAB[q['roof']]); s.box(1, 6, 3, 7, 6, 11, SOLIDROOF[q['roof']])
    s.box(2, 2, 9, 4, 2, 11, mc('stone_bricks')); s.set(3, 2, 10, mc('lava')); s.box(2, 3, 11, 4, 5, 11, mc('stone_bricks')); s.box(3, 6, 11, 3, 10, 11, mc('brick_block')); s.set(3, 11, 11, mc('campfire')); s.set(5, 2, 6, mc('anvil')); s.set(3, 2, 6, (mc('cauldron'), (('cauldron_liquid', 'water'), ('fill_level', 6)))); s.set(5, 2, 10, (mc('blast_furnace'), (('minecraft:cardinal_direction', 'north'),))); s.set(6, 2, 10, mc('smithing_table')); s.set(2, 2, 4, (mc('barrel'), (('facing_direction', 1),))); s.set(4, 5, 6, (LANT, (('hanging', True),)))
    s.bed(9, 2, 10, 3, 15); s.table(13, 2, 9); s.chair(14, 2, 9, 0); s.chest(14, 2, 10, 'town_smith', 0); s.set(11, 4, 7, (LANT, (('hanging', True),))); s.box(11, 1, 0, 11, 1, 2, q['path']); s.box(4, 1, 1, 10, 1, 1, q['path']); s.bushes(0, 0, 16, 2, 2, 14); door(s, 11); return s
def inn(p):
    s = T(19, 19, 18, p, 61); q = s.p; s.yard(0, 0, 18, 17); s.shell(2, 3, 16, 14, 4, door=8); s.box(3, 6, 4, 15, 6, 13, q['plank']); s.shell(2, 3, 16, 14, 4, y=7) ; s.box(2, 0, 3, 16, 1, 14, q['base']); s.box(3, 1, 4, 15, 1, 13, q['plank']); s.box(3, 6, 4, 15, 6, 13, q['plank'])
    s.shell_lower = None; y = 2; s.box(3, y, 4, 15, y+3, 13, A); s.walls(2, y, 3, 16, y+3, 14, q['wall']); [s.box(x, y, z, x, y+3, z, q['frame']) for x in (2, 6, 12, 16) for z in (3, 14)]; [s.box(x, y+1, z, x+1, y+1, z, mc('glass_pane')) for x in (4, 14) for z in (3, 14)]; [s.box(x, y+1, z, x, y+1, z+1, mc('glass_pane')) for x in (2, 16) for z in (6, 10)]; s.box(8, y, 3, 9, y+1, 3, A); s.box(8, 1, 0, 9, 1, 2, q['path']); [s.set(x, 1, 3, q['plank']) for x in (8, 9)]
    s.gable(2, 11, 3, 16, 14, 'x'); s.box(11, 2, 10, 15, 2, 10, q['plank']); s.set(12, 3, 10, mc('flower_pot')); [s.set(x, 2, 13, (mc('barrel'), (('facing_direction', 2),))) for x in (12, 13, 14, 15)]; [s.set(x, 3, 13, mc('bookshelf')) for x in (12, 15)]; [(s.table(x, 2, z), s.chair(x-1, 2, z, 1), s.chair(x+1, 2, z, 0)) for x, z in ((5, 6), (5, 10), (12, 6))]
    s.box(9, 2, 13, 10, 5, 13, mc('brick_block')); s.set(9, 2, 13, mc('campfire')); s.set(9, 3, 13, A); s.box(9, 4, 14, 9, 16, 14, mc('brick_block')); [s.set(x, 5, z, (LANT, (('hanging', True),))) for x, z in ((5, 8), (12, 8), (9, 6))]
    for i in range(5): s.set(3+i, 2+i, 13, st(mc(q['roof']+'_stairs'), 0)); s.box(3+i, 3+i, 13, 3+i, 6+(i > 1), 13, A) if i < 4 else None  # the way up
    s.box(3, 6, 13, 6, 6, 13, A); s.set(7, 6, 13, st(mc(q['roof']+'_stairs'), 0)); s.box(3, 6, 12, 6, 6, 12, q['plank']); [s.set(x, 7, 12, q['fence']) for x in range(3, 7)]; s.box(8, 7, 9, 15, 9, 9, q['wall']); s.box(11, 7, 9, 11, 8, 9, A); [s.bed(x, 7, 5, 2, c) for x, c in ((4, 14), (7, 11), (10, 13), (13, 1))]; [s.bed(x, 7, 12, 0, c) for x, c in ((10, 4), (14, 10))]; [s.set(x, 10, z, (LANT, (('hanging', True),))) for x, z in ((5, 8), (12, 7), (12, 11))]
    s.box(3, 5, 1, 3, 5, 2, q['frame']); s.set(3, 4, 1, (LANT, (('hanging', True),))); s.bushes(0, 0, 18, 2, 2, 14); door(s, 8); return s
def chapel(p):
    s = T(13, 24, 18, p, 62); q = s.p; s.yard(0, 0, 12, 17); s.shell(2, 5, 10, 16, 6, door=6); s.box(6, 2, 5, 6, 4, 5, A); s.gable(2, 8, 5, 10, 16, 'z'); s.box(4, 0, 2, 8, 14, 6, q['wall']); s.box(5, 2, 2, 7, 13, 6, A); s.box(5, 1, 2, 7, 1, 6, q['pave']); s.box(6, 2, 2, 6, 4, 2, A); [s.box(x, 0, z, x, 14, z, q['frame']) for x in (4, 8) for z in (2, 6)]; [s.box(*b, A) for b in ((5, 10, 2, 7, 12, 2), (5, 10, 6, 7, 12, 6), (4, 10, 3, 4, 12, 5), (8, 10, 3, 8, 12, 5))]; s.set(6, 13, 4, (LANT, (('hanging', True),))); s.set(6, 12, 4, (mc('bell'), (('attachment', 'hanging'),)))
    [s.disc(6, 15+i, 4, 3.2-i*.8, SOLIDROOF[q['roof']]) for i in range(4)]; s.box(6, 19, 4, 6, 21, 4, G); s.set(6, 22, 4, mc('sea_lantern')); s.box(6, 2, 6, 6, 4, 6, A)
    for z in (8, 10, 12): s.box(3, 2, z, 4, 2, z, st(mc(q['roof']+'_stairs'), 2)); s.box(8, 2, z, 9, 2, z, st(mc(q['roof']+'_stairs'), 2))
    s.box(6, 2, 7, 6, 2, 13, mc('yellow_carpet')); s.box(4, 2, 15, 8, 2, 15, TL); s.set(6, 3, 15, L); s.set(6, 2, 14, (mc('lectern'), (('minecraft:cardinal_direction', 'north'),))); s.box(5, 4, 16, 7, 6, 16, mc('yellow_stained_glass')); [s.set(6, 7, z, (LANT, (('hanging', True),))) for z in (8, 12)]; [s.set(x, 3, 15, mc('flower_pot')) for x in (4, 8)]; s.box(6, 1, 0, 6, 1, 4, q['path']); s.bushes(0, 0, 12, 4, 2, 20); door(s, 6); return s
def farm(p):
    s = T(17, 8, 17, p, 63); q = s.p; s.yard(0, 0, 16, 16); F = (mc('farmland'), (('moisturized_amount', 7),))
    for i, (x, c, gk) in enumerate(((2, 'wheat', 7), (6, 'carrots', 7), (10, 'potatoes', 7), (13, 'beetroot', 7))): s.box(x, 1, 3, x+1, 1, 13, F); s.box(x, 2, 3, x+1, 2, 13, (mc(c), (('growth', gk),)))
    s.box(4, 1, 3, 4, 1, 13, mc('water')); s.box(12, 1, 3, 12, 1, 13, mc('water')); s.box(8, 1, 0, 8, 1, 15, q['path']); [s.set(x, 2, z, q['fence']) for x in range(17) for z in (1, 15) if x != 8]; [s.set(x, 2, z, q['fence']) for z in range(1, 16) for x in (0, 16)]
    s.box(8, 2, 14, 8, 3, 14, q['fence']); s.box(7, 3, 14, 9, 3, 14, q['fence']); s.set(8, 4, 14, (mc('carved_pumpkin'), (('minecraft:cardinal_direction', 'north'),))); [s.lamp(x, 2, z) for x, z in ((8, 2),) if False]; [(s.box(x, 2, z, x, 3, z, q['fence']), s.set(x, 4, z, (LANT, (('hanging', False),)))) for x, z in ((0, 1), (16, 1), (0, 15), (16, 15), (0, 8), (16, 8), (9, 8))]; s.set(9, 2, 13, mc('composter')); door(s, 8); return s
def watch(p):
    s = T(11, 25, 12, p, 64); q = s.p; s.yard(0, 0, 10, 11); s.box(2, 0, 3, 8, 14, 9, q['base']); s.box(3, 2, 4, 7, 14, 8, A); s.box(3, 1, 4, 7, 1, 8, q['plank']); s.box(5, 2, 3, 5, 3, 3, A); [s.box(5, y, z, 5, y+1, z, mc('glass_pane')) for y in (6, 11) for z in (3, 9)]; [s.box(3, y, 4, 7, y, 8, q['plank']) for y in (5, 10, 15)]; s.box(7, 2, 8, 7, 15, 8, (mc('ladder'), (('facing_direction', 2),)))
    s.box(1, 15, 2, 9, 15, 10, q['plank']); s.box(3, 15, 4, 7, 15, 8, q['plank']); s.set(7, 15, 8, (mc('ladder'), (('facing_direction', 2),))); s.walls(1, 16, 2, 9, 16, 10, q['fence']); [s.box(x, 16, z, x, 18, z, q['frame']) for x in (1, 9) for z in (2, 10)]; y = 19; [s.walls(1-1+i, y+i, 2-1+i, 9+1-i, y+i, 10+1-i, SOLIDROOF[q['roof']]) for i in range(5)]; s.set(5, y+4, 6, L); s.set(5, 18, 6, (LANT, (('hanging', True),))); s.set(5, 18, 6, (mc('bell'), (('attachment', 'hanging'),))); s.set(5, 19, 6, q['frame']); s.box(0, 19, 1, 0, 19, 1, SOLIDROOF[q['roof']])
    [s.set(5, y, 6, (LANT, (('hanging', True),))) for y in (4, 9, 14)]; s.set(3, 2, 4, (mc('barrel'), (('facing_direction', 1),))); s.set(3, 2, 8, mc('fletching_table')); s.box(5, 1, 0, 5, 1, 2, q['path']); door(s, 5); return s
def park(p):
    s = T(15, 11, 15, p, 65); q = s.p; s.yard(0, 0, 14, 14); s.disc(7, 1, 8, 4, mc('water')); s.disc(7, 0, 8, 4, mc('sea_lantern')); s.disc(7, 1, 8, 5, q['base'], 4.5); s.box(7, 1, 0, 7, 1, 2, q['path']); [s.tree(x, 2, z, 4, q['leaf']) for x, z in ((2, 12), (12, 12), (2, 3))]; s.set(12, 2, 3, st(mc(q['roof']+'_stairs'), 1)); s.set(12, 2, 4, st(mc(q['roof']+'_stairs'), 1)); s.lamp(10, 2, 2); s.bushes(0, 0, 14, 14, 2, 90); [s.set(x, 2, z, mc('waterlily')) for x, z in ((6, 7), (8, 10), (9, 7))]; door(s, 7); return s
def ring(p):
    """where people settle who is stronger"""
    s = T(23, 9, 23, p, 66); q = s.p; s.yard(0, 0, 22, 22); c = 11; s.disc(c, 1, c, 10, q['base']); s.disc(c, 1, c, 7, mc('sand') if p == 'vale' else mc('smooth_red_sandstone')); s.disc(c, 1, c, 7, q['pave'], 6.6); s.disc(c, 1, c, 2, 'gs:celestial_trim', 1.6)
    for i in range(20): a = i*TAU/20; x, z = round(c+math.sin(a)*9), round(c-math.cos(a)*9); s.set(x, 2, z, st(mc(q['roof']+'_stairs'), (0 if x < c else 1) if abs(x-c) > abs(z-c) else (2 if z < c else 3))) if abs(x-c) > 2 or z > c else None
    [s.lamp(x, 2, z, 4) for x, z in ((3, 3), (19, 3), (3, 19), (19, 19))]; [(s.box(x, 2, z, x, 4, z, q['frame']), s.set(x, 5, z, mc(w))) for (x, z), w in zip(((c-3, 2), (c+3, 2)), q['wool'])]; s.box(c, 1, 0, c, 1, 4, q['path']); s.set(c+8, 2, c-7, (mc('barrel'), (('facing_direction', 1),))); s.set(c-8, 2, c-7, mc('hay_block')); door(s, c); return s
def hall(p):
    """the elder's house: long tables and a map of everywhere they have never been"""
    s = T(17, 17, 20, p, 67); q = s.p; s.yard(0, 0, 16, 19); s.shell(2, 4, 14, 17, 5, door=7); s.gable(2, 7, 4, 14, 17, 'z'); s.box(7, 1, 0, 8, 1, 3, q['path']); s.box(7, 2, 6, 8, 2, 14, mc('red_carpet')); s.box(6, 1, 15, 9, 1, 16, TL); s.set(7, 2, 16, st(mc('quartz_stairs'), 2)); s.set(8, 2, 16, st(mc('quartz_stairs'), 2)); [s.box(x, 2, 7, x, 2, 12, q['plank']) for x in (5, 10)]; [(s.set(4, 2, z, st(mc(q['roof']+'_stairs'), 1)), s.set(11, 2, z, st(mc(q['roof']+'_stairs'), 0))) for z in range(7, 13, 2)]; [s.box(x, 2, 16, x, 4, 16, mc('bookshelf')) for x in (3, 4, 12, 13)]; s.set(3, 2, 14, mc('cartography_table')); s.set(13, 2, 14, (mc('lectern'), (('minecraft:cardinal_direction', 'west'),))); s.chest(12, 2, 5, 'town_hall', 0); [s.set(x, 6, z, (LANT, (('hanging', True),))) for x in (5, 10) for z in (7, 12)]; [s.box(x, 2, 3, x, 5, 3, q['frame']) for x in (5, 10)]; s.box(5, 6, 3, 10, 6, 3, SLAB[q['roof']]); s.bushes(0, 0, 16, 2, 2, 16); door(s, 7); return s
def camp(p):
    """for the edge of the village: somebody passing through"""
    s = T(13, 8, 12, p, 68); q = s.p; s.yard(0, 0, 12, 11); s.set(6, 2, 5, mc('campfire')); [s.set(x, 2, z, (q['log'], (('pillar_axis', a),))) for x, z, a in ((4, 5, 'z'), (8, 5, 'z'), (6, 7, 'x'))]
    for x0, w in ((1, 0), (8, 2)): [(s.box(x0+i, 2+i, 7, x0+i, 2+i, 10, mc(q['wool'][w])), s.box(x0+4-i, 2+i, 7, x0+4-i, 2+i, 10, mc(q['wool'][w]))) for i in range(3)] if x0+4 < 13 else None
    s.bed(3, 2, 8, 0, 12); s.set(10, 2, 9, (mc('barrel'), (('facing_direction', 1),))); s.box(6, 1, 0, 6, 1, 3, q['path']); s.set(2, 2, 3, q['fence']); s.set(2, 3, 3, (LANT, (('hanging', False),))); s.set(10, 2, 3, q['fence']); s.set(10, 3, 3, (LANT, (('hanging', False),))); door(s, 6); return s
HOUSES = {'cottage_a': (lambda p: cottage(p, 0), 5), 'cottage_b': (lambda p: cottage(p, 1), 5), 'cottage_c': (lambda p: cottage(p, 2), 4), 'smithy': (smithy, 3), 'inn': (inn, 3), 'chapel': (chapel, 3), 'farm': (farm, 4), 'watch': (watch, 2), 'park': (park, 2), 'ring': (ring, 3), 'hall': (hall, 2), 'camp': (camp, 2)}
def build():
    out = {}
    for p in PAL:
        out[f'town_{p}/center'] = center(p); out[f'town_{p}/street_a'] = street(p, 0); out[f'town_{p}/street_b'] = street(p, 1)
        for k, (f, _) in HOUSES.items(): out[f'town_{p}/{k}'] = f(p)
    return {k: (s, 'town') for k, s in out.items()}
