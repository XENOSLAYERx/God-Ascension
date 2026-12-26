// Test-only companion: owns the simulated players, because only the beta gametest module can create them.
import { world, system } from '@minecraft/server';
import * as gt from '@minecraft/server-gametest';
const P = new Map();
system.afterEvents.scriptEventReceive.subscribe(e => {
  try {
    const m = JSON.parse(e.message || '{}');
    if (e.id === 'har:spawn') { const p = gt.spawnSimulatedPlayer({ dimension: world.getDimension(m.dim ?? 'overworld'), x: m.x, y: m.y, z: m.z }, m.name); P.set(m.name, p); }
    if (e.id === 'har:do') { const p = P.get(m.name); if (p?.isValid) p[m.f](...(m.a ?? [])); }
    if (e.id === 'har:leave') { const p = P.get(m.name); P.delete(m.name); p?.disconnect(); }
  } catch (x) { console.warn('[GS-TEST] harness ' + e.id + ' ' + x); }
});
