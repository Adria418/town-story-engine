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
def fans(n=26,seed=3,sad=False):
    """26 different little fans; the whole crowd is made of copies of these"""
    R=random.Random(seed);M_=[]
    for i in range(n):
        sh=R.choice(('#c3262e','#274a9e','#dfe3ea','#d9a92c','#3a7a52','#6d4f8a','#d9752a','#4a8fc0','#b8567f','#39435c','#1c2233','#7a8396','#8c3b34','#2b3550','#cfd4dd','#55606f'));sk=R.choice(('#f2c9a0','#8a5a3a','#f5cd30','#c98f62','#f5cd30','#5c3b28'));hr=R.choice(('#2a1c18','#5a3a22','#1c1c26','#c9973f','#e0322e','#1f49c8'));up=2 if sad else i%3
        B=[(0,0,2.1,1.9,.95,1.9,sh),(-.48,0,.55,.9,.9,1.3,'#26314f'),(.48,0,.55,.9,.9,1.3,'#26314f'),(0,0,3.65,1.15,1.1,1.15,sk),(0,-.06,4.28,1.25,1.2,.35,hr),(0,-.5,3.9,1.25,.25,.8,hr),(-.25,.56,3.75,.12,.04,.2,'#14171f'),(.25,.56,3.75,.12,.04,.2,'#14171f'),(0,.56,3.42,.45,.04,.08,'#14171f')]
        for s in (-1,1):
            if up==0 or (up==1 and s>0): B+=[(s*1.42,.1,3.5,.85,.85,1.7,sh),(s*1.42,.1,4.5,.84,.84,.4,sk)]
            else: B+=[(s*1.42,.1,2.1,.85,.85,1.7,sh),(s*1.42,.1,1.1,.84,.84,.4,sk)]
        if sad: B[8:9]=[(0,.56,3.42,.34,.04,.07,'#14171f')]
        if i%5==0 and not sad: B+=[(1.42,.2,5.9,.10,.10,2.6,'#e9edf4'),(2.3,.2,6.6,1.8,.06,1.1,R.choice(('#1f49c8','#e0322e','#ffd23a','#f4f6fa')))]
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
    def __init__(s,size=(6,6,6),c='#c9cede',dens=1.,fire=0.,scale=.45,seed=0,rag=1.):
        s.o=box(0,0,0,1,1,1,mat('#ffffff',.5),0);s.o.modifiers.clear();s.o.name='ray_smoke';s.o.visible_shadow=True;m=bpy.data.materials.new('ray_smoke');m.use_nodes=True;m['tex']=1;N=m.node_tree.nodes;L=m.node_tree.links.new;N.remove(N['Principled BSDF']);w=Nodes.__new__(Nodes);w.N=N;w.L=L
        tc=N.new('ShaderNodeTexCoord').outputs['Object'];ge=N.new('ShaderNodeNewGeometry').outputs['Position'];s.mv=N.new('ShaderNodeMapping');L(ge,s.mv.inputs[0]);n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=4;n.inputs['Roughness'].default_value=.62;n.inputs['Distortion'].default_value=.5;L(s.mv.outputs[0],n.inputs['Vector'])
        ln=N.new('ShaderNodeVectorMath');ln.operation='LENGTH';L(tc,ln.inputs[0]);fall=w.map(ln.outputs['Value'],.10,.50,1,0);h=w.m('SUBTRACT',w.m('ADD',w.m('SUBTRACT',w.m('MULTIPLY',n.outputs[0],rag),(rag-1)*.5),w.m('MULTIPLY',fall,.62)),.72);d=w.m('MULTIPLY',w.map(h,0,.16,0,1),w.map(fall,0,.25,0,1));k=N.new('ShaderNodeValue');s.k=k.outputs[0];s.k.default_value=dens;f=N.new('ShaderNodeValue');s.f=f.outputs[0];s.f.default_value=fire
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
def lawn():
    """mown grass: two greens in wide stripes, dark and wet, lit by the floodlights"""
    m=bpy.data.materials.new('grass');m.use_nodes=True;m['tex']=1;w=Nodes(m);b=w.N['Principled BSDF'];P=w.N.new('ShaderNodeNewGeometry').outputs['Position'];se=w.N.new('ShaderNodeSeparateXYZ');w.L(P,se.inputs[0]);st=w.m('GREATER_THAN',w.m('FRACT',w.m('DIVIDE',w.m('ADD',se.outputs[0],w.m('MULTIPLY',se.outputs[1],.35)),18)),.5);bl=w.noise(P,.25,5,a=.7,b=1.2);fi=w.noise(P,9,3,(1,1,1),.3,.7,.7,1.25)
    c=w.mix(st,'#2f6b34','#3d8140');w.L(w.tint(w.tint(c,bl),fi),b.inputs['Base Color']);b.inputs['Roughness'].default_value=.6;w.L(w.bump(w.m('ADD',fi,bl),.8,.12),b.inputs['Normal']);return m
