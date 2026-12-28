"""The ground: streets, sidewalks, parks, water, crossings, lane paint, sewers. One value for each square metre."""
import numpy as np, pickle, shapely
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from region import *
def raster(gs,lines=None):
    im=Image.new('1',(NX,NZ)); d=ImageDraw.Draw(im)
    for k,g in enumerate(gs):
        if g is None or g.is_empty: continue
        if lines is not None: g=g.buffer(lines[k],cap_style='round',join_style='round')
        for q in getattr(g,'geoms',[g]):
            if q.geom_type!='Polygon': continue
            f=lambda c:[(x-X0-.5,z-Z0-.5) for x,z in shapely.get_coordinates(c)]
            if q.interiors:
                x0,z0,x1,z1=[int(v) for v in q.bounds]; x0=max(x0-1,X0);z0=max(z0-1,Z0);x1=min(x1+2,X0+NX);z1=min(z1+2,Z0+NZ)
                if x1<=x0 or z1<=z0: continue
                t=Image.new('1',(x1-x0,z1-z0)); e=ImageDraw.Draw(t); h=lambda c:[(x-x0-.5,z-z0-.5) for x,z in shapely.get_coordinates(c)]; e.polygon(h(q.exterior),fill=1); [e.polygon(h(i),fill=0) for i in q.interiors]; im.paste(1,(x0-X0,z0-Z0),t)
            else: d.polygon(f(q.exterior),fill=1)
    return np.array(im).T.copy()   # [x,z]
def clip(t): box=shapely.box(X0-60,Z0-60,X0+NX+60,Z0+NZ+60); shapely.prepare(box); return t[shapely.intersects(box,t.g.values)]
def main():
    o=pickle.load(open('/opt/sz/city.pkl','rb')); land,water=clip(o['l']),clip(o['w'])
    box=shapely.box(X0-60,Z0-60,X0+NX+60,Z0+NZ+60); cut=lambda gs:[shapely.intersection(shapely.make_valid(g),box) for g in gs]
    L=raster(cut(land[(land['class']=='island')&land.name.isin(['Manhattan Island','Roosevelt Island'])].g)); wa=water[water['class'].isin(['river','ocean','bay','tidal_channel'])]; w=raster(cut(wa.g)); pond=raster(cut(water[water['class'].isin(['lake','pond','reflecting_pool'])].g)); river=w|~L
    river=nd.binary_opening(river,iterations=2); G=np.full((NX,NZ),1,np.uint8); u=clip(o['u'])
    green=raster(cut(u[u['class'].isin(['garden','grass','park','flowerbed','greenfield','cemetery','meadow'])].g)); play=raster(cut(u[u['class'].isin(['pitch','playground','dog_park'])].g)); plaza=raster(cut(u[u['class'].isin(['pedestrian','plaza'])].g))
    G[green]=2; G[play]=4; G[plaza]=3
    s=clip(o['s']); s=s[s.subtype=='road']; lv=lambda r:0 if r is None else max((x['value'] for x in r),default=0); s=s.assign(lv=[lv(r) for r in s.level_rules]); und=s[s.lv<0]; s=s[s.lv>=0]
    paths=s[s['class'].isin(['footway','path','pedestrian'])]; pp=raster(paths.g,[1.6]*len(paths)); G[pp&(G==2)]=5; G[pond&(G!=1)]=6; G[river]=0
    HW=dict(primary=8,secondary=8,tertiary=6,residential=4.7,unclassified=4.7,living_street=3.5,service=1.8,motorway=6,trunk=8); roads=s[s['class'].isin(HW)&(s.lv<=1)]
    def ax(g): c=shapely.get_coordinates(g); d=c[-1]-c[0]; return abs(d[0])>abs(d[1])
    big=roads[~roads['class'].isin(['service'])]; big=big[(big.lv==0)|(big['class']=='motorway')]; ew=np.array([ax(g) for g in big.g]); wide=lambda r:[HW[c]+(1.5 if str(n).split(' ')[1:2] and str(n).split(' ')[1] in ('14th','23rd','34th','42nd','57th','59th') else 0) for c,n in zip(r['class'],r.name)]
    RE=raster(big[ew].g,wide(big[ew])); RN=raster(big[~ew].g,wide(big[~ew])); sv=roads[(roads['class']=='service')&(roads.lv==0)]; RS=raster(sv.g,[1.8]*len(sv)); road=RE|RN; G[RS&(G!=0)]=7; G[road&((G!=0)|(raster(big[big['class']=='motorway'].g,[6]*int((big['class']=='motorway').sum()))&nd.binary_dilation(L,iterations=30)))]=7
    R=G==7; X=RE&RN
    def near(m,ax_,a,b):
        o_=np.zeros_like(m)
        for k in range(a,b+1): o_|=np.roll(m,k,ax_)|np.roll(m,-k,ax_)
        return o_
    xi,zi=np.meshgrid(np.arange(NX)+X0,np.arange(NZ)+Z0,indexing='ij'); core=nd.binary_dilation(X,iterations=1)
    zN=RN&~RE&near(RE&core,1,2,4)&~near(RE,1,1,1); zE=RE&~RN&near(RN&core,0,2,4)&~near(RN,0,1,1); G[zN&(xi%2==0)&R]=8; G[zE&(zi%2==0)&R]=8; quiet=~near(X,0,1,7)&~near(X,1,1,7)&~X&~zN&~zE
    def paint(rows,val,offs,horiz,dash):
        im=Image.new('1',(NX,NZ)); d=ImageDraw.Draw(im)
        for g in rows:
            c=shapely.get_coordinates(g)
            for a,b in zip(c[:-1],c[1:]):
                q=b-a; l=np.hypot(*q)
                if l<3 or min(abs(q))>.06*max(abs(q)): continue
                n=np.array([-q[1],q[0]])/l
                for of in offs: p,r=a+n*of,b+n*of; d.line([(p[0]-X0-.5,p[1]-Z0-.5),(r[0]-X0-.5,r[1]-Z0-.5)],fill=1)
        m=np.array(im).T&quiet&(G==7)
        if dash: m&=((xi if horiz else zi)%8)<3
        G[m]=val
    av=big[(~ew)&big['class'].isin(['primary','secondary'])]; cr=big[ew&big['class'].isin(['primary','secondary'])]; paint(av.g,9,(-3,0,3),False,True); paint(cr.g,12,(0,),True,False); paint(cr.g,10,(-4,4),True,True)
    kerb=(G==1)&nd.binary_dilation(R,iterations=1); G[kerb]=13
    # sewers follow the real streets
    ce=raster(big[big['class']!='motorway'].g,[.5]*int((big['class']!='motorway').sum()))&(G!=0); k3=np.ones((3,3),bool); s1=nd.binary_dilation(ce,k3); s2=nd.binary_dilation(s1,k3); s3=nd.binary_dilation(s2,k3); S=np.zeros((NX,NZ),np.uint8); S[s3]=3; S[s2]=2; S[s1]=1
    np.savez('/opt/sz/ground.npz',G=G,S=S,X=X,R=R); lab,n=nd.label(X); cs=np.array(nd.center_of_mass(X,lab,range(1,n+1)))+[X0,Z0]; print('map',G.shape,{int(a):int(b) for a,b in zip(*np.unique(G,return_counts=True))},'intersections',n); np.save('/opt/sz/cross.npy',cs)
if __name__=='__main__': main()
