// What it is like to be a god when you are not casting anything: leaps, meteor landings, divine speed, footsteps, and the weight you put on lesser things.
import { V, add, sub, mul, up, flat, norm, dist, dist2, rnd, clamp, now, later, safe, alive, part, burst, trail, wave, snd, psnd, anim, groundAt, tone, ray, polar, TAU, REALM } from '../core/util.js';
import { data, run, has, buff } from '../core/store.js';
import { impact, punch, light, echo, swirl, halo, glow, crack, mote, spark, blast, pillar, smoke } from '../core/vfx.js';
import { foes, area, energy, eff, shakeNear, shove, isBoss, ts, wrath, heal } from './combat.js';
import { remark, tell } from '../core/text.js';
export const landed = []; // (p, height): after every meteor landing
const ok = p => { const r = run(p), d = data(p); return d.awake && d.auth && d.rank >= 3 && !r.scene && p.getGameMode() !== 'Spectator'; };
/** Sneak and jump: a leap over houses. Higher ranks leap higher. */
export function leap(p) {
  const r = run(p), d = data(p), dim = p.dimension, a = d.auth; if (!ok(p) || !d.set.leap || r.fly || p.isInWater || p.isFlying || (r.cd.leap ?? 0) > now()) return false; if (d.energy < 8) { remark(p, 'noenergy'); return false; }
  r.cd.leap = now() + 30; energy(p, -8); r.nofall = now() + 200; r.blocking = false; r.air = { top: p.location.y, leap: true }; const f = flat(p.getViewDirection()), pitch = p.getRotation().x, k = .95 + d.rank * .07 + (r.form ? .2 : 0), fwd = clamp(.55 + pitch / 60, .1, 1.4), v = p.getVelocity(), g = { ...p.location };
  safe(() => p.applyImpulse(V(f.x * fwd - v.x * .5, k, f.z * fwd - v.z * .5))); d.set.body && anim(p, 'p.hover', { controller: 'gs.move', stopExpression: 'query.is_on_ground' }); snd(dim, 'god_leap', g, .9, rnd(.92, 1.08)); wave(dim, a, g, 6); crack(dim, a, g, 2.2, 3); pillar(dim, a, g, .7, 7, .45); part(dim, 'rubble', up(g, .2), { n: 7, radius: 1, color: [.62, .56, .5] }); smoke(dim, a, up(g, .4), 4, 1.2); echo(p, a, 7); punch(p, 10, .6); shakeNear(p, g, .2, .25, 10);
  for (let i = 1; i < 9; i++) later(i * 2, () => { if (p.isValid && !p.isOnGround) { trail(p.dimension, a, p.location); if (i % 3 === 0) halo(p.dimension, a, p.location, 1.4); } }); return true;
}
/** The ground remembers who fell on it. h: blocks fallen. */
export function meteor(p, h) {
  const d = data(p), r = run(p), dim = p.dimension, a = d.auth, g = { ...p.location }, big = clamp(h / 22, .25, 1) * (r.form ? 1.25 : 1), R = 2.6 + big * 4.4, tier = h > 26 || r.form && h > 14 ? 3 : h > 11 ? 2 : 1; r.nofall = now() + 20;
  d.set.body && anim(p, 'p.land'); impact(dim, a, g, R, tier); snd(dim, 'god_land', g, .5 + big * .5, 1.25 - big * .35); if (tier > 1) snd(dim, 'hit_' + a, g, .8, .7); shakeNear(p, g, .25 + big * .55, .3 + big * .4); punch(p, 6 + big * 14, .45); area(p, g, R, 5 + Math.min(34, h) * .55, { kb: 1.1 + big, lift: .4 + big * .2, from: g }); wrath(p, 4 + big * 8); landed.forEach(f => safe(() => f(p, h)));
}
/** Every tick. Watches falls, speed, and the ground under a god's feet. */
export function presenceTick(p, T) {
  const r = run(p), d = data(p); if (!ok(p)) { r.air = null; r.dash = 0; return; } const a = d.auth, dim = p.dimension, at = p.location, ground = p.isOnGround;
  // falling and landing
  if (!ground) { const A = r.air ??= { top: at.y }; if (at.y > A.top) A.top = at.y; const vy = p.getVelocity().y; if (p.isInWater || p.isGliding || p.isClimbing || p.getEffect('levitation') || p.getEffect('slow_falling')) { A.top = at.y; A.fast = false; } else { if (vy < -.75) { A.fast = true; r.nofall = now() + 12; if (T % 2 === 0) { trail(dim, a, up(at, .6)); if (A.top - at.y > 8) { trail(dim, a, up(at, 1.6)); if (T % 6 === 0) halo(dim, a, up(at, -.4), 1.6); } } } else if (vy > -.35) { if (A.fast) A.top = at.y; A.fast = false; } } }
  else if (r.air) { const h = r.air.top - at.y, A = r.air; r.air = null; if (A.fast && h >= 6 && !r.stage) meteor(p, h); else if (h > 2.5 && r.form) { wave(dim, a, at, 3); spark(dim, a, up(at, .2), 6, 1); } }
  // divine speed: after a second of sprinting, the world starts to smear
  const v = p.getVelocity(), sp = Math.hypot(v.x, v.z); if (p.isSprinting && sp > .18 && !p.isInWater && d.set.haste) {
    r.dash = (r.dash ?? 0) + 1; if (r.dash === 22) { eff(p, 'speed', 30, d.rank >= 8 ? 4 : d.rank >= 5 ? 3 : 2); snd(dim, 'god_sonic', at, .5, 1.15); wave(dim, a, at, 5); halo(dim, a, up(at, 1), 2.6); echo(p, a, 6); punch(p, 9, .7); }
    if (r.dash > 22) { if (T % 10 === 0) eff(p, 'speed', 30, d.rank >= 8 ? 4 : d.rank >= 5 ? 3 : 2); const back = mul(norm(V(v.x, 0, v.z)), -1); if (T % 2 === 0) { const s = V(-back.z, 0, back.x), o = add(up(at, rnd(.3, 1.7)), s, rnd(-1.1, 1.1)); ray(dim, tone(a), o, add(o, back, rnd(2.5, 4.5)), .07, .16); } if (T % 3 === 0) trail(dim, a, up(at, .3)); if (ground && T % 5 === 0) part(dim, 'dustpuff', up(at, .15), { n: 2, radius: .5, color: [.72, .67, .62] }); if (T % 14 === 0) echo(p, a, 5); if (T % 4 === 0) for (const e of foes(p, add(up(at, .5), back, -1.2), 1.3, 3)) if (!isBoss(e) && (ts(e, 1).ram ?? 0) < now()) { ts(e, 1).ram = now() + 20; shove(e, add(mul(back, -1), V(rnd(-.5, .5), 0, rnd(-.5, .5))), 1.6, .55); safe(() => area(p, e.location, .4, 2 + d.rank * .5, { max: 1 })); snd(dim, 'hit_heavy', e.location, .5, 1.2); } }
  } else if (r.dash) { if (r.dash > 22 && ground) { wave(dim, a, at, 3); part(dim, 'dustpuff', up(at, .2), { n: 5, radius: .9, color: [.72, .67, .62] }); } r.dash = 0; }
  // footsteps
  if (ground && sp > .06 && (r.form || d.rank >= 6) && T % (r.dash > 22 ? 4 : 8) === 0) { const s = (r.foot = -(r.foot ?? 1)) * .22, g = groundAt(dim, up(at, .3), 3); part(dim, a + '_crack', add(g, V(-v.z / sp, 0, v.x / sp), s), { radius: .55, life: 1.6 }); mote(dim, a, g, 2, .3); }
  // a body of light lights its surroundings
  if (r.form && T % 8 === 0) light(dim, up(at, 1), 9, 12);
}
/** Every second. Things that are far beneath you feel it. */
export function pressure(p) {
  const r = run(p), d = data(p); if (!ok(p) || !d.set.press || d.rank < 4 && !r.form || r.act && !r.form) return; const R = (r.form ? 9 : 5) + d.rank * .4, a = d.auth, most = (r.form ? 26 : 14) + d.rank * (r.form ? 9 : 4); let n = 0;
  for (const e of foes(p, p.location, R, 8)) {
    if (isBoss(e)) continue; const m = ts(e, 1), hp = safe(() => e.getComponent('minecraft:health').effectiveMax) ?? 99; if (hp > most || (m.awe ?? 0) > now()) continue; m.awe = now() + 240; n++;
    eff(e, 'slowness', 34, 6); eff(e, 'weakness', 80, 1); anim(e, 'g.crushed'); const g = e.location; part(e.dimension, a + '_crack', groundAt(e.dimension, up(g, .4), 3), { radius: 1.1, life: 2 }); part(e.dimension, 'dustpuff', up(g, .2), { n: 4, radius: .6, color: [.72, .67, .62] }); glow(e.dimension, a, up(g, 1), 1.1, .5);
  }
  if (n) { snd(p.dimension, 'god_press', p.location, .55, rnd(.95, 1.1)); wave(p.dimension, a, up(p.location, .1), R); if (!d.seen.press) { d.seen.press = 1; tell(p, '§7Weak things kneel when you come close. They cannot help it.'); } }
}
