import os
import sys,math,random;E='/home/user/cocajolaoffical/town-story-engine/';sys.path[:0]=[E+'blender',E+'bounce/clips/keep_light']
import bpy,rbx_import as RI
from mathutils import Vector
OUT,W,H,SPP,V=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.render.threads_mode='FIXED';sc.render.threads=int(os.environ.get('TH','2'));sc.cycles.samples=SPP;sc.cycles.use_denoising=True;sc.render.resolution_x,sc.render.resolution_y=W,H;sc.view_settings.view_transform='Standard'
rgb=lambda h:RI.lin([int(h[i:i+2],16)/255 for i in (1,3,5)])+(1,)
M={}
def mat(c,r=.5,e=0,kind=None):
    k=(c,r,e,kind)
    if k in M: return M[k]
    m=bpy.data.materials.new('m');m.use_nodes=True;nt=m.node_tree;N,L=nt.nodes,nt.links;b=N['Principled BSDF'];b.inputs['Base Color'].default_value=rgb(c);b.inputs['Roughness'].default_value=r
    if e: b.inputs['Emission Color'].default_value=rgb(c);b.inputs['Emission Strength'].default_value=e
    if kind:
        g=N.new('ShaderNodeNewGeometry');mp=N.new('ShaderNodeMapping');L.new(g.outputs['Position'],mp.inputs[0])
        sc_,sz,det,lo,hi,bump={'wood':((.55,5,5),2.2,6,.55,1.25,.25),'woodv':((5,5,.5),1.8,6,.62,1.22,.25),'cloth':((1,1,1),26,3,.82,1.14,.5),'plaster':((1,1,1),3.2,7,.86,1.10,.22),'paint':((1,1,.25),5,5,.86,1.10,.12),'stone':((1,1,1),7,8,.80,1.14,.15)}[kind]
        mp.inputs['Scale'].default_value=sc_;n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sz;n.inputs['Detail'].default_value=det;n.inputs['Distortion'].default_value=1.2 if 'wood' in kind else 0;L.new(mp.outputs[0],n.inputs['Vector'])
        rm=N.new('ShaderNodeMapRange');rm.inputs[1].default_value=.3;rm.inputs[2].default_value=.7;rm.inputs[3].default_value=lo;rm.inputs[4].default_value=hi;L.new(n.outputs['Fac'],rm.inputs[0])
        v=N.new('ShaderNodeVectorMath');v.operation='SCALE';v.inputs[0].default_value=rgb(c)[:3];L.new(rm.outputs[0],v.inputs['Scale']);L.new(v.outputs[0],b.inputs['Base Color'])
        q=N.new('ShaderNodeMapRange');q.inputs[3].default_value=max(r-.12,.05);q.inputs[4].default_value=min(r+.15,1);L.new(n.outputs['Fac'],q.inputs[0]);L.new(q.outputs[0],b.inputs['Roughness'])
        u=N.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.05;L.new(n.outputs['Fac'],u.inputs['Height']);L.new(u.outputs[0],b.inputs['Normal'])
    M[k]=m;return m
def fin(o,m,bev=.03):
    o.data.materials.append(m)
    if bev: q=o.modifiers.new('b','BEVEL');q.width=bev;q.segments=3
    return o
def box(x,y,z,sx,sy,sz,m,bev=.03,rz=0): bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z),rotation=(0,0,rz));o=bpy.context.object;o.scale=(sx,sy,sz);bpy.ops.object.transform_apply(location=False,rotation=False);return fin(o,m,bev)
def cyl(x,y,z,r,h,m,bev=.02,rot=(0,0,0)): bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,vertices=40,location=(x,y,z),rotation=rot);o=bpy.context.object;fin(o,m,bev);[setattr(p,'use_smooth',len(p.vertices)==4) for p in o.data.polygons];return o
def txt(t,x,y,z,s,m):
    c=bpy.data.curves.new('t','FONT');c.body=t;c.size=s;c.align_x='CENTER';c.align_y='CENTER';c.font=bpy.data.fonts.load(E+'assets/fonts/Fredoka-var.ttf',check_existing=True);o=bpy.data.objects.new('t',c);sc.collection.objects.link(o);o.location=(x,y,z);o.rotation_euler=(math.pi/2,0,math.pi);c.materials.append(m)
