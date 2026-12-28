"""Real map data (Overture Maps / OpenStreetMap) -> metres on a frame where Manhattan's avenues run along z. x grows towards the East River, z towards downtown."""
import pyarrow.parquet as pq, numpy as np, shapely, pickle, math, sys
from shapely import wkb, affinity
D='/opt/sz/'; LAT,LON=40.752726,-73.977229; ROT=math.radians(28.95); KY=111132.95-559.85*math.cos(2*math.radians(LAT)); KX=111412.84*math.cos(math.radians(LAT))-93.5*math.cos(3*math.radians(LAT))
def P(a):
    e=(a[:,0]-LON)*KX; n=(a[:,1]-LAT)*KY; return np.stack([e*math.cos(ROT)-n*math.sin(ROT), -(e*math.sin(ROT)+n*math.cos(ROT))],1)
def load(n,cols):
    t=pq.read_table(D+n+'.parquet',columns=cols+['geometry','names']).to_pandas(); g=shapely.transform(shapely.from_wkb(t.geometry.values),P); t['g']=g; t['name']=[x['primary'] if x else None for x in t.names]; return t.drop(columns=['geometry','names'])
if __name__=='__main__':
    o={}
    o['b']=load('building',['id','height','min_height','num_floors','class','subtype','has_parts','facade_color','facade_material','roof_shape','roof_height','roof_color','is_underground'])
    o['p']=load('building_part',['building_id','height','min_height','num_floors','facade_color','facade_material','roof_shape','roof_height','roof_color','is_underground'])
    o['s']=load('segment',['subtype','class','subclass','level_rules','road_flags']); o['u']=load('land_use',['subtype','class']); o['l']=load('land',['subtype','class']); o['w']=load('water',['subtype','class','is_salt']); o['i']=load('infrastructure',['subtype','class','height','level'])
    pl=load('place',['basic_category','confidence']); o['pl']=pl[pl.confidence>.6]
    pickle.dump(o,open(D+'city.pkl','wb'))
    r=o['s']; r=r[r['class'].isin(['residential','secondary','primary'])]; A=[]
    for g in r.g:
        c=shapely.get_coordinates(g); d=np.diff(c,axis=0); A.append(np.stack([np.degrees(np.arctan2(d[:,1],d[:,0]))%90,np.hypot(d[:,0],d[:,1])],1))
    A=np.concatenate(A); a=(A[:,0]+45)%90-45; h,e=np.histogram(a[abs(a)<3],bins=60,weights=A[abs(a)<3,1]); print('best angle',e[h.argmax()])
    for n in ['5th Avenue','Park Avenue','Broadway','Lexington Avenue','Madison Avenue','West 34th Street','East 42nd Street','East 59th Street','West 57th Street','12th Avenue','East 14th Street','West 42nd Street']:
        q=o['s'][o['s'].name==n]; 
        if len(q): c=shapely.get_coordinates(q.g.values); print(n,np.round(np.percentile(c[:,0],[2,50,98])),np.round(np.percentile(c[:,1],[2,50,98])))
    for n in ['Empire State Building','Chrysler Building','One World Trade Center','Smallpox Hospital','Renwick Ruin','30 Rockefeller Plaza','One Vanderbilt','Times Square Tower','Central Park Tower','The Octagon']:
        q=o['b'][o['b'].name==n]; print(n,[np.round(shapely.bounds(g)) for g in q.g][:2])
    w=o['w']; print([(n,c,round(a)) for n,c,a in zip(w.name,w['class'],shapely.area(w.g.values)) if a>50000][:20]); l=o['l']; print([(n,c,round(a),np.round(shapely.bounds(g))) for n,c,a,g in zip(l.name,l['class'],shapely.area(l.g.values),l.g) if a>100000 ][:12])
