"""Procedural architecture -> .mcstructure. White stone, gold trim, teal roofs; ruins are the same buildings, broken."""
import math, os
import numpy as np, json
from content import BP
from nbt import Byte, Long, TList as _TL, dump
TList = lambda t, items: _TL(items, t)
V = (1 << 24) | (26 << 16) | (70 << 8)
A = 'minecraft:air'
def st(b, d, up=0): return (b, (('upside_down_bit', bool(up)), ('weirdo_direction', d)))
QS = 'minecraft:quartz_stairs'; SB = 'minecraft:stone_brick_stairs'
M, TL, P, L, RF, G, VB, VT = ('gs:'+x for x in ('celestial_brick', 'celestial_tile', 'celestial_pillar', 'celestial_lamp', 'celestial_roof', 'celestial_trim', 'void_brick', 'void_tile'))
GL, W, GR, DI, SN, CB, MC, SBK, MSB, CSB, LF = ('minecraft:'+x for x in ('light_blue_stained_glass', 'water', 'grass_block', 'dirt', 'stone', 'cobblestone', 'mossy_cobblestone', 'stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks', 'cherry_leaves'))
LOG, PL, FEN, LAN, BS, CAR, GLD, QZ, SMQ = 'minecraft:cherry_log', 'minecraft:oak_planks', 'minecraft:oak_fence', 'minecraft:sea_lantern', 'minecraft:bookshelf', 'minecraft:red_carpet', 'minecraft:gold_block', 'minecraft:quartz_block', 'minecraft:smooth_quartz'
def altar(site): return ('gs:divine_altar', (('gs:site', site), ('gs:spent', False)))
SITES = ['ancient_altar', 'hidden_shrine', 'fallen_village', 'ruined_city', 'forgotten_temple', 'celestial_gateway', 'god_fortress', 'divine_dungeon', 'realm_altar']
KNOWN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'blocks.json')))['blocks']  # every block of the game with its states, as the server lists them
class S:
    def __init__(s, w, h, l, seed=1): s.d = (w, h, l); s.g = np.full((w, h, l), -1, int); s.pal, s.ix, s.be = [], {}, {}; s.r = np.random.default_rng(seed)
    def i(s, b):
        if b is None: return -1
        b = (b, ()) if isinstance(b, str) else b
        if b not in s.ix: s.ix[b] = len(s.pal); s.pal.append(b)
        return s.ix[b]
    def set(s, x, y, z, b):
        x, y, z = int(x), int(y), int(z)
        if 0 <= x < s.d[0] and 0 <= y < s.d[1] and 0 <= z < s.d[2]: s.g[x, y, z] = s.i(b)
    def box(s, x0, y0, z0, x1, y1, z1, b): x0, x1 = sorted((int(x0), int(x1))); y0, y1 = sorted((int(y0), int(y1))); z0, z1 = sorted((int(z0), int(z1))); s.g[max(0, x0):x1+1, max(0, y0):y1+1, max(0, z0):z1+1] = s.i(b)
    def walls(s, x0, y0, z0, x1, y1, z1, b): [s.box(*q, b) for q in ((x0, y0, z0, x1, y1, z0), (x0, y0, z1, x1, y1, z1), (x0, y0, z0, x0, y1, z1), (x1, y0, z0, x1, y1, z1))]
    def disc(s, cx, y, cz, r, b, r0=0):
        for x in range(int(cx-r), int(cx+r)+1):
            for z in range(int(cz-r), int(cz+r)+1):
                q = math.hypot(x-cx, z-cz)
                if r0 <= q <= r+.35: s.set(x, y, z, b(x, z) if callable(b) else b)
    def chest(s, x, y, z, table, d=2): s.set(x, y, z, ('minecraft:chest', (('minecraft:cardinal_direction', ('south', 'west', 'north', 'east')[d]),))); s.be[(x, y, z)] = {'id': 'Chest', 'LootTable': f'loot_tables/gs/{table}.json', 'LootTableSeed': Long(0), 'isMovable': Byte(1)}
    # --- vocabulary
    def column(s, x, y, z, h, big=False, b=P, cap=True):
        if big: s.box(x-1, y, z-1, x+1, y, z+1, G if b == P else b); s.box(x, y+1, z, x, y+h-2, z, b); [s.box(x+a, y+1, z+c, x+a, y+h-2, z+c, b) for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        else: s.box(x, y, z, x, y+h-1, z, b); s.set(x, y, z, TL if b == P else b)
        if cap: [s.set(x+a*(2 if big else 1), y+h-1, z+c*(2 if big else 1), st(QS if b == P else SB, d, 1)) for a, c, d in ((-1, 0, 0), (1, 0, 1), (0, -1, 2), (0, 1, 3))]; s.box(x-big, y+h-1, z-big, x+big, y+h-1, z+big, G if b == P else b)
    def ring_columns(s, cx, y, cz, r, n, h, **k): [s.column(round(cx+math.sin(i*TAU/n)*r), y, round(cz-math.cos(i*TAU/n)*r), h, **k) for i in range(n)]
    def dome(s, cx, y, cz, r, b=RF, rib=G, sq=1.):
        for dy in range(int(r*sq)+1):
            q = r*math.sqrt(max(0, 1-(dy/(r*sq))**2)); q2 = r*math.sqrt(max(0, 1-((dy+1)/(r*sq))**2)) if dy+1 <= r*sq else 0
            for x in range(int(cx-r), int(cx+r)+1):
                for z in range(int(cz-r), int(cz+r)+1):
                    e = math.hypot(x-cx, z-cz)
                    if min(q2-1, q-1) < e <= q+.35: s.set(x, y+dy, z, rib if (x == cx or z == cz) and r > 3 else b)
        s.box(cx, y+int(r*sq), cz, cx, y+int(r*sq)+3, cz, G); s.set(cx, y+int(r*sq)+4, cz, LAN)
    def hip(s, x0, y, z0, x1, z1, b=RF):
        while x0 <= x1 and z0 <= z1: s.walls(x0, y, z0, x1, y, z1, b); x0, x1, z0, z1, y = x0+1, x1-1, z0+1, z1-1, y+1
        return y
    def spire(s, x, y, z, r, h):
        for i in range(h): q = r*(1-i/h); s.disc(x, y+i, z, q, RF if i % 5 else G)
        s.box(x, y+h, z, x, y+h+2, z, G)
    def tower(s, x, y, z, r, h, roof=8):
        s.disc(x, y, z, r+1, TL)
        for i in range(1, h): s.disc(x, y+i, z, r, M if i % 6 else TL, r-1)
        for a, c in ((r, 0), (-r, 0), (0, r), (0, -r)):
            for yy in range(3, h-2, 6): s.box(x+a, y+yy, z+c, x+a, y+yy+2, z+c, GL)
        s.disc(x, y+h, z, r+1, G); s.disc(x, y+h+1, z, r+1, st(QS, 0), r+.6); s.spire(x, y+h+1, z, r+.6, roof); s.set(x, y+h-1, z, L)
    def island(s, cx, y, cz, r, depth, top=GR, seed=0):
        for dy in range(depth):
            q = r*(1-(dy/depth)**1.6)
            for x in range(int(cx-r), int(cx+r)+1):
                for z in range(int(cz-r), int(cz+r)+1):
                    a = math.atan2(z-cz, x-cx); wob = math.sin(a*3+seed)*1.3+math.sin(a*7+seed*2)*.7
                    if math.hypot(x-cx, z-cz) <= q+wob*(1 if dy else .8)-.8*(dy > 0)*s.r.random(): s.set(x, y-dy, z, top if dy == 0 else DI if dy < 3 else (SN if s.r.random() < .8 else 'minecraft:andesite'))
    def tree(s, x, y, z, h=5, leaf=LF): s.box(x, y, z, x, y+h, z, LOG); [s.disc(x, y+h-1+dy, z, q, leaf, .5 if dy < 2 else 0) for dy, q in ((0, 2.6), (1, 3), (2, 2.2), (3, 1.2))]
    def lampost(s, x, y, z, h=4): s.set(x, y, z, TL); s.box(x, y+1, z, x, y+h-1, z, P); s.set(x, y+h, z, L); s.set(x, y+h+1, z, 'minecraft:quartz_slab')
    def flowers(s, x0, z0, x1, z1, y, n):
        for _ in range(n):
            x, z = int(s.r.integers(x0, x1+1)), int(s.r.integers(z0, z1+1))
            if s.g[x, y, z] == -1 or s.pal[s.g[x, y, z]][0] == A:
                if s.g[x, y-1, z] >= 0 and s.pal[s.g[x, y-1, z]][0] == GR: s.set(x, y, z, 'minecraft:'+str(s.r.choice(['azure_bluet', 'allium', 'oxeye_daisy', 'white_tulip', 'pink_tulip', 'short_grass', 'short_grass'])))
    def ruin(s, amt=.25, top=.5, moss=True):
        """time does the rest: upper blocks go missing, brick cracks, moss climbs"""
        w, h, l = s.d; swap = {M: (SBK, CSB, MSB), TL: (SBK, 'minecraft:chiseled_stone_bricks', MSB), P: ('minecraft:polished_andesite',)*3, RF: ('minecraft:deepslate_tiles', 'minecraft:cracked_deepslate_tiles', MC), G: ('minecraft:polished_andesite', CB, G)}
        ph = s.r.random(4)*6
        for x in range(w):
            for z in range(l):
                cut = h*(top+.32*math.sin(x*.27+ph[0])*math.sin(z*.23+ph[1])+.12*math.sin(x*.9+z*.7))
                for y in range(h):
                    k = s.g[x, y, z]
                    if k < 0 or s.pal[k][0] == A or (x, y, z) in s.be: continue
                    n = s.pal[k][0]
                    if n.startswith(('gs:divine', 'gs:lore', 'gs:gate', 'gs:temple')): continue
                    if y > cut or (y > 2 and s.r.random() < amt*.25): s.g[x, y, z] = s.i(A); continue
                    if n in swap: q = s.r.random(); s.g[x, y, z] = s.i(swap[n][0 if q < .5 else 1 if q < .75 else 2])
                    elif n == QS: s.g[x, y, z] = s.i((SB, s.pal[k][1]))
                    elif n in (GL, L): s.g[x, y, z] = s.i(A if s.r.random() < .8 else n)
    def joinup(s):
        """fences, panes, bars and walls reach for their neighbours; the game only works this out for blocks placed by hand"""
        w, h, l = s.d; nm = [p[0].split(':')[1] for p in s.pal]; kind = lambda n: 'fence' if n.endswith('_fence') else 'pane' if n.endswith('pane') or n.endswith('_bars') else 'wall' if n.endswith('_wall') else None; full = lambda n: not any(x in n for x in ('air', 'leaves', 'lantern', 'carpet', 'slab', 'stairs', 'door', 'fence_gate', 'grass_p', 'water', 'torch', 'flower', 'chest', 'ladder', 'light_block', 'campfire', 'barrel', 'pumpkin', 'melon', 'short', 'pot', 'tulip', 'bluet', 'daisy', 'allium', 'jigsaw', 'bed', 'lectern', 'anvil', 'cauldron', 'chain', 'bell', 'rod', 'candle', 'skull', 'vine', 'cluster', 'wheat', 'carrots', 'potatoes', 'beetroot'))
        K = [kind(n) for n in nm]; F = [full(n) and not k for n, k in zip(nm, K)]; g0 = s.g.copy()
        for x, y, z in np.argwhere(np.isin(s.g, [i for i, k in enumerate(K) if k])) if any(K) else ():
            i = g0[x, y, z]; q = dict(s.pal[i][1]); near = {}
            for d, a, c in (('west', -1, 0), ('east', 1, 0), ('north', 0, -1), ('south', 0, 1)):
                X, Z = x+a, z+c; j = g0[X, y, Z] if 0 <= X < w and 0 <= Z < l else -1; near[d] = bool(j >= 0 and (K[j] == K[i] or F[j] or {K[i], K[j]} == {'pane', 'wall'}))
            if K[i] == 'wall': q.update({f'wall_connection_type_{d}': 'short' if v else 'none' for d, v in near.items()}); q['wall_post_bit'] = not ((near['west'] and near['east']) != (near['north'] and near['south']) and sum(near.values()) == 2)
            else: q.update({f'minecraft:connection_{d}': v for d, v in near.items()})
            s.g[x, y, z] = s.i((s.pal[i][0], tuple(sorted(q.items()))))
    def check(s, name):
        for n, stt in s.pal:
            if n.startswith('gs:'): continue
            d = KNOWN.get(n.split(':')[1]); assert d is not None, (name, 'no such block', n); assert all(k in d for k, _ in stt), (name, n, stt, d)
    def save(s, name):
        s.joinup(); s.check(name); w, h, l = s.d; B = []
        for n, stt in s.pal: B.append({'name': n, 'states': {k: (Byte(int(v)) if isinstance(v, bool) else v) for k, v in stt}, 'version': V})
        e = {str((x*h+y)*l+z): {'block_entity_data': {**d, 'x': x, 'y': y, 'z': z}} for (x, y, z), d in s.be.items()}
        flat = s.g.reshape(-1).tolist(); o = {'format_version': 1, 'size': TList(3, [w, h, l]), 'structure': {'block_indices': TList(9, [TList(3, flat), TList(3, [-1]*len(flat))]), 'entities': TList(10, []), 'palette': {'default': {'block_palette': TList(10, B), 'block_position_data': e}}}, 'structure_world_origin': TList(3, [0, 0, 0])}
        os.makedirs(os.path.dirname(f'{BP}/structures/gs/{name}'), exist_ok=True); open(f'{BP}/structures/gs/{name}.mcstructure', 'wb').write(dump(o, ''))
TAU = 2*math.pi
# ---------------------------------------------------------------- divine realm: 35x35 plots, floor at y=14
Y = 14; C = 17
def plot(r, seed, top=GR, H=52): s = S(35, H, 35, seed); s.box(0, Y+1, 0, 34, H-1, 34, A); s.island(C, Y, C, r, 14, top, seed); return s
def plaza(lv=1):
    s = S(43, 40, 43, 3); c = 21; s.box(0, Y+1, 0, 42, 39, 42, A); s.island(c, Y, c, 20, 14, GR, 3); s.disc(c, Y, c, 15, lambda x, z: TL if (abs(x-c) == abs(z-c) or x == c or z == c) else M if (x+z) % 2 else SMQ); s.disc(c, Y, c, 15, G, 14.6)
    s.disc(c, Y+1, c, 5, st(QS, 0), 4.6); s.disc(c, Y+1, c, 5, 'minecraft:quartz_slab', 4.4); s.disc(c, Y+1, c, 4, W); s.disc(c, Y, c, 4, LAN); s.box(c, Y+1, c, c, Y+5, c, P); s.disc(c, Y+4, c, 1.2, G); s.set(c, Y+6, c, L); s.set(c, Y+7, c, G)
    [s.lampost(round(c+math.sin(i*TAU/8+TAU/16)*13), Y+1, round(c-math.cos(i*TAU/8+TAU/16)*13), 5) for i in range(8)]; [s.tree(x, Y+1, z) for x, z in ((6, 12), (36, 12), (6, 30), (36, 30))]; s.flowers(1, 1, 41, 41, Y+1, 160)
    s.set(c, Y+1, c+9, altar(8)); return s
def palace(lv):
    s = plot(16, 11, GR, 62); f = Y+1; w = 9 if lv == 1 else 11; s.box(C-w-1, Y, C-w-1, C+w+1, Y, C+w+1, TL); s.box(C-w, Y, C-w, C+w, Y, C+w, SMQ); H = 9+lv*2
    s.walls(C-w, f, C-w+2, C+w, f+H, C+w, M); [s.column(C+x, f, C-w, H+1, b=P) for x in range(-w, w+1, 3)]; s.box(C-w-1, f+H+1, C-w-1, C+w+1, f+H+1, C+w+1, G); s.box(C-w, f+H+2, C-w, C+w, f+H+2, C+w, M)
    for z in range(C-w+5, C+w-1, 4): [s.box(x, f+3, z, x, f+H-2, z, GL) for x in (C-w, C+w)]
    s.box(C-2, f, C-w+2, C+2, f+5, C-w+2, A); s.box(C-1, f+6, C-w+2, C+1, f+6, C-w+2, A); s.box(C-1, f, C-w+2, C+1, f, C+w-3, CAR); [s.column(C+x, f, z, H) for x in (-5, 5) for z in range(C-w+5, C+w-2, 4)]
    s.box(C-3, f, C+w-3, C+3, f, C+w-1, TL); s.box(C-2, f+1, C+w-2, C+2, f+1, C+w-1, G); s.box(C-1, f+2, C+w-1, C+1, f+6, C+w-1, GLD); s.set(C, f+2, C+w-2, st(QS, 2)); s.box(C-1, f+2, C+w-2, C-1, f+3, C+w-2, G); s.box(C+1, f+2, C+w-2, C+1, f+3, C+w-2, G); s.set(C, f+7, C+w-1, L); [s.set(C+x, f+H, z, L) for x in (-4, 0, 4) for z in range(C-w+4, C+w, 4)]
    s.box(C-w+1, f+H+1, C-w+3, C+w-1, f+H+1, C+w-1, SMQ); y = f+H+3
    if lv == 1: s.hip(C-w, y, C-w, C+w, C+w)
    else: s.dome(C, y, C+1, w-2, sq=.95); [s.tower(C+x, f, C+z, 2, H+5+lv*3, 7) for x in (-w-1, w+1) for z in ((-w+1, w-1) if lv == 3 else (w-1,))]
    return s
def temple(lv):
    s = plot(15, 22); f = Y+1; r = 9+(lv > 1)
    for i in range(3): s.disc(C, f+i-1, C, r+2-i, TL if i < 2 else SMQ)
    s.ring_columns(C, f+2, C, r-1, 8 if lv == 1 else 12, 8+lv); s.disc(C, f+9+lv+1, C, r, G); s.disc(C, f+10+lv, C, r, SMQ, r-2.5); s.dome(C, f+11+lv, C, r-1 if lv > 1 else r-2, sq=.8 if lv < 3 else 1.1); s.set(C, f+2, C, 'gs:temple_heart'); [s.set(C+a, f+2, C+b, L) for a, b in ((3, 0), (-3, 0), (0, 3), (0, -3))]
    s.box(C-1, f, C-r-3, C+1, f, C-r-2, st(QS, 2)); s.box(C-1, f+1, C-r-1, C+1, f+1, C-r, SMQ)
    if lv == 3: [s.tower(C+a, f, C+b, 1, 14, 6) for a, b in ((-11, -8), (11, -8), (-11, 9), (11, 9))]
    return s
def garden(lv):
    s = plot(15, 33); f = Y+1; s.disc(C, Y, C, 14, 'minecraft:grass_path', 12.4) if lv > 1 else None; s.disc(C, Y, C, 6, W); s.disc(C, Y-1, C, 6, SN); s.disc(C, Y, C, 7, SMQ, 6.4); [s.box(C+a, Y, C+b, C+a*3, Y, C+b*3, SMQ) for a, b in ((4, 0), (-4, 0), (0, 4), (0, -4))]
    [s.tree(x, f, z, 4+i % 3, LF if i % 2 else 'minecraft:azalea_leaves_flowered') for i, (x, z) in enumerate(((7, 9), (27, 8), (8, 26), (26, 27), (17, 30), (5, 18), (30, 18))[:3+lv*2])]; s.flowers(3, 3, 31, 31, f, 160*lv)
    s.ring_columns(C, f, C, 9, 6, 5) if lv > 1 else None
    if lv == 3: s.disc(C, f+5, C, 9, G, 8.4); s.disc(C, Y, C, 2, SMQ); s.tree(C, f, C, 9); s.disc(C, f+10, C, 5, LF); s.disc(C, f+12, C, 4, LF); s.disc(C, f+8, C, 6, LF, 2)
    [s.lampost(x, f, z, 3) for x, z in ((11, 11), (23, 11), (11, 23), (23, 23))]; return s
def house(s, x, z, w, l, f, h=4, two=False):
    s.box(x, f-1, z, x+w, f-1, z+l, PL); s.box(x, f, z, x+w, f+h, z+l, A); s.walls(x, f, z, x+w, f+h, z+l, M); [s.box(a, f, b, a, f+h, b, LOG) for a in (x, x+w) for b in (z, z+l)]; s.walls(x, f+h, z, x+w, f+h, z+l, LOG); s.box(x+w//2, f, z, x+w//2, f+1, z, A); [s.set(a, f+2, z+l//2, GL) for a in (x, x+w)]; s.set(x+w//2, f+2, z+l, GL); s.set(x+w//2, f+h-1, z+l//2, L); s.box(x+1, f+h, z+1, x+w-1, f+h, z+l-1, PL); s.hip(x-1, f+h+1, z-1, x+w+1, z+l+1, RF)
def settlement(lv):
    s = plot(16, 44); f = Y+1; s.box(C-1, Y, 2, C+1, Y, 32, 'minecraft:grass_path'); s.box(3, Y, C-1, 31, Y, C+1, 'minecraft:grass_path'); s.disc(C, Y, C, 3, M); s.walls(C-1, f, C-1, C+1, f, C+1, M); s.set(C, f, C, W); [s.box(C+a, f+1, C+b, C+a, f+2, C+b, FEN) for a, b in ((-1, -1), (1, 1), (-1, 1), (1, -1))]; s.box(C-1, f+3, C-1, C+1, f+3, C+1, RF)
    [house(s, x, z, 6, 6, f, 4+(lv == 3)) for x, z in ((7, 7), (21, 21), (21, 7), (7, 21))[:1+lv]]
    if lv > 1: s.box(4, Y, 14, 9, Y, 15, 'minecraft:farmland'); s.box(4, f, 14, 9, f, 15, ('minecraft:wheat', (('growth', 7),)))
    if lv == 3: s.tower(29, f, 17, 2, 11, 6)
    [s.lampost(x, f, z, 3) for x, z in ((13, 13), (21, 13+8), (13, 21), (21, 13))]; s.flowers(3, 3, 31, 31, f, 60); return s
def training(lv):
    s = plot(16, 55); f = Y+1; s.disc(C, Y, C, 13, 'minecraft:smooth_sandstone'); s.disc(C, Y, C, 13, TL, 12.5); s.disc(C, Y, C, 4, G, 3.5); s.disc(C, f, C, 14, M, 13.4); [s.set(C+a, f, C+b, A) for a in (-1, 0, 1) for b in (-14, 14, -13, 13)]; s.ring_columns(C, f+1, C, 14, 8 if lv < 3 else 12, 3+lv)
    if lv > 1: s.disc(C, f+3+lv+1, C, 14, G, 13.4)
    for i in range(2+lv*2): q = i*TAU/(2+lv*2); x, z = round(C+math.sin(q)*8), round(C-math.cos(q)*8); s.box(x, f, z, x, f+1, z, 'minecraft:hay_block'); s.set(x, f+2, z, 'minecraft:carved_pumpkin')
    return s
def library(lv):
    s = plot(15, 66); f = Y+1; H = 7+lv*4; s.disc(C, Y, C, 10, SMQ); s.disc(C, Y, C, 10, G, 9.6); [s.disc(C, f+i, C, 9, M if i % 5 else G, 8.3) for i in range(H)]; [s.disc(C, f+i, C, 8, BS, 7.4) for i in range(H-1) if i % 5 < 4]
    [s.box(C+a, f+2, C+b, C+a, f+H-3, C+b, GL) for a, b in ((9, 0), (-9, 0), (0, 9), (8, 0), (-8, 0), (0, 8))]; s.box(C-1, f, C-9, C+1, f+3, C-7, A); s.disc(C, f+H, C, 10, G); s.dome(C, f+H+1, C, 9, sq=.75); s.box(C-1, f, C-1, C+1, f, C+1, TL); s.set(C, f+1, C, 'gs:lore_tablet'); [s.set(C+a, f, C+b, 'minecraft:enchanting_table' if a > 0 else 'minecraft:lectern') for a, b in ((4, 0), (-4, 0))]; [s.set(C+a, f+H-1, C+b, L) for a, b in ((4, 4), (-4, 4), (4, -4), (-4, -4), (0, 0))]; return s
def summoning(lv):
    s = plot(16, 77); f = Y+1; s.disc(C, Y, C, 13, VB); [s.disc(C, Y, C, r, VT, r-.6) for r in (13, 9, 5)]; [s.box(C, Y, C-9, C, Y, C+9, 'minecraft:crying_obsidian'), s.box(C-9, Y, C, C+9, Y, C, 'minecraft:crying_obsidian')]
    n = 4+lv*2
    for i in range(n):
        q = i*TAU/n; x, z = round(C+math.sin(q)*12), round(C-math.cos(q)*12); s.box(x, f, z, x, f+4+lv*2, z, VB); s.set(x, f+5+lv*2, z, 'minecraft:amethyst_block'); s.set(x, f+6+lv*2, z, 'minecraft:soul_lantern')
        if lv > 1: [s.set(round(C+math.sin(q)*(12-j*1.4)), f+4+lv*2+j, round(C-math.cos(q)*(12-j*1.4)), VT) for j in range(1, 5)]
    if lv == 3: s.disc(C, f+15, C, 5, VT, 4.4); s.disc(C, f+16, C, 3, 'minecraft:purple_stained_glass')
    return s
def forge(lv):
    s = plot(15, 88); f = Y+1; s.box(C-9, Y, C-7, C+9, Y, C+8, 'minecraft:polished_blackstone_bricks'); s.walls(C-8, f, C-6, C+8, f+6+lv, C+7, M); s.box(C-4, f, C-6, C+4, f+5, C-6, A); [s.column(C+x, f, C-7, 7+lv) for x in (-8, -5, 5, 8)]; s.box(C-9, f+7+lv, C-8, C+9, f+7+lv, C+8, G); s.hip(C-8, f+8+lv, C-7, C+8, C+7)
    s.box(C-1, f, C+3, C+1, f, C+5, 'minecraft:magma'); s.walls(C-2, f, C+2, C+2, f+1, C+6, 'minecraft:polished_blackstone_bricks'); s.set(C, f, C-1, 'gs:divine_forge'); s.set(C-5, f, C+5, 'minecraft:anvil'); s.set(C+5, f, C+5, 'minecraft:blast_furnace'); s.set(C-5, f, C+1, 'minecraft:smithing_table'); [s.set(C+x, f+6+lv, C, L) for x in (-5, 0, 5)]; s.box(C, f+7+lv, C+4, C, f+16+lv, C+4, 'minecraft:polished_blackstone_bricks')
    [s.tower(C+x, f, C+9, 2, 12+lv*2, 6) for x in ((-9, 9)[:lv-1])]; return s
def gatebuild(lv):  # sits on the plaza's southern rim
    s = S(15, 22, 7, 5); s.box(0, 0, 0, 14, 21, 6, A); h = 9+lv*2; s.box(1, 0, 1, 13, 0, 5, TL)
    for x in (2, 12): s.column(x, 1, 3, h, big=True)
    s.box(1, h+1, 2, 13, h+1, 4, G); s.box(2, h+2, 2, 12, h+2, 4, M); s.box(4, h+3, 3, 10, h+3, 3, G); s.set(7, h+4, 3, L); s.box(4, 1, 3, 10, h, 3, ('minecraft:light_blue_stained_glass')); s.box(5, 1, 3, 9, h-1, 3, 'gs:light_bridge'); s.set(7, 1, 1, 'gs:gate_core')
    return s
# ---------------------------------------------------------------- world sites
def ancient_altar():
    s = S(17, 12, 17, 7); c = 8; s.disc(c, 0, c, 8, SBK); s.disc(c, 1, c, 7, M); s.disc(c, 1, c, 7, G, 6.6); s.box(c-7, 2, c-7, c+7, 11, c+7, A); s.ring_columns(c, 2, c, 6, 8, 7); s.disc(c, 9, c, 7, M, 5.6); s.disc(c, 2, c, 2, TL); s.set(c, 3, c, altar(0)); s.ruin(.3, .75); s.set(c+3, 2, c+3, 'gs:lore_tablet'); s.set(c, 3, c, altar(0)); return s
def hidden_shrine():
    s = S(11, 9, 11, 8); s.box(0, 0, 0, 10, 0, 10, SBK); s.box(1, 1, 1, 9, 6, 9, A); s.walls(1, 1, 1, 9, 5, 9, M); s.box(4, 1, 1, 6, 3, 1, A); s.hip(0, 6, 0, 10, 10); s.ruin(.35, .9); s.set(5, 1, 6, altar(1)); s.chest(2, 1, 8, 'site_common'); s.set(8, 1, 8, 'gs:lore_tablet'); s.set(5, 4, 8, 'minecraft:soul_lantern'); return s
def fallen_village():
    s = S(45, 14, 45, 9); s.disc(22, 0, 22, 21, lambda x, z: 'minecraft:coarse_dirt' if s.r.random() < .22 else GR); [house(s, x, z, 7, 7, 1) for x, z in ((6, 8), (30, 6), (31, 30), (7, 31), (19, 33), (18, 4))]; s.ruin(.5, .5); s.disc(22, 0, 22, 4, SBK); s.disc(22, 1, 22, 2, MSB); s.set(22, 2, 22, altar(2)); [s.box(x, 1, z, x, 2, z, FEN) for x, z in ((12, 20), (30, 23), (24, 13))]; s.chest(9, 1, 13, 'site_common'); s.chest(33, 1, 34, 'site_common'); s.set(18, 1, 22, 'gs:lore_tablet'); return s
def ruined_city():
    s = S(63, 34, 63, 10); c = 31; s.disc(c, 0, c, 30, lambda x, z: SBK if (x+z) % 3 else MSB); s.disc(c, 1, c, 30, M, 29); [s.disc(c, y, c, 30, M, 29.2) for y in range(1, 7)]; [s.box(c-3, 1, z, c+3, 6, z+3, A) for z in (0, 59)]
    [s.tower(c+a, 1, c+b, 3, 16+i*3, 8) for i, (a, b) in enumerate(((-18, -16), (18, -14), (16, 18), (-17, 17)))]; [house(s, x, z, 8, 8, 1, 6) for x, z in ((8, 26), (46, 26), (22, 46), (34, 44), (22, 8), (33, 9))]; [s.column(x, 1, z, 9, big=True) for x in (24, 38) for z in range(15, 48, 8)]; s.ruin(.35, .5); s.disc(c, 1, c, 5, TL); s.set(c, 2, c, altar(3)); s.chest(12, 1, 32, 'site_rare'); s.chest(50, 1, 30, 'site_rare'); s.chest(26, 1, 52, 'site_common'); [s.set(x, 1, z, 'gs:lore_tablet') for x, z in ((27, 31), (35, 31))]; return s
def forgotten_temple():
    s = S(47, 30, 57, 11); c = 23; s.box(0, 0, 0, 46, 0, 56, SBK); s.box(1, 1, 1, 45, 1, 55, M); s.box(2, 2, 2, 44, 2, 54, SMQ); s.box(2, 3, 2, 44, 29, 54, A)
    for z in range(4, 54, 6): [s.column(x, 3, z, 13, big=True) for x in (5, 41)]
    for x in range(11, 40, 6): s.column(x, 3, 4, 13, big=True)
    s.walls(8, 3, 9, 38, 15, 53, M); s.box(18, 3, 9, 28, 11, 9, A); [s.box(x, 6, z, x, 12, z+1, GL) for x in (8, 38) for z in range(14, 50, 6)]; s.box(3, 16, 2, 43, 16, 54, G); s.box(4, 17, 3, 42, 17, 53, M); s.box(10, 16, 11, 36, 17, 51, A); s.ruin(.18, .66)
    [s.set(x, 2, z, TL if (x-c) % 4 == 0 or z % 4 == 0 else SMQ) for x in range(9, 38) for z in range(10, 53)]; s.disc(c, 2, 28, 10, G, 9.5); s.box(17, 3, 44, 29, 3, 52, TL); s.box(19, 4, 46, 27, 4, 52, G); s.set(c, 5, 49, altar(4)); [s.column(x, 3, z, 8) for x in (14, 32) for z in (18, 28, 38)]; s.chest(12, 3, 51, 'site_rare'); s.chest(34, 3, 51, 'site_rare'); [s.set(x, 3, 12, 'gs:lore_tablet') for x in (11, 35)]
    [s.set(x, y, z, L) for x, y, z in ((14, 11, 18), (32, 11, 18), (14, 11, 38), (32, 11, 38))]; return s
def celestial_gateway():
    s = S(31, 28, 15, 12); s.box(0, 0, 0, 30, 0, 14, SBK); s.box(1, 1, 1, 29, 1, 13, TL); s.box(1, 2, 1, 29, 27, 13, A); [s.column(x, 2, 7, 17, big=True) for x in (5, 6, 24, 25)]; s.box(3, 19, 5, 27, 20, 9, M); s.box(2, 21, 4, 28, 21, 10, G); s.box(8, 22, 6, 22, 23, 8, M); s.box(12, 24, 7, 18, 24, 7, G); s.ruin(.12, .95); s.set(15, 2, 7, altar(5)); s.set(15, 2, 3, 'gs:lore_tablet'); s.chest(3, 2, 11, 'site_rare'); return s
def god_fortress():
    s = S(57, 44, 57, 13); c = 28; s.box(0, 0, 0, 56, 0, 56, SBK); s.walls(3, 1, 3, 53, 9, 53, M); s.walls(4, 1, 4, 52, 8, 52, M); s.walls(3, 10, 3, 53, 10, 53, G); [s.set(x, 11, z, M) for x in range(3, 54, 2) for z in (3, 53)]; [s.set(x, 11, z, M) for z in range(3, 54, 2) for x in (3, 53)]; s.box(24, 1, 2, 32, 7, 5, A); [s.tower(x, 1, z, 4, 18, 10) for x in (5, 51) for z in (5, 51)]
    s.box(15, 1, 19, 41, 22, 45, A); s.walls(15, 1, 19, 41, 18, 45, VB); s.box(15, 0, 19, 41, 0, 45, VT); s.box(24, 1, 19, 32, 8, 19, A); s.box(14, 19, 18, 42, 19, 46, G); s.dome(c, 20, 32, 11); [s.box(x, 5, z, x, 13, z, 'minecraft:red_stained_glass') for x in (15, 41) for z in range(23, 44, 5)]; [s.column(x, 1, z, 14, big=True) for x in (20, 36) for z in (24, 32, 40)]; s.box(24, 1, 40, 32, 1, 44, TL); s.set(c, 2, 42, altar(6)); s.chest(18, 1, 43, 'site_epic'); s.chest(38, 1, 43, 'site_epic'); s.set(22, 1, 22, 'gs:lore_tablet'); [s.set(x, 17, z, L) for x in (20, 28, 36) for z in (24, 32, 40)]; s.chest(8, 1, 28, 'site_rare'); return s
def divine_dungeon():
    s = S(49, 21, 49, 14); H = 7
    def room(x, z, w, l, h=H): s.box(x-1, 0, z-1, x+w+1, h+1, z+l+1, VB); s.box(x, 1, z, x+w, h, z+l, A); s.box(x, 0, z, x+w, 0, z+l, VT); [s.set(a, h-1, b, 'minecraft:soul_lantern') for a in (x+2, x+w-2) for b in (z+2, z+l-2)]
    room(17, 17, 14, 14, 11); [room(x, z, 10, 10) for x, z in ((2, 2), (36, 2), (2, 36), (36, 36))]; [room(x, z, 6, 6, 5) for x, z in ((21, 3), (21, 39), (3, 21), (39, 21))]
    for a, b, d, e in ((12, 6, 21, 8), (27, 6, 36, 8), (12, 40, 21, 42), (27, 40, 36, 42), (6, 12, 8, 21), (6, 27, 8, 36), (40, 12, 42, 21), (40, 27, 42, 36), (23, 9, 25, 17), (23, 31, 25, 39), (9, 23, 17, 25), (31, 23, 39, 25)): s.box(a, 0, b, d, 0, e, VT); s.box(a, 1, b, d, 3, e, A)
    s.disc(24, 1, 24, 3, TL); s.set(24, 2, 24, altar(7)); [s.chest(x, 1, z, t) for x, z, t in ((4, 4, 'site_rare'), (44, 4, 'site_rare'), (4, 44, 'site_epic'), (44, 44, 'site_rare'))]; [s.set(x, 1, z, 'gs:lore_tablet') for x, z in ((27, 9), (4, 24))]; [s.box(x, 1, z, x, 8, z, VT) for x in (19, 29) for z in (19, 29)]
    s.box(22, 6, 2, 26, 12, 6, VB); s.box(23, 5, 3, 25, 14, 5, A); s.box(24, 1, 3, 24, 13, 3, ('minecraft:ladder', (('facing_direction', 3),))); s.box(23, 1, 2, 25, 13, 2, VB)  # the way down
    s.box(20, 13, 1, 28, 13, 9, SBK); s.box(23, 13, 3, 25, 13, 5, A); s.set(24, 13, 3, ('minecraft:ladder', (('facing_direction', 3),))); s.box(20, 14, 1, 28, 20, 9, A); [s.box(x, 14, z, x, 17, z, VB) for x in (20, 28) for z in (1, 9)]; s.box(20, 18, 1, 28, 18, 9, VT); s.box(23, 14, 2, 25, 15, 2, VB); [s.set(x, 17, z, 'minecraft:soul_lantern') for x in (21, 27) for z in (2, 8)]; return s
def arena(theme):
    s = S(55, 30, 55, 90+len(theme)); c = 27; f = 8; s.box(0, 0, 0, 54, 29, 54, A); FL = {'sky': (SMQ, M, G, TL), 'ember': ('minecraft:polished_blackstone_bricks', 'minecraft:polished_blackstone', 'minecraft:shroomlight', 'minecraft:gilded_blackstone'), 'dream': ('minecraft:purpur_block', 'minecraft:end_bricks', 'minecraft:amethyst_block', 'minecraft:pink_stained_glass'), 'time': ('minecraft:smooth_sandstone', M, G, 'minecraft:prismarine_bricks'), 'void': (VB, VT, 'minecraft:crying_obsidian', 'minecraft:obsidian')}[theme]
    s.island(c, f, c, 25, 9, FL[0], len(theme)); s.disc(c, f, c, 24, lambda x, z: FL[1] if (x+z) % 7 == 0 or (x-z) % 7 == 0 else FL[0]); s.disc(c, f, c, 24, FL[2], 23.4); s.disc(c, f, c, 12, FL[2], 11.5); s.disc(c, f, c, 5, FL[3])
    if theme == 'sky': s.ring_columns(c, f+1, c, 25, 16, 10, big=False); s.disc(c, f+11, c, 25, G, 24.4)
    elif theme == 'ember':
        for i in range(10): q = i*TAU/10; x, z = round(c+math.sin(q)*25), round(c-math.cos(q)*25); [s.box(x-1+(k > 6), f+k, z-1+(k > 6), x+1-(k > 3), f+k, z+1-(k > 3), 'minecraft:polished_blackstone_bricks') for k in range(1, 9+i % 3*3)]; s.set(x, f+10+i % 3*3, z, 'minecraft:magma')
    elif theme == 'dream':
        for i in range(12): q = i*TAU/12; x, z = round(c+math.sin(q)*25), round(c-math.cos(q)*25); h = 4+(i*5) % 11; s.box(x, f+1, z, x, f+h, z, 'minecraft:purpur_pillar'); s.set(x, f+h+1, z, 'minecraft:amethyst_block'); s.disc(x, f+h+3, z, 1.3, 'minecraft:pink_stained_glass') if i % 3 == 0 else None
    elif theme == 'time':
        for i in range(12): q = i*TAU/12; x, z = round(c+math.sin(q)*20), round(c-math.cos(q)*20); s.disc(x, f, z, 1.2, FL[3]); s.column(round(c+math.sin(q)*25), f+1, round(c-math.cos(q)*25), 12 if i % 3 == 0 else 6)
        [s.disc(c, f+y, c, 25, G, 24.5) for y in (13,)]
    else:
        for i in range(9): q = i*TAU/9; x, z = round(c+math.sin(q)*25), round(c-math.cos(q)*25); h = 6+i % 4*3; s.box(x, f+1, z, x, f+h, z, VB); s.set(x, f+h+1, z, 'minecraft:soul_lantern'); s.box(x, f+h+4, z, x, f+h+5+i % 3, z, VT)
    return s
BUILD = {'palace': palace, 'temple': temple, 'garden': garden, 'settlement': settlement, 'training': training, 'library': library, 'summoning': summoning, 'forge': forge}
WORLD = [ancient_altar, hidden_shrine, fallen_village, ruined_city, forgotten_temple, celestial_gateway, god_fortress, divine_dungeon]
THEME = {'god_fortress': 'void', 'divine_dungeon': 'void', 'arena_void': 'void', 'arena_ember': 'ember'}
LIT = {}  # site -> what the lamps are and where, seen from its altar, so that places built by an older version can be lit as well
def finish(a):
    """lights one building and writes it. Runs in several processes at once."""
    import light
    k, s, th = a; at = np.argwhere(s.g == s.ix[altar(SITES.index(k))])[0] if k in SITES[:8] else None; marks = [] if at is None else [[int(v) for v in q-at]+[s.pal[s.g[tuple(q)]][0]] for q in np.argwhere(np.isin(s.g, [i for i, p in enumerate(s.pal) if p[0] in ('gs:lore_tablet', 'minecraft:chest')]))]
    g0 = s.g.copy(); was = lambda q: s.pal[g0[q]][0] if g0[q] >= 0 else A; L = light.light(s, th, 10 if k.startswith(('town', 'dungeon', 'isle')) else 8); left = light.dark(s)[0]; assert left <= 2, (k, 'still dark', left); s.save(k)
    return k, (None if at is None and not k.startswith('realm_') else {'m': marks, 'l': [[x-int(at[0]), y-int(at[1]), z-int(at[2]), b, was((x, y, z))] if at is not None else [x, y, z, b, was((x, y, z))] for x, y, z, b in L]}), len(L)
def everything():
    import towns, dungeons, worlds, titan
    out = {}
    for f in WORLD: out[f.__name__] = f()
    out['divine_dungeon'].buried = True; out['realm_plaza'] = plaza()
    for k, f in BUILD.items():
        for lv in (1, 2, 3): out[f'realm_{k}_{lv}'] = f(lv)
    for t in ('sky', 'ember', 'dream', 'time', 'void'): out[f'arena_{t}'] = arena(t)
    for lv in (1, 2, 3): out[f'realm_gate_{lv}'] = gatebuild(lv)
    for k, s in out.items():
        if k.startswith(('realm', 'arena')): s.ground = 15 if k.startswith('realm') else 9
    out = {k: (s, THEME.get(k, 'ruin' if k in SITES else 'celestial')) for k, s in out.items()}; [out.update(m.build()) for m in (towns, dungeons, worlds, titan, *MORE)]; return out
MORE = []
def build():
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(finish, [(k, s, th) for k, (s, th) in everything().items()], chunksize=2))
    for k, v, _ in R:
        if v: LIT[k] = v
    # one list of lamps per building: where, which lamp, and what stood there before
    key = lambda b: (b[0] if isinstance(b, tuple) else b)+('^' if isinstance(b, tuple) and dict(b[1]).get('hanging') else ''); N = sorted({key(q[3]) for v in LIT.values() for q in v['l']}); O = sorted({q[4] for v in LIT.values() for q in v['l']})
    os.makedirs(f'{BP}/scripts/data', exist_ok=True); open(f'{BP}/scripts/data/lamps.js', 'w').write('// GENERATED by tools/structs.py: where the lamps of each building go, so that places from older versions can be lit too.\n'+f'export const LAMP = {json.dumps(N)}, WAS = {json.dumps(O)};\n'+f"export const LIT = {json.dumps({k: {'m': v['m'], 'l': [[*map(int, q[:3]), N.index(key(q[3])), O.index(q[4])] for q in v['l']]} for k, v in LIT.items()}, separators=(',', ':'))};\n"); return R
