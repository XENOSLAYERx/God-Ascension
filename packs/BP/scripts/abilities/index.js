// The casting pipeline: checks, startup, main action, recovery, cooldown. One path for all 96 abilities.
import { REG } from './kit.js'; import './elemental.js'; import './mortal.js'; import './mystic.js'; import './primal.js';
import { V, add, up, now, go, wait, later, safe, anim, sigil, snd, psnd, aura, circle, bright, dirOf, flat, polar, burst, log, mul, right } from '../core/util.js';
import { data, run, touch, has } from '../core/store.js';
import { impact, swirl, gather, avatar, heavens, punch, glow, pillar, halo as haloAt, light } from '../core/vfx.js';
import { foes, aim, evo, energy, carry, maxEnergy, isBoss, shakeNear, ts, wrath, overdrive } from '../systems/combat.js';
import { remark, g, bar, drawn, n2, slot, cleanText } from '../core/text.js';
import { AUTH } from '../data/content.js';
export const AB = {}; for (const k in AUTH) for (const b of AUTH[k].ab) AB[b.id] = { ...b, auth: k, ult: b.key === 'ult', i: AUTH[k].ab.indexOf(b) };
export const registered = () => Object.keys(REG);
/** Unlock conditions, in order: the first is given with the authority itself. */
export const UNLOCK = [{ t: 'With the authority', f: () => true }, { t: 'Level 5', f: d => d.level >= 5 }, { t: 'Rank: Demigod', f: d => d.rank >= 3 }, { t: 'Rank: Lesser God', f: d => d.rank >= 4 }, { t: 'Level 24', f: d => d.level >= 24 }, { t: 'Rank: God', f: d => d.rank >= 5 }];
export const unlocked = (p, auth = data(p).auth) => auth ? AUTH[auth].ab.filter((b, i) => UNLOCK[i].f(data(p))) : [];
export const selected = p => { const l = unlocked(p), r = run(p); if (!l.length) return; r.sel = ((r.sel % l.length) + l.length) % l.length; return AB[l[r.sel].id]; };
export function cycle(p, n = 1) { const l = unlocked(p); if (!l.length) return; run(p).sel += n; const b = selected(p); psnd(p, 'sys_tick', .5, 1.2); run(p).selT = now() + 40; return b; }
export const cdLeft = (p, id) => Math.max(0, (run(p).cd[id] ?? 0) - now());
const deny = (p, m) => { const r = run(p); if ((r.denyT ?? 0) < now()) { r.denyT = now() + 12; psnd(p, 'sys_deny', .4); r.msg = { t: now() + 24, m }; } return false; };
export function cast(p, id) {
  const b = AB[id], d = data(p), r = run(p); if (!b || r.scene || !d.awake) return false; if (b.auth !== d.auth) return deny(p, `§7This sigil answers to §f${AUTH[b.auth].name}`); if (!UNLOCK[b.i].f(d)) return deny(p, `${g('lock')} §7${UNLOCK[b.i].t}`);
  if (r.lock > now()) return false; const left = cdLeft(p, id); if (left > 0) return deny(p, `§7${b.name} §f${(left / 20).toFixed(1)}s`);
  let cost = b.cost * (d.auth === 'space' && evo(p, 1) && ['step', 'portal', 'fold'].includes(b.key) ? .5 : 1) * (has(p, 'overdrive') || (r.wrath ?? 0) >= 100 ? 0 : 1); if (d.energy < cost) { remark(p, 'noenergy'); return deny(p, `${g('energy')} §cNot enough energy`); }
  const a = b.auth, dim = p.dimension, target = aim(p, 28), haste = has(p, 'haste') ? .5 : 1; energy(p, -cost); let cd = b.cd * 20 * (1 - Math.min(.35, d.attr.swiftness * .005)); if (a === 'time') cd *= .82; if (carry(p, 'ring_hours')) cd *= .9; if (r.form) cd *= .8; if (!has(p, 'overdrive') && (r.wrath ?? 0) >= 100) overdrive(p); if (has(p, 'overdrive')) cd *= b.ult ? .6 : .35; else wrath(p, b.ult ? 0 : 4); if (b.auth === 'space' && evo(p, 1) && b.key === 'portal') cd *= .5; r.cd[id] = now() + cd;
  const wind = Math.max(2, Math.round(b.wind * haste)), rec = Math.round(b.rec * haste); r.lock = now() + wind + rec; if (r.form || d.auths[a].uses >= 0) { d.auths[a].uses++; } d.stats.casts++; touch(p); casts.forEach(f => safe(() => f(p, b)));
  if (d.set.body) anim(p, 'cast.' + id, { controller: 'gs.cast' }); snd(dim, 'cast_' + a, p.location, b.ult ? 1 : .75, b.ult ? .8 : 1); sigil(dim, a, up(p.location, .05), b.ult ? 6 : 2.4, (wind + rec) / 20 + .4); if (!b.ult) haloAt(dim, a, up(p.location, 1.1), 1.7);
  go(async () => {
    if (b.ult) { snd(dim, 'ult_charge', p.location, .9); ultCam(p, wind); heavens(dim, a, p.location, wind + 110); avatar(p, a, { size: 7.5, life: wind + 46, anim: 'cast.' + id }); gather(dim, a, () => p.isValid && up(p.location, 1.4), wind, 9); later(6, () => p.isValid && sigil(dim, a, up(p.location, 4.6), 3, wind / 20 + .5)); later(wind, () => { if (!p.isValid) return; punch(p, 20, .7); pillar(dim, a, p.location, 1.5, 40, .7); }); r.safeT = Math.max(r.safeT ?? 0, now() + wind + 6); for (let i = 0; i < wind; i += 4) later(1 + i, () => { circle(dim, a + '_trail', p.location, 3.4 - i / wind * 2.4, 7, .2 + i * .06); aura(dim, a, up(p.location, 1)); }); }
    else { for (let i = 0; i < wind; i += 3) later(1 + i, () => { if (!p.isValid) return; const q = up(add(p.location, flat(p.getViewDirection()), .7), 1.4); aura(dim, a, q); glow(dim, a, q, .5 + i / wind * .9, .2); }); later(1, () => p.isValid && swirl(dim, a, up(add(p.location, flat(p.getViewDirection()), .8), 1.4), 1, wind / 20 + .1)); }
    await wait(wind); if (!p.isValid || (p.getComponent('minecraft:health')?.currentValue ?? 0) <= 0) return; if (target?.isValid && isBoss(target)) ts(target, 1);
    const c = { p, dim, a, at: { ...p.location }, dir: p.getViewDirection(), t: target?.isValid ? target : aim(p, 28), id };
    try { const res = await REG[id](c); if (res === false) { energy(p, cost); r.cd[id] = now() + 12; r.msg = { t: now() + 24, m: '§7No target' }; psnd(p, 'sys_deny', .3); } } catch (e) { log('ability ' + id, e); }
  }); return true;
}
export const casts = [];
/** Short third-person framing for ultimates. Movement is never locked and the camera always returns by itself. */
function ultCam(p, wind) {
  const d = data(p), r = run(p); if (!d.set.combatcam || d.set.cine === 'off') return; const y = p.getRotation().y, f = dirOf(y), o = p.location, crowd = s => foes(p, add(add(o, f, 6), right(f), s * 3), 4, 4).length, rr = mul(right(f), crowd(1) > crowd(-1) ? -1 : 1), lift = Math.min(crowd(1), crowd(-1)) ? 2.6 : 0, a = add(add(up(o, .9 + lift), f, 5.8), rr, 3.4), b = add(add(up(o, 4.2), f, -6.5), rr, -2);
  safe(() => p.camera.setCamera('minecraft:free', { location: a, facingLocation: add(up(o, 5.2), f, -3) })); later(2, () => p.camera.setCamera('minecraft:free', { location: add(add(a, rr, -1.6), f, .8), facingLocation: add(up(o, 5.8), f, -3), easeOptions: { easeTime: wind / 20 * .55, easeType: 'OutSine' } }));
  later(wind * .6, () => p.isValid && !r.scene && p.camera.setCamera('minecraft:free', { location: b, facingLocation: add(up(o, 2), f, 5), easeOptions: { easeTime: wind / 20 * .5, easeType: 'InOutCubic' } })); later(wind + 14, () => { if (p.isValid && !r.scene) p.camera.clear(); });
}
/** Combat HUD on the action bar: energy, the ability row, and cooldowns. */
export function hud(p) {
  const d = data(p), r = run(p); if (!d.awake || !d.set.hud || r.scene || r.menu) return; const t = now(), held = r.casterHeld, l = unlocked(p), full = d.energy >= maxEnergy(p) - .5; if (!held && full && !r.form && !(r.msg?.t > t)) { if (r.hudOn) { r.hudOn = false; safe(() => p.onScreenDisplay.setActionBar(' ')); } return; }
  r.hudOn = true; const b = selected(p), od = has(p, 'overdrive'), msg = r.msg?.t > t ? r.msg.m + '\n' : ''; let s;
  if (drawn(p)) {
    const w = r.wrath > 0 && d.auth ? n2(od ? 10 : Math.min(10, Math.floor(r.wrath / 10))) : '', on = held && b, A = d.auth ? AUTH[d.auth].ab : [], state = i => { const x = A[i], k = l.indexOf(x), v = k < 0 ? 0 : (cdLeft(p, x.id) > 0 ? 2 : 1) + (k === r.sel ? 2 : 0); if (!x) return ''; const dot = `${v === 0 ? '§8' : v % 2 ? (x.key === 'ult' ? '§6' : '§b') : '§7'}•`; return v > 2 ? `§f‹${dot}§f›` : ` ${dot} `; }, L = on ? cdLeft(p, b.id) : 0, X = [];
    if (on) X.push(`${AUTH[d.auth].code}§l${b.name}§r ${L > 0 ? `§7${(L / 20).toFixed(1)}s` : d.energy < b.cost ? '§c' + b.cost : '§f' + b.cost}`); if (od) X.push('§6§lOVERDRIVE§r'); else if (r.wrath >= 100) X.push('§6§lWRATH READY§r'); if (r.ward > 0 && r.wardT > t) X.push(`§7Ward §f${Math.ceil(r.ward)}`); if (r.form) X.push(`§7Form §e${Math.ceil((r.form.until - t) / 20)}s`);
    s = `gs_h${n2(Math.round(20 * Math.min(1, d.energy / maxEnergy(p))))}_${w ? `gs_w${w}_` : 'gs_wx1_'}${on ? slot(b.id) : 'gs_wx2_'}${cleanText(msg + X.join('   '))}${on ? `\n§l${[0, 1, 2, 3, 4, 5].map(state).join('')}` : ''}`.trimEnd();
  } else {
    s = msg; if (held && b) { const L = cdLeft(p, b.id); s += `${AUTH[d.auth].code}§l${b.name}§r ${L > 0 ? `§8${(L / 20).toFixed(1)}s` : d.energy < b.cost ? '§c' + b.cost : '§7' + b.cost}\n`; s += l.map((x, i) => { const cd = cdLeft(p, x.id); return `${i === r.sel ? '§f»' : '§8'}${cd > 0 ? '§8' + Math.ceil(cd / 20) : x.key === 'ult' ? '§6★' : '§b◆'}${i === r.sel ? '§f«' : ''}`; }).join(' §r') + '\n'; }
    if (r.wrath > 0 && d.auth) s += od ? '§6§lOVERDRIVE§r ' : r.wrath >= 100 ? '§6§lWRATH READY§r ' : `§6${'▮'.repeat(Math.floor(r.wrath / 20))}§8${'▮'.repeat(5 - Math.floor(r.wrath / 20))} `; s += `§r${g('energy')}${bar(d.energy, maxEnergy(p), 'be', 10)} §b${Math.floor(d.energy)}`; if (r.ward > 0 && r.wardT > t) s += ` ${g('shield')}§f${Math.ceil(r.ward)}`; if (r.form) s += ` ${g('star')}§e${Math.ceil((r.form.until - t) / 20)}`;
  }
  if (s !== r.hudS || t - (r.hudT ?? 0) > 30) { r.hudS = s; r.hudT = t; safe(() => p.onScreenDisplay.setActionBar(s)); }
}
