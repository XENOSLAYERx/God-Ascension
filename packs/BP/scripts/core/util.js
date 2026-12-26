// Vector maths, scheduling and the shared effect vocabulary used by every system.
import { world, system, MolangVariableMap, EntityDamageCause } from '@minecraft/server';
import { FX_KIND, ACTOR_KIND, RGB } from '../data/gen.js';
export const V = (x, y, z) => ({ x, y, z });
export const add = (a, b, k = 1) => V(a.x + b.x * k, a.y + b.y * k, a.z + b.z * k);
export const sub = (a, b) => V(a.x - b.x, a.y - b.y, a.z - b.z);
export const mul = (a, k) => V(a.x * k, a.y * k, a.z * k);
export const len = a => Math.hypot(a.x, a.y, a.z);
export const norm = a => { const l = len(a) || 1; return V(a.x / l, a.y / l, a.z / l); };
export const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
export const dist2 = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
export const dot = (a, b) => a.x * b.x + a.y * b.y + a.z * b.z;
export const mix = (a, b, t) => V(a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t, a.z + (b.z - a.z) * t);
export const flat = a => norm(V(a.x, 0, a.z));
export const up = (a, h) => V(a.x, a.y + h, a.z);
export const right = d => V(-d.z, 0, d.x);
export const polar = (c, ang, r, h = 0) => V(c.x + Math.sin(ang) * r, c.y + h, c.z + Math.cos(ang) * r);
export const yawOf = d => Math.atan2(-d.x, d.z) * 180 / Math.PI;
export const dirOf = yaw => V(-Math.sin(yaw * Math.PI / 180), 0, Math.cos(yaw * Math.PI / 180));
export const rnd = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a);
export const irnd = (a, b) => Math.floor(rnd(a, b + 1));
export const pick = a => a[Math.floor(Math.random() * a.length)];
export const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
export const now = () => system.currentTick;
export const wait = n => system.waitTicks(Math.max(1, Math.round(n)));
export const TAU = Math.PI * 2;
export const ov = () => world.getDimension('overworld');
export const REALM = 'gs:divine_realm';

const quiet = /invalid|unloaded|removed|not loaded|LocationInUnloaded|OutOfWorld|LocationOutOfWorld/i;
export function log(tag, e) { const m = `${e?.name ?? ''} ${e?.message ?? e}`; if (!quiet.test(m)) console.warn(`[GS] ${tag}: ${m} ${e?.stack ?? ''}`); }
export const safe = (f, d) => { try { return f(); } catch (e) { log('safe', e); return d; } };
/** Runs an async effect; entities vanishing halfway is normal and must never surface. */
export const go = f => { (async () => { try { await f(); } catch (e) { log('effect', e); } })(); };
export const later = (n, f) => system.runTimeout(() => safe(f), Math.max(1, Math.round(n)));
export const alive = e => { try { return !!e?.isValid && (e.getComponent('minecraft:health')?.currentValue ?? 1) > 0; } catch { return false; } };
export const hp = e => e.getComponent('minecraft:health');
export const mid = e => { const b = e.getAABB?.(); return b ? b.center : up(e.location, 1); };

// --- particles --------------------------------------------------------------------------------
let budget = 0, budgetTick = 0;
/** Global particle budget per tick keeps phones smooth when many effects overlap. */
export function part(dim, id, pos, vars) {
  const t = now(); if (t !== budgetTick) { budgetTick = t; budget = 0; } if (budget++ > 70) return;
  try {
    let m;
    if (vars) {
      m = new MolangVariableMap();
      for (const k in vars) { const v = vars[k]; if (k === 'color') m.setColorRGB('variable.color', { red: v[0], green: v[1], blue: v[2] }); else m.setFloat('variable.' + k, v); }
    }
    dim.spawnParticle(id.includes(':') ? id : 'gs:' + id, pos, m);
  } catch { /* chunk not loaded */ }
}
export const burst = (dim, a, pos, n = 1, s = 0) => { for (let i = 0; i < n; i++) part(dim, a + '_burst', s ? V(pos.x + rnd(-s, s), pos.y + rnd(-s / 2, s / 2), pos.z + rnd(-s, s)) : pos); };
export const trail = (dim, a, pos) => part(dim, a + '_trail', pos);
export const aura = (dim, a, pos) => part(dim, a + '_aura', pos);
export const wave = (dim, a, pos, radius) => part(dim, a + '_wave', pos, { radius });
export const sigil = (dim, a, pos, radius, life) => part(dim, a + '_sigil', pos, { radius, life });
export const flash = (dim, pos, radius, color) => part(dim, 'flash', pos, { radius, color });
export const ringb = (dim, pos, radius, color) => part(dim, 'ringburst', pos, { radius, color });
export const dots = (dim, pos, color) => part(dim, 'dot', pos, { color });
export const tele = (dim, pos, radius, life) => { part(dim, 'telegraph', pos, { radius, life }); part(dim, 'telegraph_fill', pos, { radius, life }); };
export const bolt = (dim, pos) => part(dim, 'bolt', pos);
export const bright = a => RGB[a][0];
export function line(dim, a, from, to, step = .7) { const d = dist(from, to), n = Math.min(28, Math.ceil(d / step)); for (let i = 0; i <= n; i++) trail(dim, a, mix(from, to, i / n)); }
export function dotline(dim, color, from, to, step = .6) { const n = Math.min(24, Math.ceil(dist(from, to) / step)); for (let i = 0; i <= n; i++) dots(dim, mix(from, to, i / n), color); }
export function circle(dim, id, c, r, n, h = 0, vars) { for (let i = 0; i < n; i++) part(dim, id, polar(c, i / n * TAU, r, h), vars); }
export function snd(dim, id, pos, volume = 1, pitch = 1) { try { dim.playSound(id.includes('.') ? id : 'gs.' + id, pos, { volume, pitch }); } catch { } }
export function psnd(p, id, volume = 1, pitch = 1) { try { p.playSound(id.includes('.') ? id : 'gs.' + id, { volume, pitch }); } catch { } }

