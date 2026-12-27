// Choreography: how characters move, fight and react on stage. Every function takes the scene session c first and runs on its clock,
// so slow motion, fast-forward and skipping apply to a battle of thirty people exactly as they do to one line of dialogue.
import { V, add, sub, mul, up, mix, flat, right, polar, yawOf, dist, rnd, irnd, pick, clamp, TAU, Q, safe, anim, move, drop, fade, part, trail, later, tone, now, wait, log, fx, actor, psnd } from './util.js';
import { data } from './store.js';
import * as X from './vfx.js';
export const POSE = Object.fromEntries(['idle', 'float', 'sit', 'guard', 'run', 'charge', 'dash', 'tumble', 'lock', 'cross', 'down', 'kneel', 'walk', 'pray', 'still'].map((n, i) => [n, i]));
/** The stance a character holds between moves. */
export const pose = (e, n) => { if (e?.isValid) safe(() => e.setProperty('gs:pose', POSE[n] ?? 0)); };
export const face = (e, at) => { if (e?.isValid) safe(() => e.setRotation({ x: 0, y: yawOf(sub(at.location ?? at, e.location)) })); };
export const smooth = k => k * k * (3 - 2 * k), fast = k => 1 - (1 - k) ** 3, slowIn = k => k ** 2.2;
const turn = new Map();
/** One clip over a quiet pose, then the next stance. A later call always wins over an earlier one. */
export function act(c, e, clip, ticks = 14, then = 'guard') { if (!e?.isValid) return Promise.resolve(); const id = e.id, n = (turn.get(id) ?? 0) + 1; turn.set(id, n); pose(e, 'still'); anim(e, clip); return c.par(async () => { await c.wait(ticks); if (turn.get(id) === n) { turn.delete(id); if (then) pose(e, then); } }); }
const claim = e => { turn.set(e.id, (turn.get(e.id) ?? 0) + 1); };
/** Moves a character from where it stands to a point: running, dashing or leaping (arc = height of the leap). */
export async function travel(c, e, to, ticks, o = {}) {
  if (!e?.isValid) return; const from = { ...e.location }, d = sub(to, from), yaw = o.face ? yawOf(sub(o.face, from)) : o.yaw ?? (Math.hypot(d.x, d.z) > .2 ? yawOf(d) : e.getRotation().y), ez = o.ease ?? (k => k); if (o.stance !== null) { claim(e); pose(e, o.stance ?? 'run'); }
  await c.tween(ticks, k => { if (!e.isValid) return; const q = mix(from, to, ez(k)); if (o.arc) q.y += Math.sin(k * Math.PI) * o.arc; move(e, q, yaw, 0); o.on?.(q, k); }, o.every ?? 1); if (o.after && e.isValid) pose(e, o.after);
}
/** Knocked off their feet: flies in an arc, hits the ground in a cloud of dust and stays there. */
export async function hurl(c, e, to, o = {}) {
  if (!e?.isValid) return; const h = o.h ?? 2.4, t = o.t ?? 15, from = { ...e.location }, yaw = yawOf(sub(from, to)); claim(e); pose(e, h > 3 ? 'tumble' : 'still'); if (h <= 3) anim(e, 'f.thrown');
  await c.tween(t, k => { if (e.isValid) { const q = mix(from, to, k); q.y += Math.sin(k * Math.PI) * h; move(e, q, yaw, 0); if (o.trail && Math.random() < .5) part(c.dim, o.trail + '_trail', up(q, 1)); } }); if (!e.isValid) return;
  if (h > 3) { pose(e, 'down'); } part(c.dim, 'dust', up(to, .1), { radius: 2.2, color: [.75, .68, .6] }); part(c.dim, 'dustpuff', up(to, .3), { n: 5, radius: 1, color: [.7, .64, .56] });
  const s = mix(from, to, 1.12); await c.tween(7, k => e.isValid && move(e, V(to.x + (s.x - to.x) * fast(k), to.y, to.z + (s.z - to.z) * fast(k)), yaw, 0));
}
/** A soldier's body gives way to light. */
export const vanish = (c, e, a, delay = 0) => c.par(async () => { await c.wait(delay); if (!e.isValid) return; const q = e.location; X.mote(c.dim, a, up(q, .4), 9, .9); X.smoke(c.dim, a, up(q, .5), 2, .6); fade(e, 8); });
/** Steel on steel. */
export function clang(c, q, a = 'war', b = 'thunder', big = 0) { const k = Q ? 1 : 0; X.spark(c.dim, a, q, 5 + big * 8, .8 + big * .7); X.blast(c.dim, k && Math.random() < .5 ? b : a, q, .55 + big * .9, .22); if (big) { X.spark(c.dim, b, q, 10, 1.6); part(c.dim, 'ringburst', q, { radius: 1.6 + big * 1.4, color: [1, .92, .75] }); part(c.dim, 'lens', q, { radius: 1.4 + big }); } }
const FALL = ['f.slain', 'f.thrown'];
const HITS = [['f.cut_r', 5, 14], ['f.cut_l', 5, 14], ['f.chop', 7, 17], ['f.thrust', 5, 14], ['f.spin', 7, 17], ['f.cut_up', 6, 16], ['f.bash', 5, 13], ['f.kick', 5, 13]], KEEP = [['f.parry', 1], ['f.parry', 1], ['f.duck', 0], ['f.hit', 2], ['f.hit2', 2]];
/** One exchange between two characters. swing: a clip name; answer: parry, duck, hit, slain or thrown. Resolves when the blow is over. */
export async function exchange(c, x, y, o = {}) {
  if (!x?.isValid || !y?.isValid) return; const [clip, at, len] = HITS.find(h => h[0] === o.swing) ?? pick(HITS), [ans, snd] = o.answer ? [o.answer, o.answer === 'f.parry' ? 1 : o.answer === 'f.duck' ? 0 : 2] : pick(KEEP), A = x.location, B = y.location, d = flat(sub(B, A)), gap = Math.hypot(B.x - A.x, B.z - A.z), reach = o.reach ?? 1.7; face(x, B); face(y, A);
  act(c, x, clip, len + 2, o.after ?? 'guard'); if (gap > reach + .3) c.par(() => travel(c, x, add(A, d, gap - reach), at, { stance: null, face: B })); await c.wait(at - 1); if (!x.isValid || !y.isValid) return; const m = up(mix(x.location, y.location, .55), 1.1 * (o.size ?? 1));
  if (/slain|thrown/.test(ans)) { if (ans === 'f.thrown') c.par(() => hurl(c, y, add(B, d, rnd(2.4, 4)), { h: rnd(.9, 2) })); else { claim(y); pose(y, 'still'); anim(y, 'f.slain'); } clang(c, m, o.a, o.b, .35); }
  else { act(c, y, ans, ans === 'f.duck' ? 12 : 11, 'guard'); if (snd === 1) clang(c, m, o.a, o.b); else if (snd === 2) X.spark(c.dim, o.a ?? 'war', m, 4, .6); if (snd) c.par(() => travel(c, y, add(B, d, .45), 6, { stance: null, face: A, ease: fast })); }
  if (!o.quiet) c.sound(snd === 1 ? 'parry' : snd ? 'hit_war' : 'swing' + irnd(1, 2), o.vol ?? .3, rnd(.85, 1.2)); await c.wait(o.rest ?? len - at + 2);
}
/** Two soldiers who fight until told to stop: circling, trading blows, one of them falling when alone.fall says so. */
export async function pairOff(c, x, y, until, o = {}) {
  let n = irnd(o.min ?? 3, o.max ?? 7); while (!until() && x.isValid && y.isValid) {
    if (n-- <= 0) { const s = Math.random() < .5, [w, l] = s ? [x, y] : [y, x]; await exchange(c, w, l, { answer: pick(FALL), a: s ? o.a : o.b, b: s ? o.b : o.a, vol: .25 }); vanish(c, l, s ? o.b : o.a, 50); if (w.isValid && !until()) { await act(c, w, 'f.cry', 34); } return w; }
    const [a, b] = Math.random() < .5 ? [x, y] : [y, x]; await exchange(c, a, b, { a: a === x ? o.a : o.b, b: a === x ? o.b : o.a, vol: .16 });
    if (Math.random() < .4 && x.isValid && y.isValid) { const m = mix(x.location, y.location, .5), g = rnd(.5, 1.1) * pick([-1, 1]), r = 1, a0 = Math.atan2(x.location.x - m.x, x.location.z - m.z); await c.tween(10, k => { const A = a0 + g * k; if (x.isValid && y.isValid) { const p = polar(m, A, r), q = polar(m, A + Math.PI, r); move(x, p, yawOf(sub(q, p))); move(y, q, yawOf(sub(p, q))); } }, 2); } else await c.wait(irnd(1, 6));
  }
}
/** Characters who are not speaking still breathe, shift, look around and react. Returns a function that ends it. */
export function living(c, list, clips = ['g.look', 'f.nod', 'f.sigh', 'g.talk_b'], gap = 34) {
  let on = true; list.forEach((e, i) => c.par(async () => { await c.wait(6 + i * 7 % gap); while (on && e?.isValid) { if (!turn.has(e.id)) anim(e, pick(clips)); await c.wait(gap + rnd(gap)); } })); return () => { on = false; };
}
/** Speaks a line while acting it out: clips play one after another for as long as the line lasts. */
export async function speak(c, who, e, text, clips = ['g.talk_a', 'g.talk_b'], o = {}) {
  let on = true; if (e?.isValid) { claim(e); c.par(async () => { for (let i = 0; on && e.isValid; i++) { const n = clips[i % clips.length]; anim(e, n); await c.wait(o.beat ?? 38); } }); } for (const [x, n, t] of o.react ?? []) c.at_(t ?? 14, () => anim(x, n));
  try { await c.say(who, text, o.extra ?? 0); } finally { on = false; }
}
/** Two gods crossing in the air: both dash, meet at m with a flash, and shoot past each other. */
export async function cross(c, x, y, m, o = {}) {
  const t = o.t ?? 9, A = { ...x.location }, B = { ...y.location }, dx = flat(sub(m, A)), dy = flat(sub(m, B)), r = right(dx), pa = add(m, dx, -.9), pb = add(m, dy, -.9); for (const e of [x, y]) { claim(e); pose(e, 'dash'); }
  await c.tween(t, k => { const q = slowIn(k); const u = mix(A, pa, q), v = mix(B, pb, q); move(x, u, yawOf(dx)); move(y, v, yawOf(dy)); if (Q) { trail(c.dim, o.a, up(u, 1.4)); trail(c.dim, o.b, up(v, 1.4)); } });
  act(c, x, pick(['f.air_cut', 'f.air_kick']), 14, 'float'); act(c, y, pick(['f.air_cut', 'f.air_guard']), 14, 'float'); const h = up(m, 1.5); boom(c, h, o.a, o.b, o.power ?? 1); c.shake(.22 * (o.power ?? 1), .25); c.sound(pick(['parry', 'hit_heavy', 'hit_' + o.a, 'hit_' + o.b]), .7, rnd(.8, 1.1)); await c.wait(o.hold ?? 3);
  const ea = o.toA ?? add(up(m, rnd(-1.5, 2.5)), add(dx, r, rnd(-.8, .8)), rnd(5, 7)), eb = o.toB ?? add(up(m, rnd(-1.5, 2.5)), add(dy, r, rnd(-.8, .8)), rnd(5, 7)); await Promise.all([travel(c, x, ea, o.out ?? 9, { stance: 'dash', ease: fast, after: 'float' }), travel(c, y, eb, o.out ?? 9, { stance: 'dash', ease: fast, after: 'float' })]); face(x, y); face(y, x);
}
/** Where two powers meet in the air. */
export function boom(c, q, a, b, k = 1) { X.blast(c.dim, a, q, 1.6 * k, .34); X.blast(c.dim, b, q, 1.1 * k, .26); X.spark(c.dim, a, q, 9 * k, 2 * k); X.spark(c.dim, b, q, 9 * k, 2 * k); part(c.dim, 'ringburst', q, { radius: 4 * k, color: tone(b) }); part(c.dim, 'flash', q, { radius: 5 * k, color: [1, .95, .85] }); part(c.dim, 'lens', q, { radius: Math.min(9, 3 * k) }); }
/** Two gods pushing against each other. The sparks grow until it breaks. */
export async function lock(c, x, y, m, t, a, b) { const d = flat(sub(y.location, x.location)), gap = 1.15 * 1.4; move(x, add(m, d, -gap), yawOf(d)); move(y, add(m, d, gap), yawOf(mul(d, -1))); for (const e of [x, y]) { claim(e); pose(e, 'lock'); } await c.tween(t, k => { const w = Math.sin(k * 9) * .14; move(x, add(m, d, -gap + w), yawOf(d)); move(y, add(m, d, gap + w), yawOf(mul(d, -1))); if (Math.random() < .5 + k) { const q = add(up(m, 1.9), V(rnd(-.3, .3), rnd(-.3, .3), rnd(-.3, .3))); X.spark(c.dim, Math.random() < .5 ? a : b, q, 5 + k * 8, .8 + k * 1.2); if (Math.random() < .25) X.blast(c.dim, a, q, .6 + k, .2); } }, 2); }
/** A line of people somewhere, all facing one point. */
export const row = (c, kind, n, at, o = {}) => Array.from({ length: n }, (_, i) => { const q = at(i), k = Array.isArray(kind) ? kind[i % kind.length] : kind, e = c.actor(k, q, { size: 1, ...o, yaw: o.look ? yawOf(sub(o.look, q)) : o.yaw }); if (o.stance) pose(e, o.stance); return e; });
/** Stage hands without a stage: the same tools for things that happen in the open world, where nobody's camera is taken.
 *  Everyone within r blocks hears and feels it. close() removes whatever is left. */