def man(av,x,y,s,yaw,la=(0,2),ra=(0,2),head=(0,0,0),face=None):
    r=RI.import_avatar(E+'assets/avatars_classic/'+av,av);r['root'].scale=(s,)*3;r['root'].location=(x,y,0);r['root'].rotation_mode='XYZ';r['root'].rotation_euler=(0,0,math.radians(yaw));q=math.radians;J=r['joints']
    for p,(a,b),k in (('Left Arm',la,1),('Right Arm',ra,-1)): J[p].rotation_mode='XZY';J[p].rotation_euler=(q(a),q(k*b),0)
    J['Head'].rotation_mode='XYZ';J['Head'].rotation_euler=tuple(q(v) for v in head)
    for o in r['collection'].objects:                                     # a soft toy-like shine
        for ms in getattr(o,'material_slots',[]):
            b=ms.material.node_tree.nodes.get('Principled BSDF')
            if b and 'acc' not in ms.material.name: b.inputs['Roughness'].default_value=.3;b.inputs['Coat Weight'].default_value=.45;b.inputs['Coat Roughness'].default_value=.14
    return r
if V=='door':
    WY=-3.4
    wall=mat('#2f6580',.75,0,'plaster');wood=mat('#a05a34',.38,0,'wood');cream=mat('#efe3cf',.5)
    import faces
    def milo_face(r,who='milo',**k):
        p='/dev/shm/kl/fc_'+V+who+'.png';os.path.exists(p) and os.remove(p);faces.look(p,who,**k)
        for o in r['collection'].objects:
            if o.name.endswith('Head'):
                for ms in o.material_slots:
                    for q in ms.material.node_tree.nodes:
                        if q.type=='TEX_IMAGE': q.image=bpy.data.images.load(p)
    
    box(0,0,-.15,30,24,.2,mat('#2c1c14',.8),0)
    for i in range(-14,15):
        off=(i%3)*2.1
        for j in range(-5,5): box(j*6.3+off,i*.72,-.05,6.26,.69,.1,mat(('#8d5836','#7c4a2c','#96603c','#845133')[(i*3+j*5)%4],.38,0,'wood'),.012)
    box(-6.9,WY-.1,7,9.4,.2,14,wall,0);box(7.5,WY-.1,7,10.6,.2,14,wall,0);box(0,WY-.1,10.9,4.4,.2,6.2,wall,0)
    for a,b in ((-2.2,-11.6),(2.2,12.8)): box((a+b)/2,WY+.06,1.2,abs(b-a),.14,2.4,mat('#e8dcc6',.5),0);box((a+b)/2,WY+.1,2.5,abs(b-a),.24,.15,cream)
    for s_ in (-1,1): box(s_*2.15,WY+.1,3.85,.36,.34,7.7,cream)
    box(0,WY+.1,7.9,4.7,.34,.38,cream)
    o=box(-3.0,WY+1.75,3.85,.16,3.6,7.6,mat('#b9452f',.45,0,'woodv'),.04);o.rotation_euler=(0,0,math.radians(14))
    box(0,WY-9,6,30,.1,16,mat('#16264d',.9,.55),0);box(0,WY-4,-.06,20,8,.1,mat('#33415c',.25),0)
    R=random.Random(5)
    for x,h in ((-3.1,7.5),(-.9,6.2),(1.5,8.2),(3.7,6.8)):
        box(x,WY-7.6,h/2,2.1,.6,h,mat('#2a4170',.9,.35),0)
        for zz in range(2,int(h/.9)):
            for q in (-.5,.5):
                if R.random()<.5: box(x+q,WY-7.25,zz*.9,.42,.05,.55,mat('#ffc76a',.9,1.5),0)
    for n in range(230):
        x,y,z=R.uniform(-4,4),WY-1-R.random()*5,R.uniform(0,8.5);box(x,y,z,.014,.014,.5,mat('#a9c6ef',.3,.8),0)
    for h,w_ in ((5.9,1.0),(2.1,1.6)):
        for y_ in (-.82,.82):
            o=box(-2.9+.0,WY+1.75,h,.1,1.25,w_*2,mat('#9c3624',.45,0,'woodv'),.05);d=math.radians(14);o.location=(-3.0+.07*math.cos(d)-y_*math.sin(d),WY+1.75+.07*math.sin(d)+y_*math.cos(d),h);o.rotation_euler=(0,0,d)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.15,location=(-3.28,WY+3.3,3.9));fin(bpy.context.object,mat('#e0b050',.2),0);bpy.ops.object.shade_smooth()
    box(.2,-.9,.04,4.6,2.3,.05,mat('#7d8f5a',1,0,'cloth'),.02);box(.2,-.9,.055,4.1,1.8,.05,mat('#a9b87c',1,0,'cloth'),.02)
    for i in range(-16,17):
        if abs(i*.55)>2.5: box(i*.55,WY+.14,1.3,.035,.02,2.1,mat('#b9ad95',.6),0)
    for x,z,w_,q in ((3.55,5.0,1.1,'#ffd98a'),(5.1,4.7,1.2,'#9fd0e8')):
        box(x,WY+.04,z,w_,.1,1.4,mat('#8a4a2c',.4,0,'wood'),.03);box(x,WY+.1,z,w_-.2,.03,1.2,mat(q,.7),0);cyl(x-.15,WY+.13,z+.1,.17,.02,mat('#F5CD30',.6),0,(math.pi/2,0,0));box(x-.15,WY+.125,z-.3,.4,.02,.45,mat('#3D93E0',.6),0);cyl(x+.24,WY+.13,z-.08,.12,.02,mat('#F5CD30',.6),0,(math.pi/2,0,0));box(x+.24,WY+.125,z-.35,.26,.02,.35,mat('#e5352b',.6),0)
    for x,q in ((3.3,'#e5352b'),(4.1,'#3D93E0'),(4.9,'#f3c14b')): cyl(x,WY+.3,3.25,.06,.4,mat('#c79a55',.3),.01,(math.pi/2,0,0));box(x,WY+.42,2.35,.62,.3,1.6,mat(q,1,0,'cloth'),.14)
    cyl(4.3,WY+.35,6.6,.1,.5,mat('#c79a55',.3));bpy.ops.mesh.primitive_uv_sphere_add(radius=.3,location=(4.3,WY+.5,6.95));fin(bpy.context.object,mat('#ffb55a',.4,3.),0);bpy.ops.object.shade_smooth()
    d=bpy.data.lights.new('c','POINT');d.energy=150;d.color=rgb('#ffb15a')[:3];d.shadow_soft_size=.3;o=bpy.data.objects.new('c',d);o.location=(4.2,WY+1.5,6.9);sc.collection.objects.link(o)
    f=man('officer',.95,-1.5,1.05,34,la=(0,2),ra=(30,0),head=(12,0,6));milo_face(f,'classic',smile=-.7,sad=1);r=man('noob',-1.25,.35,.72,-62,la=(0,3),ra=(0,3),head=(-6,0,38));milo_face(r,smile=-.8,sad=1,gy=-.3,tear=.5);cam=((0,13.6,4.0),(0,0,3.7),50)
    
