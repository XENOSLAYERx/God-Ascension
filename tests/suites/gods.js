// Talks to the gods in ARG, choosing every option in turn, and checks memory of what was said.
import { hero, ok, L, wait, setAnswer } from './index.js';
import { data } from '../core/store.js';
import { audience, visit } from '../systems/gods.js';
import { GODS } from '../data/content.js';
import { give } from '../systems/progress.js';
export default async arg => { const p = await hero('Guest', 'water', 7, 45), d = data(p); d.seen.truth = 1; const [k, n] = arg.split('/').map(Number); for (const [i, g] of Object.keys(GODS).entries()) { if (i % n !== k) continue; d.gods[g] = { o: 45, m: {} }; d.boss = {}; give(p, 'god_core', 1); const m = new Map(); let c = 0; setAnswer((q, f) => { const t = f.gsTitle, x = f.gsBody ?? ''; if (/undefined|NaN|\[object/.test(t + x + (f.gsButtons ?? []).join())) ok(false, `${g} bad text ${x.slice(0, 100)}`); if (c++ > 26) return null; const s = m.get(t) ?? 0; m.set(t, s + 1); return s % f.gsButtons.length; }); const r = await audience(p, g, true); ok(r === true, g + ' audience ' + r); ok(c > 7, `${g} pages ${c}`); ok(d.gods[g].m.h > 0 && d.gods[g].m.last !== undefined, g + ' remembers'); await wait(10); ok(p.dimension.getEntities({ type: 'gs:god_' + g }).length === 0, g + ' left'); } setAnswer(() => null); };
