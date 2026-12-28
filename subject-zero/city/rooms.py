"""What is inside the houses. A room is drawn once, seen from its door: a runs along the corridor, b goes away from the door, h is the height above the floor.
Directions: d looks to the door, w away from it, l and r to the sides. Every room is kept in the four ways it can lie."""
import numpy as np
from palette import *
A=14; D=16; H=4   # largest room, in blocks; h 3 is the ceiling level of the high ground floor
def fc(ax,side,d):
    if d in 'lr': return ({'l':2,'r':3} if ax==0 else {'l':0,'r':1})[d]
    m=(d=='d')==(side==0); return ((0 if m else 1) if ax==0 else (2 if m else 3))
T={}; W_={}
class Rm:
    def __init__(s,w,a=A,d=D): s.w=w; s.D=d; s.v=np.zeros((4,a,d,H),np.int32)-1
    def p(s,a,b,n,d='d',h=0):
        if a<0: a+=s.w
        if b<0: b+=s.D
        if not(0<=a<s.v.shape[1] and 0<=b<s.v.shape[2]): return s
        for ax in(0,1):
            for side in(0,1):
                if n is None: k=0
                else: k=ID.get('sz:'+n) if 'sz:'+n in ID and n not in MD.FACING else ID[f'sz:{n}[sz:f={fc(ax,side,d)}]']
                s.v[ax*2+side,a,b,h]=k
        return s
    def row(s,a0,a1,b,n,d='d',h=0): [s.p(a,b,n,d,h) for a in range(a0,a1+1)]; return s
    def col(s,a,b0,b1,n,d='d',h=0): [s.p(a,b,n,d,h) for b in range(b0,b1+1)]; return s
    def wall(s,a0,b0,a1,b1,n,h=3): [s.p(a,b,n,'d',k) for a in range(a0,a1+1) for b in range(b0,b1+1) for k in range(h)]; return s
