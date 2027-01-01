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
def _new(vs,fs,loc,rot,m,bev,smooth=None):
    me=bpy.data.meshes.new('b');me.from_pydata(vs,[],fs);o=bpy.data.objects.new('b',me);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;me.materials.append(m)
    if smooth: [setattr(p,'use_smooth',len(p.vertices)==4) for p in me.polygons]
    if bev: q=o.modifiers.new('b','BEVEL');q.width=bev;q.segments=3
    return o
def box(x,y,z,sx,sy,sz,m,bev=.03,rz=0): return _new([(a*sx/2,b*sy/2,c*sz/2) for a,b,c in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],(x,y,z),(0,0,rz),m,bev)
def cyl(x,y,z,r,h,m,bev=.02,rot=(0,0,0)):
    n=40;c=[(r*math.cos(2*math.pi*k/n),r*math.sin(2*math.pi*k/n)) for k in range(n)];return _new([(a,b,-h/2) for a,b in c]+[(a,b,h/2) for a,b in c],[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)],(x,y,z),rot,m,bev,True)
def txt(t,x,y,z,s,m):
    c=bpy.data.curves.new('t','FONT');c.body=t;c.size=s;c.offset=s*.022;c.align_x='CENTER';c.align_y='CENTER';c.font=bpy.data.fonts.load(E+'assets/fonts/Fredoka-var.ttf',check_existing=True);o=bpy.data.objects.new('t',c);sc.collection.objects.link(o);o.location=(x,y,z);o.rotation_euler=(math.pi/2,0,math.pi);c.materials.append(m)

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
def many(B,m):
    """lots of plain blocks as one thing (fast): (x,y,z,w,d,h)"""
    vs,fs=[],[]
    for x,y,z,w,d,h in B:
        n=len(vs);vs+=[(x+a*w/2,y+b*d/2,z+c*h/2) for a,b,c in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))];fs+=[tuple(n+i for i in f) for f in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]
    me=bpy.data.meshes.new('many');me.from_pydata(vs,[],fs);o=bpy.data.objects.new('many',me);sc.collection.objects.link(o);me.materials.append(m);return o
def heart(x,y,z,s,m=None): return many([(x+(i-2)*s,y,z+(2-j)*s,s*1.01,s*.5,s*1.01) for j,r in enumerate(('01010','11111','11111','01110','00100')) for i,c in enumerate(r) if c=='1'],m or mat('#e0455c',.5))
class Rain:
    """falling rain seen through a window or door"""
    def __init__(s,x0,x1,y0,y1,n=130,h=10.,seed=3):
        R=random.Random(seed);B=[(R.uniform(x0,x1),R.uniform(y0,y1),R.uniform(0,h),.018,.018,R.uniform(.35,.7)) for _ in range(n)];s.h=h;s.o=many(B+[(a,b,c+h,d,e,f) for a,b,c,d,e,f in B],mat('#b4cbf0',.3,.55))
    def at(s,t): s.o.location.z=-((t*17.)%s.h)
def cherry(x,y,z): return grp(lambda:(box(x,y,z,.24,.24,.24,mat('#d8203a',.15),.06),box(x,y,z+.2,.04,.04,.2,mat('#3c7a3a',.5),.01)),(x,y,z))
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
    f=grp(lambda:(box(x,y,z+.60,.13,.13,.2,mat('#ff9a2e',.5,5.),.03,.78),box(x,y,z+.75,.075,.075,.14,mat('#ffd76a',.5,8.),.02,.78)),(x,y,z+.5));l=point((x,y+.12,z+.95),75,'#ffb15a',.18);return g,f,l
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
def kitchen(deco=True):
    if deco: party()
    WY=-4.2;global WIN;WIN=Rain(-2.6,.6,-6.5,-4.9)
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
        x=-6.4+i*.8;z=8.55-.28*abs(math.sin(i*math.pi/4));bpy.ops.mesh.primitive_uv_sphere_add(radius=.12,location=(x,WY+1.45,z));fin(bpy.context.object,mat('#ffbe62',.4,1.5),0);bpy.ops.object.shade_smooth();cyl(x,WY+1.45,z+.15,.055,.13,mat('#2b2b2b',.5))
        if i<16: x2=x+.8;z2=8.55-.28*abs(math.sin((i+1)*math.pi/4));o=box((x+x2)/2,WY+1.45,(z+z2)/2+.2,math.hypot(.8,z2-z),.025,.025,mat('#1d1d1d',.6),0);o.rotation_euler=(0,-math.atan2(z2-z,.8),0)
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

def party():
    Y=-2.86;C=('#e8615a','#f3c14b','#4fa9d8','#57bf6e')
    for i,ch in enumerate('HAPPY BIRTHDAY'):
        if ch==' ': continue
        x=3.45-i*.53;z=7.35-.5*math.sin(PI*i/13);box(x,Y,z,.47,.05,.6,mat(C[i%4],.6),.01);txt(ch,x,Y+.035,z-.03,.42,mat('#ffffff',.5,.25));box(x,Y-.01,z+.32,.55,.02,.03,mat('#fff3df',.7),0)
    for x,z,c in ((-3.35,6.3,'#e8615a'),(-3.95,5.7,'#f3c14b'),(-3.0,5.35,'#4fa9d8')): box(x,-3.2,z,.72,.6,.84,mat(c,.12),.12);box(x,-3.2,z-.48,.14,.12,.12,mat(c,.2),.02);box(x+.02,-3.2,(z-.5+3.2)/2,.02,.02,z-3.7,mat('#fff3df',.6),0)
    # stove with a kettle
    box(-3.6,-2.55,1.6,1.9,1.5,3.15,mat('#e9eef2',.25),.05);box(-3.6,-1.78,1.4,1.5,.06,1.5,mat('#27313f',.15),.03);box(-3.6,-1.72,2.35,1.3,.1,.1,mat('#cfd6dd',.2),.02);[box(-4.2+k*.4,-1.76,2.75,.2,.1,.2,mat('#33404f',.4),.02) for k in range(4)]
def door_leaf():
    WY=-3.4;a=math.radians(14)
    def mk():
        box(0,0,3.85,.16,3.6,7.6,mat('#b9452f',.45,0,'woodv'),.04)
        for h,w_ in ((5.9,1.0),(2.1,1.6)):
            for y_ in (-.82,.82): box(.07,y_,h,.1,1.25,w_*2,mat('#9c3624',.45,0,'woodv'),.05)
        box(.2,1.5,3.9,.24,.2,.2,mat('#e0b050',.2),.04)
    e=grp(mk);e.location=(-3.0,WY+1.75,0);e.rotation_euler=(0,0,a)
def doorway():
    global WIN;WIN=Rain(-3,3,-9,-4.2,160)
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
        heart(0,Y,.17*s,.05*s)
    return grp(mk)
