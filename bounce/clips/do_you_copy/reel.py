"""DO YOU COPY?: every shot of the 60 seconds. Each c<name>() builds the place and returns (move(T seconds, u 0-1), {who: person})"""
from shots import *
V=72.;XM=-212.;upd=lambda:bpy.context.view_layer.update()
def K(t,*ks):
    if t<=ks[0][0]: return ks[0][1]
    for (a,u),(b,v) in zip(ks,ks[1:]):
        if t<=b: e=ez((t-a)/(b-a));return tuple(x+(y-x)*e for x,y in zip(u,v)) if isinstance(u,tuple) else u+(v-u)*e
    return ks[-1][1]
def yaw_to(d): return math.degrees(math.atan2(-d[0],d[1]))
def head(w,up=.55): return w.r['parts']['Head'].matrix_world@Vector((0,0,up))
def joints(w): return [w.r['root'],*w.r['joints'].values()]
def glow(l): l.visible_glossy=False;return l
def light(to,frm,k=1.,warm='#ffe2bd',cool='#9db8ff',rim='#8fb0ff'):
    """soft warm key from the camera's side, cool fill, bright edge from behind"""
    to=Vector(to);d=(Vector(frm)-to);d.z=0;d.normalize();s=Vector((-d.y,d.x,0));return [glow(area(tuple(to+d*8+s*5+Vector((0,0,6))),tuple(to),900*k,warm,2.6)),glow(area(tuple(to+d*8-s*7+Vector((0,0,2))),tuple(to),330*k,cool,4)),glow(area(tuple(to-d*7+s*3+Vector((0,0,6))),tuple(to),900*k,rim,2.4))]
# ------------------------------------------------ racing
class Drive:
    """Dad at the wheel, racing. Same car and body as in the crash, before anything has happened"""
    def __init__(s,y=0.,beams=True,smile=.55): s.X=Flip(1.35,beams=beams);common(s.X);s.y=y;[setattr(m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],'default_value',.10) for k_,m in F.M.items() if k_[:3]==('#f2f4f8',.4,1.2)];s.g=s.X.g;s.dad=s.X.dad;s.sm=smile;s.kl=glow(area((0,0,0),(0,0,-1),30000,'#e6ecff',8));s.fl=glow(area((0,0,0),(0,0,-1),15000,'#ffdcae',8))
    def at(s,T,x,yaw=0.,roll=0.,y=None,steer=0.):
        X=s.X;X.at(.01);y=s.y if y is None else y;b=.03*math.sin(T*23)+.02*math.sin(T*37+1);s.g.rotation_quaternion=Euler((q(roll+.25*math.sin(T*17)),q(.25*math.sin(T*21)),q(yaw))).to_quaternion();s.g.location=(x,y,b+.02)
        for w_ in X.w: w_.rotation_euler=(w_.rotation_euler[0],x/(C*WR),0)
        X.p['wheel'].rotation_euler=(q(steer),q(18),0);s.kl.location=(x-20,12,16);s.kl.rotation_euler=(Vector((x,y,2))-s.kl.location).to_track_quat('-Z','Y').to_euler();s.fl.location=(x-16,-14,9);s.fl.rotation_euler=(Vector((x,y,2))-s.fl.location).to_track_quat('-Z','Y').to_euler()
        for i,o in enumerate(X.sh):
            if i: o.hide_render=True
    def cam(s,T,*a,**k): s.X.cam(.01,*a,**k);[setattr(o,'hide_render',True) for i,o in enumerate(s.X.sh) if i];j=.012;CO.location+=Vector((j*math.sin(T*41),j*math.sin(T*33+1),j*math.sin(T*53+2)))
def rivals(*A):
    """(look, x offset, lane): other cars that keep their place beside Dad's"""
    R=[]
    for k,dx,y in A: g,w,_=racer(k,beams=True);g.scale=(C,)*3;mark(g,*w);R.append((g,w,dx,y))
    def at(T,x):
        for i,(g,w,dx,y) in enumerate(R):
            xx=x+dx+.8*math.sin(T*1.7+i*2);g.location=(xx,y+.25*math.sin(T*1.1+i),.02+.03*math.sin(T*25+i));g.rotation_euler=(0,0,0)
            for w_ in w: w_.rotation_euler=(w_.rotation_euler[0],xx/(C*WR),0)
    at.R=R;return at
class Spray:
    """wet mist thrown up behind fast tyres"""
    def __init__(s,n=3): s.m=[Smoke(c='#dfe7fa',seed=20+i) for i in range(n)]
    def at(s,T,P):
        for m,(x,y) in zip(s.m,P): m.at((x+17,y,1.5),(17,6.5,4.2),.10,0,(-T*6,0,-T*2))
def c1a():
    """HOOK: the pack comes flying at us out of the night, Dad in front, and he roars right past"""
    go=circuit();Z.rich(-240,90,74,52);D_=Drive(0);rv=rivals(('green',19,7),('orange',27,-7.5),('purple',44,1),('red',52,8) if 'red' in LV.LOOKS else ('black',52,8));rn=Drizzle(-30,20,-12,12,1500);sp=Spray(2)
    def f(T,u):
        x=20-V*T;go(T);D_.at(T,x);rv(T,x);sp.at(T,((x,0),(x+19,7)));e=ez(cl(u));s=Vector((0,.10*math.sin(T*70),.08*math.sin(T*83)))*(.4+1.6*u*u)
        look_(Vector((x-38+19*e,12.6-2.3*e,2.5-.3*e))+s,Vector((x+.5-2*e,.3,2.4+.2*(1-e)))+s*.6,28-4*e,roll=-5+6*u,fstop=8,focus=(x-8,0,2));rn.at(T,x-25,2)
    return f,{}
def c2a(smile=.55):
    go=circuit();D_=Drive(0,smile=.6);rv=rivals(('green',15,7.5),)
    def f(T,u):
        x=20-V*T;go(T);D_.at(T,x);rv(T,x);D_.dad.face(smile=.65,gx=.2,open_=blinky(T,1.3));D_.X.p['net'].hide_render=True
        D_.X.dad.hang(la=(-.89,.42,.06),ra=(-.89,-.42,.06),turn=4+4*math.sin(T*1.2),nod=-4,tilt=3*math.sin(T*.9));D_.cam(T,(-.66+.07*u,.18-.10*u,1.93),(.74,-.62,1.76),18.5+2.5*u,roll=3-3*u,fstop=4)
    return f,dict(dad=D_.dad)
def blinky(t,*at):
    for a in at:
        if a<=t<a+.17: return .1
    return 1.
def c2b():
    """what Dad sees: the photo of Milo taped beside the wheel"""
    go=circuit();D_=Drive(0);rv=rivals(('orange',-44,8),('purple',-60,-6));mark(D_.X.ph)
    def f(T,u): x=20-V*T;go(T);D_.at(T,x);rv(T,x);D_.X.ph.scale=(.36,)*3;D_.X.ph.location=(-.60,-.02,1.66);D_.cam(T,(.35-.16*u,-.12,1.92),(-.60,-.06,1.67),21+4*u,roll=-3+3*u,fstop=3)
    return f,{}
