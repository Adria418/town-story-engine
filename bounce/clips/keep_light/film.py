"""draws KEEP THE LIGHT ON.  python film.py OUT WxH SAMPLES a,b,c | a-b[:step]   (picture numbers); also writes OUT/pts/NNNN.json with where every head is"""
import sys,os,math,json,random,numpy as np
E='/home/user/cocajolaoffical/town-story-engine/';C=E+'bounce/clips/keep_light/';sys.path[:0]=[E+'blender',C]
import bpy
from mathutils import Vector,Euler,Matrix
from bpy_extras.object_utils import world_to_camera_view as w2c
import rbx_import as RI,faces,story as ST
OUT,RES,SPP,WHICH=sys.argv[1],[int(x) for x in sys.argv[2].split('x')],int(sys.argv[3]),sys.argv[4]
TMP=f'/dev/shm/kl/faces/';os.makedirs(OUT+'/pts',exist_ok=True);os.makedirs(TMP,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='BLENDER_EEVEE';sc.render.resolution_x,sc.render.resolution_y=RES;ee=sc.eevee;ee.taa_render_samples=SPP
for a,v in (('use_shadows',True),('use_raytracing',False),('shadow_ray_count',2),('shadow_step_count',6),('use_fast_gi',True),('fast_gi_distance',5.),('shadow_resolution_scale',1.)):
    try:setattr(ee,a,v)
    except Exception:pass
sc.view_settings.view_transform='Standard';sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.compression=15
R=random.Random(5);rgb=lambda h:RI.lin([int(h[i:i+2],16)/255 for i in (1,3,5)])+(1,)
COL={}
def group(n):
    c=bpy.data.collections.new(n);sc.collection.children.link(c);COL[n]=c;return c
ROOM,EXT,SEA=group('room'),group('ext'),group('sea');CUR=ROOM
def put(o):
    for c in list(o.users_collection): c.objects.unlink(o)
    CUR.objects.link(o);return o
def mat(n,c,r=.6,e=0.,met=0.,tex=None,tile=1.,bump=.0,noise=0.,fog=None,ec=None):
    """tex = photo in assets/textures laid over the colour; noise = soft patches of wear; fog=(colour,start,length) fades into the mist with distance"""
    if n in bpy.data.materials: return bpy.data.materials[n]
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];L=nt.links.new;N=lambda t:nt.nodes.new('ShaderNode'+t)
    b.inputs['Base Color'].default_value=rgb(c);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=met
    if e: b.inputs['Emission Color'].default_value=rgb(ec or c);b.inputs['Emission Strength'].default_value=e
    if noise or bump:
        tc=N('TexCoord');nz=N('TexNoise');nz.inputs['Scale'].default_value=tile;nz.inputs['Detail'].default_value=6;L(tc.outputs['Object'],nz.inputs['Vector'])
        if noise:
            mr=N('MapRange');mr.inputs['From Min'].default_value,mr.inputs['From Max'].default_value=.3,.7;mr.inputs['To Min'].default_value,mr.inputs['To Max'].default_value=1-noise,1+noise*.5;L(nz.outputs[0],mr.inputs[0])
            vm=N('VectorMath');vm.operation='SCALE';vm.inputs[0].default_value=rgb(c)[:3];L(mr.outputs[0],vm.inputs['Scale']);L(vm.outputs[0],b.inputs['Base Color'])
        if bump: bp=N('Bump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.1;L(nz.outputs[0],bp.inputs['Height']);L(bp.outputs[0],b.inputs['Normal'])
    if fog:
        cd=N('CameraData');mr=N('MapRange');L(cd.outputs['View Distance'],mr.inputs[0]);mr.inputs['From Min'].default_value,mr.inputs['From Max'].default_value=fog[1],fog[1]+fog[2];mr.inputs['To Max'].default_value=fog[3] if len(fog)>3 else 1
        em=N('Emission');em.inputs[0].default_value=rgb(fog[0]);mx=N('MixShader');L(mr.outputs[0],mx.inputs[0]);L(b.outputs[0],mx.inputs[1]);L(em.outputs[0],mx.inputs[2]);L(mx.outputs[0],nt.nodes['Material Output'].inputs[0])
    return m
TEXD=C+'tex/';IM={}
def img(n,data=True):
    if n not in IM: IM[n]=bpy.data.images.load(TEXD+n+'.png');IM[n].colorspace_settings.name='Non-Color' if data else 'sRGB'
    return IM[n]
def surf(m,t,nrm=1.,rough=True,scale=1.,uvsrc=None):
    """hang a normal map and a roughness map on a material"""
    nt=m.node_tree;L=nt.links.new;N=lambda q:nt.nodes.new('ShaderNode'+q);b=nt.nodes['Principled BSDF'];uv=N('TexCoord');mp=N('Mapping');mp.inputs['Scale'].default_value=(scale,)*3;L(uv.outputs['UV'],mp.inputs[0])
    a=N('TexImage');a.image=img(t+'_n');L(mp.outputs[0],a.inputs[0]);nm=N('NormalMap');nm.inputs[0].default_value=nrm;L(a.outputs[0],nm.inputs[1]);L(nm.outputs[0],b.inputs['Normal'])
    if rough: q=N('TexImage');q.image=img(t+'_r');L(mp.outputs[0],q.inputs[0]);L(q.outputs[0],b.inputs['Roughness'])
    return mp
def tmat(n,t,tint=None,met=0.,nrm=1.,scale=1.,fog=None):
    if n in bpy.data.materials: return bpy.data.materials[n]
    m=mat(n,'#ffffff',met=met,fog=fog);nt=m.node_tree;L=nt.links.new;mp=surf(m,t,nrm,True,scale);c=nt.nodes.new('ShaderNodeTexImage');c.image=img(t+'_c',False);L(mp.outputs[0],c.inputs[0]);b=nt.nodes['Principled BSDF']
    if tint: x=nt.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;L(c.outputs[0],x.inputs[6]);x.inputs[7].default_value=rgb(tint);L(x.outputs[2],b.inputs['Base Color'])
    else: L(c.outputs[0],b.inputs['Base Color'])
    return m
UVR=random.Random(2)
def uvs(o,round_=None):
    """picture size is the same on every object: 4 studs; on planks the grain runs along the long side"""
    me=o.data;uv=me.uv_layers.active or me.uv_layers.new();d=o.dimensions;lo=max(range(3),key=lambda i:d[i]);ox,oy=UVR.random(),UVR.random()
    for p in me.polygons:
        n=p.normal;k=max(range(3),key=lambda i:abs(n[i]));ax=[i for i in range(3) if i!=k]
        if ax[1]==lo and not round_: ax=ax[::-1]
        if round_ and k!=2:
            an=[math.atan2(me.vertices[me.loops[l].vertex_index].co.y,me.vertices[me.loops[l].vertex_index].co.x) for l in p.loop_indices];an=[a+2*math.pi if max(an)-a>math.pi else a for a in an]
            for l,a in zip(p.loop_indices,an): uv.data[l].uv=(a*round_/4+ox,me.vertices[me.loops[l].vertex_index].co.z/4+oy)
        else:
            for l in p.loop_indices: c=me.vertices[me.loops[l].vertex_index].co;uv.data[l].uv=(c[ax[0]]/4+ox,c[ax[1]]/4+oy)
def box(x,y,z,sx,sy,sz,m,rz=0.,bev=.04,rx=0.):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z),rotation=(rx,0,rz));o=bpy.context.object;o.scale=(sx,sy,sz);bpy.ops.object.transform_apply(location=False,rotation=False)
    if bev: b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=2
    o.data.materials.append(m);uvs(o);return put(o)
