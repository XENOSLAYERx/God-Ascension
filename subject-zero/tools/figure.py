"""The human figure: bones for elbows and knees, a shaped body, hair in locks, faces with features, clothes cut from real pieces.
Painted at two pixels to the unit, softly shaded, without blotches."""
import sys, os, math, numpy as np
import paint, pix, model
from pix import pal
from PIL import Image
class Fig(model.Model):
    """same boxes and bones as every other model, with a finer brush"""
    K=2
    def pack(s):
        if any(b['cubes'] for b in s.bones.values()): return super().pack()
        s.uniq,s.used,s.tw,s.th=[],0,16,16   # nothing to see: a tail that a frog does not have
    def paint(s,path=None):
        K=s.K; im=np.zeros((s.th*K,s.tw*K,4),'float32')
        for (sz,m),g in s.uniq:
            u,v=g[0]['uv']; w,h,d=sz
            for face,x0,y0,fw,fh in(('up',u+d,v,w,d),('down',u+d+w,v,w,d),('east',u,v+d,d,h),('north',u+d,v+d,w,h),('west',u+d+w,v+d,d,h),('south',u+2*d+w,v+d,w,h)):
                if fw and fh: im[y0*K:(y0+fh)*K,x0*K:(x0+fw)*K]=MAT[m[0]](face,fw*K,fh*K,pix.R(s.name,m,sz,face),*m[1:])
        s.img=Image.fromarray(im.clip(0,255).astype('uint8'),'RGBA')
        if path: os.makedirs(os.path.dirname(path),exist_ok=True); s.img.save(path,optimize=True)
    def render(s,*a,**k):
        o=model.K; model.K=s.K
        try: return super().render(*a,**k)
        finally: model.K=o
# paint ------------------------------------------------------------------------------------------------------------------
def tone(c,t):
    """a colour between the seven tones, in half steps"""
    t=np.clip(np.round(np.asarray(t,float)*2)/2,0,6); p=pal(c); i=np.floor(t).astype(int); f=(t-i)[...,None]; return p[i]*(1-f)+p[np.minimum(i+1,6)]*f
BASE={'up':3.9,'north':3.1,'south':2.9,'east':2.8,'west':2.8,'down':1.4}
def field(f,w,h,top=.55,low=.6,side=.4):
    """the light on a softly rounded piece of cloth"""
    y=(np.arange(h)[:,None]+.5)/h; x=abs((np.arange(w)[None]+.5)/w-.5)*2; t=np.full((h,w),BASE[f])
    if f in('up','down'): return t-side*.5*x**3
    return t+top*np.clip(1-y*3.2,0,1)-low*np.clip((y-.45)/.55,0,1)-side*x**2.4
def out(t,c,a=255): o=np.zeros((*t.shape,4)); o[...,:3]=tone(c,t); o[...,3]=a; return o
MAT={}
def mat(f): MAT[f.__name__]=f; return f
def dot(o,x,y,w,h,c,t,a=255):
    x,y,w,h=[int(round(v)) for v in(x,y,w,h)]; x0,y0=max(0,x),max(0,y); x1,y1=min(o.shape[1],x+w),min(o.shape[0],y+h)
    if x1>x0 and y1>y0: o[y0:y1,x0:x1,:3]=tone(c,t); o[y0:y1,x0:x1,3]=a
def line(o,p,q,c,t,w=1,a=255):
    n=int(max(abs(q[0]-p[0]),abs(q[1]-p[1])))+1
    for i in range(n+1): dot(o,p[0]+(q[0]-p[0])*i/n,p[1]+(q[1]-p[1])*i/n,w,1,c,t,a)
