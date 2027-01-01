"""quiet sound bed for KEEP THE LIGHT ON: wind, rain and sea only, muffled indoors and open outside; soft breaths; a handful of very quiet touches. No music, no voice, no alarms.  -> OUT.wav"""
import sys,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,sosfiltfilt,resample_poly
import story as ST,cut as C
SR=48000;A='../../../assets/sfx/';T=60.;N=int(T*SR);r=np.random.RandomState(7);tt=np.arange(N)/SR
ST_=[0.]
ST_=[C.OUT[i] for i in range(1,17)]+[60.]
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x,axis=0)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x,axis=0)
def load(n):
    x,s=sf.read(A+n+'.wav',always_2d=True);x=x[:,[0,-1]];return resample_poly(x,SR,s,axis=0) if s!=SR else x
def slow(per,seed,lo=0.,hi=1.):                             # slow smooth random swell
    q=np.random.RandomState(seed).rand(int(T/per)+4);u=tt/per;i=u.astype(int);f=u-i;f=f*f*(3-2*f);return lo+(hi-lo)*(q[i]*(1-f)+q[i+1]*f)
def env(keys):                                              # one volume per scene, half-second soft changes
    e=np.interp(tt,*zip(*sum([[(ST_[i]+.0,keys[i]),(ST_[i+1]-.35,keys[i])] for i in range(16)],[])));return e
n2=r.randn(N,2);wind=bp(n2,90,420)*slow(2.3,1,.35,1)[:,None]+.45*bp(r.randn(N,2),420,900)*slow(1.7,2,0,1)[:,None]**2
whis=bp(r.randn(N,2),560,640,1)*slow(3.1,3,0,1)[:,None]**3*.25
sea=lp(r.randn(N,2),260)*(.25+.75*np.sin(np.pi*tt/4.6+.6)**2)[:,None]*1.4+bp(r.randn(N,2),900,3800)*(np.clip(np.sin(np.pi*tt/4.6+.1),0,1)**4)[:,None]*.35
x=load('amb_rain');rain=np.tile(x,(N//len(x)+1,1))[:N]
nz=lambda x:x/(np.sqrt((x**2).mean())+1e-9)
wind,sea,rain=nz(wind+whis),nz(sea),nz(rain);glass=nz(lp(rain,3200)+.35*lp(rain,500));inside=lp(wind*.8+rain*.5+sea*.35,620)
#        1    2    3    4    5    6    7    8    9    10   11   12   13   14   15   16
OUTD=env([1.,  0,   0,   0,   0,   0,   1.,  0,   0,   0,   0,  .10,  0,   0,   0,   0])
IND= env([.0, .62, .50, .46, .62, .58, .0,  .50, .0,  .0,  .0,  .0,  .58, .50, .36, .40])
AIR= env([.0,  0,   0,   0,   0,   0,   0,   0,  .20, .14, .17, .30,  0,   0,   0,   0])
#         1   2    3    4    5    6    7   8    9    10   11   12   13   14   15   16
RAIN=env([1.,.62,.50,.50,.60,.52,1.,.50,.42,.42,.46,.40,.62,.52,.44,.44])
mix=glass*RAIN[:,None]*.062+(wind*.42+rain*.34+sea*.52)*OUTD[:,None]*.060+inside*IND[:,None]*.050+lp(wind,420)*AIR[:,None]*.075
def put(x,t,g,pan=0.):
    i=int(t*SR);x=x[:max(0,N-i)];mix[i:i+len(x)]+=x*g*np.array([1-max(0,pan),1+min(0,pan)])
def fade(x,a=.02,b=.08):
    n=len(x);e=np.minimum(1,np.minimum(np.arange(n)/(a*SR),np.arange(n)[::-1]/(b*SR)));return x*e[:,None]
def breath(d,out=True,seed=0):
    n=int(d*SR);u=np.arange(n)/n;q=np.random.RandomState(seed).randn(n,2);c=nz(bp(q,350,1500)*.8+bp(q,1500,4200)*(.25 if out else .5));e=(np.clip(u/.18,0,1)*(1-u)**1.5 if out else np.sin(np.pi*u)**1.5*.55);return c*e[:,None]
put(breath(.55,False,1),C.at(3,.35),.012,-.1);put(breath(1.15,True,2),C.at(3,.9),.034,-.1)           # Dad breathes on the glass
d=int(1.85*SR);u=np.arange(d)/SR;rub=nz(bp(np.random.RandomState(4).randn(d,2),1200,2600))*(.4+.6*np.abs(np.sin(u*2*np.pi*1.1)))[:,None];put(fade(rub,.1,.2),C.at(3,2.3),.0055)   # finger on the glass
put(fade(lp(load('cloth_2'),2600)),C.at(4,.25),.10);put(fade(lp(load('cloth_0'),2600)),C.at(6,.45),.11)
put(fade(lp(load('door_close_1'),1100)),C.OUT[7]-.28,.16)                                          # the door, soft and low
for k in range(3): put(fade(lp(load(f'wood_knock_{k}'),900)),C.at(7,.55+k*1.15),.05,(-1)**k*.3)     # oars
for k,t in enumerate((.9,3.45)): put(breath(1.25,True,20+k),C.at(8,t),.022)                         # little Milo waiting
put(breath(.35,False,9),C.at(9,.55),.02);put(breath(.5,False,31),C.at(11,.9),.016);put(breath(.9,True,32),C.at(11,1.45),.018);put(breath(.45,False,33),C.at(11,3.3),.018);put(breath(1.1,True,34),C.at(11,3.8),.018)
put(breath(1.3,True,41),C.at(14,2.9),.018);put(breath(1.35,True,42),C.at(15,.55),.032,.1)              # the breath that comes by itself
d=int(2.15*SR);rub=nz(bp(np.random.RandomState(5).randn(d,2),1200,2600))*(.4+.6*np.abs(np.sin(np.arange(d)/SR*2*np.pi*.95)))[:,None];put(fade(rub,.1,.25),C.at(15,1.95),.0050)
put(breath(.5,False,51),C.at(16,.8),.014);put(breath(1.5,True,52),C.at(16,1.4),.02)
mix*=np.minimum(1,np.minimum(tt/.35,(T-tt)/1.3))[:,None].clip(0,1);mix=sosfiltfilt(butter(2,45,'high',fs=SR,output='sos'),mix,axis=0)
g=.42/np.abs(mix).max();mix=np.tanh(mix*min(g,3.2)*1.0);sf.write(sys.argv[1],mix.astype(np.float32),SR,subtype='PCM_16');print('sound',round(T,2),'s peak',round(float(np.abs(mix).max()),3))
