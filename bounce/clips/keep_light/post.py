"""finishing: cold grade, glow, rain, breath, sparks, speech bubbles, name tags, words.  python post.py FRAMES OUT n,n,n   (1080x1920 pictures)"""
import sys,json,math,os,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import story as ST
E='/home/user/cocajolaoffical/town-story-engine/';W,H=1080,1920;FO=E+'assets/fonts/'
def font(f,s,w=None):
    q=ImageFont.truetype(FO+f,s)
    if w:
        ax=q.get_variation_axes();q.set_variation_by_axes([w if a['name'] in (b'Weight','Weight') else a['default'] for a in ax])
    return q
BF=font('Fredoka-var.ttf',60,640);NF=font('Fredoka-var.ttf',34,560);AF=font('Merriweather.ttf',58,400);YF=font('Merriweather.ttf',88,400)
MIST=np.load(os.path.dirname(os.path.abspath(__file__))+'/tex/mist.npy').astype(np.float32)/255
START=[];b=0
for f,T,a in ST.SC: START.append(b);b+=round(T*24)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);VIG=1-.42*np.clip(np.hypot((xx-W/2)/(W*.78),(yy-H*.48)/(H*.66))-.35,0,1)**1.5
def puff(layer,x,y,r,a,seed,age):
    """one soft cloud of breath: a round blob eaten into wisps by procedural noise"""
    x0,x1,y0,y1=int(x-r*1.5),int(x+r*1.5),int(y-r*1.5),int(y+r*1.5);X0,X1,Y0,Y1=max(0,x0),min(W,x1),max(0,y0),min(H,y1)
    if X1<=X0 or Y1<=Y0: return
    d=np.hypot(xx[Y0:Y1,X0:X1]-x,yy[Y0:Y1,X0:X1]-y)/r;n=MIST[((yy[Y0:Y1,X0:X1]*.9+seed*91+age*30).astype(int))%512,((xx[Y0:Y1,X0:X1]*.9+seed*53).astype(int))%512,seed%2];v=np.clip(1-d-.55*(n-.35),0,1)**1.4*a
    layer[Y0:Y1,X0:X1]=1-(1-layer[Y0:Y1,X0:X1])*(1-v)
