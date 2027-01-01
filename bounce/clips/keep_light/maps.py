"""Surface pictures made from procedural noise (no photos): for each material a colour picture, a NORMAL map (small bumps that catch light) and a ROUGHNESS map (wet/shiny or dry/dull).
   All of them tile. One picture covers 4 studs.  python maps.py  ->  tex/<name>_{c,n,r}.png"""
import numpy as np,os,cv2
N=512;D=os.path.dirname(os.path.abspath(__file__))+'/tex/'
def val(fx,fy,seed):                                       # one layer of smooth, tiling value noise
    g=np.random.RandomState(seed).rand(fy,fx);x=np.arange(N)/N*fx;y=np.arange(N)/N*fy;xi,yi=x.astype(int),y.astype(int);u=x-xi;v=y-yi;u=u*u*u*(u*(u*6-15)+10);v=(v*v*v*(v*(v*6-15)+10))[:,None]
    a=g[yi%fy][:,xi%fx];b=g[yi%fy][:,(xi+1)%fx];c=g[(yi+1)%fy][:,xi%fx];d=g[(yi+1)%fy][:,(xi+1)%fx];return (a*(1-u)+b*u)*(1-v)+(c*(1-u)+d*u)*v
def fbm(fx,fy,seed,o=5,k=.5):                              # layers added up: big shapes first, fine detail on top
    s=0;a=1;t=0
    for i in range(o):
        if fx*2**i>N or fy*2**i>N: break
        s=s+a*val(fx*2**i,fy*2**i,seed+i*17);t+=a;a*=k
    return s/t
def ridge(*a,**k): return 1-np.abs(2*fbm(*a,**k)-1)
def norm(x): return np.clip((x-np.percentile(x,1))/(np.percentile(x,99)-np.percentile(x,1)),0,1)
def save(n,col,h,r,s):
    """h height 0..1 -> normal map"""
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*s;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*s;nn=np.dstack([-gx,gy,np.ones_like(h)]);nn/=np.linalg.norm(nn,axis=2,keepdims=True)
    cv2.imwrite(D+n+'_n.png',((nn*.5+.5)*255).round().astype(np.uint8)[...,::-1]);cv2.imwrite(D+n+'_r.png',(np.clip(r,.04,1)*255).astype(np.uint8));cv2.imwrite(D+n+'_c.png',(np.clip(col,0,1)*255).astype(np.uint8)[...,::-1])
mix=lambda a,b,m:np.asarray(a)*(1-m[...,None])+np.asarray(b)*m[...,None]
hx=lambda h:np.array([int(h[i:i+2],16)/255 for i in (1,3,5)])
def run():
    os.makedirs(D,exist_ok=True)
    wet=norm(fbm(3,3,90,5))
    for n,a,b,sd in (('wood','#573824','#8a5f40',1),('plank','#694730','#a67a55',41)):   # grain runs along u
        w=(val(2,6,sd)-.5)*.10;yy=(np.arange(N)/N)[:,None];g=fbm(3,40,sd+3,4);ring=.5+.5*np.sin(2*np.pi*(yy*9+w*12));pore=norm(fbm(6,128,sd+9,2));h=norm(.45*g+.25*ring+.3*pore);crack=np.clip((ridge(2,22,sd+5,o=3)-.965)/.03,0,1);h2=h*(1-crack)
        save(n,mix(mix(hx(a),hx(b),h),hx('#24160f'),crack*.8),h2,.62-.34*np.clip((wet-.52)*3,0,1)+.18*(1-h),5)
    rust=np.clip((norm(fbm(4,4,60,6))-.60)*4,0,1);f=norm(fbm(40,40,70,3));d=norm(fbm(5,5,77,5))
    save('iron',mix(mix(hx('#22303a'),hx('#33454f'),d),mix(hx('#6a3a22'),hx('#96592f'),f),rust*.85),.35*d+rust*(.35+.4*f),.34+.14*d+.42*rust,5)
    save('brass',mix(hx('#a8742c'),hx('#d9a54c'),norm(fbm(6,6,20,5))),norm(fbm(12,12,23,4)),.2+.3*norm(fbm(5,5,29,5)),1.6)
    p=norm(fbm(6,6,110,6));chip=np.clip((norm(fbm(5,5,120,5))-.74)*9,0,1);drip=norm(fbm(26,2,130,4));save('plaster',mix(mix(hx('#6c8292'),hx('#8ba2b0'),.6*p+.4*drip),hx('#56646d'),chip),p*.5+(1-chip)*.5,.78-.42*np.clip((drip-.55)*3,0,1),5)
    gy,gx=np.mgrid[0:N,0:N]/N;row=np.floor(gy*6);bx=(gx*3+.5*(row%2))%1;by=(gy*6)%1;wb=(fbm(16,16,140,3)-.5)*.08;m=np.clip(np.minimum(np.minimum(bx,1-bx)*2.,np.minimum(by,1-by))/.10+wb*8-.3,0,1);idx=(np.floor(gx*3+.5*(row%2))%3+row*3).astype(int);t=np.random.RandomState(3).rand(40)[idx];b=norm(fbm(18,18,150,4))
    save('stone',mix(hx('#47525c'),mix(hx('#8794a0'),hx('#b3bec6'),.6*t+.4*b),m),m*.75+.25*b,.9-.45*np.clip((wet-.45)*2.5,0,1)*m,6)
    r=norm(.6*ridge(4,4,160,o=6)+.4*fbm(9,9,170,6));save('rock',mix(hx('#2b3744'),hx('#5c6d7d'),r),r,.85-.55*np.clip((wet-.4)*2.5,0,1),9)
    s=norm(fbm(3,40,180,4));save('paint',mix(hx('#c9c9c9'),hx('#ffffff'),.5*norm(fbm(5,5,190,6))+.5*s),norm(fbm(24,24,200,4)),.62-.35*np.clip((wet-.5)*3,0,1),2.2)
    a,b2=np.mgrid[0:N,0:N];tw=.5+.5*np.sin(2*np.pi*(a+b2)/32);save('rope',mix(hx('#7d6038'),hx('#c8a36a'),tw),tw,.85+0*tw,3)
    cl=norm(fbm(5,5,210,5));we=.5+.25*np.sin(2*np.pi*a/8)+.25*np.sin(2*np.pi*b2/8);save('cloth',mix(hx('#dddddd'),hx('#ffffff'),cl),.6*cl+.4*norm(fbm(9,6,215,4)),.30+.34*norm(fbm(7,4,220,5)),3.)
    save('skin',np.ones((N,N,3)),norm(fbm(22,22,230,4)),.42+.16*norm(fbm(6,6,240,4)),.7)
    cv2.imwrite(D+'ripple_h.png',(norm(.6*fbm(7,11,300,6)+.4*ridge(9,13,310,o=5))*255).astype(np.uint8))
    m=np.dstack([norm(fbm(3,2,s,6)) for s in (250,270)]);np.save(D+'mist.npy',(m*255).astype(np.uint8))
if __name__=='__main__':
    run();L=sorted(f[:-6] for f in os.listdir(D) if f.endswith('_c.png'));cv2.imwrite('/dev/shm/kl/maps.jpg',np.hstack([np.vstack([cv2.resize(cv2.imread(D+n+k),(190,190)) for k in ('_c.png','_n.png','_r.png')]) for n in L]));print(L)
