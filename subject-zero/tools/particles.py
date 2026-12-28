"""Muzzle flashes, tracers, sparks, smoke, sleep and genes."""
import json, os, numpy as np; from PIL import Image, ImageDraw; from blocks import RP
def build():
    im=Image.new('RGBA',(128,64)); d=ImageDraw.Draw(im); C=lambda i:(i%4*32,i//4*32)
    def cell(i,f): x,y=C(i); c=Image.new('RGBA',(32,32)); f(ImageDraw.Draw(c)); im.paste(c,(x,y))
    cell(0,lambda d:([d.polygon([(16+np.cos(a)*15*(1 if k%2==0 else .5),16+np.sin(a)*15*(1 if k%2==0 else .5)) for k,a in enumerate(np.arange(0,6.28,.3927))],fill='#ffb03a'),d.ellipse((9,9,22,22),fill='#ffe88a'),d.ellipse((12,12,19,19),fill='#ffffff')]))
    cell(1,lambda d:(d.rectangle((13,2,18,29),fill=(255,220,140,200)),d.rectangle((15,2,16,29),fill='#ffffff')))
    cell(2,lambda d:(d.ellipse((5,7,26,26),fill=(170,170,175,190)),d.ellipse((9,4,21,17),fill=(200,200,205,190)),d.ellipse((3,13,14,25),fill=(150,150,155,190))))
    cell(3,lambda d:(d.line([(8,7),(24,7),(8,25),(24,25)],fill='#ffffff',width=4)))
    cell(4,lambda d:(d.polygon([(16,2),(19,13),(30,16),(19,19),(16,30),(13,19),(2,16),(13,13)],fill='#ffffff')))
    cell(5,lambda d:(d.ellipse((8,8,23,23),fill='#ffffff'),d.ellipse((11,11,15,15),fill=(255,255,255,120))))
    cell(6,lambda d:(d.rectangle((6,10,26,22),fill='#4a9a58'),d.ellipse((12,12,20,20),fill='#cfe8c8')))
    cell(7,lambda d:(d.ellipse((2,2,29,29),outline='#ffffff',width=3)))
    p=RP+'/textures/sz/particle/fx.png'; os.makedirs(os.path.dirname(p),exist_ok=True); im.save(p)
    def pt(id,cell,comps,size,life,color=None,mat='particles_alpha',cam='lookat_xyz',grow=None):
        x,y=C(cell); s=f'{size} * {grow}' if grow else size; col={'minecraft:particle_appearance_tinting':{'color':color}} if color else {}
        o={'format_version':'1.10.0','particle_effect':{'description':{'identifier':'sz:'+id,'basic_render_parameters':{'material':mat,'texture':'textures/sz/particle/fx'}},'components':{'minecraft:emitter_lifetime_once':{'active_time':.1},**comps,'minecraft:particle_lifetime_expression':{'max_lifetime':life},'minecraft:particle_appearance_billboard':{'size':[s,s],'facing_camera_mode':cam,'uv':{'texture_width':128,'texture_height':64,'uv':[x,y],'uv_size':[32,32]}},**col}}}
        q=f'{RP}/particles/{id}.particle.json'; os.makedirs(os.path.dirname(q),exist_ok=True); json.dump(o,open(q,'w'),separators=(',',':'))
    I=lambda n:{'minecraft:emitter_rate_instant':{'num_particles':n}}; SP=lambda r,surf=False:{'minecraft:emitter_shape_sphere':{'radius':r,'surface_only':surf,'direction':'outwards'}}; PT={'minecraft:emitter_shape_point':{}}; V=lambda s:{'minecraft:particle_initial_speed':s}; DY=lambda a,dr=0:{'minecraft:particle_motion_dynamic':{'linear_acceleration':list(a),'linear_drag_coefficient':dr}}
    fade=lambda a,b:{'interpolant':'variable.particle_age / variable.particle_lifetime','gradient':{'0.0':a,'1.0':b}}; SH='(1.0 - variable.particle_age / variable.particle_lifetime)'
    pt('muzzle',0,{**I(1),**PT},.28,.05,None,'particles_blend'); pt('spark',4,{**I(9),**SP(.1),**V('math.random(2, 6)'),**DY((0,-9,0),1)},.09,'math.random(0.15, 0.4)',[1,.78,.35,1],'particles_blend',grow=SH); pt('smoke',2,{**I(5),**SP(.4),**V('math.random(0.2, 0.9)'),**DY((0,.8,0),1)},'(0.25 + variable.particle_age * 0.7)','math.random(0.7, 1.5)',fade([1,1,1,.8],[.6,.6,.6,0]),'particles_blend')
    pt('cloud',2,{**I(26),**SP(2.4),**V('math.random(0.1, 0.8)'),**DY((0,.15,0),1)},'(0.9 + variable.particle_age * 0.25)','math.random(4, 7)',fade([.9,.9,.92,.95],[.75,.75,.78,0]),'particles_blend'); pt('zzz',3,{**I(1),**SP(.2),**V('math.random(0.3, 0.6)'),**DY((0,.4,0),0)},'(0.1 + variable.particle_age * 0.1)',1.3,fade([.75,.85,1,1],[.75,.85,1,0]),'particles_blend')
    for n,c in(('gene',[.2,1,.75,1]),('hot',[1,.45,.1,1]),('toxic',[.45,1,.3,1]),('gold',[1,.82,.2,1]),('violet',[.75,.4,1,1]),('ice',[.6,.9,1,1]),('blood',[.45,.95,.35,1])): pt('mote_'+n,5,{**I(14),**SP(.7),**V('math.random(0.4, 2.4)'),**DY((0,1.2,0),1.6)},.09,'math.random(0.5, 1.2)',c,'particles_blend',grow=SH); pt('ring_'+n,7,{**I(1),**PT},'(0.3 + variable.particle_age * 7.0)',.5,fade(c,c[:3]+[0]),'particles_blend','emitter_transform_xz')
    pt('tracer',1,{**I(1),**PT,**V(0)},.05,.07,None,'particles_blend'); pt('money',6,{**I(12),**SP(.4),**V('math.random(1, 3)'),**DY((0,-6,0),.5)},.16,'math.random(0.6, 1.1)',None,'particles_alpha'); pt('steam',2,{**I(3),**SP(.15),**V('math.random(0.4, 0.8)'),**DY((0,.7,0),.3)},'(0.2 + variable.particle_age * 0.35)','math.random(1.4, 2.6)',fade([1,1,1,.7],[1,1,1,0]),'particles_blend'); pt('dot',5,{**I(1),**PT},.05,.12,[1,.85,.5,1],'particles_blend')
if __name__=='__main__': build(); print('particles')
