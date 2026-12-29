"""Real outlines become real houses: storeys with walls, windows, stairs, lifts, corridors, furnished rooms and shops; outside cornices, fire escapes, awnings, signs and roofs."""
import numpy as np, pickle, shapely, math
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from palette import *
from region import *
import rooms, places
a_=ID.__getitem__; GH=5; FH=4
def up(h): return h if h<=150 else 150+(h-150)*.5        # the sky ends at 319: what is taller than 150 m grows at half speed
def hx(*a):
    v=0
    for q in a: v=(v*1000003)^(int(q)&0xffffffff); v&=0xffffffffffff; v^=v>>13
    return v
def rnd(*a): return (hx(*a)*2654435761%(1<<32))/(1<<32)
np.seterr(over='ignore')
def hv(a,b,c,s): # the same for arrays
    v=(np.asarray(a).astype(np.int64)*73856093)^(np.asarray(b).astype(np.int64)*19349663)^(np.asarray(c).astype(np.int64)*83492791)^((int(s)%1000003)*2654435761); v=(v^(v>>13))*1274126177; return ((v^(v>>16))&0x7fffffff)
def rgb(c):
    try: c=str(c).lstrip('#'); return tuple(int(c[i:i+2],16) for i in (0,2,4)) if len(c)==6 else None
    except Exception: return None
near=lambda c,D: min(D,key=lambda k:sum((a-b)**2 for a,b in zip(c,rgb(D[k]))))
SY=lambda s: 0 if s==0 else GH+FH*(s-1)                    # the floor of storey s
ST=lambda h: max(1,round((up(h)-GH)/FH)+1)
def pick(seed,k,L): return L[hx(seed,k)%len(L)]
def style(seed,r,h,area,z):
    """how a house is dressed: kind, wall, base wall, glass, trims"""
    c=rgb(r.facade_color); m=r.facade_material if isinstance(r.facade_material,str) else None; cl=r.class_ if isinstance(r.class_,str) else ''; q=rnd(seed,1); g=near(c,GLASS) if c else pick(seed,2,['blue','dark','green','silver','bronze','black','blue','silver','dark'])
    off=cl in('office','commercial'); soho=z>2900 and h<40
    if m=='glass' or (m is None and (h>115 and q<.6 or h>45 and off and q<.5)): return dict(k='glass' if q<.42 or h>150 else 'condo',g=g,w=pick(seed,3,['conc','stone','marble','trim_d']),b='stone')
    if m=='concrete': w='conc'
    elif c: w=near(c,WALLS)
    elif m=='stone': w='lime'
    elif h<26: w=pick(seed,3,['red','red','red','brown','brownst','tan','orange','gray','white','red','dark','brownst'])
    elif h<70: w=pick(seed,3,['red','tan','tan','lime','white','brown','terra','gray','red','conc'])
    else: w=pick(seed,3,['lime','terra','lime','tan','conc','white','stone','gray','marble'])
    if soho and q<.45: return dict(k='loft',w=pick(seed,4,['iron','iron','lime','red']),b='iron',g=g)
    if h<24 and area<420: return dict(k='tenement' if w not in('brownst',) else 'town',w=w,b='stone' if q<.5 else w,g=g)
    if h<75: return dict(k=('tenement' if h<30 else 'prewar') if w in BRICK and q<.8 else 'loft' if q<.5 else 'office',w=w,b='lime' if w in BRICK else 'stone',g=g)
    return dict(k='deco' if w in STONE or q<.6 else 'office',w=w,b='stone' if w!='stone' else 'lime',g=g)
NAMED={'One Vanderbilt':dict(k='glass',g='black',w='trim_d',b='stone'),'Empire State Building':dict(k='deco',w='lime',b='lime',g='silver'),'Chrysler Building':dict(k='deco',w='white',b='stone',g='silver'),'30 Rockefeller Plaza':dict(k='deco',w='lime',b='lime',g='silver'),'Flatiron Building':dict(k='prewar',w='terra',b='lime',g='silver'),'MetLife Building':dict(k='office',w='conc',b='conc',g='silver')}
def use(seed,r,h):
    c=(r.class_ if isinstance(r.class_,str) else '')+' '+(r.subtype if isinstance(r.subtype,str) else ''); q=rnd(seed,9)
    for k,v in (('hotel','hotel'),('school','school'),('university','school'),('college','school'),('hospital','ward'),('medical','ward'),('church','church'),('cathedral','church'),('synagogue','church'),('religious','church'),('warehouse','loft'),('industrial','loft'),('parking','store'),('garage','store'),('office','office'),('commercial','office'),('government','office'),('civic','office'),('residential','apt'),('apartments','apt'),('house','apt')):
        if k in c: return v
    return 'office' if h>90 and q<.7 else 'hotel' if q<.07 else 'office' if h>45 and q<.55 else 'loft' if q<.12 else 'apt'
def mask(g,x0,z0,nx,nz):
    im=Image.new('1',(nx,nz)); d=ImageDraw.Draw(im); f=lambda c:[(x-x0-.5,z-z0-.5) for x,z in shapely.get_coordinates(c)]
    for q in getattr(g,'geoms',[g]):
        if q.geom_type=='Polygon': d.polygon(f(q.exterior),fill=1); [d.polygon(f(h),fill=0) for h in q.interiors]
    return np.array(im).T.copy()
