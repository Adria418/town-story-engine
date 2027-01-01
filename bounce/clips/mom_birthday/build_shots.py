"""what happens in every shot: place, people, light, acting, camera. Each returns (move(t), people)"""
from film import *
BOLTS=[]
class Storm:
    """lightning: the sky, the clouds and a cold light from behind all flash together"""
    def __init__(s):
        s.m=[(m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value,g) for (c,r,e,k),m in M.items() for g in [{'#16264d':3.2,'#39456b':10.,'#2b3558':8.}.get(c)] if g and e]
        s.l=[area((-3.5,-3.0,8.6),(.2,.4,3.6),0,'#cfe0ff',2.5),area((-7,7,8),(0,.3,3.6),0,'#cfe0ff',4)]
    def at(s,f):
        for i,b,g in s.m: i.default_value=b*(1+g*f)
        s.l[0].data.energy=900*f;s.l[1].data.energy=420*f
        for b in BOLTS: b.scale=(1,1,1) if f>.42 else (.001,)*3
def storm(*a,**k): g,b=sky_storm(*a,**k);BOLTS.append(b)
def fill(l,to,en,c='#ffe9cc',size=1.6): area(l,to,en,c,size)
def warm(to=(0,.3,3.6),k=1.,side=1,rim=1.):                       # approved night light: warm on the people, cool from behind, room falls dark
    area((5.5*side,8,8.5),to,560*k,'#ffe2bd',2.2);area((-7*side,6,6),to,170*k,'#b9cbff',5);rl=[area((-1,-3.1,9.3),(0,.3,3.4),330*rim,'#7fb0ff',2.4),area((3.5,-2.2,9.4),(0,.6,3),230*k*rim,'#ffb866',3)];world('#8a9fd8',.17)
    for o in rl: o.visible_glossy=rim==1.                      # no white glare on raised arms
def cool(to,k=1.,side=1,en=620):
    area((5.*side,7.5,8.5),to,en*k,'#fff0dc',2.4);area((-6.5*side,6,5.5),to,200*k,'#d6e8ff',4);area((-2*side,-2.4,8.),to,150*k,'#c4dcff',2.);world('#c2d2e4',.24)
def halls(to): area((2.,7.3,7.4),to,520,'#fff0dc',1.8);area((-2.9,6.5,4.5),to,120,'#dbe8ff',2.);area((-1,to[1]-3.2,7.6),to,230,'#cfe2ff',1.6);world('#c2d2e4',.26)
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
        u=t/2.5;shoot((.1+.5*u,13.4-.5*u,5.1),(.14,0,4.5),43+3.6*u)
    return go,dict(mom=a,milo=b)
def s1b():
    f,l=first();warm((1.9,.1,4));a,b=mm(),mi()
    def go(t):
        flick(f,l,t);a.pose(t,-1.2,0,yaw=-8,ra=(30,3),head=(-5,4,-24));a.face(smile=.75,gx=-.5,gy=.4);b.pose(t,2.0,.1,1.05,yaw=10,la=(50,2),ra=(50,2),head=(K(t,(.2,2),(.8,6)),-5,K(t,(0,22),(1.5,16))));b.face(smile=.9,gx=-.8,gy=-.3,open_=eye(t,.9))
        u=t/2.4;shoot((.6+.3*u,10.2,4.4),(1.25,.1,3.8),43+4*u,roll=2,focus=(2,.3,4.3))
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
    area((6,8,10),to,1150,'#fff3df',4);area((-8,7,7),to,480,'#cfe6ff',6);area((0,-7,11),to,900,'#dcecff',5);world('#a9c3dc',.6)
