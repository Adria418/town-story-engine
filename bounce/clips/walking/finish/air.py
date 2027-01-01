"""atmosphere laid over the finished pictures: soft glow, slanted sun rays, drifting low mist, and at night
   only, the first version's glowing fireflies, a little smaller (user 2027-01-01: none by day or at sunset, at night like the original). Moves with time only, so nothing flickers."""
import numpy as np, cv2
W,H=720,1280
_r=np.random.RandomState(3)
def _fog():                                   # long flat wisps, 1440 wide and seamless left to right
    x=np.zeros((H,1440),np.float32)
    for s,a in ((5,1.),(11,.6),(24,.3)):
        q=_r.rand(int(s*2.6),s).astype(np.float32); q=np.hstack([q,q,q]); x+=a*cv2.resize(q,(4320,H),interpolation=cv2.INTER_CUBIC)[:,1440:2880]
    x=(x-x.min())/(x.max()-x.min()); return np.hstack([x,x])
FOG=np.clip((_fog()-.36)/.34,0,1)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
LOW=np.clip((yy/H-.56)/.34,0,1); VIG=np.clip(np.hypot((xx/W-.5)*.9,(yy/H-.5)*1.05)-.38,0,1)**1.4
#            glow  rays  mist  vignette  mist colour (b,g,r)      light colour           bits   colour of the bits
LOOK={'day':  (.18,.24,.14,.07,(1.00,.96,.92),(.80,.95,1.0),0,(.82,.97,1.0)),
      'night':(.32,.0,.40,.22,(1.00,.74,.60),(1.,.8,.7),18,(.35,1.0,.85)),
      'dusk': (.24,.26,.34,.10,(.80,.62,1.00),(.45,.72,1.0),0,(.45,.82,1.0))}
def _dot(im,x,y,s,c,a):
    k=int(s*3)+2; x0,y0=int(x)-k,int(y)-k; x1,y1=x0+2*k+1,y0+2*k+1
    if x0<0 or y0<0 or x1>W or y1>H or a<=.01: return
    g=np.exp(-((xx[y0:y1,x0:x1]-x)**2+(yy[y0:y1,x0:x1]-y)**2)/(2*s*s))[...,None]*a; p=im[y0:y1,x0:x1]; p+=(1-p)*g*np.array(c,np.float32)
def air(bgr,t,look,beat,tb,calm=1.):
    """t = time in the video, tb = time since this scene began"""
    k='night' if 'night' in look else 'dusk' if 'dusk' in look else 'day'; gl,ry,ms,vg,mc,lc,n,bc=LOOK[k]; im=bgr.astype(np.float32)/255
    if gl:
        q=cv2.resize(im,(W//8,H//8),interpolation=cv2.INTER_AREA); l=q.max(2,keepdims=True); q=q*np.clip((l-.80)/.2,0,1)*(1-.5*(k!='night')); q=cv2.GaussianBlur(q,(0,0),5); im+=(1-im)*cv2.resize(q,(W,H))*gl*1.5
    if ry:
        u=(xx*.86+yy*.50)/W; b=np.zeros((H,W),np.float32)
        for f,ph,v,a in ((7.,.4,.10,.5),(12.5,2.1,-.14,.3),(21.,4.,.2,.2)): b+=a*np.sin(u*f+ph+beat*1.7+t*v)
        b=np.clip(b*.9+.15,0,1)**1.5*np.clip(1.05-yy/H*1.25,0,1)*ry; im+=(1-im)*b[...,None]*np.array(lc,np.float32)
    o=int(t*26+beat*331)%1440; f=FOG[:,o:o+W]; o2=int(5000-t*15+beat*97)%1440; f=.6*f+.4*FOG[::-1,o2:o2+W]; a=(f*LOW*ms*1.9)[...,None]; im=im*(1-a)+a*np.array(mc,np.float32)*(.62 if k=='night' else .9)
    im*=1-(VIG*vg*1.5)[...,None]
    r=np.random.RandomState(1000+beat)
    for i in range(n):
        x,y,z,p,vx,vy=r.rand()*W,r.rand()*H,r.rand(),r.rand()*6.28,r.uniform(-1,1),r.uniform(-1,1)
        if k=='night':
            y=H*(.34+.6*y/H); x+=34*np.sin(.9*t+p)+vx*16*tb; y+=22*np.sin(1.3*t+p*2)+vy*9*tb; b=.25+.75*np.clip(np.sin(1.9*t+p*3),0,1); _dot(im,x%W,y,6.5+5.5*z,bc,.42*b); _dot(im,x%W,y,1.6+1.0*z,(.7,1,.95),b)
        else:
            x+=(16+26*z)*tb*(1 if k=='day' else -.8)+12*np.sin(t*.8+p); y+=vy*10*tb-(14*tb if k=='dusk' else -4*tb)+9*np.sin(t*1.1+p); s=1.7+2.6*z*z+(5 if z>.88 else 0); _dot(im,x%W,y%H,s,bc,(.85 if z<.88 else .32)*(.65+.35*np.sin(t*1.4+p*2)))
    return np.clip(im*255,0,255).astype(np.uint8)