def cyl(x,y,z,r,h,m,r2=None,v=32,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cone_add(vertices=v,radius1=r,radius2=r if r2 is None else r2,depth=h,location=(x,y,z),rotation=rot);o=bpy.context.object;o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth=len(p.vertices)==4
    uvs(o,round(2*math.pi*max(r,r2 or 0)/4) *4/(2*math.pi) or 4/(2*math.pi))
    return put(o)
def torus(x,y,z,R_,r,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R_,minor_radius=r,major_segments=40,minor_segments=10,location=(x,y,z),rotation=rot);o=bpy.context.object;o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth=True
    return put(o)
def light(kind,loc,e,c,size=1.,to=None,**k):
    d=bpy.data.lights.new('l',kind);d.energy=e;d.color=rgb(c)[:3]
    if kind=='AREA': d.size=size
    elif kind=='SUN': d.angle=size
    else: d.shadow_soft_size=size
    for a,v in k.items(): setattr(d,a,v)
    o=bpy.data.objects.new('l',d);o.location=loc;CUR.objects.link(o)
    if to is not None: o.rotation_euler=(Vector(loc)-Vector(to)).to_track_quat('Z','Y').to_euler()
    return o
# ---------------------------------------------------------------- the lamp room, seen from outside through its big window
iron=tmat('iron','iron',met=.35);brass=tmat('brass','brass',met=.85);wood=tmat('wood','wood');plank=tmat('plank','plank');wall=tmat('wallp','plaster');brick=tmat('brickw','stone');rope=tmat('rope','rope',scale=3);red=mat('lifer','#c93b32',.6);white=mat('lifew','#e9e6df',.6)
box(0,.1,1.15,10.4,.7,1.3,iron);box(0,.02,1.86,10.6,1.1,.14,plank);box(0,.1,10.15,10.6,.6,.7,iron)                # sill and top beam
for s in (-1,1):
    box(s*3.55,.1,6,.34,.45,8.4,iron)
    for z in (2.4,4.,5.6,7.2,8.8): cyl(s*3.55,.34,z,.06,.06,brass,rot=(math.pi/2,0,0),v=12)
box(0,-6,-.1,14,13,.2,wood)
for i in range(-7,8): box(i*.95,-6,.02,.9,12.8,.05,plank,bev=.02)
for x in (-6.2,6.2): box(x,-6,.95,.4,13,1.9,wall)
box(0,-12.4,.95,13,.4,1.9,wall);box(0,-12.2,1.95,13,.5,.14,plank);box(0,-6,10.4,14,13,.3,iron)
for x in (-6.1,-3.05,0,3.05,6.1): box(x,-12.3,6,.26,.3,8.4,iron)
for z in (4.9,7.8): box(0,-12.3,z,12.4,.2,.16,iron)
for x in (-6.1,6.1):
    for y in (-3.,-6.,-9.): box(x,y,6,.26,.3,8.4,iron)
    for z in (4.9,7.8): box(x,-6,z,.2,12.4,.16,iron)
for i in range(-3,4): box(i*1.9,-6,10.05,.22,12.6,.4,wood)                                                       # roof beams
LX,LY,LZ=2.5,-9.2,6.3                                                                                             # the great lamp
cyl(LX,LY,1.6,1.15,3.2,iron);cyl(LX,LY,3.3,1.5,.25,brass);cyl(LX,LY,9.15,1.45,.25,brass);cyl(LX,LY,9.7,.8,1.,iron,r2=.35)
glass=mat('lens','#ffc873',.25,e=.5,ec='#ffa63c');core=mat('core','#fff0c8',.3,e=1.7,ec='#ffdf9c')
LAMPMAT=[(glass,.5),(core,1.7)]
for i in range(11):
    u=(i-5)/5;r=1.55*math.sqrt(1-.62*u*u);torus(LX,LY,LZ+u*2.4,r,.17,glass)
cyl(LX,LY,LZ,.62,3.6,core);RIBS=[]
piv=bpy.data.objects.new('ribs',None);piv.location=(LX,LY,LZ);ROOM.objects.link(piv)
for i in range(6):
    a=i*math.pi/3;o=cyl(1.62*math.cos(a),1.62*math.sin(a),0,.055,5.5,brass,v=10);o.parent=piv
# lived-in things: hook with a coil of rope, life ring, shelf with books, mug and an old clock-less tin, a chair, a chart on a board
torus(-5.85,-5.2,5.9,.8,.2,white,rot=(0,math.pi/2,0))
for a in (.4,1.97,3.54,5.11): o=box(-5.85,-5.2+.8*math.cos(a),5.9+.8*math.sin(a),.46,.34,.46,red,rx=a)
for k in range(4): torus(5.8,-4.6,5.5-.08*k,.55+.05*k,.07,rope,rot=(0,math.pi/2,0))
box(-4.,-11.9,4.2,2.6,.8,.14,plank)
for i,(c,h) in enumerate((('#8a3b35',.95),('#2e5d73',.8),('#c49a46',.9),('#3f6b4a',.7),('#6d4a7a',.85))): box(-4.95+i*.3,-11.9,4.28+h/2,.24,.6,h,mat('bk%d'%i,c,.7),bev=.02)
cyl(-3.1,-11.85,4.5,.2,.42,white);torus(-2.86,-11.85,4.5,.13,.035,white,rot=(math.pi/2,0,0))
box(3.9,-11.4,1.0,1.5,1.4,2.0,wood);box(3.9,-11.4,2.06,1.7,1.6,.12,plank);cyl(3.6,-11.3,2.45,.26,.66,mat('tin','#4f7f86',.4,met=.5));torus(4.3,-11.3,2.17,.3,.05,rope)
crate=box(1.25,-1.45,.45,1.9,1.5,.9,wood);[box(1.25,-.69,z,1.94,.06,.12,plank,bev=.01) for z in (.18,.45,.72)]
# sky behind the far windows
def sky(name,lo,hi,cl,e,y=-40,w=150,h=90,z0=8,scale=2.2):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();N=lambda t:nt.nodes.new('ShaderNode'+t);L=nt.links.new
    tc=N('TexCoord');sp=N('SeparateXYZ');L(tc.outputs['Generated'],sp.inputs[0]);a=N('Mix');a.data_type='RGBA';L(sp.outputs['Z'],a.inputs[0]);a.inputs[6].default_value,a.inputs[7].default_value=rgb(lo),rgb(hi)
    mp=N('Mapping');L(tc.outputs['Generated'],mp.inputs[0]);mp.inputs['Scale'].default_value=(scale*2.2,1,scale*2.6);nz=N('TexNoise');nz.inputs['Detail'].default_value=7;nz.inputs['Distortion'].default_value=.5;L(mp.outputs[0],nz.inputs['Vector']);mr=N('MapRange');L(nz.outputs[0],mr.inputs[0]);mr.inputs['From Min'].default_value,mr.inputs['From Max'].default_value=.45,.72
    b=N('Mix');b.data_type='RGBA';L(mr.outputs[0],b.inputs[0]);L(a.outputs[2],b.inputs[6]);b.inputs[7].default_value=rgb(cl);em=N('Emission');em.inputs[1].default_value=e;L(b.outputs[2],em.inputs[0]);o=N('OutputMaterial');L(em.outputs[0],o.inputs[0])
    me=bpy.data.meshes.new(name);me.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[],[(0,1,2,3)]);ob=bpy.data.objects.new(name,me);ob.location=(0,y,z0);me.materials.append(m);CUR.objects.link(ob);ob.visible_shadow=False;return mp,em,a,b
