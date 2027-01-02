"""The hit, seen from above, as real physics: two solid heavy cars on wet road. The orange one is already spinning across the track, Dad brakes and steers, his front corner slams into it, metal crumples,
both are thrown round and slide on their tyres.   python hit_sim.py search SEED SECONDS | python hit_sim.py (writes hit.npz)"""
import numpy as np,math,sys,time,json,os
HL,HW=9.7,4.15;I=(4*HL*HL+4*HW*HW)/12;G=38.;FPS=240;H=os.path.dirname(os.path.abspath(__file__))
OUT=[(-HL,-HW*.72),(-HL,0),(-HL,HW*.72),(-HL*.9,-HW),(-HL*.9,HW),(0,-HW),(0,HW),(HL*.5,-HW),(HL*.5,HW),(-HL*.5,-HW),(-HL*.5,HW),(HL,-HW),(HL,HW),(HL,0)]
WH=[(-2.75*2.3,-1.8*2.3),(-2.75*2.3,1.8*2.3),(2.45*2.3,-1.8*2.3),(2.45*2.3,1.8*2.3)]
def run(y0,yo,a0,wo,vo,gap,steer,T=1.75,dt=1/1200,v0=116.):
    # x, y, turn, vx, vy, spin
    A=[0.,y0,0.,-v0,0.,0.];B=[-gap,yo,math.radians(a0),-vo,0.,wo];LA,LB,C_=[],[],[];pen=0;K=900.;CD=14.;ev=int(1/dt/FPS);th=None
    for n in range(int(T/dt)):
        if n%ev==0: LA.append(A[:]);LB.append(B[:])
        t=n*dt;F=[[0,0,0],[0,0,0]];hitp=None
        for i,S in enumerate((A,B)):
            c,s=math.cos(S[2]),math.sin(S[2]);free=(i==0 and th is None)
            for wx,wy in WH:
                rx,ry=c*wx-s*wy,s*wx+c*wy;ux,uy=S[3]-S[5]*ry,S[4]+S[5]*rx
                if free:                                                          # Dad's tyres still grip: braking and steering
                    d=(math.radians(steer)*min(1,max(0,(t-.10)/.22)) if wx<0 else 0)+S[2];fx,fy=-math.cos(d),-math.sin(d);lat=-ux*fy+uy*fx;la=max(-1,min(1,lat/5))*9.5;br=3. if t>.1 else 0;f=(fy*la-fx*br,-fx*la-fy*br)
                else:
                    sp=math.hypot(ux,uy)+1e-6;cs=abs(ux*c+uy*s)/sp;m=(3.2*cs+7.2*(1-cs))*min(1,sp/3);f=(-ux/sp*m,-uy/sp*m)        # rolling is easy, sliding sideways burns speed
                F[i][0]+=f[0];F[i][1]+=f[1];F[i][2]+=rx*f[1]-ry*f[0]
        if abs(A[0]-B[0])<2.2*HL and abs(A[1]-B[1])<2.2*HL:
            for (P,Q,ip) in ((A,B,0),(B,A,1)):
                c,s=math.cos(P[2]),math.sin(P[2]);C,S_=math.cos(Q[2]),math.sin(Q[2])
                for ox,oy in OUT:
                    wx,wy=P[0]+c*ox-s*oy,P[1]+s*ox+c*oy;dx,dy=wx-Q[0],wy-Q[1];lx,ly=C*dx+S_*dy,-S_*dx+C*dy;px,py=HL-abs(lx),HW-abs(ly)
                    if px<=0 or py<=0: continue
                    if px<py: d=px;nx,ny=(1 if lx>0 else -1)*C,(1 if lx>0 else -1)*S_
                    else: d=py;nx,ny=(1 if ly>0 else -1)*-S_,(1 if ly>0 else -1)*C
                    r1=(wx-P[0],wy-P[1]);r2=(dx,dy);v=(P[3]-P[5]*r1[1]-Q[3]+Q[5]*r2[1],P[4]+P[5]*r1[0]-Q[4]-Q[5]*r2[0]);vn=v[0]*nx+v[1]*ny;fn=max(0,K*d*(1. if vn<0 else .16)-CD*vn*(d>0));vt=-v[0]*ny+v[1]*nx;ft=-max(-1,min(1,vt/4))*.35*fn;fx,fy=fn*nx-ft*ny,fn*ny+ft*nx;pen=max(pen,d)
                    F[ip][0]+=fx;F[ip][1]+=fy;F[ip][2]+=r1[0]*fy-r1[1]*fx;F[1-ip][0]-=fx;F[1-ip][1]-=fy;F[1-ip][2]-=r2[0]*fy-r2[1]*fx
                    if th is None: th=t
                    C_.append((t,wx,wy,fn,ip))
        for S,f in ((A,F[0]),(B,F[1])): S[3]+=f[0]*dt;S[4]+=f[1]*dt;S[5]+=f[2]/I*dt;S[0]+=S[3]*dt;S[1]+=S[4]*dt;S[2]+=S[5]*dt
    return np.array(LA),np.array(LB),C_,pen,th
