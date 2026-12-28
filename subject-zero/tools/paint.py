"""Modern materials for the hand painted, seven tone style of the character models. They join the painters in ../tools/pix.py."""
import sys, os, numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','tools'))
import pix
from pix import pal, img, bands, clusters, FACE, SOLID, stamp
P=lambda o,y,x,c,t,a=255: (0<=y<o.shape[0] and 0<=x<o.shape[1]) and o.__setitem__((y,x),[*pal(c)[max(0,min(6,t))],a])
def rect(o,x,y,w,h,c,t=3,a=255): [P(o,j,i,c,t,a) for j in range(y,y+h) for i in range(x,x+w)]
def cotton(f,w,h,r,c,hem=None):
    """soft cloth: a lit shoulder, a few long folds, a darker hem"""
    t=bands(f,w,h,r,.14,.7)
    if SOLID(f) and h>5:
        for _ in range(max(1,w//4)):
            x=int(r.integers(0,w)); y=int(r.integers(h//4,max(h//4+1,h-3))); L=int(r.integers(2,max(3,h-y)))
            t[y:y+L,x]-=1
            if x+1<w: t[y+1:y+L-1,x+1]+=1
    o=img(t,c)
    if hem and SOLID(f): o[-1]=img(np.full((1,w),3),hem)[0]
    return o
def knit(f,w,h,r,c,c2=None,step=4):
    t=np.full((h,w),FACE[f]); yy,xx=np.mgrid[0:h,0:w]; t=t-((xx+yy)%2==0)*(1 if SOLID(f) else 0); t[int(h*.75):]-=1; o=img(t,c)
    if c2 and SOLID(f): 
        for y in range(1,h,step): o[y]=img(np.full((1,w),3)-((np.arange(w)+y)%2),c2)[0]
    return o
def leather(f,w,h,r,c):
    t=bands(f,w,h,r,.2,.6)
    if SOLID(f):
        t[:,0]+=1; t[:,-1]-=1
        for _ in range(max(1,w*h//26)): x,y=int(r.integers(0,w)),int(r.integers(0,h)); t[y,x]+=2; (y+1<h) and t.__setitem__((y+1,x),t[y+1,x]-1)
    return img(t,c)
def leg(f,w,h,r,c,shoe,sole='#e9e6df',cuff=None,jean=False):
    """trousers with a crease, and a shoe at the end"""
    t=np.full((h,w),FACE[f]); 
    if SOLID(f):
        t[0]-=1; t[:,0]+=1; t[:,-1]-=1; k=int(h*.45); t[k,1:w-1]-=1; t[k+1,1:w-1]+=1
        if jean: t=clusters(t,r,w*h//14); t[2:h//2,w//2]+=1
    o=img(t,c)
    if SOLID(f):
        if cuff: o[h-4]=img(np.full((1,w),4),cuff)[0]
        s=np.full((3,w),3); s[0]=4 if f=='north' else 3; o[h-3:h]=img(s,shoe); o[h-1]=img(np.full((1,w),3),sole)[0]
        if f=='north': P(o,h-3,w//2,sole,4)
    elif f=='down': o=img(np.full((h,w),1),shoe)
    return o
def sleeve(f,w,h,r,c,sk,L=8,cuff=None,glove=None):
    """an arm: sleeve above, hand below"""
    o=cotton(f,w,h,r,c) if L>0 else pix.skin(f,w,h,r,sk)
    if SOLID(f):
        y=min(h,L); t=np.full((h-y,w),3); t[-1:]=2; 
        if h>y: o[y:]=img(t,glove or sk)
        if cuff and y>0: o[y-1]=img(np.full((1,w),4),cuff)[0]
        if h>y: o[y]=img(np.full((1,w),2),glove or sk)[0]
    elif f=='down': o=img(np.full((h,w),2),glove or sk)
    return o
def glass_(f,w,h,r,c,a=150):
    t=np.full((h,w),4); t[0]=6; t[-1]=2; o=img(t,c,255); 
    for i in range(min(w,h)): P(o,i,w-1-i,'#ffffff',6)
    return o
def screen_(f,w,h,r,c):
    o=img(np.full((h,w),1),c); 
    if f=='north':
        for y in range(1,h-1,2): L=int(r.integers(2,max(3,w-1))); o[y,1:L]=[*pal(c)[5],25]
    return o
def metal(f,w,h,r,c):
    t=np.full((h,w),FACE[f]+0); 
    if SOLID(f): t[0]+=2; t[:,0]+=1; t[-1]-=2; t[:,-1]-=1; (h>5) and t.__setitem__(slice(h//2,h//2+1),t[h//2]-1)
    else: t[0]+=1
    return img(t,c)
def wool(f,w,h,r,c):
    t=np.full((h,w),FACE[f]); yy,xx=np.mgrid[0:h,0:w]; t+=(np.sin(xx*2.1+yy*.9)>.5).astype(int)-(np.cos(xx*1.3-yy*2.2)>.6).astype(int); return img(t,c)
def hide2(f,w,h,r,back,belly,spot=None,stripe=None):
    """animal skin: dark back, light belly, tufts; f follows the way a four legged body lies"""
    t=clusters(np.full((h,w),FACE[f]),r,w*h//10); o=img(t,back)
    if SOLID(f) and belly:
        for x in range(w): y=int(h*.68)+int(r.integers(-1,2)); o[y:,x]=img(np.full((max(0,h-y),1),3-(x%3==0)),belly)[:,0]
    if f=='down' and belly: o=img(np.full((h,w),2),belly)
    if spot and f!='down': 
        for _ in range(max(1,w*h//22)): x,y=int(r.integers(0,w-1)),int(r.integers(0,max(1,int(h*.65)))); rect(o,x,y,2,1+int(r.integers(0,2)),spot,3)
    if stripe and f!='down':
        for x in range(int(r.integers(0,3)),w,4): L=int(r.integers(h//3,max(h//3+1,int(h*.75)))); [P(o,y,x+(y//3)%2,stripe,2) for y in range(0,L)]
    return o
def scale2(f,w,h,r,c,belly=None):
    yy,xx=np.mgrid[0:h,0:w]; t=np.full((h,w),FACE[f])+((xx+(yy//2%2)*1)%3==0)*(yy%2==0)*1-((xx+(yy//2%2))%3==2)*1; o=img(t,c)
    if belly and SOLID(f): k=int(h*.7); o[k:]=img(np.full((h-k,w),4)-(yy[k:]%2),belly)
    if belly and f=='down': o=img(np.full((h,w),3)-(yy%2),belly)
    return o
def feather(f,w,h,r,c,c2):
    t=np.full((h,w),FACE[f]); yy,xx=np.mgrid[0:h,0:w]; t+=((xx+yy*2)%4==0)*1-((xx+yy*2)%4==2)*1; o=img(t,c)
    if SOLID(f): 
        for x in range(w): y=max(0,h-1-int(r.integers(0,3))); o[y:,x]=img(np.full((h-y,1),3),c2)[:,0]
    return o
def jelly(f,w,h,r,c):
    t=np.full((h,w),4); t[0]=6; t[-1]=2; t[:,0]=5; t[:,-1]=3
    for _ in range(max(1,w*h//20)): t[min(h-1,int(r.integers(0,h))),min(w-1,int(r.integers(0,w)))]=6
    return img(t,c)
def tnt(f,w,h,r):
    o=img(np.full((h,w),3)-(np.arange(w)[None]%4==3)*1,'#c8362a')
    if SOLID(f): k=h//2-1; o[k-1:k+3]=img(np.full((4,w),5),'#e8e2d4'); [rect(o,x+w//2-5,k,2,2,'#2a2420',2) for x in(0,4,8) if x+w//2-5+1<w]
    else: o[1::3,1::3]=[*pal('#8a6a4a')[3],255]
    return o
def circuit(f,w,h,r,c,g):
    o=metal(f,w,h,r,c)
    if SOLID(f) and h>4 and w>3: y=int(r.integers(1,h-2)); o[y,1:w-1]=[*pal(g)[4],25]; o[y:h-1,w//2]=[*pal(g)[5],25]; P(o,y,1,g,6,15)
    return o
# faces: eight by eight, more kinds of people
F_={'man':['hhhhhhhh','hhsssshh','hsSSSSsh','sbbssbbs','sWEssEWs','ssSddSss','sssmmsss','dssssssd'],'woman':['hhhhhhhh','hhhssshh','hsSSSSsh','sbbssbbs','kWEssEWk','spsSSsps','sssLLsss','dssllssd'],'tache':['hhhhhhhh','hsshhssh','hsSSSSsh','sbbssbbs','sWEddEWs','ssSddSss','sHHHHHHs','dssmmssd'],'full':['hhhhhhhh','hhsssshh','hsSSSSsh','sbbssbbs','sWEddEWs','hsSddSsh','hHHmmHHh','hHHHHHHh'],'old':['hsssssHh','hSSSSSSh','sdSddSds','sbbssbbs','dWEssEWd','sdSddSds','sddmmdds','dsddddsd'],'shades':['hhhhhhhh','hhsssshh','hsSSSSsh','skkkkkks','skFkkFks','ssSddSss','sssmmsss','dssssssd'],'glasses':['hhhhhhhh','hhhssshh','hsSSSSsh','sbbssbbs','kwEkkEwk','skkssKks','sssmmsss','dssssssd'],'grin':['hhhhhhhh','hhsssshh','hsSSSSsh','bbsssbbs','sWEssEWs','ssSddSss','smWWWWms','dsmmmmsd'],'scar':['hhhhhhhh','hhsshssh','hsSSSpsh','sbbssbps','sWEssEpd','ssSddSsp','sddmmdds','dssssssd'],'visor2':['gggggggg','gggggggg','gGGGGGGg','eeeeeeee','eFFeeEEe','gGGGGGGg','gggnnggg','gnngGnng'],'gasmask':['gggggggg','ggGGGGgg','gkkggkkg','kEFkkFEk','kEEkkEEk','gkkggkkg','ggnnnngg','gnkkkkng'],'balaclava':['gggggggg','gGGGGGGg','gggggggg','gbbssbbg','gWEssEWg','gggssggg','gggggggg','gGgggggg'],'mime':['hhhhhhhh','hWWWWWWh','WWWWWWWW','WkkWWkkW','WWEWWEWW','WLWWWWLW','WWLLLLWW','wWWWWWWw'],'mad':['hhhhhhhh','hsshhssh','hdSSSSdh','bbbssbbb','dWEddEWd','sdSddSds','smWkWkms','dsmmmmsd']}
pix.FACES.update(F_); _old=pix.d_face
def d_face(o,w,h,r,kind,sk,hr,eye,trim='#ffffff'):
    if kind not in F_: return _old(o,w,h,r,kind,sk,hr,eye,trim)
    m={'s':(sk,3),'S':(sk,4),'d':(sk,2),'p':('#e08a8a' if kind=='woman' else sk,3 if kind=='woman' else 1),'m':(sk,1),'h':(hr,3),'H':(hr,2),'b':(hr,1),'W':('#f4f2f0',5),'w':('#d8dce4',4),'E':(eye,2),'F':(eye,6),'k':('#17161a',1),'K':('#17161a',1),'L':('#c23b4a',3),'l':('#c23b4a',2),'g':(trim,3),'G':(trim,4),'n':(trim,1),'e':(eye,3,40)}
    if kind=='visor2': m['F']=(eye,6,15); m['E']=(eye,5,20)
    if kind=='gasmask': m['E']=(eye,4,30); m['F']=(eye,6,15)
    stamp(o,F_[kind],m,(w-8)//2,h-8)
pix.d_face=d_face; pix.DEC['face']=d_face
def d_suit(o,w,h,r,shirt,tie,lap,kerchief=None):
    c=w//2
    for y in range(0,min(h,8)):
        k=max(0,3-y//2); rect(o,c-k,y,2*k,1,shirt,4); 
        P(o,y,c-k-1,lap,4 if y<5 else 2); P(o,y,c+k,lap,2)
    if tie: [rect(o,c-1,y,2,1,tie,(4,3,3,2,3,2,3)[min(y,6)]) for y in range(0,min(7,h))]
    for y in(8,10): P(o,y,c,'#d8b45a' if not tie else lap,5 if not tie else 1)
    [P(o,y,c-1,lap,1) for y in range(7,h)]
    if kerchief: rect(o,c+2,3,2,1,kerchief,5)
    if h>10: rect(o,1,9,2,1,lap,1); rect(o,w-3,9,2,1,lap,1)
def d_shirt(o,w,h,r,c,btn='#f2efe6'): 
    m=w//2; [P(o,0,x,c,5) for x in(m-2,m-1,m,m+1)]; P(o,1,m-2,c,5); P(o,1,m+1,c,5); [P(o,y,m,c,1) for y in range(1,h)]; [P(o,y,m-1,btn,5) for y in range(2,h,3)]
def d_hood(o,w,h,r,c,cord='#e9e6de'): m=w//2; rect(o,m-2,0,4,1,c,1); [P(o,y,m,c,1) for y in range(1,h)]; [P(o,y,m-2,cord,4) for y in range(1,5)]; [P(o,y,m+1,cord,4) for y in range(1,4)]; rect(o,1,h-4,w-2,1,c,5); rect(o,1,h-3,1,2,c,2); rect(o,w-2,h-3,1,2,c,2)
def d_print(o,w,h,r,kind,c):
    S={'heart':['.#.#.','#####','#####','.###.','..#..'],'star':['..#..','.###.','#####','.###.','#...#'],'bolt':['..##.','.##..','.####','..##.','.#...'],'skull':['.###.','#####','#.#.#','.###.','.#.#.'],'num':['##..#','.#.##','.#..#','.#..#','###.#'],'smile':['.###.','#.#.#','#####','#.#.#','.###.']}[kind]; stamp(o,S,{'#':(c,4)},(w-5)//2,2)
def d_badge(o,w,h,r,c,met='#e8c04a',tie='#1a1c24'):
    m=w//2; [P(o,0,x,c,5) for x in(m-2,m+1)]; rect(o,m-1,0,2,6,tie,2); [P(o,y,m,c,1) for y in range(6,h)]; rect(o,1,3,2,1,c,1); rect(o,w-3,3,2,1,c,1); rect(o,w-3,4,2,2,met,4); P(o,4,w-3,met,6); rect(o,1,4,2,1,met,3)
def d_tac(o,w,h,r,c,lab=None):
    [rect(o,x,0,1,h-5,c,1) for x in(1,w-2)]; 
    if lab: rect(o,w//2-3,2,6,2,lab,5)
    for x in range(1,w-2,3): rect(o,x,h-5,2,4,c,2); rect(o,x,h-5,2,1,c,5); 
def d_coat(o,w,h,r,c,inner,pen='#3a6ac8'):
    m=w//2; [rect(o,m-1,y,2,1,inner,4-(y>6)) for y in range(h)]; [P(o,y,m-2,c,2) for y in range(h)]; [P(o,y,m+1,c,1) for y in range(h)]; rect(o,1,4,2,1,c,1); P(o,3,1,pen,4); P(o,3,2,'#c23b3b',4); rect(o,1,h-3,2,1,c,1); rect(o,w-3,h-3,2,1,c,1)
def d_zip(o,w,h,r,c,z='#c8ccd0'): m=w//2; [P(o,y,m,z,4 if y%2 else 2) for y in range(h)]; P(o,0,m-2,c,5); P(o,0,m+2,c,5); P(o,1,m-2,c,5); P(o,1,m+2,c,5); rect(o,1,h-4,2,1,z,3); rect(o,w-3,h-4,2,1,z,3)
def d_flower(o,w,h,r,a,b): [stamp(o,['.#.','#+#','.#.'],{'#':(q,4),'+':('#ffe27a',5)},x,y) for x,y,q in((0,1,a),(w-3,3,b),(1,6,b),(w-4,8,a))]; [P(o,y,w//2,'#f4f0e4',4) for y in range(0,h)]
def d_stripes(o,w,h,r,c): [rect(o,0,y,w,1,c,3) for y in range(1,h,3)]
def d_chain(o,w,h,r,c='#e8b83a'): m=w//2; [P(o,y,x,c,5) for x,y in((m-3,0),(m-3,1),(m-2,2),(m-2,3),(m-1,4),(m,4),(m+1,3),(m+1,2),(m+2,1),(m+2,0))]; rect(o,m-1,5,2,2,c,6)
pix.DEC.update(suit=d_suit,shirt=d_shirt,hood=d_hood,print=d_print,badge=d_badge,tac=d_tac,coat=d_coat,zip=d_zip,flower=d_flower,stripes=d_stripes,chain=d_chain)
for n,f in list(globals().items()):
    if n in('cotton','knit','leather','leg','sleeve','glass_','screen_','metal','wool','hide2','scale2','feather','jelly','tnt','circuit'): setattr(pix,n,f)
