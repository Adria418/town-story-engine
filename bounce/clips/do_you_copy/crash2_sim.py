"""The harder crash, as one unbroken movement: trip, launch, about four and a half rolls, slide on the roof, then the blast throws the wreck up once more.
python crash2_sim.py search SEED SECONDS   looks for a good one;   python crash2_sim.py   writes crash2.npz"""
import sys,time;A=sys.argv[1:];sys.argv=[sys.argv[0]]
import crash_sim as S,numpy as np,math,json
from crash_sim import *
def sim2(yaw,v,up,roll,pitch,spin,fr,re,lean=6.,T=5.6,vy=0.,dt=1/2400,kick=None):
    a,b=math.radians(yaw)/2,math.radians(lean)/2;q=np.array([math.cos(a),0,0,math.sin(a)]);R=rot(q);s=-1 if R[:,0][1]>0 else 1;q=qm(q,np.array([math.cos(b),s*math.sin(b),0,0]));R=rot(q)
    p=np.array([0,0,0.]);p[2]=-(P@R.T)[:,2].min()+.02;V=np.array([-v,vy,up],float);w=R[:,0]*s*roll+R[:,1]*pitch+np.array([0,0,spin]);N=int(T/dt);L,Q,K=[],[],[];k=G*26;c=2*math.sqrt(k)*.5;every=round(1/dt/FPS);hit=np.zeros(len(P));wh=np.isin(np.arange(len(P))%16,(3,7))
    for n in range(N):
        if n%every==0: L.append(p.copy());Q.append(q.copy());K.append(hit.copy());hit[:]=0
        if kick and n==int(kick[0]/dt): V=V+np.array(kick[1]);w=w+rot(q)@np.array(kick[2])
        R=rot(q);r=P@R.T;z=p[2]+r[:,2];F=np.array([0,0,-G]);M=np.zeros(3);t=np.nonzero(z<0)[0]
        if len(t):
            rv=V+np.cross(w,r[t]);d=-z[t];fn=np.maximum(0,k*d/2-c*.5*rv[:,2]*(re+(rv[:,2]<0)*(1-re)));vt=rv.copy();vt[:,2]=0;l=np.linalg.norm(vt,axis=1)+1e-6;mu=np.where(wh[t],fr*1.3,fr*.62)
            f=-vt/l[:,None]*(mu*fn*np.minimum(1,l/.8))[:,None];f[:,2]+=fn;F=F+f.sum(0);M=np.cross(r[t],f).sum(0);hit[t]=np.maximum(hit[t],fn)
        V=V+F*dt;p=p+V*dt;wl=R.T@w;wl=wl+dt*((R.T@M)-np.cross(wl,I*wl))/I;wl*=1-.12*dt;w=R@wl;q=q+.5*dt*qm(np.array([0,*w]),q);q/=np.linalg.norm(q)
    return np.array(L),np.array(Q),np.array(K)
if A and A[0]=='search':
    h_=np.load(H+'/hit.npz');a=h_['A'][int(round(float(h_['te'])*FPS))];base=dict(yaw=round(math.degrees(a[2]),3),v=round(float(-a[3]),3),vy=round(float(a[4]),3),spin=round(float(a[5]),3))
    R=np.random.RandomState(int(A[1]));t0=time.time();best=[];n_=0
    while time.time()-t0<float(A[2]):
        k=dict(up=R.uniform(8,17),roll=R.uniform(5,11),pitch=R.uniform(-1.6,1.6),fr=R.uniform(.34,.6),re=R.uniform(.25,.42));k={a:round(float(b),3) for a,b in k.items()};L,Q,K=sim2(**base,**k,dt=1/960,T=6.);t,u=turns(Q);n=abs(t[-1]);n_+=1
        e=next((j for j in range(len(u)-1,-1,-1) if u[j]>-.9),0)/30;cost=min(abs(n-3.5)*3+.3,abs(n-4.5)*3)+abs(e-4.1)*.8+(0 if u[-1]<-.95 else 5)+max(0,L[:,2].max()-12.5)*.4+max(0,L[:,1].max()-6)*.4+max(0,-9-L[:,1].min())*.3;best.append((round(float(cost),2),round(float(n),2),round(e,2),round(float(u[-1]),2),round(float(L[:,2].max()),1),L[-1].round(1).tolist(),{**base,**k}))
    best.sort(key=lambda b:b[0]);print(n_,'tried');[print(b) for b in best[:3]];sys.exit()