def backpack(b): g=grp(lambda:(box(0,0,0,1.0,.42,1.15,mat('#2f9d6e',.4),.06),box(0,-.24,-.2,.72,.12,.5,mat('#37b57f',.4),.04),[box(s*.4,.62,.1,.16,.1,1.3,mat('#267f59',.5),.02) for s in (-1,1)]));b.hold(g,'Torso',(0,-.72,.1));g.scale=(1,1,1)
def s3a():
    bus_stop();storm(-28);night((0,1.,3),1.15);fill((1,7,3),(0,1,3.4),150);a,b=mm(),mi();backpack(b)
    def go(t):
        w=math.sin(t*13)*(0 if t>.75 else 1);a.pose(t,-.95,.9,.15,yaw=-52,lean=6,ra=(K(t,(0,112),(.75,112),(1.15,40)),6),la=(K(t,(0,96),(.75,96),(1.15,8)),-6),head=(-12,2,-4+2*w));a.face(smile=.7,open_=eye(t,1.9),gx=-.4,gy=.6)
        hop=abs(math.sin((t-.9)*PI*2.2))*.22 if .9<t<2.25 else 0;b.pose(t,1.0,1.35,.15+hop,yaw=14,la=(K(t,(.8,0),(1.1,60),(2.4,50)),12),ra=(K(t,(.8,0),(1.1,60),(2.4,50)),12),head=(5+2*w,2*w,K(t,(.5,10),(1.,16))));b.face(smile=.95,gx=-.4,gy=-.5,open_=eye(t,.4),mouth=.3 if 1.0<t<1.5 else 0)
        u=t/2.7;shoot((1.1-.7*u,13.2,4.0),(.05,1,3.3),49+4*u)
    return go,dict(milo=b,mom=a)
def s3b():
    bus_stop();storm(-28);night((-.9,.9,4.5),1.15);fill((1,7,3.5),(-.8,1,4.4),130);a,b=mm(),mi();backpack(b)
    def go(t):
        a.pose(t,-.95,.9,.15,yaw=-28,lean=3,ra=(40,6),la=(8,2),head=(-4,K(t,(0,0),(1.2,6)),-8));a.face(smile=.8,open_=eye(t,.3,1.7),gx=-.4,gy=.5);b.pose(t,1.0,1.35,.15,yaw=60,head=(10,0,10));b.face(smile=.9);u=t/2.3;shoot((.5+.4*u,9.6,5.),(-.75,.9,4.75),50+5*u,roll=-2)
    return go,dict(mom=a)
def kid(): return Who('kai',.64,'classic',3)
def bed(k,t,**p): k.pose(t,-1.3,-2.55,seated(k,1.48),ll=88,rl=88,**p)
def s4a():
    ward();bed_blanket();c=wall_clock(8,0,1.3);c.location=(3.25,-3.66,6.75);cool((.2,-1,4));a,k=mm(),kid();g=bear();k.hold(g,'Torso',(0,.75,-.35));g.scale=(1.15,)*3
    def go(t):
        a.pose(t,1.35,-.2,yaw=K(t,(.0,18),(.4,6),(.9,-20)),la=(4,2),ra=(K(t,(.3,2),(.8,22)),3),head=(K(t,(.3,-4),(.9,15)),0,K(t,(.1,10),(.9,-24))));a.face(smile=K(t,(.5,.5),(1.1,-.15)),open_=eye(t,.35),gx=-.5,gy=-.6,sad=K(t,(.6,0),(1.2,.6)));bed(k,t,la=(62,-16),ra=(62,-16),head=(2,0,-20));k.face(smile=-.35,sad=.8,gx=-.4);u=t/2;shoot((.9-.3*u,12.8,4.9),(.35,-1,4.6),43+2.5*u)
    return go,dict(mom=a,kid=k)
def s4b():
    ward();bed_blanket();cool((-1.3,-2.4,3.4),1.1,en=520);k=kid();g=bear();k.hold(g,'Torso',(0,.78,-.35));g.scale=(1.15,)*3
    def go(t): bed(k,t,la=(K(t,(0,62),(.5,70)),-16),ra=(K(t,(0,62),(.5,70)),-16),head=(6,-4,-14),lean=3);k.face(smile=-.5,sad=1,gx=-.7,gy=-.5,open_=eye(t,1.0));u=t/1.9;shoot((.5,5.6,4.1),(-1.3,-2.4,3.3),55+5*u,roll=2)
    return go,dict(kid=k)
