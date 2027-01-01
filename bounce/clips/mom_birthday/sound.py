"""quiet sounds only: rain, thunder, a few small touches. No music, no voice, no sirens."""
import sys,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,sosfiltfilt,resample_poly
import shots as S
SR=48000;A='../../../assets/sfx/';N=60*SR;r=np.random.RandomState(7);tt=np.arange(N)/SR;at=lambda s,t=0:S.START[s]/24+t
lp=lambda x,f:sosfilt(butter(2,f,'low',fs=SR,output='sos'),x,axis=0)
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x,axis=0)
nz=lambda x:x/(np.sqrt((x**2).mean())+1e-9)
def load(n,sp=1.):
    x,s=sf.read(A+n+'.wav',always_2d=True);x=x[:,[0,-1]];x=resample_poly(x,SR,s,axis=0) if s!=SR else x
    if sp!=1: i=np.arange(0,len(x)-1,sp);x=np.stack([np.interp(i,np.arange(len(x)),x[:,c]) for c in (0,1)],1)
    return x/np.abs(x).max()
x=load('amb_rain');rain=nz(np.tile(x,(N//len(x)+1,1))[:N]);hush=lp(rain,650)
OPEN={s:1. for s in S.OUTSIDE};OPEN['3a']=OPEN['3b']=.7;WARD={'4a','4b','4c','5b','6a','6b'}
k0,o,i_=[],[],[]
for s in S.ORDER:
    for e in (0.01,S.LEN[s]-.06): k0.append(at(s,e));o.append(OPEN.get(s,.25 if s in('9c','9d') else 0));i_.append(0 if s in S.OUTSIDE else .35 if s in WARD else .8)
mix=rain*np.interp(tt,k0,o)[:,None]*.030+hush*np.interp(tt,k0,i_)[:,None]*.045
def put(x,t,g,pan=0.):
    i=int(t*SR);x=x[:max(0,N-i)];mix[i:i+len(x)]+=x*g*np.array([1-max(0,pan),1+min(0,pan)])
def fade(x,a=.01,b=.08):
    n=len(x);return x*np.minimum(1,np.minimum(np.arange(n)/(a*SR),np.arange(n)[::-1]/(b*SR)))[:,None]
def breath(d,seed,out=True):
    n=int(d*SR);u=np.arange(n)/n;return nz(bp(np.random.RandomState(seed).randn(n,2),400,2600))*(np.clip(u/.15,0,1)*(1-u)**1.5 if out else np.sin(np.pi*u)**1.5*.5)[:,None]
for j,s in enumerate(S.ORDER):                               # thunder a moment after every flash, muffled indoors
    for f in S.FLASH[s]:
        out=s in S.OUTSIDE;z=load(f'thunder_{j%2}',.92);put(fade(lp(z,2600 if out else 420)[:int(3.6*SR)],.02,1.6),at(s,f+(.22 if out else .35)),.26 if out else .20,(-1)**j*.3)
c=lambda s,t,n,g,f=3000,p=0.,sp=1.: put(fade(lp(load(n,sp),f)),at(s,t),g,p)
put(breath(.4,1,False),at('1c',.25),.02);put(breath(.5,2),at('1c',.62),.05)
c('2a',.3,'cloth_2',.10);c('2a',.75,'cloth_4',.08);c('3a',.4,'cloth_0',.10);c('3a',1.1,'cloth_1',.08);c('4c',.15,'cloth_3',.10);c('5c',.55,'click_1',.10);c('5c',.75,'ui_drop_0',.03,1500);c('6a',.3,'paper_0',.09);c('6a',1.5,'cloth_5',.11)
for k in range(6): c('6b',.18+k*.28,f'step_tile_{k%5}',.13,3500,(-1)**k*.1)
for s,t in (('7a',.6),('7a',.95),('7a',1.25),('7a',1.85),('7a',2.15),('7b',.05)): c(s,t,'wood_knock_%d'%(int(t*10)%3),.16,2600,.3)
for k in range(5): c('8a',.1+k*.46,f'step_concrete_{k%5}',.10,2500)
a,b=at('8a',1.5),at('8e');n=int((b-a)*SR);u=np.arange(n)/n;car=nz(bp(np.random.RandomState(5).randn(n,2),120,1500))+.5*nz(lp(np.random.RandomState(6).randn(n,2),110));put(fade(car*(u**2.2)[:,None],.1,.05),a,.085)      # wet tyres coming closer, then it simply stops
c('8e',0,'boom_0',.22,240);c('8e',.42,'hit_soft_1',.14,900);c('8f',.15,'plate_0',.03,2200);c('8f',.55,'plate_1',.02,2200)
for t in (.15,.42,.69): c('9a',t,'wood_knock_1',.26,2400,.2)
for k in range(5): c('9b',.1+k*.25,f'step_wood_{k%5}',.14,3000)
c('9c',.0,'door_open_0',.15,2600);c('9d',.9,'cloth_1',.05,1800);put(breath(.7,9,False),at('9d',.5),.016);put(breath(1.1,10),at('9d',1.1),.02);c('10a',.25,'paper_1',.09);c('10b',.2,'click_2',.05,2500);put(breath(1.4,12),at('10b',2.),.015)
mix*=np.minimum(1,np.minimum(tt/.15,(60-tt)/1.2))[:,None].clip(0,1);mix=sosfiltfilt(butter(2,40,'high',fs=SR,output='sos'),mix,axis=0);mix=np.tanh(mix*min(.6/np.abs(mix).max(),3.));sf.write(sys.argv[1],mix.astype(np.float32),SR,subtype='PCM_16');e=[round(float(np.sqrt((mix[k*SR:(k+1)*SR]**2).mean())),3) for k in range(60)];print('loudness each second',e)
