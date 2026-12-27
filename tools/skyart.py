"""Skies for the scenes that play in heaven: a panorama on twelve panels plus a lid and a floor, always centred on the camera.
Each pixel is coloured by the direction it is seen in, so no seams show where the panels meet."""
import math, numpy as np
from PIL import Image
R, H, PW, TW, TH, N = 144, 144, 1024, 1024, 512, 12
SKIES = ['heaven', 'dawnsky']
def _noise(seed, p, f):
    """value noise on the direction vector p (…,3)"""
    r = np.random.default_rng(seed); G = r.random((24, 24, 24)); q = (p*f+50) % 23; i = q.astype(int); t = q-i; t = t*t*(3-2*t); o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): o = o+G[(i[..., 0]+a) % 23, (i[..., 1]+b) % 23, (i[..., 2]+c) % 23]*np.abs(1-a-t[..., 0])*np.abs(1-b-t[..., 1])*np.abs(1-c-t[..., 2])
    return o
def fbm(seed, p, f, n=4): return sum(_noise(seed+i, p, f*2**i)*.5**i for i in range(n))/sum(.5**i for i in range(n))
def hexc(h): return np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], float)
def ramp(t, stops):
    t = np.clip(t, 0, 1); xs = [s[0] for s in stops]; cs = np.array([hexc(s[1]) for s in stops]); return np.stack([np.interp(t, xs, cs[:, k]) for k in range(3)], -1)
def steps(c, n=26): return np.round(c/255*n)/n*255
def colour(kind, d):
    """d: unit directions (…,3), y up"""
    y = d[..., 1]; e = (y+1)/2; h, w = y.shape; rng = np.random.default_rng(7 if kind == 'heaven' else 9)
    low = np.clip((.66-y)*5, 0, 1)  # nothing with a direction reaches the lid, so the lid fits whichever way round it is laid
    if kind == 'heaven':
        c = ramp(e, [(0, '#1a1440'), (.34, '#4a2f7e'), (.46, '#a05aa8'), (.52, '#e89ab0'), (.57, '#7a4fa8'), (.68, '#2c2468'), (.85, '#120f3a'), (1, '#0a0824')])
        band = np.exp(-((d[..., 0]*.55+y*.8-d[..., 2]*.25)/.26)**2); n = fbm(3, d, 3.2, 5); m = fbm(31, d, 7, 4); neb = np.clip(band*(n*1.9-.55), 0, 1)*np.clip((y+.05)*5, 0, 1)*low
        c = c+neb[..., None]*ramp(m, [(.3, '#3040c0'), (.5, '#b050e0'), (.7, '#ffb0d0')])*.75
        az = np.arctan2(d[..., 0], d[..., 2]); cur = .32+.09*np.sin(az*3+1)+.05*np.sin(az*7); au = np.exp(-np.clip(y-cur, 0, 9)/.16)*np.clip((y-cur+.02)*40, 0, 1)*(.55+.45*np.sin(az*46+3*np.sin(az*9)))*np.clip(np.sin(az*2+.7)*1.6, 0, 1)*low; c = c+au[..., None]*hexc('#50ffd0')*.42
        star = rng.random((h, w)); up_ = np.clip((y+.1)*3, 0, 1); s = star > 1-.0065*up_; c[s] = np.maximum(c[s], rng.choice([170, 215, 255], s.sum())[:, None]*np.array([.95, .97, 1])); dens = (star > .965) & (neb > .3); c[dens] += 70
        big = np.argwhere(star > 1-.0004*up_)
        for a, b in big:
            for k in range(-2, 3):
                for u, v in ((a+k, b), (a, b+k)):
                    if 0 <= u < h and 0 <= v < w: c[u, v] = np.maximum(c[u, v], [255, 250, 225] if abs(k) < 2 else [170, 180, 230])
        q = np.array([-.62, .4, .66]); q = q/np.linalg.norm(q); g = d@q; ang = np.arccos(np.clip(g, -1, 1)); moon = ang < .13; c = c+np.exp(-np.clip(ang-.13, 0, 9)/.09)[..., None]*hexc('#8a78ff')*.5; shade = np.clip(.62+(d[..., 1]-q[1])*2.2-(d[..., 0]-q[0])*2+(fbm(77, d, 16, 3)-.5)*.7, .25, 1); c[moon] = (shade[..., None]*hexc('#ffe8c8'))[moon]
        ax = np.cross(q, [.3, 1, .1]); ax /= np.linalg.norm(ax); bx = np.cross(q, ax); u, v = d@ax, d@bx; rr = np.hypot(u/.27, v/.07); ring = (rr > .82) & (rr < 1.05) & ~(moon & (v < 0)) & (g > 0); c[ring] = c[ring]*.35+hexc('#ffd488')*.65
    else:
        c = ramp(e, [(0, '#f8c8a0'), (.4, '#ffd9a8'), (.5, '#fff0c8'), (.58, '#ffc890'), (.7, '#f090a0'), (.86, '#8a6ac8'), (1, '#4a50a8')])
        n = fbm(5, d*np.array([1, 3.4, 1]), 2.6, 5); k = np.clip((n-.5)*7, 0, 1)*np.clip(1.2-np.abs(y-.12)*2.1, 0, 1)*low; lit = fbm(5, (d+[0, .05, 0])*np.array([1, 3.4, 1]), 2.6, 5); c = c*(1-k[..., None]*.75)+ramp(np.clip((n-lit)*7+.5, 0, 1), [(0, '#d87a9a'), (.5, '#ffd0b0'), (1, '#fffbe8')])*k[..., None]*.75
        q = np.array([.1, .16, 1.]); q /= np.linalg.norm(q); ang = np.arccos(np.clip(d@q, -1, 1)); az = np.arctan2(d[..., 0]-q[0], d[..., 1]-q[1]); c = c+(np.exp(-ang/.24)*low*(1+.35*np.sin(az*14)))[..., None]*hexc('#fff0b0')*.75; c[ang < .1] = hexc('#fffdf0')
    return steps(np.clip(c, 0, 255))
