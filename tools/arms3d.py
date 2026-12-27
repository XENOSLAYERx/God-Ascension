"""Weapons for the player's hand. Each one is drawn once as a side view (tip on the left, grip at 0,0, units = model units) and then cut into a solid:
thin at the edges, thick in the middle, with raised guards, gems and bands. The game model, its texture and the inventory icon all come from the same drawing."""
import math
import numpy as np
from PIL import Image
from model import Model
from pix import pal, hx
U = .6; W, H = 80, 48; X1, Y1 = 32., 14.4  # canvas: x from +32 (tip) to -16, y from +14.4 to -14.4
GOLD, WOOD, IRON = '#e0a838', '#7a5232', '#aab4c4'
def mixc(a, b, k): a, b = hx(a), hx(b); return '#%02x%02x%02x' % tuple(int(a[i]*(1-k)+b[i]*k) for i in range(3))
def inside(P, x, y):
    m = np.zeros(x.shape, bool); n = len(P)
    for i in range(n):
        (x0, y0), (x1, y1) = P[i], P[(i+1) % n]
        if y0 == y1: continue
        c = (y0 > y) != (y1 > y); m ^= c & (x < (x1-x0)*(y-y0)/(y1-y0)+x0)
    return m
def depth(m):
    d = np.zeros(m.shape, int); k = m.copy(); n = 0
    while k.any(): n += 1; d[k] = n; q = np.pad(k, 1); k = k & q[:-2, 1:-1] & q[2:, 1:-1] & q[1:-1, :-2] & q[1:-1, 2:]
    return d
