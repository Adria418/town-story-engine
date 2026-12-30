"""Builder Brothers Pizza props (the user's brand for every pizza, 2026-12-30). Fronts face +y, base at z 0.
  bb_scooter      the red delivery scooter with the logo box on the back (the only way pizza travels)
  bb_box          a pizza box, lid open, pizza inside (logo on the lid)      bb_box_closed   the same box, shut
Pictures: assets/textures/bb_*.png, made by tools/pizza_crew.py from the user's logo."""
import math

import bpy

from creatures_mr import img_mat, mesh

RED, DARK, BLACK, CHROME, GREY = "#d3120c", "#8e0a06", "#121316", "#c9d0d8", "#8d959e"


def _mat(name, col, rough, metal=0.0, coat=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    c = [int(col[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    b.inputs["Base Color"].default_value = [((v + .055) / 1.055) ** 2.4 if v > .04 else v / 12.92 for v in c] + [1]
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = rough, metal
    if "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .08
    return m


def paint():
    return _mat("bb_paint", RED, .28, coat=.8)


def chrome():
    return _mat("bb_chrome", "#d5dbe2", .16, metal=.85)


def loft(k, name, rings, mat, seg=28, power=3.2, sub=1):
    """a smooth shell through rounded-rectangle rings: (centre y, centre z, half width x, half depth, tilt deg)."""
    v, f = [], []
    for (cy, cz, hw, hd, tilt) in rings:
        t = math.radians(tilt)
        for i in range(seg):
            a = 2 * math.pi * i / seg
            c, s = math.cos(a), math.sin(a)
            x = hw * math.copysign(abs(c) ** (2 / power), c)
            d = hd * math.copysign(abs(s) ** (2 / power), s)
            v.append((x, cy + d * math.cos(t), cz + d * math.sin(t)))
    n = len(rings)
    for j in range(n - 1):
        for i in range(seg):
            q = (i + 1) % seg
            f.append((j * seg + i, j * seg + q, (j + 1) * seg + q, (j + 1) * seg + i))
    f.append(tuple(reversed(range(seg)))); f.append(tuple((n - 1) * seg + i for i in range(seg)))
    ob = mesh(k, name, v, f, mat)
    if sub:
        md = ob.modifiers.new("s", "SUBSURF"); md.levels = md.render_levels = sub
    return ob


def tube(k, pts, r, mat, name="bb_tube"):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 4; cu.resolution_u = 10
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts) - 1)
    for b, p in zip(sp.bezier_points, pts):
        b.co = p; b.handle_left_type = b.handle_right_type = "AUTO"
    cu.materials.append(mat)
    ob = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(ob); ob.parent = k.root
    return ob


def picture(k, name, tex, corners, emit=.22, rough=.5):
    """a flat picture on four corners: bottom-left, bottom-right, top-right, top-left as the viewer sees it"""
    return mesh(k, name, list(corners), [(0, 1, 2, 3)], img_mat(name, tex, emit, rough), [(0, 0), (1, 0), (1, 1), (0, 1)], smooth=False)


def wheel(k, y, r=.72):
    k.torus(r - .17, .17, (0, y, r), BLACK, rot=(0, 90, 0), seg=40, ring=14, rough=.8)
    k.cyl(r - .17, .2, (0, y, r), CHROME, rot=(0, 90, 0), sides=40, rough=.25)
    k.cyl(r - .30, .25, (0, y, r), "#9aa2ab", rot=(0, 90, 0), sides=40, rough=.4)
    for i in range(8):                                                       # holes round the hub
        a = math.pi * 2 * i / 8
        k.cyl(.05, .28, (0, y + .3 * math.cos(a), r + .3 * math.sin(a)), BLACK, rot=(0, 90, 0), sides=12, bevel=0)
    k.cyl(.15, .34, (0, y, r), CHROME, rot=(0, 90, 0), rough=.2)
    for i in range(22):                                                      # tread
        a = math.pi * 2 * i / 22
        k.box((.3, .05, .05), (0, y + (r - .005) * math.cos(a), r + (r - .005) * math.sin(a)), "#1d1f23", rot=(math.degrees(a), 0, 0), bevel=0)


def scooter(k):
    red, ch = paint(), chrome()
    wheel(k, -1.75); wheel(k, 2.15)
    # front fender: a half shell over the front wheel
    v, f = [], []
    A, X = 18, 9
    for i in range(A + 1):
        a = math.radians(12 + 160 * i / A)
        for j in range(X + 1):
            u = j / X * 2 - 1
            r = .98 - .17 * abs(u) ** 2.6
            v.append((u * .36, 2.15 + r * math.cos(a) * 1.04, .74 + r * math.sin(a)))
    for i in range(A):
        for j in range(X):
            p = i * (X + 1) + j
            f.append((p, p + 1, p + X + 2, p + X + 1))
    md = mesh(k, "bb_fender", v, f, red).modifiers.new("t", "SOLIDIFY"); md.thickness = .06
    # fork and steering column
    for x in (-.24, .24):
        k.cyl(.07, 1.3, (x, 1.93, 1.28), CHROME, rot=(18, 0, 0), rough=.2)
    k.cyl(.17, 2.4, (0, 1.42, 2.55), DARK, rot=(14, 0, 0))
    # leg shield + floor + rear body (three shells)
    loft(k, "bb_shield", [(1.18, .72, .72, .16, 0), (1.42, 1.0, .92, .17, 8), (1.50, 1.6, 1.02, .16, 10), (1.38, 2.3, .98, .17, 12), (1.2, 2.95, .74, .2, 12), (1.08, 3.35, .48, .2, 12)], red)
    loft(k, "bb_nose", [(1.62, 1.55, .26, .10, 10), (1.66, 2.0, .34, .2, 10), (1.52, 2.6, .36, .24, 12), (1.32, 3.1, .3, .2, 12)], red)
    k.box((1.5, 2.1, .2), (0, .45, .74), DARK, bevel=.08, rough=.35)
    k.box((1.24, 1.7, .05), (0, .42, .86), "#26282c", bevel=.02, rough=.9)
    for i in range(6):
        k.box((1.14, .06, .03), (0, -.2 + i * .25, .895), "#0c0d0f", bevel=0, rough=.9)
    loft(k, "bb_body", [(-1.45, .82, .60, .92, 0), (-1.5, 1.1, .84, 1.16, 0), (-1.52, 1.5, .88, 1.2, 0), (-1.42, 1.85, .74, 1.06, 0), (-1.32, 2.05, .58, .94, 0)], red)
    k.box((.1, 1.0, .5), (0, -1.75, .3), BLACK, bevel=.02)
    for sx in (-1, 1):                                                       # chrome panels, vents, footrests, blinkers
        k.box((.05, .52, .5), (sx * .88, -1.05, 1.42), "#aab2bb", bevel=.02, rough=.25)
        for q in range(4):
            k.box((.03, .44, .035), (sx * .915, -1.05, 1.26 + q * .11), "#4b5158", bevel=0)
        k.box((.05, .5, .06), (sx * .9, -1.75, 1.62), CHROME, bevel=.02, rough=.2)
        k.box((.3, .06, .62), (sx * .72, 1.62, 1.55), "#e8edf2", rot=(-10, 0, 0), bevel=.03, rough=.2)
        k.sphere(.1, (sx * .62, 1.52, 2.72), "#ff9a1f", rough=.2)
    # seat
    loft(k, "bb_seat", [(-.98, 2.06, .5, .80, 0), (-.96, 2.16, .62, .94, 0), (-1.0, 2.36, .60, .92, 2), (-1.02, 2.44, .42, .74, 2)], _mat("bb_seat", "#17181b", .55))
    # headlight, handlebar, mirrors, dials
    hz, hy = 3.62, 1.18
    loft(k, "bb_head", [(hy - .05, hz - .34, .34, .26, 10), (hy + .02, hz - .1, .54, .4, 6), (hy + .02, hz + .16, .52, .38, 0), (hy - .06, hz + .34, .32, .26, 0)], red)
    k.cyl(.34, .16, (0, hy + .42, hz + .02), CHROME, rot=(90, 0, 0), sides=32, rough=.18)
    k.cyl(.28, .18, (0, hy + .435, hz + .02), "#fff6d8", rot=(90, 0, 0), sides=32, rough=.1, emit=.7)
    for sx in (-1, 1):
        tube(k, [(sx * .4, hy - .05, hz + .02), (sx * .85, hy - .12, hz + .06), (sx * 1.15, hy - .3, hz + .04)], .11, red)
        k.cyl(.12, .62, (sx * 1.42, hy - .42, hz + .02), BLACK, rot=(0, 90, -sx * 24), rough=.8)
        k.cyl(.145, .06, (sx * 1.70, hy - .54, hz + .02), "#2a2c31", rot=(0, 90, -sx * 24))
        tube(k, [(sx * 1.15, hy - .12, hz - .02), (sx * 1.4, hy - .02, hz - .06), (sx * 1.62, hy - .22, hz - .05)], .03, ch)
        tube(k, [(sx * .8, hy - .08, hz + .12), (sx * .98, hy + .04, hz + .62), (sx * 1.36, hy - .02, hz + 1.04)], .035, _mat("bb_blk", BLACK, .4))
        m = k.cyl(.34, .09, (sx * 1.44, hy - .02, hz + 1.12), BLACK, rot=(90, 0, sx * 8), sides=32, rough=.35); m.scale = (1.12, .9, 1)
        g = k.cyl(.285, .02, (sx * 1.445, hy - .075, hz + 1.12), "#bfe0f2", rot=(90, 0, sx * 8), sides=32, rough=.05); g.scale = (1.12, .9, 1)
    k.cyl(.2, .05, (0, hy - .2, hz + .33), "#f4f4f0", rot=(20, 0, 0), sides=24)
    k.box((.03, .16, .02), (.03, hy - .2, hz + .365), "#d3120c", rot=(20, 0, 30), bevel=0)
    # the delivery box on a rack
    by, bz, w, h = -2.35, 2.42, 2.0, 1.62
    for sx in (-1, 1):
        tube(k, [(sx * .5, -1.75, 1.8), (sx * .55, -2.2, 2.05), (sx * .55, -3.2, 2.2)], .05, ch)
        tube(k, [(sx * .62, -2.45, 1.5), (sx * .6, -2.95, 2.18)], .045, ch)
    k.box((w + .1, w - .1, .1), (0, by, bz - .12), GREY, bevel=.03, rough=.3)
    k.box((w, w - .2, h), (0, by, bz + h / 2 - .06), "#ededE8".lower(), bevel=.06, rough=.45)
    k.box((w + .12, w - .06, .2), (0, by, bz + h + .02), RED, bevel=.07, rough=.3)
    x, y0, y1, z0, z1 = w / 2 + .012, by - .84, by + .84, bz + .06, bz + h - .16
    picture(k, "bb_sideR", "bb_side.png", [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)])
    picture(k, "bb_sideL", "bb_side.png", [(-x, y1, z0), (-x, y0, z0), (-x, y0, z1), (-x, y1, z1)])
    yb = by - (w - .2) / 2 - .012
    picture(k, "bb_back", "bb_side.png", [(-.9, yb, z0), (.9, yb, z0), (.9, yb, z1), (-.9, yb, z1)])
    for yy, zz, sy, sz in ((by + .905, bz + h / 2, .03, h + .12),):                    # the strap over the front
        k.box((.3, sy, sz), (0, yy, zz), "#4a2f1d", bevel=.01, rough=.8)
        k.box((.38, .05, .22), (0, yy + .02, zz + .1), CHROME, bevel=.02, rough=.2)
    k.box((.3, w - .02, .03), (0, by, bz + h + .135), "#4a2f1d", bevel=.01, rough=.8)
    # tail light, plate, exhaust, stand
    k.box((.5, .12, .2), (0, -2.72, 1.55), "#ff2a1a", bevel=.05, rough=.2, emit=.5)
    k.box((.7, .04, .36), (0, -2.76, 1.2), "#f5f5f0", rot=(-8, 0, 0), bevel=.02)
    tube(k, [(-.45, -.9, .55), (-.62, -1.5, .5), (-.66, -2.0, .56)], .07, ch)
    k.cyl(.17, .95, (-.68, -2.35, .62), CHROME, rot=(84, 0, 0), rough=.2)
    k.cyl(.1, .1, (-.68, -2.83, .67), BLACK, rot=(84, 0, 0))


CARD, CARD_D = "#efe6d4", "#c9a477"


def _tray(k):
    k.box((2.5, 2.5, .07), (0, 0, .035), CARD, bevel=.01, rough=.85)
    for sx in (-1, 1):
        k.box((.07, 2.5, .36), (sx * 1.215, 0, .18), CARD, bevel=.015, rough=.85)
        k.box((2.5, .07, .36), (0, sx * 1.215, .18), CARD, bevel=.015, rough=.85)
    k.box((2.34, 2.34, .02), (0, 0, .08), CARD_D, bevel=0, rough=.9)
    k.box((1.5, .02, .2), (0, 1.256, .18), "#e0241b", bevel=0, rough=.7)


def box_open(k):
    """open box, hinge at the back (-y), pizza inside; the logo is on the outside and the inside of the lid"""
    _tray(k)
    r, n = 1.08, 56
    v, uv = [(0, 0, .2)], [(.5, .5)]
    for i in range(n):
        a = 2 * math.pi * i / n
        v.append((r * math.cos(a), r * math.sin(a), .2)); uv.append((.5 + .455 * math.cos(a), .5 + .455 * math.sin(a)))
    mesh(k, "bb_pizza", v, [(0, i + 1, (i + 1) % n + 1) for i in range(n)], img_mat("bb_pizza", "bb_pizza.png", .3, .5), uv)
    k.torus(1.03, .085, (0, 0, .185), "#d98f3a", seg=48, ring=10, rough=.75)
    k.cyl(1.06, .1, (0, 0, .13), "#b9742c", sides=48, rough=.8)
    for i in range(7):                                                       # pepperoni with some height
        a = i * 2 * math.pi / 6
        R = 0 if i == 6 else .56
        k.cyl(.17, .03, (R * math.cos(a), R * math.sin(a), .215), "#c42f1c", sides=20, bevel=.01, rough=.5)
    t = math.radians(18)                                                     # the lid leans back
    P = lambda x, u, d: (x, -1.25 - u * math.sin(t) + d * math.cos(t), .34 + u * math.cos(t) + d * math.sin(t))
    lid = k.box((2.5, .07, 2.46), P(0, 1.23, 0), CARD, rot=(18, 0, 0), bevel=.015, rough=.85)
    for sx in (-1, 1):
        k.box((.05, .32, 2.4), P(sx * 1.22, 1.23, .17), CARD, rot=(18, 0, 0), bevel=.01, rough=.85)
    k.box((2.5, .32, .05), P(0, 2.44, .17), CARD, rot=(18, 0, 0), bevel=.01, rough=.85)
    c = lambda d, s: [P(-1.17 * s, .06, d), P(1.17 * s, .06, d), P(1.17 * s, 2.4, d), P(-1.17 * s, 2.4, d)]
    picture(k, "bb_lid_in", "bb_lid.png", c(.045, -1))
    picture(k, "bb_lid_out", "bb_lid.png", c(-.045, 1))


def box_closed(k):
    _tray(k)
    k.box((2.56, 2.56, .08), (0, 0, .4), CARD, bevel=.02, rough=.85)
    picture(k, "bb_top", "bb_lid.png", [(1.24, 1.24, .447), (-1.24, 1.24, .447), (-1.24, -1.24, .447), (1.24, -1.24, .447)])