def prepare(o,R,G):
    """decides everything about a house that all its pieces must agree on"""
    b=o['b'].rename(columns={'class':'class_'}); p=o['p']; box=shapely.box(X0+2,Z0+2,X1-2,Z1-2); b=b[shapely.intersects(box,b.g.values)]; by={k:g for k,g in p.groupby('building_id')}; f=lambda v,d: d if v is None or v!=v else float(v); L=[]; own=np.full((NX,NZ),-1,np.int32); ht=np.zeros((NX,NZ),np.int16)
    for r in b.itertuples():
        if r.is_underground==True or r.name in places.SKIP: continue
        cx,cz=r.g.centroid.x,r.g.centroid.y
        if any(x0<=cx<=x1 and z0<=cz<=z1 for x0,z0,x1,z1 in places.CLEAR): continue
        h=f(r.height,0) or f(r.num_floors,0)*3.4 or 9; P=by.get(r.id); V=[]; done=0
        if P is not None:
            for s in P.itertuples():
                sh,mh=f(s.height,0) or f(s.num_floors,0)*3.4,f(s.min_height,0)
                if s.is_underground==True or sh<=mh: continue
                V.append((s.g,mh,sh,s.roof_shape,f(s.roof_height,0),s)); done+=s.g.area if mh<4 else 0
        if done<=.6*r.g.area: V.insert(0,(r.g,f(r.min_height,0),min([f(x,h) for x in P.height if x==x and x and x>6] or [h]) if P is not None else h,r.roof_shape,f(r.roof_height,0),r))
        hm=max(v[2] for v in V); B_=[int(math.floor(v)) for v in shapely.union_all([v[0] for v in V]).bounds]; x0,z0=B_[0]-1,B_[1]-1; nx,nz=B_[2]-x0+3,B_[3]-z0+3
        if x0<X0 or z0<Z0 or x0+nx>X1 or z0+nz>Z1 or r.g.area<12: continue
        seed=hx(round(cx),round(cz)); lead=max(V,key=lambda v:(v[2]-v[1])*v[0].area)[5]; src=r if rgb(r.facade_color) or isinstance(r.facade_material,str) else lead
        class Q: facade_color=getattr(src,'facade_color',None); facade_material=getattr(src,'facade_material',None); class_=r.class_; subtype=r.subtype
        s_=NAMED.get(r.name) or style(seed,Q,hm,r.g.area,cz); S=np.s_[x0-X0:x0-X0+nx,z0-Z0:z0-Z0+nz]; free=own[S]<0; vs=[]; m0=np.zeros((nx,nz),bool); mt=[]
        for g,mh,sh,rs,rh,_ in V:
            m=mask(g,x0,z0,nx,nz); area=int(m.sum())
            if not area: continue
            lo=0 if mh<4 else ST(mh); shaped=rs in('pyramidal','dome','onion','round','hipped','gabled','mansard') and rh>2; hs=ST(max(mh+1,sh-rh) if shaped else sh); thin=nd.distance_transform_edt(np.pad(m,1)).max()<3.2
            vs.append(dict(g=g,lo=lo,hi=max(lo+1,hs),top=min(316,round(up(sh))),shape=rs if shaped else None,thin=bool(thin) and (sh-mh>30 or area<30 or mh>20),y0=max(1,round(up(mh)))))
            if lo==0 and not vs[-1]['thin']: m0|=m
            if not vs[-1]['thin']: mt.append((vs[-1]['hi'],lo,m))
        m0&=free
        if not vs or (m0.sum()<12 and mt): continue
        S_=max((v['hi'] for v in vs if not v['thin']),default=1); d=dict(vs=vs,b=(x0,z0,nx,nz),seed=seed,st=s_,use='office' if r.name in NAMED else use(seed,Q,hm),h=hm,S=S_,core=None,name=r.name,cl=r.class_); own[S][m0]=len(L); t=ht[S]
        for v in vs: m=mask(v['g'],x0,z0,nx,nz); t[m]=np.maximum(t[m],v['top'] if v['thin'] else SY(v['hi'])+1)
        # the side that looks at the street
        E=[]; 
        for k,(ax,dr) in enumerate(((1,-1),(1,1),(0,-1),(0,1))):
            e=m0&~np.roll(m0,-dr,ax); xs,zs=np.where(e); n_=0
            for q in range(2,9,2): X=np.clip(xs+x0-X0+(dr*q if ax==0 else 0),0,NX-1); Z=np.clip(zs+z0-Z0+(dr*q if ax==1 else 0),0,NZ-1); n_+=(R[X,Z]*(9-q)).sum()+(np.isin(G[X,Z],(13,)).sum()*8)+(G[X,Z]==3).sum()*3
            E.append(float(n_))
        d['front']=int(np.argmax(E)); d['E']=E
        # stairs and lift: seven by four blocks that every big floor has
        if S_>1 and mt:
            I=nd.binary_erosion(m0,iterations=1); allm=I.copy(); 
            for lv in sorted({q[0] for q in mt},reverse=True):   # as high up as a stairwell fits, starting at the top
                k=np.zeros_like(allm)
                for hi,lo,m in mt:
                    if lo<lv<=hi: k|=m
                k=allm&nd.binary_erosion(k,iterations=1)
                if k.sum()>=45 and (nd.binary_erosion(k,np.ones((9,5),bool)).any() or nd.binary_erosion(k,np.ones((5,9),bool)).any()): allm=k
            best=None; W_,D_=nx,nz
            for ax in((0,1) if W_>=D_ else (1,0)):
                sz_=(9,5) if ax==0 else (5,9); ok=nd.binary_erosion(allm,np.ones(sz_,bool))
                if ok.any(): q=np.argwhere(ok); c=np.argwhere(m0).mean(0); fx={0:(0,.35),1:(0,-.35),2:(.35,0),3:(-.35,0)}[d['front']]; c=c+np.array(fx)*[W_,D_]*.4; i=((q-c)**2).sum(1).argmin(); best=(ax,int(q[i][0])-(3 if ax==0 else 2),int(q[i][1])-(2 if ax==0 else 3)); break
            if not best:   # narrow houses: just the stairs
                for ax in((0,1) if W_>=D_ else (1,0)):
                    ok=nd.binary_erosion(allm,np.ones((8,2) if ax==0 else (2,8),bool))
                    if ok.any(): q=np.argwhere(ok); c=np.argwhere(m0).mean(0); i=((q-c)**2).sum(1).argmin(); best=(ax,int(q[i][0])-(3 if ax==0 else 1),int(q[i][1])-(1 if ax==0 else 3)); d['slim']=True; break
            d['core']=best
        L.append(d)
    return L,own,ht
# one house -----------------------------------------------------------------------------------------------------------
OR=((1,-1),(1,1),(0,-1),(0,1))
def F(n): return np.array([a_(f'sz:{n}[sz:f={f}]') for f in range(4)])
_f={}
def fac(n):
    if n not in _f: _f[n]=F(n)
    return _f[n]
