"""SEE YOU NEXT YEAR: every place and prop, square Roblox blocks. Builds on the street, car and light tools of SAVE ME A SEAT."""
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.append(HERE+'/../mom_birthday')
from film import *
import film as F,sets as ST
from mathutils import Euler
NAVY,DEEP='#0f1d3f','#0a1430'
GREEN='#1f6b4a';ST.PBR.update({GREEN:(.3,1.,.3,(260,.05)),'#f0e6cf':(0,.8,.3,None)})
def say(t,x,y,z,s,m,turn=180):
    """words on something; turn=180 faces the camera side (+y), -90 faces -x"""
    a=set(sc.objects);txt(t,x,y,z,s,m)
    for o in set(sc.objects)-a: o.rotation_euler=(PI/2,0,q(turn))
class Nodes:
    """short way to wire a texture"""
    def __init__(s,m): s.N=m.node_tree.nodes;s.L=m.node_tree.links.new
    def put(s,v,i):
        if isinstance(v,(int,float)): i.default_value=v
        else: s.L(v,i)
    def m(s,op,*a):
        n=s.N.new('ShaderNodeMath');n.operation=op
        for k,v in enumerate(a): s.put(v,n.inputs[k])
        return n.outputs[0]
    def noise(s,vec,scale,det=4,stretch=(1,1,1),lo=.35,hi=.65,a=0.,b=1.):
        mp=s.N.new('ShaderNodeMapping');s.L(vec,mp.inputs[0]);mp.inputs['Scale'].default_value=stretch;n=s.N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=det;s.L(mp.outputs[0],n.inputs['Vector']);return s.map(n.outputs[0],lo,hi,a,b)
    def map(s,v,lo,hi,a,b): r=s.N.new('ShaderNodeMapRange');s.put(v,r.inputs[0]);[setattr(r.inputs[i+1],'default_value',x) for i,x in enumerate((lo,hi,a,b))];return r.outputs[0]
    def tint(s,c,k):
        """colour c made lighter or darker by k"""
        v=s.N.new('ShaderNodeVectorMath');v.operation='SCALE'
        if isinstance(c,(str,tuple)): v.inputs[0].default_value=rgb(c)[:3] if isinstance(c,str) else c
        else: s.L(c,v.inputs[0])
        s.put(k,v.inputs['Scale']);return v.outputs[0]
    def mix(s,f,a,b):
        n=s.N.new('ShaderNodeMix');n.data_type='RGBA';s.put(f,n.inputs[0])
        for v,i in ((a,6),(b,7)):
            if isinstance(v,str): n.inputs[i].default_value=rgb(v)
            else: s.L(v,n.inputs[i])
        return n.outputs[2]
    def bump(s,h,st,d=.05): b=s.N.new('ShaderNodeBump');b.inputs['Strength'].default_value=st;b.inputs['Distance'].default_value=d;s.L(h,b.inputs['Height']);return b.outputs[0]
def wall_uv(w):
    """across / up coordinates on any side of a block"""
    tc=w.N.new('ShaderNodeTexCoord');a,b=w.N.new('ShaderNodeSeparateXYZ'),w.N.new('ShaderNodeSeparateXYZ');w.L(tc.outputs['Object'],a.inputs[0]);w.L(tc.outputs['Normal'],b.inputs[0]);x,y,z=a.outputs;sx=w.m('GREATER_THAN',w.m('ABSOLUTE',b.outputs[0]),.6);sz=w.m('GREATER_THAN',w.m('ABSOLUTE',b.outputs[2]),.6)
    u=w.m('ADD',w.m('MULTIPLY',x,w.m('SUBTRACT',1,sx)),w.m('MULTIPLY',y,sx));v=w.m('ADD',w.m('MULTIPLY',z,w.m('SUBTRACT',1,sz)),w.m('MULTIPLY',y,sz));return tc.outputs['Object'],u,v
def steel(c='#a8402f',pw=3.,ph=3.,rv=.5):
    """heavy painted bridge steel: bolted plates, rows of rivets, rain streaks and a little rust"""
    k=('steel',c,pw,ph)
    if k in ST.M: return ST.M[k]
    m=bpy.data.materials.new('steel');m.use_nodes=True;w=Nodes(m);b=w.N['Principled BSDF'];P,u,v=wall_uv(w);ed=lambda a,p:w.m('ABSOLUTE',w.m('SUBTRACT',w.m('FRACT',w.m('DIVIDE',a,p)),.5))
    eu,ev=ed(u,pw),ed(v,ph);seam=w.m('MAXIMUM',w.m('GREATER_THAN',eu,.5-.045/pw),w.m('GREATER_THAN',ev,.5-.045/ph))
    def dots(e,p,a): d=w.m('MULTIPLY',w.m('SUBTRACT',e,.5-.24/p),p);f=w.m('MULTIPLY',w.m('SUBTRACT',w.m('FRACT',w.m('DIVIDE',a,rv)),.5),rv);return w.map(w.m('SQRT',w.m('ADD',w.m('MULTIPLY',d,d),w.m('MULTIPLY',f,f))),.055,.10,1,0)
    riv=w.m('MAXIMUM',dots(eu,pw,v),dots(ev,ph,u));blot=w.noise(P,.35,5,a=.72,b=1.18);run=w.noise(P,1.1,4,(1,1,.07),.48,.72);grit=w.noise(P,9,3,a=.9,b=1.1)
    col=w.tint(w.tint(c,blot),grit);col=w.mix(w.m('MULTIPLY',run,.5),col,'#5a2a1c');col=w.mix(w.m('MULTIPLY',seam,.75),col,'#2c1414');col=w.mix(w.m('MULTIPLY',riv,.35),col,'#e08a70');w.L(col,b.inputs['Base Color']);w.L(w.m('ADD',.34,w.m('MULTIPLY',run,.35)),b.inputs['Roughness']);b.inputs['Metallic'].default_value=.15
    w.L(w.bump(w.m('SUBTRACT',w.m('ADD',riv,w.m('MULTIPLY',grit,.25)),seam),.8,.10),b.inputs['Normal']);ST.M[k]=m;return m
def concrete(c='#6c768c',wet=None):
    """poured concrete: board lines, stains, and a dark wet green band near the water (wet = its height above the block's middle)"""
    k=('conc',c,wet)
    if k in ST.M: return ST.M[k]
    m=bpy.data.materials.new('conc');m.use_nodes=True;w=Nodes(m);b=w.N['Principled BSDF'];P,u,v=wall_uv(w);ln=w.m('GREATER_THAN',w.m('ABSOLUTE',w.m('SUBTRACT',w.m('FRACT',w.m('DIVIDE',v,2.4)),.5)),.485);bl=w.noise(P,.4,6,a=.66,b=1.2);run=w.noise(P,.8,4,(1,1,.06),.45,.7);gr=w.noise(P,6,4,a=.88,b=1.1)
    col=w.tint(w.tint(c,bl),gr);col=w.mix(w.m('MULTIPLY',run,.45),col,'#2c3344');col=w.mix(w.m('MULTIPLY',ln,.5),col,'#2a3040')
    if wet is not None: col=w.mix(w.map(w.m('ADD',v,w.m('MULTIPLY',bl,1.2)),wet,wet+1.6,.85,0),col,'#1c2f2c')
    w.L(col,b.inputs['Base Color']);b.inputs['Roughness'].default_value=.72;w.L(w.bump(w.m('SUBTRACT',gr,ln),.5,.12),b.inputs['Normal']);ST.M[k]=m;return m
SKIP=('ray','pool','facade','water','glass','steel','conc','foam','bubble','officer','noob','dad_work','burst')
def texture_all():
    """everything still plain gets a real surface: fine grain, soft wear and uneven shine"""
    n=0
    for m in {ms.material for o in sc.objects if o.type in('MESH','FONT') for ms in o.material_slots if ms.material}:
        if m.name.startswith(SKIP) or not m.use_nodes or m.get('tex'): continue
        b=m.node_tree.nodes.get('Principled BSDF')
        if not b or b.inputs['Emission Strength'].default_value>.3 or b.inputs['Normal'].is_linked: continue
        m['tex']=1;w=Nodes(m);P=w.N.new('ShaderNodeTexCoord').outputs['Object'];ro=b.inputs['Roughness'].default_value;lum=sum(b.inputs['Base Color'].default_value[:3])/3;lo_,hi_=(.95,1.03) if lum>.45 else ((.80,1.14) if ro>.3 else (.90,1.06));gr=w.noise(P,16,3);bl=w.noise(P,1.7,5,a=lo_,b=hi_)
        if not b.inputs['Base Color'].is_linked: w.L(w.tint(tuple(b.inputs['Base Color'].default_value)[:3],w.m('MULTIPLY',bl,w.m('ADD',.95,w.m('MULTIPLY',gr,.1)))),b.inputs['Base Color'])
        if not b.inputs['Roughness'].is_linked: w.L(w.m('ADD',max(ro-.05,.03),w.m('MULTIPLY',gr,.14 if ro>.2 else .05)),b.inputs['Roughness'])
        w.L(w.bump(w.m('ADD',gr,bl),.22 if ro>.3 else .07,.03),b.inputs['Normal']);n+=1
    return n
def bars(S,m):
    """many square beams as one thing: (from, to, width)"""
    V,F_=[],[]
    for p,q_,t in S:
        p,q_=Vector(p),Vector(q_);d=(q_-p).normalized();a=d.cross(Vector((0,1,0)) if abs(d.y)<.9 else Vector((1,0,0))).normalized()*t/2;c=d.cross(a).normalized()*t/2;n=len(V)
        V+=[e+x for e in (p,q_) for x in (-a-c,a-c,a+c,-a+c)];F_+=[tuple(n+i for i in f) for f in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]
    me=bpy.data.meshes.new('bars');me.from_pydata(V,[],F_);o=bpy.data.objects.new('bars',me);sc.collection.objects.link(o);me.materials.append(m);return o
