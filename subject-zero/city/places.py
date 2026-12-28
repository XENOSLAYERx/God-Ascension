"""Places made by hand: what the story needs, on the lots where it belongs. Boxes are applied in order; each one is (x0,y0,z0,x1,y1,z1,block)."""
import numpy as np, json, pickle
from palette import *
a=ID.__getitem__
SKIP={'Grand Central Terminal'}; CLEAR=[(1318,-806,1440,-716)]
KEEP=np.array([any(k in n for k in('lamp','lantern','glow','ladder','leaves','lab_light','teal','manhole')) for n,s in B])
O=[]; P={}; GC=(-58,-40,58,50)
def box(x0,y0,z0,x1,y1,z1,b): O.append((min(x0,x1),min(y0,y1),min(z0,z1),max(x0,x1),max(y0,y1),max(z0,z1),a(b) if isinstance(b,str) else b))
def room(x0,y0,z0,x1,y1,z1,wall,floor=None,ceil=None):
    box(x0,y0,z0,x1,y1,z1,wall); box(x0+1,y0+1,z0+1,x1-1,y1-1,z1-1,'air'); box(x0+1,y0,z0+1,x1-1,y0,z1-1,floor or wall); box(x0+1,y1,z0+1,x1-1,y1,z1-1,ceil or wall)
def lights(x0,z0,x1,z1,y,step,b='sz:lab_light',w=2,d=0):
    for x in range(x0,x1+1,step):
        for z in range(z0,z1+1,step): box(x,y,z,min(x+w,x1),y,min(z+d,z1),b)
H_=['10001','10001','11111','10001','10001']
def hale():
    """the real tower on this lot, all its floors furnished; what Hale added is the sign that the whole city has to look at"""
    x0,z0,x1,z1,y=-114,16,-96,34,274; g,l='sz:g_black_s','sz:teal'; box(x0,y,z0,x1,y+18,z1,g); box(x0+1,y,z0+1,x1-1,y+17,z1-1,'air')
    for x,z in((x0,z0),(x0,z1),(x1,z0),(x1,z1)): box(x,y,z,x,y+18,z,l)
    for q in(y,y+18): box(x0,q,z0,x1,q,z0,l); box(x0,q,z1,x1,q,z1,l); box(x0,q,z0,x0,q,z1,l); box(x1,q,z0,x1,q,z1,l)
    cx,cz=-105,25; box(cx,y+19,cz,cx,316,cz,l); box(cx-1,y+19,cz-1,cx+1,y+26,cz+1,g)
    for r,row in enumerate(H_):
        for c,v in enumerate(row):
            if v=='1': h=y+15-r*3; [box(cx-5+c*2,h-2,z,cx-4+c*2,h,z,l) for z in(z0,z1)]; [box(x,h-2,cz-5+c*2,x,h,cz-4+c*2,l) for x in(x0,x1)]
    P['hale']=[-110,1,64]
