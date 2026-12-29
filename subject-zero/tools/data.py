"""Street names, stations and landmarks for the scripts."""
import json, math, pickle, sys, os, numpy as np, shapely; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','city')); from region import *; import houses; from palette import SIGNS
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
def _cells(a):
    """Walks in from the street door: only shops that can be entered count, and the keeper stands at the nearest free place to the counter."""
    t,L=a; import gen, collections; from palette import B; from region import X0 as RX,Z0 as RZ; gen.init() if not getattr(gen,'_on',0) else None; gen._on=1; A={}; out=[]; N=[n for n,s in B]; AIR=np.array([n in('minecraft:air','minecraft:light_block_15','minecraft:light_block_10') for n in N]); LOW=AIR|np.array([n=='sz:rug' for n in N]); W=np.array([n in('sz:walk','sz:walk2','sz:kerb','sz:plaza','sz:path') for n in N])
    def at(x,z):
        k=((x-RX)//128,(z-RZ)//128)
        if k not in A: q=np.asarray(gen.tile(*k))[:,:,64:67]; A[k]=np.stack([(~AIR[q[...,0]])&LOW[q[...,1]]&AIR[q[...,2]],AIR[q[...,1]],W[q[...,0]]],-1)
        return A[k][(x-RX)%128,(z-RZ)%128]
    for i,(k,x,z,x2,z2) in L:
        q=collections.deque([(x,z)] if at(x,z)[0] else []); seen=set(q); st=0; best=None; ux,uz=np.sign(x2-x),np.sign(z2-z)
        while q:
            c=q.popleft(); f=at(*c); deep=(c[0]-x)*ux+(c[1]-z)*uz
            if deep<0 and f[2] or deep<=-3: st+=1
            if deep>=3 and f[1]: h=math.hypot(c[0]-x2,c[1]-z2); best=min(best,(h,)+c) if best else (h,)+c
            if deep<-4: continue
            for n in((c[0]+1,c[1]),(c[0]-1,c[1]),(c[0],c[1]+1),(c[0],c[1]-1)):
                if n not in seen and abs(n[0]-x)+abs(n[1]-z)<34 and at(*n)[0]: seen.add(n); q.append(n)
        free=[(math.hypot(a,b),x2+a,z2+b) for a in range(-3,4) for b in range(-3,4) if (f:=at(x2+a,z2+b))[0] and f[1]]
        out.append((i,)+((min(free)[1:]) if st and best and best[0]<7 and free and min(free)[0]<=best[0] else best[1:] if st and best else (None,None))+(bool(st),))
    return out
def stand(SH):
    from multiprocessing import Pool; from region import X0 as RX,Z0 as RZ; J={}
    for i,s in enumerate(SH): J.setdefault(((s[1]-RX)//128,(s[2]-RZ)//128),[]).append((i,s))
    with Pool(4) as P: R=[q for r in P.imap_unordered(_cells,J.items(),2) for q in r]
    R.sort(); moved=sum(1 for i,x,z,o in R if x is not None and (x,z)!=(SH[i][3],SH[i][4])); print(len(R),'shops, counter moved',moved,'cannot be entered',sum(not o for *_,o in R)); return [[SH[i][0],SH[i][1],SH[i][2],int(x),int(z)] for i,x,z,o in R if x is not None]
def build():
    o=pickle.load(open('/opt/sz/city.pkl','rb')); s=o['s']; s=s[(s.subtype=='road')&s['class'].isin(['primary','secondary','tertiary','residential','unclassified','motorway'])&s.name.notna()]; C=32; gx,gz=NX//C,NZ//C; N=[]; P=[[],[]]
    for g,n in zip(s.g,s.name):
        c=shapely.get_coordinates(shapely.segmentize(g,12)); 
        if not ((c[:,0]>X0)&(c[:,0]<X1)&(c[:,1]>Z0)&(c[:,1]<Z1)).any(): continue
        if n not in N: N.append(n)
        d=c[-1]-c[0]; P[0 if abs(d[1])>abs(d[0]) else 1]+= [(x,z,N.index(n)) for x,z in c]
    out=[]
    for q in P:
        q=np.array(q); G=[]
        for i in range(gx):
            for j in range(gz): d=(q[:,0]-(X0+i*C+16))**2+(q[:,1]-(Z0+j*C+16))**2; k=d.argmin(); G.append(int(q[k,2]) if d[k]<170**2 else -1)
        out.append(G)
    short=lambda n: n.replace('West ','W ').replace('East ','E ').replace(' Street',' St').replace(' Avenue',' Av').replace(' of the Americas',' of the Americas'); pl=json.load(open('/opt/sz/places.json')); I=o['i']; I=I[(I['class']=='subway_station')&I.name.notna()]; SN=[(n,g.centroid.x,g.centroid.y) for n,g in zip(I.name,I.g)]; st=[]
    for x,z,ax,sg in pl['stations']:
        n=min(SN,key=lambda q:(q[1]-x)**2+(q[2]-z)**2)[0]; f=lambda p,q:(x+p,z+sg*(q+1)) if ax==0 else (x+sg*(q+1),z+p); st.append([n.replace('–',' '),*f(22,2),*f(-2,1)])
    seen={}; 
    for q in st: seen[q[0]]=seen.get(q[0],0)+1
    st=sorted(st,key=lambda q:q[2]); c=np.load('/opt/sz/ground.npz')['G']
    L=[('City Zoo',-646,-1336),('Museum of Nature',821,266),('Army Depot',-2172,852),('Grand Central',0,56),('Times Square',-845,40),('Empire State Building',-310,765),('Hale Tower',-110,66),('Flatiron Building',-300,1690),('Bryant Park',-500,190),('Rockefeller Center',-390,-520),('Columbus Circle',-1160,-1290),('United Nations',905,-40),('Union Square',-120,2240),('Blackwell Prison',1377,-708),('Hudson Yards',-1990,760)]
    L=[[n,x,z] for n,x,z in L]; own=np.load('/opt/sz/own.npy',mmap_mode='r')
    for q in L:   # stand on free ground
        for r in range(60):
            k=[(q[1]+dx,q[2]+dz) for dx in range(-r,r+1) for dz in range(-r,r+1) if max(abs(dx),abs(dz))==r and own[q[1]+dx-X0,q[2]+dz-Z0]<0 and c[q[1]+dx-X0,q[2]+dz-Z0] in(1,3,5,8)]
            if k: q[1],q[2]=map(int,k[0]); break
    L[0][1:]=[-643,-1338]   # behind the zoo's own fence
    MH=pl.pop('manholes'); pl.pop('stations'); SH=stand(houses.shop_list(pickle.load(open('/opt/sz/houses.pkl','rb')))); D={'X0':X0,'Z0':Z0,'C':C,'GX':gx,'GZ':gz,'NAMES':[short(n) for n in N]}; os.makedirs(ROOT+'/packs/BP/scripts/data',exist_ok=True)
    j=lambda v:json.dumps(v,ensure_ascii=False,separators=(',',':')); open(ROOT+'/packs/BP/scripts/data/city.js','w').write('// GENERATED by tools/data.py from map data (c) OpenStreetMap contributors, Overture Maps Foundation\n'+''.join(f'export const {k} = {j(v)};\n' for k,v in {**D,'AV':out[0],'ST':out[1],'STATIONS':[[q[0],int(q[1]),int(q[2]),int(q[3]),int(q[4])] for q in st],'LANDMARKS':L,'PLACES':pl,'MANHOLES':MH,'KINDS':list(SIGNS),'SHOPS':SH}.items())); print(len(N),'streets',len(st),'stations',L)
if __name__=='__main__': build()
