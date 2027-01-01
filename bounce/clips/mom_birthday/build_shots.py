"""what happens in every shot: place, people, light, acting, camera. Each returns (move(t), people)"""
from film import *
def warm(to=(0,.3,3.6),k=1.,side=1):                       # approved night light: warm on the people, cool from behind, room falls dark
    area((5.5*side,8,8.5),to,560*k,'#ffe2bd',2.2);area((-7*side,6,6),to,170*k,'#b9cbff',5);area((-1,-3.4,9.3),(0,.3,3.4),330,'#7fb0ff',2.4);area((3.5,-2.2,9.4),(0,.6,3),230*k,'#ffb866',3);world('#8a9fd8',.17)
def cool(to,k=1.,side=1,en=620):
    area((5.*side,7.5,8.5),to,en*k,'#fff0dc',2.4);area((-6.5*side,6,5.5),to,200*k,'#a9dcff',4);area((-2*side,-2.4,8.),to,230*k,'#8fd0ff',2.);world('#9cc4e0',.22)
def night(to,k=1.,side=1):
    area((5*side,7.5,7.5),to,420*k,'#ffdcae',2.2);area((-6*side,6,5),to,210*k,'#8fb0ff',4);area((-2.5*side,-4,7),to,420*k,'#86aaff',2.);world('#6f8cd8',.20)
def mm(seed=0): return Who('dr_mom',1.05,'mom',seed)
def mi(seed=1): return Who('noob',.72,'milo',seed)
def seated(w,seat): return seat+.5*w.size-2*w.size       # height of the feet point when sitting
CX,CY,CZ=.3,TY+.25,TZ+.16
def first(people=True):
    kitchen();table();chair(2.0,1.05);cake(CX,CY,CZ);_,f,l=candle(CX,CY,CZ+1.16);return f,l
def flick(f,l,t,on=1.):
    k=1+.10*math.sin(t*23)+.07*math.sin(t*37+1);f.scale=(max(on,.001)*(.95+.05*k),)*2+(max(on,.001)*k,);f.rotation_euler=(.06*math.sin(t*9),.10*math.sin(t*7),0);l.data.energy=75*on*k
def s1a():
    f,l=first();warm();a,b=mm(),mi()
    def go(t):
        flick(f,l,t);a.pose(t,-1.2,0,yaw=-4,ra=(K(t,(.2,2),(.7,30),(2.5,30)),3),head=(-5,4,K(t,(0,-6),(.6,-20))));a.face(smile=.75,open_=eye(t,1.3),gx=-.5,gy=.5);b.pose(t,2.0,.1,1.05,yaw=12,la=(48,2),ra=(48,2),head=(-2,-4,K(t,(.5,2),(1.1,22))));b.face(smile=.85,gx=-.5,open_=eye(t,2.1))
        u=t/2.5;shoot((.1+.5*u,13.4-.5*u,5.1),(.14,0,4.5),45+3.6*u)
    return go,dict(mom=a,milo=b)
def s1b():
    f,l=first();warm((1.9,.1,4));a,b=mm(),mi()
    def go(t):
        flick(f,l,t);a.pose(t,-1.2,0,yaw=-8,ra=(30,3),head=(-5,4,-24));a.face(smile=.75,gx=-.5,gy=.4);b.pose(t,2.0,.1,1.05,yaw=10,la=(50,2),ra=(50,2),head=(K(t,(.2,2),(.8,6)),-5,K(t,(0,22),(1.5,16))));b.face(smile=.9,gx=-.8,gy=-.3,open_=eye(t,.9))
        u=t/2.4;shoot((.9+.3*u,9.,4.5),(1.72,.1,4.25),47+4*u,roll=2,focus=(2,.3,4.3))
    return go,dict(milo=b,mom=a)
