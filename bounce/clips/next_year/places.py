"""SEE YOU NEXT YEAR: every place and prop, square Roblox blocks. Builds on the street, car and light tools of SAVE ME A SEAT."""
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.append(HERE+'/../mom_birthday')
from film import *
import film as F,sets as ST
NAVY,DEEP='#0f1d3f','#0a1430'
GREEN='#1f6b4a';ST.PBR.update({GREEN:(.3,1.,.3,(260,.05)),'#f0e6cf':(0,.8,.3,None)})
def say(t,x,y,z,s,m,turn=180):
    """words on something; turn=180 faces the camera side (+y), -90 faces -x"""
    a=set(sc.objects);txt(t,x,y,z,s,m)
    for o in set(sc.objects)-a: o.rotation_euler=(PI/2,0,q(turn))
def emit(c,e): return mat(c,.5,e)
def night_sky(glow='#2b4a86',k=1.):
    """clear night: deep blue going lighter at the horizon, small stars, seen by reflections too"""
    w=bpy.data.worlds.new('sky');sc.world=w;w.use_nodes=True;nt=w.node_tree;N=nt.nodes;L=nt.links.new;bg=N['Background'];tc=N.new('ShaderNodeTexCoord');se=N.new('ShaderNodeSeparateXYZ');L(tc.outputs['Generated'],se.inputs[0])
    r=N.new('ShaderNodeValToRGB');L(se.outputs[2],r.inputs[0]);e=r.color_ramp.elements;e[0].position=0.;e[0].color=rgb(glow);e[1].position=.55;e[1].color=rgb('#0a1638');m=e.new(.14);m.color=rgb('#16306a')
    v=N.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=95;L(tc.outputs['Generated'],v.inputs['Vector']);s=N.new('ShaderNodeMapRange');L(v.outputs['Distance'],s.inputs[0]);s.inputs[1].default_value=.0;s.inputs[2].default_value=.085;s.inputs[3].default_value=1.;s.inputs[4].default_value=0
    h=N.new('ShaderNodeSeparateColor');L(v.outputs['Color'],h.inputs[0]);g=N.new('ShaderNodeMath');g.operation='GREATER_THAN';L(h.outputs[0],g.inputs[0]);g.inputs[1].default_value=.72;q_=N.new('ShaderNodeMath');q_.operation='MULTIPLY';L(s.outputs[0],q_.inputs[0]);L(g.outputs[0],q_.inputs[1]);q2=N.new('ShaderNodeMath');q2.operation='MULTIPLY';L(q_.outputs[0],q2.inputs[0]);q2.inputs[1].default_value=1.6
    mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='ADD';mx.inputs[0].default_value=1;L(r.outputs[0],mx.inputs[6]);cb=N.new('ShaderNodeCombineColor');[L(q2.outputs[0],cb.inputs[i]) for i in range(3)];L(cb.outputs[0],mx.inputs[7]);L(mx.outputs[2],bg.inputs[0]);bg.inputs[1].default_value=k