else:
    WY=-4.2
    wall=mat('#2f6580',.75,0,'plaster');cab=mat('#2c5472',.5,0,'paint');wood=mat('#a05a34',.38,0,'wood');cream=mat('#efe3cf',.5)
    box(0,0,-.15,30,24,.2,mat('#2c1c14',.8),0)
    for i in range(-14,15):
        off=(i%3)*2.1
        for j in range(-5,5): box(j*6.3+off,i*.72,-.05,6.26,.69,.1,mat(('#8d5836','#7c4a2c','#96603c','#845133')[(i*3+j*5)%4],.38,0,'wood'),.012)
    box(-7.2,WY-.1,7,9.6,.2,14,wall,0);box(6.2,WY-.1,7,11.6,.2,14,wall,0);box(-1,WY-.1,2.2,2.8,.2,4.4,wall,0);box(-1,WY-.1,11.5,2.8,.2,5,wall,0)
    # the window looks at a sleeping city
    WX=-1.0
    box(WX,WY-7,7,26,.1,16,mat('#16264d',.9,.55),0);R=random.Random(8)
    for i in range(13):
        h=3.5+R.random()*4.5;x=WX-6.5+i*1.05;box(x,WY-5.5+R.random(),h/2+1,1.0,.6,h+1,mat(R.choice(['#2a4170','#324c80','#243a63']),.9,.35),0)
        for zz in range(int(h/.55)):
            for q in (-.25,.25):
                if R.random()<.5: box(x+q,WY-4.6,2+zz*.55,.2,.05,.28,mat(R.choice(['#ffc76a','#ffdf9e','#ffb04f']),.9,1.6),0)
    for x in (WX-1.5,WX,WX+1.5): box(x,WY+.02,6.7,.13,.2,4.7,cream)
    for z in (4.4,6.7,9.0): box(WX,WY+.02,z,3.2,.2,.13,cream)
    box(WX,WY+.25,4.35,3.7,.6,.14,cream)
    for s in (-1,1):
        for k in range(4): box(WX+s*(1.5+k*.24),WY+.34+.07*(k%2),6.7,.24,.2,4.9,mat('#e0913a' if k%2 else '#c97a28',.45),.03)
    box(WX,WY+.4,9.25,5.2,.16,.16,mat('#8a4a2c',.4,0,'wood'),.02)
    # cupboards, worktop, tiles, jars
    for x0 in (2.4,4.3,6.2,-4.6,-6.5): 
        box(x0+.35,WY+.55,8.0,1.8,1.1,2.9,cab,.04);box(x0+.35,WY+1.12,8.0,1.5,.06,2.6,mat('#39658a',.45,0,'paint'),.03);cyl(x0-.25,WY+1.2,7.0,.05,.34,mat('#d9a441',.25))
    for x0 in (-6.5,-4.6,-2.7,-.8,1.1,3.0,4.9): box(x0+.35,WY+.8,1.5,1.82,1.6,3.0,cab,.04);box(x0+.35,WY+1.63,1.5,1.5,.06,2.6,mat('#39658a',.45,0,'paint'),.03)
    box(0,WY+.85,3.08,18,1.8,.16,cream)
    for i in range(9):
        for j in range(5): box(2.1+i*.62,WY+.03,3.45+j*.62,.58,.05,.58,mat(R.choice(['#d8e6e4','#c9dcdb','#e3ede9']),.25),.02)
    for i,(q,h) in enumerate((('#e8615a',.7),('#f3c14b',.55),('#79c7c0',.8),('#f0eadc',.6))): x=2.7+i*.62;box(x,WY+.9,3.16+h/2,.46,.46,h,mat(q,.3),.04);box(x,WY+.9,3.2+h,.5,.5,.1,mat('#b98550',.5),.02)
    # kid drawings on the cupboard: a heart and mum
    box(2.75,WY+1.17,8.1,.8,.02,1.0,mat('#fff8e6',.8),0,.05);txt('MOM',2.75,WY+1.2,8.4,.26,mat('#e05a6b',.7));cyl(2.62,WY+1.19,8.0,.13,.02,mat('#e05a6b',.7),0,(math.pi/2,0,0));cyl(2.86,WY+1.19,8.0,.13,.02,mat('#e05a6b',.7),0,(math.pi/2,0,0));box(2.74,WY+1.185,7.9,.23,.02,.23,mat('#e05a6b',.7),0).rotation_euler=(0,math.pi/4,0)
    # little warm bulbs on a wire
    for i in range(17):
        x=-6.4+i*.8;z=9.75-.28*abs(math.sin(i*math.pi/4));bpy.ops.mesh.primitive_uv_sphere_add(radius=.12,location=(x,WY+1.45,z));fin(bpy.context.object,mat('#ffbe62',.4,1.5),0);bpy.ops.object.shade_smooth();cyl(x,WY+1.45,z+.15,.055,.13,mat('#2b2b2b',.5))
        if i<16: x2=x+.8;z2=9.75-.28*abs(math.sin((i+1)*math.pi/4));o=box((x+x2)/2,WY+1.45,(z+z2)/2+.2,math.hypot(.8,z2-z),.025,.025,mat('#1d1d1d',.6),0);o.rotation_euler=(0,-math.atan2(z2-z,.8),0)
    # a patterned rug, a towel, mugs on hooks, a lamp, a fridge drawing, a wall clock, birthday balloons
    rug=mat('#2e6f8f',1,0,'cloth');box(0,2.0,.03,10.5,5.6,.04,mat('#f0dcb8',1,0,'cloth'),.02);box(0,2.0,.045,10.0,5.1,.04,rug,.02)
    for i in range(-6,7): box(i*.78,4.2,.07,.3,.3,.012,mat('#f2b544',1,0,'cloth'),0,math.pi/4)
    box(0,4.5,.066,9.6,.07,.012,mat('#f0dcb8',1,0,'cloth'),0);box(0,3.9,.066,9.6,.07,.012,mat('#f0dcb8',1,0,'cloth'),0)
    box(3.35,WY+1.74,2.25,.8,.06,1.15,mat('#f3efe2',1,0,'cloth'),.02);[box(3.35,WY+1.775,z,.8,.01,.07,mat('#d4504f',1),0) for z in (1.85,2.0,2.6)]
    for x,q in ((2.35,'#f3c14b'),(3.0,'#e8615a'),(3.65,'#79c7c0')):
        box(x,WY+.45,6.25,.36,.36,.36,mat(q,.3),.03)
        for dx,dz,w_,h_ in ((.24,.1,.14,.06),(.24,-.1,.14,.06),(.29,0,.06,.26)): box(x+dx,WY+.45,6.25+dz,w_,.08,h_,mat(q,.3),.01)
    cyl(-3.45,WY+.12,9.0,.55,.1,mat('#8a4a2c',.4,0,'wood'),.03,(math.pi/2,0,0));cyl(-3.45,WY+.18,9.0,.46,.06,mat('#fff6e2',.5),0,(math.pi/2,0,0))
    box(-3.45,WY+.23,9.14,.04,.02,.3,mat('#222222',.5),0);o=box(-3.36,WY+.23,8.95,.2,.02,.04,mat('#222222',.5),0)
    box(WX-.9,WY+.35,4.6,.36,.36,.36,mat('#d9743f',.5),.02)
    for k,(dx,dz,w_) in enumerate(((0,.3,.5),(-.14,.58,.36),(.12,.74,.32))): box(WX-.9+dx,WY+.35,4.75+dz,w_,w_,w_*.8,mat(('#2f8a4b','#3fa35b','#57bf6e')[k],.5),.02)
    for x0 in (-6.5,-4.6,-2.7,-.8,1.1,3.0,4.9): cyl(x0+.95,WY+1.7,2.35,.05,.34,mat('#d9a441',.25))
    box(0,WY+.05,10.35,18,.24,.2,cream)
    # table, plates, cupcake with one candle
    TY=1.75;TZ=1.95
    box(0,TY,TZ,7.4,2.3,.2,wood,.06)
    for x in (-3.3,3.3): box(x,TY,.95,.25,1.8,1.8,wood,.04)
    def plate(x,y): box(x,y,TZ+.13,1.15,1.15,.06,cream,.02);box(x,y,TZ+.17,.8,.8,.03,mat('#ffffff',.25),.01);box(x+.78,y,TZ+.12,.06,.8,.03,mat('#cfd6dd',.2),.01);[box(x+.78+k*.05,y-.5,TZ+.12,.025,.28,.03,mat('#cfd6dd',.2),0) for k in (-1,0,1)];box(x-.9,y,TZ+.11,.45,.8,.03,mat('#e8615a',.5),.01)
    plate(-1.7,TY+.1);plate(1.85,TY+.1)
    def cake(x,y,lit):
        z=TZ+.1;box(x,y,z+.05,1.15,1.15,.08,mat('#e9eef2',.25),.02);box(x,y,z+.34,.62,.62,.5,mat('#d8403c',.35),.03)
        for k in (-.2,0,.2): box(x+k,y+.312,z+.34,.07,.02,.48,mat('#ffffff',.4),0)
        for w_,h,zz in ((.8,.24,.7),(.58,.2,.91),(.36,.18,1.09)): box(x,y,z+zz,w_,w_,h,mat('#fff1ec',.3),.04)
        for k,(dx,zz,yy) in enumerate(((-.28,.72,.405),(-.05,.68,.405),(.22,.74,.405),(-.16,.92,.295),(.14,.9,.295),(.02,1.09,.185))): box(x+dx,y+yy,z+zz,.1,.03,.05,mat(('#3fa8e0','#ffc531','#45b75c')[k%3],.35),0)
        box(x,y,z+1.38,.11,.11,.46,mat('#6fd0ea',.35),.01)
        if lit: 
            bpy.ops.mesh.primitive_uv_sphere_add(radius=.1,location=(x,y,z+1.76));o=bpy.context.object;o.scale=(.75,.75,1.7);fin(o,mat('#ffb84a',.5,14.),0);bpy.ops.object.shade_smooth()
            d=bpy.data.lights.new('c','POINT');d.energy=75;d.color=rgb('#ffb15a')[:3];d.shadow_soft_size=.18;o=bpy.data.objects.new('c',d);o.location=(x,y+.1,z+2.0);sc.collection.objects.link(o)
    def chair(x):
        for s in (-1,1): box(x+s*.6,-.9,2.0,.13,.13,4.0,wood)
        for z in (2.6,3.2,3.8): box(x,-.9,z,1.2,.1,.22,wood)
    import faces
    def milo_face(r,who='milo',**k):
        p='/dev/shm/kl/fc_'+V+who+'.png';os.path.exists(p) and os.remove(p);faces.look(p,who,**k)
        for o in r['collection'].objects:
            if o.name.endswith('Head'):
                for ms in o.material_slots:
                    for q in ms.material.node_tree.nodes:
                        if q.type=='TEX_IMAGE': q.image=bpy.data.images.load(p)
    if V=='duo':
        chair(2.0);cake(.3,TY+.25,1);man('dr_mom',-1.2,-.25,1.05,-4,la=(0,2),ra=(30,-3),head=(-6,5,-16));r=man('noob',2.0,.1,.72,12,la=(48,2),ra=(48,2),head=(0,-4,10));r['root'].location.z=1.05;milo_face(r,smile=.85);cam=((.1,13.4,5.1),(.14,0,4.5),45)
    else:
        chair(-1.9);cake(.1,TY+.3,0);r=man('noob',.9,.0,.72,8,la=(40,2),ra=(40,2),head=(3,4,5));chair(.9);r['root'].location.z=1.05;milo_face(r,smile=-.8,sad=1,gy=.5,tear=.35);cam=((-.2,12.2,5.1),(.1,0,4.3),50)
    