def emit(c,e): return mat(c,.5,e)
def night_sky(glow='#56608e',k=1.):
    """clear night lit by a real HDRI sky photo (milky way, city glow low down) with small sharp stars, seen by reflections too"""
    w=bpy.data.worlds.new('sky');sc.world=w;w.use_nodes=True;nt=w.node_tree;N=nt.nodes;L=nt.links.new;bg=N['Background'];tc=N.new('ShaderNodeTexCoord');se=N.new('ShaderNodeSeparateXYZ');L(tc.outputs['Generated'],se.inputs[0])
    r=N.new('ShaderNodeValToRGB');L(se.outputs[2],r.inputs[0]);e=r.color_ramp.elements;e[0].position=0.;e[0].color=rgb(glow);e[1].position=.55;e[1].color=rgb('#0a1638');m=e.new(.14);m.color=rgb('#16306a');m2=e.new(.05);m2.color=rgb('#2c4680')
    hd=N.new('ShaderNodeTexEnvironment');hd.image=bpy.data.images.load(HERE+'/night_sky.hdr',check_existing=True);L(tc.outputs['Generated'],hd.inputs[0]);lp=N.new('ShaderNodeLightPath')                # the HDRI lights the scene; the eye and the water see the blue sky
    v=N.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=105;L(tc.outputs['Generated'],v.inputs['Vector']);s=N.new('ShaderNodeMapRange');L(v.outputs['Distance'],s.inputs[0]);s.inputs[1].default_value=.0;s.inputs[2].default_value=.095;s.inputs[3].default_value=1.;s.inputs[4].default_value=0
    h=N.new('ShaderNodeSeparateColor');L(v.outputs['Color'],h.inputs[0]);g=N.new('ShaderNodeMath');g.operation='GREATER_THAN';L(h.outputs[0],g.inputs[0]);g.inputs[1].default_value=.52;q_=N.new('ShaderNodeMath');q_.operation='MULTIPLY';L(s.outputs[0],q_.inputs[0]);L(g.outputs[0],q_.inputs[1]);q2=N.new('ShaderNodeMath');q2.operation='MULTIPLY';L(q_.outputs[0],q2.inputs[0]);q2.inputs[1].default_value=2.2
    mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='ADD';mx.inputs[0].default_value=1;L(r.outputs[0],mx.inputs[6]);cb=N.new('ShaderNodeCombineColor');[L(q2.outputs[0],cb.inputs[i]) for i in range(3)];L(cb.outputs[0],mx.inputs[7]);hm=N.new('ShaderNodeMix');hm.data_type='RGBA';L(lp.outputs['Is Diffuse Ray'],hm.inputs[0]);L(mx.outputs[2],hm.inputs[6]);g2=N.new('ShaderNodeVectorMath');g2.operation='SCALE';g2.inputs['Scale'].default_value=1.6;L(hd.outputs[0],g2.inputs[0]);L(g2.outputs[0],hm.inputs[7]);L(hm.outputs[2],bg.inputs[0]);bg.inputs[1].default_value=k;d=bpy.data.lights.new('moonlight','SUN');d.energy=.55;d.angle=.05;d.color=rgb('#a9c0ff')[:3];o=bpy.data.objects.new('moonlight',d);sc.collection.objects.link(o);o.rotation_euler=Vector((-.75,-.55,-.42)).to_track_quat('-Z','Y').to_euler();o.visible_glossy=False