def lab():
    x0,y,z0=40,-40,0; x1,z1=84,34; room(x0,y,z0,x1,y+10,z1,'sz:lab_wall','sz:lab_floor','sz:lab_wall'); lights(x0+4,z0+4,x1-4,z1-4,y+10,6,w=3)
    def tank(cx,cz,r,h,top='iron_block'):
        for x in range(cx-r-1,cx+r+2):
            for z in range(cz-r-1,cz+r+2):
                d=((x-cx)**2+(z-cz)**2)**.5
                if d<=r+.7: box(x,y,z,x,y,z,top); box(x,y+h,z,x,y+h,z,top); d>r-.35 and box(x,y+1,z,x,y+h-1,z,'glass')
        box(cx,y+h,cz,cx,y+h,cz,'sea_lantern')
    tank(51,9,2,6); tank(73,9,2,6); tank(62,8,3,8)
    for x,z,k in((51,9,'pad_a'),(73,9,'pad_b'),(62,8,'pad_c')): box(x,y,z,x,y,z,'sz:'+k); P[k]=[x,y+1,z]
    for x,w in((51,1),(73,1),(62,1)): box(x-w,y+1,11 if x!=62 else 11,x+w,y+3,11 if x!=62 else 11,'air')   # the way in
    box(51,y+7,9,51,y+9,9,'sz:w_orange'); box(73,y+7,9,73,y+9,9,'sz:w_orange'); box(51,y+9,9,73,y+9,9,'sz:w_orange'); box(62,y+8,8,62,y+9,9,'sz:w_orange')
    for x in(56,57,67,68): box(x,y+9,9,x,y+9,9,'sz:lava_tube')
    box(60,y+1,15,64,y+1,15,'sz:trim_d'); box(62,y+1,15,62,y+1,15,'sz:console'); P['console']=[62,y+1,17]
    for i,c in enumerate(('green','blue','silver','green')):   # what the last tenant left behind
        z=6+i*5; box(41,y+1,z,43,y+7,z+2,'sz:g_'+c); box(42,y+1,z+1,42,y+6,z+1,W); box(41,y+7,z,43,y+7,z+2,'iron_block'); box(41,y+1,z,43,y+1,z+2,'iron_block'); box(42,y+1,z+1,42,y+1,z+1,'sea_lantern')
    cells=[]
    for i in range(6):
        x=43+i*6; box(x,y+1,27,x,y+5,33,'sz:lab_wall'); box(x+1,y+6,27,x+5,y+6,33,'sz:lab_wall'); box(x+1,y+1,27,x+5,y+5,27,'sz:bars[sz:f=0]'); box(x+3,y+6,30,x+3,y+6,30,'sz:lab_light'); cells.append([x+3,y+1,30])
    box(79,y+1,27,79,y+5,33,'sz:lab_wall'); P['cells']=cells
    for z,b in((16,'terminal'),(20,'phone'),(24,'rack')): box(83,y+1,z,83,y+1,z,'sz:trim_d'); box(83,y+2,z,83,y+2,z,'sz:'+b)
    box(80,y+1,3,83,y+1,3,'sz:bookcase[sz:f=1]'); box(80,y+2,3,83,y+2,3,'sz:bookcase[sz:f=1]'); box(47,y+1,23,49,y+1,23,'iron_block'); box(50,y+1,23,50,y+1,23,'sz:crates')
    [box(x,y+5,z,x,y+5,z,LB) for x in range(x0+4,x1-2,7) for z in(4,13,20)]; box(62,y+1,33,62,y+1,33,'air'); box(83,y+1,30,83,y+2,30,'sz:hatch'); P['lab']=[80,y+1,30]; P['lab_hatch_in']=[83,y+1,30]
    # the way in from the sewer under 42nd Street
    box(80,-12,70,80,-8,72,'air'); P['sewer_door']=None
def market():
    x0,y,z0=-22,-26,-606; x1,z1=26,-574; room(x0,y,z0,x1,y+9,z1,'sz:sewer','sz:fl_conc','sz:sewer2'); box(x0+1,y-1,z0+10,x1-1,y-1,z0+15,'sz:path'); box(x0+1,y,z0+10,x1-1,y,z0+15,'air')
    for x in range(x0+4,x1-2,8): box(x,y+1,z0+18,x,y+8,z0+18,'iron_block'); box(x+1,y+9,z0+20,x+2,y+9,z0+20,'sea_lantern')
    box(x0+4,y,z0+10,x0+30,y+4,z0+15,'sz:w_dark'); box(x0+5,y+1,z0+11,x0+29,y+3,z0+14,'air'); box(x0+5,y+2,z0+15,x0+29,y+2,z0+15,'glass'); [box(x,y+1,z0+15,x+1,y+3,z0+15,'air') for x in(x0+9,x0+20)]; [box(x,y+4,z0+12,x,y+4,z0+12,'sea_lantern') for x in range(x0+7,x0+29,6)]
    S=[]
    for i,(c,b) in enumerate((('red','rack'),('yellow','phone'),('teal','terminal'),('green','console'))):
        x=x0+5+i*11; box(x,y+1,z1-4,x+6,y+1,z1-4,'sz:counter[sz:f=0]'); box(x,y+4,z1-6,x+6,y+4,z1-2,f'sz:awn_{c}[sz:f=0]'); box(x,y+1,z1-6,x,y+3,z1-6,'sz:pole'); box(x+6,y+1,z1-6,x+6,y+3,z1-6,'sz:pole'); box(x+3,y+4,z1-4,x+3,y+4,z1-4,'sea_lantern'); S.append([x+3,y+1,z1-2])
    P['stalls']=S; [box(x,y+6,z,x,y+6,z,LB) for x in range(x0+3,x1,7) for z in(z0+6,z0+20,z1-6)]; box(x1-1,y+1,z1-6,x1-1,y+2,z1-6,'sz:hatch'); P['market']=[x1-4,y+1,z1-6]; P['market_hatch_in']=[x1-1,y+1,z1-6]
