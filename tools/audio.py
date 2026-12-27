"""All sound effects and music, synthesised from scratch (numpy -> ogg). No samples used."""
import json, os, subprocess, zlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from content import AUTH, RP
SR = 44100; TAU = 2*np.pi
def T(d): return np.arange(int(SR*d))/SR
def R(k): return np.random.default_rng(zlib.crc32(k.encode()))
def env(n, a=.005, d=.5, p=2.): t = np.arange(n)/SR; return np.minimum(1, t/max(a, 1e-4))*np.maximum(0, 1-np.maximum(0, t-a)/max(1e-3, d))**p
def osc(f, n, k='sin', ph=0): f = np.broadcast_to(np.asarray(f, float), n); x = np.cumsum(f)/SR+ph; return {'sin': np.sin(TAU*x), 'saw': 2*(x % 1)-1, 'tri': 4*abs((x % 1)-.5)-1, 'sq': np.tanh(6*np.sin(TAU*x))}[k]
def filt(x, lo=0, hi=20000, s=1.):  # smooth FFT band-pass
    n = len(x); F = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(n, 1/SR); H = 1/(1+(f/max(hi, 1))**(4*s)); H = H*(1-1/(1+(f/max(lo, 1e-3))**(4*s)) if lo else 1); return np.fft.irfft(F*(H if x.ndim == 1 else H[:, None]), n, axis=0)
def noise(n, r, lo=0, hi=20000): return filt(r.standard_normal(n), lo, hi)*.6
def sweep(f0, f1, n, c=1.): u = (np.arange(n)/n)**c; return f0*(f1/f0)**u
def verb(x, d=1.6, mix=.35, hi=6000, r=None, st=False):
    r = r or R('verb'); m = int(SR*d); tail = np.zeros((m, 2)) if st else np.zeros(m); e = np.exp(-6.5*np.arange(m)/m)
    ir = filt(r.standard_normal((m, 2)) if st else r.standard_normal(m), 150, hi)*(e[:, None] if st else e); x2 = np.concatenate([x if x.ndim > 1 or not st else np.stack([x, x], 1), tail]); N = len(x2)+m
    w = np.fft.irfft(np.fft.rfft(x2, N, axis=0)*np.fft.rfft(ir, N, axis=0), N, axis=0)[:len(x2)]; return x2*(1-mix*.4)+w/np.abs(w).max()*np.abs(x2).max()*mix
def put(x, y, t, g=1.):
    i = int(t*SR); n = min(len(y), len(x)-i)
    if n > 0: x[i:i+n] += y[:n]*g
    return x
