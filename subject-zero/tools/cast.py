"""Everybody in the city, each one dressed by hand: citizens, police, soldiers, Hale and the people around him."""
import figure as F
from figure import Person
C=lambda c,s=0,f=1:('cloth',c,s,f); L=lambda c:('leather',c); D=lambda c:('denim',c); K=lambda c,*a:('knit',c,*a); O=lambda base,*d:('on',base,*d); M=lambda c:('metal',c); G=('gold','#e2ac3a')
S=['#f2c7a0','#dca57a','#b87c50','#80502f','#e8b890','#99633c','#5e3a26','#f3d3b8']; CIT={}; CAST={}
def citizen(f): CIT[f.__name__]=f; return f
def role(f): CAST[f.__name__]=f; return f
def suit(p,c,sh='#f6f4ee',t=None,lap=None,tail=3): p.torso(C(c),O(C(c),('vee',sh,11,4.4),*((('tie',t,11),) if t else ()),('buttons','#d8c8a0',12,1))); p.lapels(C(lap or c)); p.collar(C(sh),1.3); p.sleeves(C(c),cuff=C(sh)); p.tails(C(c,1),tail); return p
def bag(p,c,w=4.6,h=4.4): p.held((4.4,5.4,-3.6),(2,h,7),L(c)); p.held((4.9,9.6,-1.6),(1,1.4,3),L(c)); p.held((4.2,8,-.8),(2.4,.8,1.4),G); return p
def pack(p,c,c2): p.c('bag',(-3.6,15,2.4),(7.2,7.6,3.4),C(c,1)); p.c('bag',(-2.8,15.4,5.6),(5.6,3.6,1.2),C(c2,1)); p.c('bag',(-3.8,21.4,2.2),(7.6,1.8,3.8),C(c2)); p.two('body',(2.4,15.6,-2.9),(1.1,7.8,.7),L('#23211f')); p.two('body',(2.4,23,-2.7),(1.1,.9,5.4),L('#23211f')); return p
@citizen
def banker(n): p=Person(n,S[0],hairc='#4a3222',eye='#3f6a94').hair('swept'); suit(p,'#2c3a5c',t='#b32c36'); p.pants(C('#2c3a5c'),shoe=L('#241713')); return bag(p,'#6a3d22')
@citizen
def lawyer(n): p=Person(n,S[2],True,'#4a3018','#231815',lip='#a82a48').hair('bun'); suit(p,'#7a2a42',tail=4); p.pants(C('#2b2b35'),shoe=L('#1c181c'),heel=1); p.two('head',(3.7,25.8,-.5),(.6,.9,.6),G); return bag(p,'#201d23')
@citizen
def punk(n):
    p=Person(n,S[7],eye='#3aa86a',hairc='#ff3f90',brow='angry',scar=1,stubble=1).hair('mohawk'); p.two('head',(3.2,28.6,-1.6),(.9,2.4,4.6),('hair','#2a1c22')); p.torso(L('#24242b'),O(L('#24242b'),('vee','#c8404e',10,3.4,3),('zipper',))); p.collar(L('#24242b'),2); p.sleeves(L('#24242b'),cuff=M('#8a9098')); p.lr('Arm',(4.4,23,-1.8),(3.2,.9,3.8),L('#24242b')); [p.lr('Arm',(5+i*1.3,23.8,-.5),(.7,1.3,.7),M('#d0d4da')) for i in range(2)]; p.pants(('plaid','#9a2430','#1c1a20','#e8c04a'),shoe=L('#1a181c'),boots=3.6,sole='#23211f').belt('#141216','#c4c8ce'); p.c('waist',(2.6,9.4,-2.8),(1,3.6,.6),M('#c4c8ce')); return p
@citizen
def skater(n):
    p=Person(n,S[1],eye='#4a7a3a',hairc='#8a5a2c',mouth='grin',freckle=1).hair('messy'); o='#e8822c'; p.torso(C(o,1),O(C(o,1),('pocket',o,3,13,12),)); p.c('body',(-3,21.4,2),(6,3,2.8),C(o)); p.two('body',(.5,19.4,-2.95),(.5,3.4,.5),C('#f6f2e8')); p.collar(C(o),1.8); p.sleeves(C(o),cuff=C('#c8661c')); p.pants(D('#4f74a0'),shoe=C('#f2f0ea'),sole='#d23b3b'); p.cap('#28344e',back=True,mark=None); p.c('bag',(-1.6,9.6,3),(3.2,14,1),C('#39b6a8'),(0,0,-28),(0,17,3)); [p.c('bag',(-1.3,y,3.8),(2.6,1.2,1.1),C('#f4e8c8',0,0),(0,0,-28),(0,17,3)) for y in(11,20.6)]; return p
