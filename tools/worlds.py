"""The four realms beyond the rifts: six islands each. The ground lies at height G; in the middle of every side a flat path runs to the edge, where systems/worlds.js grows its bridges."""
import math
from structs import S, A, st, TAU
mc = lambda n, **k: ('minecraft:'+n, tuple(sorted(k.items()))) if k else 'minecraft:'+n
G, W, B = 24, 49, 65
AX = lambda n, a='y': mc(n, pillar_axis=a)
P = {
 'tide': dict(top=[('sand', 5), ('prismarine', 2), ('dead_brain_coral_block', .4)], sub='sandstone', rock=[('prismarine', 4), ('dark_prismarine', 2), ('stone', 2)], way='prismarine_bricks', trim='dark_prismarine', lamp='sea_lantern', ore='tide_crystal'),
 'ember': dict(top=[('blackstone', 6), ('basalt', 2), ('netherrack', 1), ('magma', .8)], sub='blackstone', rock=[('blackstone', 5), ('basalt', 2), ('magma', .3)], way='polished_blackstone_bricks', trim='gilded_blackstone', lamp='gs:ember_lamp', ore='ember_crystal'),
 'hour': dict(top=[('calcite', 4), ('smooth_sandstone', 3), ('end_stone', 3)], sub='calcite', rock=[('calcite', 4), ('end_stone', 3), ('diorite', 2)], way='end_bricks', trim='gold_block', lamp='ochre_froglight', ore='hour_crystal'),
 'grave': dict(top=[('soul_soil', 4), ('podzol', 3), ('soul_sand', 1.5), ('mycelium', 1)], sub='soul_soil', rock=[('deepslate', 5), ('tuff', 2), ('bone_block', .4)], way='deepslate_tiles', trim='chiseled_deepslate', lamp='verdant_froglight', ore='grave_crystal'),
}
full = lambda b: b if isinstance(b, tuple) or ':' in b else 'minecraft:'+b
class I(S):
    def __init__(s, k, w=W, h=58, seed=1, r=21., flat=8, hills=3.):
        super().__init__(w, h, w, 900+seed+len(k)*31); s.k = p = P[k]; s.kind = k; s.c = c = w//2; s.seed = seed; s.hm = {}; s.ground = G; s.box(0, 0, 0, w-1, h-1, w-1, A)
        rock = s.mix(p['rock']); q_ = sum(q for _, q in p['top'])
        def top(x, z):  # the ground changes in patches, not block by block
            n = (math.sin(x*.23+seed*3)+math.sin(z*.27-seed*2)+math.sin((x+z)*.13+seed)+math.sin((x-z)*.19-seed))/8+.5+s.r.random()*.16-.08; n = max(0, min(.999, n*1.5-.25)); u = 0
            for b, q in p['top']:
                u += q/q_
                if n <= u: return full(b)
            return full(p['top'][0][0])
        for x in range(w):
            for z in range(w):
                dx, dz = x-c, z-c; d = math.hypot(dx, dz); a = math.atan2(dz, dx); R = r+math.sin(a*3+seed)*1.4+math.sin(a*5+seed*2.3)*1.1+math.sin(a*9+seed)*.6; way = abs(dx) < 2 or abs(dz) < 2
                if way: R = max(R, r+.6)
                if d > R: continue
                e = max(0, min(1, (d-flat)/5)); n = (math.sin(x*.31+seed)*math.cos(z*.27-seed)+math.sin((x+z)*.17+seed*1.7))*.5+.5; path = min(1, max(0, (min(abs(dx), abs(dz))-1.5)/4)); H = G+round(n*hills*e*path*min(1, (R-d)/3)); s.hm[x, z] = H
                low = G-2-round((1-(d/R)**1.7)*17*(.75+.25*math.sin(x*.7+seed)*math.cos(z*.6))+s.r.random()*1.5)
                for y in range(max(1, low), H): s.set(x, y, z, full(p['sub']) if y > H-3 else rock())
                s.set(x, H, z, full(p['way']) if way and H == G and d > flat-2 else top(x, z))
        for i in range(5): a = s.r.random()*TAU; q = s.r.random()*r*.6; s.spike(round(c+math.sin(a)*q), round(c+math.cos(a)*q))
        s.disc(c, G, c, 4, full(p['way'])); s.disc(c, G, c, 4, full(p['trim']), 3.4); [s.set(c+x, G, c+z, full(p['lamp'])) for x, z in ((3, 3), (3, -3), (-3, 3), (-3, -3))]
    def mix(s, L):
        b, q = zip(*L); t = sum(q); return lambda *a: full(b[int(s.r.choice(len(b), p=[x/t for x in q]))])
    def spike(s, x, z): y = next((y for y in range(s.d[1]) if s.at(x, y, z)), 8); [s.disc(x, y-j, z, max(.4, 2.2-j*.35), full(s.k['rock'][0][0])) for j in range(min(y-1, 6))]
    def at(s, x, y, z): return 0 <= x < s.d[0] and 0 <= z < s.d[2] and 0 <= y < s.d[1] and s.g[x, y, z] >= 0 and s.pal[s.g[x, y, z]][0] != A
    def h(s, x, z): return s.hm.get((x, z))
    def spot(s, r0, r1, n, gap=4):
        """places off the paths, not too close to each other"""
        o = []
        for _ in range(400):
            a = s.r.random()*TAU; q = r0+(r1-r0)*s.r.random(); x, z = round(s.c+math.sin(a)*q), round(s.c+math.cos(a)*q)
            if len(o) < n and min(abs(x-s.c), abs(z-s.c)) > 3 and s.h(x, z) and all(math.hypot(x-u, z-v) >= gap for u, v in o): o.append((x, z))
        return o
    def ores(s, n):
        for x, z in s.spot(9, 18, n, 3):
            y = s.h(x, z)
            if not s.at(x, y+1, z): s.set(x, y+1, z, 'gs:'+s.k['ore'])
            if s.r.random() < .6 and s.h(x+1, z) and not s.at(x+1, s.h(x+1, z)+1, z): s.set(x+1, s.h(x+1, z)+1, z, 'gs:'+s.k['ore'])
        return s
    def lights(s):
        c = s.c
        for a in (6, 11, 16):
            for u, v in ((2, a), (-2, a), (2, -a), (-2, -a), (a, 2), (a, -2), (-a, 2), (-a, -2)):
                if a != 11 and s.h(c+u, c+v): s.post(c+u, c+v)
        return s
    def post(s, x, z):
        y = s.h(x, z); b, l = {'tide': ('prismarine_wall', 'sea_lantern'), 'ember': ('polished_blackstone_brick_wall', 'gs:ember_lamp'), 'hour': ('end_stone_brick_wall', 'ochre_froglight'), 'grave': ('deepslate_tile_wall', 'verdant_froglight')}[s.kind]
        if not s.at(x, y+1, z): s.box(x, y+1, z, x, y+2, z, full(b)); s.set(x, y+3, z, full(l))
    def blob(s, x, y, z, r, b, sq=1., hole=0):
        for i in range(-int(r)-1, int(r)+2):
            for j in range(-int(r)-1, int(r)+2):
                for k in range(-int(r)-1, int(r)+2):
                    d = math.sqrt(i*i+(j/sq)**2+k*k)
                    if hole <= d <= r+.2: s.set(x+i, y+j, z+k, b(x+i, y+j, z+k) if callable(b) else b)
    def bar(s, a, b, r, m):
        n = int(max(abs(q-p) for p, q in zip(a, b))*2)+1
        for i in range(n+1): x, y, z = (round(p+(q-p)*i/n) for p, q in zip(a, b)); s.blob(x, y, z, r, m) if r > .5 else s.set(x, y, z, m)
    def pool(s, x, z, r, fluid):
        for i in range(-r-1, r+2):
            for j in range(-r-1, r+2):
                q = s.h(x+i, z+j); d = math.hypot(i, j)
                if q is None or d > r+1.2: continue
                y = s.h(x, z); s.box(x+i, y+1, z+j, x+i, y+5, z+j, A)
                if d <= r: s.box(x+i, y-2, z+j, x+i, y-2, z+j, full(s.k['trim'])); s.box(x+i, y-1, z+j, x+i, y, z+j, full(fluid))
                else: s.box(x+i, y-1, z+j, x+i, y, z+j, full(s.k['way']))
