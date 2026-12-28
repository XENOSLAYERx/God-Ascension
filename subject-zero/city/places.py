"""Places made by hand: what the story needs, on the lots where it belongs. Boxes are applied in order; each one is (x0,y0,z0,x1,y1,z1,block)."""
import numpy as np, json, pickle
from palette import *
def a(n): return ID[n] if n in ID else ID[n.split('[')[0]] if n.split('[')[0] in ID else ID[n.split('[')[0]+'[sz:f=0]']   # blocks without a direction may be given one
SKIP={'Grand Central Terminal'}; CLEAR=[(1318,-806,1440,-716),(-694,-1402,-598,-1342),(-2228,764,-2116,846),(776,188,866,268)]
KEEP=np.array([any(k in n for k in('lamp','lantern','glow','ladder','leaves','lab_light','teal','manhole')) for n,s in B])
O=[]; P={}; GLOW_=65535; GC=(-58,-40,58,50)
def box(x0,y0,z0,x1,y1,z1,b): O.append((min(x0,x1),min(y0,y1),min(z0,z1),max(x0,x1),max(y0,y1),max(z0,z1),a(b) if isinstance(b,str) else b))
def glow(x0,y0,z0,x1,y1,z1): O.append((x0,y0,z0,x1,y1,z1,65535))   # even light: every fourth block of air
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
    # the floor has a pattern, and between the ways people sit, eat and wait
    for r in range(4): box(cx-8-r*8,0,cz-8-r*6,cx+8+r*8,0,cz+8+r*6,('sz:fl_check','sz:fl_marble')[r%2]) if False else None
    box(x0+4,0,z0+6,x1-4,0,z1-5,'sz:fl_check'); box(x0+7,0,z0+9,x1-7,0,z1-8,'sz:fl_marble'); box(cx-9,0,cz-9,cx+9,0,cz+9,'sz:fl_check'); box(cx-6,0,cz-6,cx+6,0,cz+6,'sz:fl_carpetr'); box(cx-2,0,cz+7,cx+2,0,z1-2,'sz:fl_carpetr')
    for z in range(z0+12,z1-10,7):
        for x in list(range(x0+10,cx-12,7))+list(range(cx+13,x1-18,7)):
            k=(x*7+z*13)%6
            if k in(0,1,2): box(x,1,z,x+3,1,z,'sz:bench[sz:f=0]'); box(x,1,z+1,x+3,1,z+1,'sz:bench[sz:f=1]'); box(x-1,1,z,x-1,1,z+1,'sz:planter'); (k==0) and box(x+4,1,z,x+4,1,z,'sz:boxes')
            elif k==3: box(x,1,z,x+4,1,z,'sz:kiosk[sz:f=1]'); box(x,2,z,x+4,2,z,'sz:shelf_d[sz:f=1]'); box(x,3,z-1,x+4,3,z+1,'sz:awn_sky'); box(x,1,z-1,x,2,z-1,'sz:pole'); box(x+4,1,z-1,x+4,2,z-1,'sz:pole')
            elif k==4: [box(x+i,1,z+j,x+i,1,z+j,'sz:table_set' if (i+j)%4==0 else 'sz:chair[sz:f=%d]'%(2 if i==3 else 3)) for i,j in((0,0),(1,0),(3,0),(4,0),(0,2),(1,2),(3,2),(4,2))]
            else: box(x,1,z,x+1,1,z,'sz:cart[sz:f=1]'); box(x,2,z,x,2,z,'sz:umbrella'); box(x+3,1,z,x+3,1,z,'sz:cakecase[sz:f=1]'); box(x+4,1,z,x+4,1,z,'sz:counter[sz:f=1]'); box(x+4,2,z,x+4,2,z,'sz:till[sz:f=1]')
    for x in range(x0+8,cx-26,9): box(x,1,z1-3,x+1,2,z1-3,'sz:machine[sz:f=0]')
    for x in range(cx+28,x1-6,9): box(x,1,z1-3,x+1,2,z1-3,'sz:machine[sz:f=0]')
    for z in range(z0+8,z1-6,8): box(x0+2,1,z,x0+2,1,z+3,'sz:bench[sz:f=3]'); box(x0+2,3,z+1,x0+2,3,z+2,'sz:mapsign[sz:f=3]'); box(x0+2,1,z+5,x0+2,1,z+5,'sz:plant')
    [box(cx+a_,3,cz+b_,cx+a_,3,cz+b_,'sz:globe') for a_ in(-3,3) for b_ in(-3,3)]; [box(cx+a_,1,cz+b_,cx+a_,2,cz+b_,'sz:pole') for a_ in(-3,3) for b_ in(-3,3)]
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
def pit():
    """the fight club next to the black market: a ring behind bars, benches all around it"""
    x0,y,z0,x1,z1=-70,-26,-606,-22,-574; room(x0,y,z0,x1,y+11,z1,'sz:sewer','sz:fl_conc','sz:sewer2'); box(x1,y+1,-592,x1,y+4,-588,'air'); cx,cz=-47,-590
    for k,(rx,rz) in enumerate(((21,14),(18,12))):
        for q in(-1,1): box(cx-rx,y+1,cz+q*rz-q,cx+rx,y+2-k,cz+q*rz,'sz:w_dark'); [box(x,y+3-k,cz+q*rz,x,y+3-k,cz+q*rz,'sz:bench[sz:f=%d]'%(1 if q<0 else 0)) for x in range(cx-rx+1,cx+rx)]
    box(cx-11,y,cz-7,cx+11,y,cz+7,'sz:path'); box(cx-1,y,cz-7,cx+1,y,cz+7,'sz:fl_carpetr')
    for x in range(cx-12,cx+13): [box(x,y+1,z,x,y+3,z,'sz:bars[sz:f=0]') for z in(cz-8,cz+8)]
    for z in range(cz-7,cz+8): [box(x,y+1,z,x,y+3,z,'sz:bars[sz:f=2]') for x in(cx-12,cx+12)]
    for x in(cx-12,cx+12):
        for z in(cz-8,cz+8): box(x,y+1,z,x,y+7,z,'iron_block'); box(x,y+8,z,x,y+8,z,'sea_lantern')
    lights(cx-9,cz-5,cx+9,cz+5,y+11,5); [box(x,y+4,z,x,y+4,z,'sz:lava_tube') for x in(cx-12,cx+12) for z in range(cz-7,cz+8,2)]; box(-25,y+1,-586,-25,y+1,-585,'sz:counter[sz:f=2]'); [box(x,y+5,z,x,y+5,z,LB) for x in range(x0+3,x1,6) for z in range(z0+3,z1,6)]
    P['ring']=[cx,y+1,cz]; P['ring_a']=[cx-8,y+1,cz]; P['ring_b']=[cx+8,y+1,cz]; P['booker']=[-23,y+1,-586]; P['ring_seat']=[cx,y+1,cz+10]
