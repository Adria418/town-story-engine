"""second sound version: perspective, near-silence before the hits, layered hits, a hall around the effects, and the giant's
   far-off steps at night. Same voice at the same level. Hits are shared with the picture (hits.json: shake + tiny freeze)."""
import os
HERE=os.path.dirname(os.path.abspath(__file__)); src=open(HERE+'/score.py').read(); exec(compile(src[:src.index('# ---- mix')],HERE+'/score.py','exec'))
from scipy.ndimage import uniform_filter1d as uni
def smooth(x,s): return uni(uni(x,int(s*SR),mode='nearest'),int(s*SR),mode='nearest')
base=load(C+'audio/final_audio.wav',2); base=np.pad(base,((0,0),(0,max(0,N-base.shape[1]))))[:,:N]; vo=load(C+'audio/vo.wav')[0]; vo=np.pad(vo,(0,max(0,N-len(vo))))[:N]
k=smooth(vo*base.mean(0),.11)/(smooth(vo**2,.11)+1e-6); k=np.clip(np.where(smooth(vo**2,.11)>1e-5,k,1.2),.9,1.35); voice=vo*k; fx=base-voice
H=[] # picture hits: time, strength 0..1, freeze seconds
new=np.zeros((2,N)); nw=np.zeros((2,N)); far=np.zeros((2,N))
def put2(t,x,g,pan=0.,rev=.35,bus=None):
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
    global let,muff
    if pull: put2(t-hush-pull,suck(pull),.34*size,0,.15)
    if hush: m=np.clip(np.minimum((tt-(t-hush))/.012,(t-tt)/.003),0,1); let=np.minimum(let,1-m*.97)
    if after: muff=np.maximum(muff,np.where(tt>=t,np.clip(1-(tt-t)/after,0,1)**.8,0))         # ears ring: the world goes dull, then comes back
    put2(t,impact(size),(.42+.5*size)*g,pan,.45)
    s=size if show is None else show
    if s: H.append([t,round(s,2),frz])
hit(.60,.35,.05,.35,show=.3)                                                    # the chair goes over
put2(1.45,band(r.randn(int(.7*SR)),300,4000)*np.exp(-T(.7)*5),.28,.1,.5)         # splash, far down
hit(19.50,.75,.10,0,0,0,.95,show=.55); hit(19.89,.8,0,0,.5,0,.95,show=.65)       # THUMP. THUMP.
put2(20.99,breath(.95,60,420),.55,0,.8); H.append([21.0,.25,0])
# the giant walking, heard through the wall: closer and closer, long before we see her
stp=lambda m: flt(impact(.55),'low',m)
for t,m,g in ((8.62,150,.16),(9.5,150,.16),(18.6,170,.30),(19.05,170,.34),(20.75,190,.34),(21.6,170,.26),(22.45,170,.26),(23.3,170,.28),(24.15,190,.33),(25.95,190,.30),(26.8,190,.33),(27.65,200,.36),(28.5,220,.42),(29.35,260,.5),(30.0,330,.6),(30.6,420,.68)): put2(t,stp(m),g,0,.9)
# the light dies: snap, power running down, then only her steps and the crickets
put2(25.17,clunk(),.5,0,.5); t_=T(.9); put2(25.17,np.tanh(2*np.sin(2*np.pi*np.cumsum(240*np.exp(-t_*3.2)+25)/SR))*np.exp(-t_*3),.3,0,.4); H.append([25.17,.25,0])
for t,d,f,p in ((2.1,.55,170,-.5),(4.5,.6,150,.4),(5.9,.5,190,-.3),(9.7,.7,140,.2),(11.1,.5,175,.5),(22.0,.7,135,-.4),(29.6,.45,230,.1),(30.2,.4,250,-.1),(60.95,.9,105,.2),(61.7,.9,90,-.2)): put2(t,creak(d,f),.15 if t<60 else .42,p,.3)
put2(12.35,flt(impact(.6),'low',260),.45,0,.9); H.append([12.35,.2,0])
put2(30.95,clunk(),.22,.2,.5)
# nothing there: the air goes thin, one heartbeat, then she fills the whole screen
muff=np.maximum(muff,np.clip(np.minimum((tt-32.0)/.1,(33.1-tt)/.01),0,1)*.9)
hit(33.17,1.,.16,.75,.5,.07)
for t,s in ((33.98,.5),(34.54,.68),(34.83+.35,.5)): hit(t,s,show=s*.75)
for i,t in enumerate((36.42,36.79)): put2(t,clunk(),.3+.05*i,0,.3); H.append([t,.18,0])
hit(37.14,.6,.05,0,show=.45)
hit(39.58,.95,.14,.7,.4,.05); put2(39.6,breath(2.2,200,1600),.22,0,.6)
for i in range(150):                                                             # everybody claps
    t=43.6+1.2*r.rand()**1.3; c=T(.05); put2(t,band(r.randn(len(c)),900,3600)*np.exp(-c*95),.10*r.uniform(.4,1),r.uniform(-.8,.8),.4)
