"""walk_town (NEVER STOP WALKING, 2026-12-31): see walk_town.json. A town on a rolling road, on a cartoon cliff that
hangs out over the ocean. Everything on the belt itself is a prop, so houses can slide and tip."""
import importlib.util
import math
import os
import random

import bpy
import numpy as np

import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane, hexcol, point
import creatures_wk

_s = importlib.util.spec_from_file_location("qs_parts", os.path.join(os.path.dirname(__file__), "quiet_street.py"))
Q = importlib.util.module_from_spec(_s)
_s.loader.exec_module(Q)

SEA = -75.0
X0, X1 = -168.0, 68.0                 # belt between its two rollers
HB = 22.0                             # half the belt's width


def belt():
    m = bpy.data.materials.new("wk_belt"); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .8
    uv = nt.nodes.new("ShaderNodeUVMap"); mp = nt.nodes.new("ShaderNodeMapping"); mp.label = "BELT"; mp["tile"] = 48.0
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(os.path.join(S.TEX, "wk_belt.png"), check_existing=True)
    nt.links.new(uv.outputs[0], mp.inputs[0]); nt.links.new(mp.outputs[0], tx.inputs[0]); nt.links.new(tx.outputs[0], b.inputs["Base Color"])
    s4 = nt.nodes.new("ShaderNodeVectorMath"); s4.operation = "MULTIPLY"; s4.inputs[1].default_value = (4, 4, 1); nt.links.new(mp.outputs[0], s4.inputs[0]); an = nt.nodes.new("ShaderNodeTexImage"); an.image = bpy.data.images.load(os.path.join(S.TEX, "asphalt_nrm.jpg"), check_existing=True); an.image.colorspace_settings.name = "Non-Color"
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = .8; nt.links.new(s4.outputs[0], an.inputs[0]); nt.links.new(an.outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
    R = 3.2; pts = [(X0, 0.0, X0)]                                      # (x, z, arc length)
    n = 40
    for i in range(1, n + 1):
        x = X0 + (X1 - X0) * i / n; pts.append((x, 0.0, x))
    for i in range(1, 13):
        a = math.pi * i / 12; pts.append((X1 + R * math.sin(a), -R + R * math.cos(a), X1 + R * a))
    pts.append((X0, -2 * R, X1 + R * math.pi + X1 - X0))
    for i in range(1, 13):
        a = math.pi * i / 12; pts.append((X0 - R * math.sin(a), -R - R * math.cos(a), pts[52 + 1][2] + R * a))
    v = []; f = []
    for x, z, s in pts:
        v += [(x, HB, z), (x, -HB, z)]
    for i in range(len(pts) - 1):
        f.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    me = bpy.data.meshes.new("wk_belt"); me.from_pydata(v, [], f); me.materials.append(m)
    ul = me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        for li in p.loop_indices:
            vi = me.loops[li].vertex_index; ul.data[li].uv = (pts[vi // 2][2] / 48.0, 1.0 if vi % 2 == 0 else 0.0)
    S._link(bpy.data.objects.new("wk_belt", me))


def outline(tip, hw, n=26, back=-330.0):
    """a tongue of land: straight sides, rounded nose at x = tip; list of (x, y) from the near side round to the far side"""
    out = []; R = 40.0
    for i in range(n + 1):
        out.append((back + (tip - R - back) * i / n, hw))
    for i in range(1, 22):
        a = math.pi / 2 - math.pi * i / 22
        out.append((tip - R + R * math.copysign(abs(math.cos(a)) ** .62, math.cos(a)), hw * math.copysign(abs(math.sin(a)) ** .62, math.sin(a))))
    for i in range(n + 1):
        out.append((tip - R + (back - tip + R) * i / n, -hw))
    return out


def cliff(rng):
    """layered cartoon rock: a fat nose of land, a deep bite under it, a foot standing in the sea"""
    lev = [(-2.4, 66, 44), (-7, 68, 45.5), (-12, 65.5, 45), (-17, 56, 42), (-23, 43, 38.5), (-30, 29, 35), (-38, 17, 32), (-47, 9, 30), (-56, 7, 30), (-64, 10, 32), (-71, 17, 36), (-78, 24, 40)]
    v, f = [], []; r = random.Random(12); n = None
    for j, (z, tip, hw) in enumerate(lev):
        o = outline(tip, hw); n = len(o)
        for i, (x, y) in enumerate(o):
            q = random.Random(i // 2 * 77 + (j // 2) * 13); amp = 0 if j == 0 else 2.1
            nx, ny = (0, 1 if y > 0 else -1) if i <= 26 or i >= n - 27 else ((x - tip + 40) / 40, y / hw)
            k = q.uniform(-1, 1) * amp + r.uniform(-.5, .5) * (j > 0)
            v.append((x + nx * k, y + ny * k, z + (r.uniform(-.8, .8) if 0 < j < len(lev) - 1 else 0)))
    for j in range(len(lev) - 1):
        for i in range(n - 1):
            a, b, c, d = j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i
            f += [(a, d, c), (a, c, b)]
    m = bpy.data.materials.new("wk_rock"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .95
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .06; nz.inputs["Detail"].default_value = 4; nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ma = nt.nodes.new("ShaderNodeMath"); ma.operation = "MULTIPLY_ADD"; nt.links.new(nz.outputs["Fac"], ma.inputs[0]); ma.inputs[1].default_value = 9.0; nt.links.new(sp.outputs["Z"], ma.inputs[2])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -74; mr.inputs["From Max"].default_value = 4; nt.links.new(ma.outputs[0], mr.inputs["Value"])
    rp = nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.interpolation = "LINEAR"; e = rp.color_ramp.elements
    st = [(0.0, "#3f3a35"), (.06, "#5c5247"), (.15, "#8b7a64"), (.19, "#6f6152"), (.30, "#94826a"), (.38, "#a8967b"), (.41, "#77685a"), (.55, "#9a876d"), (.66, "#b09d80"), (.69, "#7b6b59"), (.84, "#937f65"), (.93, "#6a5744"), (1.0, "#4e3e2e")]
    while len(e) < len(st):
        e.new(.5)
    for q, (p, c) in zip(e, st):
        q.position = p; q.color = hexcol(c)
    nt.links.new(mr.outputs[0], rp.inputs[0])
    ph = nt.nodes.new("ShaderNodeTexImage"); ph.projection = "BOX"; ph.projection_blend = .4; ph.image = bpy.data.images.load(os.path.join(S.TEX, "concrete_col.jpg"), check_existing=True); pm = nt.nodes.new("ShaderNodeMapping"); pm.inputs["Scale"].default_value = (.055, .055, .11); nt.links.new(tc.outputs["Object"], pm.inputs[0]); nt.links.new(pm.outputs[0], ph.inputs[0])
    n3 = nt.nodes.new("ShaderNodeTexNoise"); n3.inputs["Detail"].default_value = 9; n3.inputs["Roughness"].default_value = .68; n3.inputs["Scale"].default_value = .16; m3 = nt.nodes.new("ShaderNodeMapping"); m3.inputs["Scale"].default_value = (1, 1, 2.6); nt.links.new(tc.outputs["Object"], m3.inputs[0]); nt.links.new(m3.outputs[0], n3.inputs["Vector"])
    k3 = nt.nodes.new("ShaderNodeMapRange"); k3.inputs["From Min"].default_value = .32; k3.inputs["From Max"].default_value = .66; k3.inputs["To Min"].default_value = .42; k3.inputs["To Max"].default_value = 1.25; nt.links.new(n3.outputs["Fac"], k3.inputs["Value"])
    bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(ph.outputs[0], bw.inputs[0]); k4 = nt.nodes.new("ShaderNodeMath"); k4.operation = "MULTIPLY_ADD"; nt.links.new(bw.outputs[0], k4.inputs[0]); k4.inputs[1].default_value = 1.1; k4.inputs[2].default_value = .62; k5 = nt.nodes.new("ShaderNodeMath"); k5.operation = "MULTIPLY"; nt.links.new(k3.outputs[0], k5.inputs[0]); nt.links.new(k4.outputs[0], k5.inputs[1])
    vs3 = nt.nodes.new("ShaderNodeVectorMath"); vs3.operation = "SCALE"; nt.links.new(rp.outputs[0], vs3.inputs[0]); nt.links.new(k5.outputs[0], vs3.inputs["Scale"]); nt.links.new(vs3.outputs[0], b.inputs["Base Color"])
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = .38; n2.inputs["Detail"].default_value = 8; nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .9; bp.inputs["Distance"].default_value = 1.6; nt.links.new(n2.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    me = bpy.data.meshes.new("wk_cliff"); me.from_pydata(v, [], f); me.materials.append(m); me.update(); rk = S._link(bpy.data.objects.new("wk_cliff", me))
    rk.modifiers.new("w", "WELD"); sb = rk.modifiers.new("s", "SUBSURF"); sb.subdivision_type = "SIMPLE"; sb.levels = sb.render_levels = 3
    for nm_, ty, sz, st_ in (("a", "VORONOI", 9.0, 2.6), ("b", "CLOUDS", 3.2, 2.0)):                  # broken ledges, then lumps
        t = bpy.data.textures.new("wk_rk" + nm_, ty); t.noise_scale = sz; dm = rk.modifiers.new(nm_, "DISPLACE"); dm.texture = t; dm.texture_coords = "LOCAL"; dm.strength = st_; dm.mid_level = .6
    # the grass on top, with a fat lip that drips over the edge
    top = outline(68.5, 46.2, n=80); g = creatures_wk.texture(mat("wk_grass", "#6f9a42", .95), "photo:grass_col.jpg", 11.0, .6, .7); g2 = creatures_wk.texture(mat("wk_grass2", "#64883c", .95), "photo:grass_col.jpg", 13.0, .45, .5)
    n = len(top); vs = [(x, y, -1.0) for x, y in top]; fs = [tuple(reversed(range(n)))]
    me = bpy.data.meshes.new("wk_top"); me.from_pydata(vs, [], fs); me.materials.append(g); S._link(bpy.data.objects.new("wk_top", me))
    vs, fs = [], []
    for i, (x, y) in enumerate(top):
        q = -.3 + .9 * random.Random(i).random() + .5 * abs(math.sin(i * 1.3))
        vs += [(x, y, -1.0), (x + (1.0 if x > 28 else 0), y * 1.022, -2.0), (x + (.6 if x > 28 else 0), y * 1.012, -1.6 - q)]
    for i in range(n - 1):
        for k in (0, 1):
            fs.append((3 * i + k, 3 * i + k + 1, 3 * i + k + 4, 3 * i + k + 3))
    me = bpy.data.meshes.new("wk_lip"); me.from_pydata(vs, [], fs); me.materials.append(g2)
    ob = S._link(bpy.data.objects.new("wk_lip", me)); md = ob.modifiers.new("t", "SOLIDIFY"); md.thickness = .5


def ocean(rng, night, dusk):
    deep, mid, near = ("#0a1c3d", "#10305a", "#1c4a72") if night else (("#2b2f63", "#4b3d74", "#7d5a80") if dusk else ("#0b3f63", "#12607f", "#2f8c98"))
    m = bpy.data.materials.new("wk_sea"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .22
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])

    def ma(op, a, c=0.0):
        q = nt.nodes.new("ShaderNodeMath"); q.operation = op
        for i, x in enumerate((a, c)):
            if isinstance(x, (int, float)):
                q.inputs[i].default_value = x
            else:
                nt.links.new(x, q.inputs[i])
        return q.outputs[0]
    dy = ma("MAXIMUM", ma("SUBTRACT", ma("ABSOLUTE", sp.outputs["Y"]), 38.0), 0.0); dx = ma("MAXIMUM", ma("SUBTRACT", sp.outputs["X"], 0.0), 0.0)
    dist = ma("SQRT", ma("ADD", ma("MULTIPLY", dx, dx), ma("MULTIPLY", dy, dy)))
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.inputs["Scale"].default_value = .045; nz.inputs["Detail"].default_value = 3; nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    d = nz.inputs["W"].driver_add("default_value").driver; d.type = "SCRIPTED"; d.expression = "frame*0.012"
    wob = ma("ADD", dist, ma("MULTIPLY", ma("SUBTRACT", nz.outputs["Fac"], .5), 46.0))
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Max"].default_value = 330; nt.links.new(wob, mr.inputs["Value"])
    rp = nt.nodes.new("ShaderNodeValToRGB"); e = rp.color_ramp.elements
    st = [(0, near), (.16, near), (.4, mid), (1.0, deep)]
    while len(e) < len(st):
        e.new(.5)
    for q, (p, c) in zip(e, st):
        q.position = p; q.color = hexcol(c)
    nt.links.new(mr.outputs[0], rp.inputs[0])
    def wave(sc, det, sp_, stretch=(1, 1, 1)):
        mm = nt.nodes.new("ShaderNodeMapping"); mm.inputs["Scale"].default_value = stretch; mm.inputs["Rotation"].default_value = (0, 0, .5); nt.links.new(tc.outputs["Object"], mm.inputs[0])
        q = nt.nodes.new("ShaderNodeTexNoise"); q.noise_dimensions = "4D"; q.inputs["Scale"].default_value = sc; q.inputs["Detail"].default_value = det; q.inputs["Roughness"].default_value = .6; nt.links.new(mm.outputs[0], q.inputs["Vector"])
        d = q.inputs["W"].driver_add("default_value").driver; d.type = "SCRIPTED"; d.expression = "frame*%g" % sp_; return q.outputs["Fac"]
    w1, w2, w3 = wave(.035, 3, .012, (1, .45, 1)), wave(.16, 5, .03, (1, .5, 1)), wave(.11, 7, .02)
    far = ma("SUBTRACT", 1.0, ma("MINIMUM", ma("DIVIDE", dist, 900.0), .85))
    shore = ma("SUBTRACT", 1.0, ma("MINIMUM", ma("DIVIDE", wob, 42.0), 1.0))                           # broken surf round the rock, a few white caps further out
    surf = ma("MINIMUM", ma("MAXIMUM", ma("MULTIPLY", ma("SUBTRACT", ma("ADD", w3, ma("MULTIPLY", shore, .30)), .64), 9.0), 0.0), 1.0)
    caps = ma("MINIMUM", ma("MAXIMUM", ma("MULTIPLY", ma("SUBTRACT", w2, .665), 9.0), 0.0), .55)
    foam = ma("MINIMUM", ma("ADD", surf, ma("MULTIPLY", caps, far)), .92)
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .25
    sk = nt.nodes.new("ShaderNodeMix"); sk.data_type = "RGBA"; nt.links.new(ma("MULTIPLY", lw.outputs["Facing"], .55), sk.inputs[0]); nt.links.new(rp.outputs[0], sk.inputs[6]); sk.inputs[7].default_value = hexcol("#33488a" if night else ("#e08a78" if dusk else "#8fc3e4"))
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; nt.links.new(foam, mix.inputs[0]); nt.links.new(sk.outputs[2], mix.inputs[6]); mix.inputs[7].default_value = hexcol("#8ea4cc" if night else "#f4f8f8")
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    b2 = nt.nodes.new("ShaderNodeBump"); b2.inputs["Distance"].default_value = 7.0; nt.links.new(ma("MULTIPLY", far, .75), b2.inputs["Strength"]); nt.links.new(ma("ADD", ma("MULTIPLY", w1, 1.2), ma("MULTIPLY", w2, .55)), b2.inputs["Height"]); nt.links.new(b2.outputs[0], b.inputs["Normal"])
    plane("wk_sea", -2600, -2600, 2600, 2600, SEA, m)
    # rocks standing in the foam, two little islands, two sail boats
    B = Batch("wk_far"); X = creatures_wk.texture; R1, R2 = X(mat("wk_r1", "#6b5f52", .95), "photo:concrete_col.jpg", 14.0, .6, .9), X(mat("wk_r2", "#8a7a66", .95), "photo:concrete_col.jpg", 14.0, .6, .9); gr = X(mat("wk_ig", "#5c7f3c", .9), "photo:grass_col.jpg", 40.0, .6, .8); wh, rd = mat("wk_sail", "#fffaf0", .8), mat("wk_sail2", "#ef4b3d", .7)
    for x, y, s in ((46, 30, 6), (55, 18, 4), (60, -14, 5.5), (40, 52, 4.5), (6, 58, 5), (-40, 56, 6), (76, 4, 3.5), (30, -58, 6), (70, -40, 4)):
        B.sphere((x, y, SEA), s * 1.15, R1, seg=14, rings=9, scale=(1, .9, 1.25), jitter=rng); B.sphere((x + s, y + s * .5, SEA), s * .75, R1, seg=12, rings=8, scale=(1.1, 1, .9), jitter=rng)
    for x, y, s in ((330, -420, 1.0), (-120, -620, 1.5), (620, -160, 1.3), (520, 330, 1.2), (-160, 640, 1.4)):
        B.sphere((x, y, SEA - 4), 60 * s, R2, seg=30, rings=16, scale=(1, 1, .36), jitter=rng); B.sphere((x, y, SEA + 9 * s), 48 * s, gr, seg=24, rings=12, scale=(1, 1, .40), jitter=rng)
        for i in range(7):
            a = i * 2.4; q = 20 * s * math.sqrt(i / 3)
            put_tree(x + q * math.cos(a), y + q * math.sin(a), SEA + 22 * s, 1.5 * s, i)
    for x, y, s, c in ((190, -170, 1.0, rd), (240, 120, 1.0, wh), (60, 260, 1.1, rd), (120, -330, 1.3, wh)):
        B.box((x, y, SEA + 1.5 * s), (16 * s, 5 * s, 3.6 * s), mat("wk_hull", "#7a4a2b", .8)); B.box((x, y, SEA + 13 * s), (.6 * s, .6 * s, 22 * s), wh)
        vs, fs = B.parts.setdefault(c, ([], [])); o = len(vs); vs += [(x + .8 * s, y, SEA + 5 * s), (x + 10 * s, y, SEA + 5 * s), (x + .8 * s, y, SEA + 23 * s), (x - .8 * s, y, SEA + 5 * s), (x - 7 * s, y, SEA + 5 * s), (x - .8 * s, y, SEA + 19 * s)]; fs += [(o, o + 1, o + 2), (o + 3, o + 5, o + 4)]
    B.build(shadows=False)


def clouds(night, dusk):
    c = "#5b6ba8" if night else ("#ffb9a8" if dusk else "#ffffff"); m = emit_mat("wk_cloud", c, .55 if night else .92); r = random.Random(9); B = Batch("wk_clouds")
    for x, y, z, s in ((-60, -420, 60, 1.3), (150, -400, 120, 1.0), (330, -260, 70, 1.2), (420, 40, 110, 1.3), (300, 330, 80, 1.1), (60, 460, 130, 1.4), (-240, -380, 130, 1.2), (-240, 430, 90, 1.3), (230, -480, 20, 1.5), (520, -120, 20, 1.6)):
        for i in range(8):
            q = (i - 3.5) / 3.5; B.sphere((x + q * 52 * s * (abs(y) > 200) , y + q * 52 * s * (abs(y) <= 200) + r.uniform(-8, 8), z + r.uniform(-3, 9) * s), (24 - 13 * abs(q)) * s * r.uniform(.85, 1.1), m, seg=16, rings=10, scale=(1, 1, .72))
    for ob in B.build(shadows=False):
        for p in ob.data.polygons:
            p.use_smooth = True


def stone_mat(name="wk_stone", tint=1.0):
    """photo-like old stonework (clips/walking/make_wall.py): colour + bumps"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .93
    c = nt.nodes.new("ShaderNodeTexImage"); c.image = bpy.data.images.load(os.path.join(S.TEX, "wk_wall_col.jpg"), check_existing=True)
    n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(os.path.join(S.TEX, "wk_wall_nrm.png"), check_existing=True); n.image.colorspace_settings.name = "Non-Color"
    q = nt.nodes.new("ShaderNodeNormalMap"); q.inputs["Strength"].default_value = 1.0; nt.links.new(n.outputs[0], q.inputs["Color"]); nt.links.new(q.outputs[0], b.inputs["Normal"]); nt.links.new(c.outputs[0], b.inputs["Base Color"])
    return m


def uv_boxes(name, boxes, m, bevel=.22):
    """stone blocks with the stonework wrapped round them; boxes: (centre, size, (u0, v0) in studs)"""
    v, f, uv = [], [], []
    for (cx, cy, cz), (sx, sy, sz), (u0, v0) in boxes:
        hx, hy, hz = sx / 2, sy / 2, sz / 2
        for ax, sg in ((0, 1), (0, -1), (1, 1), (1, -1), (2, 1), (2, -1)):
            o = len(v); q = ((-1, -1), (1, -1), (1, 1), (-1, 1)); q = q if (sg > 0) != (ax == 1) else q[::-1]
            for a, c in q:
                p = {0: (sg * hx, a * hy, c * hz), 1: (a * hx, sg * hy, c * hz), 2: (a * hx, c * hy, sg * hz)}[ax]
                v.append((cx + p[0], cy + p[1], cz + p[2])); w = p[1] if ax == 0 else p[0]; t = p[2] if ax < 2 else p[1]
                uv.append(((u0 + w) / 58.0, (v0 + t) / 54.0))
            f.append((o, o + 1, o + 2, o + 3))
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(m); ul = me.uv_layers.new(name="UVMap")
    for li, l in enumerate(me.loops):
        ul.data[li].uv = uv[l.vertex_index]
    ob = S._link(bpy.data.objects.new(name, me))
    w = ob.modifiers.new("w", "WELD"); w.merge_threshold = .001; b = ob.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 2; b.limit_method = "ANGLE"
    return ob


def wall(rng, night):
    """the giant wall: real old stonework (every stone stands out), worn towers and cap stones, a ladder on iron brackets, ivy"""
    r = random.Random(21); sm = stone_mat(); im = bpy.data.images.load(os.path.join(S.TEX, "wk_wall_h.png"), check_existing=True)
    w, h = im.size; px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); hg = px.reshape(h, w, 4)[..., 0]                    # row 0 = the foot
    hgt = lambda y, z: hg[max(0, min(h - 1, int(z / 54 * (h - 1)))), max(0, min(w - 1, int((y + 29) / 58 * (w - 1))))] * 1.0
    B = Batch("wk_wall"); J = mat("wk_wj", "#6a645c", .95); B.box((-79, 0, 28.6), (4.6, 57, 53.0), J)
    for s in (-1, 1):
        yy, zz = np.meshgrid(np.linspace(-29, 29, w), np.linspace(1.4, 55.0, h)); xx = -79 + s * (2.3 + hg * 1.0)
        v = np.stack([xx, yy, zz], -1).reshape(-1, 3); a = np.arange(w * h).reshape(h, w); q = np.stack([a[:-1, :-1], a[:-1, 1:], a[1:, 1:], a[1:, :-1]], -1).reshape(-1, 4)
        q = q if s > 0 else q[:, ::-1]; me = bpy.data.meshes.new("wk_face"); me.from_pydata(v.tolist(), [], q.tolist()); me.materials.append(sm)
        u = np.stack(np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h)), -1).reshape(-1, 2); ul = me.uv_layers.new(name="UVMap"); ul.data.foreach_set("uv", u[q.reshape(-1)].astype(np.float32).ravel())
        me.polygons.foreach_set("use_smooth", np.ones(len(q), bool)); S._link(bpy.data.objects.new("wk_face", me))
    bx = []                                                                          # towers: courses of single stones; cap stones along the top
    for s in (-1, 1):
        z = -1.0
        while z < 55:
            c = min(56 - z, r.uniform(3.8, 6.2)); c = 56 - z if 56 - z - c < 2 else c; e = r.uniform(-.15, .25)
            if r.random() < .5:
                bx.append(((-79, s * 30.5, z + c / 2), (9 + e, 5.2 + e, c - .14), (r.uniform(8, 50), r.uniform(16, 44))))
            else:
                g = r.uniform(-1.4, 1.4)
                for x0, x1 in ((-4.5, g), (g, 4.5)):
                    bx.append(((-79 + (x0 + x1) / 2, s * 30.5, z + c / 2), (x1 - x0 - .12 + e / 2, 5.2 + r.uniform(-.1, .3), c - .14), (r.uniform(8, 50), r.uniform(16, 44))))
            z += c
        bx += [((-79, s * 30.5, 56.6), (10.6, 6.6, 1.5), (20, 30)), ((-79, s * 30.5, 57.9), (9.0, 5.2, 1.2), (30, 38))]
    y = -27.6
    while y < 27.5:
        b = min(27.6 - y, r.uniform(4.2, 7.0)); b = 27.6 - y if 27.6 - y - b < 2.5 else b
        bx.append(((-79 + r.uniform(-.12, .12), y + b / 2, 55.55), (8.7 + r.uniform(-.2, .3), b - .1, 1.3), (r.uniform(8, 50), r.uniform(22, 44)))); y += b
    uv_boxes("wk_blocks", bx, sm, .26)
    B.box((-79, 0, .95), (6.6, 44, .5), mat("wk_rub", "#22242b", .9))
    L = Batch("wk_ladder"); w1, w2 = mat("wk_l1", "#b98148", .8), mat("wk_l2", "#96632f", .8); fe = mat("wk_iron2", "#3b3a3d", .45)
    for s in (-1, 1):
        L.box((-74.6, 11 + s * 1.7, 28.6), (.55, .55, 57.2), w1)
    for i in range(27):
        L.box((-74.6, 11, 1.6 + i * 2.05), (.4, 3.4, .4), w2)
    for z in (5, 17, 29, 41, 52):                                                    # iron brackets bolted into the stone
        for s in (-1, 1):
            L.box((-75.6, 11 + s * 1.7, z), (2.3, .22, .4), fe); L.box((-74.6, 11 + s * 1.7, z), (.75, .75, .5), fe); L.box((-76.0, 11 + s * 2.1, z), (.3, 1.5, 1.0), fe)
    # ivy: stems that wander over the stones with leaves all along; the ladder and the lamp stay clear
    lf = [mat("wk_iv%d" % i, c, .7) for i, c in enumerate(("#3f7a2c", "#58993a", "#73b04a", "#2f6428"))]; stem = mat("wk_ivs", "#5a4630", .95); I = Batch("wk_ivy")
    def vine(y, z, dy, dz, n, side):
        for k in range(n):
            y2 = max(-28, min(28, y + dy + r.uniform(-.75, .75))); z2 = z + dz * r.uniform(.6, 1.2)
            if z2 < 1.6 or z2 > 54.8 or (side > 0 and 7.2 < y2 < 14.8):
                break
            x = -79 + side * (2.42 + hgt(y2, z2)); I.box((x, (y + y2) / 2, (z + z2) / 2), (.16, .2 + abs(y2 - y), .14 + abs(z2 - z) * .8), stem); y, z = y2, z2
            t = min(1, (n - k) / n * 1.5)
            for _ in range(int(3 + 5 * t)):
                q = r.uniform(.42, .85) * (.6 + .4 * t); cy, cz = y + r.gauss(0, .75 * t + .15), max(1.6, z + r.uniform(-.9, .7)); cx = -79 + side * (2.5 + hgt(cy, cz) + r.uniform(.05, .4)); a = r.uniform(-.6, .6)
                vs, fs = I.parts.setdefault(lf[r.randrange(4)], ([], [])); o = len(vs)
                for u, v in ((0, .75), (.5, .3), (.42, -.35), (0, -.95), (-.42, -.35), (-.5, .3)):          # a pointed leaf hanging down
                    vs.append((cx + side * (.22 if abs(u) < .1 else 0) * q, cy + q * (u * math.cos(a) - v * math.sin(a)), cz + q * (u * math.sin(a) + v * math.cos(a))))
                fs += [(o, o + 5, o + 4, o + 3), (o, o + 3, o + 2, o + 1)] if side < 0 else [(o, o + 3, o + 4, o + 5), (o, o + 1, o + 2, o + 3)]
    for side in (1, -1):
        for y, n in ((-27, 26), (-24.5, 17), (-21.5, 10), (-17, 6), (20, 8), (23.5, 17), (26.5, 27)):
            vine(y, 54.4, 0, -1.0, n, side)
        for y, n, dy in ((-27, 13, .15), (-22, 8, .3), (26, 11, -.2)):
            vine(y, 1.8, dy, 1.0, n, side)
    g = mat("wk_tuft", "#5f9c38", .9); g2 = mat("wk_tuft2", "#7cbc48", .9)
    for i in range(22):                                                              # grass at the foot of the towers
        s = r.choice((-1, 1)); y = s * r.uniform(27.6, 33.6); x = -79 + r.choice((-1, 1)) * r.uniform(4.7, 5.4)
        for k in range(4):
            I.cone((x + r.uniform(-.4, .4), y + r.uniform(-.4, .4), -1.1), .16, 0, r.uniform(1.0, 2.1), r.choice((g, g2)), sides=4)
    creatures_wk.texture(w1, "grain_z", 1.0, .32, .5); creatures_wk.texture(w2, "grain_x", 1.0, .32, .5)
    B.build(); L.build(); I.build()


_T = {}


def card_mat(name, img, tint=(1, 1, 1)):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.surface_render_method = "DITHERED"; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .9; b.inputs["Specular IOR Level"].default_value = .08; L = nt.links
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(S.TEX, img), check_existing=True); g = nt.nodes.new("ShaderNodeMath"); g.operation = "GREATER_THAN"; g.inputs[1].default_value = .3; L.new(t.outputs[1], g.inputs[0]); L.new(g.outputs[0], b.inputs["Alpha"])
    tc = nt.nodes.new("ShaderNodeTexCoord"); n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = .33; L.new(tc.outputs["Object"], n.inputs["Vector"]); r = nt.nodes.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value, r.inputs["From Max"].default_value, r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = .3, .7, .8, 1.75
    L.new(n.outputs["Fac"], r.inputs["Value"]); v = nt.nodes.new("ShaderNodeVectorMath"); v.operation = "SCALE"; L.new(t.outputs[0], v.inputs[0]); L.new(r.outputs[0], v.inputs["Scale"]); w = nt.nodes.new("ShaderNodeVectorMath"); w.operation = "MULTIPLY"; w.inputs[1].default_value = tint; L.new(v.outputs[0], w.inputs[0]); L.new(w.outputs[0], b.inputs["Base Color"])
    return m


def cards(name, items, m):
    """items: (centre, size, outward normal, spin, tip) -> one mesh of leafy pictures, shaded like a round crown"""
    from mathutils import Vector
    v, f, uv, nr = [], [], [], []
    for c, s, n, a, face in items:
        n = Vector(n).normalized(); face = Vector(face).normalized(); u = face.cross(Vector((.013, .02, 1))).normalized(); w = u.cross(face).normalized(); u2 = u * math.cos(a) + w * math.sin(a); w2 = w * math.cos(a) - u * math.sin(a); o = len(v); c = Vector(c)
        for p, q in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)):
            v.append(tuple(c + u2 * p * s + w2 * q * s)); uv.append((p + .5, q + .5)); nr.append(tuple(n))
        f.append((o, o + 1, o + 2, o + 3))
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(m); ul = me.uv_layers.new(name="UVMap")
    for i, l in enumerate(me.loops):
        ul.data[i].uv = uv[l.vertex_index]
    me.normals_split_custom_set_from_vertices(nr); return me


def tree_parts(k):
    """three real-looking broadleaf trees, made once and placed many times"""
    if k in _T:
        return _T[k]
    r = random.Random(40 + k); B = Batch("wk_trunk"); bark = _T.get("bark") or creatures_wk.texture(mat("wk_bark", "#6a5544", .95), "grain_z", 1.3, .5, 1.4); _T["bark"] = bark; lm = _T.get("leaf") or card_mat("wk_leafcard", "wk_leaves.png"); _T["leaf"] = lm
    vs, fs = B.parts.setdefault(bark, ([], [])); tips = []

    def limb(p, d, L, r0, dep):
        n = 5 if dep == 0 else 3; ring = None
        for i in range(n + 1):
            t = i / n; rr = r0 * (1 - .45 * t) * (1.35 if dep == 0 and i == 0 else 1); a = d.orthogonal().normalized(); b = d.cross(a).normalized(); o = len(vs); S_ = 10 if dep == 0 else 6
            vs.extend(tuple(p + (a * math.cos(q * 2 * math.pi / S_) + b * math.sin(q * 2 * math.pi / S_)) * rr * r.uniform(.92, 1.08)) for q in range(S_))
            if ring is not None:
                fs.extend((ring + q, ring + (q + 1) % S_, o + (q + 1) % S_, o + q) for q in range(S_))
            ring = o
            if i < n:
                p = p + d * (L / n); d = (d + Vector((r.uniform(-.12, .12), r.uniform(-.12, .12), .05))).normalized()
        if dep < 2:
            for q in range(5 if dep == 0 else 3):
                a = q * 2.4 + r.uniform(-.4, .4); e = Vector((math.cos(a), math.sin(a), r.uniform(.45, .95) if dep == 0 else r.uniform(.2, .8))); limb(p - d * L * (.22 * q / 3 if dep == 0 else 0), (e + d * .5).normalized(), L * r.uniform(.5, .66), r0 * .5, dep + 1)
        else:
            tips.append(p)
    from mathutils import Vector
    limb(Vector((0, 0, -.6)), Vector((r.uniform(-.06, .06), r.uniform(-.06, .06), 1)).normalized(), 8.2, .85, 0)
    c = sum(tips, Vector()) / len(tips); it = []
    for p in tips:
        for h_ in range(13):
            q = p + Vector((r.gauss(0, 1.3), r.gauss(0, 1.3), r.gauss(.3, .95))); n = (q - c) * Vector((1, 1, 1.25)) if 0 else Vector(((q - c).x, (q - c).y, (q - c).z * 1.2 + 1.2)); e = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .5)))
            it.append((q, r.uniform(2.5, 3.7), n, r.uniform(-1.2, 1.2), e))
    core = _T.get("core") or mat("wk_core", "#26381a", 1.0, 0.0, 0.0); _T["core"] = core; C = Batch("c")          # dark middle of the crown: no bright holes
    for p in tips:
        C.sphere(tuple(p + Vector((0, 0, .2))), 1.6, core, seg=8, rings=6, scale=(1, 1, .8), jitter=r)
    cv, cf = C.parts[core]
    far = cards("wk_far", [(q, z_ * 1.5, n, a, e) for q, z_, n, a, e in it[::4]], lm); me = cards("wk_crown", it, lm); tr = bpy.data.meshes.new("wk_trunk"); o = len(vs); nf = len(fs); tr.from_pydata(vs + cv, [], fs + [tuple(o + i for i in q) for q in cf]); tr.materials.append(bark); tr.materials.append(core); tr.polygons.foreach_set("material_index", [0] * nf + [1] * len(cf))
    for p in tr.polygons:
        p.use_smooth = True
    _T[k] = (tr, me, far); return _T[k]


def put_tree(x, y, z, s, k=0, yaw=0.0):
    if "tree" in OFF:
        return
    tr, near, far = tree_parts(k % 3); dist = z < -20 or x < -200                  # the trunk with its dark crown casts the shadow; the leaf cards do not
    for me in (tr, far if dist else near):
        ob = S._link(bpy.data.objects.new("wk_tree", me)); ob.visible_shadow = me is tr and not dist; ob.location = (x, y, z); ob.scale = (s, s, s); ob.rotation_euler[2] = yaw or k * 1.3


def ptree(B, K, rng, x, y, s=1.0):
    put_tree(x, y, -.6, s * 1.05, int(abs(x) + abs(y)), rng.uniform(0, 6.2))


def pbush(B, K, rng, x, y, s=1.0):
    from mathutils import Vector
    tree_parts(0)
    if "bush" not in _T:
        r = random.Random(8); it = []
        for i in range(75):
            a, e = r.uniform(0, 6.28), math.asin(r.uniform(-.05, 1)); n = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); q = Vector((n.x * 2.5, n.y * 1.7, n.z * 1.9 + .1)) * r.uniform(.55, 1)
            it.append((q, r.uniform(1.6, 2.3), n + Vector((0, 0, .5)), r.uniform(-.7, .7), n + Vector((r.gauss(0, .7), r.gauss(0, .7), r.gauss(0, .4)))))
        _T["bush"] = cards("wk_bush", it, _T["leaf"])
    ob = S._link(bpy.data.objects.new("wk_bush", _T["bush"])); ob.visible_shadow = False; ob.location = (x, y, -1.0); ob.scale = (s, s, s * rng.uniform(.85, 1.1)); ob.rotation_euler[2] = rng.choice((0, 3.14)) + rng.uniform(-.3, .3)


def lawn(rng):
    """tufts of real grass on the strips beside the road and hanging over the cliff edge, with a few wild flowers"""
    from mathutils import Vector
    r = random.Random(17); B = Batch("wk_wild"); pet = [mat("wk_pet%d" % i, c, .8) for i, c in enumerate(("#f4f1ea", "#d98aa8", "#e8c65a"))]; st = mat("wk_stalk", "#5d7f3a", .9)
    vs, fs, nr = [], [], []

    def tuft(x, y, z, h, lean=(0, 0), n=9, down=0.0):
        """a bunch of single bent blades"""
        for _ in range(n):
            a = r.uniform(0, 6.283); q = h * r.uniform(.55, 1.15); w = r.uniform(.035, .06); bx, by = math.cos(a) * q * r.uniform(.1, .5) + lean[0] * q, math.sin(a) * q * r.uniform(.1, .5) + lean[1] * q; px, py = x + r.gauss(0, .2), y + r.gauss(0, .2); ux, uy = -math.sin(a + .6) * w, math.cos(a + .6) * w; o = len(vs)
            vs.extend([(px - ux, py - uy, z), (px + ux, py + uy, z), (px + bx * .35 + ux * .8, py + by * .35 + uy * .8, z + q * .55), (px + bx * .35 - ux * .8, py + by * .35 - uy * .8, z + q * .55), (px + bx, py + by, z + q * (1 - down))]); fs.extend([(o, o + 1, o + 2, o + 3), (o + 3, o + 2, o + 4)]); nr.extend([(bx * .2, by * .2, 1)] * 5)
    for side in (1, -1):
        for i in range(3600 if side > 0 else 1500):
            tuft(r.uniform(-75, 50), side * (25.5 + 19.8 * r.random() ** (1.3 if side > 0 else 1)), -1.02, r.uniform(.3, .75))
    for i, (x, y) in enumerate(outline(68.5, 46.2, n=160)):
        if x > -80:
            for k in range(5):
                o = Vector((1 if x > 30 else 0, .9 if y > 0 else -.9, 0)).normalized(); tuft(x + r.uniform(-.9, .9) + o.x * .25, y + r.uniform(-.5, .5) + o.y * .25, -1.15, r.uniform(.6, 1.2), (o.x * .7, o.y * .7), 7, .75)
    gm = _noise_mat("wk_blade", "#4f7a2a", "#86a84a", scale=55, rough=.9, detail=3); me = bpy.data.meshes.new("wk_lawn"); me.from_pydata(vs, [], fs); me.materials.append(gm); me.normals_split_custom_set_from_vertices([tuple(Vector(q).normalized()) for q in nr]); S._link(bpy.data.objects.new("wk_lawn", me)).visible_shadow = False
    for i in range(70):
        x, y = r.uniform(-72, 48), 27.5 + 16 * r.random(); h = r.uniform(.5, .95); c = pet[r.randrange(3)]; B.box((x, y, -1 + h / 2), (.05, .05, h), st); B.sphere((x, y, -1 + h), .1, pet[2], seg=8, rings=5)
        for k in range(6):
            a = k * 1.047; B.sphere((x + .17 * math.cos(a), y + .17 * math.sin(a), -1 + h), .12, c, seg=7, rings=4, scale=(1, 1, .4))
    B.build(shadows=False)


OFF = os.environ.get("WKOFF", "").split(",")          # for speed tests


def build(rng, lk):
    nm = str(lk.get("name", "")); night = bool(lk.get("night")); dusk = "dusk" in nm
    lit = night or dusk; creatures_wk.NIGHT = lit; creatures_wk.GLOW = .55 if dusk else 1.0
    belt(); "cliff" in OFF or cliff(rng); "ocean" in OFF or ocean(rng, night, dusk); wall(rng, night)
    K = {}
    X = creatures_wk.texture; leaf = [X(mat("wk_leaf%d" % i, a, .8), "leaf", 2.6, .30, .55) for i, a in enumerate(("#4fbf34", "#86df48", "#2fa03c"))]
    K = dict(bark=X(mat("wk_bark", "#7a5236", .95), "grain_z", 1.3, .42, 1.0), leaf0=leaf[0], leaf1=leaf[1], leaf2=leaf[2], fl_w=mat("wk_flw", "#ffffff"), fl_p=mat("wk_flp", "#ff6fa5"), fl_y=mat("wk_fly", "#ffd23e"),
             iron=mat("wk_iron", "#2b2f3a", .4), lamp_on=emit_mat("wk_lampon", "#ffd98a", 7.0), lamp_off=mat("wk_lampoff", "#f6eeda", .3), fence=X(mat("wk_fence", "#fffaf0", .7), "grain_z", 1.0, .14, .3), deck=X(mat("wk_deck", "#a06c3e", .8), "grain_x", 1.0, .34, .5))
    B = {k: Batch("wk_" + k) for k in ("bark", "leaf", "flower", "puff", "iron", "lamp", "fence", "deck", "rail")}
    # the frame of the treadmill: to the town it is just a kerb
    r1, r2, sv = X(mat("wk_rail", "#3a3e4b", .5), "photo:concrete_col.jpg", 9.0, .25, .3), X(mat("wk_rail2", "#686e7e", .6), "photo:concrete_col.jpg", 7.0, .4, .5), mat("wk_silver", "#cfd4de", .3)
    for s in (-1, 1):
        B["rail"].box(((X0 + X1) / 2, s * 23.6, -2.6), (X1 - X0 + 2, 3.0, 6.4), r1); B["rail"].box(((X0 + X1) / 2, s * 23.6, .68), (X1 - X0 + 2, 3.2, .3), r2)
        for i in range(20):
            B["rail"].box((X0 + 6 + i * 12, s * 25.15, -1.4), (5.0, .16, .9), sv)
        for x in (X0, X1):
            q = bpy.data.meshes.new("cap"); n = 32                  # round end caps with a bolt
            for rr, yy, mm in ((4.3, 25.2, r1), (3.3, 25.35, sv), (1.2, 25.6, r2)):
                bpy.ops.mesh.primitive_cylinder_add(radius=rr, depth=3.0 if rr > 4 else .5, vertices=n, location=(x, s * (yy - (1.5 if rr > 4 else .2)), -3.2), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(mm)
    lights = []
    for i, x in enumerate((-60, -26, 6, 38)):                          # a calm green strip behind the road
        Q.streetlight(B, K, x, -27.4, 1, lit, lights)
    for x, y, s in ((-68, -37, 1.0), (-43, -39, 1.15), (-9, -38, 1.0), (22, -39, 1.2), (52, -35, .85)):
        ptree(B, K, rng, x, y, s)
    for x in (-52, -34, -18, 0, 14, 30, 45):
        pbush(B, K, rng, x, -31 - (x % 3), 1.1)
    for x0, x1 in ((-70, -47), (-40, -14), (-5, 18), (26, 48)):
        Q.picket_fence(B, K, x0, x1, -42.5)
    for x in (-33, 13):                                              # benches
        B["deck"].box((x, -28.6, .8), (5, 1.4, .3), K["deck"]); B["deck"].box((x, -29.4, 1.8), (5, .25, 1.4), K["deck"])
        for s in (-1, 1):
            B["iron"].box((x + s * 2, -28.8, 0), (.3, 1.2, 1.7), K["iron"])
    if "lawn" not in OFF:
        lawn(rng)
    # keep-walking road sign beside the kerb
    # land behind the wall: hills and pines, so the giant's side is a place too
    H = Batch("wk_hills"); hill = X(mat("wk_hill", "#5f8540", .95), "photo:grass_col.jpg", 22.0, .6, .8)
    for x, y, r, h in ((-260, -34, 40, .5), (-290, 20, 46, .6), (-215, -40, 22, .5), (-330, -30, 60, .8), (-235, 36, 20, .5)):
        H.sphere((x, y, -4), r, hill, seg=36, rings=18, scale=(1, 1, h), jitter=None)
    for i in range(16):
        a = rng.uniform(-215, -300); y = rng.choice((-1, 1)) * rng.uniform(18, 42); s = rng.uniform(.9, 1.6)
        put_tree(a, y, 0, s * 1.25, i)
    H.build()
    for x, y, s in ((-100, -36, 1.2), (-128, -38, 1.0), (-160, -36, 1.2), (-190, -34, 1.0)):
        ptree(B, K, rng, x, y, s)
    for k, b in B.items():
        for ob in b.build():
            if k in ("puff", "bark"):
                for p in ob.data.polygons:
                    p.use_smooth = True
    for L in lights:
        L.data.use_shadow = False
        if dusk:
            L.data.energy *= .4
