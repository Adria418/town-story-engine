"""The bridge crash as real physics (Bullet rigid bodies inside Blender): car and truck have mass and speed, sprung wheels, and the railing is made of
pieces held by joints that snap when the push is too big. Writes crash.npz (every body's path, 120 steps a second) and the impacts it found.   python crash_sim.py"""
import bpy,math,os,sys,numpy as np
from mathutils import Matrix,Vector,Euler
HERE=os.path.dirname(os.path.abspath(__file__));FPS,N,HOLD=120,480,60;CS,TS=2.3,2.35                          # sizes of the car and the truck; 1 m is about 3.9 units
CAR=dict(x=2.,y=4.9,yaw=-3.,dir=-3.,v=28.,m=1400.,fr=.5);TRK=dict(x=-15.,y=-9.,yaw=180+22.,dir=180+38.,v=46.,m=4200.,fr=1.1);BR=dict(at=.25,k=.97)     # truck already sliding: it points one way and moves another               # where they start, which way, how fast, how heavy
for a in sys.argv[1:]: k,v=a.split('=');dict(c=CAR,t=TRK,b=BR)[k[0]][k[1:]]=float(v)
sc=bpy.context.scene;[bpy.data.objects.remove(o) for o in list(sc.objects)];sc.render.fps=FPS;sc.frame_start=1;sc.frame_end=N;sc.gravity=(0,0,-38.)
bpy.ops.rigidbody.world_add();W=sc.rigidbody_world;W.substeps_per_frame=10;W.solver_iterations=60;W.point_cache.frame_end=N;BODY={}
def body(name,vs,loc,rot=(0,0,0),typ='ACTIVE',m=1.,shape='CONVEX_HULL',fr=.6,re=.05):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(v) for v in vs],[],[]);me.update();import bmesh;b=bmesh.new();b.from_mesh(me);bmesh.ops.convex_hull(b,input=b.verts);b.to_mesh(me)
    o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;bpy.context.view_layer.objects.active=o;bpy.ops.rigidbody.object_add(type=typ);r=o.rigid_body;r.collision_shape=shape;r.mass=m;r.friction=fr;r.restitution=re;r.use_margin=True;r.collision_margin=.02;r.linear_damping=.02;r.angular_damping=.06
    if typ=='ACTIVE': BODY[name]=o
    return o
def cube(a,b,c): return [(x*a/2,y*b/2,z*c/2) for x in (-1,1) for y in (-1,1) for z in (-1,1)]
def joint(kind,a,b,loc,rot=(0,0,0),brk=None):
    e=bpy.data.objects.new('j',None);sc.collection.objects.link(e);e.location=loc;e.rotation_euler=rot;bpy.context.view_layer.objects.active=e;bpy.ops.rigidbody.constraint_add(type=kind);c=e.rigid_body_constraint;c.object1=a;c.object2=b;c.disable_collisions=True
    if brk: c.use_breaking=True;c.breaking_threshold=brk
    return c