# the road stops: brakes, last clank, and the hum is simply gone
q=T(.72); put2(49.32,np.sin(2*np.pi*np.cumsum(900-620*(q/.72)**.7+30*np.sin(2*np.pi*31*q))/SR)*np.sin(np.pi*q/.72)**.8*(.6+.4*band(r.randn(len(q)),20,90)),.09,0,.4)
hit(49.29,.55,.04,0,show=.35); hit(50.04,.55,.05,0,show=.4)
put2(52.62,breath(1.1,90,900),.5,-.2,.5); put2(52.62,creak(.8,70),.25,0,.6); H.append([52.7,.25,0])
muff=np.maximum(muff,np.clip(np.minimum((tt-54.2)/.25,(56.1-tt)/.02),0,1)*.75); put2(54.3,breath(1.1,120,620),.26,0,.7)
hit(56.21,1.,.20,.85,1.1,.1,1.08)                                                # the book
put2(57.55,breath(.75,55,480),.95,0,.6); H.append([57.6,.45,0])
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
music*=np.interp(tt,[33.9,34.6,43.4,43.7,50.2,50.6,57.2,57.6,62.7,62.84],[1,.75,.75,.9,.9,1,1,.66,.66,1])
env=np.sqrt(smooth(vo**2,.045)); duck=smooth(1-.5*np.clip(env/(.35*np.percentile(env,95)),0,1),.1)
under=dull(music*duck+amb*(1-.3*(1-duck)/.5)); hits=new+big*.9; hd=1-.38*np.clip(env/(.35*np.percentile(env,95)),0,1)*(1-np.exp(-0))   # hits
talk=np.clip(env/(.35*np.percentile(env,95)),0,1); since=np.full(N,9.)
for t,s,f in H:
    m=tt>=t; since=np.where(m,tt-t,since)
hg=1-.55*smooth(talk*np.clip((since-.14)/.12,0,1),.02)                          # the crack is free, the long tail makes way for the next word
mix=voice+(fx2*np.minimum(1,let+.0)+under*let)+hits*hg*.92
mix*=np.clip((N/SR-tt)/.06,0,1)
import wave,json
def save(p,x):
    w=wave.open(p,'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x.T,-1,1)*32767).astype('<i2').tobytes()); w.close()
O=os.environ.get('OUT','/dev/shm/wv/audio/'); g0=10**(float(os.environ.get('DB','-0.8'))/20); pk=np.abs(mix).max()*g0; 
m32=(mix*g0).T.astype('<f4').tobytes(); subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar','48000','-ac','2','-i','-','-af','alimiter=limit=.84:attack=2:release=90:level=0','-ar','48000',O+'final_audio.wav'],input=m32,check=True)
json.dump(sorted(H),open(HERE+'/hits.json','w')); db=lambda x:round(float(20*np.log10(rmsr(x)+1e-9)),1)
print('voice',db(voice),'old fx',db(fx),'music',db(music*duck),'background',db(amb),'new hits',db(hits*hg),'peak before limit',round(float(pk),2))
for t in (19.5,33.17,39.58,56.21,59.84,62.84):
    a=int(t*SR); print(t,'just before',db(mix[:,a-int(.07*SR):a-240]),'hit',db(mix[:,a:a+int(.12*SR)]))