def s1c():
    f,l=first();warm();a,b=mm(),mi();puffs=[grp(lambda:box(0,0,0,.13,.13,.13,mat('#dfe6f2',.9,.15),.03)) for _ in range(6)]
    def go(t):
        on=K(t,(.92,1.),(1.02,0.));flick(f,l,t,on);lean=K(t,(.1,0),(.55,-5),(.85,15),(1.15,15),(1.7,3))
        a.pose(t,-1.15,.05,yaw=-10,lean=lean*.8,ra=(26,3),head=(-7,3,-18));b.pose(t,1.9,.15,1.05,yaw=16,lean=lean,la=(48,2),ra=(48,2),head=(-4,-3,16));bl=.55<t<1.08
        a.face(smile=.25 if bl else .8,open_=.1 if bl or t>1.5 else eye(t),mouth=.3 if bl else 0);b.face(smile=0. if bl else .95,gx=-.4,gy=.5,mouth=.25 if bl else 0)
        for i,p in enumerate(puffs):
            g=(t-.98-i*.07)/1.1;s=0.001 if g<=0 or g>=1 else 1.1*math.sin(PI*g)**.6;p.scale=(s,)*3;p.location=(CX+.10*math.sin(g*6+i*2),CY+.05,CZ+1.85+g*1.5);p.rotation_euler=(g*2+i,g+i,0)
        shoot((.3,12.-.4*t,5.0),(.3,.3,4.2),45+1.5*t)
    return go,dict(mom=a,milo=b)
def hug(t,a,b,u):
    a.pose(t,K(u,(0,-1.0),(1,-.62)),.1,yaw=-58,lean=8,roll=0,ra=(K(u,(0,10),(1,58)),K(u,(0,10),(1,-3))),la=(K(u,(0,10),(1,62)),-4),head=(-6,8,K(u,(0,10),(1,24))));b.pose(t,K(u,(0,1.15),(1,.86)),.55,1.05,yaw=62,lean=7,la=(K(u,(0,10),(1,60)),4),ra=(K(u,(0,10),(1,56)),0),head=(2,-7,-26))
def s2a():
    kitchen();table();chair(1.0,1.05);cake(CX-2.1,CY,CZ);warm((.2,.3,4));a,b=mm(),mi()
    def go(t):
        hug(t,a,b,min(1,t/.6));a.face(smile=.7,open_=.1 if t>.5 else 1);b.face(smile=.55,gx=-.3,gy=-.4,open_=eye(t,1.6));u=t/2.5;shoot((-1.6-.6*u,10.6,4.7),(.12,.3,4.3),45+4*u,roll=-2)
    return go,dict(milo=b,mom=a)
def s2b():
    kitchen();table();chair(1.0,1.05);warm((-.5,.3,4.4));a,b=mm(),mi()
    def go(t):
        hug(t,a,b,1);a.pose(t,-.62,.1,yaw=-50,lean=6,ra=(58,-3),la=(62,-4),head=(K(t,(.9,-2),(1.6,-9)),6,K(t,(0,22),(1.,32))));a.face(smile=K(t,(0,.75),(1.5,.6)),open_=eye(t,.25) if t<1.5 else .1,gx=.4,gy=.3);b.face(smile=.5,open_=.1)
        u=t/2.5;shoot((-2.2,9.4,4.9),(-.22,.3,4.4),52+5*u,roll=2)
    return go,dict(mom=a,milo=b)
def day(to):
    area((6,8,10),to,1500,'#fff3df',4);area((-8,7,7),to,620,'#cfe6ff',6);area((0,-7,11),to,900,'#dcecff',5);world('#b9d3ea',.75)
def backpack(b): g=grp(lambda:(box(0,0,0,1.0,.42,1.15,mat('#2f9d6e',.4),.06),box(0,-.24,-.2,.72,.12,.5,mat('#37b57f',.4),.04),[box(s*.4,.62,.1,.16,.1,1.3,mat('#267f59',.5),.02) for s in (-1,1)]));b.hold(g,'Torso',(0,-.72,.1));g.scale=(1,1,1)
def s3a():
    bus_stop();day((0,1.,3));a,b=mm(),mi();backpack(b)
    def go(t):
        w=math.sin(t*13)*(0 if t>.75 else 1);a.pose(t,-.95,.9,.15,yaw=-52,lean=6,ra=(K(t,(0,112),(.75,112),(1.15,40)),6),la=(K(t,(0,96),(.75,96),(1.15,8)),-6),head=(-12,2,-4+2*w));a.face(smile=.7,open_=eye(t,1.9),gx=-.4,gy=.6)
        hop=abs(math.sin((t-.9)*PI*2.2))*.22 if .9<t<2.25 else 0;b.pose(t,1.0,1.35,.15+hop,yaw=22,la=(K(t,(.8,0),(1.1,60),(2.4,50)),12),ra=(K(t,(.8,0),(1.1,60),(2.4,50)),12),head=(5+2*w,2*w,K(t,(.5,24),(1.,26))));b.face(smile=.95,gx=-.4,gy=-.5,open_=eye(t,.4),mouth=.3 if 1.0<t<1.5 else 0)
        u=t/2.7;shoot((1.1-.7*u,13.2,4.0),(.05,1,3.3),49+4*u)
    return go,dict(milo=b,mom=a)