def c2d():
    go=circuit();D_=Drive(0);rv=rivals(('green',17,7.5),('orange',25,-7))
    def f(T,u):
        x=-40-V*T;go(T);D_.at(T,x);rv(T,x);D_.dad.face(smile=.9,gx=-.35,gy=-.1,open_=blinky(T,.25,1.75));D_.X.p['net'].hide_render=True
        D_.X.dad.hang(la=(-.89,.42,.06),ra=(-.89,-.42,.06),turn=9-3*u,nod=-3,tilt=-4);D_.cam(T,(-.60+.14*u,.02-.16*u,1.90),(.74,-.64,1.80),20+4*u,roll=-2,fstop=2.8)
    return f,dict(dad=D_.dad)
def c2e():
    """side by side at full speed along the packed stand, Dad's nose in front"""
    go=circuit();D_=Drive(0);rv=rivals(('green',8.5,-7.6),('orange',33,1));rn=Drizzle(-26,26,-10,10,1300);sp=Spray(2)
    def f(T,u): x=-90-V*T;go(T);D_.at(T,x);rv(T,x);sp.at(T,((x,0),(x+8.5,-7.6)));look_((x-15+5*u,25-2*u,3.4),(x+.3,-2,4.1),23+2*u,roll=3-4*u,fstop=9,focus=(x,0,2));rn.at(T,x-4,12)
    return f,{}
def c3a():
    """the car in front loses it: it spins round and round in its own tyre smoke, right in Dad's way"""
    go=circuit();Z.rich(-240,90,40,20);D_=Drive(0);g,w,_=racer('orange',beams=True);g.scale=(C,)*3;mark(g,*w);rv=rivals(('green',30,7.5),);S_=[Smoke(c='#e9edf8',seed=i) for i in range(3)];rn=Drizzle(-26,26,-10,10,1000)
    def f(T,u):
        x=-60-V*T;gap=33-13*u;ox=x-gap;go(T);D_.at(T,x);rv(T,x);g.location=(ox,1.4*math.sin(u*5),.02);g.rotation_euler=(q(4*math.sin(u*6)),0,q(300*max(0,u)**1.25+12))
        for w_ in w: w_.rotation_euler=(w_.rotation_euler[0],-7*T,0)
        for i,m in enumerate(S_): m.at((ox+4+i*6,1.5-i,2.2+i*.7),((9+7*i)*cl(u*3+.2),(8+2*i)*cl(u*3+.2),(4.5+1.6*i)*cl(u*3+.2)),(.42-.10*i),0,(-T*5,i,-T*3))
        s=Vector((0,.08*math.sin(T*67),.08*math.sin(T*79)));look_(Vector((ox-15+2*u,20.5,7.5))+s,Vector((ox+gap*.30,-.5,1.9)),19.5+3*u,roll=-4+6*u,fstop=10,focus=(ox,0,2));rn.at(T,ox-10,6)
    return f,{}
def c3b():
    """his smile drops. The world stretches away behind him (dolly zoom), orange smoke light on his face"""
    go=circuit();D_=Drive(0);al=glow(area((0,0,0),(0,0,-1),0,'#ffb27a',3))
    def f(T,u):
        x=-95-V*T;go(T);D_.at(T,x,roll=-1.5*u);e=ez(cl(u*1.25));D_.dad.face(smile=.65-1.3*cl(u*3.2),sad=cl(u*3),mouth=.0 if u<.38 else .55,gy=.1);D_.X.p['net'].hide_render=True;D_.X.dad.hang(la=(-.89,.42,.10),ra=(-.89,-.42,.10),chest=(.05-.10*e,0,1),turn=2,nod=-2)
        d=1.;D_.cam(T,(-.80+.30*e,-.46-.04*e,1.86),(.74,-.65,1.80),25.5-7*e,roll=5*e,fstop=2.8);al.location=CO.location+Vector((0,1,.5));al.data.energy=700*e;al.rotation_euler=(D_.dad.r['parts']['Head'].matrix_world.translation-al.location).to_track_quat('-Z','Y').to_euler()
    return f,{}
def c3c():
    """he throws the car sideways. Tyres smoke, sparks, the two cars clip, and it starts to lift"""
    go=circuit();D_=Drive(0);g,w,_=racer('orange',beams=True);g.scale=(C,)*3;mark(g,*w);S_=[Smoke(c='#e9edf8',seed=i+4) for i in range(2)];rn=Drizzle(-26,26,-10,10,900)
    def fly(i,t,R):
        h=.40+R.uniform(0,.2);a=t-h
        if a<0 or a>R.uniform(.15,.5): return 0,0,-90,0
        x=-130-60*h-4;return x-45*a+R.uniform(-18,18)*a,1.+R.uniform(-16,16)*a,1.+R.uniform(0,14)*a-14*a*a,.06*R.uniform(.5,1.4)
    sp=Bits(260,fly,'spark',5)
    def f(T,u):
        x=-130-60*T;go(T);hit=cl((T-.40)/.30);D_.at(T,x,yaw=ez(cl(u*1.15))*62,roll=-7*math.sin(PI*cl(u))-10*hit,y=-1.5*u,steer=-90*cl(u*3));D_.g.location.z+=1.1*hit*hit;ox=x-26+20*cl(T/.40)-4*hit;g.location=(ox,-9.+2.5*cl(T/.4)-6*hit,.02);g.rotation_euler=(0,0,q(160+90*u))
        for m,(dx,s_) in zip(S_,((7,1.),(15,1.3))): m.at((x+dx,-1,2.3),(13*s_,9*s_,5*s_),.30,0,(-T*5,0,-T*3))
        sp.at(T);a=.07+.55*(math.exp(-7*(T-.40)) if T>.4 else 0);s=Vector((a*math.sin(61*T),a*math.sin(53*T+2),a*math.sin(71*T)));look_(Vector((x-27+2*u,11,3.3))+s,Vector((x-1,0,2.6))+s*.6,25+2*u,roll=6-9*u+a*3*math.sin(47*T),fstop=10,focus=(x,0,2));rn.at(T,x-14,5)
    return f,{}
# ------------------------------------------------ in the stand
def fans_front():
    b,m=milo(),team_mom();st=box(XM+1.8,-39.6,5.65,3.0,1.8,.9,mat('#39435c',.6),.04);light((XM,-39,9.5),(XM,-20,9),.8);return b,m
def c1b():
    go=circuit(gate=XM,dim=.5);b,m=fans_front();rn=Drizzle(-16,16,-6,6,350)
    def f(T,u):
        go(T+.3);b.pose(T,XM+1.8,-39.4,6.1,yaw=-6,lean=6,la=(40,14),ra=(150,-34),head=(-2,3,-10));b.face(smile=.5,mouth=.0,gx=.3);m.pose(T,XM-1.55,-39.9,5.2,yaw=12,la=(18,2),ra=(150+8*math.sin(T*7),16),head=(0,-3,8));m.face(smile=.9,gx=-.4,open_=blinky(T,1.))
        look_((XM+2.6-.8*u,-25.5,8.3),(XM+.55,-39.3,9.15),45+6*u,roll=0,fstop=1.1,focus=(XM+1.,-39,9));rn.at(T,XM,-32)
    return f,dict(milo=b)
