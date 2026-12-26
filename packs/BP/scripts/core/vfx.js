// The heavy effects: layered impacts, slashes, pillars, rubble, light, scarred ground and giant avatars.
import { world, BlockPermutation } from '@minecraft/server';
import { V, add, sub, mul, norm, flat, up, right, polar, rnd, irnd, pick, clamp, TAU, now, wait, later, go, safe, part, blast, spark, smoke, rays, halo, mote, wave, flash, burst, trail, ray, bright, tone, vortex, fx, actor, drop, move, resize, fade, anim, groundAt, yawOf, Q, snd } from './util.js';
import { wget, wset } from './store.js';
export let REACT = true; export const setReact = v => { REACT = v; };
// Real light ---------------------------------------------------------------------------------------------
const lit = new Map(), keyOf = (d, q) => `${d.id}|${q.x}|${q.y}|${q.z}`, fl = q => V(Math.floor(q.x), Math.floor(q.y), Math.floor(q.z));
let saveL = 0; const saveLights = () => { const t = now(); if (t === saveL) return; saveL = t; wset('lights', [...lit.keys()]); };
/** Lights up the surroundings for a moment, as an explosion should. Uses an invisible light block, and always takes it back. */
export function light(dim, pos, ticks = 7, level = 15) {
  if (Q === 0 || lit.size >= (Q === 2 ? 9 : 4)) return; const q = fl(pos); for (let i = 0; i < 3; i++, q.y++) { const b = safe(() => dim.getBlock(q)); if (!b?.isAir) continue; const k = keyOf(dim, q); if (lit.has(k)) return; if (safe(() => { b.setType('minecraft:light_block_' + level); return true; })) { lit.set(k, 1); saveLights(); later(ticks, () => { unlight(k); lit.delete(k); saveLights(); }); } return; }
}
function unlight(k) { const [d, x, y, z] = k.split('|'); safe(() => { const b = world.getDimension(d).getBlock(V(+x, +y, +z)); if (b?.typeId.startsWith('minecraft:light_block')) b.setType('minecraft:air'); }); }
// Scarred ground: the surface turns into the caster's element, then heals from the rim inwards -----------------
const NAT = /^minecraft:(grass_block|dirt|coarse_dirt|rooted_dirt|podzol|mycelium|stone|granite|diorite|andesite|deepslate|cobblestone|mossy_cobblestone|sand|red_sand|gravel|sandstone|red_sandstone|snow|netherrack|soul_sand|soul_soil|end_stone|terracotta|\w+_terracotta|moss_block|clay|mud|basalt|blackstone|tuff|calcite|stone_bricks|crimson_nylium|warped_nylium|packed_ice|ice)$/;
const SCAR = { thunder: [['blackstone', 'blue_ice', 'tuff'], 'sea_lantern'], fire: [['blackstone', 'magma', 'basalt', 'netherrack'], 'magma'], water: [['packed_ice', 'prismarine', 'blue_ice'], 'sea_lantern'], nature: [['moss_block', 'rooted_dirt', 'moss_block'], 'verdant_froglight'], light: [['smooth_quartz', 'quartz_block', 'calcite'], 'ochre_froglight'], darkness: [['blackstone', 'sculk', 'black_concrete'], 'crying_obsidian'], war: [['blackstone', 'red_nether_brick', 'netherrack'], 'magma'], earth: [['cobblestone', 'coarse_dirt', 'dripstone_block', 'gravel'], 'shroomlight'], death: [['soul_soil', 'sculk', 'mossy_cobblestone'], 'verdant_froglight'], soul: [['soul_soil', 'light_blue_terracotta', 'tuff'], 'sea_lantern'], space: [['obsidian', 'purple_concrete', 'black_concrete'], 'pearlescent_froglight'], creation: [['smooth_quartz', 'calcite', 'chiseled_quartz_block'], 'glowstone'], destruction: [['blackstone', 'magma', 'deepslate', 'crimson_hyphae'], 'magma'], fate: [['pink_terracotta', 'amethyst_block', 'calcite'], 'pearlescent_froglight'], time: [['cut_sandstone', 'smooth_sandstone', 'warped_planks'], 'glowstone'], void: [['black_concrete', 'obsidian', 'coal_block'], 'crying_obsidian'] };
const scars = new Map(); let scarT = 0, scarQ = false;
const saveScars = () => { if (now() - scarT < 10) { if (!scarQ) { scarQ = true; later(11, () => { scarQ = false; scarT = 0; saveScars(); }); } return; } scarT = now(); wset('scars', [...scars.entries()].slice(0, 420).map(([k, s]) => [k, s.id, s.st, s.as])); };
const perm = (id, st) => { try { return BlockPermutation.resolve(id.includes(':') ? id : 'minecraft:' + id, st); } catch { } };
export function scar(dim, a, pos, r, secs = 9) {
  if (!REACT || Q === 0 || scars.size > 340) return; const [P, L] = SCAR[a], o = fl(pos), R = Math.min(9, Math.ceil(r)), list = [], arms = irnd(5, 8), off = rnd(TAU);
  for (let x = -R; x <= R; x++) for (let z = -R; z <= R; z++) {
    const d = Math.hypot(x, z) / r; if (d > 1) continue; const ang = Math.atan2(z, x) + off, vein = Math.abs(((ang / TAU * arms + d * .35) % 1 + 1) % 1 - .5) < .07 + .09 * (1 - d); if (!vein && Math.random() < d * 1.25) continue;
    list.push([x, z, d, vein && Math.random() < .5]);
  }
  list.sort((p, q) => p[2] - q[2]); go(async () => {
    const mine = []; let n = 0; for (const [x, z, d, glow] of list.slice(0, 130)) {
      if (n++ % 26 === 25) await wait(1); let b = safe(() => dim.getBlock(V(o.x + x, o.y + 2, o.z + z))); for (let i = 0; b && b.isAir && i < 6; i++) b = safe(() => b.below()); if (!b || !NAT.test(b.typeId) || !safe(() => b.above()?.isAir)) continue;
      const k = keyOf(dim, b.location); if (scars.has(k)) continue; const id = glow ? L : pick(P), to = perm(id); if (!to) continue; const was = b.permutation; if (!safe(() => { b.setPermutation(to); return true; })) continue; scars.set(k, { id: was.type.id, st: was.getAllStates(), as: b.typeId, was }); mine.push([k, d]);
    }
    saveScars(); if (!mine.length) return; await wait(secs * 20); mine.sort((p, q) => q[1] - p[1]); for (let i = 0; i < mine.length; i++) { mend(mine[i][0]); if (i % 7 === 6) await wait(2); } scarT = 0; saveScars();
  });
}
function mend(k) { const s = scars.get(k); if (!s) return; scars.delete(k); const [d, x, y, z] = k.split('|'); safe(() => { const b = world.getDimension(d).getBlock(V(+x, +y, +z)); if (!b) { s.old = true; scars.set(k, s); return; } // unloaded: healTick finishes the job when somebody comes back
    if (b.typeId === s.as) b.setPermutation(s.was ?? perm(s.id, s.st)); }); }
