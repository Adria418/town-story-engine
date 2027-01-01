"""finish the pictures full screen (1080x1920) with the film look, name tags and speech bubbles.  python still_post.py DRAWN OUT"""
import sys,types,json,glob,os,cv2,math,numpy as np
from PIL import Image,ImageDraw
HERE=os.path.dirname(os.path.abspath(__file__));W,H=1080,int(os.environ.get('PIC_H','1920'))
src=open(HERE+'/scenes.py').read();SAY=eval(src[src.index('SAY=')+4:])
S=types.ModuleType('shots');sys.modules['shots']=S;S.OUTSIDE=();S.ORDER=[];S.START={};S.DARK={};S.SAY={}
sys.path.append(HERE+'/../mom_birthday');import post as P
NAMES=dict(P.NAMES,dad='Dad');yy,xx=np.mgrid[0:H,0:W].astype(np.float32);X,Y=xx/W,yy/H;smooth=P.smooth
def grade(a):
    """film look: corners and creases a little darker, soft glow round lights, gentle contrast, rich colours, dark screen edges"""
    q=(W//4,H//4);sm=cv2.resize(a.mean(2),q,interpolation=cv2.INTER_AREA);ao=sum(np.clip(cv2.GaussianBlur(sm,(0,0),r)-sm,0,.25)*w for r,w in ((4,.9),(11,.7)));a=a*(1-.9*cv2.resize(ao,(W,H)))[...,None]
    pk=a.max(2,keepdims=True);hi=cv2.resize(a*np.clip((pk-.66)/.30,0,1)**1.6,q,interpolation=cv2.INTER_AREA);g=cv2.GaussianBlur(hi,(0,0),3)*.16+cv2.GaussianBlur(hi,(0,0),10)*.26+cv2.GaussianBlur(hi,(0,0),30)*.24+cv2.GaussianBlur(hi,(0,0),70)*.14          # bloom: bright lights spill a soft glow, small to very wide
    h=cv2.GaussianBlur(hi.max(2),(0,0),14)[...,None]*np.array([.10,.28,.75],np.float32)*.16
    a=np.clip(a+cv2.resize(g+h,(W,H)),0,1.2);a=a/(1+np.clip(a-.8,0,1)*.45);h=cv2.cvtColor(np.clip(a,0,1).astype(np.float32),cv2.COLOR_BGR2HSV);h[...,1]=np.clip(h[...,1]*(1+.15*(1-h[...,1])),0,.97);a=cv2.cvtColor(h,cv2.COLOR_HSV2BGR)**.87;a=a*.72+smooth(a,-.02,1.02)*.28
    L=a.mean(2,keepdims=True);sh=(1-np.clip(L*2.4,0,1))**1.3;hl=smooth(L,.35,.95);a=a+sh*np.array([.034,.020,-.004],np.float32)+hl*np.array([-.055,.0,.022],np.float32);a=a*.965+.012
    v=np.clip(1.04-np.abs(X*2-1)**3*.42,0,1)*np.clip(1.03-np.abs(Y*2-1)**4*.5,0,1);return np.clip(a,0,1)*v[...,None]
def text(im,s,t,heads,dim=1.,b=None):
    """name tags and the speech bubble, kept clear of the phone buttons at the top and bottom"""
    I=Image.fromarray((np.clip(im,0,1)[...,::-1]*255).astype(np.uint8)).convert('RGBA');ov=Image.new('RGBA',(W,H),(0,0,0,0));D=ImageDraw.Draw(ov);tops={k:(p[0][0]*W,(1-p[0][1])*H) for k,p in heads.items() if .04<p[1][0]<.96 and .05<p[1][1]<1};NF,BF=P.NF,P.BF
    for k,(x,y) in tops.items(): w=NF.getlength(NAMES[k])+26;x=min(max(x,w/2+10),W-w/2-10);D.rounded_rectangle((x-w/2,y-52,x+w/2,y-12),11,fill=(8,12,24,125));D.text((x,y-32),NAMES[k],font=NF,fill=(255,255,255,255),anchor='mm')
    if b and b[2]<=t<=b[3] and b[0] in tops:
        who,tx,a,e=b;x,y=tops[who];u=min(1,(t-a)/.18);o=min(1,(e-t)/.15);sc=.6+.4*(1-(1-u)**3)+.06*math.sin(math.pi*u);L=P.wrap(tx,600);bw=max(BF.getlength(l) for l in L)+66;bh=len(L)*60+40;cx=min(max(x+(W/2-x)*.25,bw/2+34),W-bw/2-34);bot=y-76
        for k,(x2,y2) in tops.items():
            if k!=who and abs(x2-cx)<bw/2+90: bot=min(bot,y2-76)
        bot=max(bot,bh+150);bx=min(max(x,cx-bw/2+60),cx+bw/2-60);tip=(x+(cx-x)*.1,min(y-58,bot+150));tri=[(bx-22,bot-8),(bx+22,bot-8),tip]
        B=Image.new('RGBA',(W,H),(0,0,0,0));q=ImageDraw.Draw(B);W_=(250,252,255,255);K=(14,16,24,255);q.rounded_rectangle((cx-bw/2,bot-bh,cx+bw/2,bot),34,fill=W_,outline=K,width=8);q.polygon(tri,fill=W_);q.line([tri[0],tip,tri[1]],fill=K,width=8,joint='curve')
        for j,l in enumerate(L): q.text((cx,bot-bh+50+60*j),l,font=BF,fill=K,anchor='mm')
        if sc!=1: nb=B.resize((int(W*sc),int(H*sc)),Image.LANCZOS);B=Image.new('RGBA',(W,H),(0,0,0,0));B.paste(nb,(int(tip[0]*(1-sc)),int(tip[1]*(1-sc))))
        if o<1: B.putalpha(B.getchannel('A').point(lambda v:int(v*max(0,o))))
        ov.alpha_composite(B)
    if dim<1: ov.putalpha(ov.getchannel('A').point(lambda v:int(v*max(0,dim))))
    return Image.alpha_composite(I,ov).convert('RGB')
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    d,out=sys.argv[1:3];os.makedirs(out,exist_ok=True)
    def one(f):
        s=os.path.basename(f)[:-4];im=cv2.resize(cv2.imread(f).astype(np.float32)/255,(W,H),interpolation=cv2.INTER_CUBIC).clip(0,1);im=grade(im);im=im+(im-cv2.GaussianBlur(im,(0,0),1.5))*.3
        text(im,s,1.,json.load(open(f[:-4]+'.json')),1.,(*SAY[s],0,9) if s in SAY else None).save(f'{out}/{s}.jpg',quality=92)
    list(ThreadPoolExecutor(4).map(one,sorted(glob.glob(d+'/n*.jpg'))))