def nest():
    """where the ones that went wrong live: behind the laboratory, with candle light and whatever the sewer brought"""
    x0,y,z0,x1,z1=-6,-40,4,36,40; room(x0,y,z0,x1,y+9,z1,'sz:sewer','sz:sewer2','sz:sewer'); box(37,y+1,24,40,y+3,25,'air'); box(37,y,24,40,y,25,'sz:sewer2'); [box(q,y+1,24,q,y+3,25,'sz:bars[sz:f=2]') for q in(40,)]; box(x0+14,y,z0+1,x0+17,y,z1-1,W); box(x0+14,y-1,z0+1,x0+17,y-1,z1-1,'sz:sewer2'); [box(x0+13,y+1,z,x0+18,y+1,z,'sz:cap') for z in(z0+9,z0+10,z0+24,z0+25)]
    r=np.random.RandomState(5)
    for i in range(16): x,z=r.randint(x0+2,x1-2),r.randint(z0+2,z1-2); b=['sz:boxes','sz:barrel','sz:crates','sz:armchair[sz:f=1]','sz:rug','sz:floor_lamp','sz:bed_t' if 0 else 'sz:sofa[sz:f=0]','sz:tvset[sz:f=0]'][i%8]; (x<x0+13 or x>x0+18) and box(x,y+1,z,x,y+1,z,b)
    box(x0+3,y+1,z0+16,x0+3,y+2,z0+20,'sz:crates'); box(x0+4,y+1,z0+18,x0+4,y+1,z0+18,'sz:armchair[sz:f=3]'); box(x0+3,y+3,z0+18,x0+3,y+3,z0+18,'sea_lantern'); [box(x,y+9,z,x,y+9,z,'sz:sewer_lamp') for x in range(x0+4,x1,7) for z in range(z0+4,z1,7)]; [box(x,y+5,z,x,y+5,z,LC) for x in range(x0+4,x1,7) for z in range(z0+4,z1,7)]
    P['nest']=[32,y+1,24]; P['nest_king']=[x0+6,y+1,z0+18]; P['nest_door']=[40,y+1,24]