if __name__=='__main__':
    if sys.argv[1:2]==['search']:
        R=np.random.RandomState(int(sys.argv[2]));t0=time.time();best=[];n=0
        while time.time()-t0<float(sys.argv[3]):
            k=dict(y0=0.,yo=R.uniform(-12,2),a0=R.uniform(0,360),wo=R.uniform(1.5,5.),vo=R.uniform(44,70),gap=R.uniform(36,66),steer=R.uniform(-9,9));k={a:round(float(b),3) for a,b in k.items()};A,B,C_,pen,th=run(**k,T=1.9);n+=1
            if th is None or not .50<th<.76: continue
            c0=C_[0];a=A[min(len(A)-1,int(c0[0]*FPS))];dx,dy=c0[1]-a[0],c0[2]-a[1];lx=math.cos(a[2])*dx+math.sin(a[2])*dy
            last=max(c[0] for c in C_);i=min(len(A)-1,int((th+.60)*FPS));z=A[min(len(A)-1,int((th+.15)*FPS))];a=A[i];y=math.degrees(a[2]);dv=z[3]+116.
            cost=abs(y-68)*.05+max(0,1.2-a[5])*2+max(0,a[5]-2.2)*1.5+max(0,last-th-.35)*6+max(0,20-dv)*.15+max(0,lx+6.5)*.3+abs(a[1])*.06+max(0,abs(a[4])-5)*.1+max(0,74+a[3])*.1+max(0,a[0]-B[i][0]+6)*.10
            best.append((round(float(cost),2),round(th,3),round(last-th,3),round(pen,2),'dv',round(float(dv),1),'lx',round(lx,1),a.round(2).tolist(),B[i].round(2).tolist(),k))
        best.sort(key=lambda b:b[0]);print(n);[print(b) for b in best[:3]];sys.exit()
    BEST={'y0':0.0,'yo':-11.838,'a0':45.721,'wo':3.351,'vo':49.777,'gap':47.789,'steer':2.276}
    A,B,C_,pen,th=run(**BEST,T=6.);TE=th+.60;c=np.array([(t,x,y,f,i) for t,x,y,f,i in C_]);print('hit',th,'until',c[:,0].max(),'pen',pen);e=int(round(TE*FPS));print('hand over',TE,A[e].round(3).tolist())
    for n,S in (('dad',A),('orange',B)):                                           # where on each car the metal is crushed
        q=[]
        for t,x,y,f,i in c: a=S[int(t*FPS)];d=(x-a[0],y-a[1]);C,S_=math.cos(a[2]),math.sin(a[2]);q.append((t,(C*d[0]+S_*d[1])/2.3,(-S_*d[0]+C*d[1])/2.3,f))
        q=np.array(q)
        for t0 in np.arange(th,c[:,0].max(),.05): m=q[(q[:,0]>=t0)&(q[:,0]<t0+.05)]; print(n,round(float(t0),2),'crushed at',(m[:,1:3]*m[:,3:]).sum(0)/m[:,3].sum().clip(1e-6) if len(m) else '-', 'force',m[:,3].sum().round() if len(m) else 0)
    for t in np.arange(0,1.9,.15): i=int(t*FPS);print(round(t,2),'dad',A[i].round(1)[:3],np.degrees(A[i][2]).round(),'orange',B[i].round(1)[:3],np.degrees(B[i][2]).round())
    np.savez_compressed(H+'/hit.npz',A=A.astype('f4'),B=B.astype('f4'),th=th,te=e/FPS,fps=FPS,c=c.astype('f4'),spark=c[:,:3].astype('f4'))
