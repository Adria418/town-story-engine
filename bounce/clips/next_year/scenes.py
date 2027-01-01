"""SEE YOU NEXT YEAR: what happens in every shot. Each returns (move(t), people)"""
from places import *
C=2.3
def dad(seed=2,size=1.05): return worn(cloth(Who('dad_work',size,'classic',seed)))
def mi(seed=1): return Who('noob',.72,'milo',seed)
def cop(): return cloth(Who('officer_patrol',1.05,'classic',4))
def seated(w,seat): return seat+.5*w.size-2*w.size
def lit(to,k=1.,side=1,rim=1.):
    """night light on people: warm key, blue fill, cool rim"""
    area((5*side,11,8),to,620*k,'#ffdcae',2.4);area((-7*side,8,5),to,230*k,'#8fb0ff',4)
    for l,e,c in (((-3*side,-6,9),420*rim,'#86aaff'),((5*side,-5,8),240*rim,'#ffb866')): area(l,to,e*k,c,2.4).visible_glossy=False
def dull():
    for o in sc.objects:
        if o.type=='LIGHT': o.visible_glossy=False
def car(x,y,z=0,yaw=0,pitch=0,roll=0,**k):
    g,w=wagon(**k);g.scale=(C,)*3;g.location=(x,y,z);g.rotation_euler=(q(roll),q(pitch),q(yaw));return g,w
# 1 ------------------------------------------------ outside work
def n1a():
    night_sky();city(-120,-150,150,0,7);yard();car(3.6,0,open_=('R',),lights=False);a,b=dad(),mi();lit((-2,2,4),1.9);area((5,13,7),(2.3,2.5,5),520,'#ffdcae',1.5)
    def go(t):
        a.walk(t,1.9,52,x=-9.9+1.3*t,y=2.2,yaw=-38,lean=12,la=(-50*math.sin(t*12),6),ra=(50*math.sin(t*12),6),head=(4,0,-6));a.face(smile=.55,mouth=.35,gx=.4);b.pose(t,2.35,3.0,2.55,yaw=18,lean=12,la=(40,16),ra=(62,26),head=(16,0,4));b.face(smile=-.2,mouth=.55,gx=-.8)
        u=t/3;shoot((-2.2-.3*u,25,5.2),(-3.0,1,6.0),31+3*u,fstop=2.5,focus=(1,3,5))
    return go,dict(milo=b,dad=a)
def n1b():
    night_sky();city(-120,-150,150,0,7);yard();car(4.6,0,open_=('R',));a,b=dad(),mi();lit((0,4,5),1.5)
    def go(t):
        a.pose(t,-1.9,5.0,yaw=-24,lean=3,la=(8,8),ra=(118,-4),head=(-2,-5,-14));a.face(smile=.6,gx=.5,open_=eye(t,1.6));b.pose(t,3.3,3.0,2.55,yaw=32,lean=8,la=(60,8),ra=(60,8),head=(13,4,6));b.face(smile=-.15,gx=-.9,gy=-.2,lid=.4)
        u=t/3;shoot((.4,17,5.6),(.35,4,5.0),38+4*u,fstop=1.6,focus=(-1.5,5,5))
    return go,dict(dad=a,milo=b)
# 2 ------------------------------------------------ in the car
def inside(k=1.35,blast=0):
    night_sky();city(-330,-260,260,-45,7,1.2);cabin();a,b=dad(),mi();belt(a,-1);belt(b,1)
    area((0,15,13),(0,0,4),1150*k,'#ffdcae',4.);area((0,4.6,2.9),(0,0,4.4),60*k,'#5fffd0',3.);[setattr(o,'visible_glossy',False) for o in sc.objects if o.type=='LIGHT'];area((7.5,2,6),(1.5,0,4.3),190*k,'#8fb0ff',2.5);area((-7.5,2,6),(-1.5,0,4.3),190*k,'#ffb866',2.5);area((0,-4,6.8),(0,-1,4),120*k,'#86aaff',3.);dull()
    return a,b
