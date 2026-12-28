"""What stands in the street: real lamps, trees, hydrants, benches and lights, and the rest where the city would put it: parked cars, carts, newsstands, sheds, bus stops, subway stations."""
import numpy as np, pickle, math
from scipy import ndimage as nd
from palette import *
from region import *
from houses import hx, F
a_=ID.__getitem__
def things(o,G,R,own,ht):
    """list of (x,z,y,block number); big things are written as many blocks"""
    rs=np.random.RandomState(11); out=[]; put=lambda x,z,y,b: out.append((int(x),int(z),int(y),b if isinstance(b,(int,np.integer)) else a_('sz:'+b))); at=lambda n,f: f'{n}[sz:f={f}]'; inn=lambda x,z: X0+26<=x<X1-26 and Z0+26<=z<Z1-26; taken=(own>=0)|(G==0); g=lambda x,z: G[x-X0,z-Z0]; D,ind=nd.distance_transform_edt(R,return_indices=True)
    def free(x,z,r=0): return not taken[x-X0-r:x-X0+r+1,z-Z0-r:z-Z0+r+1].any()
    def take(x,z,r=0): taken[x-X0-r:x-X0+r+1,z-Z0-r:z-Z0+r+1]=True
    def toroad(x,z):   # which way the street is
        dx,dz=ind[0][x-X0,z-Z0]-(x-X0),ind[1][x-X0,z-Z0]-(z-Z0); return (2 if dx<0 else 3) if abs(dx)>abs(dz) else (0 if dz<0 else 1)
    I=o['i']; kind={'street_lamp':'lamp','fire_hydrant':'hydrant','bench':'bench','waste_basket':'bin','post_box':'mailbox','traffic_signals':'signal','bollard':'bollard','bus_stop':'bus','bicycle_parking':'hoop','bicycle_rental':'bikes','subway_station':'sub','information':'link'}; L=[]
    for gg,c in zip(I.g,I['class']):
        if c in kind: q=gg.centroid; x,z=math.floor(q.x),math.floor(q.y); inn(x,z) and L.append((kind[c],x,z))
    def side(x,z):   # onto the sidewalk if the map says it stands in the road
        for r in range(0,9):
            for dx in range(-r,r+1):
                for dz in range(-r,r+1):
                    if max(abs(dx),abs(dz))==r and g(x+dx,z+dz) in(1,3,13) and free(x+dx,z+dz): return x+dx,z+dz
        return None
    stations=[]; seen=[]
    for k,x,z in [q for q in L if q[0]=='sub']:   # an entrance on the nearest sidewalk: twenty steps down along the kerb
        if any(abs(x-a)+abs(z-b)<90 for a,b in seen): continue
        best=None
        for dx in range(-46,47):
            for dz in range(-46,47):
                X,Z=x+dx,z+dz
                if not inn(X-4,Z-24) or not inn(X+4,Z+24) or g(X,Z)!=13: continue
                for ax in(0,1):
                    a,b=(slice(X-X0,X-X0+22),slice(Z-Z0-4,Z-Z0+5)) if ax==0 else (slice(X-X0-4,X-X0+5),slice(Z-Z0,Z-Z0+22)); K=G[a,b]; 
                    if K.shape!=((22,9) if ax==0 else (9,22)): continue
                    T=taken[a,b]; K,T=(K,T) if ax==0 else (K.T,T.T)
                    for sg,rows in((1,slice(5,8)),(-1,slice(1,4))):
                        if np.isin(K[:,rows],(1,3)).all() and not T[:,rows].any(): d=abs(dx)+abs(dz); best=min(best,(d,X,Z,ax,sg)) if best else (d,X,Z,ax,sg)
        if not best: continue
        _,X,Z,ax,sg=best; seen.append((x,z)); q0=Z+sg if ax==0 else X+sg   # three lanes: sg*1..sg*3
        def P(p,q,y,b): put(X+p,Z+sg*(q+1),y,b) if ax==0 else put(X+sg*(q+1),Z+p,y,b)
        for p in range(22):
            for q in range(3): (taken.__setitem__((X-X0+p,Z-Z0+sg*(q+1)),True) if ax==0 else taken.__setitem__((X-X0+sg*(q+1),Z-Z0+p),True))
        stations.append([X,Z,ax,sg])
        for p in range(22):
            for q in range(-1,4):
                lane=0<=q<3; y=-p if p<=18 else -18
                if lane:
                    if p<=18:
                        for h in range(-p,1 if p<7 else -p+5): P(p,q,h,0)
                        P(p,q,-p-1+0,f'subtile') if p else None; out.append((X+p if ax==0 else X+sg*(q+1),Z+sg*(q+1) if ax==0 else Z+p,-p,a_(f'quartz_stairs[upside_down_bit=0][weirdo_direction={1 if ax==0 else 3}]')))
                        if p>=7: P(p,q,-p+5,'ceil_g')
                    else: [P(p,q,h,0) for h in range(-18,-13)]; P(p,q,-19,'fl_tile'); P(p,q,-13,'ceil_g')
                elif p: [P(p,q,h,'subtile') for h in range(max(-19,-p-1),0 if p<7 else -p+6)]
                if not lane and p<7: P(p,q,1,at('iron_fence',0 if ax==0 else 2))
                if p==7 and lane: P(p,q,1,at('iron_fence',2 if ax==0 else 0))
            if p%6==3 and p>=7: P(p,1,-p+4,'clight')
        P(0,-1,1,'globe'); P(0,3,1,'globe'); 
        # the platform lies across the end of the stairs
        for p in range(18,64):
            for q in range(-6,9):
                e=p in(18,63) or q in(-6,8); tr=q in(5,6,7)
                for h in range(-20,-12):
                    if h==-20 or h==-13: b='ceil_g'
                    elif e: b=None if (p==18 and 0<=q<3 and h>=-18) else 'subtile'
                    elif h==-19: b='track' if tr else 'subedge' if q==4 else 'fl_tile'
                    else: b=0
                    if b is not None: P(p,q,h,b)
            if 18<p<63:
                if p%8==3: P(p,2,-14,'lab_light'); P(p,-3,-14,'lab_light'); [P(p,3,h,'w_iron') for h in range(-18,-14)]
                if p%8==7: P(p,-5,-18,at('bench',1 if ax==0 and sg>0 else 0 if ax==0 else 3 if sg>0 else 2)); P(p,-5,-16,at('mapsign',(1 if sg>0 else 0) if ax==0 else (3 if sg>0 else 2)))
        for p in range(26,56):   # a train that waits
            for q in(5,6,7):
                for h in range(-18,-14):
                    b=0; 
                    if h==-15: b='w_iron'
                    elif q in(5,7) or p in(26,55): b='w_iron' if h==-18 or (p-26)%5 in(0,4) else 'g_silver'
                    if q==5 and (p-26)%10 in(6,7) and h<-15: b=0
                    P(p,q,h,b)
            P(p,6,-19,'fl_conc'); P(p,5,-19,'fl_conc'); P(p,7,-19,'fl_conc')
            if (p-26)%5==2: P(p,6,-15,'lab_light')
            if (p-26)%10 in(1,2,3): P(p,6,-18,at('bench',0))
        P(20,-2,-18,at('machine',(1 if sg>0 else 0) if ax==0 else (3 if sg>0 else 2)))
    cars=[]; kerb=np.argwhere(G==13); order=rs.permutation(len(kerb)); X_=np.load('/opt/sz/ground.npz')['X']; cross=nd.binary_dilation(X_,iterations=7)|(G==8); bad=cross.copy(); used=np.zeros_like(bad)
    for i in order:   # parked cars along straight kerbs
        x,z=kerb[i]
        if not(8<x<NX-12 and 8<z<NZ-12) or rs.rand()>.3: continue
        for ax,dr in((0,1),(0,-1),(1,1),(1,-1)):
            s=(slice(x,x+5),slice(z+1,z+3) if dr>0 else slice(z-2,z)) if ax==0 else (slice(x+1,x+3) if dr>0 else slice(x-2,x),slice(z,z+5)); k=(slice(x,x+5),z) if ax==0 else (x,slice(z,z+5))
            if R[s].all() and (G[k]==13).all() and not bad[s].any() and not used[s].any() and np.isin(G[s],(7,9,10)).all():
                far=(slice(x,x+5),z+dr*5) if ax==0 else (x+dr*5,slice(z,z+5))
                if not R[far].all(): break
                used[s]=True; cars.append((x+X0,z+Z0,ax,dr)); break
    for x,z,ax,dr in cars:
        h=hx(x,z); c=[0,1,2,3,4,5,6,3,4,5,3,4][h%12]; rev=dr<0 if ax==0 else dr>0
        # front looks along -axis or +axis, on the right side of the road
        f=(2 if dr<0 else 3) if ax==0 else (0 if dr>0 else 1); a0,b0=(x,(z+1 if dr>0 else z-2)) if ax==0 else ((x+1 if dr>0 else x-2),z)
        for i,pc in enumerate('abcd'):
            for w in(0,1):
                p=i if f in(0,2) else 3-i; X,Z=(a0+p,b0+w) if ax==0 else (a0+w,b0+p); lft={0:w==0,1:w==1,2:w==1,3:w==0}[f]; st=f'[sz:c={c}][sz:f={f}]'; put(X,Z,1,f"car_{pc}{'l' if lft else 'r'}"+st); 
                if pc in'bc': put(X,Z,2,f"car_{'x' if c==0 and pc=='b' else 't'}{'l' if lft else 'r'}"+st)
    for k,x,z in L:
        if k in('lamp','signal','tree','sub'): continue
        q=side(x,z)
        if not q: continue
        x,z=q; f=toroad(x,z); take(x,z)
        if k=='bench': 
            put(x,z,1,at('bench',f)); d=(1,0) if f<2 else (0,1); free(x+d[0],z+d[1]) and g(x+d[0],z+d[1]) in(1,2,3,5) and (put(x+d[0],z+d[1],1,at('bench',f)),take(x+d[0],z+d[1]))
        elif k=='bus':
            for i in range(-1,2):
                X,Z=(x+i,z) if f<2 else (x,z+i)
                if (free(X,Z) or i==0) and g(X,Z) in(1,3): put(X,Z,1,at('busstop',f)); put(X,Z,2,at('busstop',f)) if 0 else None; take(X,Z)
        elif k=='bikes':
            for i in range(10):
                X,Z=(x+i,z) if f<2 else (x,z+i)
                if (free(X,Z) or i==0) and g(X,Z) in(1,3,13): put(X,Z,1,at('bike',(f+2)%4)); take(X,Z)
        elif k in('hoop','link','hydrant','mailbox'): put(x,z,1,at(k,f))
        else: put(x,z,1,k)
    trees=[]; l=o['l']
    for gg,c in zip(l.g,l['class']):
        if c=='tree':
            x,z=math.floor(gg.centroid.x),math.floor(gg.centroid.y)
            if inn(x,z) and g(x,z) not in(0,7,8,9,10,12) and free(x,z): trees.append((x,z,hx(x,z))); take(x,z)
    lamps=[(x,z) for k,x,z in L if k=='lamp']; m=np.zeros_like(R); [m.__setitem__((x-X0,z-Z0),True) for x,z in lamps]; far=nd.distance_transform_edt(~m); spots=list(lamps)
    for i in rs.permutation(len(kerb)):
        x,z=kerb[i]
        if (x%4==0 or z%4==0) and far[x,z]>26: spots.append((x+X0,z+Z0)); a,b=max(0,x-28),max(0,z-28); s=np.s_[a:x+29,b:z+29]; yy,xx=np.ogrid[a:min(NX,x+29),b:min(NZ,z+29)]; far[s]=np.minimum(far[s],np.hypot(yy-x,xx-z))
    OF=((0,-1),(0,1),(-1,0),(1,0))
    for x,z in spots:
        if not inn(x,z): continue
        q=side(x,z)
        if not q: continue
        x,z=q; f=toroad(x,z); dx,dz=OF[f]; take(x,z); put(x,z,1,'pole_b'); [put(x,z,y,'pole') for y in range(2,8)]; put(x,z,8,'pole')
        if ht[x+dx-X0,z+dz-Z0]==0: put(x+dx,z+dz,8,at('arm',f)); put(x+2*dx,z+2*dz,8,at('lamp',f))
    # corners: signals on arms, walk lights and street signs
    lab,n=nd.label(X_); 
    for x0,z0 in [(s[0],s[1]) for s in nd.find_objects(lab)]:
        for cx,cz,fx,fz in((x0.start-2,z0.start-2,3,1),(x0.stop+1,z0.stop+1,2,0),(x0.start-2,z0.stop+1,3,0),(x0.stop+1,z0.start-2,2,1)):
            if not(8<cx<NX-8 and 8<cz<NZ-8) or G[cx,cz] not in(1,13,3) or taken[cx,cz]: continue
            X,Z=cx+X0,cz+Z0; take(X,Z); s=hx(X,Z)%4
            if (cx<x0.start)==(cz<z0.start): put(X,Z,1,at('walksig',fx)); [put(X,Z,y,'pole') for y in range(2,6)]; put(X,Z,6,at('ssign',0)); dx,dz=OF[fx]; [put(X+dx*i,Z+dz*i,5,at('arm',fx)) for i in(1,2)]; put(X+dx*3,Z+dz*3,5,at('signal',fx))
            else: put(X,Z,1,['bin',at('newsbox',fx),'planter',at('hydrant',fx)][s])
    for i in rs.permutation(len(kerb))[:5200]:   # everything else the sidewalk carries
        x,z=kerb[i]; X,Z=x+X0,z+Z0
        if not inn(X-6,Z-6) or not inn(X+6,Z+6) or taken[x,z] or cross[x,z]: continue
        f=toroad(X,Z); q=rs.rand(); ax=0 if f<2 else 1; along=lambda i:(X+i,Z) if ax==0 else (X,Z+i)
        if q<.17: 
            for i_ in range(1+rs.randint(3)): A=along(i_); free(*A) and g(*A)==13 and (put(*A,1,'bags'),take(*A))
        elif q<.27:
            if free(*along(1)): put(X,Z,1,at('cart',f^1)); put(*along(1),1,at('cart',f^1)); put(X,Z,2,'umbrella'); take(X,Z); take(*along(1))
        elif q<.33: [ (put(*along(i_),1,at('kiosk',f^1)),put(*along(i_),2,at('shelf_d',f^1)) if i_ else None,take(*along(i_))) for i_ in range(3) if free(*along(i_))]
        elif q<.45: put(X,Z,1,at('link',f)); take(X,Z)
        elif q<.55: put(X,Z,1,at('newsbox',f^1)); take(X,Z)
        elif q<.62: put(X,Z,1,at('phoneb',f^1)); put(X,Z,2,at('phoneb',f^1)) if 0 else None; take(X,Z)
        elif q<.82: put(X,Z,1,'planter'); take(X,Z)
        else: put(X,Z,1,'bin'); take(X,Z)
    road=np.argwhere(R&~cross); 
    for i in rs.permutation(len(road))[:150]:   # Con Edison's chimneys, in the middle of the road
        x,z=road[i]; 
        if used[x-2:x+3,z-2:z+3].any() or not R[x-3:x+4,z-3:z+4].all(): continue
        X,Z=x+X0,z+Z0; put(X,Z,1,'steam'); put(X,Z,2,'steam'); put(X,Z,3,'steam_t'); [put(X+a,Z+b,1,'cone') for a,b in((2,0),(-2,0),(0,2),(0,-2))]
    # sidewalk sheds and scaffolding in front of some houses
    fr=np.argwhere((G==1)&(own<0)&nd.binary_dilation(own>=0)); sh=np.zeros_like(R); 
    for i in rs.permutation(len(fr))[:260]:
        x,z=fr[i]
        for ax in(0,1):
            k=[(x+j,z) if ax==0 else (x,z+j) for j in range(16)]
            if any(not(4<a<NX-4 and 4<b<NZ-4) for a,b in k): continue
            for dr in(1,-1):
                n_=lambda a,b,o:(a,b+dr*o) if ax==0 else (a+dr*o,b)
                if all(own[n_(a,b,-1)]>=0 and own[a,b]<0 and own[n_(a,b,1)]<0 and G[n_(a,b,1)] in(1,13) and not taken[a,b] and not taken[n_(a,b,1)] and ht[n_(a,b,-1)]>14 for a,b in k):
                    for j,(a,b) in enumerate(k):
                        for o_ in(0,1): c=n_(a,b,o_); put(c[0]+X0,c[1]+Z0,3,'shed'); (o_==1 and j%4==0) and [put(c[0]+X0,c[1]+Z0,y,'shed_p' if y==3 else at('scaff',0)) if y==3 else put(c[0]+X0,c[1]+Z0,y,'pole') for y in(1,2,3)]
                        if hx(x,z)%2: [put(a+X0,b+Z0,y,at('scaff',(0 if dr<0 else 1) if ax==0 else (2 if dr<0 else 3))) for y in range(4,min(28,int(ht[n_(a,b,-1)])-1))]
                        taken[a,b]=True
                    break
    return out,trees,stations,cars
