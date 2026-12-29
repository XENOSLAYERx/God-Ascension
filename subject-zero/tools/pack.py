#!/usr/bin/env python3
"""Manifests, world file and the .mcworld people tap to play. usage: pack.py [db] [zip]"""
import json, os, sys, shutil, subprocess, time, zipfile, glob
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); sys.path.insert(0,ROOT+'/../tools'); import nbt
BP,RP=ROOT+'/packs/BP',ROOT+'/packs/RP'; V=[1,0,0]; U='5b1e0f00-7c3a-4d19-8e21-00005ab2ec%02x'; NAME='Subject Zero'; WORLD='/opt/sz/world'; TPL='/opt/gd/run/sample/worlds/w/level.dat'
def j(p,o): os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w').write(json.dumps(o,indent=1))
def manifests():
    h=lambda n,u,d:{'name':n,'description':d,'uuid':U%u,'version':V,'min_engine_version':[1,26,70]}; m={'authors':['Subject Zero'],'license':'Map data (c) OpenStreetMap contributors (ODbL), Overture Maps Foundation'}
    j(BP+'/manifest.json',{'format_version':2,'header':h(NAME,1,'A free city adventure: science, revenge and very strange friends.'),'modules':[{'type':'data','uuid':U%2,'version':V},{'type':'script','language':'javascript','uuid':U%3,'version':V,'entry':'scripts/main.js'}],'dependencies':[{'uuid':U%17,'version':V},{'module_name':'@minecraft/server','version':'2.12.0'},{'module_name':'@minecraft/server-ui','version':'2.4.0'}],'metadata':m})
    j(RP+'/manifest.json',{'format_version':2,'header':h(NAME+' (looks)',17,'Models, pictures and sounds of Subject Zero.'),'modules':[{'type':'resources','uuid':U%18,'version':V}],'metadata':m})
def level(spawn=(0,1,56)):
    b=open(TPL,'rb').read(); n,d=nbt.load(b,8); B=nbt.Byte
    d['FlatWorldLayers']=json.dumps({'biome_id':0,'block_layers':[{'block_name':'minecraft:'+a,'count':c} for a,c in(('bedrock',1),('stone',51),('sand',2),('water',9))],'encoding_version':6,'structure_options':None,'world_version':'version.post_1_18'})
    d.update(Generator=2,GameType=2,Difficulty=2,LevelName='Subject Zero: New York',SpawnX=spawn[0],SpawnY=spawn[1],SpawnZ=spawn[2],Time=nbt.Long(1000),LastPlayed=nbt.Long(int(time.time())),RandomSeed=nbt.Long(1811))
    for k,v in dict(domobspawning=0,doweathercycle=1,mobgriefing=0,keepinventory=1,dofiretick=0,doinsomnia=0,tntexplodes=0,showcoordinates=0,commandsEnabled=1,cheatsEnabled=1,doimmediaterespawn=1,recipesunlock=0,projectilescanbreakblocks=0,showdeathmessages=0,sendcommandfeedback=0,hasBeenLoadedInCreative=0,spawnMobs=1).items(): d[k]=B(v)
    d.update(randomtickspeed=0,spawnradius=0,serverChunkTickRange=4); r=nbt.dump(d,n); return b[:4]+len(r).to_bytes(4,'little')+r
def db():
    """all chunks in key order, so that the database has almost nothing left to tidy up"""
    import struct; shutil.rmtree(WORLD,ignore_errors=True); os.makedirs(WORLD); L=[]
    for f in glob.glob('/opt/sz/out/*.rec'):
        d=open(f,'rb').read(); i=0
        while i<len(d): k,v=struct.unpack_from('<II',d,i); L.append((d[i+8:i+8+k],d[i:i+8+k+v])); i+=8+k+v
    L.sort(key=lambda q:q[0]); open('/opt/sz/all.bin','wb').writelines(q[1] for q in L); print(len(L),'records',flush=True); print(subprocess.run(['/opt/sz/ldbtool','write',WORLD+'/db','/opt/sz/all.bin','7'],capture_output=True,text=True)); os.remove('/opt/sz/all.bin')
def world():
    os.path.exists(ROOT+'/docs/world_icon.jpeg') and shutil.copy(ROOT+'/docs/world_icon.jpeg',WORLD+'/world_icon.jpeg'); open(WORLD+'/level.dat','wb').write(level()); open(WORLD+'/levelname.txt','w').write('Subject Zero: New York')
    j(WORLD+'/world_behavior_packs.json',[{'pack_id':U%1,'version':V}]); j(WORLD+'/world_resource_packs.json',[{'pack_id':U%17,'version':V}])
def zipit():
    out=ROOT+'/dist/SubjectZero_NewYork.mcworld'; os.makedirs(os.path.dirname(out),exist_ok=True)
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for r,n in((WORLD,''),(BP,'behavior_packs/SubjectZero_BP/'),(RP,'resource_packs/SubjectZero_RP/')):
            for d,_,f in sorted(os.walk(r)):
                for x in sorted(f):
                    if x not in('LOCK','LOG','LOG.old'): p=os.path.join(d,x); z.write(p,n+os.path.relpath(p,r))
    print(out,os.path.getsize(out)>>20,'MB')
if __name__=='__main__':
    a=sys.argv[1:]; manifests()
    if 'db' in a: db()
    if 'db' in a or 'world' in a or 'zip' in a: world()
    if 'zip' in a: zipit()
