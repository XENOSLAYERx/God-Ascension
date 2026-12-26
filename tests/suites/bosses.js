// Runs every move of every phase of the bosses in ARG, then wins the fight and checks rewards and return.
import { hero, ok, L, wait, setAnswer, until } from './index.js';
import { BOSS } from '../data/bosses.js';
import { data, run } from '../core/store.js';
import { challenge, fights, kitFor, inArena } from '../systems/bosses.js';
import { system } from '@minecraft/server';
import { strike, ts } from '../systems/combat.js';
export default async arg => {
  const p = await hero('Fighter', 'thunder', 10, 70); data(p).set.cine = 'off'; for (const q0 of arg.split('+')) { const [id, part] = q0.split(':');
    data(p).set.first = true; p.addEffect('resistance', 20000, { amplifier: 4 }); p.addEffect('regeneration', 20000, { amplifier: 4 }); const e0 = data(p).essence, home = { ...p.location }, own = ['herald', 'warden'].includes(id), res = challenge(p, id, own ? { at: { x: home.x, y: home.y, z: home.z + 6 } } : {}); const f = await until(() => [...fights.values()][0], 600); if (!ok(f, id + ' started')) { L(await res); continue; } if (!own) ok(inArena(p), id + ' arena');
    if (part !== 'win') f.next = 1e12; await wait(30); if (part !== 'win') for (const [i, ph] of f.def.phases.entries()) for (const [j, m] of ph.moves.entries()) { if (!f.e.isValid) { ok(false, id + ' boss vanished'); break; } f.interrupt = false; f.staggered = 0; const t = Date.now(); let err; const r = await Promise.race([m(kitFor(f)).then(() => 'ok', x => { err = x; return typeof x === 'symbol' ? 'ok' : 'err'; }), wait(260).then(() => 'slow')]); ok(r === 'ok' || (r === 'slow' && /elyssar|karthos/.test(id)), `${id} phase ${i + 1} move ${j + 1} ${r} ${err ?? ''} ${err?.stack ?? ''}`); }
    f.interrupt = false; f.next = 0; if (!own && part === 'win') { p.teleport({ x: p.location.x, y: f.c.y - 14, z: f.c.z }); await wait(24); ok(p.location.y > f.c.y - 4, id + ' caught the fall ' + (p.location.y - f.c.y)); } L(`${id} moves done, hp ${f.e.isValid && Math.round(f.e.getComponent('health').currentValue)}, player ${Math.round(p.getComponent('health').currentValue)}`); if (part === 'moves') { f.killed = true; await res; continue; } let n = 0; while (!f.killed && f.e.isValid && n++ < 60) { try { strike(p, f.e, 400, false); } catch (x) { L(x); } if (n % 6 === 0) L(`${id} phase ${f.phase} hp ${Math.round(f.e.isValid && f.e.getComponent('health').currentValue)} busy ${f.busy} int ${f.interrupt} guard ${(ts(f.e)?.guard ?? 0) - system.currentTick} L ${f.party.size}`); await wait(12); } const w = await res; ok(w === true, id + ' won ' + w); ok(data(p).boss[id] === 1, id + ' recorded'); ok(data(p).essence > e0, id + ' essence'); await wait(80); if (!own) ok(!inArena(p) && p.dimension.id === 'minecraft:overworld', id + ' returned ' + p.dimension.id); ok(!run(p).scene, 'scene clear');
  }
};
