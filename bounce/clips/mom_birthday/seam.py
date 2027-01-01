"""do the extra pictures match their neighbours? compares each extra one with the blend of the two around it, on the still parts"""
import json,cv2,numpy as np,os,shots as S,between as B
X=json.load(open('extra.json'));r=lambda s,k:cv2.resize(cv2.imread(f'draw/{s}_{k:03d}.jpg'),(300,300),interpolation=3)
g=np.arange(300,dtype=np.float32);gx,gy=np.meshgrid(g,g);rows=[]
for s in X:
    F=S.frames(s);out=[]
    for k in X[s]:
        o=[j for j in F if j not in X[s]];a=max([j for j in o if j<k],default=None);b=min([j for j in o if j>k],default=None)
        if a is None or b is None: continue
        x=r(s,k);res=[]
        for j in (a,b):
            y=r(s,j);f=B.flow(x,y)[0];w=cv2.remap(y,(gx+f[...,0]).astype(np.float32),(gy+f[...,1]).astype(np.float32),1,borderMode=1);res.append(np.abs(x.astype(float)-w).mean(2))
        d=cv2.blur(np.minimum(*res),(25,25));out.append((k,round(d.mean(),1),round(d.max(),1)))
    print(s,out)
    k=X[s][len(X[s])//2];o=[j for j in F if j not in X[s]];a=max([j for j in o if j<k]);rows.append(np.hstack([r(s,a),r(s,k)]))
while len(rows)%3: rows.append(rows[0]*0)
cv2.imwrite('/dev/shm/kl/v.jpg',np.vstack([np.hstack(rows[i:i+3]) for i in range(0,len(rows),3)]))
