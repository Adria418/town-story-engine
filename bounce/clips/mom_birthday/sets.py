"""SAVE ME A SEAT: every place and prop, all square Roblox blocks. Built from the approved kitchen and doorway."""
import sys,os,math,random
E='/home/user/cocajolaoffical/town-story-engine/';sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),E+'blender',E+'tools'];sys.path.append(E+'bounce/clips/keep_light')
import bpy,rbx_import as RI
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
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

PI=math.pi;WOOD=lambda:mat('#a05a34',.38,0,'wood');CREAM=lambda:mat('#efe3cf',.5);TY,TZ=1.75,1.95
def grp(fn,at=(0,0,0)):
    """whatever fn builds becomes one movable thing with its handle at `at`"""
    a=set(sc.objects);fn();e=bpy.data.objects.new('grp',None);sc.collection.objects.link(e);e.location=at;bpy.context.view_layer.update()
    for o in set(sc.objects)-a-{e}:
        if o.parent is None: o.parent=e;o.matrix_parent_inverse=e.matrix_world.inverted()
    return e
def point(l,en,c,size=.2): d=bpy.data.lights.new('p','POINT');d.energy=en;d.color=rgb(c)[:3];d.shadow_soft_size=size;o=bpy.data.objects.new('p',d);o.location=l;sc.collection.objects.link(o);return o
def area(l,to,en,c,size): d=bpy.data.lights.new('a','AREA');d.energy=en;d.color=rgb(c)[:3];d.size=size;o=bpy.data.objects.new('a',d);o.location=l;o.rotation_euler=(Vector(to)-Vector(l)).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o);return o
def world(c,s): w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=rgb(c);b.inputs[1].default_value=s
def wood_floor():
    box(0,0,-.15,30,24,.2,mat('#2c1c14',.8),0)
    for i in range(-10,10):
        off=(i%3)*2.1
        for j in range(-3,4): box(j*6.3+off,i*.72,-.05,6.26,.69,.1,mat(('#8d5836','#7c4a2c','#96603c','#845133')[(i*3+j*5)%4],.38,0,'wood'),.012)
def tile_floor(y0=-16,y1=5,a='#cfe3e4',b='#a9ccd0',w=5):
    for i in range(-w,w+1):
        for j in range(int(y0/1.3),int(y1/1.3)): box(i*1.3,j*1.3,-.05,1.28,1.28,.1,mat(a if (i+j)%2 else b,.16),.01)
def cityback(y,n=7,seed=5,sky='#16264d',z0=0,w=3.2,dim=1.):
    box(0,y-3,9,60,.1,26,mat(sky,.9,.55),0);R=random.Random(seed)
    for k in range(n):
        x=(k-(n-1)/2)*w;h=6+R.random()*4.5;box(x,y,z0+h/2,w*.94,1.2,h,mat(R.choice(('#2a4170','#33406e','#284a66','#3b3a66')),.8,.12),.04);box(x,y+.1,z0+h+.12,w*1.0,1.4,.25,mat('#1d2c4c',.8,.1),.03)
        for zz in range(int(h/1.35)):
            for q in (-.8,0,.8):
                lit=R.random()<.45;box(x+q*w/3.2,y+.62,z0+1.0+zz*1.35,.5,.06,.74,mat('#ffc76a' if lit else '#1b2a4a',.5,1.5*dim if lit else .1),.01);box(x+q*w/3.2,y+.66,z0+.6+zz*1.35,.62,.14,.08,mat('#46598a',.7,.08),0)
def cake(x,y,z):
    """blocky cupcake; returns (everything, flame, flame light)"""
    def mk():
        box(x,y,z+.34,.62,.62,.5,mat('#d8403c',.35),.03)
        for k in (-.2,0,.2): box(x+k,y+.312,z+.34,.07,.02,.48,mat('#ffffff',.4),0)
        for w_,h,zz in ((.8,.24,.7),(.58,.2,.91),(.36,.18,1.09)): box(x,y,z+zz,w_,w_,h,mat('#fff1ec',.3),.04)
        for k,(dx,zz,yy) in enumerate(((-.28,.72,.405),(-.05,.68,.405),(.22,.74,.405),(-.16,.92,.295),(.14,.9,.295),(.02,1.09,.185))): box(x+dx,y+yy,z+zz,.1,.03,.05,mat(('#3fa8e0','#ffc531','#45b75c')[k%3],.35),0)
    g=grp(mk,(x,y,z));return g
def candle(x,y,z):
    g=grp(lambda:box(x,y,z+.23,.11,.11,.46,mat('#6fd0ea',.35),.01),(x,y,z))
    f=grp(lambda:(box(x,y,z+.60,.13,.13,.2,mat('#ffb84a',.5,13.),.03,.78),box(x,y,z+.75,.075,.075,.14,mat('#ffe9a8',.5,15.),.02,.78)),(x,y,z+.5));l=point((x,y+.12,z+.95),75,'#ffb15a',.18);return g,f,l