def moon(x,y,z,s=9.): return grp(lambda:(box(x,y,z,s,.5,s,emit('#fff6d8',1.7),.9),box(x+s*.2,y+.3,z+s*.18,s*.22,.2,s*.22,emit('#ece0b8',1.35),.1),box(x-s*.2,y+.3,z-s*.12,s*.16,.2,s*.16,emit('#ece0b8',1.35),.1),box(x+s*.1,y+.3,z-s*.28,s*.12,.2,s*.12,emit('#ece0b8',1.35),.05)))
def facade(kind,haze):
    """walls of a far tower: real floors and rows of small windows, some lit, some dark, whole office floors left on. haze = how much night air is in front"""
    wall,ww,wh,rough,pl,gl=dict(glass=('#16263f',.86,.66,.12,.34,.5),stone=('#3b3a44',.50,.52,.7,.30,.12),brick=('#45302c',.44,.50,.8,.26,.1),pale=('#4c5566',.60,.46,.55,.33,.2))[kind]
    m=bpy.data.materials.new('facade');m.use_nodes=True;nt=m.node_tree;N=nt.nodes;L=nt.links.new;b=N['Principled BSDF']
    def M(op,a,c=None,d=None):
        n=N.new('ShaderNodeMath');n.operation=op
        for k,v in enumerate((a,c,d)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[k].default_value=v
            else: L(v,n.inputs[k])
        return n.outputs[0]
    at=N.new('ShaderNodeAttribute');at.attribute_name='wall';se=N.new('ShaderNodeSeparateXYZ');L(at.outputs['Vector'],se.inputs[0]);u,v,sd=se.outputs
    fu,fv=M('FLOOR',u),M('FLOOR',v);pu,pv=M('SUBTRACT',u,fu),M('SUBTRACT',v,fv)
    def rnd(a,c,k):
        cb=N.new('ShaderNodeCombineXYZ');L(a,cb.inputs[0]) if not isinstance(a,(int,float)) else None;L(c,cb.inputs[1]);L(M('ADD',sd,k),cb.inputs[2]);w=N.new('ShaderNodeTexWhiteNoise');w.noise_dimensions='3D';L(cb.outputs[0],w.inputs[0]);return w.outputs['Value']
    win=M('MULTIPLY',M('LESS_THAN',M('ABSOLUTE',M('SUBTRACT',pu,.5)),ww/2),M('LESS_THAN',M('ABSOLUTE',M('SUBTRACT',pv,.5)),wh/2));win=M('MULTIPLY',win,M('GREATER_THAN',v,0.))
    r1=rnd(fu,fv,.3);fl=rnd(0,fv,7.7);r2=rnd(fu,fv,3.1);r3=rnd(M('FLOOR',M('DIVIDE',u,3)),fv,5.9)                                      # flats (groups of 3 windows), single rooms, full floors
    on=M('MAXIMUM',M('GREATER_THAN',r1,1-pl*.55),M('MAXIMUM',M('GREATER_THAN',r3,1-pl*.55),M('MULTIPLY',M('GREATER_THAN',fl,.93),M('GREATER_THAN',r1,.15))));lev=M('MULTIPLY',M('ADD',M('POWER',r2,2.2),.14),M('MULTIPLY',on,win))
    cr=N.new('ShaderNodeValToRGB');L(rnd(fu,fv,11.3),cr.inputs[0]);e=cr.color_ramp;e.interpolation='CONSTANT';e.elements[0].color=rgb('#ffbe6e');e.elements[1].position=.45;e.elements[1].color=rgb('#ffd99c')
    for p,c in ((.72,'#fff0d2'),(.88,'#cfe2ff')): q_=e.elements.new(p);q_.color=rgb(c)
    mx=N.new('ShaderNodeMix');mx.data_type='RGBA';L(win,mx.inputs[0]);mx.inputs[6].default_value=rgb(wall);mx.inputs[7].default_value=rgb('#0c1830');w_=Nodes(m);gp=N.new('ShaderNodeNewGeometry').outputs['Position'];dirt=w_.noise(gp,.16,5,a=.62,b=1.25);run=w_.noise(gp,.9,3,(1,1,.05),.42,.7,1.,.62);slab=M('LESS_THAN',pv,.13);pil=M('LESS_THAN',M('ABSOLUTE',M('SUBTRACT',M('FRACT',M('DIVIDE',u,4)),.0)),.06)
    wc=w_.tint(w_.tint(wall,dirt),run);wc=w_.mix(M('MULTIPLY',M('MAXIMUM',slab,pil),.55),wc,dict(glass='#5b7296',stone='#7d7a84',brick='#8f6a5c',pale='#8f9ab0')[kind]);L(wc,mx.inputs[6]);sill=M('MULTIPLY',M('LESS_THAN',M('ABSOLUTE',M('SUBTRACT',pv,.5-wh/2-.05)),.05),M('LESS_THAN',M('ABSOLUTE',M('SUBTRACT',pu,.5)),ww/2+.06))
    L(w_.bump(M('SUBTRACT',M('ADD',M('MAXIMUM',slab,M('MAXIMUM',pil,sill)),M('MULTIPLY',dirt,.3)),win),.7,.25),b.inputs['Normal'])
    L(mx.outputs[2],b.inputs['Base Color']);L(M('SUBTRACT',rough,M('MULTIPLY',win,rough-.1)),b.inputs['Roughness'])
    L(cr.outputs[0],b.inputs['Emission Color']);L(M('MULTIPLY',lev,3.4*(1-haze*.55)),b.inputs['Emission Strength'])
    air=N.new('ShaderNodeEmission');air.inputs[0].default_value=rgb('#2d4c86');g=N.new('ShaderNodeNewGeometry');sp=N.new('ShaderNodeSeparateXYZ');L(g.outputs['Position'],sp.inputs[0]);air.inputs[1].default_value=.55;ms=N.new('ShaderNodeMixShader')
    ms.inputs[0].default_value=haze;L(b.outputs[0],ms.inputs[1]);L(air.outputs[0],ms.inputs[2]);L(ms.outputs[0],N['Material Output'].inputs[0]);return m
def city(y=-260,x0=-230,x1=230,z=0,seed=4,k=1.,hi=62):
    """a real-looking skyline across the water: three rows fading into the night air, stepped towers, roof tanks and masts, and a lamp-lit waterfront"""
    R=random.Random(seed);G={};roof=[];mast=[];red=[];crown=[];FL,WN=.95*k,.85*k
    def tower(x,yy,z0,w,d,h,key,sd):
        V,F_,A=G.setdefault(key,([],[],[]));n=max(3,round(w/WN));m=max(3,round(d/WN));f=max(2,round(h/FL));X0,X1,Y0,Y1=x-w/2,x+w/2,yy-d/2,yy+d/2
        for a,c,l in (((X1,Y1),(X0,Y1),n),((X0,Y1),(X0,Y0),m),((X1,Y0),(X1,Y1),m),((X0,Y0),(X1,Y0),n)):
            b=len(V);V.extend([(*a,z0),(*c,z0),(*c,z0+h),(*a,z0+h)]);F_.append((b,b+1,b+2,b+3));A.extend([(0,0,sd),(l,0,sd),(l,f,sd),(0,f,sd)])
        b=len(V);V.extend([(X0,Y0,z0+h),(X1,Y0,z0+h),(X1,Y1,z0+h),(X0,Y1,z0+h)]);F_.append((b,b+1,b+2,b+3));A.extend([(0,-1,sd)]*4)
        roof.append((x,yy+d/2-.1*k,z0+h+.2*k,w*1.02,.5*k,.5*k))
    for row,(dy,haze,lo,top,gap) in enumerate(((-58,.52,26,hi*1.25,.92),(-28,.28,18,hi*.95,1.),(0,.08,9,hi*.50,1.06))):
        x=x0-R.uniform(0,8)
        while x<x1:
            w=R.uniform(7,15)*k;d=R.uniform(7,11)*k;c=math.exp(-((x-R.choice((-40,55)))/95)**2);h=(lo+(top-lo)*R.random()**1.9*(.45+.55*c))*k;kind=R.choice(('glass','glass','stone','pale','brick') if h>24*k else ('brick','stone','pale','brick'));key=(kind,haze);sd=R.uniform(0,900);X,Yy=x+w/2,y+dy*k+R.uniform(-4,4)*k
            if h>34*k and R.random()<.6:                                          # steps back towards the top
                a=h*R.uniform(.5,.66);b_=(h-a)*R.uniform(.55,.75);tower(X,Yy,z,w,d,a,key,sd);tower(X,Yy,z+a,w*.78,d*.78,b_,key,sd+3);tower(X,Yy,z+a+b_,w*.5,d*.5,h-a-b_,key,sd+6);tw=w*.5
            else: tower(X,Yy,z,w,d,h,key,sd);tw=w
            zt=z+h
            if R.random()<.8: roof.append((X+R.uniform(-.2,.2)*tw,Yy,zt+.7*k,tw*R.uniform(.25,.45),d*.3,1.4*k))
            if kind in('brick','stone') and R.random()<.45: t=X+R.choice((-1,1))*tw*.28;roof.append((t,Yy+1*k,zt+1.9*k,1.5*k,1.5*k,1.5*k));mast+=[(t+q_*k,Yy+1*k,zt+.6*k,.16*k,.16*k,1.2*k) for q_ in (-.55,.55)]
            if h>40*k and R.random()<.65: l=R.uniform(6,13)*k;mast.append((X,Yy,zt+l/2,.34*k,.34*k,l));red.append((X,Yy,zt+l,.6*k,.6*k,.6*k))
            if kind=='glass' and h>30*k and R.random()<.35: crown.append((X,Yy+d*(.5 if tw==w else .25)+.06,zt-.5*k,tw,.12,.5*k))
            x+=w*gap+(R.uniform(.5,3)*k if row==2 else 0)
    for (kind,haze),(V,F_,A) in G.items():
        me=bpy.data.meshes.new('towers');me.from_pydata(V,[],F_);a=me.attributes.new('wall','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',[c for v in A for c in v]);o=bpy.data.objects.new('towers',me);sc.collection.objects.link(o);me.materials.append(facade(kind,haze))
    many(roof,mat('#26304a',.7,.05));many(mast,mat('#3a4560',.5,.08));many(red or [(0,y-90,z,.1,.1,.1)],emit('#ff4038',4.))
    if crown: many(crown,emit('#bcd8ff',1.5))
    W=x1-x0;X=(x0+x1)/2;f=y+13*k;box(X,f-3*k,z+.55*k,W,12*k,1.5*k,mat('#4a5064',.8,0,'stone'),0);box(X,f+3.05*k,z+1.5*k,W,.12*k,.12*k,mat('#7a8398',.5),0)                       # the waterfront: quay, rail, lamps, trees, lit shops
    n=int(W/(7*k));many([(x0+i*7*k,f+2.2*k,z+2.9*k,.14*k,.14*k,3.2*k) for i in range(n)],mat('#1b2338',.5));many([(x0+i*7*k,f+2.2*k,z+4.5*k,.5*k,.5*k,.42*k) for i in range(n)],emit('#ffc98a',5.))
    T=[[],[],[]]
    for i in range(int(W/(4.2*k))):
        if R.random()<.72: t=x0+(i+R.uniform(.1,.9))*4.2*k;s_=R.uniform(1.6,2.7)*k;yy=f-R.uniform(.5,3)*k;T[i%3]+=[(t,yy,z+1.3*k+s_*.9,s_*1.3,s_*1.2,s_),(t+s_*.15,yy,z+1.3*k+s_*1.5,s_*.85,s_*.8,s_*.7)];mast.append((t,yy,z+1.8*k,.3*k,.3*k,1.5*k))
    for q_,c in zip(T,('#1f4038','#24483a','#1b3836')): many(q_,mat(c,.9,.10)) if q_ else None
    S_={0:[],1:[],2:[]};t=x0
    while t<x1: w=R.uniform(2,5)*k;S_[R.choice((0,0,1,2))].append((t,f-4.2*k,z+2.1*k,w*.86,.1,1.1*k));t+=w*R.uniform(1.,2.1)
    for i,(c,e) in enumerate((('#ffc27a',2.),('#ff9a6a',1.7),('#a9d4ff',1.5))): many(S_[i],emit(c,e))
def water(z=0.,size=700,see=.0,rough=.045,bump=.30,scale=.16,rip=(),sheet=None):
    """calm night water that mirrors everything; see = how far you can look into it; rip = things touching it (x, y, rx, ry, strength, turn): the water presses in round them and rings run outwards"""
    if sheet:
        import numpy as np
        x0,x1,y0,y1,fn=sheet;st=.34;nx,ny=int((x1-x0)/st),int((y1-y0)/st);gx,gy=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y0,y1,ny));V=np.stack([gx.ravel(),gy.ravel(),np.full(nx*ny,z)],1);I=np.arange((nx-1)*(ny-1));I=I+I//(nx-1);F_=np.stack([I,I+1,I+nx+1,I+nx],1);S_=size/2;n=len(V)
        R_=[(-S_,-S_,S_,y0),(-S_,y1,S_,S_),(-S_,y0,x0,y1),(x1,y0,S_,y1)];V2=[(a_,b_,z) for a,b,c,d in R_ for a_,b_ in ((a,b),(c,b),(c,d),(a,d))]
        me=bpy.data.meshes.new('sea');me.from_pydata(V.tolist()+V2,[],F_.tolist()+[tuple(n+i*4+k for k in range(4)) for i in range(4)]);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));o=bpy.data.objects.new('sea',me);sc.collection.objects.link(o);me.materials.append(None);at=me.attributes.new('white','FLOAT','POINT');SEA.append((me,at,V,fn,len(V2),z,(gx.ravel(),gy.ravel()),(x0,x1,y0,y1)))
    else: o=many([(0,0,z-.05,size,size,.1)],mat('#071a33',rough,0))
    m=bpy.data.materials.new('water');m.use_nodes=True;nt=m.node_tree;N=nt.nodes;L=nt.links.new;b=N['Principled BSDF'];b.inputs['Base Color'].default_value=rgb('#06182f');b.inputs['Roughness'].default_value=rough;b.inputs['IOR'].default_value=1.5;b.inputs['Specular IOR Level'].default_value=.75
    g=N.new('ShaderNodeNewGeometry');hs=[];WAVES.clear()
    for sc_,st,dt in ((scale,1.,2),(scale*3.1,.35,3)):
        mp=N.new('ShaderNodeMapping');L(g.outputs['Position'],mp.inputs[0]);mp.inputs['Scale'].default_value=(.55,1,1);n=N.new('ShaderNodeTexNoise');n.noise_dimensions='4D';n.inputs['Scale'].default_value=sc_;n.inputs['Detail'].default_value=dt;n.inputs['Distortion'].default_value=.6;L(mp.outputs[0],n.inputs['Vector']);x=N.new('ShaderNodeMath');x.operation='MULTIPLY';L(n.outputs[0],x.inputs[0]);x.inputs[1].default_value=st;hs.append(x.outputs[0]);WAVES.append((n.inputs['W'],.5*dt))
    a=N.new('ShaderNodeMath');L(hs[0],a.inputs[0]);L(hs[1],a.inputs[1]);w=Nodes(m);H_=a.outputs[0];PHASE.clear();sp=N.new('ShaderNodeSeparateXYZ');L(g.outputs['Position'],sp.inputs[0])
    for x,y,rx,ry,am,tu in rip:
        c_,s_=math.cos(q(tu)),math.sin(q(tu));dx,dy=w.m('SUBTRACT',sp.outputs[0],x),w.m('SUBTRACT',sp.outputs[1],y);u=w.m('DIVIDE',w.m('ADD',w.m('MULTIPLY',dx,c_),w.m('MULTIPLY',dy,s_)),rx);v=w.m('DIVIDE',w.m('SUBTRACT',w.m('MULTIPLY',dy,c_),w.m('MULTIPLY',dx,s_)),ry);d=w.m('SQRT',w.m('ADD',w.m('MULTIPLY',u,u),w.m('MULTIPLY',v,v)));o_=w.m('MULTIPLY',w.m('MAXIMUM',w.m('SUBTRACT',d,1),0),min(rx,ry))
        ph=N.new('ShaderNodeValue');PHASE.append(ph.outputs[0]);wob=w.m('MULTIPLY',hs[0],1.6);ring=w.m('MULTIPLY',w.m('SINE',w.m('SUBTRACT',w.m('ADD',w.m('MULTIPLY',o_,2.6),wob),ph.outputs[0])),w.m('EXPONENT',w.m('MULTIPLY',o_,-.17)));dip=w.m('MULTIPLY',w.m('EXPONENT',w.m('MULTIPLY',w.m('MULTIPLY',o_,o_),-.9)),-1.9);H_=w.m('ADD',H_,w.m('MULTIPLY',w.m('ADD',ring,dip),am))
    bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=1.6;L(H_,bp.inputs['Height']);L(bp.outputs[0],b.inputs['Normal'])
    if see:
        t=N.new('ShaderNodeBsdfTransparent');t.inputs[0].default_value=rgb('#4f9fc0');lw=N.new('ShaderNodeFresnel');lw.inputs[0].default_value=1.33;L(bp.outputs[0],lw.inputs['Normal']);q1=N.new('ShaderNodeMath');q1.operation='SUBTRACT';q1.inputs[0].default_value=1;L(lw.outputs[0],q1.inputs[1]);q2=N.new('ShaderNodeMath');q2.operation='MULTIPLY';L(q1.outputs[0],q2.inputs[0]);q2.inputs[1].default_value=see;mx=N.new('ShaderNodeMixShader');L(q2.outputs[0],mx.inputs[0]);L(b.outputs[0],mx.inputs[1]);L(t.outputs[0],mx.inputs[2]);L(mx.outputs[0],N['Material Output'].inputs[0]);many([(0,0,z-60,size,size,.1)],mat('#04101f',.9))
    if sheet:
        w=Nodes(m);at=N.new('ShaderNodeAttribute');at.attribute_name='white';fo=N.new('ShaderNodeBsdfDiffuse');fo.inputs[0].default_value=rgb('#dbe9f6');n1=w.noise(g.outputs['Position'],1.5,8,lo=.3,hi=.7);n2=w.noise(g.outputs['Position'],7.,3,lo=.3,hi=.7,a=.6,b=1.);f=w.m('MULTIPLY',w.map(w.m('ADD',n1,at.outputs['Fac']),.95,1.25,0,.92),n2);mx=N.new('ShaderNodeMixShader');ot=N['Material Output'].inputs[0];L(ot.links[0].from_socket,mx.inputs[1]);L(fo.outputs[0],mx.inputs[2]);L(f,mx.inputs[0]);L(mx.outputs[0],ot)
    o.data.materials[0]=m;return o
SEA=[]
def sea(t):
    import numpy as np
    for me,at,V,fn,extra,z,(gx,gy),(x0,x1,y0,y1) in SEA:
        h,wh=fn(gx,gy,t,np);ed=np.minimum(np.minimum(gx-x0,x1-gx),np.minimum(gy-y0,y1-gy));ed=np.clip(ed/5,0,1);ed=ed*ed*(3-2*ed);W=V.copy();W[:,2]=z+h*ed;me.vertices.foreach_set('co',np.concatenate([W.ravel(),np.array([c for v in me.vertices[len(V):] for c in v.co])]));at.data.foreach_set('value',np.concatenate([wh,np.zeros(extra)]));me.update()
