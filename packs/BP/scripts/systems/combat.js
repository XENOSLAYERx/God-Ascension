// Targeting, the damage pipeline, melee combos, dodge, block and counter, authority passives.
import { world, system, TextPrimitive, EquipmentSlot, ItemStack } from '@minecraft/server';
import { V, add, sub, mul, norm, flat, dist, dist2, dot, up, right, rnd, irnd, pick, clamp, now, go, wait, later, safe, log, alive, hp, mid, part, burst, trail, aura, wave, flash, ringb, dots, line, circle, snd, psnd, anim, fx, polar, TAU, bright, Cause } from '../core/util.js';
import { impact, cut, struck, undone, echo, chunks, pillar, halo as haloAt, punch, light } from '../core/vfx.js';
import { data, run, has, buff, buffv, touch } from '../core/store.js';
import { remark, g, headline, tell } from '../core/text.js';
import { AUTH } from '../data/content.js';
import { RGB, BOSS_STATS } from '../data/gen.js';
export const isP = e => e?.typeId === 'minecraft:player';
export const authOf = p => data(p).auth;
export const colOf = p => bright(authOf(p) ?? 'soul');
export const evo = (p, i) => { const d = data(p); return d.auth && d.auths[d.auth]?.evo === i; };
const fam = new Map(), SAFE = ['gs_fx', 'gs_ally', 'gs_god', 'gs_follower', 'inanimate'];
const family = (e, f) => { const k = e.typeId + f; let v = fam.get(k); if (v === undefined) { v = !!safe(() => e.getComponent('minecraft:type_family')?.hasTypeFamily(f)); fam.set(k, v); } return v; };
export const isBoss = e => e.typeId.startsWith('gs:boss_');
export const ally = e => family(e, 'gs_ally');
/** Things an area effect may hurt. Peaceful animals, pets, villagers and other players are left alone. */
export const hostile = (p, e) => { if (e.id === p.id || !e.isValid) return false; if (isP(e)) return data(p).set.pvp && data(e).set.pvp && e.getGameMode() !== 'Creative'; if (family(e, 'gs_ally') || family(e, 'gs_god') || family(e, 'inanimate')) return false; return family(e, 'monster') || family(e, 'gs_foe') || (ts(e)?.hostile ?? 0) > now(); };
export const direct = (p, e) => { if (hostile(p, e)) return true; if (isP(e) || SAFE.some(f => family(e, f)) || !e.getComponent('minecraft:health')) return false; return !/villager|trader|armor_stand|boat|minecart|item|xp_orb|npc|arrow/.test(e.typeId) && !e.getComponent('minecraft:is_tamed'); };
export const foes = (p, pos, r, n = 24, dim = p.dimension) => { try { return dim.getEntities({ location: pos, maxDistance: r + 1.5, closest: n + 12, excludeFamilies: ['gs_fx', 'gs_ally', 'gs_god'] }).filter(e => alive(e) && hostile(p, e)).slice(0, n); } catch { return []; } };
export const friends = (p, pos, r) => { try { return p.dimension.getEntities({ location: pos, maxDistance: r }).filter(e => alive(e) && (isP(e) && !data(p).set.pvp || e.id === p.id || family(e, 'gs_ally'))); } catch { return []; } };
/** What the player is looking at, with aim assist: first the exact ray, then the nearest foe inside a narrow cone. */
export function aim(p, r = 24) {
  try { for (const h of p.getEntitiesFromViewDirection({ maxDistance: r })) if (alive(h.entity) && direct(p, h.entity)) return h.entity; } catch { }
  const o = p.getHeadLocation(), d = p.getViewDirection(); let best, bs = .9;
  for (const e of foes(p, add(p.location, d, r / 2), r / 2 + 3, 20)) { const v = sub(mid(e), o), l = len2(v); if (l > r) continue; const c = dot(mul(v, 1 / l), d) - l * .0016; if (c > bs) { bs = c; best = e; } }
  return best;
}
const len2 = a => Math.hypot(a.x, a.y, a.z) || 1;
export function aimPoint(p, r = 24) {
  const t = aim(p, r); if (t) return { ...t.location }; const o = p.getHeadLocation(), d = p.getViewDirection(); let h; try { h = p.dimension.getBlockFromRay(o, d, { maxDistance: r, includePassableBlocks: false }); } catch { }
  if (h) return V(h.block.location.x + .5, h.block.location.y + 1, h.block.location.z + .5);
  const e = add(o, d, r * .7); for (let i = 0; i < 20; i++) { try { const b = p.dimension.getBlock(V(e.x, e.y - i, e.z)); if (b && !b.isAir) return V(e.x, b.location.y + 1, e.z); } catch { break; } } return V(e.x, p.location.y, e.z);
}
// Per-target runtime marks: fracture, brand, burn, vulnerability, bleed, hold...
const T = new Map(); export const ts = (e, make) => { let s = T.get(e.id); if (!s && make) T.set(e.id, s = { t: now() }); if (s) s.t = now(); return s; };
export const sweepMarks = () => { const t = now(); for (const [k, s] of T) if (t - s.t > 1200) T.delete(k); };
export const burning = e => !!safe(() => e.getComponent('minecraft:onfire')) || (ts(e)?.burn ?? 0) > now();
export function ignite(e, s = 4) { ts(e, 1).burn = now() + s * 20; safe(() => e.setOnFire(s, true)); }
export const eff = (e, id, t, amplifier = 0) => { try { e.addEffect(id, Math.round(t), { amplifier, showParticles: false }); } catch { } };
/** Roots a target. Great beings shrug off most of it. */
export function hold(e, t) { if (isBoss(e)) t *= .25; ts(e, 1).held = now() + t; eff(e, 'slowness', t, 6); eff(e, 'weakness', t, 2); safe(() => e.clearVelocity()); }
export const held = e => (ts(e)?.held ?? 0) > now();
export function shove(e, dir, h, v = .3) { if (isBoss(e) || !e.isValid) return; const d = flat(dir); try { e.applyKnockback({ x: d.x * h, z: d.z * h }, v); } catch { } }
export const pullTo = (e, pos, k = 1) => { if (isBoss(e)) return; const d = sub(pos, e.location), l = len2(d); if (l < 1.2) return; const s = Math.min(1.1, l * .12) * k; try { e.applyImpulse(V(d.x / l * s - 0, clamp(d.y / l * s, -.2, .35) + .06, d.z / l * s)); } catch { } };
export function heal(e, n, src) { const h = hp(e); if (!h || h.currentValue <= 0) return 0; const m = h.effectiveMax, v = Math.min(m, h.currentValue + n), got = v - h.currentValue; if (got > .01) { h.setCurrentValue(v); part(e.dimension, 'heal', e.location); if (src && got >= 1) number(src, up(e.location, 2), `§a+${Math.round(got)}`); } return got; }
export function ward(p, n, ticks = 200) { const r = run(p); r.ward = Math.max(r.ward, n); r.wardT = now() + ticks; }
export const maxEnergy = p => { const d = data(p); return 100 + (d.rank - 1) * 15 + d.attr.spirit * 2 + (d.realm?.b?.garden ?? 0) * 10; };
export function energy(p, n) { const d = data(p), m = maxEnergy(p), was = d.energy; d.energy = clamp(d.energy + n, 0, m); touch(p); if (was < m && d.energy >= m && n > 0 && d.awake) psnd(p, 'energy_full', .35); }
export const carry = (p, id) => { const r = run(p), t = now(); if (!r.inv || t - r.invT > 60) { r.invT = t; r.inv = new Set(); safe(() => { const c = p.getComponent('minecraft:inventory').container; for (let i = 0; i < c.size; i++) { const s = c.getItem(i); if (s?.typeId.startsWith('gs:')) r.inv.add(s.typeId.slice(3)); } }); } return r.inv.has(id); };
const rel = b => b ? 1 : 0;
export function power(p) {
  const d = data(p), r = run(p); let k = 1 + d.level * .035 + d.attr.spirit * .03 + (d.rank - 1) * .1; const st = d.auth ? d.auths[d.auth]?.weapon : 0, h = mainhand(p);
  if (r.form) k *= 1.35; if (carry(p, 'ring_embers')) k *= 1.1; if (st && h?.startsWith('gs:weapon_' + d.auth)) k *= 1.2; else if (h?.startsWith('gs:celestial_staff')) k *= 1.12; else if (h?.startsWith('gs:novice_staff')) k *= 1.05;
  return k * (1 + buffv(p, 'might', 0) + buffv(p, 'chorus', 0)) * (1 + buffv(p, 'pact', 0)) * (1 + d.fame.m * .03);
}
export const mainhand = p => safe(() => p.getComponent('minecraft:equippable').getEquipment(EquipmentSlot.Mainhand)?.typeId);
/** Enchantments on what is held, as { sharpness: 3, fire_aspect: 1 }. The game applies them to its own blows only; the combo, heavy blows and counters are ours. */
export const enchants = p => { const o = {}; for (const x of safe(() => p.getComponent('minecraft:equippable').getEquipment(EquipmentSlot.Mainhand)?.getComponent('minecraft:enchantable')?.getEnchantments()) ?? []) o[x.type.id.replace('minecraft:', '')] = x.level; return o; };
const UNDEAD = /hollow|shade|zombie|skeleton|husk|stray|drowned|wither|phantom|bogged/, CRAWL = /spider|silverfish|endermite|bee$/;
// Floating damage numbers ------------------------------------------------
let shown = 0;
export function number(p, pos, text) { if (!data(p).set.nums || shown > 20) return; try { const t = new TextPrimitive(V(pos.x + rnd(-.4, .4), pos.y + rnd(.2), pos.z + rnd(-.4, .4)), text); t.timeLeft = .7; t.visibleTo = [p]; t.depthTest = false; t.backgroundColorOverride = { red: 0, green: 0, blue: 0, alpha: 0 }; t.scale = clamp(1 + (parseFloat(String(text).replace(/§./g, '')) || 0) / 60, 1.1, 2.6); shown++; world.primitiveShapesManager.addText(t, p.dimension); let i = 0; const h = system.runInterval(() => { try { if (++i > 6) { system.clearRun(h); shown--; t.remove(); } else t.setLocation(up(t.location, .12)); } catch { if (i <= 6) { shown--; i = 99; } system.clearRun(h); } }, 2); } catch { } }
// Damage ------------------------------------------------------------------
/** What a weapon or a suit of armour adds (systems/arms.js). mult: (p, e) => factor. landed: (p, e, n, o). taken: (p, by, n, defer) => n. cheat: (p, r) => what happens instead of dying. swing: (p, where, forward, step). */
export const gear = { mult: [], landed: [], taken: [], cheat: [], swing: [] };
export let dealing = null, lingering = false; /** set by the boss engine: takes a hit that the game itself refused */ export const refused = { f: null }; const dealt = new Map();
/** All divine damage. amt is the base value; the caster's power, passives, marks and evolutions are applied here. */
export function hit(p, e, amt, o = {}) {
  if (!alive(e) || !p.isValid) return 0; const d = data(p), r = run(p), a = o.auth ?? d.auth, m = o.raw ? null : ts(e, 1); let k = o.raw ? 1 : power(p), crit = false; if (o.blade) { const E = enchants(p), y = safe(() => e.typeId) ?? ''; k *= 1 + (E.sharpness ?? 0) * .07 + (UNDEAD.test(y) ? (E.smite ?? 0) * .1 : 0) + (CRAWL.test(y) ? (E.bane_of_arthropods ?? 0) * .1 : 0); if (E.fire_aspect) ignite(e, 3 * E.fire_aspect); if (E.knockback) o = { ...o, kb: (o.kb ?? 0) + E.knockback * .45 }; }
  if ((o.blade || o.arm) && !o.raw) for (const f of gear.mult) k *= safe(() => f(p, e), 1);
  if (m) {
    m.hostile = now() + 600;
    if (a === 'fire' && burning(e)) k *= 1.25; if (a === 'water' && evo(p, 0) && (held(e) || (m.slow ?? 0) > now())) k *= 1.35;
    if ((m.frac?.until ?? 0) > now()) k *= 1 + m.frac.n * .07; if ((m.vuln ?? 0) > now()) k *= 1.2;
    if (a === 'void') { k *= 1 + (1 - d.energy / maxEnergy(p)) * .4; } if (a === 'war') k *= 1 + Math.min(10, r.blood ?? 0) * .03;
    let cc = .06 + (a === 'fate' ? .16 : 0) + buffv(p, 'luck', 0); if (o.crit || Math.random() < cc) { crit = true; k *= a === 'fate' && evo(p, 0) ? 2.1 : 1.7; }
  }
  if (!isBoss(e) && !isP(e) && !o.raw) k *= 1.5; // mortal things break when a god touches them; the great fights keep their balance
  let n = amt * k; if (isBoss(e) && o.bossCut) n = Math.min(n, o.bossCut * hp(e).effectiveMax);
  if (has(p, 'embrace') && !o.dot) { n *= 3; delete r.buff.embrace; safe(() => p.removeEffect('invisibility')); m.silent = now() + 20; flash(p.dimension, mid(e), 2, RGB.darkness[0]); snd(p.dimension, 'crit', e.location); }
  return strike(p, e, n, crit, o);
}
export function strike(p, e, n, crit, o = {}) {
  const h = hp(e); if (!h) return 0; const before = h.currentValue; dealing = p; lingering = !!o.dot; let ok = false; try { ok = e.applyDamage(n, { cause: o.cause ?? (isP(p) ? Cause.entityAttack : Cause.magic), damagingEntity: p }); } catch (x) { log('dmg', x); } finally { dealing = null; lingering = false; }
  if (!ok && alive(e) && !(ts(e)?.guard > now())) { // refused by hurt immunity: rapid hits still count
    const eff_ = n * scaleFor(e, p); if (isBoss(e) && refused.f) refused.f(p, e, eff_, h); else if (before - eff_ > 1) safe(() => h.setCurrentValue(before - eff_)); else { safe(() => h.setCurrentValue(1)); later(11, () => { if (alive(e) && p.isValid) { dealing = p; try { e.applyDamage(1000, { cause: Cause.magic, damagingEntity: p }); } finally { dealing = null; } } }); } }
  if (isP(p)) { number(p, up(e.location, isBoss(e) ? 3 : 1.9), `${crit ? '§e§l' : o.dot ? '§7' : '§f'}${Math.max(1, Math.round(n))}${crit ? '!' : ''}`); if (crit) { snd(p.dimension, 'crit', e.location, .5); dots(p.dimension, mid(e), [1, .85, .3]); } if (!o.dot) { const a = o.auth ?? data(p).auth; if (a) struck(p.dimension, a, mid(e), crit ? 2 : n > 14 ? 1 : 0); procs(p, e, n, o); if (isBoss(e)) wrath(p, 1); if (o.blade) for (const f of gear.landed) safe(() => f(p, e, n, o)); } }
  if (isP(p)) ts(e, 1).last = p.id; if (o.kb) shove(e, sub(e.location, o.from ?? p.location), o.kb, o.lift ?? .35); return n;
}
const scaleFor = (e, p) => bossScale.get(e.id)?.(p) ?? 1; export const bossScale = new Map();
/** Damages every foe in a sphere; f customises each target. */
export function area(p, pos, r, amt, o = {}) { const l = foes(p, pos, r, o.max ?? 16); for (const e of l) { hit(p, e, amt, { from: pos, ...o }); o.each?.(e); } return l; }
export function dot_(p, e, amt, every, times, fxid, o = {}) { go(async () => { for (let i = 0; i < times && alive(e) && p.isValid; i++) { await wait(every); if (!alive(e)) break; hit(p, e, amt, { dot: true, ...o }); if (fxid) part(e.dimension, fxid, mid(e)); } }); }
// Passives that react to landing a hit ------------------------------------
function procs(p, e, n, o) {
  const d = data(p), r = run(p), a = o.auth ?? d.auth, m = ts(e, 1), t = now(), dim = p.dimension; if (!a) return;
  if (a === 'fire') { ignite(e, 4); if (evo(p, 1)) { heal(p, n * .05); } }
  else if (a === 'water') { eff(e, 'slowness', 50, 1); m.slow = t + 50; }
  else if (a === 'nature') { if (evo(p, 0) && (m.bleed ?? 0) < t) { m.bleed = t + 80; dot_(p, e, 1.4, 20, 4, 'nature_trail'); } }
  else if (a === 'light') { if (!o.brand) { m.brand = (m.brand ?? 0) + 1; for (let i = 0; i < m.brand; i++) dots(dim, polar(up(e.location, 2.3), i / 5 * TAU, .5), RGB.light[0]); if (m.brand >= 5) { m.brand = 0; burst(dim, 'light', mid(e), 2, .5); wave(dim, 'light', e.location, 4); snd(dim, 'hit_light', e.location); area(p, e.location, 3.5, 7, { brand: true }); } } }
  else if (a === 'darkness') { if (evo(p, 1)) heal(p, n * .07); }
  else if (a === 'war') { r.blood = (r.bloodT ?? 0) > t ? Math.min(10, (r.blood ?? 0) + 1) : 1; r.bloodT = t + 80; }
  else if (a === 'destruction') { m.frac = { n: Math.min(6, ((m.frac?.until ?? 0) > t ? m.frac.n : 0) + 1), until: t + 160 }; part(dim, 'destruction_trail', mid(e)); }
  else if (a === 'soul' && !o.echo && Math.random() < .22) later(12, () => { if (alive(e)) { part(dim, 'soul_burst', mid(e)); strike(p, e, n * .45, false, { echo: true, dot: true }); } });
  const L = m.tether; if (L && L.until > t && !o.linked) { for (const x of L.set) if (x.id !== e.id && alive(x)) { line(dim, 'soul', mid(e), mid(x), 1.1); strike(p, x, n * L.share, false, { linked: true, dot: true }); } }
  if (m.dread && m.dread.until > t) m.dread.sum += n; if (m.omen) m.omen.sum += n;
}
/** Wrath: earned by fighting. When it is full, the next power begins an Overdrive by itself. */
export function wrath(p, n) { const r = run(p), d = data(p); if (!d.auth || has(p, 'overdrive')) return; const w = r.wrath ?? 0; r.wrath = clamp(w + n, 0, 100); if (w < 100 && r.wrath >= 100) { psnd(p, 'energy_full', .8, .7); haloAt(p.dimension, d.auth, up(p.location, 1), 3); r.msg = { t: now() + 50, m: '§6§lYour wrath is full. §eCast anything.' }; } }
export function overdrive(p, ticks = 240) {
  const r = run(p), a = data(p).auth, dim = p.dimension; r.wrath = 0; buff(p, 'overdrive', ticks, 1); buff(p, 'might', ticks, .4); eff(p, 'speed', ticks, 1); impact(dim, a, p.location, 5, 2, { noscar: true }); snd(dim, 'boss_enrage', p.location, .6, 1.4); snd(dim, 'ult_charge', p.location, .7, 1.5); punch(p, 12); shakeNear(p, p.location, .4, .4); safe(() => headline(p, '§6§lOVERDRIVE', '§ePowers are free. Do not hold back.', { fadeInDuration: 2, stayDuration: 26, fadeOutDuration: 10 })); area(p, p.location, 5, 6, { kb: 1.6, lift: .4 });
  go(async () => { for (let t = 0; t < ticks && p.isValid; t += 6) { aura(p.dimension, a, up(p.location, 1)); if (t % 24 === 0) { haloAt(p.dimension, a, up(p.location, 1), 2.2); wave(p.dimension, a, p.location, 3); } await wait(6); } });
}
const CALL = { 3: ['§eTRIPLE', 1], 5: ['§6MASSACRE', 1.1], 8: ['§6§lDIVINE FURY', 1.2], 12: ['§c§lCATACLYSM', 1.3], 20: ['§d§lGOD AMONG MORTALS', 1.5] };
export const slain = []; // called with every kill: (p, e, streak)
export function onKill(p, e) {
  const d = data(p), r = run(p), a = d.auth, top = safe(() => hp(e)?.effectiveMax) ?? 10, at = safe(() => ({ ...e.location })) ?? p.location; d.stats.kills++; // the body may be gone already
  r.streak = (r.streakT ?? 0) > now() ? (r.streak ?? 0) + 1 : 1; r.streakT = now() + 130; wrath(p, 7); if (a) { undone(p.dimension, a, at, top > 60); energy(p, 2); } const call = CALL[r.streak]; if (call) { r.msg = { t: now() + 40, m: `${call[0]} §r§f×${r.streak}` }; psnd(p, 'crit', .7, call[1]); if (r.streak >= 5) safe(() => headline(p, ' ', `${call[0]} §r§f×${r.streak}`, { fadeInDuration: 1, stayDuration: 20, fadeOutDuration: 8 })); } slain.forEach(f => safe(() => f(p, e, r.streak))); if (r.streak === 8) remark(p, 'streak'); else if (top > 90) remark(p, 'bigkill'); else if (Math.random() < .06) remark(p, 'kill');
  if (a === 'war' && evo(p, 0)) for (const b of ['might', 'taunt', 'banner']) if (has(p, b)) r.buff[b].until += 40; if (a === 'darkness' && evo(p, 0) && (ts(e)?.silent ?? 0) > now()) delete r.cd.darkness_embrace;
}
/** Reaper's Tithe reacts to every death nearby, not only the player's kills. */
export function onDeathNear(e, pos, dim) { for (const p of dim.getPlayers({ location: pos, maxDistance: 14 })) if (authOf(p) === 'death' && e.id !== p.id && !isP(e)) { line(dim, 'death', up(pos, 1), up(p.location, 1), 1); heal(p, 2 + data(p).level * .06); energy(p, 6); if (evo(p, 1)) for (const f of friends(p, p.location, 10)) if (f.id !== p.id) heal(f, 3); } }
// Incoming damage: runs inside the before event, so world changes are deferred ----------------
export function onHurtBefore(ev, h) {
  const e = ev.hurtEntity, src = ev.damageSource, by = src.damagingEntity, t = now();
  if (isP(e)) {
    const r = run(e), d = data(e), q = f => system.run(() => safe(f)); if (r.scene || r.test?.god) { ev.cancel = true; return; } if (src.cause === 'void' || src.cause === 'selfDestruct') return;
    if (r.iframe > t || r.safeT > t) { ev.cancel = true; return; }
    if (d.auth === 'space') { if (src.cause === 'fall') { ev.cancel = true; return; } if (by && Math.random() < .12) { ev.cancel = true; q(() => { burst(e.dimension, 'space', up(e.location, 1)); snd(e.dimension, 'cast_space', e.location, .4, 1.5); }); return; } }
    if (src.cause === 'fall' && (r.nofall > t || d.rank >= 5)) { ev.cancel = true; return; }
    if (d.auth === 'fire' && ['fire', 'fireTick', 'lava', 'magma', 'campfire'].includes(src.cause)) { ev.cancel = true; q(() => e.extinguishFire(false)); return; }
    if (has(e, 'shift') && Math.random() < .5) { ev.cancel = true; q(() => part(e.dimension, 'fate_burst', up(e.location, 1))); return; }
    let n = ev.damage; if (d.auth === 'void' && h < hp(e).effectiveMax * .3 && Math.random() < .35) { ev.cancel = true; q(() => part(e.dimension, 'void_burst', up(e.location, 1))); return; }
    if (has(e, 'devour')) { r.devoured = (r.devoured ?? 0) + n; ev.cancel = true; q(() => part(e.dimension, 'void_aura', up(e.location, 1))); return; }
    if (by && has(e, 'taunt')) { const v = n; n *= .3; q(() => { if (alive(by)) { strike(e, by, v * 1.5 + 4, false, { dot: true }); line(e.dimension, 'war', up(e.location, 1), mid(by), 1); } }); }
    if (has(e, 'bastion')) { n *= .12; if (by) q(() => { if (alive(by)) { const f = fx(e.dimension, 'shardrock', up(e.location, 1.4), { size: .5, life: 12, auth: 'earth' }); later(4, () => { if (alive(by)) { hit(e, by, 5); burst(e.dimension, 'earth', mid(by)); } }); } }); }
    if (d.auth === 'earth' && (r.still ?? 0) > 20) n *= .65; n *= 1 - Math.min(.45, (d.rank - 1) * .04); if (r.form) n *= .75; if (has(e, 'banner')) n *= .8; for (const f of gear.taken) n = f(e, by, n, q) ?? n;
    // block and perfect counter
    if (r.blocking && by && by.isValid) { const v = flat(e.getViewDirection()), w = flat(sub(by.location, e.location)); if (dot(v, w) > .1) { const perfect = t - r.blockT <= 7; ev.cancel = perfect; n *= .35; q(() => perfect ? counter(e, by) : (snd(e.dimension, 'block', e.location), energy(e, -4), part(e.dimension, authOf(e) + '_trail', add(up(e.location, 1.2), v, .8)))); if (perfect) return; } }
    if (r.ward > 0 && r.wardT > t) { const w = Math.min(r.ward, n); r.ward -= w; n -= w; q(() => { ringb(e.dimension, up(e.location, 1), 1.6, colOf(e)); if (r.ward <= 0) wardBreak(e); }); if (n < .01) { ev.cancel = true; return; } }
    if (n >= h) { const w = cheat(e, r, d, t); if (w) { ev.cancel = true; q(() => w()); return; } }
    r.hurtAcc = (r.hurtAcc ?? 0) + n; ev.damage = n; if (n > 3 && !r.lock) q(() => data(e).set.body && anim(e, pick(['p.hurt_a', 'p.hurt_b']))); if (h - n < hp(e).effectiveMax * .22) q(() => remark(e, 'lowhp', 1200)); return;
  }
  const p = isP(by) ? by : isP(dealing) ? dealing : null; const m = ts(e);
  if (m?.guard > t) { ev.cancel = true; if (p) system.run(() => { if (!e.isValid) return; ringb(e.dimension, mid(e), 3, [.8, .8, 1]); snd(e.dimension, 'block', e.location, .5, .7); }); return; }
  if (p && !dealing) { if (run(p).scene) { ev.cancel = true; return; } melee(p, e, ev, h); }
  if (p && isBoss(e)) ev.damage *= bossScale.get(e.id)?.(p) ?? 1; else if (isBoss(e) && !p) ev.damage *= .5;
  if (p && run(p).test?.kill) ev.damage = isBoss(e) ? Math.max(ev.damage * 20, 60) : Math.max(ev.damage, h + 1);
  if (isP(by) === false && by && family(by, 'gs_ally') && !isBoss(e)) ev.damage *= 1.5;
}
function wardBreak(p) { const r = run(p); r.ward = 0; if (authOf(p) === 'light' && evo(p, 1)) { wave(p.dimension, 'light', p.location, 9); for (const f of friends(p, p.location, 8)) heal(f, 6, p); } psnd(p, 'cine_shatter', .3, 1.6); }
/** Effects that refuse death, in order. Each has its own long recharge. */
function cheat(p, r, d, t) {
  if (has(p, 'door')) return () => { hp(p).setCurrentValue(1); aura(p.dimension, 'death', up(p.location, 1)); };
  if (has(p, 'mercy')) { delete r.buff.mercy; return () => { heal(p, 8); burst(p.dimension, 'death', up(p.location, 1), 3, .6); snd(p.dimension, 'cine_bell', p.location, .8); r.iframe = now() + 40; tell(p, '§2Someone held a door shut. §7"Not through here. Not today."'); }; }
  if (d.auth === 'fate' && (r.last.fate ?? -1e9) + 3600 < t) { r.last.fate = t; return () => { heal(p, 6); circle(p.dimension, 'fate_burst', p.location, 1.2, 8, 1); psnd(p, 'cast_fate'); r.iframe = now() + 20; tell(p, '§dA thread that should have been cut was not.'); }; }
  for (const f of gear.cheat) { const w = f(p, r); if (w) return w; }
  if (carry(p, 'lantern_mourne') && (r.last.lantern ?? -1e9) + 12000 < t) { r.last.lantern = t; return () => { heal(p, 14); burst(p.dimension, 'death', up(p.location, 1), 3, .6); snd(p.dimension, 'cine_bell', p.location, .8); r.iframe = now() + 40; tell(p, '§2Mourne\'s lantern gutters. §7"Not tonight."'); }; }
}
// Melee --------------------------------------------------------------------------------------
const WEAPON = /^gs:(weapon_|divine_focus|celestial_blade|silence_edge|novice_staff|celestial_staff|tidecaller|anvilbreaker|hourblade|last_harvest|titancleaver|moonfang|sunpiercer|kingless_axe|winterspine|starcaller)/;
export const armed = p => WEAPON.test(mainhand(p) ?? '');
export const caster = id => /^gs:(weapon_|divine_focus|novice_staff|celestial_staff)/.test(id ?? '');
function melee(p, e, ev) { const d = data(p), r = run(p); if (!d.awake) return; let n = ev.damage + d.attr.might * .22 + d.level * .06; if (armed(p)) { const i = r.combo % 4; n *= [1, 1.05, 1.15, 1.6][i]; if (r.heavyT > now()) n *= 2; } if (r.form) n *= 1.3; n *= 1 + buffv(p, 'might', 0) + buffv(p, 'pact', 0); for (const f of gear.mult) n *= f(p, e);
  if (has(p, 'embrace')) { n *= 3; delete r.buff.embrace; system.run(() => { safe(() => p.removeEffect('invisibility')); ts(e, 1).silent = now() + 20; }); }
  ev.damage = n; system.run(() => { if (!e.isValid) return; energy(p, 2.5); ts(e, 1).hostile = now() + 600; number(p, up(e.location, isBoss(e) ? 3 : 1.9), `§f${Math.round(n)}`); if (d.auth) { burst(p.dimension, d.auth, mid(e)); procs(p, e, n, {}); } for (const f of gear.landed) safe(() => f(p, e, n, { blade: true })); snd(p.dimension, 'hit', e.location, .5, rnd(.9, 1.15)); }); }