def phone(c='#20242e'): return grp(lambda:(box(0,0,0,.5,.14,.95,mat(c,.25),.04),box(0,-.075,.02,.42,.01,.78,mat('#9fd8ff',.3,1.6),0),box(0,.08,.3,.16,.03,.16,mat('#ffffff',.3),.02),box(0,.08,-.12,.1,.03,.1,mat('#ffd24a',.3),0)))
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
def lamp(x,y,h=6.5,en=300,side=1): m=mat('#2a3446',.35);box(x,y,h/2,.2,.2,h,m,.02);box(x,y,.25,.5,.5,.5,m,.04);box(x+side*.45,y,h,1.1,.16,.16,m,.02);box(x+side*.9,y,h-.25,.55,.45,.4,mat('#ffdf9c',.4,9.),.04);box(x+side*.9,y,h+.0,.7,.6,.14,m,.03);ray((x+side*.9,y,h-.4),(x+side*.9,y,.1),.22,.3*h,.22);return point((x+side*.9,y,h-.75),en,'#ffc98a',.25)
def ray(p,q,r0,r1,s=.3,c='#ffe3b0'):
    """a visible beam of light in the wet air from p to q: bright at the lamp, soft at its sides, fading out"""
    p,q=Vector(p),Vector(q);L=(q-p).length;n=40;k=12;vs=[(math.cos(2*PI*i/n)*(r0+(r1-r0)*j/k),math.sin(2*PI*i/n)*(r0+(r1-r0)*j/k),L*j/k) for j in range(k+1) for i in range(n)];fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k) for i in range(n)]
    me=bpy.data.meshes.new('ray');me.from_pydata(vs,[],fs);[setattr(f,'use_smooth',True) for f in me.polygons];o=bpy.data.objects.new('ray',me);sc.collection.objects.link(o);o.location=p;o.rotation_euler=(q-p).to_track_quat('Z','Y').to_euler()
    m=bpy.data.materials.new('ray');m.use_nodes=True;nt=m.node_tree;N=nt.nodes;N.clear();lk=nt.links.new;tc=N.new('ShaderNodeTexCoord');se=N.new('ShaderNodeSeparateXYZ');lk(tc.outputs['Object'],se.inputs[0])
    def mth(op,a,b=None):
        d=N.new('ShaderNodeMath');d.operation=op;d.use_clamp=op in('SUBTRACT','DIVIDE')
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): d.inputs[i].default_value=v
            else: lk(v,d.inputs[i])
        return d.outputs[0]
    lw=N.new('ShaderNodeLayerWeight');fade=mth('POWER',mth('SUBTRACT',1.,mth('DIVIDE',se.outputs[2],L)),1.6);side=mth('POWER',mth('SUBTRACT',1.,lw.outputs['Facing']),2.2);st=mth('MULTIPLY',mth('MULTIPLY',fade,side),s)
    e=N.new('ShaderNodeEmission');e.inputs[0].default_value=rgb(c);lk(st,e.inputs[1]);t=N.new('ShaderNodeBsdfTransparent');a=N.new('ShaderNodeAddShader');lk(e.outputs[0],a.inputs[0]);lk(t.outputs[0],a.inputs[1]);u=N.new('ShaderNodeOutputMaterial');lk(a.outputs[0],u.inputs[0]);me.materials.append(m)
    o.visible_shadow=False;o.visible_diffuse=False;o.visible_glossy=False;return o
def puddle(*a): pass
def bus_stop():
    box(0,-4,-.06,40,7,.1,mat('#566275',.16,0,'stone'),0);box(0,-.1,.02,40,2.2,.24,mat('#c9ccd2',.35,0,'stone'),.04);box(0,4.5,.0,40,7.2,.28,mat('#c9ccd2',.35,0,'stone'),.02)
    for i in range(-9,10): box(i*2.1,1.,.15,.03,1.9,.03,mat('#9aa0aa',.6),0);box(i*2.1,4.4,.15,.04,7,.03,mat('#9aa0aa',.6),0);box(i*2.1,-4.2,0,1.1,.16,.03,mat('#f5efe0',.5),0)
    box(0,2.6,.15,40,.04,.03,mat('#9aa0aa',.6),0);box(0,-9,.05,40,3,.3,mat('#c9ccd2',.4,0,'stone'),.02);big(lambda:houses_row(0,7,2,.75,1.5),2.5,(1.,-15,0));box(0,-30,12,120,.1,44,mat('#16264d',.9,.5),0);cityback(-25,11,12)
    for x in (-8.5,7.6): tree(x,-9.4,5.2,1.9)
    # the shelter
    st=mat('#2f7d78',.35);
    for x in (-2.9,2.9): box(x,-.95,3.3,.2,.2,6.6,st,.03)
    box(0,-.2,6.7,6.8,2.9,.28,mat('#e0913a',.4),.05);box(0,1.2,6.55,6.8,.12,.5,mat('#c97a28',.4),.03);box(0,-1.05,1.15,5.6,.1,1.7,mat('#d9eef2',.3),.03);box(0,-1.0,2.05,5.8,.16,.14,st,.02);box(0,-1.0,5.9,5.8,.16,.14,st,.02)
    box(-2.0,-.98,3.9,1.35,.12,2.0,mat('#ffffff',.5),.02);box(-2.0,-.9,3.9,1.2,.03,1.85,mat('#ffe9b0',.6,1.1),0);txt('BUS',-2.0,-.86,4.45,.42,mat('#2f4a7a',.6));[box(-2.0,-.87,3.85-j*.24,.9,.02,.07,mat('#7a8aa8',.6),0) for j in range(4)]
    box(1.3,-.45,1.05,2.7,.8,.14,WOOD(),.03);[box(1.3+k,-.45,.55,.14,.6,.9,st,.02) for k in (-1,1)]
    box(3.9,.5,2.6,.14,.14,5.2,mat('#8a95a5',.3),.02);box(3.9,.6,5.0,1.0,.1,1.0,mat('#2f6fd0',.35),.04);txt('BUS',3.9,.67,5.0,.36,mat('#ffffff',.5));puddle(-1.5,-2.6,2.2,1.);puddle(2.4,3.6,1.6,.9);puddle(-2.6,3.0,1.2,.7);box(0,-.1,6.5,3.2,.3,.1,mat('#fff0c9',.4,5.),.02);lamp(5.2,-2.0,9.5,420,-1);lamp(-6.2,-7.9,10.5,480,1);puddle(.6,3.3,1.5,.6)
    box(-3.9,.3,.75,.9,.8,1.3,mat('#3f6a7c',.4),.05);box(-3.9,.3,1.48,1.,.9,.16,mat('#33566a',.4),.03);many([(1.3+k*.55,-.43,1.14,.5,.72,.04) for k in range(-2,3)],mat('#b8683c',.4))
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
    box(.95,W+.0,6.3,2.5,.18,3.4,cr,.03);box(.95,W+.06,6.3,2.1,.1,3.0,mat('#16264d',.9,.55),0);[box(.95+x*.85,W+.12,z,.26,.03,.3,mat('#ffc76a',.5,1.6),0) for x,z in ((-.8,5.2),(-.45,5.2),(-.8,5.7),(.5,5.3),(.9,5.3),(.9,5.8),(.5,6.3))];box(.95,W+.16,6.3,.1,.1,3.0,cr,.01);box(.95,W+.16,6.3,2.1,.1,.1,cr,.01);box(.95,W+.25,4.55,2.8,.5,.14,cr,.02);more_ward(W)
    # bed, pillow, blanket, rails
    X=-1.3;fr=mat('#dfe7ea',.3);box(X,W+2.6,1.0,2.5,4.7,.3,fr,.05);box(X,W+2.6,1.3,2.3,4.5,.36,mat('#ffffff',.6),.08);box(X,W+.3,2.1,2.5,.2,2.3,mat('#6fb7c4',.35),.06);box(X,W+4.95,1.5,2.5,.18,1.3,mat('#6fb7c4',.35),.06)
    for x in (-1.1,1.1):
        for y in (.5,4.7): box(X+x,W+y,.45,.16,.16,.9,fr,.02)
    box(X,W+.65,2.1,1.7,.45,1.2,mat('#ffffff',.7),.12)
    # monitor, drip, cupboard, kid pictures
    box(-3.6,W+.9,1.3,1.5,1.2,2.6,mat('#f2f5f6',.35),.05);[box(-3.6,W+1.53,z,1.3,.06,.7,mat('#dfe9ec',.35),.02) for z in (.65,1.45,2.2)];box(-3.6,W+.8,3.35,1.35,.5,1.1,mat('#33475a',.3),.06);box(-3.6,W+1.07,3.35,1.15,.03,.9,mat('#10303a',.3,.4),0);[box(-3.6+(k-4)*.13,W+1.1,3.35+(0,0,0,.24,-.2,.05,0,0,0)[k],.13,.02,.05,mat('#7dffb0',.4,3.),0) for k in range(9)]
    box(.3,W+1.1,2.9,.09,.09,5.6,mat('#b9c5cc',.2),.01);box(.3,W+1.1,5.5,.8,.08,.08,mat('#b9c5cc',.2),.01);box(.05,W+1.15,4.95,.42,.16,.75,mat('#bfe8f5',.15),.05)
    for x,z,c in ((-1.9,5.6,'#ffd98a'),(-.75,5.9,'#ffb3b8')): box(x,W+.05,z,.9,.03,1.1,mat('#ffffff',.7),0);box(x,W+.075,z,.5,.02,.5,mat(c,.7),0);box(x,W+.09,z+.05,.2,.02,.2,mat('#57a860',.7),0)
    # the wall lamp over the bed
    box(X,W+.25,4.55,1.5,.3,.22,mat('#ffe2b0',.4,6.),.04)
