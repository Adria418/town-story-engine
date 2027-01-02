"""python shots.py OUTDIR WxH SPP SHOT[:frame,frame,...]   the crash test clip: four shots, 24 pictures a second"""
from flip import *
def common(X): mark(X.g,CO,*X.w,*X.dad.r['joints'].values(),*[o for o in X.sh],*X.wires)
# shot: how long (s), and how film time turns into crash time
TL=dict(A=(1.75,lambda u:.06+1.20*u),E=(1.75,lambda u:.22+1.50*u),B=(2.0,lambda u:1.72+1.10*u),C=(1.75,lambda u:2.55+1.55*u),D=(3.0,lambda u:4.14+2.3*u))
NF={k:round(v[0]*24) for k,v in TL.items()};ORDER='AEBCD';BOOM=4.42
def sA():
    """bolted to the dashboard, looking back at Dad: he stays still in the picture and the world spins round the windows"""
    go=circuit();X=Flip();common(X)
    def f(T,u): t=TL['A'][1](u);X.at(t);go(t);X.p['net'].hide_render=True;X.cam(t,(-.64+.05*u,.42-.04*u,1.90),(.74,-.60,1.68),17.5+1.5*u,roll=2-4*u,fstop=5)
    return f
def sE():
    """outside, the cameraman's car just ahead of it: the full tumble at real speed, bits flying off, the others braking and swerving"""
    go=circuit();X=Flip(1.);common(X);T_=Trail((.80,1.17,1.60),.20);db=Debris([(.80,12,16,14,1.1),(1.17,26,22,18,1.3),(1.60,16,18,15,1.1)]);rn=Drizzle(-26,18,-12,12,1500);kl=area((0,0,0),(0,0,-1),30000,'#dfe8ff',8);kl.visible_glossy=False;RV=[(racer(k),x,y,dx,dy) for k,x,y,dx,dy in (('orange',30,-9,16,-3),('green',40,8,20,2),('purple',56,-3,18,-5))]
    for (g,w,_),*_ in RV: g.scale=(C,)*3;mark(g,*w)
    def f(T,u):
        t=TL['E'][1](u);X.at(t);go(t);p=Vector(lerp(D['L'],t).tolist());T_.at(t);db.at(t);s,ro=shaky(t,1.1)
        for (g,w,_),x,y,dx,dy in RV:
            g.location=(p.x+x+dx*u,y+dy*ez(cl(u)),0);g.rotation_euler=(0,0,q(-dy*5*math.sin(PI*cl(u))))
            for w_ in w: w_.rotation_euler=(0,-36*t,0)
        kl.location=(p.x-26,11,17);kl.rotation_euler=(p-kl.location).to_track_quat('-Z','Y').to_euler();look_(Vector((p.x-31+3*u,10.5-3*u,3.2))+s,Vector((p.x+1,p.y*.8,p.z*.72+.9))+s*.6,24.5+2*u,roll=-4+6*u+ro,fstop=7,focus=p);rn.at(t,p.x-14,0)
    return f
def sB():
    """outside, low beside another race car's front wheel: Dad's car turns over in slow motion in front of us"""
    go=circuit();X=Flip(1.);common(X);g,w,_=racer('green');g.scale=(C,)*3;mark(g,*w);rn=Drizzle(-26,8,-12,12,1500);T_=Trail((1.60,1.90,2.68),.045);db=Debris([(1.17,14,16,16,1.2),(1.60,22,20,17,1.2),(1.90,16,18,15,1.1),(2.68,26,20,15,1.2)]);fl=area((0,0,0),(0,0,-1),30000,'#dfe8ff',8);fl.visible_glossy=False
    def f(T,u):
        t=TL['B'][1](u);X.at(t);go(t);p=Vector(lerp(D['L'],t).tolist());cx=p.x+47-4*u;yaw=q(5*u);g.location=(cx,3.9,0);g.rotation_euler=(0,0,-yaw);T_.at(t);db.at(t);s,ro=shaky(t,.35)
        for w_ in w: w_.rotation_euler=(0,-38*t,0)
        M=Matrix.Translation(g.location)@Matrix.Rotation(-yaw,4,'Z');c=M@Vector((.15*C,-2.42*C,.62*C));look_(c+s,Vector((p.x,p.y+.6,p.z*.55+1.5))+s,33+4*u,roll=3-3*u+ro,fstop=7,focus=p);rn.at(t,c.x,c.y);fl.location=(p.x+22,10,15);fl.rotation_euler=(p-fl.location).to_track_quat('-Z','Y').to_euler()
    return f
def sC():
    """back inside, from behind his shoulder side: the roof hits the road, the glass bursts, everything floats, and the car slides on its roof"""
    go=circuit();X=Flip();common(X)
    def f(T,u): t=TL['C'][1](u);X.at(t);go(t);X.p['net'].hide_render=True;X.cam(t,(-.60,.36,1.74),(.74,-.60,1.68),18+2*u,roll=-3+2*u,fstop=4.5)
    return f
