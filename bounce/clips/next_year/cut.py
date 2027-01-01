"""the 60-second cut: every shot's length, camera move, bubble and the change into it. 1440 pictures, 24 a second"""
from scenes import *
def head(w,up=.55): return w.r['parts']['Head'].matrix_world@Vector((0,0,up))
def part(w,n,at=(0,0,0)): return w.r['parts'][n].matrix_world@Vector(at)
ez=lambda u:u*u*(3-2*u)
def mix(a,b,u): return tuple(x+(y-x)*u for x,y in zip(a,b))
def upd(): bpy.context.view_layer.update()
def dolly(sub,d0,d1,u,width,side=0.,up=0.,**k):
    """dolly zoom: the subject keeps its size while the world behind it stretches"""
    d=d0+(d1-d0)*ez(u);s=Vector(sub);shoot(s+Vector((side*d,d,up*d)),s+Vector(k.pop('off',(0,0,0))),24*d/width,**k)
# 1
def c1a():
    go,P=n1a()
    def f(t,u):
        go(t);upd();d=part(P['dad'],'Torso');shoot((-3.4+.9*u,23.5,3.2),(d.x*.36-.1,1,5.2),25+3*u,roll=2-1.5*u,fstop=2.5,focus=(1,3,5))
    return f,P
def c1b():
    go,P=n1b()
    def f(t,u): go(t);shoot((-.6,16,2.0),(.25,4,5.6),35+5*u,fstop=1.8,focus=(-1.5,5,5))                       # low angle
    return f,P
# 2
def c2a():
    go,P=n2a()
    def f(t,u): go(t);shoot((.9-.9*u,19-6*ez(u),5.6-.6*u),(0,0,5.0),37,roll=1.5*(1-u),fstop=1.2,focus=(0,0,4.6))      # slow push-in to the windscreen
    return f,P
def c2b():
    go,P=n2b()
    def f(t,u): go(t);shoot((.5-.5*u,9.,1.4),(0,0,.5),39+9*u,roll=-2+2*u,fstop=.9,focus=(0,0,.5))                 # extreme close-up of the clock
    return f,P
def c2c():
    go,P=n2c()
    def f(t,u): go(t);shoot((-1.2+1.2*u,13.5,5.0),(-.2,0,5.4),35+4*u,roll=-2,fstop=1.1,focus=(-2.3,0,5.6))
    return f,P
def c2d():
    go,P=n2c()
    def f(t,u):
        go(t+2.);P['milo'].pose(t,2.2,.1,seated(P['milo'],2.2),yaw=-4,ll=80,rl=80,la=(118,-22),ra=(30,10),head=(4+5*math.sin(t*15),-7,2));P['milo'].face(smile=1.1,open_=.1);upd();m=head(P['milo'],.5);d=head(P['dad'],1.0)
        shoot((.9-.3*u,8.2,5.9),mix(d+Vector((.5,0,0)),m,ez(min(1,max(0,(u-.18)/.5)))),52+14*ez(u),roll=-3,fstop=.28,focus=mix(d,m+Vector((0,.5,0)),ez(min(1,max(0,(u-.18)/.5)))))           # the focus slides from Dad's party hat to Milo laughing
    return f,P
# 3
def c3a():
    go,P=n3a()
    def f(t,u): go(.3+t);shoot((20-5*u,70,13),(0,0,13),29+2.5*u,roll=-1,fstop=16)
    return f,P
def c3b():
    go,P=n3a()
    def f(t,u):
        go(.5+t);x=10-7*(.5+t);shoot((x,7.,60-4*u),(x-1.5,3.4,0),40+4*u,roll=78+5*u,fstop=16)                          # straight down on the car
    return f,P
def c3c():
    go,P=n3b()
    def f(t,u): go(t*.8);upd();d=head(P['dad'],.35);dolly(d,22,7.5,u,8.6-1.4*u,side=.10,up=.02,roll=4+9*u,fstop=1.2)           # dolly zoom + dutch angle
    return f,P
