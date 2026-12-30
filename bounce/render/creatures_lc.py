"""EVERY LIE COMES TRUE props (2026-12-30), library props "lc_<name>". Fronts face +y, base at z 0.
sports (the red car), car_blue/green/yellow/white, truck (ice cream), mayorcar (open, black, flags; use with the drive verb), key,
sack, moneypile, goldpile, vault (round door, hinge at x 0, reaches x 0..7.6), gum, crack (flat), hat, propeller, sign_wanted"""
import json
import math
import os

import bpy

from creatures_mr import img_mat, mesh
from creatures_pizza import loft, picture, tube, _mat, CHROME

INK = "#15161a"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")


def gloss(col):
    return _mat("lc_g" + col, col, .25, coat=.8)


def glassm():
    return _mat("lc_glass", "#20303f", .06, coat=1.0)


def hull(k, name, prof, hw, mat, bev=.12, taper=None):
    """side outline [(y, z)] pushed out to half width hw; taper = half width at the top (for cabins)"""
    zs = [p[1] for p in prof]; z0, z1 = min(zs), max(zs)
    w = lambda z: hw if taper is None else hw + (taper - hw) * (z - z0) / (z1 - z0)
    n = len(prof)
    v = [(-w(z), y, z) for y, z in prof] + [(w(z), y, z) for y, z in prof]
    f = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    ob = mesh(k, name, v, f, mat, smooth=False)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(ob.data); bm.free()
    md = ob.modifiers.new("b", "BEVEL"); md.width = bev; md.segments = 3; md.limit_method = "ANGLE"; md.angle_limit = math.radians(25)
    return ob


def wheels(k, xs, ys, r, hub="#d5dbe2"):
    for x in xs:
        for y in ys:
            s = 1 if x > 0 else -1
            k.cyl(r, .75, (x, y, r), INK, rot=(0, 90, 0), sides=32, rough=.85, bevel=.1)
            k.cyl(r * .64, .8, (x, y, r), hub, rot=(0, 90, 0), sides=28, rough=.25, bevel=.04)
            for i in range(5):
                a = i * 2 * math.pi / 5
                k.box((.06, r * .5, .13), (x + s * .4, y + math.cos(a) * r * .34, r + math.sin(a) * r * .34), "#7d858e", rot=(math.degrees(a), 0, 0), bevel=0)
            k.cyl(r * .16, .9, (x, y, r), "#f2f4f6", rot=(0, 90, 0), sides=14, rough=.2, bevel=0)


def lights(k, w, yf, yb, zf, zb):
    for s in (-1, 1):
        k.box((1.0, .16, .5), (s * (w - .75), yf, zf), "#fffbe0", rough=.1, emit=1.3, bevel=.07); k.box((1.16, .1, .64), (s * (w - .75), yf - .06, zf), "#9aa2ab", rough=.2, bevel=.05)
        k.box((1.0, .16, .42), (s * (w - .75), yb, zb), "#ff2418", rough=.2, emit=.8, bevel=.06)


def sports(k):
    """the red sports car: 5.8 wide, 10.6 long, 3.6 high"""
    red = gloss("#e01414")
    hull(k, "lc_body", [(-5.2, .75), (5.2, .62), (5.35, 1.15), (4.9, 1.65), (2.2, 2.15), (-2.6, 2.3), (-5.1, 2.25), (-5.3, 1.5)], 2.75, red, .16)
    hull(k, "lc_cab", [(-3.6, 2.2), (2.1, 2.1), (.6, 3.3), (-1.5, 3.4)], 2.3, red, .14, 1.75)
    hull(k, "lc_ws", [(.45, 2.35), (2.02, 2.16), (.82, 3.16), (.45, 3.16)], 1.92, glassm(), .04, 1.62)
    hull(k, "lc_rw", [(-3.35, 2.36), (-1.6, 2.36), (-1.6, 3.26), (-1.78, 3.26)], 1.85, glassm(), .04, 1.6)
    for s in (-1, 1):
        q = [(s * 2.27, -2.3, 2.36), (s * 2.27, 1.35, 2.3), (s * 1.9, .55, 3.14), (s * 1.9, -1.35, 3.2)]
        mesh(k, "lc_sw", [(x + s * .03, y, z) for x, y, z in q], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], glassm(), smooth=False)
        k.box((.5, .3, .3), (s * 2.75, 1.0, 2.5), "#e01414", rough=.25, bevel=.08); k.box((.06, 2.6, .5), (s * 2.77, -.4, 1.35), "#a80c0c", rough=.4, bevel=.02)
        k.box((.1, .7, .1), (s * 2.78, -.9, 1.95), CHROME, rough=.2, bevel=.03); k.box((.8, 5.0, .03), (s * .75, 3.0, 2.02), "#ffffff", rot=(-9.5, 0, 0), bevel=0, rough=.3)
        k.cyl(.2, .5, (s * 1.5, -5.3, .85), CHROME, rot=(90, 0, 0), rough=.15); k.box((.16, .16, .8), (s * 1.9, -4.6, 2.6), INK, bevel=.03)
    k.box((5.4, 1.0, .16), (0, -4.8, 3.05), "#e01414", rot=(8, 0, 0), rough=.25, bevel=.05)
    k.box((3.4, .12, .5), (0, 5.3, .98), INK, bevel=.05, rough=.5); k.box((5.6, .5, .18), (0, 5.2, .55), INK, bevel=.05)
    wheels(k, (-2.55, 2.55), (3.2, -3.3), .98); lights(k, 2.7, 5.14, -5.3, 1.45, 1.85)
    picture(k, "lc_pl", "lc_plate.png", [(.7, -5.42, .95), (-.7, -5.42, .95), (-.7, -5.42, 1.5), (.7, -5.42, 1.5)][::-1] if 0 else [(-.7, -5.4, 1.15), (.7, -5.4, 1.15), (.7, -5.4, 1.7), (-.7, -5.4, 1.7)])