def chair(x,seat=1.15):
    wood=WOOD()
    for s in (-1,1): box(x+s*.6,-.9,1.95,.13,.13,3.9,wood);box(x+s*.6,.35,seat/2,.13,.13,seat,wood)
    for z in (2.5,3.05,3.6): box(x,-.9,z,1.2,.1,.24,wood)
    box(x,-.28,seat-.05,1.36,1.35,.14,wood)
def table():
    wood,cream=WOOD(),CREAM()
    box(0,TY,TZ,7.4,2.3,.2,wood,.06)
    for x in (-3.3,3.3): box(x,TY,.95,.25,1.8,1.8,wood,.04)
    def plate(x,y): box(x,y,TZ+.13,1.15,1.15,.06,cream,.02);box(x,y,TZ+.17,.8,.8,.03,mat('#ffffff',.25),.01);box(x+.78,y,TZ+.12,.06,.8,.03,mat('#cfd6dd',.2),.01);[box(x+.78+k*.05,y-.5,TZ+.12,.025,.28,.03,mat('#cfd6dd',.2),0) for k in (-1,0,1)];box(x-.9,y,TZ+.11,.45,.8,.03,mat('#e8615a',.5),.01)
    plate(-1.7,TY+.1);plate(1.85,TY+.1)
    box(.3,TY+.25,TZ+.13,1.15,1.15,.06,mat('#e9eef2',.25),.02)
def kitchen():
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

def door_leaf():
    WY=-3.4;a=math.radians(14)
    def mk():
        box(0,0,3.85,.16,3.6,7.6,mat('#b9452f',.45,0,'woodv'),.04)
        for h,w_ in ((5.9,1.0),(2.1,1.6)):
            for y_ in (-.82,.82): box(.07,y_,h,.1,1.25,w_*2,mat('#9c3624',.45,0,'woodv'),.05)
        box(.2,1.5,3.9,.24,.2,.2,mat('#e0b050',.2),.04)
    e=grp(mk);e.location=(-3.0,WY+1.75,0);e.rotation_euler=(0,0,a)
def doorway():
    WY=-3.4
    wall=mat('#2f6580',.75,0,'plaster');wood=mat('#a05a34',.38,0,'wood');cream=mat('#efe3cf',.5)
    box(0,0,-.15,30,24,.2,mat('#2c1c14',.8),0)
    for i in range(-14,15):
        off=(i%3)*2.1
        for j in range(-5,5): box(j*6.3+off,i*.72,-.05,6.26,.69,.1,mat(('#8d5836','#7c4a2c','#96603c','#845133')[(i*3+j*5)%4],.38,0,'wood'),.012)
    box(-6.9,WY-.1,7,9.4,.2,14,wall,0);box(7.5,WY-.1,7,10.6,.2,14,wall,0);box(0,WY-.1,10.9,4.4,.2,6.2,wall,0)
    for a,b in ((-2.2,-11.6),(2.2,12.8)): box((a+b)/2,WY+.06,1.2,abs(b-a),.14,2.4,mat('#e8dcc6',.5),0);box((a+b)/2,WY+.1,2.5,abs(b-a),.24,.15,cream)
    for s_ in (-1,1): box(s_*2.15,WY+.1,3.85,.36,.34,7.7,cream)
    box(0,WY+.1,7.9,4.7,.34,.38,cream)
    door_leaf()
    box(0,WY-9,6,30,.1,16,mat('#16264d',.9,.55),0);box(0,WY-4,-.06,20,8,.1,mat('#33415c',.25),0)
    R=random.Random(5)
    for x,h in ((-3.1,7.5),(-.9,6.2),(1.5,8.2),(3.7,6.8)):
        box(x,WY-7.6,h/2,2.1,.6,h,mat('#2a4170',.9,.35),0)
        for zz in range(2,int(h/.9)):
            for q in (-.5,.5):
                if R.random()<.5: box(x+q,WY-7.25,zz*.9,.42,.05,.55,mat('#ffc76a',.9,1.5),0)
    box(.2,-.9,.04,4.6,2.3,.05,mat('#7d8f5a',1,0,'cloth'),.02);box(.2,-.9,.055,4.1,1.8,.05,mat('#a9b87c',1,0,'cloth'),.02)
    for i in range(-16,17):
        if abs(i*.55)>2.5: box(i*.55,WY+.14,1.3,.035,.02,2.1,mat('#b9ad95',.6),0)
    for x,z,w_,q in ((3.55,5.0,1.1,'#ffd98a'),(5.1,4.7,1.2,'#9fd0e8')):
        box(x,WY+.04,z,w_,.1,1.4,mat('#8a4a2c',.4,0,'wood'),.03);box(x,WY+.1,z,w_-.2,.03,1.2,mat(q,.7),0);cyl(x-.15,WY+.13,z+.1,.17,.02,mat('#F5CD30',.6),0,(math.pi/2,0,0));box(x-.15,WY+.125,z-.3,.4,.02,.45,mat('#3D93E0',.6),0);cyl(x+.24,WY+.13,z-.08,.12,.02,mat('#F5CD30',.6),0,(math.pi/2,0,0));box(x+.24,WY+.125,z-.35,.26,.02,.35,mat('#e5352b',.6),0)
    for x,q in ((3.3,'#e5352b'),(4.1,'#3D93E0'),(4.9,'#f3c14b')): cyl(x,WY+.3,3.25,.06,.4,mat('#c79a55',.3),.01,(math.pi/2,0,0));box(x,WY+.42,2.35,.62,.3,1.6,mat(q,1,0,'cloth'),.14)
    cyl(4.3,WY+.35,6.6,.1,.5,mat('#c79a55',.3));bpy.ops.mesh.primitive_uv_sphere_add(radius=.3,location=(4.3,WY+.5,6.95));fin(bpy.context.object,mat('#ffb55a',.4,3.),0);bpy.ops.object.shade_smooth()
    d=bpy.data.lights.new('c','POINT');d.energy=150;d.color=rgb('#ffb15a')[:3];d.shadow_soft_size=.3;o=bpy.data.objects.new('c',d);o.location=(4.2,WY+1.5,6.9);sc.collection.objects.link(o)

