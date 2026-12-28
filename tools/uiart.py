"""Everything the player reads on screen: dialogue frame, portraits, engraved names, title lettering, banner, icons and bars.
Lettering is drawn with Cinzel (SIL Open Font License, see assets/fonts/OFL.txt). Portraits in assets/portraits are renders of this pack's own models."""
import re, json, math, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from content import *
import art2d
RT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = f'{RP}/textures/gs/ui'; SCR = f'{BP}/scripts'
CODE = {'0': '#6a6a78', '1': '#5a78ff', '2': '#4ad07a', '3': '#3ad0c8', '4': '#ff5a4a', '5': '#c07aff', '6': '#ffb83a', '7': '#c8ccd8', '8': '#a8a4c0', '9': '#7a96ff', 'a': '#8af06a', 'b': '#7fe6ff', 'c': '#ff6a5a', 'd': '#ff8af0', 'e': '#ffe15a', 'f': '#f4ecd8',
        'g': '#ffd52a', 'h': '#f0e4d8', 'i': '#dcdce0', 'j': '#a89aa0', 'm': '#ff5a3a', 'n': '#d88a5a', 'p': '#ffc84a', 'q': '#4ae07a', 's': '#5ae8d8', 't': '#6a9aff', 'u': '#c89aff', 'v': '#ffa04a'}