def c3d():
    go,P=n3b()
    def f(t,u):
        go(.9+t);a=P['dad'];e=ez(min(1,t/.22));a.pose(t,-2.0+.5*e,0,seated(a,1.7),yaw=-14-10*e,ll=80,rl=80,la=(40+52*e,-6),ra=(66,42),head=(0,4,-30));upd();h=part(a,'Left Arm',(0,0,-1.1));m=part(P['milo'],'Torso',(0,.5,.3))
        shoot((1.3,10.5,5.6),(mix(h,m,.62)[0]+.35,mix(h,m,.62)[1],mix(h,m,.62)[2]+.45),39+5*u,roll=-7,fstop=.9,focus=h)                                                    # extreme close-up: his arm across Milo
    return f,P
def c3e():
    go,P=n3c()
    def f(t,u): go(t);sc.camera.data.shift_y=-.36*ez(min(1,max(0,(t-1.0)/1.0)))
    return f,P                                                                # the crash, exactly as the user approved it
def c3f():
    go,P=n3d();return (lambda t,u:go(t)),P
# 4
HITW=.5
def c4a():
    """the car comes down and hits the water: a wall of water jumps up all round it, rings roll out, it bobs up again"""
    night_sky();moon(-66,-250,70,15);city(-260,-240,240,0);yw=q(-24);cy,sy=math.cos(yw),math.sin(yw)
    def plunge(gx,gy,t,np):
        a=t-HITW;lx,ly=gx*cy+gy*sy,-gx*sy+gy*cy;th=np.arctan2(ly,lx)
        if a<=0: return 0*gx,0*gx
        d=np.hypot(lx/1.9,ly);jag=.80+.13*np.sin(th*5+1)+.10*np.sin(th*13.3+d*1.4)+.09*np.sin(th*29-d*2.3)+.07*np.sin(th*47+a*9);rr=3.6+6.*a**.8;env=min(1,a/.10)*math.exp(-max(0,a-.10)/.30)
        h=5.6*env*jag*np.exp(-((d-rr)/(.55+.9*a))**2);h=h-2.2*math.exp(-a/.28)*np.exp(-(d/3.4)**2);D=np.hypot(gx,gy);fr=6+15*a
        h=h+.55*math.exp(-a/1.6)*np.sin(1.15*(D-fr))*np.exp(-((D-fr+3)/5.5)**2);wh=(.42+.34*np.sin(th*17+d*3.1)*np.sin(th*31-d*2.)+.25*jag)*np.exp(-((d-rr)/(.9+1.2*a))**2)*min(1,a/.05)*math.exp(-a/1.5)+.95*np.exp(-np.clip(d-3.2,0,None)/2.2)*min(1,a/.1)*(.65+.35*jag)+.35*np.exp(-((D-fr)/1.4)**2);return h,np.clip(wh,0,1.1)
    water(0,see=.10,scale=.3,bump=.34,sheet=(-34,34,-30,24,plunge));far();g,w=car(0,0,30,yaw=-24);A0=set(sc.objects);lit((0,0,3),4.6);KL=[(l,l.data.energy) for l in set(sc.objects)-A0 if l.type=='LIGHT'];splash(0,0,7.5,3.9,HITW-.02,2300,25.,25.);splash(0,0,5.5,2.8,HITW+.04,1500,19.,23.,seed=9);splash(0,0,9.,5.,HITW+.02,1200,13.,21.,seed=12);L0=set(sc.objects);pool(-9,9,15,9,'#2fbfc8',.9);pool(-7,7,6,4,'#b8fff4',.9,.09);gl=[o for o in sc.objects if o not in L0];beams=[o for o in g.children_recursive if o.type=='MESH' and o.data.materials and o.data.materials[0].name.startswith('ray')]
    lamps=[o for o in g.children_recursive if o.type=='MESH' and abs(o.location.x+3.9)<.15 and not o.name.startswith('ray') and any(m and m.use_nodes and m.node_tree.nodes.get('Principled BSDF') and m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value>.3 for m in o.data.materials)];assert len(lamps) in (2,4),len(lamps)
    for l in sc.objects:
        if l.type=='LIGHT' and l.data.energy>50000: l.visible_glossy=False          # the big sky light mirrored in the paint made the car look pale
    def f(t,u):
        a=t-HITW
        for l,e_ in KL: l.data.energy=e_*(.10+.90*ez(min(1,max(0,(t-.06)/.34))))             # the car falls in past these lights: keep them low until it is under them
        k=1 if a<=0 else math.exp(-a/.42);z=-1.2-46*a+4*a*a if a<=0 else -4.1-4.6*math.exp(-a/.5)*math.sin(min(PI,7.2*a+.0))*1.1+2.9*math.exp(-a/.16);g.location=(0,0,z);p=-30 if a<=0 else -7-23*math.exp(-a/.45)*math.cos(4.2*a)
        g.rotation_euler=(q(-4+10*min(1,max(0,-a*2))),q(p),yw)
        for o in gl: o.hide_render=a<.15
        for o in beams+lamps: o.hide_render=a>-.02
        j=.75*math.exp(-5*a) if a>0 else 0;zz=max(3.5,z*.8+2);shoot((-15+2.5*u,41,5.2+j*math.sin(83*t)),(-1.3+j*.6*math.cos(71*t),0,zz+2.2+j*math.cos(64*t)),29+3*ez(u),roll=2+1.5*j*math.sin(50*t),fstop=7)
    return f,{}
