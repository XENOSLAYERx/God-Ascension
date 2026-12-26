import { player, ok, L, wait, until, forms, setAnswer } from './index.js';
import { data, run } from '../core/store.js';
import { count } from '../systems/progress.js';
import { registered, AB } from '../abilities/index.js';
import { sceneList } from '../systems/cinematic.js';
export default async () => {
  ok(registered().length === 96 && registered().every(i => AB[i]), 'abilities'); L('scenes ' + sceneList().length); setAnswer(() => 1); L('start');
  const p = await player('Boot'); for (let i = 0; i < 5; i++) { L(`ground ${p.isOnGround} y ${p.location.y} hp ${p.getComponent('health')?.currentValue} intro ${data(p).intro} forms ${forms.length} ${p.isValid}`); await wait(20); } ok(await until(() => data(p).intro === 1, 400), 'intro'); ok(await until(() => count(p, 'dormant_artifact') === 1, 300), 'artifact given'); ok(count(p, 'system_interface') === 1, 'interface given'); L(JSON.stringify(data(p)).length + ' bytes save');
};