def n2a():
    a,b=inside()
    def go(t):
        a.pose(t,-2.5,0,seated(a,1.7),yaw=2,ll=80,rl=80,la=(58,-8),ra=(58,-8),head=(-2,3,-16));a.face(smile=.6,gx=.5,open_=eye(t,1.4));b.pose(t,2.5,.1,seated(b,2.2),yaw=10,ll=80,rl=80,la=(30,18),ra=(30,18),head=(8,-5,8));b.face(smile=-.1,gx=-.9,gy=-.3)
        u=t/3;shoot((.5-.5*u,15,5.0),(0,0,5.0),36+3*u,roll=1.5,fstop=1.2,focus=(0,0,4.6))
    return go,dict(milo=b,dad=a)
def n2b():
    night_sky();city(-190,-150,150,-6,7);dash();area((-4,8,6),(0,0,0),420,'#ffdcae',2.);area((5,6,3),(0,0,.5),160,'#8fb0ff',3.);many([(s_*(7+i*5),-24-i*17,5+i*1.5,.34,.34,16) for s_ in (-1,1) for i in range(5)],mat('#3a4864',.35));many([(s_*(6+i*5),-24-i*17,13+i*1.5,1.3,1.,.5) for s_ in (-1,1) for i in range(5)],emit('#ffdf9c',9.))
    def go(t): u=t/2;shoot((.8-.4*u,14.,2.6),(0,0,.2),31+4*u,fstop=1.2)
    return go,{}
def n2c():
    a,b=inside();h=phat(1.);wear(a,h,-7,.6)
    def go(t):
        a.pose(t,-2.3,0,seated(a,1.7),yaw=-6,ll=80,rl=80,la=(58,-8),ra=(40,10),head=(-5,6,-24));a.face(smile=.7,gx=.5);b.pose(t,2.2,.1,seated(b,2.2),yaw=10,ll=80,rl=80,la=(118,-22),ra=(30,10),head=(10,-7,6));b.face(smile=1.1,open_=.1)
        u=t/3;shoot((-.5+.5*u,13,5.0),(-.2,0,5.5),36+4*u,roll=-2,fstop=1.1,focus=(0,0,4.8))
    return go,dict(dad=a,milo=b)
# 3 ------------------------------------------------ the bridge
def n3a():
    night_sky();moon(-62,-250,88,17);city(-300,-260,260,-45);water(-45);bridge();g,w=car(4,3.4);area((-10,70,50),(0,0,0),90000,'#9fb8ff',20);area((0,30,20),(0,0,4),9000,'#ffdcae',6)
    def go(t): g.location.x=10-7*t;[setattr(o,'rotation_euler',(0,(g.location.x)/C/.69*-1,0)) for o in w];u=t/2.5;shoot((18-6*u,66,15),(-3-2*u,0,13),31+2*u,fstop=16)
    return go,{}
def n3b():
    a,b=inside(.9);h=phat(1.);wear(a,h,-9,.6);box(-14,-2,5,.1,16,10,emit('#fff6e0',14.),0);area((-11,3.5,6),(0,0,4.4),6200,'#fff3dc',3.);ray((-16,1,5.6),(-1,1.5,4.6),1.6,5.5,.16,'#fff6e0')
    def go(t):
        a.pose(t,-2.3,0,seated(a,1.7),yaw=-14,ll=80,rl=80,la=(70,-6),ra=(66,42),head=(0,4,-30));a.face(smile=-.7,sad=.9,mouth=.6,gx=.5);b.pose(t,2.4,-.1,seated(b,2.2),yaw=14,ll=80,rl=80,la=(30,10),ra=(30,10),head=(9,0,6));b.face(smile=-.5,sad=1,mouth=.5,gx=-.9)
        u=t/1.5;shoot((.6,14,4.9),(0,0,4.5),38+5*u,roll=5,fstop=1.2,focus=(0,0,4.6))
    return go,dict(dad=a,milo=b)
