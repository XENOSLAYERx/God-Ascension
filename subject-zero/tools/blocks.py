"""Paints and defines every block of the city. Pictures are 32 x 32; the small models share one sheet of painted patches."""
import sys, os, json, shutil, numpy as np; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','city'))
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from palette import *
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); BP,RP=ROOT+'/packs/BP',ROOT+'/packs/RP'; N=32
R=np.random.RandomState(7); h2=lambda c:np.array([int(c[i:i+2],16) for i in(1,3,5)],float); yy,xx=np.mgrid[0:N,0:N]
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from figure import tone
def soft(a,n=N,s=3): k=R.normal(0,1,(n//s+2,n//s+2)); im=Image.fromarray(((k-k.min())/(k.max()-k.min())*255).astype(np.uint8)).resize((n,n),Image.BICUBIC); return (np.array(im,float)/255-.5)[...,None]*a*2
def T_(c,t): return tone(c,t)            # the seven tones of the character models, for walls and floors too
def flat(c,n=N,v=.0): return np.full((n,n),3.)+(R.uniform(-v,v,(n,n)) if v else 0)
def base(c,a=4,b=5,n=N): return T_(c,np.full((n,n),3.)+(R.random((n,n))<.06)*.5-(R.random((n,n))<.05)*.5)
def shade(t,y0,y1,x0,x1,hi=1.12,lo=.8): t[y0,x0:x1]*=hi; t[y0:y1,x0]*=hi; t[y1-1,x0:x1]*=lo; t[y0:y1,x1-1]*=lo; return t
def brick(c,old=0):
    """bricks one by one: each its own tone, a lit upper edge, a quiet joint"""
    t=T_(c,np.full((N,N),1.7)); g=h2(c)*.5+np.array([140,134,124.])*.42; t[:]=g
    for r in range(8):
        for k in range(-1,5):
            x0=k*8+(4 if r%2 else 0); v=3+R.choice([-.5,0,0,0,.5,.5]) - (1. if R.rand()<.05+old*.08 else 0)
            for y in range(r*4,r*4+3):
                for x in range(max(0,x0),min(N,x0+7)): t[y,x]=T_(c,np.array([v+(.6 if y==r*4 else -.5 if y==r*4+2 else 0)+(.3 if x==x0 else -.3 if x==x0+6 else 0)]))[0]
    return t
def ashlar(c,old=0):
    """dressed stone, four courses to the block, soft chamfers"""
    q=np.full((N,N),3.1)
    for r in range(2):
        y0=r*16; o=8*r
        for x0 in(o-16,o+16-0,o): pass
        q[y0:y0+16]+=np.linspace(.25,-.2,16)[:,None]; q[y0]+=.6; q[y0+15]-=1.; q[y0:y0+16,(o+31)%N]-=.8; q[y0:y0+16,o%N]+=.4
    q-=old*.5; return T_(c,q)
def iron(c,old=0): 
    q=np.full((N,N),3.2); q[2:30,2:30]=3.6; q[4:28,4:28]=2.6; q[5:27,5:27]=3.2; q[2,2:30]=4.4; q[29,2:30]=2.; q[4,4:28]=2.; q[27,4:28]=4.2; q[0]=2.2; return T_(c,q)
def conc(c,old=0): q=np.full((N,N),3.); q[0]-=.9; q[1]+=.3; q[:,0]-=.4; [q.__setitem__((slice(y,y+2),slice(x,x+2)),1.6) for y,x in((8,8),(8,22),(22,8),(22,22))]; return T_(c,q)
def smooth(c,old=0): q=np.full((N,N),3.)+np.linspace(.25,-.25,N)[:,None]; q[0]+=.6; q[31]-=.8; old and q.__isub__(.25); return T_(c,q)
KIND=dict(lime=ashlar,stone=ashlar,conc=conc,brownst=smooth,iron=iron,marble=ashlar,terra=ashlar)
wall=lambda k,o=0:(brick if k in BRICK else KIND[k])(WALLS[k],o)
A4=lambda t,a: np.concatenate([np.clip(t,0,255),np.broadcast_to(np.asarray(a,float).reshape(N,N,1) if np.ndim(a) else np.full((N,N,1),a),(N,N,1))],-1)
def pane(fr,bars,edge,al=92,tint='#6f98ae'):
    """clear glass in a solid frame; the only reflection is a faint light at the top"""
    t=T_(tint,np.linspace(4.6,3.2,N)[:,None]*np.ones((1,N))); a=np.linspace(al*1.25,al*.8,N)[:,None]*np.ones((1,N)); f=np.zeros((N,N),bool)
    for s,w in edge.items(): f|={'l':xx<w,'r':xx>=N-w,'t':yy<w,'b':yy>=N-w}[s]
    for ax,p,w in bars: f|=((xx if ax=='x' else yy)>=p)&((xx if ax=='x' else yy)<p+w)
    q=np.full((N,N),3.); up=f&~np.roll(f,1,0); dn=f&~np.roll(f,-1,0); lf=f&~np.roll(f,1,1); q[up|lf]=4.4; q[dn]=1.8; t[f]=T_(fr,q)[f]; a[f]=255; return A4(t,a)
def cglass(k,s):
    c=GLASS[k]; m='#6a7078' if k!='bronze' else '#6a5644'
    if s=='_s': q=np.full((N,N),1.8); q[0:3]=3.2; q[3]=1.2; q[28:]=1.3; t=T_(c,q); t[:,0:2]=T_(m,np.array([3.,2.])); return A4(t,255)
    t=T_(c,np.linspace(4.2,3.0,N)[:,None]*np.ones((1,N))); a=np.full((N,N),138. if k in('dark','black','bronze') else 118.); f=xx<2; t[f]=T_(m,np.where(xx<1,4.,2.4))[f]; a[f]=255
    if s=='_f': f=(yy<2)|(yy>29); t[f]=T_(m,np.where(yy%30<1,4.,2.4))[f]; a[f]=255
    return A4(t,a)
def asphalt(k=0):
    q=np.full((N,N),3.); q[R.random((N,N))<.07]+=.6; q[R.random((N,N))<.08]-=.7; t=T_('#4a4b50',q)
    if k:
        x=R.randint(8,24)
        for y in range(N): x=int(np.clip(x+R.randint(-1,2),1,30)); t[y,x]=T_('#4a4b50',np.array([.6]))[0]; t[y,x+1]=T_('#4a4b50',np.array([2.]))[0]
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
    """one patch of the sheet, 32 x 32 on the picture for 16 x 16 on the model"""
    c,p=MD.C[n]; y,x=np.mgrid[0:32,0:32]; q=np.full((32,32),3.); im=Image.new('RGB',(32,32),c); d=ImageDraw.Draw(im); r=lambda L:L[R.randint(len(L))]
    if p=='wood': q+=np.sin(y*1.05+np.sin(x/7.)*1.8)*.35+np.sin(y*.33)*.25; q[::16]-=1.2; q[1::16]+=.4; return T_(c,q)
    if p=='cloth': q+=np.where((x+y)%2,.15,-.15)+np.linspace(.4,-.4,32)[:,None]; return T_(c,q)
    if p=='leaf': q+=np.sin(x*1.1+np.sin(y*.8)*2)*.9+np.cos(y*1.3+x*.4)*.7; return T_(c,q)
    if p=='glass': return T_(c,np.linspace(4.8,3,32)[:,None]*np.ones((1,32)))
    if p=='grate': g=(x%6<2)|(y%6<2); return T_(c,np.where(g,np.where((x%6==0)|(y%6==0),4.6,3.4),.6))
    if p=='marble': q+=.4; q-=(np.abs(np.sin(x/9.+y/14.+np.sin(y/6.)*1.2))<.05)*1.; return T_(c,q)
    if p=='stone': return T_(c,q+soft(.6,32,5)[...,0]+(R.random((32,32))<.08)*.6)
    if p=='': q+=np.linspace(.5,-.4,32)[:,None]; return T_(c,q)
    cyl=lambda X,Y,w,h,k,lab='#f6f2e6':(d.rectangle((X,Y,X+w-1,Y+h-1),fill=k),d.line((X,Y,X,Y+h-1),fill=tuple(int(v) for v in np.clip(h2(k)*1.35,0,255))),d.line((X+w-1,Y,X+w-1,Y+h-1),fill=tuple(int(v) for v in h2(k)*.6)),d.rectangle((X,Y+h//3,X+w-1,Y+h*2//3),fill=lab))
    if p=='books':
        im.paste('#241a14',(0,0,32,32)); X=0
        while X<32: w=R.randint(2,5); h=R.randint(22,31); k=r(['#8c2f2a','#2f4f80','#3f6a3f','#c09a4a','#5a3a6a','#d8cdb4','#23605a','#a8582a']); d.rectangle((X,32-h,X+w-1,31),fill=k); d.line((X,32-h,X,31),fill=tuple(int(v) for v in np.clip(h2(k)*1.3,0,255))); w>2 and (d.line((X+1,32-h+4,X+w-2,32-h+4),fill='#e8d08a'),d.line((X+1,27,X+w-2,27),fill='#e8d08a')); X+=w
    elif p=='goods':   # tins and packets
        im.paste('#3a3632',(0,0,32,32)); [cyl(i*8,10,7,22,k,l) for i,(k,l) in enumerate((('#d2402f','#fbf2d8'),('#2f7fc2','#ffffff'),('#f0b429','#d2402f'),('#3fa055','#fbf2d8')))]
    elif p=='goods2':  # boxes
        im.paste('#3a3632',(0,0,32,32)); [(d.rectangle((X,Y,X+w,31),fill=k),d.line((X,Y,X+w,Y),fill='#ffffff'),d.ellipse((X+2,Y+6,X+w-2,Y+6+w-4),fill=l)) for X,Y,w,k,l in((0,6,9,'#7a4ab0','#ffd23f'),(11,3,9,'#e24f7f','#ffffff'),(22,8,9,'#2fa7a0','#fbe6b8'))]
    elif p=='bottles':
        im.paste('#1f2a2e',(0,0,32,32)); [(d.rectangle((X+2,4,X+3,10),fill=k),d.rectangle((X,10,X+5,31),fill=k),d.line((X+1,11,X+1,30),fill=tuple(int(v) for v in np.clip(h2(k)*1.6,0,255))),d.rectangle((X,18,X+5,24),fill=l),d.rectangle((X+2,2,X+3,4),fill='#e8c04a')) for X,k,l in((0,'#2f6b3a','#f2ead0'),(7,'#8a4a1a','#f0c040'),(14,'#9a2030','#f2ead0'),(21,'#3f7fb0','#ffffff'),(27,'#c9a040','#7a2a1a'))]
    elif p=='toys': im.paste('#dfeaf4',(0,0,32,32)); d.ellipse((1,16,14,29),fill='#8a5a34'); d.ellipse((3,9,12,18),fill='#a06a3c'); d.ellipse((1,7,5,11),fill='#8a5a34'); d.ellipse((10,7,14,11),fill='#8a5a34'); d.point((6,13),fill='#111'); d.point((9,13),fill='#111'); d.ellipse((17,18,30,31),fill='#ff4a4a'); d.pieslice((17,18,30,31),30,150,fill='#ffffff'); d.rectangle((18,5,29,12),fill='#3fa7ff'); d.rectangle((20,2,26,6),fill='#ffd23f'); [d.ellipse((a,11,a+3,14),fill='#222') for a in(19,25)]
    elif p=='screen': grad(d,32,32,'#123a63','#2a78b8'); d.rectangle((0,0,31,5),fill='#0c2844'); [d.rectangle((3,b,R.randint(12,28),b+1),fill='#bfe4ff') for b in(9,14,19,24)]
    elif p=='tv': grad(d,32,32,'#3a78c8','#9fd8f4'); d.ellipse((19,4,27,12),fill='#ffe88a'); d.polygon([(0,24),(10,12),(18,24)],fill='#5a7a94'); d.polygon([(12,24),(22,15),(32,24)],fill='#48687f'); d.rectangle((0,23,32,32),fill='#4f9a50')
    elif p=='clothes': im.paste('#2a2624',(0,0,32,32)); [(d.polygon([(i*8,3),(i*8+7,3),(i*8+7,29),(i*8,29)],fill=k),d.line((i*8,3,i*8,29),fill=tuple(int(v) for v in np.clip(h2(k)*1.3,0,255))),d.line((i*8+4,6,i*8+4,28),fill=tuple(int(v) for v in h2(k)*.75))) for i,k in enumerate(('#a83a3a','#2f4f7f','#d8c8a8','#4f7a5a'))]
    elif p=='shoes': im.paste('#efe9dc',(0,0,32,32)); [(d.polygon([(X,Y+8),(X,Y+1),(X+5,Y),(X+7,Y+4),(X+13,Y+5),(X+13,Y+8)],fill=k),d.line((X,Y+9,X+13,Y+9),fill='#ffffff')) for X,Y,k in((1,4,'#c23b3b'),(17,4,'#2f4f7f'),(1,20,'#7a4a2a'),(17,20,'#23252c'))]
    elif p=='pizza': im.paste('#e8b050',(0,0,32,32)); d.rectangle((0,0,31,31),outline='#c07a2a',width=2); [d.ellipse((a,b,a+5,b+5),fill='#b8281e',outline='#8a1a14') for a,b in((4,4),(14,3),(23,7),(7,14),(18,14),(3,23),(14,24),(24,22))]; [d.point((R.randint(3,29),R.randint(3,29)),fill='#3f8a3a') for _ in range(14)]
    elif p=='bread': im.paste('#f4ead2',(0,0,32,32)); [d.ellipse((a,b,a+8,b+7),fill=k,outline=tuple(int(v) for v in h2(k)*.75)) for a,b,k in((2,2,'#d2974a'),(12,2,'#7a4422'),(22,2,'#f0a8b8'),(2,12,'#e2b05a'),(12,12,'#d2974a'),(22,12,'#7a4422'),(2,22,'#f0a8b8'),(12,22,'#e2b05a'),(22,22,'#d2974a'))]; [d.ellipse((a+3,b+2,a+5,b+4),fill='#f4ead2') for a,b in((12,2),(22,2),(22,12),(2,22))]
    elif p=='fruit': im.paste('#4a2f1c',(0,0,32,32)); [(d.ellipse((a,b,a+7,b+7),fill=k),d.point((a+2,b+2),fill='#ffffff')) for j_,b in enumerate((0,8,16,24)) for i,a in enumerate((0,8,16,24)) for k in(['#d63a2c','#f2a024','#6ab23c','#f2d23c'][(i//2+j_//2*2)%4],)]
    elif p=='keys': im.paste('#2a2c32',(0,0,32,32)); [d.rectangle((a,b,a+2,b+3),fill='#dfe2e6') for a in range(2,30,4) for b in range(3,28,6)]
    elif p=='paint1': grad(d,32,32,'#7db7e0','#f0dcae'); d.polygon([(0,24),(12,9),(24,24)],fill='#4d6a7a'); d.polygon([(8,14),(12,9),(16,14),(12,13)],fill='#f2f6f8'); d.rectangle((0,23,32,32),fill='#5a8a48'); d.ellipse((23,4,28,9),fill='#fff2b8')
    elif p=='paint2': im.paste('#efe7d2',(0,0,32,32)); d.rectangle((2,3,17,18),fill='#c23a2a'); d.rectangle((20,6,30,27),fill='#23508f'); d.rectangle((4,21,16,30),fill='#e0b030'); d.line((18,0,18,32),fill='#1c1a1a',width=2); d.line((0,19,32,19),fill='#1c1a1a',width=2)
    elif p=='news': im.paste('#ebe6d8',(0,0,32,32)); d.rectangle((2,2,29,6),fill='#23211f'); d.rectangle((2,9,15,20),fill='#8a8880'); d.ellipse((5,11,11,17),fill='#5a5852'); [d.line((18,b,29,b),fill='#8a867c') for b in range(9,30,3)]; [d.line((2,b,15,b),fill='#8a867c') for b in(23,26,29)]
    elif p=='menu': im.paste('#b8281f',(0,0,32,32)); d.rectangle((2,2,29,10),fill='#ffe27a'); put(d,(16,6),'HOT DOG',7,'#8a1a14',26); [d.line((4,b,22,b),fill='#ffffff') for b in(15,20,25)]; [d.rectangle((25,b-1,28,b+1),fill='#ffe27a') for b in(15,20,25)]
    elif p=='guns': im.paste('#6a4a2c',(0,0,32,32)); [d.line((0,b,31,b),fill='#523820') for b in(10,21)]; [(d.rectangle((4,b,27,b+1),fill='#24262b'),d.rectangle((4,b+1,12,b+3),fill='#24262b'),d.rectangle((8,b+3,10,b+6),fill='#24262b'),d.rectangle((2,b,5,b+4),fill='#7a4a28')) for b in(2,13,24)]
    elif p=='washer': im.paste('#e4e8ea',(0,0,32,32)); d.ellipse((2,2,29,29),fill='#8a949a'); d.ellipse((5,5,26,26),fill='#1f3a50'); d.pieslice((5,5,26,26),10,170,fill='#3f7fa8'); d.arc((8,8,23,23),200,290,fill='#d8f0ff',width=2)
    elif p=='dial': im.paste('#07140f',(0,0,32,32)); [d.line((0,b,31,b),fill='#0f2a20') for b in range(4,32,6)]; d.line([(0,18),(8,18),(11,6),(15,27),(19,18),(31,18)],fill='#5affa8',width=1)
    elif p=='plate': im.paste('#f3c321',(0,0,32,32)); d.rectangle((0,0,31,31),outline='#1d2c55',width=2); [d.rectangle((5+i*6,9,8+i*6,22),fill='#1d2c55') for i in range(4)]
    elif p=='headl': im.paste('#dfe6ea',(0,0,32,32)); d.ellipse((4,4,27,27),fill='#fff6d8'); d.ellipse((10,10,21,21),fill='#ffffff')
    elif p=='taill': im.paste('#c21d17',(0,0,32,32)); [d.line((0,b,31,b),fill='#e8453a') for b in range(3,32,6)]; d.rectangle((22,0,32,32),fill='#ff9a3a')
    elif p=='grill': im.paste('#17181b',(0,0,32,32)); [d.rectangle((0,b,31,b+1),fill='#aab0b6') for b in range(3,32,6)]
    elif p=='buttons': im.paste('#2a2d33',(0,0,32,32)); [d.ellipse((a,b,a+3,b+3),fill=['#4fff8a','#ff5a4a','#ffd23f','#8fd4ff'][(i+j_*2)%4]) for i,a in enumerate(range(4,30,8)) for j_,b in enumerate(range(5,28,9))]
    elif p=='cash': im.paste('#4a8a58',(0,0,32,32)); d.rectangle((2,2,29,29),outline='#cfe8c8'); d.ellipse((9,8,22,23),fill='#cfe8c8'); put(d,(16,16),'$',14,'#2f6a3c')
    elif p in('light','lightc'): im.paste('#fff0c4' if p=='light' else '#e6f8ff',(0,0,32,32)); d.rectangle((3,3,28,28),fill='#fffaf0' if p=='light' else '#ffffff')
    elif p=='neonr': im.paste('#ff4438',(0,0,32,32)); d.rounded_rectangle((5,5,26,26),5,fill='#ff9a8a'); d.rounded_rectangle((9,9,22,22),4,fill='#ffe8e0')
    elif p=='neonb': im.paste('#24a8ff',(0,0,32,32)); d.rounded_rectangle((5,5,26,26),5,fill='#8adaff'); d.rounded_rectangle((9,9,22,22),4,fill='#f0fbff')
    elif p=='flower': a=T_('#4a8a3c',3+np.sin(x*1.1+y)*.8); im=Image.fromarray(a.astype(np.uint8)); d=ImageDraw.Draw(im); [(d.ellipse((a_,b,a_+4,b+4),fill=k),d.point((a_+2,b+2),fill='#ffe27a')) for a_,b,k in((2,3,'#ff6f91'),(12,1,'#ffffff'),(22,4,'#ffb03a'),(6,13,'#c878f0'),(17,12,'#ff6f91'),(26,15,'#ffffff'),(2,23,'#ffb03a'),(12,24,'#ffffff'),(22,23,'#c878f0'))]
    elif p=='tiles': im.paste('#eef1f1',(0,0,32,32)); [d.line((0,b,32,b),fill='#bcc6c6') for b in(0,16)]; [d.line((b,0,b,32),fill='#bcc6c6') for b in(0,16)]
    elif p=='map': im.paste('#f4f5ee',(0,0,32,32)); [d.line(L,fill=k,width=2) for L,k in(([(6,0),(6,18),(20,31)],'#e23b3b'),([(0,10),(32,10)],'#2f7fc2'),([(24,0),(24,32)],'#3fa055'),([(12,0),(12,14),(32,24)],'#f0a020'))]; [d.ellipse((a,b,a+3,b+3),fill='#ffffff',outline='#222') for a,b in((5,9),(11,9),(23,9),(23,19))]
    elif p=='vault': im.paste('#8b9298',(0,0,32,32)); d.ellipse((2,2,29,29),fill='#c4ccd2',outline='#50565c',width=2); d.ellipse((10,10,21,21),outline='#50565c',width=2); [d.line((16,16,16+13*np.cos(a),16+13*np.sin(a)),fill='#50565c',width=2) for a in np.arange(0,6.28,1.257)]
    return np.array(im,float)
PICS={n for n in MD.C if MD.C[n][1] not in('','wood','cloth','leaf','glass','grate','marble','stone')}; SHEET=256; SW=lambda n:((MD.CN.index(n)%16)*16,(MD.CN.index(n)//16)*16)
def sheet(): s=np.zeros((SHEET*2,SHEET*2,3)); [s.__setitem__((slice(SW(n)[1]*2,SW(n)[1]*2+32),slice(SW(n)[0]*2,SW(n)[0]*2+32)),patch(n)) for n in MD.CN]; return np.clip(s,0,255)   # twice as fine as the numbers in the models
def textures():
    T={}
    for k in WALLS: T['w_'+k]=wall(k); T[f'w_{k}_2']=wall(k,1)
    c=base('#c9c4b8',3,4); c[0:4]*=1.07; c[28:]*=.76; T['cap']=c; T['trim']=smooth('#d8cdb2'); T['trim_d']=smooth('#3d3b3d')
    for q,fr in(('w','#e6e2d8'),('d','#33363a')): T[f'wn_sash_{q}_a']=pane(fr,[],dict(l=4,r=4,t=5,b=2)); T[f'wn_sash_{q}_b']=pane(fr,[],dict(l=4,r=4,t=3,b=4))
    T['wn_loft']=pane('#2e3a36',[('x',10,2),('x',20,2),('y',15,2)],dict(l=2,r=2,t=2,b=2)); T['wn_plate_d']=pane('#2b2d31',[],dict(l=2,r=2,t=2,b=2)); T['wn_plate_s']=pane('#a9b0b5',[],dict(l=2,r=2,t=2,b=2)); T['wn_shop']=pane('#26272a',[],dict(l=1,r=1,t=2),70,'#9fc0cc'); T['wn_shopb']=pane('#26272a',[],dict(l=1,r=1,b=9),70,'#9fc0cc')
    for g in GLASS: [T.__setitem__(f'g_{g}{s}',cglass(g,s)) for s in('','_s','_f')]
    def fl(k,c):
        q=np.full((N,N),3.)
        if k=='oak':
            for r in range(4): q[r*8:r*8+8]+=R.choice([-.4,0,0,.4]); q[r*8]-=1.1; q[r*8+1]+=.4; q[r*8:r*8+8,(r*13+5)%32]-=1.1
            q+=np.sin(yy*1.7+np.sin(xx*.35)*.9)*.18; return T_(c,q)
        if k=='check': g=((xx//16+yy//16)%2)[...,None]; e=np.where((yy%16==0)|(xx%16==0),4.,np.where((yy%16==15)|(xx%16==15),2.2,3.2)); return np.where(g,T_(c,e),T_('#33343a',e))
        if k in('tile','lino'): q[yy%16==0]=2; q[xx%16==0]=2; q[(yy%16==1)&(xx%16>0)]=3.7; return T_(c,q)
        if k=='marble':
            g=((xx//16+yy//16)%2); q=np.where(g,3.2,2.7); q=q-(np.abs(np.sin(xx/11.+yy/17.+np.sin(yy/7.)*1.1))<.035)*.8; q[(yy%16==0)|(xx%16==0)]=2.; return T_(c,q)
        if k in('carpet','office'): return T_(c,q+np.where((xx+yy)%2,.2,-.2)+(np.sin(xx*.8)*np.sin(yy*.8)>.75)*.5)
        if k=='carpetr': t=T_(c,q+np.where((xx+yy)%2,.2,-.2)); g=(abs((xx%16)-8)+abs((yy%16)-8)); t[(g==6)|(g==1)]=T_('#d0a04a',np.array([3.]))[0]; return t
        return T_(c,q+soft(.3,N,8)[...,0]-(yy==0)*.6)
    for k,c in FLOORS.items(): T['fl_'+k]=fl(k,c)
    ce=base('#efece4',2,2); ce[::16]*=.9; ce[:,::16]*=.9; T['ceil']=ce
    for k,c in INNER.items():
        q=np.full((N,N),3.)
        if k=='wood': q=np.full((N,N),3.)+np.sin(xx*.9+np.sin(yy*.25)*1.4)*.25; q[:,::16]=1.4; q[:,1::16]=4.2; q[0]=4; q[31]=1.6
        elif k=='tiles': q[:]=3.4; q[yy%8==0]=2.; q[xx%8==0]=2.; q[(yy%8==1)&(xx%8>0)]=4.2
        elif k in('cream','blue','green','redw'): q+=np.where(xx%16<8,.22,-.12); g=abs(xx%16-4)+abs(yy%16-8); q[g==3]+=.5; q[g==0]+=.8
        t=T_(c,q)
        T['in_'+k]=t
    T['asphalt']=asphalt(); T['asphalt2']=asphalt(1); z=base('#dcdcd6',7,10); z[R.rand(N,N)<.06]=h2('#4a4b4f'); T['zebra']=z
    for a,b,q in(('lane_ns',1,0),('lane_ew',0,0),('yel_ns',1,1),('yel_ew',0,1)): T[a]=lane(b,q)
    k=base('#c2beb4',4,5); k[:3]*=1.06; k[29:]*=.8; k[:,:2]*=.85; T['kerb']=T_('#c6c2b8',np.where(yy<2,4.4,np.where(yy>29,2.,3.1))-(xx<1)*.8); w=base('#a9a59b',4,6); w[0]*=.72; w[:,0]*=.72; w[1]*=1.05; T['walk']=T_('#aeaaa1',np.full((N,N),3.1)-(yy==0)*1.1-(xx==0)*1.1+(yy==1)*.4+(R.random((N,N))<.03)*.5-(R.random((N,N))<.03)*.5); w=base('#a39f96',4,8); w[0]*=.72; w[:,0]*=.72
    for _ in range(5): y,x=R.randint(3,28,2); w[y:y+2,x:x+2]*=.62
    T['walk2']=T_('#aaa69d',np.full((N,N),3.)-(yy==0)*1.1-(xx==0)*1.1-((np.abs(xx-yy*.6-6-np.sin(yy*.7)*1.6)<.8)&(yy>5)&(yy<27))*1.2); p=base('#b48f77',4,5); p[::8]*=.78; [p.__setitem__((slice(r*8,r*8+8),(8 if r%2 else 0)+c_*16),p[r*8:r*8+8,(8 if r%2 else 0)+c_*16]*.78) for r in range(4) for c_ in range(2)]; T['plaza']=p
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
