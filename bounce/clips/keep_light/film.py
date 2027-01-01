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
for a,v in (('use_shadows',True),('use_raytracing',False),('shadow_ray_count',1),('shadow_step_count',5),('use_fast_gi',True),('fast_gi_distance',5.),('shadow_resolution_scale',1.)):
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
# ---- hard-surface parts: crisp bevels, turned metal, bolts, gears
def finish_(o,bev=.02,smooth=True):
    if bev: b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=3;b.limit_method='ANGLE';b.angle_limit=.6;b.harden_normals=True
    if smooth:
        for p in o.data.polygons: p.use_smooth=True
        w=o.modifiers.new('wn','WEIGHTED_NORMAL');w.keep_sharp=True
    return o
def meshob(n,V,F,m,loc=(0,0,0),bev=.02):
    me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.update();o=bpy.data.objects.new(n,me);o.location=loc;me.materials.append(m);CUR.objects.link(o)
    import bmesh;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();bpy.context.view_layer.update();uvs(o);return finish_(o,bev)
def lathe(prof,x,y,z,m,v=48,closed=False,bev=.0):
    """spin an outline [(radius,height)...] like on a metal lathe"""
    k=len(prof);V=[(r*math.cos(2*math.pi*i/v),r*math.sin(2*math.pi*i/v),h) for i in range(v) for r,h in prof];F=[(i*k+j,((i+1)%v)*k+j,((i+1)%v)*k+(j+1)%k,i*k+(j+1)%k) for i in range(v) for j in range(k if closed else k-1)]
    o=meshob('lathe',V,F,m,(x,y,z),0)
    for p in o.data.polygons: p.use_smooth=True
    o.modifiers.clear();e=o.modifiers.new('es','EDGE_SPLIT');e.split_angle=.5;return o
def prism(pts,h,m,loc,bev=.02):
    k=len(pts);return meshob('prism',[(x,y,z) for z in (-h/2,h/2) for x,y in pts],[tuple(range(k))[::-1],tuple(range(k,2*k))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)],m,loc,bev)
def gear(x,y,z,r,teeth,h,m,face=False):
    P=[]
    for i in range(teeth):
        for f,q in ((-.28,.86),(-.16,1.),(.16,1.),(.28,.86)): a=2*math.pi*(i+f)/teeth;P.append((r*q*math.cos(a),r*q*math.sin(a)))
    o=prism(P,h,m,(x,y,z),.015)
    if face: o.rotation_euler=(math.pi/2,0,0)
    return o
BOLT={}
def bolt(x,y,z,m,r=.085,d='y'):
    """a hex bolt with its washer; every copy shares one shape so hundreds cost nothing"""
    k=(m.name,CUR.name)
    if k not in BOLT:
        a=prism([(math.cos(i*math.pi/3),math.sin(i*math.pi/3)) for i in range(6)],.8,m,(0,0,0),.12);V=[v.co.copy() for v in a.data.vertices];w=24;n=len(V)
        vs=[tuple(v+Vector((0,0,.5))) for v in V]+[(1.5*math.cos(2*math.pi*i/w),1.5*math.sin(2*math.pi*i/w),zz) for zz in (0.,.22) for i in range(w)];fs=[tuple(p.vertices) for p in a.data.polygons]+[tuple(range(n+w,n+2*w))]+[(n+i,n+(i+1)%w,n+w+(i+1)%w,n+w+i) for i in range(w)]
        b=meshob('bolt',vs,fs,m,(0,0,-900),.08);BOLT[k]=b;bpy.data.objects.remove(a)
    o=BOLT[k].copy();o.location=(x,y,z);o.scale=(r,)*3;o.visible_shadow=False;o.rotation_euler={'y':(-math.pi/2,0,0),'z':(0,0,0),'x':(0,math.pi/2,0)}[d];CUR.objects.link(o);return o
def light(kind,loc,e,c,size=1.,to=None,**k):
    d=bpy.data.lights.new('l',kind);d.energy=e;d.color=rgb(c)[:3]
    if kind=='AREA': d.size=size
    elif kind=='SUN': d.angle=size
    else: d.shadow_soft_size=size
    if kind=='AREA' and size>=6: d.use_shadow=False      # the soft fill light needs no shadow of its own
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
LX,LY,LZ=3.25,-9.2,6.3                                                                                             # the great lamp
steel=tmat('steel','iron','#b9c6cf',met=.8);dial=mat('dial','#efe6cf',.35,e=.25)
glass=mat('lens','#ffc873',.25,e=.5,ec='#ffa63c');core=mat('core','#fff0c8',.3,e=1.7,ec='#ffdf9c')
LAMPMAT=[(glass,.5),(core,1.7)]
for i in range(13):
    u=(i-6)/6;r=1.6*math.sqrt(1-.60*u*u);z=LZ+u*2.35;up=.16*u                       # each ring has the sawtooth edge of a real lighthouse lens
    lathe([(r-.24,-.15),(r-.02,-.15),(r+.20,-.02-up*.5),(r+.20,.05-up*.5),(r-.02,.15),(r-.24,.15)],LX,LY,z,glass,64,closed=True)
    if i%3==0: lathe([(r-.26,-.045),(r+.23,-.045),(r+.23,.045),(r-.26,.045)],LX,LY,z+.196,brass,64,closed=True)
