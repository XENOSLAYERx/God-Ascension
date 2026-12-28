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
    def __init__(s,w): s.w=w; s.v=np.zeros((4,A,D,H),np.int32)-1
    def p(s,a,b,n,d='d',h=0):
        if a<0: a+=s.w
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
