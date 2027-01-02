"""python t_track.py OUT.jpg WxH SPP VIEW   the track on its own"""
from track import *
OUT,R_,P_,VW=sys.argv[1:5];W,H=map(int,R_.split('x'));go=circuit();go(1.);rn=Drizzle(-20,20,-14,24);rn.at(1.,-120,0)
for k,x,y in (('dad',-128,-2),('green',-226,-6),('black',-212,2),('orange',-106,5),('purple',-90,-3)): g,_,_=racer(k);g.scale=(2.3,)*3;g.location=(x,y,0)
sm=Smoke((16,12,8),fire=0);sm.at((-98,2,2.5),(15,11,8),.55)
f=Smoke(c='#4a4650');f.at((-142,-8,6),(13,11,14),1.6,18.)
setup(W,H,int(P_));c=sc.cycles;c.max_bounces=6;c.transparent_max_bounces=12;c.volume_biased=True;c.volume_max_steps=64;c.volume_step_rate=3;texture_all()
V=dict(c=((-232,24,5.5),(-232,-20,8.5),22),d=((-262,15,4),(-205,-14,8),24),a=((-152,11,3.4),(-112,-4,3.2),26),b=((-120,13,2.2),(-122,-16,9),24))[VW];shoot(*V,fstop=14);sc.render.filepath=OUT;import time;t=time.time();bpy.ops.render.render(write_still=True);print('TIME',round(time.time()-t,1),len(sc.objects))