lathe([(0,0),(1.5,0),(1.5,.25),(1.32,.32),(1.32,.75),(1.18,.9),(1.18,1.9),(1.34,2.05),(1.34,2.35),(1.72,2.45),(1.72,2.68),(1.55,2.74),(1.55,2.9),(0,2.9)],LX,LY,.1,iron,64)
lathe([(1.0,0),(1.72,0),(1.72,.2),(1.5,.27),(1.5,.42),(1.25,.5),(1.25,.72),(.8,1.02),(.8,1.2),(.52,1.28),(.52,1.5),(0,1.6)],LX,LY,8.85,brass,64)
for i in range(24): a=i*math.pi/12;bolt(LX+1.63*math.cos(a),LY+1.63*math.sin(a),8.84,steel,.06,'z').rotation_euler=(math.pi,0,0);bolt(LX+1.62*math.cos(a),LY+1.62*math.sin(a),2.79,steel,.06,'z')
for i in range(5): a=math.pi/2+(i-2)*.52;box(LX+1.2*math.cos(a),LY+1.2*math.sin(a),1.5,.34,.1,.8,steel,rz=a-math.pi/2,bev=.03);[bolt(LX+1.26*math.cos(a+q),LY+1.26*math.sin(a+q),1.5+w,brass,.045).__setattr__('rotation_euler',(-math.pi/2,0,a-math.pi/2)) for q in (-.1,.1) for w in (-.3,.3)]
GEARS=[(gear(LX-1.75,LY+1.,3.05,.62,18,.16,brass),-3.),(gear(LX-2.55,LY+1.15,3.05,.26,9,.2,steel),6.3)]
cyl(LX-1.75,LY+1.,2.,.1,2.2,steel,v=16);cyl(LX-2.55,LY+1.15,2.,.08,2.1,steel,v=16);box(LX-2.15,LY+1.1,2.55,1.5,.5,.16,iron,bev=.03)
lathe([(0,0),(.5,0),(.5,.16),(.42,.2),(.42,.1),(0,.1)],LX-2.2,LY+1.75,1.75,brass,40).rotation_euler=(-math.pi/2,0,0);cyl(LX-2.2,LY+1.86,1.75,.41,.02,dial,rot=(math.pi/2,0,0));box(LX-2.13,LY+1.89,1.86,.035,.02,.34,red,rx=0,bev=0);cyl(LX-2.2,LY+1.5,1.75,.12,.6,iron,rot=(math.pi/2,0,0))
cyl(LX,LY,LZ,.62,3.6,core);RIBS=[]
piv=bpy.data.objects.new('ribs',None);piv.location=(LX,LY,LZ);ROOM.objects.link(piv)
for i in range(6):
    a=i*math.pi/3
    for o in (box(1.86*math.cos(a),1.86*math.sin(a),0,.16,.09,5.3,brass,rz=a,bev=.03),)+tuple(box(1.78*math.cos(a),1.78*math.sin(a),z,.34,.24,.2,steel,rz=a,bev=.04) for z in (-2.55,2.5)): o.parent=piv
for x in (-6.1,-3.05,0,3.05,6.1):
    box(x,-12.12,6,.10,.12,8.3,steel,bev=.03)
    for z in (4.9,7.8):
        box(x,-12.08,z,.62,.08,.62,iron,bev=.06)
        for dx in (-.2,.2):
            for dz in (-.2,.2): bolt(x+dx,-12.04,z+dz,steel,.05)
for z in (4.9,7.8): box(0,-12.17,z,12.3,.1,.07,steel,bev=.02)
for i in range(-3,4):                                                                                              # steel straps and bolts hold the roof beams
    for y in (-2.6,-7.): box(i*1.9,y,10.02,.30,.5,.46,iron,bev=.04);[bolt(i*1.9+dx,y+dy,9.79,steel,.05,'z').__setattr__('rotation_euler',(math.pi,0,0)) for dx in (-.08,.08) for dy in (-.15,.15)]
# the ledge in front: a bolted steel lip, panel seams and a brass window catch
box(0,.46,1.62,10.3,.10,.30,steel,bev=.04);box(0,.47,.86,10.3,.06,.10,steel,bev=.02)
for i in range(-9,10): bolt(i*.56,.51,1.62,brass,.062)
for x in (-2.8,0,2.8): box(x,.46,1.2,.16,.05,.9,iron,bev=.02)
# lived-in things: hook with a coil of rope, life ring, shelf with books, mug and an old clock-less tin, a chair, a chart on a board
torus(-5.85,-5.2,5.9,.8,.2,white,rot=(0,math.pi/2,0))
for a in (.4,1.97,3.54,5.11): o=box(-5.85,-5.2+.8*math.cos(a),5.9+.8*math.sin(a),.46,.34,.46,red,rx=a)
for k in range(4): torus(5.8,-4.6,5.5-.08*k,.55+.05*k,.07,rope,rot=(0,math.pi/2,0))
box(-4.,-11.9,4.2,2.6,.8,.14,plank)
for i,(c,h) in enumerate((('#8a3b35',.95),('#2e5d73',.8),('#c49a46',.9),('#3f6b4a',.7),('#6d4a7a',.85))): box(-4.95+i*.3,-11.9,4.28+h/2,.24,.6,h,mat('bk%d'%i,c,.7),bev=.02)
cyl(-3.1,-11.85,4.5,.2,.42,white);torus(-2.86,-11.85,4.5,.13,.035,white,rot=(math.pi/2,0,0))
box(3.9,-11.4,1.0,1.5,1.4,2.0,wood);box(3.9,-11.4,2.06,1.7,1.6,.12,plank);cyl(3.6,-11.3,2.45,.26,.66,mat('tin','#4f7f86',.4,met=.5));torus(4.3,-11.3,2.17,.3,.05,rope)
crate=box(1.25,-1.45,.45,1.9,1.5,.9,wood);[box(1.25+sx*.9,-.68,.45,.2,.08,.94,iron,bev=.03) for sx in (-1,1)];[box(1.25,-.69,z,1.94,.06,.12,plank,bev=.01) for z in (.18,.45,.72)]
# sky behind the far windows
def sky(name,lo,hi,cl,e,y=-40,w=150,h=90,z0=8,scale=2.2):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();N=lambda t:nt.nodes.new('ShaderNode'+t);L=nt.links.new
    tc=N('TexCoord');sp=N('SeparateXYZ');L(tc.outputs['Generated'],sp.inputs[0]);a=N('Mix');a.data_type='RGBA';L(sp.outputs['Z'],a.inputs[0]);a.inputs[6].default_value,a.inputs[7].default_value=rgb(lo),rgb(hi)
    mp=N('Mapping');L(tc.outputs['Generated'],mp.inputs[0]);mp.inputs['Scale'].default_value=(scale*2.2,1,scale*2.6);nz=N('TexNoise');nz.inputs['Detail'].default_value=7;nz.inputs['Distortion'].default_value=.5;L(mp.outputs[0],nz.inputs['Vector']);mr=N('MapRange');L(nz.outputs[0],mr.inputs[0]);mr.inputs['From Min'].default_value,mr.inputs['From Max'].default_value=.45,.72
    b=N('Mix');b.data_type='RGBA';L(mr.outputs[0],b.inputs[0]);L(a.outputs[2],b.inputs[6]);b.inputs[7].default_value=rgb(cl);em=N('Emission');em.inputs[1].default_value=e;L(b.outputs[2],em.inputs[0]);o=N('OutputMaterial');L(em.outputs[0],o.inputs[0])
    me=bpy.data.meshes.new(name);me.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[],[(0,1,2,3)]);ob=bpy.data.objects.new(name,me);ob.location=(0,y,z0);me.materials.append(m);CUR.objects.link(ob);ob.visible_shadow=False;return mp,em,a,b
