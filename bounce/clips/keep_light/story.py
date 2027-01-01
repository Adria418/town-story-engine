"""KEEP THE LIGHT ON: silent story, speech bubbles only. Every number the drawing and the finishing share.
   K(t,(t0,v0),(t1,v1),...) = smooth travel between values. x+ is screen LEFT (the camera stands outside the glass and looks in)."""
import math
FPS=24
def K(t,*k):
    if t<=k[0][0]: return k[0][1]
    for (a,x),(b,y) in zip(k,k[1:]):
        if t<=b: u=(t-a)/max(1e-6,b-a);u=u*u*(3-2*u);return x+(y-x)*u
    return k[-1][1]
def blink(t,*at):
    o=1.
    for b in at:
        d=abs(t-b)
        if d<.13: o=min(o,d/.13)
    return o
HEART=(.62,4.62)                                          # where the heart is on the glass (x, z)
def br(t,per=3.4,ph=0.): return math.sin(2*math.pi*(t/per+ph))      # one slow breath
# actor: x,y,z (feet), yaw, pitch, lean, nod, turn, tilt, arms (swing,raise), face numbers, reach=(x,z) finger on the glass
def vn(t,s):                                              # smooth procedural noise, -1..1
    def h(i): v=math.sin(i*127.1+s*311.7)*43758.5453;return v-math.floor(v)
    i=math.floor(t);f=t-i;f=f*f*(3-2*f);return 2*(h(i)*(1-f)+h(i+1)*f)-1
def body(t,x,y,z=0.,yaw=0.,per=3.4,ph=0.,amp=1.,nod=0.,turn=0.,tilt=0.,pitch=0.,lean=0.,la=(4,3),ra=(4,3),reach=None,**face):
    b=br(t,per,ph)*amp*(1+.18*vn(t*.5,ph+2));w=vn(t*.6,ph+1)*1.3
    return dict(x=x,y=y,z=z+.035*b,yaw=yaw+.8*w,pitch=pitch-1.3*b,lean=lean+1.*vn(t*.5,ph+3),nod=nod+1.5*b,turn=turn+1.8*vn(t*.55,ph+4),tilt=tilt+1.6*vn(t*.5,ph+5),per=per,ph=ph,la=(la[0]+1.5*b,la[1]+1.7*b),ra=(ra[0]+1.5*b,ra[1]+1.7*b),reach=reach,face=face)
def cam(t,T,x,z,h,dx=0.,dz=0.,zoom=.07,roll=0.,y=-1.6,side=0.,up=0.):
    """look at (x,z) with h studs of height in the picture; always drifts a little closer"""
    u=t/T;return dict(x=x+dx*u+.02*math.sin(t*.8),z=z+dz*u+.02*math.sin(t*1.1+1),h=h*(1-zoom*u),roll=roll+.25*math.sin(t*.5),y=y,side=side,up=up)
KZ=.95                                                    # the kids stand on a box
def s1(t,T): return dict(set='ext',cam=dict(u=t/T),actors={})
def s2(t,T):
    return dict(set='room',cam=cam(t,T,-.06,4.55,7.9),actors={
      'milo':body(t,1.02,-1.3,KZ,per=2.5,ph=.1,turn=K(t,(.5,8),(1.1,-24),(3.6,-24)),tilt=K(t,(.5,0),(1.2,6)),nod=-4,smile=-.55,sad=1,open_=blink(t,.45,2.3),gx=K(t,(.3,.2),(.8,1)),gy=-.3,la=(28,2),ra=(28,2)),
      'dad':body(t,-.8,-2.4,0,ph=.4,turn=K(t,(1.6,-4),(2.3,20)),tilt=K(t,(1.6,0),(2.4,-5)),nod=K(t,(1.6,2),(2.4,11)),smile=K(t,(1.8,.25),(2.6,.8)),open_=blink(t,1.5,3.3),gx=K(t,(1.4,0),(1.8,-1)),gy=.3)})