def rain(im,n,dens,a,size=1.):
    L=np.zeros((H,W),np.uint8)
    for lay,(k,l,sp,w) in enumerate(((70,46,54,1),(34,90,95,2),(9,170,150,3))):
        for i in range(int(k*dens)):
            r=np.random.RandomState(lay*1000+i);p=r.rand(3);c=(n*sp*size+p[1]*9000)%(H+400);cyc=int((n*sp*size+p[1]*9000)//(H+400));x=(p[0]*1400+cyc*377)%(W+260)-60;y=c-200;ln=l*size*(.7+.6*p[2]);cv2.line(L,(int(x),int(y)),(int(x-ln*.13),int(y+ln)),int((70,95,60)[lay]*(.6+.4*p[2])),w,cv2.LINE_AA)
    v=cv2.GaussianBlur(L,(0,0),.9).astype(np.float32)[...,None]/255*a;b=np.clip((im.mean(2,keepdims=True)-.62)/.2,0,1);return im*(1-v)+(np.array([1.,.93,.82],np.float32)*(1-b)+np.array([.60,.55,.50],np.float32)*b)*v      # grey streaks in front of a bright sky, pale ones in the dark
# ---- raindrops on the window: each one is a tiny lens that bends (refracts) the picture behind it
GN=900;_r=np.random.RandomState(12);DH=np.zeros((GN,GN),np.float32)
def dome(a,x,y,r,k=1.3,h=1.):
    X0,X1,Y0,Y1=max(0,int(x-r*2)),min(GN,int(x+r*2)+1),max(0,int(y-r*2.4)),min(GN,int(y+r*2.4)+1)
    if X1<=X0 or Y1<=Y0: return
    gy,gx=np.mgrid[Y0:Y1,X0:X1];q=1-((gx-x)/r)**2-((gy-y)/(r*k))**2;a[Y0:Y1,X0:X1]=np.maximum(a[Y0:Y1,X0:X1],np.sqrt(np.clip(q,0,1))*r*h)
def mid(x,y): return abs(x/GN-.5)<.20 and .30<y/GN<.82               # faces live here: keep the glass almost clear
for _ in range(520):
    x,y=_r.rand(2)*GN;r=_r.choice([1.6,2.,2.6,3.4,4.6,6.])*_r.uniform(.8,1.2)
    if mid(x,y) and (_r.rand()<.93 or r>2.2): continue
    dome(DH,x,y,r)
RUNS=[(_r.rand(),_r.uniform(28,75),_r.rand()*3000,_r.uniform(4.,7.)) for _ in range(15)]
def lens(im,n,g,day):
    a=DH.copy()*(.8 if day else 1)
    if not day:
        for x,v,p,r in RUNS:
            if abs(x-.5)<.17: r*=.6
            y=(n/24*v*(1+.5*math.sin(n/24*1.3+p))+p)%(GN+500)-60;X=x*GN+9*math.sin(y*.02+p);dome(a,X,y,r,1.5)
            for j in range(1,9): dome(a,x*GN+9*math.sin((y-j*19)*.02+p),y-j*19-4*math.sin(j*5+p),r*(.42-.03*j),1.2)
    M=cv2.getPerspectiveTransform(np.float32([[0,GN],[GN,GN],[GN,0],[0,0]]),np.float32([[p[0]*W,(1-p[1])*H] for p in g]));h=cv2.warpPerspective(a,M,(W,H),flags=cv2.INTER_LINEAR);h=cv2.GaussianBlur(h,(0,0),1.1);k=abs(M[0,0]);gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)/8;gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)/8
    m=np.clip(h*1.4,0,1)[...,None];b=cv2.remap(im,xx-gx*46,yy-gy*46-h*3,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);sp=np.clip((-gx*.5-gy*.9)*1.5-.35,0,1)[...,None];rim=np.clip((gy)*.9,0,.5)[...,None];o=im*(1-m)+b*m;o=o*(1-rim*m*.55)+sp*m*np.array([1.,.95,.88],np.float32)*(.5 if day else .62);return o
def spray(im,n,P,boat):
    """sea spray: drops thrown up where the water hits, plus soft mist (noise)"""
    L=np.zeros((H,W),np.float32);S=np.zeros((H,W),np.uint8);t=n/24
    for j,(x,y,z,u) in enumerate(P):
        u=u*H;X,Y=x*W,(1-y)*H;per=(1.05 if boat else 2.3)
        for c in (0,1):
            k=math.floor(t/per+j*.37)-c;age=t-(k-j*.37)*per;r=np.random.RandomState(abs(int(k*31+j*7))%99991)
            if age<0: continue
            pw=r.uniform(.35,1.)*(.38 if boat else 1.)
            for q in range(26 if boat else 90):                 # every drop is a tiny streak along its own path
                a=r.normal(0,.62);v=r.gamma(4.,1.5)*pw;st_=r.uniform(0,.35);sx=r.normal(0,.9);sz=r.uniform(.25,1.)
                g=age-st_
                if g<=0 or g>1.5: continue
                P2=[(X+(sx+math.sin(a)*v*.6*e)*u,Y-(math.cos(a)*v*e-5.6*e*e)*u) for e in (max(0,g-.045),g)]
                if P2[1][1]>Y+u*.6: continue
                cv2.line(S,tuple(int(c*8) for c in P2[0]),tuple(int(c*8) for c in P2[1]),int(190*sz*max(0,1-g/1.4)),1 if u*sz<22 else 2,cv2.LINE_AA,3)
            if age<2. and pw>.2:
                for q in range(4): puff(L,X+(r.rand()-.5)*7*u+age*u*1.4,Y-(1.1+2.3*pw*min(1,age*1.6)-.7*age*age*.3)*u*(1.2 if not boat else .5),u*(2.4+2.6*age)*(1 if not boat else .45),(.26 if not boat else .22)*pw*min(1,age/.15)*max(0,1-age/2.),q+j+int(k)%9,age)
    v=np.clip(L+cv2.GaussianBlur(S,(0,0),.8).astype(np.float32)/255,0,.9)[...,None];return im*(1-v)+np.array([.96,.90,.78],np.float32)*v