def family(k, col, van=False):
    """an everyday car: 5.4 wide, 9.6 long"""
    m = gloss(col); h = 4.9 if van else 4.35
    hull(k, "lc_body", [(-4.6, .8), (4.7, .8), (4.75, 1.8), (4.4, 2.35), (2.4, 2.6), (-4.4, 2.6), (-4.75, 2.0)], 2.6, m, .18)
    top = [(-4.3, 2.55), (2.5, 2.55), (1.3, h), (-3.9 if van else -2.9, h)]
    hull(k, "lc_cab", top, 2.35, m, .2, 1.95)
    hull(k, "lc_ws", [(1.5, 2.75), (2.44, 2.7), (1.42, h - .22), (1.2, h - .22)], 2.0, glassm(), .04, 1.78)
    hull(k, "lc_rw", [(-4.32, 2.75), (-3.4, 2.75), (-3.4, h - .22), (-3.96 if van else -3.08, h - .22)], 2.0, glassm(), .04, 1.78)
    for s in (-1, 1):
        for a, b in ((-3.5, -.95), (-.7, 1.55)):
            mesh(k, "lc_sw", [(s * 2.38, a, 2.75), (s * 2.38, b, 2.75), (s * 2.05, b - .5 if b > 1 else b, h - .3), (s * 2.05, a + (.6 if a < -3 and not van else .1), h - .3)], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], glassm(), smooth=False)
            k.box((.1, .6, .1), (s * 2.63, a + .5, 2.25), CHROME, rough=.2, bevel=.03)
        k.box((.5, .3, .4), (s * 2.6, 1.8, 2.9), col, rough=.3, bevel=.08); k.box((.05, 8.6, .12), (s * 2.63, 0, 1.5), CHROME, rough=.25, bevel=.02)
    k.box((2.6, .12, .55), (0, 4.76, 1.55), INK, bevel=.04); k.box((5.4, .4, .4), (0, 4.75, .85), "#b9c0c8", rough=.3, bevel=.1); k.box((5.4, .4, .4), (0, -4.75, .85), "#b9c0c8", rough=.3, bevel=.1)
    wheels(k, (-2.4, 2.4), (2.9, -2.9), .95); lights(k, 2.55, 4.78, -4.78, 1.95, 2.05)


def car_blue(k): family(k, "#2a7de1")
def car_green(k): family(k, "#35a852", True)
def car_yellow(k): family(k, "#ffc21f")
def car_white(k): family(k, "#eef1f4", True)
def car_purple(k): family(k, "#8a4fd0")


