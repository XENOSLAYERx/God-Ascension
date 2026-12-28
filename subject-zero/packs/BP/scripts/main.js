// Subject Zero, first build: the city itself. Lifts, manholes, the subway, cars, people and a phone to get around.
import { world, system, ItemStack } from '@minecraft/server';
import { ActionFormData, ModalFormData } from '@minecraft/server-ui';
import { X0, Z0, C, GX, GZ, NAMES, AV, ST, STATIONS, LANDMARKS, PLACES } from './data/city.js';
export const io = { show: (f, p) => f.show(p) }; // the tests answer menus here
const safe = (f, d) => { try { return f(); } catch { return d; } }, wait = t => new Promise(r => system.runTimeout(r, t)), dim = () => world.getDimension('overworld'), id = b => safe(() => b?.typeId ?? '', ''), OUT = [[0, -1], [0, 1], [-1, 0], [1, 0]];
const fade = p => p.camera.fade({ fadeTime: { fadeInTime: .25, holdTime: .5, fadeOutTime: .4 }, fadeColor: { red: 0, green: 0, blue: 0 } });
/** Moves somebody while the screen is dark, and waits until the ground is there. */
export async function go(p, x, y, z, yaw) { fade(p); await wait(6); if (!p.isValid) return; p.addEffect('slow_falling', 60, { showParticles: false }); p.addEffect('resistance', 60, { amplifier: 250, showParticles: false }); p.teleport({ x: x + .5, y: y + .05, z: z + .5 }, { dimension: dim(), rotation: { x: 0, y: yaw ?? p.getRotation().y } }); }
// Where am I ------------------------------------------------------------------------------------------------------------
export function street(x, z) { const i = Math.floor((x - X0) / C), j = Math.floor((z - Z0) / C); if (i < 0 || j < 0 || i >= GX || j >= GZ) return ''; const k = i * GZ + j, a = NAMES[AV[k]], b = NAMES[ST[k]]; return a && b ? `${b} & ${a}` : a ?? b ?? ''; }
const last = new Map();
system.runInterval(() => { for (const p of world.getAllPlayers()) { const l = p.location, s = l.y < -5 ? 'Underground' : street(l.x, l.z); if (s && last.get(p.id) !== s) { last.set(p.id, s); p.onScreenDisplay.setActionBar(`§f${s}`); } } }, 20);
// Lifts: every floor has its doors in the same column, so the column is the list of floors ---------------------------------
export function floors(b) { const L = []; for (let y = 1; y < 318; y++) { const c = safe(() => dim().getBlock({ x: b.x, y, z: b.z })); if (id(c) === 'sz:lift') { L.push(y); y += 2; } } return L; }
async function lift(p, b) {
  const col = id(b) === 'sz:lift' ? b : [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1], [2, 0], [-2, 0], [0, 2], [0, -2], [-2, 1], [1, 2], [1, -2], [-1, 2], [-1, -2], [2, 1], [2, -1], [-2, -1]].map(([x, z]) => safe(() => b.offset({ x, y: 0, z }))).find(c => id(c) === 'sz:lift'); if (!col) return;
  const L = floors(col), n = L.length, at = L.findIndex(y => Math.abs(y - p.location.y) < 3), f = col.permutation.getState('sz:f') ?? 0, to = i => { const o = OUT[f]; go(p, col.x + o[0], L[i], col.z + o[1], [180, 0, 90, -90][f]); p.playSound('random.orb', { pitch: .7, volume: .5 }); }; if (n < 2) return;
  const F = new ActionFormData().title('Elevator').body(`Floor ${at + 1} of ${n}`), A = []; const add = (t, i) => { if (i >= 0 && i < n && i !== at) { F.button(t); A.push(i); } }; add('Up one floor', at + 1); add('Down one floor', at - 1); add('Lobby', 0); add('Top floor', n - 1); F.button('Choose a floor'); const r = await io.show(F, p); if (r.canceled) return; if (r.selection < A.length) return to(A[r.selection]);
  const m = await io.show(new ModalFormData().title('Elevator').slider('Floor', 1, n, { valueStep: 1, defaultValue: at + 1 }), p); if (!m.canceled) to(m.formValues[0] - 1);
}
// The subway ----------------------------------------------------------------------------------------------------------------
async function subway(p) { const F = new ActionFormData().title('Subway').body('Where to?'), l = p.location; F.button('Up to the street'); for (const s of STATIONS) F.button(`${s[0]}\n§8${street(s[3], s[4])}`); const r = await io.show(F, p); if (r.canceled) return; if (!r.selection) { const s = [...STATIONS].sort((a, b) => Math.hypot(a[1] - l.x, a[2] - l.z) - Math.hypot(b[1] - l.x, b[2] - l.z))[0]; return go(p, s[3], 1, s[4]); } const s = STATIONS[r.selection - 1]; p.playSound('minecart.base', { volume: .6 }); await go(p, s[1], -18, s[2]); p.onScreenDisplay.setTitle(' ', { subtitle: s[0], fadeInDuration: 10, stayDuration: 40, fadeOutDuration: 10 }); }
async function phone(p) { const F = new ActionFormData().title('Phone').body(`You are at ${street(p.location.x, p.location.z) || 'the water'}.`); const L = [...LANDMARKS.map(([n, x, z]) => [n, () => go(p, x, 1, z)]), ['The hidden lab', () => go(p, ...PLACES.lab, 90)], ['The black market', () => go(p, ...PLACES.market, 90)], ['Subway map', () => subway(p)]]; for (const [n] of L) F.button(n); const r = await io.show(F, p); if (!r.canceled) L[r.selection][1](); }
// A parked car becomes one that drives ------------------------------------------------------------------------------------
const PIECE = { a: 0, b: 1, c: 2, d: 3 };
export function take(p, b) {
  const m = /^sz:car_([a-dtx])([lr])$/.exec(b.typeId); if (!m) return; let q = b; if (m[1] === 't' || m[1] === 'x') { q = b.below(); return q && take(p, q); }
  const f = q.permutation.getState('sz:f'), c = q.permutation.getState('sz:c'), [ox, oz] = OUT[f], rx = -oz, rz = ox, i = PIECE[m[1]], s = m[2] === 'l' ? 0 : 1; // o: where the front looks, r: its right hand side
  const cells = []; for (let k = 0; k < 4; k++) for (let w = 0; w < 2; w++) for (const y of [0, 1]) for (const e of [1, -1]) { const x = q.x - ox * (k - i) + rx * e * (w - s), z = q.z - oz * (k - i) + rz * e * (w - s); cells.push([x, q.y + y, z, 'abcd'[k], 'lr'[w], y]); }
  let sx = 0, sz = 0, n = 0; for (const [x, y, z, k, w, h] of cells) { const e = dim().getBlock({ x, y, z }), t = id(e); if ((h ? [`sz:car_t${w}`, `sz:car_x${w}`].includes(t) : t === `sz:car_${k}${w}`) && e.permutation.getState('sz:f') === f) { e.setType('minecraft:air'); if (!h) { sx += x + .5; sz += z + .5; n++; } } }
  if (!n) return; const car = dim().spawnEntity('sz:car', { x: sx / n, y: q.y, z: sz / n }, { initialRotation: [180, 0, 90, -90][f] }); car.triggerEvent('sz:v' + c); system.runTimeout(() => safe(() => { car.setRotation({ x: 0, y: [180, 0, 90, -90][f] }); car.getComponent('minecraft:rideable').addRider(p); p.playSound('random.door_open'); }), 3); return car;
}
// Touching things ------------------------------------------------------------------------------------------------------------
const busy = new Set();
export async function touch(p, b) {
  if (busy.has(p.id)) return; busy.add(p.id); system.runTimeout(() => busy.delete(p.id), 12); const t = b.typeId, l = p.location;
  if (t === 'sz:lift' || t === 'sz:liftb') return lift(p, b); if (t === 'sz:mapsign' || t === 'sz:machine') return l.y < -10 && subway(p); if (t.startsWith('sz:car_')) return void take(p, b);
  if (t === 'sz:manhole') { p.playSound('random.door_open', { pitch: .6 }); return l.y > -2 ? go(p, b.x, -11, b.z) : go(p, b.x, 1, b.z); }
  if (t === 'sz:hatch') { const near = (a) => a && Math.hypot(a[0] - b.x, a[1] - b.y, a[2] - b.z) < 3; for (const [a, to] of [['sewer_lab_hatch', 'lab'], ['lab_hatch_in', 'sewer_lab'], ['sewer_market_hatch', 'market'], ['market_hatch_in', 'sewer_market']]) if (near(PLACES[a])) return go(p, ...PLACES[to]); }
}
const T_ = /^sz:(lift|liftb|mapsign|machine|manhole|hatch|car_.*)$/;
world.beforeEvents.playerInteractWithBlock.subscribe(e => { if (!T_.test(e.block.typeId) || !e.isFirstEvent) return; e.cancel = true; const { player: p, block: b } = e; system.run(() => touch(p, b)); });
world.afterEvents.itemUse.subscribe(e => { if (e.itemStack.typeId === 'sz:phone_item') phone(e.source); });
// People on the sidewalks -------------------------------------------------------------------------------------------------------
const WALK = new Set(['sz:walk', 'sz:walk2', 'sz:kerb', 'sz:plaza', 'sz:path']), MAX = 12;
export function crowd(p) { const l = p.location; if (l.y < -4 || l.y > 60) return; const here = p.dimension.getEntities({ type: 'sz:citizen', location: l, maxDistance: 60 }).length; for (let i = here, n = 0; i < MAX && n < 14; n++) { const a = Math.random() * 6.283, r = 22 + Math.random() * 26, q = { x: Math.floor(l.x + Math.cos(a) * r), y: 0, z: Math.floor(l.z + Math.sin(a) * r) }; if (WALK.has(id(safe(() => p.dimension.getBlock(q)))) && id(safe(() => p.dimension.getBlock({ ...q, y: 1 }))) === 'minecraft:air' && id(safe(() => p.dimension.getBlock({ ...q, y: 2 }))) === 'minecraft:air') { safe(() => p.dimension.spawnEntity('sz:citizen', { x: q.x + .5, y: 1, z: q.z + .5 })); i++; } } }
system.runInterval(() => { for (const p of world.getAllPlayers()) safe(() => crowd(p)); }, 50);
// Arriving -----------------------------------------------------------------------------------------------------------------------
world.afterEvents.playerSpawn.subscribe(async ({ player: p, initialSpawn: f }) => { if (!f) return; if (p.getGameMode() === 'Survival') p.setGameMode('Adventure'); const c = p.getComponent('minecraft:inventory').container; let has = false; for (let i = 0; i < c.size; i++) if (c.getItem(i)?.typeId === 'sz:phone_item') has = true; if (!has) c.addItem(new ItemStack('sz:phone_item')); if (!p.getDynamicProperty('sz:met')) { p.setDynamicProperty('sz:met', true); await wait(60); p.sendMessage('§fNew York. §7Use the §fPhone§7 to get around. Touch elevator doors, manholes, subway maps and parked cars.'); } });
world.afterEvents.worldLoad.subscribe(() => console.warn('[SZ] loaded'));
