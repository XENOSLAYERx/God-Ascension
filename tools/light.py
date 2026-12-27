"""Light for every building: finds each spot where a monster could appear and puts lamps there until none is left."""
import numpy as np
A = 'minecraft:air'
EMIT = {'gs:celestial_lamp': 15, 'gs:void_lamp': 15, 'gs:ember_lamp': 15, 'gs:light_bridge': 10, 'gs:divine_altar': 9, 'gs:temple_heart': 14, 'gs:gate_core': 12, 'gs:divine_forge': 8, 'gs:soul_altar': 10, 'gs:lore_tablet': 5, 'gs:town_heart': 12, 'minecraft:sea_lantern': 15, 'minecraft:lantern': 15, 'minecraft:soul_lantern': 10, 'minecraft:glowstone': 15, 'minecraft:shroomlight': 15, 'minecraft:magma': 3, 'minecraft:lava': 15, 'minecraft:crying_obsidian': 10, 'minecraft:torch': 14, 'minecraft:campfire': 15, 'minecraft:light_block_15': 15, 'minecraft:ochre_froglight': 15, 'minecraft:pearlescent_froglight': 15, 'minecraft:verdant_froglight': 15, 'minecraft:end_rod': 14, 'minecraft:jack_o_lantern': 15, 'minecraft:lit_pumpkin': 15, 'minecraft:amethyst_cluster': 5}
CLEAR = ('air', 'glass', 'leaves', 'fence', 'carpet', 'lantern', 'chest', 'bluet', 'allium', 'daisy', 'tulip', 'short_grass', 'ladder', 'wheat', 'water', 'light_bridge', 'light_block', 'torch', 'flower', 'poppy', 'fern', 'kelp', 'coral', 'chain', 'door', 'bars', 'banner', 'bell', 'rod', 'cluster', 'button', 'pressure', 'pot', 'crop', 'carrots', 'potatoes', 'beetroot', 'cobweb', 'web', 'vine', 'roots', 'lichen', 'campfire', 'lectern', 'candle', 'snow_layer', 'cauldron', 'brewing', 'grindstone', 'stonecutter', 'wall', 'head', 'bush', 'petals', 'seagrass', 'sapling', 'composter', 'anvil')
OPEN = ('air', 'carpet', 'bluet', 'allium', 'daisy', 'tulip', 'short_grass', 'light_block', 'flower', 'poppy', 'fern', 'button', 'petals', 'vine', 'snow_layer', 'torch', 'bush')
def boxsum(a, r):
    for ax, k in enumerate(r):
        if k: c = np.cumsum(np.pad(a, [(k+1, k) if i == ax else (0, 0) for i in range(3)]), ax); n = a.shape[ax]; a = np.take(c, range(2*k+1, 2*k+1+n), ax)-np.take(c, range(0, n), ax)
    return a
def solid(n): return n not in (A,) and (n in ('minecraft:sea_lantern', 'minecraft:jack_o_lantern', 'minecraft:lit_pumpkin') or not any(x in n.split(':')[1] for x in CLEAR))
def level(s):
    """Block light in every cell. Cells that the structure leaves alone (-1) count as open air."""
    n = [p[0] for p in s.pal]+[A]; em = np.array([EMIT.get(x, 0) for x in n]); op = np.array([solid(x) for x in n]); g = s.g; L = em[g].astype(int); O = op[g]
    return spread(L, O), O
def spread(L, O):
    for _ in range(15):
        P = np.pad(L, 1); M = np.maximum.reduce([P[:-2, 1:-1, 1:-1], P[2:, 1:-1, 1:-1], P[1:-1, :-2, 1:-1], P[1:-1, 2:, 1:-1], P[1:-1, 1:-1, :-2], P[1:-1, 1:-1, 2:]])-1; M[O] = 0; N = np.maximum(L, M)
        if (N == L).all(): break
        L = N
    return L
def spots(s, L, O, need=8):
    void = getattr(s, 'buried', False)  # cells left alone are rock around a buried place, and open air around any other
    """Where something with legs could stand: solid under it, two free cells."""
    n = [p[0] for p in s.pal]+[A]; fr = np.array([any(x in q.split(':')[1] for x in OPEN) for q in n[:-1]]+[not void])[s.g]; ok = np.zeros_like(O); ok[:, 1:-1] = O[:, :-2] & fr[:, 1:-1] & fr[:, 2:] & (s.g[:, :-2] >= 0); return ok & (L < need), ok
