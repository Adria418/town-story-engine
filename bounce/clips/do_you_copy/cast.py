"""Everyone else in DO YOU COPY?: Mom in the team shirt, the track crew in red (after the user's photos), Milo with his headset, Dad after the crash."""
from flip import *
RD,WH,BK,NV,BL,YL='#c8202c','#eef1f5','#14171f','#26314f','#1f49c8','#ffd23a';SKIN='#f5cd30'
def brush(im):
    d=ImageDraw.Draw(im)
    def R(p,s,x0,y0,x1,y1,c):
        for q_ in ([p] if p in ('Torso','Left Arm','Right Arm','Left Leg','Right Leg') else [f'Left {p}',f'Right {p}']):
            for k in s: X,Y,W,H=CELL[q_,k];d.rectangle((X+x0*W,Y+y0*H,X+x1*W-1,Y+y1*H-1),fill=c)
    def T(p,s,t,cx,cy,h,c,bg=None,pad=.3):
        X,Y,W,H=CELL[p,s];g=LV.word(t,int(h*3),c);g=g.crop(g.getbbox());g=g.resize((max(1,int(g.width*h/g.height)),int(h)),Image.LANCZOS);x,y=int(X+cx*W-g.width/2),int(Y+cy*H-h/2);e=int(h*pad)
        if bg: d.rounded_rectangle((x-e,y-e,x+g.width+e,y+h+e),int(h*.35),fill=bg)
        im.paste(g,(x,y),g)
    return R,T,d
