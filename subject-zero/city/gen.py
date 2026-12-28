"""Raises the city 128 x 128 metres at a time and writes it as Bedrock chunks."""
import json, numpy as np, pickle, struct, sys, os, time, zlib, multiprocessing as mp
from palette import *
from region import *
import places, houses, streets
from houses import hx
T=128; M=2; Y0=-64; H=384; VER=18168865; OUT='/opt/sz/out/'; a_=ID.__getitem__; G=None
def init():
    global G,S,OWN,HT,HO,BB,TH,TI,TR
    z=np.load('/opt/sz/ground.npz'); G,S=z['G'],z['S']; OWN=np.load('/opt/sz/own.npy',mmap_mode='r'); HT=np.load('/opt/sz/ht.npy',mmap_mode='r'); HO=pickle.load(open('/opt/sz/houses.pkl','rb')); BB=np.array([d['b'] for d in HO]); q=np.load('/opt/sz/things.npz'); TH,TI,TR=q['th'],q['ti'],q['tr']
OF=np.array([(0,-1),(0,1),(-1,0),(1,0)])
SOLID=np.array([not(n.startswith(('sz:wn_','sz:g_')) and not n.endswith('_s') or n[3:] in MD.M or n in('minecraft:air','minecraft:water','minecraft:ladder','minecraft:glass') or 'leaves' in n or 'stairs' in n or 'light_block' in n) for n,s in B])
KEEP=np.array([n[3:] in('lab_light','teal','manhole','sewer_lamp','hatch') or 'sea_lantern' in n for n,s in B])
def tree(A,x,z,s,x0,z0,n,g):
    t=s%4; h=5+s%3; i,j=x-x0,z-z0; lf=a_(['oak_leaves','birch_leaves','azalea_leaves','oak_leaves'][t]+'[persistent_bit=1][update_bit=0]'); lo=a_(['oak_log','birch_log','oak_log','spruce_log'][t]+'[pillar_axis=y]')
    for dy in range(h-3,h+4):
        r=[2.1,2.9,3.0,2.8,2.4,1.8,1.0][dy-h+3]
        for dx in range(-3,4):
            for dz in range(-3,4):
                I,J=i+dx,j+dz
                if 0<=I<n and 0<=J<n and (dx*dx+dz*dz)**.5<=r+((hx(x+dx,z+dz,dy)%100)/100-.55)*.9 and A[I,J,dy+64]==0: A[I,J,dy+64]=lf
    if 0<=i<n and 0<=j<n: A[i,j,65:65+h+1]=lo; A[i,j,64]=a_('dirt')