WAVES,PHASE=[],[]
def waves(t): [setattr(s,'default_value',t*3.4) for s in PHASE];[setattr(s,'default_value',t*v) for s,v in WAVES]
def prism(P,a,b,m,bev,seg=4):
    """a flat outline (x,z) pulled sideways from y=a to y=b with soft edges"""
    n=len(P);o=ST._new([(x,a,z) for x,z in P]+[(x,b,z) for x,z in P],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],(0,0,0),(0,0,0),m,bev)
    for p in o.data.polygons: p.use_smooth=True
    if bev: q_=o.modifiers[0];q_.segments=seg;q_.limit_method='ANGLE';q_.angle_limit=.6;q_.harden_normals=True
    return o
def wagon(lights=True,open_=(),paint=GREEN):
    """Dad's old square family wagon: dark green, cream stripe, roof rack, square lamps. Faces -x. open_ = windows wound down: 'R' near side (+y), 'L' far side"""
    WX=(-2.45,2.55);W_=[]
    def mk():
        r=mat(paint,.16);cr=mat('#f0e6cf',.35);ch=mat('#cfd6de',.1);dk=mat('#10141f',.4);nv=mat('#1d2c46',.3);sm=mat('#12402d',.35);gl=ST.GL[0] if ST.GL else ST.glass();st=mat('#8a5a3c',.7)
        arch=lambda c:[(c+.82*math.cos(a),.69+.82*math.sin(a)) for a in [PI*i/36 for i in range(37)]]
        P=[(-3.85,.56),(-3.88,1.7),(-3.72,1.86),(-1.5,2.0),(3.9,2.0),(4.0,1.9),(3.98,.6),(WX[1]+.82,.5)]+arch(WX[1])+[(WX[1]-.82,.44),(WX[0]+.82,.44)]+arch(WX[0])+[(WX[0]-.82,.5)];prism(P,1.55,-1.55,r,.07)
        for x in WX: box(x,0,.95,1.62,2.2,1.1,dk,0)
        for s in (-1,1):
            b,t=s*1.43,s*1.24;beam((-1.5,b,1.93),(-.72,t,3.2),.14,.16,r,.03);beam((3.86,b,1.93),(3.5,t,3.2),.16,.17,r,.03)
            for x in (.42,1.72): beam((x,b,1.93),(x,t,3.2),.13,.11,r,.02)
            z0,z1=2.0,3.18
            for x0,x1,u0,u1,tag in ((-1.44,.38,-.7,.38,'f'),(.48,1.66,.48,1.66,'m'),(1.78,3.8,1.78,3.46,'b')):
                if tag=='f' and ('R' if s>0 else 'L') in open_: continue
                ST._new([(x0,b,z0),(x1,b,z0),(u1,t,z1),(u0,t,z1)],[(0,1,2,3)],(0,0,0),(0,0,0),gl,0)
            box(1.18,s*1.47,2.015,5.3,.07,.05,ch,.015);[(box(x,s*1.56,1.16,w_,.03,.34,cr,.01),box(x,s*1.565,1.16,w_,.03,.05,nv,0)) for x,w_ in ((.05,3.2),(3.7,.5),(-3.56,.5))]
            for x in (-1.02,.42,1.72): box(x,s*1.552,1.24,.022,.014,1.34,sm,0)
            for x in (.16,1.46): box(x,s*1.59,1.72,.3,.07,.07,ch,.025)
            box(-1.12,s*1.74,2.18,.2,.36,.28,r,.05);box(-1.01,s*1.74,2.18,.02,.28,.2,ch,0);box(1.5,s*1.05,3.5,3.6,.07,.07,ch,.02)
            for x in (-.1,1.,2.1,3.1): box(x,s*1.05,3.42,.08,.08,.16,ch,.01)
        prism([(-.8,3.17),(-.7,3.29),(3.46,3.29),(3.58,3.17)],1.31,-1.31,r,.045)
        for x in (.45,1.55,2.65): box(x,0,3.5,.07,2.1,.05,ch,.01)
        for x0,x1 in ((-1.5,-.74),(3.88,3.52)): ST._new([(x0,-1.4,2.0),(x0,1.4,2.0),(x1,1.22,3.18),(x1,-1.22,3.18)],[(0,1,2,3)],(0,0,0),(0,0,0),gl,0)
        for x in (.55,1.95): [box(x,y,2.2,.2,.95,.8,st,.06) or box(x+.02,y,2.72,.14,.45,.24,st,.04) for y in (-.66,.66)]
        cyl(-.62,-.64,2.34,.27,.05,dk,.01,(0,q(68),0))
        for s in (-1,1):                                                                     # square lamps, orange corners
            box(-3.9,s*1.1,1.34,.08,.72,.56,ch,.03);box(-3.94,s*1.1,1.34,.06,.6,.44,mat('#fff8e2',.25,15. if lights else .25),.03);box(-3.82,s*1.5,1.34,.2,.12,.4,mat('#ffa23a',.3,.6),.02);box(4.0,s*1.34,1.4,.06,.26,.72,mat('#ff4d4d',.25,1.5 if lights else .2),.02)
        box(-3.9,0,1.34,.06,1.4,.5,dk,0);[box(-3.94,0,1.15+i*.095,.05,1.38,.035,ch,0) for i in range(5)];box(-3.97,0,1.34,.05,.2,.2,mat('#f0e6cf',.35),.02)
        box(-4.0,0,.72,.42,3.36,.32,ch,.07);box(4.08,0,.76,.36,3.36,.32,ch,.07);box(-4.22,0,.72,.03,.76,.22,cr,.01);box(4.28,0,.76,.03,.76,.22,cr,.01);say('2026',-4.24,0,.72,.17,nv,-90)
    def mk2():
        mk()
        if lights: [ray((-4.0,s*1.1,1.34),(-15.5,s*1.3,.7),.28,1.7,.42,'#fff3d8') for s in (-1,1)]
    g=grp(mk2)
    for x in WX:
        for s in (-1,1):
            def wl():
                cyl(0,0,0,.69,.56,mat('#10121a',.55),.03,(PI/2,0,0));cyl(0,s*.27,0,.44,.06,mat('#f0e6cf',.35),.01,(PI/2,0,0));cyl(0,s*.29,0,.3,.07,mat('#cfd6de',.1),.02,(PI/2,0,0));cyl(0,s*.325,0,.1,.06,mat('#e6eaee',.15),.02,(PI/2,0,0))
                for k in range(5): a=k*PI*.4;cyl(math.cos(a)*.2,s*.325,math.sin(a)*.2,.035,.04,mat('#3a4048',.3),0,(PI/2,0,0))
            w=grp(wl);w.parent=g;w.location=(x,s*1.3,.69);W_.append(w)
    subd(g);ST.pbr(g);return g,W_
def rail(x0,x1,y,hurt=None):
    """bridge railing with square posts; hurt=(a,b) leaves it broken between a and b"""
    m=mat('#8b98b4',.35);P=[];x=x0
    ok=lambda a:hurt is None or not(hurt[0]<a<hurt[1])
    while x<=x1+.01:
        if ok(x): P.append((x,y,1.7,.34,.34,3.4))
        x+=4
    segs=[(x0,x1)] if hurt is None else [(x0,hurt[0]),(hurt[1],x1)]
    for a,b in segs: P+=[((a+b)/2,y,z,b-a,.2,h) for z,h in ((3.35,.3),(2.3,.14),(1.3,.14))]
    many(P,m);box((x0+x1)/2,y,.16,x1-x0,.8,.32,mat('#5d6a86',.5),.03)
    if hurt:
        for a,s in ((hurt[0],1),(hurt[1],-1)):
            for z,l,an in ((3.35,2.6,24),(2.3,1.9,38),(1.3,1.5,12)): o=beam((a,y,z),(a+s*l*math.cos(q(an)),y+.9+.3*z,z-l*math.sin(q(an))),.2,.26,m,.02)
def blamp(x,y,s=1,en=900):
    """tall bridge lamp: square post, arm over the road, warm lamp and its beam"""
    m=mat('#3a4864',.35);box(x,y,6.5,.34,.34,13,m,.03);box(x,y,.5,.8,.8,1,m,.05);box(x,y+s*1.4,12.9,.24,3.,.24,m,.02);box(x,y+s*2.6,12.55,.8,1.3,.3,emit('#ffdf9c',10.),.04);box(x,y+s*2.6,12.8,1.0,1.5,.2,m,.03);ray((x,y+s*2.6,12.4),(x,y+s*2.9,.2),.5,4.,.13)
    if en: point((x,y+s*2.6,11.7),en,'#ffc98a',.5)