GOLD = '#e8b43c'
def rgb8(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
def mixc(a, b, t): return tuple(int(x+(y-x)*t) for x, y in zip(a, b))
def font(n, w=900): return ImageFont.truetype(f'{RT}/assets/fonts/Cinzel-{w}.ttf', n)
def vgrad(w, h, stops):
    y = np.linspace(0, 1, h); xs = [s[0] for s in stops]; a = np.stack([np.interp(y, xs, [s[1][k] for s in stops]) for k in range(len(stops[0][1]))], -1); return Image.fromarray(np.repeat(a[:, None], w, 1).astype('uint8'), 'RGBA' if a.shape[-1] == 4 else 'RGB')
def save(im, name, colours=128):
    os.makedirs(OUT, exist_ok=True)
    if colours:  # what is nearly clear has to be clear, or a pale box shows around the lettering
        im = im.quantize(colours, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE); p = im.getpalette('RGBA'); p[3::4] = [0 if a < 16 else 255 if a > 247 else a for a in p[3::4]]; im.putpalette(p, 'RGBA')
    im.save(f'{OUT}/{name}.png', optimize=True)
def letters(text, size, col, w, h, glow=1., align='c', track=0, weight=900):
    """Metal lettering: lit from above, dark rim, soft light behind."""
    F = font(size, weight); wd = lambda: sum(F.getlength(c)+track for c in text)-track
    while wd() > w-2*size*.35 and size > 12: size -= 2; F = font(size, weight); track = track*.97
    m = Image.new('L', (w, h)); d = ImageDraw.Draw(m); x = (w-wd())/2 if align == 'c' else size*.2; b = F.getbbox('H'); y = (h-(b[3]-b[1]))/2-b[1]
    for c in text: d.text((x, y), c, font=F, fill=255); x += F.getlength(c)+track
    c = rgb8(col); wh = (255, 255, 255); o = Image.new('RGBA', (w, h)); q = max(1, size/26)
    g = m.filter(ImageFilter.GaussianBlur(size*.16)).point(lambda v: min(255, int(v*1.1*glow))); o.paste(Image.new('RGBA', (w, h), (*mixc(c, (20, 0, 40), .45), 255)), (0, 0), g.point(lambda v: int(v*.75)))
    rim = m.filter(ImageFilter.MaxFilter(int(q)*2+3)).filter(ImageFilter.GaussianBlur(q*.35)); o.paste((14, 8, 26, 255), (0, 0), rim)
    top, bot = int(y+b[1]), int(y+b[3]); f = Image.new('RGB', (w, h), mixc(c, (0, 0, 0), .35)); f.paste(vgrad(w, max(4, bot-top), [(0, mixc(c, wh, .85)), (.42, mixc(c, wh, .35)), (.5, mixc(c, (0, 0, 0), .12)), (.78, mixc(c, wh, .12)), (1, mixc(c, wh, .6))]), (0, top)); o.paste(f, (0, 0), m)
    hi = ImageChops.subtract(m, ImageChops.offset(m, 0, max(1, int(q)))); o.paste((255, 255, 255, 255), (0, 0), hi.point(lambda v: int(v*.7))); return o
def diamond(d, x, y, r, f, o=None): d.polygon([(x, y-r), (x+r, y), (x, y+r), (x-r, y)], fill=f, outline=o)
def rule(im, y, half, col, k=1.):
    """tapering line with diamonds, centred"""
    d = ImageDraw.Draw(im); cx = im.width//2; c = rgb8(col)
    for x in range(int(half)):
        t = 1-x/half; a = int(255*min(1, t*1.6)); r = 1.6*k*t+.6
        if x > 13*k:
            for s in (-1, 1): d.line([(cx+s*x, y-r), (cx+s*x, y+r)], fill=(*mixc(c, (255, 255, 255), .35*t), a))
    diamond(d, cx, y, 9*k, (20, 10, 34, 255)); diamond(d, cx, y, 7.5*k, (*mixc(c, (255, 255, 255), .35), 255)); diamond(d, cx, y, 3.5*k, (*mixc(c, (0, 0, 0), .45), 255))
    for s in (-1, 1): diamond(d, cx+s*half*.42, y, 4*k, (*c, 255))
def framebox(w, h, r=0, a=236, edge=GOLD, tint=(30, 20, 62)):
    """dark glass with a double gold line, cut corners and corner jewels"""
    S = 2; W, H = w*S, h*S; c = 22*S; P = [(c, 0), (W-c-1, 0), (W-1, c), (W-1, H-c-1), (W-c-1, H-1), (c, H-1), (0, H-c-1), (0, c)]; m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon(P, fill=255)
    o = Image.new('RGBA', (W, H)); o.paste(vgrad(W, H, [(0, (*mixc(tint, (120, 100, 200), .22), a)), (.5, (*tint, a)), (1, (*mixc(tint, (0, 0, 0), .55), a))]), (0, 0), m); d = ImageDraw.Draw(o); e = rgb8(edge)
    def ring(i, wd, col): q = [(x+(i if x < W/2 else -i), y+(i if y < H/2 else -i)) for x, y in P]; d.line(q+[q[0], q[1]], fill=col, width=wd, joint='curve')
    ring(5, 10, (12, 6, 24, 255)); ring(6, 6, (*e, 255)); ring(4, 2, (*mixc(e, (255, 255, 255), .6), 255)); ring(18, 2, (*e, 120))
    for x in (0, 1):
        for y in (0, 1): X, Y = (c*.62 if x == 0 else W-1-c*.62), (c*.62 if y == 0 else H-1-c*.62); diamond(d, X, Y, 15, (12, 6, 24, 255)); diamond(d, X, Y, 11, (*mixc(e, (255, 255, 255), .45), 255)); diamond(d, X, Y, 5, (*mixc(e, (0, 0, 0), .4), 255))
    return o.resize((w, h), Image.LANCZOS)
def portrait(face, col, zoom=1.35, cy=.5, cx=.5):
    N = 256; c = rgb8(col); y, x = np.mgrid[:N, :N]/N-.5; r = np.hypot(x, y); a = np.arctan2(y, x); k = np.clip(1.15-r*1.7, 0, 1)*(1+.12*np.sin(a*16)); bg = np.zeros((N, N, 4)); base = np.array(mixc(c, (16, 8, 36), .55)); dark = np.array((18, 10, 38)); bg[..., :3] = dark+(base-dark)*np.clip(k, 0, 1.2)[..., None]; bg[..., 3] = 255
    o = Image.fromarray(np.clip(bg, 0, 255).astype('uint8'), 'RGBA')
    if face is not None:
        n = int(N*zoom); f = face.convert('RGBA'); f = f.resize((n, n), Image.LANCZOS if n < f.width else Image.NEAREST); q = (int(N/2-n*cx), int(N/2-n*cy)); al = Image.new('L', (N, N)); al.paste(f.getchannel('A'), q); o.paste(mixc(c, (255, 255, 255), .35)+(255,), (0, 0), al.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v*.55))); o.paste(f, q, f)
    m = Image.new('L', (N*2, N*2)); ct = 44; P = [(ct, 6), (N*2-ct, 6), (N*2-7, ct), (N*2-7, N*2-ct), (N*2-ct, N*2-7), (ct, N*2-7), (6, N*2-ct), (6, ct)]; ImageDraw.Draw(m).polygon(P, fill=255); o.putalpha(m.resize((N, N), Image.LANCZOS)); R = Image.new('RGBA', (N*2, N*2)); d = ImageDraw.Draw(R); e = rgb8(GOLD)
    d.line(P+P[:2], fill=(12, 6, 24, 255), width=26, joint='curve'); d.line(P+P[:2], fill=(*e, 255), width=16, joint='curve'); d.line(P+P[:2], fill=(*mixc(e, (255, 255, 255), .65), 255), width=5, joint='curve')
    for X, Y in ((N, 10), (N, N*2-11), (10, N), (N*2-11, N)): diamond(d, X, Y, 20, (12, 6, 24, 255)); diamond(d, X, Y, 14, (*mixc(c, (255, 255, 255), .4), 255))
    o.alpha_composite(R.resize((N, N), Image.LANCZOS)); return o