def more_ward(W):
    c=mat('#7fb7d9',.9,0,'cloth')
    for k in range(7): box(-5.3+k*.17,W+.9+.07*(k%2),4.1,.18,.16,6.0,mat('#7fb7d9' if k%2 else '#6ba6cb',.8),.02)
    box(-4.2,W+1.,7.2,4.,.08,.08,mat('#b9c5cc',.2),.01)
    box(4.6,W+.55,1.7,1.9,1.0,3.4,mat('#f2f5f6',.35),.04);[box(4.6+s*.47,W+1.07,1.8,.86,.05,2.9,mat('#dfe9ec',.35),.02) for s in (-1,1)];[box(4.1+k*.42,W+.6,3.62+h/2,.3,.3,h,mat(q,.3),.03) for k,(q,h) in enumerate((('#e8615a',.5),('#ffffff',.7),('#f3c14b',.4)))]
    box(4.6,W+.06,5.9,1.3,.06,1.7,mat('#fff8ea',.6),.02);heart(4.6,W+.12,6.2,.13);[box(4.6,W+.1,5.5-j*.18,.9,.03,.06,mat('#7a8aa8',.6),0) for j in range(3)]
    for k in range(-9,10): box(k*.9,W+.1,1.55,.04,.03,2.6,mat('#285f66',.55),0)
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
    W=-3.2;cr=CREAM();R=random.Random(4);mort=mat('#e9c9b4',.8);br=('#d98272','#cf7566','#e09080','#c86c5f');wd=WOOD();warmg=mat('#ffcf85',.5,1.0)
    box(0,-3,-.06,40,6,.1,mat('#5b5f78',.2,0,'stone'),0);box(0,5,-.1,40,10,.14,mat('#3d4a64',.1,0,'stone'),0)
    for i in range(-9,10):
        for j in range(-2,1): box(i*1.9+(j%2)*.9,j*1.3+.3,0,1.86,1.26,.06,mat(('#767c96','#6a708c','#81869e')[(i*5+j)%3],.14,0,'stone'),.02)
    box(1.5,W-.2,7,10.,.3,14,mort,0);box(-6.2,W+3.,7,5.6,6.5,14,mort,0)                       # brick front and side wall
    for c in range(4): many([(-3.2+i*.78+(j%2)*.39,W-.04,.2+j*.36,.72,.06,.30) for j in range(34) for i in range(13) if (i*7+j*3+(i*j)%5)%4==c and not (.0<-3.2+i*.78<3.9 and .9<.2+j*.36<6.2)],mat(br[c],.65));many([(-3.38,W+.2+i*.78+(j%2)*.39,.2+j*.36,.06,.72,.30) for j in range(34) for i in range(8) if (i*5+j*3)%4==c],mat(br[(c+1)%4],.65))
    # the big window: cakes, bread and cupcakes in warm light
    box(1.95,W,3.65,4.3,.4,4.5,cr,.05);box(1.95,W+.14,3.75,3.9,.16,3.9,warmg,0)
    def loaf(x,z,c='#d9964a'): box(x,W+.5,z+.16,.62,.36,.3,mat(c,.55),.08);[box(x+k*.17,W+.52,z+.31,.06,.34,.03,mat('#f3cf94',.6),.01) for k in (-1,0,1)]
    def tier(x,z,c,d): box(x,W+.5,z+.15,.74,.5,.3,mat(c,.4),.04);box(x,W+.5,z+.42,.5,.4,.26,mat(d,.4),.04);box(x,W+.5,z+.64,.28,.28,.2,mat(c,.4),.03);box(x,W+.5,z+.8,.14,.14,.14,mat('#d8203a',.2),.03);[box(x+k*.2,W+.76,z+.28,.1,.05,.08,mat('#ffffff',.4),.02) for k in (-1,0,1)]
    def cup(x,z,c): box(x,W+.5,z+.12,.3,.3,.24,mat('#d8403c',.4),.02);box(x,W+.5,z+.3,.4,.4,.16,mat(c,.4),.04);box(x,W+.5,z+.43,.24,.24,.12,mat(c,.4),.03);box(x,W+.5,z+.53,.1,.1,.1,mat('#d8203a',.2),.02)
    for z in (1.95,3.35,4.65): box(1.95,W+.46,z-.07,3.8,.66,.12,wd,.02)
    tier(3.2,1.95,'#ffb3c4','#fff3ea');tier(2.2,1.95,'#fff3ea','#8fd0e8');tier(1.2,1.95,'#c98a5a','#fff3ea');loaf(.45,1.95)
    for k,c in enumerate(('#ffb3c4','#fff3ea','#c98a5a','#8fd0e8','#ffe08a','#ffb3c4')): cup(3.45-k*.6,3.35,c)
    for k in range(4): loaf(3.3-k*.9,4.65,('#d9964a','#c67f38')[k%2])
    for x in (-.02,1.95,3.92): box(x,W+.84,3.7,.13,.12,4.1,cr,.02)
    box(1.95,W+.84,1.66,4.05,.14,.14,cr,.02);box(1.95,W+.5,.75,4.3,.8,1.4,mat('#2f7d78',.5),.04);[box(.62+k*1.33,W+.93,.75,1.05,.05,.85,mat('#3f9a92',.5),.03) for k in range(3)]
    for k in range(5): x=.35+k*.8;box(x,W+1.15,1.6,.7,.5,.34,mat('#8a4a2c',.5),.02);[box(x+d,W+1.15,1.92,.26,.3,.32,mat(q,.6),.04) for d,q in ((-.18,'#57a860'),(.16,'#3f9a55'))];box(x,W+1.25,2.12,.2,.2,.16,mat(('#ff9fb0','#ffe08a')[k%2],.5),.03)
    # striped awning with a scalloped edge
    for k in range(10): x=-.33+k*.5;o=box(x,W+1.05,6.5,.49,1.9,.14,mat('#e8566a' if k%2 else '#fff3df',.5),.02);o.rotation_euler=(-.42,0,0);box(x,W+1.92,5.9,.49,.1,.3,mat('#e8566a' if k%2 else '#fff3df',.5),.02);box(x,W+1.92,5.7,.3,.1,.16,mat('#e8566a' if k%2 else '#fff3df',.5),.02)
    # the sign, and a giant cupcake on top of it
    box(1.95,W+.25,7.95,4.7,.34,1.3,mat('#6b3a2a',.5,0,'wood'),.06);box(1.95,W+.43,7.95,4.45,.04,1.06,mat('#fff3df',.5),.02);txt('SUGAR MOON',1.95,W+.47,8.14,.6,mat('#c8354f',.5));txt('BAKERY',1.95,W+.47,7.64,.42,mat('#6b3a2a',.5))
    for w,h,z,c in ((1.1,.8,9.0,'#d8403c'),(1.5,.45,9.6,'#ffd3dc'),(1.1,.4,10.,'#ffe3e8'),(.65,.35,10.35,'#fff3ea'),(.3,.3,10.65,'#d8203a')): box(1.95,W+.4,z,w,.6,h,mat(c,.35,.12),.05)
    for x in (-.3,4.2): box(x,W+.55,8.75,.08,.6,.08,mat('#2a3446',.3),.01);box(x,W+.85,8.55,.4,.3,.3,mat('#ffdf9c',.4,5.),.04)
    # bread rack and menu board on the pavement
    box(4.55,W+2.15,1.1,1.0,.12,1.9,wd,.03).rotation_euler=(.16,0,0);box(4.55,W+2.24,1.15,.84,.06,1.5,mat('#26302f',.7),.02).rotation_euler=(.16,0,0)
    g=grp(lambda:(txt('FRESH',0,0,.45,.24,mat('#fff3df',.6,.3)),txt('BREAD',0,0,.18,.24,mat('#ffd98a',.6,.3)),heart(0,0,-.25,.07,mat('#ff9fb0',.6,.3))));g.location=(4.55,W+2.3,1.15);g.rotation_euler=(.16,0,0)
    # the door, on the side wall she faces
    D=-3.34;dr=mat('#2f7d78',.4);box(D,W+1.9,3.35,.2,2.6,6.7,cr,.04);box(D+.09,W+1.9,3.15,.16,2.2,6.2,dr,.04);box(D+.16,W+1.9,4.2,.08,1.6,2.9,warmg,0);box(D+.22,W+1.9,4.2,.06,.1,2.9,cr,0);box(D+.25,W+2.75,2.6,.14,.14,.5,mat('#e0b050',.2),.02);box(D+.27,W+1.9,3.55,.06,1.15,.5,mat('#fff3df',.5),.02)
    for k in range(6): box(D+.6,W+.66+k*.5,7.0,1.2,.49,.14,mat('#e8566a' if k%2 else '#fff3df',.5),.02).rotation_euler=(0,.35,0)
    o=grp(lambda:txt('CLOSED',0,0,0,.24,mat('#c8353a',.5)));o.location=(D+.31,W+1.9,3.55);o.rotation_euler=(0,0,-PI/2)
    point((-2.3,W+2.4,6.0),38,'#ffc98a',.2);puddle(1.2,.9,1.8,.8);puddle(3.5,2.4,1.5,.7)