RSKY=sky('rsky','#31629e','#0f2a5c','#4d7fb8',.75);o=bpy.data.objects['rsky']
for s in (-1,1): q=o.copy();q.rotation_euler=(0,0,s*math.pi/2);q.location=(s*45,-20,8);CUR.objects.link(q)
MOON=light('AREA',(-5.5,9,10.5),900,'#6f9dff',5,to=(0,-1.5,4));FILL=light('AREA',(5,8,3.5),200,'#4f7fe0',6,to=(0,-1.5,4))
WARM=light('POINT',(1.8,-6.,6.6),900,'#ffb257',.9);RIM=light('SPOT',(1.6,-6.2,8.6),1500,'#ffbe6e',.5,to=(0,-1.4,4.3),spot_size=1.1,spot_blend=.6);RED_=light('AREA',(2.5,10,8),0,'#ff4a2c',3,to=(0,-1.5,4))
# the window glass: one picture holds the rain drops and the breath, repainted for every frame
GP=768;GX,GZ=(-3.4,3.4),(1.9,8.7);gimg=bpy.data.images.new('glass',GP,GP,alpha=True,float_buffer=False);gimg.colorspace_settings.name='Non-Color'
gm=bpy.data.materials.new('glassm');gm.use_nodes=True;nt=gm.node_tree;nt.nodes.clear();N=lambda t:nt.nodes.new('ShaderNode'+t);tx=N('TexImage');tx.image=gimg;em=N('Emission');tr=N('BsdfTransparent');mx=N('MixShader');ou=N('OutputMaterial');nt.links.new(tx.outputs[0],em.inputs[0]);nt.links.new(tx.outputs[1],mx.inputs[0]);nt.links.new(tr.outputs[0],mx.inputs[1]);nt.links.new(em.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],ou.inputs[0]);gm.surface_render_method='BLENDED'
me=bpy.data.meshes.new('pane');me.from_pydata([(GX[0],0,GZ[0]),(GX[1],0,GZ[0]),(GX[1],0,GZ[1]),(GX[0],0,GZ[1])],[],[(0,1,2,3)]);uv=me.uv_layers.new();[setattr(uv.data[i],'uv',q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))];me.materials.append(gm);pane=bpy.data.objects.new('pane',me);pane.visible_shadow=False;ROOM.objects.link(pane)
import cv2
gx,gz=np.meshgrid(np.linspace(*GX,GP),np.linspace(*GZ,GP));rs=np.random.RandomState(4)
nz=sum(cv2.resize(rs.rand(k,k).astype(np.float32),(GP,GP),interpolation=cv2.INTER_CUBIC)*w for k,w in ((6,.5),(14,.3),(40,.2)))
drops=np.zeros((GP,GP),np.float32)
for _ in range(260):
    x,y,r=rs.randint(0,GP),rs.randint(0,GP),rs.choice([1,1,1,2,2,3]);f=.3 if abs(gx[0,x])<1.7 and 3.2<gz[y,0]<5.8 else .75;cv2.ellipse(drops,(x,y),(max(1,r-1) if r>1 else 1,int(r*1.3)),0,0,360,float(f*rs.uniform(.4,1)),-1,cv2.LINE_AA)
