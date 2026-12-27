"""The dungeons below the world: eight kinds of room in three looks. Every room is 25 x 25 with a doorway in the middle of each side, so any room fits next to any other.
The floor is at height 4 (people stand at 5). Doorways are built shut; systems/dungeon.js opens the ones that are needed."""
import math
from structs import S, A, TL, L, st, TAU
mc = lambda n: 'minecraft:'+n
N, F, H = 25, 4, 17
LOOK = {
 'crypt': dict(wall=[(mc('stone_bricks'), 6), (mc('mossy_stone_bricks'), 3), (mc('cracked_stone_bricks'), 2)], base=mc('deepslate_bricks'), floor=[(mc('polished_andesite'), 5), (mc('stone_bricks'), 3), (mc('mossy_cobblestone'), 1)], way=mc('polished_deepslate'), trim=mc('chiseled_stone_bricks'), post=(mc('bone_block'), (('pillar_axis', 'y'),)), stair=mc('stone_brick_stairs'), roof=mc('deepslate_tiles'), glow=mc('ochre_froglight'), deep=mc('magma'), pit=mc('deepslate_bricks'), plug=mc('chiseled_deepslate')),
 'gaol': dict(wall=[(mc('polished_blackstone_bricks'), 7), (mc('cracked_polished_blackstone_bricks'), 2), (mc('gilded_blackstone'), .25)], base=mc('polished_blackstone'), floor=[(mc('deepslate_tiles'), 6), (mc('cracked_deepslate_tiles'), 1)], way=mc('polished_basalt'), trim=mc('chiseled_polished_blackstone'), post=mc('polished_blackstone_bricks'), stair=mc('polished_blackstone_brick_stairs'), roof=mc('blackstone'), glow=mc('shroomlight'), deep=mc('lava'), pit=mc('blackstone'), plug=mc('chiseled_polished_blackstone')),
 'abyss': dict(wall=[('gs:void_brick', 8), (mc('crying_obsidian'), .5), (mc('obsidian'), 1)], base='gs:void_tile', floor=[('gs:void_tile', 6), (mc('purpur_block'), 1)], way=mc('end_bricks'), trim=mc('purpur_block'), post=(mc('purpur_pillar'), (('pillar_axis', 'y'),)), stair=mc('purpur_stairs'), roof='gs:void_brick', glow='gs:void_lamp', deep=mc('magma'), pit=mc('obsidian'), plug=mc('amethyst_block')),
}
class R(S):
    def __init__(s, look, w=N, h=H, seed=1): super().__init__(w, h, w, 700+seed); s.k = LOOK[look]; s.look = look; s.buried = True; s.ground = F; s.w = w; s.c = w//2
    def mix(s, L):
        b, q = zip(*L); t = sum(q); return lambda *a: b[int(s.r.choice(len(b), p=[x/t for x in q]))]
    def shell(s):
        k, w, h, c = s.k, s.w-1, s.d[1]-1, s.c; W, FL = s.mix(k['wall']), s.mix(k['floor']); s.box(0, 0, 0, w, h, w, A)
        for x in range(w+1):
            for z in range(w+1):
                s.set(x, F, z, FL()); s.box(x, 0, z, x, F-1, z, k['pit']); s.box(x, h-1, z, x, h, z, k['roof'])
                if x in (0, w) or z in (0, w): [s.set(x, y, z, k['base'] if y < F+2 or y == h-2 else W()) for y in range(F, h)]
        s.box(c-1, F, 1, c+1, F, w-1, k['way']); s.box(1, F, c-1, w-1, F, c+1, k['way'])
        for i in range(4, w-2, 6):  # ribs along the walls, with a brace under the ceiling
            if abs(i-c) < 3: continue
            for x, z, d in ((1, i, 1), (w-1, i, 0), (i, 1, 3), (i, w-1, 2)): s.box(x, F+1, z, x, h-2, z, k['post']); s.set(x, F+1, z, k['trim']); dx, dz = ((1, 0), (-1, 0), (0, 1), (0, -1))[(1, 0, 3, 2).index(d)]; s.set(x+dx, h-2, z+dz, st(k['stair'], d, 1)); s.set(x+dx, h-3, z+dz, A)
        for i in range(4, w-2, 8): s.box(1, h-2, i, w-1, h-2, i, k['base'])  # ceiling beams
        for a in range(4): s.gate(a); s.lamp(a)
        return s
    def side(s, a, u, d):
        """u along the wall from its middle, d in from it. Sides: 0 = z0, 1 = z1, 2 = x0, 3 = x1."""
        c, w = s.c, s.w-1; return ((c+u, d), (c+u, w-d), (d, c+u), (w-d, c+u))[a]
    def gate(s, a):
        k = s.k
        for u in range(-3, 4):
            for y in range(F+1, F+7):
                x, z = s.side(a, u, 0); x2, z2 = s.side(a, u, 1); fr = abs(u) in (2, 3) and y < F+6 or y == F+5 and abs(u) < 3 or y == F+6 and abs(u) < 2
                if abs(u) < 2 and y < F+5: s.set(x, y, z, k['plug'] if u == 0 or y == F+4 else k['base'])
                elif fr: s.set(x, y, z, k['trim'] if abs(u) == 2 else k['base']); s.set(x2, y, z2, k['post'] if abs(u) == 2 and y < F+5 else k['trim'] if y >= F+5 else A)
    def lamp(s, a): [s.set(*(lambda q: (q[0], F+4, q[1]))(s.side(a, u, 1)), s.k['glow']) for u in (-3, 3)]
    def pillar(s, x, z, h=None, big=True):
        k = s.k; t = s.d[1]-2 if h is None else F+h
        if big: s.box(x-1, F+1, z-1, x+1, F+1, z+1, k['trim']); s.box(x-1, t, z-1, x+1, t, z+1, k['trim']) if h is None else None
        s.box(x, F+1, z, x, t, z, k['post']); [s.box(x+a, F+2, z+b, x+a, t-1, z+b, k['wall'][0][0]) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))] if big and h is None else None
    def tomb(s, x, z, ax): dx, dz = (1, 0) if ax else (0, 1); s.box(x-dx, F+1, z-dz, x+dx, F+1, z+dz, s.k['base']); s.box(x-dx, F+2, z-dz, x+dx, F+2, z+dz, s.k['trim'])
    def cell(s, x0, z0, x1, z1): s.walls(x0, F+1, z0, x1, F+5, z1, mc('iron_bars')); s.box(x0, F+6, z0, x1, F+6, z1, s.k['trim']); s.set((x0+x1)//2, F+1, (z0+z1)//2, mc('hay_block') if s.look == 'gaol' else mc('bone_block'))
    def spill(s, n, blocks):
        """small things lying about; never on the way between the doors"""
        for _ in range(n):
            x, z = (int(v) for v in s.r.integers(2, s.w-2, 2))
            if min(abs(x-s.c), abs(z-s.c)) > 2 and s.pal[s.g[x, F+1, z]][0] == A and s.pal[s.g[x, F, z]][0] != A: s.set(x, F+1, z, blocks[int(s.r.integers(len(blocks)))])
    def dress(s):
        if s.look == 'crypt':
            s.spill(14, [mc('bone_block'), mc('web'), mc('web'), mc('brown_mushroom'), mc('candle')])
            for a, b in ((2, 2), (2, s.w-3), (s.w-3, 2), (s.w-3, s.w-3)): [s.set(a+i, s.d[1]-3-j, b+q, mc('web')) for i, j, q in ((0, 0, 0), (0, 1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1)) if s.r.random() < .8]
        elif s.look == 'gaol':
            for _ in range(9): x, z = (int(v) for v in s.r.integers(3, s.w-3, 2)); n = int(s.r.integers(1, 4)); [s.set(x, s.d[1]-3-i, z, (mc('iron_chain'), (('pillar_axis', 'y'),))) for i in range(n) if s.pal[s.g[x, s.d[1]-3-i, z]][0] == A]
            s.spill(8, [mc('hay_block'), (mc('barrel'), (('facing_direction', 1),)), mc('iron_bars')])
        else: s.spill(12, [mc('amethyst_cluster'), mc('amethyst_block'), mc('chorus_flower') if False else mc('purpur_block'), mc('amethyst_cluster')])
        return s
def start(k):
    s = R(k, seed=1).shell(); c = s.c; [s.pillar(x, z) for x in (6, 18) for z in (6, 18)]; s.disc(c, F, c, 4, s.k['trim']); s.disc(c, F, c, 2, s.k['glow'], 1.6); s.set(c, F+1, c, 'gs:dungeon_gate'); [s.set(c+x, F+1, c+z, st(s.k['stair'], d)) for x, z, d in ((-1, 0, 0), (1, 0, 1), (0, -1, 2), (0, 1, 3))]
    [s.tomb(x, z, 1) for x in (4, 20) for z in (3, 21)] if k == 'crypt' else [s.cell(x, z, x+3, z+3) for x in (2, 19) for z in (2, 19)] if k == 'gaol' else [s.box(x, F+1, z, x, F+3, z, mc('amethyst_block')) for x in (3, 21) for z in (3, 21)]; return s.dress()
def hall(k):
    s = R(k, seed=2).shell(); [s.pillar(x, z) for x in (6, 18) for z in (5, 12-3, 15, 19) if abs(z-12) > 1]; s.disc(s.c, F, s.c, 6, s.k['trim'], 5.5); [s.tomb(x, z, 0) for x in (3, 21) for z in (6, 18)] if k == 'crypt' else None; return s.dress()
def den(k):
    s = R(k, seed=3).shell()
    for i, (x, z) in enumerate(((2, 2), (2, 7), (18, 2), (18, 7), (2, 14), (2, 19), (18, 14), (18, 19))):
        if k == 'gaol': s.cell(x, z, x+4, z+3)
        elif k == 'crypt': s.tomb(x+2, z+1, 1); s.set(x+3, F+3, z+1, mc('web')); s.set(x+1, F+1, z+2, mc('web'))
        else: h = 2+i % 4*2; s.box(x+2, F+1, z+1, x+2, F+h, z+1, mc('amethyst_block')); s.set(x+2, F+h+1, z+1, mc('amethyst_cluster')); s.box(x+1, F+1, z+1, x+3, F+1, z+2, s.k['trim'])
    return s.dress()
def pit(k):
    """no floor: a ledge at each door, an island in the middle, and stones to jump on. A rim along the walls stays, broken in the corners."""
    s = R(k, seed=4).shell(); w, c = s.w-1, s.c; s.box(1, 1, 1, w-1, F, w-1, A); s.box(1, 0, 1, w-1, 0, w-1, s.k['pit']); s.box(1, 1, 1, w-1, 1, w-1, s.k['deep']); 
    def slab(x0, z0, x1, z1): s.box(x0, F, z0, x1, F, z1, s.k['way']); s.box(x0+(x1 > x0), F-1, z0+(z1 > z0), x1-(x1 > x0), F-1, z1-(z1 > z0), s.k['pit'])
    slab(c-3, c-3, c+3, c+3); [s.box(c+a, 1, c+b, c+a, F-2, c+b, s.k['pit']) for a in (-1, 0, 1) for b in (-1, 0, 1)]
    for a in range(4):
        q = [s.side(a, u, d) for u, d in ((-2, 1), (2, 2))]; slab(*q[0], *q[1]) if q[0][0] <= q[1][0] and q[0][1] <= q[1][1] else slab(min(q[0][0], q[1][0]), min(q[0][1], q[1][1]), max(q[0][0], q[1][0]), max(q[0][1], q[1][1]))
        x, z = s.side(a, (-1, 1, 1, -1)[a], 5); s.box(x-(a < 2), F, z-(a > 1), x, F, z, s.k['trim']); s.box(x, 1, z, x, F-1, z, s.k['post']); x, z = s.side(a, (1, -1, -1, 1)[a], 7); s.box(x, F, z, x+(a < 2), F, z+(a > 1), s.k['trim'])
    [(s.box(x, 1, z, x, s.d[1]-3, z, s.k['post']), s.set(x, F+3, z, s.k['glow'])) for x in (5, 19) for z in (5, 19)]; s.disc(c, F, c, 1, s.k['glow'], .6); return s
def seals(k):
    """three seals to stand on, and a floor that objects"""
    s = R(k, seed=5).shell(); c = s.c
    for i in range(3): q = i/3*TAU; x, z = round(c+math.sin(q)*8), round(c+math.cos(q)*8); s.disc(x, F, z, 1.4, s.k['trim']); s.set(x, F, z, s.k['glow'])
    s.disc(c, F, c, 3, s.k['base'], 2.5); return s
def memory(k):
    s = R(k, seed=6).shell(); c = s.c; s.disc(c, F, c, 8, s.k['base'], 7.5); s.disc(c, F, c, 2, s.k['trim'], 1.6); [s.pillar(x, z) for x in (4, 20) for z in (4, 20)]
    for i in range(4): q = i/4*TAU+.78; s.disc(round(c+math.sin(q)*5.2), F, round(c+math.cos(q)*5.2), 1, s.k['trim'])
    return s
def vault(k):
    s = R(k, seed=7).shell(); c = s.c; [s.pillar(x, z) for x in (5, 19) for z in (5, 19)]; s.disc(c, F, c, 7, mc('gold_block'), 6.6)
    for x, z in ((c, c-5), (c-5, c+3), (c+5, c+3)): s.box(x-1, F, z-1, x+1, F, z+1, mc('gold_block')); s.set(x, F+1, z, s.k['trim'])
    [s.set(int(x), F+1, int(z), mc('gold_block') if s.r.random() < .4 else mc('raw_gold_block')) for x, z in s.r.integers(3, 22, (16, 2)) if min(abs(x-c), abs(z-c)) > 6]; return s.dress()
def boss(k):
    w = 49; s = R(k, w, 26, seed=8).shell(); c = s.c; W = s.mix(s.k['wall'])
    s.disc(c, F, c, 21, s.k['base'], 20.4); s.disc(c, F, c, 14, s.k['trim'], 13.5); s.disc(c, F, c, 5, s.k['trim'], 4.5); s.disc(c, F, c, 1, s.k['glow'])
    for i in range(12): q = (i+.5)*TAU/12; s.pillar(round(c+math.sin(q)*21), round(c-math.cos(q)*21))
    if k == 'crypt':
        for i in range(8): q = i*TAU/8; [s.set(round(c+math.sin(q)*r), s.d[1]-3-(r > 16), round(c+math.cos(q)*r), mc('web')) for r in range(4, 21, 1)]
        for r in (7, 13, 19): [s.set(round(c+math.sin(j*TAU/60)*r), s.d[1]-3, round(c+math.cos(j*TAU/60)*r), mc('web')) for j in range(60)]
        [s.disc(x, y, z, 1.6-(y > F+2)*.6, mc('white_wool')) for x, z in ((4, 4), (44, 4), (4, 44), (44, 44), (4, 24), (44, 24)) for y in range(F+1, F+4)]
    elif k == 'gaol': [s.cell(x, z, x+4, z+4) for x in (2, 42) for z in (2, 9, 35, 42)]; [s.box(x, s.d[1]-10, z, x, s.d[1]-3, z, (mc('iron_chain'), (('pillar_axis', 'y'),))) for x, z in ((14, 14), (34, 14), (14, 34), (34, 34), (24, 12), (24, 36))]
    else:
        for i in range(9): q = i*TAU/9+.2; x, z = round(c+math.sin(q)*17.5), round(c-math.cos(q)*17.5); s.box(x, s.d[1]-4-i % 3*2, z, x, s.d[1]-3, z, mc('amethyst_block'))
        s.disc(c, s.d[1]-2, c, 9, mc('sea_lantern'), 8.6)
    return s
ROOMS = {f.__name__: f for f in (start, hall, den, pit, seals, memory, vault, boss)}
def build(): return {f'dungeon_{k}_{n}': (f(k), {'crypt': 'crypt', 'gaol': 'gaol', 'abyss': 'void'}[k]) for k in LOOK for n, f in ROOMS.items()}