KEEP = ('furnace', 'pumpkin', 'altar', 'tablet', 'heart', 'core', 'forge', 'chest', 'water', 'jigsaw', 'bridge', 'lava', 'magma', 'seal', 'glass')
STYLE = {'crypt': ('minecraft:ochre_froglight', 'minecraft:lantern'), 'gaol': ('minecraft:shroomlight', 'minecraft:lantern'), 'isle': ('gs:celestial_lamp', 'minecraft:lantern'), 'celestial': ('gs:celestial_lamp', 'minecraft:lantern'), 'void': ('gs:void_lamp', 'gs:void_lamp'), 'ember': ('gs:ember_lamp', 'minecraft:lantern'), 'town': ('gs:celestial_lamp', 'minecraft:lantern'), 'ruin': ('gs:celestial_lamp', 'minecraft:lantern')}
def light(s, style='celestial', need=8, limit=400):
    """Hangs lanterns where there is a ceiling, stands them by the walls, sets lamps into open floors, and uses invisible light on roofs. Returns what was added."""
    floor, hang = STYLE[style]; out = []; w, h, l = s.d; cap = {}
    L, O = level(s)
    for _ in range(limit):
        bad, ok = spots(s, L, O, need)
        for q in cap: bad[q] = False
        if not bad.any(): break
        F = boxsum(bad.astype(float), (4, 1, 4))*bad+bad*1e-6; x, y, z = np.unravel_index(F.argmax(), F.shape); name = lambda a, b, c: s.pal[s.g[a, b, c]][0] if 0 <= a < w and 0 <= b < h and 0 <= c < l and s.g[a, b, c] >= 0 else None
        up = next((i for i in range(2, 30) if y+i < h and O[x, y+i, z]), 0); under = name(x, y-1, z); best = None
        if up == 0 and y > getattr(s, 'ground', 0)+4: b = (x, y+1, z, 'minecraft:light_block_15')
        elif 3 <= up <= 6 and name(x, y+up-1, z) in (A, None): b = (x, y+up-1, z, ('minecraft:lantern', (('hanging', True),)) if hang == 'minecraft:lantern' else None); b = b if b[3] else (x, y+up, z, hang)
        else:
            near = [(x+a, z+c) for a in range(-2, 3) for c in range(-2, 3) if 0 <= x+a < w and 0 <= z+c < l and ok[x+a, y, z+c] and name(x+a, y, z+c) in (A, None) and any(0 <= x+a+i < w and 0 <= z+c+j < l and O[x+a+i, y, z+c+j] and O[x+a+i, y+1, z+c+j] for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
            if near and hang == 'minecraft:lantern': q = min(near, key=lambda q: abs(q[0]-x)+abs(q[1]-z)); b = (q[0], y, q[1], ('minecraft:lantern', (('hanging', False),)))
            elif under and any(k in under for k in ('grass', 'dirt', 'sand', 'path', 'moss', 'podzol')) and y+1 < h and name(x, y+1, z) in (A, None): s.set(x, y, z, 'minecraft:oak_fence' if style != 'void' else 'gs:void_brick'); out.append((x, y, z, s.pal[s.g[x, y, z]])); b = (x, y+1, z, ('minecraft:lantern', (('hanging', False),)) if style != 'void' else 'gs:void_lamp')
            elif under and not any(k in under for k in KEEP): b = (x, y-1, z, floor)
            else: b = (x, y+1, z, 'minecraft:light_block_15')
        if name(b[0], b[1], b[2]) and any(k in name(b[0], b[1], b[2]) for k in KEEP): b = (x, y+1, z, 'minecraft:light_block_15')
        before = s.g[b[0], b[1], b[2]]; s.set(*b)
        if s.g[b[0], b[1], b[2]] == before: cap[(x, y, z)] = 1
        else:
            i, j, k = b[:3]; W = tuple(slice(max(0, c-16), c+17) for c in (i, j, k)); nm = s.pal[s.g[i, j, k]][0]; O[i, j, k] = solid(nm); L[i, j, k] = EMIT.get(nm, 0); L[W] = spread(L[W], O[W])
            out.append((int(b[0]), int(b[1]), int(b[2]), s.pal[s.g[b[0], b[1], b[2]]]))
    return out
def dark(s, need=8): L, O = level(s); bad, ok = spots(s, L, O, need); return int(bad.sum()), int(ok.sum())