def zoo():
    """the zoo at the corner of the park: a gate, a path, six enclosures and a house for the rare ones"""
    x0,z0,x1,z1=-694,-1402,-598,-1342; box(x0,0,z0,x1,0,z1,'grass_block[]' if 0 else 'grass_block'); box(x0,-3,z0,x1,-1,z1,'dirt'); box(x0,1,z0,x1,24,z1,'air'); f='sz:iron_fence'
    for x in range(x0,x1+1): [box(x,1,z,x,2,z,f+'[sz:f=0]') for z in(z0,z1)]
    for z in range(z0,z1+1): [box(x,1,z,x,2,z,f+'[sz:f=2]') for x in(x0,x1)]
    cx=(x0+x1)//2; cz=(z0+z1)//2; box(cx-3,0,z0+1,cx+3,0,z1,'sz:path'); box(x0+1,0,cz-3,x1-1,0,cz+3,'sz:path'); box(cx-3,1,z1,cx+3,2,z1,'air'); [box(cx+q,1,z1,cx+q,6,z1,'sz:w_red') for q in(-4,4)]; box(cx-4,7,z1,cx+4,8,z1,'sz:w_red'); [box(cx+q,9,z1,cx+q,9,z1,'sea_lantern') for q in(-4,0,4)]
    E=[]
    for i,(ax,az) in enumerate(((x0+4,z0+4),(x0+25,z0+4),(cx+6,z0+4),(cx+27,z0+4),(x0+4,cz+6),(cx+27,cz+6))):
        bx,bz=ax+17,az+19; top=['sz:path','grass_block','sand','grass_block','grass_block','sz:path'][i]; box(ax,0,az,bx,0,bz,top); [box(x,1,z,x,3,z,'sz:bars[sz:f=0]') for x in range(ax,bx+1) for z in(az,bz)]; [box(x,1,z,x,3,z,'sz:bars[sz:f=2]') for z in range(az,bz+1) for x in(ax,bx)]
        box(ax+2,0,az+3,ax+6,0,az+7,W) if i%2==0 else None; box(ax+2,-1,az+3,ax+6,-1,az+7,'sand') if i%2==0 else None; box(bx-6,1,az+2,bx-2,2+i%2,az+6,'stone'); box(bx-5,1,az+4,bx-3,1+i%2,az+6,'air'); gz=bz if az<cz else az; box(ax+8,1,gz,ax+9,3,gz,'air'); E.append([ax+9,1,az+11]); box(ax+6,1,gz+(1 if az<cz else -1),ax+6,1,gz+(1 if az<cz else -1),'sz:poster[sz:f=0]' if 'sz:poster[sz:f=0]' in ID else 'sz:plant'); P.setdefault('zoo_doors',[]).append([ax+8,1,gz])
    hx0,hz0=cx+6,cz+6; room(hx0,0,hz0,hx0+18,7,hz0+20,'sz:w_red','sz:fl_tile','sz:cap'); box(hx0+7,1,hz0,hx0+10,4,hz0,'air'); [box(hx0+k,2,hz0,hx0+k+2,4,hz0,'sz:g_green') for k in(2,13)]; lights(hx0+3,hz0+3,hx0+15,hz0+17,7,5); [box(hx0+4+k*5,1,hz0+15,hx0+4+k*5,1,hz0+15,'sz:trim_d') for k in range(3)]; [box(hx0+3+k*5,1,hz0+14,hx0+5+k*5,3,hz0+16,'glass') if 0 else None for k in range(3)]; [box(hx0+4+k*5,2,hz0+15,hx0+4+k*5,2,hz0+15,'sz:terminal[sz:f=0]') for k in range(3)]; [box(hx0+1,1,z,hx0+1,1,z,'sz:cabinet[sz:f=3]') for z in range(hz0+4,hz0+18,2)]
    ox,oz=x0+25,cz+6; [box(ox+a_,1,oz+b_,ox+a_,1,oz+b_,'sz:table_set') for a_ in(3,8,13) for b_ in(4,10)]; [box(ox+a_+k,1,oz+b_,ox+a_+k,1,oz+b_,'sz:chair[sz:f=%d]'%(3 if k<0 else 2)) for a_ in(3,8,13) for b_ in(4,10) for k in(-1,1)]; box(ox+4,1,oz+16,ox+12,1,oz+16,'sz:kiosk[sz:f=0]'); box(ox+4,3,oz+14,ox+12,3,oz+17,'sz:awn_yellow'); [box(ox+q,1,oz+14,ox+q,2,oz+14,'sz:pole') for q in(4,12)]
    [box(x,1,z,x,4,z,'sz:pole') or box(x,5,z,x,5,z,'sz:globe') for x in range(x0+8,x1,16) for z in(cz-4,cz+4)]; [box(x,4,z,x,4,z,LB) for x in range(x0+6,x1,12) for z in range(z0+6,z1,12)]; P['zoo']=[cx,1,z1+3]; P['zoo_pens']=E; P['zoo_dna']=[[hx0+4+k*5,2,hz0+15] for k in range(3)]; P['zoo_in']=[cx,1,cz]
