"""Client side JSON: entities, render controllers, attachables, particles, fog, text."""
import json, os
from content import *
from models import FXK, HELD
import art2d
from art2d import hx
def w(p, o, compact=False): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(o, open(p, 'w'), ensure_ascii=False, **({'separators': (',', ':')} if compact else {'indent': 1}))
MATL = 'entity_emissive_alpha'
def centity(id, tex, geo, anims, animate, rc='controller.render.gs.default', mats=None, scripts=None, extra=None):
    d = {'identifier': id, 'materials': mats or {'default': MATL}, 'textures': tex if isinstance(tex, dict) else {'default': tex}, 'geometry': geo if isinstance(geo, dict) else {'default': geo}, 'animations': anims, 'scripts': {'animate': animate, **(scripts or {})}, 'render_controllers': [rc] if isinstance(rc, str) else rc}
    if extra: d.update(extra)
    w(f'{RP}/entity/{id.split(":")[1]}.entity.json', {'format_version': '1.10.0', 'minecraft:client_entity': {'description': d}})
HA = lambda idle='idle': {'idle': f'animation.gs.g.{idle}', 'walk': 'animation.gs.g.walk', 'float': 'animation.gs.g.float', 'sit': 'animation.gs.g.sit', 'look': 'animation.gs.g.look'}
BOSSES = {  # id: (model, name, hp, dmg, speed, scale, width, height, mover)
 'herald': ('hollow_knight', 'The Hollow Herald', 160, 5, .26, 1.35, .9, 2.7, 'walk'), 'warden': ('colossus', 'Ossuar, Warden of the Forgotten Temple', 320, 8, .2, .95, 2.6, 4.6, 'walk'),
 'vaelkor': ('god_vaelkor', 'Vaelkor, the Storm-Crowned', 420, 8, .3, 1.35, .9, 2.8, 'walk'), 'karthos': ('god_karthos', 'Karthos, the Red Banner', 560, 10, .3, 1.5, 1, 3, 'walk'),
 'elyssar': ('god_elyssar', 'Elyssar, the Broken Choir', 640, 9, .27, 1.45, .9, 3, 'walk'), 'aurelion': ('god_aurelion', 'Aurelion, the Last Dawn', 820, 12, .3, 1.55, 1, 3.1, 'walk'),
 'ignara': ('god_ignara', 'Ignara, the Ember Matriarch', 820, 12, .3, 1.5, 1, 3, 'walk'), 'chronael': ('god_chronael', 'Chronael, the Unwound', 980, 12, .28, 1.5, .9, 3, 'walk'),
 'zerakh': ('god_zerakh', 'Zerakh, the Honest End', 1250, 15, .31, 1.65, 1, 3.3, 'walk'), 'silence': ('silence', 'The First Silence', 1800, 17, .26, 2.1, 1.3, 4.2, 'walk'),
 'umbraxis': ('dragon', 'Umbraxis, the Starless Wyrm', 1100, 13, .3, 1.15, 3.6, 3.4, 'fly')}
MOBS = {'hollow': ('hollow', 'Hollow', 26, 4, .25, 1, .6, 1.9), 'hollow_knight': ('hollow_knight', 'Hollow Knight', 46, 7, .24, 1.08, .7, 2.1), 'shade': ('shade', 'Silent Shade', 20, 5, .3, .95, .6, 1.9), 'choirling': ('choirling', 'Lost Choirling', 32, 5, .27, 1, .8, 2)}
ALLIES = {'thornwolf': ('thornwolf', 'Thornwolf', 40, 6, .36, 1, .7, .9), 'spirit_double': ('follower_knight', 'Spirit Double', 50, 8, .36, 1, .6, 1.9), 'genesis_golem': ('golem', 'Genesis Golem', 140, 12, .27, 1.15, 1.2, 2.3)}
def anim_for(model, mover='walk'):
    if model == 'colossus': return {'idle': 'animation.gs.colossus.idle', 'walk': 'animation.gs.colossus.walk', 'move': 'controller.animation.gs.mover'}, ['move']
    if model == 'dragon': return {'fly': 'animation.gs.dragon.fly'}, ['fly']
    if model == 'thornwolf': return {'move': 'animation.gs.wolf.move', 'hit': 'animation.gs.wolf.bite', 'melee': 'controller.animation.gs.melee'}, ['move', 'melee']
    if model == 'shade': return {'float': 'animation.gs.shade.float', 'look': 'animation.gs.g.look', 'hit': 'animation.gs.p.atk4', 'melee': 'controller.animation.gs.melee'}, ['float', 'look', 'melee']
    return {**HA(), 'move': 'controller.animation.gs.mover', 'hit': 'animation.gs.p.atk1', 'melee': 'controller.animation.gs.melee'}, ['move', 'look', 'melee']