def build(path, name, kind):
    im = np.zeros((TH, TW, 4), 'uint8'); im[..., 3] = 255
    x = (np.arange(PW)+.5)/PW; i = np.floor(x*N); f = (x*N-i-.5)*2*math.tan(math.pi/N); a = i*2*math.pi/N; dx, dz = np.sin(a)+f*np.cos(a), np.cos(a)-f*np.sin(a); yy = 1-2*(np.arange(256)+.5)/256
    d = np.stack([np.tile(dx, (256, 1)), np.tile(yy[:, None]*H/R, (1, PW)), np.tile(dz, (256, 1))], -1); im[:256, :, :3] = colour(kind, d/np.linalg.norm(d, axis=-1, keepdims=True))
    g = (np.arange(256)+.5)/128-1; X, Z = np.meshgrid(g*1.06, g*1.06)
    for j, s in enumerate((1, -1)): d = np.stack([X, np.full_like(X, s*H/R), Z], -1); im[256:512, j*256:j*256+256, :3] = colour(kind, d/np.linalg.norm(d, axis=-1, keepdims=True))
    Image.fromarray(im, 'RGBA').save(path, optimize=True)
    w = 2*R*math.tan(math.pi/N); pw = PW/N; cubes = []
    # panel i faces direction a: Bedrock's model space has x mirrored against the texture, which the uv direction takes care of
    for k in range(N): cubes.append({'origin': [round(-w/2, 3), -H, R], 'size': [round(w, 3), 2*H, 0], 'pivot': [0, 0, 0], 'rotation': [0, round(k*360/N, 3), 0], 'uv': {'north': {'uv': [round(k*pw, 3), 0], 'uv_size': [round(pw, 3), 256]}}})
    q = round(R*1.06, 2)
    for j, y in enumerate((H, -H)): cubes.append({'origin': [-q, y, -q], 'size': [2*q, 0, 2*q], 'uv': {('down' if j == 0 else 'up'): {'uv': [j*256, 256], 'uv_size': [256, 256]}}})
    return {'description': {'identifier': 'geometry.'+name, 'texture_width': TW, 'texture_height': TH, 'visible_bounds_width': 40, 'visible_bounds_height': 40, 'visible_bounds_offset': [0, 0, 0]}, 'bones': [{'name': 'root', 'pivot': [0, 0, 0], 'cubes': cubes}]}