def truck(k):
    """the ice cream truck: 5.8 wide, 12 long, 7.4 high, a giant cone on top"""
    hull(k, "lc_tb", [(-6, .9), (2.6, .9), (2.6, 7.2), (-6, 7.2)], 2.9, _mat("lc_cream", "#fff4e4", .4, coat=.4), .25)
    hull(k, "lc_tc", [(2.4, .9), (5.8, .9), (5.9, 2.7), (5.2, 3.3), (4.1, 5.6), (2.4, 5.6)], 2.75, gloss("#ff7eb0"), .22)
    hull(k, "lc_tw", [(3.6, 3.5), (5.22, 3.42), (4.3, 5.3), (3.6, 5.3)], 2.3, glassm(), .05)
    k.box((5.9, 8.7, 1.0), (0, -1.7, 1.6), "#ff7eb0", rough=.3, bevel=.05)
    for s in (-1, 1):
        for i in range(12):
            k.box((.06, .72, .3), (s * 2.93, -5.6 + i * .72, 2.3), "#7ad3e8" if i % 2 else "#ffffff", bevel=0)
        k.box((.1, 4.4, 2.3), (s * 2.88, -1.7, 4.6), "#3a2c38", bevel=.03, rough=.6); k.box((.8, 4.7, .16), (s * 3.2, -1.7, 3.35), "#ffffff", bevel=.04)
        for i in range(8):
            k.box((1.5, .6, .1), (s * 3.45, -3.8 + i * .6, 5.95), "#ff5a8a" if i % 2 else "#ffffff", rot=(0, s * 28, 0), bevel=.02)
        for i, c in enumerate(("#ff8fc4", "#8a5a36", "#fff3c4", "#8fe0b0")):
            k.cyl(.26, .55, (s * 2.75, -3.2 + i * .95, 3.75), "#e0a050", sides=12, r2=.32, bevel=0); k.sphere(.36, (s * 2.75, -3.2 + i * .95, 4.2), c)
        k.box((.06, 2.4, 1.6), (s * 2.77, 3.75, 4.0), "#20303f", rough=.06, bevel=0)
        z = 6.55; p = [(s * 2.95, -4.9, z - .4), (s * 2.95, 1.5, z - .4), (s * 2.95, 1.5, z + .55), (s * 2.95, -4.9, z + .55)]
        picture(k, "lc_ice", "lc_ice.png", p if s > 0 else [p[1], p[0], p[3], p[2]])
    k.cyl(.35, 2.6, (0, -1.6, 8.4), "#e0a050", sides=20, r2=1.25, bevel=0)
    for i in range(5):
        k.torus(.5 + i * .19, .035, (0, -1.6, 7.6 + i * .5), "#b8742c", seg=20, ring=6)
    k.sphere(1.45, (0, -1.6, 10.3), "#ff9fc8", rough=.4); k.sphere(1.1, (0, -1.6, 11.6), "#fff3dc", rough=.4); k.sphere(.35, (0, -1.6, 12.75), "#e01414", rough=.2)
    wheels(k, (-2.6, 2.6), (3.9, -3.7), 1.05, "#ffffff"); lights(k, 2.75, 5.9, -6.05, 1.9, 1.9); k.box((5.8, .4, .4), (0, 5.95, .95), "#d5dbe2", rough=.25, bevel=.1)


def mayorcar(k):
    import proplib
    proplib.car(k, "#17181d", "#c9a24a")
    for s in (-1, 1):
        k.box((.06, 9.1, .12), (s * 3.13, 0, 1.9), "#e0aa3e", rough=.2, bevel=.02); k.cyl(.05, 1.8, (s * 2.7, 4.0, 3.3), "#e0aa3e", bevel=0)
        k.box((.05, 1.3, .8), (s * 2.7, 3.35, 3.8), "#d9332b", bevel=0, rough=.8); k.box((.06, 1.3, .22), (s * 2.7, 3.35, 3.8), "#ffffff", bevel=0, rough=.8)
    k.box((3.0, .14, .8), (0, 4.55, 1.35), "#e0aa3e", rough=.2, bevel=.05); k.sphere(.22, (0, 4.3, 2.75), "#e0aa3e", rough=.15)


def key(k):
    k.torus(.36, .1, (0, 0, 1.1), "#e0aa3e", rot=(90, 0, 0), rough=.2); k.box((.16, .14, 1.1), (0, 0, .3), "#e0aa3e", rough=.2, bevel=.03)
    for z in (-.15, .1):
        k.box((.34, .13, .13), (.2, 0, z), "#e0aa3e", rough=.2, bevel=.02)
    k.box((.5, .2, .7), (.2, .12, 1.75), "#e01414", rot=(0, 20, 0), rough=.3, bevel=.08)


def sack(k):
    loft(k, "lc_sack", [(0, .05, .95, .8, 0), (0, .5, 1.25, 1.05, 0), (0, 1.2, 1.15, .98, 0), (0, 1.75, .6, .5, 0), (0, 1.95, .34, .3, 0), (0, 2.35, .62, .5, 0)], _mat("lc_sackm", "#c9a068", .95), seg=20, power=2.2)
    k.torus(.36, .08, (0, 0, 1.95), "#6b4a2a")
    k.cyl(.5, .04, (0, 1.02, 1.0), "#f4ead2", rot=(86, 0, 0), sides=24, bevel=0); picture(k, "lc_sk", "lc_bill.png", [(.42, 1.07, .75), (-.42, 1.07, .75), (-.42, 1.05, 1.25), (.42, 1.05, 1.25)], .2)


