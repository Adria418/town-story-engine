"""grade every drawn picture once, then play them on the new timing at 60 pictures a second, with captions"""
import sys,os,glob,json,subprocess,numpy as np,cv2,time
from multiprocessing import Pool
from PIL import Image
E='/home/user/cocajolaoffical/town-story-engine/';C=E+'bounce/clips/walking/';N='/dev/shm/wv/';F=60
sys.path[:0]=[E+'bounce/tools',C+'finish'];import post,open_shake,air,jolt
cv2.setNumThreads(1)
t=json.load(open(C+'timings.json'));W,T,D=t['words'],t['times'],t['duration']
caps=[]
for k,w in enumerate(W):
    x=w.strip('".,!?;:').lower()
    if x:caps.append((T[k][0],T[k+1][0] if k+1<len(W) else min(D,T[k][1]+.35),x,'word'))
src=[f for i in range(53) for f in sorted(glob.glob(C+f'segs/{i}/frames/*.png'))]
B=[i for i in range(53) for _ in glob.glob(C+f'segs/{i}/frames/*.png')];ST={b:B.index(b)/24 for b in set(B)};LK=[b['look'] for b in json.load(open(C+'plan.json'))['beats']]
def g(a):
    if not os.path.exists(a[1]):
        import grade;grade._one(a)
def fr(n):
    t=n/F;i=min(len(src)-1,int(jolt.when(t)*24+1e-3))
    im=cv2.imread(N+'g/%04d.png'%i)
    im=air.air(im,t,LK[B[i]],B[i],t-ST[B[i]])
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
        ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r',str(F),'-i','-','-i',N+'audio/final_audio.wav','-filter_complex',f'[0:v]tpad=stop_mode=clone:stop_duration={tail},scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v];[1:a]apad=whole_dur={tot}[a]','-map','[v]','-map','[a]','-t',str(tot),'-c:v','libx264','-crf','18','-preset','veryfast','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',N+'NEVER_STOP_WALKING_V3.mp4'],stdin=subprocess.PIPE)
        for k,b in enumerate(p.imap(fr,range(n),8)):
            ff.stdin.write(b)
            if k%600==0:print(k,n,round(time.time()-t0),flush=True)
        ff.stdin.close();ff.wait();print('DONE',ff.returncode,round(time.time()-t0))
