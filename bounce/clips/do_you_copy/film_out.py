"""python film_out.py DRAWN OUT.mp4 [crf [first last]]   (first last = only these shots, for a clip)   in-between pictures, film look, Dad's blurry eyes, bubbles, changes between shots and quiet sound -> the 60-second video"""
import sys,os,json,math,subprocess as U,numpy as np,cv2
from functools import lru_cache
from multiprocessing import Pool
cv2.setNumThreads(1)
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE+'/../next_year',HERE+'/../mom_birthday']
def plan():
    s=open(HERE+'/reel.py').read();i=s.index('M_,Dd=');j=s.index('def shots(s)');g={};exec(s[i:j],g);return g
G=plan();ORDER,NF,BUB,INTO,RATE,START,TOTAL=(G[k] for k in 'ORDER NF BUB INTO RATE START TOTAL'.split())
os.environ.setdefault('PIC_H','1080')
D=sys.argv[1] if len(sys.argv)>1 else ''
if __name__=='__main__' or 'film_sound' not in sys.argv[0]:
    import still_post as SP,between as B,inspect
    exec(inspect.getsource(SP.text).replace('bh+150','bh+24'),SP.__dict__)                                # square picture: bubbles may go nearer the top edge
    W,H=SP.W,SP.H;from PIL import Image,ImageDraw,ImageFilter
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
    a,b=near(s,k);A,Z=js(s,a),js(s,b);u=0 if a==b else (k-a)/(b-a);R={w:[[p+(q-p)*u for p,q in zip(m,n)] for m,n in zip(A[w],Z[w])] for w in A if w in Z};return {w:(v if v[0][1]>=v[1][1] else v[::-1]) for w,v in R.items()}
def cut5b(k): return 0 if k<35 else 1 if k<71 else 2                                       # the three looks: never mix pictures from two of them
def raw(s,k):
    a,b=near(s,k)
    if s=='5b' and a!=b and cut5b(a)!=cut5b(b): a=b=(a if cut5b(k)==cut5b(a) else b)
    x=load(s,a) if a==b or k<=a else load(s,b) if k>=b else B.between(load(s,a),load(s,b),(k-a)/(b-a),flow(s,a,b));return np.clip(x,0,255).astype(np.float32)/255
def kf(t,*K):
    if t<=K[0][0]: return K[0][1]
    for (a,u),(b,v) in zip(K,K[1:]):
        if t<=b: e=(t-a)/(b-a);e=e*e*(3-2*e);return u+(v-u)*e
    return K[-1][1]
