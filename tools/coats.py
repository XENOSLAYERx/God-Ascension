"""Hides, pelts, feathers and painted cut-outs for the animals. Colour follows the whole body (dark back, pale belly), never the single box.
Side pictures are drawn with the nose on the left. Flat wings are drawn for the left side: root on the left, leading edge at the bottom."""
import math
import numpy as np
import pix
from pix import pal, img, R, SOLID, Cv, FACE
def _strands(t, r, k):
    h, w = t.shape
    for y in range(int(r.integers(0, 3)), h, 4):  # short strokes on a staggered grid, not speckles
        for x in range(int((y//4) % 2*2+r.integers(0, 2)), w, 4):
            if r.random() < k: L = int(r.integers(2, 4)); d = 1 if r.random() < .5 else -1; t[y:y+L, x] += d
    return t
def _edge(w, r, amp): e = np.array([[0, 1, 2, 1][(x+k) % 4] for k in [int(r.integers(0, 4))] for x in range(w)])-1; return e*amp
def coat(f, w, h, r, back, side, belly, lo, hi, k=.35, a=.68, b=.24):
    """lo, hi: how high this box sits on the animal, 0 at the belly line and 1 at the spine"""
    if f == 'up': t = np.full((h, w), 4); t[:, 0] -= 1; t[:, -1] -= 1; return img(_strands(t, r, k), back if hi > a else side if hi > b else belly)
    if f == 'down': return img(np.full((h, w), 2), belly if lo < a else side)
    span = max(.01, hi-lo); g = hi-(np.arange(h)[:, None]+.5)/h*span+_edge(w, r, span/h)[None]; t = np.full((h, w), 3); t[g > .92] += 1; t[(g < b+.12) & (g > b)] -= 1; t = _strands(t, r, k)
    if f == 'south': t -= 1
    o = img(t, side); m = g > a; o[m] = img(t, back)[m]; m = g < b; o[m] = img(t+(g >= b-.12), belly)[m]; return o
def hide(f, w, h, r, back, belly, lo, hi, spot=None, n=26, b=.3):
    """smooth skin: wide soft bands, a pale underside, a few bright freckles"""
    if f == 'up': t = np.full((h, w), 4); t[:, :1] -= 1; t[:, -1:] -= 1; o = img(t, back)
    elif f == 'down': t = np.full((h, w), 3); t[:, ::3] -= 1; return img(t, belly)
    else:
        span = max(.01, hi-lo); g = hi-(np.arange(h)[:, None]+.5)/h*span+_edge(w, r, span/h*.6)[None]; t = np.where(g > .8, 4, np.where(g > .5, 3, 2)); o = img(t, back); m = g < b; o[m] = img(np.where(g < b-.15, 3, 4), belly)[m]
    if spot:
        for _ in range(w*h//n):
            x, y = int(r.integers(0, w)), int(r.integers(0, max(1, int(h*.6)))); o[y, x] = [*pal(spot)[5], 40]
    return o
def drakehide(f, w, h, r, back, belly, lo, hi, acc=None, b=.2):
    """overlapping scales that grow toward the spine; plates underneath"""
    if f == 'down' or (hi < b): t = np.full((h, w), 3); t[::3] = 2; t[1::3] = 4; return img(t, belly)
    y, x = np.mgrid[0:h, 0:w]; t = np.full((h, w), 4 if f == 'up' else 3); row = y//3; q = (x+row % 2*2) % 4; t[(y % 6 == 2) & (q != 1)] -= 1; t[(y % 3 == 0) & (q == 1)] += 1
    if SOLID(f): t[y >= h*.62] -= 1; t[y == 0] += 1
    o = img(t, back)
    if SOLID(f) and lo < b:
        for xx in range(w): n = max(1, int((b-lo)/max(.01, hi-lo)*h)); o[h-n:, xx] = img(np.array([[2 if (h-n+i) % 3 == 0 else 4] for i in range(n)]), belly)[:, 0]
    if acc:
        for _ in range(w*h//130): o[r.integers(0, h), r.integers(0, w)] = [*pal(acc)[4], 120]
    return o
def plumage(f, w, h, r, c, c2, lo=0, hi=1, big=3):
    """rows of rounded feathers, going from one colour at the top to the other below"""
    y, x = np.mgrid[0:h, 0:w]; row = y//big; q = (x+row % 2*2) % 4; t = np.full((h, w), 4 if f == 'up' else 3); t[(y % big == big-1)] -= 1; t[(y % big == big-1) & (q == 1)] += 2; t[(y % big == 0) & (q == 3)] -= 1; t[(y % big == 1) & (q == 1)] += 1
    if f == 'down': t -= 1
    o = img(t, c); g = hi-(y+.5)/h*(hi-lo)+_edge(w, r, .04)[None]; m = g < .45 if SOLID(f) else np.full((h, w), lo < .3 if f == 'down' else hi < .4); o[m] = img(t, c2)[m]; return o
def lava(f, w, h, r, c, g, k=1.):
    """cooled plates with fire in the joints"""
    y, x = np.mgrid[0:h, 0:w]; t = np.full((h, w), 4 if f == 'up' else 3); o_ = int(r.integers(0, 5)); row = (y+o_)//5; s = (x+row*3+o_) % 7; t[(y+o_) % 5 == 0] += 1; t[(y+o_) % 5 == 3] -= 1; o = img(t, c); j = ((y+o_) % 5 == 4) | (s == 0) & ((y+o_) % 5 > 0)
    lim = {'up': .45, 'down': .9}.get(f, .3+.5*(1 if h < 5 else 0)); m = j & (np.repeat(np.repeat(r.random(((h+3)//3, (w+2)//2)), 3, 0), 2, 1)[:h, :w] < (lim if f in ('up', 'down') else .25+.6*(y+1)/h)*k); o[m] = [*pal(g)[4], 30]; m2 = m & (r.random((h, w)) < .4); o[m2] = [*pal(g)[6], 20]; return o
def bones_(f, w, h, r, c, rib=False):
    t = np.full((h, w), 4 if f == 'up' else 3); t[0] += 1; t[-1] -= 1; t[:, -1] -= 1
    if w > 4 and h > 4: x = int(r.integers(1, w-2)); t[h//2:h//2+3, x] = 1; t[h//2+1, x+1] = 1
    return img(t, c)
def legfur(f, w, h, r, c, sock, at=.5):
    if f in ('up', 'down'): return img(np.full((h, w), 3 if f == 'up' else 1), c if f == 'up' else sock)
    e = int(h*at)+_edge(w, r, 1); y = np.arange(h)[:, None]; t = np.full((h, w), 3); t[:, -1] -= 1; t[0] += (h > 4); t = _strands(t, r, .3); o = img(t, c); m = y >= e[None]; o[m] = img(t, sock)[m]; return o
def shag(f, w, h, r, c, c2, cut=.45, glow=0):
    """a loose outer coat: a shell whose lower edge is cut into locks"""
    if f == 'down': return np.zeros((h, w, 4))
    if f == 'up': t = np.full((h, w), 4); t[:, 0] -= 1; t[:, -1] -= 1; return img(_strands(t, r, .2), c)
    o = np.zeros((h, w, 4)); x = 0
    while x < w:
        n = min(w-x, 3 if w-x != 4 else 4); L = h*(1-cut*r.random())
        for i in range(n):
            l = int(max(1, L-abs(i-(n-1)/2)*1.6))
            for y in range(l): k = y/h; o[y, x+i] = [*pal(c2 if y > l-1-h*.3 and k > .3 else c)[4 if i == 0 else 2 if i == n-1 else 3], 30 if glow and k > .5 else 255]
        x += n
    return o
def deco(f, w, h, r, base, decs):
    """a box with small drawings on chosen faces. Side drawings have the nose on the left; the other side is mirrored"""
    o = getattr(pix, base[0])(f, w, h, r, *base[1:])
    for face, x0, y0, rows, cm in decs:
        cm = dict(cm); hit = f in ('east', 'west') if face == 'side' else f == face
        if not hit: continue
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                xx = x0+x if x0 >= 0 else w+x0+x; xx = w-1-xx if f == 'east' else xx
                if ch in cm and 0 <= xx < w and 0 <= y0+y < h: v = cm[ch]; o[y0+y, xx] = [*pal(v[0])[v[1]], v[2] if len(v) > 2 else 255]
    return o
def cutout(f, w, h, r, name, *a):
    """one painted picture on a flat plane, whichever way the plane lies"""
    s = _pic(name, a)
    if s.shape[:2] != (h, w): return np.zeros((h, w, 4))
    return s[:, ::-1] if f in ('east', 'south') else s
_C = {}
def _pic(n, a):
    if (n, a) not in _C: _C[(n, a)] = PIC[n](*a)
    return _C[(n, a)]
# ---- painted pieces --------------------------------------------------------------------------------
def fringe(w, h, c, c2, seed=0, base=.45, glow=0):
    """hanging fur or flames: tufts of different length, attached at the top edge"""
    r = R('fringe', w, h, seed); v = np.zeros((h, w, 4)); x = 0
    while x < w:
        n = int(r.integers(2, 5)); L = int(h*(base+r.random()*(1-base)))
        for i in range(n):
            if x+i >= w: break
            l = max(1, L-abs(i-(n-1)/2)*2 if n > 2 else L-i); l = int(min(h, l))
            for y in range(l): k = y/max(1, l-1); t = 4 if i == 0 else 2 if i == n-1 else 3; q = c2 if k > .55 else c; v[y, x+i] = [*pal(q)[min(6, t+(1 if glow and k > .7 else 0))], (30 if glow and k > .3 else 255)]
        x += n
    return v
def up_(w, h, *a): return fringe(w, h, *a)[::-1]
def crestline(d, h, c, c2, seed=0, glow=0, lean=.5):
    """a mane along the spine, seen from the side: spikes that lean back"""
    r = R('crest', d, h, seed); v = Cv(d, h); n = max(3, d//3)
    for i in range(n, -1, -1): x = d*(i+.2)/n; L = h*(.6+.4*r.random())*(1-.25*abs(i/n-.4)); v.poly([(x-2.4, h), (x+2.2, h), (x+2+lean*L, h-L)], c, 3); v.line([(x-2, h-1), (x+1.4+lean*L, h-L+1)], c, 5); v.line([(x+1+lean*L*.7, h-L*.7), (x+1.6+lean*L, h-L+1)], c2, 5, 30 if glow else 255)
    return v.o
def plume(L, w, c, c1, c2, eye=None, glow=1):
    """a long tail feather, root on the first row"""
    v = Cv(w, L); m = w/2; A = 40 if glow else 255
    for y in range(L):
        k = y/L; hw = m*min(1, .35+k*1.5)*(1 if k < .82 else max(.12, (1-k)/.18)); q, t = (c, 3) if k < .4 else (c1, 3) if k < .72 else (c2, 4)
        for x in range(w):
            d = x+.5-m
            if abs(d) <= hw: tt = t+(1 if d < 0 else -1 if d > hw-1.1 else 0)-(1 if (y+int(abs(d))) % 4 == 0 and abs(d) > 1 else 0); v.px(x, y, q, tt, A if k > .4 else 255)
        v.px(m-.5, y, c2, 5, A)
    if eye:
        y0 = int(L*.8)
        for y in range(-3, 4):
            for x in range(w):
                e = abs(x+.5-m)+abs(y)*.8
                if e < min(m, 3.4) and v.o[y0+y, x, 3]: v.o[y0+y, x] = [*pal(eye)[6 if e < 1.2 else 3], 30]
    return v.o
def birdwing(w, h, c, c1, c2, part=0, n=9, seed=0):
    """root on the left, front edge at the bottom, feathers point up (backwards). part 1: the hand, whose feathers fan out into fingers"""
    v = Cv(w, h); f = h-1.; F = []
    for i in range(n):
        k = i/(n-1)
        if part: a = 90-78*k**1.15; x = w*(.04+.5*k); L = h*(.74+.2*k) if k < .55 else h*(.85+.1*k)
        else: a = 92-4*k; x = w*(.03+.95*k); L = h*(.62+.14*k+.05*(i % 2))
        F.append((x, a, L))
    wd = w/n*(1.25 if not part else 1.5)
    for i, (x, a, L) in enumerate(F if not part else F[::-1]):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); y0 = f-(1 if part else 0)
        for yy in range(h):
            for xx in range(w):
                dx, dy = xx+.5-x, y0-(yy+.5); u = dx*ca+dy*sa; s = dx*sa-dy*ca; k = u/L
                if u < -.5 or k > 1: continue
                hw = wd*.5*(1 if k < .8 else math.sqrt(max(0, 1-((k-.8)/.2)**2)))
                if abs(s) > hw: continue
                q, tt = (c, 3) if k < .42 else (c1, 3) if k < .68 else (c1, 4) if k < .84 else (c2, 5); tt += 1 if abs(s) < .55 else -1 if s > hw-1.05 else 0
                v.o[yy, xx] = [*pal(q)[max(0, min(6, tt))], 255 if k < .5 else 120 if k < .84 else 40]
    m = int(n*1.2)
    for lay, (lo, t0, q) in enumerate(((.4, 3, c), (.26, 4, c), (.14, 5, c1))):  # rows of short covering feathers
        for i in range(m+lay*2):
            k = i/(m+lay*2-1); x = w*k*(.62 if part else 1); top = f-h*(lo+.03*(i % 2))*(1-.35*k if part else 1)
            for yy in range(int(max(0, top)), h):
                for xx in range(int(x-1.5), int(x+2)):
                    if 0 <= xx < w and v.o[yy, xx, 3]: v.o[yy, xx] = [*pal(q)[t0-(1 if xx == int(x+1) or yy == int(top) else 0)], 255]
    return v.o
def skinwing(w, h, c, bone, acc, part=0, n=3, glow=0):
    """a dragon's wing: fingers of bone with a sail between them, scalloped behind"""
    v = Cv(w, h); f = h-1.5; pts = []
    if part: root = (0, f); ends = [(w-1, h*.55), (w*.78, h*.16), (w*.42, h*.03), (0, h*.12)]; lead = [(0, f), (w*.55, h*.86), (w-1, h*.55)]
    else: root = (w-1, f); ends = [(w-1, h*.12), (w*.52, h*.2), (w*.12, h*.42), (0, h*.62)]; lead = [(0, f), (w-1, f)]
    edge = [ends[0]]
    for p, q in zip(ends, ends[1:]): mx, my = (p[0]+q[0])/2, (p[1]+q[1])/2; mx += (root[0]-mx)*.22; my += (root[1]-my)*.22; edge += [(p[0]*.55+q[0]*.05+mx*.4, p[1]*.55+q[1]*.05+my*.4), (mx, my), (q[0]*.55+p[0]*.05+mx*.4, q[1]*.55+p[1]*.05+my*.4), q]
    poly = (lead[::-1] if part else [(0, f), (w-1, f)][::-1][:1])+[]; P = ([(0, f), (w*.55, h*.86)]+edge) if part else ([(0, f), (w-1, f)]+edge); m = v.poly(P, c, 3); d = np.hypot(v.x-root[0], v.y-root[1])/max(w, h)
    v.o[m & (d > .55), :3] = pal(c)[4]; v.o[m & (d > .8), :3] = pal(acc)[3]; v.o[m & (d < .25), :3] = pal(c)[2]
    for y in range(h):
        for x in range(w):
            if m[y, x] and (x*5+y*3) % 37 == 0 and d[y, x] < .8: v.o[y, x, :3] = pal(c)[2]
    rim = m & ~(np.pad(m, 1)[:-2, 1:-1] & np.pad(m, 1)[1:-1, :-2] & np.pad(m, 1)[1:-1, 2:]); v.o[rim, :3] = pal(acc)[4]
    if glow: v.o[rim, 3] = 40
    for e in ends: v.line([root, e], bone, 3, 255, 1); v.line([(root[0], root[1]-1), (e[0], e[1])], bone, 5)
    v.line(lead, bone, 4, 255, 2); return v.o
def mantawing(w, h, c, edge_, g):
    """the wing of a ray: a swept triangle with rows of lights"""
    v = Cv(w, h); m = v.poly([(0, h), (w*.35, h*.86), (w*.7, h*.62), (w, h*.2), (w*.93, h*.12), (w*.6, h*.3), (w*.25, h*.2), (0, h*.02)], c, 3); k = (v.x/w); v.o[m & (k > .45), :3] = pal(c)[2]; v.o[m & (k > .78), :3] = pal(edge_)[4]; v.o[m & ((h-v.y) < 3+k*2), :3] = pal(c)[4]
    q = np.pad(m, 1); rim = m & ~(q[2:, 1:-1] & q[:-2, 1:-1]); v.o[rim, :3] = pal(edge_)[4]
    for i in range(7): x, y = w*(.08+.12*i), h*(.62-.045*i+.05*math.sin(i*2)); [v.px(x+a, y+b, g, 6 if a == b == 0 else 4, 20) for a, b in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)) if v.o[int(max(0, min(h-1, y+b))), int(max(0, min(w-1, x+a))), 3]]
    for i in range(5): v.line([(w*(.1+.16*i), h*.9-i*h*.1), (w*(.16+.16*i), h*(.34-.02*i))], c, 4 if i % 2 else 2) if i < 4 else None
    v.o[~m] = 0; return v.o
def mothwing(w, h, c, c2, eye, hind=False):
    v = Cv(w, h); P = [(0, h*.75), (w*.3, h*.98), (w*.8, h*.98), (w-.5, h*.8), (w*.86, h*.45), (w*.5, h*.22), (0, h*.4)] if not hind else [(0, h), (w*.6, h*.96), (w*.82, h*.7), (w*.66, h*.4), (w*.75, 0), (w*.5, .5), (w*.42, h*.36), (w*.12, h*.55)]
    m = v.poly(P, c, 4); q = np.pad(m, 1); rim = m & ~(q[2:, 1:-1] & q[:-2, 1:-1] & q[1:-1, 2:] & q[1:-1, :-2]); v.o[m, 3] = 110; v.o[rim] = [*pal(c2)[4], 60]; ex, ey = (w*.58, h*.66) if not hind else (w*.45, h*.72); d = np.hypot(v.x-ex, v.y-ey); R_ = max(1.6, w*.13); v.o[m & (d < R_*1.5)] = [*pal(c2)[2], 160]; v.o[m & (d < R_)] = [*pal(eye)[5], 15]
    for i in range(3): v.line([(0, h*.7), (w*(.5+.18*i), h*(.95-.22*i))], c2, 5, 70)
    v.o[~m] = 0; return v.o
def antler3(w, h, c, tip, glow=1):
    """seen from the front, root at the lower left"""
    v = Cv(w, h); B = [(1, h), (w*.18, h*.72), (w*.42, h*.48), (w*.56, h*.22), (w*.5, .5)]; L = [[(w*.18, h*.72), (w*.08, h*.45), (w*.14, h*.28)], [(w*.42, h*.48), (w*.76, h*.42), (w*.94, h*.18)], [(w*.52, h*.3), (w*.72, h*.14), (w*.74, 0)], [(w*.3, h*.6), (w*.62, h*.66), (w*.8, h*.54)]]
    v.line(B, c, 3, 255, 2); v.line([(x-.6, y) for x, y in B], c, 5)
    for l in L: v.line(l, c, 4); v.px(*l[-1], tip, 6, 15); v.px(l[-1][0], l[-1][1]+1, tip, 5, 25); x, y = l[1]; v.px(x, y, tip, 4, 60)
    v.px(B[-1][0], .5, tip, 6, 15); return v.o
def fluke(w, h, c, e): v = Cv(w, h); m = v.poly([(0, h), (w*.4, h*.95), (w*.85, h*.6), (w, h*.05), (w*.7, h*.18), (w*.3, h*.36), (0, h*.3)], c, 3); v.o[m & (v.y < h*.35+v.x*.02*h), :3] = pal(c)[2]; q = np.pad(m, 1); v.o[m & ~q[:-2, 1:-1], :3] = pal(e)[4]; v.o[m & ~q[2:, 1:-1], :3] = pal(c)[5]; return v.o
def sprig(w, h, stem, bloom, seed=0):
    r = R('sprig', w, h, seed); v = Cv(w, h)
    for i in range(max(2, w//4)):
        x = w*(i+.5)/max(2, w//4); t = h*(.1+.4*r.random()); q = x+r.uniform(-1.5, 1.5); v.line([(x, h), (q, t)], stem, 3 if i % 2 else 4); v.px(x-1, h*.6, stem, 5); v.px(x+1, h*.75, stem, 4)
        for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)): v.px(q+a, t+1+b, bloom, 6 if a == b == 0 else 4, 60)
    return v.o
PIC = dict(fringe=fringe, up=up_, crest=crestline, plume=plume, birdwing=birdwing, skinwing=skinwing, manta=mantawing, moth=mothwing, antler=antler3, fluke=fluke, sprig=sprig)
for k_ in ('coat', 'hide', 'drakehide', 'plumage', 'lava', 'bones_', 'legfur', 'shag', 'deco', 'cutout'): setattr(pix, k_, globals()[k_])
