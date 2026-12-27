// Taps every switch on every settings page a full round: each tap has to change the save, and the round has to end where it began.
import { hero, ok, setAnswer } from './index.js';
import { data } from '../core/store.js';
import { settings } from '../systems/ui.js';
export default async () => {
  const p = await hero('Tuner', 'time', 5, 30), d = data(p), S0 = JSON.stringify(d.set), plain = t => t.replace(/§./g, '').split('\n')[0]; let rows = 0;
  for (const page of ['Cinematics', 'Display', 'Effects', 'Sound', 'Movement', 'People']) for (let i = 0, n = 9; i < n; i++) for (let k = 0; k < 6; k++) {
    let done = false; const before = JSON.stringify(d.set); setAnswer((q, f) => { const B = f.gsButtons.map(plain); if (/Settings/.test(f.gsTitle)) return done ? B.length - 1 : B.indexOf(page); n = B.length - 1; if (!done) { done = true; return i; } return n; });
    await settings(p); if (JSON.stringify(d.set) === before) { ok(false, `${page} ${i} changes nothing`); break; } if (!k) rows++;
  }
  ok(rows === 19, `${rows} settings`); ok(JSON.stringify(d.set) === S0, 'a full round ends where it began');
};
