"""ui/hud_screen.json: draws our messages with our own frames. The scripts put a seven letter tag in front of what they show, e.g.
"gs_d03_Hello": the tag is the name of the picture to show and picks the layout; the rest is the text. Messages without a tag (other
packs, commands) are left to the game's own layout. Only additions and two visibility rules: nothing of the original file is copied."""
import json, os
from content import RP
A, T = '$atext', '#hud_title_text_string'
P = "'textures/gs/ui/'"
tag = lambda v, n=7: f"('%.{n}s' * {v})"
has = lambda v, k: f"(not (({v} - 'gs_{k}') = {v}))"
def img(size, tex, at='top_left', off=(0, 0), layer=1, **k): return {'type': 'image', 'size': list(size), 'texture': tex, 'anchor_from': at, 'anchor_to': at, 'offset': list(off), 'layer': layer, 'keep_ratio': False, 'bilinear': True, **k}
def lab(size, text, at='top_left', off=(0, 0), layer=5, align='left', **k): return {'type': 'label', 'size': list(size), 'text': text, 'anchor_from': at, 'anchor_to': at, 'offset': list(off), 'layer': layer, 'text_alignment': align, 'localize': False, 'color': [1, 1, 1], 'shadow': False, **k}
def pan(size, at, off, controls, **k): return {'type': 'panel', 'size': list(size), 'anchor_from': at, 'anchor_to': at, 'offset': list(off), 'controls': [{n: c} for n, c in controls.items()], **k}
G = {'binding_name': T, 'binding_type': 'global'}
view = lambda e, t: {'binding_type': 'view', 'source_property_name': e, 'target_property_name': t}
SM = {'font_type': 'smooth'}
def factory(name, cid, ctl): return {'type': 'panel', 'size': ['100%', '100%'], 'factory': {'name': name, 'control_ids': {cid: f'{ctl}@hud.{ctl}'}}}
def step(c, **k):
    """The first seven letters are cut off, then the next seven, and so on: one simple cut per panel. Longer cuts ('%.14s') minus shorter ones failed on a real phone."""
    return {**pan(('100%', '100%'), 'top_left', (0, 0), c), **k}
