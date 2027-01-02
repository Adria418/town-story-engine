"""python t_car.py OUT.jpg WxH SPP view [look]   pictures of the race cars on a studio floor"""
from places import *
OUT,R_,P_,VW=sys.argv[1:5];LK=sys.argv[5] if len(sys.argv)>5 else 'dad';W,H=map(int,R_.split('x'))
world('#8fa0cc',.42);fl=box(0,0,-.05,120,120,.1,mat('#343b4e',.16),0)
area((-7,-9,10),(0,0,1),520,'#fff1de',7).visible_glossy=False;area((9,8,7),(0,0,1),380,'#cfe0ff',7).visible_glossy=False;area((-12,2,5),(0,0,1),260,'#bcd0ff',5).visible_glossy=False
for y,w_ in ((-5.2,.5),(-1.2,.35),(1.2,.35),(5.2,.5)): box(0,y,9.5,26,w_,.1,emit('#ffffff',9.),0)                     # long studio tubes that show up in the clear coat
V=dict(hero=((-10.2,-8.4,4.4),(-.1,0,.92),37),side=((-.1,-16,1.5),(-.1,0,1.2),39),front=((-15,-.6,2.4),(0,0,1.15),44),back=((9.8,8.2,4.6),(0,0,1.0),36),pack=((-27,-20,11.5),(5.4,.2,.2),41))
if VW=='pack':
    for (x,y),k in zip(((-4.2,-2.4),(0.6,3.0),(5.4,-3.0),(10.2,2.4),(15.,-3.6),(19.8,1.8)),LV.LOOKS): racer(k,beams=False)[0].location=(x,y,0)
    fl.scale=(1,1,1)
else: racer(LK,beams=False)
setup(W,H,int(P_));sc.cycles.max_bounces=7;sc.cycles.transparent_max_bounces=14;texture_all();l,a,f=V[VW];shoot(l,a,f,fstop=22);sc.render.filepath=OUT;bpy.ops.render.render(write_still=True)