def lt(k,l,e,c,size,to=(0,0,3)):
    d=bpy.data.lights.new('l',k);d.energy=e;d.color=rgb(c)[:3]
    if k=='AREA': d.size=size
    if k=='SUN': d.angle=.06
    o=bpy.data.objects.new('l',d);o.location=l;o.rotation_euler=(Vector(to)-Vector(l)).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o)
K=1. if V=='duo' else .62
lt('AREA',(5.5,8,8.5),560*K,'#ffe2bd',2.2);lt('AREA',(-7,6,6),170,'#b9cbff',5);lt('AREA',(-1,-3.6,9.3),330,'#7fb0ff',2.4,(0,.3,3.4));lt('AREA',(3.5,-2.2,9.4),230*K,'#ffb866',3,(0,.6,3))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.20,.30,.62,1);w.node_tree.nodes['Background'].inputs[1].default_value=.16
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);sc.collection.objects.link(co);sc.camera=co;c.sensor_fit='HORIZONTAL';c.sensor_width=24;c.lens=cam[2];co.location=cam[0];co.rotation_euler=(Vector(cam[1])-co.location).to_track_quat('-Z','Y').to_euler();c.dof.use_dof=True;c.dof.focus_distance=(Vector(cam[1])-co.location).length;c.dof.aperture_fstop=1.1
sc.render.filepath=OUT;bpy.ops.render.render(write_still=True)
import cv2,numpy as np
cv2.imwrite(OUT.replace('.png','_raw.png'),cv2.imread(OUT));a=cv2.imread(OUT).astype(np.float32)/255;g=cv2.resize(cv2.GaussianBlur(cv2.resize(np.clip(a-.72,0,1),(W//4,H//4)),(0,0),W/90),(W,H));a=np.clip(a+g*.9,0,1);h=cv2.cvtColor(a,cv2.COLOR_BGR2HSV);h[...,1]=np.clip(h[...,1]*(1+.16*(1-h[...,1])),0,1);a=cv2.cvtColor(h,cv2.COLOR_HSV2BGR);a=np.clip(a,0,1)**.92;yy,xx=np.mgrid[0:H,0:W];xx=xx/W;yy=yy/H;DK=float(os.environ.get('DARK','.5'));vg=np.clip(1.04-(np.abs(xx-DK)/max(DK,1-DK))**3*.72,0,1)*np.clip(1.03-np.abs(yy*2-1)**4*.55,0,1);a=a*vg[...,None].astype(np.float32);a=a+(a-cv2.GaussianBlur(a,(0,0),1.5))*.3;cv2.imwrite(OUT,(np.clip(a,0,1)*255).astype(np.uint8))