def bridge(x0=-120,x1=120,towers=(-62,62),hurt=None,lit=(-20,20),near=True,broken=False):
    """the big suspension bridge along x, deck top z=0: thick riveted towers on concrete piers, a deep truss under the road, fat cables with clamps, paired hangers, lamps, railings"""
    a=mat('#2a3550',.28,0,'stone');st=steel();sd=steel('#8f3526',6,2.1);cb=steel('#b84a36',2.5,9);L_=x1-x0;X=(x0+x1)/2
    box(X,0,-.1,L_,20,.2,a,0);box(X,0,-1.4,L_,21.4,2.4,concrete('#56617a'),.05)
    for s in (-1,1): box(X,s*10.9,-1.7,L_,.6,4.6,st,.05);box(X,s*11.0,.55,L_,1.1,.35,sd,.04);box(X,s*11.0,-4.0,L_,1.3,.4,sd,.04)
    many([(x,0,.02,3.4,.24,.03) for x in range(int(x0)+2,int(x1),8)],mat('#e8ca6a',.4,0,'paint'));many([(X,s*7.6,.02,L_,.18,.03) for s in (-1,1)],mat('#dfe5ec',.35,0,'paint'))
    R=random.Random(3);many([(R.uniform(-40,40),R.uniform(-7,7),.012,R.uniform(.4,1.5),.035,.012) for _ in range(26)],mat('#1a2236',.8))          # a few small thin cracks
    for s in (-1,1): box(X,s*8.9,.12,L_,2.2,.24,concrete('#7a869e'),.02)
    T=[];J=[];Z0,Z1=-4.,-10.5                                                                    # the deep truss that carries the road
    for s in (-1,1):
        T.append(((x0,s*9.8,Z1),(x1,s*9.8,Z1),1.1))
        for k,x in enumerate(range(int(x0),int(x1),7)): T+=[((x,s*9.8,Z0),(x,s*9.8,Z1),.7),((x,s*9.8,Z0 if k%2 else Z1),(x+7,s*9.8,Z1 if k%2 else Z0),.62)];J+=[(x,s*9.8,z,1.9,1.25,1.5) for z in (Z0-.2,Z1)]
    for x in range(int(x0),int(x1),7): T+=[((x,-9.8,Z1),(x,9.8,Z1),.6),((x,-9.8,Z0),(x,9.8,Z0),.9)]
    bars(T,st);many(J,sd)
    rail(x0,x1,-10.4)
    if broken: rail(x0,-28.3,10.4);rail(32.3,x1,10.4);box(2,10.4,.16,60.6,.8,.32,mat('#5d6a86',.5),.03)                       # this stretch of railing belongs to the crash physics
    elif near: rail(x0,x1,10.4,hurt)
    for t in towers:
        for s in (-1,1):
            box(t,s*13.2,18,5.8,4.2,122,st,.15);[box(t+q_*2.6,s*13.2,18,.9,5.,122,sd,.08) for q_ in (-1,1)];[box(t,s*13.2,z,7.2,5.6,1.5,cb,.1) for z in (-8,8,24,40,56,72)];box(t,s*13.2,79.6,7.6,6.,1.6,cb,.15);box(t,s*13.2,81.2,4.6,3.6,2.,st,.15)
        for z in (25,49,73): box(t,0,z,4.4,24,4.6,st,.12);[box(t,0,z+q_*2.5,5.4,24,.7,sd,.05) for q_ in (-1,1)]
        for z0,z1 in ((52,70.5),(28,46.5),(-26,-12)): bars([((t,-11,z0),(t,11,z1),1.7),((t,-11,z1),(t,11,z0),1.7)],st);box(t,0,(z0+z1)/2,2.4,3.4,3.4,sd,.1)
        box(t,0,83,1.2,1.2,1.6,emit('#ff4a4a',6.),.1)
        box(t,0,-42.5,15,40,29,concrete('#6c768c',-9.),.4);box(t,0,-27.6,17,42,1.6,concrete('#7d879c'),.2);box(t,0,-25.6,12,36,2.6,concrete('#747e94'),.25);many([(t+a_*7.8,y_,-42.5,.9,1.5,27) for a_ in (-1,1) for y_ in range(-16,17,8)],mat('#1c2233',.8))
    def cab(x):
        if towers[0]<=x<=towers[1]: u=(x-towers[0])/(towers[1]-towers[0]);return 17+62*(2*u-1)**2
        d=min(abs(x-towers[0]),abs(x-towers[1]));return max(1,79-d*1.15)
    xs=list(range(int(x0),int(x1)+1,6));H=[x for x in xs if all(abs(x-t)>4 for t in towers)]
    bars([((a_,s*13,cab(a_)),(b_,s*13,cab(b_)),1.35) for s in (-1,1) for a_,b_ in zip(xs,xs[1:])],cb);many([(x,s*13,cab(x)-.15,1.,1.9,2.) for s in (-1,1) for x in H],sd);many([(x+q_,s*12.1+s*.9,(cab(x)-1)/2,.12,.12,cab(x)+1) for x in H for s in (-1,1) for q_ in (-.28,.28) if not(broken and s>0 and -31<x<37)],mat('#b9745f',.35,0,'paint'));many([(x,s*12.1,-.6,1.5,2.6,1.3) for x in H for s in (-1,1)],sd)
    many([(x,s*13,cab(x)-1.35,.4,.4,.4) for s in (-1,1) for x in xs],emit('#ffe3a0',6.))
    for x in range(-100,101,20):
        if x0<x<x1: blamp(x,-10.,1,2600 if lit and lit[0]<=x<=lit[1] else 0)
def boat():
    """square Roblox take on a police patrol boat (after the sheet the user sent), facing -x: fat black bumper tube, pale blue hull, slanted white cabin with black windows, blue side with a badge, red and blue light bar, radar mast, two black engines. Water z=0"""
    wh=mat('#dfe5ee',.28);bl=mat('#1f5fd6',.25);lb=mat('#5f95e6',.3);rb=mat('#161a22',.62);dk=mat('#10141d',.25);ch=mat('#cfd6de',.12);dg=mat('#0b1120',.06);fl=mat('#4a74b8',.6,0,'stone')
    def half(x): return 3.2 if x>-2.5 else max(.95,3.2*(1-((-2.5-x)/8.2)**2.3))
    def up(x): return 0 if x>-2.5 else .95*((-2.5-x)/6.9)**1.7
    XS=[8.3,3.,-2.5,-4.6,-6.4,-7.9,-9.0,-9.5]
    def mk():
        V,F_=[],[]                                                                               # hull: flat faceted sides down to a keel
        for x in XS:
            w,u=half(x),up(x);k=-1.35 if x>-5 else -1.35+1.9*((-5-x)/4.5)**1.5
            V+=[(x,w-.15,2.1+u),(x,w*.84,.45+u*.8),(x+.0,0,k),(x,-w*.84,.45+u*.8),(x,-(w-.15),2.1+u)]
        for i in range(len(XS)-1):
            for c in range(4): n=i*5+c;F_.append((n,n+1,n+6,n+5))
        F_+=[(4,3,2,1,0),tuple(range((len(XS)-1)*5,len(XS)*5))];ST._new(V,F_,(0,0,0),(0,0,0),lb,0)
        out=[(x,half(x)-.1) for x in XS];P=[(x,y,2.42) for x,y in out]+[(x,-y,2.42) for x,y in out[::-1]];ST._new(P,[tuple(range(len(P)))],(0,0,0),(0,0,0),fl,0)
        pth=[Vector((x,half(x)+.05,2.0+up(x))) for x in XS]+[Vector((x,-half(x)-.05,2.0+up(x))) for x in XS[::-1]];V,F_=[],[];n=len(pth);R_=.70        # bumper tube, eight flat sides
        for i,p in enumerate(pth):
            d=((pth[min(i+1,n-1)]-pth[i]).normalized()+(pth[i]-pth[max(i-1,0)]).normalized()).normalized();sd=d.cross(Vector((0,0,1))).normalized();V+=[p+sd*R_*math.cos(PI*(2*c+1)/8)+Vector((0,0,1))*R_*math.sin(PI*(2*c+1)/8) for c in range(8)]
        for i in range(n-1):
            for c in range(8): F_.append((i*8+c,i*8+(c+1)%8,i*8+8+(c+1)%8,i*8+8+c))
        F_+=[tuple(range(7,-1,-1)),tuple(range((n-1)*8,n*8))];ST._new(V,F_,(0,0,0),(0,0,0),rb,0)
        for s in (-1,1):
            for x in (7.6,3.6,-1.6): box(x,s*3.26,2.0,.34,1.5,1.5,mat('#2b313d',.5),.12)                 # bands round the tube
            say('POLICE',.5,s*3.93,2.0,.95,mat('#ffffff',.4,.35),180 if s>0 else 0)
            P=[(-3.4,2.9),(-5.2,2.5),(-6.8,1.85),(-8.1,1.2)];T=[((a[0],s*a[1],3.75+up(a[0])),(b[0],s*b[1],3.75+up(b[0])),.13) for a,b in zip(P,P[1:])]+[((a[0],s*a[1],2.5+up(a[0])),(a[0],s*a[1],3.8+up(a[0])),.12) for a in P];bars(T,ch)
            bars([((7.1,s*2.5,2.4),(7.1,s*2.5,3.7),.12),((7.1,s*2.5,3.7),(8.1,s*2.5,3.7),.12),((8.1,s*2.5,3.7),(8.1,s*2.5,2.4),.12)],ch)
        prism([(2.55,2.4),(1.7,6.0),(6.75,6.0),(6.95,2.4)],1.9,-1.9,wh,.07)                                # cabin leaning forward
        prism([(3.05,2.42),(2.0,3.98),(6.9,3.98),(7.0,2.42)],1.96,-1.96,bl,.03);prism([(1.98,3.98),(1.9,4.12),(6.9,4.12),(6.9,3.98)],1.98,-1.98,mat('#ffffff',.3,.1),.01)
        box(4.15,0,6.2,6.1,4.7,.42,wh,.12);box(4.2,0,6.46,5.,3.7,.16,wh,.05);[box(4.3,s*1.95,6.6,4.,.09,.09,ch,.02) for s in (-1,1)]
        for s in (-1,1):
            for Q in ([(2.45,4.36),(4.45,4.36),(4.45,5.72),(2.12,5.72)],[(4.75,4.36),(6.5,4.36),(6.42,5.72),(4.75,5.72)]):
                cx,cz=sum(p[0] for p in Q)/4,sum(p[1] for p in Q)/4;prism([(cx+(x-cx)*1.1,cz+(z-cz)*1.13) for x,z in Q],s*1.93,s*1.97,dk,.0);prism(Q,s*1.95,s*2.0,dg,.0)
            def badge(k,y,m): prism([(5.95+x*k,3.2+z*k) for x,z in ((-.42,.5),(0,.62),(.42,.5),(.42,-.05),(0,-.6),(-.42,-.05))],s*1.9,s*y,m,0)
            badge(1.05,2.0,mat('#ffffff',.3,.3));badge(.84,2.02,mat('#163f96',.3));prism([(5.95+(.30 if i%2==0 else .13)*math.sin(i*PI/5),3.22+(.30 if i%2==0 else .13)*math.cos(i*PI/5)) for i in range(10)],s*1.9,s*2.04,mat('#ffd24a',.3,.4),0)
            say('POLICE',4.05,s*1.99,3.15,.78,mat('#ffffff',.4,.35),180 if s>0 else 0)
        for s in (-1,1): ST._new([(2.06,s*.95-.82,4.45),(2.06,s*.95+.82,4.45),(1.74,s*.95+.82,5.75),(1.74,s*.95-.82,5.75)],[(3,2,1,0)],(-.03,0,0),(0,0,0),dg,0)
        bars([((2.0,.25,4.5),(1.78,1.3,5.3),.07),((2.0,-1.5,4.5),(1.78,-.5,5.3),.07)],dk)
        box(3.5,0,6.62,.9,2.9,.18,dk,.04);box(3.5,-.78,6.84,.72,1.24,.32,emit('#ff3b3b',7.),.06);box(3.5,.78,6.84,.72,1.24,.32,emit('#3f83ff',8.),.06);box(3.5,0,6.84,.76,.3,.34,wh,.03)
        box(6.1,0,7.3,.16,.16,1.6,ch,.02);box(5.8,0,7.5,1.1,1.5,.42,wh,.1);box(6.1,0,8.5,.08,.08,1.1,ch,.01);box(6.1,0,9.05,.2,.2,.2,emit('#fff6dd',5.),.03)
        box(8.3,0,1.5,.4,5.6,2.,bl,.05)
        for y in (-1.15,1.15): box(9.1,y,3.35,1.9,1.35,1.5,dk,.3);box(9.2,y,2.35,1.4,1.1,.7,rb,.1);box(9.1,y,.9,.75,.5,2.6,rb,.08);box(9.3,y,-.7,1.3,.3,.5,rb,.05);box(9.15,y+.69,3.4,1.1,.03,.16,ch,0);box(9.15,y-.69,3.4,1.1,.03,.16,ch,0);box(8.55,y,2.7,.5,.7,.9,ch,.05)
        box(-5.2,0,2.55,2.,1.7,.28,wh,.08);box(-5.2,0,2.72,.5,.14,.08,ch,.02)
        box(-7.2,0,3.2,.3,.3,1.6,dk,.03);box(-7.3,0,4.2,.8,.9,.8,dk,.06);box(-7.74,0,4.2,.1,.7,.62,emit('#fff6dd',14.),.02)
    g=grp(mk);g.scale=(1.7,)*3;return g
