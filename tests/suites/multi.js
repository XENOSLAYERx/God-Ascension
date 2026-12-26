// Two players: shared boss, separate data, one leaving in a scene and in a fight, realm visits, pvp off, save and reload.
import { world } from '@minecraft/server';
import { hero, player, ok, L, wait, until, setAnswer, har } from './index.js';
import { data, run, flush, forget } from '../core/store.js';
import { play, inScene } from '../systems/cinematic.js';
import { challenge, fights, inArena } from '../systems/bosses.js';
import { strike } from '../systems/combat.js';
import { enter, leave, inRealm } from '../systems/realm.js';
export default async () => {
  const a = await hero('Aya', 'fire', 6, 40), b = await hero('Ben', 'water', 6, 40, 3, 3); setAnswer(() => 1); for (const q of [a, b]) { data(q).set.cine = 'off'; q.addEffect('resistance', 20000, { amplifier: 4 }); } ok(data(a) !== data(b) && data(a).auth === 'fire', 'separate data'); const h = b.getComponent('health').currentValue; strike(a, b, 10, false); await wait(4); ok(b.getComponent('health').currentValue >= h, 'pvp is off by default');
  let res = challenge(a, 'vaelkor'); let f = await until(() => [...fights.values()][0], 400); ok(f && f.party.size === 2, 'both joined ' + f?.party.size); ok(inArena(a) && inArena(b), 'both in arena'); f.killed = true; ok(await res, 'shared win'); ok(data(a).boss.vaelkor === 1 && data(b).boss.vaelkor === 1, 'both rewarded'); await wait(90); ok(!inArena(a) && !inArena(b), 'both returned');
  ok(await enter(a), 'a founds'); ok(await enter(b, a), 'b visits a'); await wait(20); ok(inRealm(b) && Math.abs(b.location.x - a.location.x) < 60, 'together'); leave(a); leave(b); await wait(50); ok(await enter(b), 'b founds own'); ok(data(b).realm.plot !== data(a).realm.plot, 'separate plots'); leave(b); await wait(50);
  data(b).set.cine = 'full'; play(b, 'rank_5', { n: 5 }); await wait(30); ok(inScene(b), 'b in scene'); har('leave', { name: 'Ben' }); await wait(40); ok(world.getAllPlayers().length === 1, 'b left mid-scene'); ok(!inScene(a), 'a unaffected');
  data(a).essence = 777; flush(a); const id = a.id; forget(id); ok(data(a).essence === 777 && data(a).auth === 'fire' && data(a).realm, 'reload from disk'); a.setDynamicProperty('gs:data', '{broken'); forget(id); ok(data(a).level === 1 && a.getDynamicProperty('gs:data:backup') === '{broken', 'corrupt save backed up, no crash');
  Object.assign(data(a), { intro: 1, awake: true, rank: 5, auth: 'fire', auths: { fire: { uses: 0, trial: 0, n: 0 } } }); data(a).set.cine = 'off'; res = challenge(a, 'karthos'); f = await until(() => [...fights.values()][0], 400); await wait(20); a.removeEffect('resistance'); a.kill(); ok(await Promise.race([res.then(x => x === false), wait(500).then(() => 0)]), 'death ends the fight'); await wait(60); har('do', { name: 'Aya', f: 'respawn' }); await wait(40); ok(!run(a).scene && !run(a).act, 'clean after death'); L('fights left ' + fights.size); ok(fights.size === 0, 'no fights left');
};
