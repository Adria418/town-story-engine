"""foam for the water, painted fresh for every picture.
 flow map: the current is bent so it runs AROUND whatever stands in the water; foam mask: white water where the water touches it, and a trail behind every contact."""
import numpy as np,cv2
import maps
class Foam:
    def __init__(s,solid,size,U,wake=1.,streak=.25,width=2.6,seed=5):
        """solid: NxN map (row = +y) that is True where rock or boat stands; size = how many studs it covers; U = current (studs/s)"""
        s.n=n=solid.shape[0];s.px=px=n/size;s.size=size;s.width=width;s.solid=solid
        d=cv2.distanceTransform((~solid).astype(np.uint8),cv2.DIST_L2,5)/px;s.d=d;ds=cv2.GaussianBlur(d-cv2.distanceTransform(solid.astype(np.uint8),cv2.DIST_L2,5)/px,(0,0),px*1.1)
        ny,nx=np.gradient(ds);l=np.hypot(nx,ny)+1e-5;nx/=l;ny/=l;w=np.exp(-np.maximum(ds,0)/5.);into=nx*U[0]+ny*U[1]
        vx=U[0]-nx*into*w;vy=U[1]-ny*into*w;sp=1+.55*w*(1-np.abs(into)/(np.hypot(*U)+1e-5));s.vx,s.vy=(vx*sp).astype(np.float32),(vy*sp).astype(np.float32)          # slides along the rock, faster where it squeezes past
        s.X,s.Y=np.meshgrid(np.arange(n,dtype=np.float32),np.arange(n,dtype=np.float32));c=np.exp(-d/1.1).astype(np.float32);W=c.copy();k=.18
        for _ in range(70): W=np.maximum(c,cv2.remap(W,s.X-s.vx*k*px,s.Y-s.vy*k*px,cv2.INTER_LINEAR)*.968)                                                              # contact foam carried down the current = the white trail
        s.W=cv2.GaussianBlur(W,(0,0),px*.5)*wake;s.streak=streak
        r=np.random.RandomState(seed);N=maps.N;f=.62*maps.norm(maps.ridge(9,9,seed,o=4))+.38*maps.norm(maps.fbm(34,34,seed+3,4));s.pat=f.astype(np.float32);s.low=maps.norm(maps.fbm(5,5,seed+7,4)).astype(np.float32)
    def frame(s,t,extra=None):
        px=s.px;sc=maps.N/24/px;o=0                                                                                                                                       # one noise tile = 24 studs
        for h in (0.,.5):                                                                                                                                                 # two copies take turns, so the foam flows for ever without stretching
            p=(t*.55+h)%1;q=(p-.5)*1.8;u=((s.X-s.vx*q*px)*sc+h*190)%(maps.N-1);v=((s.Y-s.vy*q*px)*sc+h*77)%(maps.N-1);o=o+cv2.remap(s.pat,u.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR)*(1-abs(2*p-1))
        g=cv2.remap(s.low,((s.X*sc*.5+t*6)%(maps.N-1)).astype(np.float32),((s.Y*sc*.5)%(maps.N-1)).astype(np.float32),cv2.INTER_LINEAR)
        ring=np.exp(-np.maximum(s.d-(.7+.9*np.sin(t*1.7+g*6)),0)/s.width*1.6);D=np.maximum(ring*(.98 if s.size>100 else .74),s.W*.95)+s.streak*np.clip(g-.45,0,1)
        if extra is not None: D=np.maximum(D,extra)
        f=np.clip((o+D-1.)/.30,0,1);f=f*f*(3-2*f);e=.5*s.size*px;ed=np.clip((e-np.hypot(s.X-e,s.Y-e))/(e*.2),0,1);return (f*ed).astype(np.float32)
