// The pantheon: opinions with memory, relationships between gods, audiences, gifts, blessings, and visits you did not ask for.
import { world } from '@minecraft/server';
import { ActionFormData } from '@minecraft/server-ui';
import { V, add, up, flat, sub, polar, TAU, rnd, pick, wait, later, go, now, safe, log, alive, anim, burst, wave, sigil, trail, snd, psnd, groundAt, yawOf, clamp, dist2, part } from '../core/util.js';
import { data, run, touch } from '../core/store.js';
import { g, toast, say, bar } from '../core/text.js';
import { show, STYLE, portrait } from './cinematic.js';
import { AUTH, GODS } from '../data/content.js';
import { TALK, ABOUT } from '../data/gods.js';
import { SIDES } from '../data/quests.js';
import { essence, give, take, count, addXp, need } from './progress.js';
import { sideOf, acceptSide, emit, bossGate, step, speak } from './quests.js';
import { fightOf } from './bosses.js';
import { foes } from './combat.js';
const day = () => Math.floor(world.getAbsoluteTime() / 24000);
export const godState = (p, k) => data(p).gods[k] ??= { o: TALK[k].o, m: {} };
export const mood = o => o <= -20 ? 0 : o >= 35 ? 2 : 1;
export const moodName = o => o <= -50 ? '§4Hates you' : o <= -20 ? '§cHostile' : o < 0 ? '§6Wary' : o < 20 ? '§7Curious' : o < 40 ? '§fFriendly' : o < 70 ? '§aTrusts you' : '§bDevoted';
/** Changes an opinion. Friends of that god hear about it, and so do their rivals. */
export function op(p, k, n, quiet) {
  const G = godState(p, k), a = G.o; G.o = clamp(Math.round(G.o + n), -100, 100); touch(p); if (moodName(a) !== moodName(G.o)) toast(p, G.o > a ? 'info' : 'warn', GODS[k].name, moodName(G.o)); else if (!quiet && n) p.sendMessage(`§8${portrait(k)} ${GODS[k].name} ${n > 0 ? '§a▲' : '§c▼'}${Math.abs(Math.round(n))}`);
  if (Math.abs(n) >= 5) { for (const f of TALK[k].fr) if (data(p).gods[f]) data(p).gods[f].o = clamp(data(p).gods[f].o + Math.round(n * .2), -100, 100); for (const f of TALK[k].ri) if (data(p).gods[f]) data(p).gods[f].o = clamp(data(p).gods[f].o - Math.round(n * .15), -100, 100); }
}
export const known = d => Object.keys(GODS).filter(k => d.gods[k]);
/** Which gods can be called. The whole court may be petitioned once heaven has noticed the player. */
export const reachable = d => d.story.ch === 9 && d.story.step > 0 ? [] : d.story.ch >= 4 ? Object.keys(GODS).filter(k => k !== 'orivane' || d.seen.truth) : known(d);
const present = new Map(); // entity id -> { god, p }
export const isPresent = e => present.has(e.id);
export const cost = d => Math.max(3, 10 - (d.realm?.b.summoning ?? 0) * 3);
export async function audience(p, k, free) {
  const d = data(p), r = run(p); if (r.guest || r.act || fightOf(p) || r.scene) { p.sendMessage('§7Not now.'); return false; } if (foes(p, p.location, 14, 1).length) { p.sendMessage('§7Something nearby would interrupt. Find a quieter place.'); return false; } if (!free && d.essence < cost(d)) { p.sendMessage(`§7An audience costs ${cost(d)} Essence.`); psnd(p, 'sys_deny'); return false; } if (!free) essence(p, -cost(d));
  const dim = p.dimension, a = GODS[k].auth, f = flat(p.getViewDirection()), q = groundAt(dim, up(add(p.location, f, 4), 2), 8); r.guest = k; let e; try {
    sigil(dim, a, up(q, .05), 4, 3); psnd(p, 'cast_' + a, .8, .7); for (let i = 0; i < 6; i++) { burst(dim, a, up(q, 5 - i * .8)); await wait(4); } e = dim.spawnEntity('gs:god_' + k, q, { initialRotation: yawOf(sub(p.location, q)) }); present.set(e.id, { god: k, p: p.id }); e.nameTag = `${AUTH[a].code}${GODS[k].name}`; anim(e, 'g.arrive'); wave(dim, a, q, 12); await wait(24); if (!p.isValid) return false;
    const G = godState(p, k); await talk(p, k, e); if (!p.isValid) return true; anim(e, 'g.bow'); await wait(24); const first = G.m.seen !== day(); G.m.seen = day(); d.stats.audiences = (d.stats.audiences ?? 0) + 1; const S = d.story.flags.aud ??= []; if (d.story.ch === 4 && d.story.step === 1) { if (!S.includes(k)) { S.push(k); emit(p, 'audience'); } } if (first && G.o < 90) G.o += 1; touch(p); return true;
  } catch (x) { log('audience', x); return false; } finally { r.guest = null; if (e?.isValid) { const z = e.location; burst(dim, a, up(z, 1), 4, .6); wave(dim, a, z, 10); snd(dim, 'cast_' + a, z, .6, 1.3); present.delete(e.id); safe(() => e.remove()); } }
}
const I = n => 'textures/gs/ui/' + n;
/** The conversation. Everything here is remembered: what has been told, given, asked and promised. */
export async function talk(p, k, e) {
  const d = data(p), G = godState(p, k), T = TALK[k], [c, name] = STYLE[k]; let say1 = T.g[mood(G.o)]; if (G.m.last && G.o > -20 && day() - G.m.last > 6) say1 = `It has been ${day() - G.m.last} days. I noticed. ` + say1; G.m.last = day(); if (d.seen.truth && !G.m.truth && k !== 'orivane') { G.m.truth = 1; say1 += '\n\n§7(They look past you, at the place where the System would be standing.)§f\n...So that is where he went.'; } touch(p);
  while (p.isValid) {
    const B = [], add_ = (t, ic, f) => B.push([t, ic, f]); const side = sideOf(k), S = side && d.side[side]?.s; const terms = step(d)?.ev === 'terms' && k === 'karthos';
    if (terms) add_('§l"My terms."', 'talk', async () => terms_(p, e)); add_('Your story', 'story', () => { const n = G.m.h ?? 0, t = T.h[n % T.h.length]; if (n < T.h.length) { G.m.h = n + 1; op(p, k, 2, true); } anim(e, 'g.talk_b'); return n && mood(G.o) === 0 && n >= 1 ? 'You have not earned the rest of it.' : t; });
    add_('The other gods', 'gods', () => gossip(p, k, e)); add_('The First Silence', 'talk', () => { anim(e, 'g.look'); return T.s; }); add_('What am I, to you?', 'title', () => { anim(e, 'g.talk_a'); return ABOUT.find(([f]) => safe(() => f(d, k), false))[1]; });
    if (side && S !== 3 && (G.o >= -10 || k === 'zerakh')) add_(S === 1 ? 'About that errand...' : '§eCan I help you?', 'quests', async () => { if (S === 1) return `§7${SIDES[side].t}.\n\n§f${pick(['Whenever you like.', 'I am not counting the days. I am, a little.', 'Take your time.'])}`; const r = await show(p, new ActionFormData().title(`${portrait(k)} ${c}${name}`).body(`§f${SIDES[side].ask}\n\n§7${SIDES[side].t}`).button('§aI will do it').button('Not today')); if (r.selection === 0) { acceptSide(p, side); anim(e, 'g.bow'); return 'Thank you.'; } return 'Another time, then.'; });
    add_('Offer a gift', 'gift', () => gift(p, k, e)); if (G.o >= 30) add_('Ask for a blessing', 'pray', () => bless(p, k, e)); if (T.duel && d.boss[k] && d.rank >= 6) add_('§cA friendly fight?', 'fight', async () => { run(p).duel = k; return null; }); add_('Take your leave', 'leave', () => null);
    const f = new ActionFormData().title(`${portrait(k)} ${c}${name}§r §8${GODS[k].title}`).body(`§f${say1}\n\n§8${moodName(G.o)} ${bar(G.o + 100, 200, 'be', 8)}\n`); for (const [t, ic] of B) f.button(t, I(ic)); if (d.set.voice) psnd(p, 'god_talk', .5); const r = await show(p, f); if (r.canceled || r.selection === undefined) break; const n = await B[r.selection][2](); if (!n) break; say1 = n;
  } if (run(p).duel === k) { run(p).duel = null; later(50, () => go(() => bossGate(p, k, p.location))); }
}
async function gossip(p, k, e) {
  const T = TALK[k], G = godState(p, k), L = Object.keys(T.r), F = new ActionFormData().title(`${portrait(k)} Whom do you mean?`).body('§7Gods talk. Whatever you say here will be repeated.'); L.forEach(x => F.button(GODS[x].name, I('god_' + x))); const r = await show(p, F); if (r.canceled) return 'Never mind, then.'; const x = L[r.selection]; anim(e, 'g.talk_c');
  const q = await show(p, new ActionFormData().title(`${portrait(k)} ${GODS[k].name}`).body(`§f${T.r[x]}`).button(`Speak well of ${GODS[x].name}`).button('Say nothing').button(`Agree, and add something worse`)); if (q.canceled || q.selection === 1) return 'Hm. Discreet. I will remember that.'; const well = q.selection === 0, liked = T.fr.includes(x), key = 'g' + x + day(); if (G.m.gk === key) return 'You already told me what you think.'; G.m.gk = key; godState(p, x); op(p, k, well === liked ? 5 : -4); op(p, x, well ? 5 : -7); return well ? (liked ? 'Yes. Yes, exactly that. I will tell them that you said so.' : 'Do you really think so? How disappointing. How interesting.') : (liked ? 'Careful. That is somebody I love.' : 'Ha. You did not hear it from me. They certainly will.');
}
async function gift(p, k, e) {
  const T = TALK[k], G = godState(p, k), nice = i => i.replace(/^.*:/, '').replace(/_/g, ' '), have = T.like.filter(i => count(p, i)), held = safe(() => p.getComponent('minecraft:inventory').container.getItem(p.selectedSlotIndex)); if (G.m.gd === day()) return 'You have given me something today already. Do not spoil me. I would like it far too much.';
  const L = [...have]; if (held && !L.includes(held.typeId) && !/^gs:(system|divine_focus|realm_key|weapon_|regalia|sigil|dormant)/.test(held.typeId)) L.push(held.typeId); if (!L.length) return `§7(You have nothing suitable. They glance at ${{ thunder: 'the sky', water: 'the sea', fire: 'your empty hands', earth: 'a stone' }[GODS[k].auth] ?? 'something behind you'} and say nothing about it. Hold an item to offer it.)`;
  const f = new ActionFormData().title(`${portrait(k)} Offer a gift`).body('§7What do you hold out?'); L.forEach(i => f.button(`§l${nice(i)}`)); f.button('Nothing, after all'); const r = await show(p, f); if (r.canceled || r.selection === L.length) return 'It is the thought, I suppose.'; const i = L[r.selection]; if (!take(p, i, 1)) return 'It seems to have wandered off.'; G.m.gd = day(); const good = T.like.includes(i); op(p, k, good ? 12 : 2); anim(e, good ? 'g.cheer' : 'g.bow'); G.m.liked = good ? i : G.m.liked; return good ? { vaelkor: 'For ME? Ha! I am going to hit something with it!', ignara: 'Oh. Oh, you remembered. Do not look at me for a minute.', dromund: '...I will... keep it. Longer than... you would believe.', nihara: 'It does not make any sound at all. Thank you.' }[k] ?? 'You noticed. Nobody notices. Thank you.' : 'How... considerate. I shall put it with the others.';
}
function bless(p, k, e) { const T = TALK[k], G = godState(p, k), [n, desc, L] = T.bless; if (G.m.bd === day()) return 'Once each day. Even I have to put it down somewhere in between.'; G.m.bd = day(); touch(p); for (const [id, a] of L) safe(() => p.addEffect(id, /five/.test(desc) ? 6000 : 12000, { amplifier: a, showParticles: false })); if (k === 'mourne') run(p).buff.mercy = { until: now() + 12000, v: 1 }; anim(e, 'g.cheer'); burst(p.dimension, GODS[k].auth, up(p.location, 1), 4, .6); psnd(p, 'sys_rare', .7); toast(p, 'rare', n, `§7${desc}`); return `${n}. Spend it well.`; }
async function terms_(p, e) { const d = data(p), r = await show(p, new ActionFormData().title(`${portrait('karthos')} §cKarthos`).body('§fYou walked into my camp alone. Either you are a fool, or you have something to say. Say it.').button('"You have never finished a war. Finish this one."').button('"Take me instead of the villages."').button('"Vaelkor is laughing because he is afraid of losing you."')); const n = r.selection ?? 0; anim(e, ['g.stagger', 'g.bow', 'g.look'][n]); op(p, 'karthos', [8, 14, 10][n]); if (n === 2) op(p, 'vaelkor', 6); d.story.flags.terms = n; later(30, () => emit(p, 'terms')); return ['...No one has said that to me in nine hundred years. The villages may stand. You and I will settle it: one field, one blade each.', 'A trade. Yourself, for eleven villages. Do you know how many generals have offered me that? None. I accept. Come when you are ready.', 'He said that? No. He would not. ...He would laugh. Yes. Very well. No villages. Only you and I, and then I will go and speak to him.'][n]; }
/** Gods act without being asked: gifts from those who love you, trouble from those who do not. */
export async function visit(p) {
  const d = data(p), L = known(d).map(k => [k, d.gods[k].o]).filter(([k, o]) => Math.abs(o) >= 30); if (!L.length || !d.awake || d.story.ch === 9) return; const [k, o] = pick(L), [c, n] = STYLE[k], dim = p.dimension, a = GODS[k].auth; if (fightOf(p) || run(p).act || run(p).scene) return;
  if (o > 0) { const q = groundAt(dim, up(add(p.location, flat(p.getViewDirection()), 2.5), 2), 6); sigil(dim, a, up(q, .05), 1.6, 3); for (let i = 0; i < 5; i++) { trail(dim, a, up(q, 5 - i)); await wait(3); } burst(dim, a, up(q, .5), 2, .3); const it = pick([['essence_shard', 5], ['divine_nectar', 1], ['celestial_ingot', 2], ['starsilk', 1]]); give(p, it[0], it[1]); speak(p, k, pick(['I was thinking of you. Here.', 'No reason. Take it.', 'Somebody left this on my altar. You will use it better.'])); toast(p, 'rare', `A gift from ${n}`, ''); }
  else { speak(p, k, pick(['I have not forgotten.', 'With my compliments.', 'Let us see whether you are still pleased with yourself.'])); for (let i = 0; i < 2 + (o < -60); i++) { const q = groundAt(dim, up(polar(p.location, rnd(TAU), 9), 4), 14); burst(dim, a, up(q, 1), 2, .4); await wait(8); safe(() => { const m = dim.spawnEntity(i ? 'gs:shade' : 'gs:hollow_knight', q); m.nameTag = `${c}Sent by ${n}`; }); } psnd(p, 'boss_tell', .8); }
}