def c4b():
    go,P=n6c()
    def f(t,u): go(t);shoot((3-3*u,34-9*ez(u),15-3*u),(0,0,1.2),35+2*u,fstop=8)
    return f,P
# 5
def c5a():
    sunk();a,b=dad(2,.98),mi();hurt(a);belt(a,1);lit((2.5,4,2),1.5)
    def f(t,u):
        k=K(t,(.25,0.),(1.7,1.));a.pose(t,.55,1.75+.10*k,-2.5,yaw=-8-16*k,lean=8+3*k,la=(122+4*k,-14-6*k),ra=(112,-2),head=(4,0,-10));a.face(smile=-.4,sad=1,gx=.8);b.pose(t,2.0+2.3*k,2.9+2.1*k,-1.6+1.35*math.sin(PI*k)-.15*k,yaw=10+14*k,lean=-4,roll=-9*math.sin(PI*k),la=(112-60*k,26),ra=(104-40*k,18),head=(9,0,4),ll=14*math.sin(t*6),rl=-14*math.sin(t*6));b.face(smile=-.7,sad=1,mouth=.5,gx=-.8)
        shoot((3.2-1.2*u,17.5,2.6),(1.9+.3*u,3,1.9),36+4*u,roll=-2.5+2*u,fstop=2.2,focus=(2.5,4,1.6))
    return f,dict(milo=b,dad=a)
def c5b():
    go,P=n5a();hurt(P['dad'])
    def f(t,u): go(t);shoot((2.2-.6*u,18,2.0),(2.3,3,1.9),37+4*u,roll=2,fstop=1.8,focus=(3.6,4.5,1.6))
    return f,P
