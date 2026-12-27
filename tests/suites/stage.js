// The body goes up to the stage in the sky with the camera, and always comes back: at the end, on a skip, on "fix", after an error, and after a crash.
import { world, system } from '@minecraft/server';
import { hero, ok, L, wait, until, setAnswer } from './index.js';
import { play, skip, inScene, restore, abort } from '../systems/cinematic.js';
import { data, flush, forget } from '../core/store.js';
const D = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
export default async () => {
  setAnswer((q, f) => f.constructor.name === 'ModalFormData' ? { formValues: ['Light'] } : 1); const p = await hero('Climber', 'thunder'); data(p).set.first = false; data(p).set.speed = 1; const home = { ...p.location }, dome = () => p.dimension.getEntities({ type: 'gs:fx' }).filter(e => e.getProperty('gs:size') > 10);
  // up with the camera, safe, hidden, with a painted sky around the camera
  let r = play(p, 'opening', {}, {}); ok(await until(() => p.location.y > 180, 60), 'body on the stage ' + p.location.y.toFixed(0)); await wait(30); const y0 = p.location.y; await wait(60); ok(Math.abs(p.location.y - y0) < 1.5, 'held in place ' + (p.location.y - y0).toFixed(2)); ok(!!p.getEffect('invisibility') && !!p.getEffect('resistance'), 'hidden and safe'); ok(dome().length === 1, 'one sky ' + dome().length); ok(D(dome()[0].location, p.location) < 66, 'sky within sight'); ok(Math.abs(p.location.x - home.x) < 1.5 && Math.abs(p.location.z - home.z) < 1.5, 'straight above home');
  const save = JSON.parse(p.getDynamicProperty('gs:data')); ok(save.stage && Math.abs(save.stage.y - home.y) < 1, 'way home is on disk while up there'); const hp = p.getComponent('minecraft:health').currentValue;
  skip(p); ok(await r === 'skip', 'skipped'); await wait(4); ok(D(p.location, home) < 2, 'home after a skip'); await wait(30); ok(p.getComponent('minecraft:health').currentValue >= hp, 'unhurt'); ok(!dome().length, 'sky gone'); ok(!p.getEffect('invisibility'), 'visible again');
  // "fix" in the middle of a scene
  r = play(p, 'council', {}, {}); await until(() => p.location.y > 180, 60); abort(p.id); restore(p); await wait(10); ok(D(p.location, home) < 2, 'home after fix'); await r; ok(!data(p).stage, 'no stage kept'); await wait(20);
  // a crash: the save says there is a way home, the scene is gone
  { const raw = JSON.parse(p.getDynamicProperty('gs:data')); raw.stage = { x: home.x, y: home.y, z: home.z, d: p.dimension.id, yaw: 90 }; p.teleport({ x: home.x, y: 240, z: home.z }); p.setDynamicProperty('gs:data', JSON.stringify(raw)); forget(p.id); restore(p); await wait(10); ok(D(p.location, home) < 2 && !data(p).stage, 'home after a crash'); }
  // two of them at once, one watching, one fighting on the ground: the other is left alone
  const q = await hero('Bystander', 'fire'); const b0 = { ...q.location }; r = play(p, 'rebellion', {}, {}); await until(() => p.location.y > 180, 60); await wait(30); ok(D(q.location, b0) < 3 && !q.getEffect('invisibility') && !inScene(q), 'others are not moved'); skip(p); await r;
  // a scene that dies with an error
  { const { scene } = await import('../systems/cinematic.js'); scene('t_broken', 'Broken', async c => { c.stageY = 220; c.cam({ x: home.x, y: 240, z: home.z }, home); await c.wait(20); throw new Error('expected test error'); }); r = await play(p, 't_broken', {}, {}); await wait(6); ok(r === 'error' && D(p.location, home) < 2 && !data(p).stage, 'home after an error'); }
  // the Nether has a roof: sky scenes wait instead of playing inside rock
  { const n = world.getDimension('nether'), t = { x: 0.5, y: 100, z: 0.5 }; p.addEffect('resistance', 400, { amplifier: 9 }); p.addEffect('fire_resistance', 400); p.teleport(t, { dimension: n }); ok(await until(() => p.dimension.id === 'minecraft:nether', 100), 'in the Nether'); const c = data(p).scenes.rank_8 ?? 0; ok(await play(p, 'rank_8', {}, {}) === 'off' && data(p).scenes.rank_8 === c + 1, 'sky scene waits in the list'); p.teleport(home, { dimension: world.getDimension('overworld') }); await wait(20); }
  L('stage ok');
};
