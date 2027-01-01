"""finds the drawn pairs where the in-between pictures can't be trusted"""
import sys,cv2,glob,numpy as np
from multiprocessing import Pool
cv2.setNumThreads(1)
import story as S,between as B
D=sys.argv[1];F=sorted(int(f[-8:-4]) for f in glob.glob(f'{D}/*.jpg'))
P=[(a,b) for a,b in zip(F,F[1:]) if b-a>1 and S.frames_[a][0]==S.frames_[b][0]]
def one(p):
    a,b=[cv2.resize(cv2.imread(f'{D}/{k:04d}.jpg'),(360,640),interpolation=cv2.INTER_AREA) for k in p];ab,ba=B.flow(a,b)
    h,w=a.shape[:2];X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
    x=cv2.remap(a,X-ab[...,0]*.5,Y-ab[...,1]*.5,1,borderMode=cv2.BORDER_REPLICATE).astype(float);y=cv2.remap(b,X-ba[...,0]*.5,Y-ba[...,1]*.5,1,borderMode=cv2.BORDER_REPLICATE).astype(float)
    e=cv2.blur(abs(x-y).mean(2),(25,25));return p,float(e.max()),np.unravel_index(e.argmax(),e.shape),float(np.percentile(np.hypot(ab[...,0],ab[...,1]),99.5))
if __name__=='__main__':
    with Pool(4) as q: R=q.map(one,P,chunksize=8)
    R.sort(key=lambda r:-r[1]);print(len(R))
    for p,e,at,m in R[:60]: print(p,S.frames_[p[0]][0],round(e,1),'y',int(at[0]),'x',int(at[1]),'move',round(m,1))
    print('percentiles',np.percentile([r[1] for r in R],[50,75,90,95]).round(1))