def s3(t,T):                                              # breathes on the glass, draws the heart
    p=K(t,(2.3,0),(4.1,1));re=None
    if 1.75<t<4.9:
        a=heart_pt(p);k=K(t,(1.75,0),(2.3,1),(4.25,1),(4.9,0));re=(a[0]-.42-.36*(1-k),a[1]-.4-1.9*(1-k),k)
    return dict(set='room',cam=cam(t,T,-.38,4.8,6.7,zoom=.1,roll=K(t,(0,2.6),(T,.3))),actors={
      'dad':body(t,K(t,(.2,-.95),(1.,-.5),(1.9,-.5),(2.6,-.98)),K(t,(.2,-2.),(1.,-1.35),(1.9,-1.4),(2.5,-1.75)),0,ph=.1,amp=.7,turn=K(t,(.1,0),(.8,14),(2.,14),(4.3,16),(4.9,4)),nod=K(t,(.2,0),(.9,5),(1.9,3),(4.3,4),(5,0)),tilt=K(t,(2,0),(2.8,-5),(4.4,-5),(5.2,3)),smile=K(t,(0,.5),(.5,.1),(1.5,.1),(2.1,.6),(5,.9)),mouth=K(t,(.5,0),(.8,.45),(1.45,.45),(1.7,0)),open_=blink(t,.3,2.05,4.6,6.1),gx=K(t,(.2,0),(.7,-.9),(4.3,-.9),(4.7,0)),gy=K(t,(4.4,.2),(4.8,0)),reach=re)},
      fog=K(t,(.75,0),(1.75,1)),heart=p)
def s4(t,T):
    return dict(set='room',cam=cam(t,T,1.25,4.2,5.6,zoom=.08),actors={
      'milo':body(t,1.85,-1.0,KZ,per=2.5,ph=.5,turn=K(t,(0,-6),(.9,-15)),tilt=K(t,(.5,0),(1.3,6)),nod=-3,smile=K(t,(.3,-.3),(1.1,.85)),sad=K(t,(.3,.8),(1.1,0)),open_=blink(t,.35,1.9),gx=.8,gy=-.2,la=(40,2),ra=(40,2)),
      'dad':body(t,-1.0,-2.4,0,ph=.4,turn=18,nod=8,smile=.8,gx=-1)},fog=1,heart=1)
def s5(t,T):
    fl=K(t,(.5,0),(.75,1),(1.6,.75),(3.2,.0))
    return dict(set='room',cam=cam(t,T,-.06,4.6,7.8),flare=fl,actors={
      'milo':body(t,1.02,-1.3,KZ,per=2.,ph=.2,turn=K(t,(.6,-14),(.95,4),(2.,4),(2.5,-22)),nod=-2,smile=K(t,(.6,.7),(.9,-.3)),sad=K(t,(.6,0),(1.,.9)),open_=blink(t,.55,2.2),gx=K(t,(1.9,0),(2.3,1)),la=(36,2),ra=(36,2)),
      'dad':body(t,-.8,-2.3,0,ph=.3,turn=K(t,(.6,14),(1.,-6)),nod=K(t,(.6,8),(1.,-2)),smile=K(t,(.6,.7),(1.,-.15)),sad=K(t,(1.,0),(1.8,.7)),open_=blink(t,.6,2.7),gx=K(t,(.6,-1),(.9,.2)),gy=-.1)})