DECK=2.44*1.7
def pool(x,y,rx,ry,c,e,z=.06):
    """soft light shining up through the water: bright middle, fading out, broken up by little waves"""
    me=bpy.data.meshes.new('pool');me.from_pydata([(-rx,-ry,0),(rx,-ry,0),(rx,ry,0),(-rx,ry,0)],[],[(0,1,2,3)]);o=bpy.data.objects.new('pool',me);sc.collection.objects.link(o);o.location=(x,y,z);m=bpy.data.materials.new('pool');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links.new
    tc=N.new('ShaderNodeTexCoord');n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=1.1;n.inputs['Detail'].default_value=3;g=N.new('ShaderNodeNewGeometry');L(g.outputs['Position'],n.inputs['Vector']);v=N.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=(1/rx,1/ry,1);L(tc.outputs['Object'],v.inputs[0]);l=N.new('ShaderNodeVectorMath');l.operation='LENGTH';L(v.outputs[0],l.inputs[0])
    a=N.new('ShaderNodeMapRange');a.interpolation_type='SMOOTHERSTEP';L(l.outputs['Value'],a.inputs[0]);a.inputs[1].default_value=1;a.inputs[2].default_value=0;a.inputs[3].default_value=0;a.inputs[4].default_value=1;b=N.new('ShaderNodeMapRange');L(n.outputs[0],b.inputs[0]);b.inputs[1].default_value=.38;b.inputs[2].default_value=.64;b.inputs[3].default_value=.3;b.inputs[4].default_value=1
    q_=N.new('ShaderNodeMath');q_.operation='MULTIPLY';L(a.outputs[0],q_.inputs[0]);L(b.outputs[0],q_.inputs[1]);em=N.new('ShaderNodeEmission');em.inputs[0].default_value=rgb(c);k=N.new('ShaderNodeMath');k.operation='MULTIPLY';L(q_.outputs[0],k.inputs[0]);k.inputs[1].default_value=e;L(k.outputs[0],em.inputs[1]);t=N.new('ShaderNodeBsdfTransparent');ad=N.new('ShaderNodeAddShader');L(em.outputs[0],ad.inputs[0]);L(t.outputs[0],ad.inputs[1]);L(ad.outputs[0],N['Material Output'].inputs[0]);me.materials.append(m);o.visible_shadow=False;return o
def foam(x,y,rx,ry,k=.9,hole=0.,z=.05,sc_=.9):
    """white churned-up foam lying on the water, broken into patches, thinner at the edge"""
    o=pool(x,y,rx,ry,'#ffffff',1.,z);m=bpy.data.materials.new('foam');m.use_nodes=True;w=Nodes(m);N=w.N;tc=N.new('ShaderNodeTexCoord').outputs['Object'];gp=N.new('ShaderNodeNewGeometry').outputs['Position'];v=N.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=(1/rx,1/ry,1);w.L(tc,v.inputs[0]);l=N.new('ShaderNodeVectorMath');l.operation='LENGTH';w.L(v.outputs[0],l.inputs[0]);d=l.outputs['Value']
    f=w.m('MULTIPLY',w.map(d,1.,.45,0,1),w.map(d,hole,hole+.12,0 if hole else 1,1));n=w.noise(gp,sc_,8,lo=.3,hi=.7);fine=w.noise(gp,sc_*5,3,lo=.3,hi=.7,a=.55,b=1.);a=w.m('MULTIPLY',w.map(w.m('ADD',n,w.m('MULTIPLY',f,.75)),.92,1.15,0,k),w.m('MULTIPLY',w.map(f,0,.15,0,1),fine))
    b=N['Principled BSDF'];b.inputs['Base Color'].default_value=rgb('#dceaf6');b.inputs['Roughness'].default_value=.6;b.inputs['Emission Color'].default_value=rgb('#bcd8f0');b.inputs['Emission Strength'].default_value=.12;w.L(a,b.inputs['Alpha']);o.data.materials[0]=m;return o
class Bits:
    """lots of tiny moving pieces as one thing. fn(i, t, r) gives (x, y, z, size), size 0 hides one; r is that piece's own dice"""
    ALL=[]
    def __init__(s,n,fn,kind='drop',seed=1):
        s.n,s.fn,s.seed,s.kind=n,fn,seed,kind;h=(1+5**.5)/2;B=[Vector(v).normalized() for v in ((-1,h,0),(1,h,0),(-1,-h,0),(1,-h,0),(0,-1,h),(0,1,h),(0,-1,-h),(0,1,-h),(h,0,-1),(h,0,1),(-h,0,-1),(-h,0,1))];T=((0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1))
        if kind=='shard': B=[Vector(v) for v in ((1,.1,-.6),(-.9,-.1,-.8),(.1,.12,1.1),(.2,-.1,-.5))];T=((0,1,2),(0,2,3),(1,3,2),(0,3,1))
        s.B=B;me=bpy.data.meshes.new('bits');me.from_pydata([tuple(b) for _ in range(n) for b in B],[],[tuple(i*len(B)+k for k in f) for i in range(n) for f in T]);[setattr(p,'use_smooth',kind!='shard') for p in me.polygons];s.o=bpy.data.objects.new('bits',me);sc.collection.objects.link(s.o);s.o.visible_shadow=False
        m=bpy.data.materials.new('bubble');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];c,ro,al,em=dict(drop=('#b9d8f6',.05,.62,.18),bubble=('#a8f2f0',.05,.5,.45),shard=('#cfe6ff',.05,.8,.5),spark=('#ffb04a',.3,1.,9.),dust=('#8a8ea0',.9,.35,.05))[kind];b.inputs['Base Color'].default_value=rgb(c);b.inputs['Roughness'].default_value=ro;b.inputs['Alpha'].default_value=al;b.inputs['Emission Color'].default_value=rgb(c);b.inputs['Emission Strength'].default_value=em;me.materials.append(m);Bits.ALL.append(s)
    def at(s,t):
        C=[]
        for i in range(s.n):
            x,y,z,k=s.fn(i,t,random.Random(s.seed*7919+i))
            B=s.B
            if k and s.kind=='shard': D=random.Random(s.seed*31+i);e=Euler([D.uniform(0,6)+t*D.uniform(-9,9) for _ in range(3)]).to_matrix();B=[e@b for b in B]
            elif k and s.kind in('drop','spark'):
                x2,y2,z2,_=s.fn(i,t+.01,random.Random(s.seed*7919+i));d=Vector((x2-x,y2-y,z2-z));l=d.length/.01;d.normalize();f_=min(2.2,l*.09);B=[b+d*(b.dot(d)*f_) for b in B]
            for b in B: C+=[x+b.x*k,y+b.y*k,z+b.z*k]
        s.o.data.vertices.foreach_set('co',C);s.o.data.update()
def bits(t): [b.at(t) for b in Bits.ALL]
def spray(at_,n=240,seed=11,v=5.,out=3.5,size=.11):
    """water thrown up along a moving hull, all the time. at_(u, side, t) gives a point on the hull (x, y) and which way is out"""
    def f(i,t,R):
        life=R.uniform(.5,.95);b=(t+R.uniform(0,life))/life;u=b%1*life;Q=random.Random(int(b)*97+i*13+seed);p,o=at_(Q.random()**1.6,Q.choice((-1,1)),t-u);k=size*(.3+Q.random()**2);vz=v*Q.uniform(.4,1.);sp=out*Q.uniform(.4,1.1);z=.1+vz*u-6.5*u*u;return (p[0]+o[0]*sp*u,p[1]+o[1]*sp*u,z,k if z>0 else 0)
    return Bits(n,f,'drop',seed)
def hull(u,side,loc,yaw):
    """a point on the boat's waterline: u=0 at the bow, 1 at the stern"""
    x=-9.0+u*17;w=3.0 if x>-2.5 else max(.5,3.0*(1-((-2.5-x)/7.2)**2.3));a=q(yaw);c,s=math.cos(a),math.sin(a);X_,Y_=x*1.7,side*w*1.7;o=Vector((-.45,side*1.,0)).normalized();return (loc[0]+X_*c-Y_*s,loc[1]+X_*s+Y_*c),(o.x*c-o.y*s,o.x*s+o.y*c)
def splash(x,y,rx,ry,t0=0.,n=900,v=17.,g=21.,seed=3):
    """water thrown up all round when something heavy hits, falling back as drops"""
    def f(i,t,R):
        a=R.uniform(0,2*PI);b=t0+R.uniform(0,.35);u=t-b;c,s=math.cos(a),math.sin(a);o=R.uniform(.9,1.15);vz=v*R.uniform(.35,1.)*(1.1-.25*abs(c));h=vz*u-g/2*u*u;k=(.03+.10*R.random()**3)*(1.35-vz/v*.5)
        return (x+c*(rx*o+R.uniform(1,5)*max(u,0)),y+s*(ry*o+R.uniform(1,4)*max(u,0)),h,k if u>0 and h>0 else 0)
    return Bits(n,f,'drop',seed)
def fizz(x,y,rx,ry,n=130,seed=5,size=.22,rate=1.):
    """bubbles coming up from below: they swell at the surface and pop"""
    def f(i,t,R):
        p=R.uniform(.7,1.6)/rate;c=(t+R.uniform(0,p))/p;u=c%1;Q=random.Random(int(c)*131+i*17+seed);a=Q.uniform(0,2*PI);d=Q.random()**.6;k=size*Q.uniform(.3,1.)*min(1,u*2.2)*(0 if u>.94 else 1);return (x+math.cos(a)*d*rx,y+math.sin(a)*d*ry,-.25*(1-u)+k*.25,k)
    return Bits(n,f,'bubble',seed)
def phat(s=1.,c=('#ff5d8f','#ffd24a','#4fb3ff','#7ddc6f')):
    """stepped square party hat with a pom-pom; stands on z=0"""
    def mk():
        for i,w in enumerate((.82,.64,.47,.30)): box(0,0,.14+i*.27,w,w,.28,mat(c[i],.35,.06),.03)
        for a in (0,1,2,3): box(.42*math.cos(a*PI/2),.42*math.sin(a*PI/2),.14,.1,.1,.1,mat('#ffffff',.4,.2),.02)
        box(0,0,1.2,.24,.24,.24,mat('#ffffff',.5,.25),.07)
    g=grp(mk);g.scale=(s,)*3;return g
def cloth(w,bump=.5):
    """real fabric feel: seams, folds and weave stand up from the clothes, and they shine less than plastic"""
    for o in w.r['parts'].values():
        for ms in o.material_slots:
            m=ms.material
            if not m.name.endswith('_body') and '_body' not in m.name or m.get('cloth'): continue
            m['cloth']=1;N=m.node_tree.nodes;L=m.node_tree.links.new;b=N['Principled BSDF'];i=next(n for n in N if n.type=='TEX_IMAGE');k=N.new('ShaderNodeBump');k.inputs['Strength'].default_value=bump;k.inputs['Distance'].default_value=.05;L(i.outputs[0],k.inputs['Height']);L(k.outputs[0],b.inputs['Normal']);b.inputs['Roughness'].default_value=.62;b.inputs['Coat Weight'].default_value=.06
    return w
