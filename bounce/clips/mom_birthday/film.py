"""SAVE ME A SEAT.  python draw.py OUTDIR WxH SAMPLES SHOT[:frames] ...   draws pictures of a shot (24 a second; numbers count inside the shot)"""
import sys,os,math,json
from sets import *
import faces,doctor_mom as DM
from bpy_extras.object_utils import world_to_camera_view as WCV
import shots as S
TMP='/dev/shm/kl/face/';os.makedirs(TMP,exist_ok=True);q=math.radians
def K(t,*ks):
    """value at time t from (time,value) keys, soft in and out"""
    if t<=ks[0][0]: return ks[0][1]
    for (a,u),(b,v) in zip(ks,ks[1:]):
        if t<=b:
            e=(t-a)/(b-a);e=e*e*(3-2*e);return tuple(x+(y-x)*e for x,y in zip(u,v)) if isinstance(u,tuple) else u+(v-u)*e
    return ks[-1][1]
class Who:
    def __init__(s,av,size,kind='classic',seed=0):
        s.r=r=RI.import_avatar(E+'assets/avatars_classic/'+av,av);s.size=size;s.kind=kind;s.seed=seed;r['root'].scale=(size,)*3;r['root'].rotation_mode='XYZ';s.img={};s.tex=[]
        for j in r['joints'].values(): j.rotation_mode='XZY'
        r['joints']['Head'].rotation_mode='XYZ';r['joints']['Torso'].rotation_mode='XYZ'
        for o in r['collection'].objects:
            for ms in getattr(o,'material_slots',[]):
                b=ms.material.node_tree.nodes.get('Principled BSDF')
                if b and 'acc' not in ms.material.name: b.inputs['Roughness'].default_value=.3;b.inputs['Coat Weight'].default_value=.45;b.inputs['Coat Roughness'].default_value=.14
                if o.name.endswith('_Head'): s.tex=[n for n in ms.material.node_tree.nodes if n.type=='TEX_IMAGE']
        s.top=max((o.matrix_local@v.co).z if o.parent==r['parts']['Head'] else v.co.z for o in r['collection'].objects if o.type=='MESH' and (o.name.endswith('_Head') or o.parent==r['parts']['Head']) for v in o.data.vertices)
    def face(s,**k):
        k={a:round(float(v),2) for a,v in k.items() if v is not None};key=s.kind+'_'+'_'.join(f'{a}{v}' for a,v in sorted(k.items()));f=TMP+key+'.png'
        if key not in s.img:
            if not os.path.exists(f):
                g=f+f'.{os.getpid()}.png';DM.face(g,**k) if s.kind=='mom' else faces.look(g,s.kind,**k);os.replace(g,f)
            s.img[key]=bpy.data.images.load(f)
        for n in s.tex: n.image=s.img[key]
    def pose(s,t,x=0,y=0,z=0,yaw=0,lean=0,roll=0,la=(0,2),ra=(0,2),head=(0,0,0),ll=0,rl=0,calm=1.):
        J=s.r['joints'];b=math.sin(t*2.1+s.seed*1.7)*calm;c=math.sin(t*1.3+s.seed*2.9)*calm;s.r['root'].location=(x,y,z);s.r['root'].rotation_euler=(0,0,q(yaw))
        J['Torso'].location.z=3+.012*b;J['Torso'].rotation_euler=(q(-lean),q(roll+.3*c),0);J['Left Arm'].rotation_euler=(q(la[0]+.9*b),q(la[1]),0);J['Right Arm'].rotation_euler=(q(ra[0]+.9*b),q(-ra[1]),0)
        J['Left Leg'].rotation_euler=(q(ll)+q(lean),0,0);J['Right Leg'].rotation_euler=(q(rl)+q(lean),0,0);J['Head'].rotation_euler=(q(head[0]+.8*c),q(head[1]+.6*b),q(head[2]+.9*c))
    def walk(s,t,rate,amp,**k):
        a=math.sin(t*rate*math.pi*2)*amp;k['z']=k.get('z',0)+abs(math.cos(t*rate*math.pi*2))*.10*s.size*amp/35;s.pose(t,ll=a,rl=-a,**k)
    def hold(s,g,part='Torso',at=(0,0,0),rot=(0,0,0)):
        g.parent=s.r['parts'][part];g.location=at;g.rotation_euler=tuple(q(v) for v in rot);g.scale=(1/s.size,)*3
def blink(t,*at): return min([1.]+[abs(t-a)/.09 if abs(t-a)<.09 else 1. for a in at])
def eye(t,*at): v=blink(t,*at);return 1. if v>=.75 else (.55 if v>.35 else .1)
cam=bpy.data.cameras.new('cam');CO=bpy.data.objects.new('cam',cam);sc.collection.objects.link(CO);sc.camera=CO;cam.sensor_fit='HORIZONTAL';cam.sensor_width=24;cam.dof.use_dof=True
def shoot(loc,aim,lens,roll=0,fstop=.9,focus=None):
    a=Vector(aim);CO.location=loc;CO.rotation_euler=(a-CO.location).to_track_quat('-Z','Y').to_euler();CO.rotation_euler.rotate_axis('Z',q(roll));cam.lens=lens;f=Vector(focus) if focus else a;cam.dof.focus_distance=(f-CO.location).length;cam.dof.aperture_fstop=fstop
def setup(W,H,spp):
    r=sc.render;r.engine='CYCLES';r.resolution_x,r.resolution_y=W,H;r.use_persistent_data=True;r.threads_mode='FIXED';r.threads=int(os.environ.get('TH','2'));c=sc.cycles;c.samples=spp;c.use_denoising=True;c.use_adaptive_sampling=True;c.adaptive_threshold=.02;c.max_bounces=5;c.diffuse_bounces=3;c.glossy_bounces=2;c.transmission_bounces=2;c.sample_clamp_indirect=4
    sc.view_settings.view_transform='Standard';r.image_settings.file_format='JPEG';r.image_settings.quality=95
