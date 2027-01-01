"""finish the test pictures with the film look, name tags and speech bubbles.  python still_post.py DRAWN OUT"""
import sys,types,json,glob,os,cv2,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));d,out=sys.argv[1:3]
src=open(HERE+'/scenes.py').read();SAY=eval(src[src.index('SAY=')+4:])
S=types.ModuleType('shots');sys.modules['shots']=S;S.OUTSIDE=();S.ORDER=[];S.START={};S.DARK={};S.SAY={k:None for k in ('x',)}
sys.path.append(HERE+'/../mom_birthday');import post as P;P.NAMES['dad']='Dad'
os.makedirs(out,exist_ok=True)
def one(f):
    s=os.path.basename(f)[:-4];S.DARK[s]=.5;S.SAY[s]=(SAY[s][0],SAY[s][1],0,9) if s in SAY else None
    im=cv2.resize(cv2.imread(f).astype(np.float32)/255,(1080,1080),interpolation=cv2.INTER_CUBIC).clip(0,1);im=P.grade(im,s);im=im+(im-cv2.GaussianBlur(im,(0,0),1.5))*.3
    P.text(im,s,1.,json.load(open(f[:-4]+'.json'))).save(f'{out}/{s}.jpg',quality=92)
from concurrent.futures import ThreadPoolExecutor
list(ThreadPoolExecutor(4).map(one,sorted(glob.glob(d+'/n*.jpg'))))