pass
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
    w=np.zeros_like(a)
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
                b.inputs['Coat Weight'].default_value=.85 if wetc else (.12 if hd or 'Arm' in o.name else .35);b.inputs['Coat Roughness'].default_value=.12 if wetc else .28   # clear coat: wet raincoat, toy-plastic shine on the rest
            if skin and o.name.endswith('Head'): next(q for q in nt.nodes if q.type=='MIX').inputs[6].default_value=rgb(skin)
    if not ghost:                                          # hats get a clear coat as well
        for o in r['collection'].objects:
            if o.type=='MESH' and o.name not in [p.name for p in r['parts'].values()]:
                for ms in o.material_slots: b=ms.material.node_tree.nodes['Principled BSDF'];b.inputs['Coat Weight'].default_value=.8;b.inputs['Coat Roughness'].default_value=.14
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
import sea as SEAF
def watermat(name,fog,z0,hgt,glow=.5):
    """deep water: waves from real displacement, small ripples, green light glowing through the thin crests (subsurface scattering), see-through bending (refraction) near rocks, white foam on top"""
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;L=nt.links.new;N=lambda q:nt.nodes.new('ShaderNode'+q);b=nt.nodes['Principled BSDF'];ge=N('NewGeometry');sp=N('SeparateXYZ');L(ge.outputs['Position'],sp.inputs[0])
    b.inputs['Base Color'].default_value=rgb('#0b4450');b.inputs['Roughness'].default_value=.21;b.inputs['Specular IOR Level'].default_value=.6;b.inputs['Subsurface Weight'].default_value=.35;b.inputs['Subsurface Radius'].default_value=(.15,1.,.55);b.inputs['Subsurface Scale'].default_value=1.2
    R_=[];hs=[]
    for sc_ in (.085,.21):
        mp=N('Mapping');L(ge.outputs['Position'],mp.inputs[0]);mp.inputs['Scale'].default_value=(sc_,)*3;im=N('TexImage');im.image=img('ripple_h');L(mp.outputs[0],im.inputs[0]);hs.append(im.outputs[0]);R_.append(mp)
    ad=N('Math');ad.operation='ADD';L(hs[0],ad.inputs[0]);L(hs[1],ad.inputs[1]);bp=N('Bump');bp.inputs['Strength'].default_value=.42;bp.inputs['Distance'].default_value=.5;L(ad.outputs[0],bp.inputs['Height']);L(bp.outputs[0],b.inputs['Normal'])
    cr=N('MapRange');L(sp.outputs['Z'],cr.inputs[0]);cr.inputs['From Min'].default_value,cr.inputs['From Max'].default_value=z0,z0+hgt;pw=N('Math');pw.operation='POWER';L(cr.outputs[0],pw.inputs[0]);pw.inputs[1].default_value=1.7;gm_=N('Math');gm_.operation='MULTIPLY';L(pw.outputs[0],gm_.inputs[0]);gm_.inputs[1].default_value=glow
    b.inputs['Emission Color'].default_value=rgb('#1fae86');L(gm_.outputs[0],b.inputs['Emission Strength'])
    fm=N('Mapping');L(ge.outputs['Position'],fm.inputs[0]);ti=N('TexImage');ti.image=bpy.data.images.new('foam_'+name,768,768,float_buffer=False);ti.image.colorspace_settings.name='Non-Color';ti.extension='CLIP';L(fm.outputs[0],ti.inputs[0]);sc2=N('SeparateColor');L(ti.outputs[0],sc2.inputs[0])
    rf=N('BsdfRefraction');rf.inputs['Color'].default_value=rgb('#dff2ee');rf.inputs['IOR'].default_value=1.16;rf.inputs['Roughness'].default_value=.02;L(bp.outputs[0],rf.inputs['Normal']);m1=N('MixShader');L(sc2.outputs['Green'],m1.inputs[0]);L(b.outputs[0],m1.inputs[1]);L(rf.outputs[0],m1.inputs[2])
    fo=N('BsdfPrincipled');fo.inputs['Base Color'].default_value=rgb('#eef6f8');fo.inputs['Roughness'].default_value=.85;fo.inputs['Emission Color'].default_value=rgb('#9fc4de');fo.inputs['Emission Strength'].default_value=.16;m2=N('MixShader');L(sc2.outputs['Red'],m2.inputs[0]);L(m1.outputs[0],m2.inputs[1]);L(fo.outputs[0],m2.inputs[2])
    cd_=N('CameraData');mr=N('MapRange');L(cd_.outputs['View Distance'],mr.inputs[0]);mr.inputs['From Min'].default_value,mr.inputs['From Max'].default_value=fog[1],fog[1]+fog[2];mr.inputs['To Max'].default_value=fog[3];em=N('Emission');em.inputs[0].default_value=rgb(fog[0]);m3=N('MixShader');L(mr.outputs[0],m3.inputs[0]);L(m2.outputs[0],m3.inputs[1]);L(em.outputs[0],m3.inputs[2]);L(m3.outputs[0],nt.nodes['Material Output'].inputs[0])
    m.use_raytrace_refraction=True;m.surface_render_method='DITHERED';return dict(m=m,foam=ti.image,at=fm,rip=R_)
