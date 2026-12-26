// Divine transformation (offhand regalia, aura, movement animations) and flight.
import { ItemStack, EquipmentSlot, ItemLockMode } from '@minecraft/server';
import { V, add, sub, up, now, go, wait, later, safe, anim, snd, psnd, burst, wave, sigil, aura, trail, circle, polar, flat, right, clamp, log, TAU, bright, flash } from '../core/util.js';
import { data, run, touch, has } from '../core/store.js';
import { say, remark, g, toast } from '../core/text.js';
import { AUTH } from '../data/content.js';
import { energy, eff, area, shakeNear, foes, hit } from './combat.js';
import { play } from './cinematic.js';
import { REALM } from '../core/util.js';
const equip = p => p.getComponent('minecraft:equippable'), inv = p => p.getComponent('minecraft:inventory').container;
/** Removes every regalia item. Runs on join, respawn and at the end of each form, so none can leak into chests or drops. */
export function strip(p) { safe(() => { if (equip(p).getEquipment(EquipmentSlot.Offhand)?.typeId.startsWith('gs:regalia_')) equip(p).setEquipment(EquipmentSlot.Offhand); }); safe(() => { const c = inv(p); for (let i = 0; i < c.size; i++) if (c.getItem(i)?.typeId.startsWith('gs:regalia_')) c.setItem(i); }); }
function wear(p, a) {
  const e = equip(p), old = e.getEquipment(EquipmentSlot.Offhand), r = run(p); r.off = null;
  if (old && !old.typeId.startsWith('gs:regalia_')) { const c = inv(p); let s = -1; for (let i = c.size - 1; i >= 0; i--) if (!c.getItem(i)) { s = i; break; } if (s >= 0) { c.setItem(s, old); r.off = { s, id: old.typeId, n: old.amount }; } else { p.dimension.spawnItem(old, p.location); p.sendMessage('§7Your offhand item was placed at your feet.'); } }
  const it = new ItemStack('gs:regalia_' + a, 1); it.lockMode = ItemLockMode.slot; it.keepOnDeath = true; e.setEquipment(EquipmentSlot.Offhand, it);
}
function unwear(p) { const r = run(p); strip(p); if (r.off) safe(() => { const c = inv(p), s = c.getItem(r.off.s); if (s?.typeId === r.off.id && s.amount === r.off.n && !equip(p).getEquipment(EquipmentSlot.Offhand)) { equip(p).setEquipment(EquipmentSlot.Offhand, s); c.setItem(r.off.s); } }); r.off = null; }
export const formTime = d => d.rank >= 9 ? 1e9 : (30 + d.rank * 6) * 20;
export const formed = []; // called each time a transformation completes
export async function transform(p) {
  const d = data(p), r = run(p), a = d.auth; if (r.form) return revert(p); if (!a || d.rank < 3) { p.sendMessage(`${g('lock')} §7Transformation opens at the rank of §aDemigod§7.`); psnd(p, 'sys_deny', .5); return false; }
  if (r.scene || r.lock > now()) return false; if ((r.cd.form ?? 0) > now()) { p.sendMessage(`§7Your form is still settling: §f${Math.ceil((r.cd.form - now()) / 20)}s`); psnd(p, 'sys_deny', .5); return false; } if (d.energy < 40) { remark(p, 'noenergy'); psnd(p, 'sys_deny', .5); return false; }
  energy(p, -30); d.stats.transforms++; d.auths[a].worn = 1; touch(p); r.lock = now() + 70; r.safeT = now() + 74; const first = !d.seen.form; if (first) { d.seen.form = 1; r.lock = 0; await play(p, 'first_form', { a }); if (!p.isValid) return; }
  else { d.set.body && anim(p, 'transform.' + a, { controller: 'gs.cast' }); snd(p.dimension, 'transform_on', p.location); sigil(p.dimension, a, p.location, 5, 4); for (let i = 0; i < 12; i++) later(2 + i * 3, () => { if (!p.isValid) return; circle(p.dimension, a + '_trail', p.location, 3.2 - i * .24, 8, .2 + i * .16); aura(p.dimension, a, up(p.location, 1)); }); await wait(42); if (!p.isValid || (p.getComponent('minecraft:health')?.currentValue ?? 0) <= 0) return; }
  safe(() => wear(p, a)); r.form = { a, until: now() + formTime(d), t0: now() }; r.moveS = ''; burst(p.dimension, a, up(p.location, 1.2), 5, 1); wave(p.dimension, a, p.location, 18); flash(p.dimension, up(p.location, 1.2), 9, bright(a)); snd(p.dimension, 'cast_' + a, p.location, 1, .8); shakeNear(p, p.location, .5, .5); area(p, p.location, 6, 10, { kb: 2, lift: .4 }); remark(p, 'transform', 1200); formed.forEach(f => safe(() => f(p))); if (!first) later(8, () => p.isValid && p.sendMessage(`${AUTH[a].code}§l${AUTH[a].form[0]}`)); return true;
}
export function revert(p, quiet) { const r = run(p); if (!r.form) return; const a = r.form.a; r.form = null; r.moveS = ''; r.cd.form = now() + 400; safe(() => unwear(p)); if (!quiet) { snd(p.dimension, 'transform_off', p.location, .8); burst(p.dimension, a, up(p.location, 1), 3, .6); } return false; }
/** Every 5 ticks: aura and locomotion clips while transformed. Clips stop by themselves the moment the regalia is gone. */
export function formTick(p, t) {
  const r = run(p), d = data(p); if (!r.form) return; const a = r.form.a; if (now() > r.form.until || d.auth !== a) return revert(p); if (equip(p).getEquipment(EquipmentSlot.Offhand)?.typeId !== 'gs:regalia_' + a) safe(() => wear(p, a));
  const v = p.getVelocity(), sp = Math.hypot(v.x, v.z), st = r.fly ? (sp > .25 ? 'p.fly' : 'p.hover') : !p.isOnGround ? r.moveS : p.isSprinting ? 'p.run_divine' : sp > .06 ? 'p.walk_divine' : 'p.float_idle';
  if (t % 10 === 0) { aura(p.dimension, a, add(up(p.location, .9), v, -2)); if (st === 'p.run_divine' || r.fly) trail(p.dimension, a, up(p.location, .4)); }
  if (st !== r.moveS && !r.scene && r.lock < now() && !p.isSneaking && !p.isSwimming && !p.isGliding) { r.moveS = st; const gone = `!query.is_item_name_any('slot.weapon.offhand', 'gs:regalia_${a}')`; const stop = { 'p.fly': 'query.is_on_ground', 'p.hover': 'query.is_on_ground', 'p.run_divine': '!query.is_sprinting', 'p.walk_divine': 'query.modified_move_speed < 0.04 || query.is_sprinting', 'p.float_idle': 'query.modified_move_speed > 0.08 || query.is_sneaking' }[st]; if (stop && d.set.body) anim(p, st, { controller: 'gs.move', stopExpression: `${stop} || ${gone}` }); }
}
// Flight: jump twice at rank God. Look to steer, jump to rise, sneak to land -------------------------
export function jumpInput(p, down) { const r = run(p), d = data(p); if (!down || r.scene || d.rank < 5 || !d.set.fly || p.isFlying || p.isInWater || p.getGameMode() === 'Creative' || p.getGameMode() === 'Spectator') return; const t = now(); if (r.fly) return; if (t - (r.jumpT ?? -99) < 9 && !p.isOnGround) { if (d.energy < 6) return remark(p, 'noenergy'); r.fly = { t0: t }; snd(p.dimension, 'dodge', p.location, .6, .7); wave(p.dimension, d.auth ?? 'light', p.location, 5); d.set.body && anim(p, 'p.hover', { controller: 'gs.move', stopExpression: 'query.is_on_ground' }); } r.jumpT = t; }
export function land(p) { const r = run(p); if (!r.fly) return; r.fly = null; r.nofall = now() + 100; r.moveS = ''; safe(() => p.addEffect('slow_falling', 30, { showParticles: false })); }
export function flyTick(p) {
  const r = run(p); if (!r.fly) return; const d = data(p), age = now() - r.fly.t0; if (r.scene || p.isInWater || (p.isOnGround && age > 6) || d.energy <= 0) { if (p.isOnGround && age > 6) { d.set.body && anim(p, 'p.land'); wave(p.dimension, d.auth ?? 'light', p.location, 4); } return land(p); }
  if (d.rank < 7 && p.dimension.id !== REALM) energy(p, -.16); const m = safe(() => p.inputInfo.getMovementVector(), { x: 0, y: 0 }), dir = p.getViewDirection(), f = flat(dir), rr = right(f), k = (p.isSprinting ? .85 : .5) + (r.form ? .12 : 0) + d.attr.swiftness * .003;
  const jump = safe(() => p.inputInfo.getButtonState('Jump')) === 'Pressed', w = V((f.x * m.y - rr.x * m.x) * k, m.y > .3 ? dir.y * k * .9 : 0, (f.z * m.y - rr.z * m.x) * k); if (jump && age > 5) w.y = .38; else if (p.isSneaking) w.y = -.45; const v = p.getVelocity(); safe(() => p.applyImpulse(V(clamp((w.x - v.x) * .35, -.4, .4), clamp((w.y - v.y) * .5 + .04, -.5, .5), clamp((w.z - v.z) * .35, -.4, .4)))); r.nofall = now() + 20; if (now() % 4 === 0) trail(p.dimension, d.auth ?? 'light', add(p.location, v, -1));
}
/** Which side the strafe input points to is defined once here for both flight and dodge. */
