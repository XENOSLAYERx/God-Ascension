// Light for every building. New ones are built with their lamps in place; this file puts the same lamps into places that an older version has already built.
import { world, BlockPermutation } from '@minecraft/server';
import { V, add, now, safe, log, REALM, later, wait } from '../core/util.js';
import { LAMP, WAS, LIT } from '../data/lamps.js';
import { SITES } from '../data/gen.js';
const turn = (q, r) => r === 0 ? q : r === 1 ? [-q[2], q[1], q[0], q[3], q[4]] : r === 2 ? [-q[0], q[1], -q[2], q[3], q[4]] : [q[2], q[1], -q[0], q[3], q[4]];
const at = (o, q) => V(o.x + q[0], o.y + q[1], o.z + q[2]), soft = id => /air$|light_block|short_grass|tall_grass|fern$|snow_layer/.test(id);
const perm = n => n.endsWith('^') ? BlockPermutation.resolve(n.slice(0, -1), { hanging: true }) : BlockPermutation.resolve(n);
const lampy = id => /lantern|_lamp$|light_block/.test(id);
/** Puts one list of lamps in place, but only where the building still looks the way it was built. Returns how many were set. */
function fill(dim, L, spot) { let n = 0, miss = 0; for (const q of L) { const p = spot(q); let b; try { b = dim.getBlock(p); } catch { } if (!b) { miss++; continue; } const id = b.typeId, w = WAS[q[4]]; if (id === LAMP[q[3]].replace('^', '')) continue; if (id === w || (soft(id) && soft(w))) { b.setPermutation(perm(LAMP[q[3]])); n++; } } return { n, miss }; }
const seen = new Map();
/** An altar found itself loaded. If the building around it is dark, light it. */
export function heart(block) {
  const l = { ...block.location }, dim = block.dimension; if (block.typeId !== 'gs:divine_altar' || dim.id === REALM) return; const k = `${l.x},${l.y},${l.z}`, s = seen.get(k); if (s === 9 || (s ?? 0) > now()) return;
  const i = block.permutation.getState('gs:site'), S = LIT[SITES[i]]; if (!S?.l.length) { seen.set(k, 9); return; } seen.set(k, now() + 200); if (seen.size > 300) seen.delete(seen.keys().next().value);
  // Buildings face four ways, and an altar does not say which: the tablets and chests around it do.
  let r = -1, best = 0; const id = q => { try { return dim.getBlock(at(l, q))?.typeId; } catch { return; } };
  for (let a = 0; a < 4; a++) { let ok = 0, un = 0; for (const m of S.m) { const t = id(turn(m, a)); if (t === undefined) un++; else if (t === m[3]) ok++; } for (const q of S.l.slice(0, 40)) { const t = id(turn(q, a)); if (t === undefined) un += .1; else if (t === WAS[q[4]] || t === LAMP[q[3]].replace('^', '')) ok += .1; } if (ok > best) { best = ok; r = a; } if (a === 3 && un > 2) return; }
  if (r < 0) return; const lit = S.l.filter(q => lampy(id(turn(q, r)) ?? '')).length; if (lit > S.l.length * .5) { seen.set(k, 9); return { r, lit, n: 0 }; }
  const o = fill(dim, S.l, q => at(l, turn(q, r))); if (!o.miss) seen.set(k, 9); return { r, lit, ...o };
}
/** Buildings of a divine realm know how they stand, so nothing has to be guessed. `o` is the corner, `w` the width, `r` quarter turns. */
export function lightRealm(dim, name, o, w, r = 0) { const S = LIT[name]; if (!S) return { n: 0, miss: 0 }; const e = w - 1; return fill(dim, S.l, q => { const [x, z] = r === 0 ? [q[0], q[2]] : r === 1 ? [e - q[2], q[0]] : r === 2 ? [e - q[0], e - q[2]] : [q[2], e - q[0]]; return V(o.x + x, o.y + q[1], o.z + z); }); }
export const hearts = []; // (block) => void, for other blocks that wake when somebody is near
export function onHeart(ev) { try { if (ev.block.typeId === 'gs:divine_altar') heart(ev.block); else for (const h of hearts) h(ev.block); } catch (e) { log('heart', e); } }
