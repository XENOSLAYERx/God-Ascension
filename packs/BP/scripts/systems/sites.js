// Places of the old world: guaranteed placement for the story, altars, tablets, discovery and waypoints.
import { world, system, BlockVolume, LocationWaypoint, StructureAnimationMode } from '@minecraft/server';
import { ActionFormData } from '@minecraft/server-ui';
import { V, add, up, sub, dist, dist2, polar, TAU, rnd, irnd, pick, wait, later, go, now, safe, log, clamp, part, burst, wave, sigil, circle, snd, psnd, flash, REALM, ov, topAt, groundAt, anim, drop, fx, bright } from '../core/util.js';
import { data, run, touch, wget, wset } from '../core/store.js';
import { toast, say, g, remark, wrapText } from '../core/text.js';
import { show, play, inScene } from './cinematic.js';
import { addXp, essence, give, need } from './progress.js';
import { heal, energy, foes } from './combat.js';
import { TABLETS } from '../data/quests.js';
export const NAMES = ['Ancient Altar', 'Hidden Shrine', 'Fallen Village', 'Ruined City', 'Forgotten Temple', 'Celestial Gateway', 'Fortress of the God', 'Divine Dungeon', 'Realm Altar'];
const SZ = [[17, 17, 8, 3, 8, 0, 12], [11, 11, 5, 1, 6, 0, 9], [45, 45, 22, 2, 22, 0, 14], [63, 63, 31, 2, 31, 0, 26], [47, 57, 23, 5, 49, 0, 30], [31, 15, 15, 2, 7, 0, 28], [57, 57, 28, 2, 42, 0, 30], [49, 49, 24, 2, 24, 13, 21]];
const FILES = ['ancient_altar', 'hidden_shrine', 'fallen_village', 'ruined_city', 'forgotten_temple', 'celestial_gateway', 'god_fortress', 'divine_dungeon'];
const SOFT = /leaves|_log$|_wood$|vine|bamboo|cactus|mushroom|snow_layer|short_grass|tall_grass|fern|flower|poppy|dandelion|sapling|bush|azalea|reeds|sugar_cane|carpet|lily|petals|tulip|litter|air$/, BUILT = /planks|bricks|door|bed$|wool|glass|furnace|crafting|chest|fence|slab|stairs|concrete|path|farmland|terracotta_|torch|lantern/;
/** Real ground height below trees and plants, plus what it is made of. */
function surface(dim, x, z) { if (!dim.isChunkLoaded({ x, y: 64, z })) return; let b = dim.getTopmostBlock({ x: Math.floor(x), z: Math.floor(z) }); for (let i = 0; b && i < 34 && SOFT.test(b.typeId); i++) b = b.below(); return b ? { y: b.location.y, id: b.typeId, wet: b.isLiquid || /ice$/.test(b.typeId) } : undefined; }
let areaN = 0;
/** Keeps a region loaded while f runs. Every call has its own name, so a late clean-up can never take away someone else's area, and no wait is endless. */
async function area(dim, id, from, to, f) { const m = world.tickingAreaManager, n = `${id}_${++areaN}`; try { const q = m.createTickingArea(n, { dimension: dim, from, to }); q.catch(() => { }); await Promise.race([q, wait(200)]); } catch (e) { log('area', e); } try { return await f(); } finally { later(60, () => { try { m.removeTickingArea(n); } catch { } }); } }
export { area as withArea };
let placing = 0;
/** Finds level, natural, dry ground 45 to 100 blocks from the player and builds the site there. */
export async function place(p, i, o = {}) {
  const dim = ov(), [w, l, ax, ay, az, deep, h] = SZ[i], c = { ...p.location }; let best = null; if (placing) return null; placing = 1;
  try {
    const R = Math.max(w, l) / 2; for (let k = 0; k < 22; k++) { const r = 34 + R + (k % 4) * 9, a = (o.dir ?? rnd(TAU)) + (o.dir !== undefined ? rnd(-.9, .9) * (k / 8) : 0), q = polar(c, a, r); let lo = 999, hi = -999, bad = 0, n = 0; for (const [sx, sz] of [[0, 0], [-.45, -.45], [.45, -.45], [-.45, .45], [.45, .45], [0, .45], [0, -.45], [.45, 0], [-.45, 0]]) { const s = safe(() => surface(dim, q.x + sx * w, q.z + sz * l)); if (!s) { bad += 14; continue; } n++; lo = Math.min(lo, s.y); hi = Math.max(hi, s.y); if (s.wet) bad += 9; if (BUILT.test(s.id)) bad += 40; } if (!n) continue; const near = wget('sites', []).some(s => Math.hypot(s[1] - q.x, s[3] - q.z) < R + 34) ? 60 : 0, sc = (hi - lo) * 1.4 + bad + near; if (!best || sc < best.sc) best = { sc, q, lo, hi, bad }; if (sc < 5) break; if (k % 6 === 5) await wait(1); }
    if (!best) return null; const gy = clamp(Math.round(best.lo + (best.hi - best.lo) * .35), 50, 200), O = V(Math.floor(best.q.x - w / 2), gy - deep, Math.floor(best.q.z - l / 2)), id = 'gs_site' + (now() % 1000);
    const out = await area(dim, id, V(O.x - 2, 0, O.z - 2), V(O.x + w + 2, 0, O.z + l + 2), async () => {
      for (let k = 0; k < 40 && !(dim.isChunkLoaded(O) && dim.isChunkLoaded(add(O, V(w, 0, l)))); k++) await wait(4); if (!dim.isChunkLoaded(O)) return null;
      const layer = (y, block, filter) => { try { dim.fillBlocks(new BlockVolume(V(O.x, y, O.z), V(O.x + w - 1, y, O.z + l - 1)), block, { blockFilter: filter, ignoreChunkBoundErrors: true }); } catch (e) { log('fill', e); } };
      if ([2, 3, 6].includes(i)) for (let y = gy + 1; y < gy + h; y++) { layer(y, 'minecraft:air'); if (y % 8 === 0) await wait(1); }
      if (o.reveal) { const t = { ...O }; go(async () => { for (let k = 0; k < 16; k++) { snd(dim, 'hit_earth', add(t, V(w / 2, 4, l / 2)), 1, .6); await wait(8); } }); }
      world.structureManager.place('gs/' + FILES[i], dim, O, o.reveal ? { animationMode: StructureAnimationMode.Layers, animationSeconds: 5 } : {});
      for (let y = O.y - 1; y > O.y - 7 && !deep; y--) layer(y, y > O.y - 3 ? 'minecraft:stone_bricks' : 'minecraft:dirt', { includeTypes: ['minecraft:air', 'minecraft:water', 'minecraft:flowing_water', 'minecraft:short_grass'] }); return O;
    }); if (!out) return null;
    const a = V(O.x + ax + .5, O.y + ay, O.z + az + .5), s = wget('sites', []); s.push([i, a.x, a.y, a.z]); while (s.length > 80) s.shift(); wset('sites', s); return { i, o: O, a, w, l };
  } catch (e) { log('place', e); return null; } finally { placing = 0; }
}
/** The site for a story step: one already used in this save if it is close enough, otherwise a new one. */
export async function storySite(p, i, o) { const d = data(p), P = d.story.places ??= {}; const old = P[i] ? { a: V(...P[i]) } : null; if (old && dist2(old.a, p.location) < 700) return old.a; const sh = wget('sites', []).find(s => s[0] === i && Math.hypot(s[1] - p.location.x, s[3] - p.location.z) < 320); const a = sh ? V(sh[1], sh[2], sh[3]) : (await place(p, i, o))?.a; if (!a) return null; P[i] = [a.x, a.y, a.z]; touch(p); return a; }
// Waypoints ---------------------------------------------------------------------------------------
const TEXB = { textureBoundsList: [{ lowerBound: 0, texture: 'minecraft:small_star' }] };
export function mark(p, pos, rgb = [.45, .9, 1], dimId = 'minecraft:overworld') { unmark(p); const r = run(p); r.wpPos = { ...pos, d: dimId }; try { const w = new LocationWaypoint({ ...pos, dimension: world.getDimension(dimId) }, TEXB, { red: rgb[0], green: rgb[1], blue: rgb[2] }); p.locatorBar.addWaypoint(w); r.wp = w; } catch (e) { log('waypoint', e); } }
export function unmark(p) { const r = run(p); if (r.wp) try { p.locatorBar.removeWaypoint(r.wp); } catch { } r.wp = null; r.wpPos = null; }
/** A pillar of light over the current objective, drawn only for nearby players. */
export function beacon(p, t) { const w = run(p).wpPos; if (!w || p.dimension.id !== w.d || t % 10) return; const D = dist2(w, p.location); if (D < 90) { const a = data(p).auth ?? 'soul'; for (let i = 0; i < 4; i++) part(p.dimension, a + '_trail', V(w.x + rnd(-.2, .2), w.y + 1 + (t / 10 + i * 5) % 20, w.z + rnd(-.2, .2))); if (D < 24 && t % 40 === 0) sigil(p.dimension, a, V(w.x, w.y + 1.05, w.z), 1.4, 2); } }
export function direction(p) { const w = run(p).wpPos; if (!w) return ''; if (p.dimension.id !== w.d) return '§7(in the Overworld)'; const d = sub(w, p.location), a = ((Math.atan2(-d.x, d.z) * 180 / Math.PI - p.getRotation().y) % 360 + 540) % 360 - 180; return `§e${Math.abs(a) < 30 ? 'ahead' : Math.abs(a) > 150 ? 'behind you' : a > 0 ? 'to your right' : 'to your left'}§7, §f${Math.round(Math.hypot(d.x, d.z))}§7 blocks`; }
// Interaction --------------------------------------------------------------------------------------
export const touchHooks = []; // (p, block, site) => true when handled
const key = l => `${Math.round(l.x / 24)}_${Math.round(l.z / 24)}`;
/** gs:touch on every divine block. Debounced, because a held finger repeats on phones. */
export function onTouch(ev) { const p = ev.player, b = ev.block; if (!p || inScene(p)) return; const r = run(p); if ((r.last.touch ?? -99) + 12 > now()) return; r.last.touch = now(); const id = b.typeId, loc = { ...b.location }; system.run(() => go(async () => { for (const h of touchHooks) if (await h(p, id, loc, id === 'gs:divine_altar' ? safe(() => dimBlock(p, loc)?.permutation.getState('gs:site')) ?? 0 : -1)) return; })); }
const dimBlock = (p, l) => p.dimension.getBlock(l);
touchHooks.push(async (p, id, loc) => { if (id !== 'gs:lore_tablet') return false; const d = data(p), k = key(loc) + Math.abs(loc.x * 7 + loc.z * 13) % 10, inTemple = d.story.ch === 3 && d.story.step === 2 && d.story.places?.[4] && dist2(V(...d.story.places[4]), loc) < 60; let i = d.seen['t' + k]; if (i === undefined) { i = inTemple && d.lore.length < 40 ? [0, 1].find(x => !d.lore.includes(x)) : undefined; if (i === undefined) i = TABLETS.findIndex((_, x) => x > 1 && !d.lore.includes(x)); if (i < 0) i = irnd(2, TABLETS.length - 1); d.seen['t' + k] = i; } const fresh = !d.lore.includes(i); if (fresh) { d.lore.push(i); touch(p); } psnd(p, 'sys_hidden', .5, 1.2); await show(p, new ActionFormData().title(`${g('book')} ${TABLETS[i][0]}`).body(`§7§o${TABLETS[i][1]}`).button('Close')); if (fresh) { addXp(p, need(d.level) * .12); essence(p, 1); } loreHooks.forEach(f => f(p, fresh, inTemple)); return true; });
export const loreHooks = [];
// Free exploration: each kind of site gives something different the first time -----------------
export const siteHooks = [];
async function explore(p, i, loc) {
  const d = data(p), k = i + ':' + key(loc), first = !d.sites[k], dim = p.dimension, a = d.auth ?? 'soul', top = up(add(loc, V(.5, 0, .5)), 1); if (i === 8) return false;
  if (first) { const ks = Object.keys(d.sites); if (ks.length > 70) delete d.sites[ks[0]]; d.sites[k] = 1; touch(p); toast(p, 'hidden', NAMES[i], '§7A place of the old world'); addXp(p, need(d.level) * .25); siteHooks.forEach(f => f(p, i)); }
  const cd = (d.seen['s' + k] ?? -1e9) > now0() - 6000; if (cd) { p.sendMessage('§7The stone is still warm from your hand. Come back later.'); psnd(p, 'sys_deny', .4); return true; } d.seen['s' + k] = now0(); const S = Object.keys(d.seen).filter(x => /^[st]\d/.test(x)); if (S.length > 160) delete d.seen[S[0]]; touch(p); sigil(dim, a, top, 3, 3); wave(dim, a, top, 10); snd(dim, 'sys_open', loc, .8, .8);
  if (i === 0) { energy(p, 999); essence(p, 3); say(p, 'Residual authority. I have put it in your pocket.'); }
  else if (i === 1) { heal(p, 99); ['regeneration', 'resistance'].forEach(e => safe(() => p.addEffect(e, 2400, { showParticles: false }))); say(p, 'Somebody used to pray here daily. It remembers how to look after people.'); }
  else if (i === 2) { say(p, d.rank >= 3 ? 'There may be someone left. Open Followers and work a miracle here.' : 'Nobody is left. Or nobody who will answer to a mortal.'); essence(p, 2); }
  else if (i === 3) { essence(p, 5); if (first) give(p, 'celestial_ingot', 3); say(p, 'Sixteen thousand people. One word on every wall: "Listen."'); }
  else if (i === 4) { heal(p, 99); energy(p, 999); essence(p, 4); say(p, 'The door is open. It seems happier.'); }
  else if (i === 5) { d.gates ??= []; if (!d.gates.some(q => Math.hypot(q[0] - loc.x, q[2] - loc.z) < 40)) { d.gates.push([loc.x, loc.y, loc.z]); if (d.gates.length > 8) d.gates.shift(); touch(p); } await gateMenu(p, loc); }
  else if (i === 6 || i === 7) { say(p, 'Something in here disagrees with you.', true); await ambush(p, top, i === 7 ? 6 : 5, first); }
  return true;
}
const now0 = () => world.getAbsoluteTime();
export async function ambush(p, c, n, first) { const dim = p.dimension, L = []; for (let i = 0; i < n; i++) { const q = groundAt(dim, up(polar(c, i / n * TAU, 6), 1), 8); part(dim, 'silence', up(q, 1)); snd(dim, 'cine_drone', q, .4, 1.4); await wait(8); safe(() => { const e = dim.spawnEntity(i % 3 === 2 ? 'gs:hollow_knight' : i % 3 ? 'gs:shade' : 'gs:hollow', q); L.push(e); }); } for (let i = 0; i < 180; i++) { await wait(20); if (!p.isValid) return; if (!L.some(e => safe(() => e.isValid))) break; if (i === 179) return; } essence(p, 8); addXp(p, need(data(p).level) * .5); if (first) give(p, 'god_core', 1); toast(p, 'rare', 'The hall is quiet', '§7It remembers you now'); }
/** Travel between gateways the player has touched. */
export async function gateMenu(p, loc) { const d = data(p), L = (d.gates ?? []).filter(q => !loc || Math.hypot(q[0] - loc.x, q[2] - loc.z) > 40); if (!L.length) { p.sendMessage('§7The gateway wakes and learns your name. Wake another, and you may walk between them.'); return; } const f = new ActionFormData().title(`${g('map')} Celestial Gateway`).body('§7Where to?'); L.forEach((q, i) => f.button(`Gateway ${i + 1}\n§8${Math.round(q[0])}, ${Math.round(q[2])}`, 'textures/gs/ui/travel')); const r = await show(p, f); if (r.canceled || r.selection === undefined) return; await travel(p, V(L[r.selection][0] + .5, L[r.selection][1], L[r.selection][2] - 3.5), ov()); }
export async function travel(p, to, dim, yaw = 0) { const a = data(p).auth ?? 'space'; burst(p.dimension, a, up(p.location, 1), 3, .6); psnd(p, 'cine_whoosh', .8); data(p).set.body && anim(p, 'p.teleport_out'); safe(() => p.camera.fade({ fadeColor: { red: 1, green: 1, blue: 1 }, fadeTime: { fadeInTime: .35, holdTime: .7, fadeOutTime: .6 } })); await wait(9); if (!p.isValid) return false; run(p).nofall = now() + 200; safe(() => p.addEffect('slow_falling', 60, { showParticles: false })); try { p.teleport(to, { dimension: dim, rotation: { x: 0, y: yaw } }); } catch (e) { log('travel', e); return false; } later(4, () => { if (p.isValid) { burst(p.dimension, a, up(p.location, 1), 3, .6); wave(p.dimension, a, p.location, 8); data(p).set.body && anim(p, 'p.teleport_in'); } }); return true; }
export const exploreHook = async (p, id, loc, i) => id === 'gs:divine_altar' ? explore(p, i, loc) : false;