def c2c():
    go=circuit(gate=XM,dim=.5);b,m=fans_front();mark(*joints(b),*joints(m));rn=Drizzle(-16,16,-6,6,350)
    def f(T,u):
        go(T+1.3);h=abs(math.sin(T*6.4))*.75;b.pose(T,XM+1.8,-39.4,6.1+h,yaw=-4,la=(162+12*math.sin(T*13),-26),ra=(162-12*math.sin(T*13),-26),head=(6,2,-4),ll=16*h,rl=-10*h);b.face(smile=.9,mouth=.5);m.pose(T,XM-1.9,-39.9,5.2+.3*abs(math.sin(T*5+1)),yaw=8,la=(150,20),ra=(146+14*math.sin(T*10),24),head=(0,-3,10));m.face(smile=1.,gx=-.5)
        look_((XM+.2+1.*u,-24.5,9.6),(XM+.4,-39.3,9.55),42+5*u,roll=-4+4*u,fstop=1.1,focus=(XM+1,-39,9));rn.at(T,XM,-32)
    return f,dict(milo=b)
# ------------------------------------------------ after the crash
WT=5.55
class Wreck:
    """the wreck lying on its roof, fire at the nose, the others stopped on the track with their lights on, the crowd on its feet and silent"""
    def __init__(s,cars=True,fire=1.,lights=True,near=True,ins=None,big=None):
        s.go=circuit(sad=True,gate=XM);s.X=X=Flip(1.);soot_suit(X.dad);X.at(WT);X.p['net'].hide_render=True;s.g=X.g;upd();s.M=Matrix.LocRotScale(X.g.location,X.g.rotation_quaternion,(C,)*3);R_=s.M.to_3x3();o=R_@Vector((0,-1,0));o.z=0;s.o=o.normalized();f=R_@Vector((-1,0,0));f.z=0;s.f=f.normalized();w=s.W((-.05,-1.45,1.95));s.O=Vector((w.x,w.y,0))-s.f*1.97;s.dad=X.dad;s.hz=1.0
        X.ph.hide_render=True;[setattr(c,'hide_render',True) for c in X.ph.children_recursive];s.cabk=[l.data.energy for l in X.cab]
        for l in X.cab: l.data.energy*=.35
        e=s.W((-2.9,0,1.2));s.e=Vector((e.x,e.y,0));s.F=[Smoke(c='#3a3438',seed=5,scale=.55),Smoke(c='#3a3438',seed=8,scale=.9)];s.SM=[Smoke(c=c,seed=i,scale=k) for i,(c,k) in enumerate((('#5d5d69',.20),('#7a7a86',.27)))];s.k=fire;s.L=[point((0,0,0),1,c,z) for c,z in (('#ff8a2e',1.6),('#ffb25a',1.))];s.em=Bits(70,s.ember,'spark',5);s.db=Debris([(2.68,12,14,10,1.1),(BOOM,40,30,26,1.1)],7);s.db.at(9.)
        s.ins,s.big=ins,big
        if ins or big: s.I=[Smoke(c='#3a3438',seed=51+i,scale=k,rag=1.5) for i,k in enumerate((1.3,1.1,1.0,1.2))];s.il=glow(point((0,0,0),1,'#ff8a2e',.7));s.ie=Bits(60,s.iember,'spark',8)
        if big: s.B=[Smoke(c='#3a3438',seed=61+i,scale=k,rag=1.7) for i,k in enumerate((.42,.5,.46))];s.bl=[point((0,0,0),1,c,2.5) for c in ('#ff7a24','#ffa040','#ff6a1c')];s.be=Bits(240,s.bember,'spark',9);s.bs=Smoke(c='#3c3c46',seed=71,scale=.16,rag=1.6)
        if cars:
            for k,x,y,a in (('green',-186,9,12),('purple',-176,-8,-16),('orange',-165,3,160),('black',-250,10,188)): g,w_,_=racer(k,beams=True);g.scale=(C,)*3;g.location=(x,y,.02);g.rotation_euler=(0,0,q(a));[setattr(v_,'value',1.) for K_ in (hurt(g) if k=='orange' else ()) for v_ in K_]
        hr=[o for o in X.g.children if abs(o.location.x-1.02)<.01 and abs(o.location.z-1.86)<.01 and o.location.y<-1];assert hr;[setattr(o,'hide_render',True) for o in hr]                         # the head rest on his side broke off
        s.wl=[glow(area((0,0,0),(0,0,-1),0,c,z)) for c,z in (('#ffc793',1.3),('#a9c4ff',1.6))]
    def face_light(s,T,k=1.,a=5.2,b=(2.6,-2.4),z=(1.5,1.9)):
        """firelight from one side and cool moonlight from the other, low enough to reach in under the car"""
        for l,bb,zz,en in zip(s.wl,b,z,(420*(1+.13*math.sin(T*27)+.08*math.sin(T*41)),260)): l.location=s.P(a,bb,zz);l.rotation_euler=(s.P(-1.4,0,1.)-l.location).to_track_quat('-Z','Y').to_euler();l.data.energy=en*k
    def W(s,v): return s.M@Vector(v)
    def P(s,a,b,z=0): return s.O+s.o*a+s.f*b+Vector((0,0,z))
    def ember(s,i,t,R):
        L=R.uniform(.8,1.9);a=(t+R.uniform(0,L))%L;x=s.e+Vector((R.uniform(-3,3)+1.5*math.sin(t*2+i),R.uniform(-3,3),1.5+R.uniform(4,9)*a));return x.x,x.y,x.z,.05*R.uniform(.5,1.3)*(1-a/L)*cl(s.k)
    def iember(s,i,t,R):
        L=R.uniform(.5,1.2);a=(t+R.uniform(0,L))%L;x=s.P(-4.4+R.uniform(-2,2.2)+1.2*a,R.uniform(-2,1.8)+.3*math.sin(5*t+i),1.+R.uniform(1,2.4)*a);return x.x,x.y,x.z,.028*R.uniform(.5,1.3)*(1-a/L)*cl(s.v*1.6)
    def bember(s,i,t,R):
        L=R.uniform(.8,2.);a=(t+R.uniform(0,L))%L;c=s.X.g.location+s.f*R.uniform(-8,8)+s.o*R.uniform(-4,4);return c.x+1.6*math.sin(t*2.2+i)+2*a,c.y+1.2*math.cos(t*1.8+i),2+R.uniform(5,13)*a,.085*R.uniform(.4,1.3)*(1-a/L)*cl(s.g_)
    def blaze(s,T):
        """the fire inside: it starts on the far seat behind him, creeps along the roof lining and the back, then licks out of the window. big: the whole car burns"""
        a,b,d=s.ins or (1,1,1);v=s.v=a+(b-a)*cl(T/d);fk=1+.14*math.sin(T*25)+.10*math.sin(T*43+1)+.06*math.sin(T*71)
        g=cl(v/.7)**.7;p=s.P(-6.2+1.6*v,1.6-1.5*v,.9+.9*g);s.I[0].at(p,(.9+5.6*g,.9+5.6*g,.9+3.6*g),1.4,46,(0,0,-T*2.6))
        g=ez(cl((v-.34)/.4));p=s.P(-4.2,-2.9,1.6);s.I[1].at(p,(5.5*g+.01,5.5*g+.01,3.9*g+.01),1.4,42*g,(3,0,-T*2.9))
        g=ez(cl((v-.52)/.4));p=s.P(-3.4,2.9,1.5);s.I[2].at(p,(4.6*g+.01,4.6*g+.01,3.6*g+.01),1.4,42*g,(1,2,-T*2.8))
        g=ez(cl((v-.64)/.36));p=s.P(-.1,-2.5,3.2+.6*g);s.I[3].at(p,(3.6*g+.01,3.6*g+.01,4.6*g+.01),1.3,42*g,(4,1,-T*3.4))
        s.il.location=s.P(-3.3,-.3,2.1);s.il.data.energy=(60+1500*v)*v*fk;s.ie.at(T)
        if s.big:
            t0,t1=s.big;g=s.g_=ez(cl((T-t0)/max(.01,t1-t0)));c=s.X.g.location;j=1+.06*math.sin(T*9)
            for m,bb,h,sz,sp in zip(s.B,(-1.,5.5,-6.5),(6.2,4.6,4.9),((17,15,17),(12,12,12.5),(13,12,13)),(3.0,3.5,3.3)): q_=c+s.f*bb;m.at((q_.x,q_.y,1+(h-1)*g),(sz[0]*g+.01,sz[1]*g+.01,sz[2]*g*j+.01),1.5,30*g,(bb,0,-T*sp))
            for l,bb,aa,h,e_ in zip(s.bl,(0,6,-6),(5.5,5,5),(7,4,4),(1.,.5,.5)): l.location=c+s.f*bb+s.o*aa+Vector((0,0,h));l.data.energy=52000*g*fk*e_
            s.be.at(T);s.bs.at((c.x+4,c.y+3,22),(30*g+.01,26*g+.01,30*g+.01),1.3*g,0,(0,2,-T*1.1))
    def at(s,T,k=None,low=False):
        if s.ins or s.big: s.blaze(T)
        k=s.k if k is None else k;s.go(0);e=s.e;s.F[0].at((e.x,e.y,2.6),(10.5,9.5,8.5*max(.3,k)),1.1,42*k,(2,0,-T*3.2));s.F[1].at((e.x+1.5,e.y-1.5,1.4),(6,6,4.4),1.0,34*k,(0,3,-T*3.8));s.SM[0].at((e.x+3,e.y+5,13),(17,15,22),1.1,0,(1,2,-T*1.0));s.SM[1].at((e.x+9,e.y+11,23),(25,21,18),.75,0,(5,1,-T*.7))
        fk=1+.16*math.sin(T*27)+.10*math.sin(T*41+1)+.06*math.sin(T*67)
        for l,v,a in zip(s.L,((-1,-3.5,4.5),(1,3,6)),(1.,.5)): l.location=e+Vector(v);l.data.energy=9000*k*fk*a
        s.em.at(T)
    def hang(s,turn=72,nod=0,tilt=0,la=(.82,-.34,.45),ra=(-.3,.3,.9),chest=(0,-.14,1)): s.dad.hang(chest=chest,turn=turn,nod=nod,tilt=tilt,la=la,ra=ra)
