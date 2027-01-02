"""The people of DO YOU COPY?: same blocky bodies and faces as always, new clothes painted on. Dad's rig can follow the crash physics."""
from places import *
from scenes import dad as _dad, mi, worn
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
from mathutils import Matrix,Quaternion
U=256;CELL={}                                                                                       # 1 body unit = 256 dots of paint
def _cells():
    x=0
    for p,w,d in (('Torso',2,1),('Left Arm',1,1),('Right Arm',1,1),('Left Leg',1,1),('Right Leg',1,1)):
        for s,c in (('F',w),('B',w),('L',d),('R',d)): CELL[p,s]=(x%4096,(x//4096)*600,c*U,2*U);x+=c*U
        for s in 'TD': CELL[p,s]=(x%4096,(x//4096)*600,U,U);x+=U
_cells();AW,AH=4096,1800
def suit(w,f):
    """wraps a painted outfit round a body. The body itself is not changed"""
    im=bpy.data.images.load(f,check_existing=True);m=bpy.data.materials.new('dad_work_suit');m.use_nodes=True;n=Nodes(m);b=n.N['Principled BSDF'];i=n.N.new('ShaderNodeTexImage');i.image=im;n.L(i.outputs[0],b.inputs['Base Color'])
    P=n.N.new('ShaderNodeTexCoord').outputs['Object'];fold=n.noise(P,2.6,4,(1,1,1.7));weave=n.noise(P,60,2);n.L(n.bump(n.m('ADD',n.m('MULTIPLY',fold,.8),n.m('MULTIPLY',weave,.12)),.34,.06),b.inputs['Normal']);b.inputs['Roughness'].default_value=.55;b.inputs['Coat Weight'].default_value=.10
    for p,o in w.r['parts'].items():
        if p=='Head': continue
        me=o.data;me.materials.clear();me.materials.append(m);u=me.uv_layers[0] if me.uv_layers else me.uv_layers.new();hw=1. if p=='Torso' else .5
        for fc in me.polygons:
            a=fc.normal;k=max(range(3),key=lambda j:abs(a[j]));s=('RL' if a.x<0 else 'LR')[1] if 0 else {0:'L' if a.x<0 else 'R',1:'F' if a.y>0 else 'B',2:'T' if a.z>0 else 'D'}[k];x0,y0,W,H=CELL[p,s];fc.material_index=0
            for l in fc.loop_indices:
                x,y,z=me.vertices[me.loops[l].vertex_index].co;v=(1-z)/2;h={'F':.5-x/2/hw,'B':.5+x/2/hw,'L':.5-y,'R':.5+y,'T':.5-x/2/hw,'D':.5-x/2/hw}[s]
                if s in 'TD': v=.5-y
                h=min(.994,max(.006,h));v=min(.994,max(.006,v));u.data[l].uv=((x0+h*W)/AW,1-(y0+v*H)/AH)
    return w
def paint_racer(f='/dev/shm/kl/skin/dad_suit.png',soot=False):
    """white, blue and red race suit that goes with car 08: zip, belt, badges, gloves, boots"""
    if os.path.exists(f): return f
    im=Image.new('RGB',(AW,AH),'#f4f6fa');d=ImageDraw.Draw(im);BL,RD,DK,YL,WH='#1f49c8','#e0322e','#14171f','#ffd23a','#f4f6fa'
    def R(p,s,x0,y0,x1,y1,c): X,Y,W,H=CELL[p,s];d.rectangle((X+x0*W,Y+y0*H,X+x1*W-1,Y+y1*H-1),fill=c)
    def G(p,s,P,c): X,Y,W,H=CELL[p,s];d.polygon([(X+min(1,max(0,x))*(W-1),Y+min(1,max(0,y))*(H-1)) for x,y in P],fill=c)
    def T(p,s,t,cx,cy,h,c,bg=None,pad=.3,it=0):
        X,Y,W,H=CELL[p,s];g=LV.word(t,int(h*3),c,None,0,it) if LV.word.__defaults__ else LV.word(t,int(h*3),c);g=g.resize((max(1,int(g.width*h/g.height)),int(h)),Image.LANCZOS);x,y=int(X+cx*W-g.width/2),int(Y+cy*H-h/2);e=int(h*pad)
        if bg: d.rounded_rectangle((x-e,y-e,x+g.width+e,y+h+e),int(h*.4),fill=bg)
        im.paste(g,(x,y),g)
    for s in 'FBLR':
        n=1 if s in 'FB' else .5;R('Torso',s,0,.72,1,1,BL);R('Torso',s,0,.69,1,.725,RD);R('Torso',s,0,.86,1,.93,DK)
    for s in 'FB': G('Torso',s,[(0,0),(.27,0),(.16,.69),(0,.69)],BL);G('Torso',s,[(1,0),(.73,0),(.84,.69),(1,.69)],BL);G('Torso',s,[(.27,0),(.31,0),(.20,.69),(.16,.69)],RD);G('Torso',s,[(.73,0),(.69,0),(.80,.69),(.84,.69)],RD)
    for s in 'LR': R('Torso',s,0,0,1,.69,BL)
    R('Torso','T',0,0,1,1,BL);R('Torso','T',.28,0,.72,1,WH);R('Torso','D',0,0,1,1,BL);G('Torso','F',[(.36,0),(.64,0),(.58,.06),(.42,.06)],DK);R('Torso','F',.487,.06,.513,.86,'#b9c2d2');[R('Torso','F',.484,.06+.02*i,.516,.066+.02*i,'#8d97ab') for i in range(40)];R('Torso','F',.43,.85,.57,.94,'#c9d0dc');R('Torso','F',.455,.868,.545,.922,DK)
    T('Torso','F','BRICK MART',.5,.30,50,WH,BL,.42);T('Torso','F','08',.34,.52,74,RD);T('Torso','F','ZAP!',.655,.50,26,WH,'#39a9ee',.5);T('Torso','F','BOLT',.655,.60,24,DK,YL,.5);T('Torso','F','DAD',.355,.14,30,RD,WH,.3)
    T('Torso','B',"MILO'S DAD",.5,.20,46,BL);T('Torso','B','08',.5,.44,190,RD);T('Torso','B','BRICK MART',.5,.79,40,WH)
    for p in ('Left Arm','Right Arm'):
        o='L' if p[0]=='L' else 'R'
        for s in 'FBLR': R(p,s,0,0,1,.60,WH);R(p,s,0,.05,1,.12,RD);R(p,s,0,.14,1,.17,BL);R(p,s,0,.52,1,.62,BL);R(p,s,0,.62,1,.66,RD);R(p,s,0,.66,1,1,'#c62f2a');R(p,s,0,.70,1,.735,YL);[R(p,s,.05+i*.24,.86,.05+i*.24+.17,.98,'#8f1c1a') for i in range(4)]
        R(p,'T',0,0,1,1,BL);R(p,'D',0,0,1,1,'#c62f2a');T(p,o,'08',.5,.33,86,RD);T(p,'F','GEAR UP',.5,.34,26,WH,'#2f8f5b',.45);T(p,'B','SPARKY',.5,.34,26,YL,DK,.45)
    for p in ('Left Leg','Right Leg'):
        o='L' if p[0]=='L' else 'R'
        for s in 'FBLR': R(p,s,0,0,1,.78,BL);R(p,s,0,.76,1,.80,RD);R(p,s,0,.80,1,1,DK);R(p,s,0,.94,1,1,'#e9edf4');R(p,s,0,.55,1,.565,'#17389c')
        R(p,o,.30,0,.70,.76,WH);R(p,o,.30,0,.37,.76,RD);R(p,o,.63,0,.70,.76,RD);T(p,'F','TUBBY TIRES',.5,.25,20,YL);[R(p,'F',.3,.83+.035*i,.7,.845+.035*i,'#e9edf4') for i in range(3)];R(p,'D',0,0,1,1,'#2a2f3a')
    im=im.resize((AW//2,AH//2),Image.LANCZOS);a=np.asarray(im).astype(float);r=np.random.RandomState(3);a*=1+r.normal(0,.012,a.shape[:2])[...,None];im=Image.fromarray(a.clip(0,255).astype('uint8'));im.save(f);return f
def rbox(w,dp,h,r,m,at=(0,0,0),seg=4):
    o=box(*at,w,dp,h,m,0);bpy.context.view_layer.objects.active=o;me=o.data;b=bmesh.new();b.from_mesh(me);bmesh.ops.bevel(b,geom=b.edges[:],offset=r,segments=seg,affect='EDGES',profile=.5);b.to_mesh(me);b.free();o.modifiers.clear();smooth(o,40);return o
def loft_spoiler(m):
    """small fin on the back of the crown"""
    V=[(x,y-.06*(x/.5)**2*-1,z) for x in (-.5,-.3,0,.3,.5) for y,z in ((-.62,.80),(-1.02,.70),(-.62,.72))];o=solid(V,[(a*3+i,a*3+(i+1)%3,(a+1)*3+(i+1)%3,(a+1)*3+i) for a in range(4) for i in range(3)]+[(0,2,1),(12,13,14)],m);return o
def helmet(w,number='08',c1='#f4f6fa',c2='#1f49c8',c3='#e0322e'):
    """square race helmet with an open face, so you always see him. Returns (helmet, visor, cracks in the visor)"""
    Q={}
    def mk():
        g1,g2,g3=mat(c1,.12),mat(c2,.12),mat(c3,.12);dk=mat('#39435c',.8)
        for m in (g1,g2,g3): b=m.node_tree.nodes['Principled BSDF'];b.inputs['Coat Weight'].default_value=1;b.inputs['Coat Roughness'].default_value=.02
        def loft(k=1.,inner=False):
            """the shell, lofted: rounded-square rings stacked from the chin to the crown, each with its own width, depth and lean"""
            Z=[(-.80,.60,.64,.10,3.2),(-.74,.70,.76,.07,3.4),(-.56,.78,.86,.05,3.8),(-.30,.815,.89,.01,4.2),(0,.84,.90,-.03,4.4),(.28,.84,.90,-.05,4.2),(.52,.80,.86,-.06,3.8),(.70,.72,.78,-.07,3.3),(.84,.57,.63,-.07,2.9),(.93,.38,.43,-.07,2.5),(.975,.17,.20,-.07,2.2)];n=56;V=[];T_=[Z[0]]
            for a,b_,c_,d_ in zip([Z[0]]+Z,Z,Z[1:],Z[2:]+[Z[-1]]):
                for u in (.25,.5,.75,1.): T_.append(tuple(.5*(2*q1+(q2-q0)*u+(2*q0-5*q1+4*q2-q3)*u*u+(3*q1-q0-3*q2+q3)*u**3) for q0,q1,q2,q3 in zip(a,b_,c_,d_)))
            for z,w_,dp,yc,e in T_:
                for h_ in range(n):
                    t=2*PI*h_/n;c,s=math.cos(t),math.sin(t);V.append((math.copysign(abs(c)**(2/e),c)*w_*k,yc+math.copysign(abs(s)**(2/e),s)*dp*k,(z+.0)*(.93 if inner else 1)-(.10 if inner and z<-.5 else 0)))
            m_=len(T_);return solid(V,[(r*n+i_,r*n+(i_+1)%n,(r+1)*n+(i_+1)%n,(r+1)*n+i_) for r in range(m_-1) for i_ in range(n)]+[tuple(range(n-1,-1,-1)),tuple((m_-1)*n+i_ for i_ in range(n))],g1)
        o=loft();face_=rbox(1.34,1.3,.92,.17,dk,(0,.98,.03));cut=[loft(.865,True),face_]
        for c in cut: d=o.modifiers.new('c','BOOLEAN');d.operation='DIFFERENCE';d.solver='EXACT';d.object=c
        bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.clear();o.data=me;[bpy.data.objects.remove(c) for c in cut];me.materials.clear();[me.materials.append(m) for m in (g1,g2,g3,dk)]
        b=bmesh.new();b.from_mesh(me)                                                                  # two stripes over the top, blue round the bottom
        for x in (-.34,-.20,.20,.34): bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=(x,0,0),plane_no=(1,0,0))
        for z in (-.38,-.30): bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=(0,0,z),plane_no=(0,0,1))
        for f in b.faces:
            c=f.calc_center_median();n_=f.normal;inn=(n_.x*c.x+n_.y*(c.y+.03)+n_.z*(c.z-.05))<0 or (abs(c.x)<.69 and -.44<c.z<.50 and c.y>.2 and abs(n_.y)<.5);f.material_index=3 if inn else 1 if c.z<-.38 else 2 if c.z<-.30 else 2 if .20<abs(c.x)<.34 else 1 if abs(c.x)<.20 else 0
        b.to_mesh(me);b.free();smooth(o,40)
        for s in (-1,1):
            cyl(s*.845,.05,.02,.15,.06,g3,.01,(0,PI/2,0));g=grp(lambda:txt(number,0,0,0,.34,mat(c3,.3)));g.location=(s*.852,-.33,.16);g.rotation_euler=(PI/2,0,s*PI/2)
        pass
    g=grp(mk)
    def vis():
        n=24;k=n+1;rw=8;V=[]                                                                       # the visor: a curved sheet lofted round the front
        for r in range(rw+1):
            z=-.47+.99*r/rw
            for i in range(k): a=PI*(.10+.80*i/n);c,s=math.cos(a),math.sin(a);V.append((math.copysign(abs(c)**(2/4.2),c)*.850,-.03+abs(s)**(2/4.2)*(.935-.05*max(0,r/rw-.5)),z))
        o=solid(V,[(r*k+i,r*k+i+1,(r+1)*k+i+1,(r+1)*k+i) for r in range(rw) for i in range(n)],ST.glass());smooth(o,60);mm=bpy.data.materials.new('glass_visor');mm.use_nodes=True;b=mm.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=rgb('#8fb4e0');b.inputs['Alpha'].default_value=.10;b.inputs['Roughness'].default_value=.02;b.inputs['Coat Weight'].default_value=1;o.data.materials.clear();o.data.materials.append(mm);o.visible_shadow=False
    def crk(): ck=cracks([(.36,.925,.14)],(1,0,0),(0,0,1),(.0,0,0),.50,9,.005,lim=lambda x,z:abs(x)<.72 and -.42<z<.46);Q['ck']=ck
    v=grp(vis);c=grp(crk);h=w.r['parts']['Head']
    for o in (g,v,c): o.parent=h;o.location=(0,0,.0);o.scale=(1,1,1)
    w.top=.95;return g,v,c
def cracks(at,ux,uz,off,R,n=9,t=.012,seed=3,lim=None,f=None):
    """broken glass lines: rays out of each hit, joined by rings. f(u, v) can bend them onto curved glass"""
    r=random.Random(seed);S=[];ux,uz=Vector(ux),Vector(uz);m=emit('#dcecff',.55)
    for c in at:
        c=Vector(c);A=[2*PI*(i+r.uniform(-.3,.3))/n for i in range(n)];K=5;Z=[[(R*(j/K)**1.15*r.uniform(.86,1.1),a+r.uniform(-.10,.10)) for j in range(K+1)] for a in A]
        pt=lambda q_:c+ux*(q_[0]*math.cos(q_[1]))+uz*(q_[0]*math.sin(q_[1]))
        for i,z in enumerate(Z):
            S+=[(pt(z[j]),pt(z[j+1]),t*(1.5-j/K)) for j in range(K)]
            S+=[(pt(z[j]),pt(Z[(i+1)%n][j]),t*.7) for j in range(1,K) if r.random()<.30]
    if lim: S=[s for s in S if lim(*[s[0].dot(ux),s[0].dot(uz)]) and lim(*[s[1].dot(ux),s[1].dot(uz)])]
    if f: S=[(f(a),f(b),w_) for a,b,w_ in S]
    return bars(S,m) if S else None
def racer_dad(size=1.05,helm=True):
    """Dad: his own face and block body, in the race suit"""
    w=_dad(2,size);suit(w,paint_racer());w.helm=helmet(w) if helm else None
    if helm: [setattr(o,'hide_render',True) for o in w.helm[2].children]
    return w
