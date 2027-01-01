import sys;sys.path.append('/home/user/cocajolaoffical/town-story-engine/bounce/clips/mom_birthday')
sys.path.append('bounce/clips/next_year');from places import *
box(0,0,-.05,60,60,.1,mat('#5a6484',.5),0);box(0,-6,8,60,.2,20,mat('#26355e',.8),0);area((5,8,9),(0,0,3),900,'#ffe7c8',3);area((-7,6,6),(0,0,3),350,'#b9cbff',5);world('#8a9fd8',.35)
a=worn(cloth(Who('dad_work',1.08,'classic')));b=worn(cloth(Who('dad_work',1.08,'classic')));c=Who('noob',.72,'milo',1)
a.pose(0,2.6,0,yaw=8,la=(0,6),ra=(0,6));a.face(smile=.7);b.pose(0,-3.,0,yaw=165);b.face(smile=.5);c.pose(0,-.2,1.,yaw=0);c.face(smile=.8)
for p in (a,b,c): print(p.kind,p.top,[ (k,tuple(round(x,2) for x in v.dimensions)) for k,v in p.r['parts'].items()])
setup(1100,800,16);shoot((0,15,5.4),(0,0,5.0),60,fstop=8);sc.render.filepath='/dev/shm/kl/v.jpg';bpy.ops.render.render(write_still=True)
