"""ui/server_form.json: our menus. A menu is an ordinary form of the game whose title starts with two tags of seven letters:
the heading picture or portrait, then the layout. The first page adds portrait, energy bar and level bar. Forms without the tags (other packs) keep the game's own look.
Same rules as uihud.py: documented features only, nothing of the original file is copied."""
import json
from content import RP
from uihud import img, lab, pan, tag, view, SM
T, F, P = '#title_text', '#form_button_text', "'textures/gs/ui/'"
TB = {'binding_name': T}
after = f'({T} - {tag(T)})'
pic = lambda n='': {'bindings': [TB, view(f"(({P} + {tag(T)}){n})", '#texture')]}
def words(*k):
    e = after
    for x in k: e = f"({e} - 'gs_l{x}__')"
    return {'bindings': [TB, view(e, '#text')]}
def own(i, t=False):
    """The first page has three more pictures behind the layout tag; each step cuts one off."""
    b, v = [TB, view(f"({after} - 'gs_lh__')", '#r0')], '#r0'
    for n in range(i): b.append(view(f'({v} - {tag(v)})', f'#r{n+1}')); v = f'#r{n+1}'
    return {'bindings': b + [view(v if t else f'({P} + {tag(v)})', '#text' if t else '#texture')]}
def either(k): return f"(not (({T} - 'gs_l{k[0]}') = {T}))" if len(k) == 1 else f"({either(k[:len(k)//2])} or {either(k[len(k)//2:])})"
on = lambda *k: {'bindings': [TB, view(either(k), '#visible')]}
CB = lambda n, o: {'binding_name': n, 'binding_name_override': o, 'binding_type': 'collection', 'binding_collection_name': 'form_buttons'}
fill = lambda t, layer=0, **k: {'type': 'image', 'texture': 'textures/gs/ui/'+t, 'size': ['100%', '100%'], 'layer': layer, 'keep_ratio': False, 'bilinear': True, **k}
def scroll(size, at, off, content): return {'anchor_from': at, 'anchor_to': at, 'offset': list(off), 'size': list(size), '$show_background': False, '$scrolling_content': 'server_form.'+content, '$scroll_size': [4, '100% - 4px'], '$scrolling_pane_size': ['100%', '100%'], '$scrolling_pane_offset': [0, 0], '$scroll_bar_right_padding_size': [0, 0], 'layer': 4}
stack = lambda c, w='100%', **k: {'type': 'stack_panel', 'orientation': 'vertical', 'size': [w, '100%c'], 'anchor_from': 'top_left', 'anchor_to': 'top_left', 'controls': [{n: v} for n, v in c.items()], **k}
gap = lambda h: {'type': 'panel', 'size': ['100%', h]}
def build():
    text = {'type': 'panel', 'size': ['100%', '100%c'], 'controls': [{'words': lab(('100% - 8px', 'default'), '#form_text', off=(4, 2), **SM, line_padding=1)}]}
    def layout(c, *k): return {'type': 'panel', 'size': ['100%', '100%'], 'controls': [{n: v} for n, v in c.items()], **on(*k)}
    head = {'art': img((170, 34), '#texture', 'top_middle', (0, 5), 3, **pic()), 'words': lab(('80%', 'default'), '#text', 'top_middle', (0, 12), 5, 'center', font_type='MinecraftTen', font_scale_factor=1.4, **{'color': [1, .88, .5]}, **words('l', 'w', 'r', 'c'))}
    side = lambda y, w='38%': pan((w, f'100% - {y+10}px'), 'top_left', (9, y), {'glass': fill('gs_inset')})
    j = {'namespace': 'server_form',
        **{f: {'modifications': [{'array_name': 'bindings', 'operation': 'insert_back', 'value': v} for v in (TB, view(f"(({T} - 'gs_l') = {T})", '#visible'))]} for f in ('long_form', 'custom_form')},
        'main_screen_content': {'size': ['100%', '100%'], 'modifications': [{'array_name': 'controls', 'operation': 'insert_back', 'value': {'gs_form_area': {'type': 'panel', 'size': ['100%', '100%'], 'factory': {'name': 'server_form_factory', 'control_ids': {'long_form': '@server_form.gs_long', 'custom_form': '@server_form.gs_custom'}}}}}]},
        # one button
        'gs_row': {'type': 'panel', 'size': ['100%', 31], 'controls': [
            {'press@common.button': {'$pressed_button_name': 'button.form_button_click', 'size': ['100%', 29], 'anchor_from': 'top_left', 'anchor_to': 'top_left', 'bindings': [{'binding_type': 'collection_details', 'binding_collection_name': 'form_buttons'}], 'controls': [{'default': fill('gs_btn')}, {'hover': fill('gs_btnh')}, {'pressed': fill('gs_btnp')}]}},
            {'face': {'type': 'stack_panel', 'orientation': 'horizontal', 'size': ['100%', 29], 'anchor_from': 'top_left', 'anchor_to': 'top_left', 'layer': 6, 'controls': [
                {'edge': {'type': 'panel', 'size': [4, '100%']}},
                {'icon_area': {'type': 'panel', 'size': [27, '100%'], 'bindings': [{**view("(not (#texture = ''))", '#visible'), 'source_control_name': 'icon', 'resolve_sibling_scope': True}], 'controls': [{'icon': {'type': 'image', 'size': [22, 22], 'layer': 2, 'bindings': [CB('#form_button_texture', '#texture'), CB('#form_button_texture_file_system', '#texture_file_system'), view("(not ((#texture = '') or (#texture = 'loading')))", '#visible')]}}]}},
                {'words': {'type': 'panel', 'size': ['fill', '100%'], 'controls': [{'line': lab(('100% - 10px', 'default'), F, 'left_middle', (4, 0), 3, bindings=[{'binding_name': F, 'binding_type': 'collection', 'binding_collection_name': 'form_buttons'}], **SM)}]}}]}}]},
        'gs_rows': {'type': 'stack_panel', 'orientation': 'vertical', 'size': ['100%', '100%c'], 'anchor_from': 'top_left', 'anchor_to': 'top_left', 'factory': {'name': 'buttons', 'control_ids': {'button': '@server_form.gs_row', 'label': '@server_form.dynamic_label', 'header': '@server_form.dynamic_header', 'divider': '@settings_common.option_group_section_divider'}}, 'collection_name': 'form_buttons', 'bindings': [{'binding_name': '#form_button_contents', 'binding_name_override': '#collection_length'}]},
        'gs_text': text, 'gs_list': stack({'rows@server_form.gs_rows': {}}, '100% - 6px'), 'gs_read': stack({'words@server_form.gs_text': {}, 'gap': gap(8), 'rows@server_form.gs_rows': {}}, '100% - 6px'),
        # the page
        'gs_long': {'type': 'panel', 'size': ['100%', '100%'], 'layer': 6, **on(''), 'controls': [{'dim': fill('gs_dim', size=['100% + 400px', '100% + 400px'])}, {'page': {'type': 'panel', 'size': ['94%', '94%'], 'max_size': [440, 236], 'layer': 2, 'controls': [{'frame': fill('gs_panel')},
            {'close@common.close_button': {'layer': 20, '$close_button_offset': [-7, 7]}}, {'cross': img((14, 14), 'textures/gs/ui/gs_cross', 'top_right', (-10, 10), 40)},
            {'heading': layout({'art': head['art']}, 'h', 'l', 'w', 'r')}, {'heading_words': layout({'words': head['words']}, 'l', 'w', 'r')},
            {'home': layout({'side': side(42), 'face': img((58, 58), '#texture', off=(15, 48), layer=5, **own(0)), 'who': pan(('38% - 74px', 58), 'top_left', (78, 48), {'line': lab(('100%', 'default'), '#text', 'left_middle', layer=6, **SM, **own(3, True))}),
                'level': img(('38% - 14px', 7), '#texture', off=(16, 111), layer=5, **own(2)), 'energy': img(('38% - 14px', 10), '#texture', off=(16, 121), layer=5, **own(1)),
                'words@common.scrolling_panel': scroll(('38% - 8px', '100% - 144px'), 'top_left', (13, 135), 'gs_text'), 'rows@common.scrolling_panel': scroll(('62% - 28px', '100% - 53px'), 'top_right', (-10, 43), 'gs_list')}, 'h')},
            {'list': layout({'side': side(42), 'words@common.scrolling_panel': scroll(('38% - 8px', '100% - 60px'), 'top_left', (13, 47), 'gs_text'), 'rows@common.scrolling_panel': scroll(('62% - 28px', '100% - 53px'), 'top_right', (-10, 43), 'gs_list')}, 'l')},
            {'wide': layout({'rows@common.scrolling_panel': scroll(('100% - 60px', '100% - 53px'), 'top_middle', (0, 43), 'gs_list')}, 'w')},
            {'read': layout({'side': pan(('100% - 40px', '100% - 53px'), 'top_middle', (0, 43), {'glass': fill('gs_inset')}), 'words@common.scrolling_panel': scroll(('100% - 52px', '100% - 63px'), 'top_middle', (0, 48), 'gs_read')}, 'r')},
            {'talk': layout({'side': pan(('100% - 86px', 84), 'top_left', (76, 9), {'glass': fill('gs_inset')}), 'face': img((74, 74), '#texture', off=(8, 13), layer=5, **pic()),
                'words@common.scrolling_panel': scroll(('100% - 96px', 60), 'top_left', (81, 30), 'gs_text'), 'rows@common.scrolling_panel': scroll(('100% - 24px', '100% - 107px'), 'top_middle', (0, 97), 'gs_list')}, 't', 'u')},
            {'plate': layout({'name': img((120, 18), '#texture', off=(82, 12), layer=6, **pic(" + 'n'")), 'words': lab(('100% - 230px', 'default'), '#text', 'top_right', (-28, 16), 6, 'right', **SM, **words('t'))}, 't')},
            {'label': layout({'words': lab(('100% - 110px', 'default'), '#text', off=(84, 15), layer=6, font_type='MinecraftTen', **words('u'))}, 'u')}]}}]},
        # forms that take typed words keep the game's own fields inside our frame
        'gs_custom': {'type': 'panel', 'size': ['100%', '100%'], 'layer': 6, **on(''), 'controls': [{'dim': fill('gs_dim', size=['100% + 400px', '100% + 400px'])}, {'page': {'type': 'panel', 'size': [280, 150], 'layer': 2, 'controls': [{'frame': fill('gs_panel')}, {'close@common.close_button': {'layer': 20, '$close_button_offset': [-7, 7]}}, {'cross': img((14, 14), 'textures/gs/ui/gs_cross', 'top_right', (-10, 10), 40)}, *[{n: v} for n, v in head.items()], {'fields@common.scrolling_panel': scroll(('100% - 32px', '100% - 56px'), 'top_middle', (0, 44), 'custom_form_scrolling_content')}]}}]}}
    with open(f'{RP}/ui/server_form.json', 'w') as f: json.dump(j, f, indent=2)
