"""python clip.py SHOT SECONDS WxH SPP OUTDIR part/parts   moving test of one shot, 24 pictures a second"""
from scenes import *
sid,S_,R_,P_,OUT,pt=sys.argv[1:7];k,n=map(int,pt.split('/'));W,H=map(int,R_.split('x'));os.makedirs(OUT,exist_ok=True);N=round(float(S_)*24);go,P=BUILD[sid]();share();setup(W,H,int(P_));c=sc.cycles;c.max_bounces=5;c.transparent_max_bounces=12;done=False
for f in range(k+int(os.environ.get('FROM','0')),N,n):
    t=f/24;go(t);bits(t);sea(t);waves(t+3)
    if not done: texture_all();done=True
    bpy.context.view_layer.update();json.dump({a:[list(WCV(sc,CO,w.r['parts']['Head'].matrix_world@Vector(v)))[:2] for v in ((0,0,w.top),(0,0,0))] for a,w in P.items()},open(f'{OUT}/{sid}_{f:04d}.json','w'));sc.render.filepath=f'{OUT}/{sid}_{f:04d}.jpg';bpy.ops.render.render(write_still=True)
