"""LEFT OUTSIDE props (2026-12-29), all library props "lo_<name>": the FINDER (a giant in a patchwork coat covered in
pockets full of lost things), his hand, Biscuit the dog, and the things people drag in every night. Fronts face +y."""
import math
import os
import random

import bpy

import sets as S
import creatures_sus as CS

FAB = [("#6a3d6e", "#7d4a82"), ("#2f6f73", "#3a8388"), ("#c98f2e", "#dba23c"), ("#a8492f", "#bd5a3c"),
       ("#5f7038", "#718545"), ("#34477f", "#415697"), ("#8a5a34", "#a06c42"), ("#9b3f5c", "#b14e6d")]


def fab(i, dark=False):
    c1, c2 = FAB[i % len(FAB)]
    n = "lo_fab%d%s" % (i % len(FAB), "d" if dark else "")
    m = bpy.data.materials.get(n)
    if m:
        return m
    if dark:
        c1 = c2 = "#" + "".join("%02x" % int(int(c1[j:j + 2], 16) * 0.62) for j in (1, 3, 5))
    return S._noise_mat(n, c1, c2, scale=26, rough=0.95, bump=0.35, detail=6)


def named(n, c1, c2, scale=30, **kw):
    return bpy.data.materials.get(n) or S._noise_mat(n, c1, c2, scale=scale, **kw)


def paint(ob, m):
    ob.data.materials.clear()
    ob.data.materials.append(m)
    return ob


def piv(k, parent, loc, rot=(0, 0, 0), name="lo_piv"):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.parent = parent or k.root
    e.location = loc
    e.rotation_euler = tuple(math.radians(a) for a in rot)
    return e


def on(p, *obs):
    for o in obs:
        o.parent = p
    return obs[0]


def cyc(ob, path, keys):
    """looping motion: keys [(frame, value)]"""
    for f, v in keys:
        setattr(ob, path, v)
        ob.keyframe_insert(path, frame=f)
    act = ob.animation_data.action
    try:
        curves = act.fcurves
    except AttributeError:
        curves = [c for l in act.layers for s_ in l.strips for cb in s_.channelbags for c in cb.fcurves]
    for fc in curves:
        if fc.data_path == path and not any(m.type == "CYCLES" for m in fc.modifiers):
            fc.modifiers.new("CYCLES")


