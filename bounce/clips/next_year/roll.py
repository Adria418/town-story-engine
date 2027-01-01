"""python roll.py OUTDIR WxH SPP SHOT[:frame,frame]   draws the pictures of one shot of the cut; skips those already drawn"""
import cut as X
from cut import *
OUT,R_,P_,a=sys.argv[1:5];W,H=map(int,R_.split('x'));sid,_,fr=a.partition(':');os.makedirs(OUT,exist_ok=True);fr=[int(v) for v in fr.split(',')] if fr else X.shots(sid)
fr=[k for k in fr if not os.path.exists(f'{OUT}/{sid}_{k:03d}.jpg')]
if fr:
    go,P=SHOT[sid]();share();setup(W,H,int(P_));c=sc.cycles;c.max_bounces=6;c.transparent_max_bounces=16;N=NF[sid]-1;one=False
    for k in fr:
        t=k/24;go(t,k/N);b=t+(2.3 if sid=='5d' else .55 if sid=='6b' else 0);bits(t if sid[0]=='3' or sid=='4a' else b);sea(b);waves(b+3)
        if not one: texture_all();one=True
        upd();json.dump({n:[list(WCV(sc,CO,w.r['parts']['Head'].matrix_world@Vector(v)))[:2] for v in ((0,0,w.top),(0,0,0))] for n,w in P.items()},open(f'{OUT}/{sid}_{k:03d}.json','w'));f=f'{OUT}/{sid}_{k:03d}.part.jpg';sc.render.filepath=f;bpy.ops.render.render(write_still=True);os.replace(f,f'{OUT}/{sid}_{k:03d}.jpg')