def gift(s=1.):
    """the little blue bakery box with a yellow ribbon, handle at its middle"""
    def mk():
        box(0,0,-.06,1.0*s,1.0*s,.72*s,mat('#7fc4ea',.35),.03);box(0,0,.33*s,1.08*s,1.08*s,.2*s,mat('#6ab4de',.35),.03);y=mat('#ffd24a',.3)
        box(0,0,.0,.16*s,1.1*s,.9*s,y,.01);box(0,0,.0,1.1*s,.16*s,.9*s,y,.01)
        for k in (-1,1): box(k*.2*s,0,.52*s,.32*s,.16*s,.2*s,y,.03,0).rotation_euler=(0,k*-.35,0)
        box(0,0,.5*s,.14*s,.2*s,.16*s,mat('#f2b52c',.3),.02)
        box(.3*s,.56*s,.0,.24*s,.03,.24*s,mat('#ffffff',.5),.01);box(.3*s,.585*s,.0,.12*s,.02,.12*s,mat('#ffd24a',.4),0)
    return grp(mk)
def drawing(s=1.):
    """Milo's drawing: mom, Milo and a big heart"""
    def mk():
        box(0,0,0,1.0*s,.03,1.25*s,mat('#fff8e6',.8),0);Y=.025
        txt('MOM',0,Y+.012,.45*s,.26*s,mat('#e05a6b',.7))
        for x,h,c in ((-.2,.34,'#3D93E0'),(.2,.22,'#e5352b')): box(x*s,Y,(-.42+h/2)*s,.26*s,.02,h*s,mat(c,.7),0);box(x*s,Y,(-.42+h+.1)*s,.18*s,.02,.18*s,mat('#F5CD30',.7),0);[box((x+q)*s,Y+.012,(-.42+h+.12)*s,.025*s,.01,.035*s,mat('#222222',.7),0) for q in (-.04,.04)]
        for q in (-1,1): box(q*.055*s,Y,.2*s,.13*s,.02,.13*s,mat('#e05a6b',.7),0)
        o=box(0,Y-.002,.15*s,.16*s,.02,.16*s,mat('#e05a6b',.7),0);o.rotation_euler=(0,PI/4,0)
    return grp(mk)
def phone(c='#20242e'): return grp(lambda:(box(0,0,0,.34,.1,.68,mat(c,.25),.03),box(0,.056,.02,.28,.01,.54,mat('#9fd8ff',.3,1.6),0)))
def houses_row(y,n=5,seed=2,lit=.3,em=1.2):
    R=random.Random(seed);C=('#e98a6a','#f2c26b','#7fb7c9','#d97f8e','#9cc08a')
    for k in range(n):
        x=(k-(n-1)/2)*4.3;h=5.2+R.random()*1.6;c=C[(k+seed)%5];box(x,y,h/2,4.1,2,h,mat(c,.7,0,'plaster'),.04)
        for j in range(5): box(x,y+.1,h+.2+j*.36,4.5-j*.85,2.3,.38,mat('#6b4a5a',.7),.03)
        box(x-1.1,y+1.05,1.35,1.0,.14,2.5,mat('#7a4630',.45,0,'woodv'),.03);box(x-1.1,y+1.35,.1,1.5,.9,.2,mat('#b9b4ab',.7),.03)
        for wx,wz in ((.9,1.9),(-1.1,4.1),(.9,4.1)):
            l=R.random()<lit;box(x+wx,y+1.02,wz,1.15,.14,1.25,mat('#fff3df',.5),.02);box(x+wx,y+1.1,wz,.95,.05,1.05,mat('#ffcf80' if l else '#6f93ad',.2,em if l else 0),0);box(x+wx,y+1.14,wz,.07,.05,1.05,mat('#fff3df',.5),0);box(x+wx,y+1.2,wz-.72,1.3,.3,.16,mat('#8a4a2c',.5),.02)
            for q in (-.35,0,.35): box(x+wx+q,y+1.22,wz-.56,.26,.24,.2,mat(('#57a860','#e5606a','#57a860')[int(q*3+1)%3],.6),.03)
