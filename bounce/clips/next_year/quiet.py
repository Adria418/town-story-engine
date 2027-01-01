"""quiet sounds only: night air, water, the car, the crash, fireworks. No music, no voice, no sirens."""
import sys,os,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,sosfiltfilt,resample_poly
sys.argv,OUT=[sys.argv[0]],sys.argv[1]
import finish as S
SR=48000;A=os.path.dirname(os.path.abspath(__file__))+'/../../../assets/sfx/';N=60*SR;tt=np.arange(N)/SR;at=lambda s,t=0:S.START[s]/24+t
lp=lambda x,f:sosfilt(butter(2,f,'low',fs=SR,output='sos'),x,axis=0)
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x,axis=0)
nz=lambda x:x/(np.sqrt((x**2).mean())+1e-9);rn=lambda k,n:np.random.RandomState(k).randn(n,2);mix=np.zeros((N,2))
def load(n,sp=1.):
    x,s=sf.read(A+n+'.wav',always_2d=True);x=x[:,[0,-1]];x=resample_poly(x,SR,s,axis=0) if s!=SR else x
    if sp!=1: i=np.arange(0,len(x)-1,sp);x=np.stack([np.interp(i,np.arange(len(x)),x[:,c]) for c in (0,1)],1)
    return x/np.abs(x).max()