def entities():
    T = lambda m: f'textures/gs/entity/{m}'
    for k in GODS: centity(f'gs:god_{k}', T('god_'+k), f'geometry.gs.god_{k}', {**HA(), 'move': 'controller.animation.gs.god'}, ['move', 'look'], scripts={'scale': '1.12'})
    for k, b in BOSSES.items(): a, s = anim_for(b[0], b[8]); centity(f'gs:boss_{k}', T(b[0]), 'geometry.gs.'+b[0], a, s, 'controller.render.gs.boss')
    for k, b in MOBS.items(): a, s = anim_for(b[0]); centity(f'gs:{k}', T(b[0]), 'geometry.gs.'+b[0], a, s, extra={'spawn_egg': {'base_color': '#1c1428', 'overlay_color': '#c58bff'}})
    for k, b in ALLIES.items():
        a, s = anim_for(b[0]); centity(f'gs:{k}', T(b[0]), 'geometry.gs.'+b[0], a, s, 'controller.render.gs.spirit' if k == 'spirit_double' else 'controller.render.gs.default', {'default': 'entity_alphablend'} if k == 'spirit_double' else None)
    centity('gs:follower', {r: T('follower_'+r) for r in FOLLOWERS}, {r: 'geometry.gs.follower_'+r for r in FOLLOWERS}, {**{n: f'animation.gs.g.{n}' for n in ('idle', 'walk', 'pray', 'cheer', 'work', 'look')}, 'move': 'controller.animation.gs.follower'}, ['move', 'look'], 'controller.render.gs.follower')
    # cinematic actor: any humanoid model, optionally as a silhouette
    ak = ['god_'+k for k in GODS]+['silence', 'hollow_knight', 'follower_worshipper', 'follower_priest']
    centity('gs:actor', {m: T(m) for m in ak}, {m: 'geometry.gs.'+m for m in ak}, {**HA(), 'move': 'controller.animation.gs.god'}, ['move'], 'controller.render.gs.actor', scripts={'scale': "query.property('gs:size')"})
    spin = {'spear': 'roll', 'meteor': 'tumble', 'boulder': 'tumble', 'banner': 'wave', 'leviathan': 'sway', 'portal': 'roll', 'clock': 'roll', 'dome': 'none', 'storm': 'none', 'island': 'none', 'temple': 'none', 'tree': 'none', 'door': 'none', 'gatearch': 'none', 'crystal': 'none', 'aegis': 'none', 'hand': 'none', 'bolt': 'none', 'sword': 'none'}
    an = {n: f'animation.gs.fx.{n}' for n in ('spin', 'tumble', 'roll', 'wave', 'sway', 'none')}; cond = {}
    for i, k in enumerate(FXK): cond.setdefault(spin.get(k, 'spin'), []).append(i)
    centity('gs:fx', {k: T('fx_'+k) for k in FXK}, {k: 'geometry.gs.fx_'+k for k in FXK}, an, [{n: ' || '.join(f"query.property('gs:kind') == {i}" for i in l)} for n, l in cond.items() if n != 'none'], 'controller.render.gs.fx', scripts={'initialize': ['variable.s = 0.01;'], 'pre_animation': ["variable.s = variable.s + (query.property('gs:size') - variable.s) * math.min(1.0, query.delta_time * query.property('gs:grow'));"], 'scale': 'math.max(0.001, variable.s)'})
    arr = lambda n, pre, l: {f'Array.{n}': [f'{pre}.{x}' for x in l]}
    HURT = {'overlay_color': {'r': 'query.hurt_time > 0 ? 1.0 : this', 'g': 'query.hurt_time > 0 ? 0.2 : this', 'b': 'query.hurt_time > 0 ? 0.2 : this', 'a': 'query.hurt_time > 0 ? 0.35 : this'}}
    rc = {'controller.render.gs.default': {'geometry': 'Geometry.default', 'materials': [{'*': 'Material.default'}], 'textures': ['Texture.default']},
     'controller.render.gs.boss': {'geometry': 'Geometry.default', 'materials': [{'*': 'Material.default'}], 'textures': ['Texture.default'], 'overlay_color': {'r': "query.property('gs:enraged') ? 1.0 : this", 'g': "query.property('gs:enraged') ? 0.1 : this", 'b': "query.property('gs:enraged') ? 0.1 : this", 'a': "query.property('gs:enraged') ? 0.18 + math.sin(query.life_time * 300) * 0.12 : this"}},
     'controller.render.gs.spirit': {'geometry': 'Geometry.default', 'materials': [{'*': 'Material.default'}], 'textures': ['Texture.default'], 'color': {'r': .6, 'g': .85, 'b': 1, 'a': .55}, 'ignore_lighting': True},
     'controller.render.gs.follower': {'arrays': {'geometries': arr('geo', 'Geometry', FOLLOWERS), 'textures': arr('tex', 'Texture', FOLLOWERS)}, 'geometry': "Array.geo[query.property('gs:role')]", 'materials': [{'*': 'Material.default'}], 'textures': ["Array.tex[query.property('gs:role')]"]},
     'controller.render.gs.actor': {'arrays': {'geometries': arr('geo', 'Geometry', ak), 'textures': arr('tex', 'Texture', ak)}, 'geometry': "Array.geo[query.property('gs:kind')]", 'materials': [{'*': 'Material.default'}], 'textures': ["Array.tex[query.property('gs:kind')]"], 'color': {c: "query.property('gs:shadow') ? 0.03 : 1.0" for c in 'rgb'} | {'a': 1.0}},
     'controller.render.gs.fx': {'arrays': {'geometries': arr('geo', 'Geometry', FXK), 'textures': arr('tex', 'Texture', FXK)}, 'geometry': "Array.geo[query.property('gs:kind')]", 'materials': [{'*': 'Material.default'}], 'textures': ["Array.tex[query.property('gs:kind')]"], 'color': {'r': "query.property('gs:r')", 'g': "query.property('gs:g')", 'b': "query.property('gs:b')", 'a': 1.0}, 'ignore_lighting': True}}
    w(f'{RP}/render_controllers/gs.render_controllers.json', {'format_version': '1.8.0', 'render_controllers': rc})
    return ak
