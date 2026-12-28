"""Paints and defines every block of the city. Pictures are 32 x 32; the small models share one sheet of painted patches."""
import sys, os, json, shutil, numpy as np; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','city'))
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from palette import *
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); BP,RP=ROOT+'/packs/BP',ROOT+'/packs/RP'; N=32
R=np.random.RandomState(7); h2=lambda c:np.array([int(c[i:i+2],16) for i in(1,3,5)],float); yy,xx=np.mgrid[0:N,0:N]
def soft(a,n=N,s=3): k=R.normal(0,1,(n//s+2,n//s+2)); im=Image.fromarray(((k-k.min())/(k.max()-k.min())*255).astype(np.uint8)).resize((n,n),Image.BICUBIC); return (np.array(im,float)/255-.5)[...,None]*a*2
def base(c,a=4,b=5,n=N): return np.ones((n,n,3))*h2(c)+R.normal(0,a,(n,n,1))+soft(b,n)
def shade(t,y0,y1,x0,x1,hi=1.12,lo=.8):   # a raised panel: light from above left
    t[y0,x0:x1]*=hi; t[y0:y1,x0]*=hi; t[y1-1,x0:x1]*=lo; t[y0:y1,x1-1]*=lo; return t
def brick(c,old=0):
    t=np.zeros((N,N,3)); m=h2(c)*.55+np.array([150,143,132.])*.32; t[:]=m+R.normal(0,4,(N,N,1))
    for r in range(8):
        for k in range(-1,5):
            x0=k*8+(4 if r%2 else 0); f=1+R.normal(0,.075); f*=.8 if R.rand()<.06+old*.1 else 1; q=np.array([1,1+R.normal(0,.02),1+R.normal(0,.03)])
            for y in range(r*4,r*4+3):
                for x in range(max(0,x0),min(N,x0+7)): t[y,x]=h2(c)*f*q*(1.1 if y==r*4 else .9 if y==r*4+2 else 1)+R.normal(0,4)
    if old: t*=1-.16*np.clip(soft(1),0,1); t[:,:]*=np.linspace(1.02,.94,N)[:,None,None]
    return t
def ashlar(c,old=0):
    t=base(c,3,7)
    for y0,y1,xs in((0,16,(0,)),(16,32,(16,))):
        for x0 in xs:
            for x in(x0,): t[y0:y1,x]*=.72; t[y0:y1,(x+1)%N]*=1.08
        t[y1-1]*=.7; t[y0]*=1.1
    if old: t*=.96; t[4:9,20:28]*=.94
    return t
def iron(c,old=0): t=base(c,2,3); shade(t,2,30,3,29,1.1,.78); shade(t,5,27,6,26,.82,1.12); t[:,0]*=.75; return t
def conc(c,old=0):
    t=base(c,5,9); t[0]*=.78; t[:,0]*=.86
    for y,x in((8,8),(8,24),(24,8),(24,24)): t[y:y+2,x:x+2]*=.7
    return t
def smooth(c,old=0): t=base(c,3,8); t[31]*=.8; t[0]*=1.06; t[:,31]*=.92 if old else 1; return t
KIND=dict(lime=ashlar,stone=ashlar,conc=conc,brownst=smooth,iron=iron,marble=ashlar,terra=ashlar)
wall=lambda k,o=0:(brick if k in BRICK else KIND[k])(WALLS[k],o)
A4=lambda t,a: np.concatenate([np.clip(t,0,255),np.broadcast_to(np.asarray(a,float).reshape(N,N,1) if np.ndim(a) else np.full((N,N,1),a),(N,N,1))],-1)
def pane(fr,bars,edge,al=118,tint='#5d7f93'):
    """glass you can look through, with a frame that you cannot"""
    t=np.ones((N,N,3))*h2(tint); d=(xx+yy*1.0)%41; t+=((d<5)*46+((d>8)&(d<10))*30)[...,None]; a=np.full((N,N),float(al)); a+=((d<5)*40); f=np.zeros((N,N),bool)
    for s,w in edge.items(): f|={'l':xx<w,'r':xx>=N-w,'t':yy<w,'b':yy>=N-w}[s]
    for ax,p,w in bars: f|=((xx if ax=='x' else yy)>=p)&((xx if ax=='x' else yy)<p+w)
    c=h2(fr); t[f]=c+R.normal(0,3,(f.sum(),1)); up=f&~np.roll(f,1,0); t[up]*=1.12; dn=f&~np.roll(f,-1,0); t[dn]*=.72; a[f]=255; return A4(t,a)
def cglass(k,s):
    c=h2(GLASS[k]); m=c*.35+np.array([70,73,78])*.55
    if s=='_s': t=np.ones((N,N,3))*c*.55+R.normal(0,2,(N,N,1)); t[0:3]*=1.6; t[28:]*=.7; t[:,0:2]=m; return A4(t,255)
    t=np.ones((N,N,3))*c; d=(xx*1.4+yy)%67; t+=((d<9)*34)[...,None]; t*=np.linspace(1.12,.92,N)[:,None,None]; a=np.full((N,N),150. if k in('dark','black','bronze') else 132.); a+=(d<9)*36; f=(xx<2); t[f]=m*1.1; a[f]=255
    if s=='_f': f=(yy<2)|(yy>29); t[f]=m; a[f]=255
    return A4(t,a)
def asphalt(k=0):
    t=base('#404145',7,7)
    for _ in range(26): y,x=R.randint(N,size=2); t[y,x]=h2('#6b6b70')*R.uniform(.7,1.1)
    if k:
        x=R.randint(6,26)
        for y in range(N): x=int(np.clip(x+R.randint(-1,2),1,30)); t[y,x]=[26,26,28]; t[y,x+1]*=.8
    return t
def lane(ns,yel):
    t=asphalt(); c=h2('#e2ab22') if yel else h2('#dedfd9')
    for a,b in ([(10,13),(18,21)] if yel else [(14,18)]):
        w=R.rand(N,b-a)>.07; q=c+R.normal(0,9,(N,b-a,1)); z=t[:,a:b] if ns else t[a:b].transpose(1,0,2); z[w]=q[w]
        if not ns: t[a:b]=z.transpose(1,0,2)
    return t
F1=ImageFont.load_default_imagefont() if hasattr(ImageFont,'load_default_imagefont') else ImageFont.load_default()
FB=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
def put(d,xy,s,size,fill,w=None,anchor='mm'):
    while w and size>6 and FB(size).getlength(s)>w: size-=1
    d.text(xy,s,font=FB(size),fill=fill,anchor=anchor)
SBG=['#b3211c','#1a6b3e','#1d3470','#5e1d4c','#0f7f50','#5a3218','#24496b','#c22c20','#232328','#141418','#cf4c86','#2380b5','#b48913','#6c2aa2','#e27a16','#3c4135','#2c2c34','#2f7d32']
def sign(i):
    im=Image.new('RGB',(96,32),SBG[i]); d=ImageDraw.Draw(im); d.rectangle((0,0,95,31),outline=tuple(int(v*.5) for v in h2(SBG[i]))); d.rectangle((2,2,93,29),outline='#f1dfae'); put(d,(48,16),SIGNS[i],19,'#fff4d2',84); a=np.array(im,float); return [a[:,j*32:j*32+32] for j in range(3)]
def grad(d,w,h,a,b): [d.line((0,y,w,y),fill=tuple(int(p*(1-y/h)+q*y/h) for p,q in zip(h2(a),h2(b)))) for y in range(h)]
def ad(n):
    w,h=256,160; im=Image.new('RGB',(w,h)); d=ImageDraw.Draw(im)
    if n==0: grad(d,w,h,'#140a3c','#ff3f7c'); d.ellipse((150,18,236,104),fill='#ffd35a'); d.polygon([(120,160),(186,52),(256,160)],fill='#1c0f3c'); d.polygon([(168,82),(186,52),(204,84),(192,78),(184,88)],fill='#f7f2ff'); put(d,(70,48),'NEON',46,'#ffffff',130); put(d,(70,92),'COLA',46,'#6ff4ff',130); put(d,(74,138),'TASTE THE NIGHT',14,'#ffe1ee')
    if n==1: grad(d,w,h,'#ffd028','#f0701c'); d.pieslice((120,10,300,190),150,215,fill='#c8761d'); d.pieslice((132,18,300,182),152,213,fill='#f6c55a'); [d.ellipse((x,y,x+18,y+18),fill='#b0241b') for x,y in((150,70),(176,92),(182,60),(206,84),(160,102))]; put(d,(66,44),'BIG',52,'#b3161b',120); put(d,(66,88),'SLICE',36,'#ffffff',118); put(d,(64,136),'99 CENTS',22,'#6e0f0f')
    if n==2: grad(d,w,h,'#04120f','#0e6a5b'); d.polygon([(196,18),(240,44),(240,102),(196,128),(152,102),(152,44)],fill='#0b2e2a',outline='#2ff0cf',width=4); put(d,(196,73),'H',66,'#ffffff'); put(d,(74,52),'HALE',46,'#ffffff',132); put(d,(74,88),'BIOTECH',24,'#2ff0cf',132); put(d,(74,134),'A better you.',17,'#d5fff4')
    if n==3: grad(d,w,h,'#f6f2e8','#a9c8ff'); [d.rectangle((140+i*22,150-q,158+i*22,150),fill=c) for i,(q,c) in enumerate(((44,'#1d5fd1'),(82,'#e23b3b'),(60,'#f2a516'),(110,'#1d9a55'),(74,'#7a3bd1')))]; [d.rectangle((144+i*22,y,147+i*22,y+3),fill='#fff3c4') for i in range(5) for y in range(118,146,8)]; put(d,(66,44),'CITY',44,'#1d3f91',120); put(d,(66,84),'LIGHTS',30,'#e23b3b',120); put(d,(70,132),'the musical',17,'#333333')
    if n==4: grad(d,w,h,'#101014','#3a3a46'); d.ellipse((150,30,244,124),fill='#d8b14a'); d.ellipse((158,38,236,116),fill='#f7f3e6'); [d.line((197,77,197+36*np.sin(a),77-36*np.cos(a)),fill='#222',width=q) for a,q in((.9,6),(4.4,3))]; put(d,(72,54),'ORLOV',38,'#ffffff',130); put(d,(72,92),'since 1911',18,'#d8b14a')
    if n==5: grad(d,w,h,'#0a2a6b','#1fb0ff'); d.rounded_rectangle((172,16,228,136),8,fill='#0c0e14'); d.rectangle((178,26,222,122),fill='#ff5f8f'); d.ellipse((188,50,212,74),fill='#fff'); put(d,(82,50),'PIXO 9',38,'#ffffff',150); put(d,(82,90),'See everything.',18,'#d6efff'); put(d,(82,134),'OUT NOW',18,'#ffe14f')
    return np.array(im,float)
def png(a,p): os.makedirs(os.path.dirname(p),exist_ok=True); Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(p,optimize=True)
def patch(n):
    """one 16 x 16 patch of the sheet"""
    c,p=MD.C[n]; q=np.ones((16,16,3))*h2(c); y,x=np.mgrid[0:16,0:16]; r=lambda a:R.normal(0,a,(16,16,1)); im=Image.new('RGB',(16,16),c); d=ImageDraw.Draw(im); pic=None; rc=lambda L:tuple(L[R.randint(len(L))]) if not isinstance(L[0],str) else L[R.randint(len(L))]
    if p=='wood': q*=(1+.09*np.sin(y*1.7+np.sin(x/5.)*1.4))[...,None]; q[::8]*=.78; return q+r(4)
    if p=='cloth': q*=np.where((x+y)%2,1.04,.96)[...,None]; return q+r(3)
    if p=='leaf': q*=(1+R.uniform(-.34,.3,(16,16)))[...,None]; return q
    if p=='glass': return q+(((x+y)%13<3)*40)[...,None]
    if p=='grate': q[(x%3==0)|(y%3==0)]*=1.5; q[(x%3!=0)&(y%3!=0)]*=.6; return q
    if p=='marble': return q-(np.abs(np.sin(x/3.+y/5.+np.sin(y/2.)))<.13)[...,None]*34+r(2)
    if p=='stone': return q+r(8)
    if p=='': q*=np.linspace(1.05,.95,16)[:,None,None]; return q+r(2.4)
    if p in('books','goods','goods2','bottles','toys'):
        im.paste('#2a2522' if p!='goods' else '#d9d6ce',(0,0,16,16)); X=0; L=dict(books=['#8c2f2a','#2f4f80','#3f6a3f','#c09a4a','#5a3a6a','#d8cdb4'],goods=['#d2402f','#f0b429','#2f7fc2','#3fa055','#f3efe6','#e2762a'],goods2=['#7a4ab0','#f3efe6','#e24f7f','#2fa7a0','#f0c040','#d2402f'],bottles=['#2f6b3a','#7a3a1a','#c9a040','#9a2030','#5fa0c0','#e8e4d8'],toys=['#ff5a4a','#ffd23f','#3fa7ff','#5fd35f','#c05fe0','#ff9f3f'])[p]
        while X<16: w=R.randint(1,3) if p!='goods' else R.randint(2,5); h=R.randint(8,15); k=rc(L); d.rectangle((X,16-h,X+w-1,15),fill=k); p in('goods','goods2') and d.point((X+w//2,16-h//2),fill='#ffffff'); p=='bottles' and d.point((X,16-h),fill='#ffffff'); X+=w+(p!='books')
    elif p=='screen': grad(d,16,16,'#1c4a78','#2f86c4'); [d.line((2,q_,R.randint(6,14),q_),fill='#cfeaff') for q_ in(3,6,9,12)]
    elif p=='tv': grad(d,16,16,'#2b5fa8','#7ec4f0'); d.rectangle((0,11,16,16),fill='#3f8a45'); d.ellipse((9,2,13,6),fill='#ffe07a')
    elif p=='clothes': [d.rectangle((i*2,0,i*2+1,R.randint(10,15)),fill=rc(['#a83a3a','#2f4f7f','#d8d0c0','#3a3a44','#6a8f5a','#c79a4a'])) for i in range(8)]
    elif p=='shoes': im.paste('#e4e0d6',(0,0,16,16)); [d.rectangle((i*4,9,i*4+2,13),fill=rc(['#222','#a83a3a','#2f4f7f','#7a4a2a','#f5f5f5'])) for i in range(4)]
    elif p=='pizza': im.paste('#e0a84a',(0,0,16,16)); [d.ellipse((a,b,a+2,b+2),fill='#b3261c') for a,b in((2,2),(8,1),(12,6),(4,8),(9,10),(1,12),(13,12))]
    elif p=='bread': im.paste('#efe3c8',(0,0,16,16)); [d.ellipse((a,b,a+4,b+3),fill=k) for a,b,k in((1,1,'#c98a3f'),(7,2,'#7a4422'),(12,1,'#e2a0b0'),(2,7,'#d9a24f'),(8,8,'#c98a3f'),(2,12,'#e2a0b0'),(10,12,'#7a4422'))]
    elif p=='fruit': im.paste('#5a3a22',(0,0,16,16)); [d.ellipse((a%16,b,a%16+3,b+3),fill=['#d23a2a','#f0a020','#5faa3a','#f0d040'][(a//4+b//4)%4]) for a in range(0,16,4) for b in range(0,16,4)]
    elif p=='keys': im.paste('#24262b',(0,0,16,16)); [d.point((a,b),fill='#d6d8dc') for a in range(1,16,2) for b in range(2,15,3)]
    elif p=='paint1': grad(d,16,16,'#7db7e0','#e8d9a8'); d.polygon([(0,12),(6,5),(12,12)],fill='#4d6a7a'); d.rectangle((0,12,16,16),fill='#4f7a40')
    elif p=='paint2': im.paste('#e8e0cc',(0,0,16,16)); d.rectangle((1,1,8,9),fill='#c23a2a'); d.rectangle((10,3,15,14),fill='#23508f'); d.rectangle((2,11,8,15),fill='#e0b030')
    elif p=='news': im.paste('#e4dfd0',(0,0,16,16)); d.rectangle((1,1,14,3),fill='#222'); d.rectangle((1,5,7,10),fill='#777'); [d.line((9,b,14,b),fill='#888') for b in range(5,15,2)]; d.line((1,12,7,12),fill='#888'); d.line((1,14,7,14),fill='#888')
    elif p=='menu': im.paste('#b3231d',(0,0,16,16)); d.rectangle((1,1,14,5),fill='#ffe07a'); [d.line((2,b,12,b),fill='#fff') for b in(8,11,14)]
    elif p=='guns': im.paste('#5a4028',(0,0,16,16)); [(d.rectangle((2,b,12,b+1),fill='#1d1e22'),d.rectangle((2,b+1,4,b+3),fill='#1d1e22')) for b in(1,6,11)]
    elif p=='washer': im.paste('#cfd4d8',(0,0,16,16)); d.ellipse((1,1,14,14),fill='#6a7278'); d.ellipse((3,3,12,12),fill='#28455c'); d.arc((4,4,11,11),200,300,fill='#a9d4f0')
    elif p=='dial': im.paste('#08130f',(0,0,16,16)); d.line([(0,9),(4,9),(5,3),(7,14),(9,9),(15,9)],fill='#4fff9a')
    elif p=='plate': im.paste('#f3c321',(0,0,16,16)); [d.rectangle((2+i*4,4,3+i*4,11),fill='#1d2c55') for i in range(4)]
    elif p=='headl': im.paste('#fdf8e2',(0,0,16,16)); d.ellipse((4,4,11,11),fill='#ffffff')
    elif p=='taill': im.paste('#c21d17',(0,0,16,16)); d.rectangle((10,0,16,16),fill='#ff7a3a')
    elif p=='grill': im.paste('#1b1c1f',(0,0,16,16)); [d.line((0,b,16,b),fill='#9aa0a5') for b in range(1,16,4)]
    elif p=='buttons': im.paste('#26282d',(0,0,16,16)); [d.rectangle((a,b,a+1,b+1),fill=['#4fff7a','#ff5a4a','#ffd23f','#8fd4ff'][(a+b*2)//3%4]) for a in range(1,15,4) for b in range(2,14,5)]
    elif p=='cash': im.paste('#3f7a4a',(0,0,16,16)); d.ellipse((5,4,10,11),fill='#cfe2c4')
    elif p in('light','lightc'): im.paste('#fff3cf' if p=='light' else '#eafaff',(0,0,16,16))
    elif p=='neonr': im.paste('#ff4a3d',(0,0,16,16)); d.rectangle((3,3,12,12),fill='#ffb3a8')
    elif p=='neonb': im.paste('#2fb8ff',(0,0,16,16)); d.rectangle((3,3,12,12),fill='#c4efff')
    elif p=='flower': im.paste('#3e7a34',(0,0,16,16)); [d.rectangle((a,b,a+1,b+1),fill=rc(['#ff6f91','#ffd23f','#ffffff','#c05fe0'])) for a in range(1,16,4) for b in range(1,16,4)]
    elif p=='tiles': im.paste('#e4e8e8',(0,0,16,16)); [d.line((0,b,16,b),fill='#aab4b4') for b in(0,8)]; [d.line((b,0,b,16),fill='#aab4b4') for b in(0,8)]
    elif p=='map': im.paste('#eef0e6',(0,0,16,16)); d.line([(3,0),(3,9),(10,15)],fill='#e23b3b',width=1); d.line([(0,5),(16,5)],fill='#2f7fc2'); d.line([(12,0),(12,16)],fill='#3fa055'); d.line([(6,0),(6,7),(16,12)],fill='#f0a020')
    elif p=='vault': im.paste('#8b9298',(0,0,16,16)); d.ellipse((1,1,14,14),fill='#c4ccd2',outline='#50565c'); d.ellipse((5,5,10,10),outline='#50565c'); d.line((7,1,7,14),fill='#50565c'); d.line((1,7,14,7),fill='#50565c')
    return np.array(im,float)
PICS={n for n in MD.C if MD.C[n][1] not in('','wood','cloth','leaf','glass','grate','marble','stone')}; SHEET=256; SW=lambda n:((MD.CN.index(n)%16)*16,(MD.CN.index(n)//16)*16)
def sheet(): s=np.zeros((SHEET,SHEET,3)); [s.__setitem__((slice(SW(n)[1],SW(n)[1]+16),slice(SW(n)[0],SW(n)[0]+16)),patch(n)) for n in MD.CN]; return np.clip(s,0,255)
def textures():
    T={}
    for k in WALLS: T['w_'+k]=wall(k); T[f'w_{k}_2']=wall(k,1)
    c=base('#c9c4b8',3,4); c[0:4]*=1.07; c[28:]*=.76; T['cap']=c; T['trim']=smooth('#d8cdb2'); T['trim_d']=smooth('#3d3b3d')
    for q,fr in(('w','#e6e2d8'),('d','#33363a')): T[f'wn_sash_{q}_a']=pane(fr,[],dict(l=4,r=4,t=5,b=2)); T[f'wn_sash_{q}_b']=pane(fr,[],dict(l=4,r=4,t=3,b=4))
    T['wn_loft']=pane('#2e3a36',[('x',10,2),('x',20,2),('y',15,2)],dict(l=2,r=2,t=2,b=2)); T['wn_plate_d']=pane('#2b2d31',[],dict(l=2,r=2,t=2,b=2)); T['wn_plate_s']=pane('#a9b0b5',[],dict(l=2,r=2,t=2,b=2)); T['wn_shop']=pane('#26272a',[],dict(l=1,r=1,t=2),70,'#9fc0cc'); T['wn_shopb']=pane('#26272a',[],dict(l=1,r=1,b=9),70,'#9fc0cc')
    for g in GLASS: [T.__setitem__(f'g_{g}{s}',cglass(g,s)) for s in('','_s','_f')]
    def fl(k,c):
        t=base(c,3,4)
        if k=='oak':
            for r in range(4): t[r*8:r*8+8]*=1+R.normal(0,.07); t[r*8]*=.72; t[r*8:r*8+8,(r*13+5)%32]*=.72; t[r*8+3]*=.95
        elif k=='check':
            q=((xx//16+yy//16)%2)[...,None]; t=np.where(q,t,base('#2b2b2e',2,3)); t[15]*=.9; t[:,15]*=.9
        elif k in('tile','marble','lino'): t[::16]*=.82; t[:,::16]*=.82; k=='marble' and t.__isub__((np.abs(np.sin(xx/6.+yy/9.+np.sin(yy/4.)))<.08)[...,None]*30)
        elif k.startswith('carpet') or k=='office': t+=np.where((xx+yy)%2,5,-5)[...,None]; k=='carpetr' and t.__setitem__((xx-yy)%16<2,h2('#b98a3f'))
        elif k=='conc': t[0]*=.9
        return t
    for k,c in FLOORS.items(): T['fl_'+k]=fl(k,c)
    ce=base('#efece4',2,2); ce[::16]*=.9; ce[:,::16]*=.9; T['ceil']=ce
    for k,c in INNER.items():
        t=base(c,2,3); 
        if k=='wood': t[:,::8]*=.72; t[:,1::8]*=1.1; t*=(1+.04*np.sin(yy/2.+xx//8))[...,None]
        elif k=='tiles': t[::8]*=.86; t[:,::8]*=.86
        T['in_'+k]=t
    T['asphalt']=asphalt(); T['asphalt2']=asphalt(1); z=base('#dcdcd6',7,10); z[R.rand(N,N)<.06]=h2('#4a4b4f'); T['zebra']=z
    for a,b,q in(('lane_ns',1,0),('lane_ew',0,0),('yel_ns',1,1),('yel_ew',0,1)): T[a]=lane(b,q)
    k=base('#c2beb4',4,5); k[:3]*=1.06; k[29:]*=.8; k[:,:2]*=.85; T['kerb']=k; w=base('#a9a59b',4,6); w[0]*=.72; w[:,0]*=.72; w[1]*=1.05; T['walk']=w; w=base('#a39f96',4,8); w[0]*=.72; w[:,0]*=.72
    for _ in range(5): y,x=R.randint(3,28,2); w[y:y+2,x:x+2]*=.62
    T['walk2']=w; p=base('#b48f77',4,5); p[::8]*=.78; [p.__setitem__((slice(r*8,r*8+8),(8 if r%2 else 0)+c_*16),p[r*8:r*8+8,(8 if r%2 else 0)+c_*16]*.78) for r in range(4) for c_ in range(2)]; T['plaza']=p
    p=base('#8f8d88',4,5); 
    for y in range(N):
        for x in range(N): 
            if (y%8==0) or ((x+(y//8%2)*4)%8==0): p[y,x]*=.74
    T['path']=p; T['court']=base('#3f7f5a',4,3); T['roof']=base('#57534f',9,8); T['roof'][::16]*=.85; T['roof_w']=base('#bdbebb',5,6); T['roof_w'][:,::16]*=.86
    r=np.hypot(xx-15.5,yy-15.5); m=asphalt(); m[r<15]=h2('#26231f'); m[(r<13)&(((xx//3)+(yy//3))%2==0)]=h2('#5c554d'); m[(r<15)&(r>13)]=h2('#77706a'); T['manhole']=m
    T['sewer']=brick('#6b4a3e',1); q=brick('#5d463c',1); mm=soft(1)[...,0]>.18; q[mm]=q[mm]*.6+h2('#3f5a2c')*.4; T['sewer2']=q; q=brick('#6b4a3e'); q[8:24,8:24]=[255,208,124]; q[8:24,(8,9,22,23)]=[44,40,38]; q[(8,9,22,23),8:24]=[44,40,38]; T['sewer_lamp']=q
    s=base('#e9e7df',2,2)
    for y in range(N):
        for x in range(N):
            if y%8==0 or (x+(y//8%2)*8)%16==0: s[y,x]*=.8
    T['subtile']=s; e=base('#8c8a86',4,4); e[:12]=h2('#e7b71d'); [e.__setitem__((slice(b,b+3),slice(a,a+3)),h2('#c99a10')) for a in range(2,32,6) for b in(2,7)]; T['subedge']=e; k=base('#4a4440',9,8); k[4:9]=h2('#5a3f2c'); k[20:25]=h2('#5a3f2c'); k[:,7:10]=k[:,22:25]=h2('#a5abb0'); T['track']=k
    lw=base('#dfe6e8',2,2); lw[28:]=[118,134,140]; lw[:,0]=[170,184,188]; lw[24:26]=[60,190,170]; lw[2,4:6]=lw[2,26:28]=[150,160,164]; T['lab_wall']=lw; lf=base('#59646a',4,4); lf[0]*=.65; lf[:,0]*=.65; lf[1]*=1.15; T['lab_floor']=lf; ll=base('#effcff',1,1); ll[:2]=ll[30:]=[130,150,156]; T['lab_light']=ll; T['ceil_g']=base('#3b3d42',4,3); sk=base('#2f6e63',3,6); sk[7,9]=sk[20,24]=h2('#e8d9a0'); T['awn_sky']=sk
    pl=base('#b8935c',4,8); pl*=(1+.06*np.sin(yy/1.6+np.sin(xx/7.)*2))[...,None]; pl[:,0]*=.7; T['ply']=pl; ga=base('#858c91',3,3); ga[::4]*=.7; ga[1::4]*=1.1; T['garage']=ga; ha=base('#4b4f45',4,5); shade(ha,2,30,2,30); ha[14:18]=h2('#d6aa1e'); [ha.__setitem__((slice(14,18),slice(a,a+4)),h2('#1c1c1c')) for a in range(2,30,8)]; ha[20:24,22:26]=h2('#c4ccd2'); T['hatch']=ha; T['lava_tube']=base('#39e37a',3,20)
    T['teal']=base('#2ff0cf',3,8); co=base('#22292d',3,3); co[4:17,3:29]=[16,120,96]; co[6:16:3,5:27]=[190,255,230]; co[20:23,3:29:4]=co[20:23,4:29:4]=[230,60,50]; co[26:29,3:20:5]=co[26:29,4:20:5]=[250,200,60]; T['console']=co; te=base('#1a1d22',3,2); te[3:24,3:29]=[10,34,56]; te[5:22:3,5:22]=[90,200,255]; te[26:30,8:24]=[120,124,128]; T['terminal']=te; ph=base('#7a1d1d',4,4); ph[3:12,3:29]=[24,18,18]; ph[15:29,9:23]=[226,218,204]; [ph.__setitem__((slice(b,b+2),slice(a,a+2)),[60,50,50]) for a in(11,15,19) for b in(17,21,25)]; T['phone']=ph; ra=base('#54402c',5,5); [(ra.__setitem__((slice(b,b+2),slice(4,26)),[26,28,32]),ra.__setitem__((slice(b+2,b+5),slice(5,9)),[26,28,32])) for b in(4,13,22)]; T['rack']=ra
    for k,c in(('pad_a','#ff6a2a'),('pad_b','#2a8cff'),('pad_c','#3fe07a')): pd=base('#3c4448',4,3); pd[(r<14)&(r>10)]=h2(c); pd[r<4]=h2(c); T[k]=pd
    for i in range(len(SIGNS)): [T.__setitem__(f'sign_{i}_{j}',s) for j,s in enumerate(sign(i))]
    for a in range(6):
        A=ad(a)
        for x in range(8): [T.__setitem__(f'ad{a}_{x}_{y}',A[(4-y)*32:(4-y)*32+32,x*32:x*32+32]) for y in range(5)]
    return {k:np.clip(v,0,255) for k,v in T.items()}
def led(n):
    F=[]
    for f in range(8):
        if n==0: c=np.stack([128+127*np.sin((xx+f*4)/5.1),128+127*np.sin((yy+f*4)/5.1+2),200+55*np.sin((xx+yy+f*4)/5.1)],-1)
        elif n==1: c=np.where((((yy+f*4)%32<16))[...,None],[255,60,90],[255,214,40])
        else: c=np.array([[20,240,190],[10,60,120],[90,30,190],[240,240,255]])[((xx//8+yy//8+f)%4)]
        c=c.astype(float); c[::4]*=.75; c[:,::4]*=.75; F.append(c)
    return np.concatenate(F)
GEO=[]
def geo(n,L):
    """file x runs the other way round than the world's, so boxes are mirrored here and nowhere else"""
    cu=[]
    for x,y,z,w,h,d,c in L:
        c2='chrome' if c=='body' else c; u,v=SW(c2); full=c2 in PICS; U=lambda a,b:{'uv':[u,v],'uv_size':[16,16] if full else [max(1,min(16,round(a,2))),max(1,min(16,round(b,2)))]}; f={'north':U(w,h),'south':U(w,h),'east':U(d,h),'west':U(d,h),'up':U(w,d),'down':U(w,d)}
        if c=='body': [q.update(material_instance='body',uv=[0,0]) for q in f.values()]
        cu.append({'origin':[round(8-x-w,2),round(y,2),round(z-8,2)],'size':[round(max(w,.1),2),round(max(h,.1),2),round(max(d,.1),2)],'uv':f})
    GEO.append({'description':{'identifier':'geometry.sz.'+n,'texture_width':SHEET,'texture_height':SHEET,'visible_bounds_width':2,'visible_bounds_height':2.5,'visible_bounds_offset':[0,.75,0]},'bones':[{'name':'b','pivot':[0,0,0],'cubes':cu}]})
GLOW={'sewer_lamp':13,'lab_light':15,'teal':12,'console':8,'terminal':9,'pad_a':8,'pad_b':8,'pad_c':8,'led0':12,'led1':12,'led2':12,'lava_tube':10,**{f'ad{i}':12 for i in range(6)},**{f'sign_{i}_{j}':7 for i in range(len(SIGNS)) for j in range(3)},**MD.GLOW}
ROT={0:0,1:180,2:90,3:270}
def j(p,o): os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w').write(json.dumps(o,separators=(',',':')))
def build():
    T=textures(); shutil.rmtree(RP+'/textures/sz/blocks',ignore_errors=True); shutil.rmtree(BP+'/blocks',ignore_errors=True); tt={}; P=f'{RP}/textures/sz/blocks/'
    for k,a in T.items(): png(a,P+k+'.png'); tt['sz_'+k]={'textures':'textures/sz/blocks/'+k}
    png(sheet(),P+'sheet.png'); tt['sz_sheet']={'textures':'textures/sz/blocks/sheet'}; fl=[]
    for k,c in MD.CARC.items(): b=base(c,2,3,16); b=np.tile(b,(16,16,1)); png(b[:32,:32],P+f'car_{k}.png'); tt['sz_car_'+k]={'textures':f'textures/sz/blocks/car_{k}'}
    for i in range(3): png(led(i),P+f'led{i}.png'); tt[f'sz_led{i}']={'textures':f'textures/sz/blocks/led{i}'}; fl.append({'flipbook_texture':f'textures/sz/blocks/led{i}','atlas_tile':f'sz_led{i}','ticks_per_frame':5+i})
    j(f'{RP}/textures/terrain_texture.json',{'resource_pack_name':'sz','texture_name':'atlas.terrain','padding':8,'num_mip_levels':4,'texture_data':tt}); j(f'{RP}/textures/flipbook_textures.json',fl); GEO.clear()
    for n,L in MD.M.items(): geo(n,L)
    GEO.append({'description':{'identifier':'geometry.sz.window','texture_width':32,'texture_height':32,'visible_bounds_width':2,'visible_bounds_height':2,'visible_bounds_offset':[0,.5,0]},'bones':[{'name':'b','pivot':[0,0,0],'cubes':[{'origin':[-8,0,2],'size':[16,16,1],'uv':{'north':{'uv':[0,0],'uv_size':[32,32]},'south':{'uv':[0,0],'uv_size':[32,32]}}}]}]})
    j(f'{RP}/models/blocks/city.geo.json',{'format_version':'1.21.0','minecraft:geometry':GEO})
    for n in SZ:
        ad_=n[:2]=='ad' and len(n)==3; car=n in MD.CARS; md=n in MD.M; wn=n.startswith('wn_'); gl=n.startswith('g_') and not n.endswith('_s'); fr='sz:f'; t0='sheet' if md else f'{n}_4_2' if ad_ else n
        av=T[t0].reshape(-1,T[t0].shape[-1])[:,:3].mean(0) if t0 in T else np.array([120,120,120.]); c={'minecraft:destructible_by_mining':False,'minecraft:destructible_by_explosion':False,'minecraft:map_color':'#%02x%02x%02x'%tuple(int(v) for v in av),'minecraft:friction':.4}; d={'identifier':'sz:'+n,'menu_category':{'category':'construction'}}; pm=[]; m={'*':{'texture':'sz_'+t0,'render_method':'opaque'}}
        if n in GLOW: c['minecraft:light_emission']=GLOW[n]
        if md or wn: c['minecraft:light_dampening']=0; c['minecraft:geometry']='geometry.sz.'+(n if md else 'window')
        elif gl: c['minecraft:light_dampening']=0; c['minecraft:geometry']={'identifier':'minecraft:geometry.full_block','culling':'minecraft:culling_layer.undefined'} if 0 else 'minecraft:geometry.full_block'
        else: c['minecraft:geometry']='minecraft:geometry.full_block'
        if md:
            L=MD.M[n]; m={'*':{'texture':'sz_sheet','render_method':'opaque','ambient_occlusion':False}}; lo=[max(0,min(b[i] for b in L)) for i in range(3)]; hi=[min(16,max(b[i]+b[i+3] for b in L)) for i in range(3)]; bx={'origin':[round(8-hi[0],2),round(lo[1],2),round(lo[2]-8,2)],'size':[max(1,round(hi[0]-lo[0],2)),max(1,round(hi[1]-lo[1],2)),max(1,round(hi[2]-lo[2],2))]}; c['minecraft:selection_box']=bx; c['minecraft:collision_box']=False if n in MD.SOFT else ({'origin':[-8,0,-8],'size':[16,1,16]} if n in('fe','fe_l','fe_e') else {'origin':[-8,0,-8],'size':[16,2,16]} if n=='balc' else bx)
            if car: m['body']={'texture':'sz_car_cab','render_method':'opaque','ambient_occlusion':False}
        if wn: m={'*':{'texture':'sz_'+n,'render_method':'blend','ambient_occlusion':False}}; c['minecraft:collision_box']={'origin':[-8,0,1],'size':[16,16,3]}; c['minecraft:selection_box']={'origin':[-8,0,1],'size':[16,16,3]}
        if gl: m={'*':{'texture':'sz_'+n,'render_method':'blend','ambient_occlusion':False}}
        if n.startswith('fl_') or n in('roof','roof_w'): m['down']={'texture':'sz_ceil','render_method':'opaque'}
        if ad_: d['states']={'sz:x':{'values':{'min':0,'max':7}},'sz:y':{'values':{'min':0,'max':4}}}; pm=[{'condition':f"q.block_state('sz:x')=={x} && q.block_state('sz:y')=={y}",'components':{'minecraft:material_instances':{'*':{'texture':f'sz_{n}_{x}_{y}','render_method':'opaque'}}}} for x in range(8) for y in range(5)]; m={'*':{'texture':f'sz_{n}_0_0','render_method':'opaque'}}
        if car: d['states']={'sz:c':{'values':{'min':0,'max':6}},'sz:f':{'values':{'min':0,'max':3}}}; pm=[{'condition':f"q.block_state('sz:c')=={i}",'components':{'minecraft:material_instances':{**m,'body':{'texture':'sz_car_'+k,'render_method':'opaque','ambient_occlusion':False}}}} for i,k in enumerate(MD.CARC)]
        elif wn or n in MD.FACING: d['states']={'sz:f':{'values':{'min':0,'max':3}}}
        if car or wn or n in MD.FACING: pm+=[{'condition':f"q.block_state('sz:f')=={f}",'components':{'minecraft:transformation':{'rotation':[0,ROT[f],0]}}} for f in(1,2,3)]
        c['minecraft:material_instances']=m; o={'format_version':'1.26.0','minecraft:block':{'description':d,'components':c}}
        if pm: o['minecraft:block']['permutations']=pm
        j(f'{BP}/blocks/{n}.json',o)
    return T
if __name__=='__main__': T=build(); print(len(SZ),'blocks',len(B),'block states',len(T),'pictures')
