"""same Adam take, cut apart between the sentences (user 2027-01-01: "cut up the sentences cause it goes by so fast").
   Nothing is sped up, slowed or pitched: silence is added at the quietest point between two sentences.
   -> new/audio/vo.wav, new/timings.json, new/knots.json (new time <-> old time), new/sfx.json"""
import json,os,re,subprocess,wave,numpy as np,glob
C=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/';O='/dev/shm/wv/new/';SR=48000
t=json.load(open(C+'timings.json'));W,T=t['words'],t['times']
v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',C+'audio/vo.wav','-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
h=240;e=20*np.log10(np.sqrt(np.convolve(v**2,np.ones(480)/480,'same')[::h])+1e-6);top=np.percentile(e,95)
text=' '.join(W);end=next(i for i,w in enumerate(W) if w=='cheered.')
def want(i):                      # seconds of silence wanted after word i (None = leave it alone)
    w=W[i];n=W[i+1] if i+1<len(W) else ''
    if not n: return None
    if w=='cheered.': return 1.15                     # the town gets to cheer
    if w=='THUMP.' and n=='THUMP.': return None
    if w.strip('"') in('SLOW.','FAST.') and n.strip('"') in('FAST.','FASTER.'): return .26
    if w=='BOOM.': return .60
    if w=='book.' and n=='BOOM.': return .50
    if w=='cliff.': return .55
    if w=='word.': return .50
    if re.search(r'[.!?]"?$',w): return (.42 if i>=end else .30)+(.06 if n.startswith('"') or w.endswith('"') else 0)
    if n.startswith('"') or w.endswith(',"'): return .24      # a breath before and after somebody's words
    return None
# sentences Adam ran into each other (no silence to cut in): he says these again, each on its own
AGAIN=[["They never get tired,","my dad said.","So we can't either."],["Change the bulb,","said the mayor.","But never look over the other side."],
       ["Then I saw the buttons.","SLOW.","FAST.","FASTER.","That's when I got it."],
       ["She turned around.","She looked at our tiny town.","And she didn't say a word.","She just closed her book."],
       ["And she reached for the buttons.","She didn't press SLOW.","I looked back."]]
import sys; E_=os.path.abspath(C+'../../..')+'/'; sys.path[:0]=[E_+'audio_tools',E_+'bounce/tools',E_]
import adam,narrate as NR
from scipy.signal import resample_poly
A=adam.Adam();al=NR.aligner();cl=lambda w:w.strip('".,!?');flat=[cl(w) for w in W]
def quietest(i):
    a,b=int((T[i][1]-.07)*SR/h),int((T[i+1][0]+.07)*SR/h);m=a+int(np.argmin(e[a:b+1]));q=e-top<-38;x=y=m
    while x>0 and q[x-1]: x-=1
    while y<len(q)-1 and q[y+1]: y+=1
    return m,x,y,round(float(e[m]-top),1)
def aligned(x,w_,d):                # the word finder needs a little silence on both sides
    z=np.zeros(int(.4*NR.SR),np.float32);t_=NR.fill(al(np.concatenate([z,x,z]),w_),w_,d+.8);t_=[[min(d,max(0.,p_-.4)),min(d,max(.02,q_-.4))] for p_,q_ in t_]
    if all(q_-p_>=.07 for p_,q_ in t_) and all(t_[k_+1][0]>=t_[k_][1]-.03 for k_ in range(len(t_)-1)): return t_
    L=np.cumsum([0]+[len(re.sub("[^a-z]","",y.lower()))**.75+.8 for y in w_]);L=.015+L/L[-1]*(d-.04);return [[float(L[k_]),float(L[k_+1])-.01] for k_ in range(len(w_))]     # not sure: share the time out by word length
def spoken(s_):
    a=A.say(s_)[0].astype(float);a=resample_poly(a,20,13);q=np.where(np.abs(a)>.006)[0];a=a[max(0,q[0]-700):q[-1]+1200];a=a*lvl/np.sqrt((a[np.abs(a)>.02]**2).mean());a[:300]*=np.linspace(0,1,300);return a