class Art:
    def __init__(s, t=1): s.o = np.zeros((H, W, 4)); s.T = np.zeros((H, W)); s.edge = np.zeros((H, W), bool); s.t = t; j, i = np.mgrid[0:H, 0:W]; s.i, s.j = i, j; s.x = X1-(i+.5)*U; s.y = Y1-(j+.5)*U; s.fins = []
    def put(s, m, mat, c, t=.8, sl=.35, c2=None, rnd=None):
        """rnd: half thickness per pixel, for round things"""
        if not m.any(): return s
        d = depth(m); q = np.pad(m, 1); top = m & ~q[:-2, 1:-1]; bot = m & ~q[2:, 1:-1]; lf = m & ~q[1:-1, :-2]; tn = np.full((H, W), 3); al = np.full((H, W), 255); i, j = s.i, s.j; cc = np.zeros((H, W), int)
        n = np.cumsum(m, 0); half = n > (m.sum(0)[None]+1)//2  # below the ridge
        if mat == 'blade': tn[:] = np.where(half, 2, 4); tn[m & (d == 1)] = np.where(half, 4, 6)[m & (d == 1)]; r = m & (d >= 3) & (n == (m.sum(0)[None]+1)//2); tn[r] = 5; s.edge |= m & (d == 1)
        elif mat == 'edge': tn[:] = np.where(d == 1, 6, np.where(d == 2, 5, np.where(d < 5, 3, 2))); s.edge |= m & (d == 1)
        elif mat == 'gold': tn[:] = 3; tn[top | lf] = 5; tn[bot] = 1; tn[m & top & ((i+j) % 5 == 0)] = 6
        elif mat == 'crystal': b = ((i*2+j*3)//5) % 4; tn[:] = np.choose(b, [3, 4, 5, 3]); tn[top] = 6; tn[bot] = 2; al[:] = 110
        elif mat == 'glow': tn[:] = np.where(d == 1, 4, np.where(d == 2, 5, 6)); al[:] = 25
        elif mat == 'line': tn[:] = 5; tn[m & ((i+j) % 4 == 0)] = 6; al[:] = 25
        elif mat == 'wrap': tn[:] = np.where(((i+j)//2) % 2, 3, 1); tn[top] += 1; tn[bot] -= 1
        elif mat == 'wood': tn[:] = 3; tn[top] = 5; tn[bot] = 1; tn[m & ((i*7+j*13) % 11 < 2)] -= 1; tn[m & ~bot & ((i+j*5) % 13 == 0)] = 1
        elif mat == 'stone': h = np.repeat(np.repeat((np.mgrid[0:H//2, 0:W//2+0][1]*7+np.mgrid[0:H//2, 0:W//2][0]*11) % 5, 2, 0), 2, 1); tn[:] = np.choose(h, [3, 4, 3, 2, 3]); tn[top] = 5; tn[bot] = 1; tn[lf] = 4
        elif mat == 'flame': cc = np.where(d == 1, 0, 1); tn[:] = np.where(d == 1, 3, np.where(d == 2, 4, 6)); al[:] = 25
        elif mat == 'dark': tn[:] = np.where(half, 1, 2); tn[top] = 4; tn[bot] = 0
        elif mat == 'leaf': tn[:] = np.where(half, 2, 4); tn[m & (n == (m.sum(0)[None]+1)//2)] = 5
        elif mat == 'flat': pass
        P, P2 = pal(c), pal(c2 or c); tn = tn.clip(0, 6)
        for k in range(7): s.o[m & (tn == k) & (cc == 0)] = [*P[k], 0]; s.o[m & (tn == k) & (cc == 1)] = [*P2[k], 0]
        s.o[..., 3] = np.where(m, al, s.o[..., 3]); h = rnd if rnd is not None else np.minimum(t, .3+(d-1)*sl); s.T = np.where(m, np.maximum(h, np.where(s.T > 0, s.T+.18, 0)), s.T); return s
    def poly(s, P, mat, c, t=.8, sl=.35, c2=None): return s.put(inside(P, s.x, s.y), mat, c, t, sl, c2)
    def shape(s, x0, x1, up, dn, mat, c, t=.8, sl=.35, c2=None, mid=lambda k: 0):
        """a blade from x0 to x1: up and dn give the height above and below the middle line for k from 0 to 1"""
        k = (s.x-x0)/(x1-x0); K = k.clip(0, 1); f = np.vectorize(lambda q: mid(q)+up(q)); g = np.vectorize(lambda q: mid(q)-dn(q)); return s.put((k >= 0) & (k <= 1) & (s.y < f(K)) & (s.y > g(K)), mat, c, t, sl, c2)
    def disc(s, x, y, r, mat, c, t=None, c2=None): e = np.hypot(s.x-x, s.y-y); return s.put(e < r, mat, c, c2=c2, rnd=np.sqrt(np.maximum(.09, r*r-e*e))*(t or 1))
    def ring(s, x, y, r, w, mat, c, t=.6, a0=0, a1=360): e = np.hypot(s.x-x, s.y-y); a = np.degrees(np.arctan2(s.y-y, s.x-x)) % 360; return s.put((e < r) & (e > r-w) & ((a >= a0) & (a <= a1) if a0 <= a1 else (a >= a0) | (a <= a1)), mat, c, t, .4)
    def path(s, P, w, mat, c, t=.6, sl=.4, c2=None, w1=None):
        """a bent bar or vine; the width goes from w to w1"""
        m = np.zeros((H, W), bool); L = [0]
        for a, b in zip(P, P[1:]): L.append(L[-1]+math.dist(a, b))
        for n, (a, b) in enumerate(zip(P, P[1:])):
            dx, dy = b[0]-a[0], b[1]-a[1]; q = (((s.x-a[0])*dx+(s.y-a[1])*dy)/(dx*dx+dy*dy+1e-9)).clip(0, 1); k = (L[n]+q*(L[n+1]-L[n]))/L[-1]; ww = w+((w if w1 is None else w1)-w)*k; m |= np.hypot(s.x-a[0]-q*dx, s.y-a[1]-q*dy) < ww/2
        return s.put(m, mat, c, t, sl, c2)
    def both(s, f): f(1); f(-1); return s
    def bolt(s, x, y, a, L, w, mat, c, t=.5, c2=None):  # a spike
        r = math.radians(a); ca, sa = math.cos(r), math.sin(r); return s.poly([(x-sa*w/2, y+ca*w/2), (x+ca*L, y+sa*L), (x+sa*w/2, y-ca*w/2)], mat, c, t, .3, c2)
    # ---- shared parts
    def grip(s, x0=-4.2, x1=2.4, c='#4a2f26', w=1.9): return s.shape(x0, x1, lambda k: w/2, lambda k: w/2, 'wrap', c, 1, .5)
    def shaft(s, c=WOOD, x0=-13, x1=20, band=GOLD, w=1.75, mat='wood', bands=(-11, -4, 4, 13)):
        s.shape(x0, x1, lambda k: w/2, lambda k: w/2, mat, c, .85, .55); s.shape(-3, 3, lambda k: w/2+.1, lambda k: w/2+.1, 'wrap', mixc(c, '#1a1018', .5), 1, .5)
        for x in bands: s.shape(x-.6, x+.6, lambda k: w/2+.4, lambda k: w/2+.4, 'gold', band, 1.15, .6)
        s.poly([(x0, 1.3), (x0-1.6, .9), (x0-3, 0), (x0-1.6, -.9), (x0, -1.3)], 'gold', band, 1.2, .5); return s
    def gem(s, x, y, r, c): s.disc(x, y, r+.55, 'gold', GOLD, .8); return s.disc(x, y, r, 'glow', c)
S = lambda f=1.: (lambda k: f)
lerp = lambda *P: (lambda k: float(np.interp(k, [p[0] for p in P], [p[1] for p in P])))
D = {}
def arm(*names):
    def r(f):
        for n in names: D[n] = f
        return f
    return r
def flameblade(a, x0, x1, w, c, c1, c2): a.shape(x0, x1, lambda k: w*(1-k**2.2)*(1+.28*math.sin(k*21)), lambda k: w*(1-k**2.2)*(1+.28*math.sin(k*21+2.4)), 'flame', c, .8, .3, c1, mid=lambda k: .5*math.sin(k*10)*k)
# ---- the gods' own ---------------------------------------------------------------------------------
@arm('weapon_thunder')
def _(a, c):
    a.shaft('#3a4a7a', x1=17, band=GOLD, mat='dark'); p, q, d = c; a.both(lambda s: a.poly([(16, s*.6), (17, s*4.4), (20.4, s*5.6), (18.8, s*3.2), (21.4, s*2.4), (19, s*.6)], 'gold', GOLD, .8)); a.poly([(18, 2.3), (23, 3), (23.4, 1.3), (30.6, 1.6), (25.2, -1.2), (25, -.1), (18, -2.3)], 'blade', q, 1.1); a.poly([(17.4, .8), (22.6, 1.4), (23.8, .1), (28.4, .9), (24, -.6), (22.8, .3), (17.4, -.8)], 'line', '#fff6b0', 1.4); a.both(lambda s: a.path([(14, s*.9), (12.6, s*2.6), (11, s*2), (9.4, s*3.4)], .75, 'line', p, .4)); a.gem(16.6, 0, 1.4, p); a.fins += [(20, 5, 60), (20, -5, -60), (10, 3, 130), (10, -3, -130)]
@arm('weapon_fire')
def _(a, c):
    p, q, d = c; a.grip(); flameblade(a, 4, 25.5, 3, '#ff5a1c', '#ffb02a', 0); a.shape(4, 21, lerp((0, 1.5), (.8, 1), (1, 0)), lerp((0, 1.5), (.8, 1), (1, 0)), 'blade', '#5a2a24', 1.1, .3); a.path([(5, 0), (9, .5), (13, -.4), (17, .4), (20.4, 0)], .7, 'line', '#ffe27a', 1.3); a.both(lambda s: (a.poly([(2.4, s*.4), (3, s*4.4), (6.6, s*6.4), (5.2, s*4), (7.4, s*3.4), (4.6, s*1.2)], 'gold', GOLD, .9), a.bolt(5, s*4.6, s*52, 3, 1.6, 'flame', '#ff5a1c', .5, '#ffd050'))); a.gem(3.4, 0, 1.4, '#ff8a2a'); a.disc(-5.2, 0, 1.5, 'glow', '#ff7a2a'); a.fins += [(9, 3, 60), (9, -3, -60), (15, 3, 50), (15, -3, -50)]
@arm('weapon_water')
def _(a, c):
    p, q, d = c; a.shaft('#2f6a9a', x1=16, band='#d8c890', mat='dark'); a.both(lambda s: a.path([(16, s*.6), (17.6, s*3.4), (20.4, s*4.7), (24, s*4.2), (27, s*3.3)], 1.7, 'blade', p, .8, .35, None, .5)); a.shape(17, 30.4, lerp((0, .8), (.35, 1), (.62, 1.8), (1, 0)), lerp((0, .8), (.35, 1), (.62, 1.8), (1, 0)), 'blade', p, 1); a.both(lambda s: (a.bolt(23.4, s*4.6, s*150, 2.6, 1.4, 'blade', p), a.path([(15, s*1), (13.6, s*3), (11.4, s*3.1), (11, s*1.7), (12.4, s*1.8)], .9, 'crystal', '#4ab8f0', .5))); a.poly([(14, 2), (17.6, 3), (19.4, 0), (17.6, -3), (14, -2)], 'gold', '#e8d8a0', 1.4); a.disc(17, 0, 1.45, 'glow', '#e8fbff'); a.fins += [(21, 5, 80), (21, -5, -80), (13, 3, 110), (13, -3, -110)]
@arm('weapon_nature')
def _(a, c):
    p, q, d = c; WD = '#7c5a34'; a.shaft(WD, x1=13, band='#6aa83c'); a.path([(12, .2), (15, 2.4), (19, 4.2), (23, 3.6), (25.6, 1.4), (26.6, -1), (25, -1.8)], 2.1, 'wood', WD, 1, .5, None, .8); a.path([(12, -.2), (14.6, -2.2), (17.6, -3.8), (20.4, -3.6), (22, -2.4)], 1.7, 'wood', WD, .8, .5, None, .6); a.disc(19.4, .2, 2.5, 'glow', p); a.disc(19.4, .2, 1.2, 'glow', '#f4ffd0', 2)
    for x, y, r in ((17, 4.6, 130), (22.6, 4.6, 50), (25.8, 2.6, 20), (15.6, -3.6, -130), (19.6, -4.6, -70), (8, .5, 140), (6.4, -.5, -140), (-8, .5, 140)): q_ = math.radians(r); u, v = math.cos(q_), math.sin(q_); a.poly([(x, y), (x+u*1.6-v*1.1, y+v*1.6+u*1.1), (x+u*3.6, y+v*3.6), (x+u*1.6+v*1.1, y+v*1.6-u*1.1)], 'leaf', '#5fb03a', .4)
    a.disc(14, 1.6, .9, 'glow', '#ff9ac0'); a.fins += [(20, 5, 90), (24, 4, 50), (17, -5, -110), (21, -4, -60)]
@arm('weapon_light')
def _(a, c):
    p, q, d = c; a.grip(c='#f0e4c8'); a.shape(4, 28, lerp((0, 1.5), (.1, 1.9), (.7, 1.5), (.86, 1.7), (1, 0)), lerp((0, 1.5), (.1, 1.9), (.7, 1.5), (.86, 1.7), (1, 0)), 'blade', '#fff2cc', 1.1, .3); a.shape(5, 20, S(.45), S(.45), 'line', '#ffd84a', 1.3)
    for n in range(3): a.both(lambda s: a.path([(2.8, s*.8), (3.4-n*1.1, s*(3.4+n*.4)), (5.8-n*2, s*(5.4+n*1)), (8.6-n*2.6, s*(6.4+n*.9))], 1.5, 'gold', ('#ffd447', '#fff0c0', '#ffd447')[n], .9-.2*n, .4, None, .5))
    a.gem(3.2, 0, 1.7, '#fff6c0'); a.both(lambda s: a.bolt(4.2, s*1, s*34, 4, 1.3, 'gold', GOLD)); a.disc(-5.4, 0, 1.5, 'gold', GOLD); a.disc(-5.4, 0, .8, 'glow', '#ffe27a', 2.4); a.fins += [(10, 2.6, 70), (10, -2.6, -70), (17, 2.2, 60), (17, -2.2, -60)]
@arm('weapon_darkness')
def _(a, c):
    p, q, d = c; a.grip(c='#2a1a3a'); a.shape(3.6, 19, lerp((0, 1.4), (.3, 1.7), (1, 0)), lerp((0, 1.4), (.4, 2.4), (.75, 1.6), (1, 0)), 'blade', '#5a3a8a', .9, .3, mid=lambda k: 3.4*k**2.1); [a.bolt(6+i*3, 1.2+i*.62, 130, 2.3, 1.7, 'blade', '#5a3a8a') for i in range(4)]; a.path([(5, -.2), (9, .1), (13, 1.1), (16, 2.3)], .7, 'line', '#d49aff', 1.2); a.poly([(2.4, 1), (2.8, 3.6), (1, 5.4), (4.8, 4.2), (4.6, 0), (6.2, -3.8), (3.4, -3.2), (2.4, -1)], 'dark', '#4a2f70', 1); a.gem(3.4, 0, 1.2, '#c070ff'); a.path([(-4, 0), (-5.8, -.6), (-6.6, -2.2)], 1.3, 'dark', '#4a2f70', .7, .4, None, .5); a.fins += [(8, -2.6, -60), (12, -2, -40), (10, 3, 120), (14, 4, 120)]
def axehead(a, s, x, r, c, e, t=1.5):  # one crescent
    a.poly([(x-1.6, s*.8), (x-2.4, s*3), (x-r*.95, s*(r*.72+2)), (x-r*.62, s*(r+1.4)), (x, s*(r+2.2)), (x+r*.62, s*(r+1.4)), (x+r*.95, s*(r*.72+2)), (x+2.2, s*3), (x+1.6, s*.8)], 'edge', c, t, .32); a.path([(x-r*.62, s*(r*.62+1.4)), (x, s*(r*.62+2.4)), (x+r*.62, s*(r*.62+1.4))], .7, 'line', e, t)
@arm('weapon_war')
def _(a, c):
    a.shaft('#5a2f28', x1=22, band='#c8a050'); a.both(lambda s: axehead(a, s, 18, 7.4, '#b8bcc8', '#ff4a3a')); a.bolt(21.6, 0, 0, 7, 2.6, 'blade', '#d0d4e0', 1); a.shape(14.6, 21.6, S(1.7), S(1.7), 'gold', '#b03a34', 1.9, .7); a.gem(18, 0, 1.3, '#ff5a40'); a.both(lambda s: a.bolt(13.4, s*.8, s*120, 3, 1.4, 'gold', '#c8a050')); a.path([(9, -1), (7.6, -3.4), (8.4, -5), (6.8, -7)], 1.5, 'wrap', '#b02a2a', .3); a.fins += [(23, 7, 40), (23, -7, -40), (13, 7, 140), (13, -7, -140)]
@arm('weapon_earth')
def _(a, c):
    p, q, d = c; a.shaft('#6a4a30', x1=14, w=2.2, band='#a87a44'); a.poly([(13.4, 6.6), (14.8, 7.8), (22.6, 7.8), (24, 6.6), (24, -6.6), (22.6, -7.8), (14.8, -7.8), (13.4, -6.6)], 'stone', '#8d7a66', 3.9, 1.2); a.both(lambda s: a.shape(13, 24.4, lerp((0, s*5.6+.75), (1, s*5.6+.75)), lerp((0, -s*5.6+.75), (1, -s*5.6+.75)), 'gold', '#c89040', 4.2, 1.2)); a.path([(15, 4), (17, 2), (16.6, -.6), (19.4, -1.4), (20.4, -4)], .8, 'line', '#ffb050', 4.1); a.path([(17, 2), (20.4, 2.4), (22.6, 3.8)], .7, 'line', '#ffb050', 4.1); a.disc(18.8, .4, 1.9, 'glow', '#ffc060', 2.3)
    for x, y, r, L in ((24, 2, 10, 4), (24, -2.6, -14, 3.2), (24, 5, 26, 2.6)): a.bolt(x-.6, y, r, L, 2, 'crystal', '#ffb450', 1)
    a.poly([(14.6, 8.4), (22.4, 8.4), (21.4, 7), (18, 7.4), (15.6, 6.4)], 'leaf', '#5f9a3c', 3.4, 1.2); a.fins += [(25, 0, 0), (24, 7, 40), (24, -7, -40), (13, -8, -130)]
def scythe(a, c, e, L=15, x=17.4, w=5):
    P = []; Q = []
    for k in np.linspace(0, 1, 18): pass; px, py = x+5.4*math.sin(k*math.pi*.8)-9.5*k**1.7+.8, 1.6-L*k; nx = w*(1-k**1.7)*.5; P.append((px+nx, py+nx*.35)); Q.append((px-nx, py-nx*.35))
    a.poly(P+Q[::-1], 'edge', c, 1, .28); a.path([((p[0]*.62+q[0]*.38), (p[1]*.62+q[1]*.38)) for p, q in list(zip(P, Q))[1:-3]], .7, 'line', e, 1.1); return P
@arm('weapon_death')
def _(a, c):
    p, q, d = c; a.shaft('#3a3a40', x1=19, band='#c8c0a8', mat='dark'); P = scythe(a, '#b8d8c4', '#7affb0'); a.poly([(15.4, 1), (15, 3.4), (16.4, 4.9), (19.6, 4.9), (21, 3.4), (20.8, .8), (19.4, -.4), (19.4, -1.8), (16.8, -1.8), (16.8, -.4)], 'gold', '#e4dcc4', 1.8, .6); a.disc(17, 2.2, .85, 'glow', '#5affa0', 2.6); a.disc(19.4, 2.2, .85, 'glow', '#5affa0', 2.6); a.bolt(18.2, 4.4, 82, 4, 1.8, 'blade', '#d8d0b8'); a.bolt(20.4, 3.4, 30, 3, 1.3, 'blade', '#d8d0b8'); a.path([(13, -.8), (12, -3.6), (13, -5.6), (11.6, -8.6)], 1.8, 'wrap', '#2f4a40', .3, .2, None, .8); a.path([(10.6, -.8), (9.6, -3), (10.2, -5)], 1.4, 'wrap', '#2f4a40', .3, .2, None, .6); a.fins += [(P[4][0], P[4][1], 10), (P[8][0], P[8][1], -8), (P[12][0], P[12][1], -20), (18, 5, 100)]
@arm('weapon_soul')
def _(a, c):
    p, q, d = c; a.grip(c='#2f4a58'); a.shape(4.4, 24.6, lerp((0, 1.2), (.2, 2.2), (.5, 1.5), (.72, 2), (1, 0)), lerp((0, 1.2), (.3, 1.5), (.55, 2.2), (.8, 1.3), (1, 0)), 'crystal', '#6ae8f0', .9, .3, mid=lambda k: .7*math.sin(k*7)); a.path([(5, 0), (9.4, .6), (13.6, -.4), (18, .2), (22, .2)], .9, 'line', '#f0ffff', 1.2); [a.path([(x, s*2), (x+2, s*3.4), (x+4.4, s*2.9)], 1, 'glow', '#8af4ff', .3, .2, None, .4) for x, s in ((8, 1), (13, -1), (17, 1))]; a.ring(3, 0, 3.6, 1.1, 'gold', '#8a9ac0', .9); a.disc(3, 0, 1.9, 'glow', '#a8ffff'); a.both(lambda s: a.bolt(3, s*3, s*70, 3.2, 1.6, 'gold', '#8a9ac0')); a.disc(-5, 0, 1.2, 'gold', '#8a9ac0'); a.path([(-5.8, 0), (-7.6, -1), (-7.4, -3)], .6, 'glow', '#8af4ff', .3); a.fins += [(10, 3, 70), (15, -3, -70), (19, 2.6, 60), (7, -3, -80)]
@arm('weapon_space')
def _(a, c):
    p, q, d = c; a.shaft('#2c2f5c', x1=17, band='#b8c0f0', mat='dark'); a.put((np.hypot(a.x-21.6, a.y-.6) < 7.2) & (np.hypot(a.x-18.6, a.y-3.4) > 6.3) & (a.x > 13.6), 'edge', '#a8b4ff', 1.1, .3); a.poly([(17, 1.1), (22, 1.4), (30.6, -.2), (22, -2), (17, -1.1)], 'blade', '#c8d0ff', 1.1); a.disc(19.4, 3, 2, 'dark', '#2a1a5a'); a.disc(19.4, 3, 1.1, 'glow', '#b080ff', 2.2); a.ring(19.4, 3, 3.5, .7, 'gold', '#e8d090', .5); [a.disc(x, y, .5, 'glow', '#ffffff', 2.6) for x, y in ((22.6, -4.4), (25.6, -2.6), (19.6, -5), (27, .6))]; a.poly([(14, 1.6), (17.8, 2), (17.8, -2), (14, -1.6)], 'gold', '#b8c0f0', 1.4); a.gem(16, 0, 1, '#8a7aff'); a.fins += [(26, -5, -40), (21, -7, -80), (29, -1, 0), (17, 6, 110)]
@arm('weapon_creation')
def _(a, c):
    a.shaft('#f0e2d0', x1=14, band=GOLD); a.ring(20.4, 0, 6, 1.25, 'gold', '#ffd76a', .9, 0, 360); a.disc(20.4, 0, 2.5, 'glow', '#ffd0f0'); a.disc(20.4, 0, 1.2, 'glow', '#ffffff', 2.2)
    for n in range(8): t = math.radians(n*45); a.bolt(20.4+5.6*math.cos(t), 5.6*math.sin(t), n*45, 3.6 if n % 2 == 0 else 2.2, 1.7, 'gold', '#fff0c0' if n % 2 else '#ffd76a')
    [a.disc(20.4+4.1*math.cos(t), 4.1*math.sin(t), .75, 'glow', k) for t, k in ((.6, '#7af0ff'), (2.7, '#9aff9a'), (4.7, '#ff9ac8'))]
    for n in range(2): a.both(lambda s: a.path([(12.4-n*1.6, s*.8), (11.6-n*1.6, s*(3-n*.4)), (13.4-n*2, s*(4.8-n*.8))], 1.3, 'gold', '#fff4e0', .6, .4, None, .5))
    a.fins += [(20.4, 9, 90), (20.4, -9, -90), (27, 5, 40), (27, -5, -40)]
@arm('weapon_destruction')
def _(a, c):
    a.grip(-5.6, 2.6, '#2a1418', 2.1); a.poly([(4, 3), (13.6, 3.5), (15.2, 2), (14.2, .4), (15.8, -1.2), (14.2, -3.4), (4, -3)], 'blade', '#4a2a30', 1.3, .3); a.poly([(16.6, 3.7), (21, 3.9), (22.4, 1.8), (20.6, .8), (21.6, -.8), (17.4, -.6), (16, .8), (17.4, 2)], 'blade', '#4a2a30', 1.2, .3); a.poly([(17.6, -1.8), (21.6, -2), (20.4, -3.8), (16.6, -3.6)], 'blade', '#4a2a30', 1, .3); a.poly([(23.6, 3.7), (30.6, -.6), (23.2, -2.6), (22.6, -.8), (24, .8)], 'blade', '#4a2a30', 1.1, .3); a.path([(5, 0), (8, 1), (11, -.8), (15, .8), (18.4, .2), (22.6, .6), (27.6, -.2)], .95, 'line', '#ff5a30', 1.5); [a.path(P, .65, 'line', '#ff8a40', 1.4) for P in ([(8, 1), (9.4, 2.8)], [(11, -.8), (12.2, -2.8)], [(19, 1.4), (19.6, 3)], [(6.4, .4), (6, -2.4)])]; a.both(lambda s: a.poly([(1.8, s*.6), (1, s*4), (2.6, s*7.4), (3.6, s*4.6), (7.4, s*5.8), (5, s*3), (4.6, s*.6)], 'dark', '#6a3038', 1.2)); a.gem(3.2, 0, 1.7, '#ff4a30'); a.poly([(-5.4, 1.6), (-7, 1.2), (-8, 0), (-7, -1.2), (-5.4, -1.6)], 'dark', '#6a3038', 1.2); a.fins += [(10, 4, 70), (10, -4, -70), (20, 5, 60), (20, -5, -60)]
@arm('weapon_fate')
def _(a, c):
    p, q, d = c; a.grip(c='#f0d8ec', w=1.6); a.shape(4, 30, lerp((0, .9), (.9, .5), (1, 0)), lerp((0, .9), (.9, .5), (1, 0)), 'blade', '#f4e4f8', .7, .3); a.path([(5+i*1.0, 2.1*math.sin(i*.75)*(1-i/26)) for i in range(20)], .55, 'line', '#ff8ae0', .5); a.ring(1, 0, 4.1, .9, 'gold', '#ffd8f0', .7, 285, 75); a.ring(.4, 0, 4.4, .9, 'gold', '#ffb0e4', .6, 200, 340); a.ring(4.4, 2.6, 1.8, .8, 'gold', '#ffb0e4', .7); a.ring(4.4, -2.6, 1.8, .8, 'gold', '#ffb0e4', .7); a.gem(3.4, 0, 1.2, '#ff8ae0'); a.ring(-5.8, 0, 1.7, .8, 'gold', '#ffb0e4', .6); a.path([(-7, -.6), (-8.6, -2.6), (-7.6, -4.6), (-9, -6.6)], .55, 'line', '#ff8ae0', .3); a.fins += [(9, 2, 75), (9, -2, -75), (15, 1.6, 70), (15, -1.6, -70)]
@arm('weapon_time')
def _(a, c):
    p, q, d = c; a.shaft('#5a4a34', x1=14, band=GOLD); a.shape(19, 31, lerp((0, 1.4), (.4, 1), (1, 0)), lerp((0, 3), (.35, 3.6), (.7, 2.4), (1, 0)), 'blade', '#e8dcb8', 1, .3, mid=lambda k: 1.4*k); a.bolt(19, 3.4, 60, 4.4, 2.4, 'blade', '#e8dcb8'); a.disc(18, 0, 4.7, 'gold', GOLD, .36); a.disc(18, 0, 3.7, 'flat', '#f8f0d8', .5); [a.disc(18+3*math.cos(math.radians(n*30)), 3*math.sin(math.radians(n*30)), .42, 'flat', '#5a4024', 5) for n in range(12)]; a.path([(18, 0), (20.4, 1.1)], .7, 'line', '#3ad8c0', 2.2); a.path([(18, 0), (17.4, 2.6)], .6, 'line', '#3ad8c0', 2.2); a.disc(18, 0, .7, 'gold', GOLD, 3.4); a.path([(20, -2.6), (24, -1.8), (28, .4)], .6, 'line', '#6af0dc', 1.3)
    for n in range(8): t = math.radians(90+n*26); a.poly([(18+4.4*math.cos(t+d_), 4.4*math.sin(t+d_)) for d_ in (-.13, .13)]+[(18+5.7*math.cos(t+d_), 5.7*math.sin(t+d_)) for d_ in (.1, -.1)], 'gold', GOLD, 1)
    a.fins += [(24, -4, -60), (28, -2, -40), (16, 6, 110), (16, -6, -110)]
@arm('weapon_void')
def _(a, c):
    a.shaft('#241a34', x1=19, band='#7a5ab0', mat='dark'); P = scythe(a, '#3c2a5c', '#c070ff', 15.4, 17.8, 5.6); [a.bolt(P[i][0]-.4, P[i][1], r, 2.6, 2, 'edge', '#3c2a5c') for i, r in ((3, 40), (6, 10), (9, -14))]; a.disc(18, 1.2, 3.3, 'dark', '#4a3470', .7); a.poly([(15.4, 1.2), (18, 2.9), (20.6, 1.2), (18, -.5)], 'glow', '#d8a0ff', 2.6); a.poly([(17.6, 2.6), (18.4, 2.6), (18.4, -.2), (17.6, -.2)], 'flat', '#120820', 2.8); a.both(lambda s: a.bolt(17+s*1.6, 3.8, 90-s*24, 4.2, 1.6, 'dark', '#5a4288')); [a.disc(x, y, r, 'glow', '#b060ff') for x, y, r in ((12.4, -3.4, .7), (14, -6.4, .9), (11, -7, .5))]; a.fins += [(P[5][0], P[5][1], 14), (P[9][0], P[9][1], -8), (P[13][0], P[13][1], -26), (18, 5, 90)]
# ---- found and forged ------------------------------------------------------------------------------
@arm('celestial_blade')
def _(a, c):
    a.grip(c='#3a4a8a'); a.shape(4, 26, lerp((0, 1), (.16, 1.4), (.6, 2.5), (.8, 2), (1, 0)), lerp((0, 1), (.16, 1.4), (.6, 2.5), (.8, 2), (1, 0)), 'blade', '#dfe8ff', 1.1, .28); a.path([(6, 0), (13, 0), (20, 0)], .8, 'line', '#ffe27a', 1.3); a.poly([(17.2, 1.6), (18, .5), (19.6, 0), (18, -.5), (17.2, -1.6), (16.4, -.5), (14.8, 0), (16.4, .5)], 'glow', '#fff4c0', 1.5); a.both(lambda s: a.poly([(2.4, s*.4), (2, s*3.6), (3.4, s*5.6), (6, s*6), (4.6, s*4), (4.8, s*.8)], 'gold', GOLD, .9)); a.disc(3.4, 0, 1.5, 'crystal', '#5a8aff'); a.disc(-5.2, 0, 1.4, 'crystal', '#5a8aff'); a.fins += [(14, 3, 60), (14, -3, -60), (19, 3, 50), (19, -3, -50)]
@arm('silence_edge')
def _(a, c):
    a.grip(-5.6, 2.8, '#241634', 2.1); a.poly([(4, 2.6), (24, 3.6), (29.6, -2.8), (22, -4), (8, -4), (6.6, -2.6), (4, -2.6)], 'blade', '#7a52b8', 1.3, .28); a.put(np.hypot((a.x-10)/1.7, a.y+.2) < 1.15, 'glow', '#e0b0ff', 1.6); a.path([(13, -.2), (24.4, -.2)], .8, 'line', '#c88aff', 1.5); [a.path([(x, 1.4), (x+1, -.2), (x, -1.8)], .6, 'line', '#e8c8ff', 1.5) for x in (15, 18, 21)]; [a.poly([(x, 3.9), (x+1.6, 3.9), (x+.8, 2.4)], 'flat', '#120820', .3) for x in ()]; a.poly([(2, 4.6), (4.6, 5.4), (4.8, -5.4), (2, -4.6)], 'dark', '#5a3a8a', 1.4, .5); a.both(lambda s: a.bolt(3.6, s*5, s*50, 3.6, 2, 'dark', '#5a3a8a')); a.gem(3.4, 0, 1.5, '#d090ff'); a.poly([(-5.4, 1.6), (-7.4, 1.6), (-7.4, -1.6), (-5.4, -1.6)], 'dark', '#5a3a8a', 1.2); a.fins += [(12, 4, 80), (18, 4.4, 70), (12, -4.6, -80), (19, -4.6, -70)]
@arm('novice_staff')
def _(a, c):
    a.shaft('#8a6238', x1=15, band='#b8b0a0', bands=(-11, 11)); a.path([(14, 0), (18, .6), (22, 2.6), (24.6, 1.2), (24.4, -2), (21.6, -3.2), (19.6, -2.2)], 2, 'wood', '#8a6238', .9, .5, None, .9); a.poly([(24, -.4), (22, 1), (19.4, .2), (18.4, -.7), (20.4, -1.8), (22.6, -1.6)], 'crystal', '#6ac8ff', 1.4, .5); a.path([(10, -.8), (9, -3), (9.6, -4.6)], .8, 'wrap', '#4a8ac8', .3); a.fins += [(23, 3, 60), (25, 0, 0), (22, -4, -70), (17, 1.6, 100)]
@arm('celestial_staff')
def _(a, c):
    a.shaft('#34406e', x1=15, band=GOLD, mat='dark')
    for n in range(12): t = n*30; a.bolt(20.6+3*math.cos(math.radians(t)), 3*math.sin(math.radians(t)), t, 5.4 if n % 3 == 0 else 2.8, 2.1, 'gold', GOLD, .7)
    a.disc(20.6, 0, 3.7, 'gold', '#ffcf5a', .45); a.disc(20.6, 0, 2.5, 'glow', '#fff0a8'); a.both(lambda s: a.path([(13, s*.8), (14, s*3), (16.4, s*4.4)], 1.3, 'gold', GOLD, .7, .4, None, .6)); a.gem(11, 0, .9, '#7ac8ff'); a.fins += [(26, 5, 45), (26, -5, -45), (16, 7, 120), (16, -7, -120)]
@arm('tidecaller')
def _(a, c):
    a.shaft('#3a6a70', x1=17, band='#c8d8d0'); a.shape(17, 31.4, lerp((0, .9), (.5, .8), (.55, 2.4), (1, 0)), lerp((0, .9), (.5, .8), (.55, 2.4), (1, 0)), 'blade', '#a8e4e8', 1); a.both(lambda s: (a.poly([(16, s*.6), (15, s*3.4), (17.4, s*5.8), (22, s*6.4), (27.6, s*4.4), (21.6, s*4.7), (18.4, s*3.8), (18, s*.6)], 'blade', '#5ab8c8', .9), a.bolt(17.6, s*5.4, s*120, 3, 2, 'blade', '#5ab8c8'))); a.path([(12, 1), (13.4, -1.4), (14.8, 1.4), (16, -1)], .8, 'line', '#7af0ff', 1.1); a.gem(17, 0, 1.3, '#3ae0ff'); a.path([(8, -1), (8.6, -3.2), (7, -4), (7.8, -6)], .9, 'leaf', '#3a9a6a', .3); a.fins += [(22, 7, 70), (22, -7, -70), (27, 2.6, 60), (27, -2.6, -60)]
@arm('anvilbreaker')
def _(a, c):
    a.shaft('#4a3028', x1=14, w=2.2, band='#8a8f9c'); a.poly([(13.6, 4), (15.4, 3), (15.4, -2.4), (13.4, -4.4), (13.4, -8.6), (24, -8.6), (24, -4.4), (22, -2.4), (22, 3), (23.6, 4), (23.6, 5.8), (21, 7.4), (16.4, 7.4), (13.6, 5.8)], 'stone', '#5c606c', 3.6, 1); a.shape(12.9, 24.5, S(-6.6), S(8.9), 'gold', '#9298a8', 4, 1); a.path([(15.8, 5.6), (18, 4.4), (19, 1.6), (18, -1.6), (19.6, -4.6)], 1, 'line', '#ff8a2a', 3.9); a.path([(18, -1.6), (16.6, -4.6)], .8, 'line', '#ffb040', 3.9); a.path([(18, 4.4), (21, 5.6)], .8, 'line', '#ffb040', 3.9); a.both(lambda s: a.disc(23, s*0-7.4+0*s, .01, 'gold', IRON)); a.fins += [(24.4, -5, -20), (24, 5, 30), (18.6, 8, 90), (13, -8, -140)]
@arm('hourblade')
def _(a, c):
    a.grip(c='#5a4024', w=1.6); a.shape(8.4, 29.6, lerp((0, 1), (.9, .55), (1, 0)), lerp((0, 1), (.9, .55), (1, 0)), 'blade', '#f0e0b0', .7, .3); [a.path([(x, 1.1), (x, .1)], .6, 'flat', '#8a6a30', .75) for x in (11, 14, 17, 20, 23)]; a.poly([(2.6, 2.7), (5.6, .5), (8.6, 2.7), (8.6, -2.7), (5.6, -.5), (2.6, -2.7)], 'crystal', '#bfe8e4', 1.5, .5); a.poly([(3, 1.7), (5.2, .3), (5.2, -.3), (3, -1.7)], 'glow', '#ffd060', 1.7, .6); a.path([(5.2, 0), (8, 0)], .6, 'line', '#ffd060', 1.6); [a.poly([(x-.6, 3.5), (x+.6, 3.5), (x+.6, -3.5), (x-.6, -3.5)], 'gold', GOLD, 1.6, .7) for x in (2.6, 8.6)]; a.path([(2.4, -3), (.4, -4.2), (-2.6, -3.4), (-4.4, -.8)], .85, 'gold', GOLD, .6); a.disc(-5, 0, 1.3, 'gold', GOLD); a.fins += [(12, 1.6, 70), (12, -1.6, -70), (18, 1.4, 70), (18, -1.4, -70)]
@arm('last_harvest')
def _(a, c):
    a.shaft('#8a7040', x1=19, band='#6a9a50'); P = scythe(a, '#d8d0a0', '#a8ff7a', 14.4, 17.4, 4.6); a.path([(17, 1), (18.6, 4.4), (16.6, 7.6), (12.6, 9)], 2, 'edge', '#d8d0a0', .8, .3, None, .4); a.disc(17.6, .6, 2, 'gold', '#7a9a50', .7); a.disc(17.6, .6, 1.1, 'glow', '#c8ff8a', 2.2)
    for n, (dx, dy) in enumerate(((3.6, 1.6), (4.6, .2), (3.8, -1.2))): a.path([(19, .4), (19+dx, .4+dy)], .55, 'leaf', '#c8a848', .4); [a.disc(19+dx+i*.85, .4+dy+(i % 2-.5)*.7+dy*.1*i, .62, 'gold', '#f0c850') for i in range(4)]
    a.path([(14, -.8), (13, -3), (14, -4.6)], 1, 'leaf', '#6aa848', .3); a.fins += [(P[5][0], P[5][1], 10), (P[9][0], P[9][1], -8), (15, 9, 110), (P[13][0], P[13][1], -24)]
@arm('titancleaver')
def _(a, c):
    a.grip(-6.4, 2.6, '#6a4a30', 2.3); a.poly([(4, 3), (8, 4.6), (25, 4.8), (30.6, 3), (29, -4.4), (9.4, -4.8), (8, -3), (4, -3)], 'edge', '#d8c8a0', 1.6, .3); a.poly([(6, 1.5), (24, 2.2), (26, -.4), (24, -2.2), (6, -1.5)], 'stone', '#8a7c68', 1.9, .6); [a.poly([(x-.5, 1.3), (x+1, 0), (x-.5, -1.3), (x-1.4, 0)], 'line', '#ffcf6a', 2.1) for x in (10, 14, 18, 22)]; [a.poly([(x, 5), (x+1.7, 5), (x+.9, 3.6)], 'flat', '#5a4c3a', .3) for x in (13, 21)]; a.poly([(1.8, 5.2), (4.8, 6), (5.4, 3.4), (5.4, -3.4), (4.8, -6), (1.8, -5.2)], 'gold', GOLD, 1.8, .6); a.gem(3.6, 0, 1.6, '#ffe08a'); a.poly([(-6.2, 1.9), (-8.4, 1.3), (-8.4, -1.3), (-6.2, -1.9)], 'gold', GOLD, 1.5); a.fins += [(12, 5.2, 80), (20, 5.2, 70), (12, -5.2, -80), (20, -5.2, -70)]
@arm('moonfang')
def _(a, c):
    a.grip(c='#4a4a78'); a.shape(3.4, 18.6, lerp((0, 1.4), (.35, 2), (1, 0)), lerp((0, 1.2), (.3, 1), (1, 0)), 'blade', '#eef0ff', .9, .3, mid=lambda k: 1.2*math.sin(k*3.1)-3.8*k**2); a.path([(5, .4), (9, 1.2), (13, .5), (16, -1.4)], .65, 'line', '#a8b8ff', 1.1); a.put((np.hypot(a.x-3.6, a.y) < 4.7) & (np.hypot(a.x-5.6, a.y) > 4.3) & (a.x < 6), 'gold', '#c8ccf0', 1); a.disc(3.2, 0, 1.4, 'glow', '#d8e0ff'); a.disc(-5, 0, 1.3, 'gold', '#c8ccf0'); a.path([(-5.8, -.6), (-6.6, -2.4)], .6, 'gold', '#c8ccf0', .3); a.disc(-6.8, -3.2, .8, 'glow', '#d8e0ff'); a.fins += [(8, 3, 80), (12, 2.6, 60), (8, -1.6, -100), (12, -1.8, -80)]
@arm('sunpiercer')
def _(a, c):
    a.shaft('#7a3a28', x1=16, band=GOLD); a.shape(17, 31.4, lerp((0, 1.4), (.3, 2.2), (1, 0)), lerp((0, 1.4), (.3, 2.2), (1, 0)), 'blade', '#ffe0a0', 1.1, .3); a.path([(18, 0), (28, 0)], .8, 'line', '#ff9a2a', 1.4)
    for t, L in ((58, 5), (90, 6), (122, 5), (150, 3.6)): a.both(lambda s: a.bolt(18+2.6*math.cos(math.radians(t)), s*2.6*math.sin(math.radians(t)), s*t, L, 2.2, 'flame', '#ff8a1c', .6, '#ffe06a'))
    a.disc(18, 0, 3.4, 'gold', GOLD, .5); a.disc(18, 0, 2.2, 'glow', '#ffd060'); a.fins += [(24, 3, 50), (24, -3, -50), (14, 6, 130), (14, -6, -130)]
@arm('kingless_axe')
def _(a, c):
    a.shaft('#5a4030', x1=23, band='#d8b050'); a.poly([(15, .6), (14.6, 3), (11.4, 5.4), (9.6, 9.6), (15, 10.8), (21, 10.4), (24.6, 8), (22, 5), (21.6, .6)], 'edge', '#a8a4b0', 1.5, .32); a.path([(13, 8), (17, 8.8), (21.6, 7.6)], .7, 'line', '#ff6a4a', 1.5); a.poly([(14.6, -.6), (14, -3.4), (16, -2.6), (17, -5.6), (18.2, -2.8), (20.4, -6.6), (21, -2.6), (23.4, -3.6), (22, -.6)], 'gold', '#e8b840', 1.2); a.shape(14.4, 22, S(1.7), S(1.7), 'gold', '#7a5a4a', 1.9, .7); a.gem(18.2, 0, 1.2, '#e03a3a'); a.disc(17, -5, .6, 'glow', '#ff5a5a'); a.disc(20.3, -6, .6, 'glow', '#5ab8ff'); a.bolt(22.6, 0, 0, 5, 2, 'blade', '#c8c4d0'); a.fins += [(11, 10, 130), (22, 10, 50), (17, 11, 90), (20, -6, -80)]
@arm('winterspine')
def _(a, c):
    a.shaft('#7a9ac0', x1=16, band='#e8f4ff', mat='dark'); [a.both(lambda s: a.bolt(x, s*.6, s*(50+x*.4), 5.4-abs(x-19)*.55, 2, 'crystal', '#8ad0ff', .6)) for x in (12, 15, 18, 21)]; a.shape(15, 31.6, lerp((0, 1.3), (.35, 2.1), (.6, 1.4), (1, 0)), lerp((0, 1.3), (.35, 2.1), (.6, 1.4), (1, 0)), 'crystal', '#c4ecff', 1.3, .45); a.path([(16, 0), (28, 0)], .7, 'line', '#ffffff', 1.5); [a.disc(x, 0, 1.4, 'gold', '#e8f4ff') for x in (9, 12, 15)]; a.path([(8, -1), (7.4, -3)], .8, 'crystal', '#c4ecff', .4, .3, None, .3); a.path([(5.6, -1), (5.2, -4)], .8, 'crystal', '#c4ecff', .4, .3, None, .3); a.fins += [(22, 3, 50), (22, -3, -50), (17, 6, 80), (17, -6, -80)]
@arm('starcaller')
def _(a, c):
    a.shaft('#3a2c6a', x1=14, band='#e8d8a0', mat='dark'); P = []
    for n in range(10): t = math.radians(n*36); r = 6.8 if n % 2 == 0 else 2.7; P.append((20.6+r*math.cos(t), r*math.sin(t)))
    a.poly(P, 'gold', '#ffe08a', 1.5, .4); a.disc(20.6, 0, 1.9, 'glow', '#d0b0ff', 1.2); a.path([(14.4, 1.6), (15, 5.6), (18.6, 8.4), (23.4, 8.2)], .9, 'line', '#b090ff', .4, .3, None, .4); a.path([(14.4, -1.6), (15, -5.6), (18.6, -8.4), (23.4, -8.2)], .9, 'line', '#b090ff', .4, .3, None, .4); [a.disc(x, y, r, 'glow', '#ffffff') for x, y, r in ((24.2, 8.1, .9), (24.2, -8.1, .9), (15, 5.6, .6), (15, -5.6, .6))]; a.gem(14, 0, 1.1, '#b090ff'); a.fins += [(26, 5, 45), (26, -5, -45), (19, 9, 100), (19, -9, -100)]
# ---- waking up: the same weapon grows ----------------------------------------------------------------
def draw(k, c, t=1):
    a = Art(t); D[k](a, c); p, q, d = c; g = mixc(p, '#ffffff', .25)
    if t > 1:
        base = a.T > 0
        for x, y, an in a.fins:  # swept blades with a broad foot
            f = an*.5 if abs(an) < 100 else an; L, w_ = (3.4, 2.4) if t == 2 else (5, 3); r = math.radians(f); n = 1 if an >= 0 else -1; b = Art(); X, Y = x-2.6*math.cos(r), y-n*1.5; b.poly([(X-w_*.6, Y), (X+w_*.6, Y), (X+math.cos(r)*(L+1.6), Y+math.sin(r)*(L+1.6))] if an else [(x-2, 1.2), (x-2, -1.2), (x+L, 0)], 'crystal', p, .7); m = (b.T > 0) & ~base; a.o[m] = b.o[m]; a.T[m] = b.T[m]
        e = a.edge & base; n = (a.i+a.j) % 7 < (4 if t == 2 else 7); a.o[e & n] = [*pal(p)[5], 25]
        if t == 3:  # splinters that hang in the air beside it
            for x, y, an in [f for f in a.fins if 0 < abs(f[2]) < 100]:
                n = 1 if an > 0 else -1; b = Art(); X, Y = x-2.4, min(12.4, abs(y)+4.4)*n; b.poly([(X-1.8, Y), (X, Y+.85), (X+2.8, Y), (X, Y-.85)], 'glow', g, .5); m = (b.T > 0) & (a.T == 0); q = np.pad(a.T > 0, 1); near = q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]
                if not (m & near).any() and m.sum() == (b.T > 0).sum(): a.o[m] = b.o[m]; a.T[m] = b.T[m]
    return a
class Held(Model):
    """a model whose faces look straight at the drawing instead of having their own boxes on the texture"""
    def declash(s): pass
    def pack(s): pass
    def paint(s, path):
        im = np.zeros((128, 128, 4)); im[:H, :W] = s.art; im[:W, W:W+H] = s.art[:, ::-1].transpose(1, 0, 2); s.img = Image.fromarray(im.clip(0, 255).astype('uint8'), 'RGBA'); s.img.save(path, optimize=True)
def solidify(a):
    """cuts the drawing into as few boxes as possible, one thickness at a time"""
    T = np.round(a.T/.15).astype(int); T[(a.T > 0) & (T < 2)] = 2; T = np.where(T > 8, (T+1)//3*3, T); left = T.copy(); out = []
    for j in range(H):
        for i in range(W):
            v = left[j, i]
            if not v: continue
            w = 1
            while i+w < W and left[j, i+w] == v: w += 1
            h = 1
            while j+h < H and (left[j+h, i:i+w] == v).all(): h += 1
            h2 = 1  # tall first may be larger
            while j+h2 < H and left[j+h2, i] == v: h2 += 1
            w2 = 1
            while i+w2 < W and (left[j:j+h2, i+w2] == v).all(): w2 += 1
            if w2*h2 > w*h: w, h = w2, h2
            left[j:j+h, i:i+w] = 0; out.append((i, j, w, h, v))
    return T, out
def held(k, c, t=1):
    a = draw(k, c, t); T, R = solidify(a); m = Held(f'gs.held_{k}'+(f'_{t}' if t > 1 else ''), 128, 128, (4, 4, 1)); m.art = a.o; m.bone('held', (0, 24, 0), None, (35, 0, 0), 'q.item_slot_to_bone_name(context.item_slot)'); Q = np.pad(T, 1)
    for i, j, w, h, v in R:
        x = v*.15; uv = {'west': (i, j, w, h), 'east': (i+w, j, -w, h)}; r = (slice(j+1, j+h+1), slice(i+1, i+w+1))
        if (Q[r[0], i] < v).any(): uv['north'] = (i, j, 1, h)
        if (Q[r[0], i+w+1] < v).any(): uv['south'] = (i+w-1, j, 1, h)
        if (Q[j, r[1]] < v).any(): uv['up'] = (W+j, W-i-w, 1, w)
        if (Q[j+h+1, r[1]] < v).any(): uv['down'] = (W+j+h-1, W-i-w, 1, w)
        rr = lambda q: round(q, 3); m.bones['held']['cubes'].append(dict(o=(rr(-x), rr(24+Y1-(j+h)*U), rr(-X1+i*U)), s=(rr(2*x), rr(h*U), rr(w*U)), m=('art',), r=None, p=(0, 24, 0), i=0, uv={f: {'uv': list(q[:2]), 'uv_size': list(q[2:])} for f, q in uv.items()}))
    return m

def icon(k, c, t=1, n=32):
    """the same drawing, tip up and to the right, for the inventory"""
    a = draw(k, c); m = a.o[..., 3] > 0; j, i = np.nonzero(m); x, y = X1-(i+.5)*U, Y1-(j+.5)*U; s = math.sqrt(.5); lo = lambda q: (q.min()+q.max())/2; px, py = x*s-y*s, x*s+y*s; sc = (n-2.2)/max(np.ptp(px), np.ptp(py)); q = 6; N = n*q; g = (np.arange(N)+.5)/q-n/2; gx, gy = np.meshgrid(g/sc+lo(px), -g/sc+lo(py)); ux, uy = (gx+gy)*s, (gy-gx)*s
    ii, jj = ((X1-ux)/U).astype(int), ((Y1-uy)/U).astype(int); ok = (ii >= 0) & (ii < W) & (jj >= 0) & (jj < H); A = np.where(ok[..., None], a.o[jj.clip(0, H-1), ii.clip(0, W-1)], 0); f = A[..., 3] > 0; B = A.reshape(n, q, n, q, 4).transpose(0, 2, 1, 3, 4).reshape(n, n, q*q, 4); F = B[..., 3] > 0; o = np.zeros((n, n, 4))
    for v in range(n):
        for u in range(n):
            z = B[v, u][F[v, u]]
            if len(z) < q*q*.4: continue
            K, cnt = np.unique(z[:, :3].round(), axis=0, return_counts=True); lum = K.sum(1); o[v, u] = [*K[np.argmax(cnt*(1+.35*abs(lum-lum.mean())/255))], 255]  # the strongest colour, never a blend
    m = o[..., 3] > 0; P = np.pad(m, 1); rim = (P[:-2, 1:-1] | P[2:, 1:-1] | P[1:-1, :-2] | P[1:-1, 2:]) & ~m; dk = pal(mixc(c[1], '#0c0818', .72)); o[rim] = [*(dk[2] if t == 1 else pal(c[0])[3 if t == 2 else 5]), 255]
    if t == 3:
        P = np.pad(m | rim, 1); r2 = (P[:-2, 1:-1] | P[2:, 1:-1] | P[1:-1, :-2] | P[1:-1, 2:]) & ~m & ~rim; o[r2] = [*pal(c[1])[3], 255]; free = o[..., 3] == 0; [o.__setitem__((y+b, x+a), [255, 255, 255, 255] if a == b == 0 else [*pal(c[0])[5], 255]) for x, y in ((6, 6), (25, 24), (11, 2), (29, 17)) if free[max(0, y-1):y+2, x-1:x+2].all() for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]
    return Image.fromarray(o.clip(0, 255).astype('uint8'), 'RGBA')