export function troupe(dim, at, r = 64) {
  const things = [], near = () => safe(() => dim.getPlayers({ location: at, maxDistance: r })) ?? []; let open = true; const STOP = Symbol('closed'), check = () => { if (!open) throw STOP; };
  const s = {
    dim, at, things, get open() { return open; }, get clock() { return now(); }, async wait(t) { const n = Math.max(1, Math.round(t)); for (let i = 0; i < n; i += 4) { check(); await wait(Math.min(4, n - i)); } check(); }, async tween(t, f, every = 1) { const a = now(); for (;;) { check(); const k = Math.min(1, (now() - a) / t); f(k); if (k >= 1) return; await wait(every); } },
    par(f) { return (async () => { try { return await f(); } catch (e) { if (e !== STOP) log('troupe', e); } })(); }, at_(t, f) { return s.par(async () => { await s.wait(t); f(); }); }, loop(every, ticks, f) { const t0 = now(); return s.par(async () => { while (now() - t0 <= ticks) { safe(() => f(now() - t0)); await s.wait(every); } }); },
    actor(k, p, o) { const e = safe(() => actor(dim, k, p, { life: 1200, keep: true, ...o })); if (e) things.push(e); return e; }, fx(k, p, o) { const e = fx(dim, k, p, { life: 600, keep: true, ...o }); if (e) things.push(e); return e; }, part(id, p, v) { part(dim, id, p, v); }, sound(id, v = 1, pi = 1) { for (const p of near()) psnd(p, id, v, pi); },
    shake(i = .3, d = .5) { for (const p of near()) if (data(p).set.shake) safe(() => p.camera.addShake({ intensity: Math.min(1, i), duration: d, type: 'Positional' })); }, slow() { }, close() { open = false; for (const e of things) drop(e); things.length = 0; }, STOP,
  }; return s;
}