def c5c():
    night_sky();city(-260,-240,240,0);water(0,see=.45,scale=.3,bump=.26,rip=((0,0,2.,1.4,.35,0),));far(-120);a=dad(2,.98);hurt(a);belt(a,1);lit((1.,2,3),1.25);gm,st=mat(GREEN,.16),mat('#8a5a3c',.7,0,'cloth')
    box(0,-1.35,2.3,3.9,.8,4.6,st,.12);box(0,-1.25,5.3,1.9,.6,1.3,st,.1);box(0,-.6,7.1,11,4.6,.5,gm,.12);[box(x,-2.2,3.6,.5,.5,7.2,gm,.05) for x in (-4.3,4.3)];box(0,-2.5,1.4,11,.5,2.8,gm,.08);fizz(0,1.4,2.6,1.2,60,size=.06)
    def f(t,u):
        on=t<1.0;j=(math.sin(t*25)+.6*math.sin(t*41))*(.35+.65*max(0,math.sin(t*6)))*on;e=ez(min(1,max(0,(u-.52)/.24)));a.pose(t,0,0,-1.55,yaw=2,lean=4+2.5*j*.4,la=(40+6*j,-9-27*e),ra=(30,6),head=(20-18*e,-5,6-8*e));upd();c=part(a,'Torso',(-.78,.64,-.86));h=head(a,.5)
        aim=mix(c+Vector((.12,0,.30)),h-Vector((0,0,.55)),e);a.face(smile=-.55+.95*e,sad=1,gx=-.1,gy=.7*(1-e),open_=1);shoot((aim[0]+1.2-.9*e,aim[1]+8.,aim[2]+1.9-1.7*e),aim,98-34*e+4*u,roll=5-5*e,fstop=.4,focus=mix(c,h+Vector((0,.5,0)),e))           # the belt that won't open, then up to his smile
    return f,dict(dad=a)
def c5d():
    go,P=n5b();hurt(P['dad'])
    def f(t,u): go(t);shoot((.5-.3*u,13.6-3*ez(u),2.5),(.6,2,2.1),48+2*u,fstop=.9,focus=(.55,2.4,2.4))               # very slow push-in
    return f,P
# 6
def c6a():
    night_sky();water(0,see=.45,scale=.3,bump=.26,rip=((0,0,2.4,1.9,.5,0),));b=mi();foam(0,0,3.0,2.5,.45,.45,sc_=2.6);fizz(0,0,2.4,2.,50,size=.05);area((6,5,16),(0,0,0),1500,'#8fb0ff',4);area((-5,-6,12),(0,0,0),700,'#ffdcae',3);sink(-5,-8,.55);dull()
    def f(t,u):
        b.pose(t,0,0,-2.1+.08*math.sin(t*2),yaw=14*u,lean=-22,roll=3*math.sin(t*1.6),la=(74+10*math.sin(t*3),44),ra=(74-10*math.sin(t*3),44),head=(38,0,0));b.face(smile=-.6,sad=1,gy=.7,tear=.5);shoot((0,3.2,25-4*u),(0,.1,.6),41+4*u,roll=-8+9*u,fstop=4)            # overhead: alone in the dark
    return f,dict(milo=b)
def c6b():
    go,P=n6a();return (lambda t,u:go(t+.55)),P
def c6c():
    go,P=n6b()
    def f(t,u): go(t);shoot((2.2-1.2*u,21,8.6),(-.1,0,7.9),44+5*u,roll=-1.5,fstop=2.,focus=(-.4,1.4,7))
    return f,P
def c6d():
    deck();L0=set(sc.objects);sink(-7.5,-24,1.3);S_=[o for o in sc.objects if o not in L0];b=mi();blanket(b);lit((0,1,7),1.3)
    def f(t,u):
        fl=1. if t<.45 else (.25 if int(t*13)%3==0 else .9) if t<1.05 else 0
        for o in S_: o.hide_render=fl<.1 or (fl<.5)
        e=ez(min(1,max(0,(u-.1)/.35)));b.pose(t,2.2,2.0,DECK,yaw=150,head=(2,0,14));b.face();shoot((5.5-.5*u,25,25),(-3.0,-9,2.0),31+2.5*u,fstop=.9,focus=mix((2.2,2,7),(-7.5,-24,0),e))                # the focus leaves Milo and finds the lights, and they go out
    return f,dict(milo=b)