def attachables():
    orbit = {'space', 'earth', 'creation', 'time'}
    for k in AUTH:
        w(f'{RP}/attachables/regalia_{k}.json', {'format_version': '1.10.0', 'minecraft:attachable': {'description': {'identifier': f'gs:regalia_{k}', 'materials': {'default': MATL, 'enchanted': 'armor_enchanted'}, 'textures': {'default': f'textures/gs/entity/regalia_{k}', 'enchanted': 'textures/misc/enchanted_actor_glint'}, 'geometry': {'default': f'geometry.gs.regalia_{k}'},
          'animations': {'live': 'animation.gs.regalia_clock' if k == 'time' else 'animation.gs.regalia_orbit' if k in orbit else 'animation.gs.regalia', 'fp': 'animation.gs.regalia_fp'}, 'scripts': {'animate': ['live', {'fp': 'context.is_first_person'}]}, 'render_controllers': ['controller.render.gs.default']}}}, True)
    for k, (shape, c) in HELD.items():
        pole = shape in ('spear', 'trident', 'glaive', 'staff', 'scythe', 'axe', 'hammer')
        w(f'{RP}/attachables/held_{k}.json', {'format_version': '1.10.0', 'minecraft:attachable': {'description': {'identifier': f'gs:{k}', 'materials': {'default': MATL, 'enchanted': 'entity_alphatest_glint'}, 'textures': {'default': f'textures/gs/entity/held_{k}', 'enchanted': 'textures/misc/enchanted_item_glint'}, 'geometry': {'default': f'geometry.gs.held_{k}'},
          'animations': {'tp': 'animation.gs.held_pole' if pole else 'animation.gs.held_blade'}, 'scripts': {'animate': [{'tp': 'context.is_first_person == 0.0'}]}, 'render_controllers': ['controller.render.item_default']}}}, True)
    G = {'helmet': 'helmet', 'chestplate': 'chestplate', 'leggings': 'leggings', 'boots': 'boots'}
    for k in ARMOR:
        for p, g in G.items():
            tex = f'textures/gs/armor/{k}_{2 if p == "leggings" else 1}'; setup = {'helmet': 'variable.helmet_layer_visible = 0.0;', 'chestplate': 'variable.chest_layer_visible = 0.0;', 'leggings': 'variable.leg_layer_visible = 0.0;', 'boots': 'variable.boot_layer_visible = 0.0;'}[p]
            base = {'materials': {'default': 'armor', 'enchanted': 'armor_enchanted'}, 'textures': {'default': tex, 'enchanted': 'textures/misc/enchanted_actor_glint'}, 'render_controllers': ['controller.render.armor']}
            w(f'{RP}/attachables/{k}_{p}.json', {'format_version': '1.8.0', 'minecraft:attachable': {'description': {'identifier': f'gs:{k}_{p}', **base, 'geometry': {'default': f'geometry.humanoid.armor.{g}'}, 'scripts': {'parent_setup': setup}}}}, True)
            w(f'{RP}/attachables/{k}_{p}.player.json', {'format_version': '1.10.0', 'minecraft:attachable': {'description': {'identifier': f'gs:{k}_{p}.player', 'item': {f'gs:{k}_{p}': "query.owner_identifier == 'minecraft:player'"}, **base, 'geometry': {'default': f'geometry.player.armor.{g}'}, 'scripts': {'parent_setup': setup, 'animate': ['offset']}, 'animations': {'offset': f'animation.armor.{g}.offset'}}}}, True)