def s4c():
    ward();bed_blanket();cool((-.4,-1.6,3.6));a,k=mm(),kid();g=bear();k.hold(g,'Torso',(0,.75,-.35));g.scale=(1.15,)*3;box(1.2,-1.5,.6,1.2,1.2,1.2,mat('#3f84b8',.4),.05)
    def go(t):
        d=K(t,(0,1.),(.55,0));a.pose(t,1.2,-1.45+.25*d,seated(a,1.2)+.9*d,yaw=K(t,(0,10),(.5,40)),lean=5,ll=88*(1-d),rl=88*(1-d),la=(K(t,(.3,10),(.9,50)),16),ra=(14,2),head=(-9,0,K(t,(0,4),(.7,8))));a.face(smile=K(t,(.4,.2),(1.,.7)),open_=eye(t,.45),gx=.5,gy=.5);bed(k,t,la=(62,-16),ra=(62,-16),head=(4,0,-28));k.face(smile=K(t,(.7,-.3),(1.3,.5)),sad=K(t,(.7,.8),(1.3,.1)),gx=-.5,gy=-.5);shoot((-1.5,9.2,5.9),(.1,-1.9,3.45),47+3*t)
    return go,dict(mom=a,kid=k)
MX=1.75
def alone(lit=False,plate_=True):
    kitchen();table();chair(MX,1.15);chair(-1.55,1.15);cake(CX,CY,CZ);return candle(CX,CY,CZ+1.16)
def sit(b,t,**p): b.pose(t,MX,p.pop('y',-.05),seated(b,1.15),ll=88,rl=88,**p)
def s5a():
    _,f,l=alone();warm((1.2,.3,3.2),.95,rim=.45);fill((1.,8,2.9),(1.5,0,3.5),90);f.scale=(.001,)*3;l.data.energy=0;b=mi();p=phone('#e5352b');b.hold(p,'Right Arm',(0,.18,-1.2),(-122,0,0));p.scale=(1.15,)*3
    def go(t): sit(b,t,yaw=8,la=(62,4),ra=(122,-6),head=(-4,-5,K(t,(0,10),(1.5,20))));b.face(smile=-.75,sad=.8,gx=-.5,gy=.3,open_=eye(t,1.9));u=t/2.9;shoot((-.3+.4*u,12.4,4.3),(.5,.2,3.6),49+4*u)
    return go,dict(milo=b)
def s5b():
    hall();halls((0,0,4.6));a=mm();p=phone('#33406e');a.hold(p,'Left Arm',(0,.18,-1.2),(-124,0,0));p.scale=(1,)*3;O=[Who(n,z,'classic',i+5) for i,(n,z) in enumerate((('grandpa',1.),('teacher',1.02),('ben',.8)))]
    def go(t):
        a.pose(t,0,-.1,yaw=-10,la=(124,-4),ra=(20,2),lean=K(t,(.1,0),(.5,4)),head=(-3,4,6));a.face(smile=-.45,sad=1,gx=.3,gy=.2,open_=eye(t,.9),mouth=.0)
        for o,(x,y,w) in zip(O,((2.6,-5.2,50),(2.6,-6.5,65),(2.6,-11,60))): o.pose(t,x,y,seated(o,1.0),yaw=w,ll=88,rl=88,la=(40,0),ra=(40,0),head=(-8,0,0));o.face(smile=-.2,sad=.4)
        u=t/2;shoot((.9-.3*u,9.6,5.),(0,-.1,4.4),46+4*u,roll=-2)
    return go,dict(mom=a)
def s5c():
    _,f,l=alone();warm((.8,.3,3.1),.9,rim=.4);fill((1.,8,2.9),(1.5,0,3.5),80);f.scale=(.001,)*3;l.data.energy=0;b=mi();p=phone('#e5352b');b.hold(p,'Right Arm',(0,.18,-1.2));p.scale=(1.15,)*3
    def go(t):
        b_=K(t,(.15,122),(.75,64));sit(b,t,yaw=K(t,(.9,8),(1.8,26)),la=(62,4),ra=(b_,K(t,(.15,-6),(.75,4))),head=(K(t,(.5,-3),(1.5,-15)),K(t,(1.,0),(2.,-5)),K(t,(.9,6),(1.8,22))));p.rotation_euler=(q(-b_),0,0);b.face(smile=-.8,sad=1,gx=-.8 if t>1.2 else 0,gy=.6,open_=eye(t,.9,2.3),tear=K(t,(1.5,0.),(2.9,.65)) or None);u=t/3.1;shoot((.6-.9*u,12.,4.5),(.6-.35*u,.1,3.45),47+5*u)
    return go,dict(milo=b)