def frustum(k, parent, z0, z1, w0, d0, w1, d1, m, bevel=0.5):
    me = bpy.data.meshes.new("lo_coat")
    v = [(-w0, -d0, z0), (w0, -d0, z0), (w0, d0, z0), (-w0, d0, z0), (-w1, -d1, z1), (w1, -d1, z1), (w1, d1, z1), (-w1, d1, z1)]
    me.from_pydata(v, [], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    me.materials.append(m)
    ob = bpy.data.objects.new("lo_coat", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    md = ob.modifiers.new("b", "BEVEL"); md.width = bevel; md.segments = 3
    return ob


# ------------------------------------------------------------------ lost things that poke out of the pockets
def trinket(k, p, n, s=1.0):
    b, c, sp = k.box, k.cyl, k.sphere
    if n == 0:                                                             # umbrella handle
        o = [c(0.09 * s, 1.5 * s, (0, 0, 0.7 * s), "#7a4a24"), k.torus(0.28 * s, 0.09 * s, (0.28 * s, 0, 1.45 * s), "#7a4a24", rot=(90, 0, 0), seg=14, ring=6)]
    elif n == 1:                                                           # teddy bear
        o = [sp(0.5 * s, (0, 0, 0.45 * s), "#b07a4a"), sp(0.2 * s, (-0.4 * s, 0, 0.85 * s), "#8a5a34"), sp(0.2 * s, (0.4 * s, 0, 0.85 * s), "#8a5a34"),
             sp(0.08 * s, (-0.17 * s, 0.45 * s, 0.55 * s), "#111111"), sp(0.08 * s, (0.17 * s, 0.45 * s, 0.55 * s), "#111111"), sp(0.17 * s, (0, 0.42 * s, 0.32 * s), "#e8c8a0")]
    elif n == 2:                                                           # kite
        o = [b((1.1 * s, 0.08, 1.1 * s), (0, 0, 0.8 * s), "#ef4444", rot=(0, 45, 0)), b((0.08, 0.12, 1.5 * s), (0, 0.03, 0.8 * s), "#facc15"), b((1.5 * s, 0.12, 0.08), (0, 0.03, 0.8 * s), "#facc15")]
    elif n == 3:                                                           # stripy sock
        o = [b((0.45 * s, 0.35 * s, 0.35 * s), (0, 0, (0.2 + j * 0.34) * s), ("#ffffff", "#e0522f")[j % 2], bevel=0.08) for j in range(4)]
    elif n == 4:                                                           # beach ball
        o = [sp(0.6 * s, (0, 0, 0.35 * s), "#f8fafc"), sp(0.605 * s, (0, 0.02, 0.35 * s), "#3b82f6", scale=(0.4, 1, 1)), sp(0.2 * s, (0, 0, 0.88 * s), "#ef4444")]
    elif n == 5:                                                           # rubber duck
        o = [sp(0.5 * s, (0, 0, 0.2 * s), "#facc15"), sp(0.34 * s, (0, 0.1 * s, 0.75 * s), "#facc15"), b((0.3 * s, 0.35 * s, 0.12 * s), (0, 0.45 * s, 0.7 * s), "#f97316"),
             sp(0.06 * s, (-0.14 * s, 0.4 * s, 0.86 * s), "#111111"), sp(0.06 * s, (0.14 * s, 0.4 * s, 0.86 * s), "#111111")]
    elif n == 6:                                                           # books
        o = [b((0.3 * s, 0.4 * s, (1.1 + 0.15 * j) * s), ((-0.33 + j * 0.33) * s, 0, 0.5 * s), ("#22c55e", "#ef4444", "#60a5fa")[j], rot=(0, -5 + j * 5, 0)) for j in range(3)]
    elif n == 7:                                                           # garden gnome hat
        o = [c(0.45 * s, 1.1 * s, (0, 0, 0.95 * s), "#dc2626", r2=0.03), sp(0.42 * s, (0, 0, 0.3 * s), "#f0c8a0"), sp(0.12 * s, (0, 0.42 * s, 0.3 * s), "#e8a080")]
    elif n == 8:                                                           # flag
        o = [c(0.06 * s, 1.8 * s, (0, 0, 0.7 * s), "#d1d5db"), b((0.8 * s, 0.06, 0.5 * s), (0.42 * s, 0, 1.3 * s), "#a855f7")]
    elif n == 9:                                                           # sneaker
        o = [b((0.45 * s, 0.4 * s, 0.9 * s), (0, 0, 0.4 * s), "#38bdf8", bevel=0.12), b((0.5 * s, 0.12 * s, 0.95 * s), (0, -0.22 * s, 0.4 * s), "#ffffff", bevel=0.05)]
    elif n == 10:                                                          # bike wheel
        o = [k.torus(0.75 * s, 0.09 * s, (0, 0, 0.5 * s), "#1f2937", rot=(90, 0, 0), seg=20, ring=6)] + [b((0.04, 0.04, 1.4 * s), (0, 0, 0.5 * s), "#d1d5db", rot=(0, a, 0), bevel=0) for a in (0, 45, 90, 135)]
    else:                                                                  # alarm clock
        o = [c(0.5 * s, 0.3 * s, (0, 0, 0.5 * s), "#14b8a6", rot=(90, 0, 0)), c(0.4 * s, 0.05, (0, 0.17 * s, 0.5 * s), "#ffffff", rot=(90, 0, 0)),
             b((0.05, 0.04, 0.3 * s), (0, 0.21 * s, 0.6 * s), "#111111", bevel=0), b((0.22 * s, 0.04, 0.05), (0.1 * s, 0.21 * s, 0.5 * s), "#111111", bevel=0),
             sp(0.16 * s, (-0.35 * s, 0, 1.0 * s), "#facc15"), sp(0.16 * s, (0.35 * s, 0, 1.0 * s), "#facc15")]
    on(p, *o)


def pocket(k, parent, loc, rot, w, h, i, item=None, name="lo_pocket"):
    """a sewn pocket standing off its surface: pouch, flap, button, stitches, maybe something poking out."""
    p = piv(k, parent, loc, rot, name)
    if item is not None:
        q = piv(k, p, (0, 0.18, h * 0.2), (0, (i * 37) % 24 - 12, 0))
        trinket(k, q, item, s=w * 0.62)
    on(p, paint(k.box((w, 0.5, h), (0, 0.22, 0), "#888888", bevel=0.14), fab(i)))
    on(p, paint(k.box((w + 0.12, 0.16, h * 0.26), (0, 0.5, h * 0.36), "#888888", bevel=0.05), fab(i, True)))
    on(p, k.cyl(0.11 * w, 0.1, (0, 0.62, h * 0.32), "#f1dfa8", rot=(90, 0, 0), sides=12))
    for sx in (-1, 1):
        for j in range(4):
            on(p, k.box((0.05, 0.05, h * 0.12), (sx * w * 0.42, 0.49, h * (-0.38 + j * 0.17)), "#f1dfa8", bevel=0))
    return p


def cover(k, parent, z0, z1, w0, d0, w1, d1, rng, rows, seed=0, skip=None):
    """patches and pockets over a coat piece (front, back, both sides)."""
    H = z1 - z0
    for r in range(rows):
        u = (r + 0.5) / rows
        z, w, d = z0 + H * u, w0 + (w1 - w0) * u, d0 + (d1 - d0) * u
        for face in ("f", "b", "l", "r"):
            half = w if face in "fb" else d
            n = max(2, int(round(half * 2 / 2.35)))
            cw = half * 2 / n
            slope = math.degrees(math.atan2((d0 - d1) if face in "fb" else (w0 - w1), H))
            yaw = {"f": 0, "b": 180, "l": 90, "r": -90}[face]
            base = piv(k, parent, {"f": (0, d, z), "b": (0, -d, z), "l": (-w, 0, z), "r": (w, 0, z)}[face], (0, 0, yaw))
            tip = piv(k, base, (0, 0, 0), (slope, 0, 0))
            for c in range(n):
                x = (c + 0.5) * cw - half
                i = seed + r * 5 + c * 3 + ord(face)
                on(tip, paint(k.box((cw * 0.99, 0.14, H / rows * 1.0), (x, 0.0, 0), "#888888", bevel=0.03), fab(i)))
                if face == "f" and skip and abs(x) < skip[0] and skip[1] < z < skip[2]:
                    continue
                pocket(k, tip, (x + rng.uniform(-0.12, 0.12), 0.05, rng.uniform(-0.12, 0.12)), (0, rng.uniform(-6, 6), 0),
                       cw * 0.74, H / rows * 0.62, i + 2, item=rng.randrange(12) if rng.random() < 0.62 else None)


def glove(k, p, grab=0.0, s=1.0):
    """a big grey glove hanging down from the wrist (origin), fingers curled by grab 0..1"""
    g = named("lo_glove", "#4a4458", "#5c556e", rough=0.9, bump=0.3)
    on(p, paint(k.box((2.6 * s, 1.5 * s, 2.4 * s), (0, 0, -1.2 * s), "#555555", bevel=0.4), g))
    on(p, paint(k.box((2.9 * s, 1.8 * s, 0.6 * s), (0, 0, 0.1 * s), "#555555", bevel=0.2), fab(3)))
    for j in range(4):
        q = piv(k, p, ((-0.95 + j * 0.63) * s, 0, -2.3 * s), (-12 - 38 * grab, 0, 0))
        on(q, paint(k.box((0.55 * s, 0.7 * s, 1.5 * s), (0, 0, -0.65 * s), "#555555", bevel=0.2), g))
        q2 = piv(k, q, (0, 0, -1.35 * s), (30 + 45 * grab, 0, 0))
        on(q2, paint(k.box((0.5 * s, 0.62 * s, 1.2 * s), (0, 0, -0.5 * s), "#555555", bevel=0.2), g))
    q = piv(k, p, (1.2 * s, 0.3 * s, -0.9 * s), (0, 40 - 25 * grab, 0))
    on(q, paint(k.box((0.65 * s, 0.7 * s, 1.7 * s), (0.1 * s, 0, -0.8 * s), "#555555", bevel=0.2), g))


def arm(k, parent, loc, up, fore, rng, seed, grab=0.2, flip=1):
    """sleeve in two pieces + glove; up / fore = rotations (deg) of the upper arm and forearm."""
    a = piv(k, parent, loc, up)
    on(a, paint(k.sphere(1.9, (0, 0, -0.1), "#888888"), fab(seed)))
    frustum(k, a, -6.0, 0.4, 1.55, 1.5, 1.8, 1.7, fab(seed + 1), 0.4)
    b = piv(k, a, (0, 0, -5.8), fore)
    frustum(k, b, -6.2, 0.6, 1.9, 1.8, 1.5, 1.5, fab(seed + 2), 0.4)
    for q, z in ((a, -3.0), (b, -3.2)):
        on(q, paint(k.box((3.5, 3.4, 0.5), (0, 0, z), "#888888", bevel=0.15), fab(seed + 4)))
        pocket(k, q, (0, 1.65, z + 1.6), (0, 0, 0), 1.6, 1.5, seed + 3, item=rng.randrange(12))
        pocket(k, q, (flip * 1.7, 0, z - 1.3), (0, 0, -90 * flip), 1.5, 1.4, seed + 6, item=rng.randrange(12))
    g = piv(k, b, (0, 0, -6.0))
    glove(k, g, grab)
    return a, b, g


def head(k, p, mood="smile"):
    sk = named("lo_skin", "#8f86ab", "#a198bd", rough=0.8, bump=0.15)
    dk = named("lo_hat", "#2b2340", "#3a3054", rough=0.95, bump=0.4)
    on(p, paint(k.box((5.0, 4.4, 4.8), (0, 0, 2.2), "#888888", bevel=1.1), sk))
    f = 2.2
    for sx in (-1, 1):
        on(p, k.sphere(0.95, (sx * 1.15, f - 0.25, 3.0), "#241c34", scale=(1, 0.5, 1)))                    # sockets
        on(p, k.sphere(0.78, (sx * 1.15, f + 0.02, 3.0), "#ffd24a", scale=(1, 0.5, 1), emit=2.2))
        on(p, k.sphere(0.24 if mood != "flat" else 0.15, (sx * 1.1, f + 0.4, 2.92), "#1a1020", scale=(1, 0.5, 1)))
        on(p, paint(k.box((1.6, 0.4, 0.34), (sx * 1.2, f + 0.2, 4.0 if mood == "smile" else 4.15), "#888888",
                          rot=(0, sx * (14 if mood == "smile" else -20), 0), bevel=0.12), dk))
        on(p, paint(k.box((0.7, 1.4, 1.7), (sx * 2.7, -0.1, 2.5), "#888888", bevel=0.3), sk))              # ears
    on(p, paint(k.box((0.9, 1.5, 1.2), (0, f + 0.5, 2.1), "#888888", rot=(-14, 0, 0), bevel=0.35), sk))    # nose
    if mood == "smile":
        n = 13
        for j in range(n):
            u = (j - (n - 1) / 2) / ((n - 1) / 2)
            z = 0.62 + 0.85 * u * u
            on(p, k.box((0.42, 0.3, 0.95 - 0.35 * abs(u)), (u * 1.95, f + 0.02, z), "#1c1226", rot=(0, -u * 32, 0), bevel=0.05))
            on(p, k.box((0.27, 0.2, 0.55 - 0.18 * abs(u)), (u * 1.9, f + 0.16, z), "#fff2c8", rot=(0, -u * 32, 0), bevel=0.05, emit=0.5))
    else:
        for j in range(7):
            u = (j - 3) / 3
            on(p, k.box((0.4, 0.3, 0.26), (u * 1.05, f + 0.1, 0.95 - 0.28 * u * u), "#1c1226", rot=(0, u * 16, 0), bevel=0.06))
    for j in range(16):                                                                                    # straw hair
        a = math.radians(200 + j * 9.4) if j < 0 else math.radians(j * 22.5)
        if math.sin(a) > 0.45:
            continue
        on(p, k.box((0.4, 0.4, 2.0), (math.cos(a) * 2.5, math.sin(a) * 2.2, 3.4), "#d8b46a", rot=(0, math.cos(a) * 14, 0), bevel=0.05))
    h = piv(k, p, (0, -0.1, 4.6), (-3, 6, 0))
    on(h, paint(k.cyl(4.3, 0.35, (0, 0, 0), "#888888", sides=28), dk))
    on(h, paint(k.cyl(2.7, 3.0, (0, 0, 1.6), "#888888", r2=2.2, sides=24), dk))
    h2 = piv(k, h, (0, 0, 3.0), (-8, -18, 0))
    on(h2, paint(k.cyl(2.2, 3.0, (0, 0, 1.2), "#888888", r2=1.0, sides=24), dk))
    on(h, paint(k.cyl(2.78, 0.8, (0, 0, 0.65), "#888888", r2=2.62, sides=24), fab(2)))
    for (x, n, r) in ((-1.4, 9, 20), (0.2, 11, 0), (1.6, 8, -14)):                                          # lost things on the hat band
        q = piv(k, h, (x, math.sqrt(max(0.1, 7.6 - x * x)), 0.5), (0, r, 0))
        trinket(k, q, n, 0.8)
    q = piv(k, h2, (0, 0, 2.7)); trinket(k, q, 5, 1.0)                                                      # the duck on top
    L = CS._light(k, (0, 4.6, 1.2), 420.0, "#ffd9a0", radius=1.0)
    L.parent = p


def finder(k, pose="stand", mood="smile", wiggle=False):
    """The Finder: about 34 tall. pose stand | walk | bend. The big belly pocket is at (0, ~5.2, 9)."""
    rng = random.Random(7)
    boot = named("lo_boot", "#3a2a22", "#4c382c", rough=0.7, bump=0.3)
    for sx in (-1, 1):
        b = piv(k, k.root, (sx * 2.9, 0, 0))
        on(b, paint(k.box((3.4, 6.2, 2.0), (0, 1.4, 1.0), "#444444", bevel=0.6), boot))
        on(b, paint(k.box((3.0, 3.2, 4.0), (0, -0.2, 2.6), "#444444", bevel=0.5), boot))
        for j in range(3):
            on(b, k.box((2.2, 0.16, 0.16), (0, 1.6 + j * 0.8, 2.1 - j * 0.05), "#d8b46a", bevel=0.05))
        on(b, k.box((3.6, 6.4, 0.4), (0, 1.4, 0.2), "#1c1512", bevel=0.1))
        if pose == "walk":
            ph = 0 if sx < 0 else 16
            cyc(b, "location", [(ph - 32, (sx * 2.9, 3.0, 0)), (ph - 16, (sx * 2.9, -3.0, 0)), (ph - 8, (sx * 2.9, 0, 3.2)), (ph, (sx * 2.9, 3.0, 0))])
    body = piv(k, k.root, (0, 0, -6.5 if pose == "bend" else 0))
    if pose == "walk":
        cyc(body, "rotation_euler", [(0, (math.radians(-4), math.radians(-3), 0)), (16, (math.radians(-4), math.radians(3), 0)), (32, (math.radians(-4), math.radians(-3), 0))])
    A = (3.0, 13.5, 7.0, 5.2, 5.7, 4.3)
    frustum(k, body, *A, fab(0), 0.5)
    cover(k, body, *A, rng, 4, 1, skip=(2.6, 6.5, 12.0))
    on(body, paint(k.box((14.3, 10.7, 0.7), (0, 0, 3.0), "#888888", bevel=0.2), fab(6)))
    # the big pocket (Biscuit's)
    bp = pocket(k, body, (0, 4.95, 9.0), (6, 0, 0), 4.0, 3.4, 5, name="lo_bigpocket")
    if wiggle:
        cyc(bp, "rotation_euler", [(0, (0.1, 0, 0)), (3, (0.16, 0.16, 0.05)), (6, (0.06, -0.12, -0.05)), (9, (0.18, -0.17, 0.04)), (12, (0.08, 0.13, 0)), (15, (0.1, 0, 0))])
        cyc(bp, "scale", [(0, (1, 1, 1)), (4, (1.08, 1.25, 0.94)), (8, (0.95, 1.05, 1.1)), (12, (1.06, 1.3, 0.97)), (15, (1, 1, 1))])
    lean = {"stand": 0, "walk": -5, "bend": -72}[pose]
    t = piv(k, body, (0, 0, 13.0), (lean, 0, 0))
    Bx = (-0.5, 10.5, 5.8, 4.4, 4.3, 3.2)
    frustum(k, t, *Bx, fab(5), 0.5)
    cover(k, t, *Bx, rng, 4, 3)
    n = piv(k, t, (0, 0, 10.6), (-lean * 0.93, 0, 0))
    # scarf
    on(n, paint(k.torus(2.5, 0.75, (0, 0, 0.1), "#888888", seg=22, ring=8), fab(3)))
    for j in range(5):
        on(n, paint(k.box((1.3, 0.4, 1.1), (1.5, 3.1, -0.7 - j * 1.0), "#888888", bevel=0.1), fab(3 if j % 2 else 2)))
    head(k, piv(k, n, (0, 0.8 if pose != "bend" else 1.6, 0.3 if pose != "bend" else -2.4)), mood)
    if pose == "bend":
        arm(k, t, (-5.2, 0, 9.0), (66, -10, 0), (12, 6, 0), rng, 1, flip=-1)
        arm(k, t, (5.2, 0, 9.0), (66, 10, 0), (12, -6, 0), rng, 4)
    else:
        for sx, sd in ((-1, 1), (1, 4)):
            a, b, g = arm(k, t, (sx * 5.0, 0, 9.4), (8, sx * -16, 0), (-22, sx * 8, 0), rng, sd, flip=sx)
            if pose == "walk":
                s = 14 * sx
                cyc(a, "rotation_euler", [(0, tuple(map(math.radians, (8 + s, sx * -16, 0)))), (16, tuple(map(math.radians, (8 - s, sx * -16, 0)))), (32, tuple(map(math.radians, (8 + s, sx * -16, 0))))])
    rim = CS._light(k, (9, 14, 22), 2600.0, "#b9a8ff", radius=3.0)
    CS._light(k, (-8, 15, 8), 1700.0, "#ffcf96", radius=3.0)


def finder_stand(k): finder(k)
def finder_flat(k): finder(k, mood="flat")
def finder_walk(k): finder(k, "walk")
def finder_bend(k): finder(k, "bend")
def finder_bendflat(k): finder(k, "bend", "flat")
def finder_wiggle(k): finder(k, mood="flat", wiggle=True)


def hand(k):
    """his arm reaching down out of the sky; fingertips near z 0, wrist at z 5"""
    rng = random.Random(3)
    g = piv(k, k.root, (0, 0, 5.2)); glove(k, g, 0.75, 1.25)
    for j in range(7):
        frustum(k, k.root, 5.2 + j * 5.0, 10.3 + j * 5.0, 2.2, 2.1, 2.05, 1.95, fab(j * 3 + 1), 0.35)
        on(k.root, paint(k.box((4.7, 4.5, 0.6), (0, 0, 5.6 + j * 5.0), "#888888", bevel=0.2), fab(j * 3 + 4)))
        for (loc, yaw) in (((0, 2.1, 8.1 + j * 5), 0), ((2.15, 0, 7.9 + j * 5), -90), ((-2.15, 0, 7.9 + j * 5), 90)):
            pocket(k, k.root, loc, (0, 0, yaw), 2.3, 2.1, j + yaw // 90 + 5, item=rng.randrange(12))
    CS._light(k, (3, 9, 6), 900.0, "#ffd9a0", radius=2.0)


# ------------------------------------------------------------------ Biscuit
def dog(k, pose="stand"):
    """Biscuit: a small caramel dog, cream muzzle and belly, one brown eye patch, red collar with a gold tag."""
    fur = named("lo_fur", "#d9964a", "#e6a85c", rough=0.95, bump=0.4)
    crm = named("lo_fur2", "#fbeed6", "#fff6e4", rough=0.95, bump=0.3)
    brn = named("lo_fur3", "#7c4a24", "#8d582e", rough=0.95, bump=0.3)
    F = lambda o, m=fur: paint(o, m)
    hp = (0, 1.35, 2.35)
    if pose == "sleep":
        on(k.root, F(k.box((1.9, 2.9, 1.1), (0, 0, 0.6), "#888888", bevel=0.45)))
        on(k.root, F(k.box((1.0, 0.9, 0.4), (0.7, 1.6, 0.22), "#888888", bevel=0.15), crm))
        hp = (0, 1.7, 0.75)
    elif pose == "peek":
        for sx in (-1, 1):
            on(k.root, F(k.box((0.6, 0.55, 0.5), (sx * 1.0, 0.6, 0.0), "#888888", bevel=0.18), crm))
        on(k.root, F(k.box((1.4, 1.0, 2.0), (0, -0.3, -0.7), "#888888", bevel=0.3)))
        hp = (0, 0.1, 1.0)
    else:
        sit = pose == "sit"
        b = piv(k, k.root, (0, -0.2, 1.5), (38 if sit else 0, 0, 0))
        on(b, F(k.box((1.45, 2.5, 1.35), (0, 0, 0), "#888888", bevel=0.4)))
        on(b, F(k.box((1.1, 1.5, 0.4), (0, 0.3, -0.58), "#888888", bevel=0.15), crm))
        if sit:
            hp = (0, 0.75, 2.95)
        for sx in (-1, 1):
            for y in (0.85, -1.05):
                q = piv(k, k.root, (sx * 0.45, y + (0.0 if not sit else (0.1 if y > 0 else 0.35)), 1.15 if not (sit and y < 0) else 0.55))
                L = 1.1 if not (sit and y < 0) else 0.5
                on(q, F(k.box((0.45, 0.45, L), (0, 0, -L / 2 + 0.05), "#888888", bevel=0.12)))
                on(q, F(k.box((0.5, 0.62, 0.28), (0, 0.1, -L + 0.12), "#888888", bevel=0.1), crm))
                if pose == "run":
                    s = 42 if y > 0 else -42
                    cyc(q, "rotation_euler", [(0, (math.radians(s), 0, 0)), (4, (math.radians(-s), 0, 0)), (8, (math.radians(s), 0, 0))])
    if pose != "peek":
        t = piv(k, k.root, (0, -1.4, 1.9 if pose not in ("sleep", "sit") else (0.9 if pose == "sleep" else 0.8)), (-35, 0, 0))
        on(t, F(k.box((0.32, 0.32, 1.2), (0, 0, 0.55), "#888888", bevel=0.12)), F(k.box((0.34, 0.34, 0.35), (0, 0, 1.15), "#888888", bevel=0.12), crm))
        if pose != "sleep":
            cyc(t, "rotation_euler", [(0, (-0.6, -0.55, 0)), (4, (-0.6, 0.55, 0)), (8, (-0.6, -0.55, 0))])
    h = piv(k, k.root, hp)
    on(h, F(k.box((1.75, 1.5, 1.5), (0, 0, 0.1), "#888888", bevel=0.42)))
    on(h, F(k.box((1.05, 0.8, 0.7), (0, 0.95, -0.22), "#888888", bevel=0.24), crm))
    on(h, F(k.box((0.42, 0.2, 0.9), (0, 0.7, 0.45), "#888888", bevel=0.1), crm))
    on(h, k.sphere(0.2, (0, 1.36, 0.02), "#1a1210", scale=(1.25, 0.9, 0.9), rough=0.2))
    on(h, F(k.box((0.72, 0.1, 0.72), (0.45, 0.73, 0.32), "#888888", bevel=0.04), brn))
    for sx in (-1, 1):
        if pose == "sleep":
            on(h, k.box((0.36, 0.06, 0.07), (sx * 0.45, 0.8, 0.28), "#1a1210", rot=(0, sx * 10, 0), bevel=0.02))
        else:
            on(h, k.sphere(0.23, (sx * 0.45, 0.76, 0.3), "#141010", rough=0.1, scale=(1, 0.5, 1.1)))
            on(h, k.sphere(0.08, (sx * 0.45 - 0.07, 0.88, 0.4), "#ffffff", emit=0.8))
        e = piv(k, h, (sx * 0.8, -0.05, 0.75), (0, sx * -10, 0))
        on(e, F(k.box((0.3, 0.75, 1.15), (sx * 0.12, 0, -0.5), "#888888", bevel=0.12), brn))
        if pose in ("run", "peek"):
            cyc(e, "rotation_euler", [(0, (0, sx * -0.1, 0)), (4, (0, sx * -0.9, 0)), (8, (0, sx * -0.1, 0))])
    if pose != "sleep":
        on(h, k.box((0.62, 0.1, 0.16), (0, 1.3, -0.45), "#5a1a1a", bevel=0.05))
        on(h, k.box((0.38, 0.35, 0.12), (0, 1.38, -0.58), "#f472b6", rot=(-35, 0, 0), bevel=0.05))
        on(h, k.box((1.5, 1.25, 0.28), (0, -0.05, -0.75), "#dc2626", bevel=0.08))
        on(h, k.cyl(0.24, 0.08, (0, 0.72, -0.95), "#fbbf24", rot=(90, 0, 0), rough=0.25))
    if pose == "peek":
        cyc(h, "rotation_euler", [(0, (0.05, -0.12, -0.1)), (5, (-0.18, 0, 0)), (10, (0.05, 0.12, 0.1)), (15, (-0.18, 0, 0)), (20, (0.05, -0.12, -0.1))])


def dog_stand(k): dog(k)
def dog_run(k): dog(k, "run")
def dog_sit(k): dog(k, "sit")
def dog_peek(k): dog(k, "peek")
def dog_sleep(k): dog(k, "sleep")


def bowl(k):
    """the little blue bowl, BISCUIT around the front, a few old crumbs inside"""
    k.cyl(1.25, 0.9, (0, 0, 0.45), "#2f7fe0", r2=1.0, sides=40, rough=0.3)
    k.torus(1.02, 0.1, (0, 0, 0.9), "#63a6f2", seg=36, ring=8, rough=0.3)
    k.torus(1.25, 0.08, (0, 0, 0.08), "#1f5fb0", seg=36, ring=8, rough=0.3)
    k.cyl(0.88, 0.04, (0, 0, 0.9), "#1b3f78", bevel=0)
    for j in range(7):
        k.box((0.16, 0.12, 0.08), (math.cos(j * 2.3) * 0.5, math.sin(j * 1.9) * 0.5, 0.95), "#b07a4a", rot=(0, 0, j * 40), bevel=0.02)
    me = bpy.data.meshes.new("lo_label")
    v, f, uv, n = [], [], [], 16
    for i in range(n + 1):
        a = math.radians(150 - 120 * i / n)
        for z, r in ((0.14, 1.235), (0.78, 1.045)):
            v.append((math.cos(a) * r, math.sin(a) * r, z))
    for i in range(n):
        f.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
        for q in ((i, 0), (i + 1, 0), (i + 1, 1), (i, 1)):
            uv.append((1 - q[0] / n, q[1]))
    me.from_pydata(v, [], f)
    me.uv_layers.new(name="UVMap")
    for li, c in enumerate(uv):
        me.uv_layers[0].data[li].uv = c
    me.materials.append(CS._img_mat("lo_m_biscuit", "lo_biscuit.png", 0.15, 0.3))
    ob = bpy.data.objects.new("lo_label", me); bpy.context.scene.collection.objects.link(ob); ob.parent = k.root


def gnome(k, col="#dc2626", coat="#3b82f6"):
    k.cyl(0.55, 1.0, (0, 0, 0.6), coat, r2=0.4, rough=0.6)
    for sx in (-1, 1):
        k.box((0.35, 0.55, 0.25), (sx * 0.25, 0.12, 0.12), "#4a2f1c", bevel=0.08)
        k.box((0.22, 0.24, 0.65), (sx * 0.5, 0.12, 0.75), coat, rot=(-20, sx * -14, 0), bevel=0.08)
        k.sphere(0.13, (sx * 0.56, 0.24, 0.45), "#f0c8a0")
        k.sphere(0.055, (sx * 0.14, 0.38, 1.42), "#141010")
    k.box((1.0, 0.95, 0.14), (0, 0, 0.55), "#3a2416", bevel=0.05); k.box((0.22, 0.1, 0.2), (0, 0.5, 0.55), "#facc15", bevel=0.03)
    k.sphere(0.42, (0, 0, 1.35), "#f0c8a0")
    k.sphere(0.42, (0, 0.14, 1.12), "#f8fafc", scale=(1, 0.8, 1.15), rough=0.95)
    k.sphere(0.11, (0, 0.44, 1.32), "#e88a6a")
    k.cyl(0.5, 1.2, (0, -0.03, 2.15), col, r2=0.02, rough=0.7); k.torus(0.44, 0.08, (0, -0.03, 1.6), "#f8fafc")


def gnome_a(k): gnome(k)
def gnome_b(k): gnome(k, "#16a34a", "#f59e0b")
def gnome_c(k): gnome(k, "#7c3aed", "#ef4444")


def trampoline(k):
    k.torus(3.4, 0.16, (0, 0, 2.0), "#9ca3af", seg=36, ring=8, rough=0.3)
    k.cyl(2.75, 0.06, (0, 0, 2.0), "#1f2937", sides=36, bevel=0)
    for j in range(24):
        a = 2 * math.pi * j / 24
        k.box((0.78, 0.7, 0.14), (math.cos(a) * 3.1, math.sin(a) * 3.1, 2.08), ("#2563eb", "#facc15")[j % 2], rot=(0, 0, math.degrees(a)), bevel=0.04)
    for j in range(6):
        a = 2 * math.pi * j / 6
        k.cyl(0.13, 2.0, (math.cos(a) * 3.3, math.sin(a) * 3.3, 1.0), "#9ca3af", rough=0.3)
        k.cyl(0.2, 0.15, (math.cos(a) * 3.3, math.sin(a) * 3.3, 0.08), "#1f2937")


def trashcan(k):
    k.cyl(0.95, 2.6, (0, 0, 1.45), "#7d8894", r2=1.15, sides=24, rough=0.35)
    for z in (0.7, 1.4, 2.1):
        k.torus(1.0 + z * 0.06, 0.05, (0, 0, z), "#9aa5b1", seg=28, ring=6, rough=0.3)
    k.cyl(1.25, 0.3, (0, 0, 2.9), "#8d98a4", r2=1.0, rough=0.35)
    k.box((0.6, 0.14, 0.14), (0, 0, 3.15), "#4b5563", bevel=0.05)
    k.box((0.5, 0.35, 0.08), (0.5, 0.9, 2.78), "#facc15", rot=(20, 0, 10), bevel=0.02)          # a banana peel poking out
    for sx in (-1, 1):
        k.torus(0.3, 0.07, (sx * 1.2, 0, 2.0), "#4b5563", rot=(0, 90, 0), seg=14, ring=6)


def wagon(k):
    k.box((2.2, 3.6, 0.9), (0, 0, 1.2), "#dc2626", bevel=0.1); k.box((1.9, 3.3, 0.2), (0, 0, 1.62), "#991b1b", bevel=0.02)
    for sx in (-1, 1):
        for y in (-1.2, 1.2):
            k.cyl(0.55, 0.25, (sx * 1.15, y, 0.55), "#1f2937", rot=(0, 90, 0)); k.cyl(0.2, 0.3, (sx * 1.15, y, 0.55), "#f8fafc", rot=(0, 90, 0))
    k.box((0.12, 2.2, 0.12), (0, 2.6, 1.9), "#1f2937", rot=(38, 0, 0)); k.box((0.9, 0.14, 0.14), (0, 3.45, 2.58), "#1f2937")
    for j, (x, y, n) in enumerate(((-0.5, 0.9, 4), (0.45, 0.6, 1), (-0.3, -0.5, 5), (0.5, -0.9, 2))):
        trinket(k, piv(k, k.root, (x, y, 1.6)), n, 0.95)


def flamingo(k):
    k.sphere(0.75, (0, 0, 2.4), "#f472b6", scale=(0.75, 1.2, 0.8)); k.sphere(0.3, (0, -0.95, 2.6), "#ec4899", scale=(0.7, 1.4, 0.8))
    for (y, z, r) in ((0.85, 2.75, -35), (1.05, 3.3, 5), (0.95, 3.85, 20)):
        k.box((0.24, 0.24, 0.75), (0, y, z), "#f472b6", rot=(r, 0, 0), bevel=0.1)
    k.sphere(0.32, (0, 1.0, 4.25), "#f472b6"); k.box((0.18, 0.55, 0.2), (0, 1.4, 4.1), "#1f2937", rot=(-25, 0, 0), bevel=0.06)
    for sx in (-1, 1):
        k.sphere(0.06, (sx * 0.27, 1.12, 4.33), "#111111"); k.cyl(0.05, 1.9, (sx * 0.25, 0, 0.95), "#9ca3af")


def boot(k):
    """one giant boot with the coat hem above it (it lands behind Milo)"""
    m = named("lo_boot", "#3a2a22", "#4c382c", rough=0.7, bump=0.3)
    paint(k.box((3.4, 6.2, 2.0), (0, 1.4, 1.0), "#444444", bevel=0.6), m); paint(k.box((3.0, 3.2, 9.0), (0, -0.2, 5.0), "#444444", bevel=0.5), m)
    k.box((3.6, 6.4, 0.4), (0, 1.4, 0.2), "#1c1512", bevel=0.1)
    for j in range(7):
        k.box((2.2, 0.16, 0.16), (0, 1.55, 2.2 + j * 0.7), "#d8b46a", rot=(0, 12 * (-1) ** j, 0), bevel=0.05)


def leash(k):
    """THE LEASH: red strap folded in two long loops over a hook (top at z 0), a padded handle, a brass clip"""
    a = k.torus(0.42, 0.075, (-0.1, 0, -1.15), "#d9332b", rot=(90, 0, 0), seg=30, ring=6); a.scale = (1.0, 2.75, 1.3)
    b = k.torus(0.3, 0.075, (0.12, 0.14, -1.5), "#e2473c", rot=(90, 0, 0), seg=30, ring=6); b.scale = (1.0, 5.0, 1.3)
    k.box((0.3, 0.2, 0.9), (-0.5, 0.0, -1.2), "#7a1a16", bevel=0.08)
    k.box((0.16, 0.14, 1.3), (0.2, 0.2, -3.4), "#d9332b", bevel=0.04); k.box((0.24, 0.2, 0.2), (0.2, 0.2, -4.0), "#fbbf24", bevel=0.05, rough=0.25)
    k.torus(0.17, 0.055, (0.2, 0.2, -4.25), "#fbbf24", rot=(90, 0, 0), seg=16, ring=6, rough=0.25)
    k.cyl(0.26, 0.06, (0.55, 0.26, -2.9), "#3b82f6", rot=(90, 0, 0), rough=0.3); k.torus(0.1, 0.03, (0.5, 0.26, -2.6), "#d1d5db", rot=(90, 0, 0), seg=12, ring=5)


def lock(k):
    """all that is left of a bike: its chain lock and a little helmet"""
    for j in range(20):
        a = 2 * math.pi * j / 20
        k.torus(0.13, 0.05, (math.cos(a) * 0.9, math.sin(a) * 0.7, 0.1), "#c4cad0", rot=(90 * (j % 2), 0, math.degrees(a) + 90), seg=10, ring=5, rough=0.25)
    k.box((0.5, 0.25, 0.42), (0.0, 0.78, 0.22), "#f0b429", bevel=0.06, rough=0.3); k.box((0.08, 0.05, 0.16), (0, 0.92, 0.22), "#1f2937", bevel=0)
    k.sphere(0.75, (1.9, 0.2, 0.32), "#38bdf8", scale=(0.85, 1.1, 0.75), rough=0.3); k.box((0.2, 1.4, 0.1), (1.9, 0.2, 0.86), "#ffffff", bevel=0.04)


NAMES = [n for n, f in list(globals().items()) if callable(f) and getattr(f, "__module__", "") == __name__ and
         n.startswith(("finder_", "dog_", "gnome_"))] + ["hand", "bowl", "trampoline", "trashcan", "wagon", "flamingo", "boot"]
