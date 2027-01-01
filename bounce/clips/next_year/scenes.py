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
    a,b=inside(.9);h=phat(1.);wear(a,h,-9,.6);box(-14,-2,5,.1,16,10,emit('#fff6e0',14.),0);area((-11,3.5,6),(0,0,4.4),14000,'#fff3dc',3.);ray((-16,1,5.6),(-1,1.5,4.6),1.6,5.5,.5,'#fff6e0')
    def go(t):
        a.pose(t,-2.3,0,seated(a,1.7),yaw=-14,ll=80,rl=80,la=(70,-6),ra=(66,42),head=(0,4,-30));a.face(smile=-.7,sad=.9,mouth=.6,gx=.5);b.pose(t,2.4,-.1,seated(b,2.2),yaw=14,ll=80,rl=80,la=(30,10),ra=(30,10),head=(9,0,6));b.face(smile=-.5,sad=1,mouth=.5,gx=-.9)
        u=t/1.5;shoot((.6,14,4.9),(0,0,4.5),38+5*u,roll=5,fstop=1.2,focus=(0,0,4.6))
    return go,dict(dad=a,milo=b)
def n3d():
    night_sky();moon(-120,-250,70,17);city(-300,-260,260,-45);water(-45);bridge(hurt=(-9,13));g,w=car(2,15.5,-1.2,yaw=-90,pitch=-34,roll=0);m=mat('#8b98b4',.35);R=random.Random(4)
    for i in range(14): o=box(R.uniform(-10,14),R.uniform(13,22),R.uniform(-9,4),R.uniform(.3,2.8),.28,.28,m,.02);o.rotation_euler=(R.uniform(0,3),R.uniform(0,3),R.uniform(0,3))
    def sh(i,t,R): u=t+.15;return (2+R.uniform(-11,11),12+R.uniform(-1,6)+R.uniform(0,7)*u,-1+R.uniform(0,7)+R.uniform(-2,8)*u-9*u*u,R.uniform(.05,.2))
    Bits(170,sh,'shard',4);Bits(60,lambda i,t,R:(2+R.uniform(-11,11)+R.uniform(-4,4)*t,11+R.uniform(0,6)*t,.5+R.uniform(0,9)*t-8*t*t,R.uniform(.05,.1)),'spark',6)
    area((26,44,22),(2,14,0),26000,'#9fb8ff',10);area((-24,34,10),(2,14,0),12000,'#ffdcae',8);area((2,4,16),(2,14,2),5000,'#ffc98a',4)
    def go(t): u=t/1.5;shoot((33-2*u,42,1.5),(1,13,1.),32+4*u,roll=-6,fstop=8)
    return go,{}
