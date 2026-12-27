"""Bedrock geometry builder: bones + cubes, automatic box-UV packing, material painter, software preview."""
import json, math, os
import numpy as np
from PIL import Image
from content import RP
import pix
K = 1  # texture pixels per model unit (never mix densities)
class Model:
    def __init__(s, name, tw=128, th=128, vis=(4, 4, 1.5)): s.name, s.tw, s.th, s.vis, s.bones, s.order = name, tw, th, vis, {}, []
    def bone(s, n, pivot=(0, 0, 0), parent=None, rot=None, binding=None, locators=None): s.bones[n] = dict(name=n, pivot=pivot, parent=parent, rot=rot, binding=binding, cubes=[], loc=locators); s.order.append(n); return n
    def cube(s, b, o, size, mat, rot=None, pivot=None, inflate=0, mirror=False):
        s.bones[b]['cubes'].append(dict(mir=mirror, o=o, s=size, m=mat, r=rot, p=pivot or tuple(o[i]+size[i]/2 for i in range(3)), i=inflate)); return s
    def pair(s, bl, br, o, size, mat, rot=None, pivot=None, inflate=0):
        """add to left bone (+x) and mirrored to right bone"""
        p = pivot or tuple(o[i]+size[i]/2 for i in range(3)); s.cube(bl, o, size, mat, rot, p, inflate)
        s.cube(br, (-(o[0]+size[0]), o[1], o[2]), size, mat, rot and (rot[0], -rot[1], -rot[2]), (-p[0], p[1], p[2]), inflate)
    def declash(s):
        """two boxes sharing a face plane flicker in game: grow the later one by a hair until no plane is shared"""
        groups = {}
        for n in s.order:
            seen = groups.setdefault(n if s.bones[n]['rot'] else '', [])
            for c in s.bones[n]['cubes']:
                if c['r'] or 0 in c['s']: continue
                for _ in range(12):
                    i = c['i']; lo = [o-i for o in c['o']]; hi = [o+z+i for o, z in zip(c['o'], c['s'])]
                    if not any((abs(lo[a]-l[a]) < .04 or abs(hi[a]-h[a]) < .04) and all(lo[b] < h[b]-.1 and hi[b] > l[b]+.1 for b in range(3) if b != a) for l, h in seen for a in range(3)): break
                    c['i'] = round(i+.07, 3)
                seen.append((lo, hi))
    def pack(s):
        cs = [c for n in s.order for c in s.bones[n]['cubes']]; uniq = {}
        for c in cs: uniq.setdefault((tuple(math.ceil(v) for v in c['s']), c['m']), []).append(c)
        items = sorted(uniq.items(), key=lambda kv: -(kv[0][0][2]+kv[0][0][1])); x = y = h = 0
        while max(2*(z[0]+z[2]) for (z, _), _ in items) > s.tw: s.tw *= 2
        for (sz, m), group in items:
            w_, h_ = 2*(sz[0]+sz[2]), sz[1]+sz[2]
            if x+w_ > s.tw: x, y, h = 0, y+h, 0
            assert w_ <= s.tw, (s.name, 'cube too wide', sz)
            for c in group: c['uv'] = (x, y)
            x += w_; h = max(h, h_)
        s.used = y+h
        while s.used > s.th: s.th *= 2
        while s.used*2 <= s.th and s.th > 16: s.th //= 2
        s.uniq = items
    def paint(s, path):
        im = np.zeros((s.th*K, s.tw*K, 4), 'float32')
        for idx, ((sz, m), g) in enumerate(s.uniq):
            u, v = g[0]['uv']; w, h, d = sz
            for face, x0, y0, fw, fh in (('up', u+d, v, w, d), ('down', u+d+w, v, w, d), ('east', u, v+d, d, h), ('north', u+d, v+d, w, h), ('west', u+d+w, v+d, d, h), ('south', u+2*d+w, v+d, w, h)):
                if fw and fh: im[y0:y0+fh, x0:x0+fw] = getattr(pix, m[0])(face, fw, fh, pix.R(s.name, m, sz, face), *m[1:])
        os.makedirs(os.path.dirname(path), exist_ok=True); s.img = Image.fromarray(im.clip(0, 255).astype('uint8'), 'RGBA'); s.img.save(path, optimize=True)
    # A bound bone is placed so that the parent's pivot lands on (0,24,0) of the attachable, hence the arm offsets.
    SH = {"'leftArm'": (-5, 2, 0), "'rightArm'": (5, 2, 0)}
    def geo(s):
        out = []
        for n in s.order:
            b = s.bones[n]; dx, dy, dz = s.SH.get(b['binding'], (0, 0, 0)); mv = lambda q: [round(q[0]+dx, 3), round(q[1]+dy, 3), round(q[2]+dz, 3)]; e = {'name': n, 'pivot': mv(b['pivot'])}
            if b['parent']: e['parent'] = b['parent']
            if b['rot']: e['rotation'] = list(b['rot'])
            if b['binding']: e['binding'] = b['binding']
            if b['loc']: e['locators'] = b['loc']
            if b['cubes']: e['cubes'] = [{k: v for k, v in dict(origin=mv(c['o']), size=list(c['s']), uv=c['uv'] if isinstance(c['uv'], dict) else list(c['uv']), pivot=mv(c['p']) if c['r'] else None, rotation=list(c['r']) if c['r'] else None, inflate=c['i'] or None, mirror=c.get('mir') or None).items() if v is not None} for c in b['cubes']]
            out.append(e)
        return {'description': {'identifier': 'geometry.'+s.name, 'texture_width': s.tw, 'texture_height': s.th, 'visible_bounds_width': s.vis[0], 'visible_bounds_height': s.vis[1], 'visible_bounds_offset': [0, s.vis[2], 0]}, 'bones': out}
    # --- preview (orthographic, z-buffered). Same rotation conventions as Blockbench's Bedrock importer.
    def render(s, size=256, yaw=30, pitch=-12, pose=None, scale=None, bg=(52, 56, 74), center=None, real=False):
        """real=True shows it the way the game does: u runs from the creature's right to its left, and the picture is not mirrored"""
        def R(rx, ry, rz):
            rx, ry, rz = map(math.radians, (-rx, -ry, rz)); cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
            return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])@np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])@np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
        F = lambda p: np.array([-p[0], p[1], p[2]], float); mats = {}
        def world(n):
            if n in mats: return mats[n]
            b = s.bones[n]; A, t = world(b['parent']) if b['parent'] and b['parent'] in s.bones else (np.eye(3), np.zeros(3)); r = list(b['rot'] or (0, 0, 0)); ps = (pose or {}).get(n, {}); q = ps.get('rotation', (0, 0, 0)); pv = F(b['pivot']); off = F(ps.get('position', (0, 0, 0))); M = R(*[r[i]+q[i] for i in range(3)])
            mats[n] = (A@M, A@(pv+off-M@pv)+t); return mats[n]
        V = (np.array([[1, 0, 0], [0, math.cos(math.radians(pitch)), -math.sin(math.radians(pitch))], [0, math.sin(math.radians(pitch)), math.cos(math.radians(pitch))]])@np.array([[math.cos(math.radians(yaw)), 0, math.sin(math.radians(yaw))], [0, 1, 0], [-math.sin(math.radians(yaw)), 0, math.cos(math.radians(yaw))]]))
        tex = np.array(s.img).astype(float); quads = []
        for n in s.order:
            A, t = world(n)
            for c in s.bones[n]['cubes']:
                i = c['i']; o = np.array(c['o'], float)-i; z = np.array(c['s'], float)+2*i; cr = R(*c['r']) if c['r'] else np.eye(3); cp = F(c['p']); per = c['uv'] if isinstance(c['uv'], dict) else None; u, v = (0, 0) if per else c['uv']; w, h, d = [math.ceil(q) for q in c['s']]
                def P(x, y, zz): x = 1-x if real and not c.get('mir') else x; q = F((o[0]+x*z[0], o[1]+y*z[1], o[2]+zz*z[2])); q = cr@(q-cp)+cp; return V@(A@q+t)
                for fi, (fc, (fu, fv, fw, fh)) in enumerate({((1, 1, 0), (0, 1, 0), (1, 0, 0)): (u+d, v+d, w, h), ((0, 1, 1), (1, 1, 1), (0, 0, 1)): (u+2*d+w, v+d, w, h), ((1, 1, 1), (1, 1, 0), (1, 0, 1)): (u, v+d, d, h), ((0, 1, 0), (0, 1, 1), (0, 0, 0)): (u+d+w, v+d, d, h), ((1, 1, 1), (0, 1, 1), (1, 1, 0)): (u+d, v, w, d), ((1, 0, 1), (0, 0, 1), (1, 0, 0)): (u+d+w, v, w, d)}.items()):
                    if per: f_ = per.get(('north', 'south', 'east', 'west', 'up', 'down')[fi]); (fu, fv), (fw, fh) = (f_['uv'], f_['uv_size']) if f_ else ((0, 0), (0, 0))
                    if fw and fh: quads.append((P(*fc[0]), P(*fc[1]), P(*fc[2]), fu*K, fv*K, fw*K, fh*K))
        pts = np.array([p for q in quads for p in (q[0], q[1], q[2], q[1]+q[2]-q[0])]); lo, hi = pts.min(0), pts.max(0); sc = scale or size*.92/max(hi[0]-lo[0], hi[1]-lo[1]); mid = (lo+hi)/2 if center is None else np.array(center)
        img = np.zeros((size, size, 3))+(bg or 0); zb = np.full((size, size), 1e9)
        for a, b, c, fu, fv, fw, fh in quads:
            e1, e2 = b-a, c-a; N = np.cross(e1, e2); N = N/(np.linalg.norm(N)+1e-9); lit = min(1.0, .72+.26*abs(N[1])+.22*abs(N[2])); nn = max(2, int(np.linalg.norm(e1)*sc*1.5)); mm = max(2, int(np.linalg.norm(e2)*sc*1.5)); g1, g2 = np.meshgrid((np.arange(nn)+.5)/nn, (np.arange(mm)+.5)/mm)
            p = a+g1[..., None]*e1+g2[..., None]*e2; X = ((p[..., 0]-mid[0])*sc+size/2).astype(int); Y = (size/2-(p[..., 1]-mid[1])*sc).astype(int); T = tex[(fv+g2*fh).astype(int).clip(0, tex.shape[0]-1), (fu+g1*fw).astype(int).clip(0, tex.shape[1]-1)]
            ok = (X >= 0) & (X < size) & (Y >= 0) & (Y < size) & (T.sum(-1) > 0); X, Y, Z, T = X[ok], Y[ok], p[..., 2][ok], T[ok]; od = np.argsort(-Z); X, Y, Z, T = X[od], Y[od], Z[od], T[od]; q = Z < zb[Y, X]; zb[Y[q], X[q]] = Z[q]; em = (T[q][:, 3:4] < 200); img[Y[q], X[q]] = T[q][:, :3]*np.where(em, 1.0, lit)
        
        if real: img, zb = img[:, ::-1], zb[:, ::-1]
        if bg is None: return Image.fromarray(np.dstack([img, np.where(zb < 1e9, 255, 0)]).clip(0, 255).astype('uint8'), 'RGBA')
        return Image.fromarray(img.clip(0, 255).astype('uint8'))
