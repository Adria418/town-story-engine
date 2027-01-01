"""moving faces for KEEP THE LIGHT ON. look() paints one face decal (512 px, see-through) from numbers, so a face can blink, look around, frown and cry smoothly.
   kind 'milo' = Milo's own tiny dots and long line (only he has it), 'classic' = the Roblox smile face everybody else has."""
import os,math,numpy as np
from PIL import Image,ImageDraw
Z=2;N=512;INK=(22,20,24,255)
def look(path,kind,smile=.5,open_=1.,gx=0.,gy=0.,sad=0.,tear=None,tear2=None,mouth=0.,lid=0.):
    """smile -1..1, open_ 0 shut..1, gx/gy where the eyes look, sad 0..1 inner brows up, tear 0..1 how far it has run, mouth 0..1 open"""
    if os.path.exists(path): return path
    S=N*Z;im=Image.new('RGBA',(S,S),(22,20,24,0));d=ImageDraw.Draw(im);P=lambda x,y:(x*S/256,y*S/256)
    def line(pts,w):
        q=[P(*p) for p in pts];d.line(q,fill=INK,width=int(w*S/256),joint='curve')
        for x,y in (q[0],q[-1]): r=w*S/512;d.ellipse((x-r,y-r,x+r,y+r),fill=INK)
    if kind=='milo':
        eyes=((66,110),(196,101));r=(5.7,5.7);x0,y0,x1,y1=52,145,216,130;mw=7.5;bl=17;by=25
    else:
        eyes=((101,84),(155,84));r=(7.5,14);x0,y0,x1,y1=78,148,178,148;mw=6.5;bl=15;by=27
    for k,(x,y) in enumerate(eyes):
        x+=gx*(7 if kind=='milo' else 4);y+=gy*5;ry=r[1]*max(0,open_)
        if open_<.22: line([(x-r[0]*1.5+i*r[0]*.5,y+2.2*math.sin(math.pi*i/6)) for i in range(7)],3.6)
        else:
            a,b=P(x-r[0],y-ry),P(x+r[0],y+ry);d.ellipse((*a,*b),fill=INK)
            if kind!='milo': h=2.3;a,b=P(x-3.2-h,y-ry*.45-h),P(x-3.2+h,y-ry*.45+h);d.ellipse((*a,*b),fill=(255,255,255,235))
        if sad>.02:
            s=-1 if k==0 else 1;bx=x-gx*3;line([(bx+s*bl*(u-.5),y-by+gy*2+sad*10*(u-.45)+(1-sad)*2) for u in (0,.5,1)],5)
    m=[]
    for i in range(25):
        u=i/24;c=1-(2*u-1)**2;k=(20 if kind=='milo' else 44)*smile
        m.append((x0+(x1-x0)*u,y0+(y1-y0)*u+k*(c-.45)))
    if mouth>.04:
        cx,cy=(x0+x1)/2,(y0+y1)/2+4;w=13+9*max(0,smile);h=4+13*mouth;a,b=P(cx-w,cy-h),P(cx+w,cy+h);d.ellipse((*a,*b),fill=INK)
    else:
        line(m,mw)
        if kind!='milo' and smile>.15:
            pass
    for tr,(x,y) in ((tear,eyes[1]),(tear2,eyes[0])):
        if tr is None or tr<=0: continue
        x+=4;ya=y+r[1]+5;yb=ya+tr*(198-ya);ov=Image.new('RGBA',(S,S),(0,0,0,0));o=ImageDraw.Draw(ov);w=4
        o.line([P(x,ya),P(x+1,yb)],fill=(170,215,255,150),width=int(w*S/256));g=7;a,b=P(x+1-g,yb-g*1.1),P(x+1+g,yb+g*1.3);o.ellipse((*a,*b),fill=(205,235,255,235));a,b=P(x-1.6,yb-2.5),P(x+1.2,yb+.6);o.ellipse((*a,*b),fill=(255,255,255,255));im=Image.alpha_composite(im,ov)
    os.makedirs(os.path.dirname(path),exist_ok=True);im.resize((N,N),Image.LANCZOS).save(path);return path
def name(d,kind,**k):
    q={a:(None if b is None else round(round(b*25)/25,2)) for a,b in k.items()};return look(d+kind+'_'+'_'.join(f'{a}{b}' for a,b in sorted(q.items()))+'.png',kind,**q)
if __name__=='__main__':
    D='/dev/shm/kl/facetest/';R=[]
    for kind,c in (('milo',(245,205,48)),('classic',(255,221,180))):
        for i,k in enumerate((dict(smile=0),dict(smile=.7),dict(smile=-.7,sad=1),dict(smile=-.9,sad=1,tear=.6),dict(smile=.5,sad=.8,tear=.9,open_=.6),dict(smile=.6,open_=0),dict(smile=.4,mouth=.7,gx=1),dict(smile=-.3,sad=.6,gx=-1,gy=.5))):
            f=name(D,kind,**k);b=Image.new('RGBA',(512,512),c+(255,));b.alpha_composite(Image.open(f));R.append(b.resize((230,230)))
    o=Image.new('RGB',(230*9,460),'white')
    for i,r in enumerate(R): o.paste(r.convert('RGB'),(i%8*230,i//8*230))
    for j,a in enumerate(('noob','dad_rain')):
        b=Image.new('RGBA',(256,256),((245,205,48) if j==0 else (255,221,180))+(255,));b.alpha_composite(Image.open(f'/home/user/cocajolaoffical/town-story-engine/assets/avatars_classic/{a}/face.png'));o.paste(b.convert('RGB').resize((230,230)),(230*8,230*j))
    o.save('/dev/shm/kl/facetest.png')