_look=F.faces.look
def _worn(path,kind,**k):
    """Dad's face: the plain classic face, with two soft forehead wrinkles and nothing round the eyes or mouth"""
    _look(path,kind,**k)
    if kind!='worn': return path
    from PIL import Image,ImageDraw,ImageFilter
    im=Image.open(path).convert('RGBA');S=im.width*2;a=S/256;up=k.get('sad',0) or 0;sm=k.get('smile',.5);W=[]
    for y,w,x0,x1,b in ((22,2.6,98,158,2),(33,3.0,86,170,2.5)):                  # three forehead lines, a little wavy
        W.append(([(x0+(x1-x0)*i/24,y-b*math.sin(PI*i/24)*(.6+.9*up)) for i in range(25)],w))
    ov=Image.new('RGBA',(S,S),(190,132,20,0));d=ImageDraw.Draw(ov)
    def ln(p,w,c,dy=0):
        n=len(p);P=[]
        for (x,y),(x2,y2) in zip(p,p[1:]): P+=[(x+(x2-x)*j/12,y+(y2-y)*j/12) for j in range(12)]
        for i,(x,y) in enumerate(P): r=w*a/2*(.35+.65*math.sin(PI*(i+.5)/len(P))**.6);d.ellipse((x*a-r,(y+dy)*a-r,x*a+r,(y+dy)*a+r),fill=c)
    for p,w in W: ln(p,w,(255,226,110,150),2.0)
    for p,w in W: ln(p,w,(196,142,22,255))
    ov=ov.filter(ImageFilter.GaussianBlur(1.2)).resize(im.size,Image.LANCZOS);ov.alpha_composite(im);ov.save(path);return path
F.faces.look=_worn
def worn(w):
    """wrinkles for Dad: face lines plus two folds on the back of his bare head"""
    w.kind='worn';m=mat('#c08c14',.45);B=lambda a,z,sp:(.597*math.sin(q(a)),-.597*math.cos(q(a)),z-.035*(1-(a/sp)**2))
    g=grp(lambda:[beam(B(-sp+2*sp*i/14,z,sp),B(-sp+2*sp*(i+1)/14,z,sp),.018*(.45+.55*math.sin(PI*(i+.5)/14)),.02,m,0) for z,sp in ((-.17,34),(-.27,42)) for i in range(14)]);g.parent=w.r['parts']['Head'];return w
def wear(w,h,tilt=0,z=.72): w.hold(h,'Head',(0,-.02,z),(0,tilt,0));h.scale=(1.,)*3;w.top+=1.3
def burst(x,y,z,r,c,n=90,e=9.,seed=0,hole=.35,drop=0.):
    """one firework: streaks flying out of the middle, bright at the tips"""
    R=random.Random(seed);V=[];F_=[];T=[]
    for i in range(n):
        u=1-2*(i+.5)/n;a=i*2.39996+R.uniform(-.1,.1);d=Vector((math.sqrt(1-u*u)*math.cos(a),math.sqrt(1-u*u)*math.sin(a),u));k=R.uniform(.82,1.08)
        p,p2=d*r*hole*R.uniform(.6,1.3),d*r*k;p2.z-=drop*k;s=d.orthogonal().normalized()*r*.011;t=d.cross(s).normalized()*r*.011;b=len(V)
        V+=[p-s*.3,p-t*.3,p+s*.3,p+t*.3,p2-s,p2-t,p2+s,p2+t];F_+=[tuple(b+j for j in f) for f in ((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7))];T.append((p2.x,p2.y,p2.z,r*.026,r*.026,r*.026))
    me=bpy.data.meshes.new('burst');me.from_pydata(V,[],F_);o=bpy.data.objects.new('burst',me);sc.collection.objects.link(o);o.location=(x,y,z);me.materials.append(emit(c,e));t=many(T,emit('#fff4d8',e*1.5));t.parent=o
    for q_ in (o,t): q_.visible_shadow=False
    return o
def crowd(x0,x1,y,z=0,seed=5,step=1.5,hole=None):
    """people lined up along the railing, seen from far: simple blocks"""
    R=random.Random(seed);P={}
    x=x0
    while x<x1:
        if not(hole and hole[0]<x<hole[1]):
            c=R.choice(('#c8485a','#3f8fb0','#d8a53a','#4f9a62','#8a5aa8','#e0dccb'));s=R.uniform(.85,1.1);k=R.choice(('#f2c9a0','#8a5a3a','#f5cd30','#c98f62'));P.setdefault(c,[]).append((x,y,z+2.9*s,1.9*s,.9,1.9*s));P[c]+=[(x-1.25*s,y,z+2.9*s,.6*s,.8,1.8*s),(x+1.25*s,y,z+2.9*s,.6*s,.8,1.8*s)];P.setdefault('#26314f',[]).append((x,y,z+1.,1.6*s,.8,2.));P.setdefault(k,[]).append((x,y,z+4.45*s,1.1*s,1.,1.1*s));P.setdefault(R.choice(('#2a1c18','#5a3a22','#1c1c26')),[]).append((x,y-.05,z+5.05*s,1.25*s,1.15,.4))
        x+=step*R.uniform(1.35,1.9)
    for c,b in P.items(): many(b,mat(c,.5,.22))
def blanket(w,c='#c9543f',neck=False):
    """a thick square blanket around the shoulders"""
    m,k=mat(c,.9,0,'cloth'),mat('#f0dcb8',.9,0,'cloth')
    def mk():
        box(0,-.66,-.25,4.3,.3,2.7,m,.08);[box(s*1.98,0,-.25,.36,1.5,2.7,m,.08) for s in (-1,1)];[box(s*1.32,.66,-.25,1.6,.3,2.7,m,.08) for s in (-1,1)];[box(s*1.395,.02,1.07,1.55,1.85,.34,m,.1) for s in (-1,1)] if neck else box(0,.02,1.07,4.34,1.85,.34,m,.1)
        for z in (-1.1,-1.35): [box(s*1.32,.82,z,1.62,.02,.1,k,0) for s in (-1,1)]
    g=grp(mk);w.hold(g,'Torso',(0,0,0));g.scale=(1,1,1);return g

def yard():
    """outside Dad's work: a builders' depot at night, big lit door, crates, cones, fence, lamp"""
    br=mat('#6a4a4c',.75,0,'stone');st=mat('#8a92a6',.5,0,'stone');wd=mat('#9a6a42',.55,0,'wood');dk=mat('#1b2338',.4);yl=mat('#ffc83a',.35);org=mat('#ff7a1f',.4)
    box(0,0,-.1,120,70,.2,mat('#27324c',.16,0,'stone'),0);many([(-3+i*4.2,-7,.02,.18,6.,.02) for i in range(-7,8)],mat('#c9a64a',.5));R=random.Random(2);many([(R.uniform(-16,14),R.uniform(-8,8),.012,R.uniform(.4,1.3),.03,.012) for _ in range(16)],mat('#172036',.8))
    box(0,-20,8,70,8,16,br,.05);box(0,-15.9,15.6,71,.5,1.,st,.05);box(0,-15.9,.5,71,.3,1.,st,.03)
    for x in range(-33,34,11): box(x,-15.8,8,1.1,.5,16,st,.04)
    D=-10.5;box(D,-15.75,5,9.4,.3,10.4,dk,.05);box(D,-15.6,4.6,8.4,.2,9.2,emit('#ffc98a',1.5),0);many([(D,-15.45,8.1+i*.42,8.5,.14,.3) for i in range(4)],mat('#9aa4bc',.3))
    box(D-2.6,-15.3,1.,2.,.3,2.,wd,.04);box(D-2.3,-15.3,2.7,1.5,.3,1.4,wd,.04);box(D+2.7,-15.3,2.,.3,.2,4.,dk,.02);box(D+2.1,-15.3,3.6,1.6,.2,.3,dk,.02)
    box(D,-15.5,12.6,13,.3,2.8,mat('#234a7c',.4,.15),.08);say('CITY BUILDERS',D,-15.3,12.6,1.5,mat('#fff3df',.5,2.2))
    for x in (1.5,7.5,19): box(x,-15.7,8.4,4.2,.2,3.2,st,.04);box(x,-15.6,8.4,3.6,.1,2.6,emit('#ffc76a',1.3) if x!=7.5 else mat('#22325a',.3,.1),0);box(x,-15.5,8.4,.14,.1,2.6,st,0);box(x,-15.5,8.4,3.6,.1,.14,st,0)
    for x,z,w in ((3.,1.1,2.2),(5.5,1.1,2.2),(4.2,3.2,2.),(14,1.1,2.2),(16.4,1.1,2.2)): box(x,-13.6,z,w,2.2,2.1,wd,.04);[box(x,-12.48,z+q_,w,.06,.16,mat('#6b4428',.6),0) for q_ in (-.75,.75)]
    for x,y in ((-17,-9),(-3.6,-9.5),(-15.5,-10)): box(x,y,.08,1.2,1.2,.16,org,.03);[box(x,y,.4+i*.42,.75-i*.17,.75-i*.17,.44,org if i!=1 else mat('#ffffff',.4,.1),.02) for i in range(4)]
    for x in (-19,0.4): box(x,-13.5,5.5,.3,.3,11,dk,.02);box(x,-12.6,10.9,.5,2.,.3,dk,.03);box(x,-12.,10.6,.8,.9,.2,emit('#ffdf9c',10.),.03);ray((x,-12,10.5),(x,-11.6,.1),.4,3.4,.16);point((x,-11.5,9.8),1500,'#ffc98a',.4)
    for x in (-30,24,31): ST.tree(x,-13,5.5,2.2)
