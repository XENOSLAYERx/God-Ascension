// The Soul Altar: three offers a day, enchantments that grow, and weapons that wake up and change shape.
import { EquipmentSlot, ItemStack } from '@minecraft/server';
import { ActionFormData } from '../core/form.js';
import { V, add, sub, up, flat, right, polar, TAU, rnd, pick, wait, later, now, safe, part, burst, wave, flash, sigil, snd, psnd, fx, drop, move, resize, anim, ray, groundAt, yawOf } from '../core/util.js';
import { impact, pillar, halo, light } from '../core/vfx.js';
import { data, run, touch } from '../core/store.js';
import { g, toast, tell } from '../core/text.js';
import { ARMS, WIDE, SWORD_NAMES } from '../data/content.js';
import { show, scene, play } from './cinematic.js';
import { touchHooks } from './sites.js';
import { count, take, essence } from './progress.js';
import { base, grade, GLOW } from './arms.js';
const ROMAN = ['', 'I', 'II', 'III'], CODE = { chain: '§e', soul: '§d', echo: '§b', ember: '§6', frost: '§b', quake: '§6', grave: '§a', star: '§e', giant: '§c', hunger: '§c', time: '§e', mercy: '§f' };
const nice = { god_core: 'God Core', celestial_ingot: 'Celestial Ingot', starsilk: 'Starsilk', essence_shard: 'Essence Shard' };
const equip = p => p.getComponent('minecraft:equippable'), hand = p => safe(() => equip(p).getEquipment(EquipmentSlot.Mainhand));
/** Anything you hit with. Only our own weapons can wake up and change shape. */
export const worthy = i => !!i && i.typeId !== 'gs:divine_focus' && (SWORD_NAMES[base(i.typeId)] && i.typeId.startsWith('gs:') || /^minecraft:.*(sword|_axe|trident|mace)$/.test(i.typeId));
export const soulOf = i => safe(() => JSON.parse(i.getDynamicProperty('gs:soul') ?? '{}')) ?? {};
export const slots = i => i.typeId.startsWith('gs:') ? 1 + grade(i.typeId) : 2;
const nameOf = i => { const n = SWORD_NAMES[base(i.typeId)]; return n ? `${n}${grade(i.typeId) > 1 ? ` ${'+'.repeat(grade(i.typeId) - 1)}` : ''}` : i.nameTag ?? i.typeId.slice(10).replace(/_/g, ' ').replace(/^./, c => c.toUpperCase()); };
const says = (k, l) => WIDE[k].desc.replace('{}', WIDE[k].v[l - 1]);
/** Writes the enchantments into the item, and what they do into its description. */
export function engrave(i, E) {
  i.setDynamicProperty('gs:soul', JSON.stringify(E)); const A = ARMS[base(i.typeId)], L = Object.entries(E).flatMap(([k, l]) => [`§r${CODE[k]}${WIDE[k].name} ${ROMAN[l]}`, `§r§7${says(k, l)}`]); if (A) L.push(`§r§f${A.skill}`, `§r§7Use: ${A.desc}`); i.setLore(L.slice(0, 20)); return i;
}
/** The same weapon in its next shape, with everything that was ever done to it. */
export function awakened(i) {
  const n = new ItemStack(`gs:${base(i.typeId)}_${grade(i.typeId) + 1}`, 1), a = i.getComponent('minecraft:enchantable')?.getEnchantments() ?? []; if (a.length) safe(() => n.getComponent('minecraft:enchantable')?.addEnchantments(a)); if (i.nameTag) n.nameTag = i.nameTag; n.keepOnDeath = true; return engrave(n, soulOf(i));
}
const WAKE = { 1: { e: 60, rank: 3, m: { god_core: 2, celestial_ingot: 6 } }, 2: { e: 140, rank: 5, m: { god_core: 5, celestial_ingot: 12, starsilk: 4 } } };
const PRICE = n => ({ e: 15 + 12 * n, m: { celestial_ingot: 1 + n } }), DEEPER = l => ({ e: 25 * l, m: l > 1 ? { god_core: 1, starsilk: 2 } : { celestial_ingot: 3, starsilk: 1 } });
const has = (p, c) => data(p).essence >= c.e && Object.entries(c.m).every(([k, n]) => count(p, k) >= n), cost = (p, c) => [`${data(p).essence >= c.e ? '§a' : '§c'}${c.e} Essence`, ...Object.entries(c.m).map(([k, n]) => `${count(p, k) >= n ? '§a' : '§c'}${n} ${nice[k]}${n > 1 && k !== 'starsilk' ? 's' : ''}`)].join('§7, ');
const pay = (p, c) => { for (const [k, n] of Object.entries(c.m)) take(p, k, n); essence(p, -c.e); };
/** Three offers for this weapon. They stay until one is taken, or until you pay to have them changed. */
function offers(p, i, E) { const d = data(p), k = base(i.typeId), all = Object.keys(WIDE).filter(x => !E[x]), o = d.soul ??= {}; let L = (o[k] ?? []).filter(x => all.includes(x)); while (L.length < Math.min(3, all.length)) { const x = pick(all); if (!L.includes(x)) L.push(x); } o[k] = L; touch(p); return L; }
export async function altar(p, at) {
  const r = run(p), d = data(p); if (r.menu) return; if (!d.awake) return tell(p, '§7It does not know you. Not yet.'); r.menu = true;
  try {
    while (p.isValid) {
      const i = hand(p); if (!worthy(i)) { tell(p, '§d§lSoul Altar§r§7: hold a weapon, and touch the altar again.'); psnd(p, 'sys_deny', .5); return; }
      const E = soulOf(i), G = grade(i.typeId), mine = i.typeId.startsWith('gs:'), n = Object.keys(E).length, S = slots(i), W = mine && WAKE[G], P = PRICE(n), L = [], f = new ActionFormData().title('Soul Altar').look({ layout: 'l' });
      f.body(`§e§l${nameOf(i)}§r${i.nameTag ? ` §7"${i.nameTag}§r§7"` : ''}\n§7Enchantments ${n} of ${S}${mine ? `, shape ${ROMAN[G]} of III` : ''}\n${Object.entries(E).map(([k, l]) => `${CODE[k]}${WIDE[k].name} ${ROMAN[l]}§7: ${says(k, l)}`).join('\n') || '§8Nothing lives in it yet.'}`);
      const B = (t, icon, fn) => { f.button(t, icon); L.push(fn); };
      if (W) B(`${d.rank < W.rank ? '§8' : '§6§l'}Awaken${d.rank < W.rank ? '' : '§r'}\n§7${d.rank < W.rank ? `At rank ${W.rank}` : `New shape, more damage: ${cost(p, W)}`}`, 'textures/gs/ui/star', async () => { if (d.rank < W.rank || !has(p, W)) return no(p, d.rank < W.rank ? `It wants a rank of ${W.rank}.` : null); pay(p, W); const w = awakened(i); await rite(p, at, i, w, 'light', 1); return 'done'; });
      if (n < S) for (const k of offers(p, i, E)) B(`${CODE[k]}${WIDE[k].name}\n§7${says(k, 1)} ${cost(p, P)}`, 'textures/gs/ui/authority', async () => { if (!has(p, P)) return no(p); pay(p, P); delete d.soul[base(i.typeId)]; touch(p); await rite(p, at, i, engrave(i, { ...E, [k]: 1 }), GLOW[k], 0, k, 1); return 'done'; });
      for (const [k, l] of Object.entries(E)) if (l < 3) { const c = DEEPER(l); B(`§fDeepen ${CODE[k]}${WIDE[k].name} ${ROMAN[l + 1]}\n§7${says(k, l + 1)} ${cost(p, c)}`, 'textures/gs/ui/authority', async () => { if (!has(p, c)) return no(p); pay(p, c); await rite(p, at, i, engrave(i, { ...E, [k]: l + 1 }), GLOW[k], 0, k, l + 1); return 'done'; }); }
      if (n < S) B(`§fOther offers\n§7${d.essence >= 5 ? '§a' : '§c'}5 Essence`, 'textures/gs/ui/eye', async () => { if (d.essence < 5) return no(p); essence(p, -5); const o = d.soul[base(i.typeId)]; d.soul[base(i.typeId)] = []; const all = Object.keys(WIDE).filter(x => !E[x] && !o.includes(x)); while (d.soul[base(i.typeId)].length < 3 && all.length) d.soul[base(i.typeId)].push(all.splice(Math.floor(Math.random() * all.length), 1)[0]); touch(p); psnd(p, 'sys_hidden', .6, 1.3); });
      if (n) B('§cLet one go\n§7Frees its place', 'textures/gs/ui/leave', async () => { const K = Object.keys(E), q = new ActionFormData().title('Let it go').body('§7It will not come back by itself.').look({ layout: 'l' }); for (const k of K) q.button(`${CODE[k]}${WIDE[k].name} ${ROMAN[E[k]]}`); q.button('Back'); const a = await show(p, q); if (a.canceled || !K[a.selection]) return; const e = { ...E }; delete e[K[a.selection]]; if (put(p, i, engrave(i, e))) { essence(p, 8 * E[K[a.selection]]); psnd(p, 'cine_shatter', .4, 1.5); } });
      f.button('Back'); const q = await show(p, f); if (q.canceled || !L[q.selection]) return; if (await L[q.selection]() === 'done') return;
    }
  } finally { r.menu = false; }
}
const no = (p, t) => { psnd(p, 'sys_deny', .5); tell(p, `§7${t ?? 'You do not carry what it asks for.'}`); };
/** Puts the changed item back, but only if the player still holds the one that was changed. */
function put(p, was, i) { const h = hand(p); if (!h || h.typeId !== was.typeId) { const rest = safe(() => p.getComponent('minecraft:inventory').container.addItem(i)); if (rest) safe(() => p.dimension.spawnItem(rest, p.location)); return true; } equip(p).setEquipment(EquipmentSlot.Mainhand, i); run(p).arm = null; return true; }
async function rite(p, at, was, i, a, wake, k, l) {
  const slot = p.selectedSlotIndex, c = p.getComponent('minecraft:inventory').container; equip(p).setEquipment(EquipmentSlot.Mainhand, undefined); let given = false; const back = () => { if (given) return; given = true; if (!c.isValid) return; if (!c.getItem(slot)) c.setItem(slot, i); else { const rest = c.addItem(i); if (rest) p.dimension.spawnItem(rest, p.location); } run(p).arm = null; };
  try { await play(p, wake ? 'soul_awaken' : 'soul_bind', { at, a, id: i.typeId, name: SWORD_NAMES[base(i.typeId)] ?? nameOf(i), k, l, back }); } finally { if (p.isValid) back(); }
  if (!p.isValid) return; d_(p).stats.souls = (d_(p).stats.souls ?? 0) + 1; touch(p); toast(p, wake ? 'legend' : 'rare', wake ? nameOf(i) : `${WIDE[k].name} ${ROMAN[l]}`, wake ? '§fIt is awake, and it looks like you' : `§f${says(k, l)}`);
}
const d_ = data, shapeOf = id => { const s = ARMS[base(id)]?.shape ?? ''; return /spear|trident|glaive|staff|scythe/.test(s) || /staff|trident/.test(id) ? 'spear' : 'sword'; };
/** The weapon hangs over the altar and something moves in. */
const ritual = big => async (c, { at, a, id, name, k, l, back }) => {
  const o = V(at.x + .5, at.y + 1, at.z + .5), d = flat(sub(c.at, o)), r = right(d), dim = c.dim, top = up(o, 1.7), me = groundAt(dim, up(add(o, d, 2.6), 1.5), 4), S = shapeOf(id); safe(() => c.p.teleport(me, { rotation: { x: -10, y: yawOf(sub(o, me)) } })); c.music('realm');
  c.cam(add(up(o, 1.5), add(d, r, .9), 5.6), up(o, 1)); c.shot(add(up(o, 1.9), add(d, r, .5), 3.9), up(o, 1.35), 60); c.anim('p.aura_on'); c.sound('cast_soul', .8, .8); const w = c.fx(S, up(o, .4), { size: .1, grow: 5, life: 600, color: [.95, .95, 1] }); sigil(dim, 'soul', up(o, .06), 2.4, 6); resize(w, .62, 5);
  await c.tween(24, q => move(w, up(o, .4 + q * 1.1), q * 260)); const R = [0, 1, 2, 3, 4, 5].map(i => c.fx('crystal', polar(o, i / 6 * TAU, 3), { auth: a, size: .22, life: 600 })); let t0 = c.clock, spin = 260;
  c.loop(2, 400, () => { const t = c.clock - t0, y = 3 - Math.min(2, t / 40); spin += 6 + t * .2; if (w?.isValid && t < 92) move(w, up(o, 1.5 + Math.sin(t / 9) * .08), spin); R.forEach((e, i) => { if (!e?.isValid) return; const z = polar(o, i / 6 * TAU + t / 16, y, .8 + Math.sin(t / 10 + i) * .4); move(e, z, t * 9); if (Math.floor(t / 2) % 4 === i % 4) ray(dim, tint(a), z, top, .07, .3); }); part(dim, a + '_mote', top, { n: 3, radius: 1 }); });
  await c.wait(26); c.cam(add(up(o, 1.2), add(d, r, -1.1), 3), up(o, 1.5)); c.shot(add(up(o, 2.2), add(d, r, -.6), 2.6), up(o, 1.6), 44); c.sound('cine_riser', .8, 1.1); wave(dim, a, o, 5); halo(dim, a, top, 2); await c.wait(22); c.shake(.12, 1); for (let i = 0; i < 4; i++) { pillar(dim, a, polar(o, i / 4 * TAU + .4, 2.2), .35, 6, .5); c.sound('hit_' + a, .45, .8 + i * .15); burst(dim, a, top, 1, .3); await c.wait(5); }
  if (big) { c.fade(.25, .15, .5, [1, 1, 1]); await c.wait(5); c.cam(add(up(o, .9), d, 5.4), up(o, 2)); }
  for (const e of R) drop(e); flash(dim, top, big ? 8 : 5, tint(a)); impact(dim, a, o, big ? 7 : 4, big ? 3 : 2, { noscar: true }); c.sound(big ? 'ult_impact' : 'cine_boom', .8, 1.2); c.shake(big ? .5 : .3, .5); light(dim, top, 30, 14); resize(w, big ? .95 : .7, 8); back();
  for (const x of ['r', 'g', 'b']) safe(() => w.setProperty('gs:' + x, tint(a)['rgb'.indexOf(x)])); if (big) { pillar(dim, a, o, 1.2, 26, 1.2); for (let i = 0; i < 3; i++) c.at_(i * 5, () => wave(dim, a, o, 6 + i * 4)); } c.par(() => c.title(big ? name : `${CODE[k]}${WIDE[k].name} ${ROMAN[l]}`, big ? '§eawakens' : `§7lives in ${name} now`, 44)); c.anim('p.victory1'); c.shot(add(up(o, 1.6), add(d, r, .8), big ? 6.4 : 4.2), up(o, 1.7), 50);
  await c.wait(26); await c.tween(14, q => move(w, add(up(o, 1.5), sub(up(c.p.location, 1), up(o, 1.5)), q * q), spin + q * 400)); drop(w); burst(dim, a, up(c.p.location, 1), 2, .4); c.sound('sys_rare', .8); await c.wait(16);
};
const tint = a => ({ thunder: [1, .95, .55], soul: [.7, .4, 1], space: [.6, .85, 1], fire: [1, .55, .2], water: [.65, .9, 1], earth: [.85, .65, .35], death: [.5, 1, .7], light: [1, .95, .75], war: [1, .45, .35], destruction: [1, .3, .4], time: [1, .88, .5] })[a] ?? [1, 1, 1];
scene('soul_bind', 'Something Moves In', ritual(0), { always: true, max: 30, replay: false }); scene('soul_awaken', 'The Weapon Wakes', ritual(1), { always: true, max: 30, replay: false });
touchHooks.push(async (p, id, loc) => { if (id !== 'gs:soul_altar') return false; await altar(p, loc); return true; });
