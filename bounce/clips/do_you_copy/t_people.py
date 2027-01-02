"""python t_people.py OUT.jpg WxH SPP   Dad in his race suit, front and back, helmet on and off"""
from people import *
OUT,R_,P_=sys.argv[1:4];W,H=map(int,R_.split('x'));world('#8fa0cc',.45);box(0,0,-.05,120,120,.1,mat('#343b4e',.25),0);area((6,12,11),(0,0,3),900,'#fff1de',5);area((-9,8,7),(0,0,3),500,'#cfe0ff',5);area((0,-10,9),(0,0,3),700,'#bcd0ff',5)
a=racer_dad();a.pose(0,-4.6,0,0,yaw=-12,la=(8,7),ra=(8,7));a.face(smile=.7)
b=racer_dad();b.pose(0,0,0,0,yaw=168,la=(4,7),ra=(4,7));b.face(smile=.7)
c=racer_dad(helm=False);c.pose(0,4.6,0,0,yaw=12,la=(4,7),ra=(62,14));c.face(smile=.9)
setup(W,H,int(P_));texture_all();V=((-4.2,9,5.6),(-4.6,0,4.75),60) if len(sys.argv)>4 else ((0,24,5.2),(0,0,3.3),40);shoot(*V,fstop=22);sc.render.filepath=OUT;bpy.ops.render.render(write_still=True)