RUN=[(rs.uniform(*GX),rs.uniform(.25,.8),rs.rand()*9) for _ in range(16)]
def px(x,z): return (x-GX[0])/(GX[1]-GX[0])*GP,(z-GZ[0])/(GZ[1]-GZ[0])*GP
def blob(x,z,rx,rz,s=.55):
    d=np.hypot((gx-x)/rx,(gz-z)/rz)+(nz-.5)*.55;return np.clip((1.05-d)/s,0,1)**1.3
MIST=np.load(TEXD+'mist.npy').astype(np.float32)/255;MI=(np.arange(GP)*512/GP).astype(int)
def paint(s,n):
    a=np.zeros((GP,GP),np.float32);day=s.get('day');T_=n/24
    f=s.get('fog',0);h=s.get('heart',0);HX,HZ=ST.HEART
    if f>0: a=np.maximum(a,blob(HX,HZ,.95*(.35+.65*f),.86*(.35+.65*f))*(.25+.75*min(1,f*1.1))*.82)
    if s.get('fog2'): a=np.maximum(a,blob(.72,3.55,.62,.42)*s['fog2'])
    if h>0 and f>0:
        pts=np.array([px(*ST.heart_pt(h*i/90)) for i in range(91)]);c=np.zeros_like(a);cv2.polylines(c,[np.round(pts*16).astype(np.int32)],False,1.,13,cv2.LINE_AA,4);dr=s.get('drip',.06)
        for i,l in ((22,.5),(45,1.),(63,.7)):
            if h*90>=i: p=px(*ST.heart_pt(i/90));cv2.line(c,(int(p[0]),int(p[1])),(int(p[0]),int(p[1]-dr*l*130)),.85,5,cv2.LINE_AA)
        a*=1-.93*cv2.GaussianBlur(c,(0,0),1.1)
    w=drops.copy()*(.5 if day else 1)
    if not day:
        for x,v,p in RUN:
            z=GZ[1]-((T_*v+p)%9)/9*7.5;q=px(x+.05*math.sin(z*4),z);inside=abs(x)<1.6
            cv2.line(w,(int(q[0]),int(q[1])),(int(q[0]),int(q[1]+34)),.22 if inside else .4,2,cv2.LINE_AA);cv2.circle(w,(int(q[0]),int(q[1])),3,.4 if inside else .8,-1,cv2.LINE_AA)
    yy=(MI+int(T_*3))%512;xx=(MI+int(T_*9))%512;ms=MIST[yy][:,xx,0]*.6+MIST[(MI*2+int(T_*5))%512][:,(MI*2-int(T_*14))%512,1]*.4;a=1-(1-a)*(1-np.clip(ms-.42,0,1)*(.20 if day else .26)*np.clip((6.4-gz)/3.5,.25,1))
    al=np.maximum(a,w*.42);fc=np.array((.33,.38,.46) if day else (.27,.42,.72),np.float32);wc=np.array((.95,.97,1.) if day else (.55,.72,1.),np.float32);k=(a/(al+1e-4)).clip(0,1)[...,None]
    o=np.dstack([fc*k+wc*(1-k),al]).astype(np.float32);gimg.pixels.foreach_set(o.ravel());gimg.update()
