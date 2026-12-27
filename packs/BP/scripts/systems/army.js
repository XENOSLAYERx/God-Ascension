// War beside others: soldiers who obey orders, and gods who come when they are called.
import { V, add, sub, mul, up, flat, right, dist, dist2, polar, TAU, rnd, pick, wait, later, now, safe, alive, burst, wave, trail, sigil, bolt, anim, snd, psnd, groundAt, yawOf, mid, aura, move, fade, actor, part } from '../core/util.js';
import { impact, heavens, pillar } from '../core/vfx.js';
import { data, run, touch } from '../core/store.js';
import { say, tell, toast, bark } from '../core/text.js';
import { AUTH, GODS } from '../data/content.js';
import { BOSS_STATS } from '../data/gen.js';
import { TALK } from '../data/gods.js';
import { CALL } from '../data/calls.js';
import { bossScale, ts, eff, foes, aim, hit, strike, isBoss, energy, heal, shakeNear } from './combat.js';
import { play, inScene } from './cinematic.js';
import { fightOf, perform, living, hold } from './bosses.js';
import { godState, reachable } from './gods.js';
import { army, march, dismissAll, soldiers, ranks, inRealm } from './realm.js';
import { count, give } from './progress.js';
const ok_ = p => alive(p) && !inScene(p) && data(p).awake;
const no = (p, t) => { tell(p, `§7${t}`); psnd(p, 'sys_deny', .5); return false; };
const left = (r, k) => Math.max(0, (r.cd[k] ?? 0) - now());
export const secs = t => t >= 1200 ? `${Math.ceil(t / 1200)} min` : `${Math.ceil(t / 20)} s`;
// Orders ----------------------------------------------------------------------------------------------------
/** The whole army at once: they come down in light, in a wedge behind their god. */
export async function muster(p) {
  if (!ok_(p)) return false; if (inRealm(p)) return no(p, 'They are all here already. Call them where the fight is.'); const d = data(p), r = run(p), here = new Set(Object.keys(r.march ?? {}).filter(k => alive(r.march[k])).map(Number)), L = soldiers(d).filter(f => !here.has(f.id) && f.hp > 30).slice(0, ranks(d) - here.size); if (!L.length) return no(p, here.size ? 'Everybody who can fight is already here.' : d.followers.length ? 'Nobody is fit to march. Let them heal first.' : 'You have no followers yet.');
  d.set.body && anim(p, 'f.signal'); snd(p.dimension, 'horn', p.location, 1); psnd(p, 'crowd_cheer', .7); r.order = 'follow'; const f0 = flat(p.getViewDirection()), s0 = right(f0), c = { ...p.location }, dim = p.dimension, a = d.auth ?? 'war'; heavens(dim, a, up(c, 0), 60, 40);
  for (const [i, f] of L.entries()) { const n = i + here.size, row = Math.floor(n / 2) + 1, z = groundAt(dim, up(add(add(c, f0, -1.4 * row - .6), s0, (n % 2 ? 1 : -1) * 1.7 * row), 4), 12); pillar(dim, a, z, .8, 16, .5); const e = march(p, f, { quiet: true, at: up(z, 4) }); if (e) { safe(() => e.setRotation({ x: 0, y: yawOf(f0) })); eff(e, 'slow_falling', 14, 0); later(9, () => { if (alive(e)) { burst(e.dimension, a, up(e.location, .3), 2, .5); anim(e, pick(['g.cheer', 'f.fist', 'f.signal'])); } }); } await wait(4); if (!p.isValid) return false; }
  shakeNear(p, c, .25, .4); const f = pick(L); tell(p, `§6${f.name}§f: ${pick(['We heard you.', 'Point at it.', 'About time. I was sharpening the same edge twice.', 'All of us. Every one.'])}`); return true;
}
export function order(p, o) {
  const r = run(p), L = army(p); if (!L.length) return no(p, 'Nobody is marching with you.'); r.order = o; d_(p) && anim(p, 'f.signal'); snd(p.dimension, 'horn', p.location, .6, o === 'hold' ? .8 : 1.15);
  for (const e of L) { safe(() => e.triggerEvent(o === 'hold' ? 'gs:stand' : 'gs:heel')); part(e.dimension, 'dot', up(e.location, 2.3), { color: o === 'hold' ? [1, .8, .3] : [.5, .9, 1] }); anim(e, o === 'hold' ? 'f.parry' : 'f.nod'); } tell(p, o === 'hold' ? '§6Your army holds this ground.' : '§6Your army follows you.'); return true;
}
const d_ = p => data(p).set.body;
/** Everybody at once, straight at what their god is looking at. */
export async function charge(p) {
  if (!ok_(p)) return false; const r = run(p), d = data(p), L = army(p); if (!L.length) return muster(p); if (left(r, 'charge')) return no(p, `They are catching their breath: ${secs(left(r, 'charge'))}.`); const dim = p.dimension, x = aim(p, 32) ?? foes(p, p.location, 26, 1)[0]; if (!x) return no(p, 'There is nobody to charge at.'); r.cd.charge = now() + 360; r.order = 'follow';
  d_(p) && anim(p, 'f.signal'); snd(dim, 'horn', p.location, 1, 1.1); snd(dim, 'crowd_cheer', p.location, 1, .8); const big = isBoss(x), R = big ? 2.8 : 1.5; L.forEach(e => { safe(() => e.triggerEvent('gs:heel')); anim(e, pick(['f.signal', 'f.fist'])); safe(() => e.setRotation({ x: 0, y: yawOf(sub(x.location, e.location)) })); }); await wait(9);
  await Promise.all(L.map(async (e, i) => { await wait(1 + i * 2); if (!alive(e) || !alive(x)) return; const from = { ...e.location }, q0 = i / L.length * TAU, T = Math.max(6, Math.min(16, Math.round(dist(from, x.location) * .7))); for (let k = 1; k <= T; k++) { if (!alive(e) || !alive(x)) return; const to = polar(x.location, q0, R), k2 = k / T, z = V(from.x + (to.x - from.x) * k2, from.y + (to.y - from.y) * k2 + 1.2, from.z + (to.z - from.z) * k2); safe(() => e.teleport(groundAt(dim, z, 4), { rotation: { x: 0, y: yawOf(sub(x.location, e.location)) } })); if (k % 2) trail(dim, d.auth ?? 'war', up(e.location, .6)); await wait(1); }
    if (!alive(x) || !p.isValid) return; anim(e, ['f.jump_cut', 'f.cut_r', 'f.thrust', 'f.chop', 'f.kick', 'f.spin'][i % 6]); await wait(5); if (!alive(x) || !p.isValid) return; const f = d.followers.find(y => r.march?.[y.id]?.id === e.id); hit(p, x, 6 + (f?.lv ?? 1) * .9 + (f?.role === 'champion' ? 8 : 0), { dot: true, auth: d.auth, bossCut: .02 }); burst(dim, 'war', mid(x), 1, .5); snd(dim, 'swing_heavy', x.location, .7, rnd(.9, 1.2)); provoke(e, x); }));
  if (alive(x)) { impact(dim, 'war', x.location, 5, 2, { noscar: true }); shakeNear(p, x.location, .45, .4); if (!big) for (const y of foes(p, x.location, 5, 8)) hit(p, y, 8, { dot: true, kb: 1.2, from: x.location }); } return true;
}
/** A soldier who has been struck by somebody turns on them: the only way to choose their target for them. */
const provoke = (e, x) => safe(() => { const h = e.getComponent('minecraft:health'), n = h.currentValue; e.applyDamage(1, { cause: 'entityAttack', damagingEntity: x }); later(1, () => safe(() => alive(e) && h.setCurrentValue(n))); });
export function cry(p) {
  if (!ok_(p)) return false; const r = run(p), d = data(p), L = army(p), a = d.auth ?? 'war'; if (!L.length) return no(p, 'Nobody is marching with you.'); if (left(r, 'cry')) return no(p, `Your voice needs a rest: ${secs(left(r, 'cry'))}.`); r.cd.cry = now() + 900; d_(p) && anim(p, 'f.cry'); snd(p.dimension, 'crowd_cheer', p.location, 1); snd(p.dimension, 'horn', p.location, .8, .9); wave(p.dimension, a, p.location, 16); heavens(p.dimension, a, p.location, 40, 30); shakeNear(p, p.location, .3, .5);
  for (const [i, e] of [p, ...L].entries()) { heal(e, e.getComponent('minecraft:health').effectiveMax * .4); eff(e, 'strength', 240, e === p ? 0 : 3); eff(e, 'resistance', 240, 1); eff(e, 'speed', 240, 1); later(3 + i * 2, () => { if (alive(e)) { aura(e.dimension, a, up(e.location, 1)); if (e !== p) anim(e, pick(['g.cheer', 'f.fist', 'f.signal'])); } }); } tell(p, '§6Every sword goes up at once.'); return true;
}
export function home(p) { if (!army(p).length) return no(p, 'Nobody is marching with you.'); const L = army(p); for (const e of L) anim(e, 'g.bow'); later(16, () => { if (p.isValid) dismissAll(p); }); tell(p, '§6Your army goes home. Somebody has made soup.'); return true; }
// Gods who come -------------------------------------------------------------------------------------------------
export const trusted = p => { const d = data(p); return reachable(d).filter(k => d.gods[k] && d.gods[k].o >= 40); };
/** Why a god will not come now, or an empty string. Real time, so that leaving the world does not shorten it. */
export function unwilling(p, k) {
  const d = data(p), r = run(p), G = d.gods[k], f = fightOf(p); if (!G || G.o < 40) return 'does not trust you enough'; if (f?.id === k) return 'is the one you are fighting'; if (f && TALK[k].fr.includes(f.id)) return `will not raise a hand against ${GODS[f.id]?.name ?? 'a friend'}`; const w = (G.call ?? 0) - Date.now(); if (w > 0) return `comes again in ${w > 6e4 ? Math.ceil(w / 6e4) + ' min' : Math.ceil(w / 1e3) + ' s'}`; if (left(r, 'ally')) return `Heaven is still settling: ${secs(left(r, 'ally'))}`; return '';
}
export async function callGod(p, k) {
  if (!ok_(p)) return false; const d = data(p), r = run(p), G = d.gods[k], n = GODS[k].name, why = unwilling(p, k); if (why) return no(p, /^Heaven/.test(why) ? why + '.' : `${n} ${why}.`); if (r.calling) return false; const f = fightOf(p); if (f && (f.killed || f.over || f.brink > now() || (ts(f.e)?.guard ?? 0) > now())) return no(p, 'Not in this breath.');
  const e = f ? f.e : aim(p, 28) ?? foes(p, p.location, 24, 12).sort((a, b) => b.getComponent('minecraft:health').effectiveMax - a.getComponent('minecraft:health').effectiveMax)[0]; if (!e) return no(p, `${n} would arrive, look around, and never let you forget it. Call when there is a fight.`);
  r.calling = true; const dev = G.o >= 70; G.call = Date.now() + (dev ? 5 : 8) * 6e4; r.cd.ally = now() + 1200; touch(p); const dim = p.dimension, a = GODS[k].auth, C = CALL[k], rival = f && TALK[k].ri.includes(f.id), pin = on => { if (!f || f.over || !alive(e)) return; f.pinned = on; if (on) { f.held = -2; f.staggered = now() + 400; f.interrupt = true; hold(f, true); ts(e, 1).guard = now() + 400; } else { f.staggered = 0; f.interrupt = false; ts(e, 1).guard = 0; f.next = now() + 24; hold(f, false); } }; let g_ = null;
  try {
    pin(true); if (!f) { eff(e, 'slowness', 260, 9); eff(e, 'weakness', 260, 9); } d_(p) && anim(p, 'f.signal'); const q = f?.def.body === 'dragon' ? e.location : groundAt(dim, up(e.location, 1), 8); if (f) safe(() => e.teleport(q)); let v = flat(sub(p.location, q)); if (!(Math.hypot(v.x, v.z) > .1)) v = V(0, 0, -1); const z = groundAt(dim, up(add(q, v, 5), 3), 7), st = BOSS_STATS[k]; safe(() => f && e.setRotation({ x: 0, y: yawOf(v) }));
    const L = f ? living(f) : [p], cams = L.filter(s => data(s).set.combatcam).map(s => play(s, 'god_call', { god: k, c: q, from: z, line: rival && C[2] ? C[2] : C[0], id: f?.id })); snd(dim, 'ult_charge', q); sigil(dim, a, up(z, .06), 3.4, 1.6); for (let i = 0; i < 4; i++) { pillar(dim, a, z, .5 + i * .35, 40, .4); await wait(3); }
    g_ = actor(dim, 'god_' + k, up(z, 22), { size: st?.scale ?? 1.3, yaw: yawOf(mul(v, -1)), life: 600, keep: true, pose: 1 }); anim(g_, 'f.dive'); for (let i = 1; i <= 8; i++) { move(g_, up(z, 22 * (1 - (i / 8) ** 1.6)), yawOf(mul(v, -1))); trail(dim, a, up(g_.location, 1)); await wait(1); } impact(dim, a, z, 5, 2, { noscar: true }); if (a === 'thunder') bolt(dim, z); snd(dim, 'boss_slam', z); shakeNear(p, z, .7, .5); anim(g_, 'f.release'); await wait(10); for (const s of L) if (s.isValid && !inScene(s)) bark(s, k, rival && C[2] ? C[2] : C[0], false) || tell(s, `${AUTH[a].code}${n}§f: ${C[0]}`); anim(g_, pick(['f.signal', 'g.talk_a', 'f.nod'])); await wait(30);
    if (alive(e)) await perform(a, e, z, { who: g_, fixed: f?.def.body === 'dragon' || !f && e.typeId === 'minecraft:player', hit: w => { if (f) ts(e, 1).guard = 0; if (alive(e) && p.isValid) { const m = e.getComponent('minecraft:health').effectiveMax, amt = f ? m * (.13 + (dev ? .03 : 0) + (rival ? .04 : 0)) : 60 + d.level * 4; strike(p, e, f ? amt / (bossScale.get(e.id)?.() || 1) : amt, true, { dot: true, auth: a }); } if (p.isValid) for (const y of foes(p, w, f ? 12 : 9, 16)) if (y.id !== e.id && alive(y)) strike(p, y, 40 + d.level * 3, false, { dot: true, auth: a, kb: 1.4, from: w }); if (f) ts(e, 1).guard = now() + 100; } });
    if (g_?.isValid) { anim(g_, pick(['f.nod', 'g.wave_hi', 'g.bow'])); for (const s of L) if (s.isValid) { bark(s, k, C[1], false) || tell(s, `${AUTH[a].code}${n}§f: ${C[1]}`); } } pin(false); await Promise.all(cams); await wait(24); if (g_?.isValid) { anim(g_, 'f.air_guard'); for (let i = 1; i <= 8; i++) { move(g_, up(z, i * i * .5)); trail(dim, a, up(g_.location, .5)); await wait(1); } } if (p.isValid) { d.stats.calls = (d.stats.calls ?? 0) + 1; touch(p); } return true;
  } finally { r.calling = false; fade(g_, 5); if (f?.pinned) pin(false); }
}
/** A horn for whoever has somebody to call. */
export function hornKit(p) { const d = data(p); if (!d.awake || count(p, 'war_horn') || !(d.followers.length > 2 && d.rank >= 5 || trusted(p).length)) return; give(p, 'war_horn', 1, { keep: true }); if (!d.seen.horn) { d.seen.horn = 1; touch(p); toast(p, 'rare', 'War Horn', '§7Orders for your army, and gods who come when you call'); say(p, 'You are not alone any more. I made you something loud to say so with.', true); } }
export const council = async p => { const { command } = await import('./ui.js'); return command(p); };