def prison():
    x0,z0,x1,z1=1322,-800,1432,-722; box(x0,0,z0,x1,0,z1,'sz:path'); box(x0,1,z0,x1,40,z1,'air')
    for q in((x0,z0,x1,z0),(x0,z1,x1,z1),(x0,z0,x0,z1),(x1,z0,x1,z1)): box(q[0],1,q[1],q[2],9,q[3],'sz:w_stone'); box(q[0],10,q[1],q[2],10,q[3],'sz:iron_fence[sz:f=0]')
    for x,z in((x0,z0),(x1,z0),(x0,z1),(x1,z1)): xx=x if x==x0 else x-4; zz=z if z==z0 else z-4; box(xx,1,zz,xx+4,13,zz+4,'sz:w_stone'); box(xx,14,zz,xx+4,16,zz+4,'glass'); box(xx+2,16,zz+2,xx+2,16,zz+2,'sea_lantern'); box(xx-0,17,zz,xx+4,17,zz+4,'sz:roof')
    X0,Z0,X1,Z1=x0+12,z0+8,x1-12,z0+34; box(X0,1,Z0,X1,22,Z1,'sz:w_stone')
    for y in(3,8,13,18):
        for x in range(X0+3,X1-2,5): box(x,y,Z0,x+1,y+1,Z0,'sz:iron_fence[sz:f=0]'); box(x,y,Z1,x+1,y+1,Z1,'sz:iron_fence[sz:f=0]')
        for z in range(Z0+3,Z1-2,5): box(X0,y,z,X0,y+1,z+1,'sz:iron_fence[sz:f=0]'); box(X1,y,z,X1,y+1,z+1,'sz:iron_fence[sz:f=0]')
    box(X0,22,Z0,X1,22,Z1,'sz:roof'); box(X0+38,23,Z0+8,X0+48,30,Z0+18,'sz:w_stone'); box(X0+42,31,Z0+12,X0+44,36,Z0+14,'sz:w_stone')
    # four floors of cells, one above the other, with stairs at both ends
    C=[]; w='sz:w_stone'
    for f in range(4):
        y=f*5; room(X0+4,y,Z0+4,X1-4,y+5,Z1-4,w,'sz:fl_conc','sz:fl_conc')
        for i in range(10):
            x=X0+6+i*7
            for za,zb,zf,b0,fc in((Z0+5,Z0+9,Z0+10,Z0+5,1),(Z1-9,Z1-5,Z1-10,Z1-5,0)):
                box(x,y+1,za,x,y+4,zb,w); box(x+7,y+1,za,x+7,y+4,zb,w); box(x+1,y+1,zf,x+6,y+4,zf,'sz:bars[sz:f=0]'); box(x,y+1,zf,x,y+4,zf,w); box(x+7,y+1,zf,x+7,y+4,zf,w); box(x+1,y+1,b0,x+1,y+1,b0,'sz:bunk[sz:f=3]'); box(x+6,y+1,b0,x+6,y+1,b0,f'sz:toilet[sz:f={fc}]'); box(x+4,y+4,(za+zb)//2,x+4,y+4,(za+zb)//2,'sz:clight')
            f==0 and C.append([x+4,1,Z0+7])
        for x in range(X0+8,X1-6,5): box(x,y+4,Z0+13,x,y+4,Z0+13,'sz:clight')
    for f in range(4):
        y=f*5; xs=X1-14
        if f<3:
            for k in range(5): box(xs+k,y+1+k,Z0+12,xs+k,y+1+k,Z0+14,'polished_andesite_stairs[upside_down_bit=0][weirdo_direction=0]')
            box(xs+0,y+5,Z0+12,xs+3,y+5,Z0+14,'air')
    P['cell']=C[4];  mx=(X0+X1)//2; box(mx-1,1,Z1-4,mx+1,4,Z1,'air'); gx=(x0+x1)//2; box(gx-3,1,z1,gx+3,6,z1,'air'); box(gx-4,1,z1-1,gx-4,8,z1+1,'sz:w_stone'); box(gx+4,1,z1-1,gx+4,8,z1+1,'sz:w_stone'); box(gx-4,7,z1-1,gx+4,8,z1+1,'sz:w_stone'); P['gate']=[gx,1,z1+6]; P['yard']=[gx,1,z1-14]
def central():
    """Grand Central: the great hall with its green sky, the clock, the ticket windows and the stairs"""
    x0,z0,x1,z1=GC; L='sz:w_lime'; g='sz:g_green'; box(x0,1,z0,x1,30,z1,L); box(x0,0,z0,x1,0,z1,'sz:fl_marble'); box(x0+2,1,z0+2,x1-2,26,z1-2,'air'); box(x0+1,31,z0+1,x1-1,31,z1-1,'sz:cap')
    for i in range(6): box(x0+2,20+i,z0+2,x1-2,26,z0+2+max(0,5-i),'sz:awn_sky'); box(x0+2,20+i,z1-2-max(0,5-i),x1-2,26,z1-2,'sz:awn_sky')
    box(x0+2,26,z0+2,x1-2,26,z1-2,'sz:awn_sky'); r=np.random.RandomState(3)
    for _ in range(70): x,z=r.randint(x0+6,x1-6),r.randint(z0+7,z1-7); box(x,26,z,x,26,z,'sea_lantern')
    n=(x1-x0-8)//12
    for i in range(n+1):
        x=x0+6+i*12
        if x+6<x1-2:
            for z in(z0,z1): box(x,8,z,x+6,22,z+(1 if z==z0 else -1),'air'); box(x,8,z,x+6,21,z,'sz:g_silver'); box(x+1,22,z,x+5,22,z,'sz:g_silver'); [box(x,y,z,x+6,y,z,'sz:g_silver_f') for y in(12,16,20)]
        for z in(z0-1,z1+1): box(x-3,1,z,x-2,25,z,L); box(x-4,26,z,x-1,27,z,'sz:trim')
    box(x0-1,28,z0-1,x1+1,29,z1+1,'sz:trim'); box(x0+2,1,z0+2,x1-2,25,z1-2,'air') if False else None
    cx,cz=(x0+x1)//2,(z0+z1)//2; box(cx-3,1,cz-3,cx+3,1,cz+3,'sz:counter[sz:f=0]'); box(cx-2,1,cz-2,cx+2,1,cz+2,'air'); box(cx-1,1,cz-1,cx+1,3,cz+1,'sz:w_marble'); box(cx,4,cz,cx,4,cz,'sz:pole'); box(cx,5,cz,cx,5,cz,'sz:globe')
    for x in range(x0+8,x1-8,3): box(x,1,z0+4,x+2,1,z0+4,'sz:reception[sz:f=1]'); box(x+1,2,z0+4,x+1,2,z0+4,'sz:till[sz:f=0]'); box(x,1,z0+3,x,3,z0+3,'sz:w_marble')
    box(cx-18,5,z0+2,cx+18,8,z0+3,'sz:trim_d'); [box(x,6,z0+4,x,6,z0+4,'sz:mapsign[sz:f=1]') for x in range(cx-16,cx+17,2)]
    for z in range(z0+8,z1-6,9): [box(x,16,z,x,16,z,'sz:chandelier') for x in(x0+12,cx,x1-12)]; [box(x,17,z,x,25,z,'sz:pole') for x in(x0+12,cx,x1-12)]
    for x in range(x0+12,x1-12,8): box(x,1,z1-8,x+2,1,z1-8,'sz:bench[sz:f=0]'); box(x,1,z1-7,x+2,1,z1-7,'sz:bench[sz:f=1]')
    for x in(cx-24,cx-1,cx+22): box(x,1,z1-2,x+3,5,z1+1,'air'); box(x-1,6,z1+1,x+4,6,z1+1,'sz:trim'); [box(k,5,z1+2,k,5,z1+2,'sz:canopy[sz:f=1]') for k in range(x,x+4)]
    for y in range(6): box(x1-9-y,1,z0+14,x1-9-y,6-y if y<6 else 1,z0+22,'sz:w_marble')
    box(x1-8,1,z0+12,x1-2,6,z0+24,'sz:w_marble'); [box(x1-9-y,6-y,z0+14,x1-9-y,6-y,z0+22,'quartz_stairs[upside_down_bit=0][weirdo_direction=0]') for y in range(6)]; box(x1-6,7,z0+16,x1-4,7,z0+20,'sz:table_round')
    box(cx-4,31,z1-1,cx+4,36,z1+1,L); box(cx-2,32,z1+2,cx+2,35,z1+2,'sz:w_marble'); box(cx-1,33,z1+2,cx+1,34,z1+2,'sea_lantern'); [box(x,y,z,x,y,z,LB) for x in range(x0+6,x1-4,9) for z in range(z0+8,z1-5,9) for y in(4,13,22)]; P['central']=[cx,1,z1+4]
def manholes():
    z=np.load('/opt/sz/ground.npz'); S,G=z['S'],z['G']; from region import X0,Z0,NX,NZ; L=[]; used=set()
    for cx,cz in np.load('/opt/sz/cross.npy'):
        i,j=int(cx)-X0,int(cz)-Z0; best=None
        for di in range(-14,15):
            for dj in range(-14,15):
                x,y=i+di,j+dj
                if not(1<x<NX-2 and 1<y<NZ-2) or S[x,y]!=2 or G[x,y] not in(7,13,1): continue
                for f,(ax,az) in {2:(0,1),3:(0,-1),4:(1,0),5:(-1,0)}.items():
                    if S[x+ax,y+az]==3: d=abs(di)+abs(dj)+(6 if abs(di)<3 or abs(dj)<3 else 0); best=min(best,(d,x,y,f)) if best else (d,x,y,f)
        if best:
            _,x,y,f=best
            if (x//24,y//24) in used: continue
            used.add((x//24,y//24)); L.append((x+X0,y+Z0)); box(x+X0,-11,y+Z0,x+X0,-1,y+Z0,f'ladder[facing_direction={f}]'); box(x+X0,0,y+Z0,x+X0,0,y+Z0,'sz:manhole')
    return L
def doors(L):
    """hatches in the sewer wall that lead to the lab and to the market: on the ledge, next to real tunnels"""
    z=np.load('/opt/sz/ground.npz'); S=z['S']; from region import X0,Z0
    for k,(tx,tz) in {'sewer_lab':(60,76),'sewer_market':(8,-590)}.items():
        best=None
        for x in range(tx-70,tx+71):
            for y in range(tz-70,tz+71):
                if S[x-X0,y-Z0]==2:
                    for ax,az in((0,1),(0,-1),(1,0),(-1,0)):
                        if S[x+ax-X0,y+az-Z0]==3 and not any(abs(x-a_)<4 and abs(y-b_)<4 for a_,b_ in L): d=abs(x-tx)+abs(y-tz); best=min(best,(d,x,y,ax,az)) if best else (d,x,y,ax,az)
        _,x,y,ax,az=best; box(x+ax,-11,y+az,x+ax,-10,y+az,'sz:hatch'); P[k]=[x,-11,y]; P[k+'_hatch']=[x+ax,-11,y+az]
def make():
    central(); hale(); lab(); market(); prison(); L=manholes(); doors(L); P['manholes']=[[int(x),int(z)] for x,z in L]; P.pop('sewer_door',None); pickle.dump((O,P),open('/opt/sz/places.pkl','wb')); return P
_C=None
def stamp(A,x0,z0,n,built):
    global _C
    if _C is None: o=pickle.load(open('/opt/sz/places.pkl','rb'))[0]; _C=np.array(o)
    q=_C[(_C[:,0]<x0+n)&(_C[:,3]>=x0)&(_C[:,2]<z0+n)&(_C[:,5]>=z0)]
    for X0,Y0,Z0,X1,Y1,Z1,b in q: A[max(0,X0-x0):X1-x0+1,max(0,Z0-z0):Z1-z0+1,Y0+64:Y1+65]=b
