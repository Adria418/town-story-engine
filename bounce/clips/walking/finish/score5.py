# made from score.py + score2.py: same instruments and hits, moved to the timing with breaks (warp.py), plus the cheering crowd
"""music + background sounds for NEVER STOP WALKING, made from scratch (no samples but our own birds), timed to the story.
   final_audio.wav (voice + effects, untouched) + background + music that steps back under the voice -> audio/final_music.wav"""
import numpy as np, subprocess, os, sys, json
from scipy.signal import fftconvolve, butter, sosfilt
C=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; SR=48000; D=json.load(open('/dev/shm/wv/new/timings.json'))['duration']; N=int((D+.1)*SR); r=np.random.RandomState(7)
tt=np.arange(N)/SR
sys.path.insert(0,C+'finish');from warp import to,old,g as g_,o as o_
end=g_[-1]; ot=np.where(tt<end,np.interp(tt,g_,o_),o_[-1]+tt-end)      # ot = the old second that plays now
def T(d): return np.arange(int(d*SR))/SR
def flt(x,kind,f): return sosfilt(butter(2,f,kind,fs=SR,output='sos'),x)
def band(x,lo,hi): return flt(flt(x,'high',lo),'low',hi)
def hz(m): return 440*2**((m-69)/12)
dry=np.zeros((2,N)); wet=np.zeros((2,N))
def put(t,x,g=1.,pan=0.,rev=.25): put_(to(t),x,g,pan,rev)
def put_(t,x,g=1.,pan=0.,rev=.25):
    a=int(t*SR)
    if a<0 or a>=N: return
    x=x[:N-a]; L=np.cos((pan+1)*np.pi/4)*g; R=np.sin((pan+1)*np.pi/4)*g
    for c,k in ((0,L),(1,R)): dry[c,a:a+len(x)]+=x*k; wet[c,a:a+len(x)]+=x*k*rev
# ---- instruments
def pizz(m,d=.55):
    t=T(d); f=hz(m); return sum(np.sin(2*np.pi*f*k*t*(1+.0002*k*k))*np.exp(-t*(6+3.2*k))/k**1.1 for k in range(1,8))*np.minimum(1,t/.002)*.5
def marimba(m,d=.7):
    t=T(d); f=hz(m); return (np.sin(2*np.pi*f*t)*np.exp(-t*7)+.35*np.sin(2*np.pi*f*3.93*t)*np.exp(-t*22)+.1*np.sin(2*np.pi*f*9.2*t)*np.exp(-t*50))*np.minimum(1,t/.0015)
def bell(m,d=2.):
    t=T(d); f=hz(m); return (np.sin(2*np.pi*f*t)*np.exp(-t*2.6)+.4*np.sin(2*np.pi*f*2*t+.3)*np.exp(-t*4)+.2*np.sin(2*np.pi*f*4.1*t)*np.exp(-t*9))*np.minimum(1,t/.002)*.6
def strings(m,d,att=.15,rel=.25,bright=1800,trem=0):
    n=int((d+rel)*SR); t=np.arange(n)/SR; x=np.zeros(n); f=hz(m)
    for k in range(5):
        p=f*(1+r.uniform(-.004,.004))*t+r.rand()+.003*np.sin(2*np.pi*(5+r.rand())*t+r.rand()*6); x+=2*(p%1)-1
    x=flt(flt(x,'low',bright),'low',bright*1.5)/5; e=np.minimum(1,t/att)*np.clip((d+rel-t)/rel,0,1)
    if trem: e=e*(.55+.45*np.sin(2*np.pi*trem*t))
    return x*e
def brass(m,d,rel=.25):
    n=int((d+rel)*SR); t=np.arange(n)/SR; f=hz(m); x=np.zeros(n)
    for k in range(1,14): x+=np.sin(2*np.pi*f*k*t+k)*np.exp(-k*.16/(.25+np.minimum(1,t/.09)*np.exp(-t*.7)))/k**.7
    return x*np.minimum(1,t/.03)*np.clip((d+rel-t)/rel,0,1)*.35
def drum(f=52,d=.9,hit=1.):
    t=T(d); return (np.sin(2*np.pi*(f*t+4*(1-np.exp(-t*28))))*np.exp(-t*5.5)+.25*hit*flt(r.randn(len(t)),'low',900)*np.exp(-t*45))*np.minimum(1,t/.002)