# the bridge: road, kerbs, edge girder with the cable feet
D=lambda n,l,s,fr=.75: body(n,cube(*s),l,typ='PASSIVE',shape='BOX',fr=fr)
D('road',(0,0,-5.5),(240,21.6,11));D('kerb',(0,8.9,.12),(240,2.2,.24));[D('foot',(x,12.1,-.6),(1.5,2.6,1.3),.3) for x in range(-36,37,6)]
def vehicle(name,S,P,zc,wr,wx,wy,d,k,c):
    yaw=math.radians(d['yaw']);R=Matrix.Rotation(yaw,4,'Z');f=Matrix.Rotation(math.radians(d['dir']),4,'Z')@Vector((-1,0,0));o0=Vector((d['x'],d['y'],0));B=body(name,[((x)*S,y*S,(z-zc)*S) for x,y,z in P],o0+Vector((0,0,zc*S)),(0,0,yaw),m=d['m'],fr=.45,re=.08);O=[(B,0)]
    def way(fr):
        b=(HOLD-fr)/FPS;k=max(0,b-.06)/.44;da=-math.radians((d['yaw']-180 if name=='truck' else d['yaw'])*min(1,k)**1.3);c_=o0-f*d['v']*b
        return c_+(Vector((-3.*k*k,3.2*k*k,0)) if name=='truck' else Vector()),yaw+da
    c1,y1=way(1);R1=Matrix.Rotation(y1,4,'Z')
    for i,x in enumerate(wx):
        for j,s in enumerate((-1,1)):
            p=o0+R@Vector((x*S,s*wy*S,wr*S));w=body(f'{name}_w{i}{j}',[(wr*S*math.cos(a*math.pi/14),y*.28*S,wr*S*math.sin(a*math.pi/14)) for a in range(28) for y in (-1,1)],p,(0,0,yaw),m=d['m']*.03,fr=d['fr']);w.rigid_body.angular_damping=.02;O.append((w,wr*S))
            q=joint('GENERIC_SPRING',B,w,c1+R1@Vector((x*S,s*wy*S,wr*S)),(0,0,y1+math.pi/2))                                                      # the suspension: up and down on a spring with a damper, free to roll
            for ax in 'xy': setattr(q,f'use_limit_lin_{ax}',True);setattr(q,f'limit_lin_{ax}_lower',0);setattr(q,f'limit_lin_{ax}_upper',0)
            q.use_limit_lin_z=True;q.limit_lin_z_lower=-.28*S;q.limit_lin_z_upper=.2*S;q.use_spring_z=True;q.spring_stiffness_z=k;q.spring_damping_z=c
            for ax in 'yz': setattr(q,f'use_limit_ang_{ax}',True);setattr(q,f'limit_ang_{ax}_lower',0);setattr(q,f'limit_ang_{ax}_upper',0)
    for o,r in O:                                                                                          # rolling start: carried along for a few steps, then let go with that speed
        o.rotation_mode='QUATERNION';l0=o.location.copy()
        rel=R.inverted()@(l0-o0)                                                                           # the way in: they turn into it, full speed at the moment they are let go
        for fr in range(1,HOLD+1):
            c_,ya=way(fr);Rk=Matrix.Rotation(ya,4,'Z');o.location=c_+Rk@rel;o.rotation_quaternion=(Rk@Matrix.Rotation(-d['v']*((fr-1)/FPS)/r if r else 0,4,'Y')).to_quaternion();o.keyframe_insert('location',frame=fr);o.keyframe_insert('rotation_quaternion',frame=fr)
        rb=o.rigid_body;rb.kinematic=True;rb.keyframe_insert('kinematic',frame=HOLD-1);rb.kinematic=False;rb.keyframe_insert('kinematic',frame=HOLD)
        for layer in o.animation_data.action.layers:
            for st in layer.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        for kp in fc.keyframe_points: kp.interpolation='CONSTANT' if 'kinematic' in fc.data_path else 'LINEAR'
    return B
CP=[(x,s*1.55,z) for s in (-1,1) for x,z in ((-4.2,.62),(-3.95,1.7),(-1.5,2.),(4.,2.),(4.25,.62))]+[(x,s*1.28,z) for s in (-1,1) for x,z in ((-.8,3.2),(3.55,3.2))]
TP=[(x,s*1.62,z) for s in (-1,1) for x,z in ((-4.05,.5),(-3.8,2.0),(-1.5,2.36),(3.8,2.3),(4.,.66))]+[(x,s*1.3,z) for s in (-1,1) for x,z in ((-.65,3.85),(1.05,3.85))]
car=vehicle('car',CS,CP,.95,.69,(-2.45,2.55),1.3,CAR,CAR['m']*60,CAR['m']*5);trk=vehicle('truck',TS,TP,1.15,.74,(-2.35,2.3),1.3,TRK,TRK['m']*60,TRK['m']*5)
# the railing, piece by piece, with joints that snap
road=sc.objects['road'];PX=list(range(-28,33,4));post={}
for x in PX: post[x]=body(f'post{x}',cube(.34,.34,3.3),(x,10.4,1.75),m=26,shape='BOX');joint('FIXED',road,post[x],(x,10.4,.1),brk=90)
for x in PX[:-1]:
    for z,h in ((3.35,.3),(2.3,.14),(1.3,.14)):
        b=body(f'bar{x}_{z}',cube(3.5,.2,h),(x+2,10.4,z),m=9 if h<.2 else 15,shape='BOX');[joint('FIXED',b,post[x+d],(x+d,10.4,z),brk=40) for d in (0,4)]
