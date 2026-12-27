"""All 3D models, built from clean boxes + painted alpha-cut planes. build() writes geometry + textures."""
import skyart
import math
from content import *
from model import Model, os, json
from pix import WW, WH
BK = ('bark', '#5f4226')
def S(name, *a): return ('spr', name, *a)
def rig(m):
    m.bone('root'); m.bone('waist', (0, 12, 0), 'root'); m.bone('body', (0, 24, 0), 'waist'); m.bone('head', (0, 24, 0), 'body'); m.bone('halo', (0, 30, 5), 'head')
    m.bone('leftArm', (5, 22, 0), 'body'); m.bone('rightArm', (-5, 22, 0), 'body'); m.bone('weapon', (-6, 13, 0), 'rightArm'); m.bone('leftLeg', (1.9, 12, 0), 'root'); m.bone('rightLeg', (-1.9, 12, 0), 'root'); m.bone('skirt', (0, 12, 0), 'waist'); m.bone('cape', (0, 23, 3), 'body'); wingbones(m, 'body')
def wingbones(m, parent):
    for n, s in (('wingL', 1), ('wingR', -1)): m.bone(n, (2*s, 20, 3), parent, (0, -22*s, 0)); m.bone(n+'2', (2*s+18*s, 20, 3), n, (0, 26*s, 0))
def wings(m, st, c, back='cape'):
    if st == 'clock': m.cube(back, (-13, 9, 7), (26, 26, 0), S('clockface', 26, c[2], c[0], c[1])); m.cube(back, (-15, 7, 8), (30, 30, 0), S('ring', 30, 13.6, c[1])); return
    for b, s in (('wingL', 1), ('wingR', -1)):  # inner + outer panel so the wing folds at the elbow
        f = s > 0; x0 = 1 if f else -19; m.cube(b, (x0, 20-(WH-20), 3), (18, WH, 0), S('wing_part', st, *c, 0, 18, not f)); m.cube(b+'2', (19 if f else -39, 20-(WH-20), 3), (20, WH, 0), S('wing_part', st, *c, 18, 38, not f))
        if st in ('feather', 'tatter', 'void', 'spirit', 'bone'): m.cube(b, (1 if f else -5, 18, 2), (4, 4, 2), {'feather': ('gold', c[1]), 'spirit': ('glow', c[0]), 'bone': ('bone', '#e4e6d4')}.get(st, ('void', c[2], c[0])))
        if st == 'rocks':  # a few real boulders in front of the painted ones give the set depth
            for x, y, z, n in ((5, 26, 2, 6), (15, 17, 1, 5), (10, 8, 3, 4)): m.cube(b, (x if f else -x-n, y, z), (n, n, n), ('stone', '#8a5f38', c[0]), (12, 20*s, 14*s))
HALO = {'halo': 'sun', 'halo2': 'ring2', 'crescent': 'moon', 'orbit': 'orbit', 'geo': 'geo', 'veil': 'wheel', 'gear': 'gear', 'hollow': 'broken'}
def crown(m, st, c, B='head', top=32, halo='halo'):
    p, s, d = c; t = top
    if st in HALO: n = 26; m.cube(halo, (-13, t-15, 5.4), (n, n, 0), S('halo', HALO[st], p, s, d))
    k = {'spikes': 'spike', 'crystal': 'ice', 'broken': 'thorn', 'halo': 'king', 'orbit': 'spike', 'hollow': 'thorn', 'geo': 'gem', 'gear': 'circlet', 'crescent': 'circlet'}.get(st)
    if k: h = {'spike': 8, 'ice': 8, 'thorn': 7, 'king': 6, 'gem': 6, 'circlet': 4}[k]; m.cube(B, (-5, t-2.6, -5), (10, h, 10), ('crownband', k, p, s, d), None, None, .45)
    side = {'antler': 'antler', 'horns': 'ram', 'coral': 'coral', 'flame': 'flick'}.get(st)
    if side:
        for f in (True, False): m.cube(B, (3 if f else -15, t-4, -1), (12, 14, 0), S('horn_f', *(('#4a3428', '#e8d0a0') if side == 'ram' else (p, s)), side, f), (0, -18 if f else 18, 0), (3 if f else -3, t, -1))
        m.cube(B, (-5, t-2.6, -5), (10, 3, 10), ('crownband', 'circlet', p, s, d), None, None, .45)
    if st == 'flame': m.cube(B, (-5, t-2.6, -5), (10, 9, 10), ('crownband', 'spike', p, s, d), None, None, .45)
    if st == 'veil': m.cube(B, (-5, t-2.6, -5), (10, 3, 10), ('crownband', 'circlet', p, s, d), None, None, .45); m.cube(B, (-5, t-17, 5), (10, 15, 0), S('cape', 10, 15, p, s, None, s, False))
    if st == 'crystal':
        for x, z, h, a in ((2, -2, 7, 16), (-5, -1, 6, -18), (-1, 2, 9, -3)): m.cube(B, (x, t-1, z), (3, h, 3), ('crystal', p), (-6, 0, a), (x+1.5, t-1, z+1.5))
