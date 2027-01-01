"""python still.py OUT WxH SPP shot[:seconds]   one picture of a shot"""
from scenes import *
OUT=sys.argv[1];W,H=map(int,sys.argv[2].split('x'));sid,_,t=sys.argv[4].partition(':');t=float(t or 1.);os.makedirs(OUT,exist_ok=True)
go,P=BUILD[sid]();share();setup(W,H,int(sys.argv[3]));c=sc.cycles;c.max_bounces=6;c.transparent_max_bounces=16;go(t);bits(t);sea(t);waves(t+3);texture_all();bpy.context.view_layer.update()
J={n:[list(WCV(sc,CO,w.r['parts']['Head'].matrix_world@Vector(v)))[:2] for v in ((0,0,w.top),(0,0,0))] for n,w in P.items()};json.dump(J,open(f'{OUT}/{sid}.json','w'))
sc.render.filepath=f'{OUT}/{sid}.jpg';bpy.ops.render.render(write_still=True)