# ---------------------------------------------------------------- people
from PIL import Image
SEEN=set();AV=E+'assets/avatars_classic/';SK={}
def person(n,av,kind,scale,recol=None,skin=None,ghost=False):
    global CUR
    r=RI.import_avatar(AV+av,n);r['kind'],r['scale']=kind,scale;r['root'].scale=(scale,)*3;r['root'].rotation_mode='XYZ';r['ghost']=ghost;r['mix']=[]
    for o in r['collection'].objects:
        if o.type!='MESH': continue
        for ms in o.material_slots:
            nt=ms.material.node_tree;ms.material.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.5
            for q in nt.nodes:
                if q.type=='TEX_IMAGE' and o.name.endswith('Head'): r['face']=q
                elif q.type=='TEX_IMAGE' and recol and 'body' in q.image.filepath: q.image=recol_img(q.image.filepath,n,recol)
            if not ghost and ms.material.name not in SEEN:
                SEEN.add(ms.material.name);hd=o.name.endswith('Head');b=nt.nodes['Principled BSDF'];wetc='dad_rain' in av and not hd
                surf(ms.material,'cloth' if wetc else 'skin',.5 if wetc else .25,True,1.5 if wetc else 1)
                if hd or 'Arm' in o.name: b.inputs['Subsurface Weight'].default_value=.35 if hd else .12;b.inputs['Subsurface Radius'].default_value=(1.,.42,.22);b.inputs['Subsurface Scale'].default_value=.28
                if wetc: b.inputs['Coat Weight'].default_value=.35;b.inputs['Coat Roughness'].default_value=.18
            if skin and o.name.endswith('Head'): next(q for q in nt.nodes if q.type=='MIX').inputs[6].default_value=rgb(skin)
    done=set()
    for o in r['collection'].objects:
        if ghost and o.type=='MESH':
            o.visible_shadow=False
            for ms in o.material_slots:
                m=ms.material
                if m.name in done: continue
                done.add(m.name);nt=m.node_tree;L=nt.links.new;b=nt.nodes['Principled BSDF'];src=b.inputs['Base Color'].links;N=lambda t:nt.nodes.new('ShaderNode'+t);em=N('Emission');mxc=N('Mix');mxc.data_type='RGBA';mxc.inputs[0].default_value=.38;mxc.inputs[7].default_value=rgb('#ffd98c')
                if src: L(src[0].from_socket,mxc.inputs[6])
                else: mxc.inputs[6].default_value=b.inputs['Base Color'].default_value
                L(mxc.outputs[2],em.inputs[0]);em.inputs[1].default_value=.95;lw=N('LayerWeight');lw.inputs[0].default_value=.35;mr=N('MapRange');L(lw.outputs['Facing'],mr.inputs[0]);mr.inputs['To Min'].default_value,mr.inputs['To Max'].default_value=.62,.95;mu=N('Math');mu.operation='MULTIPLY';L(mr.outputs[0],mu.inputs[0]);mu.inputs[1].default_value=0;tr=N('BsdfTransparent');mx=N('MixShader');L(mu.outputs[0],mx.inputs[0]);L(tr.outputs[0],mx.inputs[1]);L(em.outputs[0],mx.inputs[2]);L(mx.outputs[0],nt.nodes['Material Output'].inputs[0]);m.surface_render_method='BLENDED';m.use_backface_culling=True;m.show_transparent_back=False;r['mix'].append(mu)
    SK[n]=r;return r
def recol_img(p,n,rules):
    a=np.array(Image.open(p).convert('RGB')).astype(int);o=a.copy()
    for frm,to,tol in rules:
        f=np.array([int(frm[i:i+2],16) for i in (1,3,5)]);t=np.array([int(to[i:i+2],16) for i in (1,3,5)]);m=np.abs(a-f).sum(2)<tol;o[m]=np.clip(t*(a[m].sum(1,keepdims=True)/max(1,f.sum())),0,255)
    q=f'/dev/shm/kl/body_{n}_{os.getpid()}.png';Image.fromarray(o.astype(np.uint8)).save(q);return bpy.data.images.load(q)
sk=json.load(open(AV+'dad_rain/avatar.json'))['parts']['Head']['color'];skh='#%02x%02x%02x'%tuple(int(v*255) for v in sk)
person('milo','noob','milo',.72);person('dad','dad_rain','classic',1.05);person('son','noob','classic',.72,recol=[('#E8392B','#2f9c8a',60),('#2F6FE4','#4a4f63',60)])
person('adult','dad_rain','milo',1.05,recol=[(skh,'#F5CD30',70)],skin='#F5CD30');person('ghost','dad_rain','classic',1.05,ghost=True)
def pose(n,a):
    r=SK[n];q=math.radians;J=r['joints'];r['root'].location=(a['x'],a['y'],a['z']);r['root'].rotation_euler=(0,0,q(a['yaw']))
    J['Torso'].rotation_euler=(q(-a['pitch']),q(a['lean']),0);J['Head'].rotation_euler=(q(-a['nod']),q(a['tilt']),q(a['turn']))
    for p,(sw,ra),s in (('Left Arm',a['la'],1),('Right Arm',a['ra'],-1)): J[p].rotation_mode='XZY';J[p].rotation_euler=(q(sw),q(s*ra),0);J[p].location=r['home'][p]
    if a.get('reach'):
        x,z,k=a['reach'];bpy.context.view_layer.update();p=J['Right Arm'];par=p.parent.matrix_world;tg=par.inverted()@Vector((x,-.55,z));h=r['home']['Right Arm'];tip=Vector((.5,0,-1.45));d=tg-h;qv=tip.rotation_difference(d);p.rotation_mode='QUATERNION';p.rotation_quaternion=qv;p.location=h+d.normalized()*(d.length-tip.length)*.999
    f=a['face'];r['face'].image=bpy.data.images.load(faces.name(TMP,r['kind'],**f),check_existing=True)