def timp(m,d=1.4): t=T(d); f=hz(m); return (np.sin(2*np.pi*f*t)*np.exp(-t*3.4)+.5*np.sin(2*np.pi*f*1.5*t)*np.exp(-t*5)+.3*np.sin(2*np.pi*f*1.99*t)*np.exp(-t*7))*np.minimum(1,t/.003)
def shaker(d=.09): t=T(d); return flt(r.randn(len(t)),'high',5200)*np.sin(np.pi*np.minimum(1,t/d))**2*.5
def snare(d=.18): t=T(d); return (band(r.randn(len(t)),900,6500)*np.exp(-t*24)+.6*np.sin(2*np.pi*190*t)*np.exp(-t*30))
def swell(d,lo=300,hi=5000): t=T(d); return band(r.randn(len(t)),lo,hi)*(t/d)**2.6*np.minimum(1,(d-t)/.02)
def chord(t,ms,d,g,**k):
    d=to(t+d)-to(t); t=to(t)
    for i,m in enumerate(ms): put_(t,strings(m,d,**k),g,(-.5,.5,-.2,.25,0)[i%5],.45)
def groove(a,b,beat,prog,mel,g=1.,bass=True,shk=True,inst=marimba):
    """a walking bounce from a to b: bass on the steps, plucks off the beat, a little tune"""
    a,b=to(a),to(b); n=int(round((b-a)/beat))
    for i in range(n):
        t=a+i*beat; ch=prog[(i//4)%len(prog)]
        if bass: put_(t,pizz(ch[0]-12 if i%2==0 else ch[2]-24,.5),.5*g,-.1,.15)
        for c in ch[1:]: put_(t+beat/2,pizz(c,.3),.17*g,.35,.3)
        if shk: put_(t+beat/2,shaker(),.16*g,.4,.1); put_(t,shaker(.05),.07*g,-.4,.1)
        for o,m in mel[i%len(mel)]: put_(t+o*beat,inst(m),.34*g,-.25,.35)
Dm=(50,62,65,69);Bb=(46,62,65,70);Gm=(43,62,67,70);A=(45,61,64,69);F=(53,65,69,72);Cc=(48,64,67,72);DM=(50,62,66,69);G=(43,62,67,71);AM=(45,61,64,69)
# 1 DAY 0-8.54: bouncy walk in D minor, one pluck per step
b=.5; M=[[(0,74),(.5,77)],[(0,76)],[(0,74),(.5,72)],[(0,69)],[(0,70),(.5,74)],[(0,72)],[(0,70),(.5,69)],[(0,67)]]
groove(.04,8.54,.5,[Dm,Dm,Bb,A],M); chord(0,(38,50,57),4,.16,att=.02); chord(4.04,(46,53,62),2,.13); chord(6.04,(45,57,61),2.4,.13); put(0,drum(),.5)
# 1b NIGHT SHIFT 8.54-10.75: the same tune, asleep, on bells; then day again to 12.33
for i,m in enumerate((74,77,76,74,72,69,70,69)): put(8.54+i*.276,bell(m+12,1.4),.17,.2*(-1)**i,.6)
chord(8.54,(50,57,65),2.1,.13,att=.2)
groove(10.75,12.25,.5,[Dm],M[4:])
# 2 THE WALL 12.33-18.46
put(12.33,timp(38),.55); chord(12.33,(26,38,45,53),3.0,.27,att=.25,bright=900); put(13.75,timp(38),.35); chord(13.75,(62,65,68),1.6,.09,att=.4,bright=2500)
for i,m in enumerate((74,69,68,65)): put(13.75+i*.42,bell(m,1.6),.16,-.3+.2*i,.6)
groove(15.46,18.46,.5,[Gm,A],[[(0,70)],[(0,74),(.5,72)],[(0,70)],[]],.85); chord(15.46,(43,55,62),2.8,.11)
# 3 NIGHT 18.46-25.25: sneaking, low strings
chord(18.46,(38,50),1.0,.2,att=.1,bright=800); put(19.5,timp(33),.6); put(19.93,timp(33),.6)
chord(19.5,(33,45,51),1.8,.2,att=.03,bright=900); chord(21.33,(38,45,53),2.5,.16,bright=1100)
for i in range(9):
    t=20.5+i*.5; put(t,pizz((38,45,44,45)[i%4],.5),.5,-.1,.25)
    if i%2: put(t,bell((77,76,74,73)[i//2%4],1.3),.12,.35,.6)
chord(23.92,(69,70),1.3,.10,att=.9,bright=3000,trem=9); put(24.2,swell(to(24.2+1.05)-to(24.2)),.16,0,.3)
# light goes out 25.25: only a deep low note
put(25.25,drum(40,1.6),.8); chord(25.25,(26,38),3.1,.28,att=.05,bright=600)
for i in range(7): put(25.83+i*.52,pizz((38,39)[i%2],.5),.5,0,.3)
chord(27.25,(50,56),2.2,.1,att=.8,bright=1500); put(28.42,timp(32),.5); put(28.42,bell(68,2),.14,.3,.7)
# 4 CLIMB 29.54-30.95: one step up at a time, bulb on
for i in range(6): put(29.54+i*.235,pizz(50+(0,3,5,7,8,11)[i],.4),.5,-.3+.1*i,.3); put(29.54+i*.235,shaker(),.15)
chord(29.54,(50,57,62),1.35,.14,att=1.1)
for i,m in enumerate((74,78,81,86)): put(30.95+i*.05,bell(m,2),.2,.1*i,.6)
# 5 HE LOOKS 31.38-33.17: held breath, rising
chord(31.38,(74,75),1.75,.10,att=1.2,bright=3800,trem=11); put(31.38,swell(to(31.38+1.79)-to(31.38),200,7000),.3,0,.3)
for i in range(3): put(31.9+i*.45,drum(45,.6,.3),.35)
# 6 THE GIANT 33.17-43.58: heavy steps, brass
def step(t,c,d,g=1.):
    put(t,drum(44,1.2),1.0*g,0,.3); put(t,timp(c-12),.6*g,0,.35)
    for m in (c-12,c-5,c,c+3): put(t,brass(m,d),.16*g,(-.4,.3,0,.45)[m%4],.45)
    put(t,brass(c-24,d),.3*g,0,.3)
step(33.17,50,1.15,1.15); step(34.54,46,.9); put(34.0,drum(),.5)
mot=(62,65,64,61)
for i in range(6): put(33.85+i*.34,strings(mot[i%4]+(0 if i<4 else 2),.25,.03,.15,2600),.24,.3*(-1)**i,.4)
step(35.62,43,.7,.8)
for i,(t,m) in enumerate(((36.42,62),(36.79,65),(37.14,69))): put(t,brass(m,.3),.3,0,.4); put(t,timp(38),.45)
chord(37.58,(45,57,61,64),1.6,.15,att=.9,trem=8); put(38.3,swell(to(38.3+1.28)-to(38.3)),.3,0,.3)
step(39.58,50,1.5,1.25); chord(39.58,(62,69,74,77),1.6,.2,att=.05,bright=3500); chord(41.17,(46,58,62,65),1.5,.15); chord(42.67,(45,57,61,64),.9,.16,att=.1)
for i in range(8): put(41.17+i*.3,pizz((50,57,62,57)[i%4],.3),.35,.2,.3)
# 7 EVERYBODY CHEERED 43.58-49.25: the tune again, now in a happy major key
H=[[(0,74),(.5,78)],[(0,81)],[(0,79),(.5,78)],[(0,76)],[(0,74),(.5,76)],[(0,78)],[(0,76),(.5,74)],[(0,73)]]
put(43.58,drum(),.5); groove(43.58,49.1,.46,[DM,G,DM,AM],H,1.1); chord(43.58,(50,62,66,69),2.3,.12,att=.03); chord(45.9,(55,62,67,71),1.9,.1); chord(47.8,(57,61,64),1.3,.1)
# 49.29 EVERYTHING STOPS, then a soft rest
put(49.29,timp(38),.6)
for i,m in enumerate((74,78,81,86,85,81)): put(50.3+i*.36,bell(m,2.2),.18,.3*(-1)**i,.7)
chord(50.1,(50,57,66,69),2.5,.14,att=.5,bright=1600)
# 8 SHE TURNS 52.58-56.21
chord(52.58,(38,44),3.5,.24,att=.3,bright=700); chord(53.25,(68,69),2.9,.09,att=2.0,bright=3500,trem=10)
for i in range(6): put(53.0+i*.52,drum(42,.6,.3),.35+.05*i)
put(54.9,swell(to(54.9+1.31)-to(54.9),200,7000),.4,0,.3)
step(56.21,45,1.0,1.25); put(56.21,brass(57,.7),.25); put(56.21,brass(58,.7),.25)
# 9 SHE PRESSES IT 57.3-62.84: pulse that keeps getting quicker
t=to(57.3);k=0;t0,t1=t,to(62.7)
while t<t1:
    u=(t-t0)/(t1-t0)
    put_(t,strings((38,38,39,38,41,38,44,45)[k%8],.1,.01,.08,1500),.5,0,.25); put_(t,pizz((50,50,51,50,53,50,56,57)[k%8],.2),.3,.3*(-1)**k,.2)
    if k%4==0: put_(t,drum(46,.5),.55,0,.2)
    if u>.5: put_(t,shaker(.06),.16,.3,.1)
    t+=.27-.15*u;k+=1
step(59.84,44,.8,1.0); chord(60.0,(62,65,68),2.7,.13,att=2.2,bright=4000,trem=12); put(61.4,swell(to(61.4+1.44)-to(61.4),200,8000),.45,0,.3)
# 10 EVERYBODY RUN 62.84-end
step(62.84,50,.7,1.3)
t=to(62.84);i=0                       # RUN, and the chase goes on to the very end
while t<D-.16:
    put_(t,snare(),.3,.2,.2); put_(t,brass((62,65,69,68,69,74,72,69)[i%8],.1,.06),.24,0,.3)
    if i%2==0: put_(t,drum(50,.35),.7)
    t+=.135;i+=1
put_(D-.42,timp(38),.7); [put_(D-.42,brass(m,.3,.1),.26,0,.3) for m in (50,57,62,69)]
# room: a soft hall
n=int(1.5*SR); e=np.exp(-np.arange(n)/SR*4.2); ir=np.array([flt(r.randn(n),'low',5200)*e for _ in (0,1)]); ir/=np.sqrt((ir**2).sum(1,keepdims=True)); ir[:,:int(.012*SR)]=0
hall=np.array([fftconvolve(wet[c],ir[c])[:N] for c in (0,1)]); music=dry+hall*1.1
# hard stops in the music, so the story's big moments land
g=np.ones(N)
def gate(a,b,v,f=.05):
    global g; a,b=to(a),to(b); m=np.clip(np.minimum((tt-a)/f,(b-tt)/f),0,1); g=np.minimum(g,1-(1-v)*np.clip(m,0,1))
gate(8.47,8.56,.1,.03); gate(25.14,25.25,.05,.03); gate(33.08,33.17,0,.03); gate(49.24,49.29,0,.02); gate(49.75,50.1,.25,.1); gate(56.12,56.21,0,.02); gate(62.79,62.84,0,.015)
music=flt(music*g,'high',32)
# ---- background sounds
P=json.load(open(C+'../walking_v5/plan.json'))['beats']; cuts=json.load(open('/dev/shm/wv/new/knots.json'))['new']+[D]; lk=[b['look'] for b in P]
def level(f):
    x=np.zeros(N)
    for i in range(54): x[int(cuts[i]*SR):int(cuts[i+1]*SR) if i<53 else N]=f(i,lk[i])
    w=int(.12*SR); return np.convolve(np.pad(x,(w,w),'edge'),np.hanning(w)/np.hanning(w).sum(),'same')[w:-w]
sea=np.zeros((2,N))
for c in (0,1):
    lo,hi=band(r.randn(N),90,700),band(r.randn(N),700,4500)
    ph=2*np.pi*tt/5.3+c*.7; s1=np.clip(np.sin(ph),0,1)**1.6; s2=np.clip(np.sin(ph*.77+2),0,1)**2
    sea[c]=lo*(.35+.65*s1+.4*s2)+.55*hi*(.12+.9*np.clip(np.sin(ph-.6),0,1)**3+.5*s2**2)
gust=.6+.4*np.sin(2*np.pi*tt/7.1)+.25*np.sin(2*np.pi*tt/2.9+1); wind=np.array([band(r.randn(N),220,760)*np.roll(gust,int(c*.3*SR)) for c in (0,1)])
cr=np.zeros((2,N))
for f,per,pan,a in ((4350,.52,-.6,1),(4720,.61,.5,.8),(3980,.74,.1,.55)):
    ph=(tt+r.rand())%per; pulse=np.where(ph<.2,np.clip(np.sin(2*np.pi*ph*25),0,1)*np.sin(np.pi*ph/.2),0); x=np.sin(2*np.pi*f*tt)*pulse*a; cr[0]+=x*(1-pan)/2; cr[1]+=x*(1+pan)/2
# the road itself: a low machine hum that is always there, and is suddenly gone when the road stops
sp=np.where(ot<49.3,1.,np.where(ot<50.04,1-(ot-49.3)/.74*.7,np.where(ot<59.84,0,1+np.minimum(1,(ot-59.84)/2.)*.9))); ph=np.cumsum(52*np.maximum(sp,.3))/SR
on=np.clip(np.where(ot<49.3,1,np.where(ot<50.04,1-(ot-49.3)/.74,np.where(ot<59.84,0,np.minimum(1,(ot-59.84)/.15)*1.7))),0,2)
hum=(np.sin(2*np.pi*ph)+.5*np.sin(4*np.pi*ph)+.25*np.sin(6*np.pi*ph+1)+.8*band(r.randn(N),70,260)*(.7+.3*np.sin(2*np.pi*ph/6)))*on
top=set(range(21,25))|{27,28,29,32,35,38,46,50}; pull={0,1,30,31,51}
amb=sea*level(lambda i,l:(.085 if i in pull else .030 if i in top else .042))*1.0
amb+=wind*level(lambda i,l:.15 if i in top else .05 if l=='wk_night' else .07)
amb+=cr*level(lambda i,l:.026 if l=='wk_night' else .007 if l=='wk_dusk' and i not in pull else 0)
amb+=hum*level(lambda i,l:.016 if i in top|{31} else .03)
S=C+'../../../assets/sfx/'
def load(p,ch=1): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ar',str(SR),'-ac',str(ch),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,ch).T.astype(float)
for k,(t,p) in enumerate(((1.9,-.6),(4.6,.6),(6.6,-.4),(11.0,.5),(14.4,-.5),(16.9,.6),(44.3,-.6),(46.3,.5),(50.9,.5),(51.8,-.5))):
    x=load(S+f'bird_{k%4}.wav')[0]; x=x/np.abs(x).max()*.05; a=int(to(t)*SR); amb[0,a:a+len(x)]+=x*(1-p)/2*1.4; amb[1,a:a+len(x)]+=x*(1+p)/2*1.4

HERE=C+'finish'
from scipy.ndimage import uniform_filter1d as uni
def smooth(x,s): return uni(uni(x,int(s*SR),mode='nearest'),int(s*SR),mode='nearest')
base=load('/dev/shm/wv/new/audio/final_audio.wav',2); base=np.pad(base,((0,0),(0,max(0,N-base.shape[1]))))[:,:N]; vo=load('/dev/shm/wv/new/audio/vo.wav')[0]; vo=np.pad(vo,(0,max(0,N-len(vo))))[:N]
k=smooth(vo*base.mean(0),.11)/(smooth(vo**2,.11)+1e-6); k=np.clip(np.where(smooth(vo**2,.11)>1e-5,k,1.2),.9,1.35); voice=vo*k; fx=base-voice
H=[] # picture hits: time, strength 0..1, freeze seconds
new=np.zeros((2,N)); nw=np.zeros((2,N)); far=np.zeros((2,N))
def HA(h): H.append([to(h[0])]+h[1:])
def put2(t,x,g,pan=0.,rev=.35,bus=None): put3(to(t),x,g,pan,rev,bus)
def put3(t,x,g,pan=0.,rev=.35,bus=None):
    a=int(t*SR); b=new if bus is None else bus
    if a<0: x=x[-a:];a=0
    x=x[:N-a]; L,R=np.cos((pan+1)*np.pi/4)*g*1.2,np.sin((pan+1)*np.pi/4)*g*1.2; b[0,a:a+len(x)]+=x*L; b[1,a:a+len(x)]+=x*R; nw[0,a:a+len(x)]+=x*L*rev; nw[1,a:a+len(x)]+=x*R*rev
def impact(size):
    """crack + body (with overtones a phone can play) + falling bass + debris tail"""
    d=.7+1.5*size; t=T(d); f=30+(95+45*size)*np.exp(-t*(9-3*size)); ph=2*np.pi*np.cumsum(f)/SR
    sub=np.sin(ph)*np.exp(-t*(5.2-2.9*size)); body=np.tanh(3.2*np.sin(ph*2+.4)*np.exp(-t*9))*.55+np.tanh(2.5*band(r.randn(len(t)),90,420)*np.exp(-t*11)*2)*.5
    crack=band(r.randn(len(t)),1500,7500)*np.exp(-t*70)*.9+band(r.randn(len(t)),500,2200)*np.exp(-t*26)*.6
    tail=band(r.randn(len(t)),60,900)*np.exp(-t*(4.2-2*size))*.35*(1+.5*np.sin(2*np.pi*13*t))
    x=sub*.95+body+crack*(.5+.5*size)+tail; return x/np.abs(x).max()*np.minimum(1,t/.0008)*np.clip((d-t)/.1,0,1)
def suck(d,f1=5000):                            # a reversed hall: it grows, then is cut off dead
    t=T(d); return (band(r.randn(len(t)),250,f1)+.5*band(r.randn(len(t)),80,300))*(t/d)**3.2*np.minimum(1,(d-t)/.006)
def creak(d,f=170):                             # rope and timber under load
    t=T(d); rate=9+22*np.sin(np.pi*t/d)**2+4*np.sin(2*np.pi*1.7*t); p=(np.cumsum(rate)/SR)%1; x=np.exp(-p*9)*np.sin(2*np.pi*f*(1+.25*np.sin(np.pi*t/d))*t*3.1)+np.exp(-p*14)*band(r.randn(len(t)),500,2600)*.8
    return x*np.sin(np.pi*t/d)**.7
def breath(d,lo=120,hi=700): t=T(d); return (band(r.randn(len(t)),lo,hi)*(1+.35*np.sin(2*np.pi*23*t)))*np.sin(np.pi*(t/d)**.7)**1.5
def clunk(): t=T(.5); return sum(np.sin(2*np.pi*f*t)*np.exp(-t*q) for f,q in ((310,20),(523,30),(1240,45),(88,13)))*.4+band(r.randn(len(t)),900,6000)*np.exp(-t*90)
def motor(d,f0,f1):
    t=T(d); f=f0+(f1-f0)*(t/d)**1.4; ph=2*np.pi*np.cumsum(f)/SR; return (np.tanh(2*np.sin(ph)+np.sin(2*ph+.5))+.5*np.sin(ph*6)*np.sin(ph/5)+.6*band(r.randn(len(t)),150,900))*np.minimum(1,t/.1)*np.clip((d-t)/.08,0,1)
# duck[] = how much of everything but the voice is let through before/after each hit
let=np.ones(N); musicgate=np.ones(N); muff=np.zeros(N)
def hit(t,size,hush=.0,pull=0.,after=0.,frz=0.,g=1.,pan=0.,show=None):
    global let,muff; t=to(t)
    if pull: put3(t-hush-pull,suck(pull),.34*size,0,.15)
    if hush: m=np.clip(np.minimum((tt-(t-hush))/.012,(t-tt)/.003),0,1); let=np.minimum(let,1-m*.97)
    if after: muff=np.maximum(muff,np.where(tt>=t,np.clip(1-(tt-t)/after,0,1)**.8,0))         # ears ring: the world goes dull, then comes back
    put3(t,impact(size),(.42+.5*size)*g,pan,.45)
    s=size if show is None else show
    if s: H.append([t,round(s,2),frz])
hit(.60,.35,.05,.35,show=.3)                                                    # the chair goes over
put2(1.45,band(r.randn(int(.7*SR)),300,4000)*np.exp(-T(.7)*5),.28,.1,.5)         # splash, far down
hit(19.50,.75,.10,0,0,0,.95,show=.55); hit(19.89,.8,0,0,.5,0,.95,show=.65)       # THUMP. THUMP.
put2(20.99,breath(.95,60,420),.55,0,.8); HA([21.0,.25,0])
# the giant walking, heard through the wall: closer and closer, long before we see her
stp=lambda m: flt(impact(.55),'low',m)
for t,m,g in ((8.62,150,.16),(9.5,150,.16),(18.6,170,.30),(19.05,170,.34),(20.75,190,.34),(21.6,170,.26),(22.45,170,.26),(23.3,170,.28),(24.15,190,.33),(25.95,190,.30),(26.8,190,.33),(27.65,200,.36),(28.5,220,.42),(29.35,260,.5),(30.0,330,.6),(30.6,420,.68)): put2(t,stp(m),g,0,.9)
# the light dies: snap, power running down, then only her steps and the crickets
put2(25.17,clunk(),.5,0,.5); t_=T(.9); put2(25.17,np.tanh(2*np.sin(2*np.pi*np.cumsum(240*np.exp(-t_*3.2)+25)/SR))*np.exp(-t_*3),.3,0,.4); HA([25.17,.25,0])
for t,d,f,p in ((2.1,.55,170,-.5),(4.5,.6,150,.4),(5.9,.5,190,-.3),(9.7,.7,140,.2),(11.1,.5,175,.5),(22.0,.7,135,-.4),(29.6,.45,230,.1),(30.2,.4,250,-.1),(60.95,.9,105,.2),(61.7,.9,90,-.2)): put2(t,creak(d,f),.15 if t<60 else .42,p,.3)
put2(12.35,flt(impact(.6),'low',260),.45,0,.9); HA([12.35,.2,0])
put2(30.95,clunk(),.22,.2,.5)
# nothing there: the air goes thin, one heartbeat, then she fills the whole screen
muff=np.maximum(muff,np.clip(np.minimum((ot-32.0)/.1,(33.1-ot)/.01),0,1)*.9)
hit(33.17,1.,.16,.75,.5,.07)
for t,s in ((33.98,.5),(34.54,.68),(34.83+.35,.5)): hit(t,s,show=s*.75)
for i,t in enumerate((36.42,36.79)): put2(t,clunk(),.3+.05*i,0,.3); HA([t,.18,0])
hit(37.14,.6,.05,0,show=.45)
hit(39.58,.95,.14,.7,.4,.05); put2(39.6,breath(2.2,200,1600),.22,0,.6)
# the whole town cheers: real crowd, left and right different, right after "Everybody cheered"
cw=json.load(open('/dev/shm/wv/new/timings.json')); ci=cw['words'].index('cheered.'); c0=cw['times'][ci][1]-.16; c1=cw['times'][ci+1][0]; cl=c1-c0+.75; q=T(cl)
ce=np.minimum(1,q/.14)*np.where(q<c1-c0-.12,1,np.exp(-(q-(c1-c0-.12))*5.0))*np.clip((cl-q)/.1,0,1)
cs,ap=load(S+'cheer_0.wav')[0],load(S+'applause_0.wav')[0]; cheer=np.zeros((2,N)); a_=int(c0*SR); rm=lambda x:np.sqrt((x**2).mean()); vr_=rm(voice[np.abs(voice)>.02])
for c in (0,1):
    x=cs[int((.45+2.6*c)*SR):][:len(q)]; y=ap[int((1.6+2.2*c)*SR):][:len(q)]; x=band(x,160,9000)
    cheer[c,a_:a_+len(q)]=(x/rm(x)*.80+y/rm(y)*.36)*ce*vr_*float(os.environ.get('CHEER',.9))
# the road stops: brakes, last clank, and the hum is simply gone
q=T(.72); put2(49.32,np.sin(2*np.pi*np.cumsum(900-620*(q/.72)**.7+30*np.sin(2*np.pi*31*q))/SR)*np.sin(np.pi*q/.72)**.8*(.6+.4*band(r.randn(len(q)),20,90)),.05,0,.4)
hit(49.29,.55,.04,0,show=.35); hit(50.52,.5,.03,0,show=.4)
put2(52.62,breath(1.1,90,900),.5,-.2,.5); put2(52.62,creak(.8,70),.25,0,.6); HA([52.7,.25,0])
muff=np.maximum(muff,np.clip(np.minimum((ot-54.2)/.25,(56.1-ot)/.02),0,1)*.75); put2(54.3,breath(1.1,120,620),.26,0,.7)
hit(56.21,1.,.12,.42,1.1,.1,1.08)                                                # the book
put2(57.55,breath(.75,55,480),.95,0,.6); HA([57.6,.45,0])
hit(59.84,.85,.10,.5,.25,.06); put2(59.84,clunk(),.6,0,.4); put2(59.95,motor(2.85,45,128),.17,0,.2)
hit(61.5,.5,show=.35)
hit(62.84,.95,.09,.6,0,0); [put2(62.84+i*.11,flt(impact(.3),'low',1800),.30,(-.5,.5)[i%2],.2) for i in range(1,7)]
n=int(2.4*SR); e=np.exp(-np.arange(n)/SR*2.7); ir=np.array([flt(r.randn(n),'low',3600)*e for _ in (0,1)]); ir/=np.sqrt((ir**2).sum(1,keepdims=True)); ir[:,:int(.02*SR)]=0; big=np.array([fftconvolve(nw[c],ir[c])[:N] for c in (0,1)])
# the old effects get the room they are in: open street, hard wall echo, thin air on top
ir2=np.zeros((2,int(.5*SR)))
for d,a in ((.031,.5),(.067,.36),(.113,.25),(.171,.16),(.26,.1)): ir2[0,int(d*SR)]=a; ir2[1,int(d*1.13*SR)]=a
echo=np.array([fftconvolve(flt(fx[c],'low',2600),ir2[c])[:N] for c in (0,1)]); night=level(lambda i,l:.75 if l=='wk_night' else .45 if i in (10,11) else .22)
fx2=fx+echo*night
# background: wider, closer, and it breathes with the picture
amb*=level(lambda i,l:2.1 if i in {0,31,51} else 1.5 if l=='wk_night' or i in top else 1.35)
def dull(x): lo=flt(flt(x,'low',420),'low',600); return x*(1-muff)+lo*muff*.9
rmsr=lambda x:np.sqrt((x**2).mean()); music*=.40*rmsr(base)/rmsr(music); music=np.tanh(music*1.6)/1.6
music*=np.interp(ot,[33.9,34.6,43.4,43.7,50.2,50.6,57.2,57.6,62.7,62.84],[1,.75,.75,.9,.9,1,1,.66,.66,1])
env=np.sqrt(np.maximum(smooth(vo**2,.045),0)); duck=smooth(1-.5*np.clip(env/(.35*np.percentile(env,95)),0,1),.1)
under=dull(music*duck+amb*(1-.3*(1-duck)/.5)); hits=new+big*.9; hd=1-.38*np.clip(env/(.35*np.percentile(env,95)),0,1)*(1-np.exp(-0))   # hits
talk=np.clip(env/(.35*np.percentile(env,95)),0,1); since=np.full(N,9.)
for t,s,f in H:
    m=tt>=t; since=np.where(m,tt-t,since)
hg=1-.55*smooth(talk*np.clip((since-.14)/.12,0,1),.02)                          # the crack is free, the long tail makes way for the next word
mix=voice+cheer+(fx2*np.minimum(1,let+.0)+under*let)+hits*hg*.92
mix*=np.clip((N/SR-tt)/.06,0,1)
import wave,json
def save(p,x):
    w=wave.open(p,'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x.T,-1,1)*32767).astype('<i2').tobytes()); w.close()
O=os.environ.get('OUT','/dev/shm/wv/audio/'); g0=10**(float(os.environ.get('DB','-0.8'))/20); pk=np.abs(mix).max()*g0; 
m32=(mix*g0).T.astype('<f4').tobytes(); subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar','48000','-ac','2','-i','-','-af','alimiter=limit=.84:attack=2:release=90:level=0','-ar','48000',O+'final_audio.wav'],input=m32,check=True)
json.dump(sorted(H),open(HERE+'/hits5.json','w')); db=lambda x:round(float(20*np.log10(rmsr(x)+1e-9)),1)
print('voice',db(voice),'old fx',db(fx),'music',db(music*duck),'background',db(amb),'new hits',db(hits*hg),'peak before limit',round(float(pk),2))
for t in (19.5,33.17,39.58,56.21,59.84,62.84):
    t=to(t); a=int(t*SR); print(round(t,2),'just before',db(mix[:,a-int(.07*SR):a-240]),'hit',db(mix[:,a:a+int(.12*SR)]))

print('cheer',db(cheer[:,a_:a_+len(q)]),'voice while talking',db(voice[np.abs(voice)>.02]),round(c0,2),round(c0+cl,2))
