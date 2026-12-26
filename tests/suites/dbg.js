import { world, system } from '@minecraft/server';
import { hero, ok, L, wait, setAnswer, until } from './index.js';
import { data, run } from '../core/store.js';
import { challenge, fights } from '../systems/bosses.js';
import { strike, bossScale } from '../systems/combat.js';
export default async () => {
  const p = await hero('Dbg', 'thunder', 1, 1), z = p.dimension.spawnEntity('minecraft:iron_golem', { x: p.location.x + 3, y: p.location.y, z: p.location.z }); await wait(20); const hv = e => { const c = e.getComponent('health'); return `${c.currentValue}/${c.effectiveMax}`; };
  world.beforeEvents.entityHurt.subscribe(ev => L(`before ${ev.hurtEntity.typeId} dmg ${ev.damage} hp ${hv(ev.hurtEntity)}`)); world.afterEvents.entityHurt.subscribe(ev => L(`after ${ev.hurtEntity.typeId} dmg ${ev.damage} hp ${hv(ev.hurtEntity)}`));
  for (const e of [z, p]) for (const n of [5, 12, 400]) { if (!e.isValid) break; await wait(30); L(`-- apply ${n} at ${hv(e)}`); L(e.applyDamage(n, { cause: 'magic' })); L('now ' + (e.isValid ? hv(e) : 'gone')); }
};