def s6(t,T):
    return dict(set='room',cam=cam(t,T,-.72,4.9,5.9,zoom=.1,roll=K(t,(0,-2.6),(T,-.3))),actors={
      'milo':body(t,.95,-1.25,KZ,per=2.3,ph=.2,turn=-30,nod=-8,smile=-.6,sad=1,gx=1,gy=-.5),
      'dad':body(t,-.8,-2.1,0,per=3.8,ph=.0,amp=1.2,turn=K(t,(.3,2),(1.,17),(3.3,17),(4.1,-2)),nod=K(t,(.3,0),(1.,10),(3.3,10),(4.1,2)),tilt=K(t,(.4,0),(1.3,-6),(3.4,-6),(4.2,2)),smile=K(t,(.3,-.1),(1.2,.62),(3.4,.6),(4.2,.1)),sad=K(t,(0,.7),(1,.9)),open_=min(blink(t,.3,2.6),K(t,(3.3,1),(3.8,.5))),gx=K(t,(.3,0),(.8,-1),(3.4,-1),(3.9,0)),gy=K(t,(.3,0),(.8,.6),(3.4,.6),(3.9,.9)),tear=K(t,(2.5,0),(4.4,1)) if t>2.5 else None)})
def s7(t,T): return dict(set='sea',cam=dict(u=t/T),actors={})
def s8(t,T):                                              # waits all night, breathing on the glass
    return dict(set='room',cam=cam(t,T,.3,4.1,5.2,zoom=.1),actors={
      'milo':body(t,.3,-.95,KZ,per=2.6,ph=-.1,amp=1.5,nod=K(t,(1.6,-5),(4.,13)),tilt=K(t,(1.4,0),(4.,11)),turn=K(t,(0,0),(3.,7)),smile=-.35,sad=.9,open_=min(blink(t,.8),K(t,(1.5,1),(2.3,.45),(2.7,.75),(3.7,0))),gy=-.4,la=(62,-4),ra=(62,-4))},fog2=.35+.3*max(0,br(t,2.6,-.35)))
def s9(t,T):
    return dict(set='room',day=1,cam=cam(t,T,.3,4.15,5.4),actors={
      'milo':body(t,.3,-1.05,K(t,(.7,KZ-.25),(1.15,KZ+.12),(1.45,KZ)),per=2.1,ph=.1,nod=K(t,(.5,15),(1.1,-4)),tilt=K(t,(.5,11),(1.1,0)),turn=K(t,(1.6,0),(2.3,-20)),smile=K(t,(.6,-.1),(1.1,1)),open_=min(K(t,(.45,0),(.8,1)),blink(t,1.9)),gx=K(t,(1.6,0),(2.,1)),la=(K(t,(.7,30),(1.2,60)),2),ra=(K(t,(.7,30),(1.2,60)),2))})
def s10(t,T):                                             # nobody is there; the colour goes
    return dict(set='room',day=1,cam=cam(t,T,K(t,(.3,.45),(1.7,.0)),4.45,7.4,zoom=.06),grey=K(t,(1.5,0),(3.2,1)),actors={
      'milo':body(t,1.0,-1.2,KZ,yaw=K(t,(.2,0),(1.,-22)),per=2.4,ph=.3,amp=K(t,(1,1),(2,.5)),turn=K(t,(.1,-14),(.9,-30),(2.6,-30),(3.5,-16)),nod=K(t,(2.3,0),(3.5,9)),smile=K(t,(.9,.9),(1.9,-.05),(3.2,-.6)),sad=K(t,(1.2,0),(2.4,1)),open_=blink(t,1.1,2.7),gx=1,la=(K(t,(.5,40),(1.6,5)),2),ra=(K(t,(.5,40),(1.6,5)),2))})
def s11(t,T):
    return dict(set='room',day=1,grey=1,cam=cam(t,T,-.2,4.35,5.9,zoom=.1,roll=K(t,(0,0),(T,-3))),actors={
      'milo':body(t,-.45,-1.0,KZ,per=1.9,ph=.1,amp=1.25,nod=K(t,(.3,4),(1.4,-3),(3.6,-2),(5,11)),tilt=K(t,(1,0),(3,-7)),turn=K(t,(.3,-14),(1.2,2)),smile=K(t,(0,-.6),(2,-.95)),sad=1,open_=min(blink(t,.9),K(t,(3.9,1),(4.9,.1))),gx=K(t,(.3,.8),(1.,-.2)),gy=.2,tear=K(t,(1.5,0),(3.6,1)) if t>1.5 else None,tear2=K(t,(2.7,0),(4.9,1)) if t>2.7 else None,la=(66,-4),ra=(66,-4))},fog=K(t,(0,1),(4.8,.55)),heart=1,drip=K(t,(.4,.1),(5,1)),white=K(t,(4.3,0),(5.2,1)))