@citizen
def builder(n):
    p=Person(n,S[4],eye='#4a6a7a',hairc='#5a3820',beard='full',build=1.12,brow='thick').hair('short'); p.torso(C('#f07c22'),O(C('#f07c22'),('stripe','#f4f07a',4,2),('stripe','#f4f07a',9,2),('zipper',))); p.sleeves(('plaid','#4f6f94','#28344e'),low=('skin',S[4]),cuff=('plaid','#4f6f94','#28344e')); p.collar(('plaid','#4f6f94','#28344e'),1.4); p.pants(C('#8a7350'),shoe=L('#a8672a'),boots=2.6,sole='#3a2a1c').belt('#6a4422'); p.two('waist',(4,9.6,-1.6),(1.2,3.6,2.8),L('#6a4422')); p.c('hat',(-4.4,30.2,-4.5),(8.8,3.2,9),M('#f4c420')); p.c('hat',(-3.4,33,-3.4),(6.8,1,7),M('#f4c420')); p.c('hat',(-5,29.8,-6),(10,.8,11),M('#f4c420')); p.c('hat',(-.7,33.4,-3.8),(1.4,1.2,7.8),M('#f4c420')); return p
@citizen
def chef(n):
    p=Person(n,S[5],eye='#3a2418',hairc='#241a16',beard='tache',mouth='smile',build=1.14).hair('short'); w='#f4f2ec'; p.torso(C(w),O(C(w),('buttons','#2a2a30',4,4,4,-3),('buttons','#2a2a30',4,4,4,3))); p.collar(C(w),1.6); p.c('body',(-2.4,22.4,-3.1),(4.8,1.5,1),C('#d2342f')); p.sleeves(C(w),cuff=C('#d2342f')); p.pants(('plaid','#5a5e68','#2a2c32'),shoe=L('#1c1a1c')); p.c('waist',(-4,6,-2.9),(8,8.4,.9),C('#fbfaf6',1)); p.c('waist',(-4.7,13,-2.8),(9.4,1,5.6),C('#d8d6ce')); p.c('hat',(-3.9,30.6,-3.9),(7.8,3,7.8),C('#eceae2')); p.c('hat',(-4.8,33.2,-4.6),(9.6,3.4,9.2),C('#fdfcf8')); p.c('hat',(-3.6,36,-3.4),(7.2,1.2,6.8),C('#fdfcf8')); return p
@citizen
def tourist(n):
    p=Person(n,S[7],eye='#3f7ab0',hairc='#c88f4e',mouth='smile',blush=1,build=1.1).hair('short'); p.torso(('print_','#1fa0b4','#ff7a52','#fbe6b8'),O(('print_','#1fa0b4','#ff7a52','#fbe6b8'),('vee',S[7],5,2.4,3),('shirt','#1fa0b4'))); p.collar(('print_','#1fa0b4','#ff7a52','#fbe6b8'),1.3); p.sleeves(('print_','#1fa0b4','#ff7a52','#fbe6b8'),short=True); p.pants(C('#d8c294'),short=1,shoe=L('#9a7248')); p.lr('Shin',(.2,1.8,-1.95),(3.4,2.4,3.9),C('#f6f4ee')); p.brimmed('#ecd9a4','#c8404e',6.4); p.glasses(tint='#2a2c32'); p.c('body',(-2,15.6,-4),(4,2.8,1.8),M('#2c2e34')); p.c('body',(-1,16,-5.2),(2,2,1.4),('lens','#5aa0d8')); p.two('body',(1.4,18.2,-2.9),(.6,5.4,.5),L('#23211f'),(0,0,6),(1.6,18,-2.8)); return p
@citizen
def granny(n):
    p=Person(n,S[0],True,'#5a7a9a','#dcdce2',old=1,lip='#c0707a').hair('bun'); c='#8f6cb0'; p.torso(K(c),O(K(c),('vee','#f0e4f0',12,3,4.6),('buttons','#e8d8a0',12,2))); p.c('body',(-4.7,20.6,-2.9),(9.4,3.2,5.8),K('#efe4d0')); p.c('body',(-1,18.4,-3.4),(2,3,.8),K('#efe4d0')); p.sleeves(K(c),cuff=K('#efe4d0')); p.skirt(('plaid','#6a5a78','#3a3048'),9.6,.7); p.pants(('skin','#d8b098'),shoe=L('#4a3038')); p.glasses('#c89a3a'); return bag(p,'#8a3f4e')
