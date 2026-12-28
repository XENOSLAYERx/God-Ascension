"""Every sound is made from scratch: guns, sirens, the machine, engines, a chase and a laboratory at night."""
import sys, os, json, subprocess, numpy as np; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','tools'))
from audio import *; RP=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','packs','RP')); n_=lambda d:int(SR*d)
def shot(r,body,crk,d,low=60,hi=9000,tail=.5): return mixn(noise(n_(d),r,500,hi)*env(n_(d),.0005,crk,4)*1.5,noise(n_(d),r,60,900)*env(n_(d),.0008,body,3)*1.6,osc(sweep(low*4,low,n_(d),.3),n_(d))*env(n_(d),.0005,body*.9,3)*1.1,put(np.zeros(n_(d)),noise(n_(d*.7),r,150,2200)*env(n_(d*.7),.01,tail,2.4)*.35,.03))
def click(r,f=2600,d=.05): return mixn(noise(n_(d),r,f*.6,f*2.4)*env(n_(d),.0005,d,5),osc(f*.5,n_(d))*env(n_(d),.0005,d*.6,4)*.4)
def seq(L,d): x=np.zeros(n_(d)); [put(x,a,t,g) for a,t,g in L]; return x
def cues():
    r=R('sz'); S={}
    S['pistol']=shot(r,.14,.05,.5,70); S['smg']=shot(r,.09,.035,.32,90); S['rifle']=shot(r,.15,.05,.55,64,10000); S['shotgun']=shot(r,.26,.1,.9,48,6000,.7); S['sniper']=verb(shot(r,.24,.08,1.,44,11000,.8),1.4,.4); S['heavy']=shot(r,.07,.03,.2,100)
    S['rocket']=mixn(whoosh(r,.9,200,5000)*1.2,shot(r,.2,.08,.9,50)*.5); S['tranq']=mixn(noise(n_(.22),r,1200,7000)*env(n_(.22),.002,.12,3),osc(sweep(900,260,n_(.2)),n_(.2))*env(n_(.2),.002,.14,3)*.4); S['net']=mixn(noise(n_(.4),r,300,3000)*env(n_(.4),.002,.25,2),whoosh(r,.35,300,2600)); S['blaster']=mixn(osc(sweep(2600,220,n_(.35),.6),n_(.35),'saw')*env(n_(.35),.001,.3,2)*.5,noise(n_(.2),r,2000,9000)*env(n_(.2),.001,.1,4)*.6)
    S['prod']=noise(n_(.4),r,1500,9000)*(r.random(n_(.4))>.6)*env(n_(.4),.002,.35,1.2)+osc(110,n_(.4),'sq')*env(n_(.4),.002,.35,1.4)*.3; S['swing']=whoosh(r,.28,300,2600); S['bonk']=mixn(shot(r,.08,.02,.25,120)*.6,osc(sweep(420,180,n_(.2)),n_(.2),'tri')*env(n_(.2),.001,.14,3)*.6)
    S['empty']=click(r,3200); S['reload']=seq([(click(r,1800,.07),0,.8),(noise(n_(.12),r,800,3000)*env(n_(.12),.02,.1,2),.18,.5),(click(r,1400,.08),.42,1.),(click(r,2600,.06),.62,.8)],.8); S['mark']=osc(1900,n_(.07),'tri')*env(n_(.07),.001,.06,3)
    t=T(3.2); S['siren']=filt(osc(700+330*np.sin(TAU*.62*t),len(t),'sq'),300,3200)*.34*np.minimum(1,t*8)*np.minimum(1,(3.2-t)*8); S['yelp']=filt(osc(850+420*np.sin(TAU*3.*t[:n_(1.6)]),n_(1.6),'sq'),300,3200)*.32
    S['star']=seq([(bell(N(59),.5),0,.5),(bell(N(65),.7),.12,.6)],1.); S['clear']=arp([64,67,71,76],.09,.7); S['cash']=seq([(bell(N(88),.5),0,.4),(bell(N(93),.7),.08,.5),(click(r,4000),.0,.4)],.9); S['ui']=pluck(N(76),.14)*.5; S['no']=seq([(osc(180,n_(.12),'sq')*env(n_(.12),.002,.11,2)*.4,0,1),(osc(140,n_(.16),'sq')*env(n_(.16),.002,.15,2)*.4,.13,1)],.35); S['ring']=seq([(bell(N(76+k%2*4),.18),k*.07,.35) for k in range(10)],1.); S['quest']=arp([60,64,67,72,76],.08,.9)
    d=5.; m=n_(d); u=np.arange(m)/m; S['machine']=mixn(osc(sweep(48,210,m,2),m,'saw')*(.2+.5*u)*.35,noise(m,r,80,1200)*(.15+.5*u**2),osc(sweep(300,2400,m,3),m)*(.05+.35*u**3)*(1+np.sin(TAU*sweep(4,26,m)*u*d))*.4,seq([(crack(r,.3),q,.5+q*.1) for q in(1.2,2.1,2.8,3.4,3.8,4.2,4.5,4.7)],d))*np.minimum(1,(1-u)*30); S['fuse']=mixn(boom(1.8,46,1.2,r),crack(r,.7),shimmer(r,1.2,70,18)*.7); S['fail']=mixn(boom(1.2,60,.8,r),osc(sweep(400,60,n_(1.)),n_(1.),'saw')*env(n_(1.),.004,.9,2)*.3)
    S['growl']=filt(osc(62*(1+.08*np.sin(TAU*23*T(1.1))),n_(1.1),'saw')*env(n_(1.1),.12,.95,1.4)*(1+.7*noise(n_(1.1),r,20,60)),70,1500)*.9; S['roar']=verb(filt(osc(sweep(120,58,n_(1.6)),n_(1.6),'saw')*(1+1.2*noise(n_(1.6),r,20,90))*env(n_(1.6),.08,1.4,1.3),60,2400),1.2,.3); S['squish']=mixn(noise(n_(.3),r,200,1600)*env(n_(.3),.02,.2,2),osc(sweep(300,120,n_(.25)),n_(.25))*env(n_(.25),.01,.2,2)*.6); S['zap']=S['blaster'][::-1]*.7; S['flap']=noise(n_(.26),r,80,700)*np.sin(np.pi*np.arange(n_(.26))/n_(.26))**2*1.3; S['web']=S['net']*.7
    q=n_(1.2); S['rotor']=noise(q,r,50,500)*(.35+.65*(np.sin(TAU*10*T(1.2))>0))*1.1; q=n_(1.); S['engine']=filt(osc(58+4*np.sin(TAU*3*T(1.)),q,'saw')+.5*osc(87,q,'saw'),40,700)*.5; S['door']=seq([(noise(n_(.5),r,60,600)*env(n_(.5),.05,.4,1.5),0,.8),(boom(.5,70,.6,r),.4,.8)],.9); S['sleep']=arp([76,72,67,60],.11,.5)*.5; S['cannon']=verb(shot(r,.5,.12,1.5,34,5000,1.1)*1.2,1.6,.35)
    return S
