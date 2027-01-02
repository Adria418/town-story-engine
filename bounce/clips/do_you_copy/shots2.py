"""The crash as ONE movement. A single clock runs through every shot (see clock()): each cut picks up at the very moment the last one ended, at the same speed.
3c the hit and the slide, A inside, E outside, B slow motion, C inside, D the blast."""
from cast import *
from infield import rich
upd=upd_
def common(X): mark(X.g,CO,*X.w,*X.dad.r['joints'].values(),*X.sh,*X.wires)
def glw(l): l.visible_glossy=False;return l
X0=150.;HT=dict(np.load(HD+'/hit.npz'));TE,TH=float(HT['te']),float(HT['th']);LEN={'3c':36,'A':28,'E':46,'B':50,'C':36,'D':72};BOOM2=5.775;DIP=(2.85,.35,1.737,.76)
def clock(s,T):
    """film time -> crash time. Real speed everywhere, easing down into slow motion for shot B and back up again, never jumping"""
    o='3c A E B C D'.split();tau=sum(LEN[k] for k in o[1:o.index(s)])/24+T if s!='3c' else T-1.5
    a,r,fl,k=DIP
    def area_(x):                                                                 # how much time the slow motion has eaten so far
        u=max(0,min(r,x-a));A=u*u/(2*r)+max(0,min(fl,x-a-r));v=max(0,min(r,x-a-r-fl));return A+v-v*v/(2*r)
    return 1.5-TE+tau-k*area_(tau)
def car(k,t): f=min(max(t*240,0),len(HT[k])-1.001);i=int(f);return HT[k][i]*(1-f+i)+HT[k][i+1]*(f-i)
def soft(fn,t,w=.16): K=[(-1,.06),(-.66,.14),(-.33,.2),(0,.2),(.33,.2),(.66,.14),(1,.06)];return Vector([sum(k*float(fn(t+a*w)[i]) for a,k in K) for i in range(3)])
def L_(t): return lerp(D['L'],t)
def rumble(t,k=1.,boom=None):
    """handheld camera: always alive, a hard jolt with every slam (harder slam, harder jolt), a huge one from the blast that rings out"""
    a=.05
    for h,f in D['all'].tolist():
        if 0<=t-h: a+=min(.5,.026*f)*math.exp(-6.5*(t-h))*min(1,(t-h)*60)
    if boom and t>boom: a+=1.45*math.exp(-3.*(t-boom))*min(1,(t-boom)*50)
    a*=k;return Vector((a*math.sin(51*t+1),a*math.sin(43*t+2),a*math.sin(59*t))),a*math.sin(39*t)*2.6
def belly(X):
    """what you see when it is upside down: frame rails, engine, gearbox, axles, two long exhaust pipes, and road dirt"""
    st,ru,pi_,re_=mat('#55607a',.35),mat('#7a5a48',.7),mat('#aab4c8',.25),mat('#b3302a',.45);Z=.085;B=[((-2.9,0,Z),(.9,1.3,.14),st),((-1.3,0,Z),(1.5,.55,.16),st),((.5,0,Z),(2.6,.20,.13),pi_),((2.45,0,Z),(.55,.6,.2),st)]+[((0,s_*.92,Z),(6.6,.13,.13),re_) for s_ in (-1,1)]+[((x,0,Z),(.15,2.9,.13),st) for x in (-2.75,2.45)]+[((.2,s_*.52,Z),(4.4,.15,.13),pi_) for s_ in (-1,1)]+[((2.9,s_*.52,Z),(.8,.3,.16),ru) for s_ in (-1,1)]+[((x,0,Z+.02),(.10,1.8,.10),re_) for x in (-1.9,-.5,.9,1.8)]
    for l,d,m in B: o=box(*l,*d,m,.02);o.parent=X.g
