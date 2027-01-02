"""The race track at night after rain: wet rough asphalt (real displacement), walls, fence, full stands (instancing), floodlights, flags, smoke and fire you can see into."""
from people import *
import numpy as np
from mathutils import noise as NZ
def asphalt(wet=.75):
    m=bpy.data.materials.new('asphalt');m.use_nodes=True;m['tex']=1;w=Nodes(m);b=w.N['Principled BSDF'];P=w.N.new('ShaderNodeNewGeometry').outputs['Position'];se=w.N.new('ShaderNodeSeparateXYZ');w.L(P,se.inputs[0])
    big=w.noise(P,.07,5,lo=.32,hi=.68);grit=w.noise(P,7,5,lo=.3,hi=.7);run=w.noise(P,.35,4,(.04,1,1),.35,.7);pud=w.map(w.noise(P,.085,4,(.55,1,1),.0,1.),.50,.58,0,1);rub=w.map(w.noise(P,.5,3,(.02,1,1),.42,.62),0,1,0,1)
    c=w.tint('#3a4050',w.m('ADD',.62,w.m('MULTIPLY',big,.5)));c=w.mix(w.m('MULTIPLY',rub,.55),c,'#161922');c=w.mix(w.m('MULTIPLY',grit,.25),c,'#565e72');c=w.mix(w.m('MULTIPLY',pud,.75),c,'#0c1220');w.L(c,b.inputs['Base Color'])
    dry=w.m('ADD',.24,w.m('MULTIPLY',grit,.22));dry=w.m('SUBTRACT',dry,w.m('MULTIPLY',big,.10*wet));w.L(w.m('ADD',w.m('MULTIPLY',dry,w.m('SUBTRACT',1,pud)),w.m('MULTIPLY',pud,.035)),b.inputs['Roughness']);b.inputs['Specular IOR Level'].default_value=.6
    w.L(w.bump(w.m('MULTIPLY',w.m('ADD',grit,w.m('MULTIPLY',big,.3)),w.m('SUBTRACT',1,w.m('MULTIPLY',pud,.94))),.55,.10),b.inputs['Normal']);return m
def ground(x0,x1,y0,y1,step=.6):
    """the road surface as a real bumpy mesh: small waves and patches pushed up and down (displacement)"""
    nx,ny=int((x1-x0)/step)+1,int((y1-y0)/step)+1;X,Y=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y0,y1,ny));Z=.05*np.sin(X*.21+np.sin(Y*.3))*np.sin(Y*.27+1)+.022*np.sin(X*1.3+Y*.7)*np.sin(Y*1.9-X*.4)+np.random.RandomState(2).normal(0,.008,X.shape)
    V=np.stack([X.ravel(),Y.ravel(),Z.ravel()-.02],1);a=(np.arange(ny-1)[:,None]*nx+np.arange(nx-1)).ravel();F_=np.stack([a,a+1,a+nx+1,a+nx],1);me=bpy.data.meshes.new('track');me.from_pydata(V.tolist(),[],F_.tolist());me.polygons.foreach_set('use_smooth',[True]*len(F_));o=bpy.data.objects.new('track',me);sc.collection.objects.link(o);me.materials.append(asphalt());return o