def s12(t,T): return dict(set='none',actors={},white=1)
def s13(t,T):
    return dict(set='room',old=1,cam=cam(t,T,-.06,4.55,7.9),white=K(t,(0,1),(.7,0)),actors={
      'son':body(t,1.02,-1.3,KZ,per=2.4,ph=.2,turn=K(t,(.8,4),(1.5,-24)),tilt=K(t,(.8,0),(1.5,7)),nod=-6,smile=K(t,(1,.3),(1.7,-.05)),open_=blink(t,.9,3.1),gx=K(t,(.8,0),(1.3,1)),gy=-.4,la=(32,2),ra=(32,2)),
      'adult':body(t,-.8,-2.35,0,per=3.8,ph=.4,turn=K(t,(3.2,-5),(4.,12)),nod=K(t,(3.2,0),(4.,6)),smile=-.1,sad=.55,open_=blink(t,1.9,3.3),gy=-.2,gx=K(t,(3.2,.3),(3.7,-.9)))})
def s14(t,T):
    return dict(set='room',old=1,cam=cam(t,T,-.72,4.95,5.9,zoom=.1,roll=K(t,(0,2.6),(T,.3))),actors={
      'son':body(t,.95,-1.25,KZ,per=2.3,ph=.2,turn=-28,nod=-8,smile=.1,gx=1,gy=-.4),
      'adult':body(t,-.8,-2.1,0,per=3.9,ph=0,amp=1.3,turn=K(t,(.2,12),(1.,-3),(3.2,0)),nod=K(t,(.2,6),(1.1,-4),(3.6,3)),tilt=K(t,(1,0),(2.6,5)),smile=K(t,(.4,-.1),(2.4,.5)),sad=1,open_=min(blink(t,.9,2.9),K(t,(3,1),(3.8,.6))),gx=K(t,(.2,-.9),(.8,.3)),gy=-.3,tear=K(t,(2.2,0),(4.4,.95)) if t>2.2 else None)})
def s15(t,T):                                             # the glass fogs by itself, the heart draws itself
    return dict(set='room',old=1,cam=cam(t,T,.0,4.65,8.3,zoom=.1),actors={
      'son':body(t,1.62,-1.2,KZ,per=2.2,ph=.3,turn=K(t,(.9,-14),(1.4,-4)),nod=2,smile=K(t,(1.5,0),(3.6,.8)),mouth=K(t,(1.2,0),(1.6,.55),(3.1,.55),(3.5,0)),open_=blink(t,.8,3.9),gx=K(t,(.9,1),(1.3,.5)),la=(40,0),ra=(40,0)),
      'adult':body(t,-1.0,-1.9,0,per=3.,ph=.1,amp=K(t,(1,1),(2,.3),(3.6,1.4)),turn=K(t,(.9,2),(1.5,15)),nod=K(t,(.9,4),(1.5,4)),smile=K(t,(1.4,.25),(2,-.1),(4.4,.7)),sad=1,mouth=K(t,(1.7,0),(2.1,.4),(3.,.4),(3.6,0)),open_=blink(t,1.,3.8),gx=K(t,(.8,0),(1.3,-1)),tear=K(t,(3.2,0),(5,1)) if t>3.2 else None)},fog=K(t,(.4,0),(1.7,1)),heart=K(t,(1.9,0),(4.1,1)))
