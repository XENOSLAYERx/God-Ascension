// Things that happen while you are only walking somewhere: falling stars, gods who fight over your head, and raids on villages.
import { passing } from './titans.js';
import { world } from '@minecraft/server';
import { V, add, sub, mul, up, mix, flat, right, dist, dist2, polar, TAU, rnd, irnd, pick, wait, later, go, now, safe, log, alive, burst, wave, trail, flash, bolt, anim, snd, psnd, groundAt, topAt, yawOf, mid, move, fade, drop, fx, actor, part, REALM, Q } from '../core/util.js';
import { impact, heavens, pillar, scar, beam, gather, mote } from '../core/vfx.js';
import { troupe, cross, exchange, hurl, travel, pose, face, boom, lock } from '../core/choreo.js';
import { data, run, touch } from '../core/store.js';
import { g, say, tell, toast, bark, bar } from '../core/text.js';
import { AUTH, GODS } from '../data/content.js';
import { TALK } from '../data/gods.js';
import { DUEL } from '../data/duels.js';
import { foes, eff, energy, heal, shakeNear } from './combat.js';
import { inScene, ask } from './cinematic.js';
import { fightOf } from './bosses.js';
import { op, reachable } from './gods.js';
import { inRealm } from './realm.js';
import { activity, busy, defend } from './activity.js';
import { essence, give, addXp, need } from './progress.js';
import { believe, crowd, celebrate, bubble } from './worship.js';
import { mark, unmark } from './sites.js';
import { emit } from './quests.js';
import { nextRival, approach } from './rivals.js';
const free = p => { const r = run(p), d = data(p); return alive(p) && d.awake && !r.ev && !r.scene && !r.menu && !r.pil && !r.building && !r.starting && !r.calling && !busy(p) && !fightOf(p) && !inScene(p) && p.dimension.id === 'minecraft:overworld'; };
/** Open sky above and the surface close by. */
const outside = p => { const t = topAt(p.dimension, p.location.x, p.location.z); return t && t.y <= p.location.y + 3; };
const night = () => { const t = world.getTimeOfDay(); return t > 12800 && t < 23200; };
/** Dry, open, level ground at about the asked distance, in front of the player when possible. */
function place(p, r0, r1, h = 14) {
  const v = p.getViewDirection(), a = Math.atan2(v.x, v.z); for (let i = 0; i < 26; i++) { const q = polar(p.location, a + rnd(-1, 1) * (.5 + i * .12), rnd(r0, r1)), t = topAt(p.dimension, q.x, q.z); if (!t || Math.abs(t.y - p.location.y) > h) continue; const b = safe(() => p.dimension.getBlock(up(t, -.5))); if (!b || b.isLiquid || /leaves|log/.test(b.typeId)) continue; return t; }
}
const lead = (p, q, rgb) => mark(p, q, rgb), unlead = p => { if (!p.isValid) return; unmark(p); run(p).placeT = 0; };
/** One event at a time for each player. ok() turns false when they leave, die, travel or start something bigger. */
async function event(p, id, f) {
  const r = run(p); if (r.ev || !p.isValid) return false; const c = { id, dim: p.dimension, things: [], mobs: [], ok: () => p.isValid && alive(p) && p.dimension.id === c.dim.id && !r.scene && !fightOf(p) && r.ev === c, msg: (m, t = 24) => { r.msg = { t: now() + t, m }; } }; r.ev = c;
  try { return await f(c); } catch (e) { if (typeof e !== 'symbol') log('event ' + id, e); return false; } finally { if (r.ev === c) r.ev = null; c.things.forEach(drop); c.s?.close(); for (const m of c.mobs) safe(() => m.isValid && (mote(m.dimension, 'void', m.location, 5, .6), m.remove())); }
}
const reward = (p, k = 1) => { const d = data(p), n = Math.round((8 + d.rank * 3) * k); essence(p, n); addXp(p, need(d.level) * .35 * k); d.stats.events = (d.stats.events ?? 0) + 1; touch(p); emit(p, 'event'); return n; };
const spawn = (c, type, q) => safe(() => { const z = groundAt(c.dim, up(q, 6), 16); part(c.dim, 'silence', up(z, 1)); const m = c.dim.spawnEntity('gs:' + type, z); m.addTag('gs_temp'); c.mobs.push(m); return m; });
// A star falls ------------------------------------------------------------------------------------------------------
export const star = p => event(p, 'star', async c => {
  const { dim } = c, d = data(p), q = place(p, 20, 32); if (!q) return false; const from = add(q, flat(sub(q, p.location)), 26), s0 = up(add(from, right(flat(sub(q, p.location))), rnd(-14, 14)), 42);
  psnd(p, 'cine_choir', .5, 1.4); toast(p, 'rare', 'A star is falling', '§7Look up', true); const m = fx(dim, 'star', s0, { size: 3, color: [1, .94, .7], life: 120, keep: true }), m2 = fx(dim, 'meteor', s0, { size: 2.4, color: [1, .85, .5], life: 120, keep: true }); c.things.push(m, m2); let end = { ...s0 };
  for (let i = 1; i <= 46; i++) { const k = (i / 46) ** 1.5, z = mix(s0, up(q, .5), k); for (const e of [m, m2]) if (e) move(e, z, i * 14, i * 9); if (i > 1) beam(dim, 'light', end, z, 1.1, .9); if (i % 2) { mote(dim, 'light', z, 6, 1.2); trail(dim, 'fire', mix(end, z, .5)); } if (i % 6 === 0) flash(dim, z, 4 + k * 5, [1, .9, .6]); if (i === 30) snd(dim, 'cine_whoosh', p.location, 1, .8); end = z; await wait(1); if (!c.ok()) return false; }
  drop(m2); drop(m); impact(dim, 'light', q, 9, 3); impact(dim, 'fire', q, 5, 2, { noscar: true }); heavens(dim, 'light', q, 70, 50); scar(dim, 'fire', q, 6, 90); snd(dim, 'ult_impact', q, 1); snd(dim, 'cine_boom', p.location, .9); shakeNear(p, q, .8, .9, 60);
  const e = fx(dim, 'crystal', up(q, .2), { size: 1.5, color: [1, .93, .62], life: 20 * 200, keep: true, grow: 6 }); c.things.push(e); lead(p, q, [1, .9, .4]); say(p, pick(['That was a star. It fell on purpose. Go, before something hungrier gets there.', 'Somebody up there dropped something. Finders, keepers.']), true); await wait(40);
  const n = Math.min(6, 2 + Math.floor(d.rank / 2)); let came = false, guard = [];
  for (let t = 0; t < 180 * 5; t++) {
    if (!c.ok()) return unlead(p), false; const D = dist2(p.location, q); if (t % 5 === 0) { pillar(dim, 'light', q, .7, 40, .8); part(dim, 'light_halo', up(q, 1.4), { radius: 2 }); mote(dim, 'light', up(q, 1), 6, 2); } if (D > 90) { unlead(p); return false; }
    if (!came && D < 14) { came = true; snd(dim, 'boss_tell', q, .8); for (let i = 0; i < n; i++) { const x = spawn(c, ['hollow', 'shade', 'hollow_knight'][Math.min(2, Math.floor(i * (d.rank > 4 ? 1 : .6)) % 3)], polar(q, i / n * TAU, 5)); if (x) guard.push(x); await wait(3); } c.msg('§6They want it too.', 50); }
    guard = guard.filter(alive); if (came && !guard.length && D < 3.4) break; if (came && t % 5 === 0) c.msg(guard.length ? `${g('star')} §6The star  §7${guard.length} still guard it` : `${g('star')} §6Touch the star`, 24); if (t === 180 * 5 - 1) { unlead(p); return false; } await wait(4);
  }
  unlead(p); if (e) { const at = { ...e.location }; for (let i = 1; i <= 12; i++) { move(e, mix(at, up(p.location, 2.6), i / 12), i * 30); trail(dim, 'light', e.location); await wait(1); } } data(p).set.body && anim(p, 'f.reach_out'); snd(dim, 'sys_rare', p.location, 1); fade(e, 6); burst(dim, 'light', up(p.location, 2), 3, .8); const got = reward(p); give(p, 'starsilk', irnd(1, 2)); if (Math.random() < .3 + d.rank * .03) give(p, 'celestial_ingot', irnd(1, 3)); c.done = true;
  const w = d.set.text ? await ask(p, `${g('star')} A wish`, '§fIt is still warm, and it is listening. A fallen star owes one wish.', ['§b§lPower\n§7Essence', '§6§lTo be remembered\n§7Believers', '§a§lRest\n§7Health, energy, wrath'], false) : 0; if (!p.isValid) return true;
  if (w === 1) believe(p, 12 + d.rank * 4); else if (w === 2) { heal(p, 40); energy(p, 999); run(p).wrath = Math.max(run(p).wrath ?? 0, 99); eff(p, 'regeneration', 600, 1); } else essence(p, got); toast(p, 'done', 'A wish, granted', `§b+${w === 1 || w === 2 ? got : got * 2} Essence`); return true;
});
// Two gods and one sky --------------------------------------------------------------------------------------------------
const pairs = d => { const R = reachable(d).length ? Object.keys(GODS).filter(k => k !== 'orivane' && k !== 'nihara') : [], out = []; for (const a of R) for (const b of TALK[a].ri) if (R.includes(b) && !out.some(x => x.includes(a) && x.includes(b))) out.push([a, b]); return out; };
export const duel = (p, who) => event(p, 'duel', async c => {
  const { dim } = c, d = data(p), L = pairs(d), two = who ?? pick(L), q = place(p, 10, 15, 10); if (!two || !q) return false; const [a, b] = Math.random() < .5 ? two : [two[1], two[0]], A = GODS[a].auth, B = GODS[b].auth, [la, lb] = DUEL[[a, b].sort().join('+')] ?? DUEL.any, one = [a, b].sort()[0] === a, sa = one ? la : lb, sb = one ? lb : la;
  const s = c.s = troupe(dim, q, 60), m = up(q, 9), u = right(flat(sub(q, p.location))), o = { size: 2.1, pose: 'float' }, x = s.actor('god_' + a, add(up(m, 16), u, -12), { ...o, pose: 1 }), y = s.actor('god_' + b, add(up(m, 16), u, 12), { ...o, pose: 1 }), T = { a: A, b: B }; if (!x || !y) return false;
  toast(p, 'warn', 'Gods are fighting overhead', `§7${GODS[a].name} and ${GODS[b].name}`, true); s.sound('cine_thunder', .7); heavens(dim, A, add(m, u, -9), 60, 50); heavens(dim, B, add(m, u, 9), 60, 50); const near = () => { if (!c.ok() || dist2(p.location, q) > 56) throw s.STOP; };
  await Promise.all([travel(s, x, add(m, u, -7), 16, { stance: 'dash', after: 'float' }), travel(s, y, add(m, u, 7), 16, { stance: 'dash', after: 'float' })]); face(x, y); face(y, x); anim(x, 'f.signal'); bark(p, a, sa, false) || tell(p, `${GODS[a].name}: ${sa}`); await s.wait(44); near(); anim(y, 'f.shrug'); bark(p, b, sb, false) || tell(p, `${GODS[b].name}: ${sb}`); await s.wait(44); near();
  const hub = () => add(up(m, rnd(-3, 4)), u, rnd(-4, 4)); for (let i = 0; i < 3; i++) { await cross(s, x, y, hub(), { ...T, t: 9 - i, power: 1.7 + i * .4 }); near(); }
  move(x, add(m, u, -1.1)); move(y, add(m, u, 1.1)); for (let i = 0; i < 4; i++) await exchange(s, i % 2 ? y : x, i % 2 ? x : y, { a: i % 2 ? B : A, b: i % 2 ? A : B, vol: .6, size: 2.1, reach: 2.2, answer: ['f.parry', 'f.duck', 'f.parry', 'f.hit'][i], after: 'float', rest: 5 }); near();
  // each throws what they are: whatever misses lands on the ground
  const shot = async (e, t, k) => { anim(e, 'f.cast'); const f = up(e.location, 1.6), to = groundAt(dim, up(add(polar(q, rnd(TAU), rnd(4, 9)), u, 0), 6), 20), z = s.fx('orb', f, { size: 1.5, auth: k, life: 60 }); for (let i = 1; i <= 9; i++) { const w = i < 5 ? mix(f, up(t.location, 1.4), i / 5) : mix(up(t.location, 1.4), to, (i - 4) / 5); if (z) move(z, w, i * 40); trail(dim, k, w); await s.wait(1); } drop(z); impact(dim, k, to, 4, 2); snd(dim, 'hit_' + k, to); s.shake(.4, .4); for (const h of foes(p, to, 4, 6)) safe(() => h.applyDamage(30)); };
  const back = (e, k) => travel(s, e, add(up(m, rnd(-1, 3)), u, k * 8), 8, { stance: 'dash', face: m, after: 'float' }); await Promise.all([back(x, -1), back(y, 1)]); for (let i = 0; i < 2 + Q; i++) { const w = i % 2; anim(w ? x : y, 'f.air_guard'); await shot(w ? y : x, w ? x : y, w ? B : A); near(); }
  s.sound('cine_riser', .8); gather(dim, A, () => up(x.location, 1.4), 22, 3); gather(dim, B, () => up(y.location, 1.4), 22, 3); anim(x, 'f.gather'); anim(y, 'f.gather'); await s.wait(22); near(); const win = Math.random() < .5, W = win ? x : y, F = win ? y : x, kw = win ? a : b, kf = win ? b : a, wa = GODS[kw].auth, fa = GODS[kf].auth;
  pose(x, 'lock'); pose(y, 'lock'); for (let i = 0; i < 26; i += 2) { const k = i / 26, z = up(add(m, u, (win ? 1 : -1) * k ** 3 * 5.5), 1.4); beam(dim, A, up(x.location, 1.8), z, 1.3, .2); beam(dim, B, up(y.location, 1.8), z, 1.3, .2); boom(s, z, A, B, 1.3 + k); s.shake(.2 + k * .3, .2); if (i % 8 === 0) s.sound('hit_heavy', .6, .7 + k * .6); await s.wait(2); } boom(s, up(F.location, 1.2), A, B, 3); flash(dim, F.location, 16, [1, 1, .9]); s.sound('ult_impact', 1);
  const g0 = groundAt(dim, up(add(q, flat(sub(p.location, q)), 3), 8), 24); await hurl(s, F, g0, { h: 4, t: 18, trail: fa }); impact(dim, wa, g0, 7, 3); s.shake(1, .8); snd(dim, 'boss_slam', g0); pose(F, 'down'); lead(p, g0, [1, .8, .4]); bark(p, kw, DUEL.won[kw] ?? 'And stay there.', false) || tell(p, `${GODS[kw].name} has won.`); anim(W, 'f.signal'); await s.wait(30); pose(F, 'kneel');
  const c0 = d.stats.casts; let side = 0; for (let t = 0; t < 100 && !side; t++) { if (!c.ok()) break; c.msg(`§6${GODS[kf].name} has fallen. §fSneak beside them: help. §7Cast: cheer the winner`, 12); const D = dist2(p.location, g0); if (D < 4.6 && p.isSneaking) side = 1; else if (d.stats.casts > c0) side = 2; if (t % 12 === 6) anim(F, pick(['f.sigh', 'f.broken'])); if (D > 50) break; await wait(4); }
  unlead(p); if (!p.isValid) return false;
  if (side === 1) { face(F, p.location); anim(F, 'f.reach_out'); d.set.body && anim(p, 'f.reach_out'); part(dim, 'heal', up(g0, 1)); burst(dim, 'light', up(g0, 1), 2, .6); await s.wait(14); pose(F, 'idle'); anim(F, 'f.nod'); bark(p, kf, pick(['You did not have to do that. Nobody ever does.', 'Tell no one that I needed that. ...Thank you.', 'I will remember which of you came down here.']), false); op(p, kf, 12); op(p, kw, -3, true); const e = reward(p); give(p, pick(['divine_nectar', 'starsilk', 'celestial_ingot']), 1); toast(p, 'done', `${GODS[kf].name} owes you`, `§b+${e} Essence`); await s.wait(40); }
  else if (side === 2) { face(W, p.location); anim(W, 'f.signal'); bark(p, kw, pick(['HA! You see? They have taste!', 'At least somebody was paying attention.', 'Your applause is noted. It is also correct.']), false); op(p, kw, 8); op(p, kf, -4, true); const e = reward(p, .7); toast(p, 'done', `${GODS[kw].name} noticed you`, `§b+${e} Essence`); await s.wait(40); }
  for (const [e, k] of [[F, fa], [W, wa]]) { pose(e, 'float'); pillar(dim, k, groundAt(dim, e.location, 24), 1, 40, .7); s.par(() => travel(s, e, up(e.location, 26), 16, { stance: 'float' })); } await s.wait(16); if (dim.id === p.dimension.id && A === 'thunder') bolt(dim, g0); return side || true;
});
// A village under attack ------------------------------------------------------------------------------------------------
export const village = p => { const L = crowd(p.dimension, p.location, 42, 24).filter(e => e.typeId !== 'gs:follower'); if (L.length < 3) return null; const c = mul(L.reduce((s, e) => add(s, e.location), V(0, 0, 0)), 1 / L.length), n = L.reduce((x, y) => dist2(x.location, c) < dist2(y.location, c) ? x : y); return { L, c: groundAt(p.dimension, up(n.location, 2), 6) }; };
export const raid = p => activity(p, 'raid', async c => {
  const v = village(p), d = data(p), r = run(p); if (!v) return false; const { dim } = c, q = v.c, waves = d.rank >= 6 ? 4 : 3; let hope = 100, foesL = []; r.ev = { id: 'raid' };
  try {
    snd(dim, 'horn', p.location, 1, .6); psnd(p, 'horn', .9, .6); if (d.set.music) safe(() => p.playMusic('gs.music.battle', { fade: 1, loop: true, volume: .6 })); safe(() => p.fogSettings.push('gs:silence', 'gs:raid')); lead(p, q, [1, .3, .3]); toast(p, 'warn', 'A village is under attack', '§fThe Hollow are coming down the road'); say(p, 'They do not have walls. They have you.', true); for (const e of v.L.slice(0, 4)) bubble(e, pick(['They are at the well!', 'Get inside! Get inside!', 'Somebody is here. Look! Somebody is HERE!', 'Not again. Please, not again.']), 3); await wait(50);
    for (let w = 1; w <= waves; w++) {
      if (!c.ok()) return false; const n = Math.min(3 + w + Math.floor(d.rank / 2), Q ? 10 : 6), a0 = rnd(TAU), gate = up(groundAt(dim, up(polar(q, a0, 19), 8), 20), .2), po = fx(dim, 'portal', up(gate, 2), { size: 2.2, color: [.55, .25, .9], life: 300, keep: true, yaw: a0 * 57.3 }); c.things.push(po); toast(p, 'warn', w === waves ? 'Last wave' : `Wave ${w} of ${waves}`, w === waves ? '§fTheir captain has come in person' : '§7Look for the dark gate', true); snd(dim, 'boss_tell', gate); wave(dim, 'void', gate, 9);
      for (let i = 0; i < n; i++) { const boss = w === waves && i === 0, z = groundAt(dim, up(add(gate, V(rnd(-2, 2), 0, rnd(-2, 2))), 4), 12), m = safe(() => dim.spawnEntity('gs:' + (boss ? 'hollow_knight' : ['hollow', 'hollow', 'shade', 'hollow_knight'][i % (1 + w)]), z)); if (!m) continue; m.addTag('gs_temp'); if (boss) { m.nameTag = '§5Captain of the Hollow'; eff(m, 'health_boost', 9999, 9 + d.rank); eff(m, 'strength', 9999, 2); later(2, () => safe(() => { const h = m.getComponent('minecraft:health'); h.setCurrentValue(h.effectiveMax); })); burst(dim, 'void', up(z, 1), 4, 1); } burst(dim, 'void', up(z, 1), 1, .4); c.mobs.push(m); foesL.push(m); safe(() => m.applyImpulse(mul(flat(sub(q, z)), .5))); await wait(5); }
      later(30, () => fade(po, 10)); for (let t = 0; t < 420; t++) {
        await wait(4); if (!c.ok()) return false; const away = dist2(p.location, q) > 64; if (!away) { foesL = foesL.filter(alive); if (!foesL.length) break; } if (t % 5) continue; const V_ = v.L.filter(alive); for (const e of V_) eff(e, 'resistance', 60, 4); const inn = away ? 0 : foesL.filter(f => V_.some(x => dist2(x.location, f.location) < 5)).length; hope = Math.max(0, hope - inn * 1.5); if (away) hope = Math.max(0, hope - 6);
        if (!away) for (const f of foesL) { const D = dist2(f.location, q); if (D > 34 || f.location.y < q.y - 14) safe(() => f.teleport(groundAt(dim, up(polar(q, rnd(TAU), 14), 8), 20))); else if (D > 9 && t % 15 === 0) safe(() => { const u = flat(sub(q, f.location)); f.applyImpulse(V(u.x * .35, .2, u.z * .35)); }); }
        r.msg = { t: now() + 26, m: `${g('people')} §6Hope ${bar(hope, 100, 'bh', 6)}  §7${foesL.length} left, wave ${w}/${waves}` }; if (hope <= 0) { say(p, 'They took what they came for, and they left. So did the people\'s belief. Go home. Tomorrow we come back.', true); d.fame.n = Math.max(0, d.fame.n - 10); touch(p); toast(p, 'warn', 'The village fell silent', '§7Fewer people say your name today'); return false; }
      }
      if (foesL.length) { foesL.forEach(f => safe(() => f.remove())); foesL = []; } if (w < waves) { psnd(p, 'crowd_cheer', .5); await wait(40); }
    }
    psnd(p, 'crowd_cheer', 1); heavens(dim, d.auth ?? 'light', q, 80, 60); for (const e of v.L.filter(alive).slice(0, 5)) bubble(e, pick(['It is over. It is OVER!', 'Did you see that? DID YOU SEE THAT?', 'I am naming the goat after you.', 'We are still here!']), 4); celebrate(p, 'boss'); const e = reward(p, 1.6); believe(p, 20 + d.rank * 6); give(p, pick(['celestial_ingot', 'starsilk', 'divine_nectar']), irnd(1, 2)); toast(p, 'done', 'The village stands', `§b+${e} Essence §7and a feast you will not be allowed to leave`); return true;
  } finally { r.ev = null; unlead(p); if (p.isValid) { safe(() => p.stopMusic()); safe(() => p.fogSettings.remove('gs:raid')); } }
});
/** Travellers on the road, when there is no village to raid. */
export async function caravan(p) { const q = place(p, 14, 22, 8); if (!q) return false; const d = data(p); lead(p, q, [1, .6, .3]); snd(p.dimension, 'crowd_gasp', p.location, 1); toast(p, 'warn', 'Voices on the road', '§fTravellers are surrounded'); const ok = await defend(p, q, { waves: 2, people: 4, r: 12, names: ['Carter', 'Ilsa', 'Old Wynn', 'The cook'], size: w => 2 + w + Math.floor(d.rank / 3), types: ['hollow', 'shade', 'hollow_knight'], start: 'Four of them, one cart, and no plan. Go.' }); unlead(p); if (ok && p.isValid) { const e = reward(p); believe(p, 8 + d.rank * 3); give(p, 'minecraft:golden_carrot', 4); toast(p, 'done', 'The road is open', `§b+${e} Essence`); } return ok; }
/** A challenger on the road. */
export async function rival(p) { const id = nextRival(p); return id ? approach(p, id) : false; }
/** A hill that goes for a walk. */
export const titan = p => passing(p);
export const KINDS_ = { star, duel, raid, caravan, rival, titan };
/** Called once a minute. The first one comes after some minutes of play, the next ones a good while apart. */
export function eventTick(p) {
  const r = run(p), d = data(p), t = now(); if (d.set.events === false || d.story.ch < 2 || d.story.ch === 9) return; r.evT ??= t + irnd(5000, 9000); if (t < r.evT || !free(p) || !outside(p) || p.isSneaking || foes(p, p.location, 14, 3).length) return; if (world.getAllPlayers().some(q => q.id !== p.id && run(q).ev && q.dimension.id === p.dimension.id && dist(q.location, p.location) < 90)) return;
  const L = []; if (village(p)) L.push('raid', 'raid', 'raid'); else L.push('caravan'); if (night()) L.push('star', 'star', 'star'); else L.push('star'); if (d.rank >= 2 && nextRival(p)) L.push('rival', 'rival', 'rival'); if (d.rank >= 2 && pairs(d).length) L.push('duel', 'duel'); if (d.rank >= 3 && !night() && !village(p)) L.push('titan'); const M = L.filter(k => k !== r.lastEv), k = pick(M.length ? M : L); r.lastEv = k; r.evT = t + 1200; go(async () => { const ok = await KINDS_[k](p); if (p.isValid) run(p).evT = now() + (ok ? irnd(11000, 20000) : irnd(3000, 6000)); });
}