_P={}
def _load(d,n):
    k=(d,n)
    if k not in _P: p=f'{d}/pts/{n:04d}.json';_P[k]=json.load(open(p)) if os.path.exists(p) else None
    return _P[k]
def _mix(a,b,u):
    if isinstance(a,dict): return {k:_mix(a[k],b[k],u) for k in a if k in b}
    if isinstance(a,list): return [_mix(p,q,u) for p,q in zip(a,b)]
    return a+(b-a)*u
def near(d,n,ok):
    """the drawn pictures just before and after this moment, in the same scene"""
    i=next(k for k in range(len(ST.SC)) if ST.STARTS[k]<=n<ST.STARTS[k+1] or k==len(ST.SC)-1);a=int(math.floor(n+1e-6));b=a
    while a>=ST.STARTS[i] and not ok(a): a-=1
    b=max(a,ST.STARTS[i]) if a>=ST.STARTS[i] and abs(a-n)<1e-3 else int(math.floor(n+1e-6))+1
    while b<ST.STARTS[i+1] and not ok(b): b+=1
    a=a if a>=ST.STARTS[i] else None;b=b if b<ST.STARTS[i+1] else None;return (a if a is not None else b),(b if b is not None else a)
def pts(d,n):
    """where every head, mouth and window corner is, at any moment"""
    a,b=near(d,n,lambda k:_load(d,k) is not None)
    if a is None: return {}
    return _load(d,a) if a==b else _mix(_load(d,a),_load(d,b),min(1,max(0,(n-a)/(b-a))))
