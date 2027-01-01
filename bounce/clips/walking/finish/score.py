"""music + background sounds for NEVER STOP WALKING, made from scratch (no samples but our own birds), timed to the story.
   final_audio.wav (voice + effects, untouched) + background + music that steps back under the voice -> audio/final_music.wav"""
import numpy as np, subprocess, os, sys
from scipy.signal import fftconvolve, butter, sosfilt
C=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; SR=48000; D=63.632; N=int((D+.1)*SR); r=np.random.RandomState(7)
tt=np.arange(N)/SR
def T(d): return np.arange(int(d*SR))/SR
def flt(x,kind,f): return sosfilt(butter(2,f,kind,fs=SR,output='sos'),x)
def band(x,lo,hi): return flt(flt(x,'high',lo),'low',hi)
def hz(m): return 440*2**((m-69)/12)
dry=np.zeros((2,N)); wet=np.zeros((2,N))
def put(t,x,g=1.,pan=0.,rev=.25):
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
    for i,m in enumerate(ms): put(t,strings(m,d,**k),g,(-.5,.5,-.2,.25,0)[i%5],.45)
def groove(a,b,beat,prog,mel,g=1.,bass=True,shk=True,inst=marimba):
    """a walking bounce from a to b: bass on the steps, plucks off the beat, a little tune"""
    n=int(round((b-a)/beat))
    for i in range(n):
        t=a+i*beat; ch=prog[(i//4)%len(prog)]
        if bass: put(t,pizz(ch[0]-12 if i%2==0 else ch[2]-24,.5),.5*g,-.1,.15)
        for c in ch[1:]: put(t+beat/2,pizz(c,.3),.17*g,.35,.3)
        if shk: put(t+beat/2,shaker(),.16*g,.4,.1); put(t,shaker(.05),.07*g,-.4,.1)
        for o,m in mel[i%len(mel)]: put(t+o*beat,inst(m),.34*g,-.25,.35)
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
chord(23.92,(69,70),1.3,.10,att=.9,bright=3000,trem=9); put(24.2,swell(1.05),.16,0,.3)
# light goes out 25.25: only a deep low note
put(25.25,drum(40,1.6),.8); chord(25.25,(26,38),3.1,.28,att=.05,bright=600)
for i in range(7): put(25.83+i*.52,pizz((38,39)[i%2],.5),.5,0,.3)
chord(27.25,(50,56),2.2,.1,att=.8,bright=1500); put(28.42,timp(32),.5); put(28.42,bell(68,2),.14,.3,.7)
# 4 CLIMB 29.54-30.95: one step up at a time, bulb on
for i in range(6): put(29.54+i*.235,pizz(50+(0,3,5,7,8,11)[i],.4),.5,-.3+.1*i,.3); put(29.54+i*.235,shaker(),.15)
chord(29.54,(50,57,62),1.35,.14,att=1.1)
for i,m in enumerate((74,78,81,86)): put(30.95+i*.05,bell(m,2),.2,.1*i,.6)
# 5 HE LOOKS 31.38-33.17: held breath, rising
chord(31.38,(74,75),1.75,.10,att=1.2,bright=3800,trem=11); put(31.38,swell(1.79,200,7000),.3,0,.3)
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
chord(37.58,(45,57,61,64),1.6,.15,att=.9,trem=8); put(38.3,swell(1.28),.3,0,.3)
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
put(54.9,swell(1.31,200,7000),.4,0,.3)
step(56.21,45,1.0,1.25); put(56.21,brass(57,.7),.25); put(56.21,brass(58,.7),.25)
# 9 SHE PRESSES IT 57.3-62.84: pulse that keeps getting quicker
t=57.3;k=0
while t<62.7:
    put(t,strings((38,38,39,38,41,38,44,45)[k%8],.1,.01,.08,1500),.5,0,.25); put(t,pizz((50,50,51,50,53,50,56,57)[k%8],.2),.3,.3*(-1)**k,.2)
    if k%4==0: put(t,drum(46,.5),.55,0,.2)
    if t>60: put(t,shaker(.06),.16,.3,.1)
    t+=max(.125,.26-(t-57.3)*.028);k+=1
step(59.84,44,.8,1.0); chord(60.0,(62,65,68),2.7,.13,att=2.2,bright=4000,trem=12); put(61.4,swell(1.44,200,8000),.45,0,.3)
# 10 EVERYBODY RUN 62.84-end
step(62.84,50,.7,1.3)
for i in range(6): put(62.84+i*.135,snare(),.3,.2,.2); put(62.84+i*.135,brass((62,65,69,68,69,74)[i],.1,.06),.24,0,.3); put(62.84+i*.27,drum(50,.35),.7)
# room: a soft hall
n=int(1.5*SR); e=np.exp(-np.arange(n)/SR*4.2); ir=np.array([flt(r.randn(n),'low',5200)*e for _ in (0,1)]); ir/=np.sqrt((ir**2).sum(1,keepdims=True)); ir[:,:int(.012*SR)]=0
hall=np.array([fftconvolve(wet[c],ir[c])[:N] for c in (0,1)]); music=dry+hall*1.1
# hard stops in the music, so the story's big moments land
g=np.ones(N)
def gate(a,b,v,f=.05):
    global g; m=np.clip(np.minimum((tt-a)/f,(b-tt)/f),0,1); g=np.minimum(g,1-(1-v)*np.clip(m,0,1))
gate(8.47,8.56,.1,.03); gate(25.14,25.25,.05,.03); gate(33.08,33.17,0,.03); gate(49.24,49.29,0,.02); gate(49.75,50.1,.25,.1); gate(56.12,56.21,0,.02); gate(62.79,62.84,0,.015)
music=flt(music*g,'high',32)
# ---- background sounds
import json; P=json.load(open(C+'plan.json'))['beats']; W=json.load(open(C+'timings.json'))
import glob; cuts=[0]
for i in range(53): cuts.append(cuts[-1]+len(glob.glob(C+f'segs/{i}/frames/*.png')))
cuts=[c/24 for c in cuts]; lk=[P[i]['look'] for i in range(53)]
def level(f):
    x=np.zeros(N)
    for i in range(53): x[int(cuts[i]*SR):int(cuts[i+1]*SR) if i<52 else N]=f(i,lk[i])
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
sp=np.where(tt<49.3,1.,np.where(tt<50.04,1-(tt-49.3)/.74*.7,np.where(tt<59.84,0,1+np.minimum(1,(tt-59.84)/2.)*.9))); ph=np.cumsum(52*np.maximum(sp,.3))/SR
on=np.clip(np.where(tt<49.3,1,np.where(tt<50.04,1-(tt-49.3)/.74,np.where(tt<59.84,0,np.minimum(1,(tt-59.84)/.15)*1.7))),0,2)
hum=(np.sin(2*np.pi*ph)+.5*np.sin(4*np.pi*ph)+.25*np.sin(6*np.pi*ph+1)+.8*band(r.randn(N),70,260)*(.7+.3*np.sin(2*np.pi*ph/6)))*on
top=set(range(21,25))|{27,28,29,32,35,38,46,50}; pull={0,1,30,31,51}
amb=sea*level(lambda i,l:(.085 if i in pull else .030 if i in top else .042))*1.0
amb+=wind*level(lambda i,l:.15 if i in top else .05 if l=='wk_night' else .07)
amb+=cr*level(lambda i,l:.026 if l=='wk_night' else .007 if l=='wk_dusk' and i not in pull else 0)
amb+=hum*level(lambda i,l:.016 if i in top|{31} else .03)
S=C+'../../../assets/sfx/'
def load(p,ch=1): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ar',str(SR),'-ac',str(ch),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,ch).T.astype(float)
for k,(t,p) in enumerate(((1.9,-.6),(4.6,.6),(6.6,-.4),(11.0,.5),(14.4,-.5),(16.9,.6),(44.3,-.6),(46.3,.5),(50.9,.5),(51.8,-.5))):
    x=load(S+f'bird_{k%4}.wav')[0]; x=x/np.abs(x).max()*.05; a=int(t*SR); amb[0,a:a+len(x)]+=x*(1-p)/2*1.4; amb[1,a:a+len(x)]+=x*(1+p)/2*1.4
# ---- mix: the music steps back whenever the voice talks
base=load(C+'audio/final_audio.wav',2); base=np.pad(base,((0,0),(0,max(0,N-base.shape[1]))))[:,:N]; vo=load(C+'audio/vo.wav')[0]; vo=np.pad(vo,(0,max(0,N-len(vo))))[:N]
w=int(.09*SR); env=np.sqrt(np.convolve(vo**2,np.hanning(w)/np.hanning(w).sum(),'same')); duck=1-.5*np.clip(env/ (.35*np.percentile(env,95)),0,1); w=int(.2*SR); duck=np.convolve(np.pad(duck,(w,w),'edge'),np.hanning(w)/np.hanning(w).sum(),'same')[w:-w]
rms=lambda x:np.sqrt((x**2).mean()); MG=float(os.environ.get('MG',.66)); music*=MG*rms(base)/rms(music); music=np.tanh(music*1.6)/1.6
music*=np.interp(tt,[33.9,34.6,43.4,43.7,50.2,50.6,57.2,57.6,62.7,62.84],[1,.72,.72,.85,.85,1,1,.62,.62,1]); mix=base+music*duck+amb*(1-.25*(1-duck)/.5)
fade=np.clip((N/SR-tt)/.06,0,1); mix*=fade
import wave
def save(p,x):
    w=wave.open(p,'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x.T,-1,1)*32767).astype('<i2').tobytes()); w.close()
O=os.environ.get('OUT','/dev/shm/wv/audio/'); save(O+'raw.wav',mix/max(1,np.abs(mix).max())); save(O+'music_only.wav',np.clip(music*duck,-1,1)); save(O+'amb_only.wav',amb)
subprocess.run(['ffmpeg','-y','-v','error','-i',O+'raw.wav','-af','volume=%.2fdB,alimiter=limit=.72:attack=3:release=60:level=0'%float(os.environ.get('DB',0)),'-ar','48000',O+'final_audio.wav'],check=True)
db=lambda x:round(20*np.log10(rms(x)+1e-9),1); print('voice+fx',db(base),'music',db(music*duck),'amb',db(amb),'peak',round(float(np.abs(mix).max()),2))
v=[round(20*np.log10(rms(base[:,int(a*SR):int(b*SR)])/rms((music*duck+amb)[:,int(a*SR):int(b*SR)])),1) for a,b in zip(range(0,60,4),range(4,64,4))]; print('voice over music+background, dB, every 4 s:',v)