def coral(s, x, z, h):
    y = s.h(x, z); b = mc(['blue_wool', 'pink_wool', 'magenta_wool', 'red_wool', 'yellow_wool'][int(s.r.integers(5))]); s.box(x, y+1, z, x, y+h, z, b)
    for i in range(h//2+1): a = s.r.random()*TAU; q = 1+int(s.r.integers(2)); u, v = round(math.sin(a)*q), round(math.cos(a)*q); Y = y+2+int(s.r.integers(max(1, h-1))); s.bar((x, Y, z), (x+u, Y+1, z+v), 0, b); s.set(x+u, Y+2, z+v, b)
def deadtree(s, x, z, h, wood='pale_oak_log', leaf=None, lamp='soul_lantern'):
    y = s.h(x, z); s.box(x, y+1, z, x, y+h, z, AX(wood)); s.bar((x, y+1, z), (x+1, y+1, z), 0, AX(wood))
    for i in range(5):
        a = i*TAU/5+s.r.random(); q = 2.5+s.r.random()*2; Y = y+h-int(s.r.integers(3)); e = (round(x+math.sin(a)*q), Y+2, round(z+math.cos(a)*q)); s.bar((x, Y, z), e, 0, AX(wood))
        if leaf: s.blob(e[0], e[1]+1, e[2], 2, mc(leaf, persistent_bit=True), .7)
        elif lamp and i % 2 == 0 and not s.at(e[0], e[1]-1, e[2]): s.set(e[0], e[1]-1, e[2], mc(lamp, hanging=True))
    if leaf: s.blob(x, y+h+2, z, 3, mc(leaf, persistent_bit=True), .7)
def gate(s):
    """where people arrive: an arch on the northern side with a rift standing in it"""
    c, z, k = s.c, s.c-13, s.k; t, w = full(k['trim']), full(k['way']); s.box(c-6, G, z-2, c+6, G, z+3, w); s.box(c-5, G+1, z-3, c+5, G+12, z+3, A)
    for i in range(-5, 6): q = math.sqrt(max(0, 1-(i/5.4)**2)); top = round(4+q*6); s.box(c+i, G+1 if abs(i) > 3 else G+top-1, z-1, c+i, G+top, z+1, w); s.set(c+i, G+top+1, z, t)
    for x in (-5, 5): s.box(c+x, G+1, z-1, c+x, G+2, z+1, t); s.set(c+x, G+6, z+1, full(k['lamp']))
    s.box(c-3, G, z, c+3, G, z, full(k['lamp'])); s.set(c, G+1, z, 'gs:rift_core')
def core(s): s.set(s.c, G+1, s.c, 'gs:rift_core'); return s
def start(k):
    s = I(k, seed=2, hills=2.4); gate(s); spice(s, 5); return s.lights().ores(4)
def spice(s, n):
    k = s.kind
    for i, (x, z) in enumerate(s.spot(9, 18, n)):
        if s.at(x, s.h(x, z)+1, z): continue
        if k == 'tide': coral(s, x, z, 3+int(s.r.integers(4)))
        elif k == 'ember': [s.box(x+a, s.h(x, z)-1, z+b, x+a, s.h(x, z)+2+int(s.r.integers(6)), z+b, AX('polished_basalt')) for a in (0, 1) for b in (0, 1)]
        elif k == 'hour': deadtree(s, x, z, 4, 'birch_log', 'acacia_leaves' if i % 2 else 'azalea_leaves_flowered')
        else: deadtree(s, x, z, 5+int(s.r.integers(3)))
# ---- the Sky Ocean
def reef(k): s = core(I(k, seed=11)); [s.pool(x, z, 2+i % 2, 'water') for i, (x, z) in enumerate(s.spot(11, 14, 3, 9))]; [coral(s, x, z, 4+int(s.r.integers(5))) for x, z in s.spot(9, 19, 12, 4) if not s.at(x, s.h(x, z)+1, z)]; return s.lights().ores(6)
def wreck(k):
    s = core(I(k, seed=12)); c = s.c; O = mc('dark_oak_planks'); y = G+1
    for i in range(-9, 10):  # the bow half of a ship that fell out of the water
        w = 3.4*math.sqrt(max(0, 1-(max(0, -i)/9.6)**2)); X = c+12+round(i*.28)
        for j in range(-4, 5):
            if abs(j) <= w: s.set(X+j, y+(0 if abs(j) < 2 else 1), c+i, O); s.box(X+j, y+4, c+i, X+j, y+4, c+i, mc('spruce_planks') if s.r.random() < .8 else A)
            if w-1 < abs(j) <= w or i == -9: s.box(X+j, y+1, c+i, X+j, y+5+(i < -6), c+i, O if s.r.random() < .85 else A)
    s.box(c+12, y, c, c+12, y+19, c, AX('stripped_dark_oak_log')); s.box(c+12, y+15, c-5, c+12, y+15, c+5, mc('stripped_dark_oak_log', pillar_axis='z')); [s.set(c+13, yy, zz, mc('white_wool')) for yy in range(y+8, y+15) for zz in range(c-4, c+5) if s.r.random() < .72]
    [coral(s, x, z, 3) for x, z in s.spot(9, 18, 6) if x < c]; return s.lights().ores(6)
def shrine(k):
    s = core(I(k, seed=13, flat=12)); c = s.c; s.disc(c, G, c, 11, mc('prismarine_bricks')); s.disc(c, G, c, 11, mc('dark_prismarine'), 10.4)
    for i in range(10):
        q = (i+.5)*TAU/10; x, z = round(c+math.sin(q)*10), round(c+math.cos(q)*10); h = 9 if i % 3 else 4; s.box(x, G+1, z, x, G+h, z, AX('quartz_pillar') if 0 else mc('prismarine_bricks')); s.set(x, G+1, z, mc('dark_prismarine'))
        if h > 5: s.set(x, G+h+1, z, mc('sea_lantern'))
    for i in range(80): q = i*TAU/80; n = int((i/8)-.5) % 10; (s.set(round(c+math.sin(q)*10), G+10, round(c+math.cos(q)*10), mc('dark_prismarine')) if 0 < i % 24 < 19 else 0)
    [coral(s, x, z, 4) for x, z in s.spot(14, 19, 6)]; return s.lights().ores(6)
def falls(k):
    s = core(I(k, seed=14)); c = s.c
    for x, z, h, r in ((c-12, c-12, 24, 4.4), (c+13, c-11, 15, 3.4), (c+12, c+12, 19, 3.6)):
        [s.disc(x, G+j, z, r*(1-(j/h)**1.8*.72)+math.sin(j*1.3)*.4, lambda a, b: mc('prismarine') if s.r.random() < .6 else mc('dark_prismarine')) for j in range(h)]; s.set(x, G+h, z, mc('sea_lantern')); dx = 1 if x > c else -1; s.set(x+dx, G+h-1, z, mc('water'))
    [coral(s, x, z, 3) for x, z in s.spot(9, 17, 5) if not s.at(x, s.h(x, z)+1, z)]; return s.lights().ores(6)
# ---- the Burning Forge
def anvil(k):
    s = core(I(k, seed=21)); c = s.c; X = c+13; K = lambda *a: mc('polished_blackstone') if s.r.random() < .85 else mc('gilded_blackstone'); f = lambda x0, y0, z0, x1, y1, z1: [s.set(x, y, z, K()) for x in range(x0, x1+1) for y in range(y0, y1+1) for z in range(z0, z1+1)]
    f(X-4, G, c-13, X+3, G+2, c-3); f(X-3, G+3, c-11, X+2, G+3, c-5); f(X-2, G+4, c-10, X+1, G+7, c-6); f(X-4, G+8, c-15, X+3, G+11, c-3); f(X-3, G+9, c-2, X+2, G+11, c); f(X-2, G+10, c+1, X+1, G+11, c+3); s.box(X-3, G+12, c-12, X+2, G+12, c-6, mc('magma'))
    s.bar((X-2, G+13, c-9), (X-9, G+24, c-9), 1, mc('stripped_dark_oak_log')); f(X-6, G+13, c-12, X-1, G+17, c-6)  # the hammer that nobody has lifted since
    [s.pool(x, z, 2, 'lava') for x, z in s.spot(10, 14, 3, 8) if x < c]; spice(s, 5); return s.lights().ores(6)
def foundry(k):
    s = core(I(k, seed=22)); c = s.c
    for x, z, h in ((c-13, c-10, 20), (c-10, c-15, 14), (c+14, c+10, 23), (c+10, c+15, 16)):
        for j in range(h): s.disc(x, G+j, z, 2.6-j*.045, mc('polished_blackstone_bricks') if j % 6 else mc('gilded_blackstone'), 1.2 if j > 2 else 0)
        s.set(x, G+h-2, z, mc('magma')); s.disc(x, G+3, z, 1, mc('lava')); s.disc(x, G+2, z, 1.6, mc('blackstone'))
    s.pool(c+12, c-11, 3, 'lava'); s.pool(c-11, c+12, 3, 'lava'); spice(s, 4); return s.lights().ores(6)
def basalt(k):
    s = core(I(k, seed=23)); c = s.c
    for x, z in list(s.hm):
        d = math.hypot(x-c, z-c); n = math.sin((x//2)*1.7+(z//2)*2.9)*.5+.5
        if d > 11 and min(abs(x-c), abs(z-c)) > 4 and n > .42: h = round((d-9)*n*1.15); s.box(x, G, z, x, G+h, z, AX('basalt') if (x//2+z//2) % 3 else AX('polished_basalt')); s.hm[x, z] = G+h
    return s.lights().ores(7)
def chains(k):
    s = core(I(k, seed=24)); c = s.c
    for i, (x, z) in enumerate(((c-13, c-9), (c+13, c-9), (c-10, c+13), (c+10, c+13), (c-14, c+4), (c+14, c+5))):
        h = 18+i % 3*3; y = s.h(x, z) or G; dx = 1 if x < c else -1; s.box(x, y, z, x, G+h, z, mc('polished_blackstone_bricks')); s.box(x, G+h, z, x+dx*5, G+h, z, mc('polished_blackstone_bricks')); X = x+dx*5; s.box(X, G+9, z, X, G+h-1, z, AX('iron_chain')); s.disc(X, G+8, z, 1.5, mc('polished_blackstone')); s.disc(X, G+4, z, 1.5, mc('polished_blackstone')); [s.box(X+a, G+5, z+b, X+a, G+7, z+b, mc('iron_bars')) for a in (-1, 1) for b in (-1, 1)]; s.set(X, G+5, z, mc('magma'))
    s.pool(c+9, c-13, 2, 'lava'); return s.lights().ores(6)
# ---- the Frozen Moment
def clock(k):
    s = core(I(k, seed=31)); c = s.c; z = c-13; y = G+13; R = 11
    for i in range(-R-1, R+2):
        for j in range(-R-1, R+2):
            d = math.hypot(i, j)
            if d <= R+.3: s.set(c+i, y+j, z, mc('gold_block') if d > R-.8 else mc('smooth_quartz') if d > 2 else mc('gold_block')); s.set(c+i, y+j, z-1, mc('end_bricks'))
    [s.bar((c+round(math.sin(i*TAU/12)*9), y+round(math.cos(i*TAU/12)*9), z+1), (c+round(math.sin(i*TAU/12)*8), y+round(math.cos(i*TAU/12)*8), z+1), 0, mc('ochre_froglight')) for i in range(12)]; s.bar((c, y, z+1), (c-5, y+4, z+1), 0, mc('blackstone')); s.bar((c, y, z+1), (c, y+8, z+1), 0, mc('blackstone')); [s.box(c+x, G, z-1, c+x+1, G+5, z, mc('end_bricks')) for x in (-7, 6)]; s.box(c-1, G+1, z-1, c+1, G+4, z, A)
    spice(s, 6); return s.lights().ores(6)
def hourglass(k):
    s = core(I(k, seed=32)); c = s.c
    for x, z, H in ((c-13, c+1 if 0 else c-11, 20), (c+13, c+11, 16)):
        for j in range(H+1):
            v = abs(j/H*2-1); r = .8+4*v**.8; s.disc(x, G+1+j, z, r, mc('glass'), max(0, r-1))
            if 0 < j < H*.42: s.disc(x, G+1+j, z, max(.5, (r-1)*(1-j/(H*.42))+.4), mc('smooth_sandstone'))
            elif j > H*.62: s.disc(x, G+1+j, z, max(0, r-1.3), mc('smooth_sandstone')) if j < H*.86 else 0
            elif H*.42 <= j <= H*.62: s.set(x, G+1+j, z, mc('sandstone'))  # sand that stopped falling
        for y in (G, G+H+2): s.disc(x, y, z, 5.4, mc('gold_block') if y > G else mc('end_bricks'))
        [s.box(x+a, G+1, z+b, x+a, G+H+1, z+b, AX('quartz_block') if 0 else mc('end_stone_brick_wall')) for a, b in ((5, 0), (-5, 0), (0, 5), (0, -5))]
    spice(s, 4); return s.lights().ores(6)
def shatter(k):
    s = core(I(k, seed=33)); c = s.c; T = [mc('calcite'), mc('end_bricks'), mc('smooth_sandstone'), mc('gold_block')]
    for i in range(46):  # a tower, one second after something hit it
        a = i*2.4; q = 4.5+i*.24; y = G+4+i*.62; x, z = round(c+math.sin(a)*q), round(c+math.cos(a)*q); r = .6+s.r.random()*1.5*(1-i/70)
        if min(x, z) > 2 and max(x, z) < W-3 and y < 54: s.blob(x, round(y), z, r, T[int(s.r.integers(4)) if r < 1.2 else i % 3])
    for i in range(4): q = (i+.5)*TAU/4; x, z = round(c+math.sin(q)*12), round(c+math.cos(q)*12); s.box(x-1, G, z-1, x+1, G+3+i*2, z+1, mc('end_bricks'))
    spice(s, 4); return s.lights().ores(6)
def orchard(k): s = core(I(k, seed=34)); [deadtree(s, x, z, 5, 'cherry_log', 'cherry_leaves' if i % 3 else 'azalea_leaves_flowered') for i, (x, z) in enumerate(s.spot(10, 17, 9, 6))]; return s.lights().ores(6)
# ---- the Land of the Dead
def graves(k):
    s = core(I(k, seed=41)); c = s.c
    for i in (-15, -11, -7, 7, 11, 15):
        for j in (-15, -11, -7, 7, 11, 15):
            x, z = c+i, c+j; y = s.h(x, z)
            if y and math.hypot(i, j) < 19 and not s.at(x, y+1, z): t = int(s.r.integers(3)); s.box(x, y+1, z, x, y+1+(t > 0), z, mc(('deepslate_bricks', 'mossy_cobblestone', 'chiseled_deepslate')[t])); s.set(x, y+2+(t > 0), z, mc('deepslate_brick_slab')) if t != 1 else 0; zz = z+1; (s.set(x, s.h(x, zz), zz, mc('coarse_dirt')) if s.h(x, zz) else 0); (s.set(x, s.h(x, zz)+1, zz, mc('soul_lantern', hanging=False)) if (i+j) % 3 == 0 and s.h(x, zz) else 0)
    return s.lights().ores(6)
def ribs(k):
    s = core(I(k, seed=42)); c = s.c; O = AX('bone_block')
    for i in range(-3, 4):  # something very large lay down here
        z = c+i*5; r = 13-abs(i)*1.1; [s.bar(tuple(q), tuple(w), .5, O) for sgn in (1, -1) for q, w in [((c+sgn*round(math.cos(a)*r), G+round(math.sin(a)*r*1.05), z), (c+sgn*round(math.cos(a+.2)*r), G+round(math.sin(a+.2)*r*1.05), z)) for a in [j*.19 for j in range(-1, 7 if i % 2 else 6)]]]
    s.box(c-1, G+12, c-17, c+1, G+13, c+17, O); s.blob(c+9, G+3, c-18, 3.4, O); s.set(c+8, G+4, c-15, mc('verdant_froglight')); s.set(c+11, G+4, c-15, mc('verdant_froglight')); s.box(c-1, G+1, c-2, c+1, G+10, c+2, A); s.set(c, G+1, c, 'gs:rift_core'); return s.lights().ores(6)
def willows(k): s = core(I(k, seed=43)); [deadtree(s, x, z, 8+i % 3*2) for i, (x, z) in enumerate(s.spot(10, 17, 9, 6))]; s.pool(s.c+10, s.c-10, 3, 'water'); return s.lights().ores(6)
def procession(k):
    s = core(I(k, seed=44)); c = s.c
    for i in range(16):
        q = (i+.5)*TAU/16; r = 13+(i % 2)*3.4; x, z = round(c+math.sin(q)*r), round(c+math.cos(q)*r); y = s.h(x, z)
        if y is None or min(abs(x-c), abs(z-c)) < 3: continue
        h = 5+(i*3) % 5; s.box(x, y+1, z, x, y+h, z, mc('polished_deepslate')); s.set(x, y+1, z, mc('chiseled_deepslate')); s.disc(x, y+h+1, z, 1, mc('deepslate_tiles')); dx = 1 if x < c else -1; s.set(x+dx, y+h, z, mc('soul_lantern', hanging=True)); s.set(x-dx, y+h, z, mc('soul_lantern', hanging=True))
    return s.lights().ores(6)
def heart(k):
    """where the owner lives: a flat floor of radius 20 and a ring of scenery that nobody has to climb"""
    s = I(k, B, 66, 60, r=29., flat=24, hills=2.); c, p = s.c, s.k; w, t, l = full(p['way']), full(p['trim']), full(p['lamp']); f = s.mix([(p['way'], 5), (p['top'][0][0], 1.4)]); s.disc(c, G, c, 21.4, lambda x, z: f()); [s.disc(c, G, c, r, t, r-.7) for r in (21, 13, 5)]; [s.set(round(c+math.sin(i*TAU/12)*r), G, round(c+math.cos(i*TAU/12)*r), l) for r in (9, 17) for i in range(12)]; s.set(c, G, c, l)
    for i in range(16):
        q = (i+.5)*TAU/16; x, z = round(c+math.sin(q)*24.5), round(c+math.cos(q)*24.5); h = 9+(i*5) % 7
        if min(abs(x-c), abs(z-c)) < 5: continue
        if k == 'tide': s.bar((x, G, z), (round(c+math.sin(q)*21.5), G+h+4, round(c+math.cos(q)*21.5)), 1, mc('prismarine_bricks')); s.set(round(c+math.sin(q)*21.5), G+h+6, round(c+math.cos(q)*21.5), l)
        elif k == 'ember': s.box(x-1, G, z-1, x+1, G+h, z+1, mc('polished_blackstone_bricks')); s.box(x, G+h, z, x, G+h+1, z, mc('magma')); s.box(x-1, G+3, z-1, x+1, G+3, z+1, t)
        elif k == 'hour': s.box(x, G, z, x, G+h, z, mc('quartz_bricks')); s.disc(x, G+h+1, z, 1.6, t); s.blob(x, G+h+6, z, 1.4, mc('end_bricks')); s.set(x, G+h+2, z, l)
        else: s.bar((x, G, z), (round(c+math.sin(q)*26.5), G+h//2+3, round(c+math.cos(q)*26.5)), 1, AX('bone_block')); s.bar((round(c+math.sin(q)*26.5), G+h//2+3, round(c+math.cos(q)*26.5)), (round(c+math.sin(q)*21), G+h+7, round(c+math.cos(q)*21)), .5, AX('bone_block')); s.set(round(c+math.sin(q)*21), G+h+6, round(c+math.cos(q)*21), mc('soul_lantern', hanging=True))
    if k == 'ember': [s.pool(c+x, c+z, 2, 'lava') for x, z in ((19, 19), (-19, 19), (19, -19), (-19, -19)) if s.h(c+x, c+z)]
    return s
KINDS = {'tide': (reef, wreck, shrine, falls), 'ember': (anvil, foundry, basalt, chains), 'hour': (clock, hourglass, shatter, orchard), 'grave': (graves, ribs, willows, procession)}
def build():
    out = {}
    for k, L in KINDS.items():
        out[f'isle_{k}_start'] = start(k); out[f'isle_{k}_heart'] = heart(k)
        for i, f in enumerate(L): out[f'isle_{k}_{i}'] = f(k)
    return {n: (s, 'isle') for n, s in out.items()}
