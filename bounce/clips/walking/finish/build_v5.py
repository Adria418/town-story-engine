"""grade every drawn picture once, then play them on the new timing at 60 pictures a second, with captions"""
import sys,os,glob,json,subprocess,numpy as np,cv2,time
from multiprocessing import Pool
from PIL import Image
E='/home/user/cocajolaoffical/town-story-engine/';C=E+'bounce/clips/walking/';N='/dev/shm/wv/';F=60
sys.path[:0]=[E+'bounce/tools',C+'finish'];import post,open_shake,air,jolt,warp
jolt.H=json.load(open(C+'finish/hits5.json'))
cv2.setNumThreads(1)
t=json.load(open(N+'new/timings.json'));W,T,D=t['words'],t['times'],t['duration']
caps=[]
for k,w in enumerate(W):
    x=w.strip('".,!?;:').lower()
    if x:caps.append((T[k][0],T[k+1][0] if k+1<len(W) else min(D,T[k][1]+.35),x,'word'))
seg=[C+f'segs/{i}/frames/*.png' for i in range(52)]+[E+f'bounce/clips/walking_v5/segs/{i}/frames/*.png' for i in (52,53)];per=[sorted(glob.glob(x)) for x in seg];src=sum(per,[]);first=np.cumsum([0]+[len(x) for x in per])
LK=[b['look'] for b in json.load(open(E+'bounce/clips/walking_v5/plan.json'))['beats']];B0=list(warp.B)+[D+1];slow=list(warp.R<.94)[:52]+[False]*2
dis=None
def between(a,b,u):
    """the picture a part (u) of the way from drawing a to drawing b; where the movement can't be followed the nearer drawing is used"""
    global dis;u=float(u)
    if dis is None: dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    A,Z=(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) for x in (a,b))
    if np.abs(A[::4,::4].astype(float)-Z[::4,::4]).mean()>30: return a if u<.5 else b                          # a cut
    f,r=dis.calc(A,Z,None),dis.calc(Z,A,None);h,w=A.shape;x,y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32));m=lambda im,fl,k:cv2.remap(im,x+fl[...,0]*k,y+fl[...,1]*k,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    p,q=m(a,f,-u),m(b,r,-(1-u));bad=np.abs(p.astype(np.float32)-q).max(2)
    if (bad>38).mean()>.012: return a if u<.5 else b                                    # too fast to follow: no half-made arms or feet
    bad=cv2.GaussianBlur((bad>38).astype(np.float32),(0,0),4)[...,None]
    mix=p*(1-u)+q*u;near=(p if u<.5 else q).astype(np.float32);return np.clip(mix*(1-bad)+near*bad,0,255).astype(np.uint8)
def g(a):
    if not os.path.exists(a[1]):
        import grade;grade._one(a)
def fr(n):
    t=n/F;v=jolt.when(t);b=max(0,min(53,int(np.searchsorted(B0,v+1e-6,'right'))-1));x=(warp.old(v)-warp.S[b] if b<52 else v-B0[b])*24;last=len(per[b])-1;x=min(max(x,0),last);k=int(x+1e-3);u=x-k
    im=cv2.imread(N+'g/%04d.png'%(first[b]+k))
    if slow[b] and .06<u and k<last:
        im=between(im,cv2.imread(N+'g/%04d.png'%(first[b]+k+1)),u) if u<.94 else cv2.imread(N+'g/%04d.png'%(first[b]+k+1))
    im=air.air(im,t,LK[b],b,t-B0[b])
    im=jolt.shake(im,t)
    if open_shake.at(t) is not None:im=open_shake.warp(im,t)
    live=[c for c in caps if c[0]<=t+1e-6<c[1]]
    if live:
        p=Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2RGB)).convert('RGBA');post._draw_caps(p,live,t,F);im=cv2.cvtColor(np.array(p.convert('RGB')),cv2.COLOR_RGB2BGR)
    return cv2.resize(im,(1080,1920),interpolation=cv2.INTER_LANCZOS4).tobytes()
if __name__=='__main__':
    t0=time.time();print(len(src),'pictures')
    with Pool(4) as p:
        p.map(g,[(s,N+'g/%04d.png'%i,'vivid_soft') for i,s in enumerate(src)],16);print('graded',round(time.time()-t0),flush=True)
        n=int(D*F);tail=.1;tot=D+tail
        ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r',str(F),'-i','-','-i',N+'audio/final_audio.wav','-filter_complex',f'[0:v]tpad=stop_mode=clone:stop_duration={tail},scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v];[1:a]apad=whole_dur={tot}[a]','-map','[v]','-map','[a]','-t',str(tot),'-c:v','libx264','-crf','18','-preset','veryfast','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',N+'NEVER_STOP_WALKING_V5.mp4'],stdin=subprocess.PIPE)
        for k,b in enumerate(p.imap(fr,range(n),8)):
            ff.stdin.write(b)
            if k%600==0:print(k,n,round(time.time()-t0),flush=True)
        ff.stdin.close();ff.wait();print('DONE',ff.returncode,round(time.time()-t0))