// --- effect entities ---------------------------------------------------------------------------
const live = new Map();
/** Spawns a 3D effect model (spear, meteor, clock...). It always removes itself. */
export function fx(dim, kind, pos, o = {}) {
  if (live.size > 70) { const k = live.keys().next().value; drop(live.get(k)?.e); }
  try {
    const e = dim.spawnEntity('gs:fx', pos, { initialRotation: o.yaw ?? 0 }), c = o.color ?? (o.auth ? RGB[o.auth][0] : [1, 1, 1]);
    e.setProperty('gs:kind', FX_KIND[kind] ?? 0); e.setProperty('gs:grow', o.grow ?? 8); e.setProperty('gs:size', o.size ?? 1);
    e.setProperty('gs:r', c[0]); e.setProperty('gs:g', c[1]); e.setProperty('gs:b', c[2]);
    if (o.yaw !== undefined || o.pitch !== undefined) e.setRotation({ x: o.pitch ?? 0, y: o.yaw ?? 0 });
    live.set(e.id, { e, die: now() + (o.life ?? 60) }); return e;
  } catch (er) { log('fx', er); }
}
export function actor(dim, kind, pos, o = {}) {
  const e = dim.spawnEntity('gs:actor', pos, { initialRotation: o.yaw ?? 0 });
  e.setProperty('gs:kind', ACTOR_KIND[kind] ?? 0); e.setProperty('gs:size', o.size ?? 1); e.setProperty('gs:shadow', !!o.shadow); e.setProperty('gs:pose', o.pose ?? 0);
  if (o.yaw !== undefined) e.setRotation({ x: 0, y: o.yaw });
  live.set(e.id, { e, die: now() + (o.life ?? 2400) }); return e;
}
export function drop(e) { if (!e) return; live.delete(e.id); try { if (e.isValid) e.remove(); } catch { } }
export const fade = (e, t = 8) => { if (!e) return; try { e.setProperty('gs:grow', 10); e.setProperty('gs:size', 0); } catch { } later(t, () => drop(e)); };
export function resize(e, size, grow) { try { if (grow) e.setProperty('gs:grow', grow); e.setProperty('gs:size', size); } catch { } }
export function reapFx() { const t = now(); for (const [id, l] of live) if (t >= l.die || !l.e.isValid) { live.delete(id); try { l.e.isValid && l.e.remove(); } catch { } } }
export const fxCount = () => live.size;
export const move = (e, pos, yaw, pitch) => { try { e.teleport(pos, yaw === undefined ? undefined : { rotation: { x: pitch ?? 0, y: yaw } }); } catch { } };
export function anim(e, name, o) { try { e.playAnimation('animation.gs.' + name, { blendOutTime: .2, ...o }); } catch { } }
export function groundAt(dim, pos, down = 24) {
  try { for (let b = dim.getBlock(V(pos.x, Math.floor(pos.y) + .5, pos.z)), i = 0; b && i < down; b = b.below(), i++) if (!b.isAir && !b.isLiquid && !/grass$|flower|fern|sapling|snow_layer|tulip|allium|bluet|daisy|vine/.test(b.typeId)) return V(pos.x, b.location.y + 1, pos.z); } catch { }
  return pos;
}
export function topAt(dim, x, z) { try { if (!dim.isChunkLoaded({ x, y: 64, z })) return; const b = dim.getTopmostBlock({ x, z }); return b ? V(x, b.location.y + 1, z) : undefined; } catch { } }
export const airy = (dim, pos) => { try { const b = dim.getBlock(pos); return b ? b.isAir || !b.isSolid && !b.isLiquid : false; } catch { return false; } };
export const Cause = EntityDamageCause;
