// The city as a machine: where am I, lifts, manholes, the subway, parked cars, people on the sidewalk and behind the counters.
import { system } from '@minecraft/server';
import { X0, Z0, C, GX, GZ, NAMES, AV, ST, STATIONS, LANDMARKS, PLACES, SHOPS, KINDS } from '../data/city.js';
import { LOOKS, NAMES as BEASTS } from '../data/gen.js';
import { safe, wait, dim, id, players, V, up, dist, dist2, near, spawn, prop, ev, pick, rnd, irnd, spot, WALK, ROAD, SEWER, typeAt, empty, psnd, snd, later, now, block, alive, yawOf, sub, get, go as task } from '../core/util.js';
import { S, run } from '../core/state.js';
import { menu, slider, note, big, fade } from '../core/ui.js';
const OUT = [[0, -1], [0, 1], [-1, 0], [1, 0]], YAW = [180, 0, 90, -90];
/** Moves somebody while the screen is dark. Whoever is carried and whoever follows comes along. */
export const movers = [];
export async function warp(p, x, y, z, yaw) { fade(p); const from = { ...p.location }; await wait(7); if (!p.isValid) return; safe(() => { p.addEffect('slow_falling', 60, { showParticles: false }); p.addEffect('resistance', 60, { amplifier: 250, showParticles: false }); }); const at = V(x + .5, y + .05, z + .5); p.teleport(at, { dimension: dim(), rotation: { x: 0, y: yaw ?? p.getRotation().y } }); for (let i = 0; i < 12 && p.isValid && !safe(() => dim().getBlock(V(x, Math.max(-63, y - 1), z))); i++) { fade(p, .8, .5, 0); await wait(8); } for (const f of movers) safe(() => f(p, from, at)); await wait(4); }
export function street(x, z) { const i = Math.floor((x - X0) / C), j = Math.floor((z - Z0) / C); if (i < 0 || j < 0 || i >= GX || j >= GZ) return ''; const k = i * GZ + j, a = NAMES[AV[k]], b = NAMES[ST[k]]; return a && b ? `${b} & ${a}` : a ?? b ?? ''; }
export const under = l => l.y < -4, inLab = l => l.x > 38 && l.x < 86 && l.z > -2 && l.z < 36 && l.y < -28 && l.y > -42, inMarket = l => l.x > -24 && l.x < 28 && l.z > -608 && l.z < -572 && l.y < -14;
export const where = l => inLab(l) ? 'Your laboratory' : inMarket(l) ? 'The Black Market' : l.y < -15 ? 'Subway' : under(l) ? 'Sewers' : street(l.x, l.z);
// Lifts ------------------------------------------------------------------------------------------------------------------
export function floors(b) { const L = []; for (let y = 1; y < 318; y++) if (typeAt(b.x, y, b.z) === 'sz:lift') { L.push(y); y += 2; } return L; }
async function lift(p, b) {
  let col = id(b) === 'sz:lift' ? b : null; for (let x = -2; x < 3 && !col; x++) for (let z = -2; z < 3 && !col; z++) { const c = safe(() => b.offset({ x, y: 0, z })); if (id(c) === 'sz:lift') col = c; } if (!col) return;
  const L = floors(col), n = L.length, at = L.findIndex(y => Math.abs(y - p.location.y) < 3), f = col.permutation.getState('sz:f') ?? 0, to = i => { const o = OUT[f]; psnd(p, 'door', .5, 1.4); return warp(p, col.x + o[0], L[i], col.z + o[1], YAW[f]); }; if (n < 2) return; const row = (t, i) => i >= 0 && i < n && i !== at ? [t, () => { to(i); }] : null;
  await menu(p, 'Elevator', `Floor ${at + 1} of ${n}`, [row('Up one floor', at + 1), row('Down one floor', at - 1), row('Lobby', 0), row('Top floor', n - 1), ['Choose a floor', async () => { const v = await slider(p, 'Elevator', 'Floor', 1, n, at + 1); if (v) to(v - 1); }]]);
}
// Subway -----------------------------------------------------------------------------------------------------------------
export async function subway(p) { const l = p.location, s = [...STATIONS].sort((a, b) => dist2(V(a[1], 0, a[2]), l) - dist2(V(b[1], 0, b[2]), l))[0]; await menu(p, 'Subway', `You are at §f${s[0]}§r. A ride is free tonight.`, [['Up to the street', () => { warp(p, s[3], 1, s[4]); }], ...STATIONS.map(q => [`${q[0]}\n§8${street(q[3], q[4])}`, () => { task(async () => { psnd(p, 'engine', .8, .7); await warp(p, q[1], -18, q[2]); big(p, ' ', q[0], 34); }); }])]); }
// A parked car becomes one that drives ------------------------------------------------------------------------------------
export function takeCar(p, b) {
  const m = /^sz:car_([a-dtx])([lr])$/.exec(b.typeId); if (!m) return; const q = m[1] === 't' || m[1] === 'x' ? b.below() : b; if (q !== b) return q && takeCar(p, q); const f = q.permutation.getState('sz:f'), c = q.permutation.getState('sz:c'), [ox, oz] = OUT[f], rx = -oz, rz = ox, i = 'abcd'.indexOf(m[1]), s = m[2] === 'l' ? 0 : 1; let sx = 0, sz = 0, n = 0;
  for (let k = 0; k < 4; k++) for (let w = 0; w < 2; w++) for (const h of [0, 1]) for (const e of [1, -1]) { const x = q.x - ox * (k - i) + rx * e * (w - s), z = q.z - oz * (k - i) + rz * e * (w - s), b2 = block(x, q.y + h, z), t = id(b2), o = 'lr'[w]; if ((h ? t === `sz:car_t${o}` || t === `sz:car_x${o}` : t === `sz:car_${'abcd'[k]}${o}`) && b2.permutation.getState('sz:f') === f) { b2.setType('minecraft:air'); if (!h) { sx += x + .5; sz += z + .5; n++; } } }
  if (!n) return; const car = spawn('car', V(sx / n, q.y, sz / n), YAW[f]); if (!car) return; prop(car, 'look', c); later(3, () => { if (!car.isValid || !p.isValid) return; car.setRotation({ x: 0, y: YAW[f] }); car.getComponent('minecraft:rideable').addRider(p); snd('door', car.location, .6); }); return car;
}
// People ---------------------------------------------------------------------------------------------------------------------
const CIT = 21, STREET = ['dog', 'dog', 'cat', 'cat', 'pigeon', 'pigeon', 'pigeon', 'rat'], BELOW = ['rat', 'rat', 'rat', 'croc', 'slime', 'spider', 'zombie', 'bat', 'frog'];
export const animals = { make: null }; // lab.js knows how a creature is put together
export function crowd(p) {
  const l = p.location; if (inLab(l) || inMarket(l)) return; const r = run(p), up_ = l.y > -4 && l.y < 40, hot = r.stars > 2;
  if (up_) { const n = near(l, 64, { type: 'sz:citizen' }).length; for (let i = n; i < (hot ? 5 : 15) && i < n + 3; i++) { const q = spot(l, 22, 52, WALK); if (!q) break; const e = spawn('citizen', q, rnd(-180, 180)); if (!e) break; prop(e, 'look', irnd(0, CIT - 1)); if (Math.random() < .12) prop(e, 'pose', 7); } }
  const L = up_ ? STREET : BELOW; if (near(l, 60, { type: 'sz:animal' }).length < (up_ ? 6 : 5) && Math.random() < .6) { const q = spot(l, 18, 44, up_ ? WALK : SEWER); if (q) animals.make?.(pick(L), q); }
}
/** Somebody behind the counter, as soon as you come near a shop. */
const kept = new Map();
export function keepers(p) { const l = p.location; if (l.y < 0 || l.y > 8) return; for (let i = 0; i < SHOPS.length; i++) { const s = SHOPS[i]; if (Math.abs(s[1] - l.x) > 30 || Math.abs(s[2] - l.z) > 30) continue; const e = kept.get(i); if (e?.isValid) continue; if (near(V(s[3] + .5, 1, s[4] + .5), 3, { type: 'sz:npc' })[0]) { kept.set(i, near(V(s[3] + .5, 1, s[4] + .5), 3, { type: 'sz:npc' })[0]); continue; } if (!empty(s[3], 1, s[4]) || !block(s[3], 1, s[4])) continue; const k = spawn('npc', V(s[3] + .5, 1, s[4] + .5), yawOf(V(s[1] - s[3], 0, s[2] - s[4]))); if (!k) continue; const looks = { DINER: 'chef', PIZZA: 'chef', CAFE: 'gamer', GYM: 'jogger', PHARMA: 'doctor', BANK: 'banker', HOTEL: 'courier', BAR: 'punk', MUSIC: 'busker', BOOKS: 'student', CLOTHES: 'diva', NAILS: 'painter', PAWN: 'cabbie', GUNS: 'builder', LAUNDRY: 'granny', TOYS: 'mime' }; prop(k, 'look', LOOKS.indexOf(looks[KINDS[s[0]]] ?? 'keeper')); k.addTag('sz_keeper'); k.addTag('sz_shop_' + i); k.nameTag = `§e${KINDS[s[0]]}`; kept.set(i, k); }
  for (const [i, e] of kept) if (e.isValid && !players().some(q => dist(q.location, e.location) < 60)) { e.remove(); kept.delete(i); } else if (!e.isValid) kept.delete(i); }