@citizen
def grandpa(n):
    p=Person(n,S[1],eye='#5a6a7a',hairc='#e6e6ea',old=1,beard='full',brow='thick').hair('sides'); c='#6f8050'; p.torso(K(c),O(K(c),('vee','#f2ecdc',11,3.6),('tie','#96402f',9),('buttons','#6a4a2a',12,2))); p.collar(C('#f2ecdc'),1.3); p.sleeves(K(c),cuff=K('#5a683e')); p.pants(C('#6a5844'),shoe=L('#4a2c1e')); p.c('hat',(-4.2,30.2,-4.4),(8.4,2.2,8.4),('plaid','#7a7264','#4a443a')); p.c('hat',(-3.4,30,-6.4),(6.8,.8,3),('plaid','#7a7264','#4a443a'),(8,0,0)); p.c('rightHand',(-6.5,0,-2),(1,11.6,1),('wood','#8a5630')); p.c('rightHand',(-6.7,11.2,-3.6),(1.4,1.2,4),('wood','#8a5630')); return p
@citizen
def jogger(n):
    p=Person(n,S[3],True,'#3a2418','#1c1414',lip='#a04048').hair('pony'); p.torso(C('#ff4f80'),O(C('#ff4f80'),('pic','eleven','#ffffff'))); p.sleeves(('skin',S[3]),short=False); p.lr('Fore',(4,13.4,-1.7),(2.8,1.4,3.5),C('#48e8c4')); p.pants(C('#26282f',0,0),shoe=C('#48e8c4'),sole='#ffffff'); p.lr('Leg',(3.3,6.6,-.6),(.5,6.4,1.2),C('#ff4f80',0,0)); p.c('head',(-4.15,29.9,-4.65),(8.3,1.2,8.8),C('#48e8c4')); p.c('leftArm',(4,19,-2),(3.1,2.4,3.9),M('#23252c')); p.c('leftArm',(6.8,19.3,-1),(.6,1.8,2),('lens','#6ad0ff')); return p
@citizen
def doctor(n):
    p=Person(n,S[2],eye='#2a5a4a',hairc='#2a1e18',mouth='smile').hair('quiff'); t='#3f9896'; w='#f6f7f7'; p.torso(C(w),O(C(w),('vee',t,14,3.8,3.2),('pocket',w,2,8,4))); p.collar(C(w),1.6); p.lapels(C(w)); p.sleeves(C(w)); p.tails(C(w,1),8); p.pants(C(t),shoe=C('#eef0f2')); p.two('body',(1,18.4,-3.35),(.6,5,.5),L('#23262c')); p.c('body',(-1.8,17.2,-3.5),(1.4,1.4,.7),M('#c8ccd2')); p.glasses(); p.held((4.2,6.4,-4.4),(3.4,6,.6),('wood','#b8864e')); p.held((4.5,6.7,-4.7),(2.8,5.2,.4),O(C('#fbfbf8',0,0),('number','#8a8f98'))); return p
@citizen
def cabbie(n):
    p=Person(n,S[5],eye='#3a2418',hairc='#1c1614',beard='tache',stubble=1,build=1.1).hair('short'); c='#8a5228'; p.torso(L(c),O(L(c),('vee','#f2ede0',8,2.8),('zipper','#e2ac3a'),('pocket',c,3,8,4))); p.collar(('fur','#efe2c4'),2); p.sleeves(L(c),cuff=K('#5a3418')); p.pants(D('#40526e'),shoe=L('#2a1c16')); p.cap('#f4bc14','#23211f','#23211f'); [p.c('hat',(-4.2+i*2.1,30.35,-4.2),(1.05,.8,8.5),C('#23211f',0,0)) for i in range(4)]; return p
@citizen
def painter(n):
    p=Person(n,S[0],True,'#3a8a5a','#c8501e',freckle=1).hair('wavy'); p.torso(K('#f2ede2','#2f4270',6)); p.sleeves(K('#f2ede2','#2f4270',6)); p.pants(D('#4f6a9a'),shoe=C('#d8c8a0')); p.c('body',(-3.2,15,-3.6),(6.4,6.4,.6),('print_','#dccba4','#e2483a','#3a8ad8')); p.c('waist',(-3.8,7,-2.9),(7.6,8,.7),('print_','#dccba4','#e2483a','#3a8ad8')); p.two('body',(1.8,21,-3.1),(1,3,.7),C('#dccba4')); p.c('hat',(-4.8,31.4,-4),(9.6,1.8,8.6),C('#c8283a'),(0,0,-9),(0,32,0)); p.c('hat',(-.4,33.2,-.4),(.8,1.2,.8),C('#c8283a')); p.c('rightHand',(-6.2,10.4,-5),(.6,.6,6),('wood','#c89858')); p.c('rightHand',(-6.4,10.2,-6.4),(1,1,1.6),C('#e2483a')); return p
