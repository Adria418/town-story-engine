"""are the two cars ever inside each other? For every picture round the hit: how deep does any bit of one body poke into the other (in car-lengths of 1 unit = 26 cm)"""
from reel import *
from mathutils.bvhtree import BVHTree
import sys
f=Z.s3c()[0];a=[o for o in bpy.data.objects if o.type=='MESH' and o.animation_data is None]
def tree(root):
    dg=bpy.context.evaluated_depsgraph_get();P=[];F=[]
    def go(o):
        for c in o.children:
            if c.type=='MESH' and not c.hide_render and c.visible_shadow and c.location.x>-6 and min([v.co.x for v in c.data.vertices] or [0])>-6:
                e=c.evaluated_get(dg);m=e.to_mesh();n=len(P);P.extend(e.matrix_world@v.co for v in m.vertices);F.extend([n+i for i in p.vertices] for p in m.polygons);e.to_mesh_clear()
            go(c)
    go(root);return P,F
import gc
X=[o for o in gc.get_objects() if type(o).__name__=='Flip'][0];O=[o for o in gc.get_objects() if type(o).__name__=='Orange'][0]
for k in range(11,26):
    f(k/24+1e-4,k/36);bpy.context.view_layer.update();A=tree(X.g);B=tree(O.g);n=BVHTree.FromPolygons(*A).overlap(BVHTree.FromPolygons(*B))
    w=[sum((A[0][i] for i in A[1][p]),Vector())/len(A[1][p]) for p,_ in n]
    print(k,'touching faces',len(n),'size of the touching area',[round(max(v[j] for v in w)-min(v[j] for v in w),2) for j in range(3)] if w else '-',flush=True)