for r in SK.values(): r['home']={p:r['joints'][p].location.copy() for p in ('Left Arm','Right Arm')}
# ---------------------------------------------------------------- outside: the lighthouse on its rock
CUR=EXT;NF=('#1b3a66',40,330,.93);wf=lambda n,c,**k:mat('x_'+n,c,fog=NF,**k)
def ocean(x,y,z,size,t,seed,ws,foam,fog,tiles=3,choppy=1.1):
    me=bpy.data.meshes.new('sea');o=bpy.data.objects.new('sea',me);CUR.objects.link(o);o.location=(x,y,z);m=o.modifiers.new('o','OCEAN');m.geometry_mode='GENERATE';m.repeat_x=m.repeat_y=tiles;m.resolution=13;m.viewport_resolution=13;m.spatial_size=int(size);m.size=1.;m.wave_scale=ws;m.choppiness=choppy;m.wave_scale_min=.4;m.wind_velocity=14;m.random_seed=seed;m.use_normals=True;me.materials.append(mat('sea'+str(seed),'#0d3560',.16,noise=.3,tile=.05,fog=fog));return m
OC1=ocean(-150,-190,-3.5,100,0,3,2.6,0,('#1b3a66',50,260,1.),tiles=4)
w_=tmat('xw','stone','#ffffff',scale=.55,fog=NF);rd=tmat('xr','stone','#e0524a',scale=.55,fog=NF);dk=wf('dark','#223040',r=.5);rk=tmat('xk','rock',scale=.3,nrm=1.4,fog=NF);gl=mat('x_glow','#ffcf85',.3,e=9.,ec='#ffc46a');ww=mat('x_win','#ffce85',.4,e=3.,ec='#ffb455')
def cone(z0,z1,r0,r1,m): return cyl(0,-40,(z0+z1)/2,r0,z1-z0,m,r2=r1,v=48)
zs=[6,16,24,32,40];rr=lambda z:5.4-(z-6)/34*1.9
for i,(a,b) in enumerate(zip(zs,zs[1:])): cone(a,b,rr(a),rr(b),w_ if i%2==0 else rd)
cone(40,41,4.9,5.1,dk);cyl(0,-40,44.6,2.55,6.6,gl,v=8)
for i in range(8): a=i*math.pi/4+.39;cyl(3.1*math.cos(a),-40+3.1*math.sin(a),44.6,.16,7,dk,v=8)
for i in range(20): a=i*math.pi/10;cyl(4.85*math.cos(a),-40+4.85*math.sin(a),42.1,.07,2.2,dk,v=6)
torus(0,-40,43.2,4.85,.1,dk);torus(0,-40,42.2,4.85,.07,dk);cone(48,48.6,3.9,3.9,dk);cone(48.6,52.2,3.8,.3,rd);cyl(0,-40,53,.12,2.2,dk,v=8)
for z,a in ((12,.35),(20,-.3),(28,.3),(35.5,-.1)): r=rr(z);box(r*math.sin(a),-40+r*math.cos(a),z,1.3,.5,2.,ww,rz=-a);box(r*math.sin(a),-40+(r+.05)*math.cos(a),z-1.2,1.8,.6,.25,dk,rz=-a)
box(0,-40+5.3,8.2,2.2,.5,4.2,dk);box(0,-40+5.5,8.1,1.7,.4,3.7,wf('door','#7a4a30',r=.6,noise=.3,tile=.8))
box(9.5,-43,8.6,8,7,5.2,w_);o=cyl(9.5,-43,12.6,6.6,3.2,rd,r2=.2,v=4);o.rotation_euler=(0,0,math.pi/4);box(9,-39.4,9,1.6,.4,1.8,ww)
for i in range(34):
    a=R.random()*6.283;d=R.uniform(3,17);bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=R.uniform(3,6.5),location=(d*math.cos(a)*1.25,-41+d*math.sin(a)*.8,R.uniform(-1.5,3.)-d*.12));o=bpy.context.object;o.scale=(R.uniform(.8,1.3),R.uniform(.8,1.2),R.uniform(.55,.95))
    for v in o.data.vertices: v.co*=1.1+.1*math.sin(v.co.z*3.1+i*3)+.16*math.sin(v.co.x*1.7+i)+.12*math.sin(v.co.y*2.3+v.co.z*2+i*2)
    o.data.materials.append(rk);uvs(o);put(o);[setattr(p,'use_smooth',True) for p in o.data.polygons]
