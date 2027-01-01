"""python finish.py DRAWN OUT.mp4 [crf]   in-between pictures, film look, bubbles, changes between shots and quiet sound -> the 60-second video"""
import sys,os,re,json,math,subprocess as U,numpy as np,cv2
from functools import lru_cache
from multiprocessing import Pool
cv2.setNumThreads(1)
HERE=os.path.dirname(os.path.abspath(__file__))
def plan():
    """the shot list out of cut.py, without starting Blender"""
    s=open(HERE+'/cut.py').read();i=s.index('M,Dd=');j=s.index('def shots(s)');g={};exec(s[i:j],g);return g
G=plan();ORDER,NF,BUB,INTO,RATE,START,TOTAL=(G[k] for k in 'ORDER NF BUB INTO RATE START TOTAL'.split())
os.environ.setdefault('PIC_H','1080')      # square file: YouTube adds the black itself
import still_post as SP,between as B
W,H=SP.W,SP.H;D=sys.argv[1] if len(sys.argv)>1 else ''
def where(n):
    for s in reversed(ORDER):
        if n>=START[s]: return s,n-START[s]
@lru_cache(64)
def have(s): return [k for k in sorted(set(range(0,NF[s],24//RATE[s]))|{NF[s]-1}) if os.path.exists(f'{D}/{s}_{k:03d}.jpg')]
def near(s,k): F=have(s);return max([f for f in F if f<=k] or F[:1]),min([f for f in F if f>=k] or F[-1:])
@lru_cache(8)
def load(s,k): return cv2.imread(f'{D}/{s}_{k:03d}.jpg')
@lru_cache(4)
def flow(s,a,b): return B.flow(load(s,a),load(s,b))
@lru_cache(256)
def js(s,k): return json.load(open(f'{D}/{s}_{k:03d}.json'))
def heads(s,k):
    a,b=near(s,k);A,Z=js(s,a),js(s,b);u=0 if a==b else (k-a)/(b-a);return {w:[[p+(q-p)*u for p,q in zip(m,n)] for m,n in zip(A[w],Z[w])] for w in A if w in Z}
BLUR={'3e':.55,'3f':.5,'4a':.5,'3b':.5,'1a':.35}
def raw(s,k):
    a,b=near(s,k);x=load(s,a) if a==b or k<=a else load(s,b) if k>=b else B.between(load(s,a),load(s,b),(k-a)/(b-a),flow(s,a,b));x=np.clip(x,0,255).astype(np.float32)
    if s in BLUR and NF[s]>1:                                # motion blur: everything smeared along its own path
        m=k+1 if k<NF[s]-1 else k-1;c,e=near(s,m);y=load(s,c) if c==e else load(s,e);F=B.flow(x.astype(np.uint8),y)[0]*(1 if m>k else -1)/max(1,abs((c if c==e else e)-k));h,w=x.shape[:2];X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32));F=cv2.GaussianBlur(F,(0,0),3);l=np.hypot(F[...,0],F[...,1]);F=F*np.minimum(1,w*.07/np.maximum(l,1))[...,None]
        x=sum(cv2.remap(x,(X-F[...,0]*u).astype(np.float32),(Y-F[...,1]*u).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) for u in np.linspace(-BLUR[s]/2,BLUR[s]/2,9))/9
    return x/255
def one(n):
    s,k=where(n);t=k/24;im=cv2.resize(raw(s,k),(W,H),interpolation=cv2.INTER_CUBIC).clip(0,1)
    if n<14:                                                 # opening shake: starts close and crooked, snaps straight
        u=n/24;e=math.exp(-u/.11)*(1 if n<13 else 0);M=cv2.getRotationMatrix2D((W/2,H/2),-8*e*math.cos(u*26),1+.30*e+.02*(1 if e>.02 else 0));M[0,2]+=60*e*math.cos(u*31);im=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT).clip(0,1)
    im=SP.grade(im);i=ORDER.index(s);nx=INTO[ORDER[i+1]] if i+1<len(ORDER) else '';end=NF[s]-1-k
    q_=(1-k/5)**2 if INTO[s]=='whip' and k<5 else (1-end/4)**2 if nx=='whip' and end<4 else 0
    if q_>.02: z=max(3,int(260*q_));im=cv2.blur(cv2.resize(im,(W//2,H//2)),(z,1));im=cv2.resize(im,(W,H))                                 # quick swipe
    im=im+(im-cv2.GaussianBlur(im,(0,0),1.5))*.3+cv2.resize(np.random.RandomState(n).randn(H//2,W//2).astype(np.float32),(W,H))[...,None]*.012
    if INTO[s]=='flash' and k<4: im=im+(1-im)*(.0,.0,.0,.0)[k]
    if s=='3e': a=k-4;f=math.exp(-a/3.2)*.95 if a>=0 else 0;im=im+(1-im)*f                                # one white flash as the truck hits, fading softly
    if INTO[s]=='light' and k<9: im=im+(np.array([.72,.88,1.],np.float32)-im)*(.75*(1-k/9)**2)
    if INTO[s]=='dark' and k<9: im=im*(k/9)**1.2
    if nx=='dark' and end<6: im=im*((end+1)/7)
    dark=1-np.clip((n-(TOTAL-30))/26,0,1)**1.4;b=BUB[s];return np.asarray(SP.text(im*dark,s,t,heads(s,k),dark,b))[:,:,:3].tobytes()
if __name__=='__main__':
    O=sys.argv[2];crf=sys.argv[3] if len(sys.argv)>3 else '17';w='/dev/shm/kl/bed.wav';miss=[(s,k) for s in ORDER for k in (0,NF[s]-1) if not os.path.exists(f'{D}/{s}_{k:03d}.jpg')];assert not miss,miss;U.run([sys.executable,HERE+'/quiet.py',w],check=True)
    ff=U.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-i',w,'-c:v','libx264','-profile:v','high','-level:v','4.1','-preset','medium','-crf',crf,'-g','48','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf',('scale=iw*2/3:-2,' if int(crf)>20 else '')+'scale=out_color_matrix=bt709','-c:a','aac','-b:a','192k','-ar','48000','-ac','2','-movflags','+faststart','-t','60',O],stdin=U.PIPE)
    with Pool(4) as p:
        for b in p.imap(one,range(TOTAL),chunksize=6): ff.stdin.write(b)
    ff.stdin.close();print('done',ff.wait(),O)