names=list(BODY);L=np.zeros((N,len(names),3));Q=np.zeros((N,len(names),4))
for f in range(1,N+1):
    sc.frame_set(f)
    if f==HOLD+int(BR['at']*FPS): trk.rigid_body.linear_damping=BR['k'];trk.rigid_body.angular_damping=.9                    # the truck driver stamps on the brake
    dg=bpy.context.evaluated_depsgraph_get()
    for i,n in enumerate(names): m=BODY[n].evaluated_get(dg).matrix_world;L[f-1,i]=m.translation;Q[f-1,i]=m.to_quaternion()
for f in range(1,N): s=np.sign((Q[f]*Q[f-1]).sum(-1,keepdims=True));s[s==0]=1;Q[f]*=s
# impact detection: when the speed jumps, and which corner of one is deepest inside the other
V=np.diff(L,axis=0)*FPS;ci,ti=names.index('car'),names.index('truck');J=np.linalg.norm(np.diff(V[:,ti],axis=0),axis=1);J[:HOLD+2]=0;hit=int(np.argmax(J>3))+1;hit=hit if J[hit-1]>3 else int(np.argmax(J))
def world(n,i,f,P,S,zc): return [Vector(L[f,i])+Quat(Q[f,i])@Vector((x*S,y*S,(z-zc)*S)) for x,y,z in P]
from mathutils import Quaternion as Quat
def near(f):
    """the middle of the touching places, by sampling the truck's nose against the car's side"""
    M=Matrix.Translation(L[f,ci])@Quat(Q[f,ci]).to_matrix().to_4x4();I=M.inverted();best=[]
    for y in np.linspace(-1.6,1.6,33):
        for z in np.linspace(.7,1.9,7):
            for x in (-4.05,-3.8): p=Vector(L[f,ti])+Quat(Q[f,ti])@Vector((x*TS,y*TS,(z-1.15)*TS));c=I@p/CS;dx=max(abs(c.x)-4.1,0);dy=max(abs(c.y)-1.55,0);best.append((math.hypot(dx,dy),p,c))
    best.sort(key=lambda b:b[0]);b=best[:12];return sum((x[1] for x in b),Vector())/12,sum((x[2] for x in b),Vector())/12
hp,hc=near(hit);snap=[];P0=L[0]
for i,n in enumerate(names):
    if n[:3] in('pos','bar'):
        d=np.linalg.norm(L[:,i]-P0[i],axis=1);k=np.argmax(d>.25);
        if d.max()>.25: snap.append((int(k),*L[k,i]))
hz=int(np.argmax(L[:,ci,2]<-43)) or N
m=(CAR['m'],TRK['m']);p=lambda f:m[0]*V[f,ci]+m[1]*V[f,ti]
print('impact at',round(hit/FPS,3),'s, place',[round(v,1) for v in hp],'on car',[round(v,2) for v in hc]);print('car speed before/after',V[hit-3,ci].round(1),V[min(hit+12,N-2),ci].round(1),'truck',V[hit-3,ti].round(1),V[hit+12,ti].round(1));print('push kept (before, after)',(p(hit-3)/1000).round(),(p(hit+12)/1000).round());print('railing pieces snapped',len(snap),'first',min(snap)[0]/FPS if snap else None,'water at',hz/FPS)
for f in range(0,N,24): print(round(f/FPS,2),'car',L[f,ci].round(1),[round(math.degrees(a)) for a in Quat(Q[f,ci]).to_euler()],'truck',L[f,ti].round(1),[round(math.degrees(a)) for a in Quat(Q[f,ti]).to_euler()])
over=next((f for f in range(N) if L[f,ci,2]<-3),None);e=[round(math.degrees(a)) for a in Quat(Q[over or -1,ci]).to_euler()]
print('RESULT',' '.join(sys.argv[1:]),'over at',over and over/FPS,'car xy',L[over or -1,ci,:2].round(1),'tilt',e,'truck ends',L[-1,ti].round(1),'hit',round(hit/FPS,2),'hc',[round(v,1) for v in hc],'snap',len(snap),'water',hz/FPS)
if os.environ.get('TRY'): sys.exit()
np.savez_compressed(HERE+'/crash.npz',names=np.array(names),L=L.astype(np.float32),Q=Q.astype(np.float32),hit=hit/FPS,hitp=np.array(hp),hitc=np.array(hc),snap=np.array(snap,np.float32).reshape(-1,4),water=hz/FPS,fps=FPS,zc=(.95,1.15),S=(CS,TS))