def tree(x,y,h=3.,s=1.): box(x,y,h/2,.4*s,.4*s,h,mat('#6e4630',.7,0,'woodv'),.04);[box(x+dx*s,y+dy*s,h+dz*s,w*s,w*s,w*.8*s,mat(c,.6),.06,r) for dx,dy,dz,w,c,r in ((0,0,.3,2.1,'#3f9a55',.1),(.5,.3,1.2,1.5,'#4fb065',.5),(-.5,.1,1.5,1.3,'#3a8c50',.3),(0,0,2.2,1.1,'#62bf74',.2))]
def lamp(x,y,h=6.5,en=300,side=1): m=mat('#2a3446',.35);box(x,y,h/2,.2,.2,h,m,.02);box(x,y,.25,.5,.5,.5,m,.04);box(x+side*.45,y,h,1.1,.16,.16,m,.02);box(x+side*.9,y,h-.25,.55,.45,.4,mat('#ffdf9c',.4,9.),.04);box(x+side*.9,y,h+.0,.7,.6,.14,m,.03);return point((x+side*.9,y,h-.75),en,'#ffc98a',.25)
def puddle(x,y,w,d): box(x,y,.012,w,d,.02,mat('#8fb0cc',.03),.01);box(x+w*.4,y+d*.3,.012,w*.5,d*.6,.02,mat('#8fb0cc',.03),.01)
def bus_stop():
    box(0,-4,-.06,40,7,.1,mat('#566275',.16,0,'stone'),0);box(0,-.1,.02,40,2.2,.24,mat('#c9ccd2',.35,0,'stone'),.04);box(0,4.5,.0,40,7.2,.28,mat('#c9ccd2',.35,0,'stone'),.02)
    for i in range(-9,10): box(i*2.1,1.,.15,.03,1.9,.03,mat('#9aa0aa',.6),0);box(i*2.1,4.4,.15,.04,7,.03,mat('#9aa0aa',.6),0);box(i*2.1,-4.2,0,1.1,.16,.03,mat('#f5efe0',.5),0)
    box(0,2.6,.15,40,.04,.03,mat('#9aa0aa',.6),0);box(0,-9,.05,40,3,.3,mat('#c9ccd2',.4,0,'stone'),.02);houses_row(-12,7,2,.45);box(0,-22,12,90,.1,34,mat('#a9c6dd',.9,.85),0)
    for x in (-6.5,6.2,1.2): tree(x,-8.6,2.6,1.)
    # the shelter
    st=mat('#2f7d78',.35);
    for x in (-2.9,2.9): box(x,-.95,3.3,.2,.2,6.6,st,.03)
    box(0,-.2,6.7,6.8,2.9,.28,mat('#e0913a',.4),.05);box(0,1.2,6.55,6.8,.12,.5,mat('#c97a28',.4),.03);box(0,-1.05,1.15,5.6,.1,1.7,mat('#d9eef2',.3),.03);box(0,-1.0,2.05,5.8,.16,.14,st,.02);box(0,-1.0,5.9,5.8,.16,.14,st,.02)
    box(-2.0,-.98,3.9,1.35,.12,2.0,mat('#ffffff',.5),.02);box(-2.0,-.9,3.9,1.2,.03,1.85,mat('#ffd98a',.6),0);txt('BUS',-2.0,-.86,4.45,.42,mat('#2f4a7a',.6));[box(-2.0,-.87,3.85-j*.24,.9,.02,.07,mat('#7a8aa8',.6),0) for j in range(4)]
    box(1.3,-.45,1.05,2.7,.8,.14,WOOD(),.03);[box(1.3+k,-.45,.55,.14,.6,.9,st,.02) for k in (-1,1)]
    box(3.9,.5,2.6,.14,.14,5.2,mat('#8a95a5',.3),.02);box(3.9,.6,5.0,1.0,.1,1.0,mat('#2f6fd0',.35),.04);txt('BUS',3.9,.67,5.0,.36,mat('#ffffff',.5));puddle(-1.5,-2.6,2.2,1.);puddle(2.4,3.6,1.6,.9);puddle(-2.6,3.0,1.2,.7)
