"""python draw.py OUTDIR WxH SAMPLES SHOT[:frame,frame]   draws pictures of a shot (24 a second, numbers count inside the shot)"""
from film import *
import build_shots as B
OUT=sys.argv[1];W,H=map(int,sys.argv[2].split('x'));spp=int(sys.argv[3]);sid,_,fr=sys.argv[4].partition(':');os.makedirs(OUT,exist_ok=True)
anim,people=B.BUILD[sid]();setup(W,H,spp);n=round(S.LEN[sid]*24);fr=[int(v) for v in fr.split(',')] if fr else S.frames(sid)
for k in fr:
    f=f'{OUT}/{sid}_{k:03d}.jpg';t=k/24;anim(t);bpy.context.view_layer.update();P={}
    for nm,w in people.items():
        M=w.r['parts']['Head'].matrix_world;P[nm]=[list(WCV(sc,CO,M@Vector(v)))[:2] for v in ((0,0,w.top),(0,0,0))]
    json.dump(P,open(f[:-3]+'json','w'))
    if os.path.exists(f) and os.path.getsize(f)>1000: continue
    sc.render.filepath=f[:-4]+'.part.jpg';bpy.ops.render.render(write_still=True);os.replace(f[:-4]+'.part.jpg',f)