def openv(d):
    """the broken visor is pushed up out of the way: now you see his whole face"""
    for g_ in d.helm[1:]: [setattr(o,'hide_render',True) for o in g_.children_recursive]
def c5a():
    """through the broken window: he hangs upside down in his belt, black with soot. His eyes open"""
    S=Wreck();d=S.dad;t=S.P(0,0,1.6);rn=Drizzle(-9,9,-5,5,260)
    def f(T,u):
        S.at(T);S.hang(turn=70+4*u,nod=-3+2*math.sin(T*1.5),tilt=4*math.sin(T*1.1));S.face_light(T,.9);o=K(T,(.55,.1),(.85,.45),(1.05,.15),(1.25,.15),(1.55,.85));d.face(smile=-.25,sad=1,open_=o,gx=0);a=S.P(6.9-1.5*u,1.5-.9*u,1.25);look_(a,S.P(-1.2,.1,1.12),35+5*u,roll=5-6*u,fstop=3.2,focus=head(d));rn.at(T,S.P(4,0).x,S.P(4,0).y)
    return f,dict(dad=d)
def nozzle(c): return c.r['parts']['Right Arm'].matrix_world@Vector((0,.5,-1.2))
def jet():
    """white powder blown out of the nozzle: a thin hard stream that opens up into a thick cloud"""
    J=[Smoke(c='#f4f7ff',seed=30+i,scale=s_) for i,s_ in enumerate((1.6,1.,.6,.4))]
    def at(T,a,b,k=1.,grow=1.):
        for i,(m,v,z) in enumerate(zip(J,(.18,.42,.75,1.02),(1.1,2.2,4.,6.5*grow))): p=a.lerp(b,v);m.at((p.x,p.y,max(z*.30,p.z)),(z,z,z*.8) if k>.02 else (.01,)*3,(3.2,1.8,1.3,1.)[i]*k,0,(0,i,-T*4) if i else (T*9,0,0))
    return at
def c5b():
    """Dad's own eyes, upside down: only fire. Blink: a man comes running out of the smoke. Blink: he is right there, spraying"""
    S=Wreck();c=crew(0);mark(*joints(c));e=extinguisher();c.hold(e,'Right Arm',(-.1,.2,-1.05),(-62,0,0));J=jet();F2=Smoke(c='#3a3438',seed=12,scale=.55);SM2=Smoke(c='#8a8a96',seed=3,scale=.22);l2=point((0,0,0),1,'#ff8a2e',1.5);light(S.P(6,0,3),S.P(0,0,2),.9,warm='#ffc890');W3=Smoke(c='#f6f8ff',seed=41,scale=.5);glow(area(tuple(S.P(.6,2.2,3.)),tuple(S.P(4.5,-2,1.4)),900,'#eef3ff',2.))
    for o in S.X.dad.r['collection'].objects:
        o.hide_render=True
    for g_ in S.X.dad.helm: [setattr(o,'hide_render',True) for o in g_.children_recursive]
    for i,o in enumerate(S.X.sh): o.hide_render=True
    eye_=S.P(-1.35,1.0,1.02);fp=S.P(13,-7.5)
    def f(T,u):
        S.at(T,low=True);F2.at((fp.x,fp.y,2.2),(8,7,8),1.1,46,(3,0,-T*3.4));SM2.at((fp.x+2,fp.y-7,7),(22,14,15),.8,0,(2,1,-T*.9));l2.location=fp+Vector((0,0,4));l2.data.energy=8000*(1+.2*math.sin(T*29))
        if T<1.45: c.r['root'].location=(0,0,-60);J(T,Vector((0,0,-50)),Vector((0,0,-52)),0);W3.at((0,0,-50),(.01,)*3,0)
        elif T<2.95:
            r=(T-1.45)/1.5;p=S.P(25-13*r,2.6-1.6*r);c.walk(T,2.3,54,x=p.x,y=p.y,yaw=yaw_to(-S.o)+8,lean=13,la=(66+18*math.sin(T*14),-14),ra=(58,-16),head=(6,0,0));c.face(smile=-.3,sad=.8,mouth=.5);J(T,Vector((0,0,-50)),Vector((0,0,-52)),0);W3.at((0,0,-50),(.01,)*3,0)
        else:
            r=T-2.95;p=S.P(6.6-.4*r,.7);c.pose(T,p.x,p.y,0,yaw=yaw_to(-S.o)+10*math.sin(T*3),lean=10+1.5*math.sin(T*11),la=(70,-22),ra=(66,-20),head=(0,0,0));c.face(smile=-.3,sad=.9,mouth=.35);upd();k=cl(r/.2);J(T,nozzle(c)+Vector((0,0,.5)),S.P(1.5+.5*math.sin(T*5),-3.4+1.5*math.sin(T*4),1.0),k,1+.4*r);z=cl((r-.55)/.8);W3.at(S.P(3.6,-.5,1.7),(max(.01,8*z),max(.01,8*z),max(.01,6.5*z)),1.5*z,0,(0,0,-T*2))
        m=Vector((.05*math.sin(T*1.9),.05*math.sin(T*1.3+1),.04*math.sin(T*2.3)));look_(eye_+m,S.P(8,.2+.6*math.sin(T*1.1),1.9+.25*math.sin(T*.9)),22,roll=180+6*math.sin(T*1.25),fstop=2.8,focus=S.P(7.5,.5,2.5))
    return f,{}