def sD():
    """outside: it slides to a stop on its roof, and the engine goes up. Fire you can see into, thick smoke that keeps growing, pieces raining down, everything lit orange"""
    go=circuit();X=Flip();common(X);rn=Drizzle(-24,24,-12,16,800);B=BOOM;sl=area((0,0,0),(0,0,-1),90000,'#d5defa',12);sl.visible_glossy=False;F=[Smoke(c='#3a3438',seed=1,scale=.30),Smoke(c='#3a3438',seed=5,scale=.42)];SM=[Smoke(c=c,seed=i,scale=s_) for i,(c,s_) in enumerate((('#70707c',.24),('#5a5a66',.20),('#8a8a96',.27)))];db=Debris([(2.68,12,14,10,1.1),(B,64,34,34,1.3)],7);sp=Bits(420,lambda i,t,R:(0,0,-90,0),'spark',5);kl=area((0,0,0),(0,0,-1),22000,'#dfe8ff',8);kl.visible_glossy=False;L3=[point((0,0,0),1,c,s_) for c,s_ in (('#ff8a2e',2.5),('#ff6a1c',4.),('#ffc06a',1.5))]
    for l in L3: l.visible_glossy=True
    p0=lerp(D['L'],B);e0=Vector(p0.tolist())+frame(B)[1]@Vector((-2.4*C,0,0))
    def f(T,u):
        t=TL['D'][1](u);X.at(t);go(t);p=Vector(lerp(D['L'],t).tolist());r=max(0,t-B);on=t>B;e=e0+Vector((p.x-float(p0[0]),0,0));k=1-math.exp(-r*7);z=lambda v,a:tuple(max(.01,x*a) for x in v)
        F[0].at((e.x,e.y,2.2+4.6*k+2.4*r),z((19,16,18),k),2.2,70*math.exp(-r*1.25)*on,(0,0,-t*1.7));F[1].at((e.x+1.5,e.y+.5,1.6+1.3*k),z((12,10,7.5),k),1.0,46*(.45+.55*math.exp(-r))*on,(2,0,-t*3.1))             # the ball, then the fire that stays
        g=1-math.exp(-r*1.5)
        SM[0].at((e.x+1,e.y-1,5+9*g+2.4*r),z((21,18,19),g*(r>.05)),2.2*cl(r*4),7*math.exp(-r*3.2),(1,2,-t*.9));SM[1].at((e.x+6,e.y-3,9+12*g+3*r),z((25,20,23),g*cl(r*2)),1.7,0,(5,1,-t*.7));SM[2].at((e.x-4,e.y+1,1.6+1.5*g),z((27,20,6.5),g),.55,0,(3,4,-t*.5))           # thick smoke, always growing and rising
        fk=1+.16*math.sin(t*57)+.10*math.sin(t*91+1);en=(75000*math.exp(-r*2.)+15000)*fk if on else 300
        for l,v,a in zip(L3,((0,3.5,5),(0,-1,13),(-5,5,3)),(1.,.9,.35)): l.location=e+Vector(v)-Vector((0,0,e.z));l.data.energy=en*a
        def sk(i,tt,R):
            b=tt-B-R.uniform(0,.06)-(R.uniform(0,1.6) if i%3==0 else 0)
            if b<0 or b>R.uniform(.5,1.5): return 0,0,-90,0
            th=R.uniform(0,6.28);v=R.uniform(8,36)*(.35 if i%3==0 else 1);return e.x+math.cos(th)*v*b,e.y+math.sin(th)*v*b*.7,1.5+R.uniform(8,32)*b-15*b*b,.075*R.uniform(.5,1.4)
        sp.fn=sk;sp.at(t);db.at(t);s,ro=shaky(t,1.,B);sl.location=(p.x-38,10,24);sl.rotation_euler=(e+Vector((3,-2,12))-sl.location).to_track_quat('-Z','Y').to_euler();kl.location=(p.x-24,12,16);kl.rotation_euler=(p-kl.location).to_track_quat('-Z','Y').to_euler()
        look_(Vector((p.x-33-3*k+3*u,10.5,4.0+.8*k))+s,Vector((p.x-1.0,p.y,3.4+3.6*ez(cl(r*1.1))))+s*.7,25+3*u,roll=-2+3*u+ro,fstop=9,focus=p);rn.at(t,p.x-16,p.y+5)
    return f
SHOT=dict(A=sA,E=sE,B=sB,C=sC,D=sD)
if __name__=='__main__':
    OUT,R_,P_,a=sys.argv[1:5];W,H=map(int,R_.split('x'));sid,_,fr=a.partition(':');os.makedirs(OUT,exist_ok=True);fr=[int(v) for v in fr.split(',')] if fr else list(range(NF[sid]));fr=[k for k in fr if not os.path.exists(f'{OUT}/{sid}_{k:03d}.jpg')]
    if fr:
        import time;T0=time.time();go=SHOT[sid]();setup(W,H,int(P_));c=sc.cycles;c.max_bounces=6;c.transparent_max_bounces=14;c.volume_biased=True;c.volume_max_steps=64;c.volume_step_rate=3;sc.render.use_motion_blur=True;sc.render.motion_blur_shutter=.5;sc.render.motion_blur_position='CENTER'
        sc.view_settings.exposure=.55;texture_all();T1=time.time()
        for k in fr:
            fn=lambda s:go(s,min(1.2,max(-.1,s*24/(NF[sid]-1))));blur(fn,k/24,1/24*float(os.environ.get('SM','1')));f=f'{OUT}/{sid}_{k:03d}.part.jpg';sc.render.filepath=f;bpy.ops.render.render(write_still=True);os.replace(f,f'{OUT}/{sid}_{k:03d}.jpg')
        print('TIME build',round(T1-T0),'each',round((time.time()-T1)/len(fr),1))