def proto(B,name):
    """one small model made of coloured blocks, hidden, ready to be reused: [(x,y,z,w,d,h,colour,glow)]"""
    vs,fs,mi_,ms=[],[],[],[]
    for x,y,z,w,d,h,c,*e in B:
        m=mat(c,.55,e[0] if e else .0)
        if m not in ms: ms.append(m)
        n=len(vs);vs+=[(x+a*w/2,y+b*d/2,z+k*h/2) for a,b,k in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))];fs+=[tuple(n+i for i in f) for f in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))];mi_+=[ms.index(m)]*6
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);[me.materials.append(m) for m in ms];me.polygons.foreach_set('material_index',mi_);return me
def put(me,x,y,z,yaw=0,s=1.,par=None): o=bpy.data.objects.new(me.name,me);o.location=(x,y,z);o.rotation_euler=(0,0,yaw);o.scale=(s,)*3;o.parent=par;sc.collection.objects.link(o);return o
def fans(n=26,seed=3):
    """26 different little fans; the whole crowd is made of copies of these"""
    R=random.Random(seed);M_=[]
    for i in range(n):
        sh=R.choice(('#e0322e','#1f49c8','#f4f6fa','#ffd23a','#2f8f5b','#8a5aa8','#ff8a2a','#39a9ee','#e86aa0','#39435c'));sk=R.choice(('#f2c9a0','#8a5a3a','#f5cd30','#c98f62','#f5cd30','#5c3b28'));hr=R.choice(('#2a1c18','#5a3a22','#1c1c26','#c9973f','#e0322e','#1f49c8'));up=i%3
        B=[(0,0,2.1,1.9,.95,1.9,sh),(-.48,0,.55,.9,.9,1.3,'#26314f'),(.48,0,.55,.9,.9,1.3,'#26314f'),(0,0,3.65,1.15,1.1,1.15,sk),(0,-.06,4.28,1.25,1.2,.35,hr),(0,-.5,3.9,1.25,.25,.8,hr),(-.25,.56,3.75,.12,.04,.2,'#14171f'),(.25,.56,3.75,.12,.04,.2,'#14171f'),(0,.56,3.42,.45,.04,.08,'#14171f')]
        for s in (-1,1):
            if up==0 or (up==1 and s>0): B+=[(s*1.42,.1,3.5,.85,.85,1.7,sh),(s*1.42,.1,4.5,.84,.84,.4,sk)]
            else: B+=[(s*1.42,.1,2.1,.85,.85,1.7,sh),(s*1.42,.1,1.1,.84,.84,.4,sk)]
        if i%5==0: B+=[(1.42,.2,5.9,.10,.10,2.6,'#e9edf4'),(2.3,.2,6.6,1.8,.06,1.1,R.choice(('#1f49c8','#e0322e','#ffd23a','#f4f6fa')))]
        if i%6==1: B+=[(1.42,.62,4.75,.42,.10,.62,'#cfe2ff',2.2)]
        M_.append(proto(B,f'fan{i}'))
    return M_
class Stand:
    """a stand full of people along the track. Everybody is a copy of one of 26 models, in four groups that jump at different moments"""
    def __init__(s,x0,x1,y,side=-1,rows=9,seed=1,step=2.9):
        R=random.Random(seed);P=fans();s.g=[bpy.data.objects.new(f'jump{i}',None) for i in range(4)];[sc.collection.objects.link(g) for g in s.g];L=x1-x0;cx=(x0+x1)/2;B=[]
        for r_ in range(rows):
            yy=y+side*r_*2.7;z=3.4+r_*1.75;B.append((cx,yy,z/2-.1,L,2.75,z-.2));x=x0+R.uniform(0,2)
            while x<x1:
                if R.random()<.94: put(R.choice(P),x,yy+R.uniform(-.25,.25),z-.2,(PI if side>0 else 0)+R.uniform(-.25,.25),R.uniform(.9,1.08),R.choice(s.g))
                x+=step*R.uniform(.9,1.12)
        many(B,mat('#39435c',.7));many([(cx,y+side*(r_*2.7-1.32),3.25+r_*1.75,L,.08,.16) for r_ in range(rows)],mat('#8fa0cc',.4,.25));top=3.4+rows*1.75+13;back=y+side*rows*2.7
        box(cx,y+side*1.4*-1,1.9,L,.3,3.8,mat('#1f49c8',.5),0);n=int(L/16);[put(PAD[i%len(PAD)],x0+8+i*16,y+side*-1.62,1.9,PI if side>0 else 0) for i in range(n)]
        o=box(cx,y+side*rows*1.35,top,L,rows*3.4,.6,mat('#2a3350',.5),0);o.rotation_euler=(-side*q(7),0,0);many([(x0+4+i*18,back,top/2,.7,.7,top) for i in range(int(L/18)+1)],mat('#5b6472',.4));box(cx,back+side*.6,top*.55,L,.4,top*1.1,mat('#1a2240',.8),0)
        many([(x0+3+i*6,y+side*2.,top-.9+.0,2.6,.5,.28) for i in range(int(L/6))],emit('#fff3da',9.));s.side=side
    def at(s,t):
        for i,g in enumerate(s.g): g.location.z=.55*max(0,math.sin(t*6.2+i*1.9))