def foam_to(w,f,clear,cx,cy,size):
    n=f.shape[0];a=np.ones((n,n,4),np.float32);a[...,0]=f;a[...,1]=clear;a[...,2]=0;im=w['foam'];im.pixels.foreach_set(cv2.resize(a,(768,768)).ravel());im.update();w['at'].inputs['Scale'].default_value=(1/size,1/size,0);w['at'].inputs['Location'].default_value=(.5-cx/size,.5-cy/size,0)
def ripple(w,t):
    for k,(mp,v) in enumerate(zip(w['rip'],((.05,.03),(-.07,.06)))): mp.inputs['Location'].default_value=(v[0]*t,v[1]*t,0)
def ocean(x,y,z,size,t,seed,ws,m_,tiles=3,choppy=1.1,wind=14):
    me=bpy.data.meshes.new('sea');o=bpy.data.objects.new('sea',me);CUR.objects.link(o);o.location=(x,y,z);m=o.modifiers.new('o','OCEAN');m.geometry_mode='GENERATE';m.repeat_x=m.repeat_y=tiles;m.resolution=m.viewport_resolution=12;m.spatial_size=int(size);m.size=1.;m.wave_scale=ws;m.choppiness=choppy;m.wave_scale_min=.3;m.wind_velocity=wind;m.random_seed=seed;m.use_normals=True;me.materials.append(m_);o.visible_shadow=False;return m
W1=watermat('sea1',('#1d3c68',60,260,.95),-3.,5.5,.55);W2=watermat('sea2',('#1d3c68',45,150,1.),.3,4.2,.45)
OC1=ocean(-170,-210,-3.5,110,0,3,4.4,W1['m'],tiles=3,choppy=1.35,wind=19)
w_=tmat('xw','stone','#ffffff',scale=.55,fog=NF);rd=tmat('xr','stone','#e0524a',scale=.55,fog=NF);dk=wf('dark','#223040',r=.5);rk=tmat('xk','rock',scale=.3,nrm=1.4,fog=NF);gl=mat('x_glow','#ffcf85',.3,e=9.,ec='#ffc46a');ww=mat('x_win','#ffce85',.4,e=3.,ec='#ffb455')
def cone(z0,z1,r0,r1,m): return cyl(0,-40,(z0+z1)/2,r0,z1-z0,m,r2=r1,v=48)
zs=[6,16,24,32,40];rr=lambda z:5.4-(z-6)/34*1.9
for i,(a,b) in enumerate(zip(zs,zs[1:])): cone(a,b,rr(a),rr(b),w_ if i%2==0 else rd)
cone(40,41,4.9,5.1,dk);cyl(0,-40,44.6,2.55,6.6,gl,v=8)
for i in range(8): a=i*math.pi/4+.39;cyl(3.1*math.cos(a),-40+3.1*math.sin(a),44.6,.16,7,dk,v=8)
for i in range(20): a=i*math.pi/10;cyl(4.85*math.cos(a),-40+4.85*math.sin(a),42.1,.07,2.2,dk,v=6)
torus(0,-40,43.2,4.85,.1,dk);torus(0,-40,42.2,4.85,.07,dk);cone(48,48.6,3.9,3.9,dk);cone(48.6,52.2,3.8,.3,rd);cyl(0,-40,53,.12,2.2,dk,v=8)
sb=tmat('xs','iron','#9fb0bd',met=.5,fog=NF);xb=tmat('xb','brass','#d8b070',met=.6,fog=NF)
for z in zs[1:-1]:
    r=rr(z);lathe([(r-.1,-.3),(r+.16,-.3),(r+.22,-.2),(r+.22,.2),(r+.16,.3),(r-.1,.3)],0,-40,z,dk,64)
    for i in range(28): a=i*math.pi/14;o=bolt((r+.2)*math.cos(a),-40+(r+.2)*math.sin(a),z,sb,.11);o.rotation_euler=(-math.pi/2,0,a-math.pi/2)
for i in range(16):
    a=i*math.pi/8;o=meshob('br',[(3.4,w,z_) if q==0 else (q,w,z_) for w in (-.13,.13) for q,z_ in ((0,37.6),(0,38.2),(4.75,40.05),(4.75,39.75))],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],dk,(0,-40,0),.04);o.rotation_euler=(0,0,a)