def n3c():
    """how it happens: a truck slides over the middle line and shoves the car sideways through the railing"""
    night_sky();moon(-62,-250,88,17);city(-300,-260,260,-45);water(-45);bridge(hurt=(-9,13));g,w=car(1.5,9.6,.25,yaw=-7,roll=7);T=ST.truck('#d5dbe6');T=T[0] if isinstance(T,tuple) else T;T.scale=(3.1,)*3;T.location=(-3.4,-5.6,0);T.rotation_euler=(0,0,q(-114))
    R=random.Random(4);m=mat('#8b98b4',.35)
    for i in range(12): o=box(R.uniform(-10,13),R.uniform(12.5,19),R.uniform(-1,6),R.uniform(.4,3.),.28,.28,m,.02);o.rotation_euler=(R.uniform(0,3),R.uniform(0,3),R.uniform(0,3))
    Bits(130,lambda i,t,R:(1.5+R.uniform(-8,8)+R.uniform(-5,5)*t,11+R.uniform(0,2)+R.uniform(1,10)*t,3+R.uniform(0,2)+R.uniform(0,10)*t-9*t*t,R.uniform(.05,.18)),'shard',4);Bits(90,lambda i,t,R:(1.5+R.uniform(-8,8)+R.uniform(-5,5)*t,10.5+R.uniform(0,8)*t,1+R.uniform(0,10)*t-8*t*t,R.uniform(.05,.1)),'spark',6)
    area((-14,40,24),(2,8,3),30000,'#ffdcae',8);area((26,34,22),(2,8,3),14000,'#9fb8ff',10)
    def go(t): g.location.y=9.3+1.1*t;T.location.y=-6.7+1.1*t;g.rotation_euler=(q(4+6*t),0,q(-7-5*t));u=t/1.2;shoot((-17+2*u,42,17),(1.5,4,4.5),31+3*u,roll=3,fstop=8)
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
def sunk():
    night_sky();city(-260,-240,240,0);water(0,see=.45,scale=.3,bump=.26,rip=((.3,0,9,3.7,.16,0),(4.3,5,1.9,1.1,.16,0)));far(-120);g,w=car(0,0,-4.05,yaw=180,pitch=4,roll=3,open_=('L',));foam(1,3.6,11,3.2,.8,.2,sc_=1.3);fizz(-.8,4.2,7,1.4,90,size=.09);return g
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
BYAW=-40
def bpos(t): u=min(t,3.6);return (19-2.9*u+.30*u*u,-33+4.2*u-.44*u*u)                                # the boat comes in and slows down
def chop(gx,gy,t,np):
    """waves rolling off the boat towards Milo, a V of white water at its bow, and foam round him"""
    bx,by=bpos(t);a=q(BYAW);c,s=math.cos(a),math.sin(a);dx,dy=gx-bx,gy-by;lx,ly=(dx*c+dy*s)/1.7,(-dx*s+dy*c)/1.7                        # boat's own frame, bow at -9
    w=np.where(lx>-2.5,3.,np.maximum(.2,3.*(1-np.clip((-2.5-lx)/7.2,0,1)**2.3)));gap=np.abs(ly)-w;inside=(lx>-9.3)&(lx<8.4);near=np.exp(-np.clip(np.where(inside,gap,np.hypot(np.maximum(-9.3-lx,lx-8.4),np.maximum(gap,0))),0,None)*1.1)
    d=np.hypot(gx-(bx-9*1.7*c),gy-(by-9*1.7*s));k=.82;ph=k*d-3.3*t;cr=(.5+.5*np.sin(ph+.5*np.sin(gx*.21+gy*.1)));amp=.95*np.exp(-np.clip(d-4,0,None)/30)*np.clip(d/3,0,1);h=amp*(cr**1.7*1.6-.55)
    vee=np.exp(-((np.abs(ly)-np.clip((lx+9.3)*.46,0,None))/.55)**2)*np.clip((lx+10)/2,0,1)*np.exp(-np.clip(lx+9,0,None)/16);h=h+vee*.55+near*.28;m=np.hypot(gx,gy*1.35);h=h-.20*np.exp(-(m/1.5)**2)+.07*np.sin(3.1*m-5*t)*np.exp(-m/4)
    wh=np.clip((cr-.70)*3.,0,1)*np.clip(amp*1.6,0,1)*.80+near*1.1+vee*.95+np.exp(-((m-1.9)/.8)**2)*.45+np.where((lx>8)&(np.abs(ly)<3),np.exp(-(lx-8)/7),0);return h,np.clip(wh,0,1.1)
def lift(x,y,t):
    import numpy as np
    return float(chop(np.array([x]),np.array([y]),t,np)[0][0])
def n6a():
    night_sky();city(-260,-240,240,0);water(0,see=.35,scale=.3,bump=.24,sheet=(-34,40,-62,14,chop));far(-120);b=mi();B_=boat();beam_=ray((0,0,0),(0,0,-22),.8,3.6,.55,'#fff6dd');area((3,-9,9),(0,0,.8),2600,'#fff3dc',1.5);lit((0,0,1),.75);dull()
    spray(lambda u,s_,t:hull(u,s_,bpos(t),BYAW),420,v=6.5,out=4.,size=.15);spray(lambda u,s_,t:((math.cos(u*6.28)*1.5,math.sin(u*6.28)*1.0),(math.cos(u*6.28),math.sin(u*6.28))),40,21,2.2,1.2,.06)
    bl=[point((0,0,0),e,c,.5) for e,c in ((1500,'#ff4040'),(1700,'#4080ff'))]
    def go(t):
        x,y=bpos(t);B_.location=(x,y,.25*math.sin(t*2.2)-.1);B_.rotation_euler=(q(1.4*math.sin(t*1.9)),q(1.6*math.sin(t*2.2+.6)),q(BYAW));a=q(BYAW);p=Vector((x-13.2*math.cos(a),y-13.2*math.sin(a),7.1));to=Vector((0,.5,.9));beam_.location=p;beam_.rotation_euler=(to-p).to_track_quat('Z','Y').to_euler();beam_.scale=(1,1,(to-p).length/22)
        for o,s_,f in zip(bl,(-1,1),(0,1)): o.location=(x+6*math.cos(a),y+6*math.sin(a),13);o.data.energy=1700 if int(t*3.2)%2==f else 60
        h=lift(0,0,t);b.pose(t,0,0,-2.1+h*.9,yaw=-8,lean=3*math.cos(t*3.6),roll=4*math.sin(t*2.4),la=(62+14*math.sin(t*5),38),ra=(62-14*math.sin(t*5),38),head=(19,0,4));b.face(smile=-.5,sad=1,gx=.6,tear=.5);u=t/3;shoot((-2.2,17,6.2),(1.6,-3,2.6),30+4*u,roll=-2,fstop=3.,focus=(0,0,1.2))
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
