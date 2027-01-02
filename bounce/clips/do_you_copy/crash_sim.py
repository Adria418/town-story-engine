"""The crash as real physics. 1) the car: a heavy body that slides sideways, digs in and barrel-rolls; the track pushes back where it touches.
2) Dad: a rig of loose joints. Hips held by the seat, chest by the belt, head, hands and feet swing on their joints, thrown by the car's own movement, and bump into the cabin.
Writes crash.npz.   python crash_sim.py [search]"""
import numpy as np,math,sys,os
H=os.path.dirname(os.path.abspath(__file__));C=2.3;ZC=.95;G=38.;DT=1/2400;FPS=240
def qm(a,b): w,x,y,z=a;W,X,Y,Z=b;return np.array([w*W-x*X-y*Y-z*Z,w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W])
def rot(a): w,x,y,z=a;return np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]])
P0=np.array([(x,s*y,z) for s in (-1,1) for x,y,z in ((-4.3,1.2,.3),(-4.2,1.3,.95),(-3.4,1.72,.2),(-2.75,1.8,0),(-2.75,1.82,1.5),(-1.15,1.7,1.5),(-.0,1.75,.2),(2.45,1.8,0),(2.45,1.82,1.7),(4.1,1.7,.4),(4.1,1.65,2.1),(.12,1.05,2.44),(1.0,1.05,2.52),(1.95,1.02,2.44),(.12,.5,2.5),(1.9,.5,2.52))]);P=(P0-[0,0,ZC])*C
I=np.array([(8.0**2+5.2**2)/12*1.15,(19.5**2+5.2**2)/12,(19.5**2+8.0**2)/12])
def sim(yaw=70,v=62,up=12,roll=5.,pitch=.5,spin=-.6,T=5.2,fr=.55,re=.25):
    a=math.radians(yaw);q=np.array([math.cos(a/2),0,0,math.sin(a/2)]);R=rot(q);p=np.array([0,0,ZC*C+.3]);V=np.array([-v,0,up],float)
    ax=R[:,0];s=-1 if ax[1]>0 else 1;w=ax*s*roll+R[:,1]*pitch+np.array([0,0,spin]);N=int(T/DT);L,Q,K=[],[],[];k=G*26;c=2*math.sqrt(k)*.5
    every=round(1/DT/FPS);hit=np.zeros(len(P))
    for n in range(N):
        if n%every==0: L.append(p.copy());Q.append(q.copy());K.append(hit.copy());hit[:]=0
        R=rot(q);r=P@R.T;z=p[2]+r[:,2];F=np.array([0,0,-G]);M=np.zeros(3);t=np.nonzero(z<0)[0]
        if len(t):
            rv=V+np.cross(w,r[t]);d=-z[t];fn=np.maximum(0,k*d/2-c*.5*rv[:,2]*(re+(rv[:,2]<0)*(1-re)))
            vt=rv.copy();vt[:,2]=0;l=np.linalg.norm(vt,axis=1)+1e-6;wh=np.isin(t%16,(3,7));mu=np.where(wh,fr*1.3,fr*.62);f=-vt/l[:,None]*(mu*fn*np.minimum(1,l/.8))[:,None];f[:,2]+=fn;F=F+f.sum(0);M=np.cross(r[t],f).sum(0);hit[t]=np.maximum(hit[t],fn)
        V=V+F*DT;p=p+V*DT;wl=R.T@w;wl=wl+DT*((R.T@M)-np.cross(wl,I*wl))/I;wl*=1-.12*DT;w=R@wl;q=q+.5*DT*qm(np.array([0,*w]),q);q/=np.linalg.norm(q)
    return np.array(L),np.array(Q),np.array(K)
def turns(Q):
    """how far it has rolled about its own long axis, in full turns, and how upside down it ends (-1 = on its roof)"""
    U=np.array([rot(q) for q in Q[::8]]);a=np.unwrap(np.arctan2(U[:,2,1],U[:,2,2]));return (a-a[0])/2/math.pi,U[:,2,2]