class Scrape:
    """sparks born exactly where metal is touching the road, thrown along with the car, falling, bouncing once. Plus a light that flares with them"""
    def __init__(s,t0,t1,n=900,seed=5,extra=(),size=1.):
        s.size=size
        E=[tuple(e) for e in D['scrape'].tolist() if t0-.9<e[0]<t1+.05]+list(extra);R=random.Random(seed);W_=[max(.01,e[7])**.7 for e in E] if E else [1];s.e=R.choices(E,W_,k=n) if E else [];s.b=Bits(max(1,len(s.e)),s.fn,'spark',5);s.l=glw(point((0,0,-20),0,'#ffa04a',1.2));s.K=D['scrape'];s.ex=extra
    def fn(s,i,t,R):
        t0,x,y,z,vx,vy,vz,st=s.e[i];a=t-t0-R.uniform(0,.03);li=R.uniform(.22,.95)
        if a<0 or a>li: return 0,0,-90,0
        k=(1-math.exp(-2.2*a))/2.2;sp=R.uniform(6,24);th=R.uniform(0,6.28);zz=z+R.uniform(3,17)*a-17*a*a;return x+(vx*.55+math.cos(th)*sp)*k,y+(vy*.55+math.sin(th)*sp*.7)*k,abs(zz)*(.45 if zz<0 else 1)+.04,s.size*.055*R.uniform(.5,1.5)*(1-a/li)**.4
    def at(s,t):
        s.b.at(t);q_=[(e,math.exp(-((t-e[0])/.035)**2)*e[7]) for e in s.K.tolist()+list(s.ex) if abs(t-e[0])<.1];w=min(14,sum(v for _,v in q_))
        s.l.data.energy=min(30000,2600*w)*(1 if s.size==1 else .035)
        if w>0: s.l.location=(sum(e[1]*v for e,v in q_)/w,sum(e[2]*v for e,v in q_)/w+1.5,1.4)
class Dust:
    """a cloud of spray, smoke and grit for every slam. It is thrown along with the car, slows in the air, swells and thins out"""
    def __init__(s,ev,dens=.16,size=(12,9,5.5),c='#dfe5f2'): s.ev=ev;s.d=dens;s.z=size;s.m=[Smoke(c=c,seed=i+2,scale=.5,rag=1.5) for i in range(len(ev))]
    def at(s,t):
        for (h,x,y,vx),m in zip(s.ev,s.m):
            a=t-h
            if a<=0: m.at((0,0,-50),(.01,)*3);continue
            g=1-math.exp(-4*a);m.at((x+vx*.42*(1-math.exp(-1.7*a))/1.7,y,1.1+1.5*g+.8*a),tuple(k*(.25+g+.25*a) for k in s.z),s.d*math.exp(-1.5*a)*min(1,a*18),0,(-t*1.5,0,-t*.5))
def slams(t0,t1,least=5): return [(h,*[float(v) for v in L_(h)[:2]],float(D['V'][min(len(D['V'])-1,int(h*240)+6)][0])) for h,f in D['all'].tolist() if t0-1.1<h<t1 and f>least]
class Traffic:
    """the other drivers: each one drives on its own. They see it, stamp on the brakes, the nose dips, the body leans, and they swerve round the wreck"""
    def __init__(s,*A):
        s.R=[]
        for k,x0,y0,y1,ts in A: g,w,_=racer(k,beams=True);g.scale=(C,)*3;g.rotation_mode='XYZ';mark(g,*w);s.R.append((g,w,x0,y0,y1,ts))
    def path(s,i,t): _,_,x0,y0,y1,ts=s.R[i];a=max(0,t-ts);b=min(a,3.6);u=ez(cl((t-ts)/1.5));return x0-92*t+.5*23*b*b+(a-b)*23*3.6,y0+(y1-y0)*u+1.2*math.sin(t*2.1+i)*cl(a)
    def at(s,t):
        for i,(g,w,*_,ts) in enumerate(s.R):
            e=.04;x,y=s.path(i,t);xa,ya=s.path(i,t-e);xb,yb=s.path(i,t+e);vx,vy=(xb-xa)/2/e,(yb-ya)/2/e;ay=(yb-2*y+ya)/e/e;br=cl((t-ts)*4);yaw=math.atan2(-vy,-vx)*1.7
            g.location=(x,y,.03+.02*math.sin(t*31+i));g.rotation_euler=(q(max(-7,min(7,ay*.05))+.3*math.sin(t*19+i)),q(-1.9*br+.35*br*math.sin(t*27+i)),yaw)
            for w_ in w: w_.rotation_euler=(w_.rotation_euler[0],x/(C*WR),0)
