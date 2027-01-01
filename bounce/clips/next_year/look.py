"""python look.py DRAWN SHOT...   one sheet: first, middle and last picture of each shot"""
import sys,glob,cv2,numpy as np
D=sys.argv[1];C=[]
for s in sys.argv[2:]:
    F=sorted(f for f in glob.glob(f'{D}/{s}_*.jpg') if 'part' not in f)
    if not F: continue
    F=[F[0],F[len(F)//2],F[-1]];C.append(np.vstack([cv2.putText(cv2.resize(cv2.imread(f),(216,384)),s+' '+f[-7:-4],(5,18),0,.5,(255,255,255),1,cv2.LINE_AA) for f in F]))
cv2.imwrite('/dev/shm/kl/v.jpg',np.hstack(C))