def bell(f, d=1.5, b=(1, 2.01, 2.99, 4.2, 5.4), g=(1, .5, .32, .18, .1)): n = int(SR*d); return sum(osc(f*k, n)*env(n, .002, d/(1+i*.6), 3)*q for i, (k, q) in enumerate(zip(b, g)))
def pluck(f, d=.5): n = int(SR*d); return (osc(f, n, 'tri')+.4*osc(f*2, n)+.2*osc(f*3.01, n))*env(n, .003, d, 3)
def pad(f, d, a=.6, det=.004, k='saw', hi=2200): n = int(SR*d); e = np.minimum(1, np.arange(n)/(a*SR))*np.minimum(1, (n-np.arange(n))/(a*1.3*SR)); return filt(sum(osc(f*(1+det*j), n, k, j*.37) for j in (-2, -1, 0, 1, 2)), 60, hi)*e*.22
def choir(f, d, a=.5): n = int(SR*d); v = 1+.006*np.sin(TAU*5.1*T(d)[:n]); x = sum(osc(f*v*(1+.003*j), n, 'saw', j*.21) for j in (-1, 0, 1)); y = sum(filt(x, c*.86, c*1.16)*g for c, g in ((640, 1), (1080, .7), (2500, .35), (3300, .15))); e = np.minimum(1, np.arange(n)/(a*SR))*np.minimum(1, (n-np.arange(n))/(a*1.4*SR)); return y*e*.7
def boom(d=1.4, f=62, g=1., r=None): n = int(SR*d); return (osc(sweep(f*2.6, f*.55, n, .35), n)*env(n, .002, d, 3)+noise(n, r or R('boom'), 0, 420)*env(n, .002, d*.7, 3)*.9)*g
def crack(r, d=.5): n = int(SR*d); x = noise(n, r, 900, 9000)*env(n, .001, d*.5, 4); [put(x, noise(int(SR*.05), r, 1500, 12000)*env(int(SR*.05), .001, .05, 3), t, .8) for t in r.uniform(.02, d*.7, 7)]; return x
def whoosh(r, d=.4, lo=300, hi=3500, up=True): n = int(SR*d); u = np.arange(n)/n; a = noise(n, r, lo, lo*3); b = noise(n, r, hi*.5, hi); k = u if up else 1-u; return (a*(1-k)+b*k)*np.sin(np.pi*u**.8)**1.5*1.6
N = lambda s: 440*2**((s-69)/12)
def arp(notes, step, d, fn=pluck, g=.5): L = step*len(notes)+d; x = np.zeros(int(SR*L)+1); [put(x, fn(N(m), d), i*step, g) for i, m in enumerate(notes)]; return x
def mixn(*a): n = max(len(x) for x in a); o = np.zeros(n); [put(o, x, 0) for x in a]; return o
def shimmer(r, d=1., lo=76, k=14): x = np.zeros(int(SR*(d+.6))); [put(x, bell(N(lo+r.choice([0, 2, 4, 7, 9, 12, 14, 16, 19])), .6), t, .16) for t in np.sort(r.uniform(0, d, k))]; return x
# signature of each authority: (cast, hit)
def auth_snd(k, hit):
    r = R(k+str(hit)); n = int(SR*(.9 if not hit else .7)); t = np.arange(n)/SR; e = env(n, .004, n/SR, 2.5)
    if k == 'thunder': x = mixn(crack(r, .6)*1.2, boom(.9, 70, .8, r)) if hit else mixn(osc(sweep(180, 2400, n, 2), n, 'sq')*e*.12*(r.random(n) > .3), crack(r, .5)*.6, whoosh(r, .5, 500, 6000))
    elif k == 'fire': x = mixn(noise(n, r, 80, 1400)*e*(1+.5*np.sin(TAU*17*t)), boom(.8, 80, .7 if hit else .3, r), whoosh(r, .6, 200, 2200)*(.2 if hit else 1))
    elif k == 'water': f = 500+350*np.sin(TAU*(5+9*t)*t); x = mixn(osc(f*(1.3-t*.5), n)*e*.35, noise(n, r, 300, 2600)*e*.7, *(put(np.zeros(n), osc(sweep(400, 1300, int(SR*.07)), int(SR*.07))*env(int(SR*.07), .004, .07), q, .3) for q in r.uniform(0, .5, 5 if hit else 9)))
    elif k == 'nature': x = mixn(noise(n, r, 700, 4200)*e*(r.random(n) > .5)*.7, *(put(np.zeros(n), crack(r, .06), q, .5) for q in r.uniform(0, .5, 9)), pluck(N(57 if hit else 64), .7)*.4, pluck(N(64 if hit else 71), .6)*.3)
    elif k == 'light': x = mixn(*(bell(N(m), .9)*.3 for m in ((79, 83, 86) if hit else (74, 81, 86, 90))), choir(N(74), .8, .1)*.25, whoosh(r, .4, 1500, 9000)*.3)
    elif k == 'darkness': x = mixn(osc(sweep(150, 45, n), n, 'saw')*e*.35, (noise(n, r, 60, 900)*e)[::-1]*.9, choir(N(43), .85, .15)*.4)
    elif k == 'war': x = mixn(*(put(np.zeros(n), bell(q, .5, (1, 1.48, 2.3, 3.1, 4.7))*.35, z) for q, z in ((620, 0), (910, .03))), boom(.6, 95, .9, r), whoosh(r, .25, 700, 5000)*.7)
    elif k == 'earth': x = mixn(boom(.9, 52, 1.1, r), noise(n, r, 60, 700)*e, *(put(np.zeros(n), noise(2600, r, 200, 1500)*env(2600, .001, .055), q, .8) for q in r.uniform(.05, .6, 10)))
    elif k == 'death': x = mixn(bell(N(45), .9, (1, 2.4, 2.98, 4.1, 5.3))*.7, whoosh(r, .8, 250, 1400, False)*.7, choir(N(50), .85, .2)*.3)
    elif k == 'soul': x = mixn(choir(N(69), .85, .12)*.5, choir(N(76), .8, .2)*.35, osc(sweep(900, 1500 if not hit else 600, n), n)*e*.15)
    elif k == 'space': x = mixn(osc(sweep(1800, 90, n, .6), n)*e*.35, osc(sweep(1812, 96, n, .6), n)*e*.3, (bell(N(81), .8)*.3)[::-1], boom(.7, 60, .7 if hit else .2, r))
    elif k == 'creation': x = arp((72, 76, 79, 84) if not hit else (84, 79), .07, .5, bell, .3); x = mixn(x, pad(N(60), .8, .1)*.6)
    elif k == 'destruction': x = np.tanh(mixn(boom(.9, 48, 1.4, r), crack(r, .7), noise(n, r, 60, 2500)*e)*1.8)*.8
    elif k == 'fate': x = arp((69, 76, 80, 83, 88) if not hit else (88, 81), .055, .6, pluck, .4); x = mixn(x, whoosh(r, .3, 1500, 7000)*.3)
    elif k == 'time': x = np.zeros(n); [put(x, noise(900, r, 1800, 7000)*env(900, .001, .02), i*.12, 1.) for i in range(5)]; x = mixn(x, bell(N(76), .8)*.35, (bell(N(69), .7)*.3)[::-1])
    else: x = mixn((boom(.85, 44, 1.2, r))[::-1]*.8, osc(sweep(60, 28, n), n)*e*.8, choir(N(38), .85, .2)*.5) if not hit else mixn(boom(.8, 36, 1.3, r), (noise(n, r, 100, 1800)*e)[::-1]*.5)
    return verb(x, 1.1, .3)
