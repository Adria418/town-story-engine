"""finishing: approved colours, rain, bubbles, name tags, square on black.   python post.py DRAWN OUT n,n,n"""
import sys,os,json,math,numpy as np,cv2
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import shots as S
E='/home/user/cocajolaoffical/town-story-engine/';Q=1080;FO=E+'assets/fonts/'
def font(f,s,w):
    q=ImageFont.truetype(FO+f,s);ax=q.get_variation_axes();q.set_variation_by_axes([w if a['name'] in (b'Weight','Weight') else a['default'] for a in ax]);return q
BF=font('Fredoka-var.ttf',52,640);NF=font('Fredoka-var.ttf',30,560);AF=ImageFont.truetype(FO+'Merriweather.ttf',46)
NAMES=dict(mom='Mom',milo='Milo',kid='Kid',officer='Officer')
yy,xx=np.mgrid[0:Q,0:Q].astype(np.float32);X,Y=xx/Q,yy/Q
def where(n):
    for s in reversed(S.ORDER):
        if n>=S.START[s]: return s,n-S.START[s]
@lru_cache(64)
def drawn(d,s): return [k for k in S.frames(s) if os.path.exists(f'{d}/{s}_{k:03d}.jpg')]
def near(d,s,k):
    F=drawn(d,s);a=max([f for f in F if f<=k] or [F[0]]);b=min([f for f in F if f>=k] or [F[-1]]);return a,b
@lru_cache(256)
def _j(d,s,k): return json.load(open(f'{d}/{s}_{k:03d}.json'))
def heads(d,s,k):
    a,b=near(d,s,k);A,B=_j(d,s,a),_j(d,s,b);u=0 if a==b else (k-a)/(b-a);return {w:[[p+(q-p)*u for p,q in zip(m,n)] for m,n in zip(A[w],B[w])] for w in A}