def build():
    sub = {'bindings': [{'binding_name': '#hud_subtitle_text_string', 'binding_name_override': '#text', 'binding_type': 'global'}]}
    body = {'bindings': [G, view(f'({T} - {tag(T)})', '#text')]}
    pic = lambda: {'bindings': [G, view(f'({P} + {tag(T)})', '#texture')]}
    who = lambda n: {'bindings': [G, view(f"(('textures/gs/ui/gs_d' + ({tag(T)} - 'gs_b')){n})", '#texture')]}
    shown = lambda k: {'bindings': [G, view(has(T, k), '#visible')]}
    fade = lambda n, t, a, b, nx=None, **k: {f'gs_{n}': {'anim_type': 'alpha' if a is not None else 'wait', 'duration': t, **({'easing': 'linear', 'from': a, 'to': b} if a is not None else {}), **({'next': f'@hud.gs_{nx}'} if nx else {}), **k}}
    j = {'namespace': 'hud',
        # the game's own layouts step aside for tagged messages
        'hud_actionbar_text': {A: '$actionbar_text', 'visible': f"((({A} - 'gs_') = {A}) and (not ({A} = ' ')))"},
        'hud_title_text': {'bindings': [G, view(f"(({T} - 'gs_') = {T})", '#visible')]},
        **fade('bar_out', 3, 1, 0, destroy_at_end='hud_actionbar_text', end_event='hud_actionbar_text_complete', easing='in_expo'),
        **fade('in', '$title_fade_in_time', 0, 1, 'stay'), **fade('stay', '$title_stay_time', None, None, 'out'), **fade('out', '$title_fade_out_time', 1, 0, destroy_at_end='hud_title_text', end_event='hud_title_text_complete'),
        'gs_bar': {'type': 'panel', 'size': ['100%', '100%'], 'layer': 40, A: '$actionbar_text', 'alpha': '@hud.gs_bar_out', 'propagate_alpha': True, 'controls': [
            {'gs_talk': pan((284, 66), 'bottom_middle', (0, -38), {
                'back': img((284, 66), 'textures/gs/ui/gs_dlg'), 'face': img((62, 62), f'({P} + $who)', off=(-5, -8), layer=3), 'name': {**pan((120, 18), 'top_left', (61, 3), {'art': img((120, 18), f'({P} + $plate)')}), '$plate': "($who + 'n')", 'layer': 4},
                'text': lab((210, 'default'), f'({A} - $who)', off=(65, 21), **SM)}, visible=has(A, 'd'), **{'$who': tag(A)})},
            {'gs_tell': pan(('100%', 48), 'bottom_middle', (0, -46), {'back': img(('100%', 48), 'textures/gs/ui/gs_nar', 'center'), 'text': lab(('58%', 'default'), f'({A} - $who)', 'center', align='center', **SM)}, visible=has(A, 'n'), **{'$who': tag(A)})},
            {'gs_stat': step({'energy': img((120, 10), f'({P} + $t1)', 'bottom_right'), 'r1': step({'r2': step({
                'wrath': img((120, 7), f'({P} + $t2)', 'bottom_right', (0, -11)), 'r3': step({'r4': step({
                    'slot': pan((34, 34), 'bottom_left', (0, 1), {'edge': img((34, 34), 'textures/gs/ui/gs_slot'), 'art': img((26, 26), f'({P} + $t3)', 'center', layer=2, bilinear=False)}, visible="(not ($t3 = 'gs_wx2_'))"),
                    'r5': step({'shade': img((230, 34), 'textures/gs/ui/gs_shd', 'bottom_middle', (0, -19), 0, visible="(not ($r3 = ''))"), 'text': lab((200, 'default'), '$r3', 'bottom_middle', (0, -22), align='center', **SM)}, **{'$r3': '($r2 - $t3)'})
                }, **{'$t3': tag('$r2')})}, **{'$r2': '($r1 - $t2)'})}, **{'$t2': tag('$r1')})}, **{'$r1': f'({A} - $t1)'})
            }, visible=has(A, 'h'), **{'$t1': tag(A), 'size': [160, 60], 'anchor_from': 'bottom_middle', 'anchor_to': 'bottom_middle', 'offset': [0, -50]})}]},
        'gs_head': {'type': 'panel', 'size': ['100%', '100%'], 'layer': 45, 'alpha': '@hud.gs_in', 'propagate_alpha': True, 'controls': [
            {'gs_card': pan((260, 84), 'center', (0, -44), {'shade': img((320, 96), 'textures/gs/ui/gs_shd', 'center'), 'art': img((250, 50), '#texture', 'top_middle', **pic()), 'text': lab(('100%', 'default'), '#text', 'top_middle', (0, 54), align='center', **SM, font_scale_factor=1.2, **sub)}, **shown('c'))},
            {'gs_word': pan((300, 60), 'center', (0, -40), {'shade': img((260, 70), 'textures/gs/ui/gs_shd', 'center'), 'title': lab(('100%', 'default'), '#text', 'top_middle', align='center', font_type='MinecraftTen', font_scale_factor=2, **body), 'text': lab(('100%', 'default'), '#text', 'top_middle', (0, 30), align='center', **SM, **sub)}, **shown('x'))},
            {'gs_note': pan((210, 42), 'top_middle', (0, 30), {'back': img((210, 42), 'textures/gs/ui/gs_ban'), 'icon': img((22, 22), '#texture', 'left_middle', (9, 0), 3, **pic()),
                'lines': {**pan((166, '100%c'), 'left_middle', (37, 0), {
                    'title': lab(('100%', 'default'), '#text', font_type='MinecraftTen', color=[1, .86, .45], **body), 'text': lab(('100%', 'default'), '#text', **SM, font_scale_factor=.9, **sub)}), 'type': 'stack_panel', 'orientation': 'vertical', 'layer': 5}}, **shown('t'))},
            {'gs_bark': pan((250, 52), 'top_middle', (0, 32), {'back': img((250, 52), 'textures/gs/ui/gs_dlg'), 'face': img((46, 46), '#texture', 'left_middle', (-6, -2), 3, **who('')), 'name': img((100, 15), '#texture', off=(43, 2), layer=4, **who(" + 'n'")),
                'text': lab((194, 'default'), '#text', off=(46, 17), **SM, font_scale_factor=.95, **sub)}, **shown('b'))}]},
        'root_panel': {'modifications': [{'array_name': 'controls', 'operation': 'insert_back', 'value': {n: factory(f'{c}_factory', c, k)}} for n, c, k in (('gs_bar_area', 'hud_actionbar_text', 'gs_bar'), ('gs_head_area', 'hud_title_text', 'gs_head'))]}}
    os.makedirs(f'{RP}/ui', exist_ok=True)
    with open(f'{RP}/ui/hud_screen.json', 'w') as f: json.dump(j, f, indent=2)