def grade(im,s):
    g=im.mean(2,keepdims=True);day=s.get('day');im=np.clip(im,0,1)
    if not day:                                            # cold shadows, warm lights
        im=im*(np.array([1.10,1.,.90],np.float32)*(1-g)+np.array([.94,1.,1.05],np.float32)*g);im=np.clip(im,0,1)**1.06
    hi=np.clip(im-.72,0,1);sm=cv2.resize(hi,(W//6,H//6),interpolation=cv2.INTER_AREA);bl=cv2.GaussianBlur(sm,(0,0),5)*.7+cv2.GaussianBlur(sm,(0,0),16)*.8;im=im+cv2.resize(bl,(W,H))*(.25 if day else .6)
    return np.clip(im*VIG[...,None],0,1)
def wrap(t,mw):
    L=[''];
    for w in t.split():
        q=(L[-1]+' '+w).strip()
        if BF.getlength(q)>mw and L[-1]: L.append(w)
        else: L[-1]=q
    if len(L)==2 and ' ' in L[0]:                          # two even lines look better than a lonely last word
        ws=t.split();L=min(([' '.join(ws[:i]),' '.join(ws[i:])] for i in range(1,len(ws))),key=lambda q:max(BF.getlength(q[0]),BF.getlength(q[1])))
    return L
def text(im,n,s,d):
    t=s['t'];i=s['scene'];P=pts(d,n);I=Image.fromarray((np.clip(im,0,1)[...,::-1]*255).astype(np.uint8)).convert('RGBA');ov=Image.new('RGBA',(W,H),(0,0,0,0));D=ImageDraw.Draw(ov);tops={}
    for k,p in P.items():
        if k[0]=='_': continue
        if k=='ghost' and s.get('ghost',0)<.6: continue
        if not .1<p['c'][0]<.9: continue
        x,y=p['top'][0]*W,(1-p['top'][1])*H;tops[k]=(min(max(x,70),W-70),y)
    say=[q for q in ST.SAY.get(i,()) if q[2]<=t<=q[3]];bub=say[0] if say else None
    for k,(x,y) in tops.items():
        nm=ST.NAMES[k];w=NF.getlength(nm)+30;D.rounded_rectangle((x-w/2,y-62,x+w/2,y-16),12,fill=(8,12,24,120));D.text((x,y-39),nm,font=NF,fill=(255,255,255,255),anchor='mm')
    if bub and bub[0] in tops:
        who,tx,a,b=bub;x,y=tops[who];u=min(1,(t-a)/.18);o=min(1,(b-t)/.15);sc=.6+.4*(1-(1-u)**3)+.06*math.sin(math.pi*u);L=wrap(tx,720);bw=max(BF.getlength(l) for l in L)+76;bh=len(L)*72+48
        cx=min(max(x,bw/2+50),W-bw/2-50);bot=y-96
        for k,(x2,y2) in tops.items():
            if k!=who and abs(x2-cx)<bw/2+130: bot=min(bot,y2-88)
        bot=max(bot,bh+150);top=bot-bh;B=Image.new('RGBA',(W,H),(0,0,0,0));q=ImageDraw.Draw(B);tipx=x+(cx-x)*.1;bx=min(max(x,cx-bw/2+70),cx+bw/2-70);tip=(tipx,min(y-70,bot+165));tri=[(bx-24,bot-8),(bx+24,bot-8),tip]
        q.rounded_rectangle((cx-bw/2,top,cx+bw/2,bot),38,fill=(244,249,255,255),outline=(14,16,24,255),width=9);q.polygon(tri,fill=(244,249,255,255));q.line([tri[0],tip,tri[1]],fill=(14,16,24,255),width=9,joint='curve');q.polygon([(bx-20,bot-14),(bx+20,bot-14),(bx+20,bot-5),(bx-20,bot-5)],fill=(244,249,255,255))
        for j,l in enumerate(L): q.text((cx,top+24+36+72*j),l,font=BF,fill=(14,16,24,255),anchor='mm')
        if sc!=1: nb=B.resize((int(W*sc),int(H*sc)),Image.LANCZOS);B=Image.new('RGBA',(W,H),(0,0,0,0));B.paste(nb,(int(tip[0]*(1-sc)),int(tip[1]*(1-sc))))
        if o<1: B.putalpha(B.getchannel('A').point(lambda v:int(v*max(0,o))))
        ov.alpha_composite(B)
    if s['age']:
        first=i in (1,13);a=min(1,max(0,t-.3)/.5) if first else 1;D=ImageDraw.Draw(ov);c=(255,255,255)
        if s.get('white',0)<.5: sh=Image.new('RGBA',(W,H),(10,14,26,0));ImageDraw.Draw(sh).text((72,1503),s['age'],font=AF,fill=(10,14,26,int(255*a)));z=sh.crop((20,1470,420,1620)).filter(ImageFilter.GaussianBlur(7));ov.alpha_composite(z,(20,1470));ov.alpha_composite(z,(20,1470));D.text((70,1500),s['age'],font=AF,fill=c+(int(235*a),))
    if i==12: a=min(1,t/.5,(s['T']-t)/.3);ImageDraw.Draw(ov).text((W/2,H*.46),'25 years later',font=YF,fill=(44,54,72,int(255*max(0,a))),anchor='mm')
    w=s.get('white',0) if i!=12 else 0
    if w>0: ov.putalpha(ov.getchannel('A').point(lambda v:int(v*max(0,1-w)**1.5)))   # names and bubbles fade away with the picture
    return Image.alpha_composite(I,ov).convert('RGB')
def finish(im,n,d):
    """im: float BGR 0..1 at 1080x1920"""
    s=ST.state_at(n);t,i=s['t'],s['scene'];st=START[i-1]
    if i==12:
        y=((yy*.35).astype(int)+int(t*14))%512;x=((xx*.35).astype(int)+int(t*22))%512;im=np.array([.93,.90,.87],np.float32)*(1-.16*MIST[y,x,0][...,None])
    else:
        G=pts(d,n)
        if '_spray' in G: im=spray(im,n,G['_spray'],i==7)
        if '_glass' in G: im=lens(im,n,G['_glass'],s.get('day'))
        im=grade(im,s);night=not s.get('day')
        if i==1: im=rain(im,n,7.,.80,.6)
        elif i==7: im=rain(im,n,5.5,.85,.85)
        elif night: im=rain(im,n,3.2,.58,1.)
        else: im=rain(im,n,2.6,.55,1.)
        if s['actors']:                                    # breath in the cold air
            L=np.zeros((H,W),np.float32)
            for k,a in s['actors'].items():
                if k=='ghost': continue
                t0=(.27-a['ph'])*a['per']
                while t0>-1.: t0-=a['per']
                j=0
                while t0<t:
                    for q in range(7):
                        e=t0+q*.11;age=t-e
                        if 0<age<1.7 and e>-.9:
                            p=pts(d,min(n,max(st,st+max(0,e)*24))).get(k) or pts(d,n).get(k)
                            if not p: continue
                            m=p['mouth'];sz=abs(p['top'][1]-p['c'][1])*H;side=(-1 if a['x']>0 else 1)*.62;r=sz*(.13+.27*age);puff(L,m[0]*W+side*sz*age+6*ST.vn(age*2,q+j),(1-m[1])*H-sz*(-.06+.10*age),r,.60*min(1,age/.18)*(1-age/1.7)**1.2,q+j*7+len(k),age)
                    t0+=a['per'];j+=1
            v=np.clip(L,0,.75)[...,None];im=im*(1-v)+np.array([1.,.97,.93],np.float32)*v
        if s.get('ghost',0)>.05:                           # a few tiny gold sparks, only here
            P=pts(d,n).get('ghost')
            if P:
                S=np.zeros((H//2,W//2,3),np.float32);gx,gy=P['c'][0]*W/2,(1-P['c'][1])*H/2
                for j in range(26):
                    r=np.random.RandomState(j+50).rand(4);life=(t*(.10+.10*r[0])+r[1])%1;x=gx+(r[2]-.5)*330+16*ST.vn(t*.5+j,j);y=gy+330-life*560;cv2.circle(S,(int(x*8),int(y*8)),int(8*(1.2+1.3*r[3])),tuple(float(c)*math.sin(math.pi*life) for c in (.45,.78,1.)),-1,cv2.LINE_AA,3)
                S=S+cv2.GaussianBlur(S,(0,0),4)*1.6;im=np.clip(im+cv2.resize(S,(W,H))*s['ghost'],0,1)
        if s.get('grey'): g=(im*np.array([.25,.55,.2],np.float32)).sum(2,keepdims=True)*np.array([1.03,1.,.97],np.float32)*.94;im=im*(1-s['grey'])+g*s['grey']
    gr=np.random.RandomState(int(n*10)).randn(H//2,W//2).astype(np.float32);im=im+cv2.resize(gr,(W,H))[...,None]*.008
    w=s.get('white',0) if i!=12 else 0
    if i==16: im=im*(1-w)
    elif w: im=im*(1-w)+np.array([.93,.90,.87],np.float32)*w
    if i==1: im=im*min(1,.35+t/.5)
    return text(im,n,s,d)
if __name__=='__main__':
    d,o=sys.argv[1:3];os.makedirs(o,exist_ok=True)
    for n in map(int,sys.argv[3].split(',')):
        f=next((q for q in (f'{d}/{n:04d}.png',f'{d}/{n:04d}.jpg') if os.path.exists(q)),'');im=cv2.resize(cv2.imread(f),(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)/255 if os.path.exists(f) else np.ones((H,W,3),np.float32);finish(im,n,d).save(f'{o}/{n:04d}.png')