def crash(k=1.):
    """the bridge, the truck, the car with Dad and Milo inside, all moved by the physics"""
    import crash as X
    night_sky();moon(-62,-250,88,17);city(-300,-260,260,-45);water(-45);B=grp(lambda:bridge(broken=True));g,w=wagon();a,b=dad(),mi();T=ST.truck('#d5dbe6')[0];c=X.Crash(g,T);seat=[]
    e=bpy.data.objects.new('seats',None);sc.collection.objects.link(e);e.rotation_mode='QUATERNION';e.scale=(.84,)*3
    for p in (a,b): p.r['root'].parent=e
    tl=[point((0,0,0),900*k,'#fff3d8',.4) for _ in (0,1)]
    def at(s):
        c.at(s);B.location.z=c.shake(s);M=c.car(s);e.location=M@Vector((.1,0,.55));e.rotation_quaternion=M.to_quaternion();h=max(0,min(1,(s-X.HIT)/.15));j=math.sin(s*9)*h
        a.pose(s,1.25,-1.3+.65*h,seated(a,1.9),yaw=90,lean=-4+14*h,roll=16*h,ll=80,rl=80,la=(70-35*h,-10),ra=(66+20*h,40),head=(8*h,18*h*math.cos(s*7),-20));a.face(smile=-.7,sad=.9,mouth=.6);b.pose(s,1.3,1.5,seated(b,2.4),yaw=90,lean=2+10*h,roll=12*h+5*j,ll=80,rl=80,la=(60+20*j,16),ra=(60-20*j,16),head=(6,14*h,0));b.face(smile=-.5,sad=1,mouth=.6)
        F_=X.frame('truck',s)
        for o,y in zip(tl,(-1,1)): o.location=F_@Vector((-4.6*X.SZ['truck'],y*1.14*X.SZ['truck'],1.42*X.SZ['truck']))
    return at,c,X,dict(dad=a,milo=b)
def slow(t,X):
    """full speed up to the hit, then slow motion so you see everything"""
    s0=X.HIT-.16;return s0+t if t<.18 else s0+.18+(t-.18)*.42
def n3c():
    at,c,X,P=crash();area((-14,42,18),(0,6,3),24000,'#ffdcae',8);area((26,36,16),(0,8,3),12000,'#9fb8ff',10)
    def go(t):
        s=slow(t,X);at(s);p=X.body('car',s).translation;k=max(0,s-X.HIT);j=.5*math.exp(-9*k)*(k>0);u=min(1,t/2);shoot((-20+3*u,44,18+j*math.sin(70*t)),(p.x*.6-1,5.2+.25*(p.y-5),4.6+.85*min(0,p.z-2.)+j*math.cos(61*t)),30+4*u-3.5*max(0,t-1),roll=3+3*j*math.sin(50*t),fstop=8)
    return go,{}
def n3d():
    at,c,X,P=crash();area((26,44,22),(-4,14,0),30000,'#9fb8ff',10);area((-26,38,12),(-4,16,0),17000,'#ffdcae',8);area((0,4,18),(-4,14,2),6000,'#ffc98a',4)
    def go(t):
        s=X.HIT+.62+t*.62;at(s);p=X.body('car',s).translation;u=min(1,t/1.6);shoot((24-3*u,54,3.5-2*u),(p.x-3.2*(1-.25*u),p.y*.8+1.5,p.z*.93+2.5),31+3*u,roll=-5,fstop=8)
    return go,{}
# 4 ------------------------------------------------ the water
def far(y=-95,z=36,hurt=(-9,13),people=False,light=True):
    g=grp(lambda:(bridge(hurt=hurt,lit=None),crowd(-60,60,7.8,.3,hole=(-10,14)) if people else None));g.location=(0,y,z);g.scale=(.8,)*3
    for t in (-62,62): foam(t*.8,y,10,20,.75,.55);fizz(t*.8,y+17,6,1.5,30,size=.3,seed=int(t)+70)        # the piers stand in the water
    if light: area((40,40,70),(0,y,z),160000,'#8fa8f0',40)
    return g