@citizen
def courier(n):
    p=Person(n,S[4],eye='#4a6a3a',hairc='#3a2a1c',mouth='smile').hair('short'); c='#76502a'; p.torso(C(c),O(C(c),('shirt',c,'#e8b83e'),('pocket',c,2,6,4),('pic','star','#e8b83e') if 0 else ('pocket',c,12,6,4))); p.collar(C(c),1.3); p.sleeves(C(c),short=True,cuff=None); p.pants(C(c),shoe=L('#2a1e18')).belt('#2a1c14'); p.cap(c,'#4a3018','#e8b83e'); p.held((2.4,8.6,-8),(7.4,6,6.8),C('#cfa164',0,0)); p.held((5.4,8.5,-8.2),(1.4,6.2,7.2),C('#eed9a8',0,0)); return p
@citizen
def diva(n):
    p=Person(n,S[0],True,'#3f8ac8','#f2d678',lip='#d0203c').hair('long'); w='#f6f0e6'; p.torso(C('#1e1c26'),O(C('#1e1c26'),('vee',S[0],7,4,3.4))); p.c('body',(-5.6,20.8,-3.2),(11.2,3.4,6.6),('fur',w)); p.two('body',(1.6,15,-3.4),(3.2,6.4,1.6),('fur',w)); p.sleeves(('fur',w),hand=C('#1e1c26'),puff=1); p.tails(('fur',w),7.6,True,.4); p.pants(('skin',S[0]),shoe=L('#d0203c'),heel=1,sole='#a01830'); p.skirt(C('#1e1c26'),5,.3); p.brimmed('#1e1c26','#e8c04a',7.4,2.6); p.glasses(tint='#1c1a1e'); p.two('head',(3.6,24.6,-.4),(.5,1.8,.5),('glow','#c8f4ff')); return p
@citizen
def rapper(n):
    p=Person(n,S[6],eye='#3a2418',hairc='#141012',beard='goatee',build=1.12).hair('buzz'); c='#6a2fa4'; p.torso(C(c),O(C(c),('vee','#f4f2ec',6,3),('chain',),('zipper','#e8c04a'))); p.collar(C(c),2.2); p.sleeves(C(c),cuff=K('#4a1f78')); p.lr('Arm',(7.2,17.6,-.8),(.5,5.6,1.6),C('#f4f2ec',0,0)); p.pants(C(c),shoe=C('#f4f2ec'),sole='#e8c04a'); p.lr('Leg',(3.7,6.6,-.8),(.5,6.4,1.6),C('#f4f2ec',0,0)); p.c('hat',(-4.2,30,-4.2),(8.4,3.4,8.4),K('#e8bc3a')); p.c('hat',(-4.4,29.8,-4.4),(8.8,1.6,8.8),K('#c8922a')); p.glasses(tint='#c8963a'); return p
@citizen
def student(n):
    p=Person(n,S[2],eye='#4a3018',hairc='#2a1c18',mouth='smile').hair('afro'); p.torso(K('#3f8a64'),O(K('#3f8a64'),('pic','apple','#f2e4b8'))); p.sleeves(K('#3f8a64'),cuff=K('#2c6a4a')); p.pants(D('#5f7298'),shoe=C('#c8404e'),sole='#ffffff'); p.c('body',(-3.2,22.4,-2.9),(6.4,1.8,5.8),K('#c8404e','#f0c850',6)); p.c('body',(1,16.4,-3.2),(2,6.6,.8),K('#c8404e','#f0c850',6)); p.glasses(); return pack(p,'#3f64a4','#2c4678')
@citizen
def busker(n):
    p=Person(n,S[1],eye='#6a4a2a',hairc='#5a3a24',beard='full').hair('long'); p.torso(('plaid','#a83a30','#3a1c1c'),O(('plaid','#a83a30','#3a1c1c'),('shirt','#a83a30'))); p.two('body',(1.6,14.4,-3.05),(3.3,8.8,1),L('#7a5432')); p.c('body',(-4.8,14.4,1.8),(9.6,8.8,1),L('#7a5432')); p.sleeves(('plaid','#a83a30','#3a1c1c')); p.pants(D('#465878'),shoe=L('#6a4426'),boots=2.6); p.brimmed('#5a4238','#c89a4a',5.8,3); z=(0,0,34); q=(0,16,4); p.c('bag',(-3.4,9,2.9),(6.8,6,2),('wood','#d0883a'),z,q); p.c('bag',(-2.6,14.6,2.9),(5.2,4.4,2),('wood','#d0883a'),z,q); p.c('bag',(-1.1,12,2.4),(2.2,2.2,2.8),C('#23160e',0,0),z,q); p.c('bag',(-.6,18.6,3.2),(1.2,11,1),('wood','#4a2c1a'),z,q); p.c('bag',(-1,29,3.1),(2,2.6,1.2),('wood','#4a2c1a'),z,q); return p
