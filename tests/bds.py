#!/usr/bin/env python3
"""Run the add-on on a real Bedrock Dedicated Server.
usage: bds.py <name> [--seconds N] [--suite s1,s2] [--keep] [--port P] [--until TEXT] [--flat]
Each run uses its own server copy + world, so runs can go in parallel."""
import argparse, json, os, shutil, subprocess, sys, time, struct, threading, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import nbt
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
BDS = os.environ.get('BDS_HOME', '/opt/gd/bds')
a = argparse.ArgumentParser(); a.add_argument('name'); a.add_argument('--seconds', type=float, default=60)
a.add_argument('--suite', default=''); a.add_argument('--arg', default=''); a.add_argument('--keep', action='store_true'); a.add_argument('--port', type=int, default=19140)
a.add_argument('--until', default='[GS-TEST] DONE'); a.add_argument('--nohar', action='store_true')
a.add_argument('--cmd', action='append', default=[], help='"<seconds>:<console command>"'); a.add_argument('--flat', action='store_true')
o = a.parse_args()
W = f'/opt/gd/run/{o.name}'
fresh = not (o.keep and os.path.isdir(W))
if fresh:
    shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
    for f in os.listdir(BDS):
        s, d = os.path.join(BDS, f), os.path.join(W, f)
        if f in ('server.properties', 'worlds', 'config'): continue
        if f in ('behavior_packs', 'resource_packs'):
            os.makedirs(d); [os.symlink(os.path.join(s, x), os.path.join(d, x)) for x in os.listdir(s)]
        else: os.symlink(s, d)
    shutil.copytree(f'{BDS}/config', f'{W}/config')
    json.dump({'allowed_modules': ['@minecraft/server', '@minecraft/server-ui', '@minecraft/server-gametest', '@minecraft/server-admin', '@minecraft/common']}, open(f'{W}/config/default/permissions.json', 'w'))
def sync(src, dst): shutil.rmtree(dst, ignore_errors=True); shutil.copytree(src, dst)
sync(f'{ROOT}/packs/BP', f'{W}/behavior_packs/gs_bp'); sync(f'{ROOT}/packs/RP', f'{W}/resource_packs/gs_rp')
if o.suite:  # tests run inside a copy of the shipped pack, on the same stable API versions
    shutil.copytree(f'{ROOT}/tests/suites', f'{W}/behavior_packs/gs_bp/scripts/test'); open(f'{W}/behavior_packs/gs_bp/scripts/test/config.js', 'w').write(f'export const SUITES = {json.dumps(o.suite.split(","))}, ARG = {json.dumps(o.arg)};\n'); open(f'{W}/behavior_packs/gs_bp/scripts/main.js', 'a').write("\nimport './test/index.js';\n")
if not o.nohar:
    sync(f'{ROOT}/tests/harness', f'{W}/behavior_packs/gs_har')
P = open(f'{BDS}/server.properties').read()
for k, v in {'server-port': o.port, 'server-portv6': o.port+1, 'level-name': 'w', 'allow-cheats': 'true', 'online-mode': 'false', 'allow-list': 'false',
  'content-log-console-output-enabled': 'true', 'content-log-file-enabled': 'false', 'view-distance': 10, 'tick-distance': 4, 'enable-lan-visibility': 'false', 'level-seed': '4242', 'max-threads': 2, 'default-player-permission-level': 'operator'}.items():
    P = re.sub(rf'(?m)^#?\s*{re.escape(k)}=.*$', f'{k}={v}', P) if re.search(rf'(?m)^{re.escape(k)}=', P) else P + f'\n{k}={v}\n'
open(f'{W}/server.properties', 'w').write(P)
wd = f'{W}/worlds/w'; os.makedirs(wd, exist_ok=True)
def ver(p): m = json.load(open(p)); return {'pack_id': m['header']['uuid'], 'version': m['header']['version']}
bps = [ver(f'{ROOT}/packs/BP/manifest.json')] + ([] if o.nohar else [ver(f'{ROOT}/tests/harness/manifest.json')])
json.dump(bps, open(f'{wd}/world_behavior_packs.json', 'w')); json.dump([ver(f'{ROOT}/packs/RP/manifest.json')], open(f'{wd}/world_resource_packs.json', 'w'))
def boot(): return subprocess.Popen(['./bedrock_server'], cwd=W, env={**os.environ, 'LD_LIBRARY_PATH': '.'}, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1, errors='replace')
if fresh:  # level.dat is generated once per (flat, harness) flavour, then reused
    tpl = f'/opt/gd/run/_tpl_{int(o.flat)}{int(o.nohar)}.dat'
    if not os.path.exists(tpl):
        p = boot()
        for l in p.stdout:
            if 'Server started' in l: p.stdin.write('stop\n'); p.stdin.flush()
        p.wait(); b = open(f'{wd}/level.dat', 'rb').read(); n, d = nbt.load(b, 8)
        if not o.nohar: d['experiments'] = {'gametest': nbt.Byte(1), 'experiments_ever_used': nbt.Byte(1), 'saved_with_toggled_experiments': nbt.Byte(1)}  # harness only
        if o.flat: d['Generator'] = 2
        r = nbt.dump(d, n); open(tpl, 'wb').write(b[:4] + struct.pack('<i', len(r)) + r)
    shutil.rmtree(f'{wd}/db', ignore_errors=True); shutil.copy(tpl, f'{wd}/level.dat')
log = open(f'{W}/log.txt', 'w'); p = boot(); t0 = time.time(); done = threading.Event(); lines = []
def rd():
    for l in p.stdout:
        lines.append(l); log.write(l); log.flush()
        if o.until and o.until in l: done.set()
    done.set()
threading.Thread(target=rd, daemon=True).start()
cmds = sorted((float(c.split(':', 1)[0]), c.split(':', 1)[1]) for c in o.cmd)
while not done.is_set() and time.time()-t0 < o.seconds:
    while cmds and time.time()-t0 > cmds[0][0]: p.stdin.write(cmds.pop(0)[1]+'\n'); p.stdin.flush()
    done.wait(.25)
try: p.stdin.write('stop\n'); p.stdin.flush(); p.wait(20)
except Exception: p.kill()
time.sleep(.3); txt = ''.join(lines)
noise = ('experimental_', 'Running AutoCompaction')
err = [l.rstrip() for l in lines if re.search(r'ERROR|WARN|\[Scripting\]|\[GS', l) and not any(x in l for x in noise)]
seen = {}
for l in err:
    k = re.sub(r'^\[[^\]]*\]\s*', '', l); seen[k] = seen.get(k, 0)+1
for k, c in list(seen.items())[:160]: print((f'x{c} ' if c > 1 else '')+k[:600])
print(f'--- {o.name}: {time.time()-t0:.0f}s, log {W}/log.txt, finished={"yes" if o.until in txt else "NO"}')