def s6a():
    lockers();cool((-.1,.8,4.2));a=mm();d=drawing(1.05);a.hold(d,'Right Arm',(0,.3,-1.3),(-86,0,0));d.scale=(1,)*3
    def go(t):
        k=K(t,(1.45,0),(2.15,1));a.pose(t,-.25,.6,yaw=-12,ra=(86-62*k,-6-8*k),la=(8,2),head=(-9+5*k,K(t,(.3,0),(1.1,5)),-14+10*k));d.scale=(max(.001,1-k*.99),)*3 if k>.55 else (1,)*3;d.rotation_euler=(q(-86+62*k),0,0);a.face(smile=K(t,(.2,.1),(1.,.6)),sad=K(t,(0,.7),(1.1,.35)),open_=eye(t,.7),gx=-.3,gy=.7 if t<1.6 else 0);u=t/2.6;shoot((1.5-.5*u,10.2,4.9),(.45,.6,4.35),44+5*u,roll=2)
    return go,dict(mom=a)
def s6b():
    hall(False);halls((0,1,4));area((1.,-6,7.6),(0,-6,3),260,'#fff0dc',2.);a=mm()
    def go(t): y=-7.5+6.2*t;a.walk(t,2.1,46,x=.1,y=y,lean=10,la=(42*math.sin(t*4.2*PI),8),ra=(-42*math.sin(t*4.2*PI),8),head=(6,0,0),calm=.3);a.face(smile=.1,sad=.6,mouth=.25);shoot((1.3,y+10.2,4.3),(.1,y,3.45),43+2*t,roll=-2,fstop=1.6)
    return go,dict(mom=a)
def s7a():
    bakery();fill((1,8,2.6),(-1.2,-1,4),150);night((-.9,-.9,4),1.1);area((1.9,-1.2,4),(-.5,3,2),260,'#ffcf85',3.5);a=mm()
    def go(t):
        kn=max(0,math.sin(t*15))*16 if .55<t<1.35 or 1.75<t<2.4 else 0;a.pose(t,-1.5,-1.2,yaw=46,lean=6,la=(76+kn,2),ra=(K(t,(0,10),(.5,24)),4),head=(4,0,-4));a.face(smile=-.2,sad=1,gx=.5,open_=eye(t,1.5));u=t/2.5;shoot((-.6+.4*u,13.4,4.2),(-.2-.35*u,-1.3,5.2),35+3*u)
    return go,dict(mom=a)
def s7b():
    s=street_glass();g,b_=sky_storm(-12.6);g.scale=(.5,.5,.62);b_.location=(4.4,1.9,.4);BOLTS.append(b_);area((3,7,7),(0,.3,4.3),560,'#ffd9a0',2.5);area((-5,7,4),(0,.3,4.3),160,'#a9c6ff',4);area((-2,-3.6,7.5),(0,.3,4.4),430,'#86aaff',2.);world('#6f8cd8',.2);a=mm()
    def go(t): kn=max(0,math.sin(t*15))*9 if t<.3 else 0;a.pose(t,0,.25,yaw=4,ra=(K(t,(.2,112+kn),(1.1,104)),8),la=(12,2),lean=5,head=(3,K(t,(.4,0),(1.3,6)),-3));a.face(smile=-.25,sad=1,open_=eye(t,.9,2.),gy=-.2);s.rotation_euler=(0,.05*math.sin(t*2.4),0);u=t/2.5;shoot((.3*u,10.6,4.8),(0,.3,4.55),47+5*u,focus=(0,.7,4.6))
    return go,dict(mom=a)
def box_in_hands(a,g): a.hold(g,'Torso',(0,1.42,.02),(0,0,0));g.scale=(.92,)*3
CAR=1.9
def street(near=False,car_=True):
    instance(crossing(near))
    for a,b_ in (((-38.5,0),None),((0,42.5,PI/2),-8.)):
        g,b=sky_storm(*a);g.scale=(TOWN,)*3;g.location=Vector(g.location)*TOWN;BOLTS.append(b)
        if b_: b.location=(b_,1.8,1)
    if not car_: return None,[]
    g,w=car();g.scale=(CAR,)*3;return g,w
