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
export const REALM = 'gs:divine_realm', BEYOND = 'gs:beyond';

const quiet = /invalid|unloaded|removed|not loaded|LocationInUnloaded|OutOfWorld|LocationOutOfWorld/i;
export function log(tag, e) { const m = `${e?.name ?? ''} ${e?.message ?? e}`; if (!quiet.test(m)) console.warn(`[GS] ${tag}: ${m} ${e?.stack ?? ''}`); }
export const safe = (f, d) => { try { return f(); } catch (e) { log('safe', e + ' ' + String(f).slice(0, 140)); return d; } };
/** Runs an async effect; entities vanishing halfway is normal and must never surface. */
export const go = f => { (async () => { try { await f(); } catch (e) { log('effect', e); } })(); };
export const later = (n, f) => system.runTimeout(() => safe(f), Math.max(1, Math.round(n)));
export const alive = e => { try { return !!e?.isValid && (e.getComponent('minecraft:health')?.currentValue ?? 1) > 0; } catch { return false; } };
export const hp = e => e.getComponent('minecraft:health');
export const mid = e => { const b = e.getAABB?.(); return b ? b.center : up(e.location, 1); };

// --- particles --------------------------------------------------------------------------------
let budget = 0, budgetTick = 0;
/** Effect quality for the whole world: 2 full, 1 lighter, 0 only what is needed to read a fight. */
export let Q = 2; export const setQ = v => { Q = v; };
const EXTRA = /_smoke$|_mote$|^rubble$|^dust|^lens$|_rays$|^petals$/;
/** Global particle budget per tick keeps phones smooth when many effects overlap. */
export function part(dim, id, pos, vars) {
  const t = now(); if (t !== budgetTick) { budgetTick = t; budget = 0; } if (budget++ > [40, 80, 130][Q] || Q === 0 && EXTRA.test(id) || Q === 1 && budget > 40 && EXTRA.test(id)) return;
  try {
    let m;
    if (vars) {
      m = new MolangVariableMap();
      for (const k in vars) { const v = vars[k]; if (v === undefined) continue; if (k === 'color') m.setColorRGB('variable.color', { red: v[0], green: v[1], blue: v[2] }); else m.setFloat('variable.' + k, v); }
    }
    dim.spawnParticle(id.includes(':') ? id : 'gs:' + id, pos, m);
  } catch { /* chunk not loaded */ }
}
export const bright = a => RGB[a][0];
/** The readable colour of an Authority: the two dark ones glow violet. */
export const tone = a => a === 'void' ? [.55, .3, 1] : a === 'darkness' ? [.55, .3, .95] : bright(a);
export const blast = (dim, a, pos, radius, life = .42) => part(dim, a + '_blast', pos, { radius, life });
export const spark = (dim, a, pos, n = 10, radius = 1) => part(dim, a + '_spark', pos, { n, radius });
export const smoke = (dim, a, pos, n = 3, radius = 1) => part(dim, a + '_smoke', pos, { n, radius });
export const rays = (dim, a, pos, radius) => part(dim, a + '_rays', pos, { radius });
export const halo = (dim, a, pos, radius) => radius > 4.5 ? part(dim, 'bighalo', pos, { radius, color: tone(a) }) : part(dim, a + '_halo', pos, { radius });
export const vortex = (dim, a, pos, radius, life) => radius > 3.6 ? part(dim, 'bigvortex', pos, { radius, life, color: tone(a) }) : part(dim, a + '_vortex', pos, { radius, life });
export const mote = (dim, a, pos, n = 6, radius = 1) => part(dim, a + '_mote', pos, { n, radius });
/** The signature debris of an Authority, wrapped in an animated blast and a spray of sparks. */
export function burst(dim, a, pos, n = 1, s = 0) {
  const j = () => s ? V(pos.x + rnd(-s, s), pos.y + rnd(-s / 2, s / 2), pos.z + rnd(-s, s)) : pos; for (let i = 0; i < Math.min(n, 4); i++) part(dim, a + '_burst', j());
  if (n < 2) { blast(dim, a, pos, .85, .3); spark(dim, a, pos, 5, .8); } else { blast(dim, a, pos, 1 + n * .32 + s * .5); spark(dim, a, pos, 6 + n * 3, 1 + s * .5 + n * .12); if (s > 1) for (let i = 0; i < Math.min(4, n - 1); i++) later(1 + i * 2, () => blast(dim, a, j(), 1 + s * .3)); }
}
export const trail = (dim, a, pos) => part(dim, a + '_trail', pos);
export const aura = (dim, a, pos) => { part(dim, a + '_aura', pos); mote(dim, a, up(pos, -.8), 4, .8); };
/** A shockwave along the ground. Large ones use a finer ring, raise dust and are followed by a second front. */
export function wave(dim, a, pos, radius) {
  if (radius < 5) return part(dim, a + '_wave', pos, { radius }); const color = tone(a); part(dim, 'bigwave', pos, { radius, color }); part(dim, 'bigwavecore', pos, { radius, color }); part(dim, a + '_wave', pos, { radius: Math.min(4.4, radius * .45) });
  part(dim, 'dust', pos, { radius: Math.min(7, radius * .6), color: [.75, .7, .66] }); if (radius >= 11) { later(3, () => part(dim, 'bigwave', up(pos, .3), { radius: radius * .7, color })); part(dim, 'dustpuff', up(pos, .4), { n: 12, radius: Math.min(4, radius * .16), color: [.7, .66, .62] }); }
}
export const sigil = (dim, a, pos, radius, life) => { part(dim, a + '_sigil', pos, { radius, life }); if (radius >= 2.6) vortex(dim, a, pos, radius * (radius > 8 ? .8 : .5), life); };
export const flash = (dim, pos, radius, color) => { part(dim, 'flash', pos, { radius, color }); part(dim, 'lens', pos, { radius: Math.min(9, radius * .9) }); };
export const ringb = (dim, pos, radius, color) => part(dim, 'ringburst', pos, { radius, color });
export const dots = (dim, pos, color) => part(dim, 'dot', pos, { color });
export const tele = (dim, pos, radius, life) => { part(dim, 'telegraph', pos, { radius, life }); part(dim, 'telegraph_fill', pos, { radius, life }); };
/** A solid ray of light between two points: a wide coloured body and a white core. kind 'jag' makes it lightning. */
export function ray(dim, color, from, to, width = .2, life = .22, kind = 'beam') {
  const d = sub(to, from), l = len(d); if (l < .05) return; const n = Math.min(10, Math.max(1, Math.round(l / (kind === 'jag' ? 3.2 : 7)))), u = mul(d, 1 / l), v = { dx: u.x, dy: u.y, dz: u.z, len: l / n / 2 * 1.02, life, radius: width, color };
  for (let i = 0; i < n; i++) { const c = add(from, d, (i + .5) / n); part(dim, kind, c, v); if (kind === 'beam') part(dim, 'beamcore', c, v); }
}
export function line(dim, a, from, to, step = .7) {
  if (a === 'thunder') { ray(dim, [.62, .88, 1], from, to, 1.1, .2, 'jag'); ray(dim, [1, 1, 1], from, to, .6, .14, 'jag'); part(dim, 'thunder_blast', to, { radius: .8, life: .22 }); return; }
  ray(dim, a === 'void' ? [.6, .35, 1] : bright(a), from, to, .17, .26); const n = Math.min(9, Math.ceil(dist(from, to) / Math.max(1.3, step * 2))); for (let i = 0; i <= n; i++) trail(dim, a, mix(from, to, i / n));
}
export function dotline(dim, color, from, to, step = .6) { ray(dim, color, from, to, .11, .24); const n = Math.min(6, Math.ceil(dist(from, to) / (step * 3))); for (let i = 0; i <= n; i++) dots(dim, mix(from, to, i / n), color); }
/** Lightning from the sky: two forks, a flash and a scorched spray at the foot. */
export const bolt = (dim, pos) => { part(dim, 'bolt', pos); part(dim, 'flash', up(pos, .6), { radius: 4, color: [.7, .9, 1] }); blast(dim, 'thunder', up(pos, .5), 1.5, .3); spark(dim, 'thunder', up(pos, .3), 9, 1.4); };
export function circle(dim, id, c, r, n, h = 0, vars) { for (let i = 0; i < n; i++) part(dim, id, polar(c, i / n * TAU, r, h), vars); }
export function snd(dim, id, pos, volume = 1, pitch = 1) { try { dim.playSound(id.includes('.') ? id : 'gs.' + id, pos, { volume, pitch }); } catch { } }
export function psnd(p, id, volume = 1, pitch = 1) { try { p.playSound(id.includes('.') ? id : 'gs.' + id, { volume, pitch }); } catch { } }