/** After a crash or a restart: put out every light and heal every scar that was still open. Waits for unloaded ground. */
export function healWorld() { for (const k of wget('lights', [])) if (!lit.has(k)) lit.set(k, 'old'); for (const [k, id, st, as] of wget('scars', [])) if (!scars.has(k)) scars.set(k, { id, st, as, old: true }); }
const ready = k => { const [d, x, y, z] = k.split('|'); return safe(() => world.getDimension(d).isChunkLoaded(V(+x, +y, +z))); };
export function healTick() { let n = 0, m = 0; for (const [k, s] of lit) if (s === 'old' && ready(k)) { unlight(k); lit.delete(k); m++; } if (m) { saveL = 0; saveLights(); } for (const [k, s] of scars) if (s.old && n < 60 && ready(k)) { n++; mend(k); } if (n) { scarT = 0; saveScars(); } }
export const scarCount = () => scars.size;
// Shapes -------------------------------------------------------------------------------------------------------
const vec = d => { const u = norm(d); return { dx: u.x, dy: u.y, dz: u.z }; };
/** A crescent of energy. Flat in front of the caster by default; v: standing upright; free: always facing the viewer. */
export function cut(dim, a, pos, dir, radius = 2.6, o = {}) { const L = o.life ?? .3; glow(dim, a, pos, radius * .6, L); if (o.free) part(dim, a + '_cut', pos, { radius, life: L, roll: o.roll ?? rnd(360) }); else part(dim, a + (o.v ? '_slashv' : '_slash'), pos, { ...vec(dir), radius, life: L, roll: o.roll ?? 0 }); }
/** A pillar of energy that stands on pos. */
export function pillar(dim, a, pos, radius = 1.4, height = 14, life = .8) { const h = Math.max(radius * 1.5, 2), n = Math.min(9, Math.ceil(height / (h * 2))); for (let i = 0; i < n; i++) part(dim, a + '_column', up(pos, h * (2 * i + 1) * .985), { radius, h, life }); part(dim, a + '_flame', up(pos, h * (2 * n - .55)), { radius: radius * 1.12, h: h * 1.7, life: life * 1.05 }); part(dim, 'glowball', up(pos, 1), { radius: radius * 3, life, color: tone(a) }); }
export const swirl = (dim, a, pos, radius, life) => radius > 3 ? part(dim, 'bigswirl', pos, { radius, life, color: tone(a) }) : part(dim, a + '_swirl', pos, { radius, life });
export const crack = (dim, a, pos, radius, life = 3) => part(dim, a + '_crack', pos, { radius, life });
export const glow = (dim, a, pos, radius, life) => part(dim, 'glowball', pos, { radius, life, color: tone(a) });
export const beam = (dim, a, from, to, width = .5, life = .2) => { ray(dim, tone(a), from, to, width, life); if (a === 'thunder') ray(dim, [.8, .95, 1], from, to, width * 2.6, life, 'jag'); };
const CHUNK = { earth: 'boulder', fire: 'meteor', destruction: 'boulder', war: 'boulder', creation: 'crystal', light: 'star', time: 'clock', space: 'star', water: 'crystal', thunder: 'crystal', nature: 'crystal' };
/** Pieces of the world thrown into the air; they arc, tumble and break when they land. */
export function chunks(dim, a, pos, n = 5, force = 1) { if (Q < 2) n = Q ? Math.ceil(n / 2) : 0; for (let i = 0; i < n; i++) { const e = fx(dim, CHUNK[a] ?? 'shardrock', up(pos, .4), { size: rnd(.28, .62), grow: 20, life: 40, yaw: rnd(360), ...(['earth', 'destruction', 'war', 'fire'].includes(a) ? {} : { auth: a }) }); if (!e) continue; const q = rnd(TAU), h = rnd(.16, .42) * force; let v = V(Math.sin(q) * h, rnd(.5, .85) * force, Math.cos(q) * h), at = up(pos, .4); go(async () => { for (let t = 0; t < 34; t++) { at = add(at, v); v = V(v.x, v.y - .07, v.z); move(e, at); if (t % 3 === 0) trail(dim, a, at); await wait(1); if (v.y < 0 && at.y <= pos.y) break; } drop(e); blast(dim, a, up(at, .2), .8, .3); spark(dim, a, at, 5, .7); part(dim, 'rubble', at, { n: 3, radius: .4, color: [.6, .55, .5] }); }); } }
/** The full impact. tier 1: a strong hit. 2: a heavy one: rubble, scarred ground. 3: an event. */
export function impact(dim, a, pos, r = 3, tier = 1, o = {}) {
  const g = o.air ? null : groundAt(dim, up(pos, .5), 5), low = g && pos.y - g.y < 3.5, c = tone(a), m = up(pos, .5);
  part(dim, 'flash', m, { radius: r * 1.7, color: c }); part(dim, 'lens', m, { radius: Math.min(11, r * 1.7) }); rays(dim, a, m, r * 1.35); blast(dim, a, m, r * 1.05, .36 + tier * .08); halo(dim, a, m, r * 1.35); spark(dim, a, m, 10 + tier * 7, r * .7); part(dim, a + '_burst', m); smoke(dim, a, m, 2 + tier, r * .5); light(dim, up(pos, 1), 5 + tier * 3);
  if (low) { wave(dim, a, g, r * 1.8); crack(dim, a, g, r * .95, 2 + tier); part(dim, 'rubble', up(g, .2), { n: 5 + tier * 5, radius: Math.min(3, r * .5), color: [.62, .56, .5] }); part(dim, 'dustpuff', up(g, .3), { n: 5 + tier * 3, radius: Math.min(3, r * .5), color: [.72, .67, .62] }); }
  if (tier >= 2) { for (let i = 0; i < 2 + tier; i++) later(2 + i * 2, () => blast(dim, a, up(polar(pos, rnd(TAU), r * rnd(.3, .8)), rnd(.3, r * .5)), r * rnd(.35, .6))); later(4, () => { part(dim, a + '_burst', m); smoke(dim, a, m, 4, r * .6); }); if (low) { pillar(dim, a, g, r * .32, r * 3, .5); chunks(dim, a, g, tier * 3, .7 + tier * .2); if (!o.noscar) scar(dim, a, g, r * .9, 7 + tier * 2); } }
  if (tier >= 3) { if (low) { pillar(dim, a, g, Math.min(4.2, r * .4), 46, 1.1); for (let i = 0; i < 3; i++) later(4 + i * 4, () => wave(dim, a, up(g, i * .4), r * (2.4 + i * .7))); for (let i = 0; i < 6; i++) later(3 + i, () => pillar(dim, a, groundAt(dim, up(polar(g, i / 6 * TAU, r * .85), 3), 8), .55, 9, .6)); } later(3, () => part(dim, 'flash', m, { radius: r * 3, color: [1, 1, 1] })); later(9, () => mote(dim, a, m, 20, r)); }
}
/** Energy drawn in from all around, before a great release. */
export function gather(dim, a, posOf, ticks, r = 5) { go(async () => { for (let t = 0; t < ticks; t += 3) { const p = posOf(); if (!p) return; const k = 1 - t / ticks; for (let i = 0; i < 3; i++) { const q = add(p, V(rnd(-1, 1), rnd(-.4, 1), rnd(-1, 1)), r * (k * .6 + .4)); ray(dim, tone(a), q, add(p, sub(q, p), .35), .09, .16); } glow(dim, a, p, .6 + (1 - k) * r * .45, .25); if (t % 6 === 0) halo(dim, a, p, r * k + .5); await wait(3); } }); }
// The manifestation: a colossal figure of light behind the caster ---------------------------------------------------
const FORM = { thunder: 'vaelkor', fire: 'ignara', water: 'thalmyra', nature: 'sylvaine', light: 'aurelion', darkness: 'nyxara', war: 'karthos', earth: 'dromund', death: 'mourne', soul: 'elyssar', space: 'quorath', creation: 'orivane', destruction: 'zerakh', fate: 'ysmere', time: 'chronael', void: 'nihara' };
/** Rises behind the caster, copies a gesture at its full size, and dissolves. Returns the entity. */
export function avatar(p, a, o = {}) {
  const y = p.getRotation().y, f = flat(p.getViewDirection()), S = o.size ?? 7, at = add(up(p.location, -S * .55), f, -(o.back ?? S * 1.5)), dim = p.dimension; let e; safe(() => { e = actor(dim, 'god_' + FORM[a], at, { size: S, yaw: y, life: (o.life ?? 70) + 24, ghost: a }); }); if (!e) return;
  const top = up(at, S * .55); pillar(dim, a, up(top, -.2), S * .34, S * 3, .9); wave(dim, a, up(top, .1), S * 1.6); snd(dim, 'cine_choir', p.location, .7, .8); go(async () => { for (let i = 1; i <= 10; i++) { move(e, up(at, S * .55 * (1 - (1 - i / 10) ** 2)), y); await wait(1); } if (o.anim) anim(e, o.anim); const L = o.life ?? 70; for (let t = 0; t < L; t += 5) { mote(dim, a, up(top, rnd(S * 1.2)), 5, S * .5); if (t % 10 === 0) glow(dim, a, up(top, S * 1.1), S * .9, .7); await wait(5); } resize(e, 0); burst(dim, a, up(top, S), 4, S * .5); for (let i = 0; i < 4; i++) smoke(dim, a, up(top, i * S * .5), 4, S * .4); await wait(2); drop(e); }); return e;
}
/** An after-image: the caster's shape in light, left behind for a moment. */
export function echo(p, a, ticks = 9, clip) { if (Q === 0) return; const e = actor(p.dimension, 'god_' + FORM[a], p.location, { size: .95, yaw: p.getRotation().y, life: ticks + 10, ghost: a }); if (!e) return; if (clip) anim(e, clip); later(ticks, () => { burst(p.dimension, a, up(e.isValid ? e.location : p.location, 1)); drop(e); }); return e; }
/** Closed ring of beams (lightning for thunder), for cages, halos and boundaries. */
export function loop(dim, a, c, r, h = 0, n = 6, o = {}) { const col = tone(a), j = a === 'thunder'; for (let i = 0; i < n; i++) { const p = polar(c, i / n * TAU + (o.a ?? 0), r, h), q = polar(c, (i + 1) / n * TAU + (o.a ?? 0), r, h); ray(dim, col, p, q, j ? .55 : o.w ?? .09, o.life ?? .3, j ? 'jag' : 'beam'); } }
export function cage(dim, a, c, r, h, t = 0) { loop(dim, a, c, r, .1, 6, { a: t }); loop(dim, a, c, r, h, 6, { a: t }); const col = tone(a); for (let i = 0; i < 6; i++) ray(dim, col, polar(c, i / 6 * TAU + t, r, 0), polar(c, i / 6 * TAU + t, r, h), a === 'thunder' ? .6 : .1, .3, a === 'thunder' ? 'jag' : 'beam'); }
/** What a landed blow looks like. k: 0 light, 1 solid, 2 crushing. */
export function struck(dim, a, m, k) { spark(dim, a, m, 6 + k * 5, 1.1 + k * .5); blast(dim, a, m, .9 + k * .5, .28); if (k) rays(dim, a, m, 1.2 + k * .8); if (k > 1) { halo(dim, a, m, 2.4); part(dim, 'lens', m, { radius: 1.4 + k }); } if (k > 1) { blast(dim, a, m, 2.2, .34); light(dim, m, 4); } }
/** Death by divinity: the body comes apart into the killer's element and its light goes up. */
export function undone(dim, a, pos, big) { const m = up(pos, .9); blast(dim, a, m, big ? 3 : 1.6, .4); smoke(dim, a, m, big ? 6 : 3, big ? 1.4 : .7); part(dim, a + '_burst', m); mote(dim, a, pos, big ? 16 : 7, big ? 1.4 : .6); part(dim, 'shatter', m, { radius: big ? 3 : 1.7, color: tone(a) }); if (big) pillar(dim, a, pos, .9, 16, .7); }
/** A short widening of the view when something enormous is released. */
export function punch(p, amount = 14, secs = .5) { safe(() => p.camera.setFov({ fov: Math.min(110, 70 + amount), easeOptions: { easeTime: .08, easeType: 'OutCubic' } })); later(3, () => p.isValid && safe(() => p.camera.setFov({ fov: 70, easeOptions: { easeTime: secs, easeType: 'OutCubic' } }))); later(4 + secs * 20, () => p.isValid && safe(() => p.camera.setFov())); }
const FOG = { thunder: 'storm', fire: 'ember', destruction: 'ember', war: 'ember', earth: 'dawn', light: 'dawn', creation: 'dawn', void: 'void', darkness: 'void', death: 'silence', soul: 'dream', fate: 'dream', nature: 'dream', space: 'celestial', water: 'celestial', time: 'time' };
/** Colours the whole sky for everyone nearby. */
export function heavens(dim, a, pos, ticks, r = 40) { for (const q of dim.getPlayers({ location: pos, maxDistance: r })) { safe(() => q.fogSettings.remove('gs:heavens')); safe(() => q.fogSettings.push('gs:' + FOG[a], 'gs:heavens')); later(ticks, () => q.isValid && safe(() => q.fogSettings.remove('gs:heavens'))); } }
export { vortex, halo, blast, spark, smoke, mote, rays };