def n4():
    night_sky();moon(-66,-250,70,15);city(-260,-240,240,0);water(0,see=.75,rip=((0,0,8.5,4.2,.55,-24),));far();g,w=car(0,0,-4.6,yaw=-24,pitch=-9,roll=-4);lit((0,0,2),5.);foam(0,0,17,11,.95,.35);splash(0,0,10.5,4.6);fizz(0,1.5,11,7,190);splash(-7,2,3,3,.9,70,7.,seed=8);pool(-9,9,15,9,'#2fbfc8',.9);pool(-7,7,6,4,'#b8fff4',.9,.09)
    R=random.Random(9);db=[box(R.uniform(-12,12),R.uniform(6,10),.1,R.uniform(.5,1.1),R.uniform(.4,.8),.12,mat(c,.6),.02,R.uniform(0,3)) for c in ('#f4f0e6','#ff5d8f','#f4f0e6','#3f78c4','#ffd24a')]
    def go(t): g.location.z=-3.9-.45*t;g.rotation_euler=(q(-4),q(-7-2.2*t),q(-24));u=t/3;shoot((-15+3*u,36,6.5),(-1.5,0,8.6),31+3*u,fstop=5)
    return go,{}
# 5 ------------------------------------------------ save Milo
def wreck(g):
    """Dad's side after the crash: caved-in door, scraped paint down to the metal, bent window post, broken glass left in the frame"""
    import crash as X
    bare,dark,gl_=mat('#8d989c',.42),mat('#0a2519',.6),ST.GL[0] if ST.GL else ST.glass();R=random.Random(4);L=[]
    for i in range(34):                                                                    # a bundle of thin scrapes running back along the door
        z=R.uniform(1.50,1.93);l=R.uniform(.12,.75)*(1.2-abs(z-1.72)*1.6);x=R.uniform(-.75,1.15);o=box(x,-1.5495,z,l,.006,R.choice((.006,.009,.013,.018)),R.choice((bare,bare,dark)),0);o.rotation_euler=(0,q(R.uniform(2,8)),0);L.append(o)
    x=-1.30
    while x<.36:                                                                           # small jagged glass left along the bottom of the window
        w_=R.uniform(.05,.13);h_=R.uniform(.03,.12);L.append(ST._new([(x,-1.44,2.0),(x+w_,-1.44,2.0),(x+w_*R.uniform(.1,.9),-1.43,2.0+h_)],[(0,1,2)],(0,0,0),(0,0,0),gl_,0));x+=w_*R.uniform(.9,1.7)
    for o in L: o.parent=g
    M_=[o for o in g.children_recursive if abs(o.location.y+1.74)<.01 and abs(o.location.z-2.18)<.01];assert len(M_)==2,len(M_)
    for o in M_: bpy.data.objects.remove(o)                                                # the mirror was knocked off
    H=[((.05,-1.55,1.66),(.02,.24,-.03),(.42,.5,.24)),((1.0,-1.55,1.62),(0,.20,0),(.38,.5,.26)),((-1.05,-1.33,2.62),(.07,.09,-.02),(.3,.35,.3))]
    for k in X.crumple(g,H,seed=9): k.value=1.
