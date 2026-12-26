// The Divine Forge: relics, rings and gear, with an animation at the anvil instead of a crafting grid.
import { ActionFormData } from '@minecraft/server-ui';
import { ItemStack } from '@minecraft/server';
import { up, add, V, wait, burst, wave, flash, psnd, snd, fx, drop, resize, anim, groundAt } from '../core/util.js';
import { data, run } from '../core/store.js';
import { g, toast } from '../core/text.js';
import { show } from './cinematic.js';
import { count, take, give, essence } from './progress.js';
import { blv } from './realm.js';
const V_ = 'minecraft:';
/** [item, name, forge level, essence, materials, what it does] */
export const FORGE = [
  ['ring_embers', 'Ring of Embers', 1, 20, { god_core: 1, celestial_ingot: 4, [V_ + 'blaze_powder']: 4 }, 'Your blows sometimes set enemies alight.'], ['ring_roots', 'Ring of Roots', 1, 20, { god_core: 1, celestial_ingot: 4, [V_ + 'emerald']: 2 }, 'You heal slowly, always.'], ['ring_storms', 'Ring of Storms', 1, 30, { god_core: 1, celestial_ingot: 6, [V_ + 'copper_ingot']: 8 }, 'Energy returns 25% faster.'], ['ring_hours', 'Ring of Hours', 2, 45, { god_core: 2, celestial_ingot: 8, [V_ + 'clock']: 1 }, 'Abilities recharge 10% faster.'],
  ['celestial_blade', 'Celestial Blade', 1, 10, { celestial_ingot: 5 }, 'A blade that remembers combos.'], ['celestial_staff', 'Celestial Staff', 1, 10, { celestial_ingot: 5, starsilk: 1 }, 'Casts for less, and further.'], ['celestial_helmet', 'Celestial Helm', 2, 12, { celestial_ingot: 5, starsilk: 1 }, 'Armour of the heavens.'], ['celestial_chestplate', 'Celestial Plate', 2, 20, { celestial_ingot: 8, starsilk: 1 }, 'Armour of the heavens.'], ['celestial_leggings', 'Celestial Greaves', 2, 16, { celestial_ingot: 7, starsilk: 1 }, 'Armour of the heavens.'], ['celestial_boots', 'Celestial Boots', 2, 12, { celestial_ingot: 4, starsilk: 1 }, 'Armour of the heavens.'],
  ['silence_edge', 'Edge of Silence', 3, 60, { god_core: 2, silence_fragment: 24 }, 'It does not make a sound.'], ['silence_helmet', 'Silent Hood', 3, 40, { god_core: 1, silence_fragment: 16 }, 'Armour that nobody hears.'], ['silence_chestplate', 'Silent Mantle', 3, 60, { god_core: 1, silence_fragment: 24 }, 'Armour that nobody hears.'], ['silence_leggings', 'Silent Greaves', 3, 50, { god_core: 1, silence_fragment: 20 }, 'Armour that nobody hears.'], ['silence_boots', 'Silent Steps', 3, 40, { god_core: 1, silence_fragment: 14 }, 'Armour that nobody hears.'],
  ['divine_nectar', 'Divine Nectar ×2', 1, 4, { essence_shard: 2, [V_ + 'honey_bottle']: 1 }, 'Drink: 60 energy and a little health.', 2],
];
const nice = i => ({ god_core: 'God Core', celestial_ingot: 'Celestial Ingot', starsilk: 'Starsilk', silence_fragment: 'Silence Fragment', essence_shard: 'Essence Shard' })[i] ?? i.replace(V_, '').replace(/_/g, ' ');
export async function forgeMenu(p) {
  const d = data(p), here = Math.max(1, blv(d, 'forge')); while (p.isValid) {
    const f = new ActionFormData().title(`${g('gear')} Divine Forge ${here > 1 ? '§b' + 'I'.repeat(here) : ''}`).body(`§7Essence: §b${Math.floor(d.essence)}\n§8Shards can be melted into Essence here.`); f.button(`Melt shards into Essence\n§8You carry ${count(p, 'essence_shard')}`, 'textures/gs/ui/authority'); const can = x => x[2] <= here && d.essence >= x[3] && Object.entries(x[4]).every(([k, n]) => count(p, k) >= n);
    for (const x of FORGE) f.button(`${x[2] > here ? '§8' + g('lock') : can(x) ? '§a' : '§7'}${x[1]}\n§8${x[2] > here ? `Forge level ${x[2]}` : `${x[3]} Essence, ${Object.values(x[4]).reduce((a, b) => a + b, 0)} materials`}`, `textures/gs/items/${x[0]}`); const r = await show(p, f); if (r.canceled) return; if (r.selection === 0) { const n = count(p, 'essence_shard'); if (n && take(p, 'essence_shard', n)) { essence(p, n); psnd(p, 'sys_rare', .7); p.sendMessage(`§b+${n} Essence`); } else psnd(p, 'sys_deny', .5); continue; }
    const x = FORGE[r.selection - 1], ok = can(x), q = await show(p, new ActionFormData().title(`${g('gear')} ${x[1]}`).body(`§f${x[5]}\n\n${d.essence >= x[3] ? '§a' : '§c'}${x[3]} Essence\n${Object.entries(x[4]).map(([k, n]) => `${count(p, k) >= n ? '§a' : '§c'}${nice(k)}  ${count(p, k)}/${n}`).join('\n')}\n`).button(ok ? '§lForge it' : '§8You lack something').button('Back')); if (q.selection !== 0 || !ok || !can(x)) continue; for (const [k, n] of Object.entries(x[4])) take(p, k, n); essence(p, -x[3]); await smith(p, d.auth ?? 'fire'); if (!p.isValid) return; give(p, x[0], x[6] ?? 1); toast(p, 'rare', x[1], `§7${x[5]}`); return;
  }
}
async function smith(p, a) { const c = up(add(p.location, p.getViewDirection(), 1.6), 1.3), dim = p.dimension, e = fx(dim, 'crystal', c, { auth: a, size: .5, life: 80 }); for (let i = 0; i < 3; i++) { data(p).set.body && anim(p, 'p.atk4'); await wait(7); snd(dim, 'parry', c, .8, .7 + i * .15); burst(dim, 'fire', c, 2, .3); resize(e, .5 + i * .2, 6); await wait(7); } flash(dim, c, 4, [1, .85, .5]); wave(dim, a, p.location, 6); drop(e); }
