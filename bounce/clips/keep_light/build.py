"""python build.py DRAWN OUT.mp4 [fps] [WxH] : in-between pictures, glow, rain, bubbles, sound -> finished video"""
import sys,os,subprocess as S,numpy as np,cv2
from multiprocessing import Pool
cv2.setNumThreads(1)
import story as ST,post as P,between as B
D,OUT=sys.argv[1:3];FPS=float(sys.argv[3]) if len(sys.argv)>3 else 30;WH=sys.argv[4] if len(sys.argv)>4 else '1080x1920';w,h=map(int,WH.split('x'));TOT=int(len(ST.frames_)/24*FPS);_c={};_f={}
ok=lambda k:os.path.exists(f'{D}/{k:04d}.jpg')
def load(k):
    if k not in _c:
        if len(_c)>6: _c.pop(next(iter(_c)))
        a=cv2.imread(f'{D}/{k:04d}.jpg');_c[k]=cv2.fastNlMeansDenoisingColored(a,None,2.2,2.2,3,9) if a.shape[0]>1000 else a   # takes the last grain off
    return _c[k]
def one(j):
    n=j/FPS*24
    if ST.state_at(n)['set']=='none': im=np.ones((1920,1080,3),np.float32)
    else:
        a,b=P.near(D,n,ok);x=load(a)
        if a!=b and n>a+1e-3:
            if (a,b) not in _f:
                if len(_f)>3: _f.pop(next(iter(_f)))
                _f[(a,b)]=B.flow(load(a),load(b))
            x=np.clip(B.between(load(a),load(b),(n-a)/(b-a),_f[(a,b)]),0,255)
        im=cv2.resize(x.astype(np.float32),(1080,1920),interpolation=cv2.INTER_CUBIC).clip(0,255)/255
        if x.shape[0]>1000: im=np.clip(im+(im-cv2.GaussianBlur(im,(0,0),1.6))*.35,0,1)
    o=P.finish(im,n,D);return (o if (w,h)==(1080,1920) else o.resize((w,h))).tobytes()
if __name__=='__main__':
    wav='/dev/shm/kl/bed.wav'
    S.run([sys.executable,'sound.py',wav],check=True)
    ff=S.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',WH,'-r',str(FPS),'-i','-','-i',wav,'-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-shortest',OUT],stdin=S.PIPE)
    with Pool(4) as p:
        for k,b in enumerate(p.imap(one,range(TOT),chunksize=10)):
            ff.stdin.write(b)
            if k%150==0: print(k,'/',TOT,flush=True)
    ff.stdin.close();ff.wait();print('done',OUT)