/** Every swing with a divine weapon plays the next strike of the combo and cuts a cone in front of the player. */
export function swing(p) {
  const r = run(p), d = data(p), t = now(); if (!d.awake || r.scene || r.lock > t || !armed(p)) return; if (t - (r.swingT ?? -9) < 5) return; r.swingT = t; if (p.isSneaking && d.energy >= 8) return heavy(p);
  r.combo = t - r.comboT > 24 ? 0 : r.combo + 1; r.comboT = t; const i = r.combo % 4, a = d.auth ?? 'soul', dim = p.dimension; d.set.body && anim(p, 'p.atk' + (i + 1)); snd(dim, i % 2 ? 'swing2' : 'swing1', p.location, .55, .92 + i * .06);
  later(3, () => { arc(p, a, i); const reach = 3.2 + (i === 3 ? .8 : 0); let c = 0; for (const e of cone(p, reach, .45)) { if (c++ > 5) break; if ((ts(e)?.meleeT ?? 0) > t) continue; hit(p, e, i === 3 ? 4.2 : 2.4, { blade: true, kb: i === 3 ? 1.4 : .25, lift: i === 3 ? .4 : .12 }); burst(dim, a, mid(e)); snd(dim, 'hit', e.location, .4, rnd(.9, 1.2)); energy(p, 1.5); } });
}
export function cone(p, r, c = .5) { const f = flat(p.getViewDirection()); return foes(p, add(p.location, f, r * .5), r, 10).filter(e => dist2(e.location, p.location) < 1.3 || dot(f, flat(sub(e.location, p.location))) > c); }
/** The cut of each combo step: two level sweeps, a rising cut, and a cross that breaks the ground. */
function arc(p, a, i) {
  const f = flat(p.getViewDirection()), dim = p.dimension, o = up(p.location, 1.15), k = run(p).form ? 1.35 : 1, L = add(o, f, .5);
  if (i < 2) cut(dim, a, L, f, 2.9 * k, { flip: i === 1 }); else if (i === 2) cut(dim, a, add(up(o, .3), f, 1.1), f, 2.7 * k, { v: true }); else { cut(dim, a, add(up(o, .2), f, 1.6), f, 3 * k, { free: true, roll: 40 }); cut(dim, a, add(up(o, .2), f, 1.6), f, 3 * k, { free: true, roll: -40 }); impact(dim, a, add(p.location, f, 2.4), 2.4 * k, 1, { noscar: true }); }
  for (const g_ of gear.swing) safe(() => g_(p, L, f, i));
  if (run(p).form && data(p).rank >= 4) { const y = { ...L }; go(async () => { for (let j = 1; j <= 5; j++) { cut(dim, a, add(y, f, j * 1.7), f, 2.2 + j * .15, { life: .2, v: i === 2 }); for (const e of foes(p, add(y, f, j * 1.7), 1.9, 5)) if ((ts(e, 1).cutT ?? 0) < now()) { ts(e).cutT = now() + 8; hit(p, e, 2.2, { blade: true, kb: .3 }); } await wait(1); } }); } // in divine form every swing throws its edge forward
}
export function heavy(p) {
  const r = run(p), d = data(p), a = d.auth ?? 'soul', dim = p.dimension; if ((r.cd.heavy ?? 0) > now()) return; r.cd.heavy = now() + 24; energy(p, -8); r.lock = now() + 14; r.combo = 0; const alt = r.alt = !r.alt; d.set.body && anim(p, alt ? 'p.heavy1' : 'p.heavy2'); snd(dim, 'swing_heavy', p.location, .8);
  later(9, () => { r.heavyT = now() + 6; const c = add(p.location, flat(p.getViewDirection()), 2); impact(dim, a, c, 3.6, 2, { noscar: d.rank < 4 }); cut(dim, a, add(up(p.location, 1.4), flat(p.getViewDirection()), 1.4), p.getViewDirection(), 3.4, { v: true }); snd(dim, 'hit_heavy', c, .8); shakeNear(p, c, .22, .25); for (const e of foes(p, c, 3.6, 10)) { hit(p, e, 7.5, { blade: true, kb: 1.8, lift: .5 }); ts(e, 1).vuln = now() + 60; crack(e); } });
}
export const cracked = new Map(); /** boss stagger meter is fed by heavy hits and counters */ const crack = (e, n = 1) => cracked.get(e.id)?.(n);
export { crack as stagger };
export function shakeNear(p, pos, i, d = .4, r = 24) { for (const q of p.dimension.getPlayers({ location: pos, maxDistance: r })) if (data(q).set.shake) safe(() => q.camera.addShake({ intensity: Math.min(1, i), duration: d, type: 'Positional' })); }
function counter(p, by) {
  const d = data(p), r = run(p), a = d.auth ?? 'soul', dim = p.dimension; d.stats.parries++; touch(p); r.iframe = now() + 12; r.blockT = -99; energy(p, 18); snd(dim, 'parry', p.location); wrath(p, 12); punch(p, 10, .35); impact(dim, a, up(p.location, .2), 3.2, 1, { noscar: true }); ringb(dim, up(p.location, 1.2), 4, bright(a)); for (const e of foes(p, p.location, 8, 10)) eff(e, 'slowness', 24, 4); d.set.body && anim(p, 'p.counter'); remark(p, 'parry', 700);
  if (!alive(by)) return; const x = by; hit(p, x, 8, { blade: true, kb: 2.2, lift: .45 }); eff(x, 'slowness', 40, 4); ts(x, 1).vuln = now() + 80; crack(x, 3); onParry.forEach(f => f(p, x));
}
export const onParry = [], onDodge = [];
export function dodge(p) {
  const r = run(p), d = data(p), t = now(); if (!d.awake || r.scene || (r.cd.dodge ?? 0) > t || r.lock > t + 6 || d.energy < 8 || p.isFlying || p.getComponent('minecraft:riding')) return false; r.cd.dodge = t + 18; energy(p, -8); r.iframe = t + 9; r.dodgeT = t; const m = safe(() => p.inputInfo.getMovementVector(), { x: 0, y: 0 }), f = flat(p.getViewDirection()), rr = right(f);
  let dir = Math.hypot(m.x, m.y) > .1 ? norm(add(mul(f, m.y), rr, -m.x)) : mul(f, -1); const k = Math.abs(m.x) > Math.abs(m.y) ? (m.x > 0 ? 'l' : 'r') : m.y > .1 ? 'f' : 'b'; d.set.body && anim(p, 'p.dodge_' + k); const v = p.getVelocity(); p.applyImpulse(V(dir.x * 1.05 - v.x * .5, p.isOnGround ? .16 : .02, dir.z * 1.05 - v.z * .5));
  const a = d.auth ?? 'soul'; snd(p.dimension, 'dodge', p.location, .6); echo(p, a, 8); wave(p.dimension, a, p.location, 2.6); for (let i = 0; i < 4; i++) later(1 + i * 2, () => p.isValid && trail(p.dimension, a, up(p.location, .9))); d.stats.dodges++; r.blocking = false;
  for (const e of foes(p, p.location, 4, 4)) if ((ts(e)?.windup ?? 0) > t) { energy(p, 14); psnd(p, 'sys_tick', .8, 1.5); onDodge.forEach(q => q(p, e)); break; } return true;
}
/** Dodge: two quick sneaks. Block: keep sneaking with a divine weapon in hand. */
export function sneakInput(p, down) {
  const r = run(p), t = now(), touchMode = safe(() => p.inputInfo.lastInputModeUsed) === 'Touch'; if (down || touchMode) { if (t - r.tap <= (touchMode ? 11 : 8) && t - r.tap > 0) { r.tap = -99; if (dodge(p)) return; } r.tap = t; }
  if (down && armed(p) && data(p).awake) { r.blockT = t; r.blocking = true; later(5, () => { if (r.blocking && p.isValid && p.isSneaking && !r.scene) { data(p).set.body && anim(p, 'p.block', { controller: 'gs.block', stopExpression: '!query.is_sneaking' }); } }); } else if (!down) later(2, () => { if (p.isValid && !p.isSneaking) r.blocking = false; }); // sneak is a toggle on many touch layouts: the stance counts, not the finger
}
/** Shield ring in front of a blocking player, passive ticking effects: called every 10 ticks. */
export function passives(p, tick) {
  const d = data(p), r = run(p), a = d.auth, dim = p.dimension, t = now(); if (r.blocking && !p.isSneaking) r.blocking = false; if (r.blocking && armed(p)) { const f = flat(p.getViewDirection()); ringb(dim, add(up(p.location, 1.2), f, .9), 1.1, colOf(p)); }
  const v = p.getVelocity(); r.still = Math.hypot(v.x, v.z) < .03 ? (r.still ?? 0) + 10 : 0; r.hist.push({ l: { ...p.location }, h: hp(p).currentValue, e: d.energy, d: dim.id }); if (r.hist.length > 11) r.hist.shift();
  let reg = (d.awake ? 1.1 + d.rank * .22 + d.attr.spirit * .025 : 0) * (r.form ? .6 : 1); if (a === 'creation') reg *= 1.4; if (carry(p, 'ring_storms')) reg *= 1.25; if (has(p, 'banner')) reg *= 1.5; if (d.energy < maxEnergy(p) && !r.form) energy(p, reg); else if (d.energy < maxEnergy(p)) energy(p, reg);
  if (carry(p, 'ring_roots') && tick % 40 === 0) heal(p, 1);
  if (!a) return; if (a === 'fire') eff(p, 'fire_resistance', 60); if (a === 'water' && tick % 20 === 0 && (p.isInWater || safe(() => dim.getSkyLightLevel(p.location) > 14 && raining))) heal(p, 1); if (a === 'water') eff(p, 'water_breathing', 60);
  if (a === 'thunder' && tick % 60 === 0) { const l = foes(p, p.location, 6, 2 + (evo(p, 0) ? 2 : 0)); for (const e of l) { line(dim, 'thunder', up(p.location, 1.2), mid(e), .6); hit(p, e, 3, { dot: true }); if (evo(p, 1)) energy(p, 3); } if (l.length) snd(dim, 'hit_thunder', p.location, .35, 1.5); }
  if (a === 'nature' && tick % 40 === 0) { if (/grass|dirt|podzol|moss|mud|farmland/.test(safe(() => dim.getBlock(up(p.location, -.6))?.typeId) ?? '')) heal(p, 1); for (let i = 0; i < 6; i++) safe(() => { const b = dim.getBlock(V(p.location.x + irnd(-5, 5), p.location.y + irnd(-1, 1), p.location.z + irnd(-5, 5))), s = b?.permutation, gr = s?.getState('growth'); if (gr !== undefined && gr < 7) { b.setPermutation(s.withState('growth', Math.min(7, gr + 1))); part(dim, 'nature_trail', b.center()); } }); }
  if (a === 'darkness' && p.isSneaking && !r.blocking && safe(() => dim.getLightLevel(p.location) < 8)) { eff(p, 'invisibility', 30); buff(p, 'embrace', 30, 1); }
  if (a === 'earth' && r.still === 20) { circle(dim, 'earth_trail', p.location, .8, 6, .3); }
  if (a === 'creation' && tick % 300 === 0 && r.ward <= 0) { ward(p, 4 + d.level * .15, 400); part(dim, 'creation_burst', up(p.location, 1)); } if (a === 'time' && (p.isSprinting)) aura(dim, 'time', up(p.location, .8));
}
export let raining = false; export const setRain = v => { raining = v; };
/** Mid-range summons shared by several authorities. They leave on their own and never outlive their summoner's visit. */
export function summon(p, type, pos, ticks, o = {}) { try { const e = p.dimension.spawnEntity('gs:' + type, pos, { initialRotation: p.getRotation().y }); safe(() => e.getComponent('minecraft:tameable')?.tame(p)); e.nameTag = o.name ?? ''; eff(e, 'strength', ticks, Math.min(6, Math.floor(data(p).level / 9) + (o.str ?? 0))); eff(e, 'resistance', ticks, Math.min(2, Math.floor(data(p).rank / 4))); if (o.speed) eff(e, 'speed', ticks, o.speed); run(p).summons = (run(p).summons ?? []).filter(x => x.isValid); run(p).summons.push(e); while (run(p).summons.length > 6) { const x = run(p).summons.shift(); safe(() => x.remove()); } later(ticks, () => { if (e.isValid) { burst(e.dimension, o.auth ?? authOf(p) ?? 'soul', mid(e)); e.remove(); } }); return e; } catch (x) { log('summon', x); } }
export function dismiss(p) { for (const e of run(p).summons ?? []) safe(() => e.isValid && e.remove()); }