PAD=[]
def sponsors():
    """long boards, one picture each, reused all along the walls"""
    for t,bg,fg in (('BRICK MART','#f4f6fa','#1f49c8'),('FROG FUEL','#2f8f5b','#ffd23a'),('MIDNIGHT CUP','#14171f','#ffd23a'),('CHEESE PUFFERS','#ff8a2a','#14171f'),('GUMMY TOWN','#e86aa0','#f4f6fa'),('TUBBY TIRES','#ffd23a','#14171f')):
        f=f'/dev/shm/kl/skin/pad_{t[:4]}.png'
        if not os.path.exists(f): im=Image.new('RGB',(960,200),bg);g=LV.word(t,120,fg);g=LV.fit(g,880,170);im.paste(g,(480-g.width//2,100-g.height//2),g);im.save(f)
        me=bpy.data.meshes.new('pad');me.from_pydata([(-7.4,.02,-1.5),(7.4,.02,-1.5),(7.4,.02,1.5),(-7.4,.02,1.5)],[],[(1,0,3,2)]);u=me.uv_layers.new();[setattr(u.data[i],'uv',v) for i,v in enumerate(((0,0),(1,0),(1,1),(0,1)))];me.materials.append(skin(f,.3,.4,.35));PAD.append(me)
def walls(x0,x1,y,side):
    """concrete wall with boards, and a catch fence of wire on posts: one panel, copied"""
    L=x1-x0;cx=(x0+x1)/2;box(cx,y,1.,L,1.,2.,concrete('#8a93a8'),0);box(cx,y,2.06,L,1.1,.16,mat('#e0322e',.4),0);[put(PAD[(i*5+2)%len(PAD)],x0+8+i*16,y-side*.54,1.,PI if side>0 else 0,.62) for i in range(int(L/16))]
    nb=[((-3,0,z),(3,0,z),.035) for z in [2.3+i*.55 for i in range(13)]]+[((x,0,2.2),(x,0,9),.035) for x in [-3+i*.55 for i in range(11)]];o=bars(nb,mat('#8d97ab',.3));o.hide_render=True;po=proto([(0,0,5.2,.28,.28,10.4,'#5b6472'),(0,-.5*0,10.2,.3,.3,.3,'#5b6472')],'post')
    for i in range(int(L/6)+1): put(o.data,x0+i*6+3,y+side*.3,0);put(po,x0+i*6,y+side*.3,0)
def tower(x,y,to,en=90000,c='#e8f0ff'):
    """floodlight mast: twelve lamps, one real light, soft shadows"""
    d=(Vector(to)-Vector((x,y,0)));d.z=0;yaw=math.atan2(d.y,d.x)-PI/2;me=TW.get('m') or TW.setdefault('m',proto([(0,0,17,.9,.9,34,'#4a5570'),(0,0,36,9,.5,6.4,'#39435c')]+[(-3.3+i*2.2,.35,34.2+j*1.9,1.7,.3,1.4,'#ffffff',14.) for i in range(4) for j in range(3)],'mast'));put(me,x,y,0,yaw);a=area((x,y,36),to,en,c,7.);a.visible_glossy=False
    return a
TW={}
class Flags:
    """flags that ripple in the wind"""
    def __init__(s,P,h=13,w=5.,ht=3.,wind=1.):
        s.o=[];s.w,s.h=w,ht;nx,ny=14,6
        for i,(x,y) in enumerate(P):
            box(x,y,h/2,.16,.16,h,mat('#c9d0dc',.3),0);me=bpy.data.meshes.new('flag');me.from_pydata([(0,0,0)]*(nx*ny),[],[(j*nx+k,j*nx+k+1,(j+1)*nx+k+1,(j+1)*nx+k) for j in range(ny-1) for k in range(nx-1)]);o=bpy.data.objects.new('flag',me);sc.collection.objects.link(o);o.location=(x,y,h-.2);ms=('#1f49c8','#f4f6fa') if i%2 else ('#e0322e','#ffd23a');[me.materials.append(mat(c,.7)) for c in ms];[setattr(p,'material_index',((p.index//(nx-1))//2+(p.index%(nx-1))//4)%2) for p in me.polygons];[setattr(p,'use_smooth',True) for p in me.polygons];s.o.append((o,i*1.3))
        s.n=(nx,ny)
    def at(s,t):
        nx,ny=s.n
        for o,ph in s.o:
            C=[]
            for j in range(ny):
                for k in range(nx): u=k/(nx-1);C+=[s.w*u*(.96+.03*math.sin(t*5+ph)),.55*u**.7*math.sin(7*u-t*9+ph+j*.25),-s.h*j/(ny-1)-.5*u*u+.16*u*math.sin(9*u-t*8+ph)]
            o.data.vertices.foreach_set('co',C);o.data.update()
class Smoke:
    """smoke or fire you can really see into: the computer walks along every ray through it, step by step (ray marching), and the lights throw shadows into it"""
    def __init__(s,size=(6,6,6),c='#c9cede',dens=1.,fire=0.,scale=.45,seed=0):
        s.o=box(0,0,0,1,1,1,mat('#ffffff',.5),0);s.o.modifiers.clear();s.o.name='ray_smoke';s.o.visible_shadow=True;m=bpy.data.materials.new('ray_smoke');m.use_nodes=True;m['tex']=1;N=m.node_tree.nodes;L=m.node_tree.links.new;N.remove(N['Principled BSDF']);w=Nodes.__new__(Nodes);w.N=N;w.L=L
        tc=N.new('ShaderNodeTexCoord').outputs['Object'];ge=N.new('ShaderNodeNewGeometry').outputs['Position'];s.mv=N.new('ShaderNodeMapping');L(ge,s.mv.inputs[0]);n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=4;n.inputs['Roughness'].default_value=.62;n.inputs['Distortion'].default_value=.5;L(s.mv.outputs[0],n.inputs['Vector'])
        ln=N.new('ShaderNodeVectorMath');ln.operation='LENGTH';L(tc,ln.inputs[0]);fall=w.map(ln.outputs['Value'],.10,.50,1,0);h=w.m('SUBTRACT',w.m('ADD',n.outputs[0],w.m('MULTIPLY',fall,.62)),.72);d=w.m('MULTIPLY',w.map(h,0,.16,0,1),w.map(fall,0,.25,0,1));k=N.new('ShaderNodeValue');s.k=k.outputs[0];s.k.default_value=dens;f=N.new('ShaderNodeValue');s.f=f.outputs[0];s.f.default_value=fire
        v=N.new('ShaderNodeVolumePrincipled');v.inputs['Color'].default_value=rgb(c);v.inputs['Anisotropy'].default_value=.3;L(w.m('MULTIPLY',d,s.k),v.inputs['Density']);r=N.new('ShaderNodeValToRGB');L(w.map(h,0,.42,0,1),r.inputs[0]);e=r.color_ramp.elements;e[0].color=rgb('#a51c05');e[1].color=rgb('#fff0b0');e[1].position=.95;x=e.new(.35);x.color=rgb('#ff5a0c');y=e.new(.65);y.color=rgb('#ffae2e');L(r.outputs[0],v.inputs['Emission Color']);L(w.m('MULTIPLY',w.m('MULTIPLY',d,w.map(h,.03,.45,.05,1)),s.f),v.inputs['Emission Strength']);L(v.outputs[0],N['Material Output'].inputs['Volume']);s.o.data.materials.clear();s.o.data.materials.append(m);s.o.scale=size
    def at(s,loc,size,dens=None,fire=None,drift=(0,0,0)):
        s.o.location=loc;s.o.scale=size
        if dens is not None: s.k.default_value=dens
        if fire is not None: s.f.default_value=fire
        s.mv.inputs['Location'].default_value=drift;s.o.hide_render=max(size)<.05
class Drizzle:
    """light rain: thousands of thin drops, each its own, blown a little sideways, splashing where they land"""
    def __init__(s,x0,x1,y0,y1,n=1500,h=22.,seed=3,size=.016):
        R=random.Random(seed);s.b=(x0,x1,y0,y1);s.h=h;s.n=n;V,F_=[],[];s.P=[(R.uniform(x0,x1),R.uniform(y0,y1),R.uniform(0,h)) for _ in range(n)];k=0
        for x,y,z in s.P:
            for z2 in (z,z+h): V+=[(x-size,y,z2),(x+size,y,z2),(x+size+.10,y,z2+.95),(x-size+.10,y,z2+.95)];F_.append((k,k+1,k+2,k+3));k+=4
        me=bpy.data.meshes.new('rain');me.from_pydata(V,[],F_);s.o=bpy.data.objects.new('rain',me);sc.collection.objects.link(s.o);m=bpy.data.materials.new('glass_rain');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=rgb('#cfe0ff');b.inputs['Alpha'].default_value=.34;b.inputs['Emission Color'].default_value=rgb('#b4cbf0');b.inputs['Emission Strength'].default_value=.35;me.materials.append(m);s.o.visible_shadow=False
        s.R=proto([(math.cos(a)*.09,math.sin(a)*.09,.03,.014,.014,.05,'#cfe0ff',.5) for a in [i*PI/3 for i in range(6)]],'plip');s.pl=[put(s.R,0,0,-9) for _ in range(90)];s.seed=seed
    def at(s,t,x=0,y=0):
        s.o.location=(x,y,-((t*26.)%s.h))
        for i,o in enumerate(s.pl):
            u=(t*3.2+i/90*7.3);k=int(u);R=random.Random(k*97+i*13+s.seed);a=u-k;o.location=(x+R.uniform(s.b[0],s.b[1]),y+R.uniform(s.b[2],s.b[3]),.0);o.scale=(.5+2.*a,.5+2.*a,max(.02,1.4*math.sin(PI*a)))
def circuit(x0=-330,x1=90,near=True,far=True,lights=((-60,),(-150,),(-240,)),ys=(-17,15)):
    sponsors();night_sky('#3c4674',.9);g=ground(x0,x1,ys[0]-1,ys[1]+1);many([(x0+i*9,0,.03,4.2,.28,.02) for i in range(int((x1-x0)/9))]+[((x0+x1)/2,y,.03,x1-x0,.35,.02) for y in (ys[0]+1.8,ys[1]-1.8)],mat('#e9edf4',.4,.05));S=[]
    walls(x0,x1,ys[0]-1,-1);walls(x0,x1,ys[1]+1,1)
    if far: S.append(Stand(x0,x1,ys[0]-8,-1,9,1))
    if near: S.append(Stand(x0,x1,ys[1]+8,1,7,2))
    for (x,) in lights: tower(x-20,ys[0]-36,(x-8,0,0));tower(x+25,ys[1]+30,(x+12,0,0),70000,"#ffe9cc")
    fl=Flags([(x,ys[0]-6) for x in range(int(x0)+20,int(x1),26)]);box((x0+x1)/2,-60,-.5,(x1-x0)*1.5,160,.8,mat('#1c2a26',.9),0) if 0 else box((x0+x1)/2,0,-.9,(x1-x0)*1.6,260,.8,mat('#1b2430',.8),0)
    def at(t): [s.at(t) for s in S];fl.at(t)
    return at
