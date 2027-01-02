from cast import *
OUT,R_,P_=sys.argv[1:4];W,H=map(int,R_.split('x'));world('#8fa0cc',.45);box(0,0,-.05,120,120,.1,mat('#343b4e',.25),0);area((6,12,11),(0,0,3),900,'#fff1de',5);area((-9,8,7),(0,0,3),600,'#cfe0ff',5)
a=team_mom();a.pose(0,-9,0,0,yaw=-8,la=(5,6),ra=(5,6));a.face(smile=.7)
b=milo();b.pose(0,-5.4,.6,0,yaw=6);b.face(smile=.8)
c=crew(0);c.pose(0,-1.6,0,0,la=(50,-16),ra=(62,-20));c.face(smile=.1,sad=.5);e=extinguisher();c.hold(e,'Right Arm',(-.1,.2,-1.05),(-62,0,0))
d=crew(1);d.pose(0,2.6,0,0,la=(5,6),ra=(5,6));d.face(smile=0,sad=1)
f=crew(2);f.pose(0,6.4,0,0,yaw=150,la=(5,6),ra=(5,6))
g=racer_dad(1.);soot_suit(g);g.pose(0,10.2,0,0,yaw=8,la=(5,6),ra=(5,6));g.face(smile=.3,sad=1,open_=.55);[setattr(o,'hide_render',False) for o in g.helm[2].children]
setup(W,H,int(P_));texture_all();shoot((0,30,5),(.4,0,3.1),31,fstop=22);sc.render.filepath=OUT;bpy.ops.render.render(write_still=True)