def depot():
    """an army depot on the rail yards: fence, watch towers, barracks, hangar, crates"""
    x0,z0,x1,z1=-2228,764,-2116,846; box(x0,0,z0,x1,0,z1,'sz:asphalt'); box(x0,1,z0,x1,40,z1,'air'); g='sz:w_olive' if 'sz:w_olive' in ID else 'sz:w_dark'
    for x in range(x0,x1+1): [box(x,1,z,x,3,z,'sz:iron_fence[sz:f=0]') for z in(z0,z1)]
    for z in range(z0,z1+1): [box(x,1,z,x,3,z,'sz:iron_fence[sz:f=2]') for x in(x0,x1)]
    cx=(x0+x1)//2; [box(x,1,z,x,3,z,'air') for x in range(cx-4,cx+5) for z in(z1,)]; [box(cx+q,1,z1,cx+q,5,z1,'sz:w_orange') for q in(-5,5)]
    for x,z in((x0+2,z0+2),(x1-6,z0+2),(x0+2,z1-6),(x1-6,z1-6)): [box(x+a_,1,z+b_,x+a_,7,z+b_,'iron_block') for a_ in(0,4) for b_ in(0,4)]; box(x,8,z,x+4,8,z+4,'sz:cap'); [box(x+a_,9,z+b_,x+a_,10,z+b_,'sz:trim_d') for a_ in(0,4) for b_ in(0,4)]; box(x,11,z,x+4,11,z+4,'sz:roof'); box(x+2,11,z+2,x+2,11,z+2,'sea_lantern')
    hx0,hz0,hx1,hz1=cx-22,z0+8,cx+22,z0+40; room(hx0,0,hz0,hx1,14,hz1,'sz:w_conc','sz:fl_conc','sz:roof'); box(cx-7,1,hz1,cx+7,9,hz1,'air'); lights(hx0+5,hz0+5,hx1-5,hz1-5,14,8,w=3); [box(x,6,z,x,6,z,LB) for x in range(hx0+4,hx1,7) for z in range(hz0+4,hz1,7)]
    r=np.random.RandomState(8)
    for x in list(range(hx0+2,hx0+12,3))+list(range(hx1-12,hx1-2,3)):
        for z in range(hz0+4,hz1-3,4): h=r.randint(1,4); box(x,1,z,x+1,h,z+1,'sz:crates')
    for i in range(3): X=cx-6+i*6; box(X,1,hz0+3,X,1,hz0+3,'sz:trim_d'); box(X,2,hz0+3,X,2,hz0+3,'sz:terminal[sz:f=1]'); P.setdefault('depot_dna',[]).append([X,2,hz0+3])
    box(cx-14,1,hz0+2,cx-10,1,hz0+2,'sz:gunwall[sz:f=1]'); box(cx-14,2,hz0+2,cx-10,2,hz0+2,'sz:gunwall[sz:f=1]')
    for i in range(4):
        x=x0+10+i*25; z=z1-24; room(x,0,z,x+17,5,z+9,'sz:w_brown' if 'sz:w_brown' in ID else 'sz:w_red','sz:fl_conc','sz:roof'); box(x+8,1,z+9,x+9,3,z+9,'air'); [box(x+k,2,z+9,x+k+1,3,z+9,'glass') for k in(3,13)]; [box(x+2+k*3,1,z+1,x+2+k*3,1,z+1,'sz:bunk[sz:f=3]') for k in range(5)]; [box(x+2+k*3,1,z+7,x+2+k*3,1,z+7,'sz:cabinet[sz:f=0]') for k in range(5) if k!=2]; box(x+8,5,z+4,x+9,5,z+4,'sz:lab_light'); box(x+8,3,z+4,x+8,3,z+4,LB)
    for i in range(6): X=x0+12+i*17; Z=z0+48; 14<abs(X-cx) and [box(X,1,Z,X+7,3+(i%2)*3,Z+2,['sz:w_blue','sz:w_orange','sz:w_red','sz:w_dark'][i%4] if ['sz:w_blue','sz:w_orange','sz:w_red','sz:w_dark'][i%4] in ID else 'sz:w_orange')]
    P['depot']=[cx,1,z1+4]; P['depot_in']=[cx,1,z0+44]