# 7
def teardrop(b,ang,z0):
    """a real drop of water: swells at the eye, runs down the cheek leaving a wet line, hangs at the chin, then falls"""
    h=b.r['parts']['Head'];dg=bpy.context.evaluated_depsgraph_get();hh=h.evaluated_get(dg);d=Vector((math.sin(q(ang)),math.cos(q(ang)),0));P=[]
    for k in range(25):
        z=z0+(-.575-z0)*k/24;w=q(ang+3.2*math.sin(k*.5)*(k/24));d=Vector((math.sin(w),math.cos(w),0));ok,p,n,_=hh.ray_cast(Vector((0,0,z))+d*5,-d);P.append((p.copy(),n.copy()) if ok else P[-1])
    g=mat('#e4f3ff',.03);n=g.node_tree.nodes['Principled BSDF'];n.inputs['Transmission Weight'].default_value=.62;n.inputs['IOR'].default_value=1.33;n.inputs['Emission Color'].default_value=rgb('#bfe4ff');n.inputs['Emission Strength'].default_value=.22
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,radius=1);o=bpy.context.object;o.data.materials.clear();o.data.materials.append(g)
    for v in o.data.vertices:
        if v.co.z>0: f=1-.78*v.co.z**1.5;v.co.x*=f;v.co.y*=f;v.co.z*=1.65                                       # round below, pointed on top
    for f in o.data.polygons: f.use_smooth=True
    o.name='drop_tear';o.visible_shadow=False;M=len(P);V=[];F=[]
    t_=bpy.data.meshes.new('strand_wet');t_.from_pydata([(0,0,0)]*(M*5),[],[(a*5+c,a*5+c+1,a*5+c+6,a*5+c+5) for a in range(M-1) for c in range(4)]);w_=bpy.data.objects.new('strand_wet',t_);sc.collection.objects.link(w_);t_.materials.append(g);w_.visible_shadow=False
    for f in t_.polygons: f.use_smooth=True
    def go(t,t0,t1,t2,r=.062):
        """t0 it starts to run, t1 it reaches the chin, t2 it lets go"""
        upd();m=h.matrix_world;k=m.to_scale().x;s_=K(t,(0,.0),(t0,.07),(t0+.35*(t1-t0),.30),(t0+.55*(t1-t0),.38),(t1,1.));x=s_*(M-1);a=min(M-2,int(x));u=x-a;p=P[a][0].lerp(P[a+1][0],u);n=P[a][1].lerp(P[a+1][1],u);grow=K(t,(0,.25),(t0,1.),(t1,1.12),(t2,1.35));R=r*k*grow
        rest=m@(p+n*r*.25);c=rest-Vector((0,0,R*.55*(s_>.97)))
        if t>=t2: e=t-t2;c=m@(P[-1][0]+P[-1][1]*r*.3)+Vector((0,min(.18,.05+1.6*e),-(R*.55+.10*e+1.15*e*e)))                                # falling in slow motion
        o.location=c;st=1+.25*max(0,min(1,(t-t1)/max(.01,t2-t1)))*(t<t2);o.scale=(R/st**.5,R*(.72 if t<t1 else 1)/st**.5,R*st)
        C=[]
        for a_ in range(M):
            on=max(0.,min(1.,(x-a_)/1.5));pp,nn=P[a_];side=nn.cross(Vector((0,0,1))).normalized();wd=.017*on*(.8+.2*math.sin(a_*1.7))
            for c_ in (-2,-1,0,1,2): v=m@(pp+side*wd*c_/2+nn*(.002+.010*on*(1-(c_/2)**2)));C+=[*v]
        t_.vertices.foreach_set('co',C);t_.update();return c
    return go
