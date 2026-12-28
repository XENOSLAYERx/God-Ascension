#!/usr/bin/env python3
"""Real server, real city, a simulated player. usage: run.py <part> [seconds] [port]"""
import json, os, shutil, subprocess, sys, threading, time
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); sys.path.insert(0,R+'/../tools'); sys.path.insert(0,R+'/tools'); import nbt; B='/opt/gd/bds'; part=sys.argv[1]; T=float(sys.argv[2]) if len(sys.argv)>2 else 90; port=int(sys.argv[3]) if len(sys.argv)>3 else 24100; W='/opt/gd/run/sz_'+part.replace(':','_')
shutil.rmtree(W,ignore_errors=True); os.makedirs(W)
for f in os.listdir(B):
    if f in('server.properties','worlds','config'): continue
    if f in('behavior_packs','resource_packs'): os.makedirs(f'{W}/{f}'); [os.symlink(f'{B}/{f}/{x}',f'{W}/{f}/{x}') for x in os.listdir(f'{B}/{f}')]
    else: os.symlink(f'{B}/{f}',f'{W}/{f}')
shutil.copytree(B+'/config',W+'/config'); json.dump({'allowed_modules':['@minecraft/server','@minecraft/server-ui','@minecraft/server-gametest','@minecraft/server-admin','@minecraft/common']},open(W+'/config/default/permissions.json','w'))
shutil.copytree(R+'/packs/BP',W+'/behavior_packs/sz_bp'); shutil.copytree(R+'/packs/RP',W+'/resource_packs/sz_rp'); shutil.copytree(R+'/tests/harness',W+'/behavior_packs/sz_har'); shutil.copy(R+'/tests/suite.js',W+'/behavior_packs/sz_bp/scripts/suite.js'); open(W+'/behavior_packs/sz_bp/scripts/main.js','a').write(f"\nimport {{ start }} from './suite.js'; start({json.dumps(part)});\n")
shutil.copytree('/opt/sz/world',W+'/worlds/w'); p=W+'/worlds/w/level.dat'; b=open(p,'rb').read(); n,d=nbt.load(b,8); d['experiments']={k:nbt.Byte(1) for k in('gametest','experiments_ever_used','saved_with_toggled_experiments')}; r=nbt.dump(d,n); open(p,'wb').write(b[:4]+len(r).to_bytes(4,'little')+r); q=W+'/worlds/w/world_behavior_packs.json'; m=json.load(open(R+'/tests/harness/manifest.json'))['header']; L=json.load(open(q)); L.append({'pack_id':m['uuid'],'version':m['version']}); json.dump(L,open(q,'w'))
P=open(B+'/server.properties').read().split('\n'); S={'level-name':'w','online-mode':'false','allow-list':'false','server-port':port,'server-portv6':port+1,'enable-lan-visibility':'false','content-log-console-output-enabled':'true','allow-cheats':'true','view-distance':10,'default-player-permission-level':'operator','max-threads':2}; open(W+'/server.properties','w').write('\n'.join(f"{l.split('=')[0]}={S[l.split('=')[0]]}" if l.split('=')[0] in S else l for l in P))
p=subprocess.Popen(['./bedrock_server'],cwd=W,env={**os.environ,'LD_LIBRARY_PATH':'.'},stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1,errors='replace'); out=[]; done=threading.Event()
def rd():
    for l in p.stdout: out.append(l); '[SZ-TEST] DONE' in l and done.set()
    done.set()
threading.Thread(target=rd,daemon=True).start(); done.wait(T)
try: p.stdin.write('stop\n'); p.stdin.flush(); p.wait(15)
except Exception: p.kill()
open(W+'/log.txt','w').writelines(out); print('##',part); [print('  ',l.strip()[:420]) for l in out if ('SZ-TEST' in l or 'ERROR' in l or 'Error' in l or 'WARN' in l) and 'harness' not in l.split(']')[-1][:9] and 'telemetry' not in l.lower()]; shutil.rmtree(W+'/worlds',ignore_errors=True)