lathe([(4.7,0),(5.25,0),(5.35,.12),(5.35,.32),(5.1,.45),(4.7,.45)],0,-40,40.75,sb,64);lathe([(2.6,0),(3.35,0),(3.35,.35),(3.0,.5),(2.6,.5)],0,-40,41.2,sb,48)
for z in (43.3,45.9): lathe([(2.95,-.08),(3.2,-.08),(3.2,.08),(2.95,.08)],0,-40,z,dk,8,closed=True)
lathe([(3.5,0),(4.15,0),(4.2,.14),(3.95,.34),(3.5,.34)],0,-40,47.8,sb,64);lathe([(0,1.9),(.32,1.8),(.62,1.4),(.7,1.),(.62,.6),(.4,.3),(.55,.15),(.55,0),(0,0)],0,-40,51.9,xb,32)
for z,a in ((12,.35),(20,-.3),(28,.3),(35.5,-.1)):
    r=rr(z);P=lambda q:(q*math.sin(a),-40+q*math.cos(a));x,y=P(r);box(x,y,z,1.3,.5,2.,ww,rz=-a);x,y=P(r+.12)
    c,sn=math.cos(a),math.sin(a)
    for dx,dz,sx,sz in ((-.78,0,.22,2.4),(.78,0,.22,2.4),(0,1.12,1.8,.24),(0,-1.18,2.1,.28),(0,0,.1,2.),(0,.15,1.3,.1)): box(x+dx*c,y-dx*sn,z+dz,sx,.42 if sz!=.1 and sx!=.1 else .3,sz,dk,rz=-a,bev=.05)
box(0,-40+5.3,8.2,2.2,.5,4.2,dk);dm=tmat('xd','wood','#c07a50',fog=NF);box(0,-40+5.5,8.1,1.7,.4,3.7,dm)
for dx in (-.4,.4):
    for dz in (-.95,.75): box(dx,-34.27,8.1+dz,.55,.1,1.35,dm,bev=.05)
for dz in (-1.3,1.3): box(-.35,-34.2,8.1+dz,1.,.08,.16,sb,bev=.03)
torus(.6,-34.15,8.1,.13,.035,xb,rot=(math.pi/2,0,0))
box(9.5,-43,8.6,8,7,5.2,w_);o=cyl(9.5,-43,12.6,6.6,3.2,rd,r2=.2,v=4);o.rotation_euler=(0,0,math.pi/4);box(9,-39.4,9,1.6,.4,1.8,ww)
for i in range(34):
    a=R.random()*6.283;d=R.uniform(3,17);bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=R.uniform(3,6.5),location=(d*math.cos(a)*1.25,-41+d*math.sin(a)*.8,R.uniform(-1.5,3.)-d*.12));o=bpy.context.object;o.scale=(R.uniform(.8,1.3),R.uniform(.8,1.2),R.uniform(.55,.95))
    for v in o.data.vertices: v.co*=1.1+.1*math.sin(v.co.z*3.1+i*3)+.16*math.sin(v.co.x*1.7+i)+.12*math.sin(v.co.y*2.3+v.co.z*2+i*2)
    o.data.materials.append(rk);uvs(o);put(o);[setattr(p,'use_smooth',True) for p in o.data.polygons]
pass
def beam(rot):
    m=bpy.data.materials.new('beam');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();N=lambda t:nt.nodes.new('ShaderNode'+t);L=nt.links.new;tc=N('TexCoord');sp=N('SeparateXYZ');L(tc.outputs['Generated'],sp.inputs[0]);mr=N('MapRange');L(sp.outputs['Z'],mr.inputs[0]);mr.inputs['To Min'].default_value,mr.inputs['To Max'].default_value=0.,.30
    lw=N('LayerWeight');lw.inputs[0].default_value=.5;iv=N('Math');iv.operation='SUBTRACT';iv.inputs[0].default_value=1;L(lw.outputs['Facing'],iv.inputs[1]);pw=N('Math');pw.operation='POWER';L(iv.outputs[0],pw.inputs[0]);pw.inputs[1].default_value=1.6;mu=N('Math');mu.operation='MULTIPLY';L(mr.outputs[0],mu.inputs[0]);L(pw.outputs[0],mu.inputs[1]);em=N('Emission');em.inputs[0].default_value=rgb('#ffdc9a');em.inputs[1].default_value=1.;tr=N('BsdfTransparent');mx=N('MixShader');L(mu.outputs[0],mx.inputs[0]);L(tr.outputs[0],mx.inputs[1]);L(em.outputs[0],mx.inputs[2]);o=N('OutputMaterial');L(mx.outputs[0],o.inputs[0]);m.surface_render_method='BLENDED'
    p=bpy.data.objects.new('bp',None);p.location=(0,-40,44.8);EXT.objects.link(p)
    for s in (1,-1):
        o=cyl(s*48,0,0,13,92,m,r2=1.3,v=48,rot=(0,s*-math.pi/2,0));o.parent=p;o.visible_shadow=False
    return p
BEAM=beam(0);XL=light('POINT',(0,-36,46),9000,'#ffc56e',2.);light('SUN',(0,0,60),1.5,'#7fa6ff',.05,to=(18,-60,0));light('SPOT',(20,30,30),60000,'#6f9dff',3.,to=(0,-40,20),spot_size=1.2)
# ---------------------------------------------------------------- the sea, seen from up in the lighthouse
CUR=SEA;SF=('#1a3864',25,105,1.);OC2=ocean(-105,-170,0,70,0,8,3.3,W2['m'],tiles=3,choppy=1.3,wind=17)
BOAT=bpy.data.objects.new('boat',None);SEA.objects.link(BOAT);hull=tmat('hull','wood','#ffb9a0',fog=SF);hw=tmat('hullw','paint','#d9d3c4',fog=SF)
def hullmesh():
    V=[];F=[];n=9
    for i in range(n):
        u=i/(n-1);y=-3.4+6.8*u;w=1.55*(1-(.45 if u>.5 else 1)*abs(2*u-1)**2.6)+.06-.14;k=.55*abs(2*u-1)**2
        V+=[(-w,y,1.15+k),(-w*.55,y,.05+k*.5),(w*.55,y,.05+k*.5),(w,y,1.15+k),(w*.86,y,1.12+k),(w*.45,y,.25+k*.5),(-w*.45,y,.25+k*.5),(-w*.86,y,1.12+k)]
    for i in range(n-1):
        for j in range(8): F.append((i*8+j,i*8+(j+1)%8,(i+1)*8+(j+1)%8,(i+1)*8+j))
    me=bpy.data.meshes.new('hull');me.from_pydata(V,[],F);o=bpy.data.objects.new('hull',me);me.materials.append(hull);uvs(o);SEA.objects.link(o);return o
