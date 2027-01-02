"""The crash on screen. Car, Dad's loose body and everything flying about follow the physics in crash.npz; the cabin gets more wrecked with every hit."""
from track import *
D=dict(np.load(HD+'/crash.npz'));TM=dict(h1=.80,h2=1.17,h3=1.60,h4=2.68,new=False);FP=float(D['fps']);C=float(D['S']);ZC_=float(D['ZC']);NL=len(D['L']);SZ=.41;HIP=(.80,-.66,.80)
ez=lambda u:u*u*(3-2*u);cl=lambda v:max(0.,min(1.,v))
def lerp(a,t):
    f=min(max(t*FP,0),NL-1.001);k=int(f);u=f-k;return a[k]*(1-u)+a[k+1]*u
def frame(t):
    q_=D['Q'];f=min(max(t*FP,0),NL-1.001);k=int(f);a,b=Quaternion(q_[k].tolist()),Quaternion(q_[k+1].tolist());return Vector(lerp(D['L'],t).tolist()),a.slerp(b,f-k)
def dents(g,stages,seed=5,fine=.11):
    """real dents, one shape per hit, so the car gets worse step by step. stages: [(centre, push, reach), ...] per hit, in the car's own space"""
    upd_();dg=bpy.context.evaluated_depsgraph_get();I=g.matrix_world.inverted();K=[[] for _ in stages];TODO=[]
    for o in list(g.children_recursive):
        if o.type!='MESH' or not o.data.materials or o.name.startswith('ray') or (o.parent and o.parent!=g) or o.hide_render: continue
        M=I@o.matrix_world;B=[M@Vector(c) for c in o.bound_box];lo=[min(b[i] for b in B) for i in range(3)];hi=[max(b[i] for b in B) for i in range(3)]
        near=[[h for h in H if all(lo[i]-h[2][i]*1.4<h[0][i]<hi[i]+h[2][i]*1.4 for i in range(3))] for H in stages];al=sum(near,[])
        if not al: continue
        TODO.append((o,M,near,al,bpy.data.meshes.new_from_object(o.evaluated_get(dg))))
    for o,M,near,al,me in TODO:
        b=bmesh.new();b.from_mesh(me);bmesh.ops.triangulate(b,faces=b.faces[:])
        for _ in range(6):
            E_=[e for e in b.edges if (M@e.verts[0].co-M@e.verts[1].co).length>fine*1.5 and any(sum(((((M@e.verts[0].co).lerp(M@e.verts[1].co,k/4))[i]-h[0][i])/(h[2][i]*1.5))**2 for i in range(3))<1 for h in al for k in range(5))]
            if not E_ or len(b.verts)>7000: break
            bmesh.ops.subdivide_edges(b,edges=E_,cuts=1,use_grid_fill=False);bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>3])
        b.to_mesh(me);b.free();o.modifiers.clear();o.data=me;o.shape_key_add(name='whole');Mi=M.inverted()
        for si,H in enumerate(near):
            if not H: continue
            k=o.shape_key_add(name=f'hit{si}');K[si].append(k)
            for v in me.vertices:
                p=M@v.co;s=Vector()
                for c,d,r in H:
                    w=math.exp(-sum(((p[i]-c[i])/r[i])**2 for i in range(3)))
                    if w>.02: n=NZ.noise(Vector((p.x*1.7,p.y*1.7,p.z*1.9))+Vector((seed+si,)*3));c2=abs(NZ.noise(Vector((p.x*3.4,p.y*2.6,p.z*3.3))));s+=Vector(d)*w*(1+.6*n-.6*c2)+Vector((.10*n,.06*c2,.08*c2))*w
                k.data[v.index].co=Mi@(p+s) if s.length>1e-4 else v.co
    return K