def c6a():
    """Milo sees it. He goes straight over the railing and the wall"""
    go=circuit(sad=True,gate=XM);b,m=fans_front();mark(*joints(b),*joints(m),CO);fl=glow(area((XM-4,-14,7),(XM,-38,8),3000,'#ff8a3a',5));rn=Drizzle(-16,16,-8,8,500)
    def f(T,u):
        go(0);a=cl((T-.22)/.98);x=XM+1.8-.6*a;y=-39.4+12.5*a;z=6.1*(1-a)+7.2*a*(1-a);s=K(T,(0,0.),(.16,1.),(.3,0.));air=math.sin(PI*a);b.pose(T,x,y,z-.35*s,yaw=0,lean=8+14*s+10*air,la=(60+95*air,20-46*air),ra=(40+115*air,20-46*air),head=(2,0,0),ll=48*air-20*s,rl=-34*air+18*s);b.face(smile=-.8,sad=1,mouth=.7,tear=.3)
        r=ez(cl((T-.35)/.35));m.pose(T,XM-2.0,-39.3+.5*r,5.2,yaw=-12*r,lean=6+15*r,la=(20+72*r,-8),ra=(20+84*r,-20),head=(4,0,-10));m.face(smile=-.5,sad=1,mouth=.6,gx=.5);fl.data.energy=3000*(1+.18*math.sin(T*27));upd();h=head(b,0);look_((XM+3.5-2*u,-13.5+1.5*u,2.6),Vector((h.x+.1,h.y,h.z-.75)),56-9*u,roll=-4+5*u,fstop=1.3,focus=h);rn.at(T,XM,-24)
    return f,dict(milo=b)
def c6b():
    """he runs and runs across the wet track, the fire lighting up his face"""
    S=Wreck();b=milo();mark(*joints(b),CO);a0=Vector((XM+1,-27,0));a1=S.P(5,1);fl=glow(area((0,0,0),(0,0,-1),2600,'#ff8a3a',3));rn=Drizzle(-14,14,-10,10,700)
    def f(T,u):
        S.at(T);p=a0.lerp(a1,.10+.62*u);d=(a1-a0).normalized();b.walk(T,3.1,62,x=p.x,y=p.y,yaw=yaw_to(d),lean=17,la=(66*math.sin(T*19.5),10),ra=(-66*math.sin(T*19.5),10),head=(9,0,0));b.face(smile=-.8,sad=1,mouth=.55,tear=.8,tear2=.5);s=Vector((.06*math.sin(T*23),0,.10*math.sin(T*31)));c=p+d*9+Vector((2.2-1.2*u,0,2.3));look_(c+s,p+Vector((0,0,2.55))+s*.5,28+3*u,roll=3-4*u,fstop=2.8,focus=p+Vector((0,0,3)));fl.location=p+d*8+Vector((-4,0,4));fl.rotation_euler=(p+Vector((0,0,2.5))-fl.location).to_track_quat('-Z','Y').to_euler();fl.data.energy=2600*(1+.2*math.sin(T*27));rn.at(T,p.x,p.y+5)
    return f,dict(milo=b)
LIE=dict(a=5.15,tilt=77,z=.50)
def lie(S,b,T,k=1.,head_=(64,0,0),z=None,tilt=None,a=None,la=(20,16),ra=(20,16),**f):
    """Milo on his back on the road, his head right by the window, looking up and back at Dad: now both faces are the same way up"""
    p=S.P(a or LIE['a'],.15);b.pose(T,p.x,p.y,0,yaw=yaw_to(S.o),la=la,ra=ra,head=head_,ll=0,rl=0);b.r['root'].rotation_euler=(q((tilt or LIE['tilt'])*k),0,q(yaw_to(S.o)));b.r['root'].location.z=(z or LIE['z'])*k;b.face(**f)
def show(o,at,cam_,roll=0,s=1.05):
    """the photo, held so its front is turned to us"""
    o.location=at;d=Vector(cam_)-Vector(at);o.rotation_euler=(q(roll*.3),q(roll),q(yaw_to(d)));o.scale=(s,)*3
def photo_in(S,part,at,rot,s=1.05):
    o=photo();o.parent=part;o.location=at;o.rotation_euler=tuple(q(v) for v in rot);k=part.matrix_world.to_scale().x;o.scale=(s/k,)*3;return o
def crewmen(S,*A):
    L=[]
    for k,a,b_,yw in A: c=crew(k);e=extinguisher();c.hold(e,'Right Arm',(-.1,.2,-1.05),(-62,0,0));p=S.P(a,b_);L.append((c,p,yw))
    def at(T):
        for i,(c,p,yw) in enumerate(L): c.pose(T+i,p.x,p.y,0,yaw=yw,lean=8+1.5*math.sin(T*9+i),la=(66,-20),ra=(62,-18));c.face(smile=-.2,sad=.9)
    at.L=L;return at
def c6c():
    """he drops down on the road and lies back, so he can look Dad in the face"""
    S=Wreck(fire=.75,ins=(.05,.12,1.6));b=milo();mark(*joints(b));J=jet();light(S.P(2,0,1.5),S.P(10,-8),.7,warm='#ffc890');rn=Drizzle(-12,12,-8,8,400)
    def f(T,u):
        S.at(T);J(T,S.P(7,17,3.2),S.P(-1,10.5,1.6),1.);k=K(T,(.12,.0),(1.0,1.));lie(S,b,T,k,head_=(10+54*k,0,0),la=(55*math.sin(PI*k)+4,16),ra=(70*math.sin(PI*k)+4,16),smile=-.6,sad=1,tear=.7);b.r['joints']['Left Leg'].rotation_euler.x=q(75*math.sin(PI*k));b.r['joints']['Right Leg'].rotation_euler.x=q(60*math.sin(PI*k))
        S.hang(turn=70,nod=-4);S.face_light(T,1.3,a=7);S.dad.face(smile=-.1,sad=1,open_=.6,gx=.2);upd();look_(S.P(2.8-1.0*u,-8.8+.8*u,7.4-.8*u),S.P(1.2,0,.9).lerp(head(b,0),.72-.25*k),32+4*u,roll=-3+3*u,fstop=4,focus=S.P(2,0,1.5));rn.at(T,S.P(5,-3).x,S.P(5,-3).y)
    return f,dict()