def tuft(seed,n=70,r=2.2):
    """a patch of grass blades, copied hundreds of times along the edges"""
    R=random.Random(seed);V,F_,I_=[],[],[]
    for k in range(n):
        x,y=R.uniform(-r,r),R.uniform(-r,r);a=R.uniform(0,PI);h=R.uniform(.22,.62);w_=.045;dx,dy=math.cos(a)*w_,math.sin(a)*w_;lx,ly=R.uniform(-.16,.16),R.uniform(-.16,.16);b=len(V);V+=[(x-dx,y-dy,0),(x+dx,y+dy,0),(x+lx,y+ly,h)];F_.append((b,b+1,b+2));I_.append(k%3)
    me=bpy.data.meshes.new('tuft');me.from_pydata(V,[],F_);[me.materials.append(mat(c,.7)) for c in ('#3d8140','#4f9a4a','#2c6632')];me.polygons.foreach_set('material_index',I_);return me
def letters(t,c='#c3262e',edge='#1a2c6b'):
    """the long white wall with giant stretched letters"""
    f='/dev/shm/kl/skin/wall_'+t.replace(' ','_')+'.png'
    if not os.path.exists(f):
        im=Image.new('RGB',(4096,300),'#f1f3f6');g=LV.word(t,300,c,edge,16);g=g.crop(g.getbbox()).resize((3600,226),Image.LANCZOS);im.paste(g,(248,37),g);d=ImageDraw.Draw(im);d.rectangle((0,0,4096,10),fill=edge);d.rectangle((0,290,4096,300),fill='#8c939f');r=np.random.RandomState(4);a=np.asarray(im).astype(float)
        for _ in range(60): x=r.randint(0,4000);w=r.randint(4,40);a[r.randint(0,160):,x:x+w]*=r.uniform(.93,.985)                                     # dirt and tyre rubber on the paint
        Image.fromarray(a.clip(0,255).astype('uint8')).save(f)
    return skin(f,.25,.45,.03)
def fence():
    """one piece of the tall safety fence: a steel lattice mast, a long brace, cables and wire mesh leaning in over the track"""
    st=mat('#8d97ab',.32);H_=17;S=[]
    for dy in (0,-1.1): S.append(((0,dy,0),(0,dy,H_),.24))
    for k in range(11): z=k*1.55;S+=[((0,0,z),(0,-1.1,z+1.55),.11),((0,-1.1,z),(0,0,z),.11)]
    S+=[((0,0,H_),(0,2.6,H_+2.4),.2),((.1,-.5,3),(13.9,-.5,13.5),.24)]+[((0,0,z),(14,0,z),.05) for z in [4.8+i*.9 for i in range(14)]]+[((0,.45*i+.2,H_+.4*i),(14,.45*i+.2,H_+.4*i),.05) for i in range(6)];a=bars(S,st);a.hide_render=True
    w=bars([((x,0,4.8),(x,0,H_),.022) for x in [i*.7 for i in range(20)]],mat('#77819a',.4));w.hide_render=True;return a.data,w.data
