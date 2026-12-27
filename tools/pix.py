"""Pixel-art engine: hue-shifted palettes, clustered shading, decals and painted sprites.
Rules (from Minecraft's own mobs + the Blockbench style guide): 1 texture pixel = 1 model unit, ~5 shades per material,
no per-pixel noise, ragged tone bands, alpha-cut planes for organic shapes, one bright focal point per model."""
import colorsys, math, zlib
import numpy as np
def hx(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
_P = {}
def pal(c):
    """7 tones, 0 darkest .. 3 base .. 6 lightest. Shadows turn cool + saturated, lights turn warm + pale."""
    if c in _P: return _P[c]
    h, s, v = colorsys.rgb_to_hsv(*[q/255 for q in hx(c)]); out = []
    def toward(h, t, a): d = ((t-h+.5) % 1)-.5; return (h+max(-a, min(a, d))) % 1
    for k in range(-3, 4):
        if k < 0: hh, ss, vv = toward(h, .70, .022*-k), min(1, s*(1+.10*-k)+(.05*-k if s > .04 else .03*-k)), v*(.76**-k)
        else: hh, ss, vv = toward(h, .14, .016*k), s*(.84**k), min(1, v+(1-v)*(.26*k)+.03*k)
        out.append([q*255 for q in colorsys.hsv_to_rgb(hh, ss, vv)])
    _P[c] = np.array(out); return _P[c]
def R(*k): return np.random.default_rng(zlib.crc32(repr(k).encode()))
FACE = {'up': 4, 'north': 3, 'south': 3, 'east': 3, 'west': 3, 'down': 1}
def img(t, c, a=255): o = np.zeros((*t.shape, 4)); o[..., :3] = pal(c)[np.clip(t, 0, 6)]; o[..., 3] = a; o[t < 0] = 0; return o
def ragged(w, r, amp=1): return np.repeat(r.integers(-amp, amp+1, (w+1)//2+1), 2)[:w]
def bands(face, w, h, r, top=.22, bot=.7):
    """base shade map: lit upper band, shadowed lower band, both with hand-made ragged borders"""
    t = np.full((h, w), FACE[face]); y = np.arange(h)[:, None]
    if face not in ('up', 'down') and h > 3: t += (y < h*top+ragged(w, r)).astype(int); t -= (y >= h*bot+ragged(w, r)).astype(int)
    if h > 9 and face not in ('up', 'down'): t -= (y >= h*.9+ragged(w, r)).astype(int)
    return t
def clusters(t, r, n=None, d=1):
    h, w = t.shape; n = max(1, h*w//22) if n is None else n
    for _ in range(n):
        x, y = r.integers(0, max(1, w-1)), r.integers(0, h); s = r.choice([-d, d]); L = r.integers(1, 3); t[y, x:x+L+1] += s
    return t
SOLID = lambda f: f not in ('up', 'down')
# ---- materials: fn(face, w, h, rng, *args) -> RGBA
def skin(f, w, h, r, c): t = np.full((h, w), FACE[f]); t[int(h*.75):] -= 1; return img(t, c)
def cloth(f, w, h, r, c, trim=None, hem=2, folds=True):
    t = bands(f, w, h, r, .12, .62)
    if SOLID(f) and folds and h > 5:
        x = int(r.integers(1, 3))
        while x < w: y0 = int(h*r.uniform(.15, .5)); t[y0:, x] -= 1; (x+1 < w) and t.__setitem__((slice(y0+1, h-1), x+1), t[y0+1:h-1, x+1]+1); x += int(r.integers(3, 5))
    o = img(t, c)
    if trim and SOLID(f) and h > 4: e = np.full((hem, w), 3); e[0] = 4; e[-1] = 2; e[0, ::3] = 5; o[h-hem:h] = img(e, trim); (h > hem+2) and o.__setitem__((h-hem-1, slice(None)), img(np.zeros((1, w), int)+1, c)[0])
    return o
def plate(f, w, h, r, c, trim=None, rim='b'):
    t = np.full((h, w), FACE[f])
    if SOLID(f):
        t[int(h*.55):] -= 1; t[0] += 1; t[:, 0] += 1; t[-1] -= 1; t[:, -1] -= 1
        if w > 4 and h > 4:  # one crisp diagonal glint
            x = int(w*.22)
            for i in range(min(h-2, max(2, h//2))):
                if 0 < x+(h//4-i//1)//2 < w-1: t[1+i, max(1, x+1-i//3)] += 2
    else: t[0] += 1; t[:, 0] += 1
    o = img(t, c)
    if trim and SOLID(f) and h > 2:
        b = np.full((1, w), 3); b[0, ::2] = 4; b[0, 0] = 5
        if 'b' in rim: o[-1:] = img(b, trim)
        if 't' in rim: o[:1] = img(b+1, trim)
    elif trim and f == 'up' and w > 3 and h > 3: g = img(np.full((h, w), 3), trim); o[0], o[-1], o[:, 0], o[:, -1] = g[0]*[1.1, 1.1, 1.1, 1], g[0]*[.8, .8, .8, 1], g[:, 0], g[:, 0]*[.85, .85, .85, 1]
    return o.clip(0, 255)
def gold(f, w, h, r, c): t = np.full((h, w), FACE[f]); t[0] += 1; t[-1] -= 1; t[:, ::4] += 1; t[-1, ::3] -= 1; return img(t, c)
def glow(f, w, h, r, c, a=30):
    y, x = np.mgrid[0:h, 0:w]; q = np.maximum(abs(x-(w-1)/2)/max(.5, w/2), abs(y-(h-1)/2)/max(.5, h/2)); return img(np.where(q > .72, 3, np.where(q > .35, 5, 6)), c, a)
def hair(f, w, h, r, c):
    t = np.full((h, w), FACE[f]); st = r.integers(-1, 2, w); t += st if SOLID(f) else 0
    if SOLID(f): t[min(h-1, 1)] += 1; t[h*2//3:] -= 1
    else: t[:, ::3] += 1
    return img(t, c)
def bangs(f, w, h, r, c, style='short'):
    """hat-layer hair: cut-out fringe on the front, longer at sides and back"""
    o = hair(f, w, h, r, c)
    if f == 'down': return o*0
    if f == 'north':
        L = {'short': [5, 4, 3, 2, 3, 2, 3, 4, 5], 'long': [9, 6, 3, 2, 2, 3, 3, 6, 9], 'swept': [6, 5, 4, 3, 3, 2, 2, 2, 4], 'wild': [7, 3, 5, 2, 4, 2, 5, 3, 7]}[style]
        for x in range(w): o[min(h, L[min(8, int(x*9/w))]*h//9+0):, x] = 0
    elif style in ('short', 'swept'):
        for x in range(w): o[h-2-int(r.integers(0, 2)):, x] = 0
    return o
def stone(f, w, h, r, c, crack=None, moss=None):
    t = bands(f, w, h, r, .2, .72); n = max(1, w*h//40)
    for _ in range(n):  # chiselled blotches with a lit top edge and a shadowed bottom edge
        a, b = int(r.integers(2, 5)), int(r.integers(2, 4)); x, y = int(r.integers(0, max(1, w-a+1))), int(r.integers(0, max(1, h-b+1))); t[y, x:x+a] += 1; t[min(h-1, y+b-1), x:x+a] -= 1
    o = img(t, c)
    if crack and w > 5 and h > 5 and SOLID(f):
        x, y = int(w*r.uniform(.25, .7)), 0
        while y < h-1:
            o[y, x] = [*pal(crack)[5 if y % 3 else 6], 40]; (r.random() < .45 and 0 < x < w-1) and None; s = int(r.integers(-1, 2)); x = max(0, min(w-1, x+s)); y += 1 if r.random() < .8 else 0
            o[y, x] = [*pal(crack)[4], 60]
            if y > h*.8: break
    if moss and f == 'up': o = img(clusters(np.full((h, w), 3), r), moss)
    elif moss and SOLID(f):
        d = 1+ragged(w, r, 1)+int(h*.08)
        for x in range(w): o[:max(0, d[x]), x] = img(np.full((max(0, d[x]), 1), 3), moss)[:, 0]
    return o
def marble(f, w, h, r, c, trim=None):
    t = bands(f, w, h, r, .12, .85)
    if SOLID(f) and w > 5 and h > 5:
        x = int(r.integers(1, w-2))
        for y in range(1, h-1): t[y, x] -= 1; x = max(0, min(w-1, x+int(r.choice([0, 0, 1, -1]))))
    o = img(t, c)
    if trim and SOLID(f) and h > 4: o[0] = img(np.array([[4, 5]*w])[:, :w], trim)[0]; o[1] = img(np.array([[2]*w]), trim)[0]
    return o
def tiles(f, w, h, r, c, trim):
    """polished floor: square slabs in two tones with fine joints and a gold edge"""
    t = np.full((h, w), FACE[f])
    if SOLID(f): return img(t, c)
    y, x = np.mgrid[:h, :w]; n = 7; k = (x//n+y//n) % 2; t = t-1+k; t += (r.integers(0, 4, (h//n+1, w//n+1)) == 0)[y//n, x//n].astype(int); t[(x % n == 0) | (y % n == 0)] = 1; t[((x % n == 1) & (y % n > 0)) | ((y % n == 1) & (x % n > 0))] += 1; o = img(t, c)
    if h > 20: e = (x < 2) | (y < 2) | (x >= w-2) | (y >= h-2); o[e] = img(np.full((h, w), 4), trim)[e]
    return o
def bark(f, w, h, r, c): t = np.full((h, w), FACE[f])+(np.repeat(r.integers(-1, 2, w)[None], h, 0) if SOLID(f) else 0); return img(clusters(t, r, h*w//14), c)
def leaves(f, w, h, r, c):
    t = np.full((h, w), FACE[f])
    for _ in range(w*h//7): x, y = r.integers(0, w), r.integers(0, h); t[y, x] += r.choice([-1, 1, 1]); (x+1 < w and y+1 < h) and t.__setitem__((y+1, x+1), t[y+1, x+1]-1)
    o = img(t, c); return o
def crystal(f, w, h, r, c, a=90):
    y, x = np.mgrid[0:h, 0:w]; q = (x*2+y) % max(6, w*2); t = np.where(q < w*.6, 5, np.where(q < w*1.2, 4, 2)); t[0] = 6; t[:, 0] = np.maximum(t[:, 0], 5); t[:, -1] = 2; return img(t, c, a)
def bone(f, w, h, r, c): t = bands(f, w, h, r, .25, .7); return img(clusters(t, r, w*h//30), c)
def void(f, w, h, r, c, acc, fade=.0, stars=True):
    """near-black body whose extremities bleed into the accent colour, Warden-style"""
    t = np.full((h, w), 2 if f != 'down' else 1); (f == 'up') and t.__iadd__(1); o = img(clusters(t, r, w*h//20), c)
    if fade and SOLID(f):
        for x in range(w):
            n = int(h*abs(fade)+r.integers(-1, 2))
            for i in range(max(0, n)): y = (h-1-i) if fade > 0 else i; k = 1-i/max(1, n); o[y, x, :3] = pal(acc)[min(4, int(k*4.2))]; k > .7 and o.__setitem__((y, x, 3), 120)
    if stars and w*h > 40:
        for _ in range(w*h//45): o[r.integers(0, h), r.integers(0, w)] = [*pal(acc)[5], 25]
    return o
def flame(f, w, h, r, c, acc):
    o = np.zeros((h, w, 4)); d = [int(h*(.15+.3*abs(math.sin(x*1.7+w)))) for x in range(w)]
    for x in range(w):
        for y in range(d[x] if SOLID(f) else 0, h): k = (y-d[x])/max(1, h-d[x]); o[y, x] = [*(pal(acc)[3] if k < .25 else pal(c)[3] if k < .55 else pal(c)[5] if k < .8 else pal(c)[6]), 25]
    return o
def fur(f, w, h, r, c, c2=None):
    t = np.full((h, w), FACE[f])
    for _ in range(w*h//6): x, y = r.integers(0, w), r.integers(0, h); L = r.integers(1, 3); t[y:y+L, x] += r.choice([-1, 1])
    o = img(t, c)
    if c2 and f == 'down': o = img(np.full((h, w), 2), c2)
    return o
def scales(f, w, h, r, c, acc=None):
    y, x = np.mgrid[0:h, 0:w]; t = bands(f, w, h, r, .18, .72); s = ((x+(y//3) % 2*2) % 4 == 0) | (y % 3 == 2); t = t-s.astype(int); t[(y % 3 == 0) & ((x+(y//3) % 2*2) % 4 == 2)] += 1; o = img(t, c)
    if acc and w > 5 and h > 5:
        for _ in range(w*h//70): o[r.integers(0, h), r.integers(0, w)] = [*pal(acc)[4], 60]
    return o
def rune(f, w, h, r, c, acc, base='stone'):
    o = globals()[base](f, w, h, r, c)
    if SOLID(f) and w > 4 and h > 6:
        cx = w//2; G = ['.#.', '##.', '.#.', '.##', '.#.', '#.#', '.#.']; y0 = max(1, h//2-4)
        for i, row in enumerate(G):
            for j, ch in enumerate(row):
                if ch == '#' and y0+i < h-1: o[y0+i, cx-1+j] = [*pal(acc)[5 if j == 1 else 4], 30]
    return o
def sky(f, w, h, r, c, neb, n=70):
    y, x = np.mgrid[0:h, 0:w]; q = np.sin(x*.11+np.sin(y*.09)*2.2)+np.sin(y*.1+1.3+np.sin(x*.05)); o = np.zeros((h, w, 4)); b, m = pal(c), pal(neb); o[..., :3] = b[2]; o[q > .35, :3] = b[3]; o[q > .9, :3] = m[1]; o[q > 1.3, :3] = m[2]; o[q > 1.65, :3] = m[3]; o[..., 3] = 12
    for _ in range(w*h//n):
        a, d = int(r.integers(1, max(2, w-1))), int(r.integers(1, max(2, h-1))); o[d, a, :3] = 255
        if r.random() < .16 and 1 < a < w-2 and 1 < d < h-2:
            for i, j in ((0, 1), (1, 0), (0, -1), (-1, 0)): o[d+i, a+j, :3] = (150, 170, 240)
    return o
def spr(f, w, h, r, name, *a):
    """place a painted sprite on a flat plane (front normal, back mirrored)"""
    if f not in ('north', 'south'): return np.zeros((h, w, 4))
    s = SPR[name](*a); s = s if f in ('north', 'west') else s[:, ::-1]; assert s.shape[:2] == (h, w), (name, s.shape, w, h); return s if f in ('north', 'south') else np.zeros((h, w, 4))
def wrap(f, w, h, r, base, dec):
    """base material with a decal on the front: dec=(kind, args...)"""
    o = globals()[base[0]](f, w, h, r, *base[1:])
    if f == 'north': DEC[dec[0]](o, w, h, r, *dec[1:])
    return o
# ---- decals -------------------------------------------------------------------------------------
def stamp(o, rows, cmap, x0=0, y0=0):
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in cmap and 0 <= y+y0 < o.shape[0] and 0 <= x+x0 < o.shape[1]: v = cmap[ch]; o[y+y0, x+x0] = [*pal(v[0])[v[1]], v[2] if len(v) > 2 else 255]
FACES = {
 'stern':  ['hhhhhhhh', 'hhshhshh', 'hsSSSSsh', 'sbbssbbs', 'sWEddEWs', 'ssSddSss', 'sddmmdds', 'dsddddsd'], 'calm': ['hhhhhhhh', 'hsshhssh', 'hsSSSSsh', 'sbbssbbs', 'sWEssEWs', 'spssssps', 'sssmmsss', 'dssssssd'],
 'beard':  ['hhhhhhhh', 'hhshhshh', 'hsSSSSsh', 'HHHssHHH', 'sWEddEWs', 'hHSddSHh', 'hHHmmHHh', 'hHHHHHHh'], 'glow': ['hhhhhhhh', 'hsshhssh', 'dsSSSSsd', 'dbbssbbd', 'sEFssFEs', 'ssSssSss', 'dssmmssd', 'ddssssdd'],
 'blind':  ['hhhhhhhh', 'hsshhssh', 'dsSSSSsd', 'TTtTTtTT', 'tTTttTTt', 'ssSssSss', 'dssmmssd', 'ddssssdd'], 'visor': ['bbbbbbbb', 'bnnnnnnb', 'bnnnnnnb', 'bbbbbbbb', 'bEFbbFEb', 'bbbnnbbb', 'bnbbbbnb', 'bbnbbnbb'],
 'skull':  ['SSSSSSSS', 'sSSSSSSs', 'sssSSsss', 'skkssKks', 'skEssEks', 'sssddsss', 'dsksksks', 'ddkskskd'], 'hollow': ['nnnnnnnn', 'nnnnnnnn', 'nbbnnbbn', 'bkkbbkkb', 'bkEbbEkb', 'nbbnnbbn', 'nnkkkknn', 'bnkkkknb'],
 'mask':   ['WWWWWWWW', 'WWWkWWWW', 'WWWWkWWW', 'WkkWWkkW', 'WWWWWWWW', 'wWWkWWWw', 'wWWWkWWw', 'wwWkWWww'], 'rockface': ['nnnnnnnn', 'nbbnnbbn', 'bEFbbFEb', 'nbbnnbbn', 'nnnbbnnn', 'nbkkkkbn', 'nbbbbbbn', 'bnnnnnnb'],
 'closed': ['hhhhhhhh', 'hsshhssh', 'dsSSSSsd', 'sssssssS', 'sbbssbbs', 'spssssps', 'sssmmsss', 'dssssssd'], 'war': ['hhhhhhhh', 'hsshhssh', 'tsSSSSst', 'bbbssbbb', 'sWEddEWs', 'tsSddSst', 'hddmmddh', 'hHHHHHHh']}
def d_face(o, w, h, r, kind, sk, hr, eye, trim='#ffffff'):
    m = {'s': (sk, 3), 'S': (sk, 4), 'd': (sk, 2), 'p': (sk, 2), 'm': (sk, 1), 'h': (hr, 3), 'H': (hr, 2), 'b': (hr, 1) if kind not in ('hollow', 'visor', 'rockface') else (sk, 2), 'n': (sk, 3), 'W': ('#f4f0f8', 4), 'w': ('#c8c0d8', 3), 'E': (eye, 3, 60), 'F': (eye, 5, 20), 'T': (trim, 3), 't': (trim, 2), 'k': ('#120a18', 1), 'K': ('#120a18', 1)}
    ox, oy = (w-8)//2, h-8; stamp(o, FACES[kind], m, ox, oy)
EMB = {'thunder': ['...##..', '..##...', '.#####.', '...##..', '..##...', '.##....', '.#.....'], 'fire': ['...#...', '..##...', '.###.#.', '.#####.', '##+++##', '##+++##', '.##+##.'], 'water': ['...#...', '..###..', '..###..', '.#+###.', '.+#####', '.######', '..####.'], 'nature': ['.....##', '..####.', '.##+##.', '.#+###.', '.+###..', '.+#....', '+......'], 'light': ['#..#..#', '.#.#.#.', '..###..', '###+###', '..###..', '.#.#.#.', '#..#..#'], 'darkness': ['..###..', '.##....', '##.....', '##....+', '##.....', '.##..#.', '..###..'], 'war': ['#.....#', '.#...#.', '..#.#..', '...#...', '..#.#..', '++...++', '.+...+.'], 'earth': ['...#...', '..###..', '.##+##.', '.#+++#.', '##+++##', '#######', '.#####.'],
 'death': ['.#####.', '#######', '#..#..#', '#..#..#', '###.###', '.#####.', '.#.#.#.'], 'soul': ['..###..', '.#####.', '.#.#.#.', '.#####.', '.#####.', '.#.#.#.', '#..#..#'], 'space': ['...#...', '#..#..#', '..#+#..', '##+++##', '..#+#..', '#..#..#', '...#...'], 'creation': ['...#...', '..#.#..', '.#.+.#.', '#.+++.#', '.#.+.#.', '..#.#..', '...#...'], 'destruction': ['#..#..#', '.#.#..#', '..###+.', '.##+###', '.+###..', '#..#.#.', '#..#..#'], 'fate': ['..###..', '.#...#.', '#..+..#', '#.+++.#', '#..+..#', '.#...#.', '..###..'], 'time': ['#######', '.#...#.', '..#+#..', '...+...', '..#.#..', '.#+++#.', '#######'], 'void': ['..###..', '.#...#.', '#.....#', '#..+..#', '#.....#', '.#...#.', '..###..']}
def d_emblem(o, w, h, r, e, c, y0=None): stamp(o, EMB[e], {'#': (c, 4, 40), '+': (c, 6, 15)}, (w-7)//2+(w % 2 == 0)*0, 2 if y0 is None else y0)
def d_robe(o, w, h, r, trim, acc, e, sk):
    c = w//2
    for y in range(4): o[y, c-1-(3-y)//2:c+1+(3-y)//2] = [*pal(sk)[3 if y else 2], 255]  # open V collar
    for y in range(5):
        for x in (c-2-(3-y)//2 if y < 4 else c-1, c+1+(3-y)//2 if y < 4 else c): 0 <= x < w and o.__setitem__((y, x), [*pal(trim)[4 if y < 3 else 3], 255])
    for y in range(5, h): o[y, c-1] = [*pal(trim)[4], 255]; o[y, c] = [*pal(trim)[2], 255]
    if h > 9: o[h-3] = img(np.array([[3, 4]*w])[:, :w], trim)[0]; o[h-2] = img(np.array([[1, 2]*w])[:, :w], trim)[0]; o[h-3:h-1, c-1:c+1] = [*pal(acc)[5], 25]
def d_plate(o, w, h, r, c, trim, acc):
    m = w//2; t = np.full((h, w), 3)
    t[0:2] = 4; t[5] = 1; t[1:5, m-1] = 2; t[1, 1:m-1] = 5; t[1, m+1:w-1] = 5; t[4, 1:m-1] = 2; t[4, m+1:w-1] = 2
    for y in (7, 9): (y < h) and t.__setitem__((y, slice(1, w-1)), 2)
    t[6:, m-1:m+1] -= 1; t[:, 0] = 2; t[:, -1] = 1; o[:] = img(t, c); o[0] = img(np.array([[4, 5]*w])[:, :w], trim)[0]
    for i, (x, y) in enumerate(((m-2, 1), (m+1, 1), (m-2, 2), (m+1, 2), (m-1, 3), (m, 3))): o[y, x] = [*pal(trim)[4], 255]
    o[1:3, m-1:m+1] = [*pal(acc)[5], 20]; o[1, m-1] = [*pal(acc)[6], 10]
    if h > 9: o[h-2] = img(np.array([[3, 4]*w])[:, :w], trim)[0]; o[h-1] = img(np.array([[1, 2]*w])[:, :w], trim)[0]
def d_ribs(o, w, h, r, c, acc):
    m = w//2
    for i, y in enumerate(range(1, h-2, 3)):
        L = max(1, m-1-i//2); o[y, m-1:m+1] = [*pal(c)[5], 255]; o[y+1, m-1:m+1] = [*pal(c)[3], 255]
        for k in range(1, L+1):
            for s in (m-1-k, m+k): 0 <= s < w and o.__setitem__((y+(k == L), s), [*pal(c)[4 if k < L else 2], 255])
    o[2:5, m-1:m+1] = [*pal(acc)[5], 15]
def d_core(o, w, h, r, c, rad=3):
    y, x = np.mgrid[0:h, 0:w]; q = abs(x-(w-1)/2)+abs(y-(h-1)/2)
    for lim, t, a in ((rad+1.5, 1, 255), (rad+.5, 4, 30), (rad-1, 5, 15), (rad-2.2, 6, 5)): o[q <= lim] = [*pal(c)[t], a]
def d_multi(o, w, h, r, *ds): [DEC[d[0]](o, w, h, r, *d[1:]) for d in ds]
DEC = dict(face=d_face, emblem=d_emblem, robe=d_robe, plate=d_plate, ribs=d_ribs, core=d_core, multi=d_multi)
# ---- painted sprites ------------------------------------------------------------------------------
class Cv:
    """indexed canvas with crisp (un-antialiased) polygon fill"""
    def __init__(s, w, h): s.w, s.h, s.o = w, h, np.zeros((h, w, 4)); s.y, s.x = np.mgrid[0:h, 0:w]+.5
    def poly(s, p, c, t, a=255, only=None):
        m = np.zeros((s.h, s.w), bool); n = len(p)
        for i in range(n):
            (x0, y0), (x1, y1) = p[i], p[(i+1) % n]
            if y0 != y1: k = ((y0 > s.y) != (y1 > s.y)) & (s.x < (x1-x0)*(s.y-y0)/(y1-y0)+x0); m ^= k
        if only is not None: m &= only
        s.o[m] = [*pal(c)[max(0, min(6, t))], a]; return m
    def px(s, x, y, c, t, a=255):
        x, y = int(x), int(y)
        if 0 <= x < s.w and 0 <= y < s.h: s.o[y, x] = [*pal(c)[max(0, min(6, t))], a]
    def line(s, p, c, t, a=255, wd=1):
        for (x0, y0), (x1, y1) in zip(p, p[1:]):
            n = int(max(abs(x1-x0), abs(y1-y0))*1.5)+1
            for i in range(n+1):
                for k in range(wd): (s.px(x0+(x1-x0)*i/n+k, y0+(y1-y0)*i/n, c, t, a) if abs(y1-y0) >= abs(x1-x0) else s.px(x0+(x1-x0)*i/n, y0+(y1-y0)*i/n+k, c, t, a))
    def blade(s, x, y, ang, L, W, c, tip='round', a=255, tones=(3, 5, 1), bend=0, shaft=None, grad=None):
        """one feather/blade/leaf: body, lit leading edge, dark trailing edge"""
        q = math.radians(ang); dx, dy = math.sin(q), -math.cos(q); nx, ny = -dy, dx; B = lambda u, v: (x+dx*u*L+nx*(v*W/2+bend*u*u*L), y+dy*u*L+ny*(v*W/2+bend*u*u*L))
        prof = {'round': [(0, .5), (.25, .95), (.7, 1), (.9, .8), (1, .25)], 'point': [(0, .4), (.3, 1), (.65, .8), (1, 0)], 'sword': [(0, .8), (.1, 1), (.82, 1), (1, 0)], 'taper': [(0, 1), (.5, .7), (1, .05)], 'leaf': [(0, .1), (.3, .9), (.55, 1), (.8, .6), (1, 0)]}[tip]
        L_ = [B(u, -v) for u, v in prof]; R_ = [B(u, v) for u, v in prof]; m = s.poly(L_+R_[::-1], c, tones[0], a)
        s.poly(L_+[B(u, -v+min(.9, 2.1/W)) for u, v in prof][::-1], c, tones[1], a, m); s.poly([B(u, v-min(.9, 2.1/W)) for u, v in prof]+R_[::-1], c, tones[2], a, m)
        if grad:
            for i, (u0, gc, gt) in enumerate(grad):
                pu = [(u, v) for u, v in prof if u >= u0]; s.poly([B(u0, -1.2), *[B(1.05, -1.2)], B(1.05, 1.2), B(u0+(.06 if i % 2 else -.05), 1.2)], gc, gt, a, m)
        if shaft: s.line([B(.05, 0), B(.9, 0)], *shaft)
        return m
def lerp(a, b, t): return a+(b-a)*t
WW, WH = 38, 44  # wing sprite; shoulder joint sits on the left edge at (1, 20)
def wing(st, p, s, d):
    v = Cv(WW, WH); J = (1, 20); el = (15, 8)  # elbow
    arc = [lerp(0, 1, i/12) for i in range(13)]; bone_pts = [(1, 20), (7, 12), (15, 7), (24, 5), (31, 8)]
    along = lambda t: next(((x0+(x1-x0)*(t*4-i), y0+(y1-y0)*(t*4-i)) for i, ((x0, y0), (x1, y1)) in enumerate(zip(bone_pts, bone_pts[1:])) if t*4 <= i+1), bone_pts[-1])
    if st in ('feather', 'spirit'):
        w1 = '#f3efe6' if st == 'feather' else p; al = 255 if st == 'feather' else 70; tip = s if st == 'feather' else d
        for i in range(11): t = 1-i/10; x, y = along(t*.98+.0); v.blade(x, y, lerp(180, 146, t), lerp(16, 33, t), 5.2, w1, 'round', al, (3, 4, 1), .06, None, [(.8, tip, 3)])
        for i in range(9): t = 1-i/8; x, y = along(t*.9); v.blade(x, y, lerp(176, 142, t), lerp(10, 19, t), 4.8, w1, 'round', al, (4, 5, 2), .05)
        for i in range(8): t = 1-i/7; x, y = along(t*.88); v.blade(x, y, lerp(168, 138, t), lerp(5, 9, t), 4.2, w1, 'round', al, (5, 6, 3))
        v.line(bone_pts, s, 4, al, 2); v.line([(x, y+1) for x, y in bone_pts], s, 2, al)
    elif st == 'flame':
        for i in range(10): t = 1-i/9; x, y = along(t); v.blade(x, y+2, lerp(182, 138, t), lerp(14, 29, 1-abs(t-.8)), 7, s, 'point', 25, (3, 4, 2), .10*(1 if i % 2 else -.6), None, [(.75, d, 4)])
        for i in range(9): t = 1-i/8; x, y = along(t*.95); v.blade(x, y+1, lerp(176, 134, t), lerp(9, 19, 1-abs(t-.7)), 5.5, p, 'point', 20, (3, 5, 2), .08*(1 if i % 2 else -1))
        for i in range(8): t = 1-i/7; x, y = along(t*.9); v.blade(x, y, lerp(170, 130, t), lerp(4, 9, t), 4, '#fff2c0', 'point', 10, (4, 5, 3))
        for x, y in ((35, 2), (30, 1), (36, 20), (20, 41), (9, 40), (33, 30)): v.px(x, y, p, 5, 10); v.px(x, y+1, s, 3, 20)
    elif st == 'bolt':
        def zig(pts, w): v.line(pts, s, 3, 20, w+2); v.line([(x+1, y) for x, y in pts], p, 5, 10, max(1, w))
        zig([(1, 20), (8, 11), (12, 14), (20, 4), (24, 7), (35, 0)], 2); zig([(2, 21), (11, 18), (14, 21), (24, 14), (27, 17), (36, 11)], 2); zig([(2, 22), (9, 24), (12, 27), (22, 23), (25, 27), (35, 23)], 1); zig([(2, 23), (7, 29), (11, 31), (17, 33), (20, 37), (29, 38)], 1)
        for a in ([(12, 14), (15, 17)], [(24, 7), (27, 11), (26, 14)], [(14, 21), (13, 25)], [(27, 17), (31, 20)], [(12, 27), (12, 32)], [(24, 14), (23, 10)]): v.line(a, p, 5, 10)
    elif st == 'ribbon':
        for k, (a0, L, ph) in enumerate(((-18, 34, 0), (6, 35, 1.4), (32, 33, 2.6), (60, 26, 4))):
            pts = []; q = math.radians(a0)
            for i in range(25): u = i/24*L; w_ = math.sin(u*.27+ph)*2.6*(u/L)**.6; pts.append((2+math.cos(q)*u-math.sin(q)*w_, 20+math.sin(q)*u+math.cos(q)*w_))
            for i, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])): W = max(1, 5-i//6); [v.line([(x0, y0+j-W/2), (x1, y1+j-W/2)], [s, p][k % 2], (5 if j == 0 else 1 if j == W-1 else 3)+(1 if i > 17 and j else 0), 170 if j else 60) for j in range(W)]
            v.px(*pts[-1], '#ffffff', 4, 20); v.px(pts[-1][0]+1, pts[-1][1]-2, p, 6, 30)
    elif st == 'leaf':
        v.line([(1, 20), (8, 13), (17, 9), (27, 8), (35, 11)], '#6a4a2a', 3, 255, 2); v.line([(5, 18), (13, 20), (22, 22), (30, 27)], '#6a4a2a', 2, 255, 1); v.line([(3, 21), (9, 28), (14, 35)], '#6a4a2a', 2)
        LV = [(35, 11, 120, 9), (31, 9, 70, 8), (30, 9, 160, 12), (25, 8, 30, 8), (24, 8, 170, 12), (19, 9, 10, 8), (18, 9, 165, 11), (12, 11, -10, 8), (11, 12, 160, 10), (30, 27, 110, 8), (26, 25, 60, 7), (25, 24, 170, 9), (18, 21, 175, 10), (13, 20, 40, 5), (14, 35, 150, 7), (10, 29, 100, 8), (9, 28, 200, 9), (5, 24, 170, 8)]
        for i, (x, y, a, L) in enumerate(LV): v.blade(x, y, a, L, 6, [p, s, s][i % 3], 'leaf', 255, (3, 5, 1), 0, ([p, s, s][i % 3], 1))
        for x, y in ((27, 5), (16, 6), (33, 16), (22, 27), (8, 32)): [v.px(x+a, y+b, '#ff9ad0', 5 if a+b else 3) for a, b in ((0, 0), (1, 0), (0, 1), (1, 1), (-1, 0), (0, -1))]; v.px(x, y, '#ffe07a', 4)
    elif st in ('tatter', 'void'):
        b = d if st == 'void' else s; F = [(36, 3), (37, 17), (31, 30), (20, 39), (8, 36)]; J2 = (15, 6); m = np.zeros((WH, WW), bool)
        for i, (x, y) in enumerate(F):
            x2, y2 = F[i+1] if i < 4 else (2, 24); cx, cy = (x+x2)/2+(J2[0]-(x+x2)/2)*.34, (y+y2)/2+(J2[1]-(y+y2)/2)*.34; m |= v.poly([J2, (x, y), ((x+cx)/2+1, (y+cy)/2), (cx, cy), ((x2+cx)/2, (y2+cy)/2), (x2, y2), (2, 20)], b, 2 if i % 2 else 3)
        e = np.hypot(v.x-15, v.y-8); 
        if st == 'void':
            v.o[m & (e > 19)] = [*pal(p)[1], 180]; v.o[m & (e > 24)] = [*pal(p)[2], 90]; v.o[m & (e > 27.5)] = [*pal(p)[4], 25]; r = R('vw'); ys, xs = np.where(m & (e < 19))
            for i in r.choice(len(ys), 16, False): v.o[ys[i], xs[i]] = [*pal('#e8d8ff')[4], 10]
        else:
            v.o[m & (e > 20)] = [*pal(b)[1], 255]
            for x, y, q in ((28, 17, 2), (22, 29, 2), (12, 30, 1.4), (31, 10, 1.3)): v.o[np.hypot(v.x-x, v.y-y) < q] = 0
        for x, y in F: v.line([J2, (x, y)], p if st == 'void' else '#5a4470', 4 if st == 'void' else 3, 60 if st == 'void' else 255); v.px(x, y, p, 5, 30)
        v.line([(1, 20), (8, 11), J2], p if st == 'void' else '#7a5c98', 4, 90 if st == 'void' else 255, 2); v.line([J2, (17, 1)], p, 5, 40)
    elif st == 'blades':
        for i in range(7): t = 1-i/6; a = lerp(150, 28, t); x, y = 6+math.sin(math.radians(a))*4, 21-math.cos(math.radians(a))*4; L = [20, 25, 29, 31, 30, 27, 22][i]; v.blade(x, y, a, L, 4.6, '#c8ccd4', 'sword', 255, (3, 5, 1), 0, ('#8a909c', 3)); v.blade(x-math.sin(math.radians(a))*3, y+math.cos(math.radians(a))*3, a, 4, 3, '#4a1a14', 'sword'); q = math.radians(a); v.line([(x-math.cos(q)*3, y-math.sin(q)*3), (x+math.cos(q)*3, y+math.sin(q)*3)], '#e0a83a', 4); v.px(x, y, s, 4, 40)
    elif st == 'bone':
        J2 = (13, 5); F = [(36, 6), (35, 20), (27, 32), (16, 38)]
        for i, (x, y) in enumerate(F[:-1]): x2, y2 = F[i+1]; mx, my = (x+x2)/2*.72+J2[0]*.28, (y+y2)/2*.72+J2[1]*.28; m = v.poly([J2, (lerp(J2[0], x, .72), lerp(J2[1], y, .72)), (mx-1, my-3), (mx+1, my+1), (lerp(J2[0], x2, .66), lerp(J2[1], y2, .66))], s, 2, 255); v.o[m & ((v.x+v.y*2) % 7 < 1)] = [*pal(s)[3], 255]; v.o[m & (np.hypot(v.x-J2[0], v.y-J2[1]) > 15)] = [*pal(p)[2], 110]
        def bn(a, b, w=2):
            v.line([a, b], '#e4e6d4', 4, 255, w); v.line([(a[0]+w-1, a[1]+1), (b[0]+w-1, b[1]+1)], '#e4e6d4', 2)
            for x, y in (a, b): [v.px(x+i, y+j, '#e4e6d4', 5 if j < 1 else 3) for i in (-1, 0, 1, 2) for j in (-1, 0, 1)]
        bn((2, 20), (8, 11)); bn((8, 11), J2); [(bn(J2, (lerp(J2[0], x, .5), lerp(J2[1], y, .5)), 1), bn((lerp(J2[0], x, .5), lerp(J2[1], y, .5)), (x, y), 1)) for x, y in F]
    elif st == 'shards':
        for i, (x, y, a, L, W) in enumerate(((8, 13, 25, 13, 6), (15, 17, 55, 17, 7), (17, 24, 88, 17, 6), (13, 29, 120, 14, 6), (7, 31, 155, 11, 5), (22, 7, 40, 9, 4), (29, 20, 75, 7, 4), (24, 34, 118, 8, 4))): c = [s, p][i % 2]; m = v.blade(x, y, a, L, W, c, 'leaf', 60, (3, 5, 1)); q = math.radians(a); v.line([(x, y), (x+math.sin(q)*L*.9, y-math.cos(q)*L*.9)], '#ffffff', 4, 20)
        for x, y in ((33, 5), (36, 28), (18, 41), (3, 40), (28, 13)): v.px(x, y, '#ffffff', 5, 5); v.px(x+1, y, p, 4, 20); v.px(x, y+1, p, 4, 20)
    elif st == 'geo':
        def ring(cx, cy, r, c, t): m = abs(np.hypot(v.x-cx, v.y-cy)-r) < .62; v.o[m] = [*pal(c)[t], 40]
        def dia(cx, cy, r, c, fill=None): q = abs(v.x-cx)+abs(v.y-cy); (fill is not None) and v.o.__setitem__(q < r, [*pal(fill)[4], 30]); v.o[abs(q-r) < .75] = [*pal(c)[4], 60]; v.o[(abs(q-r) < .75) & (v.y > cy)] = [*pal(c)[2], 90]
        G = '#ffd98a'
        for a, b in (((1, 20), (13, 9)), ((1, 20), (16, 21)), ((1, 20), (11, 33)), ((13, 9), (28, 6)), ((16, 21), (31, 20)), ((11, 33), (25, 34)), ((13, 9), (31, 20)), ((11, 33), (31, 20))): v.line([a, b], G, 4, 40)
        ring(13, 9, 5, G, 5); dia(13, 9, 3.6, G, p); dia(28, 6, 5.6, G, s); ring(16, 21, 4, s, 4); dia(16, 21, 2.6, G, p); dia(31, 20, 6.4, G, p); dia(31, 20, 3, s, '#ffffff'); ring(11, 33, 4.4, G, 4); dia(11, 33, 3, G, s); dia(25, 34, 4.6, G, p); [v.px(x, y, '#ffffff', 5, 5) for x, y in ((28, 6), (13, 9), (16, 21), (11, 33), (25, 34), (35, 11), (34, 30), (20, 3), (20, 28))]
    elif st == 'glass':
        O = (3, 21); E_ = [(6, 2), (15, 0), (26, 3), (36, 8), (34, 17), (37, 25), (29, 31), (24, 40), (13, 38), (6, 42)]
        for i, (a, b) in enumerate(zip(E_, E_[1:])):
            if i in (3,): continue
            o = (lerp(O[0], (a[0]+b[0])/2, .16+.05*(i % 3)), lerp(O[1], (a[1]+b[1])/2, .16+.05*(i % 3))); c = [s, p, d, s, '#ff3a5a'][i % 5]; m = v.poly([o, a, b], c, 3, 110); v.poly([o, a, ((a[0]+b[0])/2, (a[1]+b[1])/2)], c, 4, 80, m); v.line([o, a, b, o], '#2a0a12', 1); v.line([(o[0]+1, o[1]), (a[0], a[1]+1)], '#ffd0b0', 5, 30)
        for x, y in ((36, 13), (31, 36), (20, 43), (33, 2)): v.poly([(x, y-2), (x+2, y+1), (x-1, y+2)], p, 4, 40)
    elif st == 'threads':
        r = R('thr'); G = '#ffe6b0'
        for i in range(13):
            a = lerp(-60, 68, i/12); q = math.radians(a); L = [30, 33, 26, 35, 31, 36, 34, 36, 30, 35, 27, 31, 24][i]; pts = [(2+math.cos(q)*L*u, 20+math.sin(q)*L*u+math.sin(u*math.pi)*(-2 if i % 2 else 2)) for u in np.linspace(0, 1, 9)]; v.line(pts, [p, s, G][i % 3], 4, 60); x, y = pts[-1]; [v.px(x+a_, y+b_, [p, G, s][i % 3], 6 if (a_, b_) == (0, 0) else 4, 15) for a_, b_ in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]
        for rr in (12, 21, 29): a = np.degrees(np.arctan2(v.y-20, v.x-2)); m = (abs(np.hypot(v.x-2, v.y-20)-rr) < .6) & (abs(a) < 62); v.o[m] = [*pal(G)[4 if rr != 21 else 5], 50]
    elif st == 'rocks':
        for i, (x, y, w_, h_) in enumerate(((3, 12, 11, 10), (15, 4, 10, 9), (15, 17, 9, 8), (4, 26, 8, 8), (27, 8, 7, 7), (26, 20, 7, 6), (15, 30, 7, 6))): m = v.poly([(x+2, y), (x+w_-1, y+1), (x+w_, y+h_-3), (x+w_-3, y+h_), (x+1, y+h_-1), (x, y+3)], s, 3); v.o[m & (v.y < y+2)] = [*pal(s)[5], 255]; v.o[m & (v.y > y+h_-3)] = [*pal(s)[1], 255]; v.o[m & (v.x > x+w_-2)] = [*pal(s)[2], 255]; v.line([(x+3, y+2), (x+4, y+h_//2), (x+3+w_//3, y+h_-2)], p, 5, 25)
    return v.o
_W = {}
def wing_part(st, p, s, d, x0, x1, flip): k = (st, p, s, d); _W.setdefault(k, wing(*k)); o = _W[k][:, x0:x1]; return o[:, ::-1] if not flip else o
def halo(st, p, s, d):
    n = 26; v = Cv(n, n); c = n/2; q = np.hypot(v.x-c, v.y-c); a = np.degrees(np.arctan2(v.y-c, v.x-c)) % 360; o = v.o
    def ring(r, w, col, t, al=20): o[abs(q-r) < w] = [*pal(col)[t], al]
    def rays(k, r0, r1, col, t, wd, al=15, off=0):
        z = (a+off) % (360/k); z = np.minimum(z, 360/k-z)*math.pi/180*q; o[(q > r0) & (q < r1) & (z < wd*(1-(q-r0)/(r1-r0)*.8))] = [*pal(col)[t], al]
    if st == 'sun': rays(8, 8, 13, s, 4, 1.7); rays(8, 8, 11.3, p, 5, 1.2, off=22.5); ring(8, 1.1, s, 3); ring(8.4, .5, p, 6, 5)
    elif st == 'moon': m = (q < 11) & (np.hypot(v.x-c, v.y-c+4.4) > 9.3); o[m] = [*pal(p)[4], 25]; o[m & (q > 9.8)] = [*pal(p)[5], 10]; o[m & (np.hypot(v.x-c, v.y-c+4.4) < 10.3)] = [*pal(p)[2], 60]
    elif st == 'ring2': ring(10, .9, p, 5); ring(7.3, .5, s, 4); rays(6, 9, 13, p, 6, 1)
    elif st == 'wheel': ring(11.4, .8, s, 4); ring(8.2, .5, p, 5); rays(12, 0, 11.4, p, 4, .6, 30); ring(3, .8, s, 5)
    elif st == 'gear': rays(12, 9.5, 14, s, 3, 2.6, 90); ring(9.4, 1.4, s, 4, 100); ring(10.4, .4, p, 6, 20); ring(6.6, .5, p, 4, 30); v.line([(c, c), (c, c-6)], p, 6, 10); v.line([(c, c), (c+4, c+2)], s, 5, 10)
    elif st == 'broken': ring(10, 1.3, p, 5, 12); ring(10.9, .5, p, 3, 60); o[((a > 200) & (a < 232)) | ((a > 318) & (a < 338)) | ((a > 60) & (a < 80))] = 0; [v.poly([(x, y), (x+2, y+1), (x, y+3)], p, 5, 15) for x, y in ((3, 1), (22, 2), (20, 23))]
    elif st == 'orbit': o[abs(np.hypot(v.x-c, (v.y-c)*2.6)-11) < 1.1] = [*pal(s)[4], 20]; o[abs(np.hypot((v.x-c)*2.6, v.y-c)-11) < 1.1] = [*pal(p)[4], 20]; [o.__setitem__(np.hypot(v.x-x, v.y-y) < r, [*pal(p)[5], 8]) for x, y, r in ((2.5, 13, 1.8), (23.5, 13, 1.4), (13, 2.5, 1.6))]
    elif st == 'geo': qd = abs(v.x-c)+abs(v.y-c); o[abs(qd-11.5) < .9] = [*pal('#ffd98a')[4], 40]; qm = np.maximum(abs(v.x-c), abs(v.y-c)); o[abs(qm-7.5) < .6] = [*pal(p)[4], 20]; ring(5.4, .6, s, 5)
    return o
def crownband(f, w, h, r, st, p, s, d):
    """a hollow box painted as a crown: solid band below, cut-out silhouette above"""
    if f in ('up', 'down'): return np.zeros((h, w, 4))
    o = np.zeros((h, w, 4)); b = 2; g = '#e8b43c' if st not in ('ice', 'thorn', 'bone', 'gem') else s; ht = np.zeros(w, int); m = (w-1)/2
    for x in range(w):
        q = abs(x-m); ht[x] = {'king': [h-b, 1, 3, 1, h-b-2, 1][int((q+.5) % 6)] if q > .6 else h-b, 'spike': max(0, int(h-b-(q*2.2 % 5)*1.6)), 'ice': [h-b, h-b-3, 1][int(q) % 3], 'thorn': [3, 0, h-b-1, 1][int(q*1.0) % 4], 'gem': [h-b-1, h-b-2, 2, 4][int(q) % 4], 'bone': [h-b, 1, 1][int(q) % 3], 'circlet': [2, 1, 0, 0, 0, 0][min(5, int(q))]}[st]
        for i in range(ht[x]): y = h-b-1-i; k = i/max(1, ht[x]); o[y, x] = [*(pal(p)[4 if k < .5 else 5 if k < .85 else 6] if st in ('spike', 'ice', 'gem') else pal(g)[3 if k < .5 else 5]), 40 if st in ('spike', 'ice', 'gem') else 255]
    e = np.full((b, w), 3); e[0, ::2] = 5; e[1] = 2; o[h-b:] = img(e, g)
    if f == 'north': o[h-b:, int(m):int(m+1.5)] = [*pal(p)[5], 10]
    return o
def horn(p, s, k):
    v = Cv(12, 14)
    if k == 'ram': v.blade(1, 12, 62, 9, 5, p, 'taper', 255, (3, 4, 1), -.35); v.line([(7, 6), (9, 3), (9, 1)], p, 4, 255, 2); [v.px(x, y, p, 1) for x, y in ((3, 10), (5, 9), (6, 7), (8, 5))]; v.px(9, 0, s, 5); v.px(10, 1, s, 5)
    elif k == 'antler':
        for l in ([(1, 13), (3, 9), (4, 5), (6, 1)], [(3, 9), (7, 8), (10, 5), (11, 2)], [(4, 5), (1, 3), (1, 1)], [(7, 8), (11, 9)], [(5, 4), (8, 3)]): v.line(l, '#8a6a42', 4); v.line([(x, y+1) for x, y in l], '#8a6a42', 2)
        for x, y in ((6, 0), (11, 1), (0, 0), (11, 8), (8, 2)): v.px(x, y, p, 5, 30)
        for x, y in ((3, 7), (7, 6)): [v.px(x+a, y+b, '#ff9ad0', 4+(a == 0)) for a, b in ((0, 0), (1, 0), (0, 1), (-1, 0))]
    elif k == 'coral':
        for l in ([(1, 13), (3, 8), (6, 4), (9, 1)], [(3, 8), (7, 8), (11, 5)], [(3, 8), (1, 4), (2, 1)], [(6, 4), (5, 1)]): v.line(l, p, 4, 90); v.line([(x+1, y) for x, y in l], s, 3)
    elif k == 'flick':
        v.blade(2, 13, 30, 12, 6, s, 'point', 20, (3, 4, 2), .1); v.blade(3, 13, 26, 8, 4, p, 'point', 10, (4, 5, 3))
    return v.o
def horn_f(p, s, k, flip): o = horn(p, s, k); return o if flip else o[:, ::-1]
def cape(w, h, c, trim, e, acc, tat=True):
    r = R('cape', c); t = bands('south', w, h, r, .1, .55)
    for x in range(1, w, 4): t[int(h*.2):, x] -= 1; t[int(h*.25):, min(w-1, x+1)] += 1
    o = img(t, c); o[:, 0] = [*pal(trim)[3], 255]; o[:, -1] = [*pal(trim)[2], 255]
    if e: stamp(o, EMB[e], {'#': (acc, 4, 70), '+': (acc, 5, 40)}, (w-7)//2, h//4)
    cut = [0]*w
    for x in range(w): cut[x] = ([0, 1, 3, 2, 0, 4, 2, 1, 0, 2, 5, 3, 1][x % 13] if tat else 0)
    for x in range(w):
        n = h-cut[x]; o[n:, x] = 0
        o[n-1, x] = [*pal(trim)[4 if not tat else 1], 255]; (not tat) and o.__setitem__((n-2, x), [*pal(trim)[2], 255])
    return o
def tabard(w, h, c, trim, acc):
    o = img(bands('north', w, h, R('tab', c), .1, .6), c); o[:, 0] = [*pal(trim)[4], 255]; o[:, -1] = [*pal(trim)[2], 255]; m = w//2
    for y in range(3, h-3, 4): o[y, m-1:m+1] = [*pal(acc)[4], 60]; o[y+1, m-1] = [*pal(acc)[3], 90]
    for x in range(w): q = abs(x-(w-1)/2); n = h-int(q); o[n:, x] = 0; o[n-1, x] = [*pal(trim)[4], 255]
    return o
def clockface(n, d, p, s):
    v = Cv(n, n); c = n/2; q = np.hypot(v.x-c, v.y-c); a = np.degrees(np.arctan2(v.y-c, v.x-c)) % 30; a = np.minimum(a, 30-a)*math.pi/180*q; o = v.o
    o[q < c] = [*pal('#c89a3a')[3], 255]; o[q < c-1] = [*pal('#c89a3a')[5], 255]; o[q < c-2] = [*pal('#c89a3a')[1], 255]; o[q < c-3] = [*pal(d)[2], 255]; o[q < c*.62] = [*pal(d)[3], 255]; o[abs(q-c*.62) < .6] = [*pal('#c89a3a')[4], 255]; o[(q > c*.7) & (q < c-3.4) & (a < 1)] = [*pal(p)[5], 20]; o[q < 1.6] = [*pal('#c89a3a')[6], 255]; o[(q < c*.55) & (abs(q-c*.35) < .5)] = [*pal(s)[3], 70]; return o
def ring(n, r0, p, t=5): v = Cv(n, n); q = np.hypot(v.x-n/2, v.y-n/2); v.o[abs(q-r0) < 1.2] = [*pal(p)[t], 15]; v.o[abs(q-r0-.9) < .5] = [*pal(p)[t-2], 60]; v.o[abs(q-r0+1.4) < .5] = [*pal(p)[t-3], 110]; return v.o
def portalface(w, h, d, p):
    v = Cv(w, h); q = np.hypot((v.x-w/2)*h/w, v.y-h/2)/(h/2); a = np.arctan2(v.y-h/2, (v.x-w/2)*h/w); sw = np.sin(a*3+q*9); v.o[q < 1] = [*pal(d)[2], 30]; v.o[(q < 1) & (sw > .2)] = [*pal(p)[1], 25]; v.o[(q < .9) & (sw > .75)] = [*pal(p)[3], 15]; v.o[(q < .4)] = [*pal(d)[1], 30]; v.o[(q > .86) & (q < 1)] = [*pal(p)[4], 10]; v.o[(q > .94) & (q < 1)] = [*pal(p)[6], 5]; return v.o
def membrane(w, h, c, acc, flip):
    v = Cv(w, h); m = v.poly([(0, 0), (w, 0), (w-1, h*.55), (w*.78, h*.42), (w*.62, h*.86), (w*.45, h*.66), (w*.28, h), (w*.12, h*.78), (0, h*.9)], c, 2); q = v.y/h; v.o[m & (q > .4)] = [*pal(c)[3], 255]; v.o[m & (q > .62)] = [*pal(acc)[1], 200]; v.o[m & (q > .8)] = [*pal(acc)[2], 120]
    for x in (0, .28, .62, 1): v.line([(w*.02 if x < .5 else w*.05, 0), (w*x-(x == 1), h*(.95 if x == .28 else .84 if x == .62 else .5 if x == 1 else .88))], c, 5); 
    return v.o[:, ::-1] if flip else v.o
def bladepl(L, W, c, g, st='sword'):
    v = Cv(L, W+4); m = (W+4)/2
    v.blade(6, m, 90, L-6, W, c, 'sword', 60, (3, 5, 2), 0, (c, 6, 20)); v.poly([(4, 0), (6, 0), (6, W+4), (4, W+4)], g, 4); v.line([(5, 0), (5, W+3)], g, 2); v.line([(0, m-.5), (4, m-.5)], '#5a3a22', 2, 255, 2); v.px(0, m-.5, g, 5); return v.o
def flamesheet(w, h, c, acc):
    v = Cv(w, h)
    for i, (x, L, W) in enumerate(((4, 15, 6), (14, 16, 6), (9, 20, 8))): v.blade(x, h, 0 if i == 2 else (-6 if i == 0 else 6), L, W, acc, 'point', 25, (3, 4, 2))
    for i, (x, L, W) in enumerate(((6, 9, 4), (12, 10, 4), (9, 14, 5))): v.blade(x, h, 0, L, W, c, 'point', 15, (3, 5, 2))
    return v.o
def finf(w, h, p, s, flip):
    v = Cv(w, h); v.poly([(0, h*.35), (w-1, 0), (w-3, h*.4), (w-1, h*.6), (w-4, h*.75), (w-3, h-1), (0, h*.7)], s, 3, 200)
    for y in (0, h*.55, h-1): v.line([(0, h/2), (w-2, y)], p, 5, 60)
    return v.o
def falls(w, h): r = R('falls'); t = np.repeat(r.integers(3, 6, w)[None], h, 0); t[r.integers(0, h, 12), r.integers(0, w, 12)] = 6; return img(t, '#6ac8f0', 90)
def memb(f, w, h, r, c, acc, flip, sw, sh):
    if f not in ('up', 'down'): return np.zeros((h, w, 4))
    o = membrane(sw, sh, c, acc, flip); return o[::-1] if f == 'up' else o[::-1]
SPR = {k: globals()[k] for k in ('wing_part', 'halo', 'horn_f', 'cape', 'tabard', 'clockface', 'ring', 'portalface', 'membrane', 'bladepl', 'flamesheet', 'finf', 'falls')}