bo=[hullmesh(),box(0,.9,.85,2.5,.6,.12,hw),box(0,-1.2,.85,2.4,.6,.12,hw),cyl(.95,2.2,2.4,.07,3.2,hw,v=8),box(.95,2.2,4.25,.72,.72,.07,dk),cyl(.95,2.2,3.85,.27,.62,mat('blamp','#ffcf85',.3,e=16,ec='#ffbe5e'),v=12)]
ym=mat('ycoat','#f2c31d',.5,fog=SF);sm=mat('yskin',skh,.6,fog=SF);bo+=[box(0,.9,1.9,1.5,.9,1.7,ym),box(0,.9,3.25,.95,.95,.95,sm,bev=.2),cyl(0,.9,3.75,1.0,.12,ym,v=24),cyl(0,.9,3.95,.62,.5,ym,r2=.5,v=24),box(-1.05,.5,1.9,.5,1.5,.5,ym),box(1.05,.5,1.9,.5,1.5,.5,ym)]
OARS=[]
for s in (-1,1): o=cyl(s*2.3,-.1,1.3,.07,3.9,hw,v=12,rot=(0,s*2.0,0));OARS.append((o,s));bo.append(o);b_=box(0,0,2.3,.12,.62,1.15,hw,bev=.05);b_.parent=o
def strake(s_,k):
    V=[];n=17;t=k/5
    for i in range(n):
        u=i/(n-1);y=-3.4+6.8*u;w=1.58*(1-(.45 if u>.5 else 1)*abs(2*u-1)**2.6)+.08;h=.55*abs(2*u-1)**2;f=.5+.5*t**.7;zz=.10+1.05*t+h*(.5+.5*t)
        for dx,dz in ((.07,0),(.0,.26),(-.05,.26),(.0,0)): V.append((s_*(w*f+dx),y,zz+dz-.05))
    return meshob('strake',V,[(i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j) for i in range(n-1) for j in range(4)]+[(0,1,2,3),((n-1)*4+3,(n-1)*4+2,(n-1)*4+1,(n-1)*4)],hull if k<4 else hw,bev=.02)
bo+=[(lambda q:(setattr(q,'rotation_euler',(math.pi/2,0,0)),q)[1])(prism([(-.93,1.72),(.93,1.72),(.90,1.35),(.55,.25),(.0,.12),(-.55,.25),(-.90,1.35)],(.14),hull,(0,3.42,0),.03)),box(0,3.5,1.72,1.95,.2,.13,hw,bev=.03)];bo+=[strake(s_,k) for s_ in (-1,1) for k in range(5)];bst=tmat('bst','iron','#a8b6c2',met=.6,fog=SF)
for s_ in (-1,1): bo+=[box(s_*1.45,-.1,1.38,.2,.34,.16,bst,bev=.03),torus(s_*1.5,-.1,1.56,.14,.035,bst,rot=(0,math.pi/2,0))]
bo+=[box(.95+dx,2.2+dy,3.86,.06,.06,.74,bst,bev=.01) for dx in (-.28,.28) for dy in (-.28,.28)]+[box(.95,2.2,3.46,.68,.68,.09,bst,bev=.03),lathe([(.42,0),(.42,.07),(.16,.28),(.16,.38),(0,.42)],.95,2.2,4.28,bst,24),torus(.95,2.2,4.78,.11,.025,bst,rot=(math.pi/2,0,0))]
for o in bo: o.parent=BOAT
BL=light('POINT',(.95,2.9,3.9),2600,'#ffb04f',.4);BL.parent=BOAT
# planar reflection: an upside-down twin of the boat under the water line; the sea is see-through only there, broken up by ripples
TWIN=bpy.data.objects.new('twin',None);SEA.objects.link(TWIN)
for o in [q for q in bo if q not in [a for a,_ in OARS]]+[BL]:
    q=o.copy();SEA.objects.link(q);q.parent=TWIN;q.visible_shadow=False
    if o.type=='LIGHT': q.data=o.data.copy();q.data.energy=5200;q.data.use_shadow=False
_o=bpy.data.meshes.new('deep');_o.from_pydata([(-400,-150,-14),(400,-150,-14),(400,60,-14),(-400,60,-14)],[],[(0,1,2,3)]);_d=bpy.data.objects.new('deep',_o);_o.materials.append(mat('deepm','#000000',1.,e=.9,ec='#0e3b47'));SEA.objects.link(_d)
if 1: pass
light('SUN',(0,0,60),2.6,'#7fa2ff',.1,to=(25,-100,0));light('SPOT',(0,12,44),260000,'#ffca7a',2.,to=(0,-42,0),spot_size=.42,spot_blend=.9)
pass
for k_,(w_c,r_c) in dict(brass=(.8,.1),plank=(.55,.16),steel=(.35,.2),lifer=(.7,.15),lifew=(.7,.15),tin=(.8,.1),xw=(.35,.25),xr=(.5,.2),xb=(.8,.1),hull=(.8,.12),hullw=(.7,.12),ycoat=(.8,.12)).items():
    b=bpy.data.materials[k_].node_tree.nodes['Principled BSDF'];b.inputs['Coat Weight'].default_value=w_c;b.inputs['Coat Roughness'].default_value=r_c