def hurt(a):
    """bruises and small cuts on a face (no blood), drawn under the eyes and mouth"""
    from PIL import Image,ImageDraw,ImageFilter
    old,C_=a.face,{}
    def face(**k):
        old(**k);p=bpy.path.abspath(a.tex[0].image.filepath)
        if p not in C_:
            f=p[:-4]+'_hurt.png'
            if not os.path.exists(f):
                I=Image.open(p).convert('RGBA');W=I.size[0];u=W/512;o=Image.new('RGBA',I.size,(112,44,92,0));B=Image.new('L',I.size,0);D=ImageDraw.Draw(B)
                for x,y,rx,ry,v in ((196,182,50,36,120),(186,214,40,26,150),(392,250,34,40,95)): D.ellipse([(x-rx)*u,(y-ry)*u,(x+rx)*u,(y+ry)*u],fill=v)
                o.putalpha(B.filter(ImageFilter.GaussianBlur(11*u)));c=Image.new('RGBA',I.size,(0,0,0,0));D=ImageDraw.Draw(c)
                for P,w in (([(322,92),(338,108),(350,128)],6),([(158,232),(176,246),(198,254)],6),([(166,252),(186,266)],5),([(388,222),(404,240)],5)):
                    D.line([(x*u,y*u) for x,y in P],fill=(214,120,96,150),width=int((w+6)*u),joint='curve');D.line([(x*u,y*u) for x,y in P],fill=(134,28,30,255),width=int(w*u),joint='curve')
                o=Image.alpha_composite(o,c.filter(ImageFilter.GaussianBlur(.8*u)));o=Image.alpha_composite(o,I);g=f+f'.{os.getpid()}.png';o.save(g);os.replace(g,f)
            C_[p]=bpy.data.images.load(f)
        for n in a.tex: n.image=C_[p]
    a.face=face
def sunk():
    night_sky();city(-260,-240,240,0);water(0,see=.45,scale=.3,bump=.26,rip=((.3,0,9,3.7,.16,0),(4.3,5,1.9,1.1,.16,0)));far(-120);g,w=car(0,0,-3.72,yaw=180,pitch=4,roll=3,open_=('L',));wreck(g);foam(1,3.6,11,3.2,.8,.2,sc_=1.3);fizz(-.8,4.2,7,1.4,90,size=.09);return g
def n5a():
    sunk();a,b=dad(2,.98),mi();belt(a,1);lit((2.5,4,2),1.5)
    def go(t):
        a.pose(t,.55,1.95,-2.5,yaw=20,lean=8,la=(30,0),ra=(20,0),head=(4,0,-16));a.face(smile=-.35,sad=1,gx=.8);b.pose(t,4.3,5.0,-1.75+.08*math.sin(t*3),yaw=24,lean=4,roll=-4,la=(40,30),ra=(60,10),head=(10,0,6));b.face(smile=-.8,sad=1,mouth=.5,gx=-.9)
        u=t/3;shoot((1.6,18,2.3),(2.2,3,1.9),38+4*u,roll=2,fstop=1.8,focus=(3,4,1.6))
    return go,dict(milo=b,dad=a)
def n5b():
    sunk();a=dad(2,.98);belt(a,1);lit((1.,2,2),1.2)
    def go(t):
        a.pose(t,.55,1.95,-2.5,yaw=2,lean=6,ra=(74,-40),la=(10,0),head=(2,-5,-6));a.face(smile=.4,sad=.8,gx=.5,gy=.2,open_=eye(t,2.3),tear=max(.02,K(t,(1.2,0.),(3.4,.8))));u=t/4;shoot((.3+.2*u,13,2.5),(.6,2,2.1),48+8*u,fstop=1.1,focus=(.55,2.4,2.4))
    return go,dict(dad=a)
# 6 ------------------------------------------------ the rescue
def sink(x,y,k=1.):
    """the car's two lamps still shining, deep under the water"""
    [pool(x+s*2.6,y,7,4.4,'#2fbfc8',1.1*k,.06+.01*s) for s in (-1,1)];[pool(x+s*2.6,y,2.6,1.7,'#b8fff4',1.3*k,.09) for s in (-1,1)]
