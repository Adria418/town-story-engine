"""quiet sounds only: engines, crowd, radio clicks, the crash, fire, rain, static. No music, no voice, no sirens, no whistles."""
import sys,os,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,sosfiltfilt,resample_poly
sys.argv,OUT=['film_sound.py'],sys.argv[1]
import film_out as S
import crash_clock as K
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
def loop(n,f=8000): x=load(n);return np.tile(lp(x,f),(N//len(x)+1,1))[:N]
def step(*K):
    """levels that jump at cuts: (shot, level)"""
    L=[(0,K[0][1])]
    for (s,v),(_,p) in zip(K[1:],K): L+=[(at(s)-.03,p),(at(s)+.03,v)]
    return L+[(60,K[-1][1])]
c=lambda s,t,n,g,f=3000,p=0.,sp=1.: put(fade(lp(load(n,sp),f)),at(s,t),g,p)
ph=2*np.pi*np.cumsum(92+5*np.sin(tt*.9)+3*np.sin(tt*2.3))/SR;eng=sum(np.sin(ph*h+.7*h)/h**.75 for h in (1,1.5,2,3,4,5.5,7))*(1+.25*np.sin(ph*.5));eng=lp(np.stack([eng,np.roll(eng,240)],1),900)+.9*nz(bp(rn(1,N),90,600))                 # race engine and wind
crash=at('A');fx=lambda h:(lambda q:(q[0],at(*q)))(K.film(h));boom=fx(K.BOOM2)[1]
bed(eng,step(('1a',1.),('1b',.28),('2a',.85),('2b',.8),('2c',.28),('2d',.85),('2e',1.),('3a',1.),('3b',.75),('3c',.9),('A',.25),('E',.55),('B',.16),('C',.14),('D',.0),('5a',0)),.040)
n=int(1.9*SR);u=np.arange(n)/n;put(fade(nz(bp(rn(2,n),80,1500))*(u**2.6)[:,None],.05,.1),at('1a',.0),.085,-.2)                                          # he roars past
bed(loop('cheer_0',3800),step(('1a',.5),('1b',1.),('2a',.10),('2b',.10),('2c',1.3),('2d',.10),('2e',.6),('3a',.4),('3b',.05),('3c',.3),('A',.0)),.020)
for s,t in (('1b',.18),('1b',2.05),('2a',.12),('2a',1.85),('2c',.05),('2c',1.7),('2d',.08),('2d',2.0)): n=int(.10*SR);put(fade(nz(bp(rn(int(t*99)+3,n),1100,3600)),.004,.03),at(s,t),.012);put(fade(lp(load('click_1'),2600)),at(s,t),.05)     # the radio opening and closing
def screech(t,d,g,p=0.): n=int(d*SR);e=np.arange(n)/SR;f=840+90*np.sin(e*31)+50*np.sin(e*57);x=np.sin(2*np.pi*np.cumsum(f)/SR)[:,None]*.35+nz(bp(rn(int(t*10),n),700,1900))*.55;put(fade(x*(.7+.3*np.sin(e*43))[:,None],.05,.25),t,g,p)
screech(at('3a',.08),1.2,.050,.3);screech(at('3c',.12),K.TH-.10,.060,-.1);screech(at('3c',K.TH+.10),.62,.070,-.2);c('3b',.35,'cloth_2',.05)
def smash(t,g,f=2600,k=0):
    put(lp(load('boom_0'),260),t,g*.9);put(lp(load(f'metal_heavy_{k%4}'),f),t,g*.50);put(lp(load('hit_soft_1'),f),t,g*.6)
    for i,d in enumerate((.03,.11,.2,.33)): put(lp(load(f'plate_{i%5}'),f*1.6),t+d,g*.11,(-1)**i*.5)
smash(at('3c',K.TH),.62,3000,1);smash(at('3c',K.TH+.20),.34,2400,3)                                                # nose first, then the tails
for i,(h,f) in enumerate(np.load(K.HD+'/crash2.npz')['all'].tolist()):                                              # every slam of the tumble, as loud as it is hard
    if h<.02 or h>K.BOOM2-.05 or f<3: continue
    s_,t_=fx(h);smash(t_,min(.55,.030*f),dict(A=1500,E=3200,B=800,C=1700).get(s_,1800),i%4)
_=fx(4.0)[1];n=int(1.6*SR);e=np.arange(n)/SR;put(nz(bp(rn(4,n),400,3000))*(np.exp(-e/.9)*np.minimum(1,e/.05))[:,None],_+.1,.045)
n=int(3*SR);e=np.arange(n)/SR;put(nz(lp(rn(7,n),150))*np.exp(-e/.55)[:,None],boom,.26);put(nz(bp(rn(8,n),80,1400))*(np.exp(-e/.35)+.16*np.exp(-e/2.0))[:,None],boom,.13);put(lp(load('boom_0'),900),boom,.62);put(lp(load('boom_0'),500),boom+.22,.34);put(lp(load('boom_0'),700),boom+1.25,.36)
for i in range(8): put(lp(load(f'plate_{i%5}'),3000),boom+.7+i*.19,.045,(-1)**i*.6)
# then: almost nothing. Ringing ears, fire, rain
ring=np.repeat((np.sin(2*np.pi*3150*tt)+.5*np.sin(2*np.pi*3162*tt))[:,None],2,1);bed(ring,[(0,0),(at('5a')-.3,0),(at('5a'),1.),(at('5b',2.),.55),(at('6a')-.05,.2),(at('6a'),0),(60,0)],.0035)
pop=bp(rn(21,N)*(np.random.RandomState(22).rand(N,1)>.99955),500,4200)*9+.10*nz(lp(rn(23,N),220))+.05*nz(bp(rn(24,N),300,1600));bed(pop,step(('1a',0),('5a',.5),('5b',1.),('6a',.15),('6b',.35),('6c',.6),('6d',.6),('6e',.7),('6f',.9),('6g',1.),('6h',1.25),('7a',.9),('7b',.9),('7c',1.1),('8a',2.6),('8b',.7),('8c',.2)),.022)
bed(loop('amb_rain',4200),step(('1a',.12),('5a',.5),('5b',.25),('6a',.6),('7a',.7),('8a',.8),('8c',.55)),.013)
bt=lambda t,g:[put(fade(lp(load('heartbeat_0'),240))[:int(.9*SR)],t,g)]
for t in (.4,1.5,2.6,3.6): bt(at('5b',t),.20)
n=int(1.75*SR);e=np.arange(n)/SR;put(fade(nz(bp(rn(31,n),1400,7000))*np.minimum(1,e/.08)[:,None],.02,.5),at('5b',3.02),.022)                         # the extinguisher
for i,t in enumerate((1.6,1.86,2.12,2.38,2.62)): c('5b',t,f'step_concrete_{i%5}',.05+.012*i,1400)
c('6a',.2,'step_concrete_1',.12,2200);c('6a',.3,'cloth_3',.07);c('6a',1.2,'step_grass_2',.14,2200)
for i in range(8): c('6b',.05+i*.162,f'step_concrete_{i%5}',.11,2600,(-1)**i*.15)
c('6c',.5,'bodyfall_1',.09,1300);c('6c',.55,'cloth_4',.07);c('6f',.9,'paper_0',.09);c('6h',.84,'hit_soft_light_1',.12,900);bt(at('6g',.3),.10);bt(at('6g',1.5),.06)
for i in range(5): c('7a',.02+i*.2,f'step_concrete_{(i+2)%5}',.09,2400,.2)
c('7a',1.15,'cloth_0',.13,2400);c('7b',.3,'cloth_5',.05);c('7b',1.3,'cloth_1',.05)
for i in range(4): c('7c',.1+i*.66,f'step_concrete_{i%5}',.06,1600);c('8a',.1+i*.5,f'step_concrete_{(i+1)%5}',.03,1200) if i<3 else None
n=int(1.5*SR);e=np.arange(n)/SR;put(fade(nz(lp(rn(51,n),420))*(np.minimum(1,e/.16)**2*np.exp(-np.maximum(0,e-.16)/.45))[:,None],.01,.2),at('7c',.62),.085)                # the whole car goes up: a deep soft whoosh
n=int(2.3*SR);e=np.arange(n)/SR;put(fade(nz(bp(rn(52,n),1400,6500))*np.where(e>1.5,np.exp(-(e-1.5)/.3),1)[:,None],.05,.3),at('8a',.0),.012);bed(nz(lp(rn(53,N),170)),step(('1a',0),('7c',.5),('8a',1.),('8b',.3),('8c',0)),.016)
c('8b',.75,'click_2',.07,2600)
n=int(1.45*SR);e=np.arange(n)/SR;g=np.minimum(1,e/.1)*np.where((e>.75)&((e*12).astype(int)%2==1),.25,1);put(fade(nz(bp(rn(41,n),900,4200))*(g*(.8+.2*np.sin(e*77)))[:,None],.02,.01),at('8c',0),.020);put(fade(lp(load('click_1'),2200)),at('8c',1.44),.07)                       # static, then the radio dies
mix*=np.minimum(1,np.minimum(tt/.05,(60-tt)/1.0))[:,None].clip(0,1);mix=sosfiltfilt(butter(2,36,'high',fs=SR,output='sos'),mix,axis=0);mix=np.tanh(mix*min(.85/np.abs(mix).max(),3.)*1.15);sf.write(OUT,mix.astype(np.float32),SR,subtype='PCM_16');print('loudness each second',[round(float(np.sqrt((mix[k*SR:(k+1)*SR]**2).mean())),3) for k in range(60)])
