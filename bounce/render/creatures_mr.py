"""THE REFLECTION MOVES FIRST props (2026-12-30), all library props "mr_<name>". Fronts face +y."""
import math
import os

import bpy

import sets as S

TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "textures")


def img_mat(name, tex, emit=0.25, rough=0.35):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(TEX, tex), check_existing=True)
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = emit
    b.inputs["Roughness"].default_value = rough
    return m


def mesh(k, name, v, f, m, uv=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.materials.append(m)
    if uv:
        u = me.uv_layers.new(name="uv")
        for lp in me.loops:
            u.data[lp.index].uv = uv[lp.vertex_index]
    for p in me.polygons:
        p.use_smooth = smooth
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root
    return ob


def cloth(k, w, h, c1, c2, crumple=0.0, name="mr_cloth"):
    """a bed sheet hanging from its top edge (z h) to the floor, with soft folds"""
    n, r = 60, 26
    v, f = [], []
    for j in range(r + 1):
        z = h * j / r
        for i in range(n + 1):
            u = i / n * 2 - 1
            fold = 0.24 * math.sin(i * 0.95 + 0.5 * math.sin(j * 0.3)) * (0.25 + 0.75 * (1 - j / r)) + 0.1 * math.sin(i * 2.1 + j * 0.2)
            sag = 0.45 * (1 - abs(math.sin(u * math.pi * 1.5))) if j == r else 0.0
            v.append((u * w / 2 * (1 + 0.04 * (1 - j / r)) + crumple * math.sin(j * 1.3 + i * 0.4), 0.3 + fold + crumple * math.cos(i * 0.7 + j), z - sag * 0.4 + (0.12 * math.sin(i * 0.95) if j == 0 else 0)))
    for j in range(r):
        for i in range(n):
            a = j * (n + 1) + i
            f.append((a, a + 1, a + n + 2, a + n + 1))
    m = bpy.data.materials.get("mr_cl" + c1) or S._noise_mat("mr_cl" + c1, c1, c2, scale=120, rough=0.95, bump=0.25)
    ob = mesh(k, name, v, f, m)
    md = ob.modifiers.new("t", "SOLIDIFY"); md.thickness = 0.06


def sheet(k):
    """the sheet over the big bathroom mirror: 9.6 wide, 11 high"""
    cloth(k, 9.6, 11.0, "#6f8fe0", "#86a4ee")
    for i in range(5):                                       # clothes pegs along the top
        k.box((0.3, 0.3, 0.6), (-4.2 + i * 2.1, 0.55, 10.9), "#e8b25a", bevel=0.05)


def spoon(k):
    """a huge close-up spoon standing on its handle: bowl centre at z 5.2, Milo's reflection inside, smirking and waving"""
    metal = dict(rough=0.18)
    k.box((0.55, 0.28, 3.6), (0, 0, 1.4), "#cdd6de", bevel=0.14, **metal)
    a = k.sphere(1.0, (0, -0.12, 5.2), "#cdd6de", **metal); a.scale = (1.75, 0.42, 2.45)
    n, r = 40, 12
    v, f, uv = [(0, 0.33, 5.2)], [], [(0.5, 0.5)]
    for j in range(1, r + 1):
        q = j / r
        for i in range(n):
            t = 2 * math.pi * i / n
            v.append((math.cos(t) * q * 1.52, 0.33 + 0.1 * q * q, 5.2 + math.sin(t) * q * 2.2))
            uv.append((0.5 - math.cos(t) * q * 0.5, 0.5 + math.sin(t) * q * 0.5))
    for i in range(n):
        f.append((0, 1 + (i + 1) % n, 1 + i))
        for j in range(r - 1):
            p, q = 1 + j * n + i, 1 + j * n + (i + 1) % n
            f.append((p, q, q + n, p + n))
    mesh(k, "mr_spoonface", v, f, img_mat("mr_spoonm", "mr_spoon.png", 0.35, 0.15), uv)
    rim = k.torus(1.0, 0.055, (0, 0.40, 5.2), "#eef3f7", rot=(90, 0, 0), seg=48, ring=8, rough=0.12); rim.scale = (1.6, 2.28, 1.6)


def swirl(k):
    """the mirror's pull: glowing spiral rings on the glass, 7.6 wide, centre z 5.4 (spin it with the path's scale)"""
    for arm in range(3):
        c, e = (("#7fd4ff", 2.2), ("#ffffff", 3.0), ("#a99bff", 2.6))[arm]
        a0, pts = arm * 2 * math.pi / 3, []
        for j in range(54):
            q = j / 53
            t = a0 + q * 2.1 * math.pi
            pts.append((math.cos(t) * (0.25 + 3.35 * q), 0.03 * arm, 5.4 + math.sin(t) * (0.25 + 3.35 * q) * 1.3, 0.07 + 0.15 * math.sin(math.pi * min(1, q * 1.1))))
        cu = bpy.data.curves.new("mr_spiral", "CURVE")
        cu.dimensions, cu.bevel_depth = "3D", 1.0
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for p, (x, y, z, r) in zip(sp.points, pts):
            p.co, p.radius = (x, y, z, 1.0), r
        cu.materials.append(S.emit_mat("mr_sp%d" % arm, c, e))
        ob = bpy.data.objects.new("mr_spiral", cu)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = k.root
    for j in range(26):
        t = j * 0.62
        q = 0.4 + j * 0.13
        k.sphere(0.13, (math.cos(t) * q, 0.3, 5.4 + math.sin(t) * q * 1.3), "#ffffff", emit=5.0)


def scissors(k):
    for s in (-1, 1):
        k.box((0.12, 0.08, 1.3), (s * 0.12, 0, 0.75), "#d6dde4", rot=(0, s * 9, 0), bevel=0.03, rough=0.2)
        k.torus(0.2, 0.06, (s * 0.24, 0, -0.08), "#d9332b", rot=(90, 0, 0), seg=18, ring=6)


def cone(k):
    """ice cream"""
    k.cyl(0.05, 1.1, (0, 0, 0.55), "#d99a4e", r2=0.42, sides=20)
    k.sphere(0.5, (0, 0, 1.3), "#ff9ec4"); k.sphere(0.4, (0, 0, 1.85), "#fff0d0"); k.sphere(0.13, (0.05, 0, 2.28), "#d9332b")