def eye(col):
    """the System: a ringed eye of light"""
    N = 512; o = Image.new('RGBA', (N, N)); d = ImageDraw.Draw(o); c = rgb8(col); w = (*mixc(c, (255, 255, 255), .55), 255); K = N/2
    for r, wd, a in ((200, 5, 255), (184, 2, 170), (150, 3, 220)): d.ellipse((K-r, K-r, K+r, K+r), outline=(*c, a), width=wd)
    for i in range(32): t = i/32*math.tau; r0, r1 = 186, 198 if i % 4 else 214; d.line([(K+math.cos(t)*r0, K+math.sin(t)*r0), (K+math.cos(t)*r1, K+math.sin(t)*r1)], fill=w, width=3 if i % 4 else 6)
    P = [(K-132, K)]+[(K-132+264*t, K-86*math.sin(math.pi*t)) for t in np.linspace(0, 1, 40)]+[(K+132-264*t, K+86*math.sin(math.pi*t)) for t in np.linspace(0, 1, 40)]; d.polygon(P, fill=(10, 26, 52, 255)); d.line(P+[P[0]], fill=w, width=7, joint='curve')
    for r, f in ((66, (*c, 255)), (52, (*mixc(c, (0, 20, 60), .5), 255)), (30, (255, 255, 255, 255)), (16, (*mixc(c, (0, 0, 40), .7), 255))): d.ellipse((K-r, K-r, K+r, K+r), fill=f)
    g = o.filter(ImageFilter.GaussianBlur(16)); g.alpha_composite(o); return g
SPEAK = {**{k: (k, GODS[k]['name'], AUTH[GODS[k]['auth']]['code'][1]) for k in GODS}, 'system': (None, 'System', 'b'), 'self': ('crown', 'You', '6'), 'silence': ('silence', 'The First Silence', '7'), 'maren': ('follower_worshipper', 'Maren', '6'), 'hollow': ('hollow_knight', 'The Hollow Herald', '5'), 'warden': ('colossus', 'Ossuar', 'e'), 'crowd': ('follower_priest', 'The Faithful', 'e'), 'umbraxis': ('dragon', 'Umbraxis', '5')}
SPEAK.update({**{'rival_'+k: ('rival_'+k, v[0], 'c') for k, v in RIVALS.items()}, **{'citizen_'+k: ('citizen_'+k, v[0], '6') for k, v in CITIZENS.items()}, **{k: (k, BOSSES3[k][1].split(', ')[0], c) for k, c in (('nerevane', 'b'), ('brannok', '6'), ('lastsecond', 'e'), ('morrigal', '2'), ('gaoler', 'c'), ('broodmother', 'd'))}})
FIT = {'brannok': (1.9, .5, .5), 'gaoler': (1.5, .5, .5), 'broodmother': (1.6, .52, .56), 'colossus': (3.1, .39, .47), 'dragon': (2.3, .53, .3), 'silence': (1.5, .5, .5), 'follower_priest': (1.6, .5, .47), 'follower_worshipper': (1.7, .56, .47)}
PAGES = ('DIVINE SYSTEM', 'Ascension', 'Status', 'Titles', 'Authority', 'Your Authorities', 'Another voice', 'Quests', 'Completed', 'Pantheon', 'Followers', 'Chronicle', 'Cinematics', 'Inscriptions', 'Places', 'Battles', 'Settings', 'Display', 'Movement', 'Sound', 'People', 'How to play', 'Divine Forge', 'Celestial Gateway', 'DIVINE ASCENSION', 'A letter, unsealed',
    'World', 'Beasts', 'Divine Beast', 'Soul Altar', 'Divine Dungeon', 'Rift', 'Village', 'Market', 'Notice board', 'Challengers', 'Titans', 'FLOOR CLEARED', 'DUNGEON CLEARED', 'TITAN', 'THE TITAN FALLS', 'IT KNEELS', 'Fighting', 'Feeling divine', 'Becoming more', 'Your people', 'Gods', 'Effects')
