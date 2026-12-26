"""Animated effect sheets. Each Authority has its own 8 x 8 sheet of 64 px frames, drawn as brightness and then mapped
through that Authority's colours (white-hot core, body, dark edge), in hard pixel steps like the rest of the art.
rows: 0 blast  1 smoke  2 ring  3 slash  4 rays  5 ground cracks  6 vortex  7 column"""
import math, zlib, numpy as np
from PIL import Image, ImageDraw
from content import *
N = 64; Y, X = np.mgrid[0:N, 0:N]; X = (X-31.5)/32; Y = (Y-31.5)/32; RR = np.hypot(X, Y); TH = np.arctan2(Y, X); TAU = 2*math.pi
rs = lambda *k: np.random.default_rng(zlib.crc32('|'.join(map(str, k)).encode()))
ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a+1e-9), 0, 1))
def lat(r, nx, ny): return r.random((ny, nx))
def samp(g, u, v):
    """Smooth lattice noise that repeats in both directions."""
    ny, nx = g.shape; u = u % nx; v = v % ny; i, j = np.floor(u).astype(int), np.floor(v).astype(int); f, h = u-i, v-j; f = f*f*(3-2*f); h = h*h*(3-2*h); i2, j2 = (i+1) % nx, (j+1) % ny; i %= nx; j %= ny
    return (g[j, i]*(1-f)+g[j, i2]*f)*(1-h)+(g[j2, i]*(1-f)+g[j2, i2]*f)*h
def fbm(r, u, v, nx=8, ny=8, o=3):
    s = 0; a = .5
    for k in range(o): s = s+a*samp(lat(r, nx*2**k, ny*2**k), u*2**k, v*2**k); a *= .5
    return s/(1-.5**o)
def polar_noise(r, t, k=8, z=3): return fbm(r, (TH/TAU+.5)*k, RR*z-t*2.2, k, 8)
class Pen:
    """Anti-aliased line work, drawn at four times the size."""
    def __init__(s): s.im = Image.new('L', (N*4, N*4)); s.d = ImageDraw.Draw(s.im)
    def pt(s, x, y): return (x*128+128, y*128+128)
    def line(s, p, w, v=255): s.d.line([s.pt(*q) for q in p], fill=int(v), width=max(1, int(w*4)), joint='curve'); return s
    def poly(s, p, v=255): s.d.polygon([s.pt(*q) for q in p], fill=int(v)); return s
    def dot(s, x, y, r, v=255): a, b = s.pt(x, y); s.d.ellipse([a-r*4, b-r*4, a+r*4, b+r*4], fill=int(v)); return s
    def get(s): return np.array(s.im.resize((N, N), Image.BOX))/255.
def glow(a, k=2, g=.45):
    o = a.copy()
    for _ in range(k): p = np.pad(o, 1); o = np.maximum(o, g*(p[:-2, 1:-1]+p[2:, 1:-1]+p[1:-1, :-2]+p[1:-1, 2:])/2.2)
    return np.clip(o, 0, 1)
def zig(r, x0, y0, x1, y1, n, j):
    p = [(x0, y0)]
    for i in range(1, n): q = i/n; p.append((x0+(x1-x0)*q+r.uniform(-j, j), y0+(y1-y0)*q+r.uniform(-j, j)))
    return p+[(x1, y1)]