from mathutils.bvhtree import BVHTree
def rockmap(n,size,cx,cy,level):
    bm=__import__('bmesh').new()
    for o in EXT.objects:
        if o.type=='MESH' and o.data.materials and o.data.materials[0]==rk: k=len(bm.verts);bm.from_mesh(o.data);bm.verts.ensure_lookup_table();mw=o.matrix_world;[setattr(v,'co',mw@v.co) for v in bm.verts[k:]]
    T=BVHTree.FromBMesh(bm);a=np.zeros((n,n),bool)
    for j in range(n):
        for i in range(n):
            h=T.ray_cast(Vector((cx+((i+.5)/n-.5)*size,cy+((j+.5)/n-.5)*size,60)),Vector((0,0,-1)));a[j,i]=h[0] is not None and h[0].z>level
    return a
FOAM={};SPRAY=[]
def foam_ext(t):
    if 'x' not in FOAM:
        bpy.context.view_layer.update();a=cv2.resize(rockmap(200,120,0,-40,-3.4).astype(np.float32),(512,512))>.5;FOAM['x']=SEAF.Foam(a,120,(-3.4,.9),width=3.4,streak=.45)
        f=FOAM['x'];e=(f.d>0)&(f.d<.4);ys,xs=np.nonzero(e);r=np.random.RandomState(1)
        for ang in np.linspace(-.15,math.pi+.15,13):                                    # where the spray flies up: the side that faces us
            q=np.argmax(np.cos(np.arctan2(ys-256,xs-256)-ang)*100+np.hypot(ys-256,xs-256)*.01);SPRAY.append(((xs[q]/512-.5)*120,-40+(ys[q]/512-.5)*120,-2.6))
    f=FOAM['x'];foam_to(W1,f.frame(t),np.clip(np.exp(-f.d/4.5)*.75,0,.6),0,-40,120);ripple(W1,t)
def foam_sea(t,x,y):
    n=512;S=64.
    if 'b' not in FOAM:
        yy,xx=np.mgrid[0:n,0:n];X=(xx/n-.5)*S;Y=(yy/n-.5)*S;FOAM['b']=SEAF.Foam((X/1.7)**2+(Y/4.)**2<1,S,(0.,6.),wake=.56,streak=.34,width=.7);FOAM['bX']=(X,Y)
    X,Y=FOAM['bX'];k=max(0,math.sin(t*3.));ex=sum(np.exp(-((X-s_*5.4)**2+(Y-.3-3*(1-k))**2)/(.8+1.6*(1-k))**2)*(.35+.6*k) for s_ in (-1,1));cl=np.exp(-(np.maximum(np.abs(X)-4,0)**2+np.maximum(np.abs(Y-7)-9,0)**2)/9)*.62;foam_to(W2,FOAM['b'].frame(t,ex),cl,x,y,S);ripple(W2,t)
def ride(x,y):
    """height and slope of the real waves under the boat"""
    dg=bpy.context.evaluated_depsgraph_get();dg.update();o=next(o for o in SEA.objects if o.name.startswith('sea'));me=o.evaluated_get(dg).data;v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3)+np.array(o.location,np.float32);q=v[(np.abs(v[:,0]-x)<2.6)&(np.abs(v[:,1]-y)<5.)];c=np.linalg.lstsq(np.c_[q[:,0]-x,q[:,1]-y,np.ones(len(q))],q[:,2],rcond=None)[0];return float(c[2]),float(c[0]),float(c[1])
# ---------------------------------------------------------------- camera and per-picture settings
cd=bpy.data.cameras.new('c');CAM=bpy.data.objects.new('c',cd);sc.collection.objects.link(CAM);sc.camera=CAM;cd.sensor_fit='VERTICAL';cd.clip_end=3000;cd.dof.use_dof=True
wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;wnt=wd.node_tree;wnt.nodes.clear();WN=lambda q:wnt.nodes.new('ShaderNode'+q);wl=wnt.links.new;tcw=WN('TexCoord');SKYR=WN('Mapping');wl(tcw.outputs['Generated'],SKYR.inputs[0]);ENV=WN('TexEnvironment');SKYS={k:bpy.data.images.load(TEXD+f'sky_{k}.hdr') for k in ('night','day')};ENV.image=SKYS['night'];wl(SKYR.outputs[0],ENV.inputs[0]);lp=WN('LightPath');BG=WN('Background');BGV=WN('Background');wl(ENV.outputs[0],BGV.inputs[0]);wmx=WN('MixShader');wl(lp.outputs['Is Camera Ray'],wmx.inputs[0]);wl(BG.outputs[0],wmx.inputs[1]);wl(BGV.outputs[0],wmx.inputs[2]);wo=WN('OutputWorld');wl(wmx.outputs[0],wo.inputs[0])
def skyturn(deg,see_,which='night',tip=0): SKYR.inputs['Rotation'].default_value=(math.radians(tip),0,math.radians(deg));ENV.image=SKYS[which];BGV.inputs[1].default_value=see_
def aim(p,t,roll=0): CAM.location=p;CAM.rotation_mode='QUATERNION';CAM.rotation_quaternion=(Vector(t)-Vector(p)).to_track_quat('-Z','Y')@Euler((0,0,math.radians(roll))).to_quaternion()
LAY=lambda n:bpy.context.view_layer.layer_collection.children[n]
def setup(s,n):
    for k in ('room','ext','sea'): LAY(k).exclude=s['set']!=k
    for k in SK: LAY(k).exclude=k not in s['actors']
    T_=n/24
    ee.use_raytracing=s['set'] in ('sea','ext')
    if s['set']=='room':
        day=s.get('day',0);BG.inputs[0].default_value=rgb('#cfd9e4' if day else '#3a62b0');BG.inputs[1].default_value=.55 if day else .20
        sw=.5+.5*math.sin(2*math.pi*T_/5.2);lamp=(.22 if day else 1.)*(.86+.28*sw)
        for m,e in LAMPMAT: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=e*lamp
        WARM.data.energy=900*lamp;RIM.data.energy=1900*lamp*(.35 if day else 1);MOON.data.energy=1150 if day else 560;MOON.data.color=rgb('#eef4ff' if day else '#a3bdff')[:3];FILL.data.energy=520 if day else 600;FILL.data.color=rgb('#e6eefa' if day else '#ffcb96')[:3];RED_.data.energy=650*s.get('flare',0)
        skyturn(200+T_*.25,1.1,'day' if day else 'night',tip=-20);piv.rotation_euler=(0,0,T_*.5)
        for g_,v_ in GEARS: g_.rotation_euler[2]=T_*.5*v_
        c=s['cam'];fov=math.radians(27);d=c['h']/2/math.tan(fov/2);cd.angle=fov;aim((c['x']+c['side'],c['y']+d,c['z']+c['up']),(c['x'],c['y'],c['z']),c['roll']);cd.dof.focus_distance=d;cd.dof.aperture_fstop=.14*(d/9)**2 if d<14 else .3
        paint(s,n)
        for k,a_ in s['actors'].items(): pose(k,a_)
        for mu in SK['ghost']['mix']: mu.inputs[1].default_value=s.get('ghost',0)
        crate.hide_render=False
    elif s['set']=='ext':
        u=s['cam']['u'];BG.inputs[0].default_value=rgb('#2f559a');BG.inputs[1].default_value=.40;skyturn(205+T_*.5,1.15);cd.angle=math.radians(35);z=1-.09*u;aim((-30*z,78*z,13+1.5*u),(1,-40,22.5),1.5-1.2*u);cd.dof.focus_distance=130;cd.dof.aperture_fstop=64;OC1.time=3+T_*1.9;BEAM.rotation_euler=(0,math.radians(-3),math.radians(-38+50*u));foam_ext(T_)
    elif s['set']=='sea':
        u=s['cam']['u'];t=s['t'];BG.inputs[0].default_value=rgb('#2c5596');BG.inputs[1].default_value=.40;skyturn(215+t*.6,1.05);cd.angle=math.radians(25);y=-34-26*u;x=-1.5*u+.6*math.sin(t*.8);OC2.time=5+t*1.9;h,sx,sy=ride(x,y)
        BOAT.location=(x,y,h-.15);BOAT.rotation_euler=(.75*math.atan(sy),-.75*math.atan(sx),math.radians(3+4*math.sin(t*.6)));BOAT.scale=(1.35,)*3;foam_sea(t,x,y)
        p_=BOAT.location;TWIN.location=(p_.x,p_.y,p_.z-.2);e_=BOAT.rotation_euler;TWIN.rotation_euler=(-e_.x,-e_.y,e_.z);TWIN.scale=(1.35,1.35,-1.35)
        aim((2,10,19),(x*.9,y*.97,2.5),-1+.6*u);cd.dof.focus_distance=60;cd.dof.aperture_fstop=64
        for o,sg in OARS: o.rotation_euler=(.35*math.sin(t*3.),sg*(2.0+.13*math.sin(t*3+1)),0)
