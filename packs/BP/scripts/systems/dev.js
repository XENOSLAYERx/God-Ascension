// Shortcuts for creators and reviewers: /scriptevent gs:dev <what> <value>. Needs cheats and operator rights, so ordinary play never touches it.
import { system } from '@minecraft/server';
import { data, run, touch, reset } from '../core/store.js';
import { go, up } from '../core/util.js';
import { isP } from './combat.js';
import { AUTH, GODS } from '../data/content.js';
import { CHAPTERS } from '../data/quests.js';
import { BOSS } from '../data/bosses.js';
import { sceneList, play } from './cinematic.js';
import { vitals, nametag, kit, give, grant } from './progress.js';
import { challenge } from './bosses.js';
import { KINDS_ } from './events.js';
import { recruit } from './realm.js';
import { unmark } from './sites.js';
import { believe, pilgrims, prayer, PRAY, celebrate, KINDS } from './worship.js'; import { wrath } from './combat.js';
const num = (v, lo, hi) => Math.max(lo, Math.min(hi, Math.floor(+v || lo)));
export const fresh = p => { const d = data(p); d.intro = 1; d.awake = true; touch(p); vitals(p); nametag(p); kit(p); return d; };
export const DEV = {
  rank: (p, v) => { const d = fresh(p); d.rank = num(v, 1, 10); d.level = Math.max(d.level, [1, 3, 8, 15, 23, 32, 42, 52, 62, 70][d.rank - 1]); touch(p); fresh(p); return `rank ${d.rank}, level ${d.level}`; },
  level: (p, v) => { const d = fresh(p); d.level = num(v, 1, 80); d.xp = 0; fresh(p); return `level ${d.level}`; }, essence: (p, v) => { fresh(p).essence += num(v, 1, 99999); return 'essence added'; }, points: (p, v) => { fresh(p).pts += num(v, 1, 200); return 'points added'; },
  authority: (p, v) => { if (!AUTH[v]) return 'one of: ' + Object.keys(AUTH).join(', '); fresh(p); grant(p, v); data(p).auth = v; touch(p); return v; }, evolve: (p, v) => { const d = fresh(p); if (!d.auth) return 'choose an authority first'; Object.assign(d.auths[d.auth], { trial: 3, evo: num(v, 1, 2) - 1 }); touch(p); return 'evolved'; },
  chapter: (p, v) => { const d = fresh(p); d.story.ch = num(v, 1, Object.keys(CHAPTERS).length); d.story.step = 0; d.story.n = 0; d.seen.step = ''; run(p).entered = null; unmark(p); touch(p); return `chapter ${d.story.ch}`; }, followers: (p, v) => { fresh(p); for (let i = 0; i < num(v, 1, 20); i++) if (!recruit(p)) break; return 'followers called'; },
  believers: (p, v) => { fresh(p); believe(p, num(v, 1, 9999)); return 'believers added'; }, pilgrims: (p, v) => { fresh(p); go(() => pilgrims(p, num(v, 3, 9))); return 'pilgrims are on their way'; }, prayer: (p, v) => { fresh(p); if (!PRAY[v]) return 'one of: ' + Object.keys(PRAY).join(', '); prayer(p, v); return v; },
  praise: (p, v) => { fresh(p); return `${celebrate(p, KINDS.includes(v) ? v : 'ult')} people answered`; }, wrath: p => { fresh(p); wrath(p, 100); return 'wrath is full'; },
  event: (p, v) => { fresh(p); if (!KINDS_[v]) return 'one of: ' + Object.keys(KINDS_).join(', '); const d = data(p); d.story.ch = Math.max(d.story.ch, 4); go(() => KINDS_[v](p)); return v; }, ally: (p, v) => { const d = fresh(p); if (!GODS[v]) return 'one of: ' + Object.keys(GODS).join(', '); d.story.ch = Math.max(d.story.ch, 4); d.gods[v] = { ...d.gods[v], m: d.gods[v]?.m ?? {}, o: 80 }; touch(p); return `${v} is devoted to you`; },
  items: p => { fresh(p); for (const [k, n] of [['celestial_ingot', 64], ['celestial_ingot', 64], ['god_core', 8], ['starsilk', 16], ['silence_fragment', 64], ['essence_shard', 64], ['divine_nectar', 8]]) give(p, k, n); return 'materials given'; },
  boss: (p, v) => { if (!BOSS[v]) return 'one of: ' + Object.keys(BOSS).join(', '); fresh(p); go(() => challenge(p, v, ['herald', 'warden'].includes(v) ? { at: up(p.location, 0) } : {})); return v; },
  scene: (p, v) => { const L = sceneList(); if (!L.some(s => s.id === v)) return 'one of: ' + L.map(s => s.id).join(', '); const a = data(p).auth ?? 'thunder', id = v === 'silence_intro' || v === 'silence_outro' ? 'silence' : 'vaelkor'; go(() => play(p, v, { a, god: AUTH[a].god, id, c: { ...p.location, z: p.location.z + 8 }, o: { ...p.location }, i: 0, name: 'Temple', lv: 1, first: true, n: data(p).rank }, { replay: true })); return v; },
  reset: p => { reset(p); return 'progress erased; leave and rejoin to begin again'; },
};
system.afterEvents.scriptEventReceive.subscribe(e => { if (e.id !== 'gs:dev') return; const p = e.sourceEntity; if (!isP(p)) return; const [k, v] = e.message.trim().split(/\s+/); p.sendMessage(DEV[k] ? `§8[dev] §7${DEV[k](p, v)}` : `§8[dev] §7/scriptevent gs:dev <${Object.keys(DEV).join(' | ')}> <value>`); }, { namespaces: ['gs'] });