def moon(x,y,z,s=9.): return grp(lambda:(box(x,y,z,s,.5,s,emit('#fff6d8',1.7),.9),box(x+s*.2,y+.3,z+s*.18,s*.22,.2,s*.22,emit('#ece0b8',1.35),.1),box(x-s*.2,y+.3,z-s*.12,s*.16,.2,s*.16,emit('#ece0b8',1.35),.1),box(x+s*.1,y+.3,z-s*.28,s*.12,.2,s*.12,emit('#ece0b8',1.35),.05)))
def city(y=-260,x0=-230,x1=230,z=0,seed=4,k=1.,hi=62):
    """far skyline of square towers, every window lit or dark"""
    R=random.Random(seed);x=x0;B={0:[],1:[],2:[]};W={0:[],1:[],2:[]}
    while x<x1:
        w=R.uniform(10,20)*k;h=(R.uniform(14,34) if R.random()<.55 else R.uniform(34,hi))*k;d=R.uniform(0,18)*k;c=R.randrange(3);B[c].append((x+w/2,y-d,z+h/2,w*.94,8*k,h))
        if R.random()<.3: B[c].append((x+w/2,y-d,z+h+3*k,.5*k,.5*k,6*k));W[2].append((x+w/2,y-d+.5,z+h+6*k,.9*k,.9*k,.9*k))
        s=2.3*k
        for i in range(int(w*.84/s)):
            for j in range(int((h-3*k)/(s*1.35))):
                if R.random()<.46: W[0 if R.random()<.75 else 1].append((x+w*.08+(i+.5)*s,y-d+4.05*k,z+2.4*k+j*s*1.35,s*.55,.1,s*.7))
        x+=w
    for c,col in enumerate(('#1c2f5e','#22264f','#183a5a')): many(B[c],mat(col,.8,.18))
    for c,(col,e) in enumerate((('#ffc76a',2.6),('#9fd0ff',1.9),('#ff4a4a',5.))):
        if W[c]: many(W[c],emit(col,e))
def water(z=0.,size=700,see=.0,rough=.045,bump=.30,scale=.16,glow=None):
    """calm night water that mirrors everything; see = how far you can look into it"""
    o=many([(0,0,z-.05,size,size,.1)],None or mat('#071a33',rough,0));m=bpy.data.materials.new('water');m.use_nodes=True;nt=m.node_tree;N=nt.nodes;L=nt.links.new;b=N['Principled BSDF'];b.inputs['Base Color'].default_value=rgb('#06182f');b.inputs['Roughness'].default_value=rough;b.inputs['IOR'].default_value=1.5;b.inputs['Specular IOR Level'].default_value=.75
    g=N.new('ShaderNodeNewGeometry');hs=[];WAVES.clear()
    for sc_,st,dt in ((scale,1.,2),(scale*3.1,.35,3)):
        mp=N.new('ShaderNodeMapping');L(g.outputs['Position'],mp.inputs[0]);mp.inputs['Scale'].default_value=(.55,1,1);n=N.new('ShaderNodeTexNoise');n.noise_dimensions='4D';n.inputs['Scale'].default_value=sc_;n.inputs['Detail'].default_value=dt;n.inputs['Distortion'].default_value=.6;L(mp.outputs[0],n.inputs['Vector']);x=N.new('ShaderNodeMath');x.operation='MULTIPLY';L(n.outputs[0],x.inputs[0]);x.inputs[1].default_value=st;hs.append(x.outputs[0]);WAVES.append((n.inputs['W'],.5*dt))
    a=N.new('ShaderNodeMath');L(hs[0],a.inputs[0]);L(hs[1],a.inputs[1]);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=1.6;L(a.outputs[0],bp.inputs['Height']);L(bp.outputs[0],b.inputs['Normal'])
    if see:
        t=N.new('ShaderNodeBsdfTransparent');t.inputs[0].default_value=rgb('#4f9fc0');lw=N.new('ShaderNodeFresnel');lw.inputs[0].default_value=1.33;L(bp.outputs[0],lw.inputs['Normal']);q1=N.new('ShaderNodeMath');q1.operation='SUBTRACT';q1.inputs[0].default_value=1;L(lw.outputs[0],q1.inputs[1]);q2=N.new('ShaderNodeMath');q2.operation='MULTIPLY';L(q1.outputs[0],q2.inputs[0]);q2.inputs[1].default_value=see;mx=N.new('ShaderNodeMixShader');L(q2.outputs[0],mx.inputs[0]);L(b.outputs[0],mx.inputs[1]);L(t.outputs[0],mx.inputs[2]);L(mx.outputs[0],N['Material Output'].inputs[0]);many([(0,0,z-60,size,size,.1)],mat('#04101f',.9))
    o.data.materials[0]=m;return o
