// What is remembered. The laboratory, the money and the story belong to everybody in the world together; stars and guns to each player.
import { world, system } from '@minecraft/server';
import { log } from './util.js';
const fresh = () => ({ v: 1, cash: 150, ch: 1, st: 0, n: 0, cells: [], crew: [], up: {}, made: [], next: 1, day: 0, stats: { caught: 0, fused: 0, sold: 0, contracts: 0, escaped: 0 }, contract: null, end: null, set: { traffic: true, hud: true, music: true } });
let D = null; const R = new Map();
export function S() { if (!D) { try { D = { ...fresh(), ...JSON.parse(world.getDynamicProperty('sz:main') ?? '{}'), made: JSON.parse(world.getDynamicProperty('sz:made') ?? '[]') }; } catch (e) { log('save', e); D = fresh(); } } return D; }
let dirty = false; export const touch = () => { dirty = true; };
export function flush() { if (!D) return; dirty = false; try { const { made, ...rest } = D; world.setDynamicProperty('sz:main', JSON.stringify(rest)); world.setDynamicProperty('sz:made', JSON.stringify(made)); } catch (e) { log('save', e); } }
system.runInterval(() => dirty && flush(), 60);
export const restart = () => { D = fresh(); flush(); };
/** Things about one player that may be lost at any time. */
export const run = p => { let r = R.get(p.id); if (!r) R.set(p.id, r = { heat: 0, stars: 0, mag: {}, cd: {}, msg: null, carry: null, calm: 0 }); return r; }; export const forget = id => R.delete(id);