def street_glass():
    box(0,-4,-.06,40,9,.1,mat('#3d4a64',.12,0,'stone'),0);cityback(-11,8,9);lamp(3.6,-4,7.,260,-1);tree(-5.2,-6,4.6,1.7);cr=CREAM()
    for x in (-3.0,3.0): box(x,1.9,4,.34,.3,9,cr,.04)
    box(0,1.9,1.35,6.2,.3,2.7,mat('#2f6f74',.45),.05);box(0,1.95,2.75,6.2,.42,.2,cr,.03);box(0,1.9,7.6,6.2,.3,.5,cr,.03)
    s=grp(lambda:(box(0,0,0,1.3,.08,.54,WOOD(),.03),txt('CLOSED',0,.06,0,.25,mat('#fff3df',.5))));s.location=(-1.3,2.1,6.05);[box(-1.3+k,2.1,6.95,.03,.03,1.1,mat('#d9a441',.3),0) for k in (-.5,.5)];return s
def sky_storm(y=-34,x=0,turn=0):
    """dark square storm clouds, a lightning bolt, and a way to make them flash"""
    c1,c2=mat('#39456b',.9,.34),mat('#2b3558',.9,.26);R=random.Random(9)
    def mk():
        for k in range(15): a=(k-7)*6.+R.uniform(-1,1);z=R.uniform(13.5,19);[box(a+R.uniform(-2.5,2.5),R.uniform(0,2),z+R.uniform(-1,1),R.uniform(3.5,6),3,R.uniform(1.4,2.6),c1 if j%2 else c2,.25) for j in range(3)]
    g=grp(mk);g.location=(x,y,0);g.rotation_euler=(0,0,turn)
    def bolt():
        p=[(0,19),(-.9,16.6),(.3,15.9),(-.8,13.2),(.2,12.6),(-.9,9.2)];m=mat('#e8f0ff',.5,14.)
        for (a,b),(c,d) in zip(p,p[1:]): o=box((a+c)/2,0,(b+d)/2,.26,.26,math.hypot(c-a,d-b)+.1,m,0);o.rotation_euler=(0,math.atan2(c-a,d-b),0)
    b=grp(bolt);b.parent=g;b.location=(7,1.8,0);return g,b
def beam(p,q,w,d,m,bev=.015):
    """a square bar from p to q"""
    p,q=Vector(p),Vector(q);o=box(*((p+q)/2),w,d,(q-p).length,m,bev);o.rotation_euler=(q-p).to_track_quat('Z','Y').to_euler();return o
def glass():
    k=('glass',)
    if k not in M:
        m=bpy.data.materials.new('glass');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=rgb('#31456f');b.inputs['Roughness'].default_value=.03;b.inputs['Alpha'].default_value=.45;GL.append(m)
        return m
GL=[];LAMPS=[]
PBR={  # real surface for each colour used on the cars: metal, clear coat, roughness, tiny surface grain (size, strength)
 '#d23a42':(.35,1.,.30,(260,.05)),'#c63a36':(.3,1.,.34,(260,.05)),
 '#cfd6de':(1.,0,.10,None),'#aab4c4':(.9,0,.2,None),'#d6dde6':(1.,0,.14,None),'#e6eaee':(1.,0,.14,None),'#767b8c':(.75,.3,.3,None),
 '#10121a':(0,0,.78,(38,.35)),'#1d2c46':(0,.25,.42,(90,.12))}
def pbr(g):
    """gives the car its own paint, chrome, rubber and plastic"""
    done={}
    for o in g.children_recursive:
        if o.type!='MESH': continue
        for i,m in enumerate(o.data.materials):
            c=next((k[0] for k,v in M.items() if v is m),None)
            if c not in PBR: continue
            if c not in done:
                met,coat,ro,gr=PBR[c];q=m.copy();nt=q.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Metallic'].default_value=met;b.inputs['Roughness'].default_value=ro;b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.04
                if gr:
                    tc=nt.nodes.new('ShaderNodeTexCoord');n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=gr[0];n.inputs['Detail'].default_value=3;nt.links.new(tc.outputs['Object'],n.inputs['Vector']);u=nt.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=gr[1];u.inputs['Distance'].default_value=.02;nt.links.new(n.outputs[0],u.inputs['Height']);nt.links.new(u.outputs[0],b.inputs['Normal'])
                done[c]=q
            o.data.materials[i]=done[c]