def bpos(t): u=1-min(1,t/4.5);d=36*u**1.6;return (12.4+.40*d-.0035*d*d,-23.6-.80*d)                    # the boat comes in from far off, slower and slower
def byaw(t): u=1-min(1,t/4.5);return -42-20*u
def chop(gx,gy,t,np):
    """small slow ripples that spread from the boat and take their time to reach Milo, a thin V of white water at the bow, a little foam round him"""
    bx,by=bpos(t);a=q(byaw(t));c,s=math.cos(a),math.sin(a);dx,dy=gx-bx,gy-by;lx,ly=(dx*c+dy*s)/1.7,(-dx*s+dy*c)/1.7                        # boat's own frame, bow at -9
    w=np.where(lx>-2.5,3.,np.maximum(.2,3.*(1-np.clip((-2.5-lx)/7.2,0,1)**2.3)));gap=np.abs(ly)-w;inside=(lx>-9.3)&(lx<8.4);near=np.exp(-np.clip(np.where(inside,gap,np.hypot(np.maximum(-9.3-lx,lx-8.4),np.maximum(gap,0))),0,None)*1.9)
    x0,y0=bpos(0);d=np.hypot(gx-(x0-11.7),gy-(y0+9.8));front=16+9.*t;env=1/(1+np.exp(-(front-d)/1.6))*np.exp(-np.clip(front-d,0,None)/26)                                 # the front of the wave train rolls out at a slow walk
    wob=.9*np.sin(gx*.23+gy*.12)+.5*np.sin(gx*.55-gy*.31+1);cr=.5+.5*np.sin(1.75*d-3.4*t+wob);patch=.55+.45*np.sin(gx*.37+gy*.19+.6*t)*np.sin(gy*.43-gx*.13);h=.27*env*(cr**1.5*1.5-.55)*(.6+.4*patch)
    vee=np.exp(-((np.abs(ly)-np.clip((lx+9.3)*.40,0,None))/.32)**2)*np.clip((lx+10)/2,0,1)*np.exp(-np.clip(lx+9,0,None)/11);run=.35+.65*(1-min(1,t/4.5));h=h+vee*.3*run+near*.14;m=np.hypot(gx,gy*1.35);h=h-.10*np.exp(-(m/1.5)**2)+.05*np.sin(3.4*m-3.5*t)*np.exp(-m/3.5)
    wh=np.clip((cr-.80)*4.5,0,1)*env*np.clip(patch+.1,0,1)*.78+near*1.0+vee*.9*run+np.exp(-((m-1.8)/.5)**2)*.38+np.where((lx>8)&(np.abs(ly)<2.4),np.exp(-(lx-8)/9)*run,0);return h,np.clip(wh,0,1.05)
def lift(x,y,t):
    import numpy as np
    return float(chop(np.array([x]),np.array([y]),t,np)[0][0])
def n6a():
    night_sky();city(-260,-240,240,0);water(0,see=.35,scale=.3,bump=.24,sheet=(-30,48,-84,13,chop));far(-120);b=mi();B_=boat();beam_=ray((0,0,0),(0,0,-22),.8,3.6,.55,'#fff6dd');area((3,-9,9),(0,0,.8),2600,'#fff3dc',1.5);lit((0,0,1),.75);dull()
    spray(lambda u,s_,t:hull(u,s_,bpos(t),byaw(t)),420,v=4.2,out=2.6,size=.10);spray(lambda u,s_,t:((math.cos(u*6.28)*1.5,math.sin(u*6.28)*1.0),(math.cos(u*6.28),math.sin(u*6.28))),40,21,2.2,1.2,.06)
    bl=[point((0,0,0),e,c,.5) for e,c in ((1500,'#ff4040'),(1700,'#4080ff'))]
    def go(t):
        x,y=bpos(t);B_.location=(x,y,.25*math.sin(t*2.2)-.1);B_.rotation_euler=(q(1.4*math.sin(t*1.9)),q(1.6*math.sin(t*2.2+.6)),q(byaw(t)));a=q(byaw(t));p=Vector((x-13.2*math.cos(a),y-13.2*math.sin(a),7.1));to=Vector((0,.5,.9));beam_.location=p;beam_.rotation_euler=(to-p).to_track_quat('Z','Y').to_euler();beam_.scale=(1,1,(to-p).length/22)
        for o,s_,f in zip(bl,(-1,1),(0,1)): o.location=(x+6*math.cos(a),y+6*math.sin(a),13);o.data.energy=1700 if int(t*3.2)%2==f else 60
        h=lift(0,0,t);b.pose(t,0,0,-2.1+h*.9,yaw=-8,lean=3*math.cos(t*2.2),roll=4*math.sin(t*1.7),la=(62+14*math.sin(t*5),38),ra=(62-14*math.sin(t*5),38),head=(19,0,4));b.face(smile=-.5,sad=1,gx=.6,tear=.5);u=t/4.5;shoot((-2.2,17,6.2),(1.9,-3,2.8),30+4*u,roll=-2,fstop=3.,focus=(0,0,1.2))
    return go,dict(milo=b)