WAVES=[]
def waves(t): [setattr(s,'default_value',t*v) for s,v in WAVES]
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
def bridge(x0=-120,x1=120,towers=(-62,62),hurt=None,lit=(-20,20),near=True):
    """the big suspension bridge along x: deck top z=0, towers, thick cables with hangers, lamps, railings"""
    a=mat('#2a3550',.28,0,'stone');st=mat('#a8402f',.45,.05,'paint');cb=mat('#c4543e',.4,.05);L_=x1-x0;X=(x0+x1)/2
    box(X,0,-.1,L_,20,.2,a,0);box(X,0,-1.7,L_,21.5,3.,mat('#3a4668',.5,0,'stone'),.05);[box(X,s*10.9,-1.5,L_,.5,4.2,st,.05) for s in (-1,1)]
    many([(x,0,.02,3.4,.24,.03) for x in range(int(x0)+2,int(x1),8)],mat('#e8ca6a',.4));many([(X,s*7.6,.02,L_,.18,.03) for s in (-1,1)],mat('#dfe5ec',.35))
    R=random.Random(3);many([(R.uniform(-40,40),R.uniform(-7,7),.012,R.uniform(.4,1.5),.035,.012) for _ in range(26)],mat('#1a2236',.8))          # a few small thin cracks
    for s in (-1,1): box(X,s*8.9,.12,L_,2.2,.24,mat('#6a7690',.45,0,'stone'),.02)
    rail(x0,x1,-10.4)
    if near: rail(x0,x1,10.4,hurt)
    for t in towers:
        for s in (-1,1):
            box(t,s*12.2,18,4.2,3.2,120,st,.12);[box(t,s*12.2,z,4.7,3.7,1.2,cb,.08) for z in (8,24,40,56,72)]
        for z in (26,50,74): box(t,0,z,3.,24,3.4,st,.1);box(t,0,z+2.0,3.4,24,.5,cb,.03)
        box(t,0,78.6,1.,1.,1.4,emit('#ff4a4a',6.),.1)
        box(t,0,-28,9,34,14,mat('#56627e',.6,0,'stone'),.2)
    def cab(x):
        if towers[0]<=x<=towers[1]: u=(x-towers[0])/(towers[1]-towers[0]);return 17+58*(2*u-1)**2
        d=min(abs(x-towers[0]),abs(x-towers[1]));return max(1,75-d*1.15)
    H=[]
    for s in (-1,1):
        xs=list(range(int(x0),int(x1)+1,6))
        for a_,b_ in zip(xs,xs[1:]): beam((a_,s*12.2,cab(a_)),(b_,s*12.2,cab(b_)),.75,.75,cb,0)
        H+=[(x,s*12.2,cab(x)/2,.16,.16,cab(x)) for x in xs if all(abs(x-t)>3 for t in towers)]
    many(H,mat('#cf8a78',.4,.05));many([(x,s*12.2,cab(x)-.7,.35,.35,.35) for s in (-1,1) for x in range(int(x0),int(x1),6)],emit('#ffe3a0',6.))
    for x in range(-100,101,20):
        if x0<x<x1: blamp(x,-10.,1,2600 if lit and lit[0]<=x<=lit[1] else 0)