def cabin(belts=True,blast=0.,rail_=True):
    """inside the wagon seen through the windscreen: two front seats, back bench, pillars, roof, dashboard, mirror; the bridge and its lamps behind. Milo sits at x=2.5, Dad at x=-2.5"""
    gr=mat(GREEN,.25);tr=mat('#6e4a34',.75,0,'cloth');tr2=mat('#553826',.75,0,'cloth');hd=mat('#b9a98a',.85,0,'cloth');dk=mat('#171d2c',.55);ch=mat('#cfd6de',.1);cr=mat('#e6dac0',.5)
    for x in (-2.5,2.5):
        box(x,-.1,1.25,4.2,3.4,.9,tr,.14);box(x,-1.35,3.,4.1,.8,3.4,tr,.16);box(x,-1.35,5.15,2.,.55,1.,tr,.14);[box(x+i*1.1,-.93,3.,.07,.06,3.1,tr2,0) for i in (-1,0,1)]
    box(0,-5.6,2.7,9.6,.9,3.,tr2,.14);box(0,-4.6,1.3,9.6,2.,.9,tr2,.12);box(0,-3,.4,10.4,14,.3,dk,0);box(3.2,-4.7,2.2,1.7,1.2,1.,mat('#e5484d',.5),.05);box(3.2,-4.7,2.75,1.9,.3,.12,mat('#ffd24a',.4),.02);box(-2.6,-4.7,2.1,2.,1.3,.8,mat('#3f78c4',.7,0,'cloth'),.1)
    for s in (-1,1):
        box(s*5.3,-2.5,2.0,.4,12,2.8,gr,.05);box(s*5.05,-2.5,2.,.1,11.6,2.5,cr,.04);box(s*5.0,-.4,2.6,.3,2.,.3,tr2,.05);box(s*5.1,-2.5,3.45,.5,12,.16,dk,.03)
        beam((s*5.3,3.5,3.3),(s*4.85,2.6,7.05),.34,.4,gr,.05);beam((s*5.2,-1.9,3.4),(s*4.85,-1.9,7.05),.3,.4,hd,.04);beam((s*5.2,-7.9,3.4),(s*4.85,-7.9,7.05),.5,.5,hd,.04)
    box(0,-2.7,7.2,10.2,11.,.3,hd,.06);box(0,2.7,7.15,10.2,.5,.36,gr,.05);box(0,-8.,3.5,10.4,.3,.3,gr,.04);box(0,-8.1,7.,10.,.3,.5,gr,.04)
    for s in (-1,1): box(s*2.6,2.35,6.85,3.4,.25,.55,hd,.06)
    box(0,2.3,6.62,1.9,.16,.55,dk,.06);beam((0,2.35,6.95),(0,2.3,6.7),.1,.1,dk,0);many([(0,2.2,5.95-i*.13,.7-abs(i-1)*.2,.06,.14) for i in range(3)],mat('#4fbf6a',.6,.1));box(0,2.2,6.2,.03,.03,.4,dk,0)
    box(0,3.6,1.55,10.6,1.5,1.7,dk,.12);box(0,3.0,2.42,10.4,.7,.14,mat('#232c42',.5),.05)
    hg=mat(GREEN,.17);hg['tex']=1;box(0,9.2,1.3,11.2,10.6,1.6,hg,.35);box(0,9.2,2.14,4.4,10.2,.14,hg,.06);box(0,4.15,2.16,9.6,.5,.12,dk,.03);many([(-4+i*.5,4.15,2.24,.22,.34,.05) for i in range(17)],mat('#05070c',.6))               # the hood in front of the glass, air slots, wipers
    for s in (-1,1): beam((s*.6+1.2,4.0,2.45),(s*.6-2.6+1.2,3.55,2.95),.09,.09,dk,.01)
    a=set(sc.objects);n=16
    for k in range(n): t=2*PI*k/n;o=box(-2.5+.78*math.cos(t),2.55,2.72+.72*math.sin(t),.32,.14,.16,dk,.03);o.rotation_euler=(0,-t+PI/2,0)
    box(-2.5,2.6,2.7,1.5,.1,.16,dk,.02);box(-2.5,2.55,2.7,.4,.18,.36,cr,.04)
    if rail_:                                                       # behind the car: road, railings, lamps and cables of the bridge
        box(0,-60,-1.6,26,110,.2,mat('#2a3550',.3,0,'stone'),0);many([(0,-16-i*9,-1.48,.3,4.,.03) for i in range(11)],mat('#e8ca6a',.4,.1))
        for s in (-1,1):
            many([(s*13,-14-i*4,.6,.3,.3,3.6) for i in range(24)]+[(s*13,-60,2.3,.3,100,.3),(s*13,-60,1.2,.2,100,.16)],mat('#8b98b4',.4,.06));pass
            LAMP.append(grp(lambda:[(box(s*12.6,-12-i*16,6,.3,.3,15,mat('#3a4864',.35),0),box(s*10.9,-12-i*16,13,1.4,1.,.4,emit('#ffdf9c',14.),0)) for i in range(7)]))
        tw=steel('#b04a36',3,3)
        for s in (-1,1): box(s*12,-96,20,5.4,4,70,tw,.1);[box(s*12,-94.8,z,6.6,5,1.4,tw,.1) for z in (18,36,54)]
        for z in (26,44): box(0,-96,z,24,3,4.4,tw,.1);box(0,-95.6,z+2.3,24,4,.6,tw,.05);box(0,-95.6,z-2.3,24,4,.6,tw,.05)
        bars([((-11,-96,29),(11,-96,41),1.5),((11,-96,29),(-11,-96,41),1.5)],tw);cz=lambda y:13+42*(y/96)**2;cx=lambda y:12+2.6*min(1,(y+96)/14)                                    # main cable: from the tower top, sagging along the road and past the car
        ys=[-96+i*6 for i in range(21)]
        for s in (-1,1):
            bars([((s*cx(a),a,cz(a)),(s*cx(b),b,cz(b)),1.15) for a,b in zip(ys,ys[1:])]+[((s*12,-96,55),(s*13,-170,10),1.15)],tw);hy=[y for y in ys if y>-92];box(s*12,-96,55.4,3.4,5.4,1.8,tw,.1)
            many([(s*cx(y),y+d,(cz(y)-1.9)/2,.16,.16,cz(y)+1.9) for y in hy for d in (-.3,.3)],mat('#c4634c',.4,.08,'paint'));many([(s*cx(y),y,cz(y)-.1,1.7,1.3,1.7) for y in hy]+[(s*cx(y),y,-1.5,1.9,1.7,1.1) for y in hy],tw)
            box(s*14.6,-44,-2.2,1.6,110,2.2,tw,.05);box(s*13.6,-44,-1.55,2.6,110,.25,concrete('#7a869e'),.02);many([(s*cx(y),y,cz(y)-1.15,.34,.34,.34) for y in hy],emit('#ffe3a0',5.));area((0,-60,20),(0,-96,35),16000,'#ffb07a',20)
LAMP=[]
def belt(w,s=1):
    """seat belt across the chest"""
    m=mat('#20283c',.6)
    def mk():
        o=box(0,.54,.05,.3,.05,2.5,m,.0);o.rotation_euler=(0,s*q(38),0);box(0,.54,-.88,2.02,.05,.28,m,0);box(-s*.78,.58,-.86,.42,.1,.4,mat('#cfd6de',.15),.03);box(-s*.78,.64,-.86,.24,.04,.2,mat('#e5484d',.4,.3),.02)
    g=grp(mk);w.hold(g,'Torso',(0,0,0));g.scale=(1,1,1);return g
def dash():
    """the dashboard seen from the seats: glowing clock, radio, vents, heater, a note, photo of Dad and Milo, party horn"""
    dk=mat('#1a2133',.5);pn=mat('#2a344c',.45);ch=mat('#cfd6de',.1);wd=mat('#7a4a2c',.35,0,'wood');lt=mat('#4a3226',.7,0,'cloth')
    box(0,-.8,-4.7,16,1.3,14.4,dk,.1);box(0,-.05,1.9,16,.5,.7,mat('#232c42',.5),.1);box(0,-.06,-.1,7.4,.2,2.9,wd,.06);box(0,.06,.55,4.2,.14,1.35,mat('#05080f',.15),.05);say('11:52',0,.15,.52,1.05,emit('#5fffd0',5.))
    box(-.2,.08,-.95,3.4,.12,.6,pn,.04);many([(-1.1+i*.3,.16,-.95,.03,.03,.34) for i in range(8)],emit('#ffb35a',2.5));[cyl(s*2.5,.1,-.95,.32,.26,ch,.04,(PI/2,0,0)) for s in (-1,1)]
    for s in (-1,1): box(s*5.2,-.04,.5,2.3,.2,1.7,pn,.06);many([(s*5.2,.1,.5-.55+i*.28,1.9,.1,.1) for i in range(5)],mat('#0c111c',.5))
    box(0,.0,-2.75,7.4,.4,1.9,pn,.1)                                                              # heater: three dials and glowing marks
    for x in (-2.4,0,2.4): cyl(x,.26,-2.75,.56,.2,dk,.04,(PI/2,0,0));cyl(x,.4,-2.75,.4,.24,ch,.05,(PI/2,0,0));box(x,.54,-2.58,.06,.03,.3,emit('#ff7a4a',3.),0);many([(x+.74*math.sin(a),.23,-2.75+.74*math.cos(a),.07,.03,.07) for a in [(-2+k*.5) for k in range(9)]],emit('#9fd8ff',2.))
    box(0,.5,-5.2,5.2,2.4,2.4,dk,.15);box(0,1.1,-4.0,4.4,1.5,.14,lt,.05);[cyl(x,1.1,-3.9,.62,.1,mat('#0a0e18',.4),.02) for x in (-1.2,1.2)];cyl(1.2,1.1,-3.55,.5,1.0,mat('#e5484d',.35),.06);cyl(1.2,1.1,-3.0,.54,.12,mat('#ffffff',.4,.1),.03);box(1.35,1.1,-2.5,.07,.07,1.1,mat('#ffffff',.4,.2),.02)
    g=grp(lambda:(box(0,0,0,1.5,.04,1.4,mat('#ffe27a',.8,.1),.01),say('Party!',0,.04,.25,.42,mat('#3a3550',.6)),say('12:00',0,.04,-.28,.42,mat('#d8384a',.6))));g.location=(-4.9,.2,-1.55);g.rotation_euler=(0,q(7),0)
    def ph(): box(0,0,0,1.5,.06,1.9,mat('#fff8e6',.7),.01);box(0,.04,.18,1.24,.03,1.3,mat('#7ec3f0',.6),0);box(.26,.06,.0,.46,.03,.5,mat('#ff7a1f',.6),0);box(.26,.07,.38,.3,.03,.3,mat('#f5cd30',.6),0);box(.26,.08,.56,.34,.03,.1,mat('#5a3a22',.6),0);box(-.26,.06,-.12,.38,.03,.4,mat('#e5352b',.6),0);box(-.26,.07,.18,.25,.03,.25,mat('#f5cd30',.6),0);box(-.26,.08,.33,.28,.03,.08,mat('#3f78c4',.6),0)
    g=grp(ph);g.location=(-3.0,.45,3.1);g.rotation_euler=(q(-12),0,q(8))
    h=grp(lambda:(cyl(0,0,0,.16,1.3,mat('#ff5d8f',.35,.1),.02,(0,PI/2,0)),box(-.95,0,0,.7,.7,.7,mat('#ffd24a',.35,.1),.05),box(.8,0,0,.35,.18,.18,mat('#ffffff',.4),.03)));h.location=(2.9,.3,2.65);h.rotation_euler=(0,q(8),q(20))
def share():
    """instancing for the whole scene: pieces with the same shape, edges and material all use one finished model. Moving water and loose bits keep their own"""
    names={x[0].name for x in SEA}
    class Root: children_recursive=[o for o in sc.objects if o.type=='MESH' and o.data.name not in names and not o.name.startswith(('bits','strand','skid')) and not o.data.uv_layers and len(o.data.vertices)<400 and all(m.type in('BEVEL','WEIGHTED_NORMAL','SUBSURF') for m in o.modifiers)]
    return ST.instance(Root)