def tile(tx,tz):
    n=T+2*M; x0,z0=X0+tx*T-M,Z0+tz*T-M; A=np.zeros((n,n,H),np.uint16); iy=lambda y:int(y)-Y0; gx=np.clip(np.arange(x0,x0+n)-X0,0,NX-1); gz=np.clip(np.arange(z0,z0+n)-Z0,0,NZ-1); g=G[np.ix_(gx,gz)]; sw=S[np.ix_(gx,gz)]; xi=np.arange(x0,x0+n)[:,None]*np.ones((1,n),int); zi=np.arange(z0,z0+n)[None,:]*np.ones((n,1),int); h=houses.hv(xi,zi,0,5)
    A[:,:,0]=a_('bedrock'); A[:,:,1:iy(0)]=a_('stone'); wat=g==0; A[wat,iy(-12):iy(-10)]=a_('sand'); A[wat,iy(-10):iy(-1)]=W; A[wat,iy(-1)]=0
    top={1:('sz:walk','sz:walk2'),2:('grass_block',)*2,3:('sz:plaza',)*2,4:('sz:court',)*2,5:('sz:path',)*2,7:('sz:asphalt','sz:asphalt2'),8:('sz:zebra',)*2,9:('sz:lane_ns',)*2,10:('sz:lane_ew',)*2,11:('sz:yel_ns',)*2,12:('sz:yel_ew',)*2,13:('sz:kerb',)*2}
    for k,(b,c) in top.items(): q=g==k; A[q,iy(0)]=np.where(h[q]%9==0,a_(c),a_(b))
    A[g==2,iy(-3):iy(0)]=a_('dirt'); po=g==6; A[po,iy(-2):iy(0)]=W
    br=np.where(h%4==0,a_('sz:sewer2'),a_('sz:sewer')).astype(np.uint16)
    for y in range(-13,-6): A[:,:,iy(y)]=np.where(sw>0,br,A[:,:,iy(y)])
    ins=(sw==1)|(sw==2); A[ins,iy(-11):iy(-7)]=0; A[sw==1,iy(-12)]=W; lamp=(sw==1)&(((xi%16==0)&(zi%16<3))|((zi%16==0)&(xi%16<3))); A[lamp,iy(-7)]=a_('sz:sewer_lamp'); q=(sw==1)&((xi+zi)%8==0)&((xi%8==0)|(zi%8==0)); A[q&(A[:,:,iy(-9)]==0),iy(-9)]=LC
    ix=np.where((BB[:,0]<x0+n+1)&(BB[:,0]+BB[:,2]>x0-1)&(BB[:,1]<z0+n+1)&(BB[:,1]+BB[:,3]>z0-1))[0]; deco=[]
    for k in ix: houses.raise_house(A,HO[k],int(k),x0,z0,n,OWN,HT,G,deco)
    for x,z,y,f,b,o in deco:
        if not len(x): continue
        i,j=x+OF[f,0]*o-x0,z+OF[f,1]*o-z0; yy=np.broadcast_to(np.asarray(y),x.shape)+64; ok=(i>=0)&(i<n)&(j>=0)&(j<n)&(yy<H); i,j,yy=i[ok],j[ok],yy[ok]; b=np.broadcast_to(np.asarray(b),x.shape)[ok]; e=(A[i,j,yy]==0)&((yy>66)|((g[i,j]!=7)&(g[i,j]!=0))); A[i[e],j[e],yy[e]]=b[e]
    if -1060<x0+n and x0<-640 and -560<z0+n and z0<170: screens(A,g,x0,z0,n)
    for x,z,s in TR[(TR[:,0]>x0-4)&(TR[:,0]<x0+n+4)&(TR[:,1]>z0-4)&(TR[:,1]<z0+n+4)]: tree(A,int(x),int(z),int(s),x0,z0,n,g)
    for q in range(max(0,tx*NZ//T+tz-1-0),0): pass
    q=TH[(TH[:,0]>=x0)&(TH[:,0]<x0+n)&(TH[:,1]>=z0)&(TH[:,1]<z0+n)]; i,j,y,b=q[:,0]-x0,q[:,1]-z0,q[:,2]+64,q[:,3]; low=q[:,2]<=0; A[i[low],j[low],y[low]]=b[low]; i,j,y,b=i[~low],j[~low],y[~low],b[~low]; e=A[i,j,y]==0; A[i[e],j[e],y[e]]=b[e]
    places.stamp(A,x0,z0,n,None)
    sol=SOLID[A]; hid=sol.copy()   # what nobody can see is plain stone
    for ax in(0,1,2):
        for k in(1,-1): hid&=np.roll(sol,k,ax)
    hid[:,:,0]=False; hid&=~KEEP[A]; A[hid]=a_('stone'); return A[M:-M,M:-M]
AD=None
def screens(A,g,x0,z0,n):
    """Times Square: every wall that looks at the bow tie is a screen"""
    global AD
    if AD is None: AD=np.array([[[a_(f'sz:ad{k}[sz:x={x}][sz:y={y}]') for y in range(5)] for x in range(8)] for k in range(6)])
    LED=np.array([a_(f'sz:led{k}') for k in range(3)]); Z=np.arange(z0,z0+n); XX=np.arange(x0,x0+n)
    for ax,dr,f in((0,-1,2),(0,1,3),(1,-1,0),(1,1,1)):
        air=(np.roll(A[:,:,72],-dr,ax)==0)&(A[:,:,72]!=0)&(g[:,:]!=0)&SOLID_OR_GLASS[A[:,:,72]]; i,j=np.where(air); X,Zz=i+x0,j+z0; ok=(X>-985)&(X<-705)&(Zz>-490)&(Zz<120)&(i>1)&(j>1)&(i<n-2)&(j<n-2); i,j,X,Zz=i[ok],j[ok],X[ok],Zz[ok]
        # only walls that can see the square: open ground for a while in front
        far=np.ones(len(i),bool)
        for d in(3,7,11): a,b=(X+dr*d,Zz) if ax==0 else (X,Zz+dr*d); far&=HT[np.clip(a-X0,0,NX-1),np.clip(b-Z0,0,NZ-1)]==0
        i,j,X,Zz=i[far],j[far],X[far],Zz[far]; u=Zz if ax==0 else X; k,c=u//9,u%9; rev=f in(0,3)
        for y in range(7,49):
            r,q=(y-7)//6,(y-7)%6; hh=houses.hv(k,r,f,77)%12; x=7-c if rev else c; v=np.where((c==8)|(q==5),a_('sz:trim_d'),np.where(hh<9,AD[hh%6,np.clip(x,0,7),min(q,4)],LED[hh%3])); e=SOLID_OR_GLASS[A[i,j,y+64]]; A[i[e],j[e],y+64]=v[e]; ii,jj=(i[e]+dr,j[e]) if ax==0 else (i[e],j[e]+dr); A[ii,jj,y+64]=np.where(A[ii,jj,y+64]!=0,0,A[ii,jj,y+64])
SOLID_OR_GLASS=np.array([n.startswith(('sz:w_','sz:wn_','sz:g_','sz:trim','sz:cap','sz:in_','sz:fl_')) for n,s in B])
# Bedrock's own format ------------------------------------------------------------------------------------------------------
def nb(n,st):
    s=lambda t:struct.pack('<H',len(t))+t.encode(); r=b'\x0a\x00\x00\x08'+s('name')+s(n)+b'\x0a'+s('states')
    for k,v in st.items(): r+=(b'\x08'+s(k)+s(v)) if isinstance(v,str) else (b'\x01'+s(k)+struct.pack('<b',v)) if k.endswith('_bit') else (b'\x03'+s(k)+struct.pack('<i',v))
    return r+b'\x00\x03'+s('version')+struct.pack('<i',VER)+b'\x00'
NB=[nb(n,s) for n,s in B]
def sub(c,y):
    f=c.ravel(); p,ix=np.unique(f,return_inverse=True); k=len(p); bits=next(b for b in(1,2,3,4,5,6,8,16) if 1<<b>=k); per=32//bits; nw=-(-4096//per); q=np.zeros(nw*per,np.uint32); q[:4096]=ix; q=q.reshape(nw,per); w=(q<<(np.arange(per,dtype=np.uint32)*bits)).sum(1,dtype=np.uint64).astype('<u4')
    return b'\x09\x01'+struct.pack('<b',y)+bytes([bits<<1])+w.tobytes()+struct.pack('<i',k)+b''.join(NB[i] for i in p)
def rec(k,v): return struct.pack('<II',len(k),len(v))+k+v
def job(t):
    A=tile(*t); o=[]; bx=X0//16+t[0]*8; bz=Z0//16+t[1]*8; hm=H-1-np.argmax((A!=0)[:,:,::-1],2)
    for cx in range(8):
        for cz in range(8):
            C=A[cx*16:cx*16+16,cz*16:cz*16+16]
            if not C[:,:,63:].any() and (C[:,:,62]==W).all(): continue   # open water: the flat world around the city is the same
            k=struct.pack('<ii',bx+cx,bz+cz); o.append(rec(k+b'\x2c',b'\x2a')); o.append(rec(k+b'\x36',struct.pack('<i',2))); h=(hm[cx*16:cx*16+16,cz*16:cz*16+16].T+1).astype('<i2').tobytes(); o.append(rec(k+b'\x2b',h+b'\x01'+struct.pack('<i',1)+b'\xff'*23)); mx=(int(hm[cx*16:cx*16+16,cz*16:cz*16+16].max())>>4)+1
            for s in range(mx):
                c=C[:,:,s*16:s*16+16]
                if c.any() or s<4: o.append(rec(k+b'\x2f'+struct.pack('<b',s-4),sub(c,s-4)))
    b=b''.join(o); open(f'{OUT}{t[0]}_{t[1]}.rec','wb').write(b); return len(zlib.compress(b,6))
def prepare(old):
    o=pickle.load(open('/opt/sz/city.pkl','rb')); z=np.load('/opt/sz/ground.npz'); PL=places.make(); x0,z0,x1,z1=places.GC
    if old: L=pickle.load(open('/opt/sz/houses.pkl','rb')); own=np.load('/opt/sz/own.npy'); ht=np.load('/opt/sz/ht.npy')
    else:
        L,own,ht=houses.prepare(o,z['R'],z['G'])
        for a,b,c,d in(places.GC,(1322,-800,1432,-722)): own[a-X0:c-X0+1,b-Z0:d-Z0+1]=1<<30; ht[a-X0:c-X0+1,b-Z0:d-Z0+1]=30
        np.save('/opt/sz/own.npy',own); np.save('/opt/sz/ht.npy',ht); pickle.dump(L,open('/opt/sz/houses.pkl','wb')); print('houses',len(L),flush=True)
    th,tr,st,cars=streets.things(o,z['G'],z['R'],own,ht); np.savez('/opt/sz/things.npz',th=np.array(th,np.int32),ti=np.zeros(1),tr=np.array(tr,np.int64)); PL['stations']=[[int(v) for v in s] for s in st]; json.dump(PL,open('/opt/sz/places.json','w')); return len(L),sum(d['S'] for d in L),len(th),len(cars),len(st)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); t0=time.time()
    if 'prep' in sys.argv or 'things' in sys.argv: print('houses, storeys, things, cars, stations:',prepare('things' in sys.argv),round(time.time()-t0),'s',flush=True)
    a=[v for v in sys.argv[1:] if ',' in v]; J=[(x,z) for x in range(NX//T) for z in range(NZ//T)]
    if a: a=[int(v) for v in a[0].split(',')]; J=[(x,z) for x,z in J if X0+x*T<a[2] and X0+x*T+T>a[0] and Z0+z*T<a[3] and Z0+z*T+T>a[1]]
    if 'run' in sys.argv:
        if not a: [os.remove(OUT+f) for f in os.listdir(OUT)]
        with mp.Pool(4,init) as P: z=sum(P.imap_unordered(job,J,2))
        print(len(J),'tiles',round(z/1048576,1),'MB',round(time.time()-t0),'s')
