"""the crash on screen: car, truck, railing and cables follow the physics in crash.npz; bodywork crumples where they touched, cables snap, glass and sparks fly"""
from places import *
from mathutils import Matrix,Quaternion
import bmesh,numpy as np
D=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'crash.npz'));NM=[str(n) for n in D['names']];L_,Q_=D['L'],D['Q'];FP=float(D['fps']);HIT,WET=float(D['hit']),float(D['water']);ZC=dict(car=float(D['zc'][0]),truck=float(D['zc'][1]));SZ=dict(car=float(D['S'][0]),truck=float(D['S'][1]))
def body(n,t):
    """where a body is at t seconds"""
    i=NM.index(n);f=min(max(t*FP,0),len(L_)-1.001);k=int(f);u=f-k;a,b=Quaternion(Q_[k,i].tolist()),Quaternion(Q_[k+1,i].tolist());return Matrix.Translation(Vector(L_[k,i].tolist()).lerp(Vector(L_[k+1,i].tolist()),u))@a.slerp(b,u).to_matrix().to_4x4()
def frame(n,t): return body(n,t)@Matrix.Translation((0,0,-ZC[n]*SZ[n]))
def crumple(g,hits,seed=5):
    """real dents: bodywork near each hit is cut finer and pushed in, creased, as a shape that fades in. hits: (centre, push, reach) in the vehicle's own space"""
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();I=g.matrix_world.inverted();K=[];from mathutils import noise as NZ
    for o in list(g.children_recursive):
        if o.type!='MESH' or not o.data.materials or o.data.materials[0].name.startswith('ray') or (o.parent and o.parent!=g): continue
        M=I@o.matrix_world;B=[M@Vector(c) for c in o.bound_box];lo=[min(b[i] for b in B) for i in range(3)];hi=[max(b[i] for b in B) for i in range(3)]
        H=[h for h in hits if all(lo[i]-h[2][i]*1.5<h[0][i]<hi[i]+h[2][i]*1.5 for i in range(3))]
        if not H: continue
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));b=bmesh.new();b.from_mesh(me);W=lambda p:max(math.exp(-sum(((p[i]-h[0][i])/h[2][i])**2 for i in range(3))) for h in H);bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>4])
        for _ in range(7):
            E_=[e for e in b.edges if (M@e.verts[0].co-M@e.verts[1].co).length>.17 and (min((((M@e.verts[0].co).lerp(M@e.verts[1].co,k/6)-Vector(h[0])).length-max(h[2])*1.7) for h in H for k in range(7))<0)]
            if not E_ or len(b.verts)>9000: break
            bmesh.ops.subdivide_edges(b,edges=E_,cuts=1,use_grid_fill=True);bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>4])
        b.to_mesh(me);b.free();o.modifiers.clear();o.data=me;o.shape_key_add(name='whole');k=o.shape_key_add(name='hit');Mi=M.inverted()
        for v in me.vertices:
            p=M@v.co;s=Vector()
            for c,d,r in H:
                w=math.exp(-sum(((p[i]-c[i])/r[i])**2 for i in range(3)))
                if w>.02: n=NZ.noise(Vector((p.x*1.5,p.y*1.5,p.z*1.9))+Vector((seed,)*3));c2=abs(NZ.noise(Vector((p.x*3.1,p.y*2.,p.z*3.3))));s+=Vector(d)*w*(1+.55*n-.5*c2)+Vector((.16*n,0,.12*c2))*w
            if hi[1]-lo[1]<.09: s=Vector((s.x,s.y*.9,s.z))                                                  # stripes and trim stay on top of the paint
            if s.length>1e-4: k.data[v.index].co=Mi@(p+s)
        K.append(k)
    return K