def s8a():
    g,wh=street();area((3,13,9),(0,5,3),420,'#a9c2ff',4);area((-9,6,7),(0,4,3.4),240,'#ffdcae',2.5);world('#6f8cd8',.2);a=mm();b=gift();a.hold(b,'Torso',(0,2.4,.6),(0,0,0));b.scale=(1.15,)*3;hl=area((40,.8,2.6),(0,3,3),0,'#fff6e0',2.5)
    def go(t):
        y=6.6-1.5*t;a.walk(t,1.05,25,x=0,y=y,yaw=180,la=(72,-26),ra=(72,-26),lean=2,head=(K(t,(.3,-4),(.9,-13)),4,0),calm=.5);a.face(smile=.8,gy=.7);g.location=(K(t,(0,70),(2.25,33)),.6,0);hl.location.x=g.location.x-8;[setattr(q,'rotation_euler',(0,(g.location.x-70)/CAR/.69,0)) for q in wh];hl.data.energy=2600*K(t,(1.,0),(2.25,1))
        w=K(t,(0,0.),(2.25,1.));an=math.radians(112+52*w);r=12.6-1.4*w;shoot((r*math.cos(an)*1.0,y+r*math.sin(an),4.9-1.6*w),(.2+.7*w,y-.5,3.5+.3*w),33+2*w,fstop=2.)
    return go,{}
def keyed(o,path,a,b,n,ax=None):
    for k in (-1,n+1):
        v=a+(b-a)*(k/n);p=list(getattr(o,path));p[ax]=v;setattr(o,path,p);o.keyframe_insert(path,index=ax,frame=k)
    for fc in curves(o):
        for kp in fc.keyframe_points: kp.interpolation='LINEAR'
def curves(o):
    A=o.animation_data.action
    if hasattr(A,'fcurves'): return list(A.fcurves)
    return [f for l in A.layers for s in l.strips for b in s.channelbags for f in b.fcurves]
def s8b():
    g,wh=street();k=CAR;area((6*k,9*k,7*k),(10*k,0,k),1800,'#a9c2ff',5);area((9*k,5*k,2.2*k),(9*k,0,.9*k),330,'#ffdcae',2.2);world('#6f8cd8',.25);n=S.NF['8b']
    keyed(g,'location',16*k,9.5*k,n,0);g.location.y=.4;keyed(CO,'location',12.6*k,6.4*k,n,0)
    for w in wh: keyed(w,'rotation_euler',0,-4.6,n,1)
    def go(t): x=CO.location.x;shoot((x,5.2*k,1.0*k),(x+1.3*k,.74*k,1.05*k),38,roll=5,fstop=3.)
    return go,{}
def s8c():
    g,wh=street();k=CAR;area((-2*k,3*k,6*k),(8*k,0,k),940,'#a9c2ff',5);world('#6f8cd8',.22);n=S.NF['8c'];keyed(g,'location',19*k,9.5*k,n,0);g.location.y=.4;[keyed(w,'rotation_euler',0,-20,n,1) for w in wh];h=[area((0,.4+s*k,1.3*k),(-12,.4+s*k,0),2500,'#fff6e0',1.) for s in (-1,1)]
    def go(t):
        for l in h: l.location.x=g.location.x-3.7*k
        shoot((-4.2*k,.6,1.1*k),(6*k,.4,1.85*k),42,roll=-3,fstop=.4,focus=(1.5*k,.4,k))
    return go,{}
def s8d():
    street(True,False);area((-4,-9,8),(0,-1,4),170,'#ffdcae',2.5);area((3,3.5,8),(0,-1,4.3),320,'#86aaff',2.);area((-6,-7,4),(0,-1,4),70,'#8fb0ff',4);world('#6f8cd8',.2);a=mm();b=gift();box_in_hands(a,b);h=[area((9.5,-5.2+s,2.3),(0,-1.1,4.3),0,'#fffaf0',.7) for s in (-1,1)]
    def go(t):
        k=K(t,(.3,.04),(1.5,.45),(2.1,1.));[setattr(l.data,'energy',5200*k*k+60*k) for l in h]
        a.pose(t,0,-1.,0,yaw=K(t,(.3,178),(.75,212)),la=(72,-26),ra=(72,-26),head=(K(t,(.25,-12),(.55,0),(1.35,0),(1.7,-5)),K(t,(1.3,0),(1.8,5)),K(t,(.3,0),(.65,16),(1.4,14),(1.8,6))),calm=.4)
        if t<.42: a.face(smile=.8,gy=.8)
        elif t<1.38: a.face(smile=-.35,sad=1,gx=.4)
        else: a.face(smile=.6,sad=.55,open_=.1)
        shoot((4.9-.2*t,-8.9+.5*t,4.7),(.05,-1.05,4.15),49+4.5*t,roll=2)
    return go,{}
