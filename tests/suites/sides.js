// Starts and finishes each side quest or trial named in ARG.
import { hero, ok, L, wait, setAnswer, until } from './index.js';
import { bot } from './bot.js';
import { data, run } from '../core/store.js';
import { SIDES } from '../data/quests.js';
import { acceptSide, startSide, emit, authorityTrial } from '../systems/quests.js';
export default async arg => { const p = await hero('Errand', 'nature', 7, 45), d = data(p); d.set.cine = 'off'; setAnswer(() => 1); const stop = bot(p); for (const k of arg.split('+')) { if (k === 'trial') { d.auths.nature.trial = 1; delete d.auths.nature.evo; await authorityTrial(p); ok(d.auths.nature.trial === 2 && d.auths.nature.evo !== undefined, 'second trial and evolution ' + JSON.stringify(d.auths.nature)); continue; } const S = SIDES[k]; acceptSide(p, k); await wait(10); if (S.kind === 'count') for (let i = 0; i < S.n; i++) emit(p, S.ev); else if (S.kind === 'appoint') { const q = startSide(p, k); await until(() => run(p).wpPos, 200); await until(() => /NOW/.test(run(p).msg?.m ?? ''), 1200, 1); const w = run(p).wpPos; p.teleport({ x: w.x, y: w.y, z: w.z }); await q; } else { const q = startSide(p, k); await q; } ok(await until(() => d.side[k].s === 3, 60), `${k} (${S.kind}) finished: ${JSON.stringify(d.side[k])}`); await wait(10); } stop(); };
