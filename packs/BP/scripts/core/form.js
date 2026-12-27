// Menus. A form is described first and built when it is shown: painted (packs/RP/ui/server_form.json reads the tags in the title) or plain.
import * as UI from '@minecraft/server-ui';
import { bare, cardOf, cleanText, drawn, face, n2, whoIs } from './text.js';
const BLANK = 'gs_wxx_';
export class ActionFormData {
  constructor() { this.gsTitle = ''; this.gsBody = ''; this.gsButtons = []; this.icons = []; this.o = {}; }
  title(t) { this.gsTitle = String(t); return this; }
  body(t) { this.gsBody = String(t ?? ''); return this; }
  button(t, icon) { this.gsButtons.push(String(t)); this.icons.push(icon); return this; }
  /** who: portrait beside the text. sub: small line beside the name. energy, level: bars from 0 to 1. layout: h home, l list, w wide list, r reading, t and u conversation. */
  look(o) { Object.assign(this.o, o); return this; }
  tags() {
    const o = this.o, who = o.who ?? whoIs(this.gsTitle), f = who ? face(who) : '', own = o.layout === 'h', name = bare(this.gsTitle), art = f && !own ? '' : cardOf(name);
    const L = o.layout ?? (f ? (o.name ? 'u' : 't') : !bare(this.gsBody) ? 'w' : this.gsButtons.length < 3 || this.gsBody.length > 420 ? 'r' : 'l'), b = (k, v) => v === undefined ? BLANK : `gs_${k}${n2(Math.round(20 * Math.max(0, Math.min(1, v))))}_`;
    return `gs_l${L}__${art || BLANK}${f ? `gs_d${f}_` : BLANK}${b('h', o.energy)}${b('x', o.level)}${own || L === 't' ? o.sub ?? '' : L === 'u' ? `${name}${o.sub ? `  ${o.sub}` : ''}` : art ? '' : name}`;
  }
  build(p) {
    const f = new UI.ActionFormData(), d = drawn(p), c = d ? cleanText : x => x; f.title(d ? this.tags() : this.gsTitle).body(c(this.gsBody));
    this.gsButtons.forEach((t, i) => { const k = this.icons[i] ?? (d && /^(Back|Close|Farewell|Not today|Not yet|Look at the others)$/.test(bare(t)) ? 'textures/gs/ui/leave' : undefined); k ? f.button(c(t), k) : f.button(c(t)); }); return f;
  }
  show(p) { return this.build(p).show(p); }
}
/** Typed words. The game's own fields, in our frame. */
export class ModalFormData {
  constructor() { this.gsTitle = ''; this.calls = []; }
  title(t) { this.gsTitle = String(t); return this; }
  textField(...a) { this.calls.push(['textField', a]); return this; }
  submitButton(t) { this.calls.push(['submitButton', [t]]); return this; }
  build(p) { const f = new UI.ModalFormData(), a = cardOf(this.gsTitle); f.title(drawn(p) ? `gs_lc__${a || BLANK}${BLANK.repeat(3)}${a ? '' : bare(this.gsTitle)}` : this.gsTitle); for (const [m, a] of this.calls) f[m](...a); return f; }
  show(p) { return this.build(p).show(p); }
}