BX=(0,-2.1,.03)
def boxscene():
    street(False,False);area((3,6,7),(0,-2,.8),330,'#ffdcae',2.);area((-4,-6,6),(0,-2,.8),420,'#86aaff',2.);area((-5,5,4),(0,-2,.8),90,'#a9c2ff',3);world('#6f8cd8',.2);g=openbox(*BX,1.25);c=cake(0,0,0);c.parent=g;c.location=(0,-.05,.12);c.scale=(.66,)*3;h=cherry(0,0,0);h.scale=(.85,)*3;return g,h
def s8e():
    g,c=boxscene();c.location=(0,-2.1,-9)
    def go(t):
        u=min(1,t/.5);d=(1-u)**2;g.location=(1.6*d,-2.1,.03+3.2*d);g.rotation_euler=(1.5*d,2.6*d,1.9*d);shoot((.3+1.5*d*math.sin(t*40),6.2,1.9+.7*d),(0,-1.9,1.25+1.3*d),44,roll=28*d*math.cos(t*22),fstop=2.)
    return go,{}
def s8f():
    g,c=boxscene()
    def go(t):
        u=K(t,(0,0.),(1.05,1.));c.location=(-.75-.62*u,-.85+.45*u,.17+.03*abs(math.sin(u*9))*(1-u));c.rotation_euler=(0,u*-4.9,.3);shoot((.3,6.2-.25*t,1.9),(-.15,-1.9,1.25),44+2.2*t,fstop=1.6)
    return go,{}
def s9a():
    _,f,l=alone();warm((1.2,.3,3.1),.9,rim=.4);fill((1.,8,2.9),(1.5,0,3.5),90);f.scale=(.001,)*3;l.data.energy=0;b=mi();p=phone('#e5352b');p.location=(MX+.9,TY+.55,TZ+.15);p.rotation_euler=(q(-90),0,q(20))
    def go(t): sit(b,t,yaw=K(t,(.3,14),(.6,-6)),la=(62,2),ra=(62,2),head=(K(t,(.28,-20),(.55,8)),0,K(t,(.28,8),(.55,-26))));b.face(smile=K(t,(.3,-.7),(.8,.5)),sad=K(t,(.3,1),(.7,0)),gx=.7 if t>.35 else 0,gy=.5 if t<.3 else -.2,open_=1);shoot((.5,10.2,4.1),(1.5,.2,3.4),50+3*t)
    return go,dict(milo=b)
def s9b():
    kitchen();warm((.3,2,3),1.15);fill((1.5,11,2.2),(.3,1,2.8),330);b=mi()
    def go(t): y=-1.2+3.6*t;b.walk(t,2.5,50,x=.4,y=y,lean=12,la=(45*math.sin(t*5*PI),10),ra=(-45*math.sin(t*5*PI),10),head=(9,0,0),calm=.3);b.face(smile=.95,gy=-.4,mouth=0);shoot((1.3,y+8.6,2.9),(.35,y,2.65),47+2*t,roll=-2,fstop=1.4)
    return go,dict(milo=b)
def door(to): doorway();area((5.5,8,8.5),to,540,'#ffe2bd',2.2);area((-7,6,6),to,170,'#b9cbff',5);area((-1,-6.5,8),(0,-1,3.5),420,'#7fa6ff',2.);world('#8a9fd8',.18);fill((-1.2,9,2.4),(-.6,0,3.1),170)
def officer(): o=Who('officer',1.05,'classic',4);g=gift();box_in_hands(o,g);return o
def s9c():
    door((.2,-.8,3.5));o,b=officer(),mi()
    def go(t):
        o.pose(t,1.0,-1.7,yaw=34,la=(66,-26),ra=(66,-26),head=(K(t,(.3,-16),(.9,-9)),0,K(t,(.3,0),(.9,14))));o.face(smile=-.6,sad=1,gx=.3,gy=.7,open_=eye(t,.5,2.4));x=K(t,(0,-2.1),(.35,-1.35));b.pose(t,x,.25,yaw=-58,la=(K(t,(.3,30),(1.2,0)),4),ra=(K(t,(.3,30),(1.2,0)),4),head=(6,0,K(t,(0,10),(1.,28))));b.face(smile=K(t,(.25,.8),(1.,-.3),(2.6,-.8)),sad=K(t,(.5,0),(1.4,1)),gx=.5,gy=-.6,open_=eye(t,1.7));u=t/3.3;shoot((-.5+.5*u,13.4,4.3),(0,-.4,3.85),44+4*u)
    return go,dict(officer=o,milo=b)