def wall_clock(h,m,s=1.):
    """a square hanging clock, handle at its middle, facing +y"""
    def mk():
        box(0,0,0,1.5*s,.22*s,1.5*s,mat('#2f6a70',.35),.05);box(0,.12*s,0,1.26*s,.04,1.26*s,mat('#fff8ea',.5,.25),.01)
        for k in range(12): a=k*PI/6;box(math.sin(-a)*.52*s,.15*s,math.cos(a)*.52*s,.07*s,.02,.07*s,mat('#33404f',.5),0)
        for a,l,w in ((h+m/60)*PI/6,.30,.09),(m*PI/30,.46,.06): o=box(math.sin(-a)*l/2*s,.17*s,math.cos(a)*l/2*s,w*s,.03,l*s,mat('#2a3340',.5),0);o.rotation_euler=(0,-a,0)
    return grp(mk)
def ward():
    W=-3.8;wall=mat('#4f9d97',.75,0,'plaster');low=mat('#2f6f74',.55);cr=CREAM();tile_floor(-4,8,'#b9d6d6','#94bfc2',8)
    box(0,W-.1,6,30,.2,12,wall,0);box(0,W+.03,1.5,30,.1,3.0,low,0);box(0,W+.08,3.05,30,.2,.16,cr,.02);box(0,W+.06,.18,30,.16,.36,cr,.02)
    # night window
    box(1.9,W+.0,6.3,2.9,.18,3.4,cr,.03);box(1.9,W+.06,6.3,2.5,.1,3.0,mat('#1a2c58',.4,.7),0);[box(1.9+x,W+.12,z,.26,.03,.3,mat('#ffc76a',.5,1.6),0) for x,z in ((-.8,5.2),(-.45,5.2),(-.8,5.7),(.5,5.3),(.9,5.3),(.9,5.8),(.5,6.3))];box(2.5,W+.12,7.2,.4,.03,.4,mat('#fff3c9',.5,2.2),.05);box(1.9,W+.16,6.3,.1,.1,3.0,cr,.01);box(1.9,W+.16,6.3,2.5,.1,.1,cr,.01);box(1.9,W+.25,4.55,3.2,.5,.14,cr,.02)
    # bed, pillow, blanket, rails
    X=-1.3;fr=mat('#dfe7ea',.3);box(X,W+2.6,1.0,2.5,4.7,.3,fr,.05);box(X,W+2.6,1.3,2.3,4.5,.36,mat('#ffffff',.6),.08);box(X,W+.3,2.1,2.5,.2,2.3,mat('#6fb7c4',.35),.06);box(X,W+4.95,1.5,2.5,.18,1.3,mat('#6fb7c4',.35),.06)
    for x in (-1.1,1.1):
        for y in (.5,4.7): box(X+x,W+y,.45,.16,.16,.9,fr,.02)
    box(X,W+.65,2.1,1.7,.45,1.2,mat('#ffffff',.7),.12)
    # monitor, drip, cupboard, kid pictures
    box(-3.6,W+.9,1.3,1.5,1.2,2.6,mat('#f2f5f6',.35),.05);[box(-3.6,W+1.53,z,1.3,.06,.7,mat('#dfe9ec',.35),.02) for z in (.65,1.45,2.2)];box(-3.6,W+.8,3.35,1.35,.5,1.1,mat('#33475a',.3),.06);box(-3.6,W+1.07,3.35,1.15,.03,.9,mat('#10303a',.3,.4),0);[box(-3.6+(k-4)*.13,W+1.1,3.35+(0,0,0,.24,-.2,.05,0,0,0)[k],.13,.02,.05,mat('#7dffb0',.4,3.),0) for k in range(9)]
    box(.35,W+.8,2.9,.09,.09,5.6,mat('#b9c5cc',.2),.01);box(.35,W+.8,5.5,.8,.08,.08,mat('#b9c5cc',.2),.01);box(.1,W+.85,4.95,.42,.16,.75,mat('#bfe8f5',.15),.05)
    for x,z,c in ((-1.9,5.6,'#ffd98a'),(-.75,5.9,'#ffb3b8')): box(x,W+.05,z,.9,.03,1.1,mat('#ffffff',.7),0);box(x,W+.075,z,.5,.02,.5,mat(c,.7),0);box(x,W+.09,z+.05,.2,.02,.2,mat('#57a860',.7),0)
    # the wall lamp over the bed
    box(X,W+.25,4.55,1.5,.3,.22,mat('#ffe2b0',.4,6.),.04)
def bed_blanket(X=-1.3,W=-3.8):
    box(X,W+3.3,1.85,2.45,2.9,.95,mat('#f2b544',.9,0,'cloth'),.16);box(X,W+1.95,2.2,2.47,.55,.3,mat('#fff3df',.9),.08);[box(X,W+y,1.9,2.48,.22,.97,mat('#e98a4a',.9),.14) for y in (2.9,4.1)]