# ---------------------------------------------------------------- particles
def col(h, a=1): r, g, b = hx(h); return [round(r/255, 3), round(g/255, 3), round(b/255, 3), a]
def ptcl(id, tex, cell, comps, mat='particles_add', sheet=(256, 256), cs=(32, 32)):
    x, y = cell if cell else (0, 0); bb = comps.pop('_bb'); uv = {'texture_width': sheet[0], 'texture_height': sheet[1], 'uv': comps.pop('_uv', [x, y]), 'uv_size': list(cs)}
    comps['minecraft:particle_appearance_billboard'] = {**bb, 'uv': uv}
    w(f'{RP}/particles/{id}.particle.json', {'format_version': '1.10.0', 'particle_effect': {'description': {'identifier': f'gs:{id}', 'basic_render_parameters': {'material': mat, 'texture': f'textures/gs/particle/{tex}'}}, 'components': comps}}, True)
def grad(c1, c2, a=1): return {'minecraft:particle_appearance_tinting': {'color': {'interpolant': 'variable.particle_age / variable.particle_lifetime', 'gradient': {'0.0': col(c1, a), '0.6': col(c2, a*.85), '1.0': col(c2, 0)}}}}
ONCE = {'minecraft:emitter_lifetime_once': {'active_time': .1}}; I = lambda n: {'minecraft:emitter_rate_instant': {'num_particles': n}}; LIFE = lambda e: {'minecraft:particle_lifetime_expression': {'max_lifetime': e}}
CAM = lambda s: {'size': [s, s], 'facing_camera_mode': 'lookat_xyz'}
SP = lambda e: {'minecraft:particle_initial_speed': e}; DYN = lambda acc=(0, 0, 0), drag=0: {'minecraft:particle_motion_dynamic': {'linear_acceleration': list(acc), 'linear_drag_coefficient': drag}}
SPH = lambda r, d='outwards', surf=False: {'minecraft:emitter_shape_sphere': {'radius': r, 'direction': d, 'surface_only': surf}}; DISC = lambda r, d='outwards', edge=False, off=(0, 0, 0): {'minecraft:emitter_shape_disc': {'radius': r, 'plane_normal': [0, 1, 0], 'surface_only': edge, 'direction': d, 'offset': list(off)}}
SHR = 'math.max(0.0, 1.0 - variable.particle_age / variable.particle_lifetime)'
V = {'thunder': 'spark', 'fire': 'flame', 'water': 'drop', 'nature': 'leaf', 'light': 'star', 'darkness': 'smoke', 'war': 'slash', 'earth': 'rock', 'death': 'skull', 'soul': 'face', 'space': 'star', 'creation': 'cube', 'destruction': 'shard', 'fate': 'thread', 'time': 'tick', 'void': 'disc'}
def particles():
    C = art2d.CELL; blend = {'darkness', 'earth', 'void', 'nature', 'war'}
    for k, a in AUTH.items():
        p, s, d = a['c']; cell = C[V[k]]; mt = 'particles_blend' if k in blend else 'particles_add'; dark = {'void': ('#1a0830', '#050108'), 'darkness': ('#4a2080', '#0b0418')}.get(k)
        c1, c2 = dark or (p, s)
        # motion language -------------------------------------------------------------
        M = {'jitter': dict(shape=SPH(.9), sp='math.random(2, 7)', dyn=DYN((0, 0, 0), 5), spin='math.random(-400, 400)', life='math.random(0.12, 0.35)', sz=.16), 'rise': dict(shape=SPH(.5), sp='math.random(1, 3.5)', dyn=DYN((0, 5, 0), 2), spin='math.random(-60, 60)', life='math.random(0.35, 0.8)', sz=.2),
             'arc': dict(shape=SPH(.4), sp='math.random(3, 6)', dyn=DYN((0, -12, 0), .6), spin='0', life='math.random(0.5, 0.9)', sz=.13), 'spiral': dict(shape=SPH(.6), sp='math.random(1.5, 4)', dyn=DYN(('math.sin(variable.particle_age * 500 + variable.particle_random_1 * 360) * 9', -2, 'math.cos(variable.particle_age * 500 + variable.particle_random_1 * 360) * 9'), 2), spin='math.random(-250, 250)', life='math.random(0.7, 1.4)', sz=.13),
             'pillar': dict(shape=DISC(.8, [0, 1, 0]), sp='math.random(3, 7)', dyn=DYN((0, 1, 0), 1), spin='0', life='math.random(0.4, 0.9)', sz=.17), 'inward': dict(shape=SPH(2, 'inwards', True), sp='math.random(2, 4)', dyn=DYN((0, .4, 0), 1), spin='math.random(-80, 80)', life='math.random(0.4, 0.8)', sz=.3),
             'slash': dict(shape=SPH(.4), sp='math.random(4, 9)', dyn=DYN((0, 0, 0), 7), spin='math.random(-90, 90)', life='math.random(0.18, 0.4)', sz=.34), 'debris': dict(shape=DISC(.6, [0, 1, 0]), sp='math.random(3, 8)', dyn=DYN(('math.random(-4, 4)', -20, 'math.random(-4, 4)'), .3), spin='math.random(-300, 300)', life='math.random(0.5, 1)', sz=.17),
             'fade': dict(shape=SPH(1), sp='math.random(0.2, 0.8)', dyn=DYN((0, 1.4, 0), .5), spin='0', life='math.random(0.8, 1.6)', sz=.17), 'float': dict(shape=SPH(.9), sp='math.random(0.4, 1.2)', dyn=DYN(('math.sin(variable.particle_age * 260 + variable.particle_random_2 * 360) * 3', 1.6, 'math.cos(variable.particle_age * 260 + variable.particle_random_2 * 360) * 3'), 1), spin='0', life='math.random(0.8, 1.5)', sz=.18),
             'orbit': dict(shape=SPH(1.4, 'outwards', True), sp='math.random(0.5, 1.5)', dyn=DYN(('math.cos(variable.particle_age * 720 + variable.particle_random_1 * 360) * 22', 0, 'math.sin(variable.particle_age * 720 + variable.particle_random_1 * 360) * 22'), 1.5), spin='90', life='math.random(0.6, 1.2)', sz=.12), 'assemble': dict(shape=SPH(1.8, 'inwards', True), sp='3', dyn=DYN((0, .5, 0), 1.6), spin='0', life='math.random(0.5, 0.9)', sz=.13),
             'explode': dict(shape=SPH(.2), sp='math.random(5, 12)', dyn=DYN((0, -5, 0), 2.5), spin='math.random(-600, 600)', life='math.random(0.3, 0.8)', sz=.18), 'thread': dict(shape=SPH(1.1), sp='math.random(0.6, 2)', dyn=DYN((0, .4, 0), 1), spin='math.random(-20, 20)', life='math.random(0.7, 1.3)', sz=.36), 'clock': dict(shape=DISC(1.2, 'outwards', True), sp='math.random(2, 3)', dyn=DYN((0, .2, 0), 6), spin='0', life='math.random(0.9, 1.4)', sz=.17), 'implode': dict(shape=SPH(2.4, 'inwards', True), sp='math.random(3, 6)', dyn=DYN((0, 0, 0), .4), spin='0', life='math.random(0.3, 0.6)', sz=.16)}[a['motion']]
        spin = {'minecraft:particle_initial_spin': {'rotation': 'math.random(0, 360)' if a['motion'] not in ('pillar', 'fade', 'float', 'rise') else 0, 'rotation_rate': M['spin']}}
        burst = lambda n, k_=1: {**I(n), **ONCE, **M['shape'], **LIFE(M['life']), **SP(M['sp']), **M['dyn'], **spin, '_bb': CAM(f'{M["sz"]*k_:.3g} * ({SHR} * 0.7 + 0.3)'), **grad(c1, c2)}
        ptcl(f'{k}_burst', 'atlas', cell, burst(16, 1.5), mt); ptcl(f'{k}_aura', 'atlas', cell, {**burst(4), **LIFE(M['life'].replace('math.random(', '1.3 * math.random('))}, mt)
        ptcl(f'{k}_trail', 'atlas', cell, {**I(2), **ONCE, **SPH(.18), **LIFE('math.random(0.25, 0.6)'), **SP('math.random(0.1, 0.6)'), **DYN((0, .3 if k != 'earth' else -4, 0), 1), **spin, '_bb': CAM(f'{M["sz"]*1.2:.3g} * {SHR}'), **grad(c1, c2)}, mt)
        # ground sigil (variable.radius / variable.life)
        x, y = C['sig_'+k]; sz = 'variable.radius * math.min(1.0, variable.particle_age * 6)'
        ptcl(f'{k}_sigil', 'sigils', (x, y), {**I(1), 'minecraft:emitter_lifetime_once': {'active_time': .1}, 'minecraft:emitter_shape_point': {'offset': [0, .07, 0]}, **LIFE('variable.life'), 'minecraft:particle_initial_spin': {'rotation': 'math.random(0, 360)', 'rotation_rate': {'time': 30, 'fate': -20, 'space': 60, 'void': -50, 'thunder': 90}.get(k, 24)}, '_bb': {'size': [sz, sz], 'facing_camera_mode': 'emitter_transform_xz'}, **grad(p, p if k in ('void', 'darkness') else s)}, 'particles_add', (512, 512), (128, 128))
        ptcl(f'{k}_wave', 'atlas', C['ring'], {**I(1), **ONCE, 'minecraft:emitter_shape_point': {'offset': [0, .12, 0]}, **LIFE('0.55'), '_bb': {'size': ['variable.radius * variable.particle_age / variable.particle_lifetime']*2, 'facing_camera_mode': 'emitter_transform_xz'}, **grad(p, s)})
    # shared ----------------------------------------------------------------------
    TINT = {'minecraft:particle_appearance_tinting': {'color': ['variable.color.r', 'variable.color.g', 'variable.color.b', SHR]}}
    ptcl('bolt', 'bolts', None, {**I(1), **ONCE, 'minecraft:emitter_shape_point': {'offset': [0, 8, 0]}, 'minecraft:emitter_initialization': {'creation_expression': 'variable.k = math.floor(math.random(0, 3.99));'}, **LIFE('0.28'), '_bb': {'size': [2.2, 8], 'facing_camera_mode': 'rotate_y'}, '_uv': ['variable.k * 32', 0], **grad('#ffffff', '#8fdcff')}, 'particles_add', (128, 128), (32, 128))
    ptcl('telegraph', 'atlas', C['ring'], {**I(1), **ONCE, 'minecraft:emitter_shape_point': {'offset': [0, .1, 0]}, **LIFE('variable.life'), '_bb': {'size': ['variable.radius']*2, 'facing_camera_mode': 'emitter_transform_xz'}, 'minecraft:particle_appearance_tinting': {'color': [1, '0.25 - 0.2 * variable.particle_age / variable.particle_lifetime', .1, '0.55 + math.sin(variable.particle_age * 900) * 0.35']}})
    ptcl('telegraph_fill', 'atlas', C['disc'], {**I(1), **ONCE, 'minecraft:emitter_shape_point': {'offset': [0, .09, 0]}, **LIFE('variable.life'), '_bb': {'size': ['variable.radius * variable.particle_age / variable.particle_lifetime']*2, 'facing_camera_mode': 'emitter_transform_xz'}, 'minecraft:particle_appearance_tinting': {'color': [1, .15, .08, .32]}}, 'particles_blend')
    ptcl('safe', 'atlas', C['ring'], {**I(1), **ONCE, 'minecraft:emitter_shape_point': {'offset': [0, .11, 0]}, **LIFE('variable.life'), '_bb': {'size': ['variable.radius']*2, 'facing_camera_mode': 'emitter_transform_xz'}, 'minecraft:particle_appearance_tinting': {'color': [.4, 1, .8, '0.6 + math.sin(variable.particle_age * 500) * 0.3']}})
    ptcl('dot', 'atlas', C['glow'], {**I(1), **ONCE, 'minecraft:emitter_shape_point': {}, **LIFE('0.5'), '_bb': CAM(f'0.28 * {SHR}'), **TINT}); ptcl('flash', 'atlas', C['glow'], {**I(1), **ONCE, 'minecraft:emitter_shape_point': {}, **LIFE('0.35'), '_bb': CAM('variable.radius * math.min(1.0, variable.particle_age * 12)'), **TINT})
    ptcl('ringburst', 'atlas', C['ring'], {**I(1), **ONCE, 'minecraft:emitter_shape_point': {}, **LIFE('0.5'), '_bb': CAM('variable.radius * variable.particle_age / variable.particle_lifetime'), **TINT})
    runes = {f'rune{i}': C[f'rune{i}'] for i in range(1, 7)}
    ptcl('runes', 'atlas', None, {**I(6), **ONCE, 'minecraft:emitter_shape_disc': {'radius': 1.6, 'plane_normal': [0, 1, 0], 'surface_only': True, 'direction': [0, 1, 0]}, **LIFE('math.random(0.9, 1.6)'), **SP('math.random(0.6, 1.4)'), **DYN((0, .4, 0), .4), '_bb': CAM(f'0.2 * {SHR} + 0.05'), '_uv': ['math.floor(variable.particle_random_1 * 5.99) * 32 + 32', runes['rune1'][1]], **TINT})
    ptcl('soulmote', 'atlas', C['glow'], {**I(5), **ONCE, **SPH(1.2), **LIFE('math.random(1, 2)'), **SP('math.random(0.2, 0.7)'), **DYN((0, 1.2, 0), .5), '_bb': CAM(f'0.16 * {SHR}'), **TINT}); ptcl('feather', 'atlas', C['feather'], {**I(5), **ONCE, **SPH(1.6), **LIFE('math.random(2, 4)'), **SP('0.4'), **DYN(('math.sin(variable.particle_age * 120) * 1.2', -.7, 0), .7), 'minecraft:particle_initial_spin': {'rotation': 'math.random(0, 360)', 'rotation_rate': 'math.random(-60, 60)'}, '_bb': CAM(.22), **grad('#ffffff', '#fff0c0')}, 'particles_blend')
    ptcl('stars', 'atlas', C['star'], {**I(14), **ONCE, 'minecraft:emitter_shape_box': {'half_dimensions': [12, 7, 12], 'direction': 'outwards'}, **LIFE('math.random(2, 4)'), **SP('0.1'), '_bb': CAM('0.22 * math.sin(180 * variable.particle_age / variable.particle_lifetime)'), 'minecraft:particle_appearance_tinting': {'color': [.9, .92, 1, 1]}})
    ptcl('ash', 'atlas', C['ember'], {**I(8), **ONCE, 'minecraft:emitter_shape_box': {'half_dimensions': [9, 5, 9], 'direction': 'outwards'}, **LIFE('math.random(2, 4)'), **SP('0.2'), **DYN((.4, -.6, .2), .2), '_bb': CAM(f'0.09 * {SHR}'), 'minecraft:particle_appearance_tinting': {'color': [.5, .4, .62, SHR]}}, 'particles_blend')
    ptcl('mist', 'atlas', C['smoke'], {**I(5), **ONCE, **DISC(7, [0, 1, 0]), **LIFE('math.random(2, 4)'), **SP('0.15'), '_bb': CAM('1.6'), 'minecraft:particle_appearance_tinting': {'color': ['variable.color.r', 'variable.color.g', 'variable.color.b', '0.22 * math.sin(180 * variable.particle_age / variable.particle_lifetime)']}}, 'particles_blend')
    ptcl('heal', 'atlas', C['spark'], {**I(8), **ONCE, **DISC(.8, [0, 1, 0]), **LIFE('math.random(0.6, 1.1)'), **SP('math.random(0.8, 1.8)'), '_bb': CAM(f'0.2 * {SHR}'), **grad('#d8ffd0', '#6af08a')})
    ptcl('silence', 'atlas', C['disc'], {**I(10), **ONCE, **SPH(3, 'inwards', True), **LIFE('math.random(0.6, 1.1)'), **SP('math.random(2, 4)'), '_bb': CAM(f'0.24 * {SHR}'), 'minecraft:particle_appearance_tinting': {'color': [.03, .0, .06, .9]}}, 'particles_blend')
