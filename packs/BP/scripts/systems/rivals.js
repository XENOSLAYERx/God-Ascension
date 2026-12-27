// Mortals who think that they can beat you. They walk up to you, wait for you in village rings, remember every fight, and come back better.
import { world } from '@minecraft/server';
import { V, add, sub, up, flat, right, dist2, polar, TAU, rnd, irnd, pick, wait, later, go, now, safe, log, alive, yawOf, anim, move, part, snd, psnd, burst, groundAt, topAt, wave, flash, ov } from '../core/util.js';
import { data, run, touch } from '../core/store.js';
import { g, toast, tell, bark, say } from '../core/text.js';
import { RIVALS, AUTH } from '../data/content.js';
import { RIVAL, IDS, rivalDef } from '../data/rivals.js';
import { BOSS_STATS } from '../data/gen.js';
import { scene, play, inScene, STYLE, ask } from './cinematic.js';
import { challenge, fightOf } from './bosses.js';
import { face, pose, travel, act, speak, smooth } from '../core/choreo.js';
import { impact, avatar, heavens, pillar, gather } from '../core/vfx.js';
import { heal } from './combat.js';
import { addXp, essence, give, need, title } from './progress.js';
import { believe, doubt, celebrate, crowd, bubble } from './worship.js';
import { recruit } from './realm.js';
for (const k of IDS) STYLE['rival_' + k] = ['§c', RIVALS[k].name, 'god_talk'];
export const rec = (p, k) => data(p).rivals[k] ??= { w: 0, l: 0 };
/** Whoever has not joined you yet may come again; those who beat you are in a hurry. */
export function nextRival(p, not = []) { const L = IDS.filter(k => !rec(p, k).ally && !not.includes(k)); if (!L.length) return null; const hot = L.filter(k => rec(p, k).l > (rec(p, k).seen ?? 0)); const known = L.filter(k => rec(p, k).w); return pick(hot.length && Math.random() < .7 ? hot : known.length > 3 || known.length && Math.random() < .4 ? known : L); }
const level = (p, k) => Math.min(3, rec(p, k).w);
/** The two of you, face to face. Returns through a.out what the player chose: 0 fight, 1 laugh, 2 walk away, 3 show them. */
scene('rival_meet', 'A Challenger', async (c, a) => {
  const { id, c: q, still } = a, R = RIVALS[id], A = RIVAL[id].auth, n = level(c.p, id), dim = c.dim, d = flat(sub(c.at, q)), r = right(d), who = 'rival_' + id, me = up(c.at, 1.5), far = still ? q : add(q, d, -7); const e = c.actor(who, groundAt(dim, up(far, 4), 10), { size: 1.08, yaw: yawOf(d), shadow: false });
  c.fov(52, 6); c.cam(add(add(up(q, .5), d, 3.2), r, -1.2), up(q, 1.1)); c.sound('cine_wind', .4); if (!still) c.par(() => travel(c, e, q, 44, { stance: 'walk', yaw: yawOf(d), after: 'idle' })); for (let i = 0; i < (still ? 1 : 4); i++) { c.sound('hit_earth', .25, 1.3); part(dim, 'earth_smoke', add(q, d, -6 + i * 1.6), { n: 2, radius: .5 }); await c.wait(still ? 16 : 11); }
  c.shot(add(add(up(c.at, 1.9), d, 1.5), r, .8), up(q, 1.45), 70); act(c, e, 'f.signal', 30, 'idle'); await c.wait(16); c.sound('swing_heavy', .5); await c.title(`§c§l${R.name}`, `§7${R.title}`, 34);
  c.cam(add(add(up(q, 1.75), d, 2.1), r, .5), up(q, 1.62)); c.shot(add(add(up(q, 1.7), d, 1.7), r, .3), up(q, 1.62), 80); await speak(c, who, e, RIVAL[id].meet[Math.min(2, n)], ['g.talk_a', 'f.fist', 'g.talk_c']); c.cam(add(add(up(c.at, 1.6), d, -2.6), r, 1.1), mixUp(c.at, q)); act(c, e, 'f.nod', 26, 'guard');
  const d_ = data(c.p), show_ = d_.rank >= 4 && n < 2; a.out = await c.choice(who, `${n ? `You have beaten them ${n === 1 ? 'once' : `${n} times`}. They have been practising.` : 'They really do mean it.'}`, ['§c§lFight', 'Laugh at them', 'Walk away', ...(show_ ? ['§6§lShow them what you are'] : [])]);
  if (a.out === 1) { c.anim('g.laugh'); c.sound('crowd_gasp', .4); await c.wait(20); c.cam(add(add(up(q, 1.7), d, 1.8), r, -.5), up(q, 1.6)); act(c, e, 'g.enrage', 40, 'guard'); c.shake(.2, .5); await speak(c, who, null, RIVAL[id].laugh, undefined, { extra: -8 }); }
  else if (a.out === 2) { c.cam(add(add(up(q, 1.4), d, 3.4), r, 1.6), up(q, 1.4)); await speak(c, who, e, RIVAL[id].refuse, ['g.laugh', 'f.shrug'], { extra: -8 }); if (!still) await travel(c, e, add(q, d, -9), 34, { stance: 'walk', yaw: yawOf(d) + 180 }); }
  else if (a.out === 3) {
    const F = d_.auth ?? 'light'; c.cam(add(add(up(c.at, .5), d, -1.4), r, 1), up(c.at, 4)); c.anim('p.aura_on'); c.sound('ult_charge', 1); heavens(dim, F, c.at, 100, 50); gather(dim, F, () => c.p.isValid && up(c.at, 1.4), 26, 7); c.shake(.4, 1.4); await c.wait(26); avatar(c.p, F, { size: 6, life: 70 }); impact(dim, F, c.at, 6, 3, { noscar: true }); pillar(dim, F, c.at, 1.6, 40, 1); c.sound('ult_impact', 1); c.shake(1, .8);
    c.cam(add(add(up(q, 1), d, 2.6), r, -.8), up(q, 1.3)); act(c, e, 'g.stagger', 26, 'idle'); await c.wait(26); act(c, e, 'g.fall_kneel', 90, 'kneel'); c.shot(add(add(up(q, 1), d, 2.2), r, -.4), up(q, .9), 60); await c.wait(24); await speak(c, who, null, pick(['Ah. I see. There has been a misunderstanding.', 'I have suddenly remembered that I left something on the stove.', 'Oh. Oh, you are REALLY one.']), undefined);
  } else { c.cam(add(add(up(mixUp(c.at, q), -.6), r, 6.5), d, 0), mixUp(c.at, q)); c.anim('f.guard'); act(c, e, 'f.cry', 30, 'guard'); c.sound('horn', .5, 1.3); wave(dim, A, q, 9); await c.wait(26); }
}, { always: true, must: true, max: 90, replay: false });
const mixUp = (a, b) => V((a.x + b.x) / 2, Math.max(a.y, b.y) + 1.4, (a.z + b.z) / 2);
/** Afterwards. They are on one knee, and it is your turn to say something. a.out: 0 hand, 1 lesson, 2 bow. */
scene('rival_end', 'One Knee', async (c, a) => {
  const { id, c: q, n } = a, who = 'rival_' + id, dim = c.dim; let d = flat(sub(c.at, q)); if (!(Math.hypot(d.x, d.z) > .1)) d = V(0, 0, 1); const r = right(d), me = groundAt(dim, up(add(q, d, 2.6), 2), 5); const e = c.actor(who, q, { size: 1.08, yaw: yawOf(d), pose: 0 }); pose(e, 'kneel'); if (Math.abs(me.y - q.y) < 2.5) safe(() => c.p.teleport(me, { rotation: { x: 0, y: yawOf(sub(q, me)) } }));
  c.fov(54, 4); c.cam(add(add(up(q, .7), d, 1.9), r, -1.3), up(q, 1)); c.shot(add(add(up(q, .7), d, 1.6), r, -.9), up(q, 1), 90); c.sound('cine_heart', .6); await c.wait(18); await speak(c, who, null, RIVAL[id].kneel[Math.min(2, n - 1)]); c.cam(add(add(up(q, 2.2), d, 5), r, 1.6), up(q, .9));
  a.out = await c.choice(who, n >= 3 ? 'They are not getting up until you say something. They look relieved.' : 'They are waiting for you to say something.', n >= 3 ? ['§6§lStand with me', 'Go home. You did well.'] : ['Offer a hand', 'Show them what they did wrong', 'Make them bow']);
  if (n >= 3 && a.out === 0) { c.anim('f.reach_out'); await c.wait(16); act(c, e, 'f.get_up', 34, 'idle'); c.cam(add(add(up(q, 1.7), d, 2.4), r, .8), up(q, 1.5)); await c.wait(34); await speak(c, who, e, RIVAL[id].join, ['f.nod', 'g.talk_a']); act(c, e, 'g.bow', 40, 'idle'); burst(dim, 'light', up(q, 1), 2, .6); c.sound('sys_follower', 1); await c.wait(36); }
  else if (a.out === 0) { c.anim('f.reach_out'); await c.wait(18); act(c, e, 'f.get_up', 34, 'idle'); await c.wait(30); act(c, e, 'f.nod', 22, 'idle'); await c.wait(20); }
  else if (a.out === 1) { c.anim('p.atk1'); act(c, e, 'f.get_up', 30, 'guard'); await c.wait(24); c.anim('p.atk3'); act(c, e, 'f.parry', 12, 'guard'); c.sound('parry', .8); await c.wait(16); act(c, e, 'f.nod', 26, 'idle'); await c.wait(22); }
  else { c.anim('p.suppress'); act(c, e, 'g.prostrate', 60, 'down'); c.sound('god_press', .7); await c.wait(44); }
}, { always: true, must: true, max: 60, replay: false });
export const beaten = [], lost = []; // (p, id, times)
/** Everything from the first word to the last. o.at: where they stand, o.still: they were waiting there already. */
export async function meet(p, id, o = {}) {
  const r = run(p); if (r.rival || fightOf(p) || inScene(p)) return null; r.rival = id; r.safeT = now() + 60;
  try {
    const dim = p.dimension; let q = o.at; if (!q) { const f = flat(p.getViewDirection()); for (const k of [5, 4, 6, 3]) { const z = groundAt(dim, up(add(p.location, f, k), 3), 7); if (Math.abs(z.y - p.location.y) < 2.6) { q = z; break; } } q ??= { ...p.location }; }
    const S = rec(p, id), n = level(p, id), a = { id, c: q, still: o.still }; S.seen = S.l; touch(p); r.toasts.length = 0; await play(p, 'rival_meet', a); if (!p.isValid || !alive(p)) return null; const out = a.out ?? 0, R = RIVALS[id];
    if (out === 2) { S.r = (S.r ?? 0) + 1; touch(p); doubt(p, 2); return 'refused'; }
    if (out === 3) { believe(p, 6); addXp(p, need(data(p).level) * .3); essence(p, 5); S.f = (S.f ?? 0) + 1; touch(p); toast(p, 'done', `${R.name} has fainted`, '§7They will want to try again, once they can stand.'); celebrate(p, 'form'); return 'fled'; }
    const d = data(p), st = { ...BOSS_STATS.rival, name: R.name }, t0 = now(), won = await challenge(p, 'rival', { at: q, R: 20, def: rivalDef(id, n, out === 1), st, name: `§c${R.name}`, look: IDS.indexOf(id), tough: 1.7 / (1 + n * .5) / (out === 1 ? 1.15 : 1), dmg: (.75 + d.rank * .09 + n * .16) * (out === 1 ? 1.2 : 1) });
    if (!p.isValid) return null; if (!won) { if (!alive(p) || (r.lostT ?? 0) >= t0) lose(p, id); return 'lost'; }
    const m = S.w = S.w + 1; touch(p); heal(p, 12); const z = safe(() => dim.getEntities({ type: 'gs:actor', location: p.location, maxDistance: 1 })) && p.location, f = flat(p.getViewDirection()), at = groundAt(dim, up(add(z, f, 2.6), 2), 5), b = { id, c: Math.abs(at.y - z.y) < 2.5 ? at : { ...z }, n: m }; await play(p, 'rival_end', b); if (!p.isValid) return 'won';
    const k = (1 + n * .5) * (out === 1 ? 1.4 : 1), e = Math.round((10 + d.rank * 4) * k); essence(p, e); addXp(p, need(d.level) * .8 * k); give(p, 'minecraft:emerald', Math.round(4 + m * 3)); if (m >= 2) give(p, 'celestial_ingot', m); if (b.out === 0) believe(p, 10 + d.rank * 2); else if (b.out === 1) { S.k = (S.k ?? 0) + 1; believe(p, 5); addXp(p, need(d.level) * .3); } else if (m < 3) { d.faith = Math.max(0, d.faith - 2); touch(p); believe(p, 14); }
    if (m >= 3) { S.ally = b.out === 0 ? 1 : 2; touch(p); if (R.weapon && Math.random() < .5) give(p, 'god_core', 1); if (b.out === 0) { if (!recruit(p, 'champion', R.name.replace(/^(Lady|Old|Sister|Magister|Captain|The) /, '').split(' ')[0])) S.ally = 0, S.w = 2; } if (S.ally) toast(p, 'legend', R.name, S.ally === 1 ? '§6fights for you now' : '§7goes home, and tells the truth about you'); if (IDS.filter(x => rec(p, x).ally).length === 6) title(p, 'humbler'); }
    else toast(p, 'done', `${R.name} is beaten`, `§b+${e} Essence`); celebrate(p, 'boss'); for (const h of beaten) safe(() => h(p, id, m)); return 'won';
  } catch (e) { log('rival', e); return null; } finally { if (p.isValid) run(p).rival = null; }
}
function lose(p, id) { const S = rec(p, id); S.l++; touch(p); doubt(p, 4); later(60, () => p.isValid && bark(p, 'rival_' + id, RIVAL[id].boast)); for (const h of lost) safe(() => h(p, id)); }
export { lose };
/** Somebody is coming up the road, and they are looking at you. */
export async function approach(p, id = nextRival(p)) {
  if (!id) return false; bark(p, 'rival_' + id, pick(['You there! The shiny one!', 'HEY! GOD!', 'There you are. I have walked for DAYS.', 'So it is true. Somebody that small.', 'Turn around. I do not fight backs.']), false) || tell(p, `${RIVALS[id].name}: §fYou there!`); psnd(p, 'horn', .4, 1.4); toast(p, 'warn', RIVALS[id].name, '§fwants a word with you', true);
  for (let i = 0; i < 12; i++) { await wait(5); if (!p.isValid || !alive(p) || fightOf(p) || inScene(p)) return false; } return (await meet(p, id)) !== null;
}
/** Waiting in a village ring until somebody comes. They stand there as themselves, and can be spoken to. */
export function stand(dim, id, q, yaw = 0) { try { const e = dim.spawnEntity('gs:boss_rival', q, { initialRotation: yaw }); e.addTag('gs_wait'); e.addTag('rival:' + id); e.setProperty('gs:look', IDS.indexOf(id)); e.nameTag = `§c${RIVALS[id].name}\n§7${RIVALS[id].title}`; e.triggerEvent('gs:hold'); return e; } catch (x) { log('stand', x); } }
export const waiting = e => e.getTags().find(t => t.startsWith('rival:'))?.slice(6);
export async function touchRival(p, e) { const id = waiting(e); if (!id || !e.isValid) return; const q = { ...e.location }; e.remove(); return meet(p, id, { at: q, still: true }); }
