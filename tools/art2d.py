"""2D art: ability icons, item sprites, HUD glyph font, particle atlas, armour, blocks, UI theme."""
import math, os, random, zlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from content import *
import pix
from pix import Cv
SS = 8
def hx(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def mix(a, b, t): return tuple(a[i]+(b[i]-a[i])*t for i in range(3))
def save(im, p): os.makedirs(os.path.dirname(p), exist_ok=True); im.save(p, optimize=True)
def rng(*k): return random.Random(zlib.crc32('|'.join(map(str, k)).encode()))

# --- icon mini-language, 32x32 grid.  op|args|tone ; tone 0..1 maps to the authority palette
def draw_ops(ops, n=32):
    tone = Image.new('L', (n*SS, n*SS), 0); mask = Image.new('L', tone.size, 0); dt, dm = ImageDraw.Draw(tone), ImageDraw.Draw(mask)
    s = n*SS/32
    for op in ops.split(';'):
        op = op.strip()
        if not op: continue
        k, rest = op[0], op[1:].split('|'); a = [float(x) for x in rest[0].replace(',', ' ').split()]; t = int(255*float(rest[1])) if len(rest) > 1 else 255
        def both(f): f(dt, t); f(dm, 255 if t else 0)
        if k == 'L':
            w, p = a[0], [(a[i]*s, a[i+1]*s) for i in range(1, len(a), 2)]
            both(lambda d, c: (d.line(p, fill=c, width=int(w*s), joint='curve'), [d.ellipse([x-w*s/2, y-w*s/2, x+w*s/2, y+w*s/2], fill=c) for x, y in (p[0], p[-1])]))
        elif k == 'P': both(lambda d, c: d.polygon([(a[i]*s, a[i+1]*s) for i in range(0, len(a), 2)], fill=c))
        elif k == 'C': both(lambda d, c: d.ellipse([(a[0]-a[2])*s, (a[1]-a[2])*s, (a[0]+a[2])*s, (a[1]+a[2])*s], fill=c))
        elif k == 'E': both(lambda d, c: d.ellipse([(a[0]-a[2])*s, (a[1]-a[3])*s, (a[0]+a[2])*s, (a[1]+a[3])*s], fill=c))
        elif k == 'O': both(lambda d, c: d.ellipse([(a[0]-a[2])*s, (a[1]-a[2])*s, (a[0]+a[2])*s, (a[1]+a[2])*s], outline=c, width=int(a[3]*s)))
        elif k == 'A': both(lambda d, c: d.arc([(a[0]-a[2])*s, (a[1]-a[2])*s, (a[0]+a[2])*s, (a[1]+a[2])*s], a[3], a[4], fill=c, width=int(a[5]*s)))
        elif k == 'S':
            x, y, R, r, m, rot = a; p = []
            for i in range(int(m)*2):
                q = math.radians(rot)+math.pi*i/m; u = R if i % 2 == 0 else r; p.append(((x+math.sin(q)*u)*s, (y-math.cos(q)*u)*s))
            both(lambda d, c: d.polygon(p, fill=c))
    return tone.resize((n, n), Image.BOX), mask.resize((n, n), Image.BOX)
BOLT = 'P 19 2 8 18 15 18 12 30 25 12 17 12 21 2'
IC = {
 'spear': 'L 2 5 27 22 10|.6;P 29 3 18 8 24 14|1;L 1 10 26 6 22|1;L 1 18 27 24 22 23 28|.8', 'dash': f'{BOLT}|1;L 1.5 2 10 8 10|.6;L 1.5 1 17 7 17|.6;L 1.5 3 24 9 24|.6',
 'storm': 'C 11 11 6|.5;C 19 9 7|.6;C 24 13 5|.5;P 6 12 28 12 26 17 7 17|.5;P 17 16 11 24 15 24 13 31 21 22 17 22 20 16|1;L 1 24 19 22 25|.9', 'cage': 'O 16 16 13 2|.6;L 2 9 5 9 27|1;L 2 16 3 16 29|1;L 2 23 5 23 27|1;S 16 16 6 2 4 0|1',
 'hammer': 'O 16 7 6 1.5|.6;S 16 7 5 2 6 0|.8;P 18 10 10 20 15 20 12 31 22 18 17 18 21 10|1;L 1.5 5 29 27 29|.6', 'crown': f'P 4 12 9 18 12 8 16 15 20 8 23 18 28 12 26 22 6 22|1;L 1.5 7 25 25 25|.6;C 16 5 2|1;L 1 10 28 13 31|.8;L 1 22 28 19 31|.8',
 'whip': 'L 3 5 28 11 23 9 16 16 12 24 14 27 7|1;L 1.5 8 29 16 22 14 17 20 16|.6;C 27 5 3|.9', 'dive': 'P 16 30 10 18 2 6 13 11 16 4 19 11 30 6 22 18|1;P 16 27 13 18 16 10 19 18|.5', 'wall': 'P 3 28 5 12 8 18 11 6 15 16 18 4 21 15 25 8 27 18 29 28|1;P 8 28 10 18 13 24 17 13 20 23 24 28|.55',
 'meteor': 'C 21 22 6|1;C 22 23 3|.5;L 3 5 3 16 16|.7;L 2 12 3 20 14|.5;L 2 4 11 14 20|.5', 'burst': 'S 16 16 14 6 8 0|.7;S 16 16 9 4 8 22|1;C 16 16 3|.4', 'sun': 'S 16 16 15 9 12 0|.6;C 16 16 9|1;C 14 14 4|.8',
 'orb': 'C 16 16 11|.6;C 16 16 8|.8;C 12 12 3|1;O 16 16 14 1.2|.7', 'whirl': 'A 16 16 13 0 250 3|.6;A 16 16 9 90 340 3|.8;A 16 16 5 180 70 3|1', 'wave': 'P 2 28 4 16 12 6 22 6 28 12 22 11 18 15 20 21 30 28|.8;P 6 28 9 18 15 12 14 20 18 28|1', 'bubble': 'O 16 14 12 2|1;C 12 10 2.5|1;E 16 17 3 5|.6;C 16 10 2.4|.6;C 26 28 2|.8;C 21 30 1.2|.8',
 'rain': 'C 11 9 6|.6;C 20 8 6|.7;P 6 10 26 10 25 14 7 14|.6;L 2 9 18 7 23|1;L 2 16 18 14 25|1;L 2 23 18 21 23|1;L 2 13 27 12 30|.8', 'leviathan': 'L 5 8 30 10 20 20 18 21 9 13 6|.8;P 14 2 5 6 13 11|1;C 12 6 1.2|.1;P 20 5 26 2 24 9|.6;P 22 14 29 13 23 19|.6;L 1.5 2 30 30 30|.6',
 'thorn': 'P 6 29 9 6 13 29|1;P 13 29 18 2 21 29|.8;P 20 29 26 11 28 29|1;L 1.5 3 29 30 29|.5', 'root': 'L 3 16 2 15 12 8 20 5 29|.8;L 3 15 12 17 21 15 30|1;L 3 15 11 23 19 27 28|.8;L 1.5 8 20 12 26|.6;L 1.5 23 19 20 25|.6', 'flower': 'C 16 7 5|1;C 24 13 5|1;C 21 22 5|1;C 11 22 5|1;C 8 13 5|1;C 16 15 4.5|.4', 'cloud': 'C 10 16 7|.6;C 20 13 8|.8;C 23 20 6|.6;C 14 21 6|.8;C 12 14 1.5|1;C 20 18 2|1;C 17 11 1.2|1',
 'paw': 'E 16 21 7 6|1;E 7 13 3 4|.8;E 13 7 3 4.5|.8;E 20 7 3 4.5|.8;E 26 13 3 4|.8', 'tree': 'L 4 16 30 16 16|.4;C 16 10 8|.8;C 9 14 5|1;C 23 14 5|1;C 16 6 4|1;L 2 16 29 8 31|.4;L 2 16 29 24 31|.4', 'beam': 'P 2 26 26 2 30 6 6 30|.6;P 3 28 28 3 29 4 4 29|1;S 26 6 6 2 4 0|1', 'prism': 'P 16 3 29 26 3 26|.7;P 16 9 23 23 9 23|1;L 1.5 1 16 10 18|.9;L 1.5 22 18 31 14|.9;L 1.5 22 20 31 21|.6',
 'shield': 'P 16 2 28 6 27 18 16 30 5 18 4 6|.7;P 16 6 24 9 23 17 16 25 9 17 8 9|1;L 2 16 8 16 23|.5;L 2 10 13 22 13|.5', 'sigil': 'O 16 16 14 1.5|.8;S 16 16 12 5 3 0|1;S 16 16 12 5 3 60|.6;C 16 16 3|1', 'flare': 'S 16 16 15 3 4 0|1;S 16 16 11 3 4 45|.7;C 16 16 4|1', 'sunrise': 'C 16 22 8|1;P 0 22 32 22 32 32 0 32|0;L 2 2 24 30 24|.7;L 2 6 28 26 28|.5;L 2 16 3 16 10|.8;L 2 5 9 9 13|.8;L 2 27 9 23 13|.8;L 2 2 18 5 19|.8;L 2 30 18 27 19|.8',
 'tendril': 'L 3 4 30 8 18 4 10 11 3|.8;L 3 16 30 14 18 18 11 16 2|1;L 3 28 30 24 18 28 10 21 3|.8', 'swap': 'P 4 10 18 10 18 5 28 12 18 19 18 14 4 14|1;P 28 20 14 20 14 15 4 22 14 29 14 24 28 24|.6', 'eclipse': 'C 16 16 13|.9;C 19 14 11|.15', 'cloak': 'P 16 2 25 9 28 30 21 26 16 31 11 26 4 30 7 9|.7;E 16 11 5 6|.1;C 14 11 1|1;C 18 11 1|1',
 'mark': 'E 16 16 14 8|.6;C 16 16 6|1;C 16 16 2.5|.1;L 1.5 16 3 16 6|.8;L 1.5 7 5 9 8|.8;L 1.5 25 5 23 8|.8', 'eclipse2': 'S 16 16 15 11 16 0|.8;C 16 16 11|.1;O 16 16 11 1|1', 'cleave': 'A 14 18 13 270 60 5|1;A 14 18 8 280 50 3|.7;L 2 4 28 12 20|.5', 'charge': 'P 2 8 14 8 14 3 30 16 14 29 14 24 2 24 8 16|1;P 8 12 17 12 17 9 26 16 17 23 17 20 8 20 11 16|.6',
 'banner': 'L 2.5 8 2 8 31|.5;P 9 4 28 4 24 11 28 18 9 18|1;S 16 11 4.5 2 4 0|.5', 'swords': 'P 7 1 10 1 10 16 8.5 20 7 16|.9;L 2 5 4 12 4|.5;P 15 7 18 7 18 24 16.5 29 15 24|1;L 2 13 10 20 10|.5;P 23 2 26 2 26 17 24.5 21 23 17|.9;L 2 21 5 28 5|.5', 'taunt': 'P 5 4 27 4 27 20 18 20 12 28 12 20 5 20|1;L 3 16 7 16 13|.3;C 16 17 1.7|.3', 'muster': 'L 2.5 5 27 27 5|1;L 2.5 27 27 5 5|1;L 2 16 2 16 30|.7;L 2 2 16 30 16|.7;C 16 16 4|.4',
 'crack': 'P 15 1 19 9 14 14 20 20 15 25 18 31 11 26 14 20 9 14 14 9|1;L 1.5 19 9 26 7|.7;L 1.5 9 14 3 13|.7;L 1.5 20 20 28 23|.7', 'pillar': 'P 9 29 9 9 23 9 23 29|.7;P 6 4 26 4 26 9 6 9|1;L 1.5 13 11 13 28|.4;L 1.5 19 11 19 28|.4;P 4 29 28 29 28 31 4 31|1', 'crystal': 'P 16 1 23 10 20 30 12 30 9 10|1;P 16 1 16 30 12 30 9 10|.6;P 5 14 9 20 8 30 3 30 2 20|.8;P 27 14 30 20 29 30 24 30 23 20|.8', 'boulder': 'P 9 5 21 3 29 12 27 24 17 30 6 26 3 14|.7;P 11 8 19 7 22 13 14 17|1;L 1.5 14 17 13 25|.3;L 1.5 22 13 27 16|.3',
 'fort': 'P 3 30 3 8 8 8 8 12 13 12 13 8 19 8 19 12 24 12 24 8 29 8 29 30|.8;P 12 30 12 21 16 17 20 21 20 30|.2;L 1.2 3 17 29 17|.5', 'quake': 'O 16 22 14 2|.5;O 16 22 9 2|.75;P 16 2 21 14 18 14 22 28 10 28 14 14 11 14|1', 'scythe': 'L 2.5 8 30 22 4|.5;P 23 3 14 2 5 7 1 16 8 10 16 9 21 9|1', 'hands': 'L 3 9 30 9 16|1;L 2 9 18 5 10|1;L 2 9 18 9 7|1;L 2 9 18 13 9|1;L 3 23 30 23 20|.7;L 2 23 21 19 13|.7;L 2 23 21 23 11|.7;L 2 23 21 27 13|.7',
 'wisp': 'P 10 2 15 10 14 17 7 17 5 10|1;C 10 14 4.5|1;P 24 8 28 15 26 21 21 21 20 15|.8;C 24 18 4|.8;P 13 18 17 25 15 30 10 30 9 25|.6;C 12.5 27 3.5|.6', 'door': 'P 7 30 7 8 16 2 25 8 25 30|.6;P 11 30 11 11 16 7 21 11 21 30|.15;L 1.5 16 7 16 30|1;C 14 20 1|1', 'skull': 'C 16 13 10|1;P 10 20 22 20 21 28 11 28|1;C 12 14 3|.1;C 20 14 3|.1;P 16 17 18 21 14 21|.1;L 1 14 24 14 28|.2;L 1 18 24 18 28|.2', 'gate': 'O 16 14 12 2.5|1;P 6 14 10 14 10 31 6 31|1;P 22 14 26 14 26 31 22 31|1;L 2 16 10 16 31|.6;L 1.5 13 14 13 31|.4;L 1.5 19 14 19 31|.4',
 'double': 'C 12 8 5|.5;P 5 28 7 14 17 14 19 28|.5;C 21 9 5|1;P 14 30 16 15 26 15 28 30|1', 'tether': 'C 6 7 4|1;C 26 7 4|1;C 16 27 4|1;L 1.8 6 7 26 7|.6;L 1.8 26 7 16 27|.6;L 1.8 16 27 6 7|.6', 'ring': 'O 16 16 11 1|.4;C 16 4 3.5|1;C 27 13 3.5|1;C 23 26 3.5|1;C 9 26 3.5|1;C 5 13 3.5|1;C 16 16 3|.6', 'ghost': 'P 7 29 7 13 10 6 16 3 22 6 25 13 25 29 21 25 16 30 11 25|.9;C 13 13 2|.1;C 19 13 2|.1',
 'exchange': 'P 11 28 2 18 2 12 6 9 11 13 16 9 16 18|1;P 21 28 30 18 30 12 26 9 21 13 17 9 17 18|.5;A 16 9 8 200 340 2|.8', 'choir': 'C 16 6 4|1;C 7 11 3.5|.7;C 25 11 3.5|.7;P 11 24 13 12 19 12 21 24|1;P 3 27 4 16 10 16 11 27|.7;P 21 27 22 16 28 16 29 27|.7;L 2 4 30 28 30|.5',
 'fold': 'P 3 5 16 3 16 29 3 27|.6;P 16 3 29 8 29 24 16 29|1;L 1.5 20 10 26 22|.2;L 1.5 6 22 12 9|.2', 'portal': 'E 9 16 6 13|.9;E 9 16 3.5 10|.15;E 24 16 6 13|.9;E 24 16 3.5 10|.15', 'lens': 'O 16 16 8 2|1;A 16 16 13 200 340 2|.6;A 16 16 13 20 160 2|.6;C 16 16 3|1;C 28 9 2|.8;C 4 23 2|.8', 'rend': 'P 2 26 14 13 18 10 30 5 19 17 13 20|1;L 1.2 6 30 28 14|.5;L 1.2 3 18 22 4|.5', 'banish': 'P 16 1 26 12 20 12 20 20 12 20 12 12 6 12|1;L 2 10 24 22 24|.7;L 2 12 28 20 28|.5',
 'star': 'S 16 16 15 5 4 0|1;S 16 16 8 4 4 45|.6;C 5 6 1.5|.8;C 27 7 1.2|.8;C 26 27 1.5|.8;C 6 26 1.2|.8', 'turret': 'S 16 7 6 2.5 5 0|1;S 7 22 6 2.5 5 0|.8;S 25 22 6 2.5 5 0|.8;L 1 16 7 7 22 25 22 16 7|.5', 'bridge': 'A 16 26 13 180 360 3|.7;P 1 11 31 11 31 15 1 15|1;L 1.5 7 15 7 20|.6;L 1.5 16 13 16 14|.6;L 1.5 25 15 25 20|.6', 'threads': 'L 1.5 2 4 12 14 20 10 30 22|1;L 1.5 2 14 12 18 22 18 30 6|.7;L 1.5 2 26 10 20 20 26 30 14|.9;C 16 16 3|1', 'golem': 'P 10 3 22 3 22 11 10 11|1;P 6 12 26 12 24 23 8 23|.7;P 2 12 6 12 6 25 2 25|.9;P 26 12 30 12 30 25 26 25|.9;P 9 23 14 23 14 30 9 30|.8;P 18 23 23 23 23 30 18 30|.8;C 16 17 2.5|1;C 13 7 1.2|.1;C 19 7 1.2|.1',
 'aegis': 'P 16 2 28 9 28 23 16 30 4 23 4 9|.5;P 16 6 24.5 11 24.5 21 16 26 7.5 21 7.5 11|1;P 16 11 20 13.5 20 18.5 16 21 12 18.5 12 13.5|.4', 'genesis': 'O 16 16 14 1.5|.6;O 16 9 7 1.5|.9;O 10 20 7 1.5|.9;O 22 20 7 1.5|.9;C 16 16 3|1', 'fist': 'P 7 10 25 10 27 15 25 24 10 24 6 19|1;L 1.4 12 10 12 17|.4;L 1.4 17 10 17 17|.4;L 1.4 22 10 22 17|.4;L 1.8 3 4 7 8|.7;L 1.8 16 1 16 6|.7;L 1.8 29 4 25 8|.7;L 1.8 4 28 8 25|.6', 'ray': 'C 6 16 5|1;P 8 12 31 7 31 25 8 20|.7;P 8 14.5 31 13 31 19 8 17.5|1', 'rings': 'O 16 16 5 2|1;O 16 16 10 2|.75;O 16 16 15 2|.5', 'core': 'C 16 16 6|.1;O 16 16 7 1.5|1;S 16 16 15 7 5 10|.6;C 16 16 5|.2;C 14 14 1.5|1',
 'pact': 'P 16 2 24 15 25 21 22 27 16 30 10 27 7 21 8 15|1;L 2 12 16 20 24|.3;L 2 20 16 12 24|.3', 'end': 'S 16 16 15.5 7 10 0|.6;S 16 16 11 6 10 18|.8;C 16 16 6|1', 'needle': 'P 29 3 13 16 16 19|1;L 1.5 14 18 8 22 12 27 5 30 2 24|.6;C 24 8 1|.2', 'dice': 'P 16 2 28 8 28 22 16 30 4 22 4 8|.6;P 16 2 28 8 16 15 4 8|1;C 16 8 1.6|.1;C 9 16 1.4|.1;C 9 22 1.4|.1;C 20 20 1.4|.1;C 24 17 1.4|.1;C 22 23 1.4|.1', 'omen': 'P 16 3 29 26 3 26|.5;E 16 18 7 4|1;C 16 18 2.3|.1;L 1.5 16 28 16 31|.7;L 1.5 8 28 6 31|.7;L 1.5 24 28 26 31|.7', 'scissors': 'L 2.5 9 24 25 3|1;L 2.5 23 24 7 3|.8;O 7 26 4.5 2|.6;O 25 26 4.5 2|.6',
 'shift': 'C 12 16 9|.5;C 20 16 9|.5;P 16 8 19 12 20 16 19 20 16 24 13 20 12 16 13 12|1', 'fatecut': 'L 1.3 3 2 5 30|.7;L 1.3 9 2 11 30|.7;L 1.3 16 2 16 30|.7;L 1.3 23 2 21 30|.7;L 1.3 29 2 27 30|.7;P 1 21 31 9 30 12 2 24|1', 'echo': 'L 3 6 28 14 4|1;L 2.5 13 28 21 4|.65;L 2 20 28 28 4|.35', 'rewind': 'A 17 17 11 300 220 3|1;P 3 6 14 5 9 15|1;L 2 17 10 17 17 22 20|.6', 'stasis': 'O 16 16 13 2|.7;L 2.5 11 10 11 22|1;L 2.5 21 10 21 22|1', 'haste': 'P 3 6 14 16 3 26|.6;P 11 6 22 16 11 26|.8;P 19 6 30 16 19 26|1',
 'hourglass': 'P 7 3 25 3 17 16 25 29 7 29 15 16|.7;P 11 6 21 6 16 13|1;P 16 20 22 28 10 28|1;L 2 5 3 27 3|.5;L 2 5 29 27 29|.5', 'clock': 'O 16 16 14 2.5|1;L 2 16 16 16 6|1;L 2 16 16 23 20|.7;C 16 16 2|1;L 1.5 16 3 16 5|.5;L 1.5 27 16 29 16|.5;L 1.5 3 16 5 16|.5;L 1.5 16 27 16 29|.5', 'bolt': 'E 20 12 9 9|.5;C 21 11 6|.05;O 21 11 6.5 1.3|1;L 2.5 3 29 14 18|.7;L 1.5 2 21 10 16|.5;L 1.5 11 30 16 22|.5', 'vanish': 'P 16 3 21 8 19 12 24 16 22 30 16 27 10 30 8 16 13 12 11 8|.5;L 1.3 4 6 8 10|1;L 1.3 28 6 24 10|1;L 1.3 3 22 7 21|1;L 1.3 29 22 25 21|1;C 16 16 3|.05',
 'hole': 'E 16 16 15 6|.8;C 16 16 8|1;C 16 16 6.5|.02;P 1 16 31 16 28 20 16 22 4 20|.6;C 16 14 6|.02', 'devour': 'P 3 5 29 5 26 13 22 9 19 13 16 9 13 13 10 9 6 13|1;P 3 27 29 27 26 19 22 23 19 19 16 23 13 19 10 23 6 19|1;C 16 16 2.2|.6', 'unmake': 'C 13 18 10|.8;P 14 4 32 4 32 22 20 16|0;P 20 6 25 6 25 11 20 11|1;P 26 12 29 12 29 15 26 15|.8;P 23 1 26 1 26 4 23 4|.7;P 28 5 31 5 31 8 28 8|.5', 'silence': 'C 16 16 14|.25;O 16 16 14 1.5|1;L 2 8 16 24 16|1;C 16 16 5|.02;O 16 16 5 1|.8',
}
def tones(c):
    p, q, d = map(pix.pal, c); return [d[1], (d[3]*.45+q[1]*.55), q[2], q[3], (q[4]*.4+p[3]*.6), p[4], p[6]]
def bevel(T, M):
    """quantised tone map: painted tone + one lit edge up-left, one shaded edge down-right. No gradients, no noise."""
    n = len(M); P = np.pad(M, 1); up, lf, dn, rt = P[:-2, 1:-1], P[1:-1, :-2], P[2:, 1:-1], P[1:-1, 2:]; t = np.select([T < .18, T < .42, T < .68, T < .88], [0, 2, 3, 4], 4)
    t = t+((~up | ~lf) & (t > 0)).astype(int)-((~dn | ~rt) & (t > 0) & up & lf).astype(int); inner = up & lf & dn & rt & (T >= .88) & (np.add.outer(range(n), range(n)) < n*.95); return np.clip(t+inner, 0, 6)
def sprite(ops, c, n=32, outline=True, seed='x', shade=0):
    tone, mask = draw_ops(ops, n); T, M = np.array(tone)/255., np.array(mask)/255.; T = np.where(M > .05, T/np.maximum(M, .05), 0); m = M > .46; K = np.array(tones(c)); out = np.zeros((n, n, 4)); out[m] = np.c_[K[bevel(T, m)[m]], np.full(m.sum(), 255)]
    if outline:
        nb = np.zeros_like(m); P = np.pad(m, 1)
        for v in (P[:-2, 1:-1], P[2:, 1:-1], P[1:-1, :-2], P[1:-1, 2:]): nb |= v
        e = nb & ~m; out[e] = (*(pix.pal(c[2])[1]*.8), 255); br = e & P[:-2, 1:-1]; out[br] = (*(pix.pal(c[2])[0]*.7), 255)
    return Image.fromarray(out.clip(0, 255).astype('uint8'), 'RGBA')
def ability_icon(ab, c, ult=False):
    n = 32; o = np.zeros((n, n, 4)); P_, Q, D = map(pix.pal, c); y, x = np.mgrid[0:n, 0:n]; o[1:31, 1:31] = (*D[2], 255); q = abs(x-15.5)+abs(y-15.5); o[(q < 17)] = (*(D[3]*.75+Q[2]*.25), 255); o[(q < 10)] = (*(D[3]*.5+Q[2]*.5), 255)
    def fr(i, c1, c2): o[i, i:n-i] = o[i:n-i, i] = (*c1, 255); o[n-1-i, i:n-i] = o[i:n-i, n-1-i] = (*c2, 255)
    g = pix.pal('#e8b43c'); fr(0, D[1]*.6, D[0]*.6); fr(1, *((g[5], g[2]) if ult else (Q[4], Q[2]))); fr(2, *((g[3], g[1]) if ult else (D[1], D[1])))
    for a, b in ((0, 0), (0, 31), (31, 0), (31, 31)): o[a, b] = 0
    if ult:
        for a in (1, 28):
            for b in (1, 28): o[a:a+3, b:b+3] = (*g[4], 255); o[a+1, b+1] = (*P_[5], 255)
    im = Image.fromarray(o.clip(0, 255).astype('uint8'), 'RGBA'); im.alpha_composite(sprite(IC[ab['icon']], c, 24, seed=ab['id']), (4, 4)); return im
# --- items
W = {
 'spear': 'L 2 3 29 22 10|.35;P 30 2 19 7 25 13|1;P 19 7 17 13 13 11|.7;P 25 13 19 15 21 19|.7;L 1 6 23 9 26|.9', 'sword': 'P 29 2 30 6 14 21 11 18 26 3|1;P 28 4 13 20 11 18|.6;L 2.4 7 15 17 25|.75;L 2.6 9 23 4 28|.3;C 4 28 2|.9', 'trident': 'L 2 3 29 18 14|.4;L 2 13 11 21 19|.8;P 13 12 15 4 17 12|1;P 17 14 29 2 20 17|1;P 20 18 28 16 20 20|1',
 'staff': 'L 2.4 4 29 20 13|.35;L 2 20 13 18 6 23 3 29 5 29 12 24 15|.7;C 23.5 9 3.6|1;L 1.2 9 21 12 24|.8', 'dagger': 'P 27 3 28 7 16 20 12 16 23 4|1;P 26 5 14 18 12 16|.5;L 2.2 9 14 18 23|.7;L 2.8 11 21 6 26|.3;C 5 27 1.8|.9', 'axe': 'L 2.4 5 29 24 6|.35;P 14 6 22 2 30 10 26 18 22 14 18 10|1;P 14 6 18 10 17 14 11 10|.6;P 26 18 22 14 19 16 22 21|.6', 'hammer': 'L 3 4 29 18 14|.35;P 14 8 20 2 30 12 24 18|.8;P 14 8 17 5 27 15 24 18|.55;L 1.4 17 7 25 15|1',
 'scythe': 'L 2.2 4 30 25 6|.35;P 28 4 18 1 8 5 3 13 12 8 20 8 26 9|1;P 26 9 20 8 12 8 6 11 14 6 22 5|.6', 'glaive': 'L 2.2 3 29 19 13|.35;P 18 10 22 3 30 1 29 9 22 15|1;P 19 11 24 5 29 2 23 13|.6;P 14 13 19 18 15 20 12 17|.7', 'greatsword': 'P 30 2 30 8 16 23 9 16 24 2|1;P 29 3 13 20 9 16|.6;P 22 6 25 9 19 13|.25;L 3 6 14 18 26|.7;L 2.8 9 23 4 28|.3', 'rapier': 'P 30 2 14 19 12 17|1;O 11 21 5 1.7|.8;L 2.2 9 23 4 28|.35;C 11 21 1.5|1',
 'egg': 'E 16 17 10 13|.75;E 14 13 5 7|1;P 8 19 12 16 16 20 20 16 25 19 24 23 20 20 16 24 12 20 8 23|.35', 'flute': 'L 4 5 27 27 5|.8;L 1.4 8 22 25 5|1;C 12 20 1.4|.1;C 16 16 1.4|.1;C 20 12 1.4|.1;C 6 26 3|1;P 24 4 30 2 28 8|1', 'treat': 'P 5 14 12 6 24 8 28 17 20 27 9 25|.7;P 8 14 13 9 22 11 24 16 15 14|1;C 13 20 1.6|.3;C 20 20 1.6|.3', 'pearl': 'C 16 16 12|.7;C 14 14 7|1;C 11 11 2.5|1;A 16 16 13 30 150 2|.4', 'ember_': 'P 16 2 22 12 26 20 21 29 11 29 6 20 11 13 13 17|.6;P 16 11 20 20 18 27 13 27 11 21|1', 'second': 'O 16 16 13 2|1;C 16 16 9|.4;L 1.8 16 16 16 9|1;L 1.8 16 16 21 18|1;C 16 16 1.8|1', 'ash': 'P 5 28 9 18 14 21 17 12 22 19 27 28|.7;C 11 11 2|1;C 20 6 1.8|1;C 15 4 1.2|.8;P 9 28 14 23 19 25 23 28|1', 'titanbone': 'C 7 21 4|1;C 11 25 4|.8;C 21 7 4|1;C 25 11 4|.8;L 6 10 22 22 10|.9;L 1.2 13 21 21 13|.4',
 'shard': 'P 16 2 23 11 20 28 14 30 9 13|1;P 16 2 14 30 9 13|.6;P 22 18 27 21 24 28 21 27|.8', 'ingot': 'P 6 14 20 9 28 14 26 21 12 26 4 20|.6;P 6 14 20 9 28 14 14 19|1;L 1 14 19 12 26|.3', 'fragment': 'P 13 3 22 7 19 15 26 19 18 29 12 22 6 24 9 12|.5;P 13 3 19 15 12 22 9 12|.85;L 1 13 3 19 15 12 22|1', 'core': 'O 16 16 13 2|.6;C 16 16 9|.8;S 16 16 9 3 4 20|1;C 16 16 3|1', 'silk': 'E 16 16 9 12|.7;L 1.2 8 11 24 14|1;L 1.2 7 15 25 18|1;L 1.2 8 19 24 22|1;P 9 3 23 3 21 7 11 7|.4;P 9 29 23 29 21 25 11 25|.4;L 1 24 14 30 24 27 30|1',
 'testkit': 'P 3 11 29 11 29 28 3 28|.55;P 3 11 29 11 29 15 3 15|.9;A 16 10 6 180 360 2.4|.8;P 13 14 19 14 19 19 13 19|1;C 9 22 2.2|1;C 16 23.5 2.2|1;C 23 22 2.2|1',
 'interface': 'P 16 1 29 9 29 23 16 31 3 23 3 9|.45;P 16 5 25.5 11 25.5 21 16 27 6.5 21 6.5 11|.12;L 1.4 10 12 22 12|1;L 1.4 10 16 19 16|.8;L 1.4 10 20 21 20|.8;C 16 1.5 1.6|1;C 16 30.5 1.6|1', 'focus': 'O 16 13 10 2.2|.8;S 16 13 9 2.6 4 0|1;S 16 13 6 2 4 45|.6;C 16 13 2.2|1;P 13 23 19 23 16 31|.7', 'artifact': 'P 16 2 27 10 24 25 16 30 8 25 5 10|.45;P 16 6 22 12 20 23 16 26 12 23 10 12|.7;L 1.3 16 6 16 26|.15;L 1.3 10 14 22 14|.15;C 16 14 2.6|1',
 'ring': 'O 16 19 10 3|.8;P 16 2 22 7 19 13 13 13 10 7|1;P 16 2 16 13 13 13 10 7|.6', 'lantern': 'A 16 7 5 180 360 2|.5;P 8 9 24 9 22 12 10 12|.4;P 10 12 22 12 24 25 8 25|.7;E 16 19 4 5|1;P 7 25 25 25 23 29 9 29|.4', 'letter': 'P 5 4 23 3 27 27 9 29|.9;L 1 9 10 21 9|.3;L 1 10 14 22 13|.3;L 1 10 18 20 17|.3;C 21 23 3.4|.1;C 21 23 2|.6', 'bell': 'P 16 3 21 6 23 17 27 23 5 23 9 17 11 6|.7;L 2 5 24 27 24|1;C 16 27 2.6|.4;L 1.3 11 9 21 19|.05', 'key': 'O 9 9 6.5 2.6|1;L 2.6 13 13 26 26|.8;L 2.4 21 21 25 17|.8;L 2.4 26 26 30 22|.8;C 9 9 1.8|.7', 'horn': 'P 2 7 6 4 13 13 20 17 27 14 31 19 29 27 21 27 12 22 6 15|.7;P 4 6 6 4 13 13 20 17 27 14 28 16 20 20 12 16|1;E 29 20.5 2.6 7|.25;L 2 12 11 8 18|.35;L 2 21 16 19 26|.35;C 4 6 2|1;L 1.3 10 20 14 29|.9;L 1.3 14 29 21 27|.9', 'nectar': 'P 13 3 19 3 19 9 24 16 24 26 20 30 12 30 8 26 8 16 13 9|.35;P 10 18 22 18 22 25 19 28 13 28 10 25|1;L 2.4 12 3 20 3|.6;C 14 22 1.2|1'}
def pal(c, dark=None): c = hx(c); return ('#%02x%02x%02x' % tuple(map(int, mix(c, (255,)*3, .15))), '#%02x%02x%02x' % tuple(map(int, mix(c, (0,)*3, .3))), dark or '#%02x%02x%02x' % tuple(map(int, mix(c, (10, 5, 30), .75))))

def weapon_icon(w, c):
    """16x hand-held icon on the vanilla diagonal: grip bottom-left, head top-right"""
    p, q, d = c; v = Cv(16, 16); G = '#e0a838'; WD = '#7a5232'; ln = lambda *a, **k: v.line(*a, **k)
    if w in ('sword', 'dagger', 'greatsword', 'rapier'):
        L = {'sword': 13, 'dagger': 10, 'greatsword': 14, 'rapier': 14}[w]; wd = {'sword': 2, 'dagger': 2, 'greatsword': 4, 'rapier': 1}[w]
        for i in range(5, L+1):
            for k in range(-(wd//2), (wd+1)//2+(wd == 1)*0):
                x, y = i+max(0, k), 15-i-min(0, k)*-1
                v.px(i+(k if k > 0 else 0), 15-i-(-k if k < 0 else 0), p if abs(k) < 2 else q, 5 if k < 0 else 3 if k == 0 else 2)
        if w != 'rapier': [v.px(i, 15-i, q, 3) for i in range(5, L-2)]
        for i in (-2, -1, 0, 1, 2) if w != 'greatsword' else (-3, -2, -1, 0, 1, 2, 3): v.px(4+i, 11+i, G, 5 if i < 0 else 3 if i < 2 else 2)
        v.px(4, 11, q, 5); [v.px(3-i, 12+i, WD, 3-i % 2) for i in range(2)]; v.px(1, 14, G, 4); v.px(2, 14, G, 2); v.px(1, 13, G, 5)
    else:
        ln([(1, 14), (11, 4)], WD, 4); [v.px(1+i, 15-i, WD, 1) for i in range(1, 11)]; v.px(1, 14, G, 4); v.px(9, 6, G, 4); v.px(10, 6, G, 2)
        S_ = {'spear': ['....ab', '..abb.', '.abbc.', 'dbbc..', '.dc...'], 'staff': ['..dd..', '.daab.', 'dabbcd', 'dbbcc.', '.dcc..', '...d..'], 'trident': ['...a.a', '.a.b.b', '..ab.b', 'a.dbbc', '.bbd..', 'a..c..'], 'glaive': ['...aab', '..abbc', '.abbc.', 'abbc..', 'dbc...', '.d....'],
              'axe': ['.aab...', 'abbbb..', 'abbbdc.', '.abd.cc', '..dbccc', '...bcc.', '....c..'], 'hammer': ['..ab...', '.abbb..', 'abbbdb.', '.bbdbbb', '..dbbbc', '...bbc.', '....c..'], 'scythe': ['..aabbb', '.abbbbd', 'abb..db', 'ab..d.c', 'b......', 'b......']}[w]
        x0 = 16-len(S_[0]); [v.px(x0+i-(w in ('scythe',)), y, {'a': p, 'b': p, 'c': q, 'd': G}[ch], {'a': 6, 'b': 4, 'c': 2, 'd': 4}[ch]) for y, r in enumerate(S_) for i, ch in enumerate(r) if ch != '.']
    m = v.o[..., 3] > 0; P_ = np.pad(m, 1); e = (P_[:-2, 1:-1] | P_[2:, 1:-1] | P_[1:-1, :-2] | P_[1:-1, 2:]) & ~m; v.o[e] = (*(pix.pal(d)[1]*.7), 255); return Image.fromarray(v.o.clip(0, 255).astype('uint8'), 'RGBA')
def build_items():
    tex = {}
    def put(k, im): save(im, f'{RP}/textures/gs/items/{k}.png'); tex['gs_'+k] = {'textures': f'textures/gs/items/{k}'}
    for k, a in AUTH.items():
        put('regalia_'+k, sprite(W['focus'], a['c'], 16))
        for i, ab in enumerate(a['ab']): put('sigil_'+ab['id'], ability_icon(ab, a['c'], i == 5))
    for k, m in {**MATERIALS, **RELICS}.items(): put(k, sprite(W[m[1]], pal(m[2]), 16))
    # weapons: the same drawing the 3D model is cut from; woken ones get a rim of light, then a burning one
    import arms3d; from models import HELD
    for k, (_, c) in HELD.items(): b, t_ = (k[:-2], int(k[-1])) if k[-2:] in ('_2', '_3') else (k, 1); put(k, arms3d.icon(b, c, t_))
    AS = {'helmet': ['................', '................', '....TTTTTTTT....', '...TaaabbbbcT...', '..Taabbbbbbbcc..', '..TabbbbbbbbcT..', '..Taabbggbbbcc..', '..TTTTTggTTTTT..', '..Tab.TggT.bcT..', '..Tab..TT..bcT..', '..Tab......bcT..', '..Tbb......ccT..', '..TTT......TTT..'],
      'chestplate': ['................', '..TTT......TTT..', '.TaabT....TbbcT.', '.aabbbTTTTbbbcc.', '.abbbbbbbbbbbcc.', '.abbTbbggbbTbcc.', '.TTT.TbggbT.TTT.', '.....aTggTc.....', '....aabTTbcc....', '....abbbbbbc....', '....aTTTTTTc....', '....abbbbbbc....', '....aabbbbcc....', '....TTTTTTTT....'],
      'leggings': ['................', '...TTTTTTTTTT...', '...aabbggbbcc...', '...TTTTggTTTT...', '...aabbbbbbcc...', '...aabbccbbcc...', '...aabc..abcc...', '...aabc..abcc...', '...TTTT..TTTT...', '...aabc..abcc...', '...aabc..abcc...', '...aabc..abcc...', '...abbc..abbc...', '...TTTT..TTTT...'],
      'boots': ['................', '................', '................', '..TTTTT..TTTTT..', '..aabbc..aabbc..', '..aabbc..aabbc..', '..TgTTT..TTTgT..', '..aabbc..aabbc..', '..aabbc..aabbc..', '.Taabbc..aabbcT.', '.aaabbc..aabbcc.', '.aabbbc..abbbcc.', '.TTTTTT..TTTTTT.']}
    for k, m in ARMOR.items():
        for p, rows in AS.items():
            o = np.zeros((16, 16, 4)); pix.stamp(o, rows, {'a': (m[1], 5), 'b': (m[1], 4 if k == 'silence' else 3), 'c': (m[1], 2), 'T': (m[2], 4), 'g': (m[3], 5)}); q = o[..., 3] > 0; P_ = np.pad(q, 1); e = (P_[:-2, 1:-1] | P_[2:, 1:-1] | P_[1:-1, :-2] | P_[1:-1, 2:]) & ~q; o[e] = (*(pix.pal(m[2])[0]*.6), 255); put(f'{k}_{p}', Image.fromarray(o.clip(0, 255).astype('uint8'), 'RGBA'))
    o = np.zeros((16, 16, 4)); pix.stamp(o, ['.......GG.......', '......GkkG......', '....GGdccdGG....', '...GddddddddG...', '..GdhHHHHHHhdG..', '..GdhccccccHdG..', '..GdHddddddHdG..', '.GkdHccccddHdkG.', '.GkdHddddddHdkG.', '..GdHcccccdHdG..', '..GdHddddddHdG..', '..GdhHHHHHHhdG..', '...GddddddddG...', '....GGdccdGG....', '......GkkG......', '.......GG.......'], {'G': ('#e8b43c', 4), 'k': ('#7fe3ff', 6), 'd': ('#10244a', 3), 'H': ('#4fc8ff', 3), 'h': ('#c8f4ff', 5), 'c': ('#9ff0ff', 5)}); put('system_interface', Image.fromarray(o.clip(0, 255).astype('uint8'), 'RGBA'))
    return tex

def build_armor():
    for k, (nm, base, trim, gem, _) in ARMOR.items():
        for layer in (1, 2):
            im = np.zeros((32, 64, 4))
            def box(u, v, w, h, d, m, dec=None):
                for f, x0, y0, ww, hh in (('up', u+d, v, w, d), ('down', u+d+w, v, w, d), ('east', u, v+d, d, h), ('north', u+d, v+d, w, h), ('west', u+d+w, v+d, d, h), ('south', u+2*d+w, v+d, w, h)):
                    o = getattr(pix, m[0])(f, ww, hh, pix.R(k, u, f), *m[1:]); (dec and f == 'north') and pix.DEC[dec[0]](o, ww, hh, None, *dec[1:]); im[y0:y0+hh, x0:x0+ww] = o
            P_ = ('plate', base, trim, 'bt')
            if layer == 1:
                box(0, 0, 8, 8, 8, P_); im[12:16, 9:15] = 0; im[10:12, 11:13] = [*pix.pal(gem)[5], 255]; im[8, 11:13] = [*pix.pal(gem)[6], 255]; im[11, 8:16] = np.where(im[11, 8:16] > 0, [*pix.pal(trim)[4], 255], 0)
                box(16, 16, 8, 12, 4, P_, ('plate', base, trim, gem)); box(40, 16, 4, 12, 4, P_); im[26:32, 40:56] = 0; im[25, 40:56] = [*pix.pal(trim)[3], 255]; box(0, 16, 4, 12, 4, P_); im[20:25, 0:16] = 0; im[25, 0:16] = [*pix.pal(trim)[4], 255]; im[16:20, 0:8] = 0
            else: box(0, 16, 4, 12, 4, ('plate', base, trim, 't')); im[29:32, 0:16] = 0; im[28, 0:16] = [*pix.pal(trim)[3], 255]; box(16, 16, 8, 12, 4, P_); im[20:27, 16:40] = 0; im[27, 16:40] = [*pix.pal(trim)[4], 255]
            save(Image.fromarray(im.clip(0, 255).astype('uint8'), 'RGBA'), f'{RP}/textures/gs/armor/{k}_{layer}.png')

# --- glyph fonts. In game one texel of a glyph sheet is one text pixel, and a line of text is 10 pixels high.
# glyph_E1 (16 px cells): icons 11 px tall in rows 2-12, so they sit level with the words and never touch the lines above and below.
# glyph_E2 (32 px cells): portraits for the dialogue box, which leaves three lines of room for them.
GL, MISCOPS = {}, {}
def build_glyphs(portraits):
    C = 16; sh = Image.new('RGBA', (C*16, C*16)); n = [0]; Z = 11
    def put(name, im, y=2): i = n[0]; sh.alpha_composite(im, (i % 16*C, i//16*C+y)); GL[name] = chr(0xE100+i); n[0] += 1
    AI = {'thunder': 'dash', 'fire': 'dive', 'water': 'wave', 'nature': 'tree', 'light': 'flare', 'darkness': 'eclipse', 'war': 'muster', 'earth': 'crystal', 'death': 'scythe', 'soul': 'ghost', 'space': 'star', 'creation': 'genesis', 'destruction': 'end', 'fate': 'omen', 'time': 'clock', 'void': 'hole'}
    for k, a in AUTH.items(): put('a_'+k, sprite(IC[AI[k]], a['c'], Z))
    RC = ['#9a9a9a', '#ffffff', '#8fe06a', '#7fdcff', '#5a8aff', '#ff9ae8', '#ffb030', '#ff5a5a', '#a05aff', '#ffe95a']
    for i, c in enumerate(RC):
        ops = f'S 16 16 {8+i*.7} {4+i*.3} {3+i} 0|1;' + ('O 16 16 13 1.5|.6;' if i > 2 else '') + ('L 1.5 4 28 28 28|.7;' if i > 4 else '') + ('P 8 6 11 1 16 5 21 1 24 6|.9;' if i > 6 else '') + f'C 16 16 {2+i*.2}|.4'
        put(f'r_{i+1}', sprite(ops, pal(c), Z))
    MISC = {'energy': ('P 18 2 8 18 15 18 13 30 24 13 17 13 21 2|1', '#7fe3ff'), 'heart': ('P 16 29 3 16 3 9 8 5 13 6 16 10 19 6 24 5 29 9 29 16|1;C 10 11 2|.6', '#ff5a6a'), 'xp': ('S 16 16 14 6 5 0|1', '#b8ff7a'), 'quest': ('P 6 3 22 3 26 7 26 29 6 29|.9;L 2 11 11 21 11|.3;L 2 11 16 21 16|.3;L 2 11 21 17 21|.3', '#ffe0a0'), 'faith': ('P 13 29 13 14 16 3 19 14 19 29|1;P 9 29 9 18 13 14 13 29|.7;P 19 29 19 14 23 18 23 29|.7', '#ffd9a0'),
     'realm': ('P 3 29 3 14 7 14 7 9 12 9 16 2 20 9 25 9 25 14 29 14 29 29|.8;P 13 29 13 20 19 20 19 29|.1', '#d8c8ff'), 'sword': (W['sword'], '#d8e4f0'), 'shield': (IC['shield'], '#9ab8d8'), 'gear': ('S 16 16 15 11 8 0|.8;C 16 16 9|.8;C 16 16 4|0', '#b0b8c0'), 'skip': ('P 4 6 16 16 4 26|1;P 15 6 27 16 15 26|1;L 2.5 28 6 28 26|1', '#ffffff'),
     'lock': ('P 6 14 26 14 26 29 6 29|.8;A 16 14 7 180 360 3|.6;C 16 21 2.4|.1', '#909090'), 'check': ('L 4 5 17 13 25 27 7|1', '#7aff8a'), 'skull': (IC['skull'], '#e8e8e8'), 'book': ('P 4 6 15 9 15 28 4 25|1;P 28 6 17 9 17 28 28 25|.7', '#c89a6a'), 'coin': ('C 16 16 12|.8;C 16 16 9|1;S 16 16 6 2 4 0|.5', '#9fe8ff'), 'food': ('E 16 18 12 8|.8;L 1.5 10 13 8 18|.4;L 1.5 16 12 14 18|.4;L 1.5 22 13 20 18|.4', '#e0a860'),
     'people': (IC['choir'], '#c8d8f0'), 'star': (IC['star'], '#fff0a0'), 'warn': ('P 16 2 30 28 2 28|1;L 3 16 11 16 18|.1;C 16 23 1.8|.1', '#ffb030'), 'map': ('P 3 6 11 3 21 7 29 4 29 26 21 29 11 25 3 28|.9;L 1.3 11 3 11 25|.3;L 1.3 21 7 21 29|.3;C 25 12 2|.1', '#d8c8a0'), 'eye': (IC['mark'], '#ff9a9a'), 'ult': (IC['crown'], '#ffd447')}
    MISCOPS.update(MISC)
    for k, (o, c) in MISC.items(): put(k, sprite(o, pal(c), Z))
    # bars: pips of 16 x 7 pixels, each filled in quarters - energy (cyan), health (red), xp (green), ultimate (gold)
    for nm, c in (('e', '#4fc8ff'), ('h', '#ff4a5a'), ('x', '#a0f060'), ('u', '#ffd447')):
        for q in range(5):
            im = Image.new('RGBA', (16, 7), (14, 18, 38, 235)); K = pix.pal(c); fw = q*4
            for x in range(16): im.putpixel((x, 0), (58, 74, 112, 255)); im.putpixel((x, 6), (6, 8, 18, 255))
            for x in range(fw):
                for y in range(1, 6): im.putpixel((x, y), (*map(int, K[(6, 5, 4, 3, 2)[y-1]]), 255))
            if 0 < q < 4: [im.putpixel((fw-1, y), (*map(int, K[6]), 255)) for y in range(1, 6)]
            put(f'b{nm}_{q}', im, 4)
    while n[0] % 16: n[0] += 1
    for k, im in portraits.items(): put('p_'+k, im.resize((12, 12), Image.LANCZOS))
    save(sh, f'{RP}/font/glyph_E1.png')
    big = Image.new('RGBA', (512, 512))
    for i, (k, im) in enumerate(portraits.items()):
        f = Image.new('RGBA', (32, 32), (12, 10, 26, 255)); f.alpha_composite(im.resize((32, 32), Image.LANCZOS)); a = next((x for x in AUTH.values() if x['god'] == k), None); d = ImageDraw.Draw(f); d.rectangle([0, 0, 31, 31], outline=tuple(map(int, pix.pal('#d8a83c')[3]))); d.line([0, 0, 31, 0], fill=tuple(map(int, pix.pal('#d8a83c')[5]))); d.line([0, 0, 0, 31], fill=tuple(map(int, pix.pal('#d8a83c')[5])))
        big.alpha_composite(f, (i % 16*32, i//16*32)); GL['P_'+k] = chr(0xE200+i)
    save(big, f'{RP}/font/glyph_E2.png')

# --- particles: 256x256 atlas, 32px cells (8x8) + sigils 512x512, 128px (4x4) + tall bolts
CELL = {}
def build_particles():
    at = Image.new('RGBA', (256, 256)); idx = [0]
    def put(name, im): i = idx[0]; at.paste(im, (i % 8*32, i//8*32)); CELL[name] = (i % 8*32, i//8*32); idx[0] += 1
    def radial(f):
        a = np.zeros((16, 16, 4), 'uint8')
        for y in range(16):
            for x in range(16): q = max(0, min(1, f(math.hypot(x-7.5, y-7.5)/7.6, math.atan2(y-7.5, x-7.5)))); a[y, x] = (255, 255, 255, (0, 70, 140, 210, 255)[min(4, int(q*4.6))])
        return Image.fromarray(a, 'RGBA').resize((32, 32), Image.NEAREST)
    put('glow', radial(lambda r, a: max(0, 1-r)**1.6)); put('spark', radial(lambda r, a: max(0, 1-r*(.6+6*abs(math.sin(a*2)))) + (max(0, .25-r))*3)); put('ring', radial(lambda r, a: max(0, 1-abs(r-.85)*9))); put('disc', radial(lambda r, a: 1 if r < .6 else (1-r)/.4))
    def white(ops): t, m = draw_ops(ops, 16); M = np.array(m)/255.; T = np.where(M > .05, np.array(t)/255./np.maximum(M, .05), 0); k = M > .42; o = np.zeros((16, 16, 4), 'uint8'); o[k] = np.c_[np.repeat(np.array([110, 150, 175, 200, 225, 245, 255])[bevel(T, k)[k]][:, None], 3, 1), np.full(k.sum(), 255)]; return Image.fromarray(o, 'RGBA').resize((32, 32), Image.NEAREST)
    G = {'star': 'S 16 16 15 3 4 0|1;C 16 16 3|1', 'leaf': 'P 16 2 25 12 24 22 16 30 8 22 7 12|.7;L 1.3 16 5 16 30|1', 'petal': 'E 16 16 6 12|.8;E 14 14 3 7|1', 'flame': 'P 16 1 21 9 26 17 24 26 16 31 8 26 6 17 12 12|.7;P 16 11 20 19 19 26 16 29 12 26 12 20|1', 'drop': 'P 16 2 24 17 24 23 16 30 8 23 8 17|.7;C 13 21 3|1', 'bubble': 'O 16 16 13 2|.8;C 11 11 2.5|1', 'feather': 'P 26 3 28 9 18 22 9 27 8 22 14 10|.8;L 1.3 4 30 25 6|1', 'skull': 'C 16 13 10|1;P 10 20 22 20 21 28 11 28|1;C 12 14 3|0;C 20 14 3|0', 'cube': 'P 16 3 28 9 28 23 16 29 4 23 4 9|.5;P 16 3 28 9 16 15 4 9|1;P 16 15 28 9 28 23 16 29|.75', 'shard': 'P 16 1 23 13 17 31 10 16|.8;P 16 1 17 31 10 16|1', 'smoke': 'C 12 14 8|.5;C 20 13 8|.6;C 17 21 9|.5', 'blade': 'P 16 1 19 6 19 23 13 23 13 6|1;L 2 9 24 23 24|.6;L 2.4 16 24 16 30|.4', 'slash': 'A 16 22 18 205 335 3|1;A 16 23 17 220 320 2|.7',
     'rune1': 'L 2.4 9 28 9 4 23 12 9 18|1', 'rune2': 'L 2.4 16 3 16 29|1;L 2.4 8 11 24 11|1;L 2.4 8 20 24 20|1', 'rune3': 'O 16 16 9 2.4|1;L 2.4 16 2 16 30|1', 'rune4': 'L 2.4 7 5 25 27|1;L 2.4 25 5 7 27|1;L 2.4 5 16 27 16|1', 'rune5': 'L 2.4 16 4 26 16 16 28 6 16 16 4|1;C 16 16 2.5|1', 'rune6': 'L 2.4 8 28 8 6 16 14 24 6 24 28|1', 'hand': 'P 16 2 19 17 16 20 13 17|1;C 16 17 3|1', 'tick': 'P 14 4 18 4 18 28 14 28|1', 'thread': 'L 1.4 1 20 9 12 16 18 24 10 31 15|1', 'rock': 'P 9 5 21 3 29 12 27 24 17 30 6 26 3 14|.5;P 11 8 19 7 22 13 14 17|.8', 'ember': 'P 16 6 25 16 16 26 7 16|1', 'face': 'E 16 15 9 12|.6;C 12 13 2|0;C 20 13 2|0;E 16 21 3 2|0'}
    for k, o in G.items(): put(k, white(o))
    save(at, f'{RP}/textures/gs/particle/atlas.png')
    # sigils, one per authority
    S = Image.new('RGBA', (1024, 1024)); r256 = 256
    for i, (k, a) in enumerate(AUTH.items()):
        im = Image.new('L', (512, 512)); d = ImageDraw.Draw(im); R = rng('sig', k); cx = 256
        def poly(n, r, rot=0, w=8, step=1):
            p = [(cx+math.sin(rot+2*math.pi*j*step/n)*r, cx-math.cos(rot+2*math.pi*j*step/n)*r) for j in range(n+1)]; d.line(p, fill=255, width=w, joint='curve')
        ring = lambda r, w=7: d.ellipse([cx-r, cx-r, cx+r, cx+r], outline=255, width=w)
        ring(248, 9); ring(222, 4)
        for j in range(24+R.randrange(16)):
            q = 2*math.pi*j/(24+i); d.line([cx+math.sin(q)*226, cx-math.cos(q)*226, cx+math.sin(q)*(244), cx-math.cos(q)*244], fill=255, width=6)
        style = {'thunder': [(6, 210, 0, 2), (3, 120, 0, 1)], 'fire': [(8, 210, 0, 3)], 'water': [(5, 210, 0, 1), (5, 130, .6, 1)], 'nature': [(7, 210, 0, 3)], 'light': [(12, 210, 0, 5)], 'darkness': [(4, 210, 0, 1), (4, 210, .78, 1)], 'war': [(4, 210, 0, 1), (8, 130, 0, 3)], 'earth': [(4, 210, .78, 1), (6, 130, 0, 1)], 'death': [(3, 210, 0, 1), (3, 210, math.pi, 1), (5, 90, 0, 2)], 'soul': [(9, 210, 0, 2)], 'space': [(10, 210, 0, 3)], 'creation': [(6, 210, 0, 1), (6, 210, 0, 2)], 'destruction': [(5, 210, 0, 2), (5, 100, math.pi, 2)], 'fate': [(11, 210, 0, 4)], 'time': [(12, 200, 0, 1), (12, 110, 0, 1)], 'void': [(3, 210, 0, 1), (3, 210, .7, 1), (3, 210, 1.4, 1)]}[k]
        for (n_, r_, ro, st) in style:
            if n_ % st == 0 and st > 1:
                for q in range(st): poly(n_//st, r_, ro+2*math.pi*q/n_)
            else: poly(n_, r_, ro, step=st)
        ring(76, 7)
        core = sprite(IC[{'thunder': 'dash', 'fire': 'dive', 'water': 'wave', 'nature': 'flower', 'light': 'flare', 'darkness': 'eclipse', 'war': 'muster', 'earth': 'crystal', 'death': 'skull', 'soul': 'ghost', 'space': 'star', 'creation': 'genesis', 'destruction': 'burst', 'fate': 'mark', 'time': 'clock', 'void': 'hole'}[k]], ('#ffffff',)*3, outline=False)
        im.paste(core.split()[3].resize((120, 120), Image.NEAREST), (196, 196))
        g = np.array(im.resize((128, 128), Image.BOX)); hard = g > 95; P_ = np.pad(hard, 1); nb = P_[:-2, 1:-1] | P_[2:, 1:-1] | P_[1:-1, :-2] | P_[1:-1, 2:]; al = np.where(hard, 255, np.where(nb, 80, 0)).repeat(2, 0).repeat(2, 1)
        o = np.full((r256, r256, 4), 255, 'uint8'); o[..., 3] = al.clip(0, 255); S.paste(Image.fromarray(o, 'RGBA'), (i % 4*256, i//4*256)); CELL['sig_'+k] = (i % 4*256, i//4*256)
    save(S, f'{RP}/textures/gs/particle/sigils.png')

BLOCKS = {}
def build_blocks():
    I = pix.img; F = 'north'
    def put(name, o): save(Image.fromarray(o.clip(0, 255).astype('uint8'), 'RGBA'), f'{RP}/textures/gs/blocks/{name}.png'); BLOCKS['gs_'+name] = {'textures': f'textures/gs/blocks/{name}'}; return o
    def veins(t, name, n=2):
        r = pix.R('v', name)
        for _ in range(n):
            x, y = int(r.integers(1, 14)), int(r.integers(1, 5))
            for _ in range(int(r.integers(4, 8))): t[y % 16, x % 16] -= 1; x += int(r.choice([1, 1, 0])); y += 1
        for _ in range(4): x, y = r.integers(1, 13), r.integers(1, 15); t[y, x:x+2] += 1
        return t
    def brick(name, c, mortar):
        t = np.full((16, 16), 3); o = None
        for row in range(4):
            y = row*4; off = 0 if row % 2 else 4
            for x in range(16):
                q = (x+off) % 8; t[y, x] = 4; t[y+2, x] = 3 if q not in (1, 2) else 2; t[y+3, x] = -9
                if q == 7: t[y:y+3, x] = -9
                if q == 0: t[y:y+2, x] = 5
        for x, y in ((2, 1), (10, 5), (5, 9), (13, 13)): t[y, x] = 2
        o = I(np.where(t < 0, 2, t), c); o[t < 0] = [*pix.pal(mortar)[2], 255]; return put(name, o)
    brick('celestial_brick', '#e8e2d4', '#b8ab98'); brick('void_brick', '#3a2a58', '#160c26')
    def framed(name, c, trim, body=None):
        o = I(veins(np.full((16, 16), 3), name), c) if body is None else body
        T = np.full((16, 16), -1); T[0], T[:, 0] = 5, 5; T[15], T[:, 15] = 2, 2; T[0, 15] = T[15, 0] = 3; e = T >= 0; o[e] = I(np.maximum(T, 0), trim)[e]; o[1, 1:15] = I(np.full((1, 14), 1), c)[0]; o[1:15, 1] = I(np.full((1, 14), 1), c)[0]
        for a in (0, 14):
            for b_ in (0, 14): o[a:a+2, b_:b_+2] = [*pix.pal(trim)[4], 255]; o[a, b_] = [*pix.pal(trim)[6], 255]
        return put(name, o)
    CEL, GO = '#e8e2d4', '#dcA436'
    framed('celestial_tile', CEL, GO); framed('void_tile', '#2c1e48', '#9a62e6')
    t = np.tile(np.array([1, 3, 5, 4, 3, 2, 1, 3, 5, 4, 3, 2, 1, 3, 4, 2]), (16, 1)); put('celestial_pillar', I(t, CEL)); y, x = np.mgrid[0:16, 0:16]; q = np.maximum(abs(x-7.5), abs(y-7.5)); framed('celestial_pillar_top', CEL, GO, I(np.where(q < 2, 2, np.where(q < 4, 5, np.where(q < 5, 2, 4))), CEL))
    q = abs(x-7.5)+abs(y-7.5); framed('celestial_lamp', '#ffe9a8', GO, I(np.where(q < 4, 6, np.where(q < 7.5, 5, np.where(q < 11, 4, 3))), '#ffe08a'))
    t = np.full((16, 16), 3)
    for r_ in range(4):
        for c_ in range(-1, 5): x0 = c_*4+(r_ % 2)*2; [t.__setitem__((r_*4+j, i), v_) for j, row in enumerate(('5443', '4332', '3322', '1111')) for k, v_ in enumerate(map(int, row)) for i in (x0+k,) if 0 <= i < 16]
    put('celestial_roof', I(t, '#3f8a94'))
    t = np.full((16, 16), 3); t[:2] = 5; t[2] = 2; t[13] = 1; t[14:] = 2; t[14] = 4; pat = ['..##....', '.#..#...', '#.##.#..', '#.#..#.#', '#..##..#', '.#....#.', '..####..']
    for j, row in enumerate(pat): t[4+j, [i for i, ch in enumerate(row*2) if ch == '#']] = 5; t[5+j, [i for i, ch in enumerate(row*2) if ch == '#' and t[5+j, i] == 3]] = 1
    put('celestial_trim', I(t, GO))
    def panel(name, ops, c, base, trim): o = framed(name, base, trim); s_ = np.array(sprite(ops, c, 12)).astype(float); m = s_[..., 3] > 0; o[2:14, 2:14][m] = s_[m]; return put(name, o)
    A = ('#8fe8ff', '#dcb44c', '#6a4a10'); panel('altar_top', IC['sigil'], A, CEL, GO); panel('altar_top_spent', IC['sigil'], ('#8a8a80', '#77776c', '#444440'), '#a8a498', '#77776c'); panel('altar_side', 'P 16 3 24 16 16 29 8 16|1;P 16 10 19 16 16 22 13 16|.6', A, CEL, GO)
    o = framed('lore_tablet', '#7a8296', '#4a5268'); G = ['##.#.##.#.', '..........', '#.###.#.##', '..........', '.##.#.###.', '..........', '###.##.#..']
    for j, row in enumerate(G):
        for i, ch in enumerate(row):
            if ch == '#': o[4+j, 3+i] = [*pix.pal('#7fe3ff')[4 if (i+j) % 3 else 5], 255]; o[5+j, 3+i] = [*pix.pal('#7a8296')[1], 255]
    put('lore_tablet', o); panel('temple_heart', IC['sun'], ('#ffe9a8', '#ff9a4a', '#7a3a10'), CEL, '#e8833a'); panel('forge_top', IC['hammer'], ('#ffd98a', '#c87a30', '#4a2408'), '#5a5460', '#c87a30'); panel('gate_core', IC['portal'], ('#c8d0ff', '#6a5aff', '#1a1450'), CEL, '#6a5aff')
    t = np.full((16, 16), 4); t[(x+y) % 8 < 2] = 5; o = I(t, '#ffe08a', 120); o[0], o[-1], o[:, 0], o[:, -1] = [[*pix.pal('#ffe9a8')[6], 235]]*4; put('light_bridge', o)
    # v3: lamps for darker places, hearts, seals and the crystals of the four worlds
    q = abs(x-7.5)+abs(y-7.5); LP = lambda c: I(np.where(q < 4, 6, np.where(q < 7.5, 5, np.where(q < 11, 4, 3))), c)
    framed('void_lamp', '#b48aff', '#5a3a9a', LP('#b48aff')); framed('ember_lamp', '#ff9a3c', '#4a3a44', LP('#ff9a3c'))
    panel('town_heart', IC['sun'], ('#ffe9a8', '#e8833a', '#7a3a10'), '#8a7a68', '#dcb44c'); panel('soul_altar_top', IC['sigil'], ('#ffd0f0', '#b48aff', '#3a1a5a'), '#4a3a68', '#dcb44c'); panel('soul_altar_side', IC['portal'], ('#d8b8ff', '#8a5ae0', '#2a1040'), '#4a3a68', '#dcb44c'); panel('dungeon_gate', IC['portal'], ('#ff9a8a', '#c83a3a', '#3a0a14'), '#4a4654', '#9a62e6'); panel('rift_core', IC['portal'], ('#b8fff0', '#3aa8c8', '#0a2a40'), '#3a4868', '#8fdcff')
    t = np.full((16, 16), 3); t[(x+y) % 8 < 3] = 5; t[(x-y) % 8 < 2] = 4; o = I(t, '#b06aff', 150); o[0], o[-1], o[:, 0], o[:, -1] = [[*pix.pal('#e0b8ff')[6], 240]]*4; put('dungeon_seal', o)
    t = np.full((16, 16), 3); t[((x+np.round(2*np.sin(y*.8))).astype(int)) % 7 < 2] = 5; t[y % 8 == 2] = 6; put('sky_glass', I(t, '#5ab8f0', 150))
    def crystal(name, c, rock):
        r = pix.R('cr', name); o = I(veins(np.full((16, 16), 3), name), rock)
        for cx, cy, h in ((3, 13, 8), (8, 14, 12), (12, 12, 7), (6, 9, 5), (13, 6, 4)):
            for j in range(h):
                for i in range(-1, 2):
                    if j == h-1 and i: continue
                    yy, xx = cy-j, cx+i
                    if 0 <= yy < 16 and 0 <= xx < 16: o[yy, xx] = [*pix.pal(c)[(5, 6, 4)[i+1] if j < h-2 else 7 if len(pix.pal(c)) > 7 else 6], 90]
        return put(name, o)
    crystal('tide_crystal', '#5fe0ff', '#d8cca0'); crystal('ember_crystal', '#ff8a2a', '#2c2630'); crystal('hour_crystal', '#ffe48a', '#b8b0a0'); crystal('grave_crystal', '#8affc0', '#3a3c44'); crystal('titan_crystal', '#ffd060', '#6a6458')

def build_ui():
    # holographic frame shared by all dialogs (nine-sliced)
    im = Image.new('RGBA', (32, 32)); d = ImageDraw.Draw(im); d.rectangle([0, 0, 31, 31], fill=(9, 15, 34, 242)); d.rectangle([0, 0, 31, 31], outline=(38, 74, 128, 255)); d.rectangle([1, 1, 30, 30], outline=(96, 196, 255, 255)); d.rectangle([2, 2, 29, 29], outline=(24, 46, 86, 255))
    for x, y in ((0, 0), (28, 0), (0, 28), (28, 28)): d.rectangle([x, y, x+3, y+3], fill=(255, 222, 130, 255)); d.rectangle([x+1, y+1, x+2, y+2], fill=(120, 80, 20, 255))
    save(im, f'{RP}/textures/ui/dialog_background_opaque.png'); json.dump({'nineslice_size': 6, 'base_size': [32, 32]}, open(f'{RP}/textures/ui/dialog_background_opaque.json', 'w'))
    for nm, ops, c in (('quest', None, None),): pass
    ic = {'star': IC['star'], 'eye': IC['lens'], 'heart': 'P 16 29 4 16 3 11 5 6 10 4 14 6 16 9 18 6 22 4 27 6 29 11 28 16|1;P 8 8 11 7 12 10 9 13 7 12|.2', 'gear': IC['hammer'], 'people': IC['choir'], 'beast': IC['paw'], 'dungeon': IC['gate'], 'worlds': IC['portal'], 'titan': IC['golem'], 'soul': IC['wisp'],
          'quest': 'P 6 3 22 3 26 7 26 29 6 29|.9;L 2 11 11 21 11|.3;L 2 11 16 21 16|.3;L 2 11 21 17 21|.3', 'status': IC['ghost'], 'authority': IC['sigil'], 'abilities': IC['burst'], 'quests': 'P 6 3 22 3 26 7 26 29 6 29|.9;L 2 11 11 21 11|.3;L 2 11 16 21 16|.3;L 2 11 21 17 21|.3', 'realm': 'P 3 29 3 14 7 14 7 9 12 9 16 2 20 9 25 9 25 14 29 14 29 29|.8;P 13 29 13 20 19 20 19 29|.1', 'followers': IC['choir'], 'gods': IC['crown'], 'story': 'P 4 6 15 9 15 28 4 25|1;P 28 6 17 9 17 28 28 25|.7', 'settings': 'S 16 16 15 11 8 0|.8;C 16 16 4|0', 'items': W['focus'], 'talk': IC['taunt'], 'fight': W['sword'], 'gift': 'P 5 13 27 13 27 29 5 29|.7;P 3 8 29 8 29 13 3 13|1;L 3 16 8 16 29|.4;A 12 6 4 90 0 2|.8;A 20 6 4 180 90 2|.8', 'leave': 'P 3 16 14 6 14 12 28 12 28 20 14 20 14 26|1', 'build': W['hammer'], 'pray': IC['wisp'], 'food': 'E 16 18 12 8|.8;L 1.5 10 13 8 18|.4;L 1.5 16 12 14 18|.4;L 1.5 22 13 20 18|.4', 'up': IC['banish'], 'locked': 'P 6 14 26 14 26 29 6 29|.8;A 16 14 7 180 360 3|.6;C 16 21 2.4|.1', 'transform': IC['dive'], 'travel': IC['portal'], 'title': IC['banner']}
    cs = {'heart': '#ff6a7a', 'star': '#ffe9a8', 'beast': '#a8f0c0', 'soul': '#d8a8ff', 'dungeon': '#c8b0ff', 'worlds': '#8fe8ff', 'titan': '#ffcf8a', 'gear': '#ffb060', 'locked': '#808080', 'fight': '#ff6a5a', 'gift': '#8fe06a', 'gods': '#ffd447', 'food': '#e0a860', 'transform': '#ff9ae8', 'authority': '#ffe9a8'}
    for k, o in ic.items(): save(sprite(o, pal(cs.get(k, '#7fd8ff')), 16), f'{RP}/textures/gs/ui/{k}.png')
def pack_icon(render):
    v = Cv(64, 64); y, x = v.y, v.x; q = np.hypot(x-32, y-26); K = [pix.pal('#ffe9a8')[5], pix.pal('#ffc86a')[4], pix.pal('#c86ad8')[3], pix.pal('#5a3ab8')[2], pix.pal('#2a1a6a')[2], pix.pal('#140c3a')[2]]
    for lim, c in zip((99, 40, 31, 23, 15, 9), K[::-1]): v.o[q+np.sin(np.arctan2(y-26, x-32)*12)*1.6 < lim] = [*c, 255]
    r = pix.R('ico')
    for _ in range(46): a, b = r.integers(1, 63, 2); (q[b, a] > 24) and v.px(a, b, '#ffffff', 4)
    for dy, cc in ((0, ('#6a4ac0', 3)), (4, ('#b08ae0', 4)), (8, ('#ffd8e8', 4))):
        for i, (cx, cy, w) in enumerate(((2, 56, 9), (13, 59, 8), (23, 57, 6), (35, 60, 8), (46, 56, 8), (57, 58, 9), (63, 54, 7))): cx = (cx+dy*5) % 68; e = np.hypot(x-cx, y-cy-dy) < w; v.o[e | (y > 60+dy)] = [*pix.pal(cc[0])[cc[1]], 255]
    im = Image.fromarray(v.o.clip(0, 255).astype('uint8'), 'RGBA').resize((256, 256), Image.NEAREST)
    if render: im.alpha_composite(render, (0, 8))
    for p in (BP, RP): save(im, f'{p}/pack_icon.png')