def c6d():
    """Dad's eyes again: the whole world is upside down, and Milo's face is the only thing the right way up"""
    S=Wreck(fire=.75,ins=(.12,.2,2.1));b=milo();bl=glow(area(tuple(S.P(-.4,1.6,1.5)),tuple(S.P(1.6,0,.6)),60,'#ffcf9a',.8))
    for o in S.X.dad.r['collection'].objects:
        o.hide_render=True
    for g_ in S.X.dad.helm: [setattr(o,'hide_render',True) for o in g_.children_recursive]
    for o in S.X.sh: o.hide_render=True
    def f(T,u): S.at(T);S.hang();S.face_light(T,.25,a=4.5);lie(S,b,T,head_=(80,0,0),tilt=93,z=1.5,a=5.6,smile=-.5,sad=1,mouth=.0 if T<.45 else .3*abs(math.sin(T*7)) if T<1.7 else 0,tear=.9,tear2=.6,open_=blinky(T,.3,1.6));upd();h=head(b,.45);look_(S.P(-.75+.3*u,.1,1.02),h+Vector((0,0,.10)),23+4*u,roll=180+4-5*u,fstop=1.6,focus=head(b,.5))
    return f,dict(milo=b)
def c6e():
    """Dad hears him. He finds a smile"""
    S=Wreck(fire=.8,ins=(.10,.34,2.2));b=milo();d=S.dad;pass
    openv(d);d.r['parts']['Left Arm'].hide_render=True;[setattr(o,'hide_render',True) for o in [*b.r['collection'].objects,*b.r['parts']['Head'].children_recursive]]
    def f(T,u): S.at(T);S.hang(turn=72+3*math.sin(T),nod=-4-2*u,tilt=3);S.face_light(T,1.);d.face(smile=K(T,(.35,-.1),(1.1,.75)),sad=.85,open_=blinky(T,.35)*.7 if T<1.9 else .62,gx=0);look_(S.P(4.9-1.0*u,.9-.5*u,1.15),S.P(-1.2,.0,1.0),45+8*u,roll=-3+3*u,fstop=2.2,focus=head(d))
    return f,dict(dad=d)
def c6f():
    """the photo goes from Dad's hand into Milo's"""
    S=Wreck(fire=.8,ins=(.36,.48,1.7));b=milo();d=S.dad;light(S.P(1.,0,1.),S.P(3,-8),.45,warm='#ffc890');openv(d);ph=photo();gl_=glow(area((0,0,0),(0,0,-1),190,'#ffe0b8',1.5))
    def f(T,u):
        S.at(T);r=K(T,(.0,0.),(.8,1.));S.hang(turn=72,la=(.62-.35*r,-.62-.45*r,.42-.20*r));S.face_light(T,.8);d.face(smile=.5,sad=.9,open_=.6);lie(S,b,T,ra=(8,12),la=(40+128*K(T,(.2,0.),(1.1,1.)),4),smile=-.3,sad=1,tear=.7);upd();m=d.r['parts']['Left Arm'].matrix_world@Vector((0,0,-1.2));cp=S.P(2.3-.3*u,-7.2+.7*u,2.2);h=b.r['parts']['Left Arm'].matrix_world@Vector((0,0,-1.1));g=K(T,(.9,0.),(1.25,1.));m2=m.lerp(h,.40+.15*g);show(ph,m2+(cp-m2).normalized()*.72+Vector((0,0,.42)),cp,-7+10*u,.92);gl_.location=cp+Vector((0,0,1.5));gl_.rotation_euler=(m2-gl_.location).to_track_quat('-Z','Y').to_euler();look_(cp,m2+Vector((0,0,.12)),33+6*u,roll=3-3*u,fstop=1.8,focus=m)
    f.ph=ph;return f,{}
def c6g():
    """from where Milo lies, Dad's face is the right way up: 'You were my finish line.'"""
    S=Wreck(fire=.85,ins=(.48,.74,2.3));b=milo();d=S.dad;lie(S,b,0)
    openv(d);d.r['parts']['Left Arm'].hide_render=True
    for o in b.r['collection'].objects: o.hide_render=True
    for o in b.r['parts']['Head'].children_recursive: o.hide_render=True
    def f(T,u): S.at(T);S.hang(turn=74,nod=-6,tilt=-2,la=(.6,-.7,.4));S.face_light(T,.9);d.face(smile=.85-.1*u,sad=.9,open_=K(T,(.5,.75),(.62,.1),(.78,.1),(.9,.62),(1.75,.62),(2.25,.28)),tear=.55+.3*u);upd();h=head(d,.45);look_(S.P(3.1-.55*u,.5-.3*u,.95),h+Vector((0,0,-.02)),38+7*u,roll=180-4+4*u,fstop=1.6,focus=h)
    return f,dict(dad=d)
def c6h():
    """his hand lets go, and goes still"""
    S=Wreck(fire=.9,ins=(.74,.86,1.4));b=milo();d=S.dad;light(S.P(1.,0,1.),S.P(3,-8),.45,warm='#ffc890');lie(S,b,0,la=(165,4));openv(d);ph=photo();gl_=glow(area((0,0,0),(0,0,-1),190,'#ffe0b8',1.5))
    def f(T,u):
        S.at(T);e=cl((T-.42)/.42);e=e*e;bo=.10*math.exp(-6*(T-.84))*abs(math.sin(13*(T-.84))) if T>.84 else 0;S.hang(turn=72,nod=-8*e,la=(.27+.16*e,-1.07+.70*e,.22+.68*e-bo));S.face_light(T,.75);d.face(smile=.45,sad=.7,open_=.1);lie(S,b,T,ra=(8,12),la=(165,4),smile=-.5,sad=1,tear=.8);upd();m=d.r['parts']['Left Arm'].matrix_world@Vector((0,0,-1.1));cp=S.P(2.1-.2*u,-7.0+.6*u,1.9);h=b.r['parts']['Left Arm'].matrix_world@Vector((0,0,-1.1));m2=h+(cp-h).normalized()*.72+Vector((0,0,.22));show(ph,m2+S.f*.35,cp,3-5*e,.92);gl_.location=cp+Vector((0,0,1.5));gl_.rotation_euler=(h-gl_.location).to_track_quat('-Z','Y').to_euler();look_(cp,m.lerp(h,.35)*.6+S.P(.9,-.3,.95)*.4,35+5*u,roll=-2+2*u,fstop=1.8,focus=m)
    return f,{}