@citizen
def keeper(n):
    p=Person(n,S[3],eye='#3a2418',hairc='#241a18',mouth='grin').hair('short'); p.torso(C('#cfdcec'),O(C('#cfdcec'),('shirt','#cfdcec'))); p.collar(C('#cfdcec'),1.3); p.sleeves(C('#cfdcec'),low=('skin',S[3]),cuff=C('#cfdcec')); p.pants(C('#343a48'),shoe=L('#2a2224')); g='#2f7a50'; p.c('body',(-3.4,14.6,-3),(6.8,6.6,.7),O(C(g),('pocket','#f4f0e4',4,4,6))); p.two('body',(1.8,21,-2.9),(1,2.8,.7),C(g)); p.c('waist',(-4,6.4,-2.8),(8,8.4,.8),C(g,1)); p.c('waist',(-4.6,13.2,-2.7),(9.2,.9,5.4),C(g)); return p
@citizen
def mime(n):
    p=Person(n,'#f8f6f2',eye='#23232a',hairc='#1a1a1e',brow='sad',lip='#d02838',fem=True); p.fem=True; p.hair('bob'); p.torso(K('#f6f4f0','#1e1e26',6)); p.sleeves(K('#f6f4f0','#1e1e26',6),hand=C('#ffffff',0,0)); p.pants(C('#1e1e26'),shoe=L('#1a1a1e')); p.two('body',(1.6,14.4,-2.95),(1,8.8,.5),C('#d02838')); p.c('hat',(-4.4,31.4,-4),(8.8,1.8,8.4),C('#1e1e26'),(0,0,8),(0,32,0)); p.two('head',(1.4,24.9,-3.95),(.7,1.2,.3),C('#1e1e26',0,0)); return p
@citizen
def gamer(n):
    p=Person(n,S[4],True,'#3a6ac8','#3cc4ea',lip='#e0609a').hair('bob'); c='#2c2c3a'; p.torso(C(c),O(C(c),('pic','cat','#4af0ff'))); p.c('body',(-3,21.6,2),(6,2.6,2.4),C(c)); p.collar(C(c),1.6); p.sleeves(C(c),cuff=C('#f04c9e')); p.pants(C('#3c3c48'),shoe=C('#f04c9e'),sole='#ffffff'); p.skirt(('plaid','#f04c9e','#2c2c3a'),4.6,.9); p.c('hat',(-4.5,32.4,-.8),(9,1.1,1.8),M('#f04c9e')); p.two('hat',(4,26.6,-1.8),(1.3,4,3.8),M('#26282f')); p.two('hat',(5.2,27.4,-1),(.5,2.4,2.2),('glow','#4af0ff')); p.two('hat',(1.6,33.2,-.6),(2.4,2.4,1.2),M('#f04c9e'),(0,0,-10),(3,33,0)); return p
# those with a job in this story ---------------------------------------------------------------------------------------------
def gun(p,kind):
    c=lambda o,s,mt,r=None:p.c('rightHand',o,s,mt,r); d,g=M('#2a2c32'),M('#5c626c'); x,y=-5.9,10.6
    if kind=='pistol': c((x-.6,y-1,-1.6),(1.2,2.4,1.8),d); c((x-.7,y-4.4,-2.6),(1.4,4.8,1.6),g)
    if kind=='rifle': c((x-.8,y-6,-2.6),(1.6,11,2.4),d); c((x-.45,y-12.6,-2),(.9,7,.9),g); c((x-.7,y-2.4,-5.4),(1.4,2,3.4),d,(16,0,0)); c((x-.8,y+3.6,-2.2),(1.6,4,2.6),d); c((x-.4,y-2.4,-.4),(.8,3.6,1.2),g); c((x-.6,y-13.6,-2.15),(1.2,1.6,1.2),d)
    if kind=='minigun': [c((x+a,y-15,-2.4+b),(1.3,12,1.3),g) for a,b in((-1.5,-1.5),(.2,-1.5),(-1.5,.2),(.2,.2))]; c((x-2.6,y-4,-4.8),(5.2,7,5.6),d); c((x-2.1,y-12.4,-4.3),(4.2,1.3,4.2),G); c((x-2.1,y-7,-4.3),(4.2,1,4.2),d); c((x+1.6,y-2,-2),(3,5,4),M('#5a6440'))
    return p