def circuit(x0=-330,x1=90,near=True,far=True,finish=-234,sad=False,gate=None,dim=None):
    """wide night track after the user's photo: grass, white wall with giant letters, steel fence, and a big packed stand set well back"""
    dim=(.42 if sad else 1.) if dim is None else dim;sponsors();night_sky('#3c4674',.9);Y0,Y1=-24,21;L=x1-x0;cx=(x0+x1)/2;ground(x0,x1,Y0,Y1);wh=mat('#e9edf4',.4,.05);many([(x0+i*9,0,.05,4.2,.28,.02) for i in range(int(L/9))]+[(cx,Y0+1.2,.05,L,.4,.02),(cx,Y1-1.2,.05,L,.4,.02)],wh)
    ye=mat('#e9b92e',.5);many([(x0+i*2,Y0+.45,.06,1.9,.5,.03) for i in range(int(L/2)) if i%2],ye)
    gr=lawn();box(cx,Y0-5.5,-.10,L*1.4,11.2,.12,gr,0);box(cx,Y1+60,-.10,L*1.6,120.2,.12,gr,0);T_=[tuft(i) for i in range(5)];R=random.Random(4);[put(R.choice(T_),x0+i*3.6+R.uniform(-.8,.8),y+R.uniform(-.5,.5),-.03,R.uniform(0,6),R.uniform(.8,1.2)) for i in range(int(L/3.6)) for y in (Y0-2.4,Y0-5.9,Y0-9.2,Y1+2.4,Y1+6,Y1+10)]
    # finish line: yellow and black squares, then a white stripe
    bk=mat('#14171f',.5);many([(finish+i*1.5,Y0+1+j*1.5,.07,1.5,1.5,.03) for i in range(4) for j in range(29) if (i+j)%2],ye);many([(finish+i*1.5,Y0+1+j*1.5,.07,1.5,1.5,.03) for i in range(4) for j in range(29) if (i+j)%2==0],bk);box(finish+6.6,-1.5,.07,1.6,44,.03,wh,0)
    # white wall
    W_=Y0-11.5;box(cx,W_-.6,2.5,L*1.2,1.2,5.,mat('#e6e9ee',.5),0);t=letters('MIDNIGHT CUP');n=int(L/68)+1
    for i in range(n):
        me=bpy.data.meshes.new('wall');a=x0+i*68;me.from_pydata([(a,W_+.03,0),(a+68,W_+.03,0),(a+68,W_+.03,5),(a,W_+.03,5)],[],[(1,0,3,2)]);u=me.uv_layers.new();[setattr(u.data[k],'uv',v) for k,v in enumerate(((0,0),(1,0),(1,1),(0,1)))];me.materials.append(t);o=bpy.data.objects.new('wall',me);sc.collection.objects.link(o)
    A,M_=fence();[(put(A,x0+i*14,W_-1.4,0),put(M_,x0+i*14,W_-1.4,0)) for i in range(int(L/14)) if gate is None or abs(x0+i*14+7-gate)>15]
    # walkway with railings, then the stand
    bl=mat('#24407e',.55);rl=mat('#c9d0dc',.3);y=W_-4.6;box(cx,y,2.6,L,5.,5.2,mat('#39435c',.7),0);box(cx,y+2.55,4.6,L,.12,2.2,bl,0);many([(cx,y+2.5,z,L,.10,.10) for z in (6.2,6.9,7.6)]+[(x0+i*3.5,y+2.5,6.6,.10,.10,2.2) for i in range(int(L/3.5))],rl)
    S=Big(x0,x1,y-4.2,sad=sad);y2=W_-.2;o=box(finish+3,y2-2.,9.2,8,3.4,.4,mat('#39435c',.5),0);many([(finish+3+s*3.8,y2-2,6.,.3,.3,12) for s in (-1,1)],rl);box(finish+3,y2-.3,10.2,8,.1,2.,bl,0);g=grp(lambda:box(0,0,0,7.4,.2,3.6,mat('#3f86d8',.4,.35),0));g.location=(finish+3,y2,15);say('BRICK',finish+3,y2+.15,15.8,1.4,mat('#ffffff',.4,.8));say('MART',finish+3,y2+.15,14.3,1.4,mat('#ffffff',.4,.8))
    # lamps: tall masts behind the stand and out on the grass
    for x in range(int(x0)+30,int(x1),75): tower(x,S.back-6,(x,-4,0),170000*dim)
    for x in range(int(x0)+60,int(x1),105): tower(x,Y1+44,(x,-34,8),260000*dim*(.72 if dim<1 else 1),'#fff0dc')
    # across the grass: low garages, trucks, trees and a scoreboard
    R=random.Random(8);far_=Y1+88;many([(x0-40+i*22,far_,4,20,9,8) for i in range(int(L/22)+4)],mat('#8a93a8',.6));many([(x0-40+i*22+d,far_-4.6,3,5,.2,5.4) for i in range(int(L/22)+4) for d in (-6,0,6)],mat('#ffd9a0',.5,1.1));many([(x0-60+i*9+R.uniform(-2,2),far_+22,R.uniform(6,9),R.uniform(7,10),7,R.uniform(14,22)) for i in range(int(L/9)+14)],mat('#1d3a2a',.9));many([(x0+i*31,far_-16,2.6,12,4,4.4) for i in range(int(L/31))],mat('#e9edf4',.4));many([(x0+i*31,far_-13.9,2.8,12,.1,1.) for i in range(int(L/31))],mat('#c3262e',.4))
    fl=Flags([(x,Y1+14) for x in range(int(x0)+20,int(x1),44)]);box(cx,0,-.9,L*2,420,.8,mat('#16221c',.9),0)
    def at(t): S.at(0 if sad else t);fl.at(t)
    return at