def instance(root):
    """instancing: pieces under root with the same shape, edges and material share one finished model, so repeats cost almost nothing"""
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();G={}
    for o in root.children_recursive:
        if o.type!='MESH' or o.data.shape_keys or o.animation_data: continue
        d=o.data;key=(tuple(tuple(round(c,4) for c in v.co) for v in d.vertices),tuple(tuple(p.vertices) for p in d.polygons),tuple(m.as_pointer() if m else 0 for m in d.materials),tuple((m.type,getattr(m,'width',0),getattr(m,'segments',0),getattr(m,'render_levels',0),getattr(m,'limit_method',0),getattr(m,'harden_normals',0)) for m in o.modifiers));G.setdefault(key,[]).append(o)
    G=[v for v in G.values() if len(v)>1];new=[bpy.data.meshes.new_from_object(v[0].evaluated_get(dg)) if v[0].modifiers else v[0].data for v in G]
    for v,me in zip(G,new):
        for o in v: o.modifiers.clear();o.data=me
    return sum(map(len,G)),len(G)
def subd(g,lv=2):
    """subdivision surfaces: the soft-edged parts of g get finer, truly smooth curves while keeping their shape"""
    for o in g.children_recursive:
        if o.type!='MESH' or not o.modifiers or o.data.materials[0].name.startswith('ray'): continue
        if max(len(p.vertices) for p in o.data.polygons)>40: continue        # big panels with wheel holes stay exact: splitting them makes streaks
        b=o.modifiers[0];b.segments=max(2,b.segments);b.limit_method='ANGLE'
        u=o.modifiers.new('sub','SUBSURF');u.levels=u.render_levels=lv;u.boundary_smooth='PRESERVE_CORNERS'
        for p in o.data.polygons: p.use_smooth=True
        w=o.modifiers.new('wn','WEIGHTED_NORMAL');w.keep_sharp=False
def car(paint='#d23a42',lights=True):
    """the user's square red saloon, smooth version: one clean body with soft edges, V grille, double square headlights, navy bumpers, see-through cabin. Faces -x"""
    W_=[];WX=(-2.25,2.3)
    def prism(P,a,b,m,bev):
        n=len(P);o=_new([(x,a,z) for x,z in P]+[(x,b,z) for x,z in P],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],(0,0,0),(0,0,0),m,bev)
        for p in o.data.polygons: p.use_smooth=True
        o.data.normals_split_custom_set_from_vertices if 0 else None;q=o.modifiers[0] if bev else None
        if q: q.segments=4;q.limit_method='ANGLE';q.angle_limit=.6;q.harden_normals=True
        return o
    def mk():
        r=mat(paint,.16);nv=mat('#1d2c46',.3);wh=mat('#eef1f4',.2);ch=mat('#cfd6de',.1);dk=mat('#10141f',.4);sm=mat('#7d1f2a',.35);gl=GL[0] if GL else glass()
        arch=lambda c:[(c+.82*math.cos(a),.69+.82*math.sin(a)) for a in [PI*i/36 for i in range(37)]]
        # one body, wheel holes cut right through it; the bonnet slopes gently and the boot drops a touch
        P=[(-3.6,.56),(-3.62,1.58),(-3.5,1.68),(-2.5,1.82),(-1.35,1.95),(2.55,1.95),(3.5,1.9),(3.62,1.8),(3.6,.6),(WX[1]+.82,.5)]+arch(WX[1])+[(WX[1]-.82,.44),(WX[0]+.82,.44)]+arch(WX[0])+[(WX[0]-.82,.5)]
        prism(P,1.5,-1.5,r,.07)
        for x in WX: box(x,0,.95,1.62,2.1,1.1,dk,0)
        # raised middle of the bonnet, soft edges, melts into the windscreen
        o=_new([(-3.6,-.56,1.5),(-3.6,.56,1.5),(-1.3,1.05,1.8),(-1.3,-1.05,1.8),(-3.6,-.56,1.75),(-3.6,.56,1.75),(-1.3,1.05,1.99),(-1.3,-1.05,1.99)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],(0,0,0),(0,0,0),r,.045)
        # cabin: slim posts sunk into body and roof, clean roof with soft edges
        for s in (-1,1):
            b,t=s*1.38,s*1.14;beam((-1.36,b,1.88),(-.48,t,3.06),.13,.15,r,.03);beam((2.5,b,1.88),(1.84,t,3.06),.15,.15,r,.03)
            for x in (.46,1.5): beam((x,b,1.88),(x-.02,t,3.06),.12,.1,r,.02)
            _new([(-1.3,b,1.94),(2.45,b,1.94),(1.82,t,3.05),(-.46,t,3.05)],[(0,1,2,3)],(0,0,0),(0,0,0),gl,0);box(.57,s*1.42,1.965,3.85,.07,.05,ch,.015)
            # doors, handles, mirror, trim
            for x in (-.95,.46,1.56): box(x,s*1.5,1.22,.022,.016,1.36 if x<1.5 else 1.0,sm,0)
            box(-.1,s*1.5,.56,2.0,.016,.02,sm,0)
            for x in (.22,1.3): box(x,s*1.54,1.66,.3,.07,.07,ch,.025)
            box(-1.0,s*1.66,2.1,.2,.34,.26,r,.06);box(-.89,s*1.66,2.1,.02,.26,.18,ch,.0);box(-1.0,s*1.48,2.02,.1,.2,.08,r,.02)
            box(.02,s*1.505,1.02,2.7,.03,.07,nv,.012);box(3.4,s*1.505,1.02,.4,.03,.07,nv,.012)
        prism([(-.55,3.02),(-.46,3.13),(1.8,3.13),(1.92,3.02)],1.215,-1.215,r,.045)
        for x0,x1 in ((-1.36,-.5),(2.5,1.86)): _new([(x0,-1.36,1.95),(x0,1.36,1.95),(x1,1.13,3.05),(x1,-1.13,3.05)],[(0,1,2,3)],(0,0,0),(0,0,0),gl,0)
        for y in (-.55,.35): beam((-1.42,y,2.01),(-1.05,y+.5,2.45),.03,.03,dk,0)
        box(.5,0,1.96,3.6,2.4,.03,mat('#2a2230',.7),0);[(box(x,y,2.2,.18,.82,.66,mat('#4a3038',.7),.07),box(x+.02,y,2.64,.13,.42,.24,mat('#4a3038',.7),.05)) for x in (.35,1.55) for y in (-.58,.58)];cyl(-.55,-.58,2.3,.26,.05,dk,.01,(0,1.1,0))
        # front: lamps in chrome frames, grille with its V
        for s in (-1,1):
            box(-3.62,s*1.02,1.24,.08,.86,.5,ch,.03)
            for q in (.815,1.225): box(-3.66,s*q,1.24,.06,.36,.4,mat('#fffbe8',.25,15. if lights else .25),.03)
            box(-3.56,s*1.47,1.24,.16,.08,.36,mat('#ffb84a',.3,.5),.02);box(3.62,s*1.12,1.5,.06,.6,.36,mat('#ff5a5a',.25,1.3 if lights else .2),.03);box(3.63,s*.76,1.5,.05,.12,.36,mat('#f4f0ea',.3,.2),.02)
        box(-3.63,0,1.24,.06,1.0,.72,dk,0);many([(-3.665,-.43+i*.12+.06*(j%2),.97+j*.09,.015,.055,.03) for i in range(8) for j in range(7)],mat('#46546e',.25))
        box(-3.67,0,1.6,.1,1.12,.08,ch,.025);box(-3.67,0,.88,.1,1.12,.08,ch,.025)
        for y in (-.52,.52): box(-3.67,y,1.24,.095,.08,.72,ch,.02)
        for s in (-1,1): beam((-3.69,s*.27,1.57),(-3.69,s*.015,.9),.06,.12,wh,.015)
        # bumpers with soft corners and plates
        box(-3.74,0,.68,.44,3.3,.34,nv,.08);box(-3.64,0,.44,.3,2.9,.22,nv,.05);box(3.72,0,.76,.4,3.3,.34,nv,.08);box(-3.975,0,.68,.03,.74,.2,wh,.01);box(3.64,0,1.3,.04,.8,.24,wh,.01)
    def mk2():
        mk()
        if lights: [ray((-3.72,s*1.02,1.24),(-14.5,s*1.25,.55),.3,1.75,.5,'#fff3d8') for s in (-1,1)]
    g=grp(mk2)
    for x in WX:
        for s in (-1,1):
            def wl():
                cyl(0,0,0,.69,.56,mat('#10121a',.55),.03,(PI/2,0,0));cyl(0,s*.27,0,.46,.06,mat('#a9bcbc',.2),.01,(PI/2,0,0));cyl(0,s*.285,0,.42,.06,mat('#e9ecef',.25),.01,(PI/2,0,0))
                for k in range(8): a=k*PI/4;o=cyl(math.cos(a)*.305,s*.3,math.sin(a)*.305,.1,.05,mat('#14171f',.5),0,(PI/2,0,0));o.scale=(1,1,1)
                for k in range(6): a=k*PI/3;cyl(math.cos(a)*.125,s*.305,math.sin(a)*.125,.035,.05,mat('#3a4048',.3),0,(PI/2,0,0))
                cyl(0,s*.305,0,.05,.05,mat('#c3cace',.3),0,(PI/2,0,0))
            w=grp(wl);w.parent=g;w.location=(x,s*1.24,.69);W_.append(w)
    subd(g);pbr(g)
    if lights: LAMPS[:]=[(g,Vector((-3.72,s*1.02,1.24))) for s in (-1,1)]
    return g,W_