def plate(w, h, edge, a, top, bot, wide=1.):
    """a pressable bar of dark enamel in a thin metal rim"""
    S = 4; W, H = w*S, h*S; c = 14*S; P = [(c, 2), (W-c-1, 2), (W-3, c), (W-3, H-c-1), (W-c-1, H-3), (c, H-3), (2, H-c-1), (2, c)]; m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon(P, fill=255); o = Image.new('RGBA', (W, H)); e = rgb8(edge)
    o.paste(vgrad(W, H, [(0, (*mixc(rgb8(top), (255, 255, 255), .16), a)), (.08, (*rgb8(top), a)), (1, (*rgb8(bot), a))]), (0, 0), m); d = ImageDraw.Draw(o); d.line(P+P[:2], fill=(10, 5, 22, 255), width=int(5*S*wide), joint='curve'); d.line(P+P[:2], fill=(*e, 255), width=int(2.6*S*wide), joint='curve'); return o.resize((w, h), Image.LANCZOS)
def slices(name, base, n):
    with open(f'{OUT}/{name}.json', 'w') as f: json.dump({'nineslice_size': n, 'base_size': base}, f)
def menus():
    """parts of the menu pages; four texels to a unit, corners keep their size"""
    save(framebox(320, 320, a=244), 'gs_panel', 0); slices('gs_panel', [80, 80], 14)
    for n, a in (('gs_inset', ('#3c2f66', 150, '#0d0820', '#140c2c', .7)), ('gs_btn', ('#6a5a9a', 235, '#33285e', '#1c1438', 1)), ('gs_btnh', ('#f0c860', 250, '#54429a', '#30235e', 1.2)), ('gs_btnp', ('#fff0b0', 255, '#8a6420', '#5a3c14', 1.2)), ('gs_slot', ('#e8b43c', 240, '#241a48', '#0e081e', 1))): save(plate(128, 128, a[0], a[1], a[2], a[3], a[4]), n, 0); slices(n, [32, 32], 6)
    Image.new('RGBA', (4, 4), (4, 2, 12, 150)).save(f'{OUT}/gs_dim.png')
    for n, on in (('on', 1), ('off', 0)):
        S = 4; o = Image.new('RGBA', (96*S, 96*S)); d = ImageDraw.Draw(o); k = [4*S, 26*S, 92*S, 70*S]; d.rounded_rectangle(k, 22*S, fill=(12, 6, 24, 255)); d.rounded_rectangle([k[0]+4*S, k[1]+4*S, k[2]-4*S, k[3]-4*S], 18*S, fill=(74, 190, 110, 255) if on else (70, 62, 96, 255), outline=(*rgb8(GOLD), 255) if on else (130, 122, 160, 255), width=2*S); x = 70*S if on else 26*S; d.ellipse([x-15*S, 33*S, x+15*S, 63*S], fill=(250, 246, 230, 255) if on else (170, 164, 194, 255), outline=(12, 6, 24, 255), width=2*S); save(o.resize((96, 96), Image.LANCZOS), 'gs_'+n, 0)
    S = 4; o = Image.new('RGBA', (56*S, 56*S)); d = ImageDraw.Draw(o)
    for c, wd in (((12, 6, 24, 255), 15), ((*rgb8(GOLD), 255), 8)): [d.line([(x*S, 14*S), ((56-x)*S, 42*S)], fill=c, width=wd*S) for x in (14, 42)]
    save(o.resize((56, 56), Image.LANCZOS), 'gs_cross', 0)