def s16(t,T):                                             # he was there all along
    g=K(t,(.5,0),(2.6,1));return dict(set='room',old=1,ghost=g,cam=cam(t,T,.02,4.95,9.1,zoom=.1),white=K(t,(6.3,0),(7.4,1)),actors={
      'son':body(t,1.62,-1.2,KZ,per=2.4,ph=.3,turn=K(t,(0,-6),(2.6,-20)),tilt=-4,nod=-4,smile=.8,open_=blink(t,1.7,4.4),gx=.7,la=(20,3),ra=(20,3)),
      'adult':body(t,-1.0,-1.9,0,per=3.8,ph=.1,amp=1.3,turn=K(t,(2.2,6),(3.6,16)),tilt=K(t,(2.2,0),(3.8,-7)),nod=K(t,(2.2,3),(3.6,0)),smile=K(t,(.5,.4),(3.,.85)),sad=.9,open_=min(blink(t,1.2),K(t,(3.2,1),(4.1,.0))),gx=K(t,(1.8,0),(2.6,-.6)),tear=.95,tear2=K(t,(2.5,0),(4.6,1)) if t>2.5 else None),
      'ghost':body(t,.22,-3.1,1.0,per=3.4,ph=.35,turn=K(t,(2.6,0),(4.,-9),(6.,8)),nod=7,tilt=4,smile=.95,open_=blink(t,2.3,4.9),gx=K(t,(2.6,0),(4.,.6),(6.,-.6)),gy=.5,la=(42,24),ra=(42,24))},fog=.85,heart=1)
# scene function, seconds, age text
SC=[(s1,3.0,'age 6'),(s2,4.3,'age 6'),(s3,7.3,'age 6'),(s4,2.3,'age 6'),(s5,3.7,'age 6'),(s6,4.8,'age 6'),(s7,4.0,'age 6'),(s8,4.3,'age 6'),(s9,2.9,'age 6'),(s10,4.0,'age 6'),(s11,5.3,'age 6'),(s12,2.2,''),(s13,4.5,'age 31'),(s14,4.5,'age 31'),(s15,5.3,'age 31'),(s16,7.6,'age 31')]
# scene number: who, words, from, to
SAY={2:[('milo',"I don't like storms, Dad..",.9,4.1)],3:[('dad',"See this heart?",4.2,5.5),('dad',"It means I'm right here.",5.6,7.3)],5:[('dad',"Someone's lost out there..",1.5,3.7)],6:[('dad',"Keep the light on for me, buddy.",1.1,4.3)],
     9:[('milo',"Dad! I kept it on!",1.0,2.9)],10:[('milo',"Dad?",1.5,3.6)],11:[('milo',"You said you were right here..",1.1,4.5)],13:[('son',"Daddy, why do we keep it on?",1.3,4.3)],14:[('adult',"So he can find his way home.",1.2,4.2)],15:[('son',"Daddy.. look!",1.3,3.6)],16:[('ghost',"I'm right here, buddy.",3.0,6.6)]}
NAMES=dict(milo='Milo',dad='Dad',son='Son',adult='Milo',ghost='Dad')
def heart_pt(p,s=.032):
    a=2*math.pi*p;return HEART[0]-s*16*math.sin(a)**3,HEART[1]+s*(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))+.05
def frames():
    o=[]
    for i,(f,T,age) in enumerate(SC,1):
        for k in range(round(T*FPS)): o.append((i,k/FPS,T))
    return o
def state(n): i,t,T=frames_[n];s=SC[i-1][0](t,T);s.update(scene=i,t=t,T=T,age=SC[i-1][2]);return s
frames_=frames()
STARTS=[n for n,(i,t,T) in enumerate(frames_) if t==0]+[len(frames_)]
def state_at(x):                                          # any moment in between, x counted in 24ths of a second
    i=next(k for k in range(len(SC)) if STARTS[k]<=x<STARTS[k+1] or k==len(SC)-1);f,T,age=SC[i];t=(x-STARTS[i])/24;s=f(t,T);s.update(scene=i+1,t=t,T=T,age=age);return s

if __name__=='__main__': print(len(frames_),'pictures',len(frames_)/FPS,'s');[state(n) for n in range(len(frames_))]