def boat():
    """square police boat facing -x: white and blue hull, cabin, search lamp, rails, life ring. Water line at z=0, deck at 2.2"""
    wh=mat('#a9b4c6',.24);bl=mat('#2458a8',.25);dk=mat('#1b2338',.35);ch=mat('#cfd6de',.1);wd=mat('#9a6a42',.5,0,'wood');gl=ST.GL[0] if ST.GL else ST.glass()
    def mk():
        prism([(-9.4,2.6),(-7.4,-1.2),(8,-1.2),(8.4,2.3)],3.2,-3.2,wh,.1);prism([(-9.15,2.15),(-8.5,.9),(8.15,.9),(8.3,1.9)],3.26,-3.26,bl,.02)
        box(-.5,0,2.38,16.6,5.7,.12,wd,0)
        for s in (-1,1):
            box(-.2,s*3.1,2.75,17.,.3,.5,wh,.05);many([(-7.5+i*2.5,s*3.1,3.25,.1,.1,.7) for i in range(7)],ch);box(0,s*3.1,3.6,15.2,.12,.12,ch,.02)
        box(4.2,0,4.4,4.2,4.2,4.1,wh,.08);box(4.2,0,6.6,5.,5.,.35,bl,.06);box(2.06,0,5.2,.06,3.4,1.3,emit('#ffdf9c',1.6),0)
        for s in (-1,1): box(4.2,s*2.12,5.2,3.2,.06,1.2,emit('#ffdf9c',1.6),0)
        box(4.2,2.16,3.1,3.9,.05,.6,bl,0);box(3.4,0,7.05,.5,.9,.5,dk,.04);box(5.4,0,7.5,.12,.12,1.6,ch,.01);box(4.2,-1.2,7.,.6,.6,.45,emit('#4f8cff',5.),.05);box(4.2,1.2,7.,.6,.6,.45,emit('#4f8cff',5.),.05)
        txt('POLICE',-1.,3.3,1.45,1.0,mat('#ffffff',.4,.5))
        for k in range(8): a=k*PI/4;o=box(-5.+.55*math.cos(a),3.34,3.35+.55*math.sin(a),.5,.2,.26,mat('#e5484d' if k%2 else '#f4f0ea',.4),.04);o.rotation_euler=(0,-a+PI/2,0)
        box(-7.2,0,3.2,.3,.3,1.6,dk,.03);box(-7.3,0,4.2,.8,.9,.8,dk,.06);box(-7.74,0,4.2,.1,.7,.62,emit('#fff6dd',14.),.02)
    g=grp(mk);g.scale=(1.7,)*3;return g
