// Central cinematic engine. Every scene runs inside a session that owns the player's camera, input, HUD, fog and music
// and gives all of them back no matter how the scene ends: finished, skipped, timed out, errored, or disconnected.
import { world, system, InputPermissionCategory as IP, HudElement } from '@minecraft/server';
import { V, add, sub, mix, up, wait, now, go, log, actor, fx, drop, anim, part, move, snd, psnd, later, polar, flat, right, safe, clamp } from '../core/util.js';
import { data, run, touch, flush } from '../core/store.js';
import { g, wrapText, headline, drawn, face, tell } from '../core/text.js';
import { GODS, AUTH } from '../data/content.js';
import { ActionFormData } from '../core/form.js';
const SKIP = Symbol('skip'), END = Symbol('end'), LOCKS = [IP.Camera, IP.LateralMovement, IP.Mount];
const sessions = new Map(), registry = new Map();
export const scene = (id, name, fn, o = {}) => registry.set(id, { id, name, fn, ...o });
export const sceneList = () => [...registry.values()];
export const sceneDef = id => registry.get(id);
export const inScene = p => sessions.has(p.id);
export const STYLE = { system: ['§b', 'SYSTEM', 'sys_talk'], self: ['§f', 'You', 'sys_tick'], silence: ['§7§o', 'The First Silence', 'god_talk'], narrator: ['§7§o', '', 'sys_tick'], maren: ['§6', 'Maren', 'sys_tick'], hollow: ['§d', 'The Hollow Herald', 'god_talk'], warden: ['§e', 'Ossuar', 'god_talk'], crowd: ['§e', 'The Faithful', 'sys_tick'], umbraxis: ['§d', 'Umbraxis', 'god_talk'] };
// dark colours cannot be read on the dialogue box
const LIT = { '§0': '§7', '§1': '§9', '§4': '§c', '§5': '§d', '§8': '§7' };
for (const k in GODS) STYLE[k] = [LIT[AUTH[GODS[k].auth].code] ?? AUTH[GODS[k].auth].code, GODS[k].name, 'god_talk'];
/** Small portrait or symbol that fits inside a line. */
export const portrait = who => g('p_' + who) || (who === 'system' ? g('eye') : who === 'silence' ? g('a_void') : '');