def c7a():
    deck(False,SHOW[:4]);b=mi();blanket(b,neck=True);area((-.2,-10,18),(-.5,1,7),2200,'#ffb48f',3.);b.pose(0,-.5,3.3,DECK,yaw=0);upd();h=b.r['parts']['Head'];tear=teardrop(b,TA,TZ);c0=head(b,0);FL=[area(tuple(c0+Vector(v)),tuple(c0),1,c,1.6) for v,c in (((-4,5,4),'#ffd9a0'),((4,5,3),'#ff8fb4'),((-3,5,5),'#8fd8ff'))]
    for l in FL: l.visible_glossy=False
    L0=set(sc.objects);lit((-.5,1.5,7),.8)
    for l in set(sc.objects)-L0: l.visible_glossy=False
    def f(t,u):
        for i,(l,T) in enumerate(zip(FL,((0.,2.4),(.9,3.2),(1.7,)))): l.data.energy=260*sum((min(1,(t-a)/.06)*math.exp(-(t-a)/.55)) if t>=a else 0 for a in T)+1           # fireworks lighting up his face
        b.pose(t,-.5,3.3,DECK,yaw=-6,lean=12,la=(30,6),ra=(30,6),head=(4-3*u,0,-3));b.face(smile=-.55,sad=1,gy=.5,open_=K(t,(.25,1.),(.42,.15),(.6,.15),(.85,.9)))
        c=tear(t,.75,2.45,2.95);hd=head(b,-.12);e=K(t,(2.9,0.),(3.7,1.));aim=hd+Vector((.0,0,-.10-.20*ez(e)));shoot(aim+Vector((1.5-.6*u,6.6-.7*u,.15-.35*u)),aim,92+12*u,roll=-2.5+2.5*u,fstop=.55,focus=c)          # close-up: his tear runs down and falls
    return f,dict(milo=b)
TA,TZ=-31,.06
def c7d():
    deck(True,SHOW);o,b=cop(),mi();blanket(b);lit((-.5,1.5,7),1.0);area((0,40,30),(0,0,5),7000,'#ffb0c8',10);area((-30,-60,60),(0,0,4),60000,'#ffc98a',14)
    def f(t,u):
        o.pose(t,-4.0,.2,DECK,yaw=18,head=(4,0,-6));o.face(sad=.9,smile=-.1,gx=.6,gy=-.5);b.pose(t,-.2,3.3,DECK,yaw=-4,lean=9,la=(30,6),ra=(30,6),head=(17,0,-3));b.face(smile=-.45,sad=.9,gy=.8,open_=eye(t,1.9));shoot((-.9,24-3*u,7.7),(-.9,2.2,8.5),43+4*u,fstop=2.6,focus=(-.5,3.3,7.5))        # midnight: he talks to Dad under the fireworks
    return f,dict(milo=b)
def c7b():
    go,P=n7c()
    def f(t,u): go(t);P['milo'].face(smile=-.5,sad=1,gy=.6,tear=.35+.3*u,open_=eye(t,.7));upd();h=head(P['milo'],.62);shoot((h.x-.5+.3*u,h.y+8.6,h.z-.1),h-Vector((0,0,.42)),70+7*u,fstop=.5,focus=h+Vector((0,.5,0)))     # extreme close-up, waiting
    return f,P
def c7c():
    go,P=n7c()
    def f(t,u): go(t+.5);shoot((-1.6+.5*u,16,7.5),(-.5,3,7.95),47+6*u,roll=2-2*u,fstop=1.3,focus=(-.5,4.4,7.6))
    return f,P
# 8
def c8a():
    go,P=n8a()
    for x,y,z,rr,c,sd in ((-7,-9,62,15,'#ffd24a',2),(9,6,70,15,'#ff5d8f',1),(-4,15,66,12,'#5fd0ff',3)): burst(x,y,z,rr,c,seed=sd)
    def f(t,u): go(t);shoot((.5,3.2-.5*u,8.6-1.1*u),(0,.1,.8),37+4*u,roll=-14+9*u,fstop=2.,focus=(0,0,.9))                # overhead: the hat comes up, fireworks mirrored round it
    return f,P