def side(f): return f not in('up','down')
@mat
def cloth(f,w,h,r,c,seam=0,fold=1):
    """plain weave. seam: stitched edges; fold: how much it creases"""
    t=field(f,w,h); 
    if side(f) and fold and h>7 and w>5:
        n=max(1,w//11)
        for k in range(n): x=int((k+.25+r.random()*.5)*w/n); y0=int(h*(.45+.3*r.random())); t[y0:h-1,x%w]-=.45; t[y0+2:h-1,(x+1)%w]+=.25
    o=out(t,c)
    if seam and side(f): o[-2]=out(np.full((1,w),2.),c)[0]; o[-1]=out(np.full((1,w),3.4),c)[0]
    return o
@mat
def skin(f,w,h,r,c): return out(field(f,w,h,.4,.7,.4),c)
@mat
def denim(f,w,h,r,c):
    y,x=np.mgrid[0:h,0:w]; t=field(f,w,h,.4,.8)+((x+y)%3==0)*.3; 
    if side(f): t+=np.clip(1-abs(x/w-.5)*3,0,1)*.7*np.exp(-((y/h-.4)*3)**2)
    o=out(t,c)
    if side(f) and w>4: o[:,0]=out(np.full((h,1),1.6),c)[:,0]; f=='north' and h>8 and [dot(o,1,y_,1,1,'#d8a04a',3.6) for y_ in range(1,6,2)]
    return o
@mat
def leather(f,w,h,r,c):
    t=field(f,w,h,1.2,1.1,.7); 
    if side(f) and w>3 and h>3: t[1:h//2,max(1,int(w*.25))]+=1.; t[1:h//3,max(1,int(w*.25))+1 if w>4 else 0]+=.6
    return out(t,c)
@mat
def knit(f,w,h,r,c,c2=None,n=6,at=0):
    y,x=np.mgrid[0:h,0:w]; t=field(f,w,h,.5,.8)+np.where(x%2,.35,-.25)*(1 if side(f) else .6)-((y+x//2)%3==0)*.25; o=out(t,c)
    if c2 and side(f):
        for k in range(h):
            if (k+at)%n<max(1,n//3): o[k]=out(t[k:k+1],c2)[0]
    return o
@mat
def fur(f,w,h,r,c):
    t=field(f,w,h,.5,.9)+r.uniform(-.7,.7,(h,w)); t+=np.roll(t,1,0)*.0; o=out(t,c); return o
@mat
def metal(f,w,h,r,c):
    y=(np.arange(h)[:,None]+.5)/h; t=np.full((h,w),BASE[f]+.2)+(np.clip(1-abs(y-.22)*7,0,1)*1.8-np.clip(y-.5,0,1)*2.2 if side(f) else 0); t[0]+=.8; t[-1]-=.7; t[:,0]+=.4; t[:,-1]-=.4; return out(t,c)
@mat
def gold(f,w,h,r,c='#e2ac3a'): return metal(f,w,h,r,c)
@mat
def glow(f,w,h,r,c): t=np.full((h,w),5.); t[1:-1,1:-1]=6 if h>2 and w>2 else 5; return out(t,c,25)
@mat
def lens(f,w,h,r,c):
    t=np.full((h,w),2.4); y,x=np.mgrid[0:h,0:w]; t[(x+y)%max(5,w)<2]=5; t[0]=4; return out(t,c)
@mat
def hair(f,w,h,r,c,part=0):
    """strands: lit crown band, dark roots at the ends"""
    x=np.arange(w); s=np.repeat(r.uniform(-.55,.55,w//2+2),2)[:w]; 
    if side(f): y=(np.arange(h)[:,None]+.5)/h; t=np.full((h,w),2.9)+s+np.exp(-((y-.24)*7)**2)*1.1-np.clip(y-.55,0,1)*2.2
    else: y=np.arange(h)[:,None]; t=np.full((h,w),BASE[f]-.3)+s+np.exp(-((y/h-.45)*5)**2)*.7
    return out(t,c)
@mat
def wood(f,w,h,r,c): y,x=np.mgrid[0:h,0:w]; return out(field(f,w,h)+np.sin(x*1.3+np.sin(y*.5)*1.2)*.5,c)
@mat
def camo(f,w,h,r,c,c2,c3):
    o=cloth(f,w,h,r,c); t=field(f,w,h)
    for q in(c2,c3):
        for _ in range(max(1,w*h//90)):
            x,y=int(r.integers(-2,w)),int(r.integers(-1,h)); 
            for i in range(3): X,Y,W,H_=x+int(r.integers(-2,3)),y+i,int(r.integers(3,7)),1; dot(o,X,Y,W,H_,q,float(np.mean(t[min(h-1,max(0,Y))])))
    return o
@mat
def plaid(f,w,h,r,c,c2,c3='#f0ead8'):
    o=cloth(f,w,h,r,c,0,0); t=field(f,w,h)
    if side(f):
        for x in range(2,w,7): o[:,x:x+2,:3]=o[:,x:x+2,:3]*.45+tone(c2,t[:,x:x+2])*.55
        for y in range(3,h,7): o[y:y+2,:,:3]=o[y:y+2,:,:3]*.45+tone(c2,t[y:y+2])*.55
        for y in range(6,h,7): o[y,:,:3]=o[y,:,:3]*.6+tone(c3,t[y:y+1])[0]*.4
    return o
@mat
def print_(f,w,h,r,c,a,b): 
    o=cloth(f,w,h,r,c,0,0)
    if side(f):
        for i,(x,y) in enumerate((x,y) for y in range(1,h-3,6) for x in range((y//6%2)*4,w-2,8)): q=(a,b)[i%2]; [dot(o,x+X,y+Y,1,1,q,3.6) for X,Y in((1,0),(0,1),(2,1),(1,2))]; dot(o,x+1,y+1,1,1,'#ffe27a',5)
    return o
@mat
def on(f,w,h,r,base,*decs):
    """a material with things drawn on its front; ('back',..) goes on the back"""
    o=MAT[base[0]](f,w,h,r,*base[1:])
    for d in decs:
        if d[0]=='back': f=='south' and DEC[d[1]](o,w,h,*d[2:])
        elif f=='north': DEC[d[0]](o,w,h,*d[1:])
    return o
@mat
def hide2(f,w,h,r,back,belly=None,spot=None,stripe=None):
    """an animal's coat: short tufts, a dark back that runs into a light belly, spots or stripes"""
    t=field(f,w,h,.6,.5,.45); 
    for _ in range(max(1,w*h//26)): x,y=int(r.integers(0,w)),int(r.integers(0,h)); L=int(r.integers(1,4)); (t.__setitem__((slice(y,y+L),x),t[y:y+L,x]+(.45 if r.random()<.5 else -.45)) if side(f) else t.__setitem__((y,slice(x,x+L)),t[y,x:x+L]+.3))
    o=out(t,back)
    if spot and f!='down':
        for _ in range(max(1,w*h//110)):
            x,y,R=r.integers(0,w),r.integers(0,max(1,int(h*.75))),1.6+r.random()*2.2; yy,xx=np.mgrid[0:h,0:w]; q=((xx-x)**2+((yy-y)*1.25)**2)<R*R; o[q,:3]=tone(spot,t)[q]
    if stripe and f!='down':
        yy,xx=np.mgrid[0:h,0:w]; q=(np.sin(xx*.78+np.sin(yy*.5)*.8)>.62)&(yy<h*.72 if side(f) else True); o[q,:3]=tone(stripe,t)[q]
    if belly and f=='down': o=out(t+1.2,belly)
    if belly and side(f):
        e=(h*.7+np.array([0,1,2,1,0,-1,0,1,1,2,0,-1])[np.arange(w)%12]*.7).astype(int); 
        for x in range(w): o[e[x]:,x,:3]=tone(belly,t[e[x]:,x]+.7)
    return o
@mat
def scale2(f,w,h,r,c,belly=None):
    y,x=np.mgrid[0:h,0:w]; X=(x+(y//3%2)*2)%4; Y=y%3; t=field(f,w,h,.6,.5,.45)+np.where(Y==0,.7,0)-np.where((X==3)|(Y==2),.55,0); o=out(t,c)
    if belly and side(f): k=int(h*.68); o[k:]=out(field(f,w,h)[k:]+.7-((y[k:]-k)%3==2)*1.1,belly)
    if belly and f=='down': o=out(np.full((h,w),3.4)-(y%3==2)*1.,belly)
    return o
@mat
def feather(f,w,h,r,c,c2):
    y,x=np.mgrid[0:h,0:w]; q=(x+(y//4%2)*3)%6; t=field(f,w,h,.6,.6)+np.where((y%4==0),.7,0)-np.where((q==0),.7,0)-np.where(y%4==3,.3,0); o=out(t,c)
    if side(f):
        for X in range(w): k=h-2-int(r.integers(0,4)); k=max(0,k); o[k:,X]=out(np.full((h-k,1),3.),c2)[:,0]
    return o
@mat
def jelly(f,w,h,r,c):
    y,x=np.mgrid[0:h,0:w]; t=np.full((h,w),3.9)+(1-y/h)*.8; e=(x<2)|(x>=w-2)|(y<2)|(y>=h-2); t[e]-=.9
    for _ in range(max(1,w*h//90)): X,Y=int(r.integers(2,max(3,w-3))),int(r.integers(2,max(3,h-3))); t[Y:Y+2,X:X+2]=5.4; t[min(h-1,Y+2),X:X+2]=3
    if side(f) and w>8 and h>8: t[2:5,2:4]=6
    return out(t,c)
@mat
def wool(f,w,h,r,c):
    y,x=np.mgrid[0:h,0:w]; return out(field(f,w,h,.6,.6)+np.sin(x*1.25+np.sin(y*.9)*1.6)*.45*np.cos(y*1.1+np.sin(x*.7)*1.4)+r.uniform(-.25,.25,(h,w)),c)
@mat
def stone(f,w,h,r,c,*a): y,x=np.mgrid[0:h,0:w]; return out(field(f,w,h)+np.sin(x*.7+y*.4)*.3+r.uniform(-.4,.4,(h,w)),c)
@mat
def bone(f,w,h,r,c): return out(field(f,w,h,.8,.9)+r.uniform(-.15,.15,(h,w)),c)
@mat
def cotton(f,w,h,r,c,hem=None): return cloth(f,w,h,r,c,0,1)
@mat
def leg(f,w,h,r,c,shoe,sole='#e9e6df',cuff=None,jean=False):
    o=cloth(f,w,h,r,c); 
    if side(f): k=min(h,6); o[h-k:]=leather(f,w,k,r,shoe); o[-2:]=out(np.full((2,w),3.4),sole)
    return o
@mat
def tnt(f,w,h,r):
    y,x=np.mgrid[0:h,0:w]; o=out(field(f,w,h)-(x%8==7)*1.2,'#d23a2c')
    if side(f): k=h//2; b=min(5,h//2-1); o[k-b:k+b]=out(np.full((2*b,w),5.),'#f0eadc'); w>=20 and [dot(o,w//2-9+i*7,k-3,4,1,'#22201e',1) or dot(o,w//2-8+i*7,k-3,2,6,'#22201e',1) if i!=1 else [dot(o,w//2-2,k-3,1,6,'#22201e',1),dot(o,w//2+2,k-3,1,6,'#22201e',1),line(o,(w//2-2,k-3),(w//2+2,k+2),'#22201e',1)] for i in range(3)]
    else: o[(x%6<2)&(y%6<2)]=[*tone('#c8b08a',4),255]
    return o
@mat
def circuit(f,w,h,r,c,g):
    o=metal(f,w,h,r,c)
    if side(f) and h>7 and w>7: y=int(h*.3); dot(o,2,y,w-4,1,g,4.6,25); dot(o,w//2,y,1,h-y-3,g,4.6,25); dot(o,1,y-1,3,3,g,6,15); dot(o,w//2-1,h-4,3,2,g,6,15); dot(o,w-4,y-1,3,3,g,5.4,20)
    return o
@mat
def glass_(f,w,h,r,c,a=0): return lens(f,w,h,r,c)
@mat
def flame(f,w,h,r,c,c2):
    y,x=np.mgrid[0:h,0:w]; return out(5.6-y/h*2.4+np.sin(x*1.6)*.4,c,30)
@mat
def screen_(f,w,h,r,c):
    o=out(np.full((h,w),1.),c); f=='north' and [dot(o,2,y,int(r.integers(2,max(3,w-3))),1,c,5,25) for y in range(1,h-1,2)]; return o
@mat
def bones_(f,w,h,r,c,*a): return bone(f,w,h,r,c)
@mat
def crystal(f,w,h,r,c,*a):
    y,x=np.mgrid[0:h,0:w]; t=np.full((h,w),4.)+((x-y*.5)%7<2)*1.2-((x+y*.4)%9>7)*.9; return out(t,c,70)
@mat
def rope(f,w,h,r,c,c2,n=8):
    """rings of two colours"""
    y=np.arange(h)[:,None]; t=field(f,w,h); o=out(t,c); q=((y%n)<n//2)[:,0] if side(f) else np.zeros(h,bool); o[q]=out(t[q],c2); return o
@mat
def bark(f,w,h,r,c): return wood(f,w,h,r,c)
@mat
def rope2(f,w,h,r,c,c2):
    x=np.arange(w)[None]; t=field(f,w,h)+np.where(x%5==0,-.9,0)+np.where(x%5==2,.5,0); return out(t,c)
@mat
def wrap(f,w,h,r,base,dec): return MAT[base[0]](f,w,h,r,*base[1:])
DEC={}
def dec(f): DEC[f.__name__]=f; return f
@dec
def shirt(o,w,h,c,btn='#f6f2e8'): m=w//2; line(o,(m,0),(m,h-1),c,1.8); [dot(o,m-1 if w%2==0 else m-1,y,1,1,btn,5) for y in range(3,h,4)]
@dec
def vee(o,w,h,c,depth=9,wide=4,t=4.4):
    """what shows where a jacket is open"""
    m=w/2
    for y in range(min(h,depth)): k=wide*(1-y/depth); k>=.5 and dot(o,m-k,y,2*k,1,c,t-(y>depth*.6)*.8)
@dec
def tie(o,w,h,c,L=10): m=w//2; dot(o,m-1,0,2,2,c,2.4); [dot(o,m-1-(y>4),y,2+(y>4)*1,1,c,3.6 if (y//2)%2 else 2.8) for y in range(2,min(h,L))]
@dec
def buttons(o,w,h,c,y0=10,n=3,step=4,x=0): [dot(o,w//2+x,y0+i*step,1,1,c,4.6) or dot(o,w//2+x,y0+1+i*step,1,1,'#17161a',1) for i in range(n)]
@dec
def pocket(o,w,h,c,x,y,pw=5,flap=1): dot(o,x,y,pw,1,c,4 if flap else 1.4); dot(o,x,y+1,pw,1,c,1.4)
@dec
def zipper(o,w,h,c='#c4c8ce'): m=w//2; [dot(o,m,y,1,1,c,4.4 if y%2 else 2) for y in range(h)]
@dec
def stripe(o,w,h,c,y,n=2): dot(o,0,y,w,n,c,3.6)
@dec
def badge(o,w,h): dot(o,w-6,5,3,4,'#e8bc3e',4.4); dot(o,w-5,6,1,1,'#e8bc3e',6); dot(o,w-6,9,1,1,'#e8bc3e',2); dot(o,w-4,9,1,1,'#e8bc3e',2); dot(o,2,6,5,1,'#e8bc3e',4)
@dec
def word(o,w,h,c,y=6,ww=10): x=(w-ww)//2; dot(o,x,y,ww,4,'#14161c',1); [dot(o,x+1+i*2,y+1,1,2,c,5.4) for i in range((ww-1)//2)]
@dec
def pic(o,w,h,kind,c,c2='#ffffff'):
    P={'heart':['.##.##.','#######','#######','.#####.','..###..','...#...'],'star':['...#...','..###..','#######','.#####.','.##.##.','#.....#'],'bolt':['...##..','..##...','.#####.','...##..','..##...','.#.....'],'skull':['.#####.','#######','#..#..#','###.###','.#####.','.#.#.#.'],'eleven':['.##..##','###.###','.##..##','.##..##','.##..##','.##..##'],'cat':['#.....#','##...##','#######','#.#.#.#','#######','.#####.'],'apple':['...##..','..#....','.##.##.','#######','#######','.#####.']}[kind]
    x0=(w-7)//2; [dot(o,x0+x,4+y,1,1,c,4.6-(y>3)*.8) for y,row in enumerate(P) for x,q in enumerate(row) if q=='#']
@dec
def straps(o,w,h,c,x=2): [dot(o,X,0,2,h,c,2.6) for X in(x,w-x-2)]
@dec
def pouches(o,w,h,c,y): [dot(o,x,y,4,5,c,2.6) or dot(o,x,y,4,1,c,4.2) or dot(o,x+1,y+2,2,1,c,1.2) for x in range(1,w-3,5)]
@dec
def chain(o,w,h,c='#f0c040'): m=w//2; [dot(o,m-5+i,i,1,1,c,4.8) or dot(o,m+4-i,i,1,1,c,4) for i in range(5)]; dot(o,m-1,5,3,3,c,5.4)
@dec
def cable(o,w,h,c): m=w//2; dot(o,m-1,2,2,h-3,c,5); dot(o,m-3,4,6,1,c,5.4); dot(o,m-3,h-6,6,1,c,4.6)
@dec
def number(o,w,h,c): [dot(o,4+i*3,3+j*2,2,1,c,4.8) for i in range((w-8)//3) for j in range(2)]
@mat
def face(f,w,h,r,sk,hc,eye,o_):
    """the head; on the front the features. o_: options (kind of brow, mouth, beard, ...)"""
    O=dict(o_); o=out(field(f,w,h,.25,.8,.5),sk)
    if f=='south' or f=='up': return out(field(f,w,h),O.get('scalp',sk))
    if f in('east','west'):
        
        if O.get('stubble'): o[h-5:,:,:3]=o[h-5:,:,:3]*.78+tone(hc,np.full((5,w),2.4))*.22
        return o
    if f!='north': return o
    S=lambda x,y,a,b,c,t: (dot(o,x,y,a,b,c,t),dot(o,w-x-a,y,a,b,c,t)); m=w//2; ey=int(h*.44); fem=O.get('fem'); shade=lambda x,y,a,b,t:S(x,y,a,b,sk,t)
    dot(o,3,h-2,w-6,2,sk,2.2); shade(0,h-4,1,4,1.9); shade(1,h-2,1,2,2)
    if fem or O.get('blush'): S(1,ey+4,2,1,'#e88a84',4); 
    # eyes
    L=O.get('eyes','open'); ex=2
    if L=='open': S(ex,ey,4,4,'#fdfcfa',5.6); S(ex,ey-1,4,1,'#2a1c1a' if fem else sk,1.4); S(ex+2,ey+(0 if fem else 1),2,3+(1 if fem else 0)-0,eye,2.7); S(ex+2,ey+1,1,1,'#ffffff',6); S(ex+2,ey+2,2,1,eye,4.4); S(ex+2,ey+2,1,1,eye,1.6); S(ex,ey+4,4,1,sk,2.5); fem and S(ex-1,ey-1,1,2,'#2a1c1a',1.4)
    if L=='tired': S(ex,ey+1,4,2,'#f2eeea',5); S(ex,ey,4,1,sk,2); S(ex+1,ey+1,2,2,eye,2.4); S(ex,ey+3,4,1,sk,1.8); S(ex,ey+4,3,1,sk,2.4)
    if L=='shut': S(ex,ey+2,4,1,sk,1)
    if L=='mad': S(ex,ey,4,3,'#fbfaf8',5.6); S(ex+2,ey+1,1,1,eye,3); S(ex,ey-1,4,1,sk,1.4); S(ex,ey+3,4,1,sk,1.6)
    if L=='glow': S(ex,ey,4,3,eye,4); [dot(o,x,ey+1,2,1,eye,6,25) for x in(ex+1,w-ex-3)]
    # brows
    b=O.get('brow','flat'); by=ey-3; hb=O.get('browc',hc)
    if b=='flat': S(ex,by,4,1,hb,2)
    if b=='thick': S(ex-1,by-1,5,2,hb,2)
    if b=='angry': S(ex,by-1,2,1,hb,1.8); S(ex+2,by,2,1,hb,1.8)
    if b=='soft': S(ex,by,1,1,hb,2.2); S(ex+1,by-1,3,1,hb,2.2)
    if b=='sad': S(ex,by,2,1,hb,2); S(ex+2,by-1,2,1,hb,2)
    # mouth
    my=h-4; q=O.get('mouth','flat'); lip='#b8544e'
    if fem: dot(o,m-2,my,4,1,O.get('lip','#c8404e'),3); dot(o,m-1,my+1,2,1,O.get('lip','#c8404e'),4); dot(o,m-1,my-1,2,1,O.get('lip','#c8404e'),2.4)
    elif q=='flat': dot(o,m-2,my,4,1,sk,1.2); dot(o,m-1,my+1,2,1,sk,3.6)
    elif q=='smile': dot(o,m-2,my,4,1,sk,1); dot(o,m-3,my-1,1,1,sk,1.4); dot(o,m+2,my-1,1,1,sk,1.4)
    elif q=='grin': dot(o,m-3,my-1,6,2,'#fbfaf6',5.6); dot(o,m-3,my-2,6,1,sk,1.2); dot(o,m-3,my+1,6,1,sk,1.4)
    elif q=='frown': dot(o,m-2,my,4,1,sk,1.2); dot(o,m-3,my+1,1,1,sk,1.6); dot(o,m+2,my+1,1,1,sk,1.6)
    elif q=='mad': dot(o,m-4,my-1,8,3,'#4a1c1c',2); [dot(o,x,my-1,1,1,'#fbfaf6',5) for x in range(m-4,m+4,2)]; [dot(o,x,my+1,1,1,'#fbfaf6',5) for x in range(m-3,m+4,2)]
    B=O.get('beard')
    if B in('full','stub'): t0=2.6 if B=='full' else None
    if B=='full': dot(o,1,my-2,w-2,2,hc,2.7); S(0,my-4,2,8,hc,2.5); dot(o,1,my+1,w-2,4,hc,2.3); dot(o,m-2,my,4,1,sk,1.4)
    if B=='tache': dot(o,m-4,my-2,8,2,hc,2.4); dot(o,m-5,my-1,1,1,hc,2.2); dot(o,m+4,my-1,1,1,hc,2.2)
    if B=='goatee': dot(o,m-3,my-2,6,1,hc,2.4); S(m-4,my-1,1,3,hc,2.4); dot(o,m-3,my+2,6,2,hc,2.3)
    if O.get('stubble'): 
        k=tone(hc,np.full((h-my+2,w),2.4)); q=o[my-2:,:,:3]; o[my-2:,:,:3]=q*.78+k*.22; dot(o,m-2,my,4,1,sk,1.2)
    if O.get('scar'): line(o,(w-4,ey-4),(w-3,ey+5),'#c8686a',4)
    if O.get('old'): S(ex-1,ey+4,1,1,sk,1.6); S(m-5,my-3,1,2,sk,1.8); dot(o,3,3,w-6,1,sk,2.3)
    if O.get('freckle'): [S(x,y,1,1,sk,1.8) for x,y in((2,ey+4),(4,ey+5))]
    if O.get('paint'): dot(o,0,0,w,h,'#f6f4f0',5) if 0 else None
    return o
# the body ------------------------------------------------------------------------------------------------------------------
class Person:
    def __init__(p,name,sk='#e6b48c',fem=False,eye='#4a6a8a',hairc='#3a2a20',build=1.,vis=(3,3,1.1),**fo):
        m=p.m=Fig('sz.'+name,128,128,vis); p.sk,p.fem,p.hc=sk,fem,hairc; p.b=build; fo.setdefault('brow','soft' if fem else 'flat'); fem and fo.update(fem=1)
        for n,q,par in(('root',(0,0,0),None),('waist',(0,13,0),'root'),('body',(0,14,0),'waist'),('head',(0,24.6,0),'body'),('hat',(0,30,0),'head'),('leftArm',(4.9,23,0),'body'),('rightArm',(-4.9,23,0),'body'),('leftFore',(5.9,17.6,.4),'leftArm'),('rightFore',(-5.9,17.6,.4),'rightArm'),('leftHand',(5.9,12.6,0),'leftFore'),('rightHand',(-5.9,12.6,0),'rightFore'),('leftLeg',(2.1,13,0),'waist'),('rightLeg',(-2.1,13,0),'waist'),('leftShin',(2.1,7,-.4),'leftLeg'),('rightShin',(-2.1,7,-.4),'rightLeg'),('coat',(0,13.4,2),'body'),('coatL',(3,13.4,-2),'body'),('coatR',(-3,13.4,-2),'body'),('bag',(0,20,3),'body')): m.bone(n,q,par)
        m.cube('head',(-3.7,24.6,-3.8),(7.4,7.6,7.4),('face',sk,hairc,eye,tuple(sorted(fo.items())))); m.cube('head',(-.75,26.6,-4.6),(1.5,1.9,1),('skin',sk)); m.pair('head','head',(3.6,26.8,-.8),(.8,2.2,1.6),('skin',sk)); m.cube('body',(-1.8,22.8,-1.6),(3.6,2.4,3.4),('skin',sk))
    def c(p,b,o,s,mt,r=None,pv=None,i=0): p.m.cube(b,o,s,mt,r,pv,i); return p
    def lr(p,b,o,s,mt,r=None,pv=None): p.m.pair('left'+b,'right'+b,o,s,mt,r,pv); return p
    def two(p,b,o,s,mt,r=None,pv=None): p.m.pair(b,b,o,s,mt,r,pv); return p
    # hair: a cap and locks of it
    def hair(p,k,c=None):
        c=c or p.hc; H=('hair',c); C=lambda o,s,r=None,pv=None: p.c('head',o,s,H,r,pv); T=lambda o,s,r=None,pv=None: p.two('head',o,s,H,r,pv)
        if k in('bald',None): return p
        if k=='sides': T((3.3,27,-1.6),(1,3.4,5)); C((-3.8,26,3),(7.6,4.4,1.2)); return p
        if k=='buzz': C((-3.9,30,-4),(7.8,2.6,7.8)); C((-3.9,26.4,2.4),(7.8,4,1.5)); T((3.2,28.4,-2.4),(.8,2,5)); return p
        if k=='afro': C((-5.4,28.6,-4.6),(10.8,6.4,10)); C((-4.6,34,-3.8),(9.2,1.8,8.4)); C((-4.8,25.4,.4),(9.6,4,5)); T((4,26.6,-2.6),(1.8,4,4)); [C((x,30+y,-5.4),(2.6,2.4,1.4)) for x,y in((-4.4,.4),(-1.4,1.2),(1.8,.2))]; return p
        # a cap with a real hairline
        C((-4,30.8,-3.6),(8,2.2,7.8)); C((-4,25.4 if k not in('short','swept','quiff','messy') else 26.2,2.6),(8,6,1.8)); T((3.2,27.6 if not p.fem else 26.4,-1.2),(1,4 if not p.fem else 5,4.2))
        if k=='short': C((-4.1,30.2,-4.5),(8.2,2.4,2)); C((-3.4,30,-4.65),(2.4,1.2,1)); C((.4,30.2,-4.65),(2.8,1,1)); C((-3,32.6,-2.6),(6,.9,5.4))
        if k=='swept': C((-4.1,30.4,-4.6),(8.2,2.8,2.4)); C((-3.9,30,-4.9),(5.2,1.9,1.4),(0,0,-9),(-3,30.6,-4.4)); C((-4.2,32.4,-4),(7,1.6,7),(0,0,7),(-4,32.4,0)); C((1.6,30.4,-4.8),(2.4,1.6,1.4))
        if k=='quiff': C((-4,30.6,-4.4),(8,2.4,2)); C((-3.6,32.2,-5),(7.2,2.6,3.6),(-16,0,0),(0,32,-3)); C((-3,34,-3.6),(6,1.4,4),(-10,0,0)); T((3.4,27,-3),(.7,3.6,2.4))
        if k=='messy': [C(o,s,r,(o[0]+s[0]/2,o[1],o[2]+s[2]/2)) for o,s,r in(((-4,30.6,-4.6),(3,2.8,2),(8,0,14)),((-1.2,31,-4.9),(3,2.4,2),(10,0,-8)),((1.8,30.4,-4.6),(2.6,3,2),(6,0,-20)),((-3.4,32.4,-2),(3,1.9,3),(-10,20,16)),((.4,32.6,-1),(3.2,2,3.4),(-14,-20,-10)),((-2,32.4,1.6),(4,1.8,2.6),(-24,0,4)))]; T((3.4,27,-2.8),(.9,3.4,1.8))
        if k in('long','wavy','pony','bun','bob','braids'):
            C((-4.1,30.9,-4.5),(8.2,2.1,2)); C((-4.1,29.7,-4.7),(3.9,2,1.1),(0,0,12),(-4,31.4,-4.4)); C((.3,30,-4.7),(3.9,1.8,1.1),(0,0,-15),(4,31.4,-4.4)); C((-3,32.7,-2.8),(6,.9,6))
        if k in('long','wavy'): C((-4.2,17.6,2.8),(8.4,9,1.8),(3,0,0),(0,26,3)); T((3.1,20,-1.6),(1.4,8,3.4)); C((-3.2,16,3.2),(6.4,2.4,1.4),(3,0,0),(0,26,3)); 
        if k=='wavy': T((3.9,21,-1),(1.2,5,2.6),(0,0,8),(4,26,0)); T((2.6,16.4,2.2),(2.2,4,2.2),(0,0,10),(3,20,3))
        if k=='bob': C((-4.4,24.4,.4),(8.8,3.6,4.2)); T((3.3,24.6,-3),(1.3,4.4,4))
        if k=='pony': C((-1.6,29.4,4),(3.2,2.6,2)); C((-1.4,20.4,5),(2.8,9.6,2),(-8,0,0),(0,30,5)); C((-1,18.4,4.2),(2,2.6,1.6),(-4,0,0)); p.c('head',(-1.7,28.9,4.6),(3.4,1.2,2.2),('cloth','#c8404e'))
        if k=='bun': C((-2.2,31.4,1.6),(4.4,3.6,4)); C((-1.6,32,.8),(3.2,2.4,5.4)); p.c('head',(-2.3,31.2,1.5),(4.6,.9,4.2),('cloth','#2a2a32'))
        if k=='braids': T((3,17.6,2),(1.7,9,1.8),(0,0,5),(3.6,26,3)); [p.two('head',(2.9+i*.2,24.6-i*2.6,1.9),(1.9,.5,2),('cloth','#e8c04a')) for i in range(3)]
        if k=='mohawk': [C((-1.1,31.6,z),(2.2,h,2.4),(a,0,0),(0,31.6,z+1)) for z,h,a in((-5,3.4,24),(-3.4,5,12),(-1.6,5.8,2),(.4,5.6,-8),(2.2,4.6,-20),(3.4,3,-38))]
        return p
    # clothes ----------------------------------------------------------------------------------------------
    def torso(p,mt,front=None,chest=None):
        """chest, waist and hips. mt: material; front: the same with things drawn on it"""
        F=front or mt; k=p.b; f=p.fem; w1,w2,w3=(4.3,3.4,4.1) if f else (4.7*k,4*k,4.05*k); d=.35*(k-1)*4
        p.c('body',(-w1,17.4,-2.5-d),(2*w1,6,5+2*d),F); p.c('body',(-w2,14.4,-2.1-d),(2*w2,3.4,4.2+2*d),F if not front else ('cont',)+F[1:] if 0 else mt); p.c('waist',(-w3,12.4,-2.2-d),(2*w3,2.4,4.4+2*d),mt)
        if f: p.c('body',(-3.5,18,-3.3),(7,3,1.6),F if front and front[2][0]=='pic' else mt,(-8,0,0),(0,20,-2.5))
        p.c('body',(-w1+.7,23,-1.9),(2*w1-1.4,.8,3.9),mt); return p
    def sleeves(p,mt,low=None,hand=None,cuff=None,short=False,puff=0):
        k=.4*(p.b-1); s=('skin',p.sk); f=p.fem; w=3.1 if not f else 2.8; X=lambda o:o
        p.lr('Arm',(4.3-k if not f else 4,17.4,-1.7-k),(w+2*k,6.2,3.5+2*k),mt if not short else s); short and p.lr('Arm',(4.1-k if not f else 3.8,20,-1.95-k),(w+.5+2*k,3.8,4+2*k),mt); puff and p.lr('Arm',(4,20.4,-2.3),(w+1,3.4,4.6),mt)
        L=low or (s if short else mt); p.lr('Fore',(4.5 if not f else 4.15,12.6,-1.5),(2.8 if not f else 2.5,5.2,3.1),L); cuff and p.lr('Fore',(4.3 if not f else 3.95,12.6,-1.7),(3.2 if not f else 2.9,1.1,3.5),cuff)
        h=hand or s; p.lr('Hand',(4.65 if not f else 4.3,10.4,-1.4),(2.5 if not f else 2.2,2.4,2.9),h); p.lr('Hand',(4.3 if not f else 4,11,-1.9),(1,1.7,1.1),h); return p
    def pants(p,mt,shin=None,shoe=('leather','#2a2220'),sole='#e8e4da',boots=0,short=0,heel=0):
        f=p.fem; k=.35*(p.b-1); x=.1; w=(3.7 if not f else 3.5)+k; s=('skin',p.sk); p.lr('Leg',(x,6.4,-2.05-k),(w,6.8,4.1+2*k),mt); low=s if short else (shin or mt); p.lr('Shin',(x+.15,1.8,-1.85-k),(w-.3,5,3.7+2*k),low)
        if not short and not boots: p.lr('Shin',(x+.02,1.6,-2-k),(w-.04,1.2,4+2*k),low)
        if boots: p.lr('Shin',(x-.05,1.6,-2.1-k),(w+.1,boots,4.2+2*k),shoe)
        p.lr('Shin',(x+.05,.6,-3.6),(w-.1,1.9,5.7),shoe); p.lr('Shin',(x+.25,.7,-4.2),(w-.5,1.2,1),shoe); p.lr('Shin',(x,0,-4),(w,.7,6.3) if not heel else (w,.7,4),('cloth',sole,0,0)); heel and p.lr('Shin',(x+.9,0,1),(1.6,1.2,1.4),shoe); return p
    def belt(p,c='#2a1c16',b='#e2ac3a'): w=3.75 if p.fem else 4.3*p.b; p.c('waist',(-w,13.2,-2.55),(2*w,1.2,5.1),('leather',c)); p.c('waist',(-.8,13.1,-2.95),(1.6,1.4,.6),('gold',b)); return p
    def collar(p,mt,h=1.6): p.two('body',(.5,23,-2.7),(2.4,h,1),mt,(0,0,-18),(.6,23,-2.4)); p.c('body',(-2.5,23,1.2),(5,h,1),mt); p.two('body',(1.8,23,-1.8),(.9,h,3.4),mt); return p
    def lapels(p,mt): p.two('body',(.9,17.7,-3.05),(1.5,5.6,.75),mt,(0,0,17),(.9,17.8,-2.8)); return p
    def tails(p,mt,L=8,front=True,flare=0):
        """the skirts of a coat, in three pieces that swing"""
        w=(3.9 if p.fem else 4.35*p.b)+flare; p.c('coat',(-w,13.6-L,.2),(2*w,L,2.7),mt); front and (p.c('coatL',(.7,13.6-L,-2.75),(w-.7,L,3.1),mt),p.c('coatR',(-w,13.6-L,-2.75),(w-.7,L,3.1),mt)); return p
    def skirt(p,mt,L=7,wide=1.): 
        for i in range(3): w=4.1+i*.55*wide; y=13-L*(i+1)/3; p.c('waist',(-w,y,-2.4-i*.4*wide),(2*w,L/3+.3,4.8+i*.8*wide),mt)
        return p
    def glasses(p,c='#1c1a1e',tint=None):
        p.two('head',(.7,27.5,-4.35),(2.5,1.9,.5),('lens',tint) if tint else ('cloth',c,0,0)); tint or p.two('head',(1.1,27.8,-4.5),(1.7,1.3,.4),('lens','#a8d0e0')); p.c('head',(-.8,28.3,-4.5),(1.6,.5,.4),('cloth',c,0,0)); p.two('head',(3.5,28.4,-3.9),(.4,.6,4),('cloth',c,0,0)); return p
    def cap(p,c,brim=None,mark=None,back=False): p.c('hat',(-4.1,30.4,-4),(8.2,2.6,8.2),('cloth',c,1)); p.c('hat',(-3.4,32.8,-3.2),(6.8,.8,6.6),('cloth',c)); p.c('hat',(-3.2,30.3,-7 if not back else 3.6),(6.4,.7,3.6),('cloth',brim or c),(6 if not back else -6,0,0),(0,30.4,-4 if not back else 4)); mark and p.c('hat',(-1.2,31,-4.4),(2.4,1.7,.6),('gold',mark)); return p
    def brimmed(p,c,band,r=7,h=3.2,mt='cloth'): p.c('hat',(-r,30.4,-r),(2*r,.8,2*r),(mt,c)); p.c('hat',(-4,31,-4),(8,h,8),(mt,c)); p.c('hat',(-3,31+h-.2,-3.2),(6,.7,6.4),(mt,c)); p.c('hat',(-4.15,31,-4.15),(8.3,1,8.3),('cloth',band)); return p
    def held(p,o,s,mt,r=None,left=True): p.c('leftHand' if left else 'rightHand',o,s,mt,r); return p