if 'search' in sys.argv:
    R=np.random.RandomState(int(sys.argv[2]));best=[]
    for i in range(int(sys.argv[3])):
        k=dict(yaw=R.uniform(55,88),v=R.uniform(52,80),up=R.uniform(9,19),roll=R.uniform(3,8),pitch=R.uniform(-1,1),spin=R.uniform(-.8,.8),fr=R.uniform(.45,.8),T=5.);L,Q,K=sim(**k);t,u=turns(Q);n=abs(t[-1]);e=next((j for j in range(len(u)-1,-1,-1) if u[j]>-.9),0)/30;best.append((abs(n-2.5)*2+abs(e-3.1)+ (0 if u[-1]<-.95 else 5)+max(0,L[:,2].max()-13)*.3,round(n,2),round(e,2),round(float(u[-1]),2),round(float(L[:,2].max()),1),{a:round(float(b),3) for a,b in k.items()}))
    best.sort(key=lambda b:b[0]);[print(b) for b in best[:3]];sys.exit()

# ---- 2) Dad, strapped in. Everything in the car's own space (car faces -x, he faces -x, his left is +y... driver's side is -y)
import scipy.ndimage as nd
BEST=dict(yaw=75.623,v=77.074,up=12.629,roll=6.188,pitch=-.617,spin=-.004,fr=.514,T=5.6)
def crash(**k):
    L,Q,K=sim(**k);V=nd.gaussian_filter1d(np.gradient(L,1/FPS,axis=0),1.6,axis=0);A=nd.gaussian_filter1d(np.gradient(V,1/FPS,axis=0),2.,axis=0);R=np.array([rot(q) for q in Q])
    W=np.zeros((len(L),3))                                                                    # turning speed, in the car's own space
    for i in range(1,len(L)-1): d=R[i].T@R[i+1]-R[i].T@R[i-1];W[i]=np.array([d[2,1]-d[1,2],d[0,2]-d[2,0],d[1,0]-d[0,1]])/2*FPS/2
    W=nd.gaussian_filter1d(W,2.,axis=0);Wd=np.gradient(W,1/FPS,axis=0);seat=np.array([.85,-.66,1.5-ZC])*C;out=[]
    for i in range(len(L)): out.append(R[i].T@(np.array([0,0,-G])-A[i])-np.cross(Wd[i],seat)-np.cross(W[i],np.cross(W[i],seat)))
    return L,Q,K,V,np.array(out),W,Wd
def squash(a,top=5.*G): n=np.linalg.norm(a);return a*(top*math.tanh(n/top)/max(n,1e-6))      # a belt and a seat give a little: huge jolts are softened
def body(F,W,Wd,hit):
    """five loose limbs: each is a direction that swings about its joint. rest = where his muscles hold it (hands on the wheel by IK, until the first big hit knocks him limp)"""
    B=dict(head=dict(r=(0,0,1),k=150,z=.20,l=.9,lim=58),chest=dict(r=(0,0,1),k=420,z=.4,l=2.4,lim=21),la=dict(r=WHL,k=190,z=.13,l=1.7,lim=178),ra=dict(r=WHR,k=190,z=.13,l=1.7,lim=178),ll=dict(r=(-1,0,-.05),k=260,z=.4,l=1.8,lim=24),rl=dict(r=(-1,0,-.05),k=260,z=.4,l=1.8,lim=24))
    S={n:[np.array(b['r'],float)/np.linalg.norm(b['r']),np.zeros(3)] for n,b in B.items()};O={n:np.zeros((len(F),3)) for n in B};h=1/FPS/8
    for i in range(len(F)):
        t=i/FPS;limp=min(1,max(0,(t-hit)/.12));wake=0
        for n,b in B.items():
            d,w=S[n];r0=np.array(b['r'],float);r0/=np.linalg.norm(r0);k=b['k']*(1-(.992 if n in('la','ra') else .72 if n=='head' else .3)*limp);f=squash(F[i])*(1.25 if n in('la','ra') else 1)
            for _ in range(8):
                tq=np.cross(d,f)/b['l']+k*np.cross(d,r0)-Wd[i]*.5-np.cross(W[i],w)*.3-2*b['z']*math.sqrt(k+40)*w
                a=math.acos(max(-1,min(1,float(d@r0))));L_=math.radians(b['lim'])
                if a>L_: ax=np.cross(d,r0);ax/=np.linalg.norm(ax)+1e-9;tq=tq+ax*(a-L_)*2600;wn=w@ax;w=w-ax*min(0,wn)*.25
                if n in('la','ra'):                                                                # the cabin: door, roof, seat back, his own chest
                    s=-1 if n=='ra' else 1
                    for N_,lim in (((0,0,-1),-.93),((-1,0,0),-.30),((0,-s,0),-.62),((0,s,0),-.50 if s>0 else -.80)):
                        N_=np.array(N_,float);p=d@N_
                        if p<lim: ax=np.cross(d,N_);ax/=np.linalg.norm(ax)+1e-9;tq=tq+ax*(lim-p)*2200;wn=w@ax;w=w-ax*min(0,wn)*.35
                w=w+tq*h;m=np.linalg.norm(w);w=w*min(1,26/max(m,1e-6));d=d+np.cross(w,d)*h;d/=np.linalg.norm(d)
            S[n]=[d,w];O[n][i]=d
    return O