def s3b():
    bus_stop();day((-.9,.9,4.5));a,b=mm(),mi();backpack(b)
    def go(t):
        a.pose(t,-.95,.9,.15,yaw=-28,lean=3,ra=(40,6),la=(8,2),head=(-4,K(t,(0,0),(1.2,6)),-8));a.face(smile=.8,open_=eye(t,.3,1.7),gx=-.4,gy=.5);b.pose(t,1.0,1.35,.15,yaw=60,head=(10,0,10));b.face(smile=.9);u=t/2.3;shoot((.5+.4*u,9.6,5.),(-.75,.9,4.75),50+5*u,roll=-2)
    return go,dict(mom=a)
def kid(): return Who('kai',.64,'classic',3)
def bed(k,t,**p): k.pose(t,-1.3,-2.55,seated(k,1.48),ll=88,rl=88,**p)
def s4a():
    ward();bed_blanket();c=wall_clock(8,0,1.15);c.location=(2.35,-.9,7.0);c.rotation_euler=(0,0,q(-14));[box(2.35+x,-.9,8.9,.07,.07,2.2,mat('#8a95a5',.3),0) for x in (-.4,.4)];cool((.2,-1,4));a,k=mm(),kid();g=bear();k.hold(g,'Torso',(0,.75,-.35));g.scale=(1.15,)*3
    def go(t):
        a.pose(t,.75,-.7,yaw=K(t,(.0,18),(.5,6),(1.1,-22)),la=(4,2),ra=(K(t,(.3,2),(.8,22)),3),head=(K(t,(.3,-4),(.9,15)),0,K(t,(.1,10),(.9,-24))));a.face(smile=K(t,(.5,.5),(1.1,-.15)),open_=eye(t,1.5),gx=-.5,gy=-.6,sad=K(t,(.6,0),(1.2,.6)));bed(k,t,la=(62,-16),ra=(62,-16),head=(2,0,-20));k.face(smile=-.35,sad=.8,gx=-.4);u=t/2;shoot((-.3-.3*u,11.4,4.7),(.25,-1,4.6),43+2.5*u)
    return go,dict(mom=a,kid=k)
def s4b():
    ward();bed_blanket();cool((-1.3,-2.4,3.4),1.1,en=520);k=kid();g=bear();k.hold(g,'Torso',(0,.78,-.35));g.scale=(1.15,)*3
    def go(t): bed(k,t,la=(K(t,(0,62),(.5,70)),-16),ra=(K(t,(0,62),(.5,70)),-16),head=(6,-4,-14),lean=3);k.face(smile=-.5,sad=1,gx=-.7,gy=-.5,open_=eye(t,1.0));u=t/1.9;shoot((.5,5.6,4.1),(-1.3,-2.4,3.3),55+5*u,roll=2)
    return go,dict(kid=k)