def titles():
    """every title the scripts can show, with its colour"""
    T = {}; s = open(f'{SCR}/data/scenes.js').read(); q = open(f'{SCR}/data/quests.js').read()
    for c, t in re.findall(r"'§(.)§l((?:[^'\\]|\\.)+)'", s): T[t.replace("\\'", "'")] = c
    for t in re.findall(r"^\s+\d+: \{ name: (?:'((?:[^'\\]|\\.)*)'|\"([^\"]*)\")", q, re.M): T[(t[0] or t[1]).replace("\\'", "'")] = 'f'
    for t in re.findall(r"^  \w+: \{ a: \d, name: '([^']+)'", open(f'{SCR}/systems/realm.js').read(), re.M): T[t] = 'b'
    for t, c in (('FINISH IT', '6'), ('Adventures', '6'), ('Test Kit', '6'), ('Me', 'f'), ('Items', 'f'), ('Spawn', 'f'), ('Boss fights', 'f'), ('This fight', 'f'), ('Powers', 'f'), ('Dungeons', 'f'), ('Other worlds', 'f'), ('Buildings', 'f'), ('Cutscenes', 'f'), ('Events', 'f'), ('Story', 'f'), ('Models', 'f'), ('Effects and sounds', 'f'), ('Switches', 'f'), ('Everything checked', 'f'), ('The Way Down', 'd'), ('Rifts', 'b'), ('Divine Beasts', 'a'), ('Titans', '6'), ('TITANFALL', '6'), ('CLEARED', '6'), ('NOT YET', 'c'), ('Hatchling', 'f'), ('OVERDRIVE', '6'), ('STAGGERED', 'e'), ('3', 'b'), ('2', 'b'), ('1', 'b')): T[t] = c
    for t in ('Sixteen authorities', 'For everyone who was the fourteenth'): T[t] = '7'
    for k, a in AUTH.items():
        c = a['code'][1]; T[a['name'].upper()] = c; T[a['form'][0]] = c
        for e in a['evo']: T[e[0]] = c
    for t in PAGES: T.setdefault(t, 'e' if t.isupper() else 'f')
    for a in AUTH.values():
        T.setdefault(a['name'], a['code'][1]); T.setdefault(a['weapon'], a['code'][1])
        for b in a['ab']: T.setdefault(b['name'], a['code'][1])
    for g in GODS.values(): T[g['name']] = AUTH[g['auth']]['code'][1]
    for f in ('systems/dungeon', 'systems/worlds', 'systems/titans', 'systems/beasts'):
        for c, t in re.findall(r"'§(.)§l([^'$§]+)'", open(f'{SCR}/{f}.js').read()): T.setdefault(t.replace("\\'", "'"), c)
    for n, c in re.findall(r"name: '([^']+)', sub: '[^']*', code: '§(.)'", open(f'{SCR}/data/dungeons.js').read()+open(f'{SCR}/data/worlds.js').read()): T.setdefault(n, c)
    for c, L in re.findall(r"code: '§(.)'.*?isles: \[(.*?)\]\],", open(f'{SCR}/data/worlds.js').read(), re.S): [T.setdefault(n, c) for n in re.findall(r"\['([^']+)', '\w+', ", L)]
    for n in re.findall(r"\['([^']+)', '[^']+'\]", re.search(r"NAMES = \[(.*?)\], RANK", open(f'{SCR}/systems/titans.js').read()).group(1)): T.setdefault(n, '6')
    for n in ('1 LEFT', '2 LEFT', '3 LEFT', 'LAST ONE'): T.setdefault(n, 'c')
    for n in re.findall(r"name: '([^']+)', auth", open(f'{SCR}/systems/beasts.js').read()): T.setdefault(n, 'f')
    for i, r in enumerate(RANKS if 'RANKS' in globals() else []): T.setdefault(r if isinstance(r, str) else r[0], 'e')
    return T