def put(x,t,g,pan=0.): i=int(t*SR);x=x[:max(0,N-i)];mix[i:i+len(x)]+=x*g*np.array([1-max(0,pan),1+min(0,pan)])
def fade(x,a=.01,b=.08): n=len(x);return x*np.minimum(1,np.minimum(np.arange(n)/(a*SR),np.arange(n)[::-1]/(b*SR)))[:,None]
def bed(x,keys,g): k,v=zip(*keys);mix[:]+=nz(x)*np.interp(tt,k,v)[:,None]*g
c=lambda s,t,n,g,f=3000,p=0.,sp=1.: put(fade(lp(load(n,sp),f)),at(s,t),g,p)
air=load('amb_night');air=np.tile(air,(N//len(air)+1,1))[:N];slosh=bp(rn(3,N),160,900)*(.55+.45*np.sin(2*np.pi*.31*tt+.6*np.sin(.7*tt)))[:,None]+.35*bp(rn(4,N),900,2600)*(np.clip(np.sin(2*np.pi*.43*tt+1),0,1)**3)[:,None];road=nz(bp(rn(5,N),70,420))+.5*nz(lp(rn(6,N),90))
hit=at('3e',4/24);wet=at('4a',.5);w0=at('4a',.55)
bed(air,[(0,1),(at('2a'),1),(at('2a')+.1,.2),(at('3a'),.3),(at('3a')+.1,.8),(hit,.5),(wet,.3),(at('4b'),.6),(60,.7)],.010)
bed(road,[(0,0),(at('2a')-.05,0),(at('2a')+.1,1),(at('3a'),1),(at('3a')+.1,.7),(at('3c'),1),(hit-.02,1.5),(hit+.02,0),(60,0)],.018)
bed(slosh,[(0,0),(w0,0),(w0+.3,1.),(at('5a'),.9),(at('5d',3.6),.8),(at('6a'),.55),(at('6b'),.8),(at('6c'),.6),(at('7a'),.45),(60,.4)],.030)
for k in range(8): c('1a',.1+k*.265,f'step_concrete_{k%5}',.12,2600,-.3)
c('1b',.5,'cloth_2',.06);c('1b',2.6,'door_close_0',.14,1800);c('2b',.25,'click_2',.07);c('2d',.1,'paper_0',.05);c('2c',1.9,'cloth_4',.06)
n=int(1.5*SR);u=np.arange(n)/n;put(fade(nz(bp(rn(8,n),90,1300))*(u**2.4)[:,None],.1,.02),hit-1.5,.10,-.4);c('3d',.05,'cloth_0',.10)      # the truck coming closer
put(fade(lp(load('boom_0'),320)),hit,.42);put(fade(lp(load('metal_heavy_1'),2600)),hit,.20);put(fade(lp(load('hit_soft_1'),1500)),hit,.30)
for i,t in enumerate((.02,.10,.19,.31,.46)): put(fade(lp(load(f'plate_{i%5}',1.25),5200)),hit+t,.045,(-1)**i*.5)
for i,t in enumerate((.55,.72,.9,1.15,1.5)): put(fade(lp(load(f'metal_{i%5}',.8),1700)),hit+t,.10,(-1)**i*.4)          # railing breaking
c('3e',1.3,'metal_heavy_3',.11,900,0,.7);n=int(1.9*SR);u=np.arange(n)/n;put(fade(nz(bp(rn(9,n),220,1100))*(u**1.3)[:,None],.2,.03),wet-1.9,.035)
n=int(2.6*SR);e=np.arange(n)/SR;put(fade(nz(bp(rn(10,n),120,3800))*(np.minimum(1,e/.03)*np.exp(-e/.55))[:,None]+.9*nz(lp(rn(11,n),130))*np.exp(-e/.28)[:,None],.005,.4),wet,.20);put(fade(lp(load('boom_0'),170)),wet,.34);put(fade(nz(bp(rn(12,n),900,5000))*(np.minimum(1,e/.35)*np.exp(-np.maximum(0,e-.35)/.7))[:,None],.1,.5),wet+.25,.045)
def blub(t,f,g,d=.11): n=int(d*SR);e=np.arange(n)/SR;put(fade(np.repeat(np.sin(2*np.pi*(f*e+f*3.2*e*e))[:,None]*np.exp(-e/.04)[:,None],2,1),.004,.03),t,g,np.random.RandomState(int(t*100)).uniform(-.4,.4))
R=np.random.RandomState(2)
for t in np.arange(at('4b'),at('5d',3.5),.23): blub(t+R.uniform(0,.15),R.uniform(260,620),.022*R.uniform(.4,1))
for t in (.2,.55,.95): n=int(.5*SR);e=np.arange(n)/n;put(nz(bp(rn(20+int(t*10),n),300,2400))*(np.sin(np.pi*e)**1.6)[:,None],at('5a',t),.035,.3)
for t in (.05,.3,.52,.8): c('5c',t,'click_1',.09,2600)
c('5c',.18,'cloth_3',.06);n=int(4*SR);e=np.arange(n)/SR;put(fade(nz(lp(rn(30,n),150)+.15*bp(rn(31,n),150,420))*np.interp(e,(0,3,4),(.15,1,.5))[:,None],.3,.5),at('6b'),.034,.4)    # boat engine, low
c('6c',.2,'cloth_5',.10);c('6d',.95,'hum_0',.05,300)
def bang(t,g,p,k): put(fade(lp(load('boom_0',R.uniform(.9,1.25)),420)),t,g,p);n=int(.9*SR);e=np.arange(n)/SR;put(fade(nz(bp(rn(k,n)*(R.rand(n,1)>.985),900,5200))*np.exp(-e/.35)[:,None],.05,.2),t+.18,.018,p)
for i,(t,g) in enumerate(((.1,.13),(.8,.10),(1.3,.12),(2.2,.10),(2.9,.09),(3.8,.07),(5.2,.05))): bang(at('7a',t),g,(-1)**i*.5,40+i)
blub(at('7a',3.72),520,.03,.10);bang(at('7c',1.8),.04,.4,50);bang(at('8b',.1),.035,-.3,51);bang(at('8c',.05),.11,0,52);c('8b',.5,'cloth_1',.05,1800);blub(at('8a',.15),330,.05,.16)
mix*=np.minimum(1,np.minimum(tt/.1,(60-tt)/1.3))[:,None].clip(0,1);mix=sosfiltfilt(butter(2,38,'high',fs=SR,output='sos'),mix,axis=0);mix=np.tanh(mix*min(.75/np.abs(mix).max(),3.));sf.write(OUT,mix.astype(np.float32),SR,subtype='PCM_16');print('loudness each second',[round(float(np.sqrt((mix[k*SR:(k+1)*SR]**2).mean())),3) for k in range(60)])
