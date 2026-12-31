"""walk_town (NEVER STOP WALKING, 2026-12-31): see walk_town.json. A town on a rolling road, on a cartoon cliff that
hangs out over the ocean. Everything on the belt itself is a prop, so houses can slide and tip."""
import importlib.util
import math
import os
import random

import bpy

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
    st = [(0.0, "#6d4a3a"), (.07, "#a4683f"), (.2, "#c98546"), (.215, "#a8663a"), (.33, "#cf8a4a"), (.45, "#e0a45e"), (.465, "#b87440"), (.6, "#d08c4c"), (.72, "#e6ae68"), (.735, "#b06c3a"), (.88, "#c98348"), (.93, "#7d4a2c"), (1.0, "#6a3d25")]
    while len(e) < len(st):
        e.new(.5)
    for q, (p, c) in zip(e, st):
        q.position = p; q.color = hexcol(c)
    nt.links.new(mr.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], b.inputs["Base Color"])
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = .5; n2.inputs["Detail"].default_value = 6; nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .55; bp.inputs["Distance"].default_value = .8; nt.links.new(n2.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    me = bpy.data.meshes.new("wk_cliff"); me.from_pydata(v, [], f); me.materials.append(m); me.update(); S._link(bpy.data.objects.new("wk_cliff", me))
    # the grass on top, with a fat lip that drips over the edge
    top = outline(68.5, 46.2, n=80); g = _noise_mat("wk_grass", "#56ab32", "#79c944", scale=90, rough=.95, bump=.9, detail=8); g2 = _noise_mat("wk_grass2", "#5fb636", "#7ed046", scale=60, rough=.9, bump=.4)
    n = len(top); vs = [(x, y, -1.0) for x, y in top]; fs = [tuple(reversed(range(n)))]
    me = bpy.data.meshes.new("wk_top"); me.from_pydata(vs, [], fs); me.materials.append(g); S._link(bpy.data.objects.new("wk_top", me))
    vs, fs = [], []
    for i, (x, y) in enumerate(top):
        q = 2.4 + 1.7 * abs(math.sin(i * 1.9)) + 1.6 * (random.Random(i).random() > .6)
        vs += [(x, y, -1.0), (x + (1.0 if x > 28 else 0), y * 1.022, -2.0), (x + (.6 if x > 28 else 0), y * 1.012, -1.6 - q)]
    for i in range(n - 1):
        for k in (0, 1):
            fs.append((3 * i + k, 3 * i + k + 1, 3 * i + k + 4, 3 * i + k + 3))
    me = bpy.data.meshes.new("wk_lip"); me.from_pydata(vs, [], fs); me.materials.append(g2)
    ob = S._link(bpy.data.objects.new("wk_lip", me)); md = ob.modifiers.new("t", "SOLIDIFY"); md.thickness = .5


def ocean(rng, night, dusk):
    deep, mid, near = ("#0d2a5c", "#174a86", "#2f7fb0") if night else (("#3b3f8f", "#8a4f9a", "#e58a8a") if dusk else ("#0f6fc4", "#17a3dc", "#4fe0dc"))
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
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.voronoi_dimensions = "4D"; vo.inputs["Scale"].default_value = .055      # cartoon foam net
    d = vo.inputs["W"].driver_add("default_value").driver; d.type = "SCRIPTED"; d.expression = "frame*0.012"
    mx = nt.nodes.new("ShaderNodeVectorMath"); mx.operation = "ADD"; nt.links.new(tc.outputs["Object"], mx.inputs[0]); sc = nt.nodes.new("ShaderNodeVectorMath"); sc.operation = "SCALE"; sc.inputs["Scale"].default_value = 14.0
    nt.links.new(nz.outputs["Color"], sc.inputs[0]); nt.links.new(sc.outputs[0], mx.inputs[1]); nt.links.new(mx.outputs[0], vo.inputs["Vector"])
    line = ma("LESS_THAN", vo.outputs["Distance"], ma("MULTIPLY", ma("SUBTRACT", 1.0, ma("MINIMUM", ma("DIVIDE", wob, 210.0), 1.0)), .085))
    ring = ma("LESS_THAN", ma("ABSOLUTE", ma("SUBTRACT", wob, 9.0)), 5.0)
    foam = ma("MINIMUM", ma("ADD", ma("MULTIPLY", line, .34 if night or dusk else .5), ma("MULTIPLY", ring, .95)), 1.0)
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; nt.links.new(foam, mix.inputs[0]); nt.links.new(rp.outputs[0], mix.inputs[6]); mix.inputs[7].default_value = hexcol("#9fb9e0" if night else "#ffffff")
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    b2 = nt.nodes.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = .35; b2.inputs["Distance"].default_value = 3.0; nt.links.new(nz.outputs["Fac"], b2.inputs["Height"]); nt.links.new(b2.outputs[0], b.inputs["Normal"])
    plane("wk_sea", -2600, -2600, 2600, 2600, SEA, m)
    # rocks standing in the foam, two little islands, two sail boats
    B = Batch("wk_far"); R1, R2 = mat("wk_r1", "#a9693f", .95), mat("wk_r2", "#c98748", .95); gr = mat("wk_ig", "#5fb636", .9); wh, rd = mat("wk_sail", "#fffaf0", .8), mat("wk_sail2", "#ef4b3d", .7)
    for x, y, s in ((46, 30, 6), (55, 18, 4), (60, -14, 5.5), (40, 52, 4.5), (6, 58, 5), (-40, 56, 6), (76, 4, 3.5), (30, -58, 6), (70, -40, 4)):
        B.sphere((x, y, SEA), s * 1.15, R1, seg=9, rings=6, scale=(1, .9, 1.25), jitter=rng); B.sphere((x + s, y + s * .5, SEA), s * .75, R2, seg=8, rings=5, scale=(1.1, 1, .9), jitter=rng)
    for x, y, s in ((330, -420, 1.0), (-120, -620, 1.5), (620, -160, 1.3), (520, 330, 1.2), (-160, 640, 1.4)):
        B.cone((x, y, SEA - 4), 62 * s, 48 * s, 14 * s, R2, sides=14); B.sphere((x, y, SEA + 9 * s), 47 * s, gr, seg=16, rings=8, scale=(1, 1, .42))
        for i in range(7):
            a = i * 2.4; q = 20 * s * math.sqrt(i / 3)
            B.cone((x + q * math.cos(a), y + q * math.sin(a), SEA + 20 * s), 7 * s, 0, 26 * s, gr, sides=8)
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


def wall(rng, night):
    """the giant wall: huge grey blocks, a ladder, moss, a cap to stand on"""
    B = Batch("wk_wall"); G = [mat("wk_w%d" % i, c, .92) for i, c in enumerate(("#a7a6ab", "#b4b2b5", "#9b9ba3"))]; J = mat("wk_wj", "#6f7079", .95); moss = mat("wk_moss", "#5fa03c", .95)
    B.box((-79, 0, 29), (5.0, 56, 54), J)
    H = 7.6
    for j in range(7):
        n = 6; w = 58.0 / n; off = w / 2 if j % 2 else 0
        for i in range(-1, n + 1):
            y0 = max(-29, -29 + i * w + off); y1 = min(29, -29 + (i + 1) * w + off)
            if y1 - y0 < 1:
                continue
            m = G[rng.randrange(3)]; e = rng.uniform(0, .35)
            for s in (-1, 1):
                B.box((-79 + s * (2.6 + e / 2), (y0 + y1) / 2, 2.0 + (j + .5) * H), (.9 + e, y1 - y0 - .45, H - .45), m)
    for s in (-1, 1):
        for j in range(7):
            B.box((-79, s * 28.4, 2.0 + (j + .5) * H), (5.2, 1.6, H - .45), G[j % 3])
        B.box((-79, s * 30.5, 27), (9, 5, 56), G[2]); B.box((-79, s * 30.5, 56.5), (10.4, 6.4, 3), G[1])                # end towers beside the road
    B.box((-79, 0, 55.6), (8.6, 58, 1.2), G[1]); B.box((-79, 0, 54.7), (7.4, 57, .8), J)
    B.box((-79, 0, .95), (6.6, 44, .5), mat("wk_rub", "#22242b", .9))
    for y, z, a, h in ((-24, 50, 5, 5), (-12, 53, 7, 3), (23, 52, 6, 4), (-20, 6, 6, 4), (20, 8, 4, 5), (-6, 30, 4, 3)):
        for k in range(4):
            B.box((-75.75, y + (k - 1.5) * a / 4, z - (k % 2) * h * .3), (.25, a / 4 + .1, h * (.6 + .15 * (k % 3))), moss)
    L = Batch("wk_ladder"); w1, w2 = mat("wk_l1", "#c48a4a", .8), mat("wk_l2", "#a87038", .8)
    for s in (-1, 1):
        L.box((-74.6, 11 + s * 1.7, 28.6), (.55, .55, 57.2), w1)
    for i in range(27):
        L.box((-74.6, 11, 1.6 + i * 2.05), (.4, 3.4, .4), w2)
    B.build(); L.build()


def build(rng, lk):
    nm = str(lk.get("name", "")); night = bool(lk.get("night")); dusk = "dusk" in nm
    lit = night or dusk; creatures_wk.NIGHT = lit
    belt(); cliff(rng); ocean(rng, night, dusk); clouds(night, dusk); wall(rng, night)
    K = {}
    leaf = [_noise_mat("wk_leaf%d" % i, a, b, scale=200, rough=.85, bump=.5) for i, (a, b) in enumerate((("#3f9a2e", "#62c044"), ("#55ad35", "#86d356"), ("#2f8436", "#4fae48")))]
    K = dict(bark=mat("wk_bark", "#7a5236", .95), leaf0=leaf[0], leaf1=leaf[1], leaf2=leaf[2], fl_w=mat("wk_flw", "#ffffff"), fl_p=mat("wk_flp", "#ff6fa5"), fl_y=mat("wk_fly", "#ffd23e"),
             iron=mat("wk_iron", "#2b2f3a", .4), lamp_on=emit_mat("wk_lampon", "#ffd98a", 7.0), lamp_off=mat("wk_lampoff", "#f6eeda", .3), fence=mat("wk_fence", "#fffaf0", .7), deck=mat("wk_deck", "#a06c3e", .8))
    B = {k: Batch("wk_" + k) for k in ("bark", "leaf", "flower", "iron", "lamp", "fence", "deck", "rail")}
    # the frame of the treadmill: to the town it is just a kerb
    r1, r2, sv = mat("wk_rail", "#3a3e4b", .5), mat("wk_rail2", "#565c6d", .45), mat("wk_silver", "#cfd4de", .3)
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
        Q.tree(B, K, rng, x, y, s)
    for x in (-52, -34, -18, 0, 14, 30, 45):
        Q.bush(B, K, rng, x, -31 - (x % 3), 1.1)
    for x0, x1 in ((-70, -47), (-40, -14), (-5, 18), (26, 48)):
        Q.picket_fence(B, K, x0, x1, -42.5)
    for x in (-33, 13):                                              # benches
        B["deck"].box((x, -28.6, .8), (5, 1.4, .3), K["deck"]); B["deck"].box((x, -29.4, 1.8), (5, .25, 1.4), K["deck"])
        for s in (-1, 1):
            B["iron"].box((x + s * 2, -28.8, 0), (.3, 1.2, 1.7), K["iron"])
    for i in range(26):                                              # flowers in the near strip, low so they never block a shot
        x = -70 + i * 5.2; B["leaf"].sphere((x, 33 + 5 * math.sin(i * 2.1), -.9), .9, leaf[i % 3], seg=8, rings=5, scale=(1, 1, .6)); B["flower"].box((x + .2, 33.3 + 5 * math.sin(i * 2.1), -.2), (.55, .55, .5), K[("fl_w", "fl_p", "fl_y")[i % 3]])
    # keep-walking road sign beside the kerb
    # land behind the wall: hills and pines, so the giant's side is a place too
    H = Batch("wk_hills"); hill = _noise_mat("wk_hill", "#58a83c", "#79c650", scale=8, rough=.95)
    for x, y, r, h in ((-260, -34, 40, .5), (-290, 20, 46, .6), (-215, -40, 22, .5), (-330, -30, 60, .8), (-235, 36, 20, .5)):
        H.sphere((x, y, -4), r, hill, seg=20, rings=10, scale=(1, 1, h))
    for i in range(16):
        a = rng.uniform(-215, -300); y = rng.choice((-1, 1)) * rng.uniform(18, 42); s = rng.uniform(.9, 1.6)
        for t in range(3):
            H.cone((a, y, 2 + t * 5 * s), (6 - 1.5 * t) * s, 0, 9 * s, leaf[2], sides=9)
    H.build()
    for x, y, s in ((-100, -36, 1.2), (-128, -38, 1.0), (-160, -36, 1.2), (-190, -34, 1.0)):
        Q.tree(B, K, rng, x, y, s)
    for k, b in B.items():
        b.build()
    for L in lights:
        L.data.use_shadow = False
        if dusk:
            L.data.energy *= .4