def deck(people=False,fire=()):
    night_sky();city(-260,-240,240,0);water(0,see=.35,rip=((-.5,0,15.5,5.6,.45,0),));B_=boat();foam(-.5,0,22,9.5,.85,.52,sc_=.7);spray(lambda u,s_,t:hull(u,s_,(0,0),0),150,13,1.7,1.2,.07);far(-130,people=people)
    for f in fire: burst(*f[:5],**f[5])
def n6b():
    deck();sink(-7.5,-24,1.3);o,b=cop(),mi();blanket(b);lit((0,1,7),1.6)
    def go(t):
        o.pose(t,1.7,-.5,DECK,yaw=14,lean=4,ra=(60,-20),la=(30,-10),head=(6,0,10));o.face(smile=.1,sad=.9,gx=-.7,gy=-.6);b.pose(t,-.9,1.2,DECK,yaw=-10,head=(7,0,0));b.face(smile=-.6,sad=1,gx=.3,tear=.5)
        u=t/3;shoot((1.0,22,7.5),(-.1,0,7.9),46+5*u,fstop=3.,focus=(0,1,7))
    return go,dict(officer=o,milo=b)
def n6c():
    night_sky();city(-260,-240,240,0);water(0,see=.8,rip=((0,0,3,2,.4,0),));far(-95);sink(0,0,1.);foam(0,0,11,7,.6,.3);fizz(0,0,6,3.6,60,size=.26)
    def go(t): u=t/2;shoot((0,40,15),(0,-4,4.5),32+5*u,fstop=8)
    return go,{}
# 7 ------------------------------------------------ midnight
SHOW=[(-34,-182,128,25,'#ff9a5a',dict(seed=8,drop=4)),(40,-186,146,29,'#8fb6ff',dict(seed=9,drop=4)),(2,-184,163,21,'#ff8fd0',dict(seed=10,drop=3)),(-46,-170,84,30,'#ff5d8f',dict(seed=1,drop=4)),(30,-180,104,36,'#ffd24a',dict(seed=2,drop=5)),(-4,-175,66,21,'#5fd0ff',dict(seed=3,drop=2)),(66,-170,68,24,'#7ddc6f',dict(seed=4,drop=3)),(-82,-175,58,20,'#b98aff',dict(seed=5,drop=2))]
def n7a():
    deck(True,SHOW);o,b=cop(),mi();blanket(b);area((0,40,30),(0,0,5),9000,'#ffb0c8',10);area((-30,-60,60),(0,0,4),60000,'#ffc98a',14)
    def go(t):
        o.pose(t,1.9,.2,DECK,yaw=160,head=(18,0,0));b.pose(t,-.9,.8,DECK,yaw=150,head=(18,0,0));u=t/3;shoot((-6,88,9),(-3,0,27),28+2*u,fstop=16)
    return go,{}
def near(fire):
    deck(False,fire);b=mi();blanket(b);return b
def n7b():
    b=near([(-20,-200,66,22,'#ffd24a',dict(seed=2,drop=4)),(36,-205,62,24,'#ff5d8f',dict(seed=1,drop=4))]);lit((-.5,1.5,7),1.15);area((-5,-9,16),(-.5,1,7),2600,'#ff9fc0',3.)
    def go(t):
        b.pose(t,-.5,3.3,DECK,yaw=-4,lean=9,la=(30,6),ra=(30,6),head=(17,0,-3));b.face(smile=-.45,sad=.9,gy=.8,open_=eye(t,1.2));u=t/3;shoot((-2.0,20,7.4),(-.5,2,8.2),45+6*u,fstop=1.8,focus=(-.5,4,7.4))
    return go,dict(milo=b)