YY,XX=(np.mgrid[0:1080,0:1080].astype(np.float32)/1080-.5)
def drunk(im,t,A,S,lid,k=1.):
    """tired, blurry eyes: seeing double, the picture swims, the eyelids close and open. A = how far apart the two pictures drift, S = blur"""
    w=.010*k;mx=(XX+.5+w*np.sin(YY*9+t*2.1)+w*.6*np.sin(XX*7-t*1.7))*W;my=(YY+.5+w*np.sin(XX*8+t*1.8)+w*.5*np.sin(YY*11+t*2.6))*H;im=cv2.remap(im,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    if S>.4: im=cv2.GaussianBlur(im,(0,0),S)
    a=A*W*(.75+.25*math.sin(t*2.7));dx,dy=a*math.cos(t*1.1),a*.45*math.sin(t*1.6);sh=lambda z,dx,dy:cv2.warpAffine(z,np.float32([[1,0,dx],[0,1,dy]]),(W,H),borderMode=cv2.BORDER_REFLECT);im=.56*sh(im,-dx/2,-dy/2)+.44*sh(im,dx/2,dy/2)
    if lid<1:
        e=.60*lid*(1-.55*(XX*1.6)**2*(1.2-lid*.6));m=np.clip((e-np.abs(YY+.03))/.055+.5,0,1);m=cv2.GaussianBlur(m,(0,0),9);im=im*m[...,None]+np.array([.012,.014,.035],np.float32)*(1-m[...,None])
    v=np.clip(1.12-1.5*(XX**2+YY**2)*k,0,1);return im*v[...,None]
LID=[(0,0.),(.22,0.),(.55,.52),(.72,.38),(1.0,.9),(1.27,.85),(1.40,0.),(1.50,0.),(1.72,.95),(2.15,.7),(2.35,.95),(2.74,.9),(2.88,0.),(3.0,0.),(3.22,1.05)]
def grade(a,calm=1.,fire=0.):
    """night-race film look: bright things keep their colour (nothing goes white), strong reds/yellows/blues, a small glow only round real lights"""
    L=a.mean(2);hot=0.
    if fire:                                                                              # the heart of a fire: pale yellow, never grey
        sm=cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA);r,g,bl=sm[...,2],sm[...,1],sm[...,0];fl=((r>.88)&(g>.30)&(r-bl>.40)).astype(np.float32);wm=np.clip((cv2.GaussianBlur(fl,(0,0),16)-.10)/.16,0,1);hot=cv2.resize(wm,(W,H))*np.clip((L-.80)/.14,0,1)*fire;w2=np.clip((cv2.GaussianBlur(fl,(0,0),40)-.01)/.04,0,1);hot=np.maximum(hot,cv2.resize(w2,(W,H))*np.clip((np.minimum(a[...,1],a[...,2])-.975)/.018,0,1)*np.clip((L-.85)/.1,0,1)*fire);hot=cv2.GaussianBlur(hot.astype(np.float32),(0,0),1.5)
    b=cv2.GaussianBlur(cv2.resize(L,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),24);b=cv2.resize(b,(W,H));m=np.clip((b-.42)/.40,0,1)*calm*(1-hot);y=np.clip((a[...,1]-a[...,0]-.06)/.16,0,1)*np.clip((a[...,2]-.75)/.15,0,1)*np.clip((a[...,1]-.70)/.12,0,1);a=a*(1-.30*m*(1-.55*y))[...,None];y=cv2.GaussianBlur(y.astype(np.float32),(0,0),2);a=a*(1-y[...,None]*np.array([.52,.135,.0],np.float32))      # calm the parts that are too bright
    q=(W//4,H//4);lo=a.min(2,keepdims=True);hi=cv2.resize(a*np.clip((lo-.80)/.16,0,1)+a*np.clip((a[...,2:]-.9)/.1,0,1)*np.clip((a[...,2:]-a[...,:1]-.62)/.2,0,1)*.25,q,interpolation=cv2.INTER_AREA);a=a+cv2.resize(cv2.GaussianBlur(hi,(0,0),4)*.16+cv2.GaussianBlur(hi,(0,0),22)*.20,(W,H))
    a=np.where(a>.78,.78+.22*(1-np.exp(-(a-.78)/.22)),a).clip(0,1).astype(np.float32);a=a*.55+(a*a*(3-2*a))*.45;l=a.mean(2,keepdims=True);st=a.max(2,keepdims=True)-a.min(2,keepdims=True);a=l+(a-l)*(1.10+.16*(1-st));sh=(1-np.clip(l*2.6,0,1))**1.4;a=a+sh*np.array([.022,.010,-.004],np.float32)
    if fire: lo=np.clip((L-.84)/.16,0,1)[...,None];co=np.array([.38,.86,1.],np.float32)*(1-lo)+np.array([.74,.97,1.],np.float32)*lo;a=a*(1-hot[...,None])+co*hot[...,None]
    return np.clip(a,0,1)*np.clip(1.06-.42*(XX**2+YY**2),0,1)[...,None]
FIRE=('D','5b','6c','6e','6f','6g','6h','8a');NOTAG=('A','E','B','C','D','5a','5b','3c')
def heads2(s,k):
    """where the heads are; Dad's helmet is bigger than his head, so his tag sits higher"""
    if s in NOTAG or (s=='6d' and k<8): return {}
    h=heads(s,k);return {w:([[v[0][0],.84 if s=='6e' else min(v[0][1],.71)],v[1]] if w=='dad' else v) for w,v in _up(h).items()}
def _up(h): return {w:([[v[0][0],v[0][1]+.42*abs(v[0][1]-v[1][1])],v[1]] if w=='dad' else v) for w,v in h.items()}
def static(im,t):
    """a speech bubble with nothing in it but radio static"""
    a=min(1,max(0,(t-.12)/.18))*min(1,max(0,(1.50-t)/.10));a*=(.45 if t>.8 and int(t*12)%2 else 1)
    if a<=0: return im
    R=np.random.RandomState(int(t*24));n=cv2.resize(R.uniform(.25,1.,(26,58)),(464,208),interpolation=cv2.INTER_NEAREST);n*=.82+.18*np.sin(np.arange(208)*.5+t*60)[:,None];N=np.zeros((H,W),np.float32);x0,y0=560,92;N[y0:y0+208,x0:x0+464]=n;M=Image.new('L',(W,H),0);d=ImageDraw.Draw(M);tri=[(800,290),(860,290),(790,392)];d.rounded_rectangle((x0,y0,x0+464,y0+208),40,fill=255);d.polygon(tri,fill=255);O=Image.new('L',(W,H),0);d=ImageDraw.Draw(O);d.rounded_rectangle((x0-8,y0-8,x0+472,y0+216),47,fill=255);d.polygon([(786,290),(874,290),(786,410)],fill=255);m=np.asarray(M,np.float32)[...,None]/255*a;o=np.asarray(O,np.float32)[...,None]/255*a;N[N==0]=.7;im=im*(1-o)+np.array([.10,.06,.05],np.float32)*o;return im*(1-m)+(N[...,None]*np.array([1.,.97,.94],np.float32))*m
def one(n):
    s,k=where(n);t=k/24;im=cv2.resize(raw(s,k),(W,H),interpolation=cv2.INTER_CUBIC).clip(0,1)
    if n<14:                                                 # opening shake: starts close and crooked, snaps straight
        u=n/24;e=math.exp(-u/.11)*(1 if n<13 else 0);M=cv2.getRotationMatrix2D((W/2,H/2),-8*e*math.cos(u*26),1+.30*e+.02*(1 if e>.02 else 0));M[0,2]+=60*e*math.cos(u*31);im=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT).clip(0,1)
    im=grade(im,0. if s in('D','3c') else 1.,1. if s in FIRE else 0.);i=ORDER.index(s);nx=INTO[ORDER[i+1]] if i+1<len(ORDER) else '';end=NF[s]-1-k
    l=im.mean(2,keepdims=True);im=l+(im-l)*1.05
    if s=='5b': im=drunk(im,t,kf(t,(0,.085),(1.4,.060),(1.6,.055),(2.9,.030),(3.1,.030),(4.5,.018)),kf(t,(0,15),(1.,8.5),(1.45,11),(2.3,5.),(2.95,9),(3.6,3.2),(4.5,3.)),kf(t,*LID))
    elif s=='5a': im=im*(1-.35*math.exp(-t/.5))
    elif s=='6d': im=drunk(im,t+4,kf(t,(0,.022),(.8,.004)),kf(t,(0,7),(.55,.3)),kf(t,(0,.1),(.3,1.05)),.45)
    else: im=im+(im-cv2.GaussianBlur(im,(0,0),1.5))*.3
    im=im+cv2.resize(np.random.RandomState(n).randn(H//2,W//2).astype(np.float32),(W,H))[...,None]*.011
    q_=(1-k/5)**2 if INTO[s]=='whip' and k<5 else (1-end/4)**2 if nx=='whip' and end<4 else 0
    if q_>.02: z=max(3,int(260*q_));im=cv2.blur(cv2.resize(im,(W//2,H//2)),(z,1));im=cv2.resize(im,(W,H))
    if s=='D' and k>=9: f=.62*math.exp(-(k-9)/2.0);im=im+(np.array([.74,.91,1.],np.float32)-im)*f                      # one flash as the engine goes up, fading softly
    if INTO[s]=='light' and k<10: im=im+(np.array([1.,.98,.96],np.float32)-im)*(.9*(1-k/10)**2)
    if s=='5b' and end<22: im=im+(np.array([1.,.98,.96],np.float32)-im)*(.94*((22-end)/22)**1.5)                          # white smoke covers everything
    if s=='D' and end<5: im=im*((end)/5)
    if s=='5a' and k<12: im=im*(k/12)**1.3
    if s=='5a' and end<7: im=im*(end/7)
    if s=='8c': im=static(im,t)
    dark=1-np.clip((n-(TOTAL-26))/22,0,1)**1.3;hd={} if s in('8c',) else heads2(s,k);return np.asarray(SP.text(im*dark,s,t,hd,dark if s!='5a' else min(1,k/12,end/7),BUB[s]))[:,:,:3].tobytes()
if __name__=='__main__':
    O=sys.argv[2];crf=sys.argv[3] if len(sys.argv)>3 else '17';w='/dev/shm/kl/bed.wav';A_,Z_=sys.argv[4:6] if len(sys.argv)>5 else (ORDER[0],ORDER[-1]);N0,N1=START[A_],START[Z_]+NF[Z_];miss=[(s,k) for s in ORDER[ORDER.index(A_):ORDER.index(Z_)+1] for k in (0,NF[s]-1) if not os.path.exists(f'{D}/{s}_{k:03d}.jpg')];assert not miss,miss;U.run([sys.executable,HERE+'/film_sound.py',w],check=True)
    ff=U.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-ss',str(N0/24),'-i',w,'-c:v','libx264','-profile:v','high','-level:v','4.1','-preset','medium','-crf',crf,'-g','48','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','192k','-ar','48000','-ac','2','-movflags','+faststart','-t',str((N1-N0)/24),O],stdin=U.PIPE)
    with Pool(4) as p:
        for b in p.imap(one,range(N0,N1),chunksize=6): ff.stdin.write(b)
    ff.stdin.close();print('done',ff.wait(),O)