def s4c():
    ward();bed_blanket();cool((-.4,-1.6,3.6));a,k=mm(),kid();g=bear();k.hold(g,'Torso',(0,.75,-.35));g.scale=(1.15,)*3;box(.95,-1.5,.6,1.2,1.2,1.2,mat('#3f84b8',.4),.05)
    def go(t):
        d=K(t,(0,1.),(.55,0));a.pose(t,.95,-1.45+.25*d,seated(a,1.2)+.9*d,yaw=K(t,(0,10),(.5,40)),lean=5,ll=88*(1-d),rl=88*(1-d),la=(K(t,(.3,10),(.9,66)),14),ra=(14,2),head=(-9,0,K(t,(0,10),(.7,20))));a.face(smile=K(t,(.4,.2),(1.,.7)),open_=eye(t,.45),gx=.5,gy=.5);bed(k,t,la=(62,-16),ra=(62,-16),head=(4,0,-28));k.face(smile=K(t,(.7,-.3),(1.3,.5)),sad=K(t,(.7,.8),(1.3,.1)),gx=-.5,gy=-.5);shoot((.8,9.2,4.4),(-.2,-1.9,3.5),49+3*t)
    return go,dict(mom=a,kid=k)
MX=1.75
def alone(lit=False,plate_=True):
    kitchen();table();chair(MX,1.15);chair(-1.55,1.15);cake(CX,CY,CZ);return candle(CX,CY,CZ+1.16)
def sit(b,t,**p): b.pose(t,MX,p.pop('y',-.05),seated(b,1.15),ll=88,rl=88,**p)
def s5a():
    _,f,l=alone();warm((1.2,.3,3.2),.8);f.scale=(.001,)*3;l.data.energy=0;b=mi();p=phone('#e5352b');b.hold(p,'Right Arm',(0,.12,-1.12),(0,0,0));p.scale=(1.15,)*3
    def go(t): sit(b,t,yaw=8,la=(62,4),ra=(122,-6),head=(-4,-5,K(t,(0,10),(1.5,20))));b.face(smile=-.75,sad=.8,gx=-.5,gy=.3,open_=eye(t,1.9));u=t/2.9;shoot((-.3+.4*u,12.4,4.3),(.45,.2,3.5),45+4*u)
    return go,dict(milo=b)
def s5b():
    hall();cool((0,0,4.6));a=mm();p=phone('#33406e');a.hold(p,'Left Arm',(0,.12,-1.12));p.scale=(1,)*3;O=[Who(n,z,'classic',i+5) for i,(n,z) in enumerate((('grandpa',1.),('teacher',1.02),('ben',.8)))]
    def go(t):
        a.pose(t,0,-.1,yaw=-10,la=(124,-4),ra=(20,2),lean=K(t,(.1,0),(.5,4)),head=(-3,4,6));a.face(smile=-.45,sad=1,gx=.3,gy=.2,open_=eye(t,.9),mouth=.0)
        for o,(x,y,w) in zip(O,((2.6,-5.2,50),(2.6,-6.5,65),(2.6,-11,60))): o.pose(t,x,y,seated(o,1.0),yaw=w,ll=88,rl=88,la=(40,0),ra=(40,0),head=(-8,0,0));o.face(smile=-.2,sad=.4)
        u=t/2;shoot((.9-.3*u,9.6,5.),(0,-.1,4.4),46+4*u,roll=-2)
    return go,dict(mom=a)
def s5c():
    _,f,l=alone();warm((.8,.3,3.1),.72);f.scale=(.001,)*3;l.data.energy=0;b=mi();p=phone('#e5352b');b.hold(p,'Right Arm',(0,.12,-1.12));p.scale=(1.15,)*3
    def go(t):
        b_=K(t,(.15,122),(.75,64));sit(b,t,yaw=K(t,(.9,8),(1.8,26)),la=(62,4),ra=(b_,K(t,(.15,-6),(.75,4))),head=(K(t,(.5,-3),(1.5,-15)),K(t,(1.,0),(2.,-5)),K(t,(.9,6),(1.8,22))));p.rotation_euler=(q(K(t,(.15,0),(.75,-60))),0,0);b.face(smile=-.8,sad=1,gx=-.8 if t>1.2 else 0,gy=.6,open_=eye(t,.9,2.3),tear=K(t,(1.5,0.),(2.9,.65)) or None);u=t/3.1;shoot((.6-.9*u,12.,4.5),(.55-.35*u,.1,3.35),45+5*u)
    return go,dict(milo=b)
