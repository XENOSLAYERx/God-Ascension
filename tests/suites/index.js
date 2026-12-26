// Runs the requested suites in order against the real modules of the add-on.
import { world, system } from '@minecraft/server';
import { SUITES, ARG } from './config.js';
import { io } from '../systems/cinematic.js';
import { data, run, flush } from '../core/store.js';
export const L = m => console.warn('[GS-TEST] ' + m);
let bad = 0, good = 0; export const ok = (c, m) => { if (c) good++; else { bad++; L('FAIL ' + m); } return c; };
export const wait = n => system.waitTicks(n), ov = () => world.getDimension('overworld');
export const har = (id, m) => ov().runCommand(`scriptevent har:${id} ${JSON.stringify(m)}`);
export async function until(f, t = 400, s = 4) { for (let i = 0; i < t; i += s) { let v; try { v = f(); } catch { } if (v) return v; await wait(s); } return false; }
export async function player(name = 'Tester', x = 0, z = 0) { try { ov().runCommand(`tickingarea add circle ${x} 0 ${z} 4 t_${name}`); } catch { } await until(() => ov().isChunkLoaded({ x, y: 64, z }), 600); await wait(20); const y = ov().getTopmostBlock({ x, z }).location.y + 1; har('spawn', { name, x, y, z }); const p = await until(() => world.getAllPlayers().find(q => q.name === name), 200); if (!p) throw new Error('no player ' + name); await until(() => p.isOnGround || p.isInWater, 200); return p; }
// Forms are answered by a queue of choices or by a function; everything shown is recorded.
export const forms = []; export let answer = () => 0; export const setAnswer = f => { answer = f; };
io.show = async (p, form) => { await wait(2); forms.push(form); const a = answer(p, form); return a === null || a === undefined ? { canceled: true } : typeof a === 'object' ? { canceled: false, ...a } : { canceled: false, selection: a }; };
import { ActionFormData } from '@minecraft/server-ui';
const A = ActionFormData.prototype; for (const [m, f] of [['title', (o, t) => { o.gsTitle = String(t); }], ['body', (o, t) => { o.gsBody = String(t); }], ['button', (o, t) => { (o.gsButtons ??= []).push(String(t)); }]]) { const old = A[m]; try { A[m] = function (...a) { f(this, ...a); return old.apply(this, a); }; } catch (e) { L('patch ' + e); } }
const T = {}; for (const s of SUITES) T[s] = () => import(`./${s}.js`);
world.afterEvents.worldLoad.subscribe(() => system.runTimeout(async () => {
  for (const c of ['gamerule domobspawning false', 'gamerule dodaylightcycle false', 'time set noon', 'weather clear 999999', 'difficulty easy']) try { ov().runCommand(c); } catch (e) { L(c + ' ' + e); }
  for (const s of SUITES) { L(`== ${s}`); const t = system.currentTick; try { await (await T[s]()).default(ARG); } catch (e) { bad++; L(`FAIL ${s} threw ${e} ${e?.stack}`); } L(`== ${s} took ${((system.currentTick - t) / 20).toFixed(0)}s`); }
  L(`RESULT ${good} passed, ${bad} failed`); L('DONE');
}, 40));
/** A player past the introduction, with the given authority and rank. */
export async function hero(name, a, rank = 10, level = 60, x = 0, z = 0) { const p = await player(name, x, z), d = data(p); Object.assign(d, { intro: 1, awake: true, rank, level, auth: a, energy: 300 }); d.set.voice = false; if (a) d.auths[a] ??= { uses: 0, trial: 1, n: 0 }; d.story.ch = 11; flush(p); await wait(50); return p; }