DECK=2.44*1.7
def pool(x,y,rx,ry,c,e,z=.06):
    """soft light shining up through the water: bright middle, fading out, broken up by little waves"""
    me=bpy.data.meshes.new('pool');me.from_pydata([(-rx,-ry,0),(rx,-ry,0),(rx,ry,0),(-rx,ry,0)],[],[(0,1,2,3)]);o=bpy.data.objects.new('pool',me);sc.collection.objects.link(o);o.location=(x,y,z);m=bpy.data.materials.new('pool');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links.new
    tc=N.new('ShaderNodeTexCoord');n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=1.1;n.inputs['Detail'].default_value=3;g=N.new('ShaderNodeNewGeometry');L(g.outputs['Position'],n.inputs['Vector']);v=N.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=(1/rx,1/ry,1);L(tc.outputs['Object'],v.inputs[0]);l=N.new('ShaderNodeVectorMath');l.operation='LENGTH';L(v.outputs[0],l.inputs[0])
    a=N.new('ShaderNodeMapRange');a.interpolation_type='SMOOTHERSTEP';L(l.outputs['Value'],a.inputs[0]);a.inputs[1].default_value=1;a.inputs[2].default_value=0;a.inputs[3].default_value=0;a.inputs[4].default_value=1;b=N.new('ShaderNodeMapRange');L(n.outputs[0],b.inputs[0]);b.inputs[1].default_value=.38;b.inputs[2].default_value=.64;b.inputs[3].default_value=.3;b.inputs[4].default_value=1
    q_=N.new('ShaderNodeMath');q_.operation='MULTIPLY';L(a.outputs[0],q_.inputs[0]);L(b.outputs[0],q_.inputs[1]);em=N.new('ShaderNodeEmission');em.inputs[0].default_value=rgb(c);k=N.new('ShaderNodeMath');k.operation='MULTIPLY';L(q_.outputs[0],k.inputs[0]);k.inputs[1].default_value=e;L(k.outputs[0],em.inputs[1]);t=N.new('ShaderNodeBsdfTransparent');ad=N.new('ShaderNodeAddShader');L(em.outputs[0],ad.inputs[0]);L(t.outputs[0],ad.inputs[1]);L(ad.outputs[0],N['Material Output'].inputs[0]);me.materials.append(m);o.visible_shadow=False;return o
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
    """Dad's face: the classic smile plus forehead wrinkles, creases by the eyes and smile lines. They follow his mood."""
    _look(path,kind,**k)
    if kind!='worn': return path
    from PIL import Image,ImageDraw,ImageFilter
    im=Image.open(path).convert('RGBA');S=im.width*2;a=S/256;up=k.get('sad',0) or 0;sm=k.get('smile',.5);W=[]
    for y,w,x0,x1,b in ((25,3.2,92,164,3),(37,4.0,76,180,4),(49,3.2,94,162,3)):                  # three forehead lines, a little wavy
        W.append(([(x0+(x1-x0)*i/24,y-b*math.sin(PI*i/24)*(.6+.9*up)+1.1*math.sin(i*.55+y)) for i in range(25)],w))
    for s_ in (-1,1):
        for dy,ey in ((-9,-14),(0,-1),(9,13)): W.append(([(128+s_*50,84+dy),(128+s_*57,84+(dy+ey)/2),(128+s_*65,84+ey)],2.5))   # crow's feet
        W.append(([(128+s_*(18+i*3.2),107+4*math.sin(PI*i/6)) for i in range(7)],2.3))                                         # tired line under the eye
        if sm>0: W.append(([(128+s_*(60+3*math.sin(PI*i/8)),128+i*4.6) for i in range(9)],2.6))
    ov=Image.new('RGBA',(S,S),(190,132,20,0));d=ImageDraw.Draw(ov)
    def ln(p,w,c,dy=0):
        n=len(p);P=[]
        for (x,y),(x2,y2) in zip(p,p[1:]): P+=[(x+(x2-x)*j/12,y+(y2-y)*j/12) for j in range(12)]
        for i,(x,y) in enumerate(P): r=w*a/2*(.35+.65*math.sin(PI*(i+.5)/len(P))**.6);d.ellipse((x*a-r,(y+dy)*a-r,x*a+r,(y+dy)*a+r),fill=c)
    for p,w in W: ln(p,w,(255,232,130,235),2.3)
    for p,w in W: ln(p,w,(158,102,8,255))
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
def blanket(w,c='#c9543f'):
    """a thick square blanket around the shoulders"""
    m,k=mat(c,.9,0,'cloth'),mat('#f0dcb8',.9,0,'cloth')
    def mk():
        box(0,-.66,-.25,4.3,.3,2.7,m,.08);[box(s*1.98,0,-.25,.36,1.5,2.7,m,.08) for s in (-1,1)];[box(s*1.32,.66,-.25,1.6,.3,2.7,m,.08) for s in (-1,1)];box(0,0,1.02,4.1,1.35,.26,m,.08)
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
    a=set(sc.objects);n=16
    for k in range(n): t=2*PI*k/n;o=box(-2.5+.78*math.cos(t),2.55,2.72+.72*math.sin(t),.32,.14,.16,dk,.03);o.rotation_euler=(0,-t+PI/2,0)
    box(-2.5,2.6,2.7,1.5,.1,.16,dk,.02);box(-2.5,2.55,2.7,.4,.18,.36,cr,.04)
    if rail_:                                                       # behind the car: road, railings, lamps and cables of the bridge
        box(0,-60,-1.6,26,110,.2,mat('#2a3550',.3,0,'stone'),0);many([(0,-16-i*9,-1.48,.3,4.,.03) for i in range(11)],mat('#e8ca6a',.4,.1))
        for s in (-1,1):
            many([(s*13,-14-i*4,.6,.3,.3,3.6) for i in range(24)]+[(s*13,-60,2.3,.3,100,.3),(s*13,-60,1.2,.2,100,.16)],mat('#8b98b4',.4,.06));many([(s*14.5,-16-i*9,12,.25,.25,26) for i in range(11)],mat('#c4543e',.4,.12))
            LAMP.append(grp(lambda:[(box(s*12.6,-12-i*16,6,.3,.3,15,mat('#3a4864',.35),0),box(s*10.9,-12-i*16,13,1.4,1.,.4,emit('#ffdf9c',14.),0)) for i in range(7)]))
        for s in (-1,1): box(s*12,-96,20,4.5,4,70,mat('#a8402f',.45,.12),.1)
        box(0,-96,26,24,3,4,mat('#a8402f',.45,.12),.1);box(0,-96,44,24,3,4,mat('#a8402f',.45,.12),.1)