def bath(r,a=6,wl='in_tiles'): r.wall(a-1,0,a-1,3,wl); r.wall(a,3,a+2,3,wl); [r.p(a-1,1,None,'d',h) for h in(0,1)]; r.p(a+2,2,'tub','d').p(a+1,2,'toilet','d').p(a+2,0,'sink','l').p(a+2,0,'mirror','l',1); return r
def make():
    def new(n,w): T[n]=Rm(w); W_[n]=w; return T[n]
    r=bath(new('apt1',9)); r.col(0,1,1,'fridge','r').p(0,2,'kitchen','r').p(0,3,'stove','r').p(0,4,'sink','r').p(0,0,'boxes').p(3,3,'table_set').p(2,3,'chair','r').p(4,3,'chair','l').p(0,7,'tvset','r').p(3,7,'sofa','l').p(3,8,'sofa','l').p(1,7,'rug').p(1,8,'rug').p(2,7,'rug').p(8,5,'bed_h','l').p(7,5,'bed_f','l').p(8,7,'wardrobe','l').p(8,8,'dresser','l').p(0,10,'plant').p(8,10,'floor_lamp').p(5,10,'bookcase','d').p(0,5,'art1','r',1).p(8,4,'art2','l',1)
    r=bath(new('apt2',9)); r.p(0,1,'wardrobe','r').p(0,3,'kitchen','r').p(0,4,'sink','r').p(0,5,'stove','r').p(0,6,'fridge','r').p(4,6,'table_round').p(3,6,'chair','r').p(5,6,'chair','l').p(8,5,'sofa_r','l').p(8,6,'sofa_r','l').p(8,8,'bookcase','l').p(6,5,'rug').p(6,6,'rug').p(0,9,'bed_h','r').p(1,9,'bed_f','r').p(0,8,'floor_lamp').p(5,9,'tvset','d').p(8,10,'plant').p(0,10,'dresser','r').p(8,6,'art2','l',1).p(0,9,'art1','r',1)
    r=bath(new('apt3',9)); r.p(0,0,'fridge','r').p(0,1,'stove','r').p(0,2,'sink','r').p(0,3,'kitchen','r').p(3,6,'table_set').p(3,5,'chair','w').p(3,7,'chair','d').p(8,5,'desk','l').p(7,5,'ochair','r').p(8,7,'bunk','l').p(8,8,'plant').p(0,6,'piano','r').p(1,9,'armchair','w').p(3,10,'floor_lamp').p(0,8,'bookcase','r').p(0,9,'bookcase','r').p(6,9,'rug').p(8,10,'dresser','l').p(8,8,'art1','l',1).p(0,5,'art2','r',1)
    r=new('hotel',5); r.p(0,0,'wardrobe','r').p(0,3,'bed_h','r').p(1,3,'bed_f','r').p(0,2,'dresser','r').p(4,3,'tvset','l').p(4,5,'desk','l').p(3,5,'ochair','r').p(0,6,'armchair','r').p(0,7,'plant').p(0,3,'art1','r',1).p(4,1,'mirror','l',1).p(4,1,'dresser','l').p(2,8,'floor_lamp')
    r=new('hall',9); [r.row(1,7,b,'sdesk','d') for b in(3,5,7)]; [r.p(a,b,'chair','d') for a in(1,3,5,7) for b in(4,6,8)]; [r.p(a,b,None) for a in(2,4,6) for b in(3,5,7)]; r.row(3,5,0,'blackboard','w',1).p(7,1,'desk','w').p(0,8,'bookcase','r').p(0,9,'bookcase','r')
    r=new('ward',7); [r.p(0,b,'hbed_h','r').p(1,b,'hbed_f','r').p(0,b+1,'monitor','r') for b in(1,4,7)]; r.p(6,1,'sink','l').p(6,2,'cabinet','l').p(6,4,'chair','l').p(6,6,'desk','l').p(5,6,'ochair','r').p(6,8,'plant')
    r=new('off1',13); [r.p(a,b,'desk',d).p(a,b+(1 if d=='w' else -1),'ochair','d' if d=='w' else 'w') for a in(1,2,4,5,8,9,11,12) for b,d in((3,'d'),(4,'w'),(8,'d'),(9,'w'))]; r.p(0,0,'plant').p(6,0,'copier','w').p(12,0,'cooler','w').p(0,6,'cabinet','r').p(12,6,'cabinet','l').p(6,6,'plant')
    for a in(1,2,4,5,8,9,11,12): [r.p(a,b,'desk',d) for b,d in((3,'d'),(4,'w'),(8,'d'),(9,'w'))]; [r.p(a,b,'ochair',d) for b,d in((2,'w'),(5,'d'),(7,'w'),(10,'d'))]
    r=new('off2',13); r.wall(6,0,6,5,'in_white').wall(0,6,5,6,'in_white'); [r.p(4,6,None,'d',h) for h in(0,1)]; [r.p(a,3,'meet') for a in(1,2,3,4)]; [r.p(a,2,'ochair','w').p(a,4,'ochair','d') for a in(1,2,3,4)]; r.row(2,3,0,'board','w',1); r.row(8,9,1,'sofa','w').p(8,3,'table_round').p(12,1,'coffeem','l',1).p(12,1,'counter','l').p(12,2,'fridge','l').p(12,3,'cooler','l').p(9,8,'desk','d').p(9,9,'ochair','d').p(11,8,'chair','w').p(12,9,'bookcase','l').p(12,8,'plant').p(1,8,'desk','r').p(2,8,'ochair','l').p(1,10,'cabinet','r').p(3,9,'plant').p(0,2,'art2','r',1)
    r=new('off3',13); [r.col(a,2,7,'server','l' if a%4 else 'r') for a in(2,4,8,10)]; r.p(6,2,'desk','d').p(6,3,'ochair','d').p(12,1,'cabinet','l').p(0,9,'crates').p(6,9,'desk','w').p(6,8,'ochair','w')
    r=new('loft1',13); [r.p(a,b,'crates' if (a+b)%2 else 'boxes') for a,b in((0,2),(0,3),(1,3),(0,7),(1,8),(0,9),(12,2),(12,3),(11,8),(12,8),(12,9))]; [r.p(a,b,'boxes','d',1) for a,b in((0,3),(12,8))]; r.p(5,4,'table').p(6,4,'table').p(7,4,'table').p(5,3,'stool').p(7,5,'stool').p(4,8,'barrel').p(8,8,'barrel').p(6,8,'mannequin','d').p(9,1,'cabinet','w')
    r=new('loft2',13); r.p(1,2,'art1','r',1).p(0,4,'art1','r',1).p(0,6,'art2','r',1).p(12,3,'art2','l',1).p(12,6,'art1','l',1).p(4,4,'sofa_r','w').p(5,4,'sofa_r','w').p(4,6,'rug').p(5,6,'rug').p(5,7,'table_round').p(9,3,'piano','l').p(10,8,'mannequin','d').p(8,8,'guitar','d').p(2,9,'plant').p(11,1,'floor_lamp').p(1,1,'bookcase','w').p(2,1,'bookcase','w')
    r=new('store',9); [r.p(a,b,'crates' if (a*3+b)%3 else 'boxes') for a in(0,1,7,8) for b in range(1,10)]; [r.p(a,b,'boxes','d',1) for a in(0,8) for b in(2,5,6,9)]; r.p(4,4,'barrel').p(4,7,'barrel')
    # the ground floor. Shops are nine wide, their door is at a 6 and 7, b 0 stands right behind the window
    def shop(n): r=new(n,9); return r
    r=shop('PIZZA'); r.row(0,4,7,'counter','d').p(1,7,'till','d',1).p(3,7,'glasscase','d').p(4,7,'glasscase','d').p(1,10,'oven','d').p(2,10,'oven','d').p(4,10,'kitchen','d').p(5,10,'fridge','d'); [r.p(a,b,'table_round').p(a,b+1,'stool') for a,b in((1,1),(4,1),(1,4))]; r.p(8,4,'coldcase','l').p(8,5,'coldcase','l').row(1,3,10,'board','d',1)
    r=shop('DELI'); r.col(1,1,5,'shelf_a','l').col(4,1,5,'shelf_b','l').row(0,4,8,'counter','d').p(0,8,'till','d',1).p(2,8,'cakecase','d').p(3,8,'cakecase','d').col(8,2,7,'coldcase','l').p(1,10,'coffeem','d',1).p(1,10,'kitchen','d').p(2,10,'kitchen','d').p(3,10,'oven','d')
    r=shop('GROCERY'); r.row(0,4,0,'fruitbin','d').col(1,3,8,'shelf_a','l').col(4,3,8,'shelf_c','l').col(8,3,9,'coldcase','l').p(6,9,'register','d').p(6,9,'till','d',1).p(5,9,'counter','d')
    r=shop('BANK'); r.row(0,5,7,'counter','d'); [r.p(a,7,'till','w',1).p(a,8,'ochair','d') for a in(1,3,5)]; r.p(0,1,'atm','r').p(0,2,'atm','r').p(8,2,'atm','l').p(4,10,'vaultd','d').p(3,3,'rail').p(4,3,'rail').p(1,10,'cabinet','d').p(8,5,'desk','l').p(7,5,'chair','r').p(8,9,'plant')
    r=shop('HOTEL'); r.row(1,4,7,'reception','d').p(2,7,'till','w',1).p(0,2,'sofa','r').p(0,3,'sofa','r').p(2,2,'table_round').p(8,4,'plant').p(4,1,'plant').row(1,4,10,'mailb','d',1).p(8,8,'armchair','l').p(2,3,'rug').p(3,3,'rug').p(3,4,'chandelier','d',3)
    r=shop('PHARMA'); r.col(1,2,6,'shelf_b','l').col(4,2,6,'shelf_b','l').row(0,4,8,'counter','d').p(2,8,'till','w',1).row(0,4,10,'shelf_c','d').col(8,3,7,'shelf_a','l')
    r=shop('CAFE'); r.row(0,3,7,'counter','d').p(1,7,'cakecase','d').p(2,7,'cakecase','d').p(0,7,'till','w',1).p(1,10,'counter','d').p(1,10,'coffeem','d',1).p(2,10,'kitchen','d').p(3,10,'sink','d'); [r.p(a,b,'table_round').p(a-1,b,'chair','r').p(a+1,b,'chair','l') for a,b in((1,1),(4,2),(1,4))]; r.p(8,5,'bookcase','l').p(8,7,'plant').p(8,6,'armchair','l')
    r=shop('BOOKS'); r.col(1,2,7,'bookcase','r').col(4,2,7,'bookcase','l').col(8,3,9,'bookcase','l').p(2,0,'shelf_d','d').p(3,0,'shelf_d','d').p(1,9,'register','d').p(1,9,'till','d',1).p(5,9,'armchair','d').p(4,9,'floor_lamp')
    r=shop('DINER'); [r.p(0,b,'booth','r' if 0 else 'w').p(0,b+1,'table_set').p(0,b+2,'booth','d') for b in(1,4)]; [r.p(4,b,'stool').p(5,b,'counter','l') for b in range(1,8)]; [r.p(4,b,'booth','d') for b in()]; r.p(8,9,'kitchen','d').p(7,9,'stove','d').p(6,9,'fridge','d').p(2,9,'booth','d').p(2,8,'table_set').p(5,3,'till','r',1)
    for b in range(1,8): r.p(5,b,None); r.p(4,b,None)
    [r.p(2,b,'stool').p(3,b,'counter','l') for b in range(2,8)]; r.p(3,4,'till','r',1).p(4,9,'stove','d').p(5,9,'fridge','d').p(3,9,'kitchen','d')
    r=shop('GYM'); [r.p(a,1,'tread','d') for a in(0,1,2,3,4)]; r.p(1,4,'bench_p','d').p(3,4,'bench_p','d').p(1,7,'bench_p','d').p(3,7,'bench_p','d').p(8,4,'cooler','l').col(8,5,8,'mirror','l',1).p(5,9,'barrel').p(0,9,'cabinet','r')
    r=shop('BAR'); r.col(2,3,8,'counter','r').col(0,3,8,'barback','r'); r.col(0,3,8,'barback','r',1); [r.p(3,b,'stool') for b in(3,5,7)]; [r.p(8,b,'booth','w').p(8,b+1,'table_round').p(8,b+2,'booth','d') for b in(3,6)]; r.p(5,9,'piano','d').p(1,0,'table_round').p(2,0,'stool').p(2,8,'till','l',1)
    r=shop('NAILS'); [r.p(1,b,'desk','r').p(2,b,'ochair','l').p(4,b,'armchair','l') for b in(1,3,5,7)]; r.p(1,9,'register','d').p(1,9,'till','d',1).col(8,3,7,'mirror','l',1).p(8,8,'plant')
    r=shop('LAUNDRY'); r.col(0,1,9,'washerm','r').col(0,1,9,'washerm','r',1).col(8,3,9,'washerm','l'); r.col(4,3,6,'table').p(3,8,'chair','d').p(4,8,'chair','d').p(5,8,'chair','d')
    r=shop('PAWN'); r.row(0,4,6,'glasscase','d').p(2,6,'till','d',1).row(0,4,9,'shelf_e','d').p(0,2,'guitar','r').p(0,3,'tvset','r').p(8,4,'shelf_f','l').p(8,5,'shelf_e','l').p(0,1,'piano','r').p(1,9,'art1','d',2)
    r=shop('MUSIC'); [r.p(0,b,'guitar','r') for b in(1,2,3,4)]; r.p(3,3,'piano','d').p(4,3,'piano','d').p(3,4,'chair','d').col(8,3,7,'shelf_d','l').p(1,8,'register','d').p(1,8,'till','d',1).p(3,8,'counter','d')
    r=shop('TOYS'); r.col(1,1,6,'shelf_f','l').col(4,1,6,'shelf_f','l').col(8,3,8,'shelf_f','l').p(2,8,'register','d').p(2,8,'till','d',1).p(3,8,'counter','d')
    r=shop('GUNS'); r.row(0,5,6,'glasscase','d').p(1,6,'till','d',1).row(0,5,9,'gunwall','d').row(0,5,9,'gunwall','d',1).p(8,4,'cabinet','l').p(8,5,'crates').p(0,2,'mannequin','r').p(2,2,'boxes')
    r=shop('CLOTHES'); [r.p(a,b,'rackc') for a in(1,2,4,5) for b in(3,5)]; r.p(1,0,'mannequin','d').p(3,0,'mannequin','d').col(8,3,6,'shelf_e','l').p(2,8,'register','d').p(2,8,'till','d',1).p(5,9,'mirror','d',0)
    r=new('lobby',9); r.p(0,5,'reception','r').p(0,6,'reception','r').p(0,5,'till','l',1).p(8,3,'sofa','l').p(8,4,'sofa','l').p(8,6,'plant').p(0,2,'plant').p(8,2,'plant').col(0,8,9,'mailb','r',1).p(4,3,'chandelier','d',3).p(4,7,'chandelier','d',3).p(8,5,'art1','l',1).col(4,1,9,'rug')
    r=new('lobby2',9); r.p(0,3,'reception','r').p(0,4,'reception','r').p(0,5,'reception','r').p(0,4,'till','l',1).p(8,6,'sofa_r','l').p(8,7,'sofa_r','l').p(0,8,'plant').p(8,9,'plant').p(5,4,'turnstile','d').p(6,4,'turnstile','d').p(8,4,'mapsign','l',1)
    r=new('nave',9); [r.p(a,b,'pew','w') for a in(0,1,2,6,7,8) for b in(3,5,7,9,11,13)]; r.col(4,1,15,'rug').col(3,1,15,'rug').col(5,1,15,'rug')
