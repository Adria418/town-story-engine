from scenes import *
night_sky();city(-200,-200,200,0);water(0);boat();area((-20,30,20),(0,0,4),9000,'#ffe2bd',6);area((16,-14,14),(0,0,4),4000,'#8fb0ff',4);setup(900,640,10);texture_all();shoot((-26,33,13),(.5,0,5.5),32,fstop=16);sc.render.filepath='/dev/shm/kl/b.jpg';bpy.ops.render.render(write_still=True)
