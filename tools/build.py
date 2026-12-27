#!/usr/bin/env python3
"""Regenerates every asset and definition, then packages the add-on.
usage: build.py [assets] [data] [pack]   (default: all). Hand-written code lives in packs/BP/scripts."""
import json, os, shutil, sys, time, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import *
import art2d, models, anims, rp, bp, structs, audio, vfx, uiart, uihud, uiform
from rp import BOSSES
def clean(root, names): [shutil.rmtree(f'{root}/{n}', ignore_errors=True) for n in names]
def build():
    clean(RP, ['entity', 'attachables', 'particles', 'models', 'animations', 'animation_controllers', 'render_controllers', 'fogs', 'textures/gs']); clean(BP, ['entities', 'items', 'blocks', 'recipes', 'loot_tables', 'spawn_rules', 'worldgen', 'structures'])
    ms = models.build(); clips = anims.build()
    port = {k: ms['god_'+k].render(64, yaw=22, pitch=-8, bg=None, scale=3.7, center=(0, 28.5, 0)) for k in GODS}
    tex = art2d.build_items(); art2d.build_armor(); art2d.build_glyphs(port); art2d.build_particles(); art2d.build_blocks(); art2d.build_ui(); art2d.pack_icon(ms['aurelion' if 'aurelion' in ms else 'god_aurelion'].render(256, yaw=24, bg=None))
    for k, im in port.items(): art2d.save(im, f'{RP}/textures/gs/ui/god_{k}.png')
    rp.w(f'{RP}/textures/item_texture.json', {'resource_pack_name': 'gs', 'texture_name': 'atlas.items', 'texture_data': tex})
    ak = rp.entities(); rp.attachables(); rp.particles(); vfx.build(art2d.save); rp.fog_and_text(clips); audio.build()
    bp.entities(ak); bp.items(); bp.blocks(); bp.loot_recipes(); bp.worldgen(); bp.manifests(); bp.script_data(ak, clips, uiart.build([b[1] for b in BOSSES.values()], ms)); structs.build()
    uihud.build(); uiform.build()  # after the pictures: the first page lists them
def pack():
    out = f'{ROOT}/dist'; os.makedirs(out, exist_ok=True); p = f'{out}/GodSystem_DivineAscension.mcaddon'
    with zipfile.ZipFile(p, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for root, nm in ((BP, 'GodSystem_BP'), (RP, 'GodSystem_RP')):
            for d, _, fs in sorted(os.walk(root)):
                for f in sorted(fs): a = os.path.join(d, f); zi = zipfile.ZipInfo(f'{nm}/{os.path.relpath(a, root)}', (2026, 1, 1, 0, 0, 0)); zi.compress_type = zipfile.ZIP_DEFLATED; zi.external_attr = 0o644 << 16; z.writestr(zi, open(a, 'rb').read())
    s = f'{out}/GodSystem_Source.zip'
    with zipfile.ZipFile(s, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for top in ('packs', 'tools', 'assets', 'tests', 'docs', 'README.md'):
            t = f'{ROOT}/{top}'
            for d, _, fs in (sorted(os.walk(t)) if os.path.isdir(t) else [(ROOT, 0, [top])]):
                for f in sorted(fs): '__pycache__' in d or z.write(os.path.join(d, f), 'GodSystem_Source/'+os.path.relpath(os.path.join(d, f), ROOT))
    print(p, os.path.getsize(p)//1024, 'KB;', s, os.path.getsize(s)//1024, 'KB')
if __name__ == '__main__':
    t = time.time(); a = sys.argv[1:]
    if not a or 'build' in a: build()
    if 'structs' in a: structs.build(); bp.worldgen()
    if not a or 'pack' in a: pack()
    print(f'{time.time()-t:.1f}s')