def vest(p,c,front,c2=None): w=4.9*p.b; p.c('body',(-w,15,-3.1),(2*w,8,6.2),O(C(c),*front)); p.two('body',(1.6,22.6,-2.9),(2,1.4,5.8),C(c)); return p
def pads(p,c): p.lr('Shin',(.0,5.2,-2.6),(3.8,2.4,1.4),M(c)); p.lr('Fore',(4.2,16,-.6),(3.4,2.2,2.8),M(c)); return p
def helmet(p,c,rail=None): p.c('hat',(-4.4,30,-4.5),(8.8,3,9),M(c)); p.c('hat',(-3.6,32.8,-3.6),(7.2,1,7.4),M(c)); p.two('hat',(3.7,26.6,-1.6),(1.1,3.8,4),M(c)); p.c('hat',(-4.2,27.4,2.6),(8.4,3,2),M(c)); rail and p.c('hat',(-.8,31,-5),(1.6,1.4,.9),M(rail)); return p
@role
def cop(n):
    p=Person(n,S[1],eye='#3f6a94',hairc='#4a3222',build=1.06,stubble=1).hair('short'); c='#2f4d84'; p.torso(C(c),O(C(c),('shirt',c,'#e8bc3e'),('badge',),('pocket',c,2,8,5))); p.collar(C(c),1.4); p.c('body',(-.7,16.6,-2.9),(1.4,6.6,.6),C('#15171e')); p.sleeves(C(c),cuff=C('#223a66')); p.lr('Arm',(7.2,20,-1.1),(.5,2.2,2.4),G); p.pants(C('#222c44'),shoe=L('#16161a')); p.belt('#16161a','#c8ccd2'); p.two('waist',(4,10.4,-1.4),(1.3,3,2.6),L('#1c1c22')); p.c('waist',(1.4,11.8,-3),(1.8,1.8,.9),L('#1c1c22')); p.c('hat',(-4.6,32,-4.8),(9.2,2.2,9.6),C('#27407a')); p.c('hat',(-4.1,30.6,-4.2),(8.2,1.6,8.4),C('#16161a')); p.c('hat',(-3.4,30.2,-6.4),(6.8,.7,2.8),L('#16161a'),(12,0,0),(0,30.4,-4)); p.c('hat',(-1.1,31.8,-5.3),(2.2,2.2,.7),G); return gun(p,'pistol')
@role
def cop2(n):
    p=Person(n,S[5],True,'#3a2418','#1c1416',lip='#8a3a3e').hair('pony'); c='#2f4d84'; p.torso(C(c),O(C(c),('shirt',c,'#e8bc3e'))); p.collar(C(c),1.3); p.sleeves(C(c),short=True); vest(p,'#1c2540',(('word','#f2f4f8',5,12),('pouches','#141b30',11))); p.pants(C('#222c44'),shoe=L('#16161a'),boots=2.4); p.belt('#16161a','#c8ccd2'); p.two('waist',(3.8,10.4,-1.4),(1.3,3,2.6),L('#1c1c22')); p.cap('#27407a','#16161a','#e2ac3a'); return gun(p,'pistol')
def masked(p,c,slot): p.c('head',(-3.95,24.4,-4.05),(7.9,3,7.9),C(c)); p.c('head',(-3.95,29.2,-4.05),(7.9,3.2,7.9),C(c)); p.two('head',(3.2,27,-3),(.8,2.6,7),C(c)); p.c('head',(-3.95,27,2.6),(7.9,2.6,1.5),C(c)); return p
@role
def swat(n):
    p=Person(n,S[0],eye='#3a5a7a',hairc='#23252c',brow='angry',build=1.12); c='#2b303c'; masked(p,'#1c1f27',0); p.torso(C(c)); p.sleeves(C(c),hand=L('#15161a')); vest(p,'#1d212b',(('word','#f2f4f8',5,12),('pouches','#141720',11))); p.lr('Arm',(4,20.4,-2.4),(3.9,3.4,4.6),M('#343a4a')); p.pants(C(c),shoe=L('#15161a'),boots=3.4,sole='#15161a'); p.belt('#15161a','#5c626c'); pads(p,'#3c4356'); helmet(p,'#232833'); p.c('hat',(-3.9,29.6,-5.2),(7.8,2.4,1.2),('lens','#8ad4ff')); p.c('bag',(-3,16,2.8),(6,6.4,2),C('#1d212b')); return gun(p,'rifle')