class Big:
    """the main stand: sixteen steep rows, people packed shoulder to shoulder, aisles, and press boxes along the top. Everyone is a copy of one of 40 models"""
    def __init__(s,x0,x1,y,rows=16,step=2.55,seed=1,sad=False):
        R=random.Random(seed);P=fans(40,11,sad);s.g=[bpy.data.objects.new(f'jump{i}',None) for i in range(5)];[sc.collection.objects.link(g) for g in s.g];L=x1-x0;cx=(x0+x1)/2;B=[];dp,up=2.55,1.85;z0=5.4;ai=[x for x in range(int(x0)+20,int(x1),42)]
        for r in range(rows):
            yy=y-r*dp;z=z0+r*up;B.append((cx,yy,z/2,L,dp,z));x=x0+R.uniform(0,2)
            while x<x1:
                if all(abs(x-a)>2.4 for a in ai) and R.random()<.965: put(R.choice(P),x,yy+R.uniform(-.2,.2),z,R.uniform(-.35,.35),R.uniform(.84,1.02),R.choice(s.g))
                x+=step*R.uniform(.92,1.08)
        many(B,mat('#6f7a90',.75));many([(a,y-r*dp+.6,z0+r*up+.3,3.4,.9,.6) for a in ai for r in range(rows)],mat('#b9c2d2',.6));many([(a+d,y-rows*dp/2,z0+rows*up/2+2.4,.1,.1,.1) for a in ai for d in (-2,2)],mat('#c9d0dc',.3));s.back=y-rows*dp;top=z0+rows*up
        box(cx,s.back-4,top/2+5,L,8,top+10,mat('#39435c',.7),0);box(cx,s.back+.1,top+5.6,L,.2,4.4,mat('#101a30',.1),0);many([(x0+6+i*12,s.back+.25,top+5.4,9.6,.1,3.4) for i in range(int(L/12))],mat('#ffe2ac',.4,1.3));many([(x0+i*12,s.back+.3,top+5.6,.5,.3,5) for i in range(int(L/12)+1)],mat('#c9d0dc',.4));box(cx,s.back-1.4,top+10.3,L,10,.7,mat('#e6e9ee',.5),0);many([(cx,s.back+.3,top+2.8,L,.3,1.)],mat('#c3262e',.5))
    def at(s,t):
        for i,g in enumerate(s.g): g.location.z=.42*max(0,math.sin(t*5.6+i*1.7))