def outfit(w,name,fn):
    f=f'/dev/shm/kl/skin/{name}.png'
    if not os.path.exists(f): im=Image.new('RGB',(AW,AH),WH);fn(*brush(im));im=im.resize((AW//2,AH//2),Image.LANCZOS);g=f+f'.{os.getpid()}.png';im.save(g);os.replace(g,f)
    return suit(w,f)
def _team(R,T,d):
    R('Torso','FBLR',0,0,1,1,WH);R('Torso','LR',0,0,1,1,BL);R('Torso','FB',0,0,.07,1,BL);R('Torso','FB',.93,0,1,1,BL);R('Torso','FB',.07,0,.095,1,RD);R('Torso','FB',.905,0,.93,1,RD);R('Torso','TD',0,0,1,1,WH);R('Torso','F',.34,0,.66,.05,SKIN);R('Torso','F',.37,.05,.63,.08,BL);R('Torso','FBLR',0,.965,1,1,RD)
    T('Torso','F','MILO\'S DAD',.5,.19,40,BL);T('Torso','F','08',.5,.47,150,'#e0322e');T('Torso','F','BRICK MART',.5,.75,42,WH,BL);T('Torso','B','GO DAD!',.5,.20,54,BL);T('Torso','B','08',.5,.55,210,'#e0322e')
    R('Arm','FBLRD',0,0,1,1,SKIN);R('Arm','FBLRT',0,0,1,.36,BL);R('Arm','FBLR',0,.36,1,.39,RD);R('Arm','T',0,0,1,1,BL);T('Left Arm','L','08',.5,.19,60,WH);T('Right Arm','R','08',.5,.19,60,WH)
    R('Leg','FBLRTD',0,0,1,1,'#2d4a7c');R('Leg','FBLR',0,.84,1,1,'#eef1f5');R('Leg','FBLR',0,.95,1,1,RD);R('Leg','F',.1,.05,.45,.07,'#4a6aa4');R('Leg','LR',.48,0,.52,.84,'#213a66')
def team_mom(size=.98):
    """Mom: a new person, in Dad's team shirt"""
    w=Who('mom',size,'mom',5);outfit(w,'team_mom',_team)
    for o in w.r['collection'].objects:
        if o.type=='MESH' and o not in w.r['parts'].values():
            m=mat('#8a3b22',.5);m.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=.15;o.data.materials.clear();o.data.materials.append(m)
    for ms in w.r['parts']['Head'].material_slots:
        for n in ms.material.node_tree.nodes:
            for i in n.inputs:
                if i.type=='RGBA' and not i.is_linked and n.type in ('MIX','MIX_RGB') : i.default_value=rgb(SKIN)
    def cap(): m=mat(BL,.6,0,'cloth');rbox(1.36,1.40,.34,.13,m,(0,-.02,.63));rbox(1.24,.66,.09,.04,mat('#e0322e',.6),(0,.92,.52));g=grp(lambda:txt('08',0,0,0,.26,mat(WH,.4,.2)));g.location=(0,.70,.66);g.rotation_euler=(PI/2,0,PI)
    g=grp(cap);g.parent=w.r['parts']['Head'];g.scale=(1,1,1);w.top=.95;return w
def _crew(R,T,d):
    for p in ('Torso','Arm','Leg'): R(p,'FBLRTD',0,0,1,1,RD)
    R('Torso','FBLR',0,.27,1,.42,WH);R('Torso','F',.492,0,.508,1,'#8e141d');R('Torso','FBLR',0,.90,1,.96,BK);R('Torso','B',.10,0,.19,.9,BK);R('Torso','B',.81,0,.90,.9,BK);R('Torso','B',.10,.27,.19,.42,BK);R('Torso','F',.42,.88,.58,.98,'#c9d0dc');T('Torso','B','TRACK',.5,.56,70,YL);T('Torso','B','CREW',.5,.72,70,YL);T('Torso','F','CREW',.28,.56,30,YL)
    R('Arm','FBLR',0,.10,1,.20,WH);R('Arm','FBLRD',0,.74,1,1,WH);R('Arm','FBLR',0,.72,1,.76,BK);R('Arm','D',0,0,1,1,WH);R('Left Leg','L',.38,0,.62,1,WH);R('Right Leg','R',.38,0,.62,1,WH);R('Leg','FBLR',0,.80,1,1,BK);R('Leg','D',0,0,1,1,BK)
def cups(w,c='#c8202c',r=.0,mic=True,light=False,scale=1.,top=.80):
    """radio headset: band over the head, two square ear cups, a little microphone"""
    Q={}
    def mk():
        dk=mat('#1b2029',.4);rc=mat(c,.3);bars([((-.68,0,.05),(-.68,0,top),.10),((-.68,0,top),(.68,0,top),.10),((.68,0,top),(.68,0,.05),.10)],dk)
        for s in (-1,1): rbox(.17,.46,.52,.07,rc,(s*.68,0,.02));rbox(.09,.52,.58,.04,dk,(s*.60,0,.02));rbox(.05,.24,.28,.02,mat(WH,.35),(s*.775,0,.02))
        if mic: bars([((-.70,.2,-.12),(-.66,.58,-.30),.045),((-.66,.58,-.30),(-.40,.72,-.36),.045)],dk);rbox(.17,.12,.12,.05,dk,(-.36,.74,-.36))
        if light: m=bpy.data.materials.new('ray_led');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Emission Color'].default_value=rgb('#5dff8a');b.inputs['Base Color'].default_value=rgb('#1c5b33');b.inputs['Emission Strength'].default_value=14;Q['led']=b.inputs['Emission Strength'];box(-.81,.0,.02,.05,.10,.10,m,.015);box(-.80,.0,.02,.04,.24,.26,dk,.01);box(-.835,.0,.03,.05,.13,.13,m,.02);box(-.735,.10,.44,.03,.03,.5,dk,0)
    g=grp(mk);g.parent=w.r['parts']['Head'];g.scale=(1,1,1);w.led=Q.get('led');return g
def crew(kind=0,size=1.03):
    """track crew: 0 white helmet (the man with the extinguisher), 1 cap and grey moustache, 2 white helmet, darker skin"""
    av=('pizza_guy','fogg','principal')[kind];w=Who(av,size,'classic',7+kind)
    for o in list(w.r['collection'].objects):
        if o.type=='MESH' and o not in w.r['parts'].values() and not any(k in o.name.lower() for k in ('stache','beard','mustache')): o.hide_render=True;o['gone']=1
    outfit(w,'crew',_crew)
    if kind!=1:
        def hm():
            m=mat('#f4f6fa',.15);m.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=1;rbox(1.44,1.48,.62,.28,m,(0,-.04,.62));rbox(1.46,.40,.62,.14,m,(0,-.52,.22));rbox(1.46,1.50,.07,.03,mat('#c8202c',.3),(0,-.04,.40))
        g=grp(hm);top=.97
    else: g=grp(lambda:(rbox(1.34,1.36,.36,.13,mat('#6b7350',.7,0,'cloth'),(0,-.02,.60)),rbox(1.2,.6,.09,.04,mat('#565d40',.7),(0,.88,.48))));top=.84
    g.parent=w.r['parts']['Head'];g.scale=(1,1,1);cups(w,top=top);w.top=1.0;return w
def extinguisher():
    """red bottle, black handle and hose. Handle point is the origin, it hangs down"""
    def mk():
        r=mat('#d3202b',.18);r.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=1;k=mat('#14171f',.4);cyl(0,0,-1.05,.34,1.5,r,.12);cyl(0,0,-.22,.12,.22,mat('#c9d0dc',.2),.02);box(.10,0,-.06,.55,.14,.08,k,.02);box(.12,0,.10,.55,.12,.07,k,.02);box(0,.345,-1.0,.42,.02,.6,mat('#f4f6fa',.5),0);box(0,.357,-.9,.26,.02,.16,mat('#ffd23a',.5),0)
        P=[Vector((-.12,0,-.14)),Vector((-.5,.1,-.3)),Vector((-.62,.45,-.5)),Vector((-.45,.95,-.35)),Vector((-.2,1.35,-.05))];bars([(a,b,.09) for a,b in zip(P,P[1:])],k);bars([((-.2,1.35,-.05),(-.13,1.85,.05),.17)],k)
    return grp(mk)
def milo(size=.72):
    w=mi();w.r['root'].scale=(size,)*3;w.size=size;cups(w,'#1f49c8',light=True,top=.80);return w
def spot(t,w,x,y,z,yaw=0,**k): w.pose(t,x,y,z,yaw=yaw,**k)
_pf=F.faces.look
def _soot(path,kind,**k):
    """Dad's own face with black soot on it"""
    if kind!='sooty': return _pf(path,kind,**k)
    _pf(path,'worn',**k);im=Image.open(path).convert('RGBA');S=im.width;r=random.Random(5);ov=Image.new('RGBA',im.size,(18,17,22,0));d=ImageDraw.Draw(ov);a=S/256
    for x,y,rx,ry,al,n in ((70,62,46,20,150,22),(196,168,38,30,165,22),(50,176,34,38,140,18),(176,48,40,16,110,16),(128,228,70,18,130,18),(214,92,18,26,110,10)):
        for _ in range(n): cx,cy,rr=x+r.gauss(0,rx*.5),y+r.gauss(0,ry*.5),r.uniform(5,15);q_=Image.new('RGBA',im.size,(0,0,0,0));ImageDraw.Draw(q_).ellipse(((cx-rr*1.5)*a,(cy-rr*.7)*a,(cx+rr*1.5)*a,(cy+rr*.7)*a),fill=(18,17,22,int(al*.33)));ov=Image.alpha_composite(ov,q_)
    ov=ov.filter(ImageFilter.GaussianBlur(2.2*a));im2=im.copy();im2.alpha_composite(ov);lum=np.asarray(im.convert('L')).astype(float)
    m=Image.fromarray((np.clip((95-lum)/50,0,1)*255).astype('uint8'));im2.paste(im,(0,0),m);im2.save(path);return path                     # eyes and mouth stay clear
F.faces.look=_soot
def soot_suit(w):
    """scorch marks on the suit and the helmet"""
    f='/dev/shm/kl/skin/dad_soot.png'
    if not os.path.exists(f):
        im=Image.open(paint_racer()).convert('RGB');a=np.asarray(im).astype(float);r=np.random.RandomState(3);n=sum(np.asarray(Image.fromarray(r.randint(0,255,(h,h*2)).astype('uint8')).resize(im.size,Image.BICUBIC)).astype(float)*k for h,k in ((12,.45),(30,.3),(90,.25)))/255;k=np.clip((n-.46)/.16,0,1)[...,None]*.82;a=a*(1-k)+np.array([24,23,28])*k;Image.fromarray(a.clip(0,255).astype('uint8')).save(f)
    suit(w,f);w.kind='sooty'
    for o in w.helm[0].children_recursive:
        for ms in getattr(o,'material_slots',[]):
            m=ms.material.copy();ms.material=m;b=m.node_tree.nodes.get('Principled BSDF')
            if not b or b.inputs['Base Color'].is_linked: continue
            m['tex']=1;n=Nodes(m);P=n.N.new('ShaderNodeTexCoord').outputs['Object'];k=n.noise(P,2.3,5,lo=.46,hi=.62);c='#%02x%02x%02x'%tuple(int(255*(v**(1/2.2))) for v in b.inputs['Base Color'].default_value[:3]);n.L(n.mix(n.m('MULTIPLY',k,.85),c,'#15141a'),b.inputs['Base Color']);n.L(n.m('ADD',.15,n.m('MULTIPLY',k,.6)),b.inputs['Roughness'])
_dm=F.DM.face
def _mom(path,tear=0.,tear2=0.,**k):
    """Mom's face, with tears that run down her cheeks"""
    _dm(path,**k)
    if tear+tear2<=0: return
    im=Image.open(path).convert('RGBA');a=im.width/256;ov=Image.new('RGBA',im.size,(0,0,0,0));d=ImageDraw.Draw(ov)
    for x,s,v in ((92,-1,tear),(164,1,tear2)):
        if v<=0: continue
        y1=110+104*min(1.25,v);P=[(x+s*(1+3.*math.sin(i*.5)+i*.25),110+(y1-110)*i/14) for i in range(15)]
        d.line([(p*a,y*a) for p,y in P],fill=(120,196,255,190),width=int(8*a),joint='curve');d.line([(p*a-1.2*a,y*a) for p,y in P],fill=(226,244,255,235),width=int(3*a),joint='curve');x2,y2=P[-1];d.ellipse(((x2-6.5)*a,(y2-7)*a,(x2+6.5)*a,(y2+8)*a),fill=(140,206,255,240));d.ellipse(((x2-3.5)*a,(y2-4)*a,(x2)*a,(y2)*a),fill=(255,255,255,255));d.ellipse(((x-9)*a,104*a,(x+9)*a,112*a),fill=(150,210,255,170))
    im=Image.alpha_composite(ov,im);im.save(path)
F.DM.face=_mom