SHOT = {'brannok': (33, 7.4), 'gaoler': (29, 8.6), 'broodmother': (30, 6)}  # where the head is, and how large
def build(bosses, ms={}):
    def face(k):
        f = f'{RT}/assets/portraits/{k}.png'
        if os.path.exists(f): return Image.open(f)
        y, z = SHOT.get(k, (28.5, 9.4)); return ms[k].render(256, yaw=22, pitch=-8, bg=None, scale=z, center=(0, y, 0))
    FACE, CARD = {}, {}
    for i, (k, (f, n, c)) in enumerate(SPEAK.items()):
        FACE[k] = i; col = CODE[c]; z = FIT.get(f, (1.42, .5, .47)); im = portrait(art2d.sprite(art2d.MISCOPS['ult'][0], art2d.pal('#ffd447'), 32), col, .62) if f == 'crown' else portrait(face(f), col, *z) if f else portrait(eye(col), col, .98); save(im, f'gs_d{i:02d}_', 200); save(letters(n, 50, col, 480, 72, .8, 'l', 2), f'gs_d{i:02d}', 64)
    save(framebox(1136, 264), 'gs_dlg', 0); save(framebox(800, 136, a=228), 'gs_ban', 0)
    x = np.linspace(-1, 1, 512); y = np.linspace(-1, 1, 64); a = np.clip(1.25-np.abs(x)**2.2*1.3, 0, 1)[None]*np.clip((1-np.abs(y)**4), 0, 1)[:, None]; n = np.zeros((64, 512, 4), 'uint8'); n[..., :3] = (12, 7, 28); n[..., 3] = a*205; n[2:4, :, :3] = n[60:62, :, :3] = rgb8(GOLD); n[2:4, :, 3] = n[60:62, :, 3] = np.clip(1-np.abs(x)*1.25, 0, 1)*200; save(Image.fromarray(n, 'RGBA'), 'gs_nar', 0)
    y, x = np.mgrid[-1:1:96j, -1:1:320j]; n = np.zeros((96, 320, 4), 'uint8'); n[..., :3] = (10, 6, 24); n[..., 3] = np.clip(1.15-(np.abs(x)**2.4+np.abs(y)**2.4)*1.2, 0, 1)*150; save(Image.fromarray(n, 'RGBA'), 'gs_shd', 0)
    menus(); T = titles(); [T.setdefault(b.split(', ')[0], 'c') for b in [*bosses, *[v[0] for v in RIVALS.values()], *WORLDS.values()]]
    for i, (t, c) in enumerate(T.items()): im = letters(t, 84, CODE[c], 800, 160, 1, 'c', 6); im = ImageChops.offset(im, 0, -18); rule(im, 138, 250, CODE[c] if c not in '78' else '#c8ccd8', 1.1); save(im, f'gs_c{i:03d}', 48); CARD[t] = i
    IC = {}
    for i, (k, (ops, c)) in enumerate(art2d.MISCOPS.items()): save(art2d.sprite(ops, art2d.pal(c), 32).resize((96, 96), Image.NEAREST), f'gs_t{i:02d}_', 64); IC[k] = i
    def barim(w, h, f, c, c2, cells):
        S = 2; o = Image.new('RGBA', (w*S, h*S)); d = ImageDraw.Draw(o); W, H = w*S, h*S; k = H//2; P = [(k, 0), (W-k, 0), (W-1, k), (W-k, H-1), (k, H-1), (0, k)]; d.polygon(P, fill=(12, 6, 24, 245)); m = Image.new('L', (W, H)); g = 7; Q = [(k+3, g), (W-k-3, g), (W-g*2, k), (W-k-3, H-g), (k+3, H-g), (g*2, k)]; ImageDraw.Draw(m).polygon(Q, fill=255); mm = np.array(m); mm[:, int(g*2+(W-4*g)*f):] = 0
        a, b = rgb8(c), rgb8(c2); fill = vgrad(W, H, [(0, mixc(a, (255, 255, 255), .75)), (.38, mixc(a, (255, 255, 255), .25)), (.5, a), (1, b)]); o.paste(fill, (0, 0), Image.fromarray(mm))
        if 0 < f < 1: X = int(g*2+(W-4*g)*f); d.line([(X, g+2), (X, H-g-2)], fill=(255, 255, 255, 230), width=5)
        for j in range(1, cells): X = W*j//cells; d.line([(X, g), (X, H-g)], fill=(12, 6, 24, 150), width=3)
        d.line(P+[P[0]], fill=(*rgb8(GOLD), 255), width=5, joint='curve'); return o.resize((w, h), Image.LANCZOS)
    for i in range(21): save(barim(480, 40, i/20, '#4ab8ff', '#1a4ac8', 10), f'gs_h{i:02d}_', 64)
    for i in range(21): save(barim(480, 26, i/20, '#ffd75a', '#c88a1a', 5), f'gs_x{i:02d}_', 64)
    for i in range(11): save(barim(480, 26, i/10, '#ffb02a' if i < 10 else '#fff0a0', '#c8441a' if i < 10 else '#ffb02a', 5), f'gs_w{i:02d}_', 64)
    [Image.new('RGBA', (4, 4)).save(f'{OUT}/gs_wx{i}_.png') for i in range(1, 5)]; SG = {}
    for i, b in enumerate(b for a in AUTH.values() for b in a['ab']): SG[b['id']] = i; Image.open(f"{RP}/textures/gs/items/sigil_{b['id']}.png").save(f'{OUT}/gs_a{i:03d}.png')
    return {'FACE': FACE, 'CARD': CARD, 'ICON': IC, 'SIGIL': SG}
