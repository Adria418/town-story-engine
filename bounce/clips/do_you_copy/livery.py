"""paint jobs for the race cars: flat pictures that get wrapped on the body. Every brand is made up."""
import os,math
from PIL import Image,ImageDraw,ImageFont
FD='/home/user/cocajolaoffical/town-story-engine/assets/fonts/';OUT='/dev/shm/kl/skin/';S=230;AA=2;X0,X1,ZT,YH=-4.7,4.4,2.8,2.0
F=lambda s,f='Montserrat-900.ttf':ImageFont.truetype(FD+f,max(6,int(s)))
LOOKS=dict(dad=dict(no='08',base='#f5f7fb',a='#1f4fc4',b='#e5342c',dark='#122f86',main='BRICK MART',sub='OPEN ALL NIGHT',name="MILO'S DAD"),
 green=dict(no='31',base='#1f9a55',a='#0f3f2a',b='#ffd23a',dark='#0a2a1c',main='FROG FUEL',sub='HOP TO IT',name='R. REED'),
 orange=dict(no='66',base='#ff8a1f',a='#1a2030',b='#ffffff',dark='#10141f',main='CHEESE PUFFERS',sub='EXTRA PUFFY',name='T. BOLT'),
 purple=dict(no='52',base='#6a3bd0',a='#ff5db1',b='#ffffff',dark='#2c1566',main='GUMMY TOWN',sub='CHEW CHEW',name='J. BLOCK'),
 yellow=dict(no='70',base='#ffd02e',a='#15181f',b='#e5342c',dark='#0c0e13',main='QUACK TOOLS',sub='FIX IT FAST',name='D. QUILL'),
 black=dict(no='13',base='#1c2029',a='#e5342c',b='#f5f7fb',dark='#08090c',main='MOON COLA',sub='OUT OF THIS WORLD',name='S. STONE'))
def word(t,size,fill,edge=None,ew=0,shear=0.,edge2=None,ew2=0,font='Montserrat-900.ttf'):
    f=F(size,font);p=int(ew+ew2+size*.25);b=f.getbbox(t);w,h=b[2]-b[0]+2*p,b[3]-b[1]+2*p;I=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(I);o=(p-b[0],p-b[1])
    if ew2: d.text(o,t,font=f,fill=edge2,stroke_width=int(ew+ew2),stroke_fill=edge2)
    if ew: d.text(o,t,font=f,fill=edge,stroke_width=int(ew),stroke_fill=edge)
    d.text(o,t,font=f,fill=fill)
    if shear: k=int(h*shear);I=I.transform((w+k,h),Image.AFFINE,(1,shear,-k,0,1,0),Image.BICUBIC)
    return I
