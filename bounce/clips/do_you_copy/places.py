"""DO YOU COPY?: the race car and the track. Builds on the tools of SEE YOU NEXT YEAR."""
import sys,os
HD=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HD];sys.path.append(HD+'/../next_year')
import importlib.util as _u
_s=_u.spec_from_file_location('ny_places',HD+'/../next_year/places.py');_m=_u.module_from_spec(_s);sys.modules['ny_places']=_m;_s.loader.exec_module(_m);globals().update({k:v for k,v in vars(_m).items() if not k.startswith('__')})
import livery as LV,bmesh
ST.PBR.update({'#0f1218':(.1,.2,.5,(120,.1)),'#5b6472':(.9,0,.32,None),'#2a2f3a':(.2,.2,.45,(120,.1))})
X0,X1,ZT,YH=LV.X0,LV.X1,LV.ZT,LV.YH;SK={}
def skin(f,coat=1.,rough=.24,glow=0.):
    """shiny clear-coated paint that shows one picture"""
    if f in SK: return SK[f]
    m=bpy.data.materials.new('livery');m.use_nodes=True;m['tex']=1;N=m.node_tree.nodes;L=m.node_tree.links.new;b=N['Principled BSDF'];i=N.new('ShaderNodeTexImage');i.image=bpy.data.images.load(f,check_existing=True);L(i.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=rough;b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.015
    if coat>.5:                                                                                 # clear coat: glassy layer on top, fine metal flakes sparkling underneath it
        b.inputs['Coat IOR'].default_value=1.65;b.inputs['Metallic'].default_value=.22;b.inputs['Roughness'].default_value=.34;tc=N.new('ShaderNodeTexCoord');v=N.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=170;L(tc.outputs['Object'],v.inputs['Vector']);g=N.new('ShaderNodeNewGeometry');d=N.new('ShaderNodeVectorMath');d.operation='SUBTRACT';L(v.outputs['Color'],d.inputs[0]);d.inputs[1].default_value=(.5,.5,.5);e=N.new('ShaderNodeVectorMath');e.operation='SCALE';L(d.outputs[0],e.inputs[0]);e.inputs['Scale'].default_value=.22;a=N.new('ShaderNodeVectorMath');L(g.outputs['Normal'],a.inputs[0]);L(e.outputs[0],a.inputs[1]);n_=N.new('ShaderNodeVectorMath');n_.operation='NORMALIZE';L(a.outputs[0],n_.inputs[0]);L(n_.outputs[0],b.inputs['Normal'])
        o_=N.new('ShaderNodeTexNoise');o_.inputs['Scale'].default_value=34;L(tc.outputs['Object'],o_.inputs['Vector']);u_=N.new('ShaderNodeBump');u_.inputs['Strength'].default_value=.02;u_.inputs['Distance'].default_value=.01;L(o_.outputs[0],u_.inputs['Height']);L(u_.outputs[0],b.inputs['Coat Normal'])
    if glow: L(i.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=glow
    SK[f]=m;return m
def wrap(o,skins,top=None):
    """puts the paint pictures on a piece of bodywork: sides, top, nose and tail each get their own"""
    me=o.data;me.materials.clear();[me.materials.append(skin(skins[k])) for k in 'LRTFB'];u=me.uv_layers.new(name='paint') if not me.uv_layers else me.uv_layers[0]
    for p in me.polygons:
        n=p.normal;c=p.center;k='F' if n.x<-.62 and not top else 'B' if n.x>.75 else 'T' if (top(c) if top else n.z>.55) and n.z>0 else 'L' if n.y<0 else 'R';p.material_index='LRTFB'.index(k)
        for l in p.loop_indices:
            x,y,z=me.vertices[me.loops[l].vertex_index].co;u.data[l].uv={'L':((x-X0)/(X1-X0),z/ZT),'R':((X1-x)/(X1-X0),z/ZT),'T':((x-X0)/(X1-X0),(y+YH)/(2*YH)),'F':((YH-y)/(2*YH),z/1.5),'B':((y+YH)/(2*YH),z/1.9)}[k]
def solid(V,F_,m=None): return ST._new(V,F_,(0,0,0),(0,0,0),m or mat('#0f1218',.5),0)
def smooth(o,a=32): [setattr(p,'use_smooth',True) for p in o.data.polygons];o.data.set_sharp_from_angle(angle=q(a))
SEC=[(-4.35,.96,.94,1.66,.20),(-4.2,1.09,1.08,1.72,.18),(-3.9,1.19,1.24,1.77,.18),(-3.4,1.28,1.44,1.82,.20),(-2.75,1.37,1.54,1.86,.22),(-2.0,1.44,1.54,1.84,.22),(-1.15,1.50,1.53,1.78,.22),(0,1.52,1.57,1.77,.22),(1.4,1.56,1.63,1.79,.22),(2.45,1.62,1.72,1.85,.22),(3.3,1.68,1.74,1.83,.26),(4.1,1.72,1.74,1.76,.34)]
WHEEL=(-2.75,2.45);WR=.67
def sec(x):
    """height of the middle, height of the shoulder, half width, underside at x: runs smoothly through SEC"""
    import bisect
    i=min(max(bisect.bisect([s[0] for s in SEC],x)-1,0),len(SEC)-2);a,b=SEC[i],SEC[i+1];u=(x-a[0])/(b[0]-a[0]);p,n=SEC[max(i-1,0)],SEC[min(i+2,len(SEC)-1)];r=[]
    for k in range(1,5): m0,m1=(b[k]-p[k])*.5,(n[k]-a[k])*.5;r.append((2*u**3-3*u*u+1)*a[k]+(u**3-2*u*u+u)*m0+(-2*u**3+3*u*u)*b[k]+(u**3-u*u)*m1)
    return r
OPEN=3
def outline(x,zc,zs,w,zb):
    """one section of the loft: half the outline from the middle of the top down to the sill, corners rounded off"""
    sh=[(.90,zs),(1.,zs-.13)];P=[(0,zc),(.42,zc+(zs-zc)*.1),(.78,zc+(zs-zc)*.72)];Q=sh+[(1.012,.92),(1.,.60),(.975,.36),(.93,zb)]
    for _ in range(2): Q=[Q[0]]+[((1-u)*a[0]+u*b[0],(1-u)*a[1]+u*b[1]) for a,b in zip(Q,Q[1:]) for u in (.25,.75)]+[Q[-1]]
    return [(c*w,z) for c,z in P+Q]
def sweep(x,y,w): return .78*max(0,min(1,(-2.9-x)/1.45))**1.3*(abs(y)/w)**2.6                       # the nose curves back towards the corners
def racer(look='dad',lights=True,beams=True,net=True,glass_=True):
    """blocky stock car after the user's picture, made-up sponsors. Faces -x, driver's side is -y. Returns (car, wheels, things that can break off)"""
    SKN=LV.make(look);tp=LV.tyre();W_=[];PART={}
    def mk():
        dk=mat('#0f1218',.5);cg=mat('#5b6472',.3);gy=mat('#2a2f3a',.45);bk=mat('#05070b',.7)
        xs=sorted(set([-4.35+i*.085 for i in range(100) if -4.35+i*.085<4.1]+[4.1,-1.15,3.2]));V,F_=[],[];n=0;ys=None
        for x in xs:
            zc,zs,w,zb=sec(x);pr=outline(x,zc,zs,w,zb);ring=[(y,z) for y,z in pr]+[(-y,z) for y,z in pr[:0:-1]]
            V+=[(x+sweep(x,y,w)*(1 if z>.3 else .9),y,z) for y,z in ring]
        h=len(outline(0,1.5,1.6,1.8,.2))-1;n=2*h+1
        for i in range(len(xs)-1):
            op=xs[i]>=-1.151 and xs[i+1]<=2.721
            for c in range(n):
                if op and (c<OPEN or c>=n-OPEN): continue                                              # open top over the cabin
                F_.append((i*n+c,i*n+(c+1)%n,(i+1)*n+(c+1)%n,(i+1)*n+c))
        e=(len(xs)-1)*n;F_+=[(e+k,e+k+1,e+n-k-1,e+n-k) for k in range(1,h)]+[(e,e+1,e+n-1)]
        o=solid(V,F_);me=o.data;b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces)
        for wx in WHEEL:                                                                            # wheel arches: points inside the circle are pushed out to its edge
            for s in (-1,1):
                for v in b.verts:
                    pass
        b.to_mesh(me);b.free()
        cut=[cyl(wx,s*1.9,WR+.0,WR+.09,1.3,bk,0,(PI/2,0,0)) for wx in WHEEL for s in (-1,1)]
        for c in cut: d=o.modifiers.new('arch','BOOLEAN');d.operation='DIFFERENCE';d.solver='EXACT';d.use_self=True;d.object=c
        bpy.context.view_layer.update();m2=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.clear();o.data=m2;[bpy.data.objects.remove(c) for c in cut];wrap(o,SKN,lambda c:abs(c.y)/sec(min(max(c.x,-4.3),4.09))[2]<.965 and c.z>1.0);smooth(o);PART['body']=o
        for wx in WHEEL: box(wx,0,.66,1.7,2.1,.9,bk,0)
        def nose():
            """the front bumper, lofted round the curve of the nose"""
            zc,zs,w,zb=sec(-4.35);O=outline(-4.35,zc,zs,w,zb);V=[];k,m_=41,15;ed=[p for p in O if p[1]>=.92]
            def top(y):
                y=abs(y)*.999
                for a,b in zip(ed,ed[1:]):
                    if a[0]<=y<=b[0]+1e-6: return a[1]+(b[1]-a[1])*(y-a[0])/max(1e-6,b[0]-a[0])+.012
                return ed[-1][1]
            for j in range(m_):
                t=j/(m_-1)
                for i in range(k): y=(2*i/(k-1)-1)*w*(1.0-.07*max(0,1-t*3)**2);z=zb+(top(y)-zb)*t;V.append((-4.35+sweep(-4.35,y,w)*(.9+.1*min(1,t*4))-.07*math.sin(PI*t),y,z))
            o=solid(V,[(j*k+i,(j+1)*k+i,(j+1)*k+i+1,j*k+i+1) for j in range(m_-1) for i in range(k-1)]);b=bmesh.new();b.from_mesh(o.data);bmesh.ops.recalc_face_normals(b,faces=b.faces)
            if sum(f.normal.x for f in b.faces)>0: bmesh.ops.reverse_faces(b,faces=b.faces)
            b.to_mesh(o.data);b.free();wrap(o,SKN);[setattr(p,'material_index',3) for p in o.data.polygons];u=o.data.uv_layers[0]
            for l in o.data.loops: v=o.data.vertices[l.vertex_index].co;u.data[l.index].uv=((YH-v.y)/(2*YH),v.z/1.5)
            smooth(o,60);PART['nose']=o
        def slab(x0,x1,z0,z1,m,over=.0):                                                            # a flat blade that follows the curve of the nose
            ys=[-1.72+i*3.44/20 for i in range(21)];P=[(x0+sweep(-4.35,y,1.72)*.95,y) for y in ys]+[(x1,y) for y in ys[::-1]];k=len(P);return solid([(x,y,z0) for x,y in P]+[(x,y,z1) for x,y in P],[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)],m)
        nose();slab(-4.62,-3.4,.13,.21,mat(LV.LOOKS[look]['a'],.3))
        for s in (-1,1):                                                                            # skirts, lamps, exhaust
            box(-.15,s*1.79,.24,3.6,.06,.16,dk,.02);box(3.6,s*1.74,.34,.9,.05,.14,dk,.02)
            g=grp(lambda:(box(0,0,0,.60,.05,.17,mat('#0a0d14',.12),.02),[box(-.16+i*.17,-.03,0,.12,.03,.085,mat('#fff6dd',.25,9. if lights else .5),.01) for i in range(3)]));ph=q(41);g.location=(-3.955,s*1.34,.90);g.rotation_euler=(0,0,math.atan2(-math.cos(ph),-s*math.sin(ph)))
            box(.4+.0,s*1.80,.30,.5,.12,.1,mat('#5b6472',.3),.03)
        A=lambda s:(Vector((-1.15,s*1.46,1.52)),Vector((.12,s*1.14,2.30)));E_=lambda s:(Vector((1.22,s*1.45,1.56)),Vector((1.16,s*1.12,2.33)));R_=lambda s:(Vector((3.22,s*1.36,1.70)),Vector((1.85,s*1.10,2.34)))
        def skinned(P,bulge=.07,n=10,t=.05,m=None):
            """lofts a curved sheet between its foot P0-P1 and its top P3-P2, bowed outwards; t = thickness, no m = painted"""
            P=[Vector(p) for p in P];c=sum(P,Vector())/4;N=(P[1]-P[0]).cross(P[3]-P[0]).normalized();N=N if N.dot(Vector((0 if abs(N.y)>.35 else c.x-.9,c.y,.3)))>0 else -N;k=5;V=[];R_=(n+1)*k
            for d in ((0,-t) if t else (0,)):
                for a in range(n+1):
                    u=a/n
                    for b_ in range(k): v=b_/(k-1);V.append(tuple(P[0].lerp(P[1],v).lerp(P[3].lerp(P[2],v),u)+N*(bulge*math.sin(PI*u)**.9+d)))
            F_=[(a*k+b_,a*k+b_+1,(a+1)*k+b_+1,(a+1)*k+b_) for a in range(n) for b_ in range(k-1)]
            if t: F_+=[tuple(R_+v for v in f[::-1]) for f in F_];ed=list(range(k))+[a*k+k-1 for a in range(1,n+1)]+[n*k+b_ for b_ in range(k-2,-1,-1)]+[a*k for a in range(n-1,0,-1)];F_+=[(ed[i],ed[(i+1)%len(ed)],ed[(i+1)%len(ed)]+R_,ed[i]+R_) for i in range(len(ed))]
            o=solid(V,F_,m)
            if t: b=bmesh.new();b.from_mesh(o.data);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(o.data);b.free()
            if not m: wrap(o,SKN)
            smooth(o,50);return o
        panel=lambda P,t=.05,bulge=.07:skinned(P,bulge,t=t)
        def bar(p,r,w1,w2): d=Vector((w1,0,0));return panel([p-d,p+d,r+Vector((w2,0,0)),r-Vector((w2,0,0))],.10)
        for s in (-1,1):
            a0,a1=A(s);b0,b1=E_(s);c0,c1=R_(s);bar(a0+Vector((.04,0,0)),a1,.11,.09);bar(b0,b1,.10,.08)
            panel([c0-Vector((.95,0,.07)),c0,c1,c1-Vector((.34,0,0))])
            panel([a1+Vector((-.10,0,-.02)),c1+Vector((.10,0,-.02)),c1+Vector((-.02,-s*.05,.17)),a1+Vector((.06,-s*.05,.17))],.06,.015)                                       # roof rail with the driver's name
            gl=ST.GL[0] if ST.GL else ST.glass()
            if glass_: skinned([b0+Vector((.1,0,0)),c0-Vector((.95,0,.07)),c1-Vector((.34,0,0)),b1+Vector((.08,0,0))],.045,t=0,m=gl)
            if net and s<0: nb=[];I=lambda u,v:(a0+Vector((.16,0,.04))).lerp(b0-Vector((.1,0,-.04)),u).lerp((a1+Vector((.09,0,-.03))).lerp(b1-Vector((.08,0,.03)),u),v)+Vector((0,.05,0));[nb.append((I(.03,i/9),I(1,i/9),.028)) for i in range(10)];[nb.append((I(.03+.97*i/13,0),I(.03+.97*i/13,1),.028)) for i in range(14)];PART['net']=bars(nb,bk)
        ys=[-1+i*.2 for i in range(11)];xr=[.02+i*1.93/16 for i in range(17)];zr=[2.44+.095*math.sin(PI*min(1,(i/16)*.94+.03))**.8+.02*i/16 for i in range(17)];V=[];k=len(ys)
        for z_ in (0,-.07): V+=[(x,y*1.10,z-.05*y*y+z_) for x,z in zip(xr,zr) for y in ys]
        m_=len(xr);F_=[(i*k+j,(i+1)*k+j,(i+1)*k+j+1,i*k+j+1) for i in range(m_-1) for j in range(k-1)];F_+=[tuple(m_*k+v for v in f[::-1]) for f in F_];ed=[i*k for i in range(m_)]+[(m_-1)*k+j for j in range(1,k)]+[i*k+k-1 for i in range(m_-2,-1,-1)]+[j for j in range(k-2,0,-1)];F_+=[(ed[i],ed[(i+1)%len(ed)],ed[(i+1)%len(ed)]+m_*k,ed[i]+m_*k) for i in range(len(ed))]
        o=solid(V,F_);b=bmesh.new();b.from_mesh(o.data);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(o.data);b.free();wrap(o,SKN);smooth(o);PART['roof']=o
        gl=ST.GL[0] if ST.GL else ST.glass()
        if glass_:
            def dome(f0,f1,bow,m,n=10,k=13):
                V=[tuple(Vector(f0(2*b_/(k-1)-1)).lerp(Vector(f1(2*b_/(k-1)-1)),a/n)+Vector((-bow*.55*(1 if f0(0)[0]<0 else -1),0,bow))*math.sin(PI*a/n)) for a in range(n+1) for b_ in range(k)];o=solid(V,[(a*k+b_,a*k+b_+1,(a+1)*k+b_+1,(a+1)*k+b_) for a in range(n) for b_ in range(k-1)],m);smooth(o,60);return o
            PART['screen']=dome(lambda v:(-1.47+.24*v*v,1.38*v,1.475+.025*v*v),lambda v:(.01+.08*v*v,1.09*v,2.43-.09*v*v),.06,gl);PART['rear']=dome(lambda v:(3.30-.07*v*v,1.30*v,1.68),lambda v:(1.93-.05*v*v,1.06*v,2.44-.08*v*v),.07,gl)
        V=[(-.25,-1.17,2.15),(-.31,-.58,2.21),(-.33,0,2.22),(-.31,.58,2.21),(-.25,1.17,2.15),(.05,1.09,2.35),(-.01,.55,2.425),(-.03,0,2.44),(-.01,-.55,2.425),(.05,-1.09,2.35)];solid([(x-.012,y,z+.012) for x,y,z in V],[(0,1,8,9),(1,2,7,8),(2,3,6,7),(3,4,5,6)],bk);g=grp(lambda:txt('MIDNIGHT CUP',0,0,0,.155,mat('#ffd02e',.4,.5)));g.location=(-.215,0,2.36);g.rotation_euler=(q(54),0,q(90))
        for s in (-1,1): bars([((-1.44,s*.48,1.50),(-.80,s*.43,2.04),.035),((-.80,s*.43,2.04),(-.05,s*.36,2.45),.035)],cg)
        # inside: floor, cage, seat, dash, wheel
        box(.8,0,.30,3.9,3.3,.1,dk,0);box(-1.2,0,.9,.06,3.3,1.2,dk,0);box(2.6,0,.95,.06,3.2,1.3,dk,0)
        for s in (-1,1): box(.75,s*1.68,.92,3.8,.05,1.15,gy,0)
        for s in (-1,1):
            p=lambda x,y,z:(x,s*y,z);bars([(p(-1.05,1.34,1.45),p(.13,1.04,2.27),.09),(p(.13,1.04,2.27),p(1.50,1.0,2.31),.09),(p(1.50,1.0,2.31),p(1.54,1.34,.35),.09),(p(1.5,1.0,2.27),p(2.9,1.1,1.3),.08),(p(-1.05,1.34,1.45),p(-1.05,1.4,.35),.09)]+[(p(-1.05,1.52,z),p(1.54,1.52,z),.08) for z in (.62,.9,1.18,1.42)]+[(p(x,1.52,.62),p(x,1.52,1.42),.07) for x in (-.4,.3,.9)],cg)
        bars([((1.5,-1,2.31),(1.5,1,2.31),.09),((.13,-1.04,2.27),(.13,1.04,2.27),.09),((1.54,-1.3,1.4),(1.54,1.3,1.4),.08),((1.52,-1.1,2.1),(1.54,1.2,.5),.08),((-1.0,-1.36,1.45),(-1.0,1.36,1.45),.08)],cg)
        sy=-.66;st=mat('#c62f2a',.7,0,'cloth');box(.62,sy,.58,.95,.92,.22,gy,.05);box(.60,sy,.71,.86,.72,.08,st,.03);o=box(1.08,sy,1.28,.16,.94,1.3,gy,.05);o.rotation_euler=(0,q(8),0);o=box(.99,sy,1.26,.08,.74,1.16,st,.03);o.rotation_euler=(0,q(8),0);[box(1.02,sy+s*.44,1.86,.42,.12,.38,gy,.04) for s in (-1,1)];box(1.17,sy,1.86,.1,.9,.38,gy,.04)
        box(-.92,0,1.34,.5,2.8,.34,dk,.05);box(-.70,sy,1.42,.06,.9,.34,gy,.02);[cyl(-.665,sy-.28+i*.28,1.43,.105,.03,mat('#f2f4f8',.4,1.2),0,(0,PI/2,0)) for i in range(3)];[box(-.70,.2+i*.2,1.38,.05,.1,.12,mat(c,.4,1.5),.01) for i,c in enumerate(('#ff4d4d','#ffd02e','#4fd07a','#4fb3ff'))]
        def sw():
            n=14
            for k in range(n): a=2*PI*k/n;o=box(0,.33*math.cos(a),.33*math.sin(a),.075,.165,.08,dk,.02);o.rotation_euler=(a+PI/2,0,0)
            box(0,0,0,.05,.62,.08,cg,.01);box(0,0,-.15,.05,.08,.3,cg,.01);box(.02,0,0,.07,.2,.16,mat('#ffd02e',.4),.02)
        g=grp(sw);g.location=(-.28,sy,1.34);g.rotation_euler=(0,q(18),0);PART['wheel']=g;beam((-.28,sy,1.34),(-.9,sy,1.2),.07,.07,cg,0)
        # tail: spoiler, antenna, roof fins
        SP=mat('#0f1218',.35);b0=box(4.06,0,1.93,.06,3.3,.40,SP,.01);b0.rotation_euler=(0,q(20),0);PART['spoiler']=b0;[box(3.93,s*1.64,1.88,.34,.05,.34,SP,.01) for s in (-1,1)];[beam((3.8,s*.8,1.70),(4.08,s*.8,1.98),.04,.04,cg,0) for s in (-1,1)]
        box(1.1,.62,2.66,.03,.03,.36,dk,0);box(1.1,.62,2.52,.12,.12,.04,dk,.01);[box(1.1,s*.98,2.50,1.2,.03,.05,dk,0) for s in (-1,1)]
        box(-.1,0,.16,7.4,2.9,.08,dk,0)
    def mk2():
        mk()
        if beams: [ray((-4.02,s*1.30,.95),(-14.5,s*1.4,.3),.16,1.2,.09,"#fff3d8") for s in (-1,1)]
    g=grp(mk2)
    for x in WHEEL:
        for s in (-1,1):
            def wl():
                rb=mat('#10121a',.55);o=cyl(0,0,0,WR,.60,rb,.06,(PI/2,0,0));n=48
                V=[(r*math.cos(2*PI*i/n),0,r*math.sin(2*PI*i/n)) for r in (WR-.05,.46) for i in range(n)];d=solid([(a,s*.302,c) for a,_,c in V],[((i,(i+1)%n,n+(i+1)%n,n+i) if s>0 else (n+i,n+(i+1)%n,(i+1)%n,i)) for i in range(n)]);me=d.data;me.materials.clear();me.materials.append(skin(tp,.1,.6));u=me.uv_layers.new(name='paint')
                for l in me.loops: v=me.vertices[l.vertex_index].co;u.data[l.index].uv=(.5-s*v.x/WR/2,.5+v.z/WR/2)
                bk=mat('#05070b',.7);rm=mat('#5b6472',.3);cyl(0,s*.08,0,.43,.2,bk,0,(PI/2,0,0))
                P=[];m_=10                                                                         # steel wheel with ten slots
                for k in range(m_): a=2*PI*k/m_;o=box(.31*math.cos(a),s*.25,.31*math.sin(a),.30,.10,.085,rm,.015);o.rotation_euler=(0,-a,0)
                n=40;V=[(r*math.cos(2*PI*i/n),s*yy,r*math.sin(2*PI*i/n)) for r,yy in ((.475,.20),(.475,.315),(.42,.315),(.42,.20)) for i in range(n)];o=solid(V,[(j*n+i,j*n+(i+1)%n,((j+1)%4)*n+(i+1)%n,((j+1)%4)*n+i) for j in range(4) for i in range(n)],rm);smooth(o)
                cyl(0,s*.26,0,.19,.12,rm,.02,(PI/2,0,0));[cyl(.115*math.cos(a),s*.335,.115*math.sin(a),.028,.05,mat('#ffd02e',.35),0,(PI/2,0,0)) for a in [2*PI*k/5+.3 for k in range(5)]];cyl(0,s*.33,0,.05,.05,bk,0,(PI/2,0,0))
            w=grp(wl);w.parent=g;w.location=(x,s*1.50,WR);w.rotation_euler=(0,-.5-x,0);W_.append(w)
    ST.pbr(g);return g,W_,PART