class Session {
  constructor(p, id, o) { this.p = p; this.id = id; this.o = o; this.dim = p.dimension; this.at = { ...p.location }; this.yaw = p.getRotation().y; this.things = []; this.tags = 0; this.skipping = false; this.over = false; this.t0 = now(); this.short = data(p).set.cine === 'short'; this.clock0 = 0; this.tick0 = now(); this.pace = data(p).set.speed; this.rate = 1; this.vars = {}; }
  check() { if (this.over || !this.p.isValid) throw END; if (this.skipping) throw SKIP; }
  // time: a scene has its own clock. Fast-forward, the short mode and slow motion all change how fast it runs, so everything on stage stays together.
  get speed() { return this.pace * this.rate / (this.short ? .6 : 1); }
  get clock() { return this.clock0 + (now() - this.tick0) * this.speed; }
  get accel() { return this.pace; }
  set accel(v) { this.clock0 = this.clock; this.tick0 = now(); this.pace = v; }
  /** Slow motion: .3 is a third of the speed. slow(1) ends it. */
  slow(k = 1) { this.clock0 = this.clock; this.tick0 = now(); this.rate = k; }
  /** Every pause in a scene goes through here, so skip and fast-forward work everywhere. */
  async wait(t) { const end = this.clock + t; do { this.check(); await system.waitTicks(clamp(Math.round((end - this.clock) / this.speed), 1, 3)); } while (end - this.clock > .5 * this.speed); this.check(); }
  /** Calls f(k) with k running from 0 to 1 over t ticks of the scene's clock. */
  async tween(t, f, every = 1) { const a = this.clock; for (;;) { this.check(); const k = Math.min(1, (this.clock - a) / t); f(k); if (k >= 1) return; await system.waitTicks(every); } }
  /** Something that happens while the scene goes on. It ends with the scene. */
  par(f) { const q = (async () => { try { return await f(); } catch (e) { if (e !== SKIP && e !== END) log('scene ' + this.id, e); } })(); return q; }
  at_(t, f) { return this.par(async () => { await this.wait(t); f(); }); }
  // camera ---------------------------------------------------------------
  cam(pos, look, t = 0, ease = 'InOutSine') {
    this.check(); const from = this.eye() ?? pos, T = t / this.speed; this.path = { a: T ? from : pos, b: pos, t0: now(), T, lin: ease === 'Linear' }; this.follow(pos); const o = { location: pos }; if (look) o.facingLocation = look; if (t) o.easeOptions = { easeTime: Math.max(.05, T / 20), easeType: ease }; this.last = { pos, look }; safe(() => this.p.camera.setCamera('minecraft:free', o));
  }
  /** Where the camera is at this moment, also in the middle of a move. */
  eye() { const P = this.path; if (!P) return; let k = P.T ? Math.min(1, (now() - P.t0) / P.T) : 1; if (!P.lin) k = k * k * (3 - 2 * k); return mix(P.a, P.b, k); }
  /** The game only draws characters within 70 blocks of the player's body, wherever the camera is. So when a scene goes up into the
   *  sky, the body goes along: hidden, held in place out of sight under the stage, and put back the moment the camera returns. */
  follow(q) {
    if (this.stageY === undefined) return; const high = q.y > (this.at.y + this.stageY) / 2; if (high === !!this.high) return; this.high = high;
    if (high) { mount(this.p, this.at, this.stageY, this.yaw); this.paint(); } else { if (this.crossing) this.fade(0, .05, .5, [1, 1, 1]); drop(this.dome); this.dome = null; for (const e of this.things) safe(() => { if (e?.isValid && e.location.y > this.at.y + 60) drop(e); }); unmount(this.p); this.fog(this.fogId); }
  }
  /** As near to the camera as the 70 block limit around the body allows. */
  zenith() { const e = this.eye(), b = V(this.at.x, this.stageY, this.at.z), n = Math.hypot(e.x - b.x, e.y - b.y, e.z - b.z); return n > 60 ? mix(b, e, 60 / n) : e; }
  /** The sky of heaven: a painted dome that stays centred on the camera, so it looks infinitely far away. */
  paint() {
    const [k, c] = HEAVEN[this.fogId] ?? HEAVEN.celestial; if (this.domeK !== k || !this.dome?.isValid) { drop(this.dome); this.domeK = k; this.dome = fx(this.dim, k, this.zenith(), { size: 10.6, grow: 40, life: 6000, yaw: 180, color: c, keep: true }); if (this.dome) this.things.push(this.dome); if (!this.track) this.track = system.runInterval(() => { if (this.over) return system.clearRun(this.track); if (this.dome?.isValid) move(this.dome, this.zenith()); }, 2); }
    else ['r', 'g', 'b'].forEach((x, i) => safe(() => this.dome.setProperty('gs:' + x, c[i]))); safe(() => { this.p.fogSettings.remove('gs:scene'); this.p.fogSettings.push('gs:clear', 'gs:scene'); });
  }
  /** Awaited, it holds the scene; not awaited, the camera keeps moving while dialogue goes on. */
  shot(pos, look, t, ease) { this.cam(pos, look, t, ease); const q = this.wait(t); q.catch(() => { }); return q; }
  /** A camera that follows: eye(k) and look(k) give a point for every moment. */
  async chase(eye, look, t) { this.cam(eye(0), look(0)); await this.wait(1); const n = Math.max(2, Math.round(t / 4)); for (let i = 1; i <= n; i++) { this.cam(eye(i / n), look(i / n), t / n, 'Linear'); await this.wait(t / n); } }
  async cut(pos, look, hold = 20) { this.cam(pos, look); await this.wait(hold); }
  /** Orbits c at radius r from angle a0 to a1 (degrees). */
  async orbit(c, r, h, a0, a1, t, look = 1.4) { const n = Math.max(2, Math.round(t / 12)); for (let i = 0; i <= n; i++) { const a = (a0 + (a1 - a0) * i / n) * Math.PI / 180, e = polar(c, a, r, h); this.cam(e, up(c, look), i ? t / n : 0, 'Linear'); await this.wait(i ? t / n : 1); } }
  fov(v, t = 10) { safe(() => this.p.camera.setFov(v ? { fov: v, easeOptions: { easeTime: t / 20, easeType: 'InOutSine' } } : { easeOptions: { easeTime: t / 20, easeType: 'InOutSine' } })); }
  shake(i = .3, d = .6) { if (data(this.p).set.shake) safe(() => this.p.camera.addShake({ intensity: Math.min(1.2, i), duration: d, type: 'Positional' })); }
  fade(i = .5, h = .3, o = .7, c = [0, 0, 0]) { safe(() => this.p.camera.fade({ fadeColor: { red: c[0], green: c[1], blue: c[2] }, fadeTime: { fadeInTime: i, holdTime: h, fadeOutTime: o } })); }
  async black(h = .4) { this.fade(.5, h + .3, .6); await this.wait(12); }
  // text -----------------------------------------------------------------
  async say(who, text, extra = 0) {
    this.check(); const p = this.p, [c, n, s] = STYLE[who] ?? ['§f', who, 'sys_tick'], put = t => { this.hold = t; safe(() => p.onScreenDisplay.setActionBar(t)); }, f = face(who), W = text.split(' '); let len = text.length;
    if (!drawn(p)) { const q = wrapText(text, 46), head = n ? `${c}§l${n}§r\n` : ''; put(`${head}§f${q}`); psnd(p, s, .35); }
    else if (!f) { for (const k of ['§8', '§7', '§f']) { put(`gs_n00_${k}${text}`); await this.wait(3); } psnd(p, s, .25); }
    else { let t = ''; for (const [i, w] of W.entries()) { t += (i ? ' ' : '') + w; put(`gs_d${f}_§f${t}`); if (i % 2 === 0) psnd(p, s, .35, .9 + (i * 7 % 5) / 25); len--; await this.wait(this.accel > 1 ? 1 : /[.!?,]$/.test(w) ? 4 : 2); } }
    const end = 22 + len * .75 + extra; for (let i = 0; i < end; i += 20) { put(this.hold); await this.wait(Math.min(20, end - i)); } put(' '); this.hold = null;
  }
async title(t, sub = '', hold = 50) { this.check(); headline(this.p, t, sub, { stayDuration: Math.round(hold / this.accel) }); await this.wait(hold); }
  /** A choice inside a scene. Skipping never skips a decision: the form is shown again afterwards. */
  async choice(who, text, opts) { const [c, n] = STYLE[who] ?? ['§f', who]; this.asking = true; try { return await ask(this.p, `${portrait(who)} ${c}${n}`, `§f${text}`, opts); } finally { this.asking = false; if (!this.p.isValid) this.over = true; } }
  // things ---------------------------------------------------------------
  actor(kind, pos, o) { const a = actor(this.dim, kind, pos, { life: 6000, keep: true, ...o }); this.things.push(a); return a; }
  fx(kind, pos, o) { const a = fx(this.dim, kind, pos, { life: 4800, ...o }); if (a) this.things.push(a); return a; }
  anim(name, e = this.p, o) { if (e === this.p && !data(this.p).set.body) return; anim(e, name, o); }
  sound(id, v = 1, pi = 1) { psnd(this.p, id, v, pi); }
  music(id) { if (data(this.p).set.music) safe(() => id ? this.p.playMusic('gs.music.' + id, { fade: 1, loop: true, volume: .7 }) : this.p.stopMusic()); }
  fog(id) { this.fogId = id; if (this.high) return this.paint(); safe(() => { this.p.fogSettings.remove('gs:scene'); if (id) this.p.fogSettings.push('gs:' + id, 'gs:scene'); }); }
  part(id, pos, vars) { part(this.dim, id, pos, vars); }
  /** Repeats an effect while the scene continues in parallel. */
  loop(every, ticks, f) { const t0 = now(), h = system.runInterval(() => { if (this.over || now() - t0 > ticks) return system.clearRun(h); safe(() => f(now() - t0)); }, every); return () => system.clearRun(h); }
  /** Offsets relative to where the player faced when the scene started: (right, up, forward). */
  rel(x, y, z) { const f = V(-Math.sin(this.yaw * Math.PI / 180), 0, Math.cos(this.yaw * Math.PI / 180)), r = right(f); return V(this.at.x + r.x * x + f.x * z, this.at.y + y, this.at.z + r.z * x + f.z * z); }
}
const HEAVEN = { celestial: ['heaven', [1, 1, 1]], storm: ['heaven', [.62, .72, 1.05]], dream: ['heaven', [1.15, .85, 1.2]], void: ['heaven', [.42, .34, .6]], silence: ['heaven', [.5, .36, .62]], abyss: ['heaven', [.05, .04, .1]], time: ['dawnsky', [1, .92, .7]], dawn: ['dawnsky', [1, 1, 1]], ember: ['dawnsky', [1, .5, .36]] };
/** Lifts the body to the stage. Where it came from is saved first, so even a crash in the middle of a scene ends at home. */
function mount(p, at, y, yaw) {
  const d = data(p), id = p.id; d.stage ??= { x: at.x, y: at.y, z: at.z, d: p.dimension.id, yaw }; touch(p); flush(p); const q = V(at.x, y, at.z); for (const [e, a] of [['invisibility', 0], ['resistance', 4], ['slow_falling', 0]]) safe(() => p.addEffect(e, 20000, { amplifier: a, showParticles: false })); safe(() => p.teleport(q));
  const h = system.runInterval(() => { if (!p.isValid || !sessions.has(id) || !data(p).stage) return system.clearRun(h); if (Math.abs(p.location.y - y) > .7) safe(() => p.teleport(q)); }, 8);
}
export function unmount(p) {
  const d = data(p), s = d.stage; if (!s) return; for (const e of ['invisibility', 'resistance', 'slow_falling']) safe(() => p.removeEffect(e)); run(p).nofall = now() + 60; run(p).air = null;
  try { p.teleport(V(s.x, s.y, s.z), { dimension: world.getDimension(s.d), rotation: { x: 0, y: s.yaw ?? 0 } }); d.stage = null; touch(p); flush(p); } catch (e) { log('unmount', e); }
}
function lock(p, on) { for (const c of LOCKS) safe(() => p.inputPermissions.setPermissionCategory(c, !on)); }
function begin(s) { const p = s.p; run(p).scene = s; safe(() => p.addTag('gs_scene')); lock(p, true); safe(() => p.onScreenDisplay.hideAllExcept([HudElement.TouchControls, HudElement.ItemText])); }
/** Unconditional restore: also called on join, respawn and dimension change, in case the server stopped mid-scene. */
export function restore(p) {
  unmount(p);  safe(() => p.camera.clear()); safe(() => p.camera.stopShaking()); safe(() => p.camera.setFov()); for (const c of [...LOCKS, IP.Movement, IP.Jump, IP.Sneak]) safe(() => p.inputPermissions.setPermissionCategory(c, true));
  safe(() => p.onScreenDisplay.resetHudElementsVisibility()); safe(() => p.fogSettings.remove('gs:scene')); safe(() => p.removeTag('gs_scene')); safe(() => p.onScreenDisplay.setActionBar(' '));
}
/** Plays a scene. Resolves to 'done' | 'skip' | 'off' | 'busy' | 'end'. The caller applies rewards afterwards, so no outcome depends on watching. */
export async function play(p, id, args = {}, o = {}) {
  const def = registry.get(id), d = data(p); if (!def) { log('scene', 'missing ' + id); return 'off'; } const seen = d.scenes[id];
  if (o.replay) { if (!def.replay && def.replay !== undefined) return 'off'; }
  else { d.scenes[id] = (seen ?? 0) + 1; touch(p); if (d.set.cine === 'off' && !def.must) return 'off'; if (d.set.first && seen && !def.always && !def.must) return 'off'; }
  if (def.sky && p.dimension.id === 'minecraft:nether') { tell(p, `${g('eye')} §7There is no sky to look into here. §f${def.name}§7 is waiting in your list of cinematics for when you are out of the Nether.`); return 'off'; }
  for (let i = 0; i < 40 && sessions.has(p.id); i++) await wait(10); if (sessions.has(p.id) || !p.isValid) return 'busy';
  if ((hpv(p) ?? 1) <= 0) return 'end';
  const s = new Session(p, id, def); s.args = args; sessions.set(p.id, s); let out = 'done'; begin(s);
  const guard = system.runTimeout(() => { s.over = true; }, 20 * (def.max ?? 240)); safe(() => p.onScreenDisplay.setTitle(' ', { fadeInDuration: 0, stayDuration: 1, fadeOutDuration: 0 }));
  later(20, () => { if (!s.over && !d.seen.skiphint) { d.seen.skiphint = 1; tell(p, `§8${g('skip')} Tap §7Jump§8 to speed up. Tap §7Sneak§8 twice to skip. You can also type §7/gs:skip§8.`); } });
  try { await def.fn(s, args); } catch (e) { if (e === SKIP) out = 'skip'; else if (e === END) out = 'end'; else { out = 'error'; log('scene ' + id, e); } }
  s.over = true; system.clearRun(guard); if (out === 'skip' && p.isValid) { s.fade(.1, .15, .4); } for (const t of s.things) drop(t);
  sessions.delete(p.id); if (p.isValid) { run(p).scene = null; restore(p); if (s.musicOn !== false) safe(() => p.stopMusic()); if (def.after) safe(() => def.after(s, out)); }
  return out;
}
const hpv = p => { try { return p.getComponent('minecraft:health')?.currentValue; } catch { } };
export function skip(p) { const s = sessions.get(p.id); if (!s || s.asking) return false; s.skipping = true; return true; }
export function abort(id) { const s = sessions.get(id); if (s) { s.over = true; } }
export function cineButton(p, button) {
  const s = sessions.get(p.id); if (!s) return false; const t = now();
  if (button === 'Jump') { s.accel = s.accel >= 3 ? 1 : s.accel + 1; psnd(p, 'sys_tick', .6, 1 + s.accel * .1); }
  else if (t - (s.lastSneak ?? -99) < 16 && t - s.t0 > 15) skip(p); else s.lastSneak = t;
  return true;
}
// Forms -----------------------------------------------------------------
/** Shows a form even if the player is briefly busy (chat open, another form closing). */
export const io = { show: null }; // replaced by the automated tests, which cannot tap a screen
export async function show(p, form) { if (io.show) return io.show(p, form); for (let i = 0; i < 40; i++) { if (!p.isValid) return { canceled: true }; const r = await form.show(p); if (r.cancelationReason !== 'UserBusy') return r; await wait(8); } return { canceled: true }; }
/** Forced decision: closing the form asks again (up to 4 times), then takes the first, safest option. */
export async function ask(p, title, body, opts, must = true) {
  for (let i = 0; i < (must ? 4 : 1); i++) { const f = new ActionFormData().title(title).body(body); for (const o of opts) f.button(typeof o === 'string' ? o : o.t, typeof o === 'string' ? undefined : o.icon); const r = await show(p, f); if (!r.canceled && r.selection !== undefined) return r.selection; if (!p.isValid) return 0; await wait(4); }
  return must ? 0 : -1;
}
