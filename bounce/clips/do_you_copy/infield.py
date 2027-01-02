"""Everything round the track, so no side of a picture is ever empty: pit wall, pit lane, two-storey garages with team banners and people on the balcony, team trucks, tents, a lit score tower;
and behind the cars the road curves away in front of one more packed stand, with a lit sign across the track, floodlights, trees and the city at night"""
from track import *
TEAM=(('BRICK','#1f49c8','#f4f6fa'),('FROG','#2f8f5b','#ffd23a'),('GUMMY','#e86aa0','#f4f6fa'),('TUBBY','#ffd23a','#14171f'),('CHEESE','#ff8a2a','#14171f'),('ROCKET','#c62f2a','#f4f6fa'))
def board(t,bg,fg,w,h,glow_=.35):
    f=f'/dev/shm/kl/skin/team_{t.replace(" ","_")}_{w}x{h}.png'
    if not os.path.exists(f): im=Image.new('RGB',(960,int(960*h/w)),bg);g=LV.fit(LV.word(t,120,fg),880,int(960*h/w*.8));im.paste(g,(480-g.width//2,im.height//2-g.height//2),g);tmp=f+f'.{os.getpid()}.png';im.save(tmp);os.replace(tmp,f)
    me=bpy.data.meshes.new('board');me.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[],[(0,1,2,3)]);u=me.uv_layers.new();[setattr(u.data[i],'uv',v) for i,v in enumerate(((0,0),(1,0),(1,1),(0,1)))];me.materials.append(skin(f,.4,.3,glow_));return me
def ring(c,r0,r1,z0,z1,a0,a1,m,n=40):
    """a curved block: part of a big circle"""
    V=[];F_=[]
    for i in range(n+1): a=a0+(a1-a0)*i/n;x,y=math.cos(a),math.sin(a);V+=[(c[0]+x*r0,c[1]+y*r0,z0),(c[0]+x*r1,c[1]+y*r1,z0),(c[0]+x*r1,c[1]+y*r1,z1),(c[0]+x*r0,c[1]+y*r0,z1)]
    for i in range(n): k=i*4;F_+=[(k+a_,k+b_,k+4+b_,k+4+a_) for a_,b_ in ((0,1),(1,2),(2,3),(3,0))]
    me=bpy.data.meshes.new('ring');me.from_pydata(V,[],F_);me.materials.append(m);o=bpy.data.objects.new('ring',me);sc.collection.objects.link(o);return o
def infield(x0,x1):
    """the pit side, all along the track"""
    R=random.Random(21);Y=21;L=x1-x0;cx=(x0+x1)/2;P=fans(16,31,True);wh=mat('#e6e9ee',.5);dk=mat('#39435c',.6);n=int(L/24)
    box(cx,Y+8,1.3,L,.9,2.6,wh,0);box(cx,Y+8,2.66,L,1.,.18,mat('#c3262e',.4),0);PB=[board(t,b,f,11,2) for t,b,f in TEAM];[put(PB[i%6],x0+8+i*13.,Y+7.5,1.35) for i in range(int(L/13))]                     # pit wall with boards
    box(cx,Y+18,.02,L,15,.06,mat('#4a5263',.35),0);many([(x0+i*8,Y+11.5,.07,4,.25,.02) for i in range(int(L/8))],mat('#e9edf4',.4,.1));y=Y+27                                     # pit lane
    box(cx,y+7,6.5,L,12,13,mat('#8f9ab2',.6),0);box(cx,y+5.5,13.3,L+2,17,.6,wh,0);box(cx,y-1.2,6.9,L,4.6,.5,wh,0);many([(cx,y-3.3,z,L,.10,.10) for z in (8.1,8.8)]+[(x0+i*3,y-3.3,8.,.10,.10,1.8) for i in range(int(L/3))],mat('#c9d0dc',.3))
    TB=[board(t,b,f,13,2.3,.6) for t,b,f in TEAM];many([(x0+12+i*24,y+.95,2.9,15,.3,5.6) for i in range(n)],mat('#ffd9a0',.5,2.2));many([(x0+12+i*24+d,y+.7,2.9,.7,.5,5.8) for i in range(n) for d in (-7.8,7.8)],dk);many([(x0+12+i*24+d,y+.9,10.4,4.6,.3,3.2) for i in range(n) for d in (-6,0,6)],mat('#ffe2ac',.3,1.5))   # lit garages, lit windows upstairs
    for i in range(n):
        x=x0+12+i*24;put(TB[i%6],x,y-3.45,7.4+.9,0);bl=mat(TEAM[i%6][1],.5)
        many([(x-5,y-.3,1.,2.4,1.6,2.),(x+5.4,y-.4,1.3,1.8,1.5,2.6)],bl);many([(x-1.4,y-.2,.5+j*.95,1.9,1.9,.85) for j in range(3)],mat('#14171f',.6))                                 # tool chests and piles of tyres
        for d in range(5): put(R.choice(P),x-8+d*4+R.uniform(-1,1),y-2.,7.1,PI+R.uniform(-.3,.3),.95)
        for d in range(2): put(R.choice(P),x+R.uniform(-7,7),y-5-R.uniform(0,3),.1,PI+R.uniform(-.5,.5),.95)
    TR=proto([(0,0,5.6,26,6.5,8.2,'#e9edf4'),(0,-3.3,3.4,26,.1,1.2,'#1f49c8'),(15.6,0,3.9,5.,6.,5.6,'#1f49c8'),(17.,0,5.3,2.4,6.1,1.8,'#101a30')]+[(k,s*2.6,1.1,2.2,1.,2.2,'#14171f') for k in (-10,-7,9,16) for s in (-1,1)],'rig');TE_=[proto([(0,0,3,.3,.3,6,'#c9d0dc')]+[(0,0,5.2+j*.8,11-j*2.6,11-j*2.6,.85,c) for j in range(4)],'tent') for c in ('#c3262e','#f4f6fa','#ffd23a','#1f49c8')]
    for i in range(int(L/38)): put(TR,x0+20+i*38,y+27,0);put(TE_[i%4],x0+38+i*38,y+38,0,.3)
def pylon(x,y):
    """tall score tower with the numbers of the cars, lit up"""
    box(x,y,24,7,5,48,mat('#1a2240',.5),0);box(x,y,49.5,8.5,6.5,3.4,mat('#c62f2a',.4,.5),0)
    for i,(n_,c) in enumerate(zip(('08','47','22','61','15','90','33','12'),('#ffd23a',)+('#f4f6fa',)*7)):
        me=board(n_,'#0c1220',c,6,4.6,2.2)
        for dx,dy,a in ((0,-2.56,0),(-3.56,0,-PI/2)): o=put(me,x+dx,y+dy,44.5-i*5.2,a);o.scale=(1 if a==0 else .75,1,1)
def bend(x1,a1=.55,rows=13):
    """the end of the straight: the road turns left round the grass, with one more full stand all round the outside"""
    c=(x1,21+50);a0=-PI/2;R=random.Random(5);ring(c,50,95,-.14,.0,a0,a1,asphalt());ring(c,51,51.5,.0,.05,a0,a1,mat('#e9edf4',.4,.05));ring(c,93.4,93.9,.0,.05,a0,a1,mat('#e9edf4',.4,.05));ring(c,95,107,-.1,.0,a0,a1,mat('#2f6b34',.7));ring(c,106.5,107.7,0,5,a0,a1,mat('#e6e9ee',.5));ring(c,106.4,106.5,1.2,3.8,a0,a1,mat('#1f49c8',.45,.15));P=fans(26,17,True)
    st=mat('#6f7a90',.75);r=112;[ring(c,r+i*2.6,r+i*2.6+2.6,0,5.4+i*1.9,a0,a1,st) for i in range(rows)]
    for i in range(rows):
        ra=r+i*2.6+.8;a=a0
        while a<a1:
            if R.random()<.95 and (a*9)%1>.07: put(R.choice(P),c[0]+ra*math.cos(a),c[1]+ra*math.sin(a),5.4+i*1.9,a+PI/2+R.uniform(-.3,.3),R.uniform(.86,1.05))
            a+=2.6/ra*R.uniform(.92,1.1)
    rb=r+rows*2.6;t=5.4+rows*1.9;ring(c,rb,rb+8,0,t+9,a0,a1,mat('#39435c',.7));ring(c,rb-.3,rb,t+3.2,t+7.2,a0,a1,mat('#ffe2ac',.4,1.2));ring(c,rb-9,rb+9,t+12.,t+12.8,a0,a1,mat('#e6e9ee',.5));ring(c,rb-9.1,rb-8.9,t+11.4,t+12.1,a0,a1,mat('#fff3da',.4,5.))
    for a in (-1.35,-.75,-.15,.4): tower(c[0]+(rb+16)*math.cos(a),c[1]+(rb+16)*math.sin(a),(c[0]+80*math.cos(a),c[1]+80*math.sin(a),4),90000)
    box(c[0]+30,c[1]+30,-.16,160,160,.1,mat('#2f6b34',.8),0)
    T=proto([(0,0,3,1.4,1.4,6,'#4a3527'),(0,0,9.5,8,8,8,'#24503a'),(1.,.6,14.5,5.4,5.4,4,'#2f6346')],'tree')
    for _ in range(150): a=R.uniform(-1.7,2.4);d=R.uniform(rb+26,rb+70);put(T,c[0]+d*math.cos(a),c[1]+d*math.sin(a),0,R.uniform(0,6),R.uniform(1.2,2.2))
    for i in range(10): put(T,c[0]+R.uniform(-30,26),c[1]+R.uniform(-26,40),0,R.uniform(0,6),R.uniform(.9,1.4))
    for i in range(46):                                                            # the city far away, windows lit
        a=-1.75+i*.10+R.uniform(-.03,.03);d=R.uniform(330,430);w,h=R.uniform(16,30),R.uniform(40,118);B=[(0,0,h/2,w,w,h,'#2a3557')]+[(-w/2-.1,-w/2+2.5+p*3.6,4+q_*6.5,.2,1.7,2.6,'#ffdf9a',2.) for q_ in range(int(h/6.5)) for p in range(int(w/3.6)) if R.random()<.42];put(proto(B,'city'),c[0]+d*math.cos(a),c[1]+d*math.sin(a),0,a)
def gantry(x,t='MIDNIGHT CUP'):
    """a lit sign right across the road"""
    st=mat('#8d97ab',.35);[box(x,y,8.5,1.6,1.6,17,st,0) for y in (-27,24)];box(x,-1.5,17.5,1.6,54,1.,st,0);box(x,-1.5,23.5,1.6,54,1.,st,0);many([(x,-26+i*4,20.5,.5,.5,6) for i in range(13)],st);put(board(t,'#14171f','#ffd23a',46,5,1.6),x-.95,-1.5,20.5,-PI/2);many([(x-1.2,-22+i*6,16.7,.8,2.4,.4) for i in range(7)],emit('#fff3da',9.))
def rich(x0,x1,sign=None,score=None):
    infield(x0,x1);bend(x1)
    if sign is not None: gantry(sign)
    if score is not None: pylon(score,21+17)
