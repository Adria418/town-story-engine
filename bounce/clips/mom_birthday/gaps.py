"""finds neighbouring drawn pictures where the made-up in-between ones can't be trusted"""
import sys,os,cv2,numpy as np,shots as S,between as B
from multiprocessing import Pool
cv2.setNumThreads(1);D='draw'
P=[(s,a,b) for s in S.ORDER for F in [[k for k in S.frames(s) if os.path.exists(f'{D}/{s}_{k:03d}.jpg')]] for a,b in zip(F,F[1:]) if b-a>1 and b not in [round(t*24) for t in S.FLASH[s]]]
def one(p):
    s,a,b=p;x,y=[cv2.resize(cv2.imread(f'{D}/{s}_{k:03d}.jpg'),(450,450),interpolation=3) for k in (a,b)];F=B.flow(x,y);X,Y=np.meshgrid(*[np.arange(450,dtype=np.float32)]*2)
    f=[cv2.remap(i,X-q[...,0]*.5,Y-q[...,1]*.5,1,borderMode=1).astype(float) for i,q in zip((x,y),F)];e=cv2.blur(abs(f[0]-f[1]).mean(2),(21,21));return p,float(e.max()),np.unravel_index(e.argmax(),e.shape)
if __name__=='__main__':
    with Pool(int(os.environ.get('J','4'))) as q: R=sorted(q.map(one,P),key=lambda r:-r[1])
    print(len(R));[print(p,round(e,1),'y%d x%d'%tuple(at)) for p,e,at in R[:30]]
    import json;X={k:set(v) for k,v in S.EXTRA.items()};n=0
    for (s,a,b),e,at in R:
        if e>57 and '--fill' in sys.argv: X.setdefault(s,set()).update(range(a+1,b));n+=b-a-1
    if '--fill' in sys.argv: json.dump({k:sorted(v) for k,v in X.items()},open('extra.json','w'));print('extra pictures',n)
