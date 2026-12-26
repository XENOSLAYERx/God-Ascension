// Casts every ability of the authorities named in ARG (all when empty) at real enemies, in both evolutions, and checks that each one does something.
import { hero, ok, L, wait, ov } from './index.js';
import { AUTH } from '../data/content.js';
import { data, run } from '../core/store.js';
import { cast } from '../abilities/index.js';
import { fxCount } from '../core/util.js';
const SELF = /step|vstep|swap|ward|bastion|embrace|bloom|wild|golem|aegis|bridge|haste|rewind|tempo|devour|pact|shift|reweave|banner|challenge|double|astral|exchange|tether|door|wisps|portal|sphere|wall|lens|field|omen|spores|threads|rain|prism|crystal|fault|charge|banish/;
export default async arg => {
  const list = arg ? arg.split('+') : Object.keys(AUTH), p = await hero('Caster', list[0]); p.addEffect('resistance', 20000, { amplifier: 4 }); const dim = p.dimension, home = { ...p.location };
  for (const a of list) for (const evo of [0, 1]) {
    const d = data(p); d.auths[a] = { uses: 0, trial: 1, n: 0, evo }; d.auth = a;
    for (const b of AUTH[a].ab) {
      p.teleport(home, { rotation: { x: 5, y: 0 } }); for (const e of dim.getEntities({ location: home, maxDistance: 60, excludeTypes: ['minecraft:player', 'minecraft:item'] })) try { e.remove(); } catch { }
      const E = [0, 1, 2].map(i => dim.spawnEntity('minecraft:zombie', { x: home.x + (i - 1) * 1.6, y: (dim.getTopmostBlock({ x: home.x + (i - 1) * 1.6, z: home.z + 5 })?.location.y ?? home.y) + 1, z: home.z + 5 })); for (const e of E) { e.addEffect('health_boost', 20000, { amplifier: 60 }); } await wait(3); for (const e of E) e.getComponent('health').resetToMaxValue(); await wait(1);
      const h = () => E.reduce((s, e) => s + (e.isValid ? e.getComponent('health')?.currentValue ?? 0 : 0), 0), h0 = h(); d.energy = 300; run(p).cd = {}; run(p).lock = 0; const c = cast(p, b.id); ok(c, `${b.id} cast refused ${run(p).msg?.m}`); await wait(b.key === 'ult' ? 150 : 60); const dmg = h0 - h(); if (!SELF.test(b.key) && dmg < 1) ok(false, `${b.id}/${evo} dealt no damage`); else ok(true); if (evo === 0) L(`${b.id} ${Math.round(dmg)}`);
    }
  } await wait(60); L('fx left ' + fxCount());
};
