import glob,cv2,numpy as np,sys,os
F=[f'/dev/shm/kl/p/{s}.jpg' for s in sys.argv[2:]] or sorted(glob.glob('/dev/shm/kl/p/*.jpg'));n=int(sys.argv[1]);T=[cv2.resize(cv2.imread(f),(360,640)) for f in F if os.path.exists(f)]
for t,f in zip(T,F): cv2.putText(t,f.split('/')[-1][:-4],(6,20),0,.6,(255,255,255),2)
while len(T)%n:T.append(T[0]*0)
cv2.imwrite('/dev/shm/kl/v.jpg',np.vstack([np.hstack(T[i:i+n]) for i in range(0,len(T),n)]))