def grade(a,s):
    hi=cv2.resize(np.clip(a-.72,0,1),(Q//4,Q//4),interpolation=cv2.INTER_AREA);g=cv2.resize(cv2.GaussianBlur(hi,(0,0),9)*.9+cv2.GaussianBlur(hi,(0,0),30)*(.5 if s in S.OUTSIDE else .25),(Q,Q));a=np.clip(a+g,0,1)
    h=cv2.cvtColor(a,cv2.COLOR_BGR2HSV);h[...,1]=np.clip(h[...,1]*(1+.16*(1-h[...,1])),0,1);a=np.clip(cv2.cvtColor(h,cv2.COLOR_HSV2BGR),0,1)**(.97 if s in S.OUTSIDE else .92)
    D=S.DARK[s];v=np.clip(1.04-(np.abs(X-D)/max(D,1-D))**3*.72,0,1)*np.clip(1.03-np.abs(Y*2-1)**4*.55,0,1);return a*v[...,None]
def rain(im,n,dens,a,fl):
    L=np.zeros((Q,Q),np.uint8)
    for lay,(k,l,sp,w) in enumerate(((110,40,46,1),(52,80,78,2),(12,150,125,3))):
        for i in range(int(k*dens)):
            p=np.random.RandomState(lay*1000+i).rand(3);c=n*sp+p[1]*9000;cyc=int(c//(Q+300));x=(p[0]*1400+cyc*377)%(Q+200)-40;y=c%(Q+300)-200;ln=l*(.7+.6*p[2]);cv2.line(L,(int(x),int(y)),(int(x-ln*.14),int(y+ln)),int((80,105,60)[lay]*(.6+.4*p[2])),w,cv2.LINE_AA)
    v=cv2.GaussianBlur(L,(0,0),.8).astype(np.float32)[...,None]/255*a*(1+.8*fl);return im*(1-v)+np.array([1.,.93,.84],np.float32)*v
def wrap(t,mw):
    if BF.getlength(t)<=mw: return [t]
    w=t.split();return min(([' '.join(w[:i]),' '.join(w[i:])] for i in range(1,len(w))),key=lambda q:max(BF.getlength(z) for z in q))
def text(im,s,t,P,dim=1.):
    I=Image.fromarray((np.clip(im,0,1)[...,::-1]*255).astype(np.uint8)).convert('RGBA');ov=Image.new('RGBA',(Q,Q),(0,0,0,0));D=ImageDraw.Draw(ov);tops={k:(p[0][0]*Q,(1-p[0][1])*Q) for k,p in P.items() if .04<p[1][0]<.93 and .08<p[1][1]<1}
    b=S.SAY[s]
    for k,(x,y) in tops.items():
        m=NAMES[k];w=NF.getlength(m)+26;y=max(y,62);x=min(max(x,w/2+10),Q-w/2-10);D.rounded_rectangle((x-w/2,y-52,x+w/2,y-12),11,fill=(8,12,24,125));D.text((x,y-32),m,font=NF,fill=(255,255,255,255),anchor='mm')
    if b and b[2]<=t<=b[3] and b[0] in tops:
        who,tx,a,e=b;x,y=tops[who];y=max(y,62);u=min(1,(t-a)/.18);o=min(1,(e-t)/.15);sc=.6+.4*(1-(1-u)**3)+.06*math.sin(math.pi*u);L=['Please.',"It's his birthday."] if s=='7b' else wrap(tx,560);bw=max(BF.getlength(l) for l in L)+66;bh=len(L)*60+40;cx=min(max(x,bw/2+26),Q-bw/2-26);bot=y-84;cx-=70*(s=='7b')
        for k,(x2,y2) in tops.items():
            if k!=who and abs(x2-cx)<bw/2+110: bot=min(bot,y2-76)
        bot=max(bot,bh+22)
        if bot>y-62:                                         # no room above the head: sit beside it
            side=1 if x<Q/2 else -1;cx=min(max(x+side*(bw/2+150),bw/2+24),Q-bw/2-24);bot=bh+22;tip=(x+side*115,y+70);tri=[(cx-side*(bw/2-60),bot-8),(cx-side*(bw/2-106),bot-8),tip]
        else: bx=min(max(x,cx-bw/2+60),cx+bw/2-60);tip=(x+(cx-x)*.1,min(y-58,bot+120));tri=[(bx-22,bot-8),(bx+22,bot-8),tip]
        B=Image.new('RGBA',(Q,Q),(0,0,0,0));q=ImageDraw.Draw(B);W_=(250,252,255,255);K=(14,16,24,255);q.rounded_rectangle((cx-bw/2,bot-bh,cx+bw/2,bot),34,fill=W_,outline=K,width=8);q.polygon(tri,fill=W_);q.line([tri[0],tip,tri[1]],fill=K,width=8,joint='curve');lo,hi=sorted((tri[0][0],tri[1][0]));q.rectangle((lo+4,bot-15,hi-4,bot-6),fill=W_)
        for j,l in enumerate(L): q.text((cx,bot-bh+20+30+60*j),l,font=BF,fill=K,anchor='mm')
        if sc!=1: nb=B.resize((int(Q*sc),)*2,Image.LANCZOS);B=Image.new('RGBA',(Q,Q),(0,0,0,0));B.paste(nb,(int(tip[0]*(1-sc)),int(tip[1]*(1-sc))))
        if o<1: B.putalpha(B.getchannel('A').point(lambda v:int(v*max(0,o))))
        ov.alpha_composite(B)
    if s=='3a':
        a=min(1,t/.35);z=Image.new('RGBA',(Q,Q),(6,8,18,0));ImageDraw.Draw(z).text((44,980),'1 year later',font=AF,fill=(6,8,18,int(255*a)));z=z.filter(ImageFilter.GaussianBlur(6));ov.alpha_composite(z);ov.alpha_composite(z);ImageDraw.Draw(ov).text((42,978),'1 year later',font=AF,fill=(255,255,255,int(240*a)))
    if dim<1: ov.putalpha(ov.getchannel('A').point(lambda v:int(v*max(0,dim))))
    return Image.alpha_composite(I,ov).convert('RGB')
def finish(im,n,d):
    s,k=where(n);t=k/24;fl=S.flash(s,t)
    if n<14:                                                 # opening shake: starts close and crooked, snaps straight
        u=n/24;e=math.exp(-u/.11)*(1 if n<13 else 0);M=cv2.getRotationMatrix2D((Q/2,Q/2),-8*e*math.cos(u*26),1+.30*e+.02*(1 if e>.02 else 0));M[0,2]+=60*e*math.cos(u*31);im=cv2.warpAffine(im,M,(Q,Q),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT).clip(0,1)
    if s=='8e' and t<.42:                                    # dizzy colours as the box lands
        e=(1-t/.42)**1.3;z=lambda q:cv2.warpAffine(im,np.float32([[1+q*.05,0,-q*.05*Q/2+q*26],[0,1+q*.05,-q*.05*Q/2]]),(Q,Q),borderMode=cv2.BORDER_REFLECT);im=np.dstack([z(e)[...,0],im[...,1],z(-e)[...,2]])
    im=grade(im,s)
    if s in S.OUTSIDE: im=rain(im,n,.55 if s[0]=='3' else 1.,.5 if s[0]=='3' else .75,fl)
    im=im+(im-cv2.GaussianBlur(im,(0,0),1.5))*.3;im=im+cv2.resize(np.random.RandomState(n).randn(Q//2,Q//2).astype(np.float32),(Q,Q))[...,None]*.006
    w=0
    if s=='8d': w=max(0,(t-(S.LEN[s]-.34))/.27);w=min(1,w)**1.6;im=im*(1-w)+w
    if s=='8e': im=im+(1-im)*max(0,1-t/.12)*.7
    D=1.
    if s=='10b': D=min(1,max(0,(S.LEN[s]-t-.08)/.75))
    sq=text(im*D,s,t,heads(d,s,k),(1-w)*D);o=Image.new('RGB',(1080,1920));o.paste(sq,(0,420));return o
if __name__=='__main__':
    d,o=sys.argv[1:3];os.makedirs(o,exist_ok=True)
    for q in sys.argv[3].split(','):
        s,k=q.split(':');k=int(k);a,_=near(d,s,k);finish(cv2.resize(cv2.imread(f'{d}/{s}_{a:03d}.jpg').astype(np.float32)/255,(Q,Q),interpolation=cv2.INTER_CUBIC).clip(0,1),S.START[s]+k,d).save(f'{o}/{S.START[s]+k:04d}.jpg')