def fog_and_text(anims):
    F = lambda s, e, c, t='render': {'fog_start': s, 'fog_end': e, 'fog_color': c, 'render_distance_type': 'render' if t == 'render' else 'fixed'}
    for n, (s, e, c) in {'void': (4, 40, '#05020C'), 'storm': (.1, .75, '#1A2238'), 'dawn': (.25, 1, '#FFE2A0'), 'silence': (6, 44, '#0B0612'), 'celestial': (.3, 1, '#B8C8FF'), 'ember': (.12, .8, '#4A1408'), 'time': (.15, .85, '#C8B878'), 'dream': (.05, .6, '#2A1A4A')}.items():
        fixed = s > 1; w(f'{RP}/fogs/{n}.json', {'format_version': '1.16.100', 'minecraft:fog_settings': {'description': {'identifier': f'gs:{n}'}, 'distance': {'air': F(s, e, c, 'fixed' if fixed else 'render')}}})
    L = ['pack.name=§b§lGod System:§r §eDivine Ascension', 'pack.description=An animated, cinematic RPG journey from mortal to creator.']
    items = {**{f'weapon_{k}': a['weapon'] for k, a in AUTH.items()}, **{f'regalia_{k}': f'Regalia: {a["form"][0]}' for k, a in AUTH.items()}, **{f'sigil_{b["id"]}': f'Sigil: {b["name"]}' for a in AUTH.values() for b in a['ab']}, **{k: m[0] for k, m in {**MATERIALS, **RELICS, **SWORDS, **STAFFS}.items()}, **{f'{k}_{p}': f'{m[0]} {q}' for k, m in ARMOR.items() for p, q in (('helmet', 'Crown'), ('chestplate', 'Mantle'), ('leggings', 'Greaves'), ('boots', 'Treads'))}}
    L += [f'item.gs:{k}={v}' for k, v in items.items()]
    L += [f'tile.gs:{k}.name={v}' for k, v in {'celestial_brick': 'Celestial Brick', 'celestial_tile': 'Celestial Tile', 'celestial_pillar': 'Celestial Pillar', 'celestial_lamp': 'Celestial Lamp', 'void_brick': 'Void Brick', 'void_tile': 'Void Tile', 'divine_altar': 'Divine Altar', 'lore_tablet': 'Lore Tablet', 'temple_heart': 'Temple Heart', 'divine_forge': 'Divine Forge', 'light_bridge': 'Woven Light', 'gate_core': 'Heavenly Gate Core'}.items()]
    E = {**{f'god_{k}': f'{g["name"]}, {g["title"]}' for k, g in GODS.items()}, **{f'boss_{k}': b[1] for k, b in BOSSES.items()}, **{k: b[1] for k, b in {**MOBS, **ALLIES}.items()}, 'follower': 'Worshipper', 'actor': 'Memory', 'fx': 'Divine Energy'}
    L += [f'entity.gs:{k}.name={v}' for k, v in E.items()]+[f'item.spawn_egg.entity.gs:{k}.name=Spawn {b[1]}' for k, b in MOBS.items()]
    L += ['action.interact.talk=Talk', 'tile.gs:celestial_roof.name=Celestial Roof', 'tile.gs:celestial_trim.name=Celestial Trim']
    os.makedirs(f'{RP}/texts', exist_ok=True)
    for p in (RP, BP): os.makedirs(f'{p}/texts', exist_ok=True); open(f'{p}/texts/en_US.lang', 'w').write('\n'.join(L if p == RP else L[:2])+'\n'); w(f'{p}/texts/languages.json', ['en_US'])