def front_row(y,x0,n,face,seed,w=5.):
    """a row of lit shops and flats along the street. face=1 looks to +y, -1 to -y"""
    R=random.Random(seed);C=('#4a5a86','#5a4a72','#3f6a7c','#6a4a5c','#46527a');cr=mat('#c9c2b4',.6)
    for k in range(n):
        x=x0+k*w;h=9+R.random()*4;f=y+face*1.5;c=mat(C[(k+seed)%5],.7,0,'plaster');box(x,y,h/2,w*.98,3,h,c,.05);box(x,y+face*.15,h+.15,w*1.02,3.2,.3,mat('#2a3350',.7),.03);box(x,f,3.5,w*.98,.24,.22,cr,.02)
        L=R.random()<.75;e=mat('#ffc98a' if L else '#25365c',.4,1.15 if L else .06);box(x+.7,f+face*.02,1.85,2.5,.1,2.2,cr,.03);box(x+.7,f+face*.06,1.85,2.3,.1,2.0,e,0);box(x+.7,f+face*.1,1.85,.09,.1,2.0,cr,0);box(x-1.5,f+face*.03,1.45,1.15,.12,2.9,mat('#33405f',.4),.03);box(x-1.5,f+face*.09,1.9,.7,.06,1.3,e,0)
        for j in range(6): o=box(x+.7-1.12+j*.45,f+face*.5,3.15,.44,1.0,.09,mat(('#e8566a','#4f9ac0','#e0a040')[(k+seed)%3] if j%2 else '#e9e0d0',.5),.01);o.rotation_euler=(-face*.35,0,0)
        shopfront(k+seed,x,f,face,c,L,random.Random(seed*50+k))
        for zz in range(int((h-4.4)/2.1)):
            for q in (-1.45,0,1.45): l=R.random()<.42;z=5.35+zz*2.1;box(x+q,f+face*.03,z,1.0,.1,1.3,cr,.02);box(x+q,f+face*.07,z,.82,.08,1.1,mat('#ffc76a' if l else '#22325a',.3,1.2 if l else .06),0);box(x+q,f+face*.1,z,.06,.08,1.1,cr,0);box(x+q,f+face*.16,z-.72,1.15,.3,.12,cr,.02)
def big(mk,k,loc=(0,0,0),en=1.):
    """everything mk builds, k times bigger, its lamps brighter to match"""
    g=grp(mk);g.scale=(k,)*3;g.location=loc
    for o in g.children:
        if o.type=='LIGHT': o.data.energy*=k*k*en;o.data.shadow_soft_size*=k
    return g
