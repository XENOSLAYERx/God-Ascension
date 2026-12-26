// First half of the restart test: writes state, then the server is stopped.
import { world } from '@minecraft/server'; import { hero, ok, L, wait } from './index.js'; import { data, flush, wget, wset } from '../core/store.js'; import { enter } from '../systems/realm.js';
export default async () => { const p = await hero('Saver', 'death', 6, 33); data(p).essence = 1234; data(p).set.cine = 'off'; ok(await enter(p), 'enter'); flush(p); world.setDynamicProperty('gs:w:test', p.getDynamicProperty('gs:data')); L('saved ' + wget('plots', 0)); await wait(40); };