def museum():
    """the museum of nature by the river: steps, columns, a skeleton that is older than the city, and a back room"""
    x0,z0,x1,z1=784,196,858,252; box(x0-6,0,z0-6,x1+6,0,z1+14,'sz:plaza'); box(x0-6,1,z0-6,x1+6,40,z1+14,'air'); L='sz:w_lime'; box(x0-2,1,z0-2,x1+2,2,z1+8,L); [box(x0-2,1,z1+9+k,x1+2,2-k,z1+9+k,L) for k in range(2)]; [box(x0-2,2-k,z1+9+k,x1+2,2-k,z1+9+k,'quartz_stairs[upside_down_bit=0][weirdo_direction=3]') for k in range(2)]; room(x0,2,z0,x1,20,z1,L,'sz:fl_marble','sz:cap')
    for x in range(x0+2,x1,7): box(x,3,z1+5,x+1,17,z1+6,'sz:w_marble')
    box(x0-2,18,z1,x1+2,21,z1+7,L); box(x0-2,22,z0-2,x1+2,22,z1+8,'sz:trim'); cx=(x0+x1)//2; cz=(z0+z1)//2; box(cx-4,3,z1,cx+4,10,z1,'air'); [box(x,6,z1,x+3,14,z1,'sz:g_silver') for x in list(range(x0+6,cx-8,8))+list(range(cx+8,x1-6,8))]; [box(x0+5+k*8,19,z0+6,x0+8+k*8,20,z1-6,'glass') for k in range(9)]
    b=BONE # the dragon that never was
    Y=3; box(cx-16,Y,cz-2,cx+18,Y,cz+2,'sz:trim_d'); [box(x,Y+5+(1 if -6<x-cx<8 else 0),cz,x,Y+5+(1 if -6<x-cx<8 else 0),cz,b) for x in range(cx-16,cx+14)]
    for k in range(8): X=cx-6+k*2; [box(X,Y+3+(q%3>0)*1,cz+s*(1+q//2),X,Y+5-(q),cz+s*(1+q//2),b) for s in(-1,1) for q in(0,1,2)]
    [box(X,Y+1,cz+s*2,X,Y+4,cz+s*2,b) for X in(cx-5,cx+8) for s in(-1,1)]; box(cx+14,Y+7,cz-1,cx+18,Y+8,cz+1,b); box(cx+15,Y+6,cz-1,cx+18,Y+6,cz+1,b); box(cx+16,Y+8,cz-1,cx+16,Y+8,cz-1,'sea_lantern'); box(cx+16,Y+8,cz+1,cx+16,Y+8,cz+1,'sea_lantern'); [box(cx-16-k,Y+5-k//2,cz,cx-16-k,Y+5-k//2,cz,b) for k in range(8)]
    for x in range(x0+4,x1-4,6):
        for z,f in((z0+2,1),(z1-3,0)): (abs(x-cx)>7 or f) and (box(x,3,z,x+2,3,z,f'sz:glasscase[sz:f={f}]'),box(x+1,6,z0+1 if f else z1-1,x+1,6,z0+1 if f else z1-1,f'sz:art{1+(x//6)%2}[sz:f={f}]'))
    for z in range(z0+10,z1-8,7): [box(x,3,z,x,3,z+3,'sz:bench[sz:f=2]') for x in(cx-26,cx+27)]; [box(x,3,z,x,3,z+2,'sz:glasscase[sz:f=2]') for x in(cx-31,cx+32)]
    for i,x in enumerate(range(x0+26,x1-24,11)):
        for z,f in((z0+9,1),(z1-12,0)):
            if abs(x-cx)<6 and f==0: continue
            box(x,3,z,x+3,3,z+3,'sz:trim_d'); [box(x+u,4,z+v,x+u,6,z+v,'glass') for u in range(4) for v in range(4) if u in(0,3) or v in(0,3)]; box(x,7,z,x+3,7,z+3,'sz:trim_d'); box(x+1,4,z+1,x+1+i%2,4+i%2,z+1+(i//2)%2,(BONE,'sz:plant','stone','sz:globe','sz:teal','oak_log' if 0 else 'sand')[(i+f*3)%6])
    for x in(cx-22,cx+22):
        for z in(z0+17,z1-17): box(x-1,3,z-1,x+1,3,z+1,'sz:w_marble'); box(x,4,z,x,15,z,'sz:w_marble'); box(x-1,16,z-1,x+1,19,z+1,'sz:w_marble')
    box(cx-2,3-1,z0+8,cx+2,3-1,z1-1,'sz:fl_carpetr'); rz=z0+12; box(x0+1,3,rz,x0+20,12,rz,L); box(x0+20,3,z0+1,x0+20,12,rz,L); box(x0+9,3,rz,x0+10,5,rz,'air'); [box(x0+5+k*5,3,z0+5,x0+5+k*5,3,z0+5,'sz:trim_d') for k in range(3)]; [box(x0+5+k*5,4,z0+5,x0+5+k*5,4,z0+5,'sz:terminal[sz:f=1]') for k in range(3)]; P['museum_dna']=[[x0+5+k*5,4,z0+5] for k in range(3)]
    [box(x,14,z,x,14,z,'sz:chandelier') for x in range(x0+8,x1-6,12) for z in range(z0+8,z1-6,14)]; [box(x,y,z,x,y,z,LB) for x in range(x0+4,x1-3,8) for z in range(z0+4,z1-3,8) for y in(6,12)]; box(cx-4,18,z1+8,cx+4,20,z1+8,'sz:teal') if 0 else None; P['museum']=[cx,1,z1+13]; P['museum_in']=[cx,3,z1-6]
def penthouse():
    """the top of Hale Tower: his private laboratory, glass all around and the whole city below"""
    x0,y,z0,x1,z1=-128,238,12,-88,50; box(x0,y,z0,x1,y+13,z1,'sz:g_black_s'); box(x0+1,y+1,z0+1,x1-1,y+12,z1-1,'air'); box(x0+1,y,z0+1,x1-1,y,z1-1,'sz:fl_marble')
    for q in range(x0+1,x1): [box(q,y+1,z,q,y+11,z,'sz:g_black' if q%6 else 'iron_block') for z in(z0,z1)]
    for q in range(z0+1,z1): [box(x,y+1,q,x,y+11,q,'sz:g_black' if q%6 else 'iron_block') for x in(x0,x1)]
    cx,cz=(x0+x1)//2,(z0+z1)//2; box(cx-10,y,cz-10,cx+10,y,cz+10,'sz:fl_check'); box(cx-8,y,cz-8,cx+8,y,cz+8,'sz:fl_marble'); box(cx-3,y,cz-3,cx+3,y,cz+3,'sz:teal'); box(cx-2,y,cz-2,cx+2,y,cz+2,'sz:lab_floor')
    for i,x in enumerate(range(x0+4,x1-3,6)):
        if abs(x-cx)<4: continue
        c=('green','blue','silver')[i%3]; box(x,y+1,z0+2,x+2,y+8,z0+4,'glass'); box(x+1,y+2,z0+3,x+1,y+7,z0+3,W); box(x,y+1,z0+2,x+2,y+1,z0+4,'iron_block'); box(x,y+8,z0+2,x+2,y+8,z0+4,'iron_block'); box(x+1,y+1,z0+3,x+1,y+1,z0+3,'sea_lantern')
    for z in(cz-13,cz+13): [box(x,y+1,z,x,y+12,z,'sz:w_marble') for x in(cx-13,cx+13)]
    box(cx-3,y+1,z1-4,cx+3,y+1,z1-4,'sz:reception[sz:f=0]'); box(cx,y+1,z1-2,cx,y+1,z1-2,'sz:ochair[sz:f=0]'); box(cx-2,y+2,z1-4,cx-2,y+2,z1-4,'sz:till[sz:f=1]'); [box(x,y+1,z1-2,x,y+2,z1-2,'sz:bookcase[sz:f=0]') for x in list(range(x0+3,x0+9))+list(range(x1-9,x1-2))]; [box(x,y+1,cz+q,x,y+1,cz+q,'sz:sofa[sz:f=%d]'%f) for x,f in((x0+2,3),(x1-2,2)) for q in(-3,-2,-1)]; [box(x,y+1,cz+2,x,y+1,cz+2,'sz:plant') for x in(x0+2,x1-2)]
    lights(x0+6,z0+6,x1-6,z1-6,y+13,8,w=3); [box(x,y+6,z,x,y+6,z,LB) for x in range(x0+4,x1-2,8) for z in range(z0+4,z1-2,8)]; P['pent']=[cx,y+1,cz+9]; P['pent_mid']=[cx,y+1,cz]; P['pent_desk']=[cx,y+1,z1-7]; P['pent_box']=[x0+2,z0+6,x1-2,z1-6]
def make():
    central(); hale(); lab(); market(); prison(); pit(); nest(); zoo(); depot(); museum(); penthouse(); glow(-56,4,-38,56,24,48); glow(41,-37,1,83,-31,33); glow(-21,-23,-605,25,-18,-575); glow(-69,-23,-605,-23,-16,-575); glow(-5,-37,5,35,-33,39); glow(785,5,197,857,18,251); glow(-2194,4,773,-2150,12,803); glow(-127,241,13,-89,249,49); glow(-637,4,-1365,-621,6,-1347); L=manholes(); doors(L); P['manholes']=[[int(x),int(z)] for x,z in L]; P.pop('sewer_door',None); pickle.dump((O,P),open('/opt/sz/places.pkl','wb')); return P
_C=None
def stamp(A,x0,z0,n,built):
    global _C
    if _C is None: o=pickle.load(open('/opt/sz/places.pkl','rb'))[0]; _C=np.array(o)
    q=_C[(_C[:,0]<x0+n)&(_C[:,3]>=x0)&(_C[:,2]<z0+n)&(_C[:,5]>=z0)]
    for X0,Y0,Z0,X1,Y1,Z1,b in q:
        if b==65535:
            for x in range(X0+(-X0)%4,X1+1,4):
                for z in range(Z0+(-Z0)%4,Z1+1,4):
                    if 0<=x-x0<n and 0<=z-z0<n:
                        for y in range(Y0,Y1+1,4):
                            if A[x-x0,z-z0,y+64]==0: A[x-x0,z-z0,y+64]=LB
            continue
        A[max(0,X0-x0):X1-x0+1,max(0,Z0-z0):Z1-z0+1,Y0+64:Y1+65]=b