TOWN=2.4        # a door is a bit taller than Mom
def truck(paint='#c63a36'):
    """the user's red pickup: wide slatted grille with a little silver bird, lamps with yellow corners, grey bumper, open back. Faces -x"""
    WX=(-2.35,2.3)
    def prism(P,a,b,m):
        n=len(P);_new([(x,a,z) for x,z in P]+[(x,b,z) for x,z in P],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],(0,0,0),(0,0,0),m,0)
    def mk():
        r=mat(paint,.24);rd=mat('#8f2a2c',.3);gy=mat('#767b8c',.35);wh=mat('#eef1f4',.25);dk=mat('#1c2538',.4);gl=GL[0] if GL else glass();F=-3.7;R=3.8
        arch=lambda c:[(c+.86*math.cos(a),.72+.86*math.sin(a)) for a in [PI*i/36 for i in range(37)]]
        P=[(F,.72),(F,1.95),(F+.25,2.12),(-1.5,2.36),(1.2,2.36),(1.2,2.3),(R,2.3),(R,.8),(WX[1]+.86,.66)]+arch(WX[1])+[(WX[1]-.86,.6),(WX[0]+.86,.6)]+arch(WX[0])+[(WX[0]-.86,.66)]
        for s in (-1,1):
            prism(P,s*1.6,s*1.38,r);box(.05,s*1.605,.82,2.9,.03,.4,rd,0);box(-.1,s*1.61,1.86,7.3,.04,.05,rd,0);box(-.1,s*1.61,1.76,7.3,.04,.03,rd,0);box(1.2,s*1.61,1.5,.03,.03,1.65,rd,0);box(-1.35,s*1.61,1.5,.03,.03,1.3,rd,0);box(.9,s*1.64,2.1,.28,.06,.07,wh,.02)
            for c in WX:
                n=36;v=[(c+R_*math.cos(PI*i/n),y_,.72+R_*math.sin(PI*i/n)) for i in range(n+1) for R_,y_ in ((.85,s*1.57),(.96,s*1.57),(.96,s*1.67),(.85,s*1.67))]   # one smooth rim over the wheel
                f=[(4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j) for i in range(n) for j in range(4)]+[(3,2,1,0),(4*n,4*n+1,4*n+2,4*n+3)]
                o=_new(v,f if s>0 else [tuple(reversed(x)) for x in f],(0,0,0),(0,0,0),r,.02);o.modifiers[0].limit_method='ANGLE';o.modifiers[0].angle_limit=.6
            # cabin bars, side glass, mirror
            b,t=s*1.48,s*1.28;beam((-1.45,b,2.34),(-.6,t,3.75),.17,.17,r);beam((-.85,b,2.34),(-.5,t,3.7),.1,.1,r);beam((1.15,b,2.34),(1.0,t,3.75),.2,.17,r);beam((-.65,t,3.75),(1.05,t,3.75),.17,.17,r);_new([(-1.4,b,2.35),(1.15,b,2.35),(1.,t,3.72),(-.6,t,3.72)],[(0,1,2,3)],(0,0,0),(0,0,0),gl,0)
            box(-.6,s*1.85,2.62,.2,.5,.34,r,.02);beam((-.6,s*1.55,2.36),(-.6,s*1.75,2.55),.1,.1,r)
            box(F-.04,s*1.14,1.42,.1,.62,.56,wh,0);box(F-.06,s*1.14,1.42,.1,.56,.5,mat('#f4f6fa',.25,.35),.01);box(F+.06,s*1.53,1.42,.3,.2,.56,mat('#e3b84a',.3,.25),.01);box(R+.02,s*1.5,1.6,.08,.24,.62,mat('#d8404a',.3,.4),.01)
        # front, bonnet, floor, back wall of the cabin, tailgate
        prism([(F,.72),(F,1.95),(F+.25,2.12),(-1.5,2.36),(-1.3,2.36),(-1.3,.72)],-1.38,1.38,r);box(-.05,0,.95,2.6,2.76,.4,dk,0);box(1.16,0,1.6,.12,2.8,1.5,rd,0);box(2.5,0,1.25,2.6,2.76,.12,rd,0);box(R-.06,0,1.6,.12,2.8,1.42,r,.01);box(.3,0,1.9,.5,2.3,1.5,mat('#3a2c34',.7),.04)
        for x in WX: box(x,0,.85,1.55,2.0,.7,dk,0)
        box(.2,0,3.8,1.75,2.7,.12,r,.02);beam((-1.45,-1.5,2.36),(-1.45,1.5,2.36),.15,.12,r);_new([(-1.43,-1.42,2.37),(-1.43,1.42,2.37),(-.62,1.24,3.72),(-.62,-1.24,3.72)],[(0,1,2,3)],(0,0,0),(0,0,0),gl,0)
        # grille with slats and the silver bird
        box(F-.03,0,1.38,.08,1.66,.74,dk,0);many([(F-.08,0,1.07+i*.07,.05,1.62,.022) for i in range(10)],gy)
        for y in (-.83,-.41,0,.41,.83): box(F-.09,y,1.38,.07,.035 if abs(y)<.8 else .06,.76,gy,0)
        for z in (1.0,1.76): box(F-.09,0,z,.07,1.72,.06,gy,0)
        sl=mat('#e6eaee',.15);box(F-.15,0,1.4,.05,.07,.2,sl,.01);[beam((F-.15,s*.02,1.42),(F-.15,s*.24,1.5-.02),.05,.07,sl,0) for s in (-1,1)];box(F-.16,0,1.52,.06,.06,.08,sl,.01)
        box(F-.15,0,.66,.5,3.4,.42,gy,.02);box(F-.41,0,.66,.03,.75,.3,wh,.01);box(R+.16,0,.84,.36,3.3,.36,gy,.02)
    g=grp(mk)
    for x in WX:
        for s in (-1,1):
            def wl():
                cyl(0,0,0,.74,.6,mat('#10121a',.55),.03,(PI/2,0,0));cyl(0,s*.28,0,.46,.08,mat('#aab4c4',.12),.02,(PI/2,0,0));cyl(0,s*.3,0,.34,.08,mat('#5d6a80',.15),.02,(PI/2,0,0));cyl(0,s*.33,0,.15,.08,mat('#d6dde6',.12),.02,(PI/2,0,0))
            w=grp(wl);w.parent=g;w.location=(x,s*1.3,.74)
    subd(g);pbr(g)
    return g,[]
def shopfront(k,x,f,d,c,lit,R):
    """street-level detail for one building: sign, goods in the window, door, steps, lamps, brick, pipe"""
    cr=mat('#c9c2b4',.6);br=mat('#d8a850',.25);dk=mat('#1b2338',.4);wd=mat('#6b3f2a',.5,0,'wood');X=x+.7;g=lambda y,*a,**q:box(a[0],f+d*y,*a[1:],**q)
    def sign(w,cx,cz,s,m): o=grp(lambda:txt(w,0,0,0,s,m));o.location=(cx,f+d*.24,cz);o.rotation_euler=(0,0,0 if d>0 else PI);return o
    box(x,f+d*.1,3.92,4.7,.16,.66,mat(('#7a2f3c','#2c5a63','#8a5a2a','#38508a','#4f6a3a')[k%5],.45,.12),.03);box(x,f+d*.12,4.3,4.8,.3,.1,cr,.02);sign(('BOOKS','FLOWERS','TOYS','CAFE','SHOES')[k%5],x,3.9,.46,mat('#fff3df',.5,1.1))
    for s in (-1,1): box(x+s*1.9,f+d*.34,4.42,.06,.5,.06,dk,.01);box(x+s*1.9,f+d*.56,4.3,.26,.2,.14,mat('#ffdf9c',.4,5. if lit else .4),.03)
    # goods behind the glass
    for z in (1.3,2.05):
        box(X,f+d*.13,z-.05,2.2,.14,.05,wd,0);px=X-.95
        while px<X+.95:
            w=R.uniform(.12,.26);h=R.uniform(.2,.48);box(px+w/2,f+d*.15,z+h/2,w,.12,h,mat(R.choice(('#c8485a','#3f8fb0','#d8a53a','#4f9a62','#8a5aa8','#e8dcc8')),.5,.25 if lit else .03),.015);px+=w+R.uniform(.03,.12)
    box(X,f+d*.17,1.85,.07,.1,2.0,cr,0);box(X,f+d*.17,1.85,2.3,.1,.06,cr,0);box(X,f+d*.2,.62,2.7,.4,.14,cr,.02);box(X,f+d*.06,.3,2.6,.14,.5,c,.02);[box(X+q*.62,f+d*.14,.3,1.0,.04,.3,cr,.02) for q in (-1,1)]
    # door: frame, panels, handle, letter slot, steps, mat
    D=x-1.5;box(D-.66,f+d*.1,1.55,.14,.2,3.0,cr,.02);box(D+.66,f+d*.1,1.55,.14,.2,3.0,cr,.02);box(D,f+d*.1,3.06,1.46,.24,.16,cr,.02);box(D,f+d*.14,1.9,.06,.06,1.3,cr,0);box(D,f+d*.14,1.9,.7,.06,.06,cr,0);[box(D+q*.25,f+d*.11,.72,.4,.05,.62,dk,.02) for q in (-1,1)];box(D+.44,f+d*.18,1.35,.07,.1,.34,br,.02);box(D,f+d*.16,1.14,.34,.03,.07,br,.01)
    box(D,f+d*.34,.24,1.5,.6,.16,mat('#8a92a6',.3,0,'stone'),.02);box(D,f+d*.5,.19,1.1,.4,.06,mat('#4a3a34',.9),.01)
    # brick and a drainpipe
    many([(x-2.3+i*.5+(j%2)*.25,f+d*.03,.35+j*.22,.45,.05,.17) for j in range(52) for i in range(10) if (i*7+j*5+k)%6==0 and j*.22+.35<9.2],mat(('#5a6a98','#6c5a84','#4e7b8e','#7c5a6c','#566892')[k%5],.7))
    box(x+2.36,f+d*.16,5,.13,.13,9.6,mat('#39435e',.4),.02);[box(x+2.36,f+d*.16,z,.2,.2,.1,mat('#4a5675',.4),.02) for z in (1.4,3.4,5.6,7.8)]
    # flower boxes, curtains
    for q in (-1.45,1.45):
        box(x+q,f+d*.34,4.58,1.05,.26,.2,wd,.02);[box(x+q-.38+i*.19,f+d*.36,4.76+.04*(i%2),.16,.16,.18,mat(('#4f9a55','#d8566a','#57a860','#e8b84a','#4f9a55')[i],.6),.03) for i in range(5)]