system.runInterval(() => { for (const p of players()) { safe(() => crowd(p)); safe(() => keepers(p)); } }, 40);
// Now and then a citizen stops for a call, and goes on.
system.runInterval(() => { for (const p of players()) for (const e of near(p.location, 40, { type: 'sz:citizen' })) { const v = get(e, 'pose'); if (v === 7 && !e.hasTag('sz_calling') && Math.random() < .3) prop(e, 'pose', 0); else if (v === 0 && Math.random() < .02) prop(e, 'pose', 7); } }, 100);
// Who nobody needs any more goes away: far from everybody, or left behind when somebody travels.
const FAR = { citizen: 78, animal: 78, cop: 90, swat: 90, soldier: 90, heavy: 95, hunter: 95, drone: 80, cruiser: 100, swatvan: 100, tank: 110, car: 100 }, LAW = new Set(['cop', 'swat', 'soldier', 'heavy']);
const keep = e => e.hasTag('sz_cell') || e.hasTag('sz_post') || e.hasTag('sz_carried') || e.hasTag('sz_actor');
export function tidy(l, r) { const P = players(), w = l ? { location: l, maxDistance: r } : {}; for (const t in FAR) for (const e of safe(() => dim().getEntities({ type: 'sz:' + t, ...w }), [])) safe(() => { if (keep(e)) return; const d = Math.min(...P.map(p => dist(p.location, e.location))); if (d > FAR[t] || LAW.has(t) && d > 32 && !P.some(p => run(p).stars)) e.remove(); }); for (const e of safe(() => dim().getEntities({ type: 'sz:creation', tags: ['sz_loose'], ...w }), [])) if (!P.some(p => dist(p.location, e.location) < 110)) e.remove(); }
system.runInterval(() => tidy(), 50); movers.push((p, a, b) => { if (dist(a, b) > 80) later(1, () => tidy(a, 128)); });
/** What a touch on a block does. Other parts of the game add theirs. */
export const TOUCH = { 'sz:lift': lift, 'sz:liftb': lift, 'sz:mapsign': (p, b) => p.location.y < -10 && subway(p), 'sz:machine': (p, b) => p.location.y < -10 ? subway(p) : note(p, '§7Tickets are free tonight. The trains are downstairs.'), 'sz:manhole': (p, b) => { snd('door', p.location, .5, 1.3); return p.location.y > -2 ? warp(p, b.x, -11, b.z) : warp(p, b.x, 1, b.z); } };
export { LANDMARKS, PLACES, STATIONS };