def cues():
    r = R('cues'); A = arp; C = {}
    C['sys_open'] = lambda: verb(mixn(A((76, 83, 88), .05, .4, bell, .25), whoosh(r, .3, 1200, 8000)*.25), .7, .25); C['sys_close'] = lambda: verb(A((88, 83, 76), .045, .3, bell, .22), .6, .2)
    C['sys_tick'] = lambda: bell(N(88), .12)*.4; C['sys_notify'] = lambda: verb(A((81, 88), .09, .5, bell, .35), .8, .3); C['sys_deny'] = lambda: A((52, 47), .09, .22, pluck, .7); C['sys_talk'] = lambda: (osc(sweep(1150, 980, 2600), 2600, 'tri')*env(2600, .002, .055))*.45
    C['god_talk'] = lambda: (osc(sweep(210, 165, 4400), 4400, 'tri')*env(4400, .004, .095)+.3*osc(420, 4400)*env(4400, .004, .06))*.6; C['sys_level'] = lambda: verb(mixn(A((72, 76, 79, 84, 88), .07, .7, bell, .35), pad(N(60), .9, .15)*.5), 1.2, .35)
    C['sys_rank'] = lambda: verb(mixn(boom(1.6, 55, 1., r), *(choir(N(m), 2.6, .3)*.45 for m in (60, 67, 72, 76)), put(np.zeros(SR*4), A((72, 76, 79, 84, 88, 91), .1, 1.4, bell, .35), .3)), 2.4, .5)
    C['sys_authority'] = lambda: verb(mixn((whoosh(r, .9, 200, 6000)), put(np.zeros(SR*4), mixn(boom(1.4, 50, 1.1, r), *(choir(N(m), 2.4, .2)*.45 for m in (57, 64, 69, 73)), shimmer(r, 1.6)), .8)), 2.4, .45)
    C['sys_skill'] = lambda: verb(A((69, 73, 76, 81), .06, .7, bell, .38), 1., .35); C['sys_quest'] = lambda: verb(A((67, 74, 79), .12, .7, pluck, .5), 1., .3); C['sys_quest_done'] = lambda: verb(mixn(A((67, 71, 74, 79, 83), .09, .8, pluck, .45), put(np.zeros(SR*2), bell(N(91), 1.1)*.35, .45)), 1.4, .35)
    C['sys_hidden'] = lambda: verb(mixn(A((66, 72, 69, 75, 81), .16, .9, bell, .3), choir(N(54), 1.7, .4)*.4), 2., .5); C['sys_rare'] = lambda: verb(mixn(shimmer(r, .9, 79, 18), A((76, 80, 83, 88), .08, .8, bell, .3)), 1.6, .4); C['sys_follower'] = lambda: verb(mixn(choir(N(67), 1.5, .25)*.45, choir(N(71), 1.5, .3)*.35, A((74, 79), .2, .9, pluck, .4)), 1.5, .4)
    C['sys_realm'] = lambda: verb(mixn(boom(2., 40, 1.2, r), pad(N(48), 3, .5)*1.1, *(choir(N(m), 3, .6)*.35 for m in (60, 64, 67)), put(np.zeros(SR*4), shimmer(r, 1.8), .8)), 2.5, .5); C['sys_legend'] = lambda: verb(mixn(boom(1.8, 48, 1.2, r), *(pad(N(m), 3.2, .1, .005, 'saw', 3500)*.9 for m in (48, 55, 60, 64, 67)), put(np.zeros(SR*4), A((72, 76, 79, 84, 88, 91, 96), .13, 1.4, bell, .35), .2)), 2.6, .5)
    C['sys_boss_down'] = lambda: verb(mixn(boom(2., 38, 1.4, r), crack(r, .8)*.6, put(np.zeros(int(SR*4.4)), mixn(*(choir(N(m), 2.8, .5)*.45 for m in (55, 60, 64, 67))), .9)), 2.6, .5)
    C['ult_charge'] = lambda: verb(mixn(osc(sweep(60, 900, int(SR*1.4), 2), int(SR*1.4), 'saw')*np.linspace(0, 1, int(SR*1.4))**2*.2, whoosh(r, 1.4, 150, 7000), choir(N(50), 1.4, .5)*.5), 1., .3); C['ult_impact'] = lambda: verb(np.tanh(mixn(boom(2.2, 42, 1.6, r), crack(r, .8), noise(SR, r, 60, 1500)*env(SR, .002, 1, 3))*1.4), 2.4, .45)
    C['transform_on'] = lambda: verb(mixn(whoosh(r, .7, 150, 5000), put(np.zeros(SR*3), mixn(boom(1.5, 52, 1.2, r), *(choir(N(m), 1.9, .1)*.45 for m in (57, 64, 69))), .6)), 2., .45); C['transform_off'] = lambda: verb(whoosh(r, .8, 200, 3000, False), 1.2, .4)
    C['swing1'] = lambda: whoosh(r, .2, 700, 5200)*.8; C['swing2'] = lambda: whoosh(r, .24, 500, 4200, False)*.8; C['swing_heavy'] = lambda: whoosh(r, .42, 220, 3000)*1.1; C['hit'] = lambda: mixn(boom(.28, 120, .9, r), noise(4000, r, 500, 5000)*env(4000, .001, .08, 3)); C['hit_heavy'] = lambda: verb(mixn(boom(.6, 75, 1.3, r), noise(8000, r, 300, 3500)*env(8000, .001, .16, 3)), .5, .2)
    C['parry'] = lambda: verb(mixn(*(bell(q, .9, (1, 1.51, 2.27, 3.3, 5.1))*.4 for q in (1240, 1870)), boom(.4, 90, .6, r)), 1.2, .35); C['block'] = lambda: mixn(bell(520, .3, (1, 1.6, 2.4, 3.3, 5))*.4, boom(.3, 100, .7, r)); C['dodge'] = lambda: whoosh(r, .26, 900, 7000, False)*.7; C['crit'] = lambda: verb(mixn(bell(N(93), .5)*.4, boom(.35, 95, 1., r), crack(r, .2)*.6), .6, .2); C['energy_full'] = lambda: verb(A((84, 91), .06, .4, bell, .22), .6, .25)
    C['cine_wind'] = lambda: (lambda n: (noise(n, r, 120, 900)*(1+.6*np.sin(TAU*.31*np.arange(n)/SR))+noise(n, r, 500, 1700)*(1+np.sin(TAU*.19*np.arange(n)/SR+1))*.4)*np.minimum(1, np.minimum(np.arange(n), n-np.arange(n))/(SR*1.5))*.8)(SR*9); C['cine_thunder'] = lambda: verb(mixn(crack(r, 1.1)*.8, boom(2.4, 40, 1.3, r), put(np.zeros(SR*3), noise(SR*2, r, 30, 260)*env(SR*2, .1, 1.9, 2)*1.6, .3)), 2.6, .5)
    C['cine_boom'] = lambda: verb(boom(2.6, 36, 1.5, r), 2.6, .5); C['cine_riser'] = lambda: (lambda n: mixn(osc(sweep(70, 1100, n, 2.2), n, 'saw')*np.linspace(0, 1, n)**2.4*.22, noise(n, r, 300, 6000)*np.linspace(0, 1, n)**3*.8))(int(SR*3)); C['cine_drone'] = lambda: verb(mixn(pad(N(33), 8, 2, .006, 'saw', 500)*2, pad(N(40), 8, 2.4, .006, 'saw', 700)*1.2, choir(N(45), 8, 2.5)*.25), 2, .4)
    C['cine_shatter'] = lambda: verb(mixn(crack(r, 1.)*1.1, boom(1.8, 45, 1.2, r), *(put(np.zeros(SR*2), bell(q, .5, (1, 1.7, 2.9, 4.1, 5.9))*.2, z) for q, z in zip(r.uniform(1500, 4200, 16), r.uniform(0, 1.2, 16)))), 2.2, .45); C['cine_clock'] = lambda: verb(put(put(np.zeros(int(SR*1.6)), bell(1250, .09, (1, 2.7, 5.1), (1, .5, .3)), 0), bell(930, .12, (1, 2.7, 5.1), (1, .5, .3)), .34)+put(np.zeros(int(SR*1.6)), bell(174, 1.2), .34)*.55, 1.6, .3); C['cine_heart'] = lambda: mixn(boom(.4, 58, 1.2, r), put(np.zeros(SR), boom(.35, 50, .9, r), .28)); C['cine_whoosh'] = lambda: verb(whoosh(r, 1.1, 150, 4500), 1.2, .35); C['cine_choir'] = lambda: verb(mixn(*(choir(N(m), 4, 1)*.45 for m in (53, 60, 65, 69))), 3, .55); C['cine_bell'] = lambda: verb(bell(N(48), 4, (1, 2.4, 2.98, 4.16, 5.4)), 3, .5)
    C['boss_roar'] = lambda: verb(np.tanh((lambda n: (osc(sweep(130, 62, n)*(1+.05*np.sin(TAU*27*np.arange(n)/SR)), n, 'saw')+noise(n, r, 100, 1400)*1.4)*np.sin(np.pi*(np.arange(n)/n)**.6)*1.5)(int(SR*1.7)))*.9, 2., .4); C['boss_slam'] = lambda: verb(mixn(boom(1.2, 46, 1.5, r), noise(SR//2, r, 80, 900)*env(SR//2, .001, .5, 3)*1.3), 1.4, .35); C['boss_tell'] = lambda: verb(A((62, 61, 62, 61), .1, .25, pluck, .55), .8, .3)
    C['boss_enrage'] = lambda: verb(np.tanh(mixn(boom(1.8, 40, 1.5, r), osc(sweep(300, 60, SR), SR, 'saw')*env(SR, .01, 1)*.6, choir(N(37), 2, .1)*.9)*1.3), 2.2, .45); C['boss_stagger'] = lambda: verb(mixn(bell(300, 1.2, (1, 1.48, 2.3, 3.1, 4.7))*.5, boom(.8, 55, 1., r)), 1.4, .4); C['boss_death'] = lambda: verb(mixn((boom(2., 40, 1.3, r))[::-1]*.7, put(np.zeros(SR*5), mixn(boom(2.4, 34, 1.7, r), crack(r, 1.2), shimmer(r, 1.8, 72, 22)), 1.9)), 2.8, .5)
    def voices(rr, n, d, notes, form=((700, 1), (1150, .7), (2600, .2)), fall=.8, spread=.35, noise_=.25):
        """A crowd: many throats, each with its own pitch, timing and vowel."""
        x = np.zeros(int(SR*(d+spread+.2)))
        for i in range(n):
            m = int(SR*d*rr.uniform(.6, 1)); f = N(rr.choice(notes))*rr.uniform(.96, 1.04); u = np.arange(m)/m; g = f*(1+.10*np.sin(np.pi*u)-.12*u*(1-fall))*(1+.008*np.sin(TAU*rr.uniform(4, 7)*np.arange(m)/SR)); s = osc(g, m, 'saw')+.12*rr.standard_normal(m); y = sum(filt(s, c*.82, c*1.2)*a for c, a in form); put(x, y*np.minimum(1, u*14)*np.minimum(1, (1-u)*4)*rr.uniform(.5, 1), rr.uniform(0, spread))
        return x/np.abs(x).max()+noise(len(x), rr, 700, 4200)*noise_*np.sin(np.pi*np.arange(len(x))/len(x))**.7
    AA = ((760, 1), (1220, .75), (2600, .25)); OO = ((430, 1), (820, .5), (2300, .1)); q = R('crowd')
    C['crowd_cheer'] = lambda: verb(mixn(voices(q, 26, 1.5, (57, 60, 64, 67, 69, 72, 76), AA, .9, .5, .5), put(np.zeros(SR*2), voices(q, 10, .9, (69, 72, 76, 79), AA, 1, .5, .1)*.5, .5)), 1.2, .3); C['crowd_gasp'] = lambda: verb(mixn(voices(q, 12, .5, (62, 65, 69), AA, .6, .14, .2)*.5, whoosh(q, .45, 900, 5000)*.9), .8, .3)
    C['crowd_chant'] = lambda: verb(mixn(*(put(np.zeros(int(SR*3.6)), voices(q, 14, z, nn, vv, 1, .05, .06), t) for t, z, nn, vv in ((0, .42, (45, 52, 57), OO), (.55, .42, (45, 52, 57), OO), (1.1, .9, (48, 55, 60, 64), AA), (2.2, 1.1, (45, 52, 57, 60), AA))), *(put(np.zeros(int(SR*3)), boom(.4, 60, .8, q), t) for t in (0, .55, 1.1, 2.2))), 1.6, .4)
    C['crowd_clap'] = lambda: verb((lambda x: ([put(x, noise(int(SR*.03), q, 900, 5200)*env(int(SR*.03), .001, .028, 3), t, q.uniform(.3, 1)) for t in q.uniform(0, 1.7, 130)], x)[1])(np.zeros(SR*2)), .6, .25)
    C['crowd_hymn'] = lambda: verb(mixn(*(put(np.zeros(int(SR*7)), voices(q, 9, 1.75, nn, OO if i % 2 else AA, 1, .12, .03), i*1.45) for i, nn in enumerate(((57, 60, 64, 69), (55, 59, 62, 67), (53, 57, 60, 65), (57, 61, 64, 69))))), 3, .55); C['crowd_pray'] = lambda: verb(voices(q, 8, 1.9, (45, 48, 52), OO, .8, .5, .12)*.7, 1.4, .4)
    C['god_leap'] = lambda: verb(mixn(boom(.7, 70, 1.3, r), whoosh(r, .8, 250, 6500)), 1., .3); C['god_land'] = lambda: verb(np.tanh(mixn(boom(1.9, 38, 1.8, r), crack(r, .6), noise(SR, r, 60, 1200)*env(SR, .002, .9, 3))*1.3), 1.8, .4); C['god_sonic'] = lambda: verb(mixn(crack(r, .25), boom(.9, 60, 1.3, r), whoosh(r, .6, 400, 9000, False)), 1.2, .35); C['god_press'] = lambda: verb(mixn(boom(1.6, 30, 1.3, r), choir(N(33), 1.6, .1)*.7), 1.4, .4)
    def blow(m, d):  # one breath into a war horn: scooped pitch, brass that opens as it swells, a little air
        n = int(SR*d); u = np.arange(n)/SR; f = N(m)*(1-.07*np.exp(-u*16))*(1+.004*np.sin(TAU*5.2*u)*np.minimum(1, u/.5)); e = np.minimum(1, u/.07)*np.minimum(1, (d-u)/.22); x = sum(osc(f*k, n, 'saw', j*.3) for j, k in enumerate((1, 1.003, .5)))
        return (filt(x, 70, 900)*.8+filt(x, 300, 2600)*.55*np.minimum(1, u/(d*.45)))*e+noise(n, r, 500, 2400)*e*.06
    C['horn'] = lambda: verb(np.tanh(mixn(blow(50, .5), put(np.zeros(int(SR*2.3)), blow(57, 1.7), .5), put(np.zeros(int(SR*2.3)), blow(45, 1.7)*.5, .5))*.9), 2.2, .42)
    for k in AUTH: C['cast_'+k] = lambda k=k: auth_snd(k, 0); C['hit_'+k] = lambda k=k: auth_snd(k, 1)
    return C
# ---- music: (bpm, progression as midi roots+quality, layers)
CH = {'m': (0, 3, 7), 'M': (0, 4, 7), 's': (0, 5, 7), 'd': (0, 3, 6), 'a': (0, 4, 8)}
MUS = {'opening': (66, 'D3m Bb2M F3M C3s D3m G2m Bb2M A2M', 'pad choir bell low swell'), 'realm': (72, 'G3M E3m C3M D3s G3M B2m C3M D3M', 'pad harp bell choir'), 'battle': (138, 'E3m E3m C3M D3M E3m G3M A2m B2M', 'drums bass stac pad horn'), 'boss': (150, 'C3m Ab2M F2m G2M C3m Eb3M F2m G2M', 'drums bass stac choir horn low'), 'silence': (54, 'C3d B2m C3m Ab2a C3d F2m Db3M C3m', 'low choir void bell'), 'ending': (76, 'F3M C3M D3m Bb2M F3M A2m Bb2M C3M', 'pad harp choir horn bell')}
def note(s): return {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}[s[0]]+s.count('b')*-1+12*(int(s[-1])+1)
def music(k):
    bpm, prog, L = MUS[k]; L = L.split(); r = R(k); b = 60/bpm; bars = prog.split()*2; bar = 4*b; D = bar*len(bars); x = np.zeros((int(SR*D), 2)); cache = {}
    def add(y, t, g, p=0.):
        i = int(t*SR) % len(x); n = len(y); y2 = np.stack([y*(1-max(0, p)), y*(1+min(0, p))], 1)*g
        while n: m = min(n, len(x)-i); x[i:i+m] += y2[:m]; y2 = y2[m:]; n -= m; i = 0   # wraps, so the loop is seamless
    def C(key, f): return cache.setdefault(key, None) if cache.get(key) is not None else cache.__setitem__(key, f()) or cache[key]
    for i, c in enumerate(bars):
        root, q = note(c[:-1]), CH[c[-1]]; t = i*bar; half = i >= len(bars)//2; tri = [root+z for z in q]
        if 'pad' in L: [add(C(('p', m), lambda m=m: pad(N(m), bar*1.25, bar*.25)), t, .5, p) for m, p in zip([root-12]+tri+[tri[0]+12], (0, -.4, .4, -.2, .3))]
        if 'low' in L: add(C(('l', root), lambda: pad(N(root-24), bar*1.2, bar*.2, .006, 'saw', 420)*2.2), t, .6)
        if 'choir' in L and (half or k in ('silence', 'opening')): [add(C(('c', m), lambda m=m: choir(N(m), bar*1.2, bar*.3)), t, .34, p) for m, p in zip([z+12 for z in tri], (-.5, .5, 0))]
        if 'harp' in L: [add(C(('h', m), lambda m=m: pluck(N(m), 1.3)), t+j*b/2, .24, (-.5, .5)[j % 2]) for j, m in enumerate([tri[0], tri[1], tri[2], tri[0]+12, tri[1]+12, tri[2]+12, tri[1]+12, tri[2]][:8])]
        if 'bell' in L: [add(C(('b', m), lambda m=m: bell(N(m), 2.4)), t+z*b, .15, p) for m, z, p in ((tri[r.integers(3)]+24, 0, .5), (tri[r.integers(3)]+24, 1.5+r.integers(2), -.5), (tri[r.integers(3)]+24, 3, .2))]
        if 'horn' in L:
            mel = [tri[2]+12, tri[1]+12, tri[0]+12, tri[2]] if i % 2 else [tri[0]+12, tri[2]+12, tri[1]+24-12, tri[2]+12]
            if half or i % 4 > 1: [add(C(('n', m, d_), lambda m=m, d_=d_: pad(N(m), d_*b*1.15, .06, .003, 'saw', 1700)*1.7), t+z*b, .62, .15) for m, z, d_ in zip(mel, (0, 1.5, 2, 3), (1.5, .5, 1, 1))]
        if 'bass' in L: [add(C(('B', m), lambda m=m: filt(osc(N(m), int(SR*b*.5), 'saw'), 40, 700)*env(int(SR*b*.5), .004, b*.5, 1.4)), t+j*b/2, .55) for j, m in enumerate([root-24]*3+[root-12]+[root-24]*2+[root-17, root-12])]
        if 'stac' in L: [add(C(('s', m), lambda m=m: filt(sum(osc(N(m)*d_, int(SR*.16), 'saw') for d_ in (.996, 1, 1.004)), 150, 3200)*env(int(SR*.16), .004, .16, 2)*.4), t+j*b/4, .5 if j % 4 == 0 else .3, (-.35, .35)[j % 2]) for j in range(16) for m in [([tri[0], tri[2], tri[1], tri[2]][j % 4])+(12 if half else 0)] if j % 8 != 7]
        if 'drums' in L:
            K = C('K', lambda: boom(.45, 58, 1.2, R('K'))); S_ = C('S', lambda: mixn(noise(9000, R('S'), 400, 6000)*env(9000, .001, .2, 3), boom(.22, 140, .8, R('S')))); H = C('H', lambda: noise(2200, R('H'), 6000, 14000)*env(2200, .001, .045, 3)); TM = C('T', lambda: verb(boom(.6, 82, 1.2, R('T')), .7, .3))
            [add(K, t+z*b, .8) for z in (0, 1.5, 2, 3.5)]; [add(S_, t+z*b, .5) for z in (1, 3)]; [add(H, t+j*b/2, .18, .4) for j in range(8)]; half and [add(TM, t+z*b, .6, p) for z, p in ((2.5, -.4), (2.75, 0), (3.25, .4), (3.5, .5))]
        if 'swell' in L and i % 4 == 3: n = int(SR*bar); add(noise(n, r, 200, 3000)*np.linspace(0, 1, n)**3, t, .25)
        if 'void' in L: add(C(('v', i % 4), lambda: (bell(N(root+24-(i % 4)), bar)*.5)[::-1]), t, .28, (-.6, .6)[i % 2]); i % 2 == 0 and add(C('hb', lambda: mixn(boom(.5, 44, 1.1, r), put(np.zeros(SR), boom(.4, 40, .8, r), .32))), t, .7)
    w = verb(x, 2.4, .5, 5000, R('mv'), True); y = w[:len(x)]; y[:len(w)-len(x)] += w[len(x):]; return y
def enc(job):
    kind, k = job; x = music(k) if kind == 'music' else cues()[k](); x = np.asarray(x); x = x/np.abs(x).max()*(.82 if kind == 'music' else .9)
    if kind != 'music': e = np.where(np.abs(x) > .002)[0]; x = x[:e[-1]+1]; m = min(600, len(x)); x[-m:] *= np.linspace(1, 0, m)
    p = f'{RP}/sounds/gs/{"music/" if kind == "music" else ""}{k}.ogg'; os.makedirs(os.path.dirname(p), exist_ok=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '2' if x.ndim > 1 else '1', '-i', '-', '-c:a', 'libvorbis', '-q:a', '3' if kind == 'music' else '2', '-map_metadata', '-1', '-fflags', '+bitexact', p], input=(x*32767).astype('<i2').tobytes(), check=True); return k, len(x)/SR
def build(force=False):
    jobs = [('sfx', k) for k in cues()]+[('music', k) for k in MUS]
    todo = [j for j in jobs if force or not os.path.exists(f'{RP}/sounds/gs/{"music/" if j[0] == "music" else ""}{j[1]}.ogg')]
    with ProcessPoolExecutor(4) as ex: res = list(ex.map(enc, todo))
    D = {}
    for kind, k in jobs:
        D[f'gs.{k}' if kind != 'music' else f'gs.music.{k}'] = {'category': 'music', 'sounds': [{'name': f'sounds/gs/music/{k}', 'stream': True, 'volume': .55}]} if kind == 'music' else {'category': 'ui' if k.startswith(('sys', 'god_talk')) else 'player', 'min_distance': 8.0, 'max_distance': 48.0, 'sounds': [{'name': f'sounds/gs/{k}', 'volume': .8, 'load_on_low_memory': True}]}
    os.makedirs(f'{RP}/sounds', exist_ok=True); json.dump({'format_version': '1.14.0', 'sound_definitions': D}, open(f'{RP}/sounds/sound_definitions.json', 'w'), indent=1); return res
if __name__ == '__main__': r = build(True); print(len(r), 'files', sum(d for _, d in r), 's')