def upd_(): bpy.context.view_layer.update()
HITS=[(.80,[((3.7,-1.55,1.5),(-.10,.42,-.10),(1.0,.8,.7)),((4.06,-.9,1.95),(.05,.0,-.28),(.6,.9,.4))]),
(1.17,[((-3.3,-1.5,1.1),(.34,.38,-.06),(1.0,.8,.7)),((-.3,-1.72,1.1),(0,.14,.02),(.9,.5,.6)),((.3,-1.1,2.3),(.05,.16,-.12),(.8,.5,.5))]),
(1.60,[((2.9,1.6,1.3),(-.05,-.42,0),(1.2,.8,.7)),((.6,1.7,1.0),(0,-.20,0),(1.0,.5,.6)),((1.4,1.2,2.3),(0,-.22,-.16),(.9,.6,.5))]),
(2.68,[((.35,.42,2.46),(.02,0,-.40),(.95,.72,.7)),((-.7,.5,2.0),(.16,0,-.26),(.7,.8,.5)),((-.85,.75,1.36),(.20,-.05,-.16),(.5,.6,.35)),((1.7,-.2,2.45),(0,0,-.20),(.7,.9,.5)),((-2.2,.3,1.6),(.10,0,-.20),(1.1,1.0,.5))])]
def use2(off=(30.31,-1.917,0)):
    """switches to the harder crash (crash2.npz): one unbroken movement that starts where the hit between the two cars (hit.npz) ends"""
    global NL
    N=dict(np.load(HD+'/crash2.npz'));N['L']=N['L']+np.array(off,'f4');N['scrape'][:,1:3]+=np.array(off[:2],'f4');D.clear();D.update(N);NL=len(D['L']);h=[float(v) for v in D['hits']];TM.update(h1=h[0],h2=h[1],h3=h[2],h4=h[3],new=True);old=[c for _,c in HITS]
    nose=[((-4.05,-1.35,.95),(.62,.34,-.10),(1.0,.9,.75)),((-3.5,-.9,1.35),(.10,.06,.16),(.7,.8,.4))];tail=[((2.3,-1.75,1.0),(.02,.34,.0),(1.3,.6,.7))]                  # the two places the orange car hit him
    HITS[:]=[(-.60,nose),(-.40,tail)]+list(zip(h,old))
def hurt(g):
    """the orange car after the hit: back wing smashed in by Dad's nose, its own front corner crushed by the second slap"""
    return dents(g,[[((2.1,-1.7,1.05),(-.05,.72,-.05),(1.25,.8,.75)),((2.9,-1.3,1.7),(-.10,.20,-.26),(1.0,.8,.45))],[((-4.0,-1.45,1.0),(.60,.34,-.08),(1.0,.9,.75)),((-3.4,-.8,1.35),(.06,.04,.20),(.8,.9,.4))]],seed=11)
def rig(w,g):
    """straps Dad into the seat: hips fixed, chest, head, arms and legs each on their own joint"""
    w.r['root'].parent=g;w.r['root'].scale=(SZ,)*3;w.r['root'].location=Vector(HIP)-Vector((0,0,2*SZ));w.r['root'].rotation_mode='QUATERNION';w.r['root'].rotation_quaternion=Quaternion((0,0,1),PI/2)
    for j in w.r['joints'].values(): j.rotation_mode='QUATERNION'
    Z=Vector((0,0,1));b=lambda d:Vector((d[1],-d[0],d[2])).normalized()
    def at(t):
        J=w.r['joints'];T=Z.rotation_difference(b(lerp(D['d_chest'],t)));J['Torso'].rotation_quaternion=T;J['Torso'].location=Vector((0,0,2))+T@Vector((0,0,1));Ti=T.inverted();h=Z.rotation_difference(b(lerp(D['d_head'],t)));J['Head'].rotation_quaternion=Ti@h
        for n,k in (('Left Arm','la'),('Right Arm','ra'),('Left Leg','ll'),('Right Leg','rl')): J[n].rotation_quaternion=Ti@(-Z).rotation_difference(b(lerp(D['d_'+k],t)))
    def hang(chest=(0,0,1),turn=0,nod=0,tilt=0,la=(0,0,1),ra=(0,0,1),ll=(-1,0,.05),rl=(-1,0,.05)):
        """posed by hand, in the car's own space: turn = head towards his window, nod, tilt"""
        J=w.r['joints'];T=Z.rotation_difference(b(chest));J['Torso'].rotation_quaternion=T;J['Torso'].location=Vector((0,0,2))+T@Vector((0,0,1));Ti=T.inverted();J['Head'].rotation_quaternion=Euler((q(-nod),q(tilt),q(turn))).to_quaternion()
        for n,d in (('Left Arm',la),('Right Arm',ra),('Left Leg',ll),('Right Leg',rl)): J[n].rotation_quaternion=Ti@(-Z).rotation_difference(b(d))
    w.hang=hang;return at