def n7c():
    b=near([(-26,-200,60,21,'#5fd0ff',dict(seed=3,drop=4))]);lit((-.5,1.5,7),1.05);area((6,-9,16),(-.5,1,7),2200,'#7fd0ff',3.)
    def go(t):
        b.pose(t,-.5,3.3,DECK,yaw=4,lean=9,la=(30,6),ra=(30,6),head=(16,0,3));b.face(smile=-.7,sad=1,gy=.3,tear=.9,tear2=.6);u=t/3;shoot((-1.6,15,7.5),(-.5,3,7.95),48+7*u,roll=2,fstop=1.3,focus=(-.5,4.4,7.6))
    return go,dict(milo=b)
# 8 ------------------------------------------------ the hat
def n8a():
    night_sky();city(-200,-240,240,0);water(0,see=.25,scale=.55,bump=.2,rip=((0,0,.75,.7,.5,0),));h=phat(1.5);[burst(*f[:5],**f[5]) for f in ((-16,-110,42,17,'#ffd24a',dict(seed=2,drop=3)),(16,-112,50,15,'#ff5d8f',dict(seed=1,drop=2)))];area((5,9,8),(0,0,.5),700,'#ffdcae',2.);area((-4,-8,7),(0,0,.5),900,'#ff9fc0',2.);dull()
    def go(t): h.location=(0,0,-.25+.06*math.sin(t*2));h.rotation_euler=(q(9+3*math.sin(t*1.7)),q(14+4*math.sin(t*1.3)),.3);u=t/2;shoot((1.5,13,3.0),(0,0,1.25),36+4*u,fstop=2.,focus=(0,0,.7))
    return go,{}
def n8b():
    b=near([(-12,-200,62,22,'#ffd24a',dict(seed=7,drop=5))]);o=cop();h=phat(1.);b.hold(h,'Torso',(0,1.15,-1.05),(0,0,0));h.scale=(1.15,)*3;lit((0,1,7),1.15);area((0,-10,17),(0,1,7),3000,'#ffd28a',3.)
    hat=next(x for x in o.r['collection'].objects if 'hat' in x.name);hat.parent=o.r['parts']['Right Arm'];hat.matrix_parent_inverse.identity();hat.location=(.1,.45,-1.55);hat.rotation_euler=(q(-80),0,0)
    hr=mat('#2a1d18',.7)
    def hair(): cyl(0,0,.6,.645,.2,hr,.05);box(0,-.34,.28,1.24,.62,.62,hr,.12);[box(s_*.6,-.05,.36,.12,.5,.42,hr,.04) for s_ in (-1,1)]
    g=grp(hair);g.parent=o.r['parts']['Head']
    def go(t):
        b.pose(t,-1.,1.6,DECK,yaw=-4,la=(52,-26),ra=(52,-26),head=(7,0,0));b.face(smile=-.35,sad=1,open_=.1,tear=.8);o.pose(t,2.1,-1.2,DECK,yaw=22,la=(0,2),ra=(74,-30),head=(-8,0,6));o.face(smile=.0,sad=1,open_=.1)
        u=t/4;shoot((0,21,7.5),(.45,1,8.1),47+6*u,fstop=1.8,focus=(-1,2,7.2))
    return go,dict(milo=b,officer=o)
BUILD={k:v for k,v in list(globals().items()) if k[0]=='n' and k[1:2].isdigit()}
SAY=dict(n1a=('milo',"Dad! We're gonna miss midnight!"),n1b=('dad','Then see you next year!'),n2a=('milo','You make that joke every year.'),n2c=('dad','And you laugh every year.'),n3b=('dad','Hold on!'),n5a=('milo','Now you!'),n5b=('dad','See you next year, buddy.'),n7b=('milo',"Dad, it's next year."),n7c=('milo','You can stop joking now.'))