make(); NAMES=list(T); NI={n:i for i,n in enumerate(NAMES)}; STACK=np.stack([T[n].v for n in NAMES]); WIDTH=np.array([W_[n] for n in NAMES])   # [type, way, a, b, h]

# big shops, laid out for the space there is ----------------------------------------------------------------------------------
_big={}
def big(kind,W,DP,var=0):
    """W wide, DP deep; the door is in the middle of b 0. Everything stands along ways you can walk."""
    k=(kind,W,DP,var%3)
    if k in _big: return _big[k]
    r=Rm(W,W,DP); m=W//2; L,Z=W-1,DP-1; door=(m-1,m); p,row,col=r.p,r.row,r.col; way=lambda a: a in door; ok=lambda a,b:0<=a<W and 0<=b<DP
    def aisles(sh,b0,b1,step=3,skip=()):   # shelves with their ends to the door
        i=0
        for a in range(2,W-2,step):
            if way(a) or a in skip: continue
            for b in range(b0,b1+1): p(a,b,sh[(i+(b-b0)//4)%len(sh)],'l'); 
            i+=1
    def sides(L_,R_,b0,b1,h=0): 
        for b in range(b0,b1+1): L_ and p(0,b,L_[(b-b0)%len(L_)],'r',h); R_ and p(L,b,R_[(b-b0)%len(R_)],'l',h)
    def tables(b0,b1,t='table_set',c='chair',a0=0,a1=None):
        for b in range(b0+1,b1,3):
            for a in range(a0+1,(a1 or L),4):
                if way(a) or way(a+1) or a+1>L: continue
                p(a,b,t); p(a-1,b,c,'r'); p(a+1,b,c,'l')
    def counter(b,a0,a1,tops,mt='counter'): 
        for a in range(a0,a1+1): p(a,b,mt,'d')
        for a,n in tops.items(): ok(a0+a,b) and a0+a<=a1 and p(a0+a,b,n,'d',1)
    def backline(L_,h=0): [p(a,Z,L_[a%len(L_)],'d',h) for a in range(W)]
    def hang(n='chandelier',bs=None): [p(a,b,n,'d',3) for b in (bs or range(3,DP-1,5)) for a in(W//4,W-1-W//4)]
    if kind in('GROCERY','DELI'):
        aisles(['shelf_a','shelf_b','shelf_c'],3,DP-4); sides(None,['coldcase'],3,DP-3); sides(['coldcase' if kind=='GROCERY' else 'shelf_c'],None,4,DP-3); [p(a,0,'fruitbin','d') for a in range(1,L) if not way(a)]; [p(a,1,'fruitbin','w') for a in range(1,m-2)]; counter(Z-1,1,L-2,{1:'till',3:'cakecase',5:'coffeem',7:'cakecase',9:'till'}); [p(a,Z-1,'cakecase','d') for a in range(2,L-2,3)]; backline(['oven','kitchen','shelf_c','fridge','kitchen']); row(m+2,L-1,2,'counter','d'); p(m+3,2,'till','d',1); p(L-1,2,'till','d',1)
    elif kind=='PHARMA': aisles(['shelf_b','shelf_b','shelf_c'],2,DP-5); sides(['shelf_a'],['shelf_b'],2,DP-4); counter(Z-2,0,L,{2:'till',W//2:'till',L-2:'till'}); backline(['shelf_c','shelf_b']); backline(['shelf_c'],1); [p(a,Z-4,'chair','w') for a in range(1,4)]; p(0,0,'plant').p(L,0,'coldcase','l').p(L,1,'coldcase','l')
    elif kind=='BOOKS':
        aisles(['bookcase'],4,DP-3,4); sides(['bookcase'],['bookcase'],1,DP-1); sides(['bookcase'],['bookcase'],3,DP-1,1); backline(['bookcase']); backline(['bookcase'],1); p(m-3,1,'table').p(m-3,1,'shelf_d','d',1) if m>4 else None; p(m+2,1,'register','w').p(m+2,1,'till','w',1).p(m+3,1,'counter','w'); p(1,2,'armchair','r').p(1,3,'floor_lamp').p(1,Z-1,'armchair','r').p(2,Z-1,'rug').p(L-1,Z-1,'armchair','l').p(L-2,Z-1,'table_round'); hang('chandelier',[DP//2])
    elif kind=='TOYS':
        aisles(['shelf_f'],3,DP-4); sides(['shelf_f'],['shelf_f'],1,DP-2); backline(['shelf_f']); backline(['shelf_f'],1); counter(1,m+2,L-1,{0:'till',2:'till'},'register'); p(m-3,1,'table').p(m-3,1,'plant','d',1).p(1,1,'rug').p(2,1,'rug').p(1,2,'rug').p(2,2,'armchair','w'); [p(a,0,'boxes') for a in(1,2,L-1)]
    elif kind=='MUSIC':
        aisles(['shelf_d'],5,DP-4,4); sides(['guitar'],['guitar'],1,DP-3); sides(['guitar'],None,2,DP-4,1); p(m-3,2,'piano','d').p(m-4,2,'piano','d').p(m-3,3,'chair','d').p(m+3,2,'piano','l').p(m+3,3,'rug'); counter(Z-1,1,L-1,{2:'till',W-5:'till'}); backline(['shelf_d','guitar']); [p(a,0,'boxes') for a in(1,L-1)]
    elif kind=='PIZZA':
        tables(1,DP-6,'table_set','chair'); counter(Z-3,0,L-2,{1:'till',L-4:'till'}); [p(a,Z-3,'glasscase','d') for a in range(2,L-4)]; [p(a,Z-4,'stool') for a in range(1,L-2,2)]; [p(a,Z,'oven' if a%4<2 else 'kitchen','d') for a in range(L)]; [p(a,Z,'board','d',1) for a in range(1,L,2)]; sides(None,['coldcase'],DP-6,DP-4); sides(['art1','art2'],None,1,DP-6,1); [p(a,0,'plant') for a in(0,L)]; p(m-1,Z-2,'boxes'); hang('clight',range(2,DP-4,4))
    elif kind=='CAFE':
        tables(0,DP-6,'table_round','chair'); counter(Z-3,0,L-3,{0:'till',2:'coffeem',4:'coffeem',L-4:'till'}); [p(a,Z-3,'cakecase','d') for a in(1,3,5,6) if a<L-3]; backline(['kitchen','sink','shelf_c','oven','fridge']); [p(a,Z,'board','d',1) for a in range(0,W,2)]; [p(L,b,'bookcase','l') for b in range(1,DP-6)]; [p(L-1,b,'armchair','l') for b in range(1,DP-7,3)]; [p(L-2,b,'rug') for b in range(1,DP-7,3)]; [p(0,b,'art1' if b%4 else 'art2','r',1) for b in range(1,DP-6,2)]; p(0,Z-4,'plant').p(L,Z-4,'plant').p(0,0,'plant'); hang()
    elif kind=='DINER':
        for b in range(1,DP-6,3): p(0,b,'booth','w').p(0,b+1,'table_set').p(0,b+2,'booth','d').p(1,b,'booth','w').p(1,b+1,'table_set').p(1,b+2,'booth','d'); p(L,b,'booth','w').p(L,b+1,'table_set').p(L,b+2,'booth','d'); p(L-1,b,'booth','w').p(L-1,b+1,'table_set').p(L-1,b+2,'booth','d')
        [p(a,b,'table_set') for b in range(3,DP-7,4) for a in(4,L-4) if not way(a)]; [p(a-1,b,'chair','r').p(a+1,b,'chair','l') for b in range(3,DP-7,4) for a in(4,L-4) if not way(a)]; counter(Z-3,1,L-1,{1:'till',3:'cakecase' if 0 else 'coffeem',W-6:'till'}); [p(a,Z-4,'stool') for a in range(1,L,2)]; backline(['stove','kitchen','fridge','sink','stove','kitchen','shelf_c']); [p(a,Z,'board','d',1) for a in range(1,W,3)]; sides(['art2','art1'],['art1','art2'],1,DP-6,1); hang('clight',range(2,DP-4,4))
    elif kind=='BAR':
        [p(2,b,'counter','r') for b in range(2,DP-3)]; [p(0,b,'barback','r').p(0,b,'barback','r',1) for b in range(2,DP-3)]; [p(3,b,'stool') for b in range(2,DP-3,2)]; p(2,4,'till','l',1).p(2,8,'till','l',1); [p(L,b,'booth','w').p(L,b+1,'table_round').p(L,b+2,'booth','d') for b in range(1,DP-4,3)]; [p(L-1,b,'booth','w').p(L-1,b+1,'table_round').p(L-1,b+2,'booth','d') for b in range(1,DP-4,3)]; tables(1,DP-5,'table_round','stool',5,L-3); p(m,Z,'piano','d').p(m,Z-1,'stool').p(m+2,Z,'guitar','d').p(m-2,Z,'barrel').p(1,Z,'barrel').p(L,Z,'cabinet','d'); [p(a,Z,'art1','d',1) for a in(m-1,L-2)]; hang()
    elif kind=='CLOTHES':
        [p(a,b,'rackc') for b in range(3,DP-4,2) for a in range(2,W-2) if a%4 in(2,3) and not way(a)]; [p(a,0,'mannequin','d') for a in range(1,W-1,2) if not way(a)]; sides(['shelf_e'],['wardrobe'],2,DP-4); sides(['mirror'],['mirror'],4,DP-5,1) if 0 else None; [p(a,Z,'wardrobe','d') if a%3 else p(a,Z,'mirror','d') for a in range(W)]; counter(Z-2,m-3,m+2,{1:'till',4:'till'}); p(1,Z-1,'sofa','d').p(2,Z-1,'sofa','d').p(L-1,Z-1,'plant'); hang()
    elif kind=='GYM':
        [p(a,1,'tread','d') for a in range(1,W-1) if not way(a)]; [p(a,b,'bench_p','d') for b in range(4,DP-3,3) for a in range(2,W-2,2) if not way(a)]; sides(['mirror'],['mirror'],2,DP-3); sides(['mirror'],['mirror'],2,DP-3,1); backline(['cabinet']); [p(a,Z-1,'barrel') for a in(2,4,L-3)]; p(L-1,Z-1,'cooler','l').p(1,Z-1,'bench','w')
    elif kind=='LAUNDRY':
        sides(['washerm'],['washerm'],1,DP-2); sides(['washerm'],['washerm'],1,DP-2,1); [p(a,b,'washerm','l' if a%4==3 else 'r') for b in range(3,DP-4) for a in range(3,W-3) if a%4 in(3,0) and not way(a)]; backline(['shelf_b','cabinet']); [p(a,Z-1,'chair','d') for a in range(3,W-3)]; [p(a,1,'table') for a in range(2,W-2) if not way(a)]
    elif kind=='NAILS':
        [p(1,b,'desk','r').p(2,b,'ochair','l').p(L-1,b,'armchair','r').p(L,b,'mirror','l').p(L,b,'mirror','l',1) for b in range(2,DP-3,2)]; sides(['shelf_b'],None,2,DP-3); sides(['mirror'],None,3,DP-3,1); [p(a,b,'armchair','d') for b in range(4,DP-4,3) for a in(m-3,m+2) if ok(a,b)]; counter(Z-1,m-2,m+2,{1:'till',3:'plant'},'reception'); backline(['shelf_b','plant']); p(L,0,'sofa_r','l').p(L,1,'sofa_r','l').p(0,0,'plant'); hang()
    elif kind=='BANK':
        counter(Z-3,0,L,{2:'till',m:'till',L-2:'till'},'reception'); [p(a,Z-2,'ochair','d') for a in(2,m,L-2)]; [p(a,Z,'vaultd' if a in(m-1,m) else 'cabinet','d') for a in range(W)]; [p(a,Z,'vaultd','d',1) for a in(m-1,m)]; [p(a,b,'rail') for b in range(DP//2-1,DP-5,2) for a in range(3,W-3) if not way(a)]; [p(0,b,'atm','r') for b in range(1,5)]; [p(L-1,b,'desk','l').p(L-2,b,'chair','r').p(L,b,'ochair','l') for b in range(2,DP-6,3)]; p(m-3,1,'plant').p(m+2,1,'plant').p(0,6,'sofa','r').p(0,7,'sofa','r').p(1,6,'rug').p(1,7,'rug'); [p(0,b,'art1','r',1) for b in(6,8)]; hang()
    elif kind=='HOTEL':
        counter(Z-2,m-4 if m>4 else 0,m+3 if m>4 else L,{2:'till',5:'till'},'reception'); backline(['mailb'],1); backline(['cabinet','bookcase'])
        for b in range(2,DP-5,5):
            for a,s in((1,1),(L-1,-1)): p(a,b,'sofa' if s>0 else 'sofa_r','w').p(a+s,b,'sofa' if s>0 else 'sofa_r','w').p(a,b+2,'armchair','d').p(a+s,b+2,'armchair','d').p(a,b+1,'rug').p(a+s,b+1,'table_round').p(a-s,b+1,'plant')
        p(L-1,Z-2,'piano','d').p(L-2,Z-3,'chair','w').p(1,Z-2,'boxes').p(0,Z-3,'boxes'); [p(a,b,'rug') for b in range(0,DP-4) for a in door]; hang()
    elif kind=='PAWN':
        aisles(['shelf_e','shelf_f','shelf_d'],3,DP-6,4); sides(['guitar','tvset'],['shelf_f','cabinet'],1,DP-5); counter(Z-2,0,L,{2:'till',L-2:'till'},'glasscase'); backline(['shelf_e','art1','shelf_f','wardrobe']); [p(a,Z,'art2','d',1) for a in range(1,W,3)]; p(m-3,1,'piano','d').p(m+2,1,'mannequin','d').p(1,0,'armchair','d').p(L-1,0,'floor_lamp')
    elif kind=='GUNS':
        counter(Z-2,0,L,{2:'till',L-3:'till'},'glasscase'); backline(['gunwall']); backline(['gunwall'],1); [p(0,b,'gunwall','r').p(0,b,'gunwall','r',1) for b in range(2,DP-3)]; [p(L,b,'shelf_e' if b%3 else 'cabinet','l') for b in range(1,DP-3)]; [p(a,b,'glasscase','l') for b in range(3,DP-5) for a in(3,W-4) if not way(a)]; [p(a,b,'crates') for a,b in((m-3,1),(m+3,1),(m+3,2))]; p(1,0,'mannequin','d').p(L-1,0,'mannequin','d')
    elif kind in('lobby','lobby2'):
        r1=min(3,m-2); [p(0,b,'reception','r') for b in range(3,7)]; p(0,4,'till','l',1); [p(a,b,'rug') for b in range(0,DP) for a in(m-1,m,m+1)]
        for b in range(1,DP-3,4): p(L,b,'sofa' if kind=='lobby' else 'sofa_r','l').p(L,b+1,'sofa' if kind=='lobby' else 'sofa_r','l').p(L-1,b,'table_round').p(L,b+2,'plant').p(L,b,'art1' if b%8<4 else 'art2','l',1)
        [p(0,b,'mailb','r',1) for b in range(8,DP-2)]; [p(1,b,'bench','w') for b in range(9,DP-2,3)]; p(0,1,'plant').p(0,2,'art2','r',1); kind=='lobby2' and [p(a,DP//2,'turnstile','d') for a in range(2,W-2) if a not in(m-1,m,m+1)]; hang()
    for a in door:   # nothing in the doorway
        for b in(0,1,2): r.v[:,a,b,0:3]=np.where(np.isin(r.v[:,a,b,0:3],[ID['sz:rug']]),r.v[:,a,b,0:3],0)
    _big[k]=r.v; return r.v