def raise_house(A,d,idx,x0,z0,n,own,ht,G,deco):
    bx,bz,nx,nz=d['b']; ax0,az0=max(bx-1,x0),max(bz-1,z0); ax1,az1=min(bx+nx+1,x0+n),min(bz+nz+1,z0+n)
    if ax1-ax0<1 or az1-az0<1: return
    w,h_=ax1-ax0,az1-az0; ox,oz=ax0-x0,az0-z0; seed=d['seed']; st=d['st']; k=st['k']; S=d['S']; Y=64
    P=2; ox0,oz0=ax0-P,az0-P; W,Hh=w+2*P,h_+2*P   # a little wider, so that edges are the same in neighbouring tiles
    M=[(v,mask(v['g'],ox0,oz0,W,Hh)) for v in d['vs']]; cl=lambda m:m[P:-P,P:-P]; o_=own[np.ix_(np.clip(np.arange(ox0,ox0+W)-X0,0,NX-1),np.clip(np.arange(oz0,oz0+Hh)-Z0,0,NZ-1))]; H_=ht[np.ix_(np.clip(np.arange(ox0,ox0+W)-X0,0,NX-1),np.clip(np.arange(oz0,oz0+Hh)-Z0,0,NZ-1))]; mine=(o_==idx)|(o_<0); other=(o_>=0)&(o_!=idx)
    g_=G[np.ix_(np.clip(np.arange(ox0,ox0+W)-X0,0,NX-1),np.clip(np.arange(oz0,oz0+Hh)-Z0,0,NZ-1))]; wx=np.arange(ox0,ox0+W)[:,None]*np.ones((1,Hh),int); wz=np.arange(oz0,oz0+Hh)[None,:]*np.ones((W,1),int); T=A[ox:ox+w,oz:oz+h_]
    wall=a_('sz:'+('w_'+st['w'] if 'w_'+st['w'] in SZ else st['w'])); basew=a_('sz:'+('w_'+st['b'] if 'w_'+st['b'] in SZ else st['b'])); old=a_('sz:w_'+st['w']+'_2') if 'w_'+st['w']+'_2' in SZ else wall
    cuts=sorted({0,S}|{v['lo'] for v,_ in M if not v['thin']}|{v['hi'] for v,_ in M if not v['thin']}); uu=d['use']; prev=None
    fl=a_('sz:fl_'+{'apt':pick(seed,20,['oak','oak','lino','carpet']),'office':pick(seed,20,['office','carpet','office','conc']),'hotel':'carpetr','school':'lino','ward':'tile','loft':pick(seed,20,['conc','oak']),'church':'marble','store':'conc'}[uu]); inn=a_('sz:in_'+pick(seed,21,['white','cream','white','blue','green'] if uu!='ward' else ['white','tiles'])); 
    kinds={'apt':['apt1','apt2','apt3'],'office':['off1','off1','off2','off3'],'hotel':['hotel'],'school':['hall'],'ward':['ward'],'loft':['loft1','loft2','loft1'],'church':['nave'],'store':['store']}[uu]; Wd=rooms.W_[kinds[0]]
    core=d['core']; fr=d['front']; busy=d['E'][fr]>0; shops=has_shops(d)
    if uu=='church': return church(T,M,d,st,wall,P,wx,wz,deco,ax0,az0,g_)
    for ci in range(len(cuts)-1):
        s0,s1=cuts[ci],cuts[ci+1]; m=np.zeros((W,Hh),bool)
        for v,q in M:
            if not v['thin'] and v['lo']<=s0<v['hi']: m|=q
        m&=mine
        if not cl(m).any(): prev=m; continue
        nb=[np.roll(m,-dr,ax) for ax,dr in OR]; ed=[m&~q for q in nb]; edge=ed[0]|ed[1]|ed[2]|ed[3]; ins=m&~edge; corner=(ed[0]|ed[1])&(ed[2]|ed[3]); face=np.where(ed[0],0,np.where(ed[1],1,np.where(ed[2],2,3))); horiz=face<2; u=np.where(horiz,wx-bx,wz-bz)
        # rooms ------------------------------------------------------------------------------------------------
        if core: axis=core[0]; cl0=(core[1]+bx,core[2]+bz); kc=(cl0[1] if axis==0 else cl0[0])+1; lc=(cl0[0] if axis==0 else cl0[1])
        else: axis=0 if nx>=nz else 1; kc=(bz+nz//2) if axis==0 else (bx+nx//2); lc=(bx if axis==0 else bz)
        LL,KK=(wx,wz) if axis==0 else (wz,wx); half=max((bz+nz-kc if axis==0 else bx+nx-kc),(kc-bz if axis==0 else kc-bx)); Dp=max(3,half-2) if half<=16 else 9; per=2*Dp+5; r=(KK-kc)%per; row=(KK-kc)//per; l=(LL-lc+400*(Wd+1))%(Wd+1); ci_=(LL-lc+400*(Wd+1))//(Wd+1); corr=r<2; wr=(r==2)|(r==per-1)|(r==Dp+3); sideA=(r>=3)&(r<=Dp+2); sideB=(r>=Dp+4)&(r<=2*Dp+3); b=np.where(sideA,r-3,2*Dp+3-r); part=(l==0)&(sideA|sideB); small=ins.sum()<40
        nv=4 if s1>1 else 0
        def plan(var):
            """walls, doors and furniture of one floor, four high (0 is the floor itself)"""
            Q=np.zeros((W,Hh,FH),np.int32); Q[ins,0]=fl
            if small: 
                Q[ins&(hv(wx,wz,var,seed)%9==0),1]=a_('sz:boxes'); return Q
            wl=ins&(wr|part); dr=wr&(l==(Wd+1)//2)
            for y in(1,2,3): Q[wl&~(dr&(y<3)),y]=inn
            rm=ins&(sideA|sideB)&~part; X,Z=np.where(rm); t=np.array([rooms.NI[q] for q in kinds])[hv(ci_[X,Z],row[X,Z]*2+sideB[X,Z],var,seed)%len(kinds)]; way=axis*2+np.where(sideA[X,Z],0,1); aa=np.minimum(l[X,Z]-1,rooms.A-1); bb=np.minimum(b[X,Z],rooms.D-1)
            for y in range(3): q=rooms.STACK[t,way,aa,bb,y]; ok=q>=0; Q[X[ok],Z[ok],y+1]=q[ok]
            lit=hv(ci_,row*2+sideB,var+7,seed)%100<(68 if uu!='office' else 80); lp=(rm&(l==(Wd+1)//2)&((b==3)|(b==8)))|(rm&(Wd>10)&(l==3)&(b==5)); Q[lp&(Q[:,:,3]==0),3]=np.where(lit,a_('sz:clight'),a_('sz:clight_o'))[lp&(Q[:,:,3]==0)]
            c=ins&corr&(r==0)&(LL%6==0); Q[c&(Q[:,:,3]==0),3]=a_('sz:clight'); return Q
        need={s%4 for s in range(max(s0,1),s1)}; plans=[plan(i) if i in need else None for i in range(nv)]   # four plans, so that towers repeat every sixteen blocks: that keeps the file small
        for s in range(s0,s1):
            y=SY(s)+Y
            if s==0: ground(T,d,m,ins,edge,ed,corner,face,u,wx,wz,P,fl,inn,wall,basew,shops,plan(0),Q=dict(core=core,axis=axis,LL=LL,KK=KK,kc=kc,lc=lc),other=other,deco=deco,ax0=ax0,az0=az0,H_=H_,g_=g_,S=S); continue
            Q=plans[s%4]; q=cl(ins); T[q,y:y+FH]=Q[P:-P,P:-P][q]
            if core and fits(core,bx,bz,ox0,oz0,m,d.get('slim')): stairs(T,core,bx,bz,ax0,az0,y,FH,d.get('slim'),m,P,s,S)
        # outside ------------------------------------------------------------------------------------------------
        s2=max(s0,1)
        if s1>s2:
            ys=np.arange(s2,s1); ex,ez=np.where(cl(edge)); X,Z=ex+P,ez+P; f=face[X,Z]; uu_=u[X,Z]; co=corner[X,Z]; nx_=X+np.array([0,0,-1,1])[f]; nz_=Z+np.array([-1,1,0,0])[f]; hn=np.where(other[nx_,nz_],H_[nx_,nz_],0); run=m.shape[0]
            for s in ys:
                y=SY(s); party=(hn>=y+2)|co&False; V=wallcells(k,st,wall,old,basew,f,uu_,co,s,S,seed,d,party); T[ex,ez,Y+y:Y+y+FH]=V; ornaments(deco,k,st,f,uu_,co,s,S,s1,seed,party,ex+ax0,ez+az0,y,d)
        # what this piece leaves uncovered above is roof
        nxt=np.zeros((W,Hh),bool)
        for v,q in M:
            if not v['thin'] and v['lo']<=s1<v['hi']: nxt|=q
        top=m&~nxt; q=cl(top)
        if q.any():
            y=SY(s1)+Y; T[q,y]=a_('sz:roof') if seed%4 else a_('sz:roof_w'); e=cl(edge&top); T[e,y]=wall if k not in('glass','condo') else a_(f"sz:g_{st['g']}_s"); 
            if s1>1 or seed%2: T[e,y+1]=a_('sz:cap') if k!='glass' else a_(f"sz:g_{st['g']}_s")
            crown(deco,k,st,edge&top,face,corner,P,ax0,az0,SY(s1),seed,s1,other,H_)
            if s1==S: rooftop(T,d,cl(top&~edge),ax0,az0,y,seed,core,bx,bz)
        prev=m
    for v,q in M:
        q=q&(mine|(v['lo']>0)); c=cl(q)
        if not c.any(): continue
        if v['thin']:
            y0=v['y0'] if v['lo'] else 1; T[c,y0+Y:v['top']+Y+1]=a_('sz:w_iron') if k in('deco','prewar') else a_('sz:trim_d') if v['top']>200 else wall
        elif v['shape']:
            bb=[int(t_) for t_ in shapely.bounds(v['g'])]; sz_=max(bb[2]-bb[0],bb[3]-bb[1])+4; mm=mask(v['g'],bb[0]-2,bb[1]-2,sz_,sz_); dt=nd.distance_transform_edt(mm); e=dt/max(1,dt.max()); e=np.sqrt(np.clip(1-(1-e)**2,0,1)) if v['shape'] in('dome','onion','round') else e; r0=SY(v['hi']); full=np.where(mm,r0+np.round((v['top']-r0)*e),0).astype(int); mt=a_('sz:w_terra') if k!='glass' else a_(f"sz:g_{st['g']}_s"); X,Z=np.where(c)
            for i,j in zip(X,Z):
                a,b2=i+ax0-bb[0]+2,j+az0-bb[1]+2
                if 0<=a<sz_ and 0<=b2<sz_ and full[a,b2]>r0: T[i,j,r0+Y:full[a,b2]+Y+1]=mt
def fits(core,bx,bz,ox0,oz0,m,slim):
    ax,cx,cz=core; k=2 if slim else 4; a,b=cx+bx-ox0,cz+bz-oz0; r=np.s_[max(0,a-1):max(0,a+7),max(0,b):max(0,b+k)] if ax==0 else np.s_[max(0,a):max(0,a+k),max(0,b-1):max(0,b+7)]; return bool(m[r].all())
def stairs(T,core,bx,bz,ax0,az0,y,H,slim,m,P,s,S):
    """a straight flight in its own lane; you walk back along the corridor to the next one. The lift doors are on the other side."""
    ax,cx,cz=core; cx+=bx-ax0; cz+=bz-az0; n=H; first=-1 if H==GH else 0
    def put(p,q,yy,b):
        i,j=(cx+p,cz+q) if ax==0 else (cx+q,cz+p)
        if 0<=i<T.shape[0] and 0<=j<T.shape[1]: T[i,j,yy]=b
    wd=0 if ax==0 else 2; stb=a_(f"polished_andesite_stairs[upside_down_bit=0][weirdo_direction={wd}]"); wl=a_('sz:in_dark')
    for p in range(-1,7):
        for h in range(1,H): put(p,0,y+h,0)
        if not slim: [put(p,-1,y+h,wl) for h in range(1,H)]
        else: [put(p,1,y+h,0) for h in range(1,H)]
    for i in range(H): put((1+i) if H==FH else i,0,y+1+i,stb); [put(i,0,y+h,wl) for h in range(1,1+i) if s==0]
    if s: [put(p,0,y,0) for p in(1,2,3)]; put(4,0,y,stb)   # the opening that the flight below comes up through
    if slim: return
    f=(1 if ax==0 else 3); lf=a_(f'sz:lift[sz:f={0 if ax==0 else 2}]'); bt=a_(f'sz:liftb[sz:f={0 if ax==0 else 2}]')
    for p in(2,3): put(p,3,y+1,lf); put(p,3,y+2,lf); [put(p,3,y+h,wl) for h in range(3,H)]; [put(p,4,y+h,wl) for h in range(1,H)]
    put(4,3,y+1,wl); put(4,3,y+2,wl); put(4,2,y+2,bt)
    for p in(1,4): [put(p,3,y+h,wl) for h in range(1,H)]
def has_shops(d): return d['use'] not in('church','school','ward') and (d['h']>24 or rnd(d['seed'],31)<.62) and d['st']['k']!='town'
def front_plan(d):
    """how the street side is divided: width of a unit, where the first begins, its middle, which one is the lobby, how deep they are, how many"""
    nx,nz=d['b'][2:]; fx=d['front']<2; core=d['core']; FL=(nx if fx else nz)-3; un=max(8,FL//max(1,round(FL/17))); off=1; mid=un//2; lob=-99
    if core: ca=((core[1]+(3 if core[0]==0 else 2)) if fx else (core[2]+(2 if core[0]==0 else 3))); off=(ca-mid)%un; lob=(ca-off)//un
    depth=nz if fx else nx; DS=min(17,max(5,depth-4)) if depth<24 or not core else 15; return un,off,mid,lob,DS,(FL+un-off)//un
def doors(d):
    """for each spot along the front: 1 if a shop door is there, 2 if it is not in the middle of its shop. A door needs a straight piece of wall"""
    if '_d' in d: return d['_d']
    un,off,mid,lob,DS,n=front_plan(d); bx,bz,nx,nz=d['b']; fr=d['front']; q=np.zeros((nx,nz),bool)
    for v in d['vs']:
        if v['lo']==0 and not v['thin']: q|=mask(v['g'],bx,bz,nx,nz)
    k=q if fr<2 else q.T; ex=k.any(1); c=np.where(ex,k.argmax(1) if fr in(0,2) else k.shape[1]-1-k[:,::-1].argmax(1),-9); D=np.zeros(len(ex),np.int8); dep=k.sum(1); good=lambda s:s>=2 and s+3<len(c) and ex[s-1:s+3].all() and (c[s-1:s+3]==c[s]).all() and dep[s]>=5
    for i in range(-1,n+1):
        if i==lob: continue
        o=off+i*un; s0=o+(un-1)//2; L=[s for s in range(o+2,o+un-2) if good(s)]
        if L: s=min(L,key=lambda s:abs(s-s0)); D[s]=D[s+1]=1 if s==s0 else 2
    d['_d']=D; d['_c']=c; return D
def shop_list(L):
    """kind, where one stands inside the door, which way the counter is, how deep"""
    out=[]
    for d in L:
        if not has_shops(d) or max(d['E'])<=0: continue
        un,off,mid,lob,DS,n=front_plan(d); fr=d['front']; fx=fr<2; bx,bz,nx,nz=d['b']; seed=d['seed']; q=np.zeros((nx,nz),bool)
        for v in d['vs']:
            if v['lo']==0 and not v['thin']: q|=mask(v['g'],bx,bz,nx,nz)
        D=doors(d)
        for i in range(-1,n+1):
            o=off+i*un; w_=[a for a in range(max(0,o),min(len(D),o+un)) if D[a]]
            if i==lob or not w_: continue
            a=w_[0]
            ln=q[a] if fx else q[:,a]; w=np.where(ln)[0]
            if len(w)<DS+2: continue
            b0=w[0] if fr in(0,2) else w[-1]; s=1 if fr in(0,2) else -1; k=int(hv(i,seed%977,3,seed)%len(SIGNS)); x,z=(bx+a,bz+b0+s*2) if fx else (bx+b0+s*2,bz+a); x2,z2=(bx+a,bz+b0+s*(DS-1)) if fx else (bx+b0+s*(DS-1),bz+a); out.append([k,int(x),int(z),int(x2),int(z2)])
    return out
def ground(T,d,m,ins,edge,ed,corner,face,u,wx,wz,P,fl,inn,wall,basew,shops,PL,Q,other,deco,ax0,az0,H_,g_,S):
    """the floor at street level: shops along the front, a way in to the stairs, windows and doors everywhere"""
    Y=64; seed=d['seed']; bx,bz,nx,nz=d['b']; fr=d['front']; cl=lambda q:q[P:-P,P:-P]; W,Hh=m.shape; O=np.zeros((W,Hh,GH),np.int32); fx=fr<2; a=(wx-bx) if fx else (wz-bz); core=Q['core']; H=GH
    full=mask_front(d,m,wx,wz,fr); b=full   # how far behind the front each spot lies
    un,off,mid_,lob,DS,_=front_plan(d)
    l=(a-off+un*50)%un; i=(a-off+un*50)//un-50; tm=a_('sz:fl_marble'); cz=(core[2] if fx else core[1]) if core else 0; kn=(hv(i,seed%977,3,seed)%len(SIGNS)); sh=shops&(i!=lob); O[ins,0]=np.where(i==lob,tm,np.where(shops,np.array([a_('sz:fl_'+q) for q in('check','tile','marble','carpetr','tile','oak','oak','check','conc','oak','tile','tile','oak','carpetr','carpet','conc','oak','tile')])[kn],fl))[ins]
    way=(0 if fx else 1)*2+(0 if fr in(0,2) else 1); way_in=np.full(m.shape,False)
    if S==1 or shops or core: 
        rm=ins&(l>0)&(b>=1)&(b<=DS)&(sh|(i==lob)); wn=un-1; iv=np.unique(i[rm])
        for q in iv:   # every shop is laid out for its own size
            X,Z=np.where(rm&(i==q)); kd=('lobby' if d['use'] in('apt','hotel') else 'lobby2') if q==lob else SIGNS[int(hv(int(q),seed%977,3,seed)%len(SIGNS))]; V=rooms.big(kd,wn,DS,int(q)+seed)[way,np.minimum(l[X,Z]-1,wn-1),np.minimum(b[X,Z]-1,DS-1)]
            for y in range(4): k=V[:,y]; ok=k>=0; O[X[ok],Z[ok],y+1]=k[ok]
        wl=ins&((l==0)|((b==DS+1)&(i!=lob)))&(b<=DS+1)
        for y in(1,2,3,4): O[wl,y]=np.where(shops,np.array([a_('sz:in_'+q) for q in('white','cream','redw','wood','blue','tiles')])[(kn+seed)%6],inn)[wl]
        dv=doors(d)[np.clip(a,0,len(doors(d))-1)]; q=ins&(dv==2)&(b>=1)&(b<=3)&(i!=lob); O[q,1]=O[q,2]=O[q,3]=0; q=ins&np.isin(i,np.unique(i[ins&(dv==2)]))&(i!=lob)&(l>1)&(b==2)&(b<=DS); O[q,1]=O[q,2]=0
        O[ins&(b==1)&(i!=lob),4]=inn; bd=ins&(b==DS+1)&(l==mid_+3)&(i!=lob); O[bd,1]=O[bd,2]=0; back=ins&(b>DS+1); O[back,1:4]=PL[back][:,1:4]; q=back&np.isin(PL[:,:,2],(inn,)); O[q,4]=inn; O[back&(PL[:,:,3]==a_('sz:clight')),3]=0; O[back&(PL[:,:,3]==a_('sz:clight')),4]=a_('sz:clight')
        c=ins&(l%5==2)&(b%5==3); O[c&(O[:,:,4]<=0),4]=a_('sz:clight'); c=ins&(l%5==4)&(b%5==0); O[c&(O[:,:,4]<=0),4]=LB
    else:
        O[ins,1:4]=PL[ins][:,1:4]; O[ins&(PL[:,:,2]==inn),4]=inn; k=ins&(PL[:,:,3]==a_('sz:clight')); O[k,3]=0; O[k,4]=a_('sz:clight')
    q=cl(ins); T[q,Y:Y+GH]=O[P:-P,P:-P][q]
    if core:   # the lobby leads right up to the stairs
        ax_,cx,cz_=core; x0_,z0_=bx+cx,bz+cz_; r=((wx>=x0_-2)&(wx<=x0_+(7 if ax_==0 else 4))&(wz>=z0_-(2 if ax_ else 1))&(wz<=z0_+(4 if ax_==0 else 7)))&ins; k=ins&(i==lob)&(l>=mid_-1)&(l<=mid_+1)&(b<=((z0_-bz if fr==0 else bz+nz-z0_ if fr==1 else x0_-bx if fr==2 else bx+nx-x0_)+3)); q=cl(r|k); T[q,Y+1:Y+4]=0; T[cl(ins&r),Y]=tm; c=cl(k&(b%6==3)&(l==mid_)); T[c,Y+4]=a_('sz:clight'); stairs(T,core,bx,bz,ax0,az0,Y,GH,d.get('slim'),m,P,0,S)
    # the wall to the street
    ex,ez=np.where(cl(edge)); X,Z=ex+P,ez+P; f=face[X,Z]; co=corner[X,Z]; n=len(ex); V=np.full((n,GH),basew); V[:,4]=a_('sz:trim_d') if shops else basew; nxx=X+np.array([0,0,-1,1])[f]; nzz=Z+np.array([-1,1,0,0])[f]; blind=other[nxx,nzz]; street=~blind&(g_[nxx,nzz]!=0); isf=(f==fr)|(f==(fr^1))&False; al=np.where(f==fr,l[X,Z],(u[X,Z]+3)%un); ui=np.where(f==fr,i[X,Z],(u[X,Z]+3)//un+f*7); kk=np.where(f==fr,kn[X,Z],hv(ui,f,3,seed)%len(SIGNS)); lobby=(f==fr)&(ui==lob); rev=(f==0)|(f==3)
    side=(f!=fr); wins=street&~co&(al!=0); 
    if shops:
        sp=wins&~lobby&(~side|(np.array(d['E'])[f]>0)); V[sp,1]=fac('wn_shopb')[f[sp]]; V[sp,2]=V[sp,3]=fac('wn_shop')[f[sp]]; pos=np.where(rev,un-al,al)-(mid_-1); sg=np.array([[a_(f'sz:sign_{q}_{j}') for j in range(3)] for q in range(len(SIGNS))]); c=sp&~side&(pos>=0)&(pos<=2); V[c,4]=sg[kk[c],pos[c]]
        dr=sp&~side&(doors(d)[np.clip(a[X,Z],0,len(doors(d))-1)]>0); V[dr,1:3]=0; V[dr,3]=fac('wn_shop')[f[dr]]
        aw=np.array([fac('awn_'+q) for q in AWN]); q=sp&(hv(ui,f,8,seed)%3>0)&~co; deco.append((ex[q]+ax0,ez[q]+az0,3,f[q],aw[hv(ui,f,9,seed)[q]%6,f[q]],1)); q=sp&~side&(al==un-1)&(hv(ui,f,12,seed)%5<2); deco.append((ex[q]+ax0,ez[q]+az0,5,f[q],np.array([fac({0:'blade_bar',1:'blade_open',2:'blade_cafe'}[j]) for j in range(3)])[hv(ui,1,4,seed)[q]%3,(f[q]+2)%4 if False else f[q]],1))
    else:
        q=wins&(al%3==1); V[q,2]=fac('wn_sash_d_b')[f[q]]; V[q,3]=fac('wn_sash_d_a')[f[q]]
    mid=(f==fr)&(ui==lob)&(al>=mid_-1)&(al<=mid_+1) if core else (f==fr)&((u[X,Z]%14)==5)&~shops
    if core or not shops:
        q=mid&street&~co; V[q,1:4]=0; V[q,4]=a_('sz:trim'); q2=(f==fr)&(ui==lob)&((al==mid_-2)|(al==mid_+2)) if core else q&False; V[q2,1:4]=a_('sz:trim')
        if core and d['st']['k'] in('prewar','deco','office','condo','glass'):
            for o in(1,2): deco.append((ex[q]+ax0,ez[q]+az0,3,f[q],np.where((al[q]==mid_)|(o==1),fac('canopy')[f[q]],fac('canopy_p')[f[q]]),o))
        elif core: deco.append((ex[q]+ax0,ez[q]+az0,1,f[q],np.full(q.sum(),a_('sz:treepit')),1)) if False else None
        q=(f==fr)&(ui==lob)&((al==mid_-3)|(al==mid_+3))&street; deco.append((ex[q]+ax0,ez[q]+az0,1,f[q],np.full(q.sum(),a_('sz:planter')),1))
    if d['st']['k'] in('town','tenement') and not shops: q=wins&~lobby&(f==fr); deco.append((ex[q]+ax0,ez[q]+az0,1,f[q],fac('iron_fence')[f[q]],1))
    V[:,0]=basew; T[ex,ez,Y:Y+GH]=V
def mask_front(d,m,wx,wz,fr):
    """distance from the front, line by line; the whole house is looked at, so that every tile agrees"""
    c=d.get('_b')
    if c is None:
        bx,bz,nx,nz=d['b']; q=np.zeros((nx,nz),bool)
        for v in d['vs']:
            if v['lo']==0 and not v['thin']: q|=mask(v['g'],bx,bz,nx,nz)
        k=q if fr<2 else q.T; first=np.where(k.any(1),k.argmax(1),0) if fr in(0,2) else np.where(k.any(1),k.shape[1]-1-k[:,::-1].argmax(1),k.shape[1]-1); c=d['_b']=first
    bx,bz,nx,nz=d['b']; a=np.clip((wx-bx) if fr<2 else (wz-bz),0,len(c)-1); k=(wz-bz) if fr<2 else (wx-bx); return (k-c[a]) if fr in(0,2) else (c[a]-k)
def wallcells(k,st,wall,old,base,f,u,co,s,S,seed,d,party):
    """one storey of outer wall: floor line and three rows of windows, by the manners of its kind"""
    n=len(u); w=np.where(hv(u//5,s%4,f,seed)%7==0,old,wall); V=np.repeat(w[:,None],FH,1); g=st['g']; low=s<=(2 if S>9 else 0); 
    if low: V[:]=base
    on=~co&~party; o=seed%5
    def win(q,rows,a,b=None): 
        for y in rows: V[q,y]=fac(a if y==rows[-1] or b is None else b)[f[q]]
    if k in('tenement','town','prewar'):
        c='w' if st['w'] not in('white','lime') else 'd'; per=[3,4,3,4,5][o]; p=(u+seed%7)%per; q=on&((p==1)|((per==5)&(p==2))|((per==4)&(k=='prewar')&(p==2))); win(q,(2,3),f'wn_sash_{c}_a',f'wn_sash_{c}_b')
        if k=='prewar' and s%6==0: V[:,0]=a_('sz:trim')
    elif k=='loft':
        per=[5,6,5,7,5][o]; p=(u+seed%7)%per; q=on&(p>0)&(p!=per); win(q,(1,2,3),'wn_loft'); V[p==0]=base if st['b']=='iron' else wall; V[:,0]=a_('sz:trim') if st['w']!='iron' else a_('sz:w_iron')
    elif k=='office':
        per=[3,4,3,5,4][o]; p=(u+seed%7)%per; win(on&(p>0),(2,3),'wn_plate_d' if seed%2 else 'wn_plate_s')
    elif k=='deco':
        per=[3,4,3,4,3][o]; p=(u+seed%7)%per; q=on&(p>0); win(q,(1,2,3),'wn_plate_d'); V[q,0]=a_('sz:trim_d') if seed%3 else a_('sz:w_stone')
    elif k=='condo':
        q=on&((u+seed%7)%6!=0); V[:,0]=a_('sz:w_conc') if st['w']!='marble' else a_('sz:w_marble'); win(q,(1,2,3),'wn_plate_s'); 
    else:
        V[:]=a_(f'sz:g_{g}'); V[:,0]=a_(f'sz:g_{g}_s'); V[(s%2==0)&(hv(u//4,0,f,seed)%5==0)&True,1]=a_(f'sz:g_{g}_f'); V[party]=a_('sz:w_conc'); 
        if s%14==13: V[~party]=a_(f'sz:g_{g}_s')
    return V
def ornaments(deco,k,st,f,u,co,s,S,s1,seed,party,x,z,y,d):
    """things that stick out of the wall by one block"""
    free=~party; add=lambda q,yy,b: q.any() and deco.append((x[q],z[q],yy,f[q],b,1)); dk=st['w'] in('conc','stone','gray','white','marble'); led='ledge_g' if dk else 'ledge'
    if k in('tenement',) and seed%4:
        fe=free&(np.isin(f,(d['front'],)))&((u+seed%7)%16>=4)&((u+seed%7)%16<=8); p=(u+seed%7)%16; 
        if s<S: add(fe,y,np.where(p[fe]==6,fac('fe_l')[f[fe]],fac('fe')[f[fe]]))
    if k=='town' and s==1 or k=='prewar' and s in(2,) or k=='prewar' and s==S-2 or k=='loft' and s%3==1 or k=='office' and s in(2,) and S>5: add(free,y,fac(led)[f[free]])
    if k=='deco':
        per=[3,4,3,4,3][seed%5]; q=free&((u+seed%7)%per==0)&(s>1); n='pil_g' if dk else 'pil'; [add(q,y+i,fac(n)[f[q]]) for i in range(FH)]
    if k=='condo' and seed%3 and s>2: q=free&((u+seed%7)%12>=2)&((u+seed%7)%12<=5); add(q,y,fac('balc')[f[q]])
    if k in('tenement','prewar') and s>0: q=free&~co&(hv(u,s%4,f,seed)%23==0)&((u+seed%7)%[3,4,3,4,5][seed%5]==1); add(q,y+2,fac('acwin')[f[q]])
def crown(deco,k,st,e,face,corner,P,ax0,az0,y,seed,s1,other,H_):
    if k in('glass','condo'): return
    X,Z=np.where(e[P:-P,P:-P]); f=face[X+P,Z+P]; n={'tenement':['cornice','cornice_d','cornice_g'][seed%3],'town':'cornice_d','loft':'cornice','prewar':'cornice' if st['w'] not in('gray','stone') else 'cornice_g'}.get(k,'ledge_g' if st['w'] in('conc','stone','gray') else 'ledge')
    if s1>1: deco.append((X+ax0,Z+az0,y,f,fac(n)[f],1))
def rooftop(T,d,q,ax0,az0,y,seed,core,bx,bz):
    X,Z=np.where(q)
    if not len(X): return
    def box(x,z,h,w,dp,hh,b):
        xa,xb,za,zb=max(0,x-ax0),min(T.shape[0],x-ax0+w),max(0,z-az0),min(T.shape[1],z-az0+dp)
        if xa<xb and za<zb: k=q[xa:xb,za:zb]; T[xa:xb,za:zb,y+h:y+h+hh][k]=b
    if core and d['S']<74 and not d.get('slim'):   # the last flight ends in a little house on the roof
        ax,cx,cz=core; x,z=cx+bx,cz+bz; w,dp=(9,5) if ax==0 else (5,9); x-=2 if ax==0 else 1; z-=1 if ax==0 else 2; wl=a_('sz:w_gray'); box(x,z,1,w,dp,3,wl); box(x+1,z+1,1,w-2,dp-2,2,0); box(x,z,4,w,dp,1,a_('sz:roof')) if False else None
        (box(x+w-1,z+2,1,1,1,2,0) if ax==0 else box(x+2,z+dp-1,1,1,1,2,0))
        for p in(1,2,3): (box(cx+bx+p,cz+bz,0,1,1,1,0) if ax==0 else box(cx+bx,cz+bz+p,0,1,1,1,0))
        (box(cx+bx+4,cz+bz,0,1,1,1,a_('polished_andesite_stairs[upside_down_bit=0][weirdo_direction=0]')) if ax==0 else box(cx+bx,cz+bz+4,0,1,1,1,a_('polished_andesite_stairs[upside_down_bit=0][weirdo_direction=2]')))
    vs=[v for v in d['vs'] if v['hi']==d['S'] and not v['thin']]; c=max(vs,key=lambda v:v['g'].area)['g'] if vs else d['vs'][0]['g']; p=c.representative_point(); b_=[int(t) for t in shapely.bounds(c)]; cx,cz=round(p.x),round(p.y); far=lambda x,z: not core or abs(x-(core[1]+bx+2))+abs(z-(core[2]+bz+2))>12
    r=np.random.RandomState(seed%(1<<31)); spots=[(int(b_[0]+4+r.rand()*max(1,b_[2]-b_[0]-10)),int(b_[1]+4+r.rand()*max(1,b_[3]-b_[1]-10))) for _ in range(9)]; spots=[s for s in spots if far(*s)]
    if d['h']<140 and d['st']['k'] in('tenement','prewar','loft','office','deco') and spots and c.area>150:
        x,z=spots.pop(); L=[(i,j) for i in range(5) for j in range(5) if (i-2)**2+(j-2)**2<=5]   # the wooden tank every older house has
        for i,j in((0,1),(4,1),(0,3),(4,3)): box(x+i,z+j,1,1,1,4,a_('sz:pole'))
        for i,j in L: box(x+i,z+j,5,1,1,1,a_('sz:trim_d')); box(x+i,z+j,6,1,1,4,a_('sz:ply'))
        for i,j in L:
            if (i-2)**2+(j-2)**2<=2: box(x+i,z+j,10,1,1,1,a_('sz:trim_d'))
        box(x+2,z+2,11,1,1,1,a_('sz:trim_d'))
    for x,z in spots[:2+int(c.area//500)]: k=r.randint(4); box(x,z,1,2 if k<2 else 1,2 if k==0 else 1,1,a_('sz:acu') if k<2 else a_('sz:vent') if k==2 else a_('sz:dish[sz:f=1]'))
def church(T,M,d,st,wall,P,wx,wz,deco,ax0,az0,g_):
    """one tall room with pews, an altar and coloured light"""
    Y=64; m=np.zeros_like(M[0][1]); cl=lambda q:q[P:-P,P:-P]
    for v,q in M: m|=q if v['lo']==0 else False
    H=max(8,min(26,round(up(d['h'])*.6))); w=a_('sz:w_'+(st['w'] if st['w'] in WALLS else 'stone')); ed=[m&~np.roll(m,-dr,ax) for ax,dr in OR]; e=ed[0]|ed[1]|ed[2]|ed[3]; ins=m&~e; bx,bz,nx,nz=d['b']; fr=d['front']; fx=fr<2; a=(wx-bx) if fx else (wz-bz); D=nz if fx else nx; b=mask_front(d,m,wx,wz,fr); mid=(nx if fx else nz)//2; f=np.where(ed[0],0,np.where(ed[1],1,np.where(ed[2],2,3)))
    q=cl(ins); T[q,Y]=a_('sz:fl_marble'); T[cl(m),Y+H]=a_('sz:roof'); T[cl(e),Y:Y+H+2]=w; u=np.where(f<2,wx,wz); 
    for y in range(3,H-2): c=cl(e&(u%5<2)); fg=f[P:-P,P:-P][c]; T[c,Y+y]=np.array([a_('sz:g_blue'),a_('sz:g_bronze'),a_('sz:g_green')])[(y//2+u[P:-P,P:-P][c]//5)%3]
    pw=ins&(b>5)&(b<D-9)&(b%2==0)&(abs(a-mid)>1)&(abs(a-mid)<9); T[cl(pw),Y+1]=a_(f'sz:pew[sz:f={fr^1}]'); T[cl(ins&(abs(a-mid)<=1)),Y+1]=a_('sz:rug'); T[cl(ins&(b==D-6)&(abs(a-mid)<=1)),Y+1]=a_(f'sz:altar[sz:f={fr}]'); T[cl(ins&(b%7==4)&(abs(a-mid)==4)),Y+H-1]=a_('sz:chandelier')
    T[cl(e&(f==fr)&(abs(a-mid)<=1)),Y+1:Y+5]=0
    for k in range(1,min(12,nx//2)): T[cl(m&(abs(a-mid)<(nx if fx else nz)//2-k)),Y+H+k]=a_('sz:roof') if k%2 else w
    tw=m&(b<7)&(abs(a-mid)<=3); T[cl(tw),Y+H:Y+min(250,H+22)]=w; 
    for k in range(12): T[cl(tw&(abs(b-3)<=3-k//4)&(abs(a-mid)<=3-k//4)),Y+min(250,H+22)+k]=a_('sz:w_terra')