def moneypile(k):
    import random
    r = random.Random(4); g = img_mat("lc_billm", "lc_bill.png", .15, .8)
    k.cyl(3.6, 1.5, (0, 0, .75), "#5fae5a", sides=18, r2=1.6, rough=.9); k.cyl(1.7, .9, (0, 0, 1.9), "#6fbe6a", sides=14, r2=.5, rough=.9)
    for i in range(150):
        a, q = r.uniform(0, 6.283), r.uniform(0, 1) ** .6; R = q * 3.8; z = 2.4 * (1 - q) + .12
        x, y, t, u = R * math.cos(a), R * math.sin(a), r.uniform(0, 3.14), r.uniform(-.35, .35)
        c, s = math.cos(t), math.sin(t); P = [(x + c * dx - s * dy, y + s * dx + c * dy, z + .2 + dx * u) for dx, dy in ((-.62, -.3), (.62, -.3), (.62, .3), (-.62, .3))]
        mesh(k, "lc_b", P, [(0, 1, 2, 3)], g, [(0, 0), (1, 0), (1, 1), (0, 1)], smooth=False)
    for i in range(26):
        a, R = r.uniform(0, 6.283), r.uniform(1.6, 4.2); k.cyl(.3, .09, (R * math.cos(a), R * math.sin(a), .1 + max(0, 1.6 - R * .45)), "#ffcf3a", rot=(r.uniform(-30, 30), 0, 0), rough=.2, bevel=.01, sides=16)


def goldpile(k):
    for z in range(4):
        n = 4 - z
        for i in range(n):
            for j in range(2):
                k.box((1.15, .62, .42), ((i - (n - 1) / 2) * 1.25, (j - .5) * .75, .22 + z * .44), "#ffc62e", rough=.18, bevel=.08, emit=.08)


def vault(k):
    """round steel door: hinge line at x 0, disc centre (3.8, 0, 4.4), radius 3.7"""
    c = (3.8, 0, 4.4); r = (90, 0, 0)
    k.cyl(3.7, .9, c, "#8f99a5", rot=r, sides=56, rough=.25, bevel=.12); k.torus(3.35, .16, (3.8, .47, 4.4), "#c9d0d8", rot=r, seg=48, rough=.2); k.cyl(2.7, .3, (3.8, .5, 4.4), "#717c88", rot=r, sides=48, rough=.3); k.cyl(2.3, .3, (3.8, .6, 4.4), "#a7b1bc", rot=r, sides=48, rough=.25)
    for i in range(16):
        a = i * math.pi / 8; k.sphere(.19, (3.8 + 3.0 * math.cos(a), .5, 4.4 + 3.0 * math.sin(a)), "#e0aa3e", rough=.2)
        k.cyl(.17, .7, (3.8 + 3.72 * math.cos(a), -.1, 4.4 + 3.72 * math.sin(a)), "#d5dbe2", rot=(0, 90 - math.degrees(a), 0), rough=.2)
    k.torus(1.15, .13, (3.8, 1.15, 4.4), "#e0aa3e", rot=r, rough=.2); k.cyl(.3, .8, (3.8, .95, 4.4), "#e0aa3e", rot=r, rough=.2)
    for i in range(5):
        a = i * 2 * math.pi / 5; k.box((2.6 / 2, .16, .16), (3.8 + .6 * math.cos(a), 1.15, 4.4 + .6 * math.sin(a)), "#e0aa3e", rot=(0, -math.degrees(a), 0), rough=.2, bevel=.04)
    for z in (2.2, 6.6):
        k.cyl(.35, 1.2, (0, 0, z), "#5b6570", rough=.3); k.box((1.8, .5, .6), (.8, 0, z), "#5b6570", rough=.3, bevel=.08)


def gum(k):
    for x, y, s in ((-.55, 0, 1.0), (.6, .25, 1.1), (0, -.4, .9)):
        q = k.sphere(1.0, (x, y, .06), "#ff6fae", rough=.15); q.scale = (s, s * .85, .13)
    for x in (-.5, .5):
        for dx, dy in ((-.45, .4), (.45, .4), (-.45, -.4), (.45, -.4)):
            k.cyl(.17, .75, (x + dx, dy, .34), "#ff6fae", r2=.05, rough=.15, sides=10, bevel=0)