// --- effect entities ---------------------------------------------------------------------------
const live = new Map();
/** Spawns a 3D effect model (spear, meteor, clock...). It always removes itself. */
export function fx(dim, kind, pos, o = {}) {
  if (live.size > 70) { for (const l of live.values()) if (!l.keep) { drop(l.e); break; } }
  try {
    const e = dim.spawnEntity('gs:fx', pos, { initialRotation: o.yaw ?? 0 }), c = o.color ?? (o.auth ? RGB[o.auth][0] : [1, 1, 1]);
    e.setProperty('gs:kind', FX_KIND[kind] ?? 0); e.setProperty('gs:grow', o.grow ?? 8); e.setProperty('gs:size', o.size ?? 1);
    e.setProperty('gs:r', c[0]); e.setProperty('gs:g', c[1]); e.setProperty('gs:b', c[2]);
    if (o.yaw !== undefined || o.pitch !== undefined) e.setRotation({ x: o.pitch ?? 0, y: o.yaw ?? 0 });
    live.set(e.id, { e, die: now() + (o.life ?? 60), keep: o.keep }); return e;
  } catch (er) { log('fx', er); }
}
export function actor(dim, kind, pos, o = {}) {
  const e = dim.spawnEntity('gs:actor', pos, { initialRotation: o.yaw ?? 0 });
  e.setProperty('gs:kind', ACTOR_KIND[kind] ?? 0); e.setProperty('gs:size', o.size ?? 1); e.setProperty('gs:shadow', !!o.shadow); e.setProperty('gs:pose', o.pose ?? 0);
  if (o.ghost) { const c = o.ghost === 'void' ? [.62, .36, 1] : RGB[o.ghost][0]; e.setProperty('gs:ghost', true); e.setProperty('gs:r', c[0]); e.setProperty('gs:g', c[1]); e.setProperty('gs:b', c[2]); }
  if (o.yaw !== undefined) e.setRotation({ x: 0, y: o.yaw });
  live.set(e.id, { e, die: now() + (o.life ?? 2400), keep: o.keep }); return e;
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
const SOFT = /air$|light_block|short_grass|tall_grass|fern|flower|tulip|daisy|bluet|allium|orchid|poppy|dandelion|cornflower|torch|carpet|vine|web|snow_layer|sapling|sign|banner|button|lever|rail|pressure_plate/;
export const airy = (dim, pos) => { try { const b = dim.getBlock(pos); return b ? b.isAir || SOFT.test(b.typeId) : false; } catch { return false; } };
export const Cause = EntityDamageCause;