def loops():
    r=R('loop'); b=60/132; L=16*b*2; x=np.zeros(n_(L)+n_(1.))   # the chase: a pulse in the bass, hats, stabs
    for k in range(64):
        t=k*b/2; root=(33,33,36,31)[k//16]; put(x,osc(N(root if k%4!=3 else root+12),n_(b*.45),'saw')*env(n_(b*.45),.004,b*.4,1.6)*.5,t,.5); k%2 and put(x,noise(n_(.05),r,6000,14000)*env(n_(.05),.001,.045,3),t,.22); k%4==0 and put(x,boom(.3,52,1.,r),t,.7); k%8==4 and put(x,noise(n_(.2),r,900,6000)*env(n_(.2),.001,.16,3),t,.45); k%16 in(0,6,11) and put(x,filt(sum(osc(N(root+q),n_(.3),'saw') for q in(24,27,31)),200,2600)*env(n_(.3),.004,.26,2)*.2,t,.7)
    chase=x[:n_(L)]; chase[:n_(1.)]+=x[n_(L):n_(L)+n_(1.)]
    L=16.; x=np.zeros(n_(L)); u=np.arange(n_(L))/n_(L); y=sum(osc(f*(1+.002*np.sin(TAU*u*k)),n_(L))*g for f,g,k in((55,.3,1),(82.4,.16,2),(110.2,.1,3)))+noise(n_(L),r,60,260)*.12
    for k in range(9): put(x,bell(N([69,72,76,64,67][k%5]),2.2),r.uniform(0,L-2.4),.07)
    f=np.minimum(1,np.minimum(u*20,(1-u)*20)); lab=(x+y)*f*.8+y*(1-f)*.0
    return {'chase':chase,'lab':lab}
def enc(k,x,sub,st='1'):
    p=f'{RP}/sounds/sz/{sub}{k}.ogg'; os.makedirs(os.path.dirname(p),exist_ok=True); x=np.asarray(x,float); x=x/max(1e-6,np.abs(x).max())*.86; subprocess.run(['ffmpeg','-loglevel','error','-y','-f','f64le','-ar',str(SR),'-ac','1','-i','-','-c:a','libvorbis','-q:a','3',p],input=x.astype('<f8').tobytes(),check=True)
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    S,Q=cues(),loops(); D={}
    far={'siren':70,'rotor':70,'cannon':90,'sniper':80,'rocket':70,'roar':60,'machine':30}
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda a:enc(*a),[(k,x,'') for k,x in S.items()]+[(k,x,'music/') for k,x in Q.items()]))
    for k in S: D['sz.'+k]={'category':'player' if k in('ui','no','cash','ring','quest','star','clear','mark') else 'neutral','max_distance':far.get(k,42),'sounds':[{'name':f'sounds/sz/{k}','volume':.9,'load_on_low_memory':True}]}
    for k in Q: D['sz.music.'+k]={'category':'music','sounds':[{'name':f'sounds/sz/music/{k}','stream':True,'volume':.55 if k=='chase' else .4}]}
    json.dump({'format_version':'1.14.0','sound_definitions':D},open(RP+'/sounds/sound_definitions.json','w'),indent=0); print(len(D),'sounds')