def crack(k):
    m = img_mat("lc_crackm", "lc_crack.png", 0.0, .9); nt = m.node_tree
    nt.links.new([n for n in nt.nodes if n.type == "TEX_IMAGE"][0].outputs["Alpha"], nt.nodes["Principled BSDF"].inputs["Alpha"])
    ob = mesh(k, "lc_crack", [(-6, -6, .06), (6, -6, .06), (6, 6, .06), (-6, 6, .06)], [(0, 1, 2, 3)], m, [(0, 0), (1, 0), (1, 1), (0, 1)], smooth=False); ob.visible_shadow = False


def _cap(k, spin):
    """Milo's own hat, taken from his avatar (z 0 = the brim); spin False = the cap, True = only the propeller (its pole at the origin)"""
    a = json.load(open(os.path.join(ROOT, "assets", "avatars_classic", "noob", "avatar.json")))["accessories"][0]
    v = [(-p[0], -p[2], p[1] - .2272) for p in a["verts"]]; zc = .585
    f = [q for q in a["faces"] if (min(v[i][2] for i in q) > zc) == spin]
    m = bpy.data.materials.new("lc_cap"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(ROOT, "assets", "avatars_classic", "noob", a["texture"]), check_existing=True); nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .5
    me = bpy.data.meshes.new("lc_cap"); me.from_pydata(v, [], f); me.materials.append(m); u = me.uv_layers.new(name="uv")
    for lp in me.loops:
        w = a["uvs"][lp.vertex_index]; u.data[lp.index].uv = (w[0], 1 - w[1])
    ob = bpy.data.objects.new("lc_cap", me); bpy.context.scene.collection.objects.link(ob); ob.parent = k.root


def hat(k): _cap(k, False)
def propeller(k): _cap(k, True)


def wanted(k):
    k.box((3.3, .14, 4.3), (0, 0, 4.6), "#5a3a1c", bevel=.03); k.box((.3, .3, 4.8), (0, -.2, 2.4), "#6b4a2a", bevel=.04)
    picture(k, "lc_wt", "lc_wanted.png", [(1.5, .08, 2.6), (-1.5, .08, 2.6), (-1.5, .08, 6.6), (1.5, .08, 6.6)], .2)


def dishes(k):
    for t, (x, n) in enumerate(((0, 11), (1.5, 8), (-1.4, 6))):
        for i in range(n):
            k.cyl(.62, .12, (x + .07 * math.sin(i * 2 + t), .05 * math.cos(i * 3), .08 + i * .16), ("#ffffff", "#bfe0f7", "#ffd7e6")[(i + t) % 3], sides=24, r2=.8, rough=.2, bevel=.02)


def _bubble(k, tex):
    m = img_mat("lc_" + tex, tex + ".png", .5, .8); nt = m.node_tree
    nt.links.new([n for n in nt.nodes if n.type == "TEX_IMAGE"][0].outputs["Alpha"], nt.nodes["Principled BSDF"].inputs["Alpha"])
    ob = mesh(k, "lc_bub", [(2.6, 0, 0), (-2.6, 0, 0), (-2.6, 0, 3.7), (2.6, 0, 3.7)], [(0, 1, 2, 3)], m, [(0, 0), (1, 0), (1, 1), (0, 1)], smooth=False); ob.visible_shadow = False


def bub_fly(k): _bubble(k, "lc_bub_fly")
def bub_nofly(k): _bubble(k, "lc_bub_nofly")


def closed(k):
    k.box((5.2, .14, 3.3), (0, 0, 1.65), "#5a3a1c", bevel=.03); picture(k, "lc_cl", "lc_closed.png", [(2.5, .09, .1), (-2.5, .09, .1), (-2.5, .09, 3.2), (2.5, .09, 3.2)], .25)
    for s in (-1, 1):
        k.box((6.4, .2, .5), (0, -.12, 1.65), "#8a5a36", rot=(0, s * 24, 0), bevel=.03)


def _protest(k, n):
    """a hand painted sign on a stick; the hand holds it at z 0, front +y"""
    k.box((.18, .18, 5.4), (0, 0, 1.9), "#8a5a36", bevel=.03); k.box((2.9, .14, 2.0), (0, .1, 5.0), "#e8dcc0", bevel=.03)
    picture(k, "lc_pr", "lc_prot_%s.png" % n, [(1.4, .19, 4.05), (-1.4, .19, 4.05), (-1.4, .19, 5.95), (1.4, .19, 5.95)], .25)


def prot_give(k): _protest(k, "give")
def prot_lies(k): _protest(k, "lies")
def prot_cars(k): _protest(k, "cars")
def prot_shop(k): _protest(k, "shop")
