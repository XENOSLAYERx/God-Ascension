"""The kneeling titan as a mountain of blocks: the animated model in the last frame of titan.kneel, filled with stone. systems/titans.js swaps one for the other."""
import json, math, numpy as np
from structs import S, A, BP
mc = lambda n, **k: ('minecraft:'+n, tuple(sorted(k.items()))) if k else 'minecraft:'+n
SCALE = 7/16
def pose():
    KN = {'leftLeg': [-84, 8, 0], 'rightLeg': [14, 0, 0], 'leftShin': [86, 0, 0], 'rightShin': [74, 0, 0], 'body': [30, 0, 0], 'leftArm': [-40, 0, -8], 'rightArm': [-52, 0, 8], 'head': [24, 0, 0]}
    return {**{k: {'rotation': v} for k, v in KN.items()}, 'root': {'position': [0, -16, 0]}}
def R(rx, ry, rz):
    rx, ry, rz = map(math.radians, (-rx, -ry, rz)); cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])@np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])@np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
F = lambda p: np.array([-p[0], p[1], p[2]], float)
def boxes(m, ps):
    """every cube of the posed model as (corner, three edges, material, bone) in blocks, the way it stands in the world when it looks south"""
    mats = {}
    def world(n):
        if n in mats: return mats[n]
        b = m.bones[n]; A_, t = world(b['parent']) if b['parent'] else (np.eye(3), np.zeros(3)); r = list(b['rot'] or (0, 0, 0)); q = ps.get(n, {}).get('rotation', (0, 0, 0)); off = F(ps.get(n, {}).get('position', (0, 0, 0))); pv = F(b['pivot']); M = R(*[r[i]+q[i] for i in range(3)]); mats[n] = (A_@M, A_@(pv+off-M@pv)+t); return mats[n]
    W = lambda p: np.array([-p[0], p[1], -p[2]])*SCALE
    for n in m.order:
        A_, t = world(n)
        for c in m.bones[n]['cubes']:
            cr = R(*c['r']) if c['r'] else np.eye(3); cp = F(c['p']) if c['p'] is not None else np.zeros(3); o, z = np.array(c['o'], float), np.array(c['s'], float); P = lambda *u: W(A_@(cr@(F(o+np.array(u)*z)-cp)+cp)+t); a = P(0, 0, 0); yield a, np.array([P(1, 0, 0)-a, P(0, 1, 0)-a, P(0, 0, 1)-a]), c['m'][0], n
def statue():
    import beings
    m = beings.build()['titan']; L = list(boxes(m, pose())); V = np.array([a+u*E[0]+v*E[1]+w*E[2] for a, E, _, _ in L for u in (0, 1) for v in (0, 1) for w in (0, 1)]); lo, hi = np.floor(V.min(0)).astype(int)-1, np.ceil(V.max(0)).astype(int)+2; lo[1] = 0; w, h, l = map(int, hi-lo); s = S(w, h, l, 77); s.buried = False; s.off = lo
    x, y, z = np.meshgrid(*[np.arange(n)+.5 for n in (w, h, l)], indexing='ij'); C = np.stack([x+lo[0], y+lo[1], z+lo[2]], -1); r = np.random.default_rng(5); K = np.full((w, h, l), '', object); BN = np.full((w, h, l), '', object)
    for a, E, mat, b in L:
        q = (C-a)@np.linalg.inv(E); pad = .5/np.linalg.norm(E, axis=1)*.2; hit = ((q >= -pad) & (q <= 1+pad)).all(-1); K[hit] = mat; BN[hit] = b
    ST = [mc('stone'), mc('andesite'), mc('tuff'), mc('cobblestone')]
    for X, Y, Z in np.argwhere(K != ''):
        k = K[X, Y, Z]; top = Y+1 >= h or K[X, Y+1, Z] == ''; n = (math.sin(X*.5)+math.sin(Z*.45+1)+math.sin(Y*.6))/6+.5+r.random()*.2-.1
        if k == 'leaves': b = mc('oak_leaves', persistent_bit=True, update_bit=False)
        elif k == 'crystal': b = mc('ochre_froglight')
        elif k == 'gold': b = mc('raw_gold_block') if r.random() < .5 else mc('polished_andesite')
        elif k == 'rune': b = mc('shroomlight') if r.random() < .06 else mc('polished_andesite')
        elif top: b = mc('moss_block') if n > .32 else mc('mossy_cobblestone')
        else: b = ST[min(3, max(0, int(n*4)))] if r.random() > .02 else mc('ochre_froglight')
        s.set(X, Y, Z, b)
    # places where somebody can stand with room over their head, nearest to where the climb wants them
    full = (K != ''); free = lambda X, Y, Z: Y+3 >= h or not full[X, Y+1:Y+4, Z].any()
    def ledge(bone, tx, ty, tz, flat=1):
        best = None
        for X, Y, Z in np.argwhere(full):
            if bone and BN[X, Y, Z] != bone or K[X, Y, Z] == 'leaves' and bone != 'body': continue
            if not free(X, Y, Z) or not (1 <= X < w-1 and 1 <= Z < l-1): continue
            n = sum(full[X+i, Y, Z+j] and free(X+i, Y, Z+j) for i in (-1, 0, 1) for j in (-1, 0, 1)); d = abs(X+lo[0]-tx)+abs(Y-ty)*.8+abs(Z+lo[2]-tz)+(9-n)*1.4*flat
            if best is None or d < best[0]: best = (d, (int(X+lo[0]), int(Y+1), int(Z+lo[2])), n)
        return best
    top = h; P = {'knee': ledge('leftLeg', 4, 12, 5), 'handL': ledge('leftFore', 10, 9, 6), 'handR': ledge('rightFore', -10, 9, 6), 'shoulderL': ledge('leftArm', 11, 26, 2), 'shoulderR': ledge('rightArm', -11, 26, 2), 'back': ledge('body', 0, 24, -3), 'head': ledge('head', 0, 30, 9)}
    s.P = P; return s
def build():
    s = statue(); json.dump({'o': [int(v) for v in s.off], 'd': [int(v) for v in s.d], **{k: list(v[1]) for k, v in s.P.items()}}, open(f'{BP}/scripts/data/titan.json.tmp', 'w')); d = open(f'{BP}/scripts/data/titan.json.tmp').read(); import os; os.remove(f'{BP}/scripts/data/titan.json.tmp')
    open(f'{BP}/scripts/data/titan.js', 'w').write(f'// GENERATED by tools/titan.py: where the kneeling titan is placed (o, d) and where people can stand on it, measured from its feet when it looks south.\nexport const TITAN = {d};\n'); return {'titan_kneel': (s, 'isle')}