def s6a():
    lockers();cool((-.1,.8,4.2));a=mm();d=drawing(1.05);a.hold(d,'Right Arm',(-.05,.16,-1.15),(0,0,8));d.scale=(1,)*3
    def go(t):
        k=K(t,(1.45,0),(2.15,1));a.pose(t,-.25,.6,yaw=-12,ra=(86-62*k,-6-8*k),la=(8,2),head=(-9+5*k,K(t,(.3,0),(1.1,5)),-14+10*k));d.scale=(max(.001,1-k*.99),)*3 if k>.55 else (1,)*3;d.rotation_euler=(q(-6),0,q(4));a.face(smile=K(t,(.2,.1),(1.,.6)),sad=K(t,(0,.7),(1.1,.35)),open_=eye(t,.7),gx=-.3,gy=.7 if t<1.6 else 0);u=t/2.6;shoot((1.5-.5*u,10.2,4.9),(.08,.6,4.35),46+5*u,roll=2)
    return go,dict(mom=a)
def s6b():
    hall(False);cool((0,1,4));a=mm()
    def go(t): y=-7.5+6.2*t;a.walk(t,2.1,46,x=.1,y=y,lean=10,la=(42*math.sin(t*4.2*PI),8),ra=(-42*math.sin(t*4.2*PI),8),head=(6,0,0),calm=.3);a.face(smile=.1,sad=.6,mouth=.25);shoot((1.3,y+10.2,4.3),(.1,y,3.45),43+2*t,roll=-2,fstop=1.6)
    return go,dict(mom=a)
def s7a():
    bakery();night((-.9,-.9,4),1.1);area((1.9,-1.2,4),(-.5,3,2),260,'#ffcf85',3.5);a=mm()
    def go(t):
        kn=max(0,math.sin(t*15))*16 if .55<t<1.35 or 1.75<t<2.4 else 0;a.pose(t,-1.15,-1.15,yaw=62,lean=6,la=(76+kn,2),ra=(K(t,(0,10),(.5,24)),4),head=(4,0,10));a.face(smile=-.2,sad=1,gx=.5,open_=eye(t,1.5));u=t/2.5;shoot((3.6-.5*u,12.6,4.1),(-.55+.1*u,-1.1,4.45),40+3*u)
    return go,dict(mom=a)
def s7b():
    s=street_glass();area((3,7,7),(0,.3,4.3),560,'#ffd9a0',2.5);area((-5,7,4),(0,.3,4.3),160,'#a9c6ff',4);area((-2,-3.6,7.5),(0,.3,4.4),430,'#86aaff',2.);world('#6f8cd8',.2);a=mm()
    def go(t): kn=max(0,math.sin(t*15))*9 if t<.3 else 0;a.pose(t,0,.25,yaw=4,ra=(K(t,(.2,80+kn),(1.,72)),8),la=(12,2),lean=5,head=(3,K(t,(.4,0),(1.3,6)),-3));a.face(smile=-.25,sad=1,open_=eye(t,.9,2.),gy=-.2);s.rotation_euler=(0,.05*math.sin(t*2.4),0);u=t/2.5;shoot((.3*u,10.6,4.8),(0,.3,4.55),47+5*u,focus=(0,.7,4.6))
    return go,dict(mom=a)
def box_in_hands(a,g): a.hold(g,'Torso',(0,1.42,.02),(0,0,0));g.scale=(.92,)*3
def s8a():
    hill();night((.2,0,3.6));a=mm();g=gift();box_in_hands(a,g)
    def go(t): y=-3.2+1.5*t;z=max(0,-y-1)**1.25*.13;a.walk(t,1.0,24,x=.3,y=y,z=z,la=(72,-26),ra=(72,-26),lean=2,head=(K(t,(.5,-12),(1.2,-12),(1.9,-3)),4,-5),calm=.5);a.face(smile=.8,open_=eye(t,1.55),gy=.8 if t<1.5 else 0);shoot((1.6,y+11.,4.2+z),(.2,y,3.55+z),43+2*t)
    return go,dict(mom=a)
