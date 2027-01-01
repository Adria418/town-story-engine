import sys,cv2,numpy as np,glob,os
d,o,c=sys.argv[1],sys.argv[2],int(sys.argv[3]);F=sorted(sum((glob.glob(f'{d}/{p}') for p in sys.argv[4:]),[]),key=lambda f:(int(''.join(x for x in os.path.basename(f).split('_')[0] if x.isdigit())),os.path.basename(f)))
I=[];
for f in F: a=cv2.resize(cv2.imread(f),(360,640),interpolation=cv2.INTER_AREA);cv2.putText(a,os.path.basename(f)[:-4],(6,20),0,.55,(255,255,255),2);I.append(a)
while len(I)%c: I.append(np.zeros_like(I[0]))
cv2.imwrite(o,np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)]))