class Orange:
    """the car he hit, smashed from the moment of the hit, spinning to a stop behind him with its engine smoking"""
    def __init__(s,smoke=True):
        s.g,s.w,_=racer('orange',beams=True);s.g.scale=(C,)*3;s.g.rotation_mode='XYZ';mark(s.g,*s.w);s.K=hurt(s.g);s.sm=Smoke(c='#8f93a2',seed=17,scale=.4,rag=1.6) if smoke else None
    def at(s,t):
        T=t+TE;x,y,a,vx,vy,sp=[float(v) for v in car('B',T)];b=cl((T-TH)*30);sh=sum(k*math.exp(-5*(T-h))*math.sin(19*(T-h)) for h,k in ((TH,4.5),(TH+.20,-5.)) if T>h)
        s.g.location=(X0+x,y,.03+.10*abs(sh)*.2);s.g.rotation_euler=(q(sh+max(-5,min(5,sp*1.1))),q(.5*sh),a)
        for w_ in s.w: w_.rotation_euler=(w_.rotation_euler[0],-9*T+1.2*T*T if T<3.7 else -16.8,0)
        for k_,t0 in zip(s.K,(TH,TH+.20)):
            for k in k_: k.value=ez(cl((T-t0)/.055))
        if s.sm:
            g=cl((T-TH-.1)*1.2);c,d=math.cos(a),math.sin(a);s.sm.at((X0+x-c*6-vx*.10,y-d*6,3.4+1.6*g),(9*g+.01,8*g+.01,7*g+.01),.55*g,0,(0,0,-t*2))
class Skids:
    """black rubber laid down behind every sliding tyre, as it happens"""
    def __init__(s,key,T0,T1,step=.022):
        m=mat('#0a0b10',.35);s.o=[]
        for wx in (-2.75,2.45):
            for wy in (-1.8,1.8):
                P=[]
                for i in range(int((T1-T0)/step)+1): T=T0+i*step;x,y,a=[float(v) for v in car(key,T)[:3]];c,d=math.cos(a),math.sin(a);P.append((T,X0+x+(c*wx-d*wy)*C,y+(d*wx+c*wy)*C))
                for (t0,x0,y0),(t1,x1,y1) in zip(P,P[1:]): l=math.hypot(x1-x0,y1-y0);o=box((x0+x1)/2,(y0+y1)/2,.085,l+.12,.62,.012,m,0,rz=math.atan2(y1-y0,x1-x0)) if 0 else put(s.strip(m),(x0+x1)/2,(y0+y1)/2,.085,math.atan2(y1-y0,x1-x0));o.scale=(l+.12,.62,1);o.hide_render=True;s.o.append((t1,o))
    ME=None
    def strip(s,m):
        if Skids.ME is None: me=bpy.data.meshes.new('skid');me.from_pydata([(-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0)],[],[(0,1,2,3)]);me.materials.append(m);Skids.ME=me
        return Skids.ME
    def at(s,T):
        for t1,o in s.o: o.hide_render=T<t1
