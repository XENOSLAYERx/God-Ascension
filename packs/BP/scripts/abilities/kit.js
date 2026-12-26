// Building blocks shared by the ability files: projectiles, zones, targeting helpers.
import { system } from '@minecraft/server';
import { V, add, sub, mul, norm, flat, dist, up, rnd, now, go, wait, later, safe, alive, mid, trail, burst, wave, sigil, fx, drop, fade, move, yawOf, snd, polar, TAU, anim, groundAt } from '../core/util.js';
import { foes, hit, shakeNear, aim, aimPoint, evo } from '../systems/combat.js';
export const REG = {}; export const def = (id, f) => { REG[id] = f; };
export const pitchOf = d => -Math.asin(Math.max(-1, Math.min(1, d.y / (Math.hypot(d.x, d.y, d.z) || 1)))) * 180 / Math.PI;
/** Moves an effect model through the world. onHit(entity|undefined, pos) decides what happens; return true to keep flying. */
export async function shoot(c, o) {
  const { p, dim, a } = c; let pos = { ...o.from }, vel = mul(norm(o.dir), o.speed ?? 1), done = new Set(); const e = o.kind ? fx(dim, o.kind, pos, { size: o.size ?? 1, auth: a, life: (o.life ?? 40) + 30, yaw: yawOf(vel), pitch: pitchOf(vel), ...(o.color ? { color: o.color } : {}) }) : null;
  for (let i = 0; i < (o.life ?? 40); i++) {
    await wait(1); if (!p.isValid) break; if (o.gravity) vel.y -= o.gravity; if (o.home && alive(o.home)) { const w = norm(sub(mid(o.home), pos)), s = Math.hypot(vel.x, vel.y, vel.z); vel = mul(norm(add(norm(vel), w, o.turn ?? .22)), s); }
    const nx = add(pos, vel); let wall = false; if (!o.ghost) try { const h = dim.getBlockFromRay(pos, norm(vel), { maxDistance: Math.max(.6, o.speed ?? 1), includePassableBlocks: false, includeLiquidBlocks: false }); wall = !!h; } catch { }
    pos = nx; e && move(e, pos, yawOf(vel), pitchOf(vel)); if (i % (o.every ?? 1) === 0) (o.trail ?? (q => trail(dim, a, q)))(pos, i);
    if (i % 2 === 0) for (const t of foes(p, pos, o.radius ?? 1.2, 6)) { if (done.has(t.id)) continue; done.add(t.id); if (!o.onHit(t, pos)) { drop(e); return pos; } }
    o.tick?.(pos, i, e); if (wall) { if (o.bounce && o.bounce-- > 0) { vel.y = Math.abs(vel.y) * .6 + .15; continue; } o.onHit(undefined, pos); drop(e); return pos; }
  }
  if (o.expire !== false) o.onHit(undefined, pos); drop(e); return pos;
}
/** Calls f every `every` ticks for `ticks`; stops when the caster leaves. */
export async function zone(c, ticks, every, f) { const d0 = c.p.dimension.id; for (let t = 0; t < ticks; t += every) { if (!c.p.isValid || c.p.dimension.id !== d0) return; safe(() => f(t)); await wait(every); } }
export const eye = p => add(p.getHeadLocation(), p.getViewDirection(), .6);
export const palm = c => up(c.p.location, 2.7);
export { V, add, sub, mul, norm, flat, dist, up, rnd, now, go, wait, later, safe, alive, mid, trail, burst, wave, sigil, fx, drop, fade, move, yawOf, snd, polar, TAU, anim, groundAt, foes, hit, shakeNear, aim, aimPoint, evo };
export { right, dist2, mix, pick, irnd, clamp, dot, len, line, dotline, circle, flash, ringb, dots, aura, tele, bolt, part, resize, airy, psnd, bright, actor, topAt, dirOf } from '../core/util.js';
export { area, heal, ward, energy, hold, held, shove, pullTo, ignite, burning, ts, eff, direct, isBoss, friends, summon, cone, dot_, strike, stagger, isP, maxEnergy, ally, power, number } from '../systems/combat.js';
export { buff, has, buffv, run, data, touch } from '../core/store.js';