def bear():
    b=mat('#a9703f',.8);l=mat('#e0b583',.8);k=mat('#2a1c14',.3)
    def mk(): box(0,0,0,.5,.36,.5,b,.05);box(0,.19,-.02,.32,.03,.32,l,.02);box(0,.02,.46,.48,.4,.42,b,.05);box(0,.24,.4,.22,.08,.16,l,.02);box(0,.29,.44,.07,.03,.05,k,0);[box(s*.11,.225,.53,.05,.02,.05,k,0) for s in (-1,1)];[box(s*.2,0,.72,.15,.14,.15,b,.03) for s in (-1,1)];[box(s*.33,.08,.06,.18,.2,.34,b,.04) for s in (-1,1)];[box(s*.16,.24,-.22,.2,.3,.18,b,.04) for s in (-1,1)]
    return grp(mk)
def hall(counter=True):
    wall=mat('#5aa7a0',.75,0,'plaster');low=mat('#2f6f74',.55);cr=CREAM();tile_floor(-20,8,'#b9d6d6','#94bfc2',3)
    for s in (-1,1):
        box(s*4.05,-7,4.2,.2,30,8.4,wall,0);box(s*3.93,-7,1.45,.1,30,2.9,low,0);box(s*3.88,-7,2.95,.2,30,.15,cr,.02);box(s*3.9,-7,.18,.14,30,.36,cr,.02)
        for y in (-3.2,-8.5,-13.8): box(s*3.9,y,2.9,.16,2.5,5.8,cr,.03);box(s*3.84,y,2.8,.16,2.1,5.4,mat('#e0913a' if s>0 else '#3f84b8',.45),.04);box(s*3.74,y,4.1,.06,.8,1.1,mat('#ffe2b0',.3,1.1),0);box(s*3.7,y+.75,2.7,.12,.12,.4,mat('#d9dde2',.2),.02);box(s*3.72,y,6.3,.1,1.2,.5,mat('#ffffff',.5),.02)
    box(0,-7,8.5,9,30,.2,mat('#dfeaea',.8),0)
    for y in (1.,-3.5,-8,-12.5,-17): box(0,y,8.36,2.2,1.5,.1,mat('#fff2d8',.5,3.2),.02)
    box(0,-20.5,4.2,9,.2,8.4,wall,0);box(0,-20.3,4.6,4.6,.2,4.4,cr,.03);box(0,-20.2,4.6,4.2,.1,4.0,mat('#1f3468',.4,1.),0);box(0,-20.1,4.6,.14,.1,4.,cr,0);box(0,-20.1,4.6,4.2,.1,.14,cr,0)
    for y in (-5.8,-11): box(3.1,y,.95,1.1,2.6,.16,mat('#3f84b8',.4),.04);box(3.65,y,1.75,.14,2.6,1.3,mat('#3f84b8',.4),.04);box(3.1,y,.45,.5,2.,.9,mat('#8a95a5',.3),.03);box(-3.2,y+.2,.7,.8,.8,1.4,mat('#c96a3a',.5),.05);[box(-3.2+dx,y+.2,1.6+dz,w,w,w,mat('#4fb065',.6),.05,r) for dx,dz,w,r in ((0,0,1.,.2),(.15,.7,.7,.5),(-.1,1.2,.5,.1))]
    box(0,-9.6,7.5,2.8,.16,.8,mat('#2f6fd0',.4,.5),.04);txt('WARD 3',0,-9.49,7.48,.5,mat('#ffffff',.5,1.))
    if counter:
        box(0,1.5,1.15,7.6,1.1,2.3,mat('#2f7d78',.45),.05);box(0,1.5,2.37,7.8,1.35,.16,mat('#f0e4cc',.3),.03);[box(x,2.08,1.15,1.7,.05,1.7,mat('#3a928c',.45),.03) for x in (-2.8,-.95,.95,2.8)]
        box(-2.1,1.5,2.95,1.25,.12,.9,mat('#33475a',.3),.04);box(-2.1,1.4,2.55,.3,.3,.3,mat('#33475a',.3),.02);[box(2.1,1.5,2.5+j*.07,.95,.7,.06,mat(c,.6),.01,j*.06) for j,c in enumerate(('#ffffff','#ffd98a','#ffffff','#9fd0e8'))];box(1.1,1.6,2.65,.36,.36,.42,mat('#e8615a',.3),.03)
