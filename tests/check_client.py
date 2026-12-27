#!/usr/bin/env python3
"""Compares every file that only the game client reads with Mojang's own files: each field has to exist there, with the same kind of value.
A server never loads these files, so its log cannot show such mistakes.   python3 tests/check_client.py <bedrock-samples/resource_pack>"""
import sys, json, glob, os, collections
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/packs/RP'; V = sys.argv[1]
def strip(s):
    o, i, q = [], 0, False
    while i < len(s):
        c = s[i]
        if q:
            o.append(c)
            if c == '\\': o.append(s[i+1]); i += 1
            elif c == '"': q = False
        elif c == '"': q = True; o.append(c)
        elif s[i:i+2] == '//': i = s.find('\n', i); i = len(s) if i < 0 else i; continue
        elif s[i:i+2] == '/*': i = s.find('*/', i) + 1
        elif c in '}]':
            while o and o[-1].isspace(): o.pop()
            if o and o[-1] == ',': o.pop()
            o.append(c)
        else: o.append(c)
        i += 1
    return ''.join(o)
def load(f): return json.loads(strip(open(f, encoding='utf-8-sig').read()), strict=False)
# names chosen by the author of a file are replaced by *
FREE = {'render_controllers', 'animations', 'animation_controllers', 'bones', 'textures', 'materials', 'geometry', 'states', 'arrays', 'geometries', 'sound_effects', 'particle_effects', 'rotation', 'position', 'scale', 'curves', 'events', 'locators', 'timeline', 'animate', 'transitions', 'nodes', 'spawn_egg'}
def kind(v): return 'number' if isinstance(v, (int, float)) and not isinstance(v, bool) else type(v).__name__
def walk(v, path, out, free=False):
    out[path].add(kind(v))
    if isinstance(v, dict):
        for k, x in v.items(): walk(x, path + '/' + ('*' if free else k), out, not free and k in FREE)
    elif isinstance(v, list):
        for x in v: walk(x, path + '[]', out, free)
# Molang and numbers are interchangeable in these particle fields (Microsoft's particle reference), and arrays are named by the author.
FINE = ('/render_controllers/*/arrays/*/Array.', '/particle_effect/components/minecraft:emitter_shape_', '/particle_effect/components/minecraft:particle_appearance_billboard/direction/custom_direction', '/particle_effect/components/minecraft:particle_appearance_billboard/uv/flipbook/base_UV',
        '/particle_effect/components/minecraft:particle_appearance_tinting/color/gradient/', '/particle_effect/components/minecraft:particle_initial_spin/', '/minecraft:attachable/description/item/gs:')
bad = 0
for sub in ('entity', 'render_controllers', 'animation_controllers', 'animations', 'models/entity', 'particles', 'fogs', 'attachables'):
    ref, own = collections.defaultdict(set), collections.defaultdict(set); where = {}; n = 0
    for f in glob.glob(f'{V}/{sub}/**/*.json', recursive=True):
        try: walk(load(f), '', ref); n += 1
        except Exception as e: print('  (cannot read', os.path.basename(f), str(e)[:60] + ')')
    fs = glob.glob(f'{R}/{sub}/**/*.json', recursive=True)
    for f in fs:
        o = collections.defaultdict(set); walk(load(f), '', o)
        for k, t in o.items(): own[k] |= t; where.setdefault(k, os.path.basename(f))
    print(f'{sub}: {len(fs)} files against {n}')
    for k in sorted(own):
        if k.startswith(FINE): continue
        if not ref[k]:
            if k.rsplit('/', 1)[0].rstrip('[]') in ref or k.count('/') < 3: print(f'  NOT IN VANILLA  {k}  {own[k]}  ({where[k]})'); bad += 1
        elif own[k] - ref[k]: print(f'  OTHER KIND      {k}  {own[k] - ref[k]}, there {ref[k]}  ({where[k]})'); bad += 1
print(bad, 'unexplained differences'); sys.exit(bool(bad))