# what flies out of a blast, per Authority ---------------------------------------------------------------
def motif(k, t, seed):
    r = rs('motif', k, seed); P = Pen(); e = 1-(1-t)**2.4; f = max(0, 1-t*1.02); A = lambda n, i, j=.25: TAU*(i+r.uniform(-j, j))/n
    if k == 'thunder':
        r2 = rs('arc', seed, int(t*8)//1)
        for i in range(9): a = A(9, i); q = .25+.72*e*r.uniform(.7, 1); P.line(zig(r2, math.cos(a)*q*.25, math.sin(a)*q*.25, math.cos(a)*q, math.sin(a)*q, 5, .1), 1.5*f+.5, 255*f**.5)
    elif k == 'fire':
        for i in range(16): a = A(16, i); q = e*r.uniform(.5, .97); s = r.uniform(1.2, 3.2)*f; P.dot(math.cos(a)*q, math.sin(a)*q-.12*t, s)
    elif k == 'water':
        for i in range(18): a = A(18, i); q = e*r.uniform(.45, .95); y = math.sin(a)*q+.35*t*t; s = r.uniform(1, 3)*(f+.15); P.dot(math.cos(a)*q, y, s); P.line([(math.cos(a)*q, y), (math.cos(a)*q*.86, y-.05)], s)
    elif k == 'nature':
        for i in range(12):
            a = A(12, i); q = e*r.uniform(.45, .93); x, y = math.cos(a)*q, math.sin(a)*q; b = a+t*4+i; l = .13*(f+.25); P.poly([(x+math.cos(b)*l, y+math.sin(b)*l), (x+math.cos(b+1.6)*l*.5, y+math.sin(b+1.6)*l*.5), (x-math.cos(b)*l, y-math.sin(b)*l), (x+math.cos(b-1.6)*l*.5, y+math.sin(b-1.6)*l*.5)], 235)
    elif k == 'light':
        for i in range(16): a = TAU*i/16; q = (.98 if i % 2 == 0 else .62)*(.3+.7*e); w = .07*f; P.poly([(math.cos(a)*q, math.sin(a)*q), (math.cos(a+1.57)*w, math.sin(a+1.57)*w), (math.cos(a-1.57)*w, math.sin(a-1.57)*w)])
    elif k in ('darkness', 'soul', 'death'):
        for i in range(7): a = A(7, i); q = [(math.cos(a+u*2.2*(1 if k != 'death' else .4))*e*u, math.sin(a+u*2.2*(1 if k != 'death' else .4))*e*u-(.25*t*u if k != 'darkness' else 0)) for u in np.linspace(.25, .97, 9)]; P.line(q, 3.4*f+.4, 230)
    elif k == 'war':
        for i in range(7): a = A(7, i); q = .97*(.35+.65*e); c = .045*f+.01; P.poly([(math.cos(a)*q, math.sin(a)*q), (math.cos(a+1.57)*c, math.sin(a+1.57)*c), (-math.cos(a)*q*.55, -math.sin(a)*q*.55), (math.cos(a-1.57)*c, math.sin(a-1.57)*c)])
    elif k in ('earth', 'destruction'):
        for i in range(13):
            a = A(13, i); q = e*r.uniform(.4, .93); x, y = math.cos(a)*q, math.sin(a)*q+(.25*t*t if k == 'earth' else 0); s = r.uniform(.05, .12)*(f+.3); b = r.uniform(0, 6)+t*5; P.poly([(x+math.cos(b+j*1.9)*s*r.uniform(.7, 1.5), y+math.sin(b+j*1.9)*s*r.uniform(.7, 1.5)) for j in range(3+i % 2)], 245)
    elif k == 'space':
        p = [(math.cos(A(9, i))*e*r.uniform(.4, .93), math.sin(A(9, i))*e*r.uniform(.4, .93)) for i in range(9)]; P.line(p+[p[0]], .8*f+.2, 150*f)
        for i, (x, y) in enumerate(p): s = (.13 if i % 3 == 0 else .08)*(f+.2); P.poly([(x, y-s), (x+s*.25, y-s*.25), (x+s, y), (x+s*.25, y+s*.25), (x, y+s), (x-s*.25, y+s*.25), (x-s, y), (x-s*.25, y-s*.25)])
    elif k == 'creation':
        for i in range(10):
            a = A(10, i); q = e*r.uniform(.45, .9); x, y = math.cos(a)*q, math.sin(a)*q; s = r.uniform(.06, .11)*(f+.3); P.poly([(x, y-s), (x+s, y-s*.5), (x, y), (x-s, y-s*.5)], 255); P.poly([(x-s, y-s*.5), (x, y), (x, y+s), (x-s, y+s*.5)], 170); P.poly([(x+s, y-s*.5), (x, y), (x, y+s), (x+s, y+s*.5)], 210)
    elif k == 'fate':
        for i in range(10): a = A(10, i); q = [(math.cos(a+math.sin(u*5+i)*.35)*e*u, math.sin(a+math.sin(u*5+i)*.35)*e*u) for u in np.linspace(.1, .97, 10)]; P.line(q, 1.1*f+.4, 255); P.dot(*q[-1], 2.2*f+.5)
    elif k == 'time':
        for i in range(12): a = TAU*i/12; q0, q1 = .97*e, .97*e-(.26 if i % 3 == 0 else .13)*(f+.2); P.line([(math.cos(a)*q0, math.sin(a)*q0), (math.cos(a)*q1, math.sin(a)*q1)], (3 if i % 3 == 0 else 1.8)*(f+.2))
        for v, l in ((t*9, .5), (t*2.2+1, .34)): P.line([(0, 0), (math.cos(v)*l*e, math.sin(v)*l*e)], 2*f+.3)
    elif k == 'void':
        for i in range(12): a = A(12, i); q = (1-e)*r.uniform(.6, 1); P.line([(math.cos(a)*q, math.sin(a)*q), (math.cos(a)*min(.97, q+.22), math.sin(a)*min(.97, q+.22))], 1.8, 255)
    return P.get()
ROUGH = {'thunder': .2, 'fire': .5, 'water': .3, 'nature': .34, 'light': .08, 'darkness': .55, 'war': .4, 'earth': .5, 'death': .5, 'soul': .4, 'space': .2, 'creation': .14, 'destruction': .56, 'fate': .22, 'time': .1, 'void': .3}
def blast(k, t):
    r = rs('blast', k); n = polar_noise(r, t*.7, 9, 3)-.5; g = ROUGH[k]; e = 1-(1-t)**3; R = .2+.66*e; edge = R+n*g*1.1-RR; body = np.clip(edge/.24, 0, 1); hole = ss(-.1, .16, RR-((t-.22)*1.18+(polar_noise(rs('hole', k), t, 7, 4)-.5)*.8*g*1.4)) if t > .2 else 1
    L = body*hole*(1.1-.62*t)+np.clip(.9-RR/(.5*(1-t)+.02), 0, 1)*(t < .5); L = np.maximum(L, glow(motif(k, t, 1), 1)*(1.05-.35*t))
    if k == 'void': L = np.maximum(body*(1-ss(0, .12, abs(RR-R*.86)))*1., np.where(RR < R*.8, .3, 0))*(1-.35*t); L = np.where(n+.5 > ss(.5, 1.05, t)*.95, L, 0); L = np.maximum(L, motif(k, min(1, t*1.4), 1)*.8*(t < .72))
    return L*(1-ss(.9, 1.0, RR))
def smoke(k, t):
    r = rs('smoke', k); p = [(r.uniform(-.34, .34), r.uniform(-.3, .3), r.uniform(.26, .46)) for _ in range(6)]; n = fbm(rs('smn', k), X*3+9, Y*3+t*2+9, 8, 8); d = np.max([1-np.hypot(X-x*(1+t*.6), Y-y*(1+t*.6)+t*.1)/(q*(.75+.55*t)) for x, y, q in p], 0)
    L = np.clip(d*1.9, 0, 1)*(.55+.55*n); return np.where(n+d*.45 > .28+t*.66, L*(1-Y*.35)*(.86-.62*t), 0)*(1-ss(.85, 1, RR))
def ring(k, t):
    n = polar_noise(rs('ring', k), t*.5, 14, 2)-.5; R = .22+.68*(1-(1-t)**2.2); w = .16*(1-t)+.035; q = RR-R; L = np.clip(1-abs(q)/w, 0, 1); inner = np.clip(1+q/(.5*(1-t)+.08), 0, 1)*(q < 0)*(.42*(1-t))*(.4+1.1*(n+.5)); L = np.maximum(L*(1.08-.45*t), inner)
    m = Pen(); r = rs('ringm', k)
    for i in range(22): a = TAU*(i+r.uniform(-.3, .3))/22; o = R+.02; l = r.uniform(.04, .16)*(1-t*.5); m.line([(math.cos(a)*o, math.sin(a)*o), (math.cos(a)*(o+l), math.sin(a)*(o+l))], 1.6*(1-t)+.5)
    return np.maximum(np.where(L+n*.7*(.3+t) > .22, L, 0), m.get()*(1-t*.6))*(1-ss(.94, 1, RR))
def slash(k, t):
    """A crescent swung from left to right over the top of the frame: thick and white at its head, torn at its tail."""
    cy = .34; a = np.arctan2(X, -(Y-cy)); r1 = np.hypot(X, Y-cy); r2 = np.hypot(X*1.02, Y-cy-.34); u = a/1.75; R = 1.0+.08*t; head = -1.1+3.4*min(1, .22+t*1.9); tail = -1.6+3.2*ss(.42, 1.1, t); k_ = np.clip((u-tail)/(max(.15, min(head, 1.05)-tail)), 0, 1)
    w = .62*np.cos(np.clip(u, -1, 1)*math.pi/2).clip(0)**.75*(.35+.65*k_)*(1-.55*t); q = R*.96-r1; L = np.where((q > 0) & (q < w) & (u < head) & (u > tail), 1.15-(np.clip(q, 0, 9)/(w+1e-4))**.7*.98, 0)
    n = fbm(rs('sl', k), a*4+9-t*3, r1*13, 8, 16); L = np.where(n > .2+.5*t*(1.15-k_), L, L*.25*(1-t)); m = Pen(); r = rs('slm', k)
    for z in range(7): lo = max(-1, min(tail, .9)); b = r.uniform(lo, max(lo+.01, min(head, 1)))*1.9; o = R+r.uniform(-.02, .1); c = b+r.uniform(.1, .3); o *= .97; m.line([(math.sin(b)*o, cy-math.cos(b)*o), (math.sin(c)*o, cy-math.cos(c)*o)], 1.5*(1-t)+.3)
    return np.maximum(np.clip(L, 0, 1), m.get()*(t > .1)*.9)*(1-ss(.96, 1.04, np.maximum(abs(X), abs(Y))))
def rays(k, t):
    r = rs('rays', k); P = Pen(); e = 1-(1-t)**3
    for i in range(18): a = TAU*(i+r.uniform(-.35, .35))/18; o = .97*min(1, .35+e*r.uniform(.45, 1)); s = .9*t*o; w = .05*r.uniform(.5, 1.3)*(1-t)+.004; c, d = math.cos(a), math.sin(a); m = (o+s)/2; P.poly([(c*o, d*o), (c*m-d*w, d*m+c*w), (c*s, d*s), (c*m+d*w, d*m-c*w)])
    return np.maximum(P.get(), np.clip(1.1-RR/(.42*(1-t)+.03), 0, 1)*(t < .6))
def cracks(k, t):
    P = Pen(); r = rs('crack', k); e = min(1, t*2.2+.25)
    for i in range(9):
        a = TAU*(i+r.uniform(-.25, .25))/9; l = r.uniform(.62, .96)*e; p = [(0, 0)]
        for j in range(1, 7): q = j/6*l; b = a+r.uniform(-.2, .2)*(1 if j < 6 else 1.4); p.append((math.cos(b)*q, math.sin(b)*q))
        for j in range(6): P.line(p[j:j+2], (3.4-j*.45)*(1-.35*t))
        for j in (2, 4): b = a+r.choice((-1, 1))*r.uniform(.5, .9); q = p[j]; ll = r.uniform(.14, .3)*e; P.line(zig(r, q[0], q[1], q[0]+math.cos(b)*ll, q[1]+math.sin(b)*ll, 3, .025), 1.5*(1-.4*t))
    L = P.get(); return np.maximum(glow(L, 3, .5)*(1-.45*t), np.clip(.8-RR/.4, 0, 1)*(1-t))*(1-ss(.93, 1, RR))
def vortex(k, t):
    a = TH*1+RR*5.2-t*TAU; arms = {'thunder': 5, 'space': 2, 'void': 4, 'time': 6, 'water': 3}.get(k, 4); v = .5+.5*np.cos(arms*(TH+RR*2.6)-t*TAU); n = fbm(rs('vx', k), (TH/TAU+.5+t/arms*1+RR*.42)*12, RR*4, 12, 8); L = np.where(n+v*.3 > .5, np.clip(v**1.5*(.2+1.25*n), 0, 1), 0)*ss(.06, .3, RR)*(1-ss(.62, .98, RR)); return np.maximum(L, np.clip(1-abs(RR-.14)/.06, 0, 1)*.9)
def column(k, t):
    """A standing pillar of energy: loops upwards without a seam."""
    n = fbm(rs('col', k), X*4+20, Y*4+t*8, 16, 8); m = fbm(rs('col2', k), X*7+20, Y*2+t*8, 16, 8); w = .5+.22*(n-.5)+.12*(m-.5); d = abs(X)/w; L = np.clip(1.25-d*1.25, 0, 1)*(.62+.75*m); L = np.where(d < .2, 1, L); s = np.clip(1-abs(abs(X)-.62-.1*(m-.5))/.05, 0, 1)*(n > .52)*.8; return np.maximum(L, s)
def flame(k, t):
    """A standing tongue of energy that narrows to a flickering tip; the foot is as wide as a column."""
    y = (1-Y)/2; w = (.52*(1-y)**.62+.03)*(1+.16*math.sin(t*TAU)*y); sw = .16*np.sin(y*5+t*TAU)*y; n = fbm(rs('fl', k), X*4+20, Y*4+t*8, 16, 8); m = fbm(rs('fl2', k), X*7+20, Y*3+t*8, 16, 8); d = abs(X-sw)/(w*(.72+.6*n)); L = np.clip(1.3-d*1.2, 0, 1)*(.55+.8*m)*(1-ss(.55, 1.05, y)*.55); L = np.where(d < .26*(1-y*.8), 1, L); lick = np.where((n > .56) & (abs(X-sw) < w*1.5+.06) & (y < .92), .5, 0); return np.maximum(L, lick*(1-y))
def ramp(a):
    h = lambda c: np.array([int(c[i:i+2], 16) for i in (1, 3, 5)], float); p, s, d = map(h, AUTH[a]['c']); W = np.array([255, 255, 255.])
    if a == 'void': c = [h('#b98cff'), h('#5a2aa8'), h('#1c0a38'), h('#8a5ae0'), h('#d8c0ff'), W]; al = [90, 190, 235, 245, 255, 255]
    elif a == 'darkness': c = [h('#2a0f52'), h('#3f1a7a'), h('#6a35c8'), h('#a06aff'), h('#d8bcff'), W]; al = [130, 205, 235, 255, 255, 255]
    else: c = [s*.75+d*.25, s, s*.55+p*.45, p, p*.45+W*.55, W]; al = [95, 175, 225, 250, 255, 255]
    return np.array(c), al
STEP = np.array([.13, .26, .44, .62, .8, .93])
def colour(L, a, blendy=False):
    c, al = ramp(a); i = np.searchsorted(STEP, L, 'right')-1; o = np.zeros((N, N, 4), 'uint8'); k = i >= 0; o[k, :3] = c[i[k]].clip(0, 255); o[k, 3] = np.array(al)[i[k]]; return o
ROWS = [blast, smoke, ring, slash, rays, cracks, vortex, column, flame]; FLIP = [r.__name__ for r in ROWS]
def sheet(a):
    S = np.zeros((576, 512, 4), 'uint8')
    for y, f in enumerate(ROWS):
        for i in range(8): S[y*64:y*64+64, i*64:i*64+64] = colour(np.clip(f(a, i/8 if f in (vortex, column, flame) else i/7*.97), 0, 1), a)
    return Image.fromarray(S, 'RGBA')
def white(L, steps=(60, 120, 180, 230, 255)):
    o = np.full((*L.shape, 4), 255, 'uint8'); o[..., 3] = np.array((0,)+steps)[np.clip((L*5.4).astype(int), 0, 5)]; return o
SH = {}
def shared():
    """Tintable shapes: soft glow, lens star, beam body (8 frames), streak, smoke, and the marks of worship."""
    S = np.zeros((512, 512, 4), 'uint8')
    def put(n, x, y, a): h, w = a.shape[:2]; S[y:y+h, x:x+w] = a; SH[n] = (x, y, w, h)
    g = np.full((N, N, 4), 255, 'uint8'); g[..., 3] = np.round(np.clip(1-RR, 0, 1)**2.1*26)/26*255; put('glow', 0, 0, g); put('star', 64, 0, white(np.clip(np.maximum(1-(abs(X)*14+abs(Y)), 1-(abs(Y)*14+abs(X)))*1.1, 0, 1)+np.clip(1-RR*3.4, 0, 1)))
    put('streak', 128, 0, white(np.clip(1-abs(Y)*(3+9*(1-np.clip((X+1)/2, 0, 1))), 0, 1)*ss(-1, .8, X))); put('puff', 192, 0, white(smoke('earth', .25)*.95))
    P = Pen(); P.poly([(0, .75), (-.72, -.02), (-.72, -.4), (-.42, -.66), (-.12, -.52), (0, -.3), (.12, -.52), (.42, -.66), (.72, -.4), (.72, -.02)]); put('heart', 256, 0, white(P.get()))
    P = Pen(); P.line([(-.25, .5), (-.25, -.7), (.5, -.85), (.5, .3)], 5); P.poly([(-.25, -.7), (.5, -.85), (.5, -.55), (-.25, -.4)]); P.dot(-.42, .5, 7); P.dot(.33, .32, 7); put('note', 320, 0, white(P.get()))
    P = Pen(); [P.poly([(s*.03, .75), (s*.4, .6), (s*.34, .1), (s*.12, -.8), (s*.03, -.75)]) for s in (-1, 1)]; [P.line([(math.cos(q)*.55, math.sin(q)*.55-.35), (math.cos(q)*.9, math.sin(q)*.9-.35)], 2.4) for q in (-2.6, -2.1, -1.57, -1.04, -.54)]; put('praise', 384, 0, white(P.get()))
    P = Pen(); P.poly([(-.7, .45), (-.85, -.4), (-.4, .02), (0, -.7), (.4, .02), (.85, -.4), (.7, .45)]); P.line([(-.7, .66), (.7, .66)], 5); put('crown', 448, 0, white(P.get()))
    for i in range(8):
        n = fbm(rs('beam'), X*4+20-i, Y*3+9, 8, 8); m = fbm(rs('beam2'), X*8+20-i*2, Y*6+9, 16, 16); L = np.clip(1.3-abs(Y)*(1.75+1.5*n), 0, 1)*(.45+.8*m); L = np.where(abs(Y) < .17+.07*n, 1, L); put(f'beam{i}', i*64, 64, white(L))
        r = rs('jag', i); P = Pen(); P.line(zig(r, -1.02, 0, 1.02, 0, 9, .34), 5); q = zig(r, -.4, .1, r.uniform(0, .6), r.choice((-.9, .9)), 4, .15); P.line(q, 2, 190); a = P.get(); put(f'jag{i}', i*64, 128, white(glow(a, 2, .42)))
        t = i/7; e = 1-(1-t)**2; P = Pen(); r = rs('shat'); [P.poly([(math.cos(a_)*e*q+math.cos(b+j*2.1)*s, math.sin(a_)*e*q+math.sin(b+j*2.1)*s) for j in range(3)], 255) for a_, q, s, b in [(TAU*(z+r.uniform(-.3, .3))/20, r.uniform(.3, .92), r.uniform(.06, .17)*(1.05-t), r.uniform(0, 6)+t*3) for z in range(20)]]; put(f'shatter{i}', i*64, 192, white(P.get()))
        n = fbm(rs('dust'), (TH/TAU+.5)*10, RR*4-t*2, 10, 8); R = .25+.62*e; L = np.clip(1-abs(RR-R)/(.24*(1-t*.4)), 0, 1)*(.4+.9*n); put(f'dust{i}', i*64, 256, white(np.where(n > .12+t*.4, L, 0)*(1-ss(.9, 1, RR))))
    # tall lightning, four variants of 64 x 128 pixels, drawn with a hot core and a halo
    for i in range(8):
        r = rs('bolt', i); im = Image.new('L', (256, 768)); d = ImageDraw.Draw(im); x = 128; p = [(128, -6)]
        for y in range(48, 768, 48): x = float(np.clip(x+r.uniform(-46, 46), 50, 206)); p.append((x, y))
        p.append((128, 774)); d.line(p, fill=255, width=15, joint='curve')
        for j in range(5): q = p[int(r.integers(2, 13))]; s = r.choice((-1, 1)); d.line([q, (q[0]+s*30, q[1]+42), (q[0]+s*52, q[1]+70), (q[0]+s*88, q[1]+128)], fill=200, width=7)
        a = np.array(im.resize((64, 192), Image.BOX))/255.; put(f'bolt{i}', i*64, 320, white(glow(a, 3, .46)))
    return Image.fromarray(S, 'RGBA')
def rings():
    """The great shockwave: 256 px frames, body above and white core below. Four stages of breaking apart."""
    M = 256; y, x = np.mgrid[0:M, 0:M]; x = (x-127.5)/128; y = (y-127.5)/128; r = np.hypot(x, y); th = (np.arctan2(y, x)/TAU+.5); S = np.zeros((512, 1024, 4), 'uint8')
    for i in range(4):
        n = fbm(rs('hd'), th*28, r*9, 28, 16); m = fbm(rs('hd2'), th*70, r*6, 70, 16); q = .9-r; w = .3-.045*i; body = np.where(q > 0, np.clip(1-q/w, 0, 1)**1.5*(.45+.9*n), np.clip(1+q/.035, 0, 1)*.8); body = np.where(n+m*.4+np.clip(1-q/.1, 0, 1)*.35 > .3+i*.13, body, 0)
        S[0:M, i*M:i*M+M] = white(np.clip(body, 0, 1)*(1-ss(.96, 1, r)), (50, 95, 150, 200, 240)); core = np.clip(1-abs(q-.012)/(.03-.005*i), 0, 1)*(m > .16+i*.1); S[M:, i*M:i*M+M] = white(core)
    return Image.fromarray(S, 'RGBA')
def spiral():
    """The great vortex: one fine 256 px galaxy that is spun by the particle itself."""
    M = 256; y, x = np.mgrid[0:M, 0:M]; x = (x-127.5)/128; y = (y-127.5)/128; r = np.hypot(x, y); th = np.arctan2(y, x)/TAU+.5; w = .5+.5*np.cos(4*(th*TAU+3.4*np.log(r+.12))); n = fbm(rs('sp'), (th+.55*np.log(r+.12))*24, r*10, 24, 16); L = np.where(n+w*.35 > .52, np.clip(w**1.6*(.25+1.2*n), 0, 1), 0)*ss(.03, .2, r)*(1-ss(.55, 1, r)); e = np.clip(1-abs(r-.94)/.02, 0, 1)*(fbm(rs('sp2'), th*40, r*4, 40, 8) > .5)
    return Image.fromarray(white(np.maximum(L, e*.7), (45, 95, 150, 205, 245)), 'RGBA')
def build(save):
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor() as ex:
        for a, im in zip(AUTH, ex.map(sheet, AUTH)): save(im, f'{RP}/textures/gs/particle/vfx_{a}.png')
    save(shared(), f'{RP}/textures/gs/particle/vfx.png'); save(rings(), f'{RP}/textures/gs/particle/vfx_ring.png'); save(spiral(), f'{RP}/textures/gs/particle/vfx_spiral.png')
if __name__ == '__main__':
    import sys, time; t = time.time(); A = sys.argv[2:] or list(AUTH); W = Image.new('RGB', (512*min(4, len(A)), 576*((len(A)-1)//4+1)), '#20242e')
    for i, a in enumerate(A): im = shared() if a == 'shared' else sheet(a); W.paste(im, (i % 4*512, i//4*576), im)
    W.save(sys.argv[1]); print(time.time()-t)