def points(s,n):
    bpy.context.view_layer.update();o={}
    for k in s['actors']:
        h=SK[k]['parts']['Head'].matrix_world
        hat={'milo':1.15,'son':1.15}.get(k,1.05);f=lambda p:[round(float(q),4) for q in w2c(sc,CAM,h@Vector(p))]
        o[k]=dict(top=f((0,0,hat)),mouth=f((0,.62,-.2)),c=f((0,0,0)))
    f=lambda p:[round(float(q),4) for q in w2c(sc,CAM,Vector(p))]
    if s['set']=='room': o['_glass']=[f((x,0,z)) for x,z in ((GX[0],GZ[0]),(GX[1],GZ[0]),(GX[1],GZ[1]),(GX[0],GZ[1]))]
    if s['set']=='ext': o['_spray']=[f(p)+[round(abs(f((p[0],p[1],p[2]+1))[1]-f(p)[1]),5)] for p in SPRAY]
    if s['set']=='sea': o['_spray']=[f(BOAT.matrix_world@Vector(p))+[round(abs(f((0,BOAT.location.y,1))[1]-f((0,BOAT.location.y,0))[1]),5)] for p in ((-1.5,1.5,.1),(1.5,1.5,.1),(-4.3,0,0),(4.3,0,0))]
    o['_n']=n;return o
def want():
    o=[]
    for p in WHICH.split(','):
        a,_,st=p.partition(':');x,_,y=a.partition('-');o+=range(int(x),int(y or x)+1,int(st or 1))
    return o
def draw(n,f):
    import time;t0=time.time();s=ST.state(n);setup(s,n);json.dump(points(s,n),open(f'{OUT}/pts/{n:04d}.json','w'));tp=f'/dev/shm/kl/t_{os.getpid()}.png';sc.render.filepath=tp;bpy.ops.render.render(write_still=True)
    g=f+'.part.'+f[-3:];cv2.imwrite(g,cv2.imread(tp),[cv2.IMWRITE_JPEG_QUALITY,97,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]);os.remove(tp);os.replace(g,f);print('PIC',n,s['scene'],round(time.time()-t0,1),flush=True)
if __name__=='__main__':
    import signal
    EXTN=sys.argv[5] if len(sys.argv)>5 else 'png';W=want();W0={ST.state(n)['set'] for n in W}
    if 'ext' in W0:                                        # work these out once, before the copies are made
        foam_ext(0)
    # Every picture is drawn by a fresh copy of this program: Blender's shadows get 3x slower from the second picture on, and the result is identical.
    for n in W:
        f=f'{OUT}/{n:04d}.{EXTN}';s=ST.state(n)
        if os.path.exists(f) and os.path.getsize(f)>1000: continue
        if s['set']=='none': continue
        for k in range(3):
            p=os.fork()
            if p==0:
                signal.alarm(240)
                try: draw(n,f)
                except BaseException as e: print('Error',n,repr(e),flush=True);os._exit(1)
                os._exit(0)
            if os.waitpid(p,0)[1]==0: break
            print('again',n,flush=True)
