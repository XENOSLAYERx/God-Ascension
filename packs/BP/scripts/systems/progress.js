// Levels, attributes, authorities, ranks, titles.
import { world, ItemStack, ItemLockMode } from '@minecraft/server';
import { data, run, touch, wget, wset } from '../core/store.js';
import { toast, remark, say, g } from '../core/text.js';
import { safe, later, up, burst, wave, bright, circle, flash, part, psnd, clamp, now, pick, go, wait } from '../core/util.js';
import { play, ask } from './cinematic.js';
import { AUTH, RANK_TITLES, GODS } from '../data/content.js';
import { RANKS, TITLES } from '../data/ranks.js';
import { UNLOCK, unlocked } from '../abilities/index.js';
import { maxEnergy, eff, energy } from './combat.js';
export const need = l => Math.round(38 + l * 17 + l ** 1.75 * 1.6);
export const CAP = 80;
export const rankName = d => `${RANK_TITLES[d.rank - 1][1]}${RANK_TITLES[d.rank - 1][0]}`;
export const events = { rank: [], level: [], authority: [] };
export function give(p, id, n = 1, o = {}) {
  try { const s = new ItemStack(id.includes(':') ? id : 'gs:' + id, 1); let left = n; const m = s.maxAmount; while (left > 0) { const q = new ItemStack(s.typeId, Math.min(m, left)); left -= q.amount; if (o.keep) q.keepOnDeath = true; if (o.lore) q.setLore(o.lore); if (o.name) q.nameTag = o.name; const rest = p.getComponent('minecraft:inventory').container.addItem(q); if (rest) p.dimension.spawnItem(rest, p.location); } run(p).inv = null; return true; } catch (e) { console.warn('[GS] give ' + id + ' ' + e); return false; }
}
export function count(p, id) { let n = 0; const c = p.getComponent('minecraft:inventory').container; for (let i = 0; i < c.size; i++) { const s = c.getItem(i); if (s?.typeId === (id.includes(':') ? id : 'gs:' + id)) n += s.amount; } return n; }
export function take(p, id, n) { if (count(p, id) < n) return false; const t = id.includes(':') ? id : 'gs:' + id, c = p.getComponent('minecraft:inventory').container; for (let i = 0; i < c.size && n > 0; i++) { const s = c.getItem(i); if (s?.typeId !== t) continue; const k = Math.min(n, s.amount); n -= k; if (k === s.amount) c.setItem(i); else { s.amount -= k; c.setItem(i, s); } } run(p).inv = null; return true; }
export function essence(p, n) { const d = data(p); d.essence = Math.max(0, Math.round((d.essence + n) * 10) / 10); touch(p); }
export function addXp(p, n) {
  const d = data(p); if (!d.awake && d.level >= 3) return; if (d.level >= CAP) return; d.xp += Math.round(n); const l0 = d.level, had = d.auth ? unlocked(p).length : 0;
  while (d.level < CAP && d.xp >= need(d.level)) { d.xp -= need(d.level); d.level++; d.pts += 2; } touch(p);
  if (d.level > l0) { toast(p, 'level', `Level ${d.level}`, `§7+${(d.level - l0) * 2} attribute points`); wave(p.dimension, d.auth ?? 'soul', p.location, 7); vitals(p); energy(p, 40); announce(p, had); events.level.forEach(f => safe(() => f(p, d.level))); }
  rankReady(p);
}
/** Tells the player exactly which ability just opened. */
export function announce(p, had) { const d = data(p); if (!d.auth) return; const l = unlocked(p); for (let i = had; i < l.length; i++) toast(p, 'skill', l[i].name, `§7${l[i].desc.length > 60 ? l[i].desc.slice(0, 58) + '…' : l[i].desc}`); }
export function vitals(p) { const d = data(p), extra = d.attr.vitality * .5 + (d.rank - 1) * 2, a = Math.floor(extra / 4) - 1; const cur = p.getEffect('health_boost'); if (a >= 0) { if (!cur || cur.amplifier !== a || cur.duration < 4000) safe(() => p.addEffect('health_boost', 19999999, { amplifier: Math.min(24, a), showParticles: false })); } else if (cur && d.awake) safe(() => p.removeEffect('health_boost')); const s = Math.floor(d.attr.swiftness / 12) - 1; if (s >= 0) eff(p, 'speed', 400, Math.min(2, s)); }
export function spend(p, k, n = 1) { const d = data(p); n = Math.min(n, d.pts, 60 - d.attr[k]); if (n <= 0) return false; d.pts -= n; d.attr[k] += n; touch(p); vitals(p); psnd(p, 'sys_tick', .7, 1.3); return true; }
export function respec(p) { const d = data(p); if (d.essence < 40) return false; essence(p, -40); for (const k in d.attr) { d.pts += d.attr[k]; d.attr[k] = 0; } touch(p); vitals(p); return true; }
export function title(p, id) { const d = data(p); if (!TITLES[id] || d.titles.includes(id)) return; d.titles.push(id); touch(p); toast(p, 'legend', 'New title', `${TITLES[id][1]}${TITLES[id][0]}`); }
export function nametag(p) { const d = data(p); if (!d.awake) { p.nameTag = p.name; return; } const t = TITLES[d.title] ?? TITLES.mortal; p.nameTag = `${rankName(d)}§r\n${p.name}\n${t[1]}${t[0]}`; }
// Authorities ------------------------------------------------------------------------------
const W = { common: 60, rare: 30, legendary: 10 };
/** Three resonances to choose from: always at least one rare or better, none already held by you. Resonances another player chose are less likely. */
export function resonances(p) { const d = data(p), held = wget('held', {}), pool = Object.keys(AUTH).filter(a => !d.auths[a]), out = []; const w = a => W[AUTH[a].tier] / (['common'].includes(AUTH[a].tier) ? 8 : AUTH[a].tier === 'rare' ? 6 : 2) * (held[a] && held[a] !== p.name ? .25 : 1); while (out.length < 3 && pool.length) { const c = out.length === 2 && out.every(a => AUTH[a].tier === 'common') ? pool.filter(a => AUTH[a].tier !== 'common') : pool; let r = Math.random() * c.reduce((s, a) => s + w(a), 0), k = c.find(a => (r -= w(a)) <= 0) ?? c[0]; out.push(k); pool.splice(pool.indexOf(k), 1); } return out; }
export function grant(p, a) {
  const d = data(p); d.auths[a] ??= { uses: 0, trial: 0, n: 0 }; d.auth = a; run(p).sel = 0; const h = wget('held', {}); h[a] = p.name; wset('held', h); touch(p); toast(p, 'authority', `Authority of ${AUTH[a].name}`, `§7${AUTH[a].passive[0]}: ${AUTH[a].passive[1]}`); announce(p, 0);
  burst(p.dimension, a, up(p.location, 1), 3, .6); events.authority.forEach(f => safe(() => f(p, a))); nametag(p);
}
export async function switchAuth(p, a) { const d = data(p), r = run(p); if (!d.auths[a] || d.auth === a || r.form || (r.last.sw ?? -1e9) + 100 > now()) return false; r.last.sw = now(); d.auth = a; r.sel = 0; touch(p); burst(p.dimension, a, up(p.location, 1), 3, .6); wave(p.dimension, a, p.location, 8); psnd(p, 'cast_' + a, .8); return true; }
// Ranks --------------------------------------------------------------------------------------
export const reqs = d => RANKS[d.rank + 1]?.req.map(([t, f, n]) => ({ t, ok: safe(() => f(d), false), n: safe(() => n(d), [0, 1]) })) ?? [];
export const canAscend = d => d.rank < 10 && d.awake && reqs(d).every(r => r.ok);
export function rankReady(p) { const d = data(p), r = run(p); if (d.awake && canAscend(d) && d.seen.ready !== d.rank) { d.seen.ready = d.rank; touch(p); toast(p, 'rank', 'Ascension is possible', '§7Open the System and choose Ascend'); say(p, 'Every condition for your next rank has been met. Open the System when you are somewhere you would not mind being looked at.', true); } }
export async function ascend(p, force) {
  const d = data(p); if (!force && !canAscend(d) || d.rank >= 10) return false; const n = d.rank + 1, had = d.auth ? unlocked(p).length : 0;
  d.rank = n; d.seen.ready = 0; touch(p); // recorded first: a disconnect during the scene cannot lose the rank
  await play(p, 'rank_' + n, { n }); if (!p.isValid) return true; toast(p, 'rank', rankName(d), RANKS[n].gives.map(x => `§7${x}`).slice(0, 2).join('  §8•  ')); announce(p, had); vitals(p); nametag(p); energy(p, 999); later(20, () => { const h = p.getComponent('minecraft:health'); h.setCurrentValue(h.effectiveMax); });
  if (n === 10) title(p, 'creator'); for (const q of world.getAllPlayers()) if (q.id !== p.id) q.sendMessage(`§8» §f${p.name} §7has become ${rankName(d)}§7.`); events.rank.forEach(f => safe(() => f(p, n))); return true;
}
/** The two items every save must always have. Called on spawn, so losing them is impossible. */
export function kit(p) { const d = data(p); if (d.intro && !count(p, 'system_interface')) give(p, 'system_interface', 1, { keep: true }); if (d.awake && !count(p, 'divine_focus')) give(p, 'divine_focus', 1, { keep: true }); if (d.realm && !count(p, 'realm_key')) give(p, 'realm_key', 1, { keep: true }); }