LAMP=[]
def belt(w,s=1):
    """seat belt across the chest"""
    m=mat('#20283c',.6)
    def mk():
        o=box(0,.54,.05,.3,.05,2.5,m,.0);o.rotation_euler=(0,s*q(38),0);box(0,.54,-.88,2.02,.05,.28,m,0);box(-s*.78,.58,-.86,.42,.1,.4,mat('#cfd6de',.15),.03);box(-s*.78,.64,-.86,.24,.04,.2,mat('#e5484d',.4,.3),.02)
    g=grp(mk);w.hold(g,'Torso',(0,0,0));g.scale=(1,1,1);return g
def dash():
    """the dashboard seen from the seats: glowing clock, radio, vents, photo of Dad and Milo, party horn"""
    dk=mat('#1a2133',.5);pn=mat('#2a344c',.45);ch=mat('#cfd6de',.1);wd=mat('#7a4a2c',.35,0,'wood')
    box(0,-.6,0,16,1.,5.,dk,.1);box(0,-.05,1.9,16,.5,.7,mat('#232c42',.5),.1);box(0,-.06,-.1,7.4,.2,2.9,wd,.06);box(0,.06,.55,4.2,.14,1.35,mat('#05080f',.15),.05);say('11:52',0,.15,.52,1.05,emit('#5fffd0',5.))
    box(-.2,.08,-.95,3.4,.12,.6,pn,.04);many([(-1.1+i*.3,.16,-.95,.03,.03,.34) for i in range(8)],emit('#ffb35a',2.5));[cyl(s*2.5,.1,-.95,.32,.26,ch,.04,(PI/2,0,0)) for s in (-1,1)]
    for s in (-1,1): box(s*5.2,-.04,.5,2.3,.2,1.7,pn,.06);many([(s*5.2,.1,.5-.55+i*.28,1.9,.1,.1) for i in range(5)],mat('#0c111c',.5))
    def ph(): box(0,0,0,1.5,.06,1.9,mat('#fff8e6',.7),.01);box(0,.04,.18,1.24,.03,1.3,mat('#7ec3f0',.6),0);box(.26,.06,.0,.46,.03,.5,mat('#ff7a1f',.6),0);box(.26,.07,.38,.3,.03,.3,mat('#f5cd30',.6),0);box(.26,.08,.56,.34,.03,.1,mat('#5a3a22',.6),0);box(-.26,.06,-.12,.38,.03,.4,mat('#e5352b',.6),0);box(-.26,.07,.18,.25,.03,.25,mat('#f5cd30',.6),0);box(-.26,.08,.33,.28,.03,.08,mat('#3f78c4',.6),0)
    g=grp(ph);g.location=(-3.0,.45,3.1);g.rotation_euler=(q(-12),0,q(8))
    h=grp(lambda:(cyl(0,0,0,.16,1.3,mat('#ff5d8f',.35,.1),.02,(0,PI/2,0)),box(-.95,0,0,.7,.7,.7,mat('#ffd24a',.35,.1),.05),box(.8,0,0,.35,.18,.18,mat('#ffffff',.4),.03)));h.location=(2.9,.3,2.65);h.rotation_euler=(0,q(8),q(20))