def c7a():
    """Mom comes running out of the lights and throws her arms round him"""
    S=Wreck(fire=.6);b,m=milo(),team_mom();mark(*joints(m),*joints(b));light(S.P(8,0,2.8),S.P(1,2),1.0,warm='#ffc08a');rn=Drizzle(-12,12,-8,8,500)
    def f(T,u):
        S.at(T);r=cl(T/1.15);p=S.P(9.2+14*(1-r)**1.15,-.62+6.5*(1-r));g=ez(cl((T-1.0)/.3));y=yaw_to(-S.o);j=.18*math.exp(-7*(T-1.2))*math.sin(30*(T-1.2)) if T>1.2 else 0
        if r<1: m.walk(T,2.5,56,x=p.x,y=p.y,yaw=y,lean=14,la=(70+20*math.sin(T*16),-6),ra=(70-20*math.sin(T*16),-6),head=(6,0,0))
        else: m.pose(T,p.x,p.y,0,yaw=y,lean=14-5*g,la=(72,-34),ra=(72,-34),head=(2-6*g,-9*g,0))
        m.face(smile=-.7,sad=1,mouth=.6,tear=.8,tear2=.6);h=S.P(7.5-j,0);b.pose(T,h.x,h.y,0,yaw=y,lean=4-8*j*3,la=(46+40*g,10),ra=(40+46*g,10),head=(6+10*g,0,0));b.face(smile=-.8,sad=1,mouth=.25+.3*g,tear=.9,tear2=.8);q_=Vector((0,0,.10*math.sin(T*40)*math.exp(-6*(T-1.15)))) if T>1.15 else Vector();look_(S.P(.9+.5*u,1.9-.7*u,3.0)+q_,S.P(8,.15,3.05),25+3*u,roll=-4+4*u,fstop=3.2,focus=S.P(7.6,0,3));rn.at(T,S.P(8,0).x,S.P(8,0).y)
    return f,dict(milo=b)
def hug(S,T,b,m,sh=1.):
    y=yaw_to(-S.o);p=S.P(9.2,-.62);h=S.P(7.5,0);s=sh*.9*math.sin(T*17);m.pose(T,p.x,p.y,0,yaw=y+1.5*math.sin(T*1.4),lean=9+s,la=(72,-34),ra=(72,-34),head=(-4+1.6*s,-9,0));b.pose(T,h.x,h.y,0,yaw=y,lean=-1+.5*s,la=(86,8),ra=(86,8),head=(8+s,-5,0))
def c7b():
    """she bursts into tears, holding him as tight as she can"""
    S=Wreck(fire=.6);b,m=milo(),team_mom();light(S.P(8,0,3.6),S.P(1,1),.95,warm='#ffc08a')
    def f(T,u): S.at(T);hug(S,T,b,m,1.3);m.face(smile=-.95,sad=1,mouth=.35+.25*abs(math.sin(T*5)),tear=.7+.5*u,tear2=.5+.6*u,open_=.1 if T>.55 else .5);b.face(smile=-.8,sad=1,mouth=.3,tear=1.,tear2=.9);upd();h=head(m,.35).lerp(head(b,.5),.45);look_(S.P(1.0+.5*u,-1.0+.6*u,3.9),h,35+6*u,roll=3-3*u,fstop=2.,focus=head(m))
    return f,{}
def carry(S,T,a,b_,b,m,step=1.,reach=1.,rate=1.5,**hd):
    """she carries him away from the wreck; he looks back over her shoulder"""
    y=yaw_to(S.o);p=S.P(a,b_);bob=.10*abs(math.cos(T*rate*6.28))*step;sw=1.2*math.sin(T*rate*6.28)*step;m.walk(T,rate,30*step,x=p.x,y=p.y,yaw=y+sw,lean=2,la=(88,-38),ra=(88,-38),head=(-6,10,0));k=S.P(a+1.25,b_);R=math.radians(y);side=Vector((math.cos(R),math.sin(R),0));h=k-side*1.34
    b.pose(T,h.x,h.y,2.3+bob,yaw=y+180+sw,lean=4,la=hd.get('la',(40,4)),ra=hd.get('ra',(40,4)),head=hd.get('head',(4,0,0)),ll=34,rl=34)
def c7c():
    """walking away from us: GO DAD! on her back, and Milo reaching out over her shoulder"""
    S=Wreck(fire=.9);sg=glow(area(tuple(S.P(3,0,6)),tuple(S.P(13,0,4)),0,'#ff8a35',7));b,m=milo(),team_mom();mark(*joints(m),*joints(b));L_=light(S.P(12,0,4.5),S.P(0,0),1.05,warm='#ffb878');rn=Drizzle(-12,12,-8,8,500)
    def f(T,u):
        S.at(T);h_=T-.75;sg.data.energy=(3300*(1-math.exp(-7*h_))*(1+.18*math.sin(T*27)+.12*math.sin(T*43)))*(1+1.2*math.exp(-5*h_)) if h_>0 else 0;sh=(.22*math.exp(-5*h_) if h_>0 else 0);a=11.6+2.0*T;r=K(T,(.1,0.),(.7,1.));carry(S,T,a,0,b,m,la=(40+68*r,6+4*math.sin(T*3)),ra=(30+40*r,20),head=(4,-4,4));b.face(smile=-.9,sad=1,mouth=.25+.35*abs(math.sin(T*6)) if .4<T<2.3 else .2,tear=1.,tear2=.9);upd();h=head(b,.0);look_(S.P(a-9.3+.9*u,.9-.5*u,4.7)+Vector((sh*math.sin(T*49),0,sh*math.sin(T*57))),h.lerp(head(m,-.4),.40)+Vector((0,0,-.25)),33+4*u,roll=-2+2*u,fstop=2.4,focus=head(b));q=S.P(a+7,0);rn.at(T,q.x,q.y)
    return f,dict(milo=b)