class Crash:
    def __init__(s,wagon_,truck_,people=()):
        """build everything around an already standing bridge(broken=True)"""
        s.P=people;s.v=[];hc=D['hitc']
        for n,g in (('car',wagon_),('truck',truck_)):
            g.rotation_mode='QUATERNION';g.matrix_world=Matrix.Diagonal((SZ[n],)*3+(1,));g.scale=(SZ[n],)*3;W=sorted((c for c in g.children if c.type=='EMPTY'),key=lambda w:(w.location.x>0,w.location.y>0));assert len(W)==4,len(W);[setattr(w,'rotation_mode','QUATERNION') for w in W]
            x=float(hc[0]);H=[((x,-1.5,1.25),(.1,.62,.04),(1.35,.9,.8)),((x-.2,-1.35,2.7),(.05,.26,-.1),(1.0,.7,.6)),((-3.2,1.5,1.2),(.08,-.26,0),(.9,.6,.6))] if n=='car' else [((-3.7,1.0,1.35),(.60,-.06,.06),(.9,1.1,.75)),((-3.0,.7,2.1),(.25,0,.20),(1.1,1.0,.5))]
            s.v.append((n,g,W,crumple(g,H)))
        # glass on Dad's side and the windscreen bursts when it is hit
        s.glass=[o for o in wagon_.children if o.type=='MESH' and len(o.data.vertices)==4 and o.data.materials[0] is ST.GL[0] and max((wagon_.matrix_world.inverted()@o.matrix_world@v.co).y for v in o.data.vertices)<0]
        m=mat('#8b98b4',.35);s.r=[]
        for i,n in enumerate(NM):
            if n.startswith('post'): s.r.append((n,box(0,0,0,.34,.34,3.4,m,.02)))
            elif n.startswith('bar'): z=n.split('_')[1];s.r.append((n,box(0,0,0,3.7,.2,.3 if z=='3.35' else .14,m,.02)))
        for _,o in s.r: o.rotation_mode='QUATERNION'
        # the bridge's own cables near the crash: whole, humming when shaken, and snapped where the car goes through
        cm=mat('#b9745f',.35,0,'paint');s.h=[]
        for x in range(-30,37,6):
            top=17+62*(x/62)**2-1;tc=None;zc=3.
            for f in range(int(HIT*FP),len(L_)):
                I=frame('car',f/FP).inverted();zz=[z for z in np.arange(.2,13,.6) for p in [I@Vector((x,13,z))/SZ['car']] if abs(p.x)<4.1 and abs(p.y)<1.5 and .5<p.z<3.2]
                if zz: tc=f/FP;zc=sum(zz)/len(zz);break
            for d in (-.28,.28):
                def strand(z0,z1,n=12):
                    me=bpy.data.meshes.new('strand');V=[(a*.065,b*.065,0) for _ in range(n+1) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))];me.from_pydata(V,[],[(4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j) for i in range(n) for j in range(4)]);o=bpy.data.objects.new('strand',me);sc.collection.objects.link(o);me.materials.append(cm);return o
                s.h.append((x+d,top,tc,zc,strand(0,0),strand(0,0) if tc else None,random.Random(x*7+int(d*100))))
        s.cuts=[(h[2],h[0],h[3]) for h in s.h if h[2]]
        # rubber on the road
        s.sk=[]
        for n,ws,t0 in (('truck',('00','01','10','11'),.12),('car',('00','01','10','11'),HIT)):
            for w in ws:
                i=NM.index(f'{n}_w{w}');r=(.74 if n=='truck' else .69)*SZ[n]+.35;pts=[(f/FP,L_[f,i]) for f in range(int(t0*FP),len(L_),3) if abs(L_[f,i,1])<10 and L_[f,i,2]<r+.1 and L_[f,i,2]>0]
                s.sk+=[(t1,a,b) for (_,a),(t1,b) in zip(pts,pts[1:]) if t1-_<.05]
        me=bpy.data.meshes.new('skid');me.from_pydata([(0,0,-1)]*(4*len(s.sk)),[],[tuple(4*i+k for k in range(4)) for i in range(len(s.sk))]);s.so=bpy.data.objects.new('skid',me);sc.collection.objects.link(s.so);me.materials.append(mat('#0b0f1a',.75))
        # glass, sparks and concrete dust start from the places and moments the physics found
        hp=D['hitp'];SN=D['snap'];vt=(L_[int(HIT*FP)+8,NM.index('car')]-L_[int(HIT*FP)+2,NM.index('car')])*FP/6
        def fly(p0,v0,t0,g=-30.,sz=.1,life=2.):
            def f(i,t,R):
                p,v,a=p0(R),v0(R),t-t0(R);k=sz*R.uniform(.5,1.5)
                if a<0 or a>life*R.uniform(.5,1): return 0,0,-90,0
                x,y,z=p[0]+v[0]*a,p[1]+v[1]*a,p[2]+v[2]*a+g/2*a*a
                if abs(y)<11 and z<.1 : return (x,y,.1,k*.8) if life>1.5 else (x,y,z,0)
                return x,y,z,k
            return f
        U=lambda R,a:R.uniform(-a,a)
        Bits(260,fly(lambda R:(hp[0]+U(R,3.),hp[1]+U(R,.6),4.6+U(R,1.6)),lambda R:(vt[0]*.5+U(R,13),vt[1]*.5+U(R,13),R.uniform(0,15)),lambda R:HIT+R.uniform(0,.03),sz=.13,life=3.),'shard',4)
        Bits(150,fly(lambda R:(hp[0]+U(R,2.),hp[1]+U(R,.5),hp[2]+U(R,1.)),lambda R:(U(R,26),U(R,16),R.uniform(2,22)),lambda R:HIT+R.uniform(0,.05),sz=.07,life=.55),'spark',5)
        SN=SN[np.argsort(SN[:,0])] if len(SN) else SN
        if len(SN): Bits(len(SN)*9,fly(lambda R:(lambda q_:(q_[1],q_[2]+.2,q_[3]))(SN[R.randrange(len(SN))]),lambda R:(U(R,11),R.uniform(-2,12),R.uniform(0,13)),lambda R:0,sz=.07,life=.6),'spark',6)
        if len(SN):
            b=Bits.ALL[-1]
            def fs(i,t,R):
                q_=SN[i//9%len(SN)];a=t-q_[0]/FP-R.uniform(0,.05);v=(U(R,11),R.uniform(-2,12),R.uniform(0,13))
                return (0,0,-90,0) if a<0 or a>R.uniform(.25,.65) else (q_[1]+v[0]*a,q_[2]+.2+v[1]*a,q_[3]+v[2]*a-15*a*a,.07*R.uniform(.5,1.4))
            b.fn=fs
            def fd(i,t,R):
                q_=SN[i//7%len(SN)];a=t-q_[0]/FP;k=R.uniform(.06,.24);v=(U(R,5),R.uniform(0,7),R.uniform(1,8));return (0,0,-90,0) if a<0 or a>3 else (q_[1]+U(R,1.5)+v[0]*a,10.8+U(R,.5)+v[1]*a,.2+v[2]*a-16*a*a,k)
            Bits(len(SN)*7,fd,'dust',9)
    def line(s,o,pts,k=1.):
        C=[];n=len(pts)
        for a,(x,y,z) in enumerate(pts):
            for p,q_ in ((-1,-1),(1,-1),(1,1),(-1,1)): C+=[x+p*.065*k,y+q_*.065*k,z]
        o.data.vertices.foreach_set('co',C);o.data.update()
    def at(s,t):
        """everything at t seconds of the crash"""
        k=min(1,max(0,(t-HIT)/.09));k=k*k*(3-2*k)
        for n,g,W,K in s.v:
            M=frame(n,t);g.location=M.translation;g.rotation_quaternion=M.to_quaternion();Bi=body(n,t).inverted()
            for w,tag in zip(W,('00','01','10','11')): R=Bi@body(f'{n}_w{tag}',t);p=R.translation;w.location=(p.x/SZ[n],p.y/SZ[n],p.z/SZ[n]+ZC[n]);w.rotation_quaternion=R.to_quaternion()
            for key in K: key.value=k
        for o in s.glass: o.hide_render=t>HIT+.01
        for n,o in s.r: M=body(n,t);o.location=M.translation;o.rotation_quaternion=M.to_quaternion()
        hum=lambda a:math.exp(-1.6*a) if a>0 else 0
        for x,top,tc,zc,up,lo,R in s.h:
            y=13.
            if tc is None or t<tc:                                                                         # whole: hums like a string after the hit
                A=.42*hum(t-HIT-abs(x)*.004)*math.exp(-abs(x)/26);s.line(up,[(x+.3*A*math.sin(41*t+x),y+A*math.sin(PI*i/12)*math.sin(47*t+x*1.7),.0+(top)*i/12) for i in range(13)])
                if lo: s.line(lo,[(x,y,-60)]*13,0)
            else:                                                                                          # snapped: the long end whips and swings, the stump droops
                a=t-tc;T_=top-zc;w=2.6;an=R.uniform(.45,.75);P=[]
                for i in range(13): u=i/12;th=an*math.exp(-.35*a)*math.sin(w*a)*(.55+.45*u)+.5*math.exp(-2.2*a)*math.sin(15*a-5*u)*u*u;P.append((x+.35*T_*u*math.sin(1.9*a+x)*.3*math.exp(-.5*a),y+T_*u*math.sin(th),top-T_*u*math.cos(th)))
                s.line(up,P);d=min(1.35,a*5)*(1+.12*math.sin(14*a)*math.exp(-3*a));s.line(lo,[(x+.2*u*d,y+zc*math.sin(d*u)*u*.8,zc*u*math.cos(d*u)) for u in [i/12 for i in range(13)]])
        C=[]
        for t1,a,b in s.sk:
            if t1>t: C+=[0,0,-1]*4;continue
            d=np.array([b[0]-a[0],b[1]-a[1]]);l=np.hypot(*d) or 1;nx,ny=-d[1]/l*.55,d[0]/l*.55;C+=[a[0]+nx,a[1]+ny,.03,b[0]+nx,b[1]+ny,.03,b[0]-nx,b[1]-ny,.03,a[0]-nx,a[1]-ny,.03]
        s.so.data.vertices.foreach_set('co',C);s.so.data.update()
    def car(s,t): return frame('car',t)
    def shake(s,t):
        """the whole bridge shudders when metal meets metal, again as the railing goes"""
        a=t-HIT;return 0 if a<0 else .20*math.exp(-3.2*a)*math.sin(38*a)+.06*math.exp(-1.2*a)*math.sin(17*a)