sky('xsky','#35649e','#0a1d45','#3f6ba6',.55,y=-330,w=900,h=520,z0=150,scale=1.6)
def beam(rot):
    m=bpy.data.materials.new('beam');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();N=lambda t:nt.nodes.new('ShaderNode'+t);L=nt.links.new;tc=N('TexCoord');sp=N('SeparateXYZ');L(tc.outputs['Generated'],sp.inputs[0]);mr=N('MapRange');L(sp.outputs['Z'],mr.inputs[0]);mr.inputs['To Min'].default_value,mr.inputs['To Max'].default_value=0.,.30
    lw=N('LayerWeight');lw.inputs[0].default_value=.5;iv=N('Math');iv.operation='SUBTRACT';iv.inputs[0].default_value=1;L(lw.outputs['Facing'],iv.inputs[1]);pw=N('Math');pw.operation='POWER';L(iv.outputs[0],pw.inputs[0]);pw.inputs[1].default_value=1.6;mu=N('Math');mu.operation='MULTIPLY';L(mr.outputs[0],mu.inputs[0]);L(pw.outputs[0],mu.inputs[1]);em=N('Emission');em.inputs[0].default_value=rgb('#ffdc9a');em.inputs[1].default_value=1.;tr=N('BsdfTransparent');mx=N('MixShader');L(mu.outputs[0],mx.inputs[0]);L(tr.outputs[0],mx.inputs[1]);L(em.outputs[0],mx.inputs[2]);o=N('OutputMaterial');L(mx.outputs[0],o.inputs[0]);m.surface_render_method='BLENDED'
    p=bpy.data.objects.new('bp',None);p.location=(0,-40,44.8);EXT.objects.link(p)
    for s in (1,-1):
        o=cyl(s*48,0,0,13,92,m,r2=1.3,v=48,rot=(0,s*-math.pi/2,0));o.parent=p;o.visible_shadow=False
    return p
BEAM=beam(0);XL=light('POINT',(0,-36,46),9000,'#ffc56e',2.);light('SUN',(0,0,60),1.5,'#7fa6ff',.05,to=(18,-60,0));light('SPOT',(20,30,30),60000,'#6f9dff',3.,to=(0,-40,20),spot_size=1.2)
# ---------------------------------------------------------------- the sea, seen from up in the lighthouse
CUR=SEA;SF=('#1a3864',25,105,1.);OC2=ocean(-90,-150,0,60,0,8,1.7,0,SF,tiles=4,choppy=1.)
BOAT=bpy.data.objects.new('boat',None);SEA.objects.link(BOAT);hull=tmat('hull','wood','#ffb9a0',fog=SF);hw=tmat('hullw','paint','#d9d3c4',fog=SF)
def hullmesh():
    V=[];F=[];n=9
    for i in range(n):
        u=i/(n-1);y=-3.4+6.8*u;w=1.55*(1-abs(2*u-1)**2.6)+.06;k=.55*abs(2*u-1)**2
        V+=[(-w,y,1.15+k),(-w*.55,y,.05+k*.5),(w*.55,y,.05+k*.5),(w,y,1.15+k),(w*.86,y,1.12+k),(w*.45,y,.25+k*.5),(-w*.45,y,.25+k*.5),(-w*.86,y,1.12+k)]
    for i in range(n-1):
        for j in range(8): F.append((i*8+j,i*8+(j+1)%8,(i+1)*8+(j+1)%8,(i+1)*8+j))
    me=bpy.data.meshes.new('hull');me.from_pydata(V,[],F);o=bpy.data.objects.new('hull',me);me.materials.append(hull);uvs(o);SEA.objects.link(o);return o
bo=[hullmesh(),box(0,.9,.85,2.5,.6,.12,hw),box(0,-1.2,.85,2.4,.6,.12,hw),cyl(.95,2.2,2.4,.07,3.2,hw,v=8),box(.95,2.2,4.25,.7,.7,.12,dk),cyl(.95,2.2,3.85,.27,.62,mat('blamp','#ffcf85',.3,e=16,ec='#ffbe5e'),v=12)]
ym=mat('ycoat','#f2c31d',.5,fog=SF);sm=mat('yskin',skh,.6,fog=SF);bo+=[box(0,.9,1.9,1.5,.9,1.7,ym),box(0,.9,3.25,.95,.95,.95,sm,bev=.2),cyl(0,.9,3.75,1.0,.12,ym,v=24),cyl(0,.9,3.95,.62,.5,ym,r2=.5,v=24),box(-1.05,.5,1.9,.5,1.5,.5,ym),box(1.05,.5,1.9,.5,1.5,.5,ym)]
OARS=[]
for s in (-1,1): o=cyl(s*2.3,-.1,1.3,.07,3.6,hw,v=8,rot=(0,s*1.25,0));OARS.append((o,s));bo.append(o);b_=box(s*3.9,-.1,.75,.9,.5,.08,hw,rz=0);bo.append(b_)
for o in bo: o.parent=BOAT
BL=light('POINT',(.95,2.9,3.9),2600,'#ffb04f',.4);BL.parent=BOAT;light('SUN',(0,0,60),2.6,'#7fa2ff',.1,to=(25,-100,0));light('SPOT',(0,12,44),260000,'#ffca7a',2.,to=(0,-42,0),spot_size=.42,spot_blend=.9)
sky('ssky','#1a3864','#0d2146','#23477a',1.,y=-260,w=700,h=300,z0=60)
def mirror(z,x,y,sx,sy,dist):
    d=bpy.data.lightprobes.new('mirror','PLANE');o=bpy.data.objects.new('mirror',d);o.location=(x,y,z);o.scale=(sx,sy,1);d.influence_distance=dist;CUR.objects.link(o);return o