@role
def soldier(n):
    p=Person(n,S[4],eye='#5a6a3a',hairc='#4a3622',scar=1,stubble=1,brow='angry',build=1.1).hair('buzz'); q=('camo','#767a54','#545a3a','#98926a'); p.torso(q); p.collar(q,1.4); p.sleeves(q,hand=L('#3c3a2a')); vest(p,'#5e6040',(('straps','#46482e',2),('pouches','#4c4e32',10))); p.pants(q,shoe=L('#5a442c'),boots=3.2,sole='#2c2418'); p.belt('#3c3a2a','#7a7a5a'); pads(p,'#4c4e32'); helmet(p,'#666a48','#33352a'); p.c('hat',(-4.55,30.2,-4.65),(9.1,1,9.3),L('#3c3a2a')); pack(p,'#5a5e3e','#4a4c32'); p.c('bag',(-4.4,23,2.6),(8.8,2.4,2.6),C('#8a8660')); return gun(p,'rifle')
@role
def heavy(n):
    p=Person(n,S[1],eye='#ff5a3a',hairc='#2a2a2e',build=1.45,vis=(4,4,1.3)); a,b='#565d4e','#3c4238'; p.torso(C('#33372e')); p.c('body',(-6.8,15,-4.4),(13.6,9,8.8),O(M(a),('word','#e8b83e',5,12),('pouches',b,12))); p.c('body',(-5,22.8,-3.6),(10,2.6,7.2),M(b)); p.sleeves(C('#33372e'),low=M(b),hand=L('#1c1e1a')); p.lr('Arm',(4.6,19.6,-3.6),(6,5,7.2),M(a),(0,0,-8),(6,23,0)); p.pants(M(b),shoe=L('#1c1e1a'),boots=4.4,sole='#1c1e1a'); p.lr('Leg',(-.4,7,-3),(5,5.6,6),M(a)); pads(p,a); p.c('head',(-4.6,24.6,-4.9),(9.2,8.6,9.4),M(a)); p.c('head',(-3.6,28,-5.6),(7.2,2,1.2),('glow','#ff4a2a')); p.c('head',(-2.4,24.8,-5.6),(4.8,2.4,1.2),M(b)); p.c('bag',(-4.6,14.4,4.2),(9.2,9.6,4.6),M(b)); p.two('bag',(1.6,23,5.4),(1.6,4.6,1.6),M('#8a9078')); return gun(p,'minigun')
@role
def hunter(n):
    p=Person(n,S[0],eye='#2ff0cf',hairc='#14181c',build=1.08); a,t='#28313c','#2ff0cf'; p.torso(C('#1b2129')); p.sleeves(C('#1b2129'),low=M(a),hand=L('#0f1216')); vest(p,a,(('stripe',t,13,1),('cable',t))); p.lr('Arm',(4,20.6,-2.5),(4.2,3.6,5),M(a),(0,0,-8),(5.6,23,0)); p.lr('Arm',(7.8,21.4,-1.2),(.7,1,2.4),('glow',t)); p.pants(C('#1b2129'),shoe=L('#0f1216'),boots=4,sole=t); pads(p,a); p.belt('#0f1216',t); p.c('head',(-4.1,24.4,-4.2),(8.2,8.4,8.2),M('#1f262f')); p.c('head',(-3.2,27.4,-4.9),(6.4,2.2,1),('glow',t)); p.c('head',(-2.2,24.4,-4.9),(4.4,2,1),M(a)); p.c('head',(-.7,32.4,-3.4),(1.4,1.6,7),M(a)); p.two('bag',(.8,15.4,2.6),(3,7.4,2.6),M(a)); p.two('bag',(1.6,16.4,5),(1.4,5,.6),('glow',t)); return gun(p,'rifle')
@role
def hale(n):
    p=Person(n,S[0],eye='#22c8b0',hairc='#d8dce4',browc='#8a8f9a',brow='angry',mouth='smile').hair('swept'); w,t='#f8fafb','#2ff0cf'; p.torso(C(w),O(C(w),('vee','#1d1f27',12,4.2,2.6),('tie',t,11),('buttons',t,13,1))); p.lapels(C('#e2e8ec')); p.collar(C('#1d1f27'),1.4); p.sleeves(C(w),cuff=C(t),hand=L('#1d1f27')); p.tails(C(w,1),9,True,.3); p.pants(C(w),shoe=L('#1d1f27'),sole='#1d1f27'); p.belt('#1d1f27',t); p.c('body',(-5,21.6,-2.8),(10,2.6,5.8),C('#e2e8ec')); p.c('body',(2.4,18.6,-3),(1.8,.8,.6),C(t)); p.c('rightHand',(-6.4,-.2,-1.4),(.9,11.4,.9),M('#23262c')); p.c('rightHand',(-6.8,11,-1.8),(1.7,1.7,1.7),('glow',t)); return p
