"""Every block the city is made of. Index in B = number in the voxel arrays. sz: blocks are defined and painted by tools/blocks.py from the same lists."""
import models as MD
BRICK=dict(red='#96452f',brown='#6e4433',tan='#b8966b',white='#d9d5ca',gray='#87827b',dark='#4d2e29',orange='#a85c36'); STONE=dict(lime='#d0c4a6',stone='#6b6864',conc='#aca89f',brownst='#6f4a38',iron='#d6cfbd',marble='#dedbd3',terra='#c8b28c')
WALLS={**BRICK,**STONE}; GLASS=dict(blue='#4f86b4',dark='#2f3f4d',green='#4f8a80',bronze='#7a5c3e',silver='#a5bcc9',black='#1c2028')
SIGNS=['PIZZA','DELI','BANK','HOTEL','PHARMA','CAFE','BOOKS','DINER','GYM','BAR','NAILS','LAUNDRY','PAWN','MUSIC','TOYS','GUNS','CLOTHES','GROCERY']
AWN=['red','green','navy','black','yellow','teal']; FLOORS=dict(oak='#a87f4f',tile='#cfcbc0',check='#d9d6cc',carpet='#46566e',carpetr='#7a3a36',marble='#dcd8cf',conc='#8d8a85',office='#6e7580',lino='#9aa58e'); INNER=dict(white='#e6e3da',cream='#e0d3b2',blue='#a9bccb',green='#a8b99a',wood='#7a5232',tiles='#dfe6e6',redw='#8c4a40',dark='#3b3a40')
B=[];ID={};SZ=[]
def add(n,**st):
    k=n+(''.join(f'[{a}={b}]' for a,b in st.items()))
    if k in ID: return ID[k]
    ID[k]=len(B); B.append((n if ':' in n else 'minecraft:'+n,st)); return ID[k]
def sz(n,**st):
    if n not in SZ: SZ.append(n)
    return add('sz:'+n,**st)
add('air')
for n in ('stone','bedrock','dirt','sand','grass_block','sea_lantern','iron_block','glass'): add(n)
W=add('water',liquid_depth=0); BONE=add('bone_block',deprecated=0,pillar_axis='y'); LB=add('light_block_15'); LC=add('light_block_10')
for w in ('oak','spruce','birch'): add(w+'_log',pillar_axis='y')
for w in ('oak','birch','azalea','spruce'): add(w+'_leaves',persistent_bit=1,update_bit=0)
for f in (2,3,4,5): add('ladder',facing_direction=f)
for s in ('polished_andesite_stairs','quartz_stairs','stone_brick_stairs'):
    for d in range(4): add(s,upside_down_bit=0,weirdo_direction=d)
for w in WALLS: sz('w_'+w); sz(f'w_{w}_2')
sz('cap'); sz('trim'); sz('trim_d')
WIN=['sash_w_a','sash_w_b','sash_d_a','sash_d_b','loft','plate_d','plate_s','shop','shopb']
for w in WIN:
    for f in range(4): sz('wn_'+w,**{'sz:f':f})
for g in GLASS: sz('g_'+g); sz(f'g_{g}_s'); sz(f'g_{g}_f')
for f in FLOORS: sz('fl_'+f)
for f in INNER: sz('in_'+f)
for n in ('asphalt','asphalt2','kerb','walk','walk2','plaza','path','court','zebra','lane_ns','lane_ew','yel_ns','yel_ew','roof','roof_w','manhole','sewer','sewer2','sewer_lamp','subtile','subedge','track','lab_wall','lab_floor','lab_light','ply','garage','hatch','teal','console','terminal','phone','rack','pad_a','pad_b','pad_c','lava_tube','ceil_g','awn_sky'): sz(n)
for s in range(len(SIGNS)): [sz(f'sign_{s}_{k}') for k in range(3)]
for a in range(6):
    for x in range(8):
        for y in range(5): sz(f'ad{a}',**{'sz:x':x,'sz:y':y})
for n in range(3): sz(f'led{n}')
MD.mo('clight',[(2,14.6,5,12,1.4,6,'light')],0,glow=14,soft=True); MD.mo('clight_o',[(2,14.6,5,12,1.4,6,'white')],0,soft=True); MD.mo('bars',[(x,0,7.5,1.2,16,1.2,'iron') for x in(1.4,5.4,9.4,13.4)]+[(0,2,7.2,16,1.4,1.6,'iron'),(0,13,7.2,16,1.4,1.6,'iron')]); MD.mo('chandelier',[(7.5,8,7.5,1,8,1,'gold'),(2,6,2,12,2,12,'gold'),(3,8,3,2,3,2,'light'),(11,8,3,2,3,2,'light'),(3,8,11,2,3,2,'light'),(11,8,11,2,3,2,'light')],0,glow=15,soft=True)
for n in MD.M:
    if n in MD.CARS:
        for f in range(4): [sz(n,**{'sz:c':c,'sz:f':f}) for c in range(7)]
    elif n in MD.FACING: [sz(n,**{'sz:f':f}) for f in range(4)]
    else: sz(n)
