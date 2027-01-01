"""the pictures in between two drawn ones: follow how everything moved (optical flow) and blend"""
import cv2,numpy as np
_d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def flow(a,b):
    f=lambda x:cv2.cvtColor(cv2.resize(x,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
    g=[cv2.createCLAHE(2.,(8,8)).apply(f(x)) for x in (a,b)];ab=_d.calc(g[0],g[1],None);ba=_d.calc(g[1],g[0],None);h,w=a.shape[:2];return [cv2.resize(cv2.GaussianBlur(x,(0,0),1.2),(w,h))*2 for x in (ab,ba)]
def between(a,b,u,F):
    """a,b uint8 pictures, 0<u<1"""
    h,w=a.shape[:2];X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32));ab,ba=F;u=float(u)
    p=cv2.remap(a,X-ab[...,0]*u,Y-ab[...,1]*u,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32);q=cv2.remap(b,X-ba[...,0]*(1-u),Y-ba[...,1]*(1-u),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32);return p*(1-u)+q*u