def harness(w):
    """five-point belt"""
    m=mat('#e0322e',.6,0,'cloth');st=mat('#c9d0dc',.2)
    def mk(): [box(s*.44,.53,.30,.24,.05,1.36,m,0) for s in (-1,1)];box(0,.53,-.62,2.03,.05,.24,m,0);[box(s*.44,.02,1.015,.24,1.06,.05,m,0) for s in (-1,1)];cyl(0,.57,-.50,.20,.10,st,.02,(PI/2,0,0));[box(s*.44,.57,-.02,.34,.05,.14,st,.01) for s in (-1,1)]
    g=grp(mk);g.parent=w.r['parts']['Torso'];g.scale=(1,1,1);return g
def photo():
    f='/dev/shm/kl/skin/milo_photo.png'
    if not os.path.exists(f):
        im=Image.new('RGB',(400,480),'#fbf7ec');d=ImageDraw.Draw(im);d.rectangle((26,26,374,374),fill='#7ec3f0');d.rectangle((26,290,374,374),fill='#57b85a');d.rectangle((110,250,290,374),fill='#e0322e');[d.rectangle((x,254,x+52,350),fill='#f5cd30') for x in (50,298)];d.rounded_rectangle((130,110,270,252),22,fill='#f5cd30')
        for i,c in enumerate(('#e0322e','#ffd23a','#1f49c8','#e0322e')): d.rectangle((128+i*36,82,164+i*36,122),fill=c)
        d.rectangle((120,118,300,130),fill='#2f8f5b');d.rectangle((150,62,250,72),fill='#1f49c8');d.rectangle((196,66,204,86),fill='#14171f');d.ellipse((152,166,161,175),fill='#111');d.ellipse((240,162,249,171),fill='#111');d.line((150,206,250,200),fill='#111',width=9);g=LV.word('GO DAD!',54,'#1f49c8');im.paste(g,(200-g.width//2,392),g);im.save(f)
    def mk():
        me=bpy.data.meshes.new('ph');me.from_pydata([(-.5,0,-.6),(.5,0,-.6),(.5,0,.6),(-.5,0,.6)],[],[(0,1,2,3)]);u=me.uv_layers.new();[setattr(u.data[i],'uv',v) for i,v in enumerate(((1,0),(0,0),(0,1),(1,1)))];o=bpy.data.objects.new('ph',me);sc.collection.objects.link(o);me.materials.append(skin(f,.2,.5,.18))
    return grp(mk)
class Flip:
    """Dad's car with Dad in it, at any moment of the crash"""
    def __init__(s,light=1.,beams=False):
        s.g,s.w,s.p=racer('dad',beams=beams,lights=True);g=s.g;g.rotation_mode='QUATERNION';g.scale=(C,)*3;wh=s.p['wheel'];wh.location=(.12,-.66,1.36);o=beam((.12,-.66,1.36),(-.9,-.66,1.2),.07,.07,mat('#5b6472',.3),0);o.parent=g
        s.dad=racer_dad(1.);s.pose=rig(s.dad,g);harness(s.dad);s.face=lambda t:s.dad.face(smile=-.55,sad=1,mouth=.55) if t>.05 else s.dad.face(smile=.2)
        f=lambda p:Vector((-1.47+(p.z-1.475)/.96*1.50-.03,p.y,p.z+.035));s.c1=[s.own(cracks([(0,-.35,1.95)],(0,1,0),(0,0,1),0,.85,11,.012,3,lambda y,z:abs(y)<1.05 and 1.52<z<2.36,f)),s.own(cracks([(0,.55,1.75)],(0,1,0),(0,0,1),0,.9,10,.012,8,lambda y,z:abs(y)<1.05 and 1.52<z<2.36,f))]
        s.side=[o for o in g.children if o.type=='MESH' and len(o.data.vertices)==55 and o.data.materials[0] in ST.GL]
        s.wires=[s.own(bars([((0,0,-k*.11),(.02*math.sin(k*2.+i),.02*math.cos(k*1.7),-(k+1)*.11),.022) for k in range(4)],mat(c,.5))) for i,c in enumerate(('#e0322e','#ffd23a','#39a9ee','#14171f'))]
        s.ph=photo();s.ph.parent=g;s.ph.scale=(.24,)*3;s.N=len(D['born']);s.sh=[]
        R=random.Random(6);gl=mat('#cfe6ff',.05,.16)
        for i in range(s.N):
            if i==0: s.sh.append(s.ph);continue
            if i<12: o=box(0,0,0,.15,.005,.20,mat(('#f4f6fa','#ffd23a','#f4f6fa')[i%3],.8,.06),0) if i<9 else box(0,0,0,.08,.08,.11,mat('#e0322e',.4),.02)
            else: k=R.uniform(.02,.055);o=solid([(0,0,k*1.3),(-k,0,-k),(k*.9,k*.25,-k*.7),(0,-k*.3,-k*.1)],[(0,1,2),(0,2,3),(0,3,1),(1,3,2)],gl)
            o.parent=g;s.sh.append(o)
        R=random.Random(9);s.spin=[(Vector([R.uniform(-1,1) for _ in range(3)]).normalized(),R.uniform(1,7) if i>11 else R.uniform(.8,2.2),R.uniform(0,6)) for i in range(s.N)]
        s.K=dents(g,[h for _,h in HITS]);s.cab=[area((0,0,0),(0,0,-1),230*light,'#ffdcae',.5*C),area((0,0,0),(0,0,-1),120*light,'#a9c8ff',.6*C)]
        for l,p,a in zip(s.cab,((-.55,.35,2.2),(-.5,-1.2,1.5)),((.8,-.66,1.7),)*2): l.parent=g;l.location=p;l.rotation_euler=(Vector(a)-Vector(p)).to_track_quat('-Z','Y').to_euler();l.visible_glossy=False
        s.wheels=s.w;s.w0=[w_.location.copy() for w_ in s.w];s.st0=wh.rotation_euler.copy();s.flap=s.own(box(0,0,0,.05,1.5,.42,mat('#1f49c8',.3),.01));s.flap.data.transform(Matrix.Translation((0,0,-.21)));s.flap.hide_render=True
    def own(s,o): o.parent=s.g;return o
    def at(s,t):
        p,q_=frame(t);z=.95;crush=ez(cl((t-TM['h4'])/.10));s.g.rotation_quaternion=q_;s.g.location=p-q_@Vector((0,0,ZC_*C))-Vector((0,0,.30*ez(cl((t-TM['h4']-.07)/.6))));s.pose(t);s.face(t)
        for (h,_),K_ in zip(HITS,s.K):
            for k in K_: k.value=ez(cl((t-h)/.06))
        s.c1[0].hide_render=not TM['h1']<=t<TM['h4']+.02;s.c1[1].hide_render=not TM['h2']<=t<TM['h4']+.02;s.p['screen'].hide_render=t>=TM['h4']+.02
        for o in s.side: o.hide_render=t>=TM['h2']+.03
        for c in s.dad.helm[2].children: c.hide_render=t<TM['h3']+.02
        for i,o in enumerate(s.sh):
            b=float(D['born'][i]);o.hide_render=(t<b and i>11) or 5<i<12;o.location=Vector(lerp(D['bits'],max(t,b))[i].tolist());o.rotation_mode='QUATERNION';ax,sp,ph=s.spin[i]
            if i==0 and t<b: o.rotation_quaternion=Quaternion((0,0,1),-PI/2)
            else: o.rotation_quaternion=Quaternion((0,0,1),-PI/2)@Quaternion(ax,min(2.6,max(0,t-b))*sp+(ph if i else 0))
        for w_,v in zip(s.w,(1,1,1,1)): w_.rotation_euler=(w_.rotation_euler[0],-(34*t-5.*t*t if t<3.2 else 57.6),0)
        if TM['new']: s.extra(t)
        dn=q_.inverted()@Vector((0,0,-1));L_=Vector((0,0,-1))
        if TM['new']: dn=Vector(lerp(D['down'],t).tolist())
        for i,o in enumerate(s.wires): o.hide_render=t<TM['h2']+.03;o.location=(-.62,.12+i*.19,1.50);o.rotation_mode='QUATERNION';o.rotation_quaternion=L_.rotation_difference((dn+.35*Vector((math.sin(t*9+i),math.cos(t*7+i*2),0))).normalized())
        for c in s.w[0].children_recursive: c.hide_render=t>=TM['h2']
    def extra(s,t):
        """weight and loose parts: every wheel rides on its own spring, the steering wheel is wrenched about, a torn bumper flaps until it rips off"""
        x=float(lerp(D['susp'],t))
        for i,(w_,l) in enumerate(zip(s.w,s.w0)): b=sum(.05*math.exp(-3*(t-h))*math.sin(38*(t-h)+i*2) for h in (TM['h1'],TM['h2'],TM['h3']) if t>h);w_.location=l+Vector((0,0,x+b))
        a=sum(k*math.exp(-2.6*(t-h))*math.sin(13*(t-h)) for h,k in ((-.6,1.3),(0,1.),(TM['h1'],1.9),(TM['h2'],-1.6),(TM['h3'],1.5),(TM['h4'],-1.4)) if t>h);s.p['wheel'].rotation_euler=(s.st0[0]+a,s.st0[1],s.st0[2])
        s.flap.hide_render=not -.58<t<TM['h2'];s.flap.location=(-4.12,-.75,1.0);s.flap.rotation_mode='QUATERNION';d=Vector(lerp(D['down'],t).tolist())+Vector((.25*math.sin(t*23),.2*math.sin(t*17+1),0));s.flap.rotation_quaternion=Vector((0,0,-1)).rotation_difference(d.normalized())
    def cam(s,t,loc,aim,lens,roll=0,fstop=4,focus=None,jolt=1.):
        """camera bolted to the car"""
        a=0.
        for h in ([h for h,_ in HITS] if not TM['new'] else D['all'][:,0].tolist()): u=t-h;a+=math.exp(-9*u)*math.sin((52 if TM['new'] else 75)*u) if u>0 else 0
        k=.035*a*jolt
        for i,o in enumerate(s.sh):
            v=o.location-Vector(loc);h=Vector((.72,-.66,1.80))-Vector(loc);a_=v.dot(h)/h.length_squared
            if v.length<(.62 if i<12 else .40) or (i<12 and 0<a_<1.05 and (v-h*a_).length<.16+.22*a_): o.hide_render=True
            elif i<12: o.hide_render=False
        M=Matrix.LocRotScale(s.g.location,s.g.rotation_quaternion,(C,)*3);loc=Vector(loc)+Vector((k*.4,k,k*.8));aim=Vector(aim);fw=(aim-loc).normalized();up=Vector((0,0,1));r=fw.cross(up).normalized();u_=r.cross(fw);R_=Matrix((r,u_,-fw)).transposed().to_quaternion()@Quaternion((0,0,1),q(roll)+k*.8);CO.rotation_mode='QUATERNION';CO.location=M@loc;CO.rotation_quaternion=s.g.rotation_quaternion@R_;cam.lens=lens;cam.sensor_width=24;cam.dof.focus_distance=((Vector(focus or aim)-loc).length)*C;cam.dof.aperture_fstop=fstop
def look_(loc,aim,lens,roll=0,fstop=8,focus=None):
    a=Vector(aim);l=Vector(loc);CO.rotation_mode='QUATERNION';CO.location=l;CO.rotation_quaternion=(a-l).to_track_quat('-Z','Y')@Quaternion((0,0,1),q(roll));cam.lens=lens;cam.dof.focus_distance=((Vector(focus) if focus else a)-l).length;cam.dof.aperture_fstop=fstop
def shaky(t,k=1.,boom=None):
    """how hard the camera is shaken right now: small all the time, a jolt with every hit, a big one from the explosion"""
    a=.05;[a:=a+.34*math.exp(-6*(t-h))*min(1,(t-h)*40) for h,_ in HITS if t>h]
    if boom and t>boom: a+=1.15*math.exp(-3.2*(t-boom))
    a*=k;return Vector((a*math.sin(61*t+1),a*math.sin(53*t+2),a*math.sin(71*t))),a*math.sin(47*t)*2.4
class Debris:
    """pieces that break off: painted panels, black trim, bolts, a wheel. They fly, spin, bounce on the road and roll to a stop"""
    def __init__(s,bursts,seed=3):
        """bursts: [(time, how many, speed, up, size)]"""
        R=random.Random(seed);P=[proto([(0,0,0,.9,.07,.5,c),(.55,.10,.16,.5,.07,.3,c),(-.42,-.08,-.22,.4,.07,.34,'#39435c'),(.1,.09,-.3,.3,.07,.25,c)],'bit') for c in ('#1f49c8','#c9d0dc','#c62f2a')]+[proto([(0,0,0,1.8,.16,.2,'#14171f'),(.7,0,.3,.16,.16,.6,'#14171f')],'trim'),proto([(0,0,0,.5,.5,.3,'#5b6472'),(.2,0,.3,.14,.14,.7,'#8d97ab')],'bolt')]
        o=cyl(0,0,0,WR*C,.60*C*.8,mat('#10121a',.6),.1);o.hide_render=True;h=cyl(0,0,0,.4*C,.64*C*.8,mat('#5b6472',.3),.05);h.parent=o;h.hide_render=True;s.o=[]
        for t0,n,v,up,sz in bursts:
            for i in range(n):
                th=R.uniform(0,2*PI);sp=v*R.uniform(.25,1.)*(1,.6)[i%2];w=put(P[R.choice((0,1,2,3,3,4,4))],0,0,-50,0,sz*R.uniform(.25,1.)**1.3);w.rotation_mode='QUATERNION';mark(w);s.o.append((w,t0+R.uniform(0,.04),Vector((math.cos(th)*sp,math.sin(th)*sp*.6,up*R.uniform(.35,1.))),Vector([R.uniform(-1,1) for _ in range(3)]).normalized(),R.uniform(4,16),.25*w.scale[0],R.uniform(0,6),Vector((R.uniform(-3,3),R.uniform(-2.5,2.5),R.uniform(.5,2.5)))))
    def at(s,t):
        for w,t0,v,ax,sp,r,ph,off in s.o:
            a=t-t0
            if a<0: w.hide_render=True;continue
            w.hide_render=False;q_=lerp(D['L'],t0);u=(lerp(D['L'],t0+.02)-lerp(D['L'],t0-.02))/.04*.72;dr=(1-math.exp(-.55*a))/.55;z0=max(r,float(q_[2])-1.5+off.z);z,vz,tt=z0,v.z,a
            for _ in range(5):                                                                        # bounces
                T_=(vz+math.sqrt(vz*vz+2*38*max(0,z-r)))/38
                if tt<T_: z=z+vz*tt-19*tt*tt;break
                vz=.38*(38*T_-vz);z=r;tt-=T_
            else: z=r
            y=q_[1]+off.y+v.y*dr;y=max(-23,min(20,y));w.location=(q_[0]+off.x+(u[0]+v.x)*dr,y,max(z,r));w.rotation_quaternion=Quaternion(ax,ph+sp*(1-math.exp(-1.1*a))/1.1)
class Trail:
    """smoke and sparks thrown up every time the car hits the road"""
    def __init__(s,hits,dens=.16,size=(13,10,6)): s.h=hits;s.d=dens;s.z=size;s.sm=[Smoke(c='#e6ebf7',seed=i) for i in range(len(hits))];s.sp=Bits(190,s.fly,'spark',5)
    def fly(s,i,tt,R):
        h=s.h[i%len(s.h)]+R.uniform(0,.12);a=tt-h;q_=lerp(D['L'],h)
        if a<0 or a>R.uniform(.25,.8): return 0,0,-90,0
        return q_[0]+R.uniform(-3,3)+(-50+R.uniform(-22,22))*a,q_[1]+R.uniform(-3,3)+R.uniform(-16,16)*a,.3+R.uniform(4,18)*a-16*a*a,.055*R.uniform(.5,1.4)
    def at(s,t):
        for h,m in zip(s.h,s.sm): a=t-h;q_=lerp(D['L'],h);m.at((q_[0]-15*max(a,0)**.6,q_[1],1.6+1.6*max(a,0)),tuple(k*min(1.5,.3+1.7*a) for k in s.z) if a>0 else (.01,)*3,s.d*math.exp(-max(a,0)*.7),0,(t*.5,0,-t*.4))
        s.sp.at(t)
def movers():
    """everything that moves and should smear when it is fast"""
    return [o for o in sc.objects if o.get('mv')]
def mark(*O):
    for o in O: o['mv']=1
def blur(fn,t,dt):
    """real motion blur: sets the scene a moment before and a moment after, and lets the drawing program smear what moved"""
    bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR';sc.frame_set(1);M_=movers();last={}
    for o in M_: o.animation_data_clear()
    for f,tt in ((0,t-dt),(2,t+dt)):
        fn(tt)
        for o in M_:
            if o.rotation_mode=='QUATERNION':
                if o in last and last[o].dot(o.rotation_quaternion)<0: o.rotation_quaternion.negate()
                last[o]=o.rotation_quaternion.copy();o.keyframe_insert('rotation_quaternion',frame=f)
            else: o.keyframe_insert('rotation_euler',frame=f)
            o.keyframe_insert('location',frame=f)
    fn(t);sc.frame_set(1)
