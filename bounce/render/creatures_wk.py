"""NEVER STOP WALKING props (2026-12-31), library props "wk_<name>". Houses on sleds, ropes, the wall light, the giant's
book and the treadmill's button panel. NIGHT is switched on by the set (windows and lamps glow)."""
import math
import random

import bpy

import sets as S
from sets import Batch, mat
from creatures_mr import img_mat, mesh
from creatures_pizza import picture, tube, _mat

NIGHT = False
GLOW = 1.0
_M = {}


def M(name, col, rough=.6, emit=0.0):
    if name not in _M:
        _M[name] = mat("wk_" + name, col, rough, emit)
    return _M[name]


def texture(m, kind, size=1.0, amt=.25, bump=.3):
    """surface detail on top of a plain colour, fixed to the object so nothing crawls or flickers.
    grain_x / grain_z: wood with the grain lying down / standing up; tiles: roof tiles; brick; leaf: leafy clumps; photo:<file>: a real photo's light and dark"""
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; col = tuple(b.inputs["Base Color"].default_value); L = nt.links
    N = lambda t, **k: [n := nt.nodes.new("ShaderNode" + t), [setattr(n, a, v) for a, v in k.items()]][0]
    tc = N("TexCoord").outputs["Object"]; mp = N("Mapping"); L.new(tc, mp.inputs[0]); sc = mp.inputs["Scale"]
    if kind in ("tiles", "brick"):
        sp = N("SeparateXYZ"); L.new(tc, sp.inputs[0]); cb = N("CombineXYZ"); br = N("TexBrick")
        ab = N("Math", operation="ABSOLUTE"); L.new(sp.outputs["X"], ab.inputs[0]); ad = N("Math", operation="ADD"); L.new(sp.outputs["X"], ad.inputs[0]); L.new(sp.outputs["Y"], ad.inputs[1])
        L.new(sp.outputs["Y"] if kind == "tiles" else ad.outputs[0], cb.inputs[0]); L.new(ab.outputs[0] if kind == "tiles" else sp.outputs["Z"], cb.inputs[1]); L.new(cb.outputs[0], br.inputs["Vector"])
        br.inputs["Scale"].default_value = 1.0; br.inputs["Brick Width"].default_value = 1.55 * size; br.inputs["Row Height"].default_value = (1.383 if kind == "tiles" else .62) * size
        br.inputs["Mortar Size"].default_value = .05 * size; br.inputs["Mortar Smooth"].default_value = .6; br.inputs["Bias"].default_value = 0
        f = lambda q: tuple(min(1, c * q) for c in col[:3]) + (1,)
        br.inputs["Color1"].default_value, br.inputs["Color2"].default_value, br.inputs["Mortar"].default_value = f(1 + amt * .7), f(1 - amt), f(.42) if kind == "tiles" else S.hexcol("#d8c3ae")
        out, h, inv = br.outputs[0], br.outputs["Fac"], True
    else:
        inv = False
        if kind == "leaf":
            sc.default_value = (1.15 / size,) * 3; nz = N("TexNoise"); nz.inputs["Scale"].default_value = 1.2; L.new(mp.outputs[0], nz.inputs["Vector"]); mx = N("VectorMath", operation="ADD"); L.new(mp.outputs[0], mx.inputs[0]); L.new(nz.outputs["Color"], mx.inputs[1])
            t = N("TexVoronoi", feature="F1"); L.new(mx.outputs[0], t.inputs["Vector"]); h = N("Math", operation="SUBTRACT"); h.inputs[0].default_value = 1; L.new(t.outputs["Distance"], h.inputs[1]); h = h.outputs[0]
        elif kind.startswith("photo:"):
            import os
            sc.default_value = (1 / size,) * 3; t = N("TexImage", projection="BOX", projection_blend=.3); t.image = bpy.data.images.load(os.path.join(S.TEX, kind[6:]), check_existing=True); L.new(mp.outputs[0], t.inputs[0]); bw = N("RGBToBW"); L.new(t.outputs[0], bw.inputs[0]); h = bw.outputs[0]
        else:
            k = {"grain_x": (.22, .22, 4.2), "grain_z": (3.6, 3.6, .2)}[kind]; sc.default_value = tuple(q / size for q in k); t = N("TexNoise"); t.inputs["Detail"].default_value = 4; t.inputs["Distortion"].default_value = .7; L.new(mp.outputs[0], t.inputs["Vector"]); h = t.outputs["Fac"]
        mr = N("MapRange"); L.new(h, mr.inputs["Value"]); lo, hi = ((.25, .9) if kind == "leaf" else (.3, .7) if "grain" in kind else (.16, .55)); mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = lo, hi
        mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 1 - amt, 1 + amt * .55
        vm = N("VectorMath", operation="SCALE"); vm.inputs[0].default_value = col[:3]; L.new(mr.outputs[0], vm.inputs["Scale"]); out = vm.outputs[0]
    L.new(out, b.inputs["Base Color"]); bp = N("Bump", invert=inv); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .12 if kind != "leaf" else .5; L.new(h, bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    return m


def T(name, kind, size=1.0, amt=.25, bump=.3):
    """texture a library material once"""
    m = _M[name]
    if not m.get("tex"):
        texture(m, kind, size, amt, bump); m["tex"] = 1
    return m


def _pic(k, tex, corners, em=.2):
    return picture(k, tex, tex + ".png", corners, em)


def _shade(h, f):
    c = [int(h[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(v * f if f < 1 else v + (255 - v) * (f - 1)))) for v in c)


def _wobble(ob, key, z0, h, d, hw, zt):
    """cartoon shape: narrow feet, wide shoulders, a pointy roof with swooping eaves, a crooked lean"""
    return                                                        # 2026-12-31: realistic again, straight walls


def _house(k, key, wall, roof, door, tip=False, sign=None):
    """a small cartoon cottage, 15 x 12, front +y, standing on a wooden sled with a hook on the -x side"""
    g = bpy.data.objects.new("wk_h", None); S._link(g); g.parent = k.root
    if tip:
        g.rotation_euler[2] = math.radians(-90)                    # the prop is placed with yaw 90 so "pitch" tips it over the cliff
    B = Batch("wk_house"); r = random.Random(len(key))
    W, W2 = M(key + "_w", wall, .8), M(key + "_w2", _shade(wall, .87), .8)
    RF, RF2, TR = M(key + "_r", roof, .75), M(key + "_r2", _shade(roof, .82), .75), M("trim", "#fffaf0", .6)
    WD, WD2, DR = M("wood", "#8a5a34", .85), M("wood2", "#6b4326", .85), M(key + "_d", door, .5)
    GL = M("glassN", "#ffcf6b", .3, 3.0) if NIGHT else M("glassD", "#8fdcff", .08)
    ST, GR, FL = M("stone", "#a9a4a0", .9), M("leaf", "#4f7a36", .8), [M("f1", "#d9557c"), M("f2", "#e9bd4a"), M("f3", "#f6f2ea")]
    T(key + "_w", "grain_x", 1.0, .16, .35); T(key + "_w2", "grain_x", 1.0, .16, .3); T("trim", "grain_z", 1.2, .10, .25); T(key + "_d", "grain_z", 1.0, .2, .35)
    T("wood", "grain_x", .9, .36, .5); T("wood2", "grain_x", .9, .36, .5); T(key + "_r", "tiles", 1.0, .2, .8); T(key + "_r2", "tiles", 1.0, .2, .8); T("stone", "photo:concrete_col.jpg", 5.0, .3, .4)
    M("brick", "#b5563f", .9); T("brick", "brick", 1.0, .28, .7)
    IR = M("iron", "#3a3d45", .4); W2D = M(key + "_d2", _shade(door, .8), .5)
    w, d, h, z0 = 15.0, 12.0, 9.0, 1.1
    for y in (-4.4, 4.4):                                          # sled runners and deck
        B.box((0, y, .35), (w + 2.4, .9, .7), WD2)
    for i in range(9):
        B.box((-w / 2 - .4 + i * (w + .8) / 8, 0, .86), (1.75, d + 1.0, .42), WD if i % 2 else WD2)
    B.box((0, 0, z0 + h / 2), (w, d, h), W)
    for i in range(15):                                            # lapped boards, all round: every board stands out at its foot
        z = z0 + .7 + i * (h - .7) / 15; o = B.parts.setdefault(W, ([], [])); v, f = o; q = len(v); bh = (h - .7) / 15; a, b = .13, .03
        v += [(-w / 2 - a, -d / 2 - a, z), (w / 2 + a, -d / 2 - a, z), (w / 2 + a, d / 2 + a, z), (-w / 2 - a, d / 2 + a, z), (-w / 2 - b, -d / 2 - b, z + bh), (w / 2 + b, -d / 2 - b, z + bh), (w / 2 + b, d / 2 + b, z + bh), (-w / 2 - b, d / 2 + b, z + bh)]
        f += [(q, q + 3, q + 2, q + 1), (q, q + 1, q + 5, q + 4), (q + 1, q + 2, q + 6, q + 5), (q + 2, q + 3, q + 7, q + 6), (q + 3, q, q + 4, q + 7)]
    gt = M("gutter", "#e8e4da", .4)
    for sx in (-1, 1):                                             # gutters and a down pipe
        B.box((sx * (w / 2 + 1.25), 0, z0 + h - 1.05), (.34, d + 2.4, .3), gt); B.box((sx * (w / 2 + .32), d / 2 - .9, z0 + h / 2 - .3), (.26, .26, h - .8), gt); B.box((sx * (w / 2 + .75), d / 2 - .9, z0 + h - .95), (1.0, .24, .24), gt)
    B.box((0, 0, z0 + .35), (w + .4, d + .4, .7), ST)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box((sx * w / 2, sy * d / 2, z0 + h / 2), (.95, .95, h), TR)
    zt, rise, ov = z0 + h, 6.4, 1.3                                # gable faces the street
    hw = w / 2 + ov
    for ob, col in ((1, RF), (-1, RF)):
        n = 7
        for i in range(n):                                         # shingle steps
            a0, a1 = i / n, (i + 1) / n
            x0, x1 = hw * (1 - a0), hw * (1 - a1)
            zz0, zz1 = zt - .9 + (rise + 1.3) * a0, zt - .9 + (rise + 1.3) * a1
            y = d / 2 + ov
            v = [(ob * x0, -y, zz0), (ob * x0, y, zz0), (ob * x1, y, zz1), (ob * x1, -y, zz1)]
            v += [(a, b, c + .62) for a, b, c in v]
            vs, fs = B.parts.setdefault(RF if i % 2 else RF2, ([], [])); o = len(vs); vs += v
            f = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
            fs += [tuple(o + q for q in (t if ob < 0 else t[::-1])) for t in f]
    for sy in (-1, 1):                                             # gable walls
        vs, fs = B.parts.setdefault(W, ([], [])); o = len(vs)
        vs += [(-w / 2, sy * d / 2, zt), (w / 2, sy * d / 2, zt), (0, sy * d / 2, zt + rise - .3)]; fs.append((o, o + 1, o + 2) if sy < 0 else (o, o + 2, o + 1))
    B.box((4.2, -1.6, zt + 5.2), (1.9, 1.9, 6.0), M("brick", "#b5563f", .9)); B.box((4.2, -1.6, zt + 8.3), (2.4, 2.4, .5), ST)

    def window(x, y, z, sx, sy, ww=2.9, hh=3.1):
        """sx/sy: outward normal"""
        if sy:
            bx = lambda a, b, c, q, e, f, m: B.box((x + a, y + sy * b, z + c), (q, e, f), m)
        else:
            bx = lambda a, b, c, q, e, f, m: B.box((x + sx * b, y + a, z + c), (e, q, f), m)
        bx(0, .1, 0, ww + .8, .35, hh + .8, TR); bx(0, .22, 0, ww, .3, hh, GL)
        bx(0, .32, 0, .22, .3, hh, TR); bx(0, .32, 0, ww, .3, .22, TR)
        bx(0, .6, -hh / 2 - .5, ww + 1.0, 1.0, .75, WD)
        for i in range(4):
            q = -ww / 2 + .3 + i * (ww - .5) / 3
            for _ in range(5):
                u, c, t = q + r.uniform(-.4, .4), .65 + r.uniform(-.25, .3), -hh / 2 + r.uniform(0, .5); pt = (x + u, y + sy * c, z + t) if sy else (x + sx * c, y + u, z + t)
                B.sphere(pt, r.uniform(.16, .26), GR, seg=7, rings=5, scale=(1, 1, .7), jitter=r)
            for _ in range(3):
                u, c, t = q + r.uniform(-.35, .35), .72 + r.uniform(-.2, .35), -hh / 2 + r.uniform(.35, .75); pt = (x + u, y + sy * c, z + t) if sy else (x + sx * c, y + u, z + t)
                B.sphere(pt, r.uniform(.11, .17), FL[(i + len(key)) % 3], seg=8, rings=5, scale=(1, 1, .75))
        for s in (-1, 1):
            bx(s * (ww / 2 + 1.0), .12, 0, 1.1, .3, hh + .5, DR)
    y = d / 2
    window(-4.4, y, z0 + 5.0, 0, 1); window(4.4, y, z0 + 5.0, 0, 1)
    window(-w / 2, 0, z0 + 5.0, -1, 0); window(w / 2, 0, z0 + 5.0, 1, 0)
    B.box((0, y + .12, z0 + 3.5), (4.0, .4, 7.0), TR); B.box((0, y + .3, z0 + 3.3), (3.1, .4, 6.4), DR); [B.box((u * .72, y + .52, z0 + q), (1.05, .1, e), W2D) for u in (-1, 1) for q, e in ((1.35, 1.9),)]; B.box((2.75, y + .35, z0 + 5.6), (.5, .5, .95), IR); B.box((2.75, y + .42, z0 + 5.5), (.34, .5, .6), M("porch", "#ffdf9a", .4, 3.0 if NIGHT else 0))
    B.box((0, y + .52, z0 + 5.0), (1.5, .2, 1.7), GL); B.sphere((1.1, y + .65, z0 + 3.0), .24, M("brass", "#e6b43c", .3))
    B.box((0, y + 1.1, z0 + .2), (4.8, 2.2, .5), ST)
    for i in range(8):                                             # striped awning over the door
        B.box((-2.1 + i * .6, y + 1.0, z0 + 7.5), (.6, 2.0, .3), TR if i % 2 else DR)
    B.cone((0, y + .05, zt + 2.2), 0, 0, .01, TR)
    vs, fs = B.parts.setdefault(TR, ([], [])); vs2, fs2 = B.parts.setdefault(GL, ([], []))
    for rr, yy, (a, b) in ((1.45, y + .12, (vs, fs)), (1.1, y + .2, (vs2, fs2))):          # round attic window
        o = len(a); a += [(rr * math.cos(q * math.pi / 10), yy, zt + 2.5 + rr * math.sin(q * math.pi / 10)) for q in range(20)]; b.append(tuple(o + q for q in reversed(range(20))))
    B.box((-w / 2 - 1.0, 4.5, 1.3), (1.4, .5, .5), M("iron", "#3a3d45", .4))               # the hook the rope hangs on
    for ob in B.build():
        ob.parent = g; _wobble(ob, key, z0, h, d, hw, zt)
    if NIGHT:                                                     # the windows really light the street in front and beside the house
        for px, py, pz, e in ((-4.4, d / 2 + 3.2, 5.6, 1.0), (4.4, d / 2 + 3.2, 5.6, 1.0), (-w / 2 - 3.2, 0, 5.6, .8), (w / 2 + 3.2, 0, 5.6, .8)):
            L = S.point((px, py, pz), "#ffb55e", 480.0 * e * GLOW, 1.2); L.parent = g; L.data.use_shadow = False
    if sign:
        q = z0 + 8.75; SG = (0, 0, 0); s = Batch("wk_sg"); s.box((0, y + .35, q), (8.6, .4, 1.9), WD2)
        for ob in s.build():
            ob.parent = g; ob.location = SG                       # the sign stays a flat board
        p = _pic(k, sign, [(4.1, y + .57, q - .75), (-4.1, y + .57, q - .75), (-4.1, y + .57, q + .75), (4.1, y + .57, q + .75)], .25); p.parent = g; p.location = SG


def house_pink(k): _house(k, "pink", "#dba3b4", "#7c4352", "#6b2f42", tip=True, sign="wk_grandma")
def house_blue(k): _house(k, "blue", "#8fb4cf", "#45586f", "#b06a35")
def house_yellow(k): _house(k, "yellow", "#e6cb7d", "#96503a", "#3c6489", sign="wk_milo")
def house_green(k): _house(k, "green", "#a5bf96", "#5c5068", "#9c423a")


def _rope(k, L):
    m = _mat("wk_rope", "#d9b077", .95); dk = _mat("wk_rope2", "#b98d52", .95)
    pts = [(-L * t, 0, 1.35 + 1.65 * t - .55 * math.sin(math.pi * t) * (1 - .4 * t)) for t in (0, .25, .5, .75, .94)]
    tube(k, pts, .17, m)
    for i in range(int(L * 1.6)):                                  # twist marks
        t = (i + .5) / (L * 1.6) * .94; k.box((.1, .37, .37), (-L * t, 0, 1.35 + 1.65 * t - .55 * math.sin(math.pi * t) * (1 - .4 * t)), "#b98d52", rot=(0, 25, 0), bevel=.03)
    c = [(-L + s * .72, t * 1.2, 2.95) for s, t in ((1, 0), (1, .82), (0, 1), (-1, .82), (-1, 0), (-1, -.82), (0, -1), (1, -.82), (1, 0))]
    tube(k, c, .2, m)
    k.sphere(.34, (-L + .85, 0, 2.95), "#b98d52", rough=.9)


def rope(k): _rope(k, 9.0)
def rope_long(k): _rope(k, 15.0)


def _bulb(k, on):
    k.cyl(1.7, .7, (0, 0, .35), "#4a4e58", sides=28, rough=.4); k.cyl(1.0, 1.7, (0, 0, 1.5), "#c9ccd4", r2=.85, sides=28, rough=.3)
    for i in range(4):
        k.cyl(1.05, .16, (0, 0, .95 + i * .36), "#8b909c", sides=28, rough=.3)
    if on:
        m = S.emit_mat("wk_bulbglow", "#ffe27a", 2.6)
    else:
        m = _mat("wk_bulboff", "#6d7480", .12, coat=.6)
    B = Batch("wk_bulb"); B.sphere((0, 0, 5.1), 2.6, m, seg=28, rings=16); B.cone((0, 0, 2.2), .85, 1.7, 1.2, m, sides=28)
    for ob in B.build(shadows=not on):
        ob.parent = k.root
        for p in ob.data.polygons:
            p.use_smooth = True
    if on:
        L = S.point((0, 0, 10.4), "#ffd98a", 1500.0 if NIGHT else 300.0, 2.0); L.parent = k.root; L.data.use_shadow = False
        if NIGHT:                                                 # its light runs down both sides of the wall
            for sx in (-1, 1):
                for dy in (-7, 7):
                    L = S.point((sx * 9.5, dy, -1.5), "#ffc061", 3000.0 * GLOW, 2.5); L.parent = k.root; L.data.use_shadow = False


def bulb_on(k): _bulb(k, True)
def bulb_off(k): _bulb(k, False)


def bulb_hand(k):
    k.cyl(.36, .7, (0, 0, .35), "#c9ccd4", sides=20, rough=.3)
    for i in range(3):
        k.cyl(.4, .07, (0, 0, .2 + i * .18), "#8b909c", sides=20)
    k.sphere(.8, (0, 0, 1.4), "#fff0a8", rough=.15, emit=.8)


def console(k):
    """the treadmill's front end: two leaning posts, a bar to hold, a panel with SLOW / FAST / FASTER; front +y"""
    D, D2, SV = "#2c2f3a", "#3d4150", "#c5cad6"
    for s in (-1, 1):
        k.box((4.0, 5.0, 40), (s * 25.5, 0, 19.0), D, bevel=.8, rough=.35); k.box((1.0, 5.3, 34), (s * 25.5, 0, 18), "#8f5bd8", bevel=.3, rough=.3)
        k.box((7.0, 11.0, 4.0), (s * 25.5, 1.0, 1.0), D2, bevel=.8, rough=.4)
        k.cyl(1.2, 13, (s * 17.0, 7.0, 34.5), "#1d1f27", rot=(90, 0, 0), sides=24, rough=.8)
        k.cyl(1.0, 9.5, (s * 21.0, 1.6, 34.5), SV, rot=(0, 90, 0), sides=24, rough=.25)
    k.box((55, 3.6, 4.0), (0, 0, 33.4), D, bevel=.8, rough=.35)
    k.box((31, 4.6, 32), (0, 0, 49), D, bevel=1.6, rough=.35); k.box((28.6, .5, 29.6), (0, 2.3, 49), D2, bevel=.2, rough=.5)
    for i, (t, c) in enumerate((("wk_slow", "#35b14c"), ("wk_fast", "#ff9f1a"), ("wk_faster", "#e6302e"))):
        z = 57.6 - i * 8.6
        k.box((26.4, 1.0, 7.9), (0, 2.6, z), "#15161c", bevel=.7, rough=.5)
        k.box((25.0, 2.0, 6.7), (0, 3.2, z), c, bevel=.9, rough=.3)
        _pic(k, t, [(11.4, 4.23, z - 2.75), (-11.4, 4.23, z - 2.75), (-11.4, 4.23, z + 2.75), (11.4, 4.23, z + 2.75)], .5)


def press(k):
    """the FASTER button lit up and pushed in (laid over the console's own; same origin)"""
    z = 57.6 - 2 * 8.6; k.box((25.3, 1.7, 7.0), (0, 3.4, z), "#ff5a4a", bevel=.9, rough=.3, emit=1.0)
    _pic(k, "wk_faster_on", [(11.4, 4.3, z - 2.75), (-11.4, 4.3, z - 2.75), (-11.4, 4.3, z + 2.75), (11.4, 4.3, z + 2.75)], 1.2)


def book(k):
    """the giant's open book, 16 wide, 12 tall: covers toward +y, pages toward the reader (-y)"""
    for s in (-1, 1):
        g = bpy.data.objects.new("wk_bk", None); S._link(g); g.parent = k.root; g.rotation_euler[2] = math.radians(-s * 20)
        for size, loc, c in (((8.2, .5, 12.0), (s * 4.1, 0, 6.0), "#b51f2a"), ((7.6, 1.1, 11.2), (s * 3.9, -.75, 6.0), "#f6ecd4")):
            k.box(size, loc, c, bevel=.12, rough=.6).parent = g
        a, b = (s * 4.1 + 3.7, s * 4.1 - 3.7)
        _pic(k, "wk_cover" if s > 0 else "wk_cover", [(a, .27, .5), (b, .27, .5), (b, .27, 11.5), (a, .27, 11.5)], .1).parent = g
        _pic(k, "wk_page", [(b, -1.32, .7), (a, -1.32, .7), (a, -1.32, 11.3), (b, -1.32, 11.3)], .1).parent = g
    k.cyl(.55, 12.1, (0, .1, 6.0), "#8f1620", sides=20, rough=.6)


def book_shut(k):
    k.box((8.2, 2.6, 11.4), (0, 0, 6.0), "#f6ecd4", bevel=.15, rough=.8)
    for s in (-1, 1):
        k.box((8.7, .45, 12.0), (0, s * 1.45, 6.0), "#b51f2a", bevel=.12, rough=.6)
    k.box((.5, 3.3, 12.0), (4.3, 0, 6.0), "#8f1620", bevel=.15, rough=.6)
    _pic(k, "wk_cover", [(3.9, 1.7, .5), (-3.9, 1.7, .5), (-3.9, 1.7, 11.5), (3.9, 1.7, 11.5)], .1)


def dust(k):
    m = _mat("wk_dustm", "#e9dcc6", 1.0); r = random.Random(3); B = Batch("wk_du")
    for i in range(7):
        B.sphere((r.uniform(-1, 1), r.uniform(-.8, .8), .5 + r.uniform(0, 1.4)), r.uniform(.6, 1.0), m, seg=12, rings=8)
    for o in B.build(shadows=False):
        o.parent = k.root


def streaks(k):
    """white speed lines over a road that shoots backwards"""
    m = S.emit_mat("wk_streak", "#ffffff", 1.0, alpha=.75); r = random.Random(4); B = Batch("wk_st")
    for i in range(16):
        B.box((r.uniform(-16, 16), r.uniform(-9, 9), r.uniform(.3, 6)), (r.uniform(4, 9), .07, .09), m)
    for o in B.build(shadows=False):
        o.parent = k.root


def drawing(k):
    """a kid's crayon drawing held up, picture toward +y"""
    k.box((3.0, .06, 2.3), (0, 0, 1.15), "#fffdf5", bevel=0, rough=.95)
    _pic(k, "wk_drawing", [(1.45, .05, .05), (-1.45, .05, .05), (-1.45, .05, 2.25), (1.45, .05, 2.25)], .15)


def armchair(k):
    """a comfy armchair somebody left on the road, front +y"""
    R, L, W = "#e8483f", "#ff6f61", "#7a4a26"
    k.box((5.4, 4.4, 1.7), (0, 0, 1.45), R, bevel=.45, rough=.9)
    k.box((5.2, 1.4, 4.6), (0, -1.7, 3.9), R, bevel=.6, rough=.9)
    for s in (-1, 1):
        k.box((1.2, 4.4, 2.3), (s * 2.5, .1, 2.6), R, bevel=.5, rough=.9)
        k.box((.5, .5, .7), (s * 2.1, 1.7, .35), W, bevel=.1); k.box((.5, .5, .7), (s * 2.1, -1.7, .35), W, bevel=.1)
    k.box((3.7, 3.4, .9), (0, .4, 2.65), L, bevel=.35, rough=.9)
    k.box((2.2, .7, 1.9), (0, -.75, 3.9), "#ffd23f", rot=(-14, 0, 12), bevel=.3, rough=.9)
