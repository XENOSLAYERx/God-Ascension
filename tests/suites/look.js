// The commands a player types when something looks wrong: /gs:look puts out one model of each kind and takes them away again, /gs:text switches and switches back.
import { system } from '@minecraft/server';
import { hero, ok } from './index.js';
import { data } from '../core/store.js';
export default async () => {
  const p = await hero('Looker', 'time', 3, 12), near = () => p.dimension.getEntities({ location: p.location, maxDistance: 16 }).filter(e => /^\d /.test(e.nameTag)).map(e => e.nameTag).sort().join(',');
  p.runCommand('gs:look'); await system.waitTicks(20); ok(near() === '1 God,2 Spirit,3 Effect,4 Follower', 'four models: ' + near()); await system.waitTicks(310); ok(near() === '', 'gone again: ' + near());
  p.runCommand('gs:text'); await system.waitTicks(5); ok(data(p).set.text === 'plain', 'plain text'); p.runCommand('gs:text'); await system.waitTicks(5); ok(data(p).set.text === 'drawn', 'painted text');
};
