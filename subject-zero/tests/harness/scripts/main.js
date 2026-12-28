// Test-only companion: owns the simulated players, because only the beta gametest module can create them.
import { world, system } from '@minecraft/server';
import * as gt from '@minecraft/server-gametest';
const P = new Map();
system.afterEvents.scriptEventReceive.subscribe(e => {
  if (!e.id.startsWith('har:')) return; try {
    const m = JSON.parse(e.message || '{}');
    if (e.id === 'har:spawn') { const p = gt.spawnSimulatedPlayer({ dimension: world.getDimension(m.dim ?? 'overworld'), x: m.x, y: m.y, z: m.z }, m.name); P.set(m.name, p); }
    if (e.id === 'har:do') { const p = P.get(m.name); if (p?.isValid) p[m.f](...(m.a ?? [])); }
    if (e.id === 'har:set') { const p = P.get(m.name); if (p?.isValid) p[m.k] = m.v; }
    if (e.id === 'har:hit') { const p = P.get(m.name); const t = p.dimension.getEntities({ location: p.location, maxDistance: 8, tags: [m.tag] })[0]; if (t) { p.lookAtEntity(t); p[m.f ?? 'attackEntity'](t); } }
    if (e.id === 'har:leave') { const p = P.get(m.name); P.delete(m.name); p?.disconnect(); }
  } catch (x) { console.warn('[SZ-TEST] harness ' + e.id + ' ' + x); }
});