def s8b():
    hill();night((.3,.7,4.4),.9);a=mm();g=gift();box_in_hands(a,g);h=area((7.5,6.5,2.6),(.3,.7,4),0,'#fffaf0',1.2)
    def go(t): k=K(t,(.25,0),(1.3,1));h.data.energy=5200*k*k;a.pose(t,.3,.7,yaw=K(t,(.3,-4),(.8,-22)),la=(72,-26),ra=(72,-26),head=(K(t,(.1,-10),(.55,0)),0,K(t,(.3,0),(.8,-20))),calm=.3);a.face(smile=K(t,(.3,.7),(.8,0)),open_=1,gx=K(t,(.3,0),(.7,-.8)),sad=K(t,(.4,0),(.9,.6)),mouth=.0);shoot((1.2,9.6,4.7),(.25,.8,4.3),50+4*t,roll=2)
    return go,dict(mom=a)
def s8c():
    hill();night((0,.5,.6),.55);g=gift(1.25);g.location=(.5,1.2,.52);g.rotation_euler=(0,0,q(-16));area((2.5,3.,6),(.4,1.2,.5),210,'#ffd9a0',.8)
    def go(t): shoot((-.9,8.6,2.2),(.45,1.2,.95),48+4*t,fstop=.5)
    return go,{}
def s9a():
    _,f,l=alone();warm((1.2,.3,3.1),.72);f.scale=(.001,)*3;l.data.energy=0;b=mi();p=phone('#e5352b');p.location=(MX+.9,TY+.55,TZ+.15);p.rotation_euler=(q(-90),0,q(20))
    def go(t): sit(b,t,yaw=K(t,(.3,14),(.6,-6)),la=(62,2),ra=(62,2),head=(K(t,(.28,-20),(.55,8)),0,K(t,(.28,8),(.55,-26))));b.face(smile=K(t,(.3,-.7),(.8,.5)),sad=K(t,(.3,1),(.7,0)),gx=.7 if t>.35 else 0,gy=.5 if t<.3 else -.2,open_=1);shoot((.5,10.2,4.1),(1.5,.2,3.4),50+3*t)
    return go,dict(milo=b)
def s9b():
    kitchen();warm((.3,2,3),.95);b=mi()
    def go(t): y=-1.2+3.6*t;b.walk(t,2.5,50,x=.4,y=y,lean=12,la=(45*math.sin(t*5*PI),10),ra=(-45*math.sin(t*5*PI),10),head=(9,0,0),calm=.3);b.face(smile=.95,gy=-.4,mouth=.45 if .25<t<.9 else .0);shoot((1.3,y+8.6,2.9),(.35,y,2.65),47+2*t,roll=-2,fstop=1.4)
    return go,dict(milo=b)
def door(to): doorway();area((5.5,8,8.5),to,540,'#ffe2bd',2.2);area((-7,6,6),to,170,'#b9cbff',5);area((-1,-6.5,8),(0,-1,3.5),420,'#7fa6ff',2.);world('#8a9fd8',.18)
def officer(): o=Who('officer',1.05,'classic',4);g=gift();box_in_hands(o,g);return o
def s9c():
    door((.2,-.8,3.5));o,b=officer(),mi()
    def go(t):
        o.pose(t,1.0,-1.7,yaw=34,la=(66,-26),ra=(66,-26),head=(K(t,(.3,-16),(.9,-9)),0,K(t,(.3,0),(.9,14))));o.face(smile=-.6,sad=1,gx=.3,gy=.7,open_=eye(t,.5,2.4));x=K(t,(0,-2.1),(.35,-1.35));b.pose(t,x,.25,yaw=-58,la=(K(t,(.3,30),(1.2,0)),4),ra=(K(t,(.3,30),(1.2,0)),4),head=(6,0,K(t,(0,10),(1.,28))));b.face(smile=K(t,(.25,.8),(1.,-.3),(2.6,-.8)),sad=K(t,(.5,0),(1.4,1)),gx=.5,gy=-.6,open_=eye(t,1.7));u=t/3.3;shoot((-.5+.5*u,13.4,4.3),(0,-.4,3.85),44+4*u)
    return go,dict(officer=o,milo=b)