def s9d():
    door((-1.2,.3,3.3));o,b=officer(),mi()
    def go(t): o.pose(t,3.6,-2.6,yaw=34,la=(66,-26),ra=(66,-26),head=(-16,0,8));o.face(smile=-.6,sad=1,gy=.8);b.pose(t,-1.1,.25,yaw=-26,head=(K(t,(.2,5),(1.6,-12)),0,K(t,(0,0),(1.5,10))),la=(0,2),ra=(0,2));b.face(smile=K(t,(0,-.5),(.8,-.95)),sad=1,gx=.4 if t<.8 else 0,gy=K(t,(.3,-.4),(1.2,.7)),open_=eye(t,.9),tear=max(.02,K(t,(.5,0.),(1.9,.9))),tear2=K(t,(1.,0.),(2.1,.7)) or None);u=t/2.2;shoot((.3,9.,3.6),(-1.02,.3,3.3),55+7*u,roll=2)
    return go,dict(milo=b)
def note(s=1.):
    def mk(): box(0,0,0,1.5*s,.03,1.15*s,mat('#fff8e6',.8),0);m=mat('#33507a',.7);txt('Save me a seat.',0,.022,.2*s,.185*s,m);txt('Love, Mom',-.0,.022,-.14*s,.17*s,m);heart(0,.022,-.4*s,.045*s)
    return grp(mk)
def s10a():
    kitchen();table();chair(MX+.5,1.15);chair(-1.55,1.15);warm((.2,1.6,2.8),.95,rim=.5);fill((1.5,8,3),(1.5,0,3.4),110);openbox(CX+.1,CY-.35,TZ+.1);c_=cake(CX+.1,CY-.4,TZ+.22);c_.scale=(.66,)*3;n=note(1.05);n.location=(CX-1.15,CY+.9,TZ+.72);n.rotation_euler=(q(14),0,q(-6));b=mi()
    def go(t): b.pose(t,MX+.5,-.05,seated(b,1.15),ll=88,rl=88,yaw=14,la=(62,2),ra=(62,2),head=(-5,0,18));b.face(smile=-.5,sad=1,gx=-.7,gy=.8,open_=eye(t,1.2),tear=.5);u=t/2.3;shoot((-.2,10.3,4.6),(.3,1.3,3.25),43+4*u,focus=(CX-.9,CY+.2,2.7),fstop=2.)
    return go,dict(milo=b)
def s10b():
    kitchen();table();chair(.95,1.15);chair(-1.2,1.15);g=cake(-1.5,CY-.1,CZ+.05);g.scale=(.72,)*3;_,f,l=candle(-1.5,CY-.1,CZ+.05+1.16*.72);warm((0,.5,3.1),.8,rim=.35);fill((0,8,2.9),(.6,0,3.4),70);n=note(.62);n.location=(-.1,CY+.45,TZ+.46);n.rotation_euler=(q(16),0,0);b=mi()
    def go(t):
        on=K(t,(.25,0.),(.6,1.));flick(f,l,t,on);l.data.energy*=1.35;b.pose(t,.95,-.05,seated(b,1.15),ll=88,rl=88,yaw=18,la=(K(t,(0,72),(.9,60)),4),ra=(60,3),head=(K(t,(.6,-4),(2.,-7)),K(t,(.8,0),(2.4,-7)),K(t,(.5,20),(1.4,34))));b.face(smile=K(t,(.8,-.5),(2.4,.3)),sad=K(t,(.8,1),(2.5,.55)),gx=-.9,gy=.1,open_=eye(t,1.5,3.1),tear=.85);u=t/3.7;shoot((.1,13.-.5*u,4.5),(-.12,.3,3.45),44+6*u)
    return go,dict(milo=b)
BUILD={k[1:]:v for k,v in list(globals().items()) if k[0]=='s' and k[1:2].isdigit()}
