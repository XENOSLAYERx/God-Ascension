// Plays the cinematics named in ARG at triple speed to the end, then again with a skip halfway, and checks that everything is handed back.
import { hero, ok, L, wait, setAnswer } from './index.js';
import { sceneList, play, skip, inScene } from '../systems/cinematic.js';
import { data, run } from '../core/store.js';
import { BOSS } from '../data/bosses.js';
import { fxCount, REALM } from '../core/util.js';
export default async arg => {
  const p = await hero('Viewer', 'thunder'); data(p).set.first = false; const [k, n] = (arg || '0/1').split('/').map(Number); setAnswer((q, f) => f.constructor.name === 'ModalFormData' ? { formValues: ['Light'] } : 1); const all = []; for (const s of sceneList()) { if (/^boss_/.test(s.id)) for (const b in BOSS) { if (!BOSS[b][s.id === 'boss_intro' ? 'intro' : 'outro']) all.push([s, { id: b, c: null, first: true }]); } else all.push([s, { a: 'thunder', god: 'mourne', o: null, name: 'Temple', lv: 2, i: 1, c: null, id: 'silence' }]); }
  for (const [i, [s, A]] of all.entries()) { if (i % n !== k) continue; const at = { x: p.location.x, y: p.location.y, z: p.location.z + 8 }; A.c = at; A.o = at; data(p).set.speed = 3; const t = Date.now(), r = await play(p, s.id, A, {}); ok(r === 'done', `${s.id} ${A.id ?? ''} -> ${r}`); L(`${s.id} ${/^boss/.test(s.id) ? A.id : ''} ${r} ${((Date.now() - t) / 1000).toFixed(0)}s at x3`); await wait(6); ok(!inScene(p) && !run(p).scene && !p.hasTag('gs_scene'), s.id + ' released'); for (const c of ['Camera', 'LateralMovement', 'Movement', 'Jump', 'Sneak']) { const { InputPermissionCategory: IP } = await import('@minecraft/server'); ok(p.inputPermissions.isPermissionCategoryEnabled(IP[c]), `${s.id} input ${c}`); }
    const q = play(p, s.id, A, {}); await wait(40); skip(p); const w = await q; ok(w === 'skip' || w === 'done', `${s.id} skip -> ${w}`); ok(!inScene(p), s.id + ' skip released'); await wait(6); } await wait(30); L('fx left ' + fxCount()); ok(fxCount() < 4, 'scene entities cleaned ' + fxCount());
};