BEST=dict(yaw=66.521,v=85.292,vy=.525,spin=1.927,up=10.614,roll=10.404,pitch=.54,fr=.545,re=.402)
BOOM=5.775;KICK=(BOOM,(-5,1,11.5),(.7,-1.1,.5))                                    # the blast: thrown up, nose first, turning a little
if __name__=='__main__':
    sim0=S.sim;T=9.4;L,Q,K=sim2(**BEST,T=T,dt=1/960,kick=KICK if 'nokick' not in A else None);t,u=turns(Q);S.sim=lambda **k:(L,Q,K);L,Q,K,V,F,W,Wd=S.crash()
    k=K.max(1);ev=[]                                                              # the hits: every time it slams into the road
    for i in np.argsort(-k):
        if k[i]<G*3.2: break
        if all(abs(i-j)>.16*FPS for j,_ in ev): ev.append((int(i),float(k[i])))
    ev.sort();print('hits',[(round(i/FPS,2),round(f/G,1),round(float(rot(Q[i])[2,2]),2)) for i,f in ev]);print('rolls',t[-1].round(2),'high',L[:,2].max().round(1),'y',L[:,1].min().round(1),L[:,1].max().round(1))
    for i in range(0,len(L),60): print(round(i/FPS,2),'pos',L[i].round(1),'speed',np.linalg.norm(V[i]).round(1),'up',rot(Q[i])[2,2].round(2))
    if 'show' in A: sys.exit()
    TM=json.loads(A[0]) if A else None
    O=body(F,W,Wd,.0);h1,h2,h3,h4=TM['h']
    # loose things in the cabin
    R_=np.random.RandomState(4);N=150;st=np.full(N,h4+.02);st[:12]=.02;st[12:60]=h2+.02;p=np.stack([R_.uniform(-1.3,-.9,N),R_.uniform(-1.2,1.2,N),R_.uniform(1.6,2.1,N)],1);p[12:60]=np.stack([R_.uniform(1.1,2.6,48),R_.uniform(1.1,1.4,48),R_.uniform(1.6,2.1,48)],1);p[:12]=np.stack([R_.uniform(-.6,.2,12),R_.uniform(.1,1.1,12),R_.uniform(1.5,1.7,12)],1);p[0]=(-.62,-.10,1.62);v=R_.normal(0,1.,(N,3));v[12:60]+=(-1.5,-4.5,.4);v[60:]+=(4.5,0,.3);v[:12]*=.1;st[0]=.30
    lo,hi=np.array([-.62,-1.42,.45]),np.array([2.5,1.42,2.34]);dr=np.where(np.arange(N)<12,3.2,.9);PP=np.zeros((len(L),N,3))
    for i in range(len(L)):
        tt=i/FPS;PP[i]=p;on=(tt>=st)[:,None];f=squash(F[i],2.2*G)/C*np.where(np.arange(N)<12,.42,.8)[:,None]-2*np.cross(W[i],v)*.35;v=np.where(on,v+(f-dr[:,None]*v)/FPS,v);p=np.where(on,p+v/FPS,p)
        for a in range(3):
            o=on[:,0]&(p[:,a]<lo[a]);p[o,a]=lo[a];v[o,a]=abs(v[o,a])*.35;v[o]*=.8;o=on[:,0]&(p[:,a]>hi[a]);p[o,a]=hi[a];v[o,a]=-abs(v[o,a])*.35;v[o]*=.8
    # wheels on their springs, and which way "down" feels inside the car (for wires and torn panels)
    sx=np.zeros(len(L));sv=0.;x_=0.;Fs=S.nd.gaussian_filter1d(F,6,axis=0);wd=np.zeros((len(L),3));d=np.array([0,0,-1.]);dv=np.zeros(3)
    for i in range(len(L)):
        for _ in range(4): sv+=(-900*x_-16*sv-.62*(np.clip(F[i][2],-5*G,2*G)+G))/FPS/4;x_+=sv/FPS/4
        sx[i]=max(-.11,min(.13,x_/C));g=Fs[i]/(np.linalg.norm(Fs[i])+8);dv+=((g-d)*190-9*dv)/FPS;d=d+dv/FPS;wd[i]=d/np.linalg.norm(d)
    # every place and moment where metal scrapes the road: that is where sparks and dust are born
    sc=[]
    for i in range(len(L)):
        r=(P@rot(Q[i]).T)
        for j in np.nonzero(K[i]>G*.35)[0]:
            if j%16 in(3,7): continue
            vv=V[i]+rot(Q[i])@np.cross(W[i],P[j]);sc.append((i/FPS,*(L[i]+r[j])[:2],.08,*vv,min(6,K[i][j]/G)*min(1,np.linalg.norm(vv[:2])/30)))
    sc=np.array(sc,'f4');print('scrapes',len(sc))
    np.savez_compressed(H+'/crash2.npz',bits=PP.astype('f4'),born=st,L=L.astype('f4'),Q=Q.astype('f4'),K=K.astype('f4'),P=P0,fps=FPS,ZC=ZC,S=C,V=V.astype('f4'),susp=sx.astype('f4'),down=wd.astype('f4'),scrape=sc,hits=np.array(TM['h']),all=np.array([(i/FPS,f/G) for i,f in ev]),boom=BOOM,**{'d_'+a:b.astype('f4') for a,b in O.items()})