pieces=[]                         # (first word, audio, [[start,end] of every word inside it])
redo={}
for g in AGAIN:
    f=' '.join(g).split();k=next(i for i in range(len(W)) if flat[i:i+len(f)]==[cl(x) for x in f]);redo[k]=(k+len(f),g)
i=0;lvl=np.sqrt((v[np.abs(v)>.02]**2).mean());worst=[]
while i<len(W):
    if i in redo:
        j,g=redo[i]
        for s_ in g:
            a=spoken(s_);n_=len(s_.split())
            x=resample_poly(a,NR.SR,SR).astype(np.float32);t_=aligned(x,W[i:i+n_],len(a)/SR);pieces.append((i,a,[[float(x0),float(y0)] for x0,y0 in t_]));i+=n_
        continue
    j=i
    while want(j) is None and j+1<len(W) and j+1 not in redo: j+=1
    m0=0
    if i: m,x,y,l0=quietest(i-1);m0=max(x*h,y*h-int(.03*SR)) if y>x else m*h
    m1=len(v)
    if j+1<len(W): m,x,y,l1=quietest(j);m1=min(y*h,x*h+int(.05*SR)) if y>x else m*h;worst.append((W[j],l1))
    a=v[m0:m1].copy();a[:200]*=np.linspace(0,1,200);a[-400:]*=np.linspace(1,0,400);pieces.append((i,a,[[max(0,T[k][0]-m0/SR),min(len(a)/SR,T[k][1]-m0/SR)] for k in range(i,j+1)]));i=j+1
LAST="We all started running.".split();a=spoken(' '.join(LAST));pieces.append((len(W),a,aligned(resample_poly(a,NR.SR,SR).astype(np.float32),LAST,len(a)/SR)));OLDW=len(W);W=W+LAST   # user: new last line
out=[];N=[];new=0.;cuts=pieces
for z,(i,a,ts) in enumerate(pieces):
    N+=[[round(new+x,3),round(new+y,3)] for x,y in ts];out.append(a);new+=len(a)/SR
    if z+1<len(pieces):
        last=pieces[z+1][0]-1;g=.38 if last==OLDW-1 else want(last) or .16;g=max(0,g-.05);out.append(np.zeros(int(g*SR)));new+=int(g*SR)/SR
out.append(np.zeros(int(.42*SR)));a=np.concatenate(out);D=len(a)/SR;assert len(N)==len(W)
w=wave.open(O+'audio/vo.wav','w');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes());w.close()
json.dump(dict(words=W,times=N,duration=round(D,3)),open(O+'timings.json','w'))
P=json.load(open(C+'plan.json'))['beats'];n=[len(glob.glob(C+f'segs/{i}/frames/*.png')) for i in range(len(P))];S=np.cumsum([0]+n)/24;k=0;B=[]
for i,b in enumerate(P):          # a scene starts as long before its first word as it used to
    lead=max(0,T[k][0]-S[i]);B.append(0. if i==0 else max(N[k][0]-lead,(N[k-1][1]+.06)));k+=len(b['text'].split())
B.append(N[OLDW][0]-.06)          # old scenes end here; the new last shot is drawn for it
json.dump(dict(new=[round(x,4) for x in B],old=[round(float(x),4) for x in S]),open(O+'knots.json','w'))
sys.path.insert(0,C+'finish');import warp
ev=[[round(warp.to(x[0]),3)]+x[1:] for x in json.load(open(C+'finish/sfx.json'))]
ev+=[[round(float(x),3),'step_concrete',.34+.1*(z%2)] for z,x in enumerate(np.arange(B[-1],D-.1,.12))]+[[round(B[-1],3),'rumble',.7,None]]      # everybody keeps running
json.dump(sorted(ev,key=lambda x:x[0]),open(O+'sfx.json','w'))
if __name__=='__main__':
    print('length',round(D,2),'was',t['duration'],'| pieces',len(pieces),'| loudest cut',sorted(worst,key=lambda x:-x[1])[:5])
    print([(W[i],N[i]) for i in range(len(W)) if i>=150][:400]);print('picture speed',[(i,round(float((S[i+1]-S[i])/(B[i+1]-B[i])),2)) for i in range(53)])
