// Do the people and creatures with legs actually use them?
import { hero, ok, L, wait } from './index.js';
import { groundAt } from '../core/util.js';
export default async arg => {
  const p = await hero('Walker', 'fire', 3, 10), dim = p.dimension, o = p.location, L_ = []; const put = (n, id, evs, x) => { const e = dim.spawnEntity(id, groundAt(dim, { x: o.x + x, y: o.y + 6, z: o.z + 5 }, 16)); for (const v of evs) e.triggerEvent(v); L_.push([n, e, { ...e.location }]); };
  dim.runCommand('time set 2000');
  const N = 'gs:citizen', F = 'gs:follower'; let x = -14; const row = (n, id, ...evs) => put(n, id, evs, x += 2.5);
  if (arg === 'boss') { for (const k of ['warden', 'ignara', 'karthos', 'aurelion', 'zerakh', 'silence', 'rival', 'brannok', 'gaoler', 'morrigal']) row(k, 'gs:boss_' + k, 'gs:hold', 'gs:fight'); }
  else { row('civil', N, 'gs:civil'); row('civil+move', N, 'gs:civil', 'gs:move'); row('civil+move x3', N, 'gs:civil', 'gs:move', 'gs:move', 'gs:move'); row('civil+still+move x2', N, 'gs:civil', 'gs:still', 'gs:move', 'gs:still', 'gs:still', 'gs:move'); row('guard', N, 'gs:guard', 'gs:still', 'gs:move'); row('follower', F, 'gs:civil', 'gs:move'); row('fighter', F, 'gs:fighter', 'gs:strong'); row('marcher', F, 'gs:fighter', 'gs:march', 'gs:stand', 'gs:unmarch'); row('villager', 'minecraft:villager_v2'); row('bandit', 'gs:bandit'); row('deer', 'gs:lumen_deer'); row('beast', 'gs:beast_stormwolf', 'gs:dismount'); }
  await wait(2); for (const [n, e] of L_) { const h = e.getComponent('minecraft:health'); L(`${n}: health ${h?.effectiveMax}`); }
  const far = {}; for (let i = 0; i < 40; i++) { await wait(20); if (arg === 'boss') p.teleport(o); for (const [n, e, a] of L_) if (e.isValid) far[n] = Math.max(far[n] ?? 0, Math.hypot(e.location.x - a.x, e.location.z - a.z)); }
  for (const [n, e] of L_) { L(`${n}: ${far[n]?.toFixed(1)} speed ${e.isValid && e.getComponent('minecraft:movement')?.currentValue}`); ok(far[n] > 1, n + ' walks'); }
};