WHL,WHR=(-.58,.30,.05),(-.58,-.30,.05)
if __name__=='__main__':
    L,Q,K,V,F,W,Wd=crash(**BEST);n0=next(i for i in range(len(K)) if K[i].max()>0);big=next(i for i in range(len(K)) if K[i].max()>G*3);O=body(F,W,Wd,.05);t,u=turns(Q)
    # 3) loose things in the cabin: glass, papers, a cup, Milo's photo. They fly with the car's own jolts and bounce off the cabin walls
    R_=np.random.RandomState(4);N=150;st=np.full(N,2.72);st[:12]=.02;st[12:60]=1.22;p=np.stack([R_.uniform(-1.3,-.9,N),R_.uniform(-1.2,1.2,N),R_.uniform(1.6,2.1,N)],1);p[12:60]=np.stack([R_.uniform(1.1,2.6,48),R_.uniform(1.1,1.4,48),R_.uniform(1.6,2.1,48)],1);p[:12]=np.stack([R_.uniform(-.6,.2,12),R_.uniform(.1,1.1,12),R_.uniform(1.5,1.7,12)],1);p[0]=(-.62,-.10,1.62);v=R_.normal(0,1.,(N,3));v[12:60]+=(-1.5,-4.5,.4);v[60:]+=(4.5,0,.3);v[:12]*=.1;st[0]=.30
    lo,hi=np.array([-.62,-1.42,.45]),np.array([2.5,1.42,2.34]);dr=np.where(np.arange(N)<12,3.2,.9);PP=np.zeros((len(L),N,3))
    for i in range(len(L)):
        tt=i/FPS;PP[i]=p;on=(tt>=st)[:,None];f=squash(F[i],2.2*G)/C*np.where(np.arange(N)<12,.42,.8)[:,None]-2*np.cross(W[i],v)*.35
        v=np.where(on,v+(f-dr[:,None]*v)/FPS,v*(tt>=st-.01)[:,None] if 0 else v);p=np.where(on,p+v/FPS,p)
        for a in range(3):
            o=on[:,0]&(p[:,a]<lo[a]);p[o,a]=lo[a];v[o,a]=abs(v[o,a])*.35;v[o]*=.8;o=on[:,0]&(p[:,a]>hi[a]);p[o,a]=hi[a];v[o,a]=-abs(v[o,a])*.35;v[o]*=.8
    np.savez_compressed(H+'/crash.npz',bits=PP.astype('f4'),born=st,L=L.astype('f4'),Q=Q.astype('f4'),K=K.astype('f4'),P=P0,fps=FPS,ZC=ZC,S=C,**{'d_'+k:v.astype('f4') for k,v in O.items()})
    print('first touch',n0/FPS,'rolls',round(float(t[-1]),2),'ends up',u[-1].round(2),'loads G p50/p99',np.percentile(np.linalg.norm(F,axis=1)/G,[50,99]).round(1))
    for i in range(0,len(L),24): r=rot(Q[i]);print(round(i/FPS,1),'pos',L[i].round(1),'up',r[2,2].round(2),'hit',K[max(0,i-24):i+1].max().round(),[int(j) for j in np.nonzero(K[max(0,i-24):i+1].max(0)>100)[0]],'head',O['head'][i].round(2),'la',O['la'][i].round(2),'ra',O['ra'][i].round(2))