def s3c():
    """THE HIT. Both cars whole in the picture: Dad brakes, his nose slams into the spinning car, metal folds, sparks burst, their tails slap together, and he slides away sideways on smoking tyres until they dig in"""
    use2();go=circuit(x0=-90,x1=250,finish=-400,sad=True,dim=.9);rich(-60,250,205,196);X=Flip(1.2,beams=True);common(X);mark(X.flap);belly(X);O=Orange();SK=[Skids('A',TH+.02,TE+.02),Skids('B',.0,2.)];rn=Drizzle(-28,28,-12,12,1100);tr=Traffic(('green',X0+44,7.5,12,-.75),('purple',X0+62,-3,10,-.6))
    c=HT['c'];R=random.Random(3);ex=[]
    for t0,x,y,f,_ in [c[i].tolist() for i in range(0,len(c),max(1,len(c)//420))]: a=R.uniform(0,6.28);v=R.uniform(8,52);ex.append((t0-TE,X0+x+R.uniform(-.8,.8),y+R.uniform(-.8,.8),R.uniform(1.,2.6),-62+math.cos(a)*v,math.sin(a)*v,0,4.+f/500))
    sp=Scrape(-1.5,.35,2000,7,ex);hx,hy=[float(v) for v in c[0][1:3]];db=Bits2([(TH-TE,X0+hx,hy,1.6,-66,70,30,15,1.),(TH-TE+.20,X0+hx-14,hy-2,1.6,-60,22,16,10,.8)],9);kl=glw(area((0,0,0),(0,0,-1),42000,'#e6ecff',9))
    PF=[Smoke(c='#e9edf8',seed=i+4,scale=.45,rag=1.5) for i in range(4)];pf=[]
    for i in range(4): t0=TH+.03+i*.17;a=car('A',t0+.10);pf.append((t0,X0+float(a[0])+3,float(a[1])))
    def fount(i,t,R):
        a=t-(TH-TE)-R.uniform(0,.05)-(.20 if i%4==0 else 0);li=R.uniform(.25,.85)
        if a<0 or a>li: return 0,0,-90,0
        th=R.uniform(0,6.28);v=R.uniform(6,40);d=(1-math.exp(-1.6*a))/1.6;z=2.+R.uniform(4,30)*a-19*a*a;return X0+hx+(-78+math.cos(th)*v)*d+(-14 if i%4==0 else 0),hy+math.sin(th)*v*.8*d,abs(z)*(.4 if z<0 else 1)+.05,.10*R.uniform(.5,1.5)*(1-a/li)**.5
    FT=Bits(650,fount,'spark',15);HF=Smoke(c='#5a4a44',seed=33,scale=.6,rag=1.8);HL_=glw(point((0,0,-20),0,'#ffb054',1.))
    OS=[Smoke(c='#dfe3ee',seed=i+14,scale=.45,rag=1.5) for i in range(2)];P_=(np.asarray(D['P'])-[0,0,ZC_])*C
    def f(T,u):
        t=T-TE;X.at(t);go(0)
        x,y,a=[float(v) for v in car('A',T)[:3]]
        if t<0:                                                                   # sliding on his wheels: braking dips the nose, the slide leans the body, the hits rock it
            k=ez(cl((T-TH-.05)/(TE-TH-.05)));jr=sum(v*math.exp(-6.5*(T-h))*math.sin(21*(T-h)) for h,v in ((TH,3.2),(TH+.20,-3.4)) if T>h)*(1-k);br=ez(cl((T-.1)/.2))*(1-k);Q_=Euler((0,0,a)).to_quaternion()@Euler((q(-6*k*(1 if math.sin(a)<0 else -1) if 0 else 0),q(-1.5*br+.8*jr),0)).to_quaternion()
            s_=-1 if math.sin(a)>0 else 1;Q_=Q_@Quaternion((1,0,0),q(s_*6*k+jr));M=np.array(Q_.to_matrix());z=-float((P_@M.T)[:,2].min())+.02;X.g.rotation_quaternion=Q_;X.g.location=Vector((X0+x,y,z))-Q_@Vector((0,0,ZC_*C))
        O.at(t);[s.at(T) for s in SK];tr.at(t);sp.at(t);db.at(t);FT.at(t);h=T-TH;g=1-math.exp(-9*max(0,h));p_=(X0+hx-60*max(0,h)*math.exp(-h),hy,2.4+2*g);HF.at(p_,(7*g+.01,7*g+.01,5.5*g+.01),1.2*math.exp(-4*h)*(h>0),26*math.exp(-11*h)*(h>0),(0,0,-T*6));HL_.location=(p_[0]-3,p_[1],5);HL_.data.energy=30000*math.exp(-9*h)*(h>0)+(9000*math.exp(-14*(h-.2)) if h>.2 else 0)
        for m,(t0,px,py) in zip(PF,pf): b=max(0,T-t0);g=1-math.exp(-5*b);m.at((px-30*(1-math.exp(-1.6*b))/1.6*.5,py,1.4+1.8*g),((9*g+3*b)+.01,(8*g+2*b)+.01,(5*g+2*b)+.01),.42*min(1,b*9)*math.exp(-.8*b),0,(-T*3,0,-T))
        b_=car('B',T)
        for i,m in enumerate(OS): e=car('B',max(0,T-.12-.22*i));g=cl(T*3+.4)*(1+.4*i);m.at((X0+float(e[0])+3,float(e[1]),1.9+.7*i),(10*g,8.5*g,4.6*g),.30-.10*i,0,(-T*4,i,-T))
        A_=soft(lambda v:(*car('A',v)[:2],0),T,.10);B_=soft(lambda v:(*car('B',v)[:2],0),T,.10);w=.42*(1-ez(cl((T-TH-.12)/.75)));m=A_.lerp(B_,w);zz=max(0,t);lz=soft(L_,t,.06).z if t>-.1 else 2.2
        h=T-TH;ja=(.95*math.exp(-7*h)*min(1,h*70) if h>0 else 0)+(.6*math.exp(-7*(h-.2)) if h>.2 else 0)+(.55*math.exp(-6*t) if t>0 else 0)+.05;s=Vector((ja*math.sin(51*T+1),ja*math.sin(43*T+2),ja*math.sin(59*T)));gp=42*(.5*(1-T/.60)+.5*math.sqrt((1-T/.60)**2+.03));e_=ez(cl((T-.55)/.95));c_=Vector((X0+A_.x-27-gp+1.5*e_,-3.5+13.5*e_,8.6-4.6*e_));tg=Vector((X0+A_.x-(1-e_)*(3+gp*.35),A_.y+(B_.y-A_.y)*.5*(1-ez(cl((T-TH-.1)/.8))),1.9+max(0,lz-2.4)*.55))
        look_(c_+s*.8,tg+s*.6,22+2.5*ez(u),roll=-4+6*u+ja*3*math.sin(39*T),fstop=10,focus=(X0+x,y,2));kl.location=c_+Vector((4,3,12));kl.rotation_euler=(tg-kl.location).to_track_quat('-Z','Y').to_euler();rn.at(T,X0+m.x-4,8)
    return f,{}
class Bits2:
    """wreckage: painted panels, black trim, bolts. Each burst: (time, x, y, z, car speed, how many, speed, up, size). They fly, spin, bounce, skid to rest"""
    def __init__(s,B,seed=3,hot=0.):
        R=random.Random(seed);P=[proto([(0,0,0,.9,.07,.5,c,hot),(.55,.10,.16,.5,.07,.3,c,hot),(-.42,-.08,-.22,.4,.07,.34,'#39435c'),(.1,.09,-.3,.3,.07,.25,c,hot)],'bit') for c in ('#1f49c8','#e8ecf2','#f08a1c','#c62f2a')]+[proto([(0,0,0,1.8,.16,.2,'#14171f'),(.7,0,.3,.16,.16,.6,'#14171f')],'trim'),proto([(0,0,0,.5,.5,.3,'#5b6472'),(.2,0,.3,.14,.14,.7,'#8d97ab')],'bolt')];s.o=[]
        for t0,x,y,z,vx,n,v,up,sz in B:
            for i in range(n): th=R.uniform(0,6.28);sp=v*R.uniform(.2,1.)*(1,.6)[i%2];w=put(R.choice(P),0,0,-50,0,sz*R.uniform(.25,1.)**1.3);w.rotation_mode='QUATERNION';mark(w);s.o.append((w,t0+R.uniform(0,.03),Vector((x+R.uniform(-1.5,1.5),y+R.uniform(-1.2,1.2),z+R.uniform(-.6,1.2))),Vector((vx*R.uniform(.5,.95)+math.cos(th)*sp,math.sin(th)*sp*.7,up*R.uniform(.25,1.))),Vector([R.uniform(-1,1) for _ in range(3)]).normalized(),R.uniform(5,19),.25*w.scale[0],R.uniform(0,6)))
    def at(s,t):
        for w,t0,p,v,ax,sp,r,ph in s.o:
            a=t-t0
            if a<0: w.hide_render=True;continue
            w.hide_render=False;dr=(1-math.exp(-.9*a))/.9;z,vz,tt=p.z,v.z,a
            for _ in range(6):
                T_=(vz+math.sqrt(vz*vz+2*38*max(0,z-r)))/38
                if tt<T_: z=z+vz*tt-19*tt*tt;break
                vz=.40*(38*T_-vz);z=r;tt-=T_
            else: z=r
            w.location=(p.x+v.x*dr,max(-23,min(20,p.y+v.y*dr)),max(z,r));w.rotation_quaternion=Quaternion(ax,ph+sp*(1-math.exp(-1.2*a))/1.2)
def bursts(t0,t1,k=1.): return [(h,*[float(v) for v in L_(h)[:2]],1.4,float(D['V'][int(h*240)+4][0]),int(k*(6+1.6*f)),17,5+.75*f,1.15) for h,f in D['all'].tolist() if t0-1.6<h<t1 and h<5 and f>4]
def mk(s,x0,x1,light=1.,beams=False):
    use2();go=circuit(x0=x0,x1=x1,sad=True,dim=.85);rich(max(x0,x1-430),x1,*{'E':(66,56)}.get(s,(None,None)));X=Flip(light,beams=beams);common(X);mark(X.flap);belly(X);return go,X
def sA():
    """bolted to the dashboard, looking back at Dad: the world goes round him, lamps sweep over his face, his arms are thrown about"""
    go,X=mk('A',-120,150);fl=glw(area((0,0,0),(0,0,-1),0,'#dfe8ff',1.2));mark(fl)
    def f(T,u):
        t=clock('A',T);X.at(t);go(0);X.p['net'].hide_render=True;X.cam(t,(-.56+.03*u,-.06-.12*u,1.93),(.74,-.62,1.64),18+1.6*u,roll=3-7*u,fstop=5);a=t*7.5;M=X.g.matrix_world;upd();fl.location=X.g.matrix_world@Vector((-.2+.9*math.sin(a),1.1*math.cos(a),2.15));fl.rotation_euler=(X.g.matrix_world@Vector((.75,-.66,1.7))-fl.location).to_track_quat('-Z','Y').to_euler();fl.data.energy=240*max(0,math.sin(a*1.0))**3
    return f
def sE():
    """outside at real speed: the full tumble, heavy and fast. Sparks from every scrape, panels flying, the others braking and swerving round"""
    go,X=mk('E',-330,110);t0,t1=clock('E',0),clock('E',LEN['E']/24);sp=Scrape(t0,t1,1100);ds=Dust(slams(t0,t1),.17);db=Bits2(bursts(t0,t1));rn=Drizzle(-26,18,-12,12,1300);tr=Traffic(('green',30.3+38,7.5,13,.15),('purple',30.3+58,-3,-14,.35),('black',30.3+80,9,3,.5));O=Orange();kl=glw(area((0,0,0),(0,0,-1),34000,'#dfe8ff',8))
    def f(T,u):
        t=clock('E',T);X.at(t);go(0);sp.at(t);ds.at(t);db.at(t);tr.at(t);O.at(t);p=soft(L_,t,.16);p2=soft(L_,t,.34);s,ro=rumble(t,1.1);kl.location=(p2.x-26,11,18);kl.rotation_euler=(p-kl.location).to_track_quat('-Z','Y').to_euler()
        look_(Vector((p2.x-33+5*u,11-3*u,3.0+.6*u))+s,Vector((p.x+1,p.y*.85,p.z*.74+.9))+s*.6,24.5+2.5*u,roll=-5+9*u+ro,fstop=7,focus=p);rn.at(t,p2.x-14,0)
    return f
def sB():
    """slow motion, low beside another car's wheel as it brakes past: everything hangs in the air"""
    go,X=mk('B',-400,-10);t0,t1=clock('B',0),clock('B',LEN['B']/24);g,w,_=racer('green');g.scale=(C,)*3;mark(g,*w);rn=Drizzle(-26,8,-12,12,1500);sp=Scrape(t0,t1,1300);ds=Dust(slams(t0,t1),.07);db=Bits2(bursts(t0,t1,1.2),4);fl=glw(area((0,0,0),(0,0,-1),34000,'#dfe8ff',8))
    def f(T,u):
        t=clock('B',T);X.at(t);go(0);sp.at(t);ds.at(t);db.at(t);p=soft(L_,t,.10);p2=soft(L_,t,.30);e=ez(u);cx=p2.x+48-7*e;yaw=q(2+5*e);g.location=(cx,4.3,.03);g.rotation_euler=(q(-1.5*e),q(-1.6),-yaw)
        for w_ in w: w_.rotation_euler=(0,-26*t,0)
        M=Matrix.Translation(g.location)@Matrix.Rotation(-yaw,4,'Z');c=M@Vector((.15*C,-2.42*C,.62*C));s,ro=rumble(t,.32);look_(c+s,Vector((p.x,p.y+.5,p.z*.55+1.5))+s,38+6*e,roll=4-5*e+ro,fstop=7,focus=p);rn.at(t,c.x,c.y);fl.location=(p2.x+22,10,15);fl.rotation_euler=(p-fl.location).to_track_quat('-Z','Y').to_euler()
    return f
def sC():
    """inside: the last half roll, the roof caves in, the windscreen bursts, and he hangs as the car grinds along upside down with sparks racing past the windows"""
    go,X=mk('C',-400,-90);sp=Scrape(3.7,5.5,420,size=.2);hl=glw(point((0,0,0),0,'#ffa14a',.35));mark(hl)
    def f(T,u):
        t=clock('C',T);X.at(t);go(0);X.p['net'].hide_render=True;sp.at(t);X.cam(t,(-.52,-.30,1.90-.22*ez(cl((t-TM['h4']+.1)/.3))),(.74,-.62,1.60-.14*ez(cl((t-TM['h4'])/.2))),18.5+2.5*u,roll=-4+5*u,fstop=4.5);[setattr(w_,'hide_render',True) for w_ in X.wires];upd();hl.location=X.g.matrix_world@Vector((.4,-1.35,2.2));g=cl((t-TM['h4'])*9);hl.data.energy=g*24*(.6+.25*math.sin(t*61)+.2*math.sin(t*97+1))*math.exp(-.5*max(0,t-TM['h4']))
    return f
def sD():
    """the blast, in layers: white core, three fireballs one after another, a ring of dust racing out along the road, burning pieces with tails of fire, sparks, slow glowing embers, and smoke that keeps climbing.
    The wreck is thrown up by it, comes down heavy, rocks and settles. All the light comes from the fire itself"""
    go,X=mk('D',-400,-90);B=BOOM2;rn=Drizzle(-24,24,-12,16,800);sl=glw(area((0,0,0),(0,0,-1),52000,'#d5defa',12));kl=glw(area((0,0,0),(0,0,-1),15000,'#dfe8ff',8));E0=lambda t:frame(t)[0]+frame(t)[1]@Vector((-2.4*C,0,0));e0=E0(B);ex,ey=e0.x,e0.y
    F=[Smoke(c='#3a3438',seed=1,scale=.22,rag=1.9),Smoke(c='#3a3438',seed=9,scale=.26,rag=1.9),Smoke(c='#3a3438',seed=5,scale=.36,rag=1.7)];FK=((0.,(0,0,0),(18,15,17),74,1.9),(.22,(6.5,-1.5,1.5),(15,13,14),60,2.0));SM=[Smoke(c=c,seed=i,scale=s_*.7,rag=1.7) for i,(c,s_) in enumerate((('#70707c',.24),('#4d4d58',.20)))];RG=Smoke(c='#d9c3a4',seed=21,scale=.35,rag=1.6)
    L3=[point((0,0,0),1,c,s_) for c,s_ in (('#ff8a2e',2.5),('#ff6a1c',4.),('#ffc06a',1.5))];db=Bits2([(B,ex,ey,1.8,-4,58,36,34,1.35),(B+.22,ex+5,ey-1,2.2,-3,26,30,30,1.1)]+bursts(3.9,5.,.8),7);sc_=Scrape(5.0,B,400);R0=random.Random(12)
    FL=[(R0.uniform(0,6.28),R0.uniform(9,26),R0.uniform(17,33),B+(0 if i<9 else .22),R0.uniform(.9,1.7)) for i in range(15)]                # burning pieces
    def fly(k,t):
        th,v,up,t0,li=FL[k];a=t-t0;d=(1-math.exp(-.7*a))/.7;return ex+math.cos(th)*v*d,ey+math.sin(th)*v*d*.75,2.2+up*a-19*a*a
    def tail(i,t,R):
        k=i%15;th,v,up,t0,li=FL[k];lag=(i//15)*.011;a=t-t0-lag
        if a<0 or t-t0>li+.35: return 0,0,-90,0
        x,y,z=fly(k,t-lag);j=lag*3.2;z=max(z,.15);return x+R.uniform(-j,j),y+R.uniform(-j,j),z+R.uniform(-.2,1.)*j,.15*R.uniform(.5,1.2)*max(0,1-lag/.42)**.8*cl((li+.35-(t-t0))*4)
    def spray(i,t,R):
        b=t-B-R.uniform(0,.05)-(.22 if i%3==0 else 0)
        if b<0 or b>R.uniform(.4,1.5): return 0,0,-90,0
        th=R.uniform(0,6.28);v=R.uniform(10,46);d=(1-math.exp(-1.5*b))/1.5;z=1.5+R.uniform(6,36)*b-16*b*b;return ex+math.cos(th)*v*d,ey+math.sin(th)*v*d*.7,abs(z)*(.35 if z<0 else 1),.075*R.uniform(.5,1.4)
    def ember(i,t,R):
        li=R.uniform(1.,2.1);b0=B+.1+R.uniform(0,.9);b=t-b0
        if b<0: return 0,0,-90,0
        b=b%li;th=R.uniform(0,6.28);r=R.uniform(.5,5.5);h=R.uniform(5,11);w=R.uniform(1.5,4);return ex+2+math.cos(th)*r+1.5*math.sin(w*t+th)+2.2*b,ey+math.sin(th)*r*.8+1.1*math.cos(w*.8*t+th),1.5+h*b,.07*R.uniform(.4,1.2)*min(1,(li-b)*3)
    TB=[Bits(15*34,tail,'spark',5),Bits(560,spray,'spark',6),Bits(300,ember,'spark',7)];S0=0
    def f(T,u):
        t=clock('D',T);X.at(t);go(0);r=max(0,t-B);on=t>B;e=E0(t) if on else e0;z=lambda v,a:tuple(max(.01,x*a) for x in v);sc_.at(t);db.at(t);[b.at(t) for b in TB]
        for m,(d,o,sz,k,dc) in zip(F,FK): a=max(0,r-d);g=(1-math.exp(-8*a))*(1+.28*a);m.at((ex+o[0],ey+o[1],2.+5.2*g+3.4*a+o[2]),z(sz,g),2.4*cl(.4+a*2),k*math.exp(-a*dc)*(a>0),(0,0,-t*1.9))
        g=1-math.exp(-5*r);F[2].at((e.x+1.5,e.y+.5,1.9+1.5*g),z((13,11,8.5),g),1.0,50*(.5+.5*math.exp(-r))*(.92+.1*math.sin(t*31))*on,(2,0,-t*3.3))
        g=1-math.exp(-1.7*r);SM[0].at((ex+2,ey-1,6+10*g+3.*r),z((22,19,20),g*(r>.05)),2.4*cl(r*4),9*math.exp(-r*3.),(1,2,-t*.9));SM[1].at((ex+7,ey-3,10+13*g+3.4*r),z((26,21,24),g*cl(r*2)),1.9,0,(5,1,-t*.7))
        g=1-math.exp(-3.4*r);RG.at((ex,ey,1.1+.5*g),z((74,46,3.4),g),.30*math.exp(-2.1*r)*on,0,(t*.8,0,-t*.3))
        fk=1+.15*math.sin(t*57)+.10*math.sin(t*91+1)+.06*math.sin(t*23);en=(150000*math.exp(-r*3.4)+(60000*math.exp(-(r-.22)*3) if r>.22 else 0)+21000)*fk if on else 160
        for l,v,a in zip(L3,((0,3.5,5),(0,-1,13),(-5,5,3)),(1.,.9,.35)): l.location=Vector((ex,ey,0))+Vector(v)+Vector((.4*math.sin(t*33),.4*math.sin(t*27),.5*math.sin(t*41)));l.data.energy=en*a
        p=soft(L_,t,.18);p2=soft(L_,min(t,B+.2),.3);s,ro=rumble(t,1.,B);sl.location=(p2.x-38,10,24);sl.rotation_euler=(Vector((ex+3,ey-2,12))-sl.location).to_track_quat('-Z','Y').to_euler();kl.location=(p2.x-24,12,16);kl.rotation_euler=(p-kl.location).to_track_quat('-Z','Y').to_euler()
        k=ez(cl(r/.55));push=1-math.exp(-5*r);look_(Vector((p2.x-32-5*push+5*u,11.0,3.6+1.0*push))+s,Vector((p2.x-1.,p2.y+.5,3.0+3.9*k))+s*.7,24.5+4*u,roll=-3+5*u+ro,fstop=9,focus=p);rn.at(t,p2.x-16,p2.y+5)
    return f
SHOT=dict(A=sA,E=sE,B=sB,C=sC,D=sD)
def plan():
    """when things happen in the film, for the sound"""
    o='3c A E B C D'.split();out=[];n=0
    for s in o:
        for k in range(LEN[s]): out.append((s,k/24,clock(s,k/24)))
    f=lambda t:min(out,key=lambda q:abs(q[2]-t))[:2];return f
