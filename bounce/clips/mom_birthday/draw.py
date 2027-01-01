"""python draw.py OUTDIR WxH SAMPLES SHOT[:frame,frame]   draws pictures of a shot (24 a second, numbers count inside the shot)"""
from film import *
import sets as ST,build_shots as B
OUT=sys.argv[1];W,H=map(int,sys.argv[2].split('x'));spp=int(sys.argv[3]);sid,_,fr=sys.argv[4].partition(':');os.makedirs(OUT,exist_ok=True)
anim,people=B.BUILD[sid]();setup(W,H,spp);
if sid in('8a','8b','8c'): sc.cycles.max_bounces=8;sc.cycles.glossy_bounces=4;sc.cycles.transmission_bounces=4      # deeper ray tracing: wet road, paint and glass mirror each other
sc.render.use_motion_blur=sid in S.MBLUR;sc.render.motion_blur_shutter=.75 if sid=='8b' else .5;fr=[int(v) for v in fr.split(',')] if fr else S.frames(sid);storm=B.Storm()
for k in fr:
    f=f'{OUT}/{sid}_{k:03d}.jpg';t=k/24;sc.frame_set(k);anim(t);storm.at(S.flash(sid,t))
    if getattr(ST,'WIN',None): ST.WIN.at(t+S.START[sid]/24)
    bpy.context.view_layer.update();P={}
    for nm,w in people.items():
        M=w.r['parts']['Head'].matrix_world;P[nm]=[list(WCV(sc,CO,M@Vector(v)))[:2] for v in ((0,0,w.top),(0,0,0))]
    if ST.LAMPS: P['_lamps']=[list(WCV(sc,CO,g.matrix_world@v))[:2] for g,v in ST.LAMPS]+[[abs(WCV(sc,CO,g.matrix_world@(v+Vector((0,0,.5)))).y-WCV(sc,CO,g.matrix_world@v).y),0] for g,v in ST.LAMPS[:1]]
    json.dump(P,open(f[:-3]+'json','w'))
    if os.path.exists(f) and os.path.getsize(f)>1000: continue
    sc.render.filepath=f[:-4]+'.part.jpg';bpy.ops.render.render(write_still=True);os.replace(f[:-4]+'.part.jpg',f)