MIR=mirror(.25,0,-50,60,60,4.)
CUR=EXT;mirror(-3.2,0,-20,200,200,2.5)
# ---------------------------------------------------------------- camera and per-picture settings
cd=bpy.data.cameras.new('c');CAM=bpy.data.objects.new('c',cd);sc.collection.objects.link(CAM);sc.camera=CAM;cd.sensor_fit='VERTICAL';cd.clip_end=3000;cd.dof.use_dof=True
wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;BG=next(n for n in wd.node_tree.nodes if n.type=='BACKGROUND')
def aim(p,t,roll=0): CAM.location=p;CAM.rotation_mode='QUATERNION';CAM.rotation_quaternion=(Vector(t)-Vector(p)).to_track_quat('-Z','Y')@Euler((0,0,math.radians(roll))).to_quaternion()
LAY=lambda n:bpy.context.view_layer.layer_collection.children[n]
def setup(s,n):
    for k in ('room','ext','sea'): LAY(k).exclude=s['set']!=k
    for k in SK: LAY(k).exclude=k not in s['actors']
    T_=n/24
    if s['set']=='room':
        day=s.get('day',0);BG.inputs[0].default_value=rgb('#cfd9e4' if day else '#3a62b0');BG.inputs[1].default_value=.55 if day else .20
        sw=.5+.5*math.sin(2*math.pi*T_/5.2);lamp=(.22 if day else 1.)*(.86+.28*sw)
        for m,e in LAMPMAT: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=e*lamp
        WARM.data.energy=900*lamp;RIM.data.energy=1900*lamp*(.35 if day else 1);MOON.data.energy=1150 if day else 560;MOON.data.color=rgb('#eef4ff' if day else '#a3bdff')[:3];FILL.data.energy=520 if day else 600;FILL.data.color=rgb('#e6eefa' if day else '#ffcb96')[:3];RED_.data.energy=650*s.get('flare',0)
        mp,em,a,b=RSKY
        for k,c in ((a.inputs[6],'#e8edf2' if day else '#31629e'),(a.inputs[7],'#c6d2de' if day else '#0f2a5c'),(b.inputs[7],'#f6f8fa' if day else '#4d7fb8')): k.default_value=rgb(c)
        em.inputs[1].default_value=.95 if day else .62;mp.inputs['Location'].default_value=(T_*.02,0,0);piv.rotation_euler=(0,0,T_*.5)
        c=s['cam'];fov=math.radians(27);d=c['h']/2/math.tan(fov/2);cd.angle=fov;aim((c['x']+c['side'],c['y']+d,c['z']+c['up']),(c['x'],c['y'],c['z']),c['roll']);cd.dof.focus_distance=d;cd.dof.aperture_fstop=.14*(d/9)**2 if d<14 else .3
        paint(s,n)
        for k,a_ in s['actors'].items(): pose(k,a_)
        for mu in SK['ghost']['mix']: mu.inputs[1].default_value=s.get('ghost',0)
        crate.hide_render=False
    elif s['set']=='ext':
        u=s['cam']['u'];BG.inputs[0].default_value=rgb('#2f559a');BG.inputs[1].default_value=.35;cd.angle=math.radians(34);z=1-.09*u;aim((-30*z,78*z,9+2*u),(1,-40,26),1.5-1.2*u);cd.dof.focus_distance=130;cd.dof.aperture_fstop=64;OC1.time=3+T_*1.5;BEAM.rotation_euler=(0,math.radians(-3),math.radians(-38+50*u))
    elif s['set']=='sea':
        u=s['cam']['u'];t=s['t'];BG.inputs[0].default_value=rgb('#28508f');BG.inputs[1].default_value=.35;cd.angle=math.radians(25);y=-30-44*u;BOAT.location=(.6*math.sin(t*.8)-1.5*u,y,.35+.45*math.sin(t*1.7));BOAT.rotation_euler=(math.radians(4*math.sin(t*1.7+.8)),math.radians(5*math.sin(t*1.25)),math.radians(3+4*math.sin(t*.6)));BOAT.scale=(1.35,)*3;OC2.time=5+t*1.5
        aim((2,10,19),(BOAT.location.x*.9,y*.96,3.),-1+.6*u);cd.dof.focus_distance=60;cd.dof.aperture_fstop=64
        for o,sg in OARS: o.rotation_euler=(.35*math.sin(t*3.),sg*(1.25+.1*math.sin(t*3+1)),0)
def points(s,n):
    bpy.context.view_layer.update();o={}
    for k in s['actors']:
        h=SK[k]['parts']['Head'].matrix_world
        hat={'milo':1.15,'son':1.15}.get(k,1.05);f=lambda p:[round(float(q),4) for q in w2c(sc,CAM,h@Vector(p))]
        o[k]=dict(top=f((0,0,hat)),mouth=f((0,.62,-.2)),c=f((0,0,0)))
    return o
def want():
    o=[]
    for p in WHICH.split(','):
        a,_,st=p.partition(':');x,_,y=a.partition('-');o+=range(int(x),int(y or x)+1,int(st or 1))
    return o
if __name__=='__main__':
    import time
    for n in want():
        f=f'{OUT}/{n:04d}.png'
        if os.path.exists(f) and os.path.getsize(f)>1000: continue
        s=ST.state(n)
        if s['set']=='none': Image.new('RGB',RES,(226,232,240)).save(f);json.dump({},open(f'{OUT}/pts/{n:04d}.json','w'));continue
        t0=time.time();setup(s,n);json.dump(points(s,n),open(f'{OUT}/pts/{n:04d}.json','w'));sc.render.filepath=f[:-4]+'_t.png';bpy.ops.render.render(write_still=True);os.replace(f[:-4]+'_t.png',f);print('PIC',n,s['scene'],round(time.time()-t0,1),flush=True)
