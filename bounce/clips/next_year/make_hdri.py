"""night_sky.hdr: our night light. From the real HDRI photo 'Dikhololo Night' (Poly Haven, CC0): trees and ground taken out, turned to a deep blue, city glow placed behind our city.
   python make_hdri.py dikhololo_night_1k.hdr"""
import sys,os,cv2,numpy as np
a=cv2.imread(sys.argv[1],-1).astype(np.float32);H,W=a.shape[:2];a=np.dstack([cv2.medianBlur(np.clip(a[...,i],0,4),5) for i in range(3)]);top=int(H*.37)      # lose the blurry stars (we draw sharp ones), keep the milky way
sky=cv2.GaussianBlur(cv2.copyMakeBorder(a[:top],0,0,40,40,cv2.BORDER_WRAP),(0,0),2.2)[:,40:-40];out=np.zeros_like(a);hz=H//2;out[:hz]=cv2.resize(sky,(W,hz),interpolation=cv2.INTER_CUBIC);out[hz:]=cv2.GaussianBlur(out[hz-1:hz],(0,0),30)*.35
out=np.clip(out,0,None);g=out.mean(2,keepdims=True);out=out*.55+g*.45;k=g*3.4;k=k/(1+k*1.15);c=k*(np.array([1.9,.98,.62],np.float32)*(1-np.clip(k*1.5,0,1))+np.array([1.15,.92,1.0],np.float32)*np.clip(k*1.5,0,1))*(.6+.4*out/np.maximum(g,1e-4));c+=np.array([.050,.019,.008],np.float32)
l=c.mean(2,keepdims=True);up=np.clip(1-np.arange(H)[:,None,None]/hz,0,1);c=(c*.5+l*.5)*np.array([1.85,.80,.40],np.float32)*(.085+.13*(1-up)**4)      # deep clear blue, lighter low down
c=np.roll(c,int(W*(.75-.41)),1);cv2.imwrite(os.path.dirname(os.path.abspath(__file__))+'/night_sky.hdr',c.astype(np.float32));print(c[hz-5,int(W*.75)],c[hz//2,int(W*.75)],c[10,0]);cv2.imwrite('/dev/shm/kl/v.jpg',(np.clip(c,0,1)**.45*255).astype(np.uint8))
