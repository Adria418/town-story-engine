"""python build.py DRAWN OUT.mp4 : in-between pictures, finishing and sound -> the 60-second video"""
import sys,subprocess as U,numpy as np,cv2
from multiprocessing import Pool
cv2.setNumThreads(1)
import shots as S,post as P,between as B
D,OUT=sys.argv[1:3];_c={};_f={}
def load(s,k):
    q=(s,k)
    if q not in _c:
        if len(_c)>6: _c.pop(next(iter(_c)))
        _c[q]=cv2.resize(cv2.fastNlMeansDenoisingColored(cv2.imread(f'{D}/{s}_{k:03d}.jpg'),None,1.6,1.6,3,9),(P.Q,P.Q),interpolation=cv2.INTER_CUBIC)
    return _c[q]
def raw(n):
    s,k=P.where(n);a,b=P.near(D,s,k);x=load(s,a).astype(np.float32)
    if a<k<b:
        q=(s,a,b)
        if q not in _f:
            if len(_f)>3: _f.pop(next(iter(_f)))
            _f[q]=B.flow(load(s,a),load(s,b))
        y=load(s,a) if b in [round(t*24) for t in S.FLASH[s]] else None
        if y is None: x=B.between(load(s,a),load(s,b),(k-a)/(b-a),_f[q])
        else:                                                # lightning must not glow before it strikes
            h=P.Q;X,Y=np.meshgrid(np.arange(h,dtype=np.float32),np.arange(h,dtype=np.float32));u=(k-a)/(b-a);x=cv2.remap(y,X-_f[q][0][...,0]*u,Y-_f[q][0][...,1]*u,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    return np.clip(x,0,255).astype(np.float32)
BLUR={'8a':.55,'8c':.9,'8d':.5,'8e':.9}                     # real motion blur in the car scene: every pixel smeared along its own path
_r={}
def one(n):
    s,k=P.where(n);x=raw(n)
    if s in BLUR:
        m=n+1 if k<S.NF[s]-1 else n-1;F=B.flow(x.astype(np.uint8),raw(m).clip(0,255).astype(np.uint8))[0]*(1 if m>n else -1);h=P.Q;X,Y=np.meshgrid(np.arange(h,dtype=np.float32),np.arange(h,dtype=np.float32));F=cv2.GaussianBlur(F,(0,0),5);l=np.hypot(F[...,0],F[...,1]);F=F*np.minimum(1,120/np.maximum(l,1))[...,None]
        x=sum(cv2.remap(x,(X-F[...,0]*u).astype(np.float32),(Y-F[...,1]*u).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) for u in np.linspace(-BLUR[s]/2,BLUR[s]/2,11))/11
    return P.finish(np.clip(x,0,255)/255,n,D).tobytes()
if __name__=='__main__':
    w='/dev/shm/kl/bed.wav';U.run([sys.executable,'sound.py',w],check=True);N=S.TOTAL
    ff=U.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-','-i',w,'-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-t','60',OUT],stdin=U.PIPE)
    with Pool(4) as p:
        for b in p.imap(one,range(N),chunksize=8): ff.stdin.write(b)
    ff.stdin.close();print('done',ff.wait(),OUT)
