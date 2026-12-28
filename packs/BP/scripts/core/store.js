// Per-player persistence. One JSON document per player, cached in memory, flushed within a second of any change.
import { world, system } from '@minecraft/server';
import { log } from './util.js';
const KEY = 'gs:data', cache = new Map(), rs = new Map();
export const VERSION = 2;
const fresh = () => ({
  v: VERSION, intro: 0, awake: false, level: 1, xp: 0, rank: 1, pts: 0, attr: { might: 0, vitality: 0, spirit: 0, swiftness: 0 }, energy: 60, essence: 0, faith: 50,
  auth: null, auths: {}, seen: {}, scenes: {}, titles: ['mortal'], title: 'mortal', gods: {}, story: { ch: 1, step: 0, n: 0, flags: {} }, side: {}, hidden: {}, trials: {}, boss: {}, sites: {}, lore: [],
  realm: null, followers: [], nextF: 1, stats: { kills: 0, casts: 0, dodges: 0, parries: 0, miracles: 0, deaths: 0, transforms: 0 }, back: null, stash: null, fame: { n: 0, m: 0, id: Math.floor(Math.random() * 1e6) }, prayer: null, stage: null, towns: {}, rivals: {}, job: null, dungeon: {}, worlds: {}, beast: null, beasts: {}, titans: 0,
  set: { cine: 'full', speed: 1, first: true, shake: true, nums: true, body: true, hud: true, pvp: false, music: true, voice: true, combatcam: true, fly: true, touchhelp: true, fx: 2, react: true, crowd: true, leap: true, haste: true, press: true, events: true, text: 'drawn' },
});
/** Older saves are upgraded in place: every field that a newer version adds gets its default. */
export function migrate(d) {
  const f = fresh(), fill = (a, b) => { for (const k in b) if (a[k] === undefined) a[k] = b[k]; else if (b[k] && typeof b[k] === 'object' && !Array.isArray(b[k]) && a[k] && typeof a[k] === 'object') fill(a[k], b[k]); return a; };
  fill(d, f); d.v = VERSION; return d;
}
export function data(p) {
  let d = cache.get(p.id); if (d) return d;
  let raw; try { raw = p.getDynamicProperty(KEY); } catch (e) { log('load', e); }
  if (raw) try { d = migrate(JSON.parse(raw)); } catch (e) { log('corrupt save, backup kept', e); try { p.setDynamicProperty(KEY + ':backup', raw); } catch { } }
  if (!d) d = fresh();
  cache.set(p.id, d); return d;
}
const dirty = new Set();
export const touch = p => dirty.add(p.id);
export function flush(p) { const d = cache.get(p.id); if (!d) return; try { const s = JSON.stringify(d); if (s.length > 32000) { d.lore = d.lore.slice(-40); } p.setDynamicProperty(KEY, JSON.stringify(d)); dirty.delete(p.id); } catch (e) { log('save', e); } }
export function flushAll() { if (!dirty.size) return; for (const p of world.getAllPlayers()) if (dirty.has(p.id)) flush(p); }
export function forget(id) { cache.delete(id); rs.delete(id); dirty.delete(id); }
export function reset(p) { cache.set(p.id, fresh()); flush(p); rs.delete(p.id); return data(p); }
export function load(p, json) { cache.set(p.id, migrate(JSON.parse(json))); flush(p); return data(p); }
/** Runtime state: never saved, always safe to lose. */
export function run(p) {
  let r = rs.get(p.id);
  if (!r) rs.set(p.id, r = { cd: {}, buff: {}, sel: 0, lock: 0, iframe: 0, ward: 0, combo: 0, comboT: 0, form: null, scene: null, near: false, hist: [], last: {}, toasts: [], tap: 0, blockT: 0 });
  return r;
}
export const has = (p, b) => (run(p).buff[b]?.until ?? 0) > system.currentTick;
export const buff = (p, b, ticks, v = 1) => { run(p).buff[b] = { until: system.currentTick + ticks, v }; };
export const buffv = (p, b, d = 0) => has(p, b) ? run(p).buff[b].v : d;
// world-wide state shared by all players
export const wget = (k, d) => { try { const v = world.getDynamicProperty('gs:w:' + k); return v === undefined ? d : JSON.parse(v); } catch { return d; } };
export const wset = (k, v) => { try { world.setDynamicProperty('gs:w:' + k, JSON.stringify(v)); } catch (e) { log('wset', e); } };