def s9d():
    door((-1.2,.3,3.3));o,b=officer(),mi()
    def go(t): o.pose(t,1.9,-1.7,yaw=34,la=(66,-26),ra=(66,-26),head=(-16,0,8));o.face(smile=-.6,sad=1,gy=.8);b.pose(t,-1.1,.25,yaw=-26,head=(K(t,(.2,5),(1.6,-12)),0,K(t,(0,0),(1.5,10))),la=(0,2),ra=(0,2));b.face(smile=K(t,(0,-.5),(.8,-.95)),sad=1,gx=.4 if t<.8 else 0,gy=K(t,(.3,-.4),(1.2,.7)),open_=eye(t,.9),tear=max(.02,K(t,(.5,0.),(1.9,.9))),tear2=K(t,(1.,0.),(2.1,.7)) or None);u=t/2.2;shoot((.3,9.,3.6),(-1.02,.3,3.3),55+7*u,roll=2)
    return go,dict(milo=b)
def note(s=1.):
    def mk(): box(0,0,0,1.5*s,.03,1.15*s,mat('#fff8e6',.8),0);m=mat('#33507a',.7);txt('Save me a seat.',0,.022,.2*s,.185*s,m);txt('Love, Mom',-.0,.022,-.14*s,.17*s,m);[box(q_*.05*s,.02,-.4*s,.11*s,.02,.11*s,mat('#e05a6b',.7),0) for q_ in (-1,1)];o=box(0,.019,-.445*s,.14*s,.02,.14*s,mat('#e05a6b',.7),0);o.rotation_euler=(0,PI/4,0)
    return grp(mk)
def openbox(x,y,z):
    b,c=mat('#7fc4ea',.35),mat('#5aa3cf',.5);box(x,y,z+.04,1.5,1.5,.08,b,.01);box(x,y-.72,z+.4,1.5,.07,.8,c,.01);[box(x+s*.72,y,z+.4,.07,1.5,.8,b,.01) for s in (-1,1)];box(x,y+.72,z+.2,1.5,.07,.4,b,.01);o=box(x,y-1.05,z+1.25,1.5,.07,1.1,b,.02);o.rotation_euler=(.35,0,0);box(x,y+.77,z+.2,.24,.04,.4,mat('#ffd24a',.3),.01)
def s10a():
    kitchen();table();chair(MX,1.15);chair(-1.55,1.15);warm((.2,1.6,2.8),.85);openbox(CX+.25,CY-.35,TZ+.1);cake(CX+.25,CY-.35,TZ+.18);n=note(1.05);n.location=(CX-1.0,CY+.5,TZ+.72);n.rotation_euler=(q(14),0,q(-6));b=mi()
    def go(t): sit(b,t,yaw=10,la=(62,2),ra=(62,2),head=(-14,0,16));b.face(smile=-.5,sad=1,gx=-.7,gy=.8,open_=eye(t,1.2),tear=.5);u=t/2.3;shoot((-.2,9.,4.7),(.12,1.6,2.95),52+6*u,focus=(CX-.9,CY+.4,2.7))
    return go,dict(milo=b)
def s10b():
    kitchen();table();chair(.95,1.15);chair(-1.2,1.15);g=cake(-1.2,CY-.1,CZ+.05);_,f,l=candle(-1.2,CY-.1,CZ+1.21);warm((0,.5,3.1),.62);n=note(.62);n.location=(-.1,CY+.45,TZ+.46);n.rotation_euler=(q(16),0,0);b=mi()
    def go(t):
        on=K(t,(.25,0.),(.6,1.));flick(f,l,t,on);l.data.energy*=1.35;b.pose(t,.95,-.05,seated(b,1.15),ll=88,rl=88,yaw=18,la=(K(t,(0,72),(.9,60)),4),ra=(60,3),head=(K(t,(.6,-4),(2.,-7)),K(t,(.8,0),(2.4,-7)),K(t,(.5,20),(1.4,34))));b.face(smile=K(t,(.8,-.5),(2.4,.3)),sad=K(t,(.8,1),(2.5,.55)),gx=-.9,gy=.1,open_=eye(t,1.5,3.1),tear=.85);u=t/3.7;shoot((.1,13.-.5*u,4.5),(-.12,.3,3.45),44+6*u)
    return go,dict(milo=b)
BUILD={k[1:]:v for k,v in list(globals().items()) if k[0]=='s' and k[1:2].isdigit()}
