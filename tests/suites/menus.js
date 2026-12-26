// Presses every button it can reach, at random, for a while. Any exception shows up as a [GS] line and fails the run.
import { fill } from '../systems/worship.js';
import { hero, ok, L, wait, setAnswer, forms } from './index.js';
import { data, run } from '../core/store.js';
import { menu, settings } from '../systems/ui.js';
import { recruit } from '../systems/realm.js';
import { SIDES } from '../data/quests.js';
import { sceneList, skip, inScene } from '../systems/cinematic.js';
import { fightOf } from '../systems/bosses.js';
export default async arg => {
  const rank = +arg, p = await hero('Clicker', 'time', rank, rank * 7), d = data(p); d.set.cine = 'off'; d.essence = 5000; d.pts = 40; d.realm = null; for (let i = 0; i < 3; i++) recruit(p); d.story = { ch: Math.min(10, rank), step: 0, n: 0, flags: {} }; Object.keys(SIDES).slice(0, 6).forEach(k => { d.side[k] = { s: 1, n: 0 }; }); sceneList().forEach(s => { d.scenes[s.id] = 1; }); d.boss = { vaelkor: 1 }; d.lore = [0, 1, 2]; d.sites = { '0:1_1': 1 };
  let mod = 0; const seen = new Map(); ok(!/[{}]/.test(fill(p, '{t}! {t}! {n} of {a} {N}')), 'praise is filled in'); setAnswer((q, f) => { if (f.constructor.name === 'ModalFormData') return { formValues: [2, 3, true, true, true, true, true, true, true, false, true, false, ...(++mod % 2 ? [1, true, true, true, true, false] : [])] }; const t = f.gsTitle ?? '?', n = f.gsButtons?.length ?? 1; const m = seen.get(t) ?? new Set(); seen.set(t, m); let c = -1; for (let i = 0; i < n; i++) if (!m.has(i)) { c = i; break; } if (c < 0) c = Math.floor(Math.random() * n); m.add(c); if (!f.gsBody && !f.gsButtons?.length) ok(false, 'empty form ' + t); for (const x of [t, f.gsBody ?? '', ...(f.gsButtons ?? [])]) if (/undefined|NaN|\[object/.test(x)) ok(false, `bad text in "${t}": ${x.slice(0, 120)}`); return c; });
  const t0 = Date.now(); while (Date.now() - t0 < 42000 && p.isValid) { d.essence = Math.max(d.essence, 800); await Promise.race([menu(p), wait(200)]); await wait(12); if (inScene(p)) skip(p); if (fightOf(p)) { fightOf(p).killed = true; await wait(60); } if (run(p).act) { run(p).act.over = true; await wait(20); } } let b = 0; seen.forEach(s => { b += s.size; }); L(`${seen.size} pages, ${b} buttons pressed: ${[...seen.keys()].map(x => x.replace(/§.|[\uE000-\uF8FF]/g, '').trim()).join(' | ')}`); ok(seen.size > 12, 'pages reached');
};
