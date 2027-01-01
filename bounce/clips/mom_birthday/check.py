import glob,sys,cv2,numpy as np,shots as S
T=[]
for s in S.ORDER:
    F=sorted(glob.glob(f'draw/{s}_???.jpg'))
    if len(F)==len(S.frames(s)):
        for f in (F[0],F[len(F)//2],F[-1]): a=cv2.resize(cv2.imread(f),(240,240),interpolation=3);cv2.putText(a,f[5:-4],(5,18),0,.5,(255,255,255),1);T.append(a)
while len(T)%9:T.append(T[0]*0)
cv2.imwrite('/dev/shm/kl/v.jpg',np.vstack([np.hstack(T[i:i+9]) for i in range(0,len(T),9)]))
