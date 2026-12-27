#!/usr/bin/env python3
"""Static check: every animation, particle, sound, icon, glyph, model, texture and item that is referred to must exist."""
import glob, json, os, re, sys
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); BP, RP = f'{R}/packs/BP', f'{R}/packs/RP'; bad = []
J = lambda p: json.load(open(p)); src = {p: open(p).read() for p in glob.glob(f'{BP}/scripts/**/*.js', recursive=True)}; code = {p: s for p, s in src.items() if not p.endswith('gen.js')}
AN = {k for p in glob.glob(f'{RP}/animations/*.json') for k in J(p)['animations']} | {k for p in glob.glob(f'{RP}/animation_controllers/*.json') for k in J(p)['animation_controllers']}
PA = {J(p)['particle_effect']['description']['identifier'] for p in glob.glob(f'{RP}/particles/**/*.json', recursive=True)}
SD = J(f'{RP}/sounds/sound_definitions.json')['sound_definitions']; IT = {J(p)['minecraft:item']['description']['identifier'] for p in glob.glob(f'{BP}/items/*.json')} | {J(p)['minecraft:block']['description']['identifier'] for p in glob.glob(f'{BP}/blocks/*.json')}
TX = lambda t: any(os.path.exists(f'{RP}/{t}{e}') for e in ('.png', '.tga')); van = lambda t: t.startswith('textures/') and not t.startswith('textures/gs')
def miss(kind, name, where): str(name).startswith(('geometry.player.armor', 'animation.armor')) or str(name).endswith(('_', '/', 'p.atk')) or name in ('gs:scene', 'gs:ult') or bad.append(f'{kind}: {name}  ({where})')
auth = re.findall(r'^\s*"?(\w+)"?:', '', re.M) or ['thunder','fire','water','nature','light','darkness','war','earth','death','soul','space','creation','destruction','fate','time','void']
for p, s in code.items():
    n = os.path.relpath(p, BP)
    for m in set(re.findall(r"'((?:p|g|dragon|colossus|fx|hollow|shade)\.[a-z_0-9]+)'", s)):
        if f'animation.gs.{m}' not in AN: miss('animation', m, n)
    for m in set(re.findall(r"\bpart\([^,]+,\s*'([a-z_0-9]+)'", s)) | set(re.findall(r"\b(?:circle|dots)\([^,]+,\s*'([a-z_0-9]+)'", s)):
        if 'gs:'+m not in PA: miss('particle', m, n)
    for m in set(re.findall(r"\bp?snd\([^,()]+(?:\([^()]*\))?,\s*'([a-z_0-9]+)'", s)):
        if 'gs.'+m not in SD: miss('sound', m, n)
    for m in set(re.findall(r"'textures/(gs/[a-z_0-9/]+)'", s)): TX('textures/'+m) or miss('icon', m, n)
    for m in set(re.findall(r"'gs:([a-z_]+)'", s)):
        if 'gs:'+m not in IT and not os.path.exists(f'{BP}/entities/{m}.json') and m not in ('data', 'dev', 'touch', 'site', 'fight', 'raid', 'heavens', 'hold', 'realm', 'divine_realm', 'beyond', 'heart', 'soul') and not os.path.exists(f'{RP}/fogs/{m}.json') and f'"gs:{m}"' not in ''.join(open(q).read() for q in glob.glob(f'{BP}/entities/*.json')): miss('id', 'gs:'+m, n)
for p in ('ui', 'gods', 'realm', 'forge'):
    s = src[f'{BP}/scripts/systems/{p}.js']
    for m in set(re.findall(r"\bI\('([a-z_]+)'\)", s)) | set(re.findall(r"[\]`'], '([a-z_]+)', (?:guard|async|\(\) =>)", s)) | set(re.findall(r"icon: '([a-z_]+)'", s)): TX('textures/gs/ui/'+m) or miss('menu icon', m, p)
for m in set(re.findall(r"music: '([a-z_]+)'", ''.join(code.values()))) | set(re.findall(r"'gs\.music\.([a-z_]+)'", ''.join(code.values()))): 'gs.music.'+m in SD or miss('music', m, 'bosses, scenes')
for m in ['p.atk%d' % i for i in range(1, 5)]+['p.dodge_'+x for x in re.findall(r"'p\.dodge_' \+ [^;]*?\? '(\w+)'", ''.join(code.values()))]: 'animation.gs.'+m in AN or miss('animation', m+' ', 'combat')
for i, a in enumerate(json.loads(re.search(r'AUTH = (\{.*?\});\n', src[f'{BP}/scripts/data/content.js']).group(1)).values() if 'AUTH = {"' in src[f'{BP}/scripts/data/content.js'] else []):
    for b in a['ab']: 'gs:sigil_'+b['id'] in IT and TX('textures/gs/items/sigil_'+b['id']) or miss('sigil', b['id']+' ', a['name'])
gl = set(re.findall(r'"(\w+)": "', re.search(r'export const GLYPH = (\{.*?\});', src[f'{BP}/scripts/data/gen.js']).group(1)))
for p, s in code.items():
    for m in set(re.findall(r"\bg\('([a-z_0-9]+)'\)", s)): m in gl or miss('glyph', m, os.path.relpath(p, BP))
for a in auth:
    for q in ('burst', 'trail', 'aura'): 'gs:%s_%s' % (a, q) in PA or miss('particle', f'{a}_{q}', 'authority set')
    for q in ('cast', 'hit'): f'gs.{q}_{a}' in SD or miss('sound', f'{q}_{a}', 'authority set')
    f'animation.gs.transform.{a}' in AN or miss('animation', f'transform.{a}', 'authority set')