def c8b():
    go,P=n8b();o,b=P['officer'],P['milo']
    def f(t,u):
        go(t);e=K(t,(.15,0.),(1.25,1.));o.pose(t,2.1,-1.2,DECK,yaw=22,la=(0,2),ra=(158-84*e,8-38*e),head=(-8-6*e,0,6));upd();m=head(b,-.6);dolly(m,30,13,u,9.4-.9*u,side=.02,up=.01,off=(.75,0,.1),fstop=1.6,focus=m)
    return f,P
def c8c():
    deck(True);o,b=cop(),mi();blanket(b);h=phat(1.);b.hold(h,'Torso',(0,1.15,-1.05),(0,0,0));h.scale=(1.15,)*3;lit((-.5,1.5,7),1.0);area((0,40,30),(0,0,5),8000,'#ffcf90',10);area((-20,-60,60),(0,0,4),50000,'#ffc98a',14);B_=burst(0,-178,104,40,'#ffd24a',seed=7,drop=7,n=120)
    def f(t,u):
        o.pose(t,2.6,-.8,DECK,yaw=14,head=(-12,0,8));o.face(sad=1,smile=0,open_=.1);b.pose(t,-.9,1.6,DECK,yaw=-4,la=(52,-26),ra=(52,-26),head=(5,0,0));b.face(smile=-.35,sad=1,open_=.1,tear=.8);k=1-(1-min(1,t/.7))**3
        for x in [B_,*B_.children]: pass
        B_.scale=(.15+.85*k+.05*t,)*3;B_.location.z=104-3*t;B_.hide_render=False;e=ez(u);shoot((-1-4*e,30+56*e,8.5+1.5*e),(-.6-1.5*e,0,10+15*e),34-4*e,fstop=12)                                # slow pull back into the last wide shot
    return f,dict(milo=b)
M,Dd=lambda w,a,b:('milo',w,a,b),lambda w,a,b:('dad',w,a,b)
#  shot, pictures, bubble, how we cut into it, drawn pictures a second
CUT=[('1a',72,M("Dad! We're gonna miss midnight!",.45,2.75),'shake',12),('1b',72,Dd('Then see you next year!',.35,2.7),'',8),
('2a',72,M('You make that joke every year.',.5,2.75),'whip',8),('2b',30,None,'',8),('2c',60,Dd('And you laugh every year.',.25,2.3),'',8),('2d',30,None,'',12),
('3a',32,None,'light',12),('3b',24,None,'',12),('3c',32,Dd('Hold on!',.35,1.3),'',24),('3d',12,None,'',24),('3e',53,None,'flash',24),('3f',41,None,'',24),
('4a',60,None,'',24),('4b',36,None,'',8),
('5a',54,None,'',12),('5b',44,M('Now you!',.25,1.8),'',8),('5c',40,None,'',12),('5d',96,Dd('See you next year, buddy.',.6,3.4),'',8),
('6a',38,None,'dark',8),('6b',84,None,'',12),('6c',48,None,'',8),('6d',40,None,'',12),
('7a',90,None,'light',24),('7d',60,M("Dad, it's next year.",.3,2.3),'',12),('7b',32,None,'',8),('7c',54,M('You can stop joking now.',.25,2.1),'',8),
('8a',36,None,'',8),('8b',44,None,'',12),('8c',54,None,'',12)]
ORDER=[c[0] for c in CUT];NF={c[0]:c[1] for c in CUT};BUB={c[0]:c[2] for c in CUT};INTO={c[0]:c[3] for c in CUT};RATE={c[0]:c[4] for c in CUT};START={};_n=0
for c in CUT: START[c[0]]=_n;_n+=c[1]
TOTAL=_n
def shots(s): return sorted(set(range(0,NF[s],24//RATE[s]))|{NF[s]-1})
SHOT={k[1:]:v for k,v in list(globals().items()) if k[0]=='c' and k[1:2].isdigit()}
if __name__=='__main__': assert TOTAL==1440 and set(SHOT)==set(ORDER),(TOTAL,set(SHOT)^set(ORDER));print('ok',len(CUT),'shots, pictures to draw',sum(len(shots(s)) for s in ORDER))