def fit(I,w,h): k=min(w/I.width,h/I.height);return I.resize((max(1,int(I.width*k)),max(1,int(I.height*k))),Image.LANCZOS)
def badge(t,w,h,bg,fg,shape='box',edge='#ffffff',sub=None,subfg=None):
    w,h=int(w),int(h);I=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(I);e=max(2,int(h*.06))
    (d.ellipse if shape=='oval' else d.rounded_rectangle)((0,0,w-1,h-1),**({} if shape=='oval' else dict(radius=int(h*.16))),fill=edge);(d.ellipse if shape=='oval' else d.rounded_rectangle)((e,e,w-1-e,h-1-e),**({} if shape=='oval' else dict(radius=int(h*.12))),fill=bg)
    a=fit(word(t,h,fg),w*(.80 if shape=='oval' else .92),h*(.52 if sub else .74));I.alpha_composite(a,((w-a.width)//2,int((h*(.42 if sub else .5))-a.height/2)))
    if sub: a=fit(word(sub,h*.3,subfg or fg),w*.6,h*.24);I.alpha_composite(a,((w-a.width)//2,int(h*.74-a.height/2)))
    return I
class Sheet:
    """a picture measured in car units; flip: the front of the car is on the right (seen from the other side)"""
    def __init__(s,x0,x1,z0,z1,bg,flip=False): s.x0,s.x1,s.z0,s.z1,s.flip=x0,x1,z0,z1,flip;s.k=S*AA;s.I=Image.new('RGBA',(int((x1-x0)*s.k),int((z1-z0)*s.k)),bg);s.d=ImageDraw.Draw(s.I)
    def p(s,x,z): u=(x-s.x0)*s.k;return (s.I.width-u if s.flip else u,(s.z1-z)*s.k)
    def poly(s,P,c): s.d.polygon([s.p(*a) for a in P],fill=c)
    def swoosh(s,a,b,c,w,col,n=40):
        """a curved stripe a->c bending through b, fat in the middle, sharp at the end"""
        U,V=[],[]
        for i in range(n+1):
            t=i/n;x=(1-t)**2*a[0]+2*t*(1-t)*b[0]+t*t*c[0];z=(1-t)**2*a[1]+2*t*(1-t)*b[1]+t*t*c[1];dx=2*(1-t)*(b[0]-a[0])+2*t*(c[0]-b[0]);dz=2*(1-t)*(b[1]-a[1])+2*t*(c[1]-b[1]);l=math.hypot(dx,dz) or 1;h=w*(1-t)**.7/2;U.append((x-dz/l*h,z+dx/l*h));V.append((x+dz/l*h,z-dx/l*h))
        s.poly(U+V[::-1],col)
    def put(s,I,x,z,w,h,rot=0):
        a=fit(I,w*s.k,h*s.k);a=a.rotate(rot,expand=True,resample=Image.BICUBIC) if rot else a;u,v=s.p(x,z);s.I.alpha_composite(a,(max(0,int(u-a.width/2)),max(0,int(v-a.height/2))))
    def save(s,f): s.I.convert('RGB').resize((s.I.width//AA,s.I.height//AA),Image.LANCZOS).save(f)
STICK=[('BOLT','#ffd23a','#15181f'),('OCTO OIL','#e5342c','#ffffff'),('SPARKY','#15181f','#ffd23a'),('ZAP!','#3fa9ff','#ffffff'),('PISTON PETE','#ffffff','#e5342c'),('GEAR UP','#1f9a55','#ffffff'),('TUBBY TIRES','#15181f','#ffffff'),('WRENCHY','#ff8a1f','#15181f')]
def make(k):
    """draws the five pictures of one car; returns their names"""
    L=LOOKS[k];R=dict();base,a,b,dk=L['base'],L['a'],L['b'],L['dark'];num=lambda h:word(L['no'],h,b,'#ffffff' if b!='#ffffff' else dk,h*.045,.22,dk if b!='#ffffff' else '#ffffff',h*.035)
    f=lambda n:f'{OUT}{k}_{n}.png'
    if all(os.path.exists(f(n)) for n in ('L','R','T','F','B')): return {n:f(n) for n in ('L','R','T','F','B')}
    for n in 'LR':
        s=Sheet(X0,X1,0,ZT,base,n=='R')
        s.poly([(-4.7,0),(-4.7,.98),(-3.9,.80),(-3.0,.70),(-1.6,.50),(.5,.36),(4.4,.32),(4.4,0)],a);s.poly([(-4.7,0),(-4.7,.30),(4.4,.20),(4.4,0)],dk)
        for A,B,C,w,c in (((-4.6,1.02),(-2.6,1.02),(-.4,1.78),.16,b),((-3.9,.62),(-1.4,.66),(1.2,1.72),.34,a),((-2.2,.42),(.2,.50),(2.5,1.66),.24,a),((-1.6,.50),(.6,.62),(2.1,1.62),.07,b),((-.6,.36),(1.6,.44),(3.9,1.60),.22,a),((.4,.34),(2.2,.46),(4.3,1.28),.08,b),((1.6,.30),(3.2,.40),(4.4,.96),.20,a)): s.swoosh(A,B,C,w,c)
        s.poly([(4.4,.3),(4.4,1.8),(4.06,1.8),(3.72,.3)],a);s.poly([(4.02,1.8),(3.94,1.8),(3.60,.3),(3.68,.3)],b)
        s.poly([(-1.4,1.62),(.2,2.8),(3.5,2.8),(3.5,1.70)],a)                                         # roof posts in the second colour
        s.put(num(s.k*1.1),-.14,.98,2.2,1.36)
        for i,(t,g,h) in enumerate(STICK): s.put(badge(t,300,110,g,h,edge=g),-1.66+.43*(i%2),1.40-.165*(i//2),.40,.15)
        s.put(badge('CRUNCHY-O\'S',620,230,'#ffd23a','#1a2030',edge='#1a2030'),1.48,1.42,1.0,.38);s.put(badge(L['main'],460,260,a,'#ffffff','oval'),1.18,.80,.74,.42);s.put(badge('MOON MAYO',420,230,'#2b3fa0','#ffffff','oval'),3.52,1.40,.62,.34)
        s.put(word('Zoomies',120,b,'#ffffff',8,.25),3.56,.98,.72,.26);s.put(word(L['name'],100,'#ffffff','#10141f',5),.98,2.385,1.5,.125)
        s.save(f(n))
    s=Sheet(X0,X1,-YH,YH,base)                                                                            # from above: front on the left
    for g in (-1,1):
        s.poly([(-4.7,g*2),(-4.7,g*1.0),(-3.6,g*1.30),(-1.0,g*1.62),(4.4,g*1.72),(4.4,g*2)],a);s.swoosh((-4.6,g*.92),(-2.6,g*1.22),(-.9,g*1.52),.20,b);s.swoosh((-4.5,g*.72),(-2.8,g*1.02),(-1.3,g*1.34),.07,a)
        s.poly([(-.3,g*2),(-.3,g*.98),(1.7,g*.80),(2.3,g*2)],a);s.swoosh((-.35,g*.88),(.6,g*.82),(1.7,g*.55),.10,b)
    s.put(badge(L['main'],900,470,a,'#ffffff','oval',sub=L['sub'],subfg='#ffd23a' if a!='#ffd23a' else '#15181f'),-2.62,0,2.05,1.08,-90)
    s.put(word(L['main'].split()[0],200,dk),-3.72,0,1.5,.3,-90);s.put(num(s.k*1.5),.95,0,1.75,1.42);s.put(badge(L['main'],700,300,a,'#ffffff','oval'),3.68,0,1.2,.42,-90);s.save(f('T'))
    s=Sheet(-YH,YH,0,1.5,a);s.poly([(-2,1.5),(-2,.99),(2,.99),(2,1.5)],base);s.poly([(-2,.99),(2,.99),(2,.93),(-2,.93)],b)                                       # the nose
    G=[(-1.0,.80),(1.0,.80),(.84,.34),(-.84,.34)];s.poly([(x*1.07,.57+(z-.57)*1.18) for x,z in G],'#ffffff' if a!='#ffffff' else dk);s.poly(G,'#0a0c12')
    for j in range(5):
        for i in range(-9,10):
            x,z=i*.115+(j%2)*.0575,.39+j*.092
            if abs(x)<.80+.16*(z-.34)/.46: s.d.polygon([(s.p(x,z)[0]+.053*s.k*math.cos(h*PI3+.5236),s.p(x,z)[1]+.053*s.k*math.sin(h*PI3+.5236)) for h in range(6)],outline='#39414f',width=5)
    for g in (-1,1): s.poly([(g*1.14,.74),(g*1.72,.66),(g*1.66,.34),(g*1.06,.34)],'#0a0c12')
    s.put(word('COMET',150,'#ffffff'),0,.875,.62,.10);s.save(f('F'))
    s=Sheet(-YH,YH,0,1.9,a);s.poly([(-2,1.9),(-2,1.02),(2,1.02),(2,1.9)],base);s.poly([(-2,1.02),(2,1.02),(2,.95),(-2,.95)],b);s.poly([(-2,.42),(2,.42),(2,0),(-2,0)],'#10131a')        # the tail
    for g in (-1,1): s.poly([(g*.86,1.46),(g*1.66,1.50),(g*1.62,1.18),(g*.96,1.18)],'#2a0808');s.poly([(g*.92,1.42),(g*1.60,1.45),(g*1.57,1.23),(g*1.0,1.23)],'#ff3b30')
    s.put(word(L['main'],200,dk),0,1.34,1.45,.24);s.put(badge('SAVE ME A HUG' if k=='dad' else L['sub'],600,160,'#ffffff','#10141f'),0,.68,1.5,.32);s.save(f('B'))
    return {n:f(n) for n in ('L','R','T','F','B')}
PI3=math.pi/3
def tyre():
    """the side of a tyre with yellow letters round it"""
    f=OUT+'tyre.png'
    if os.path.exists(f): return f
    n=1024;I=Image.new('RGBA',(n,n),'#14161c');d=ImageDraw.Draw(I)
    for r in (.985,.93,.63): d.ellipse([n/2*(1-r)]*2+[n/2*(1+r)]*2,outline='#232733',width=6)
    for a0,t in ((0,'TUBBY TIRES'),(180,'GRIPPY GP')):
        ft=F(104);W=sum(ft.getlength(c) for c in t);x=-W/2
        for c in t:
            w=ft.getlength(c);a=math.degrees((x+w/2)/(n/2*.79))+a0;g=Image.new('RGBA',(n,n),(0,0,0,0));ImageDraw.Draw(g).text((n/2,n/2-n/2*.79),c,font=ft,fill='#ffd02e',anchor='mm');I.alpha_composite(g.rotate(-a,Image.BICUBIC));x+=w
    I.convert('RGB').save(f);return f
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True);[print(make(k)) for k in LOOKS];tyre()