@role
def fixer(n):
    p=Person(n,S[2],eye='#ffb03a',hairc='#23201c'); c='#6a5638'; p.torso(L(c),O(L(c),('zipper','#c8963a'),('pocket',c,2,7,5),('pocket',c,12,7,5))); p.sleeves(L(c),hand=L('#2a2420'),cuff=L('#3f3222')); p.tails(L(c),9.4,True,.4); p.pants(C('#35302a'),shoe=L('#2a2420'),boots=4); p.belt('#2a2420','#c8963a'); [p.c('waist',(x,11.4,-3.2),(1.4,2.4,1),('glow',q)) for x,q in((-3.4,'#7affa0'),(-1.2,'#ff7ac0'),(1.6,'#7ac8ff'))]; p.c('head',(-3.95,24.4,-4.2),(7.9,5.6,8.1),L('#4f3f2c')); p.two('head',(.6,27,-4.9),(2.6,2.4,1),M('#8a7a58')); p.two('head',(1,27.4,-5.2),(1.8,1.6,.5),('glow','#ffb03a')); p.c('head',(-1.5,24.2,-6),(3,2.6,2.2),M('#5c626c')); p.two('head',(1.4,24,-5.6),(1.8,1.8,2),M('#8a7a58'),(0,-26,0)); p.c('head',(-4.5,29.4,-4.4),(9,4.2,9),C('#4a3d2a')); p.c('head',(-4.5,25,1),(9,5,4),C('#4a3d2a')); p.two('head',(3.6,25.6,-3),(1.1,5,4.6),C('#4a3d2a')); p.c('body',(-4.9,21.8,-3),(9.8,2.8,6.2),('fur','#7a6a50')); return pack(p,'#7a5230','#5a3a20')
@role
def reporter(n):
    p=Person(n,S[3],True,'#4a3018','#1c1416',lip='#a83a48').hair('wavy'); c='#cda86c'; p.torso(C(c),O(C(c),('vee','#f4f0e8',10,3.6),('buttons','#6a4422',12,2,3,-2),('buttons','#6a4422',12,2,3,2))); p.lapels(C(c)); p.collar(C(c),2); p.sleeves(C(c),cuff=C('#b08c50')); p.tails(C(c,1),7.6); p.belt('#7a5230'); p.pants(D('#44557a'),shoe=L('#6a4226'),boots=3); p.held((5,9.4,-5),(1,1,5),M('#23262c')); p.held((4.7,9.1,-6.8),(1.6,1.6,2),('fur','#3a3a44')); return p
@role
def guard(n):
    p=Person(n,S[1],eye='#5a6a7a',hairc='#5a4632',beard='tache',old=1,mouth='frown',build=1.18).hair('sides'); c='#77755f'; p.torso(C(c),O(C(c),('shirt',c,'#e8bc3e'),('badge',),('pocket',c,2,8,5))); p.collar(C(c),1.4); p.c('body',(-.7,16.8,-3),(1.4,6.4,.6),C('#23232a')); p.sleeves(C(c),short=True); p.pants(C('#3c3c44'),shoe=L('#1a1a1e')); p.belt('#1a1a1e','#c8ccd2'); p.c('waist',(-4.8,9.6,-2.4),(.8,3.6,1.6),G); p.c('hat',(-4.6,32,-4.8),(9.2,2,9.6),C('#55534a')); p.c('hat',(-4.1,30.6,-4.2),(8.2,1.6,8.4),C('#1a1a1e')); p.c('hat',(-3.4,30.2,-6.2),(6.8,.7,2.6),L('#1a1a1e'),(12,0,0),(0,30.4,-4)); p.c('hat',(-1,31.8,-5.2),(2,2,.6),G); p.held((5.5,3,-1.4),(1,9,1),L('#1a1a1e')); return p
@role
def scientist(n):
    p=Person(n,S[7],eye='#3f8ac8',hairc='#b8b8c0',old=1).hair('messy'); w='#f6f8f8'; p.torso(C(w),O(C(w),('vee','#4f5668',14,3.6,3),('pocket',w,2,8,5))); p.lapels(C(w)); p.collar(C(w),1.6); p.sleeves(C(w),hand=C('#3fbcb0',0,0)); p.tails(C(w,1),9); p.pants(C('#4f5464'),shoe=L('#2a2a2e')); p.two('head',(.4,29.7,-5),(3,2,1),M('#5c626c')); p.two('head',(.9,30.1,-5.3),(2,1.2,.5),('glow','#7ff0c0')); p.held((4.8,7.6,-3),(2,3.6,2),('lens','#5ff08a')); p.held((5.2,11,-2.6),(1.2,1.6,1.2),('lens','#c8f0e0')); return p
def build():
    D={}
    for k,f in {**CIT,**CAST}.items(): m=f(k).m; [(m.bones.pop(b),m.order.remove(b)) for b in('hat','bag','coat','coatL','coatR') if not m.bones[b]['cubes']]; D[k]=m
    return D
