"""python roll.py OUTDIR WxH SPP SHOT[:frame,frame]   draws the pictures of one shot of the film; skips those already drawn"""
import time;T0=time.time()
import reel as X
from reel import *
from bpy_extras.object_utils import world_to_camera_view as WCV
OUT,R_,P_,a=sys.argv[1:5];W,H=map(int,R_.split('x'));sid,_,fr=a.partition(':');os.makedirs(OUT,exist_ok=True);fr=[int(v) for v in fr.split(',')] if fr else X.shots(sid)
fr=[k for k in fr if not os.path.exists(f'{OUT}/{sid}_{k:03d}.jpg')]
if fr:
    go,P=SHOT[sid]();setup(W,H,int(P_));c=sc.cycles;c.max_bounces=6;c.transparent_max_bounces=14;c.volume_biased=True;c.volume_max_steps=64;c.volume_step_rate=3;sc.render.use_motion_blur=True;sc.render.motion_blur_shutter=.5;sc.render.motion_blur_position='CENTER';sc.view_settings.exposure=.55;N=NF[sid]-1;one=False;T1=time.time()
    for k in fr:
        blur(lambda s:go(max(0,s),min(1.1,max(-.05,s*24/N))),k/24,1/24)
        if not one: texture_all();one=True
        upd();json.dump({n:[list(WCV(sc,CO,w.r['parts']['Head'].matrix_world@Vector(v)))[:2] for v in ((0,0,w.top),(0,0,0))] for n,w in P.items()},open(f'{OUT}/{sid}_{k:03d}.json','w'));f=f'{OUT}/{sid}_{k:03d}.part.jpg';sc.render.filepath=f;bpy.ops.render.render(write_still=True);os.replace(f,f'{OUT}/{sid}_{k:03d}.jpg')
    print('TIME',sid,'build',round(T1-T0),'each',round((time.time()-T1)/len(fr),1))