def lockers():
    W=-2.6;tile_floor(-3,8,'#b9d6d6','#94bfc2',8);box(0,W-.1,6,30,.2,12,mat('#5aa7a0',.75,0,'plaster'),0);cr=CREAM();box(0,W+.5,6.75,30,1.1,.2,cr,.03);box(0,W+.5,.1,30,1.1,.2,mat('#2b4d5a',.5),.02)
    for k in range(-6,7):
        x=k*1.45+.35
        if k==1: continue
        box(x,W+.45,3.4,1.4,.95,6.5,mat('#3f84b8' if k%2 else '#4a93c6',.35),.04)
        for z in (5.6,5.35,5.1): box(x,W+.94,z,.75,.04,.09,mat('#27567c',.5),0)
        box(x+.45,W+.97,3.3,.13,.1,.5,mat('#d9dde2',.2),.02);box(x,W+.94,4.4,.7,.03,.34,mat('#ffffff',.5),.01)
    x=1.45+.35;box(x,W+.03,3.4,1.4,.06,6.5,mat('#1e4565',.5),0);[box(x+s*.68,W+.45,3.4,.06,.95,6.5,mat('#3f84b8',.35),.01) for s in (-1,1)];box(x,W+.45,5.1,1.3,.9,.08,mat('#3f84b8',.35),.01);box(x,W+.45,.35,1.3,.9,.3,mat('#3f84b8',.35),.01)
    o=box(x+.72+.62,W+1.15,3.4,1.35,.08,6.4,mat('#4a93c6',.35),.03);o.rotation_euler=(0,0,math.radians(40));box(x-.1,W+.45,3.5,.75,.3,2.5,mat('#e8615a',.9,0,'cloth'),.1);box(x,W+.45,5.45,.6,.5,.6,mat('#ffd24a',.5),.05);box(x+.05,W+.5,.75,.9,.6,.5,mat('#ffffff',.5),.05)
    box(-2.6,1.1,.95,3.4,1.0,.16,WOOD(),.03);[box(-2.6+k,1.1,.45,.16,.8,.9,mat('#8a95a5',.3),.02) for k in (-1.3,1.3)]
    for k in (-3.4,3.4,0): box(k,.5,10.3,2.2,1.2,.1,mat('#fff2d8',.5,2.5),.02)
def bakery():
    W=-3.2;br=mat('#8f4f63',.7,0,'plaster');cr=CREAM();box(0,-3,-.06,40,6,.1,mat('#5b5f78',.2,0,'stone'),0);box(0,5,-.1,40,10,.14,mat('#3d4a64',.12,0,'stone'),0)
    for i in range(-9,10):
        for j in range(-2,1): box(i*1.9+(j%2)*.9,j*1.3+.3,0,1.86,1.26,.06,mat(('#767c96','#6a708c','#81869e')[(i*5+j)%3],.14,0,'stone'),.02)
    box(3.9,W-.1,7,9.,.3,14,br,0);box(-6.1,W+3.,7,5.6,6.5,14,br,0);box(-1.6,W-.1,10.5,3,.3,7.,br,0)
    # shop window with cakes inside, warm light
    box(1.9,W,3.6,4.6,.4,4.6,cr,.05);box(1.9,W+.14,3.7,4.1,.16,4.,mat('#ffcf85',.5,1.15),0)
    for z,CC in ((2.35,('#ff9fb0','#fff1ec','#7fc4ea','#ffd24a')),(3.85,('#fff1ec','#c98a5a','#ff9fb0','#fff1ec'))):
        box(1.9,W+.42,z-.1,4.,.6,.12,WOOD(),.02)
        for k,c in enumerate(CC): x=.45+k*.97;box(x,W+.45,z+.2,.66,.45,.44,mat(c,.4),.04);box(x,W+.45,z+.46,.5,.38,.14,mat('#fff8f0',.4),.03);box(x,W+.45,z+.6,.14,.14,.14,mat('#d8403c',.3),.03)
    for x in (-.15,1.9,3.95): box(x,W+.72,3.7,.14,.14,4.1,cr,.02)
    box(1.9,W+.72,1.7,4.3,.16,.16,cr,.02);box(1.9,W+.5,.7,4.5,.7,1.3,mat('#2f6f74',.5),.04);[box(.6+k*1.3,W+.88,.7,1.,.05,.8,mat('#3a8a8c',.5),.03) for k in range(3)]
    for k in range(9): x=-.25+k*.54;o=box(x,W+1.0,6.35,.52,1.7,.14,mat('#ffd24a' if k%2 else '#fff3df',.5),.02);o.rotation_euler=(-.42,0,0);box(x,W+1.78,5.82,.52,.1,.36,mat('#ffd24a' if k%2 else '#fff3df',.5),.02)
    box(1.9,W+.3,7.85,5.2,.3,1.5,mat('#33406e',.45),.06);txt('SUGAR MOON',1.9,W+.48,8.1,.62,mat('#ffe9a8',.4,2.6));txt('BAKERY',1.9,W+.48,7.5,.42,mat('#ffb3c0',.4,2.))
    box(4.0,W+.5,9.1,.8,.2,.8,mat('#ffe08a',.4,2.4),.05);box(3.8,W+.56,9.25,.62,.2,.62,mat('#33406e',.5),.05)
    # the door, on the side wall she faces
    D=-3.22;box(D,W+1.9,3.35,.2,2.6,6.7,cr,.04);box(D+.09,W+1.9,3.15,.16,2.2,6.2,mat('#2f6f74',.4),.04);box(D+.16,W+1.9,4.2,.08,1.6,2.9,mat('#ffcf85',.3,1.1),0);box(D+.22,W+1.9,4.2,.06,.1,2.9,cr,0);box(D+.22,W+1.9,4.2,.06,1.6,.1,cr,0);box(D+.25,W+2.75,2.6,.14,.14,.5,mat('#e0b050',.2),.02);box(D+.27,W+1.9,3.55,.06,1.15,.5,mat('#fff3df',.5),.02)
    box(D+.3,W+1.9,7.15,1.,2.9,.18,mat('#ffd24a',.5),.04)
    o=grp(lambda:txt('CLOSED',0,0,0,.24,mat('#c8353a',.5)));o.location=(D+.31,W+1.9,3.55);o.rotation_euler=(0,0,-PI/2)
    lamp(5.3,-.4,7.2,320,-1);puddle(1.2,.9,1.8,.8);puddle(3.5,2.4,1.5,.7)