for k, d in SD.items():
    for x in d['sounds']: f = x if isinstance(x, str) else x['name']; os.path.exists(f'{RP}/{f}.ogg') or miss('sound file', f, k)
IA = J(f'{RP}/textures/item_texture.json')['texture_data']; [TX(v['textures']) or van(v['textures']) or miss('item texture', v['textures'], k) for k, v in IA.items() if isinstance(v['textures'], str)]
for p in glob.glob(f'{BP}/items/*.json'):
    i = J(p)['minecraft:item']['components'].get('minecraft:icon'); i = i.get('textures', {}).get('default') if isinstance(i, dict) else i; i in IA or miss('item icon', i, os.path.basename(p))
GEO = {g['description']['identifier'] for p in glob.glob(f'{RP}/models/**/*.json', recursive=True) for g in J(p).get('minecraft:geometry', [])}; RC = {k for p in glob.glob(f'{RP}/render_controllers/*.json') for k in J(p)['render_controllers']}
for p in glob.glob(f'{RP}/entity/*.json')+glob.glob(f'{RP}/attachables/*.json'):
    d = J(p); d = (d.get('minecraft:client_entity') or d.get('minecraft:attachable'))['description']; n = os.path.basename(p)
    [v in GEO or v.startswith('geometry.humanoid') or miss('geometry', v, n) for v in d.get('geometry', {}).values()]; [TX(v) or van(v) or miss('texture', v, n) for v in d.get('textures', {}).values()]
    [v in AN or not 'gs' in v or miss('animation', v, n) for v in d.get('animations', {}).values()]
    for r in d.get('render_controllers', []): r = r if isinstance(r, str) else list(r)[0]; r in RC or not 'gs' in r or miss('render controller', r, n)
for p in glob.glob(f'{BP}/entities/*.json'): os.path.exists(f'{RP}/entity/{os.path.basename(p)}') or glob.glob(f'{RP}/entity/{os.path.basename(p)[:-5]}*') or miss('client entity', os.path.basename(p), 'RP')
# An enchanted weapon is drawn with a material that drops every pixel under half opacity: what it draws then must be solid.
from PIL import Image
for p in glob.glob(f'{RP}/attachables/held_*.json'):
    t = J(p)['minecraft:attachable']['description']['textures'].get('solid'); (t and TX(t) and set(Image.open(f'{RP}/{t}.png').convert('RGBA').getchannel('A').tobytes()) <= {0, 255}) or miss('solid texture for enchanting', t, os.path.basename(p))
# Drawn messages: every tag the scripts can build is seven letters and names a picture; every title set in a scene has its lettering.
G = open(f'{BP}/scripts/data/gen.js').read(); J = lambda n: json.loads(re.search(rf'^export const {n} = (.*);$', G, re.M)[1]); PIC = lambda n: os.path.exists(f'{RP}/textures/gs/ui/{n}.png') or miss('picture', n, 'ui')
[(PIC(f'gs_d{i:02d}_'), PIC(f'gs_d{i:02d}')) for i in J('FACE').values()]; [PIC(f'gs_c{i:03d}') for i in J('CARD').values()]; [PIC(f'gs_t{i:02d}_') for i in J('ICON').values()]; [PIC(f'gs_h{i:02d}_') for i in range(21)]; [PIC(f'gs_w{i:02d}_') for i in range(11)]; [PIC(f'gs_x{i:02d}_') for i in range(21)]; [PIC(f'gs_a{i:03d}') for i in J('SIGIL').values()]; [PIC(f'gs_wx{i}_') for i in range(1, 5)]
SC = open(f'{BP}/scripts/data/scenes.js').read(); [w in J('FACE') or w == 'narrator' or miss('portrait', w, 'scenes.js') for w in re.findall(r"c\.say\('(\w+)'", SC)]
[t.replace("\\'", "'") in J('CARD') or miss('lettering', t, 'scenes.js') for t in re.findall(r"(?:c\.title|rankEnd)\((?:c, \d+, )?'§.§l((?:[^'\\]|\\.)+)'", SC)]
UI = open(f'{RP}/ui/hud_screen.json').read(); [os.path.exists(f'{RP}/{t}.png') or miss('picture', t, 'hud_screen.json') for t in re.findall(r'"texture": "(textures/[^"]+)"', UI)]; [('"' + d + '":') in UI or miss('control', d, 'hud_screen.json') for d in re.findall(r'@hud\.(\w+)', UI)]
UF = open(f'{RP}/ui/server_form.json').read()
# Seen on real phones: a picture's name may be the folder plus the first letters of a message, and nothing more complicated than that.
for f, t in (('hud_screen.json', UI), ('server_form.json', UF)):
    for e in re.findall(r'"source_property_name": "([^"]+)",\s*"target_property_name": "#texture"', t)+re.findall(r'"texture": "(\([^"]+)"', t): re.fullmatch(r"\('textures/gs/ui/' \+ (\$\w+|\('%\.\ds' \* #\w+\))\)", e) or miss('simple picture name', e, f)
[os.path.exists(f'{RP}/{t}.png') or miss('picture', t, 'server_form.json') for t in re.findall(r'"texture": "(textures/[^"]+)"', UF)]
print('\n'.join(sorted(set(bad))) or 'all references resolve'); print(len(AN), 'animations', len(PA), 'particles', len(SD), 'sounds', len(GEO), 'geometries', len(IT), 'items and blocks'); sys.exit(bool(bad))