def street_bits(near):
    """things that stand on the pavement and little things set into the road"""
    ir=mat('#2a3446',.3);st=mat('#9aa4bc',.25,0,'stone')
    for y in (-6.06,3.06): box(0,y,.08,80,.2,.22,st,.03);many([(i*1.1,y,.18,.03,.21,.04) for i in range(-34,35)],mat('#3c465e',.5))
    for x,y in ((-6.5,-5.75),(6.8,-5.75),(5.2,2.75)): box(x,y,-.015,.8,.34,.03,ir,.01);many([(x-.3+i*.1,y,.003,.04,.26,.01) for i in range(7)],mat('#0c1018',.6))
    for x,y in ((5.6,-.3),(-7.5,-3.)): cyl(x,y,-.012,.42,.02,mat('#39455c',.35),.0);many([(x-.24+i*.12,y-.24+j*.12,.002,.07,.07,.01) for i in range(5) for j in range(5)],mat('#55617a',.3))
    for X,Y,t in ((6.2,-7.6,0),(-10,-7.6,0)):                 # benches
        [box(X,Y-.2+i*.17,.66,1.9,.14,.07,mat('#8a5230',.5,0,'wood'),.02) for i in range(3)];[box(X,Y-.34,.86+i*.2,1.9,.07,.15,mat('#8a5230',.5,0,'wood'),.02) for i in range(2)];[box(X+q*.75,Y-.05,.4,.1,.5,.5,ir,.02) for q in (-1,1)]
    for X,Y in ((2.45,-7.1),(-8.6,-7.2)): box(X,Y,.62,.5,.5,.92,mat('#2f6f5a',.4),.04);box(X,Y,1.12,.58,.58,.1,ir,.03);[box(X-.18+i*.12,Y+.26,.62,.05,.03,.7,mat('#3f8a70',.4),0) for i in range(4)]
    # crossing lights and a sign on each side
    for X,Y,d in ((-2.3,-6.5,1),(2.3,3.5,-1)):
        box(X,Y,1.9,.13,.13,3.6,ir,.02);box(X,Y,3.35,.5,.4,1.25,mat('#1b2338',.35),.04);[box(X+q*.26,Y,3.35+i*.38,.06,.26,.26,mat(c,.3,e),.03) for q in (-1,1) for i,(c,e) in enumerate((('#3fd07a',.15),('#ffb84a',.15),('#ff4a4a',6.)))];box(X,Y+d*.07,2.1,.5,.06,.5,mat('#2f6fb0',.3,.5),.02)
    # parked cars further down
    for X,Y,c in (((-9.5,-5.0,'#3f8fb0'),(12.5,-5.0,'#d8a53a')) if not near else ((-9.5,-5.0,'#3f8fb0'),)):
        g,_=truck() if X>0 else car(c,False);g.scale=(.76,)*3;g.location=(X,Y+.15,0)
def crossing(near=False): return big(lambda:_crossing(near),TOWN)
def _crossing(near=False):
    """wet street along x with a zebra crossing along y"""
    box(0,-1.5,-.08,80,9.,.12,mat('#2c3850',.07,0,'stone'),0);pv=mat('#7a849e',.16,0,'stone')
    for y in (-8.5,5.5): box(0,y,.06,80,5,.2,pv,.03)
    many([(i*2.,y,.165,.03,4.9,.01) for i in range(-20,20) for y in (-8.5,5.5)],mat('#58617a',.3))
    for k in range(9): box(0,-5.3+k*.98,.0,3.3,.5,.03,mat('#dfe6ee',.14,0,'stone'),.005)
    for x in (-3.0,3.0): box(x,-1.5,.0,.28,8.4,.04,mat('#dfe5ec',.14),0)
    many([(x*2.2,-1.5+s*.14,-.01,1.9,.1,.03) for x in list(range(-16,-1))+list(range(2,17)) for s in (-1,1)],mat('#e8b84a',.2))
    front_row(-12.5,-20,12,1,2)
    if near: front_row(9.5,-20,12,-1,5)
    else: front_row(9.5,16,4,-1,5)
    for x in ((-9.,9.5) if near else (-9.,4.2,13,22)): lamp(x,-6.7,6.6,240 if abs(x)<9 else 120,1 if x<0 else -1)
    street_bits(near)
    for x in (-3.8,8.2,17): tree(x,-8.2,2.8,.95);box(x,-8.2,.2,1.1,1.1,.14,mat('#4a3a34',.9),.02);[box(x+a*.62,-8.2+b*.62,.25,.14 if a else 1.38,.14 if b else 1.38,.2,mat('#8a92a6',.3),.02) for a,b in ((1,0),(-1,0),(0,1),(0,-1))]
    box(44,-1,12,.1,80,40,mat('#16264d',.9,.5),0);box(0,-40,12,160,.1,40,mat('#16264d',.9,.5),0)
    if near: box(0,40,12,160,.1,40,mat('#16264d',.9,.5),0)
    R=random.Random(6);B=[]
    for x0,y0 in ((-4.6,.6),(4.4,-2.9),(7.5,.9),(-8.5,-3.4),(11,-1),(2.4,1.9)):       # small thin cracks in the road
        x,y=x0,y0
        for k in range(16): B.append((x,y,-.018,.07,.022,.012));x+=.055;y+=R.choice((-.03,0,.03))
    many(B,mat('#151c2c',.6))
    box(-5.4,-6.8,.75,.5,.5,1.2,mat('#c5283a',.3),.05);box(-5.4,-6.8,1.45,.34,.34,.3,mat('#c5283a',.3),.04)
BH=1.16
def openbox(x,y,z,s=1.):
    """the gift box opened: walls taller than the cupcake and its cherry, front folded flat, lid up at the back"""
    def mk():
        b,c=mat('#7fc4ea',.35),mat('#5aa3cf',.5);y_=mat('#ffd24a',.3);box(0,0,.04,1.5,1.5,.08,b,.01);box(0,-.72,BH/2,1.5,.07,BH,c,.01);[box(k*.72,0,BH/2,.07,1.5,BH,b,.01) for k in (-1,1)]
        box(0,1.27,.035,1.5,1.06,.06,b,.01);box(0,1.27,.07,.24,1.06,.02,y_,0)
        o=box(0,-.98,BH+.68,1.6,.08,1.4,b,.02);o.rotation_euler=(.25,0,0);o=box(0,-.93,BH+.68,.22,.03,1.38,y_,0);o.rotation_euler=(.25,0,0);o=box(0,-.68,BH+1.32,1.6,.3,.08,b,.01);o.rotation_euler=(.25,0,0)
        box(0,-.05,.1,.95,.95,.05,mat('#fff3ea',.6),.02)
    g=grp(mk);g.location=(x,y,z);g.scale=(s,)*3;return g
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