def street_glass():
    box(0,-4,-.06,40,9,.1,mat('#3d4a64',.12,0,'stone'),0);cityback(-11,8,9);lamp(3.6,-4,7.,260,-1);tree(-4.2,-5,2.6,1.);cr=CREAM()
    for x in (-3.0,3.0): box(x,1.9,4,.34,.3,9,cr,.04)
    box(0,1.9,1.35,6.2,.3,2.7,mat('#2f6f74',.45),.05);box(0,1.95,2.75,6.2,.42,.2,cr,.03);box(0,1.9,7.6,6.2,.3,.5,cr,.03)
    s=grp(lambda:(box(0,0,0,1.5,.08,.62,WOOD(),.03),txt('CLOSED',0,.06,0,.3,mat('#fff3df',.5))));s.location=(-1.9,2.1,6.6);[box(-1.9+k,2.1,7.2,.03,.03,.7,mat('#d9a441',.3),0) for k in (-.5,.5)];return s
def hill():
    rd=mat('#39455f',.1,0,'stone');pv=mat('#77809a',.16,0,'stone')
    def strip(x0,x1,z,m):
        vs=[];fs=[]
        for i in range(21): y=6-i*1.5;h=max(0,-y-1)**1.25*.13;vs+=[(x0,y,z+h),(x1,y,z+h)]
        for i in range(20): fs.append((2*i,2*i+1,2*i+3,2*i+2))
        me=bpy.data.meshes.new('r');me.from_pydata(vs,[],fs);o=bpy.data.objects.new('r',me);sc.collection.objects.link(o);me.materials.append(m)
    H=lambda y:max(0,-y-1)**1.25*.13
    strip(-3.2,3.6,0,rd);strip(3.6,7.5,.18,pv);strip(-7,-3.2,.18,pv);box(3.55,2.5,.08,.2,8,.22,mat('#aeb4c4',.3),.03);box(-3.15,2.5,.08,.2,8,.22,mat('#aeb4c4',.3),.03)
    for i in range(12): y=5-i*1.9;o=box(.2,y,H(y)+.02,.16,1.0,.02,mat('#f2e3b0',.4),0);o.rotation_euler=(-math.atan(.16*max(0,-y-1)**.25) if y<-1 else 0,0,0)
    R=random.Random(3);C=('#33406e','#3b3a66','#2a4a6a','#4a3a5e')
    for s in (-1,1):
        for k in range(5):
            y=-3-k*4.3;h=5.5+R.random()*2;z=H(y);x=s*(6.6 if s>0 else 6.4);box(x,y,z+h/2-1,3.4,3.9,h+2,mat(C[(k+s)%4],.7),.05);[box(x,y,z+h+.2+j*.4,3.8-j*.9,4.2,.42,mat('#20294a',.7),.03) for j in range(4)]
            for yy in (-.9,.9):
                for zz in (1.9,4.1): l=R.random()<.6;box(x-s*1.72,y+yy,z+zz,.1,1.0,1.1,mat('#ffc76a' if l else '#25365c',.4,1.5 if l else .05),.01)
            for xx in (-.8,.8): l=R.random()<.6;box(x+xx,y+1.97,z+4.1,.8,.1,1.,mat('#ffc76a' if l else '#25365c',.4,1.5 if l else .05),.01)
    for y in (-2.,-10.,-18): lamp(4.1,y,6.3+H(y),240 if y>-9 else 160,-1)
    tree(-4.1,-.6,2.4,.9);tree(-4.2,-8.5,3.6,.9);box(0,-34,14,120,.1,50,mat('#1a2b57',.9,.6),0);box(-2.2,-33.5,15,1.7,.1,1.7,mat('#fff3c9',.5,1.8),.1)
    puddle(-1.4,2.3,1.7,.9);puddle(1.9,.3,1.3,.8);puddle(-1.9,-.9,1.2,.6)
