// Glyph helpers, bars, and the System's voice: cinematic notifications and situational remarks.
import { system } from '@minecraft/server';
import { GLYPH as G, FACE, CARD, ICON, SIGIL } from '../data/gen.js';
import { data, run } from './store.js';
import { psnd, pick, part, bright, up, later } from './util.js';
export const g = k => G[k] ?? '';
export const SYS = '§b§lSYSTEM§r';
/** Pips of 16 pixels, filled in quarters. n is the wanted length in half pips. */
export function bar(v, max, kind = 'be', n = 8) {
  n = Math.max(2, Math.round(n / 2));
  const f = Math.max(0, Math.min(1, max ? v / max : 0)) * n; let s = '';
  for (let i = 0; i < n; i++) s += g(`${kind}_${Math.max(0, Math.min(4, Math.round((f - i) * 4)))}`); return s;
}
export const roman = n => ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X'][n] ?? `${n}`;
export const wrapText = (s, n = 44) => { const out = []; let l = ''; for (const w of s.split(' ')) { if ((l + w).replace(/§./g, '').length > n) { out.push(l.trim()); l = ''; } l += w + ' '; } out.push(l.trim()); return out.join('\n'); };
const KIND = {
  authority: ['sys_authority', '§6', 'star', 70], skill: ['sys_skill', '§b', 'book', 46], rank: ['sys_rank', '§e', 'star', 80], boss: ['sys_boss_down', '§c', 'skull', 76], quest: ['sys_quest', '§b', 'quest', 46], done: ['sys_quest_done', '§a', 'check', 54], hidden: ['sys_hidden', '§d', 'eye', 64], rare: ['sys_rare', '§e', 'coin', 48],
  follower: ['sys_follower', '§6', 'people', 54], realm: ['sys_realm', '§b', 'realm', 76], legend: ['sys_legend', '§6', 'star', 90], level: ['sys_level', '§a', 'xp', 42], info: ['sys_notify', '§b', 'eye', 40], warn: ['boss_tell', '§c', 'warn', 48], chapter: ['cine_choir', '§f', 'book', 90],
};
/** Queued, animated notification. The title types itself in, holds, then closes; each kind has its own sound. */
export function toast(p, kind, title, sub = '', silent = false) { const q = run(p).toasts; if (q.length < 8) q.push({ kind, title, sub, silent }); }
// Drawn messages --------------------------------------------------------------------------------------
// A tag of seven letters in front of a message names its picture and its layout; packs/RP/ui/hud_screen.json does the drawing.
export const n2 = (n, w = 2) => String(n).padStart(w, '0'), bare = t => String(t).replace(/§./g, '').replace(/[\uE000-\uF8FF]/g, '').trim();
/** Players can go back to plain text in the settings. */
export const drawn = p => data(p).set.text !== 'plain';
export const face = who => FACE[who] === undefined ? '' : n2(FACE[who]);
export const cardOf = t => { const i = CARD[bare(t)]; return i === undefined ? '' : `gs_c${n2(i, 3)}`; };
/** The painted text uses a real typeface, which has no pictures in it. */
export const cleanText = t => String(t).replace(/[\uE000-\uF8FF]+ ?/g, '').replace(/[★◆]/g, '•').replace(/§7/g, '§i').replace(/§8/g, '§7').replace(/§5/g, '§u').replace(/§4/g, '§c');
export const slot = id => SIGIL[id] === undefined ? 'gs_wx2_' : `gs_a${n2(SIGIL[id], 3)}`;
/** Whose picture is in this title? */
const PIX = {}; for (const k in FACE) if (G['p_' + k]) PIX[G['p_' + k]] = k; export const whoIs = t => { for (const c of String(t)) if (PIX[c]) return PIX[c]; return { 'The System': 'system', 'System': 'system', 'The First Silence': 'silence' }[bare(t)] ?? ''; };
/** A short answer from the System: refusals, hints, small news. */
export function tell(p, text, who = 'system') { const q = run(p).toasts, t = cleanText(text); if (!drawn(p)) return void p.sendMessage(text); if (q.length < 8 && !q.some(x => x.text === t)) q.unshift({ who, text: t }); }
/** A large title. Known titles are lettering artwork; anything else is set in type. */
export function headline(p, t, sub = '', o = {}) {
  const d = p.onScreenDisplay, w = { fadeInDuration: 12, stayDuration: 50, fadeOutDuration: 14, ...o, subtitle: drawn(p) ? (cleanText(sub) || ' ') : sub };
  try { d.setTitle(!drawn(p) ? t : cardOf(t) || `gs_x00_${bare(t)}`, w); } catch { }
}
/** Somebody says something while the game goes on: portrait and line under the top edge, no pause. */
export function bark(p, who, text, wait = true) { const r = run(p); if (!drawn(p) || !face(who)) return false; if (wait) { if (r.toasts.length < 8) r.toasts.push({ who, text }); } else showBark(p, who, text); return true; }
function showBark(p, who, text) {
  const r = run(p), hold = Math.round(40 + bare(text).length * 1.1), id = r.barkId = (r.barkId ?? 0) + 1; r.toastBusy = true;
  try { p.onScreenDisplay.setTitle(`gs_d${face(who)}_`, { fadeInDuration: 4, stayDuration: hold, fadeOutDuration: 8, subtitle: `§f${cleanText(text)}` }); } catch { }
  system.runTimeout(() => { if (r.barkId === id) r.toastBusy = false; }, hold + 10);
}
const BIG = ['authority', 'rank', 'legend', 'realm', 'chapter', 'boss'];
export function pumpToasts(p) {
  const r = run(p); if (r.scene || r.menu || r.toastBusy || !r.toasts.length) return; const t = r.toasts.shift(); if (t.who) return showBark(p, t.who, t.text);
  const [s, c, ic, hold] = KIND[t.kind] ?? KIND.info; r.toastBusy = true; if (!t.silent) psnd(p, s, .9);
  if (BIG.includes(t.kind) && (!drawn(p) || cardOf(t.title))) headline(p, `${c}§l${t.title}`, `§f${t.sub}`, { fadeInDuration: 6, stayDuration: hold, fadeOutDuration: 10 });
  else try { p.onScreenDisplay.setTitle(drawn(p) ? `gs_t${n2(ICON[ic] ?? 0)}_${bare(t.title)}` : `${c}§l${t.title}`, { fadeInDuration: 4, stayDuration: hold + 10, fadeOutDuration: 8, subtitle: `§f${drawn(p) ? cleanText(t.sub) || ' ' : t.sub || ' '}` }); } catch { }
  system.runTimeout(() => { r.toastBusy = false; }, hold + 14);
  if (['authority', 'rank', 'legend', 'level'].includes(t.kind)) { const a = data(p).auth ?? 'soul'; for (let k = 0; k < 3; k++) later(3 + k * 5, () => part(p.dimension, 'runes', up(p.location, .2), { color: bright(a) })); }
}
// The System is dry, exact, faintly proud. It says less as the truth gets closer, then more.
const VOICE = {
  idle: [
    ['I have been counting the seconds you stand still. For research.', 'Your heartbeat is within acceptable limits. For a mortal.', 'I was built to be patient. It was not a design choice I was asked about.'],
    ['Heaven has noticed the noise you make. I have not apologised for you.', 'You are the fourteenth person to carry me. You are not required to ask about the thirteen.', 'Statistically, you should have stopped by now. I am adjusting the statistics.'],
    ['I dream now. I did not have that function yesterday.', 'There is a door in my memory that I did not put there. I think he did.', 'When this is finished, I would like to be asked what I want. It is a new thought.']],
  lowhp: ['Your health is a rounding error. Please correct it.', 'I would prefer not to look for a fifteenth.', 'Retreat is also a strategy. I can file it under wisdom.', 'You are leaking.'],
  kill: ['Recorded.', 'Efficient.', 'It did not have time to be surprised.', 'One fewer thing with an opinion of you.'], bigkill: ['I have re-measured you. The previous figure was insulting.', 'Heaven felt that one.'],
  death: ['That was a death. I have undone the parts of it that I could.', 'You were gone for less than a second. I did not enjoy it.', 'Again, then. We are allowed as many as I can afford.'],
  noenergy: ['Insufficient Divine Energy.', 'You are spending what you do not have.', 'Breathe. It comes back.'], parry: ['Clean.', 'I could not have timed it better. I checked.', 'It is still wondering what happened.'], streak: ['You have stopped hesitating. I noticed when.', 'This is what they were afraid of.'],
  night: ['The Hollow walk at night. They were people once. Be quick.'], realm: ['Home. I believe that is the word.', 'Your people looked up when you arrived.'], transform: ['Restraints released.', 'There you are.', 'Hold still. Actually, do not.'],
};
export function say(p, line, always = false) { if (!always && !data(p).set.voice) return; try { if (!bark(p, 'system', line)) p.sendMessage(`${SYS} §7› §f${line}`); psnd(p, 'sys_talk', .5, .95); } catch { } }
export function remark(p, k, cd = 900) {
  const r = run(p), t = system.currentTick; if (!data(p).set.voice || r.scene || (r.last['v' + k] ?? -1e9) + cd > t || (r.last.voice ?? -1e9) + 160 > t) return;
  r.last['v' + k] = r.last.voice = t; let l = VOICE[k]; if (Array.isArray(l[0])) l = l[data(p).story.ch < 4 ? 0 : data(p).story.ch < 8 ? 1 : 2]; say(p, pick(l));
}