def weapon(m, w, c, B='weapon', at=(-6, 13, 0)):
    p, s, d = c; x, y, z = at; P = lambda o, sz, mt, r=None: m.cube(B, (x+o[0], y+o[1], z+o[2]), sz, mt, r, (x, y, z) if r else None); G = ('gold', '#d8a436')
    pole = w in ('spear', 'trident', 'glaive', 'staff', 'scythe', 'axe', 'hammer')
    if pole: P((-.5, -.5, -17), (1, 1, 30), BK); P((-1, -1, 12), (2, 2, 2), G); P((-1, -1, -5), (2, 2, 2), ('cloth', s))
    side = lambda o, wd, ht, spr: P(o, (0, ht, wd), spr)  # planes live in the YZ plane; painted on the east/west faces
    if w == 'spear': P((-1, -1, -18), (2, 2, 3), G); P((-1.5, -1.5, -23), (3, 3, 5), ('crystal', p)); P((-.5, -.5, -28), (1, 1, 5), ('crystal', p)); P((-.5, -3, -20), (1, 6, 2), ('crystal', s))
    elif w == 'trident': P((-1, -1, -18), (2, 2, 3), G); P((-4, -.5, -20), (8, 1, 2), G); [P((q, -.5, -26+abs(q+.5)//2), (1, 1, 7), ('crystal', p)) for q in (-4, -.5, 3)]
    elif w == 'glaive': P((-1, -1, -18), (2, 2, 3), G); P((-.5, -2, -28), (1, 4, 11), ('crystal', p)); P((-.5, 2, -25), (1, 2, 6), ('crystal', s))
    elif w == 'staff': P((-2, -2, -22), (4, 4, 4), ('glow', p)); [P(o, z_, G) for o, z_ in (((-3, -1, -20), (1, 2, 5)), ((2, -1, -20), (1, 2, 5)), ((-1, 2, -20), (2, 1, 5)), ((-1, -3, -20), (2, 1, 5)))]; P((-1, -1, -25), (2, 2, 2), ('crystal', s))
    elif w == 'scythe': P((-1, -1, -18), (2, 2, 3), G); P((-.5, -6, -20), (1, 7, 3), ('plate', '#b8c8c4', p)); P((-.5, -11, -18), (1, 6, 3), ('plate', '#b8c8c4', p)); P((-.5, -15, -15), (1, 5, 2), ('crystal', p))
    elif w == 'axe': P((-1, -1, -18), (2, 2, 5), G); P((-.5, -7, -20), (1, 6, 9), ('plate', '#b8b0ac', s)); P((-.5, -9, -19), (1, 2, 7), ('plate', '#e0dcd8')); P((-.5, 1, -19), (1, 5, 6), ('plate', '#b8b0ac', s)); P((-1, -1, -20), (2, 2, 2), ('glow', p))
    elif w == 'hammer': P((-3, -5, -20), (6, 10, 7), ('stone', s, p)); P((-3.5, -6, -20.5), (7, 2, 8), G); P((-3.5, 4, -20.5), (7, 2, 8), G); P((-2, -2, -21), (4, 4, 1), ('glow', p))
    else:
        L, W = {'sword': (17, 3), 'dagger': (10, 2), 'greatsword': (23, 5), 'rapier': (19, 1)}[w]; P((-.5, -W/2, -L-3), (1, W, L), ('crystal', p)); P((-.5, -(W-2)/2 if W > 2 else -.5, -L-5), (1, max(1, W-2), 2), ('crystal', p)); P((-1, -W/2-2, -3), (2, W+4, 2), G); P((-.5, -.5, -1), (1, 1, 5), ('cloth', '#5a2a22')); P((-1, -1, 4), (2, 2, 2), ('glow', s)); W > 4 and P((-1, -.5, -L), (2, 1, L-4), ('glow', s))
# god traits: face, hairstyle, pauldron, cape, extras
TR = {'vaelkor': ('stern', 'swept', 'spike', 1), 'ignara': ('calm', 'long', 'robe', 0), 'thalmyra': ('calm', 'long', 'robe', 0), 'sylvaine': ('calm', 'long', 'leaf', 0), 'aurelion': ('stern', 'swept', 'big', 1), 'nyxara': ('calm', 'long', 'robe', 1), 'karthos': ('war', None, 'big', 1), 'dromund': ('beard', 'wild', 'rock', 0), 'mourne': ('skull', None, 'robe', 0), 'elyssar': ('glow', 'long', 'robe', 0), 'quorath': ('glow', 'short', 'spike', 1), 'orivane': ('beard', 'short', 'robe', 0), 'zerakh': ('war', 'wild', 'spike', 1), 'ysmere': ('blind', 'long', 'robe', 0), 'chronael': ('beard', 'swept', 'robe', 0), 'nihara': ('mask', None, 'robe', 1)}
def pauldrons(m, k, c, trim, met, L='leftArm', Rr='rightArm'):
    if k == 'big': m.pair(L, Rr, (3, 20, -4), (8, 5, 8), ('plate', met, trim, 'bt'), (0, 0, -8), (5, 22, 0)); m.pair(L, Rr, (4, 25, -3), (6, 2, 6), ('plate', met, trim), (0, 0, -8), (5, 22, 0)); m.pair(L, Rr, (6, 26, -1), (2, 3, 2), ('glow', c[0]), (0, 0, -8), (5, 22, 0))
    elif k == 'spike': m.pair(L, Rr, (3, 20, -3), (7, 5, 6), ('plate', met, trim, 'b'), (0, 0, -6), (5, 22, 0)); m.pair(L, Rr, (8, 23, -2), (2, 5, 1), ('crystal', c[0]), (0, 0, -28), (8, 23, 0)); m.pair(L, Rr, (8, 23, 1), (2, 7, 1), ('crystal', c[0]), (0, 0, -20), (8, 23, 0))
    elif k == 'rock': m.pair(L, Rr, (2, 20, -5), (10, 7, 10), ('stone', met, c[0], '#6f9a48'), (0, 0, -10), (5, 22, 0)); m.pair(L, Rr, (6, 26, -2), (4, 6, 4), ('crystal', c[0]), (8, 10, -20), (8, 26, 0))
    elif k == 'leaf': m.pair(L, Rr, (3, 20, -3), (7, 4, 6), ('leaves', '#4f9a3c'), (0, 0, -6), (5, 22, 0)); m.pair(L, Rr, (4, 24, -2), (3, 2, 3), ('leaves', '#ff9ad0'), (0, 0, -6), (5, 22, 0))
    else: m.pair(L, Rr, (3, 21, -3), (6, 3, 6), ('cloth', c[1], trim, 1, False), (0, 0, -5), (5, 22, 0))
def body(m, torso, robe, trim, skin_, c, auth, hem=True):
    B = m.cube; dk = tuple(robe for _ in (0,))[0]; f = lambda s, x, w: x if s > 0 else -(x+w)
    if torso == 'robe':
        B('body', (-4, 12, -2), (8, 12, 4), ('wrap', ('cloth', robe, None), ('multi', ('robe', trim, c[0], auth, skin_)))); B('body', (-5, 21, -3), (10, 3, 6), ('cloth', c[1], trim, 1, False)); B('body', (-2, 19, -4), (4, 4, 1), ('gold', trim)); B('body', (-1, 20, -4.5), (2, 2, 1), ('glow', c[0]))
        B('skirt', (-5, 5, -3), (10, 8, 6), ('cloth', robe, None)); B('skirt', (-6, 0, -4), (12, 6, 8), ('cloth', robe, trim)); B('skirt', (-3, 1, -4.6), (6, 12, 0), S('tabard', 6, 12, c[1], trim, c[0]), (-6, 0, 0), (0, 13, -4))
        for L, s in (('leftArm', 1), ('rightArm', -1)): B(L, (f(s, 4, 4), 12, -2), (4, 12, 4), ('skin', skin_)); B(L, (f(s, 3.5, 5), 17, -2.5), (5, 7, 5), ('cloth', robe, None)); B(L, (f(s, 3, 6), 13, -3), (6, 5, 6), ('cloth', robe, trim))
        for L, x in (('leftLeg', 0), ('rightLeg', -4)): B(L, (x, 0, -2), (4, 12, 4), ('cloth', robe, None))
    else:
        B('body', (-4, 12, -2), (8, 12, 4), ('plate', robe)); B('body', (-5, 13, -3), (10, 11, 6), ('wrap', ('plate', robe, trim, 't'), ('plate', robe, trim, c[0]))); B('body', (-5, 11, -3), (10, 2, 6), ('gold', trim))
        B('skirt', (-3, 0, -3.6), (6, 12, 0), S('tabard', 6, 12, c[1], trim, c[0]), (-4, 0, 0), (0, 12, -3)); m.pair('skirt', 'skirt', (2, 5, -3), (4, 7, 6), ('plate', robe, trim), (0, 0, -7), (3, 12, 0))
        for L, s in (('leftArm', 1), ('rightArm', -1)): B(L, (f(s, 4, 4), 12, -2), (4, 12, 4), ('skin', skin_)); B(L, (f(s, 3.5, 5), 11.5, -2.5), (5, 7, 5), ('plate', robe, trim, 'bt'))
        for L, x in (('leftLeg', 0), ('rightLeg', -4)): B(L, (x, 0, -2), (4, 12, 4), ('plate', robe)); B(L, (x-.5, 0, -2.5), (5, 7, 5), ('plate', robe, trim, 't'))
def god(k, two=False):
    """two: what a god turns into halfway through a fight. The same person, with the lid off."""
    g = GODS[k]; sk, hr, robe, trim, eye, cr, wg, torso = g['look']; c = AUTH[g['auth']]['c']; m = Model('gs.'+('turned_' if two else 'god_')+k, vis=(9, 7, 2.2) if two else (7, 5, 1.8)); rig(m); B = m.cube; face, hs, pa, cp = TR[k]
    if two: robe, trim, eye, cp, pa = TURNED[k], c[0], '#ffffff', 1, {'robe': 'spike', 'leaf': 'rock'}.get(pa, pa); hr = c[0] if hs else hr
    B('head', (-4, 24, -4), (8, 8, 8), ('wrap', ('skin', sk) if k in ('mourne', 'nihara') else ('hair', hr) if hs else ('skin', sk), ('face', face, sk, hr, eye, trim)))
    if hs: B('head', (-5, 24, -5), (10, 9, 10), ('bangs', hr, hs))
    if hs == 'long': B('head', (-4, 14, 4.2), (8, 12, 1), ('cloth', hr, None))
    if face == 'beard': B('head', (-3, 21, -5), (6, 5, 1), ('hair', hr))
    if k == 'karthos': B('head', (-5, 26, -5), (10, 7, 10), ('plate', '#8a2018', trim)); m.bones['head']['cubes'][-1]['m'] = ('bangs', '#8a2018', 'short'); B('head', (-5, 30, -5), (10, 3, 10), ('plate', '#8a2018', trim, 'b')); B('head', (-1, 32, -4), (2, 4, 10), ('hair', '#e04a30'))
    if k in ('mourne', 'nihara'): h = robe; B('head', (-5, 23, -4.4), (10, 11, 10), ('bangs', h, 'long')); B('head', (-3, 27, 5), (6, 6, 3), ('cloth', h, None)); B('body', (-5, 21, -3), (10, 4, 7), ('cloth', h, trim, 1))
    body(m, torso, robe, trim, sk, c, g['auth']); pauldrons(m, pa, c, trim, robe if pa != 'rock' else '#8a7458')
    if cp: B('cape', (-6, 1, 3.4), (12, 22, 0), S('cape', 12, 22, c[1] if k != 'aurelion' else '#c83a3a', trim, g['auth'], c[0], k in ('nyxara', 'nihara', 'zerakh', 'karthos')), (7, 0, 0), (0, 23, 3.4))
    wings(m, wg, c); crown(m, cr if cr != 'hood' else 'halo2', c); weapon(m, AUTH[g['auth']]['wshape'], c)
    if two:
        n = 38; [B('cape', (-n//2, 27-n//2, 9.4+i*.3), (n, n, 0), S('ring', n, 17-i*3.5, c[i])) for i in range(2)]  # a second, larger wheel behind the wings
        for i, (x, y, h, r) in enumerate(((7, 24, 13, -34), (10, 19, 11, -58), (5, 28, 15, -14))): m.pair('body', 'body', (x-1.5, y, 3), (3, h, 3), ('crystal', c[0]), (-12, 0, r), (x, y, 4.5))  # crystals break out of the back
        [m.pair('leftArm', 'rightArm', (8.2, 13+i*4, -1), (1, 3, 2), ('glow', c[0]), (0, 0, -24), (8, 13+i*4, 0)) for i in range(2)]; B('body', (-2.5, 15, -3.7), (5, 5, 1), ('glow', '#ffffff')); B('body', (-1, 11.5, -3.6), (2, 9, 1), ('glow', c[0])); m.pair('leftLeg', 'rightLeg', (1, 3, -3.2), (2, 5, 1), ('glow', c[0]))
    return m
RISEN = {'nerevane': '#c8ffff', 'brannok': '#ffb040', 'lastsecond': '#ffe48a', 'morrigal': '#8affc0', 'gaoler': '#ff5a4a', 'broodmother': '#ff6ad0'}  # second forms of the rulers
TURNED = {'vaelkor': '#101c4a', 'karthos': '#2a0808', 'elyssar': '#2a2a6a', 'aurelion': '#6a3a10', 'ignara': '#2a0a06', 'chronael': '#0a2228', 'zerakh': '#1a0606'}
ARMY = {'legion': ('#7a1c1c', '#e8b43c', '#d8a27a', '#2a1410', 'spear', '#ffb08a'), 'stormguard': ('#2c4a86', '#9fe0ff', '#b8845a', '#c8d8f0', 'sword', '#8fdcff')}
def soldier(k):
    """The rank and file of heaven: one host under the Red Banner, one under the storm."""
    robe, trim, sk, hr, w, gl = ARMY[k]; m = Model('gs.'+k, vis=(3, 3, 1)); rig(m); B = m.cube; [(m.bones.pop(x), m.order.remove(x)) for x in ('wingL2', 'wingR2', 'wingL', 'wingR')]
    B('head', (-4, 24, -4), (8, 8, 8), ('wrap', ('hair', hr), ('face', 'stern', sk, hr, gl, trim))); B('head', (-5, 24, -5), (10, 9, 10), ('bangs', robe, 'short')); B('head', (-5, 30, -5), (10, 3, 10), ('plate', robe, trim, 'b')); body(m, 'armor', robe, trim, sk, (gl, trim, '#201410'), 'war' if k == 'legion' else 'thunder'); pauldrons(m, 'big' if k == 'legion' else 'spike', (gl, trim, '#201410'), trim, robe); weapon(m, w, (gl, trim, '#302820'))
    if k == 'legion': B('head', (-1, 32, -5), (2, 5, 11), ('hair', '#e04a30')); B('leftArm', (8.5, 7, -5), (1, 16, 11), ('plate', robe, trim, 'bt')); B('leftArm', (9.3, 13, -1.5), (1, 4, 4), ('glow', gl))
    else: m.pair('head', 'head', (4.5, 29, -1), (1, 9, 4), ('plate', '#dfe8f4', trim), (18, 0, -14), (5, 29, 0)); B('cape', (-6, 3, 3.4), (12, 20, 0), S('cape', 12, 20, '#1c3a7a', trim, 'thunder', '#dff4ff', True), (7, 0, 0), (0, 23, 3.4)); B('leftArm', (8.5, 11, -3), (1, 9, 7), ('plate', '#dfe8f4', trim, 'bt'))
    return m
def regalia(k):
    """Worn divine form: bones bind to the player's skeleton, so it follows every player animation."""
    a = AUTH[k]; c = a['c']; look = GODS[a['god']]['look']; trim = look[3]; m = Model('gs.regalia_'+k, vis=(7, 5, 1.8))
    for n, pv, b in (('gs_body', (0, 24, 0), 'body'), ('gs_head', (0, 24, 0), 'head'), ('gs_armL', (5, 22, 0), 'leftArm'), ('gs_armR', (-5, 22, 0), 'rightArm')): m.bone(n, pv, binding=f"'{b}'")
    m.bone('halo', (0, 30, 5), 'gs_head'); wingbones(m, 'gs_body'); m.bone('cape', (0, 22, 7), 'gs_body')
    wings(m, look[6], c); crown(m, look[5] if look[5] != 'hood' else 'halo2', c, 'gs_head')
    B = m.cube; B('gs_body', (-5, 21, -3), (10, 3, 6), ('plate', c[1] if k not in ('void', 'darkness') else '#3a2a5a', trim, 'b')); B('gs_body', (-2, 18, -4), (4, 4, 1), ('gold', trim)); B('gs_body', (-1, 19, -4.5), (2, 2, 1), ('glow', c[0])); B('gs_body', (-5, 11, -3), (10, 2, 6), ('gold', trim)); B('gs_body', (-3, 0, -3.4), (6, 12, 0), S('tabard', 6, 12, c[1], trim, c[0]), (-5, 0, 0), (0, 12, -3))
    pauldrons(m, {'robe': 'spike'}.get(TR[a['god']][2], TR[a['god']][2]), c, trim, c[1] if k not in ('void', 'darkness') else '#3a2a5a', 'gs_armL', 'gs_armR'); m.pair('gs_armL', 'gs_armR', (3.5, 12, -2.5), (5, 5, 5), ('plate', c[1] if k not in ('void', 'darkness') else '#3a2a5a', trim, 'bt')); return m
M_DARK = lambda h: '#%02x%02x%02x' % tuple(int(int(h[i:i+2], 16)*.3) for i in (1, 3, 5))
HELD = {**{f'weapon_{k}': (a['wshape'], a['c']) for k, a in AUTH.items()}, 'celestial_blade': ('sword', ('#fff0c0', '#ffd447', '#6a4a10')), 'silence_edge': ('greatsword', ('#a070e0', '#5a3a9a', '#0a0410')), 'novice_staff': ('staff', ('#c8e8ff', '#7ab8e8', '#2a1a10')), 'celestial_staff': ('staff', ('#ffe9a8', '#ffb84a', '#4a3010'))}
HELD.update({k: (a[1], (a[2], a[3], M_DARK(a[3]))) for k, a in ARMS.items()}); HELD.update({f'{k}_{t}': v for k, v in list(HELD.items()) for t in (2, 3)})
def awaken(m, w, c, t):
    """What divine enchanting does to the shape: fins and drifting shards first, then a burning ring, a longer point and a second edge."""
    p, s, d = c; pole = w in ('spear', 'trident', 'glaive', 'staff', 'scythe', 'axe', 'hammer'); z0 = -18 if pole else -3; tip = {'spear': -28, 'trident': -26, 'glaive': -28, 'staff': -25, 'scythe': -21, 'axe': -21, 'hammer': -21, 'sword': -22, 'dagger': -15, 'greatsword': -28, 'rapier': -24}[w]; P = lambda o, z, mt, r=None: m.cube('held', (o[0], 24+o[1], o[2]), z, mt, r, (0, 24, 0) if r else None)
    P((-.6, -4.6, z0-1), (1.2, 2.6, 4), ('glow', p), (10, 0, 0)); P((-.6, 2, z0-1), (1.2, 2.6, 4), ('glow', p), (-10, 0, 0)); [P((x, y, z), (1, 1, 3.4), ('crystal', p)) for x, y, z in ((3, 3, z0-5), (-4, -3.6, z0-7))]
    if t > 2: P((-.4, -.6, tip-6), (.8, 1.2, 6.4), ('glow', p)); [P((-.5, y, z0-9), (1, 1, 7), ('crystal', s)) for y in (-5.4, 4.4)]; P((-9, -9, z0-2), (18, 18, 0), S('ring', 18, 7.6, p)); [P((x, y, z), (1, 1, 4), ('crystal', s)) for x, y, z in ((4.4, -2.4, z0-10), (-5.2, 2, z0-3), (2, -5.8, z0-12))]; P((-1.4, -1.4, 4 if not pole else 11.6), (2.8, 2.8, 2.8), ('glow', p))
def held(k):
    """3D weapon in the player's hand (bone binding, same resting pose as Mojang's sample wrench)"""
    w, c = HELD[k]; m = Model('gs.held_'+k, vis=(4, 4, 1)); m.bone('held', (0, 24, 0), None, (35, 0, 0), 'q.item_slot_to_bone_name(context.item_slot)'); weapon(m, w, c, 'held', (0, 24, 0)); k[-2:] in ('_2', '_3') and awaken(m, w, c, int(k[-1])); return m
def follower(k):
    nm, robe, trim, _ = FOLLOWERS[k]; m = Model('gs.follower_'+k, vis=(3, 3, 1)); rig(m); B = m.cube; [(m.bones.pop(x), m.order.remove(x)) for x in ('wingL2', 'wingR2', 'wingL', 'wingR')]
    sk, hr, face, hs = {'worshipper': ('#c08a62', '#4a3020', 'calm', 'short'), 'priest': ('#e8b890', '#d8d0c0', 'closed', None), 'guardian': ('#9a6a48', '#2a1c14', 'stern', None), 'knight': ('#d8a27a', '#8a4a20', 'stern', None), 'champion': ('#7a4a30', '#1a1210', 'war', None), 'apostle': ('#b89ac8', '#e8e0f0', 'glow', 'long')}[k]; arm = k in ('guardian', 'knight', 'champion')
    B('head', (-4, 24, -4), (8, 8, 8), ('wrap', ('hair', hr), ('face', face, sk, hr, '#3a78b0' if k != 'apostle' else '#d8a8ff', trim)))
    if hs: B('head', (-5, 24, -5), (10, 9, 10), ('bangs', hr, hs))
    c = (trim, trim if k != 'worshipper' else '#a86a3a', '#2a1a10'); body(m, 'armor' if arm else 'robe', robe, trim if k != 'worshipper' else '#8a5a30', sk, c, 'light')
    if k == 'priest': B('head', (-5, 26, -5), (10, 8, 10), ('bangs', robe, 'long')); B('head', (-4, 33, -2), (8, 6, 3), ('wrap', ('cloth', robe, trim), ('emblem', 'light', trim, 0))); weapon(m, 'staff', ('#fff0b8', trim, '#5a4020'))
    if k == 'apostle': B('halo', (-13, 17, 5.4), (26, 26, 0), S('halo', 'ring2', trim, '#8a5ad8', '#20103a')); weapon(m, 'staff', (trim, '#7a5ab0', '#20103a')); B('cape', (-6, 1, 3.4), (12, 22, 0), S('cape', 12, 22, '#5a2a9a', trim, 'light', '#ffd98a', True), (7, 0, 0), (0, 23, 3.4))
    if arm:
        B('head', (-5, 24, -5), (10, 9, 10), ('bangs', robe, 'short')); B('head', (-5, 30, -5), (10, 3, 10), ('plate', robe, trim, 'b')); B('head', (-1, 32, -4), (2, 4 if k != 'champion' else 6, 9), ('hair', trim)); pauldrons(m, 'big' if k == 'champion' else 'spike' if k == 'knight' else 'robe', c, trim, robe); weapon(m, {'guardian': 'spear', 'knight': 'sword', 'champion': 'greatsword'}[k], ('#dfe8f4' if k != 'champion' else '#ffd98a', trim, '#302820'))
        if k == 'guardian': B('leftArm', (8.5, 9, -4), (1, 12, 9), ('plate', robe, trim, 'bt'))
        else: B('cape', (-6, 1, 3.4), (12, 22, 0), S('cape', 12, 22, trim if k == 'knight' else '#8a1a1a', '#d8a436', 'light', '#ffe9a8', k == 'champion'), (7, 0, 0), (0, 23, 3.4))
    return m
def folk(k):
    robe, trim, sk, hr, face, hs, prop = LOOKS[k]; m = Model('gs.follower_'+k, vis=(3, 3, 1)); rig(m); B = m.cube; [(m.bones.pop(x), m.order.remove(x)) for x in ('wingL2', 'wingR2', 'wingL', 'wingR')]
    B('head', (-4, 24, -4), (8, 8, 8), ('wrap', ('hair', hr), ('face', face, sk, hr, '#4a7a4a', trim)))
    if hs: B('head', (-5, 24, -5), (10, 9, 10), ('bangs', hr, hs))
    if hs == 'long': B('head', (-4, 14, 4.2), (8, 12, 1), ('cloth', hr, None))
    body(m, 'robe', robe, trim, sk, (trim, trim, '#2a1a10'), 'light')
    if k == 'pilgrim': B('head', (-5, 26, -5), (10, 8, 10), ('bangs', robe, 'long')); B('head', (-9, 31, -9), (18, 1, 18), ('cloth', '#c8a860', '#8a6a3a')); B('head', (-4, 32, -4), (8, 3, 8), ('cloth', '#b89850', '#8a6a3a')); B('body', (-4, 13, 3), (8, 9, 5), ('cloth', '#7a5a3a', '#c8a860'))
    if k == 'mother': B('head', (-5, 32, -5), (10, 2, 10), ('cloth', '#e8a0c0', '#fff0b8')); B('body', (-5, 14, -5), (10, 5, 3), ('cloth', '#f0e4c8', '#c86a8a'))
    if k == 'elder': B('head', (-3, 18, -5.2), (6, 7, 2), ('cloth', hr, None)); B('body', (-6, 20, -4), (12, 4, 8), ('cloth', trim, robe))
    if k == 'singer': B('head', (-5, 31, -5), (10, 1, 10), ('gold', trim)); B('cape', (-6, 1, 3.4), (12, 22, 0), S('cape', 12, 22, '#a83a5a', trim, 'light', '#ffe9a8', True), (7, 0, 0), (0, 23, 3.4))
    if prop in ('cane', 'lantern', 'banner'): weapon(m, 'staff', {'cane': ('#8a6a3a', '#6a4a2a', '#4a3018'), 'lantern': ('#ffd98a', '#c89040', '#5a4020'), 'banner': ('#fff0b8', trim, '#5a2a3a')}[prop])
    return m
def hollow(kind, two=False):
    m = Model('gs.'+('turned_herald' if two else kind), vis=(6, 6, 1.6) if two else (4, 4, 1.4)); rig(m); B = m.cube; v, p = '#241a38', '#b06aff'; bn = '#cfc4dc'
    if kind == 'choirling':
        for x, y, z, r in ((-4, 24, -5, 0), (-10, 20, -2, 32), (2, 20, -2, -32)): B('head', (x, y, z), (8, 8, 8) if not r else (7, 7, 7), ('wrap', ('skin', '#b8c8f0'), ('face', 'closed' if r else 'glow', '#b8c8f0', '#e8f0ff', '#5a7aff')), (0, r, 0)) if not r else B('head', (x, y, z), (8, 8, 8), ('wrap', ('skin', '#98a8e0'), ('face', 'closed', '#98a8e0', '#c8d4ff', '#5a7aff')), (0, r, 0))
        B('body', (-3, 12, -2), (6, 11, 4), ('cloth', '#4a5ab0', '#a8f0ff', 1)); B('skirt', (-4, 4, -3), (8, 9, 6), ('void', '#4a5ab0', '#a8f0ff', .5, False)); [B('skirt', (x, 0, -1), (2, 5, 2), ('glow', '#a8f0ff', 60)) for x in (-3, 1)]; wings(m, 'spirit', ('#a8e8ff', '#7a8cff', '#1c2160')); B('halo', (-13, 17, 5.4), (26, 26, 0), S('halo', 'broken', '#a8f0ff', '#7a8cff', '#1c2160')); return m
    kn = kind == 'hollow_knight'
    if kind == 'shade':
        B('head', (-4, 24, -4), (8, 8, 8), ('wrap', ('void', v, p, 0), ('face', 'hollow', '#34284e', '#100818', p))); B('head', (-5, 23, -4.4), (10, 11, 10), ('bangs', '#2e2246', 'long')); B('body', (-3, 14, -2), (6, 10, 4), ('wrap', ('void', v, p, 0), ('ribs', bn, p))); B('skirt', (-4, 6, -3), (8, 9, 6), ('void', v, p, .55)); B('skirt', (-5, -2, 0), (10, 11, 0), S('cape', 10, 11, '#2e2246', p, None, p, True)); 
        for L, x in (('leftArm', 3), ('rightArm', -6)): B(L, (x, 8, -1), (3, 15, 3), ('void', v, p, .35)); B(L, (x, 4, -1), (1, 5, 1), ('bone', bn)); B(L, (x+2, 4, -1), (1, 5, 1), ('bone', bn)); B(L, (x+1, 4, 1), (1, 4, 1), ('bone', bn))
        return m
    B('head', (-4, 24, -4), (8, 8, 8), ('wrap', ('void', '#34284e', p, 0), ('face', 'hollow', '#4a3c66', '#100818', p)))
    if kn:
        met = '#4c4668'; tr = '#9a6ae0'; B('head', (-5, 24, -5), (10, 9, 10), ('bangs', met, 'short')); B('head', (-5, 30, -5), (10, 3, 10), ('plate', met, tr, 'b')); [B('head', (3 if f else -15, 28, -1), (12, 14, 0), S('horn_f', '#6a5c88', '#d8c8ff', 'ram', f), None) for f in (True, False)]; body(m, 'armor', met, tr, '#34284e', (p, '#5a3a9a', '#100818'), 'void'); pauldrons(m, 'spike', (p, '#5a3a9a', '#100818'), tr, met); B('cape', (-6, 1, 3.4), (12, 22, 0), S('cape', 12, 22, '#2e1c4e', tr, 'void', p, True), (7, 0, 0), (0, 23, 3.4)); weapon(m, 'greatsword', ('#a87af0', '#5a3a9a', '#0a0410'))
        if two: wings(m, 'tatter', ('#d0a0ff', '#8a5ae0', '#1a0a30')); crown(m, 'hollow', ('#d0a0ff', '#8a5ae0', '#1a0a30')); B('body', (-2.5, 14, -3.7), (5, 7, 1), ('glow', '#d0a0ff')); [m.pair('body', 'body', (x, y, 3), (3, h, 3), ('crystal', '#a87af0'), (-10, 0, r), (x+1, y, 4)) for x, y, h, r in ((5, 25, 12, -30), (8, 20, 9, -56))]
    else:
        B('body', (-4, 12, -2), (8, 12, 4), ('wrap', ('void', v, p, 0), ('ribs', bn, p))); [B('body', (-1, 13+i*4, 2), (2, 2, 3), ('bone', bn), (-25, 0, 0)) for i in range(3)]
        for L, x in (('leftArm', 4), ('rightArm', -8)): B(L, (x, 7, -2), (4, 17, 4), ('void', v, p, .3)); [B(L, (x+q, 3, -2), (1, 5, 1), ('bone', bn)) for q in (0, 3)]; B(L, (x+1, 3, 1), (1, 5, 1), ('bone', bn))
        for L, x in (('leftLeg', 0), ('rightLeg', -4)): B(L, (x, 0, -2), (4, 12, 4), ('void', v, p, .25))
    return m
def colossus(two=False):
    m = Model('gs.turned_warden' if two else 'gs.colossus', 256, 256, vis=(11, 10, 3) if two else (9, 8, 3)); s, g, ms = ('#4a3f38', '#ff5a1c', None) if two else ('#8d8779', '#ffb454', '#6f9a48'); m.bone('root'); m.bone('waist', (0, 26, 0), 'root'); m.bone('body', (0, 28, 0), 'waist'); m.bone('head', (0, 54, -8), 'body'); m.bone('leftArm', (17, 52, 0), 'body'); m.bone('rightArm', (-17, 52, 0), 'body'); m.bone('leftLeg', (7, 26, 0), 'root'); m.bone('rightLeg', (-7, 26, 0), 'root'); B = m.cube
    B('waist', (-8, 24, -5), (16, 9, 10), ('stone', '#6f6a60', g)); B('waist', (-10, 22, -6), (20, 4, 12), ('gold', '#c89a48')); B('body', (-15, 33, -9), (30, 22, 18), ('wrap', ('stone', s, None, ms), ('core', g, 6))); B('body', (-13, 53, -7), (26, 7, 17), ('stone', '#7d776a', None, ms)); B('body', (-7, 38, -10), (14, 14, 1), ('wrap', ('gold', '#c89a48'), ('core', g, 5)))
    B('head', (-6, 50, -18), (12, 11, 11), ('wrap', ('stone', '#9a9484'), ('face', 'rockface', '#9a9484', '#4a463c', g))); B('head', (-7, 58, -19), (14, 4, 13), ('stone', '#7d776a', None, ms)); [m.pair('head', 'head', (6, 52, -16), (2, 6, 6), ('gold', '#c89a48')) for _ in (0,)]
    [B('body', (x, 57, z), (w, h, w), ('crystal', '#ffc06a'), (r2, 0, r)) for x, z, w, h, r, r2 in ((6, 2, 5, 15, 16, -8), (-12, 3, 5, 12, -20, -10), (-2, 6, 4, 18, -3, -14), (13, 5, 3, 8, 30, -10))]; B('body', (-6, 56, 4), (3, 9, 3), BK, (0, 0, 8)); None if two else B('body', (-10, 63, 0), (10, 7, 10), ('leaves', '#5f9a44'))
    if two: [B('body', (x, 54, z), (w, h, w), ('crystal', '#ff7a2a'), (r2, 0, r)) for x, z, w, h, r, r2 in ((10, -2, 6, 24, 34, -6), (-17, -1, 6, 22, -36, -6), (0, 8, 6, 26, 6, -30), (-9, 8, 5, 20, -12, -34))]; [m.pair('leftArm', 'rightArm', (24, y, -3), (6, 4, 4), ('crystal', '#ff7a2a'), (0, 0, -20), (24, y, 0)) for y in (16, 24, 40)]; B('body', (-4, 41, -11.2), (8, 8, 1), ('glow', '#ffe0a0'))
    for L, x in (('leftArm', 16), ('rightArm', -28)): B(L, (x+1, 32, -5), (10, 20, 10), ('stone', '#7d776a')); B(L, (x-2, 48, -8), (16, 10, 16), ('stone', s, None, ms)); B(L, (x-1, 12, -7), (14, 20, 14), ('rune', s, g)); B(L, (x-2, 29, -8), (16, 3, 16), ('gold', '#c89a48')); B(L, (x+1, 6, -6), (10, 7, 12), ('stone', '#6f6a60')); [B(L, (x+1+i*4, 3, -7), (3, 6, 5), ('stone', '#7d776a')) for i in range(3)]
    for L, x in (('leftLeg', 2), ('rightLeg', -13)): B(L, (x+1, 9, -5), (9, 17, 10), ('stone', '#7d776a')); B(L, (x-1, 0, -8), (13, 10, 15), ('stone', s, g, ms)); B(L, (x, 13, -7), (11, 6, 3), ('gold', '#c89a48'))
    return m
def dragon(two=False):
    m = Model('gs.turned_umbraxis' if two else 'gs.dragon', 256, 256, vis=(16, 10, 3) if two else (14, 8, 3)); v, p, u = ('#150a1e', '#ff5ad0', '#4a1440') if two else ('#33244e', '#c07aff', '#6a4c94'); B = m.cube; m.bone('root'); m.bone('body', (0, 30, 0), 'root'); m.bone('neck1', (0, 36, -14), 'body'); m.bone('neck2', (0, 42, -24), 'neck1'); m.bone('head', (0, 47, -33), 'neck2'); m.bone('jaw', (0, 45, -36), 'head'); m.bone('tail1', (0, 32, 14), 'body'); m.bone('tail2', (0, 30, 28), 'tail1'); m.bone('tail3', (0, 28, 41), 'tail2')
    for s, n in ((1, 'L'), (-1, 'R')): m.bone('wing'+n, (8*s, 40, -6), 'body'); m.bone('tip'+n, (36*s, 40, -6), 'wing'+n); m.bone('legF'+n, (7*s, 26, -8), 'body'); m.bone('legB'+n, (7*s, 26, 9), 'body')
    B('body', (-9, 25, -14), (18, 17, 15), ('scales', v, p)); B('body', (-7, 26, 1), (14, 14, 13), ('scales', v, p)); B('body', (-6, 23, -15), (12, 4, 28), ('plate', u)); [B('body', (-1, 40, z), (2, h, 4), ('crystal', p), (-24, 0, 0)) for z, h in ((-12, 6), (-6, 8), (0, 7), (6, 6), (11, 5))]
    B('neck1', (-5, 32, -26), (10, 11, 13), ('scales', v, p)); B('neck1', (-3, 31, -26), (6, 2, 12), ('plate', u)); B('neck2', (-4, 39, -35), (8, 9, 12), ('scales', v, p)); B('neck2', (-1, 47, -33), (2, 5, 4), ('crystal', p), (-24, 0, 0)); B('neck1', (-1, 42, -22), (2, 5, 4), ('crystal', p), (-24, 0, 0))
    B('head', (-6, 43, -46), (12, 9, 13), ('scales', v)); B('head', (-4, 44, -57), (8, 5, 11), ('scales', v)); B('head', (-5, 49, -47), (10, 2, 5), ('plate', u)); m.pair('head', 'head', (5, 47, -45), (2, 2, 3), ('glow', '#ff8aff')); m.pair('head', 'head', (2, 48, -57), (1, 2, 2), ('bone', '#d8cce8'))
    m.pair('head', 'head', (3, 50, -37), (3, 3, 9), ('bone', '#b8a8cc'), (28, 14, 0), (4, 51, -37)); m.pair('head', 'head', (4, 54, -29), (2, 2, 9), ('bone', '#d8cce8'), (44, 18, 0), (4, 54, -29)); m.pair('head', 'head', (6, 45, -37), (2, 2, 8), ('bone', '#b8a8cc'), (8, 32, 0), (6, 46, -37))
    B('jaw', (-4, 41, -56), (8, 3, 17), ('scales', v)); [m.pair('jaw', 'jaw', (3, 44, z), (1, 2, 1), ('bone', '#f0e8f8')) for z in (-56, -53, -50, -47)]; B('jaw', (-2, 43, -54), (4, 1, 12), ('glow', '#ff6ae0', 60))
    B('tail1', (-5, 27, 13), (10, 10, 15), ('scales', v, p)); B('tail2', (-4, 26, 27), (8, 8, 15), ('scales', v, p)); B('tail3', (-3, 25, 41), (6, 6, 14), ('scales', v, p)); m.pair('tail3', 'tail3', (0, 27, 52), (10, 1, 5), ('crystal', p), (0, -35, 0), (0, 27, 52)); B('tail3', (-1, 26, 54), (2, 3, 9), ('crystal', p)); [B(b, (-1, y, z), (2, 4, 3), ('crystal', p), (-24, 0, 0)) for b, y, z in (('tail1', 36, 17), ('tail1', 36, 23), ('tail2', 33, 31), ('tail2', 33, 37), ('tail3', 30, 45))]
    for n, s in (('L', 1), ('R', -1)):
        f = s > 0; B('wing'+n, (8 if f else -36, 38, -8), (28, 4, 4), ('scales', u)); B('tip'+n, (36 if f else -66, 39, -7), (30, 2, 3), ('scales', u)); B('tip'+n, (35 if f else -37, 40, -12), (2, 2, 6), ('bone', '#d8cce8'))
        B('wing'+n, (8 if f else -36, 40, -5), (28, 0, 28), ('memb', v, p, not f, 28, 28)); B('tip'+n, (36 if f else -66, 40, -5), (30, 0, 28), ('memb', v, p, not f, 30, 28))
    for a, z in (('legF', -12), ('legB', 5)): m.pair(a+'L', a+'R', (5, 14, z), (6, 13, 8), ('scales', v)); m.pair(a+'L', a+'R', (6, 3, z+2), (4, 12, 5), ('scales', v)); m.pair(a+'L', a+'R', (5, 0, z-2), (6, 3, 8), ('scales', u)); [m.pair(a+'L', a+'R', (5+i*2, 0, z-4), (1, 2, 3), ('bone', '#d8cce8')) for i in range(3)]
    return m
def silence(two=False):
    m = Model('gs.turned_silence' if two else 'gs.silence', 256, 256, vis=(12, 11, 3) if two else (10, 9, 3)); rig(m); v, p = ('#050208', '#ff7ac0') if two else ('#17101f', '#b89aff'); ml = '#1c1226' if two else '#f2ecf6'; B = m.cube
    if two: B('head', (-4, 26, -5.6), (8, 2, 1), ('glow', '#ffd0ee')); B('halo', (-24, 6, 9), (48, 48, 0), S('ring', 48, 21, '#ff7ac0')); B('body', (-2, 14, -3), (4, 6, 1), ('glow', '#ffd0ee'))
    B('head', (-4, 24, -4), (8, 9, 8), ('void', v, p, 0)); B('head', (-4, 24, -5), (8, 9, 1), ('wrap', ('skin', ml), ('face', 'mask', ml, v, p))); B('head', (-5, 23, -4.4), (10, 12, 10), ('bangs', v, 'long')); [m.cube('halo', (-18, 12, 6+i), (36, 36, 0), S('ring', 36, 15.5-i*3, '#e8dcff' if i == 0 else '#8a5ae0')) for i in range(2)]
    B('body', (-4, 12, -2), (8, 12, 4), ('wrap', ('void', v, p, 0), ('ribs', ml, p))); B('body', (-6, 20, -3), (12, 5, 6), ('cloth', '#2a1c3e', '#8a6ad0', 1)); B('skirt', (-5, 5, -3), (10, 8, 6), ('void', v, p, 0)); B('skirt', (-7, -3, -5), (14, 9, 10), ('void', v, p, .4)); B('skirt', (-10, -10, 0), (20, 14, 0), S('cape', 20, 14, '#2a1c3e', '#8a6ad0', None, p, True)); B('skirt', (-10, -10, 0), (20, 14, 0), S('cape', 20, 14, '#2a1c3e', '#8a6ad0', None, p, True), (0, 90, 0), (0, 0, 0))
    for L, x in (('leftArm', 5), ('rightArm', -8)): B(L, (x, 14, -1), (3, 10, 3), ('void', v, p, 0)); B(L, (x, 3, -1), (3, 12, 3), ('void', v, p, .5)); [B(L, (x+q, -3, z), (1, 7, 1), ('bone', ml)) for q, z in ((0, -1), (2, -1), (1, 1))]
    for b, s in (('wingL', 1), ('wingR', -1)):  # six reaching arms with porcelain hands
        for i, (a, l) in enumerate(((28, 26), (62, 30), (98, 26))):
            q = math.radians(a); ex, ey = 3+math.sin(q)*l, 20+math.cos(q)*l; F = lambda o, z, mt, r, pv: B(b, o if s > 0 else (-(o[0]+z[0]), o[1], o[2]), z, mt, (0, 0, r*s), (pv[0]*s, pv[1], pv[2])); F((1.5, 20, 3+i*.3), (3, l, 2), ('void', v, p, -.3), a, (3, 20, 3)); a2 = a+34; F((ex-1, ey, 3+i*.3), (2, 14, 2), ('void', v, p, -.5), a2, (ex, ey, 3)); q2 = math.radians(a2); hx_, hy = ex+math.sin(q2)*14, ey+math.cos(q2)*14; F((hx_-2, hy, 2.5+i*.3), (4, 4, 2), ('bone', ml), a2, (hx_, hy, 3)); [F((hx_-2+j*1.5, hy+4, 3+i*.3), (1, 4, 1), ('bone', ml), a2+(j-1)*10, (hx_, hy, 3)) for j in range(3)]
    return m
def wolf():
    m = Model('gs.thornwolf', 64, 64, vis=(3, 2, .7)); B = m.cube; g, d = '#5a8f42', '#3a5a2c'; m.bone('root'); m.bone('body', (0, 11, 0), 'root'); m.bone('head', (0, 13, -7), 'body'); m.bone('tail', (0, 13, 8), 'body'); [m.bone(n, (x, 8, z), 'root') for n, x, z in (('leg0', 2, -5), ('leg1', -2, -5), ('leg2', 2, 6), ('leg3', -2, 6))]
    B('body', (-4, 7, -7), (8, 9, 7), ('leaves', g)); B('body', (-3, 8, 0), (6, 7, 9), ('fur', d)); [B('body', (x, 15, z), (1, 5, 1), ('bone', '#d8c08a'), (-26, 0, r)) for x, z, r in ((-2, -5, -14), (1, -4, 12), (-1, -1, 0), (0, 3, 6), (-1, 6, -8))]
    B('head', (-3, 11, -12), (6, 6, 5), ('fur', g)); m.pair('head', 'head', (1, 14, -12.3), (2, 1, 1), ('glow', '#ffe96a')); B('head', (-2, 11, -16), (4, 3, 5), BK); B('head', (-1, 13, -16.4), (2, 1, 1), ('void', '#201810', '#201810', 0, False)); m.pair('head', 'head', (1, 16, -9), (2, 4, 1), ('leaves', '#8fd05a')); m.pair('head', 'head', (1, 10, -15.6), (1, 2, 1), ('bone', '#f0e8d0')); B('tail', (-2, 9, 8), (4, 4, 9), ('leaves', g), (38, 0, 0), (0, 13, 8)); [(B(f'leg{i}', (x-1.5, 3, z-1.5), (3, 6, 3), ('fur', d)), B(f'leg{i}', (x-1, 0, z-1), (2, 3, 2), BK)) for i, (x, z) in enumerate(((2, -5), (-2, -5), (2, 6), (-2, 6)))]; return m
def golem():
    m = Model('gs.golem', 128, 128, vis=(4, 4, 1.4)); rig(m); B = m.cube; w, g = '#e6dcc6', '#e8b43c'; B('body', (-8, 15, -5), (16, 13, 10), ('wrap', ('marble', w, g), ('core', '#ffc8f0', 4))); B('head', (-4, 28, -5), (8, 7, 8), ('wrap', ('marble', w), ('face', 'rockface', w, '#8a7a58', '#ffb3e6'))); B('head', (-5, 33, -6), (10, 3, 10), ('gold', g)); B('head', (-13, 24, 5.4), (26, 26, 0), S('halo', 'geo', '#ffe9a8', '#ffb3e6', '#6a4a1a')); B('body', (-5, 10, -3), (10, 5, 6), ('gold', g))
    for L, x in (('leftArm', 8), ('rightArm', -14)): B(L, (x, 18, -3), (6, 9, 6), ('marble', w)); B(L, (x-1, 5, -4), (8, 11, 8), ('marble', w, g)); B(L, (x-1, 23, -4), (8, 6, 8), ('gold', g))
    for L, x in (('leftLeg', 1), ('rightLeg', -7)): B(L, (x, 0, -3), (6, 11, 7), ('marble', w, g))
    m.bones['leftArm']['pivot'] = (8, 25, 0); m.bones['rightArm']['pivot'] = (-8, 25, 0); return m
FXK = ['spear', 'orb', 'meteor', 'sword', 'banner', 'tree', 'door', 'leviathan', 'clock', 'crystal', 'hole', 'boulder', 'portal', 'aegis', 'star', 'bolt', 'island', 'temple', 'spire', 'dome', 'storm', 'gatearch', 'hand', 'shardrock', 'plaza', 'field', 'ruin', 'pillar', 'slab']+skyart.SKIES
def fx(k):
    m = Model('gs.fx_'+k, 128, 128, vis=(12, 12, 4)); m.bone('root'); m.bone('spin', (0, 8, 0), 'root'); m.bone('spin2', (0, 8, 0), 'root'); B = m.cube; W, L = '#f0f4ff', '#c4d0e8'; b = 'spin'; MB, G = ('marble', '#eee8da'), ('gold', '#e8b43c'); MT = ('marble', '#eee8da', '#e8b43c'); GR = ('stone', '#9a8f7c', None, '#7fb852')
    if k == 'spear': B(b, (-.5, 7.5, -14), (1, 1, 30), ('glow', L)); B(b, (-1.5, 6.5, -20), (3, 3, 7), ('crystal', W)); B(b, (-.5, 7.5, -25), (1, 1, 5), ('glow', W)); B(b, (-4, 7.5, -15), (8, 1, 2), ('crystal', L)); B(b, (-.5, 4, -15), (1, 8, 2), ('crystal', L)); B(b, (-1, 7, 14), (2, 2, 3), ('crystal', L))
    elif k == 'orb': B(b, (-4, 4, -4), (8, 8, 8), ('glow', W)); B(b, (-5, 5, -5), (10, 6, 10), ('glow', L)); B('spin2', (-10, -2, 0), (20, 20, 0), S('ring', 20, 8, W), (30, 0, 0)); B('spin2', (-10, -2, 0), (20, 20, 0), S('ring', 20, 8, L), (0, 80, 0))
    elif k == 'meteor': B(b, (-6, 2, -6), (12, 12, 12), ('stone', '#5a3a30', '#ff8a2a')); B(b, (-7, 4, -4), (14, 8, 8), ('stone', '#6a4436', '#ffb347')); B(b, (-4, 1, -7), (8, 14, 8), ('stone', '#4a2e28', '#ff8a2a')); [B('root', (-9, 2, z), (18, 20, 0), ('spr', 'flamesheet', 18, 20, '#ffb347', '#ff4a1c'), (q, 0, 0), (0, 8, 0)) for z, q in ((0, 0),)]; B('root', (-9, 2, 0), (18, 20, 0), ('spr', 'flamesheet', 18, 20, '#ffb347', '#ff4a1c'), (0, 90, 0), (0, 8, 0))
    elif k == 'sword': B(b, (-2, 2, -.5), (4, 22, 1), ('crystal', W)); B(b, (-1, 0, -.5), (2, 2, 1), ('crystal', W)); B(b, (-.5, 4, -1), (1, 18, 2), ('glow', L)); B(b, (-6, 24, -1), (12, 2, 2), G); B(b, (-1, 26, -1), (2, 6, 2), ('cloth', '#5a2a22')); B(b, (-1.5, 32, -1.5), (3, 3, 3), G)
    elif k == 'banner': B('root', (-1, 0, -1), (2, 46, 2), BK); B('root', (-10, 41, -1), (20, 2, 2), G); B('root', (-1.5, 45, -1.5), (3, 6, 3), ('crystal', '#ffd98a')); B('spin2', (-9, 12, -1.2), (18, 29, 0), S('cape', 18, 29, '#c4242a', '#e8b43c', 'war', '#ffe9a8', True)); m.bones['spin2']['pivot'] = (0, 41, 0)
    elif k == 'tree':
        B('root', (-4, 0, -4), (8, 30, 8), ('bark', '#7a5836')); [B('root', (-3, 0, -9), (6, 7, 6), ('bark', '#6a4a2c'), (-24, a, 0), (0, 0, 0)) for a in (0, 90, 180, 270)]; [B('root', (-2, 24, -2), (4, 16, 4), ('bark', '#7a5836'), (0, a, 46), (0, 26, 0)) for a in (20, 110, 200, 290)]
        [B(b, o, s, ('leaves', c)) for o, s, c in (((-12, 33, -12), (24, 10, 24), '#4f9a3c'), ((-19, 36, -7), (14, 9, 14), '#62b04a'), ((5, 37, -8), (15, 9, 14), '#62b04a'), ((-7, 37, 5), (14, 8, 14), '#569f40'), ((-6, 36, -19), (13, 9, 14), '#569f40'), ((-8, 42, -8), (16, 9, 16), '#74c456'), ((-4, 50, -5), (10, 6, 10), '#8ad868'))]; [B('spin2', o, (2, 3, 2), ('glow', '#ffe07a')) for o in ((-14, 30, 6), (12, 33, 9), (6, 29, -14), (-9, 30, -13), (15, 34, -4))]
    elif k in ('door', 'gatearch'):
        a, g_, pn = (('stone', '#4f6058', '#7affc0'), ('gold', '#9ab8a8'), S('portalface', 24, 42, '#0d3a2c', '#9affd0')) if k == 'door' else (MB, G, S('portalface', 24, 42, '#5a48c8', '#ffe9a8'))
        m.pair('root', 'root', (12, 0, -4), (8, 4, 8), a); m.pair('root', 'root', (13, 4, -3), (6, 34, 6), a); m.pair('root', 'root', (12, 38, -4), (8, 4, 8), g_); m.pair('root', 'root', (12, 14, -3.5), (8, 2, 7), g_); B('root', (-20, 42, -4), (40, 6, 8), a); B('root', (-14, 48, -3), (28, 5, 6), a); B('root', (-8, 53, -2), (16, 4, 4), a); B('root', (-21, 41, -4.5), (42, 2, 9), g_); B('root', (-3, 47, -5), (6, 6, 2), g_); B('root', (-2, 48, -5.6), (4, 4, 1), ('glow', '#c6ffd8' if k == 'door' else '#ffe9a8')); B('root', (-12, 0, 0), (24, 42, 0), pn); m.pair('root', 'root', (15, 57 if k == 'door' else 48, -1), (2, 5, 2), g_) if k == 'gatearch' else None
    elif k == 'leviathan':
        prev = 'root'
        for i in range(8): n = f's{i}'; m.bone(n, (0, 2+i*9, 0), prev); s = 14-i; B(n, (-s/2, 2+i*9, -s/2), (s, 10, s), ('scales', '#2f78c8', '#8fe8ff')); B(n, (-s/2+2, 2+i*9, -s/2-1), (s-4, 10, 1), ('plate', '#a8d8e8')); B(n, (-1, 4+i*9, s/2), (2, 7, 4), ('crystal', '#7fe3ff'), (20, 0, 0)); prev = n
        m.bone('head', (0, 74, 0), prev); B('head', (-6, 74, -8), (12, 8, 13), ('scales', '#3f88d8')); B('head', (-4, 74, -17), (8, 6, 9), ('scales', '#3f88d8')); B('head', (-4, 71, -16), (8, 3, 14), ('scales', '#a8d8e8')); m.pair('head', 'head', (5, 78, -6), (2, 2, 3), ('glow', '#fff0a0')); m.pair('head', 'head', (3, 81, -2), (2, 3, 12), ('crystal', '#7fe3ff'), (28, 20, 0), (4, 81, -2)); [m.pair('head', 'head', (6, 70, 0), (10, 14, 0), ('spr', 'finf', 10, 14, '#7fe3ff', '#2f7fe0', True), (0, -30, 0), (6, 77, 0)) for _ in (0,)]; [m.pair('head', 'head', (3, 73, z), (1, 2, 1), ('bone', '#ffffff')) for z in (-16, -13)]
    elif k == 'clock': m.bones[b]['pivot'] = m.bones['spin2']['pivot'] = (0, 24, 0); B('root', (-24, 0, 0), (48, 48, 0), S('clockface', 48, '#1b3b46', '#ffeeb0', '#5fd6c8')); B(b, (-1, 24, -.8), (2, 18, 0), ('gold', '#ffe07a')); B('spin2', (-1.5, 24, -.5), (3, 12, 0), ('gold', '#e8b43c')); B('root', (-2, 22, -1.5), (4, 4, 2), G)
    elif k == 'crystal': [B('root', (x, 0, z), (s, h, s), ('crystal', L), (rx, 0, rz), (x+s/2, 0, z+s/2)) for x, z, s, h, rx, rz in ((-4, -4, 8, 32, 0, 0), (2, -3, 6, 24, 0, 18), (-8, -3, 6, 20, 0, -20), (-3, 2, 5, 18, -20, 0), (-3, -8, 5, 16, 22, 0))]; B('root', (-2, 32, -2), (4, 5, 4), ('crystal', W))
    elif k == 'hole': B(b, (-5, 3, -5), (10, 10, 10), ('void', '#0c0614', '#0c0614', 0, False)); B(b, (-6, 4, -4), (12, 8, 8), ('void', '#0c0614', '#0c0614', 0, False)); B(b, (-4, 2, -4), (8, 12, 8), ('void', '#0c0614', '#0c0614', 0, False)); [B('spin2', (-20, -12, 0), (40, 40, 0), S('ring', 40, r_, c), q, (0, 8, 0)) for r_, c, q in ((17, W, (80, 0, 0)), (12.5, L, (74, 0, 10)))]; B('root', (-10, -2, 0), (20, 20, 0), S('ring', 20, 8.2, W))
    elif k == 'boulder': B(b, (-7, 1, -6), (14, 14, 12), ('stone', '#8a6a4a')); B(b, (-6, 2, -7), (12, 12, 14), ('stone', '#9a7a58')); B(b, (-5, 0, -5), (10, 16, 10), ('stone', '#7a5c40')); B(b, (2, 13, -3), (4, 5, 4), ('crystal', '#ffb454'), (0, 20, -16)); B(b, (-6, 12, 1), (3, 5, 3), ('crystal', '#ffb454'), (0, 10, 20))
    elif k == 'portal': m.bones[b]['pivot'] = m.bones['spin2']['pivot'] = (0, 16, 0); B(b, (-15, 1, -.4), (30, 30, 0), S('ring', 30, 13, W)); B('root', (-11, 1, 0), (22, 30, 0), S('portalface', 22, 30, '#20185a', '#a89aff'))
    elif k == 'aegis': [B('root', (x, 3+(i % 2)*3, abs(x+4)*.12), (9, 20, 1), ('wrap', ('crystal', L, 120), ('emblem', 'creation', '#ffe9a8', 6))) for i, x in enumerate((-24, -14, -4, 6, 16))]; [B('root', (x, 23+(i % 2)*3, abs(x+4)*.12-.5), (9, 2, 2), G) for i, x in enumerate((-24, -14, -4, 6, 16))]
    elif k == 'star': B(b, (-3, 5, -3), (6, 6, 6), ('glow', W)); [B(b, o, s, ('crystal', L)) for o, s in (((-1.5, 11, -1.5), (3, 5, 3)), ((-1.5, 0, -1.5), (3, 5, 3)), ((3, 6.5, -1.5), (5, 3, 3)), ((-8, 6.5, -1.5), (5, 3, 3)), ((-1.5, 6.5, 3), (3, 3, 5)), ((-1.5, 6.5, -8), (3, 3, 5)))]
    elif k == 'bolt': [B('root', (x, y, -1), (3, 14, 3), ('glow', W), (0, 0, r), (x+1, y, 0)) for x, y, r in ((-1, 0, 25), (5, 12, -40), (-4, 23, 30), (3, 35, -20), (-2, 48, 15))]
    elif k == 'island':
        B('root', (-16, 18, -15), (32, 6, 30), GR); B('root', (-13, 11, -12), (26, 8, 24), ('stone', '#9a8f7c')); B('root', (-9, 4, -8), (17, 8, 16), ('stone', '#8a806e')); B('root', (-4, -2, -4), (9, 7, 8), ('stone', '#7a7060')); [m.pair('root', 'root', (7, 26, z), (3, 13, 3), MB) for z in (-10, 5)]; [m.pair('root', 'root', (6, 24, z), (5, 2, 5), G) for z in (-11, 4)]; [m.pair('root', 'root', (6, 39, z), (5, 2, 5), G) for z in (-11, 4)]; B('root', (-12, 41, -12), (24, 3, 21), MT); B('root', (-9, 44, -9), (18, 3, 15), MB); B('root', (-5, 47, -6), (10, 4, 9), ('plate', '#3f8a94', '#e8b43c')); B('root', (-1, 51, -2), (2, 5, 2), G); B('root', (-4, 24, -5), (8, 2, 8), G); B('root', (-2, 27, -3), (4, 6, 4), ('glow', '#ffe9a8')); B('root', (12, 2, -16), (4, 18, 1), ('spr', 'falls', 4, 18)); [B('root', o, s, ('leaves', c)) for o, s, c in (((-15, 24, 6), (6, 6, 6), '#e88ac0'), ((10, 24, 8), (5, 5, 5), '#7ac45a'))]
    elif k == 'temple':
        B('root', (-32, -6, -16), (64, 6, 30), GR); B('root', (-24, -14, -12), (48, 9, 23), ('stone', '#9a8f7c')); B('root', (-13, -22, -8), (26, 9, 15), ('stone', '#8a806e')); B('root', (-26, 0, -12), (52, 3, 24), MT); B('root', (-12, 3, -6), (24, 22, 16), MB); B('root', (-14, 24, -9), (28, 4, 21), MT); B('root', (-9, 28, -5), (18, 12, 13), MB); B('root', (-10, 39, -6), (20, 3, 15), MT); B('root', (-7, 42, -4), (14, 7, 11), ('plate', '#3f8a94', '#e8b43c')); B('root', (-4, 49, -2), (8, 4, 7), ('plate', '#3f8a94', '#e8b43c')); B('root', (-1, 53, 0), (2, 10, 2), G); B('root', (-4, 3, -7), (8, 14, 1), ('glow', '#ffe9a8')); [m.pair('root', 'root', (x, 3, -9), (3, 21, 3), MB) for x in (5, 10)]
        [m.pair('root', 'root', o, s, t) for o, s, t in (((17, 3, -6), (10, 28, 10), MB), ((16, 30, -7), (12, 3, 12), MT), ((18, 33, -5), (8, 10, 8), MB), ((17, 42, -6), (10, 2, 10), G), ((19, 44, -4), (6, 7, 6), ('plate', '#3f8a94', '#e8b43c')), ((21, 51, -2), (2, 7, 2), G), ((20, 12, -7), (4, 9, 1), ('glow', '#8fe8ff')), ((20, 35, -6), (4, 5, 1), ('glow', '#8fe8ff')))]
    elif k == 'spire': B('root', (-9, -4, -9), (18, 5, 18), GR); B('root', (-6, -12, -6), (12, 9, 12), ('stone', '#8a806e')); B('root', (-7, 1, -7), (14, 4, 14), MT); B('root', (-5, 5, -5), (10, 26, 10), MB); B('root', (-6, 30, -6), (12, 3, 12), G); B('root', (-4, 33, -4), (8, 16, 8), MB); B('root', (-5, 48, -5), (10, 2, 10), G); B('root', (-3, 50, -3), (6, 9, 6), ('plate', '#3f8a94', '#e8b43c')); B(b, (-2, 60, -2), (4, 7, 4), ('crystal', '#8fdcff')); [B('root', (-2, y, -5.6), (4, 8, 1), ('glow', '#8fe8ff')) for y in (11, 21)]
    elif k in ('dome', 'storm'): m.vis = (30, 30, 0); c = ('sky', '#0a0a24', '#5a3aa8', 60) if k == 'dome' else ('sky', '#1a2236', '#5a78a8', 900); s = 48; [B('root', o, z, c) for o, z in (((-s/2, 0, -s/2), (s, s, 0)), ((-s/2, 0, s/2), (s, s, 0)), ((-s/2, 0, -s/2), (0, s, s)), ((s/2, 0, -s/2), (0, s, s)), ((-s/2, s, -s/2), (s, 0, s)), ((-s/2, 0, -s/2), (s, 0, s)))]
    elif k == 'hand': B('root', (-3, 0, -2), (6, 12, 4), ('bone', '#d4dccc')); B('root', (-4, 10, -2), (8, 5, 4), ('bone', '#e4e8d8')); [B('root', (x, 15, -1), (1, 7, 2), ('bone', '#d4dccc'), (18, 0, r), (x, 15, 0)) for x, r in ((-4, -12), (-1.5, -3), (1, 4), (3, 13))]; B('root', (4, 10, -1), (1, 6, 2), ('bone', '#d4dccc'), (10, 0, 44), (4, 10, 0))
    elif k == 'shardrock': B(b, (-6, 2, -5), (12, 9, 10), MT, (20, 30, 15)); B(b, (-3, 9, -3), (5, 5, 6), G, (10, 0, 40)); B('spin2', (6, 12, 4), (4, 4, 4), ('stone', '#9a8f7c'), (30, 0, 20)); B('spin2', (-10, 4, -6), (3, 3, 3), MB, (10, 40, 0))
    elif k == 'plaza':  # the floor of heaven: its top is y = 0, so whoever stands on the stage stands on it. Open towards -z, where the camera is.
        ST = lambda c: ('stone', c)
        B('root', (-42, -5, -42), (84, 5, 84), ('tiles', '#a9a0cc', '#e8b43c')); B('root', (-24, -5.6, -56), (48, 5, 112), ('tiles', '#8f86b8', '#e8b43c')); B('root', (-56, -5.6, -24), (112, 5, 48), ('tiles', '#8f86b8', '#e8b43c')); B('root', (-25, -7, -58), (50, 3, 116), G); B('root', (-58, -7, -25), (116, 3, 50), G); B('root', (-44, -7, -44), (88, 3, 88), G)
        B('root', (-46, -14, -40), (92, 8, 80), ST('#9a8f7c')); B('root', (-34, -14, -50), (68, 8, 100), ST('#9a8f7c')); B('root', (-34, -24, -30), (66, 11, 58), ST('#8a806e')); B('root', (-22, -34, -20), (40, 11, 38), ST('#7a7060')); B('root', (-10, -44, -9), (18, 11, 17), ST('#6e6456'))
        [B('root', (-30, .05, -1), (60, .3, 2), ('glow', '#ffd98a'), (0, r, 0), (0, 0, 0)) for r in (0, 45, 90, 135)]; [B('root', (-4, -.5, 26), (8, 1.1, 3), G, (0, r, 0), (0, 0, 0)) for r in range(0, 360, 20)]; B('root', (-6, 0, -6), (12, .7, 12), G); B('root', (-4, 0, -4), (8, 1, 8), ('glow', '#fff0c0'))
        for i, (x, z, h) in enumerate(((-52, 0, 30), (52, 0, 30), (-42, 30, 38), (42, 30, 26), (-22, 50, 46), (22, 50, 46))):
            B('root', (x-5, -4, z-5), (10, 5, 10), MT); B('root', (x-3, 1, z-3), (6, h, 6), MB); B('root', (x-4, 3, z-4), (8, 2, 8), G)
            if h > 28: B('root', (x-5, h+1, z-5), (10, 3, 10), MT); B('root', (x-4, h+4, z-4), (8, 2, 8), G); B(b, (x-2, h+7, z-2), (4, 5, 4), ('glow', '#8fe8ff'))
        B('root', (-27, 47, 45), (54, 5, 10), MT); B('root', (-20, 52, 46), (40, 3, 8), G); B('root', (-4, 47, 43), (8, 8, 2), ('glow', '#ffe9a8'))
    elif k == 'field':  # a plain in heaven that has been fought over. Top at y = 0; size 5 makes it 40 blocks long and 24 deep.
        ST = lambda c: ('stone', c); m.vis = (24, 12, 0)
        B('root', (-64, -5, -30), (128, 5, 60), ('tiles', '#8a7a6a', '#5a4a40')); B('root', (-54, -5.4, -38), (108, 5, 76), ('tiles', '#75675a', '#4a3c34')); B('root', (-58, -12, -34), (116, 8, 68), ST('#6a5c50')); B('root', (-44, -20, -26), (88, 9, 52), ST('#5e5248')); B('root', (-26, -30, -16), (52, 11, 32), ST('#50463e'))
        [B('root', (x, .06, z), (w, .1, 1.2), ('glow', '#ff7a2a'), (0, r, 0), (x, 0, z)) for x, z, w, r in ((-40, -8, 18, 24), (-22, 10, 14, -30), (4, -14, 20, 12), (26, 8, 16, -18), (38, -12, 12, 40), (-8, 18, 16, 6))]
        for x, z, h, r in ((-46, 26, 26, 4), (-28, 32, 14, -10), (-6, 33, 34, 0), (16, 32, 10, 16), (34, 30, 30, -3), (50, 24, 18, 9), (-58, 8, 20, -6), (59, 6, 24, 5)): B('root', (x-4, -1, z-4), (8, 4, 8), MT); B('root', (x-2.5, 3, z-2.5), (5, h, 5), MB, (0, 0, r), (x, 3, z))
        [B('root', (x, -.5, z), (s_, s_*.6, s_), ST('#9a8f7c'), (r, r*2, r), (x, 0, z)) for x, z, s_, r in ((-34, -20, 5, 14), (-14, 26, 6, 30), (10, 24, 4, 50), (24, -22, 5, 22), (44, -16, 6, 70), (-52, -14, 7, 8))]
    elif k == 'ruin': B('root', (-9, 0, -4), (18, 5, 8), ('stone', '#8a806e')); B('root', (-9, 5, -4), (7, 14, 7), ('stone', '#9a8f7c')); B('root', (3, 5, -3), (5, 7, 6), ('stone', '#8a806e')); B('root', (-10, 18, -5), (9, 3, 9), MT); B('root', (0, 0, -9), (6, 5, 5), MB, (0, 30, 10), (0, 0, -9)); B('root', (-14, 0, 2), (5, 3, 6), MB, (0, -20, 0), (-14, 0, 2))
    elif k == 'pillar': B('root', (-6, 0, -6), (12, 4, 12), ('stone', L)); B('root', (-4, 4, -4), (8, 40, 8), ('rune', '#8a8a9a', W)); B('root', (-6, 44, -6), (12, 4, 12), ('stone', L)); B('spin2', (-2, 50, -2), (4, 6, 4), ('crystal', W))
    elif k == 'slab': B('root', (-16, -6, -16), (32, 6, 32), ('tiles', '#c8c0e0', '#e8b43c')); B('root', (-12, -12, -12), (24, 7, 24), ('stone', '#9a8f7c')); B('root', (-6, -18, -6), (12, 7, 12), ('stone', '#7a7060'))
    return m
def all_models():
    ms = {'god_'+k: god(k) for k in GODS}; ms['silence'] = silence(); ms['colossus'] = colossus(); ms['dragon'] = dragon(); ms['thornwolf'] = wolf(); ms['golem'] = golem()
    for k in ('hollow', 'hollow_knight', 'shade', 'choirling'): ms[k] = hollow(k)
    for k in TURNED: ms['turned_'+k] = god(k, True)
    ms['turned_herald'] = hollow('hollow_knight', True); ms['turned_warden'] = colossus(True); ms['turned_umbraxis'] = dragon(True); ms['turned_silence'] = silence(True)
    for k in ARMY: ms[k] = soldier(k)
    for k in FOLLOWERS: ms['follower_'+k] = follower(k)
    for k in LOOKS: ms['follower_'+k] = folk(k)
    for k in AUTH: ms['regalia_'+k] = regalia(k)
    for k in HELD: ms['held_'+k] = held(k)
    import beings; new = beings.build(); ms.update(new)
    for k, c in RISEN.items(): ms['turned_'+k] = beings.risen(k, c)
    for k in FXK:
        if k not in skyart.SKIES: ms['fx_'+k] = fx(k)
    return ms
def solid(p):  # the same picture without see-through pixels
    from PIL import Image
    i = Image.open(p+'.png').convert('RGBA'); i.putalpha(i.getchannel('A').point(lambda a: 255 if a else 0)); i.save(p+'_solid.png')
def build():
    ms = all_models(); groups = {}
    for k, m in ms.items():
        for b in m.bones.values(): b['cubes'] = [c for c in b['cubes'] if c['m']]
        m.declash(); m.pack(); m.paint(f'{RP}/textures/gs/entity/{k}.png'); k.startswith('held_') and solid(f'{RP}/textures/gs/entity/{k}'); groups.setdefault('gods' if k.startswith('god_') else 'regalia' if k.startswith('regalia_') else 'held' if k.startswith('held_') else 'fx' if k.startswith('fx_') else 'followers' if k.startswith('follower_') or k in ARMY else 'turned' if k.startswith('turned_') else 'people' if k.startswith(('citizen_', 'rival_')) else 'creatures', []).append(m.geo())
    for k in skyart.SKIES: groups['fx'].append(skyart.build(f'{RP}/textures/gs/entity/fx_{k}.png', f'gs.fx_{k}', k))
    os.makedirs(f'{RP}/models/entity', exist_ok=True)
    for g, l in groups.items(): json.dump({'format_version': '1.16.0', 'minecraft:geometry': l}, open(f'{RP}/models/entity/gs_{g}.geo.json', 'w'), separators=(',', ':'))
    return ms
