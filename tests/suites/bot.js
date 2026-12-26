// A tireless player: follows every kind of objective the way a person would, only faster.
import { world, system } from '@minecraft/server';
import { data, run } from '../core/store.js';
import { strike } from '../systems/combat.js';
import { fightOf } from '../systems/bosses.js';
import { wait } from './index.js';
/** Keeps the player alive, wins fights, follows lights, zones and paths until the returned stop function is called. */
export function bot(p) {
  let on = true; (async () => {
    let seen = 0; while (on && p.isValid) {
      await wait(4); try {
        const r = run(p), f = fightOf(p), a = r.act; if (r.scene) continue; p.addEffect('resistance', 200, { amplifier: 4, showParticles: false }); const h = p.getComponent('health'); if (h.currentValue < h.effectiveMax) h.resetToMaxValue();
        if (f && f.e.isValid && now() % 12 < 4) { strike(p, f.e, f.e.getComponent('health').effectiveMax * .3 + 30, false); continue; }
        for (const e of p.dimension.getEntities({ location: p.location, maxDistance: 40, families: ['hollow'] })) if (e.isValid && !e.typeId.startsWith('gs:boss_')) strike(p, e, 300, false);
        if (!a) { seen = 0; continue; } if (a.path?.length) { const q = a.path[r.botI ?? 0]; if (q) { p.teleport({ x: q.x, y: q.y - 1, z: q.z }); r.botI = (r.botI ?? 0) + 1; await wait(4); } } else r.botI = 0;
        if (a.zone) p.teleport(a.zone); if (a.id === 'memory') { const s = r.msg?.m ?? ''; if (/Now you/.test(s) && a.lit.length) { const L = [...a.lit]; const home = { ...p.location }; for (const q of L) { p.teleport({ x: q.x, y: q.y + .2, z: q.z }); await wait(6); p.teleport({ x: (L[0].x + a.cx.x) / 2 || home.x, y: q.y + .2, z: home.z }); await wait(6); } await wait(30); } else a.cx = { ...p.location }; }
        if (a.id === 'escort') { const s = a.things[0], g = r.wpPos; if (s?.isValid && g) { const d = Math.hypot(g.x - s.location.x, g.z - s.location.z) || 1; p.teleport({ x: s.location.x + (g.x - s.location.x) / d * 5, y: s.location.y + .5, z: s.location.z + (g.z - s.location.z) / d * 5 }); } }
      } catch (e) { console.warn('[GS-TEST] bot ' + e + e.stack); }
    }
  })(); return () => { on = false; };
} const now = () => system.currentTick;
