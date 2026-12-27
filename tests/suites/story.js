// Plays the story from chapter ARG[0] to the end of chapter ARG[1], using the same altars, menus and events as a player.
import { world } from '@minecraft/server';
import { hero, player, ok, L, wait, until, setAnswer, forms } from './index.js';
import { bot } from './bot.js';
import { data, run, touch } from '../core/store.js';
import { step, emit, eve } from '../systems/quests.js';
import { touchHooks } from '../systems/sites.js';
import { ascend, reqs, give } from '../systems/progress.js';
import { audience } from '../systems/gods.js';
import { enter, build, siege, recruit, inRealm, leave } from '../systems/realm.js';
import { transform } from '../systems/transform.js';
export default async arg0 => {
  const [arg, end] = arg0.split(':');
  const [A, to] = arg.split('-').map(Number), from = Math.floor(A), st = +(arg.split('-')[0].split('.')[1] ?? 0), at = [from, from + 1][+(st > 0)], p = await hero('Story', from > 2 ? 'thunder' : null, [1, 1, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10][at], [1, 1, 3, 8, 14, 20, 28, 36, 44, 52, 62, 70][at]), d = data(p); d.story = { ch: from, step: st, n: 0, flags: { side: 'ignara' } }; d.set.first = true; d.set.cine = 'off'; if (from < 2) d.awake = false; d.essence = 500; if (from > 4) for (let i = 0; i < 4; i++) recruit(p); if (from > 7) d.seen.truth = 0; touch(p);
  if (end === '1') for (const k of ['vaelkor', 'mourne', 'ignara']) d.gods[k] = { o: 60, m: {} }; const E = f => end && /What is the world for/.test(f.gsTitle) ? +end : 1; setAnswer((q, f) => E(f)); const stop = bot(p); let last = '', t0 = Date.now(), stuck = 0;
  while (d.story.ch <= to && step(d)) {
    const s = step(d), k = d.story.ch + '.' + d.story.step + ' ' + s.id; if (k !== last) { if (last) L(`${last} ${((Date.now() - t0) / 1000).toFixed(0)}s`); last = k; t0 = Date.now(); stuck = 0; } else if ((Date.now() - t0) / 1000 > 110) { ok(false, `stuck at ${k} n=${d.story.n} busy=${run(p).busyStep} act=${run(p).act?.id} scene=${run(p).scene} wp=${JSON.stringify(run(p).wpPos)} msg=${run(p).msg?.m}`); break; }
    await wait(10); const r = run(p); if (r.scene || r.act || r.busyStep || r.entered !== d.story.ch + '.' + d.story.step) continue;
    if (/rise|demigod|god$|highgod|sovereign|supreme|primordial/.test(s.id) && s.on) { reqs(d).forEach(q => { if (!q.t) ok(false, 'req text'); }); await ascend(p, true); continue; }
    if (s.id === 'realm') { if (d.rank < 4) await ascend(p, true); give(p, 'celestial_ingot', 30); ok(await enter(p), 'enter realm'); await build(p, 'temple'); leave(p); await wait(40); continue; }
    if (s.id === 'siege') { ok(await enter(p), 'enter realm'); await siege(p, true); leave(p); await wait(40); continue; } if (s.id === 'form') { await transform(p); await wait(30); await transform(p); continue; }
    if (s.ev === 'audience') { for (const g of ['vaelkor', 'nyxara']) { setAnswer((q, f) => null); await audience(p, g, true); await wait(20); } setAnswer((q, f) => E(f)); continue; } if (s.ev === 'terms') { let n = 0; setAnswer(() => n++ < 2 ? 0 : null); await audience(p, 'karthos', true); await wait(40); setAnswer((q, f) => E(f)); continue; }
    if (s.id === 'eve') { await eve(p); continue; } if (['artifact', 'dodge', 'combo', 'cast', 'vigil', 'transform'].includes(s.ev)) { emit(p, s.ev); await wait(4); continue; }
    if (s.ev === 'echo') { const w = r.wpPos; if (!w) continue; for (const e of [...(r.echo ?? [])]) if (e?.isValid) { p.teleport({ x: e.location.x + 1, y: e.location.y + .3, z: e.location.z }); await wait(158); } if (!r.echo?.length) { p.teleport({ x: w.x, y: w.y + 1, z: w.z }); await wait(20); } continue; }
    if (s.site !== undefined) {
      const a = r.wpPos; if (!a || p.dimension.id !== 'minecraft:overworld') continue; const pl = d.story.places[s.site]; if (s.ev === 'lore') { for (const x of [-3, 3]) { p.teleport({ x: pl[0] + x, y: pl[1] - 1, z: pl[2] - 40 }); await wait(6); } for (const b of findBlocks(p, 'gs:lore_tablet', 20)) await touch_(p, 'gs:lore_tablet', b, -1); continue; }
      p.teleport({ x: pl[0] + 1.6, y: pl[1] + 1, z: pl[2] - 1.6 }); await wait(24); const b = { x: Math.floor(pl[0]), y: pl[1], z: Math.floor(pl[2]) }; const id = p.dimension.getBlock(b)?.typeId; if (stuck++ === 0) ok(id === 'gs:divine_altar', `${k} altar block is ${id}`); setAnswer((q, f) => s.act === 'riddle' ? riddle(f) : s.act === 'claim' ? 0 : 1); await touch_(p, 'gs:divine_altar', b, s.site); setAnswer((q, f) => E(f));
    }
  }
  if (last && d.story.ch > to) L(`${last} ${((Date.now() - t0) / 1000).toFixed(0)}s`); stop(); ok(d.story.ch > to || !step(d), `story ${arg} finished at ${d.story.ch}.${d.story.step}`); L(`level ${d.level} rank ${d.rank} followers ${d.followers.length} save ${JSON.stringify(d).length}`);
};
let rid = 0; import { RIDDLE } from '../data/quests.js'; import { io } from '../systems/cinematic.js'; const riddle = f => { const q = f.gsBody ?? ''; const R = RIDDLE.find(r => q.includes(r.q)) ?? RIDDLE[rid++ % 3]; const i = (f.gsButtons ?? []).findIndex(b => b.includes(R.a[R.ok])); return i < 0 ? 0 : i; };
async function touch_(p, id, loc, i) { for (const h of touchHooks) if (await h(p, id, loc, i)) return true; return false; }
function findBlocks(p, id, r) { const o = [], c = p.location; for (let x = -r; x <= r; x++) for (let y = -4; y <= 6; y++) for (let z = -r; z <= r; z++) { try { const b = p.dimension.getBlock({ x: Math.floor(c.x + x), y: Math.floor(c.y + y), z: Math.floor(c.z + z) }); if (b?.typeId === id) o.push({ ...b.location }); } catch { } } return o; }