def c8a():
    """the whole car is on fire. The crew spray and spray and it does nothing. They have to step back. Mom carries him away, his hand still reaching for the car"""
    from infield import infield;infield(-360,-80);S=Wreck(fire=1.1,ins=(1.,1.,1.),big=(-1.,.9));b,m=milo(),team_mom();mark(*joints(m),*joints(b));rn=Drizzle(-20,20,-12,12,900);W_=[crew(i) for i in (0,2,0,2)];JT=[jet(),jet()];fl=glow(area(tuple(S.P(30,4,9)),tuple(S.P(18,0,4)),5200,'#d5e0ff',5));fl.visible_glossy=False
    for M in {x.material for y in b.r['parts'].values() for x in [*y.material_slots] if x.material and x.material.name.startswith('noob_body')}:      # no white shine on his back: his shirt stays red
        for n in M.node_tree.nodes:
            if n.type=='BSDF_PRINCIPLED':
                for k in ('Specular IOR Level','Coat Weight','Sheen Weight'):
                    for l in list(n.inputs[k].links): M.node_tree.links.remove(l)
                    n.inputs[k].default_value=0
    for c in W_: e=extinguisher();c.hold(e,'Right Arm',(-.1,.2,-1.05),(-62,0,0));mark(*joints(c))
    def f(T,u):
        S.at(T);a=15.4+1.7*T;carry(S,T,a,.2,b,m,rate=1.25,la=(108,6+4*math.sin(T*3)),ra=(64,20),head=(4,-4,4));b.face(smile=-.9,sad=1,mouth=.4,tear=1.);m.face(smile=-.9,sad=1,mouth=.2,tear=1.,tear2=.8,open_=.35);bk=ez(cl((T-.95)/1.0))
        for i,(c,(ca,cb)) in enumerate(zip(W_,((8.5,-10.5),(9.5,-6.2),(8.,10.5),(10.,7.)))):
            p=S.P(ca+3.4*bk*(1+.15*i),cb);y=yaw_to((S.X.g.location-p));st=math.sin(T*8+i)*22*math.sin(PI*bk);q_=(1,1,1,1)[i]*bk
            if i==1: c.pose(T,p.x,p.y,0,yaw=y,lean=8-10*q_,la=(66+92*q_,-20+2*q_),ra=(62-46*q_,-18+22*q_),ll=st,rl=-st,head=(-4*q_,0,0))               # he gives up: lowers it, hand on his helmet
            elif i==3: c.pose(T,p.x,p.y,0,yaw=y,lean=4-10*q_,la=(40+70*q_,-26),ra=(30+10*q_,8),ll=st,rl=-st,head=(2,0,0))                               # shields his face from the heat
            else: c.pose(T,p.x,p.y,0,yaw=y+6*math.sin(T*4+i),lean=10-12*q_+1.5*math.sin(T*11+i),la=(70,-22),ra=(66,-20),ll=st,rl=-st)
            c.face(smile=-.6,sad=1)
        upd()
        for J,i,t_ in zip(JT,(0,2),((-1,-6,2.5),(-1,6,2.2))): J(T,nozzle(W_[i])+Vector((0,0,.4)),S.P(*t_)+Vector((.6*math.sin(T*5+i),0,.5*math.sin(T*4))),1.-.75*ez(cl((T-1.5)/.6)),1.)
        sh=.05+.10*math.exp(-3*T);look_(S.P(38-3*u,-2.5+2.0*u,4.0)+Vector((sh*math.sin(T*23),0,sh*math.sin(T*29))),S.P(8,.4,5.0),31+2.5*u,roll=-3+3*u,fstop=8,focus=S.P(14,0,4));rn.at(T,S.P(16,0).x,S.P(16,0).y)
    return f,{}
def c8b():
    """over her shoulder he pulls the microphone close, one last time"""
    S=Wreck(fire=.5);b,m=milo(),team_mom();light(S.P(22,0,4.8),S.P(10,0),.95,warm='#ffc08a');sg=glow(area(tuple(S.P(13,4,6.5)),tuple(S.P(22,0,4.6)),0,'#ff8a35',3));rn=Drizzle(-7,7,-4,4,180)
    def f(T,u):
        sg.data.energy=1100*(1+.2*math.sin(T*23)+.14*math.sin(T*37+1)+.1*math.sin(T*9));S.at(T);r=K(T,(.15,0.),(.85,1.));carry(S,T,22,0,b,m,step=0,ra=(34+112*r,4-16*r),la=(34,4),head=(6-3*r,-3,4));o=blinky(T,.35,2.9);b.face(smile=-.5,sad=1,mouth=.0 if T<.95 else .22*abs(math.sin(T*6.5)) if T<2.2 else 0,tear=1.,tear2=.8,open_=o);b.led.default_value=14;upd();h=head(b,.38);look_(S.P(14.2+1.2*u,1.0-.3*u,4.95),h.lerp(head(m,0),.10)+Vector((0,0,-.22)),45+10*u,roll=2-2*u,fstop=1.7,focus=head(b,.5));q=S.P(25,0);rn.at(T,q.x,q.y)
    return f,dict(milo=b)
def c8c():
    """only static. The little green light flickers, and goes out"""
    S=Wreck(fire=.5);b,m=milo(),team_mom();light(S.P(22,0,4.8),S.P(10,0),.75,warm='#ffc08a')
    def f(T,u):
        S.at(T);carry(S,T,22,0,b,m,step=0,la=(34,4),ra=(36,4),head=(3,-3,4-10*u));b.face(smile=-.45,sad=1,tear=1.,tear2=.9,gx=-.5*cl(T-.4),open_=blinky(T,.5,1.75));b.led.default_value=(14 if T<.75 else 14*(.15 if int(T*12)%2 else 1) if T<1.45 else 0.);upd();M=b.r['parts']['Head'].matrix_world;look_(M@Vector((-4.3+.5*u,3.9-.4*u,1.25)),M@Vector((-.42,.35,.12)),47+6*u,roll=-2+2*u,fstop=1.5,focus=M@Vector((-.75,.1,.02)))
    return f,dict(milo=b)
def wrapc(fn):
    def g(): f=fn();return f,{}
    return g
import shots2 as Z
cA,cE,cB,cC,cD=map(wrapc,(Z.sA,Z.sE,Z.sB,Z.sC,Z.sD));c3c=Z.s3c
M_,Dd=lambda w,a,b:('milo',w,a,b),lambda w,a,b:('dad',w,a,b)
#  shot, pictures (24 = one second), bubble, how we cut into it, drawn pictures a second
CUT=[('1a',44,None,'shake',24),('1b',54,M_('Dad, do you copy?',.25,2.1),'whip',12),('2a',48,Dd('Always copy, buddy.',.2,1.9),'',12),('2b',24,None,'',12),('2c',44,M_("Last lap! You're winning!",.1,1.75),'',12),('2d',50,Dd('Save me a hug at the finish line.',.15,2.0),'',12),('2e',24,None,'whip',24),
('3a',30,None,'',24),('3b',20,None,'',24),('3c',36,None,'',24),
('A',28,None,'',24),('E',46,None,'',24),('B',50,None,'',24),('C',36,None,'',24),('D',72,None,'',24),
('5a',48,None,'dark',12),('5b',108,None,'dark',12),
('6a',34,None,'light',24),('6b',32,None,'',24),('6c',38,None,'',12),('6d',50,M_('Dad... do you copy?',.35,2.0),'',8),('6e',52,Dd('Always copy, buddy.',.5,2.1),'',8),('6f',40,None,'',12),('6g',56,Dd('You were my finish line.',.25,2.2),'',8),('6h',34,None,'',12),
('7a',44,None,'',24),('7b',40,None,'',12),('7c',66,M_("He didn't get his hug!",.35,2.5),'',12),
('8a',58,None,'',12),('8b',72,M_('Dad, do you copy?',.9,2.9),'',8),('8c',62,None,'',8)]
ORDER=[c[0] for c in CUT];NF={c[0]:c[1] for c in CUT};BUB={c[0]:c[2] for c in CUT};INTO={c[0]:c[3] for c in CUT};RATE={c[0]:c[4] for c in CUT};START={};_n=0
for c in CUT: START[c[0]]=_n;_n+=c[1]
TOTAL=_n
def shots(s): return sorted(set(range(0,NF[s],24//RATE[s]))|{NF[s]-1})
SHOT={k[1:]:v for k,v in list(globals().items()) if k[0]=='c' and (k[1:2].isdigit() or k[1:] in 'AEBCD') and callable(v) and len(k)<4}
if __name__=='__main__': assert TOTAL==1440 and set(SHOT)==set(ORDER),(TOTAL,set(SHOT)^set(ORDER));print('ok',len(CUT),'shots, pictures to draw',sum(len(shots(s)) for s in ORDER))
