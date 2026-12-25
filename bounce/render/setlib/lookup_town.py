"""lookup_town: the town under the Cloud (LOOK UP, 2026-12-25; built from bedtime_town, metadata in lookup_town.json).
Bright sunny cartoon look, colours that pop.

Layout (camera from +y). The cobblestone town square around the origin (y -14..18). Around its back edge, fronts y -16:
  TOWN HALL x -82 | BIG BRIMS hat shop x -58 | BAKERY x -38 | CAFE x -18 | CLOCK TOWER x 0 (set back, y -40)
  BARBER x 18 (barber pole, the GIANT MIRROR in the window) | CHURCH x 40 | WEATHER 5 TV station x 64
Square: fountain, benches, the ground-level basketball court (hoops ON the ground, x 52 y 6), a NO KITES sign,
the weatherman's camera at the big puddle (19, 6), puddles that show the sky, a hat cart, pigeons, hopscotch.
Main Street in front (y 26.6..39.4) with cars and houses across (fronts y 56). Far behind: THE LAKE (centre
(0, -170)), a big glassy blue lake with a sandy shore, a dock, a rowboat, reeds and ducks; hills and pines beyond.
"""
import importlib.util
import math
import os

import bpy

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane, point, hexcol

_spec = importlib.util.spec_from_file_location("qs_mats_lu", os.path.join(os.path.dirname(__file__), "quiet_street.py"))
QS = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(QS)

HILL = (0.0, -330.0)
LAKE = (0.0, -170.0)
HILL_TOP = 34.0
ROW_Y = -16.0


# ------------------------------------------------------------------ textures

def plaster_mat(name, c1, c2, grime="#6a5a4a", scale=90.0):
    """Weathered painted plaster: blotchy two-tone paint, fine bumpy surface, darker grime creeping up from the
    ground (first ~2 studs) and soft streaks."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.9
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale / 100.0
    nz.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].position = 0.4
    rp.color_ramp.elements[0].color = hexcol(c1)
    rp.color_ramp.elements[1].position = 0.62
    rp.color_ramp.elements[1].color = hexcol(c2)
    nt.links.new(nz.outputs["Fac"], rp.inputs[0])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.0
    mr.inputs["From Max"].default_value = 2.2
    mr.inputs["To Min"].default_value = 0.55
    mr.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(mr.outputs["Result"], mix.inputs[0])
    nt.links.new(rp.outputs[0], mix.inputs[6])
    mix.inputs[7].default_value = hexcol(grime)
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    fine = nt.nodes.new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value = 9.0
    fine.inputs["Detail"].default_value = 10.0
    nt.links.new(tc.outputs["Object"], fine.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.35
    bp.inputs["Distance"].default_value = 0.02
    nt.links.new(fine.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def ashlar_mat(name, c1, c2, mortar, scale=0.75):
    """Big cut-stone blocks (brick pattern at stone size)."""
    return S._brick_mat(name, c1, c2, mortar, scale=scale)


def fabric_mat(name, c):
    rgb = hexcol(c)
    dk = "#%02x%02x%02x" % tuple(int(max(0, min(255, v * 255 * 0.86))) for v in rgb[:3])
    return _noise_mat(name, dk, c, scale=1600, rough=0.95, bump=0.25, detail=3)


# ------------------------------------------------------------------ geometry helpers

def prism(Bt, pts, a0, a1, m, axis="y"):
    """Extrude a polygon. axis y: pts are (x, z), extruded from y=a0 to y=a1. axis x: pts are (y, z), x from a0 to a1."""
    vs, fs = Bt.parts.setdefault(m, ([], []))
    o = len(vs)
    n = len(pts)
    for a in (a0, a1):
        for (u, z) in pts:
            vs.append((u, a, z) if axis == "y" else (a, u, z))
    fs.append(tuple(o + k for k in reversed(range(n))))
    fs.append(tuple(o + n + k for k in range(n)))
    for k in range(n):
        k2 = (k + 1) % n
        fs.append((o + k, o + k2, o + n + k2, o + n + k))


def arch_pts(cx, zb, w, h, n=10):
    r = w / 2
    zs = zb + max(0.01, h - r)
    pts = [(cx - r, zb), (cx + r, zb)]
    for k in range(n + 1):
        a = math.pi * k / n
        pts.append((cx + r * math.cos(a), zs + r * math.sin(a)))
    return pts


def circle_pts(cx, cz, r, n=20):
    return [(cx + r * math.cos(2 * math.pi * k / n), cz + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def arch_window(Bt, M, cx, y, zb, w, h, glass, face=1, axis="y", frame="trim", key=True):
    """Framed arched window on a wall whose outer face is at y (axis y) or x (axis x); face = outward sign."""
    prism(Bt, arch_pts(cx, zb - 0.25, w + 0.7, h + 0.55), y, y + face * 0.22, M[frame], axis)
    prism(Bt, arch_pts(cx, zb, w, h), y, y + face * 0.3, glass, axis)
    hs = h - w / 2
    if axis == "y":
        Bt.box((cx, y + face * 0.35, zb + hs * 0.5), (0.14, 0.12, hs), M[frame])
        Bt.box((cx, y + face * 0.35, zb + hs), (w, 0.12, 0.14), M[frame])
        Bt.box((cx, y + face * 0.4, zb - 0.35), (w + 1.1, 0.7, 0.3), M[frame])
        if key:
            Bt.box((cx, y + face * 0.3, zb + h + 0.2), (0.7, 0.4, 0.8), M[frame])
    else:
        Bt.box((y + face * 0.35, cx, zb + hs * 0.5), (0.12, 0.14, hs), M[frame])
        Bt.box((y + face * 0.35, cx, zb + hs), (0.12, w, 0.14), M[frame])
        Bt.box((y + face * 0.4, cx, zb - 0.35), (0.7, w + 1.1, 0.3), M[frame])
        if key:
            Bt.box((y + face * 0.3, cx, zb + h + 0.2), (0.4, 0.7, 0.8), M[frame])


def sq_window(Bt, M, cx, y, zc, w, h, glass, shutter=None, box_flowers=False, face=1, curtain=None):
    """Framed rectangular window (front toward +y*face): trim, glass, curtains, mullions, sill, shutters, flower box."""
    Bt.box((cx, y + face * 0.1, zc), (w + 0.6, 0.3, h + 0.6), M["trim"])
    Bt.box((cx, y + face * 0.2, zc), (w, 0.3, h), glass)
    if curtain:
        for sx in (-1, 1):
            Bt.box((cx + sx * (w / 2 - 0.45), y + face * 0.28, zc + 0.1), (0.8, 0.1, h - 0.3), curtain)
    Bt.box((cx, y + face * 0.38, zc), (0.14, 0.1, h), M["trim"])
    Bt.box((cx, y + face * 0.38, zc + h * 0.1), (w, 0.1, 0.14), M["trim"])
    Bt.box((cx, y + face * 0.45, zc - h / 2 - 0.25), (w + 1.0, 0.7, 0.28), M["trim"])
    if shutter is not None:
        for sx in (-1, 1):
            Bt.box((cx + sx * (w / 2 + 0.85), y + face * 0.12, zc), (1.1, 0.22, h + 0.4), shutter)
            for k in range(int(h / 0.6)):
                Bt.box((cx + sx * (w / 2 + 0.85), y + face * 0.26, zc - h / 2 + 0.4 + k * 0.6), (0.9, 0.08, 0.12),
                       M["shadow"])
    if box_flowers:
        Bt.box((cx, y + face * 0.75, zc - h / 2 - 0.75), (w + 0.6, 0.9, 0.7), M["planter"])
        for k in range(int(w / 0.5)):
            col = M[("fl_p", "fl_y", "fl_w", "fl_r")[(k + int(cx)) % 4]]
            Bt.sphere((cx - w / 2 + 0.25 + k * 0.5, y + face * 0.75, zc - h / 2 - 0.25), 0.3, M["leaf1"], seg=6, rings=4)
            Bt.box((cx - w / 2 + 0.25 + k * 0.5, y + face * 0.95, zc - h / 2 - 0.05), (0.25, 0.25, 0.25), col)


def cornice(Bt, M, x, y, z, w, face=1, m="trim"):
    Bt.box((x, y + face * 0.35, z + 0.45), (w + 1.2, 0.9, 0.5), M[m])
    Bt.box((x, y + face * 0.2, z), (w + 0.6, 0.5, 0.4), M[m])
    for k in range(int(w / 0.9)):
        Bt.box((x - w / 2 + 0.45 + k * 0.9, y + face * 0.35, z - 0.35), (0.45, 0.5, 0.35), M[m])


def wall_lamp(Bt, M, x, y, z, night, lights, face=1):
    Bt.box((x, y + face * 0.2, z), (0.3, 0.4, 0.3), M["iron"])
    Bt.box((x, y + face * 0.7, z + 0.1), (0.15, 0.9, 0.15), M["iron"])
    Bt.cone((x, y + face * 1.1, z - 0.9), 0.35, 0.45, 0.9, M["lamp_on"] if night else M["lamp_glass"], sides=6)
    Bt.cone((x, y + face * 1.1, z), 0.55, 0.1, 0.45, M["iron"], sides=6)
    if night:
        lights.append(point((x, y + face * 1.4, z - 0.6), "#ffc27a", 220.0, 0.3))


def pigeon(Bt, M, x, y, z, yaw=0.0):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    Bt.sphere((x, y, z + 0.32), 0.32, M["pigeon"], seg=7, rings=5, scale=(1.0, 0.7, 0.65))
    Bt.sphere((x + c * 0.3, y + s * 0.3, z + 0.55), 0.17, M["pigeon_dk"], seg=6, rings=4)
    Bt.box((x + c * 0.47, y + s * 0.47, z + 0.53), (0.12, 0.06, 0.05), M["beak"], yaw=yaw)
    Bt.box((x - c * 0.35, y - s * 0.35, z + 0.32), (0.35, 0.22, 0.06), M["pigeon_dk"], yaw=yaw)


def car(Bt, M, x, y, yaw, color):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def at(u, v):
        return x + u * c - v * s, y + u * s + v * c
    Bt.box((*at(0, 0), 1.6), (8.4, 3.8, 1.8), color, yaw=yaw)
    Bt.box((*at(-0.4, 0), 3.2), (4.6, 3.4, 1.6), color, yaw=yaw)
    Bt.box((*at(-0.4, 0), 3.2), (4.8, 3.5, 1.2), M["car_glass"], yaw=yaw)
    for (u, v) in ((2.8, 1.85), (2.8, -1.85), (-2.8, 1.85), (-2.8, -1.85)):
        px, py = at(u, v)
        Bt.box((px, py, 0.9), (1.8, 0.7, 1.8), M["tire"], yaw=yaw)
        Bt.box((px, py, 0.9), (0.9, 0.78, 0.9), M["hub"], yaw=yaw)
    for v in (1.2, -1.2):
        Bt.box((*at(4.22, v), 1.8), (0.1, 0.8, 0.45), M["headlight"], yaw=yaw)
        Bt.box((*at(-4.22, v), 1.8), (0.1, 0.8, 0.4), M["taillight"], yaw=yaw)
    Bt.box((*at(4.25, 0), 1.0), (0.2, 3.9, 0.5), M["chrome"], yaw=yaw)
    Bt.box((*at(-4.25, 0), 1.0), (0.2, 3.9, 0.5), M["chrome"], yaw=yaw)
    Bt.box((*at(-0.4, 0), 4.05), (4.0, 3.0, 0.12), M["chrome"], yaw=yaw)                                 # roof rails


def bike(Bt, M, x, y, yaw, color):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for u in (-1.1, 1.1):
        px, py = x + u * c, y + u * s
        for k in range(12):
            a = 2 * math.pi * k / 12
            Bt.box((px + math.cos(a) * 0.8 * c, py + math.cos(a) * 0.8 * s, 0.85 + math.sin(a) * 0.8), (0.45, 0.1, 0.12),
                   M["tire"], yaw=yaw)
    Bt.box((x, y, 1.6), (2.2, 0.12, 0.14), color, yaw=yaw)
    Bt.box((x + 0.9 * c, y + 0.9 * s, 1.9), (0.14, 0.12, 1.4), color, yaw=yaw)
    Bt.box((x - 0.5 * c, y - 0.5 * s, 1.6), (0.14, 0.12, 1.2), color, yaw=yaw)
    Bt.box((x - 0.5 * c, y - 0.5 * s, 2.25), (0.7, 0.35, 0.15), M["tire"], yaw=yaw)
    Bt.box((x + 1.0 * c, y + 1.0 * s, 2.6), (0.12, 1.2, 0.12), M["chrome"], yaw=yaw + 90)
    Bt.box((x + 1.5 * c, y + 1.5 * s, 2.2), (0.8, 0.9, 0.6), M["basket"], yaw=yaw)


# ------------------------------------------------------------------ motion helpers (looped)

def _cyclic(ob, path, keys):
    for f, v in keys:
        setattr(ob, path, v)
        ob.keyframe_insert(path, frame=f)
    ad = ob.animation_data
    if ad and ad.action:
        try:
            curves = ad.action.fcurves
        except AttributeError:
            curves = [c for l in ad.action.layers for s_ in l.strips for cb in s_.channelbags for c in cb.fcurves]
        for fc in curves:
            if fc.data_path == path:
                if not any(md.type == "CYCLES" for md in fc.modifiers):
                    fc.modifiers.new("CYCLES")
                for kp in fc.keyframe_points:
                    kp.interpolation = "SINE" if path == "rotation_euler" else "LINEAR"


def _pivot(name, loc, obs):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.location = loc
    bpy.context.view_layer.update()
    for ob in obs:
        ob.parent = e
        ob.matrix_parent_inverse = e.matrix_world.inverted()
    return e


def sway(name, Bt, pivot_loc, deg=4.0, period=72, axis=0, phase=0):
    obs = Bt.build(shadows=False)
    p = _pivot(name, pivot_loc, obs)
    r0, r1 = [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]
    r0[axis], r1[axis] = math.radians(-deg), math.radians(deg)
    _cyclic(p, "rotation_euler", [(phase, tuple(r0)), (phase + period // 2, tuple(r1)), (phase + period, tuple(r0))])
    return p


def smoke(x, y, z, rng, puff_m):
    for i in range(4):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.6, location=(x, y, z))
        ob = bpy.context.object
        bpy.ops.object.shade_smooth()
        ob.data.materials.append(puff_m)
        ob.visible_shadow = False
        per = 110
        ph = i * per // 4
        drift = rng.uniform(1.5, 3.0)
        keys = [(ph + int(j / 4 * per), (x + drift * j / 4, y + 0.3 * j / 4, z + 0.2 + 6.5 * j / 4)) for j in range(5)]
        _cyclic(ob, "location", keys + [(ph + per, keys[0][1])])
        _cyclic(ob, "scale", [(ph, (0.3,) * 3), (ph + per // 2, (1.4,) * 3), (ph + per - 2, (2.2,) * 3),
                              (ph + per, (0.3,) * 3)])
        ob["no_haze"] = True


def birds(cx, cy, cz, r, n, m, period=240, rng=None):
    """A few birds circling high over the square."""
    for i in range(n):
        Bt = Batch("bt_bird")
        Bt.box((0, 0, 0), (0.6, 0.3, 0.25), m)
        Bt.box((0, 0.8, 0.15), (0.45, 1.4, 0.06), m)
        Bt.box((0, -0.8, 0.15), (0.45, 1.4, 0.06), m)
        p = _pivot("bt_bird_p", (0, 0, 0), Bt.build(shadows=False))
        ph = int(i * period / n) + (rng.randrange(20) if rng else 0)
        rr = r * (0.8 + 0.1 * (i % 3))
        keys = [(ph + int(j / 12 * period), (cx + rr * math.cos(2 * math.pi * j / 12),
                                             cy + rr * math.sin(2 * math.pi * j / 12) * 0.6,
                                             cz + 2 * math.sin(4 * math.pi * j / 12 + i))) for j in range(13)]
        _cyclic(p, "location", keys)
        _cyclic(p, "rotation_euler", [(ph + int(j / 12 * period), (0.0, 0.0, 2 * math.pi * j / 12 + math.pi / 2))
                                      for j in range(13)])


def _txt(body, loc, size, color, emit=0.0, rot_z=180):
    return K.text(body, loc, size, color, rot=(math.radians(90), 0, math.radians(rot_z)), emit=emit)


# ------------------------------------------------------------------ the buildings

def shop(Bt, M, rng, x, w, name, wall, upper, aw, sign, night, lights, smoke_at, upper_n=2):
    """A two-storey shop facing +y with its front at ROW_Y: shopfront window, glass door with transom, striped fabric
    awning with a scalloped edge, a framed sign band, wall lamps; upstairs windows with shutters, curtains and flower
    boxes; cornice with dentils, parapet, chimney (smoke), roof vent, gutter and downspout."""
    y0, d, h1, h2 = ROW_Y, 14.0, 8.0, 7.0
    H = h1 + h2
    ww = w - 6.5
    wx = x - 1.6
    rd = 1.6                                                    # the shop window is a real recess, 1.6 deep
    Bt.box((x, y0 - rd - (d - rd) / 2, h1 / 2), (w, d - rd, h1), wall)
    xl, xr = wx - ww / 2, wx + ww / 2
    Bt.box(((x - w / 2 + xl) / 2, y0 - rd / 2, h1 / 2), (xl - (x - w / 2), rd, h1), wall)
    Bt.box(((xr + x + w / 2) / 2, y0 - rd / 2, h1 / 2), (x + w / 2 - xr, rd, h1), wall)
    Bt.box((wx, y0 - rd / 2, 0.7), (ww, rd, 1.4), wall)
    Bt.box((wx, y0 - rd / 2, 7.2), (ww, rd, 1.6), wall)
    Bt.box((wx, y0 - rd + 0.05, 3.9), (ww, 0.1, 5.0), M["interior"])                                    # lit back wall
    Bt.box((wx, y0 - rd / 2, 1.42), (ww, rd, 0.06), M["wood"])                                          # display floor
    Bt.box((wx, y0 - rd / 2, 6.36), (ww, rd, 0.06), M["interior"])
    if lights is not None and (night or M.get("_lit")):
        lights.append(point((wx, y0 - 0.5, 5.6), "#ffd29a", 120.0 if night else 60.0, 1.0))
    Bt.box((x, y0 - d / 2, h1 + h2 / 2), (w, d, h2), upper)
    Bt.box((x, y0 + 0.15, h1 - 0.1), (w + 0.2, 0.5, 0.35), M["trim"])
    for cx_ in (x - w / 2, x + w / 2):
        Bt.box((cx_, y0 + 0.2, h1 / 2), (0.9, 0.5, h1), M["trim"])
        Bt.box((cx_, y0 + 0.25, 0.4), (1.1, 0.6, 0.8), M["stone"])
    cornice(Bt, M, x, y0, H - 0.2, w)
    Bt.box((x, y0 - d / 2, H + 0.9), (w, d, 0.6), M["roof_flat"])
    Bt.box((x, y0 + 0.05, H + 1.2), (w + 0.4, 0.5, 1.6), upper)
    Bt.box((x, y0 + 0.1, H + 2.05), (w + 0.6, 0.7, 0.25), M["trim"])
    Bt.box((wx, y0 + 0.15, 0.7), (ww + 0.4, 0.4, 1.2), M["trim"])
    for k in range(int(ww / 1.4)):                                                                     # kick panels
        Bt.box((wx - ww / 2 + 0.7 + k * 1.4, y0 + 0.4, 0.7), (1.1, 0.08, 0.8), M["shadow"])
    for s2 in (-1, 1):                                                                                 # window frame
        Bt.box((wx + s2 * (ww / 2 + 0.12), y0 + 0.2, 3.9), (0.4, 0.4, 5.4), M["trim"])
        Bt.box((wx, y0 + 0.2, 3.9 + s2 * 2.6), (ww + 0.6, 0.4, 0.3), M["trim"])
    Bt.box((wx, y0 + 0.1, 3.9), (ww, 0.06, 5.0), M["shop_glass"])
    for k in (1, 2):
        Bt.box((wx - ww / 2 + k * ww / 3, y0 + 0.45, 3.9), (0.16, 0.1, 5.0), M["trim"])
    Bt.box((wx, y0 + 0.45, 5.3), (ww, 0.1, 0.14), M["trim"])
    dx = x + w / 2 - 2.6
    Bt.box((dx, y0 + 0.15, 3.4), (3.4, 0.4, 6.8), M["trim"])
    Bt.box((dx, y0 + 0.3, 3.1), (2.6, 0.3, 6.0), M["door_shop"])
    Bt.box((dx, y0 + 0.45, 3.9), (1.8, 0.1, 3.2), M["shop_glass"])
    Bt.box((dx, y0 + 0.45, 6.6), (2.6, 0.1, 0.6), M["shop_glass"])
    Bt.box((dx + 0.9, y0 + 0.55, 3.0), (0.15, 0.2, 0.6), M["brass"])
    Bt.box((dx, y0 + 0.55, 4.5), (1.1, 0.06, 0.5), M["sign_open"])
    Bt.box((dx, y0 + 0.5, 0.15), (3.0, 1.0, 0.3), M["stone"])
    Bt.box((dx, y0 + 1.2, 0.18), (2.4, 1.2, 0.04), M["mat"])                                           # doormat
    # awning: striped fabric slabs slanting out (prisms along x) and a scalloped valance
    n = max(4, int(ww / 1.6))
    for k in range(n):
        col = M[aw[0]] if k % 2 == 0 else M[aw[1]]
        u0 = wx - ww / 2 + k * ww / n
        prism(Bt, [(y0 + 0.3, 7.45), (y0 + 3.4, 5.95), (y0 + 3.4, 5.75), (y0 + 0.3, 7.25)], u0, u0 + ww / n, col, axis="x")
        Bt.cone((u0 + ww / n / 2, y0 + 3.4, 5.2), 0.0, ww / n * 0.5, 0.55, col, sides=10)
    for s2 in (-1, 1):
        Bt.box((wx + s2 * ww / 2, y0 + 1.8, 6.5), (0.1, 3.2, 0.1), M["iron"])
    sign_w = min(w - 2.5, max(7.0, 1.1 * len(name) + 2.0))
    Bt.box((x, y0 + 0.35, 7.95), (sign_w + 0.4, 0.3, 1.6), M["trim"])
    Bt.box((x, y0 + 0.45, 7.95), (sign_w, 0.4, 1.3), M[sign])
    _txt(name, (x, y0 + 0.7, 7.95), min(1.0, (sign_w - 1.0) / max(1, len(name)) * 1.6), "#fff6dc",
         emit=0.8 if night else 0.0)
    for sx in (-1, 1):
        wall_lamp(Bt, M, x + sx * (sign_w / 2 + 0.9), y0, 7.7, night, lights)
    for k in range(upper_n):
        cx_ = x - w / 2 + w * (k + 0.5) / upper_n
        lit = night or rng.random() < 0.5
        sq_window(Bt, M, cx_, y0, h1 + 3.6, 2.8, 3.4, M["glass_on"] if lit else M["glass_off"], shutter=M["shutter"],
                  box_flowers=True, curtain=M[rng.choice(("cur_a", "cur_b", "cur_c"))])
    chx = x + w * 0.3
    Bt.box((chx, y0 - d * 0.6, H + 3.0), (2.0, 2.0, 5.0), M["brick"])
    Bt.box((chx, y0 - d * 0.6, H + 5.6), (2.4, 2.4, 0.4), M["stone"])
    for s2 in (-0.4, 0.4):
        Bt.cone((chx + s2, y0 - d * 0.6, H + 5.8), 0.3, 0.3, 0.8, M["clay"], sides=8)                     # pots
    smoke_at.append((chx, y0 - d * 0.6, H + 6.6))
    Bt.box((x - w * 0.25, y0 - d * 0.5, H + 1.6), (1.2, 1.2, 1.0), M["iron"])
    Bt.box((x + w / 2 - 0.3, y0 + 0.4, H / 2), (0.35, 0.35, H), M["gutter"])
    Bt.box((x + w / 2 - 0.3, y0 + 0.8, 0.3), (0.35, 0.9, 0.3), M["gutter"])
    Bt.box((x - w / 2 + 1.5, y0 + 0.2, 3.0), (0.6, 0.15, 0.8), M["brass"])                              # house number


def clock_tower(Bt, M, x, y, night, lights, rng):
    w, h = 12.0, 44.0
    Bt.box((x, y, 0.5), (w + 3.0, w + 3.0, 1.0), M["stone"])
    for k in range(3):
        Bt.box((x, y + w / 2 + 1.5 + k * 0.9, 0.75 - k * 0.25), (6.0, 0.9, 1.5 - k * 0.5), M["stone"])
    Bt.box((x, y, h / 2 + 0.5), (w, w, h), M["brick"])
    for cx in (-1, 1):                                                                                 # corner quoins
        for cy in (-1, 1):
            for k in range(int(h / 1.6)):
                big = k % 2 == 0
                Bt.box((x + cx * (w / 2 - (0.6 if big else 0.45)), y + cy * (w / 2 - (0.45 if big else 0.6)),
                        1.3 + k * 1.6), (1.4 if big else 1.0, 1.0 if big else 1.4, 1.45), M["ashlar"])
    for z in (12.0, 26.0, h - 1.0):
        Bt.box((x, y, z), (w + 0.8, w + 0.8, 0.9), M["stone"])
        for k in range(int(w / 0.9)):
            u = -w / 2 + 0.45 + k * 0.9
            for (nx, ny) in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                Bt.box((x + (u if ny else nx * (w / 2 + 0.3)), y + (ny * (w / 2 + 0.3) if ny else u), z - 0.6),
                       (0.4, 0.4, 0.3), M["stone"])
    prism(Bt, arch_pts(x, 1.0, 4.8, 8.4), y + w / 2, y + w / 2 + 0.3, M["ashlar"])
    prism(Bt, arch_pts(x, 1.0, 3.8, 7.6), y + w / 2, y + w / 2 + 0.4, M["door"])
    Bt.box((x, y + w / 2 + 0.5, 4.0), (0.1, 0.1, 6.0), M["door_dk"])
    for k in range(3):
        for dxx in (-1.0, 1.0):
            Bt.box((x + dxx, y + w / 2 + 0.5, 2.4 + k * 2.0), (1.2, 0.08, 0.12), M["iron"])
    for sx in (-1, 1):
        Bt.box((x + sx * 0.5, y + w / 2 + 0.55, 4.2), (0.25, 0.15, 0.25), M["brass"])
        wall_lamp(Bt, M, x + sx * 3.6, y + w / 2, 6.5, night, lights)
    Bt.box((x, y + w / 2 + 0.25, 10.2), (3.4, 0.2, 1.2), M["brass"])
    for z in (15.0, 20.0):
        for (ax, ay, face, axis) in ((x, y + w / 2, 1, "y"), (x, y - w / 2, -1, "y"), (y, x + w / 2, 1, "x"),
                                     (y, x - w / 2, -1, "x")):
            arch_window(Bt, M, ax, ay, z, 2.0, 3.6, M["glass_on"] if night else M["glass_off"], face=face, axis=axis,
                        frame="stone")
    Bt.box((x, y + w / 2 + 0.9, 27.0), (w - 2.0, 1.8, 0.4), M["stone"])                                 # balcony
    for k in range(13):
        Bt.box((x - w / 2 + 1.2 + k * 0.8, y + w / 2 + 1.6, 27.7), (0.15, 0.15, 1.2), M["iron"])
    Bt.box((x, y + w / 2 + 1.6, 28.3), (w - 2.0, 0.15, 0.15), M["iron"])
    bz = h + 0.5                                                                                       # belfry
    for (ay, face) in ((y + w / 2, 1), (y - w / 2, -1)):
        for sx in (-1, 1):
            Bt.box((x + sx * (w / 2 - 1.2), ay - face * 1.2, bz + 4.5), (2.4, 2.4, 9.0), M["brick"])
        prism(Bt, [(x - w / 2 + 2.4, bz + 6.5), (x + w / 2 - 2.4, bz + 6.5), (x + w / 2 - 2.4, bz + 9.0),
                   (x - w / 2 + 2.4, bz + 9.0)], ay - face * 0.6, ay, M["brick"])
        prism(Bt, arch_pts(x, bz + 5.0, w - 4.8, 2.4, 8), ay - face * 0.61, ay - face * 0.59, M["stone"])
        Bt.box((x, ay + face * 0.1, bz + 0.6), (w - 4.6, 0.5, 1.2), M["stone"])
        for k in range(6):
            Bt.box((x - 2.8 + k * 1.12, ay, bz + 1.8), (0.3, 0.3, 1.6), M["stone"])                      # balusters
        Bt.box((x, ay, bz + 2.7), (w - 4.6, 0.5, 0.3), M["stone"])
    for (ax, face) in ((x + w / 2, 1), (x - w / 2, -1)):
        for sy in (-1, 1):
            Bt.box((ax - face * 1.2, y + sy * (w / 2 - 1.2), bz + 4.5), (2.4, 2.4, 9.0), M["brick"])
        prism(Bt, [(y - w / 2 + 2.4, bz + 6.5), (y + w / 2 - 2.4, bz + 6.5), (y + w / 2 - 2.4, bz + 9.0),
                   (y - w / 2 + 2.4, bz + 9.0)], ax - face * 0.6, ax, M["brick"], axis="x")
        Bt.box((ax + face * 0.1, y, bz + 0.6), (0.5, w - 4.6, 1.2), M["stone"])
        for k in range(6):
            Bt.box((ax, y - 2.8 + k * 1.12, bz + 1.8), (0.3, 0.3, 1.6), M["stone"])
        Bt.box((ax, y, bz + 2.7), (0.5, w - 4.6, 0.3), M["stone"])
    Bt.box((x, y, bz + 8.0), (w - 1.0, 0.6, 0.6), M["wood_dk"])                                       # the beam
    Bt.box((x, y, bz + 7.4), (2.4, 0.9, 0.6), M["wood_dk"])                                            # yoke
    Bt.cone((x, y, bz + 3.6), 2.6, 1.1, 3.8, M["bell"], sides=18)
    Bt.sphere((x, y, bz + 7.0), 1.15, M["bell"], scale=(1, 1, 0.6))
    Bt.cone((x, y, bz + 3.3), 2.75, 2.75, 0.35, M["bell"], sides=18)
    Bt.sphere((x, y, bz + 3.4), 0.45, M["iron"])
    Bt.box((x, y, bz + 9.3), (w + 1.2, w + 1.2, 0.8), M["stone"])
    Bt.cone((x, y, bz + 9.7), w * 0.8, 0.0, 15.0, M["roof_tower"], sides=4, rot=math.pi / 4)
    for (nx, ny) in ((0, 1), (0, -1), (1, 0), (-1, 0)):                                               # dormers
        Bt.box((x + nx * 3.2, y + ny * 3.2, bz + 13.0), (1.8, 1.8, 2.2), M["trim"])
        Bt.box((x + nx * 3.3, y + ny * 3.3, bz + 13.0), (1.2 if ny else 1.7, 1.7 if ny else 1.2, 1.4),
               M["glass_on"] if night else M["glass_off"])
    tz = bz + 24.7
    Bt.sphere((x, y, tz), 0.5, M["brass"])
    Bt.box((x, y, tz + 1.5), (0.2, 0.2, 3.0), M["iron"])
    Bt.box((x, y, tz + 1.2), (2.4, 0.12, 0.12), M["iron"])
    Bt.box((x, y, tz + 1.2), (0.12, 2.4, 0.12), M["iron"])
    Bt.sphere((x + 0.1, y, tz + 3.4), 0.55, M["iron"], scale=(1.4, 0.4, 1.0))                         # rooster
    Bt.box((x + 0.7, y, tz + 3.9), (0.5, 0.2, 0.6), M["iron"])
    Bt.box((x - 0.8, y, tz + 3.8), (0.7, 0.15, 1.0), M["iron"])
    zc = 33.5                                                                                          # clocks, 7:59
    for (nx, ny) in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        cx, cy = x + nx * (w / 2 + 0.2), y + ny * (w / 2 + 0.2)
        if ny:
            prism(Bt, circle_pts(cx, zc, 4.6, 28), cy, cy + ny * 0.3, M["stone"])
            prism(Bt, circle_pts(cx, zc, 4.2, 28), cy, cy + ny * 0.42, M["iron"])
            prism(Bt, circle_pts(cx, zc, 3.95, 28), cy, cy + ny * 0.5, M["clock"])
        else:
            prism(Bt, circle_pts(cy, zc, 4.6, 28), cx, cx + nx * 0.3, M["stone"], axis="x")
            prism(Bt, circle_pts(cy, zc, 4.2, 28), cx, cx + nx * 0.42, M["iron"], axis="x")
            prism(Bt, circle_pts(cy, zc, 3.95, 28), cx, cx + nx * 0.5, M["clock"], axis="x")
        for t in range(60):
            a = math.radians(t * 6)
            big = t % 5 == 0
            r = 3.45 if big else 3.6
            dx, dz = math.sin(a) * r, math.cos(a) * r
            sz = (0.3, 0.12, 0.8) if big else (0.08, 0.1, 0.25)
            if ny:
                Bt.box((cx - dx * ny, cy + ny * 0.56, zc + dz), sz, M["iron"])
            else:
                Bt.box((cx + nx * 0.56, cy + dx * nx, zc + dz), (sz[1], sz[0], sz[2]), M["iron"])
        for (ang, ln, wd) in ((239.5, 2.3, 0.4), (354.0, 3.3, 0.24)):
            a = math.radians(ang)
            dx, dz = math.sin(a) * ln / 2, math.cos(a) * ln / 2
            hand = S.box("clock_hand", (0, 0, 0), (wd, 0.15, ln), M["iron"], bevel=0.0)
            if ny:
                hand.location = (cx - dx * ny, cy + ny * 0.62, zc + dz)
                hand.rotation_euler = (0, -a * ny, 0)
            else:
                hand.location = (cx + nx * 0.62, cy + dx * nx, zc + dz)
                hand.rotation_euler = (0, a * nx, math.radians(90))
        Bt.sphere((cx + nx * 0.65, cy + ny * 0.65, zc), 0.3, M["brass"])
        if night:
            lights.append(point((cx + nx * 5, cy + ny * 5, zc), "#fff1c4", 900.0, 3.0))
    for k in range(46):                                                                                # ivy
        zz = rng.uniform(0.5, 22.0)
        spread = 2.6 * (1 - zz / 26)
        Bt.sphere((x - w / 2 - 0.2 + rng.uniform(0, 0.4), y + w / 2 - rng.uniform(0, spread) - 0.3, zz),
                  rng.uniform(0.5, 0.9), M["ivy"], seg=6, rings=4, jitter=rng)
        Bt.sphere((x - w / 2 + rng.uniform(0, spread) + 0.3, y + w / 2 + 0.2, zz), rng.uniform(0.5, 0.9), M["ivy"],
                  seg=6, rings=4, jitter=rng)
    for (px, pz, yw) in ((-3.0, 12.5, 80), (2.0, 12.5, 100), (4.0, 26.5, 95), (-4.5, 43.5, 70)):
        pigeon(Bt, M, x + px, y + w / 2 + 0.5, pz, yw)


def church(Bt, M, x, y0, night, lights, rng, BH):
    w, d, h = 22.0, 32.0, 15.0
    yc = y0 - d / 2
    Bt.box((x, yc, h / 2), (w, d, h), M["white"])
    Bt.box((x, yc, 0.6), (w + 1.0, d + 1.0, 1.2), M["ashlar"])
    pitch = math.radians(42)
    rise = w / 2 * math.tan(pitch)
    slab = w / 2 / math.cos(pitch) + 1.0
    for side in (-1, 1):
        r = S.box("church_roof", (x + side * (w / 4 + 0.3), yc, h + rise / 2 + 0.3), (slab, d + 1.5, 0.6), M["roof_ch"],
                  bevel=0)
        r.rotation_euler[1] = side * pitch
    Bt.box((x, yc, h + rise + 0.4), (0.8, d + 1.5, 0.8), M["roof_ridge"])
    prism(Bt, [(x - w / 2, h), (x + w / 2, h), (x, h + rise)], y0 - d, y0, M["white"])
    prism(Bt, [(x - w / 2 - 0.6, h - 0.2), (x + w / 2 + 0.6, h - 0.2), (x, h + rise + 0.5)], y0 - 0.01, y0 + 0.4,
          M["trim"])
    prism(Bt, [(x - w / 2 + 0.4, h + 0.2), (x + w / 2 - 0.4, h + 0.2), (x, h + rise - 0.2)], y0 + 0.4, y0 + 0.45,
          M["white"])
    for side in (-1, 1):
        Bt.box((x + side * (w / 2 + 0.4), yc, h + 0.1), (0.5, d + 1.0, 0.4), M["gutter"])
        Bt.box((x + side * (w / 2 + 0.4), y0 - 0.6, h / 2), (0.35, 0.35, h), M["gutter"])
    cols = ("glass_r", "glass_b", "glass_y", "glass_g")
    for k in range(5):
        for side in (-1, 1):
            wy = y0 - 4.0 - k * 6.2
            arch_window(Bt, M, wy, x + side * w / 2, 3.5, 2.6, 8.0, M[cols[(k + (side > 0)) % 4]], face=side, axis="x",
                        frame="stone")
            by = wy - 3.1
            Bt.box((x + side * (w / 2 + 0.7), by, 5.5), (1.4, 1.2, 11.0), M["ashlar"])
            Bt.box((x + side * (w / 2 + 0.5), by, 11.5), (1.0, 1.0, 2.0), M["stone"])
    sx, sy = x, y0 + 3.0                                                                               # the steeple
    tw = 9.0
    Bt.box((sx, sy, 14.0), (tw, tw, 28.0), M["white"])
    for cx in (-1, 1):
        for k in range(16):
            Bt.box((sx + cx * (tw / 2 - 0.4), sy + tw / 2 - 0.3, 0.9 + k * 1.7), (0.9 if k % 2 else 1.3, 0.8, 1.6),
                   M["ashlar"])
    for k in range(3):
        Bt.box((sx, sy + tw / 2 + 0.6 + k * 0.9, 0.75 - k * 0.25), (7.0, 0.9, 1.5 - k * 0.5), M["stone"])
    prism(Bt, arch_pts(sx, 1.4, 5.4, 9.2), sy + tw / 2, sy + tw / 2 + 0.3, M["ashlar"])
    prism(Bt, arch_pts(sx, 1.4, 4.4, 8.4), sy + tw / 2, sy + tw / 2 + 0.4, M["door"])
    Bt.box((sx, sy + tw / 2 + 0.5, 4.8), (0.12, 0.1, 6.8), M["door_dk"])
    for k in range(3):
        for dxx in (-1.2, 1.2):
            Bt.box((sx + dxx, sy + tw / 2 + 0.5, 2.6 + k * 2.2), (1.3, 0.08, 0.12), M["iron"])
    for side in (-1, 1):
        Bt.box((sx + side * 0.4, sy + tw / 2 + 0.6, 5.0), (0.2, 0.2, 0.5), M["brass"])
        wall_lamp(Bt, M, sx + side * 3.4, sy + tw / 2, 8.0, night, lights)
    rz = 17.5                                                                                           # rose window
    prism(Bt, circle_pts(sx, rz, 2.6, 24), sy + tw / 2, sy + tw / 2 + 0.3, M["stone"])
    prism(Bt, circle_pts(sx, rz, 2.2, 24), sy + tw / 2, sy + tw / 2 + 0.4, M["glass_b"])
    for k in range(8):
        a = math.pi * k / 8
        Bt.box((sx + math.cos(a) * 1.1, sy + tw / 2 + 0.5, rz + math.sin(a) * 1.1), (0.12, 0.1, 0.12), M["stone"])
        Bt.box((sx, sy + tw / 2 + 0.5, rz), (4.4 * abs(math.cos(a)) + 0.12, 0.1, 4.4 * abs(math.sin(a)) + 0.12),
               M["stone"])
    prism(Bt, circle_pts(sx, rz, 0.7, 12), sy + tw / 2, sy + tw / 2 + 0.55, M["glass_r"])
    Bt.box((sx, sy, 28.3), (tw + 0.8, tw + 0.8, 0.6), M["trim"])
    bz = 28.6
    for (ay, face) in ((sy + tw / 2, 1), (sy - tw / 2, -1)):
        for s2 in (-1, 1):
            Bt.box((sx + s2 * (tw / 2 - 0.9), ay - face * 0.9, bz + 3.6), (1.8, 1.8, 7.2), M["white"])
        prism(Bt, [(sx - tw / 2 + 1.8, bz + 5.4), (sx + tw / 2 - 1.8, bz + 5.4), (sx + tw / 2 - 1.8, bz + 7.2),
                   (sx - tw / 2 + 1.8, bz + 7.2)], ay - face * 0.4, ay, M["white"])
        for k in range(6):
            Bt.box((sx, ay - face * 0.1, bz + 0.6 + k * 0.75), (tw - 3.8, 0.25, 0.18), M["louvre"])
    for (ax, face) in ((sx + tw / 2, 1), (sx - tw / 2, -1)):
        for s2 in (-1, 1):
            Bt.box((ax - face * 0.9, sy + s2 * (tw / 2 - 0.9), bz + 3.6), (1.8, 1.8, 7.2), M["white"])
        prism(Bt, [(sy - tw / 2 + 1.8, bz + 5.4), (sy + tw / 2 - 1.8, bz + 5.4), (sy + tw / 2 - 1.8, bz + 7.2),
                   (sy - tw / 2 + 1.8, bz + 7.2)], ax - face * 0.4, ax, M["white"], axis="x")
        for k in range(6):
            Bt.box((ax - face * 0.1, sy, bz + 0.6 + k * 0.75), (0.25, tw - 3.8, 0.18), M["louvre"])
    Bt.box((sx, sy, bz + 6.6), (tw - 1.0, 0.5, 0.5), M["wood_dk"])                                    # beam + bell
    Bt.box((sx, sy, bz + 6.1), (1.8, 0.7, 0.5), M["wood_dk"])
    Bt.cone((sx, sy, bz + 3.0), 1.9, 0.8, 2.9, M["bell"], sides=16)
    Bt.sphere((sx, sy, bz + 5.8), 0.85, M["bell"], scale=(1, 1, 0.6))
    Bt.box((sx, sy, bz + 7.5), (tw + 1.0, tw + 1.0, 0.6), M["trim"])
    Bt.cone((sx, sy, bz + 7.8), tw * 0.62, 0.0, 17.0, M["roof_ch"], sides=8, rot=math.pi / 8)
    Bt.sphere((sx, sy, bz + 24.9), 0.45, M["brass"])
    Bt.box((sx, sy, bz + 26.0), (0.18, 0.18, 2.4), M["iron"])
    Bt.box((sx + 0.6, sy, bz + 26.6), (1.8, 0.1, 0.7), M["iron"])
    for side in (-1, 1):                                                                                # front garden
        gx = x + side * 8.0
        for k in range(9):
            Bt.box((gx - 3.6 + k * 0.9, y0 + 7.0, 0.8), (0.18, 0.18, 1.6), M["fence"])
            Bt.cone((gx - 3.6 + k * 0.9, y0 + 7.0, 1.6), 0.15, 0.0, 0.3, M["fence"], sides=4)
        Bt.box((gx, y0 + 7.0, 1.2), (8.0, 0.15, 0.2), M["fence"])
        Bt.box((gx, y0 + 3.5, 0.1), (7.6, 6.0, 0.2), M["mulch"])
        for k in range(14):
            Bt.sphere((gx + rng.uniform(-3.4, 3.4), y0 + rng.uniform(1.0, 6.0), 0.5), rng.uniform(0.4, 0.8),
                      M[rng.choice(("fl_p", "fl_y", "fl_w", "fl_r", "leaf1"))], seg=6, rings=4, jitter=rng)
        QS.bush(BH, M, rng, gx + side * 2.0, y0 + 1.5, 1.1)
    Bt.box((x + 12.5, y0 + 8.5, 2.6), (3.0, 0.3, 2.2), M["board"])
    Bt.box((x + 12.5, y0 + 8.7, 2.8), (2.4, 0.06, 1.4), M["paper"])
    Bt.box((x + 12.5, y0 + 8.5, 3.85), (3.4, 0.8, 0.25), M["roof_flat"])
    for s2 in (-1, 1):
        Bt.box((x + 12.5 + s2 * 1.3, y0 + 8.5, 1.4), (0.2, 0.2, 2.8), M["wood"])
    if night:
        lights.append(point((x, y0 + 8, 8), "#ffd6a0", 900.0, 3.0))


def town_hall(Bt, M, x, y0, night, lights, rng):
    w, d, h = 30.0, 18.0, 17.0
    Bt.box((x, y0 - d / 2, h / 2), (w, d, h), M["stone_wall"])
    Bt.box((x, y0 - d / 2, 3.5), (w + 0.3, d + 0.3, 7.0), M["ashlar"])                                 # rusticated base
    Bt.box((x, y0 + 0.2, 7.2), (w + 0.4, 0.5, 0.5), M["stone"])
    for k in range(7):                                                                                  # pilasters
        Bt.box((x - w / 2 + 1.0 + k * (w - 2) / 6, y0 + 0.2, 12.0), (1.0, 0.4, 9.4), M["stone"])
    cornice(Bt, M, x, y0, h - 0.3, w, m="stone")
    Bt.box((x, y0 - d / 2, h + 1.2), (w, d, 1.6), M["stone_wall"])
    Bt.box((x, y0 + 0.1, h + 2.1), (w + 0.6, 0.6, 0.3), M["stone"])
    for k in range(10):
        Bt.box((x - w / 2 + 1.5 + k * 3.0, y0 + 0.2, h + 2.8), (0.5, 0.5, 1.1), M["stone"])
        Bt.sphere((x - w / 2 + 1.5 + k * 3.0, y0 + 0.2, h + 3.7), 0.35, M["stone"])
    Bt.box((x, y0 + 0.2, h + 3.4), (w, 0.6, 0.25), M["stone"])
    Bt.box((x, y0 - d / 2, h + 5.0), (6.0, 6.0, 5.0), M["white"])                                      # cupola
    for k in range(4):
        for s2 in (-1, 1):
            Bt.box((x + s2 * 3.05, y0 - d / 2 - 3.0 + k * 2.0, h + 5.0), (0.3, 0.6, 5.0), M["trim"])
    prism(Bt, circle_pts(x, h + 5.2, 1.6, 20), y0 - d / 2 + 3.0, y0 - d / 2 + 3.2, M["clock"])
    for (ang, ln) in ((239.5, 0.9), (354.0, 1.3)):
        a = math.radians(ang)
        Bt.box((x - math.sin(a) * ln / 2, y0 - d / 2 + 3.3, h + 5.2 + math.cos(a) * ln / 2), (0.15, 0.08, ln), M["iron"])
    Bt.sphere((x, y0 - d / 2, h + 7.5), 3.4, M["dome"], seg=14, rings=8, scale=(1, 1, 0.8))
    Bt.box((x, y0 - d / 2, h + 11.5), (0.2, 0.2, 2.5), M["iron"])
    py0, py1 = y0 + 0.5, y0 + 8.0                                                                       # portico
    for k in range(4):
        Bt.box((x, py1 + 0.6 + k * 1.1, 1.0 - k * 0.25), (w * 0.72 + 2 - k * 0.5, 1.2, 2.0 - k * 0.5), M["stone"])
    Bt.box((x, (py0 + py1) / 2, 1.0), (w * 0.72, py1 - py0 + 1.0, 2.0), M["stone"])
    for k in range(6):
        cx = x - w * 0.3 + k * w * 0.12
        Bt.box((cx, py1 - 0.5, 2.3), (1.8, 1.8, 0.6), M["stone"])
        Bt.cone((cx, py1 - 0.5, 2.6), 0.75, 0.62, h - 3.6, M["stone_wall"], sides=14)
        for f in range(8):
            a = 2 * math.pi * f / 8
            Bt.box((cx + math.cos(a) * 0.68, py1 - 0.5 + math.sin(a) * 0.68, 2.6 + (h - 3.6) / 2), (0.12, 0.12, h - 3.8),
                   M["groove"])
        Bt.box((cx, py1 - 0.5, h - 0.7), (1.9, 1.9, 0.6), M["stone"])
    Bt.box((x, (py0 + py1) / 2, h + 0.2), (w * 0.72 + 1, py1 - py0 + 1.5, 1.4), M["stone"])
    prism(Bt, [(x - w * 0.37, h + 0.9), (x + w * 0.37, h + 0.9), (x, h + 5.5)], py1 - 1.0, py1 + 0.5, M["stone"])
    prism(Bt, [(x - w * 0.33, h + 1.2), (x + w * 0.33, h + 1.2), (x, h + 4.9)], py1 + 0.5, py1 + 0.55, M["stone_wall"])
    prism(Bt, circle_pts(x, h + 2.7, 1.1, 18), py1 + 0.5, py1 + 0.75, M["brass"])                       # moon + stars
    prism(Bt, circle_pts(x + 0.45, h + 2.9, 0.9, 18), py1 + 0.5, py1 + 0.8, M["stone_wall"])
    for (sx_, sz_) in ((-3.2, 2.1), (3.0, 2.4), (-1.8, 3.6), (2.0, 3.9)):
        prism(Bt, circle_pts(x + sx_, h + sz_, 0.25, 5), py1 + 0.5, py1 + 0.7, M["brass"])
    _txt("TOWN HALL", (x, py1 + 0.8, h + 0.2), 1.1, "#3d3a36")
    Bt.box((x, y0 + 0.2, 5.0), (5.4, 0.4, 9.6), M["stone"])
    Bt.box((x, y0 + 0.35, 4.6), (4.4, 0.3, 8.8), M["door"])
    Bt.box((x, y0 + 0.5, 4.6), (0.12, 0.1, 8.4), M["door_dk"])
    Bt.box((x, y0 + 0.5, 8.4), (4.4, 0.1, 1.2), M["glass_on"] if night else M["glass_off"])
    for s2 in (-1, 1):
        Bt.box((x + s2 * 0.5, y0 + 0.6, 4.6), (0.2, 0.2, 0.8), M["brass"])
    for wx in (-12.0, -8.0, 8.0, 12.0):
        for z in (4.2, 11.6):
            sq_window(Bt, M, x + wx, y0, z, 2.4, 4.0, M["glass_on"] if night else M["glass_off"], curtain=M["cur_b"])
            prism(Bt, [(x + wx - 1.9, z + 2.4), (x + wx + 1.9, z + 2.4), (x + wx, z + 3.5)], y0, y0 + 0.5, M["stone"])
    for s2 in (-1, 1):
        lx = x + s2 * (w * 0.36 + 1.8)
        Bt.box((lx, py1 + 2.5, 1.0), (1.4, 1.4, 2.0), M["stone"])
        Bt.cone((lx, py1 + 2.5, 2.0), 0.25, 0.18, 7.0, M["iron"], sides=8)
        Bt.cone((lx, py1 + 2.5, 9.0), 0.5, 0.65, 1.2, M["lamp_on"] if night else M["lamp_glass"], sides=6)
        Bt.cone((lx, py1 + 2.5, 10.2), 0.8, 0.1, 0.6, M["iron"], sides=6)
        if night:
            lights.append(point((lx, py1 + 2.5, 9.6), "#ffc27a", 600.0, 0.5))
        Bt.box((x + s2 * 9.0, py1 + 4.4, 1.0), (2.6, 2.6, 2.0), M["stone"])
        Bt.sphere((x + s2 * 9.0, py1 + 4.4, 3.0), 1.6, M["leaf0"], seg=8, rings=5, jitter=rng)
        Bt.box((x + s2 * w * 0.37, py1 + 2.0, 2.6), (0.2, 4.6, 0.2), M["iron"])                           # step rails
    Bt.box((x, py1 - 0.6, 11.0), (w * 0.6, 0.12, 2.0), M["banner"])
    _txt("BEDTIME STORY FRIDAY", (x, py1 - 0.45, 11.0), 0.95, "#ffffff")
    Bt.box((x - 6.0, py1 + 2.0, 3.4), (2.0, 1.4, 2.6), M["wood"])                                        # podium
    Bt.box((x - 6.0, py1 + 1.95, 4.8), (2.4, 1.8, 0.2), M["wood"])
    Bt.cone((x - 6.0, py1 + 2.0, 4.95), 0.22, 1.0, 2.0, M["bell"], sides=14)                              # megaphone
    Bt.box((x - 5.2, py1 + 1.8, 4.95), (1.4, 1.0, 0.25), M["book"])
    Bt.box((x - 5.2, py1 + 1.8, 5.1), (1.3, 0.9, 0.05), M["paper"])
    return [(x - w / 2 + 1.5, y0 + 0.6, 12.0), (x + w / 2 - 1.5, y0 + 0.6, 12.0)]


def rocking_chair(M, rng, ox, oy, oz, s):
    """The Giant Babysitter's empty rocking chair (faces +y, toward the town), rocking very slightly in the wind.
    Curved rockers, turned legs and spindles, stretchers, a woven cane seat with a tufted cushion, a carved crest rail
    with a moon cut-out and ear finials, scrolled armrests, a granny-square quilt over the back, her knitting."""
    C = Batch("bt_chair")
    W, D = M["chair"], M["chair_dk"]

    def P(u, v, z):
        return (ox + u * s, oy + v * s, oz + z * s)

    def bx(u, v, z, su, sv, sz, m, yaw=0.0):
        C.box(P(u, v, z), (su * s, sv * s, sz * s), m, yaw=yaw)

    def turned(u, v, z0, z1, r, m):
        """A turned (lathe) post: a shaft with beads and rings like real chair legs."""
        h = z1 - z0
        C.cone(P(u, v, z0), r * s, r * 0.8 * s, h * s, m, sides=10)
        for f in (0.18, 0.5, 0.82):
            C.sphere(P(u, v, z0 + h * f), r * 1.35 * s, m, seg=10, rings=6, scale=(1, 1, 0.55))
        for f in (0.3, 0.7):
            C.cone(P(u, v, z0 + h * f - 0.03), r * 1.15 * s, r * 1.15 * s, 0.06 * s, D, sides=10)

    def arc_band(u0, u1, pts_outer, pts_inner, m):
        """A curved piece (v, z) extruded across x from u0 to u1."""
        pts = [(oy + v * s, oz + z * s) for (v, z) in pts_outer] + [(oy + v * s, oz + z * s) for (v, z) in reversed(pts_inner)]
        prism(C, pts, ox + u0 * s, ox + u1 * s, m, axis="x")

    def rock_z(v):
        return 0.12 + 0.11 * v * v

    # rockers: long curved runners, scrolled up at the back
    for su in (-1, 1):
        vs = [(-2.9 + k * 0.26) for k in range(22)]
        outer = [(v, rock_z(v)) for v in vs]
        inner = [(v, rock_z(v) + 0.32) for v in vs]
        arc_band(su * 1.9 - 0.16, su * 1.9 + 0.16, outer, inner, W)
        C.sphere(P(su * 1.9, -3.0, rock_z(-2.9) + 0.25), 0.22 * s, W, seg=10, rings=6)          # scroll ends
        C.sphere(P(su * 1.9, 2.6, rock_z(2.6) + 0.2), 0.18 * s, W, seg=10, rings=6)
    # legs (turned) from the rockers up to the seat
    for su in (-1, 1):
        for v in (-1.35, 1.35):
            turned(su * 1.9, v, rock_z(v) + 0.3, 2.3, 0.15, W)
    # stretchers between the legs (front, back, sides) with a middle bead
    for zz in (0.95, 1.5):
        for v in (-1.35, 1.35):
            bx(0, v, zz + rock_z(v) * 0.5, 3.8, 0.13, 0.13, W)
            C.sphere(P(0, v, zz + rock_z(v) * 0.5), 0.12 * s, W, seg=8, rings=5)
        for su in (-1, 1):
            bx(su * 1.9, 0, zz + 0.15, 0.13, 2.7, 0.13, W)
    # seat: frame, woven cane, front apron with a scalloped edge, tufted cushion
    bx(0, 0, 2.35, 4.2, 3.2, 0.28, W)
    for k in range(13):
        bx(-1.8 + k * 0.3, 0, 2.5, 0.12, 2.8, 0.04, M["cane"])
        bx(0, -1.3 + k * 0.22, 2.51, 3.6, 0.1, 0.04, M["cane_dk"])
    bx(0, 1.62, 2.05, 4.0, 0.12, 0.35, W)
    for k in range(7):
        C.sphere(P(-1.5 + k * 0.5, 1.64, 1.9), 0.2 * s, W, seg=8, rings=5, scale=(1, 0.3, 0.7))
    bx(0, 0.1, 2.7, 3.5, 2.8, 0.3, M["cushion"])
    for (u, v) in ((-1.0, -0.6), (0.0, -0.6), (1.0, -0.6), (-1.0, 0.6), (0.0, 0.6), (1.0, 0.6), (-0.5, 0.0), (0.5, 0.0)):
        C.sphere(P(u, v + 0.1, 2.86), 0.08 * s, M["button"], seg=6, rings=4)
    for su in (-1, 1):                                                                        # cushion ties
        bx(su * 1.6, -1.25, 2.4, 0.06, 0.06, 0.6, M["cushion"])
    # back: tilted posts with ear finials, 7 turned spindles, a mid rail, a carved crest rail with a moon cut-out
    tilt = 0.14
    def back_v(z):
        return -1.45 - (z - 2.4) * tilt
    for su in (-1, 1):
        n = 9
        for k in range(n):
            z0 = 2.4 + k * 5.0 / n
            C.cone(P(su * 1.9, back_v(z0), z0), 0.17 * s, 0.17 * s, 5.0 / n * s * 1.02, W, sides=10)
            if k % 3 == 1:
                C.sphere(P(su * 1.9, back_v(z0), z0), 0.22 * s, W, seg=10, rings=6, scale=(1, 1, 0.5))
        C.sphere(P(su * 1.9, back_v(7.6), 7.65), 0.28 * s, W, seg=10, rings=6)                # finials
        C.cone(P(su * 1.9, back_v(7.9), 7.85), 0.2 * s, 0.0, 0.5 * s, W, sides=10)
    for k in range(7):
        u = -1.35 + k * 0.45
        for j in range(6):
            z0 = 3.0 + j * 0.62
            C.cone(P(u, back_v(z0), z0), 0.07 * s, 0.07 * s, 0.64 * s, W, sides=8)
        C.sphere(P(u, back_v(4.2), 4.2), 0.12 * s, W, seg=8, rings=5)
    bx(0, back_v(3.0), 3.0, 3.8, 0.22, 0.32, W)
    bx(0, back_v(5.0), 5.0, 3.8, 0.18, 0.18, W)
    crest = [(-2.0, 6.5), (2.0, 6.5), (2.0, 7.1)] + [(1.9 - k * 0.38, 7.1 + 0.55 * math.sin(math.pi * k / 10)) for k in range(11)] + [(-2.0, 7.1)]
    prism(C, [(ox + u * s, oz + z * s) for (u, z) in crest], oy + (back_v(6.9) - 0.13) * s, oy + (back_v(6.9) + 0.13) * s, W)
    prism(C, [(ox + u * s, oz + z * s) for (u, z) in circle_pts(0.0, 7.0, 0.32, 18)],
          oy + (back_v(6.9) + 0.13) * s, oy + (back_v(6.9) + 0.16) * s, M["chair_moon"])
    prism(C, [(ox + u * s, oz + z * s) for (u, z) in circle_pts(0.14, 7.06, 0.27, 18)],
          oy + (back_v(6.9) + 0.14) * s, oy + (back_v(6.9) + 0.18) * s, W)
    for su in (-1, 1):                                                                        # carved swirls
        for k in range(8):
            a = 2 * math.pi * k / 8
            C.sphere(P(su * 1.1 + 0.22 * math.cos(a), back_v(6.85) + 0.15, 6.85 + 0.18 * math.sin(a)), 0.05 * s, D,
                     seg=6, rings=4)
    # arms: an S-curved armrest on a turned post with 3 small spindles, ending in a carved scroll
    for su in (-1, 1):
        u = su * 2.05
        arm = [(back_v(4.3) + 0.1, 4.25), (0.0, 4.15), (1.3, 4.05), (1.75, 4.15), (1.75, 4.45), (1.3, 4.35), (0.0, 4.45),
               (back_v(4.3) + 0.1, 4.55)]
        prism(C, [(oy + v * s, oz + z * s) for (v, z) in arm], ox + (u - 0.2) * s, ox + (u + 0.2) * s, W, axis="x")
        C.sphere(P(u, 1.72, 4.3), 0.26 * s, W, seg=10, rings=6)
        C.sphere(P(u + su * 0.05, 1.8, 4.3), 0.14 * s, D, seg=8, rings=5)
        turned(u, 1.35, 2.45, 4.1, 0.12, W)
        for v in (-0.6, 0.0, 0.6):
            C.cone(P(u, v, 2.45), 0.06 * s, 0.06 * s, 1.75 * s, W, sides=8)
    # her granny-square quilt over the back, hanging down with a fringe
    cols = ("pj_blue", "pj_pink", "pj_yellow", "pj_green", "blanket", "aw_red")
    for r in range(6):
        for c in range(7):
            z = 7.1 - r * 0.58
            v = back_v(z) - 0.25
            u = -1.75 + c * 0.58
            m = M[cols[(r * 2 + c) % 6]]
            bx(u, v, z, 0.56, 0.08, 0.56, m)
            bx(u, v - 0.03, z, 0.3, 0.05, 0.3, M[cols[(r + c * 3 + 2) % 6]])
    for c in range(14):
        bx(-1.9 + c * 0.29, back_v(3.6) - 0.25, 3.55, 0.06, 0.05, 0.35, M["paper"])
    bx(0, back_v(7.4) - 0.12, 7.35, 4.1, 0.3, 0.3, M["blanket"])                              # fold over the top
    # her knitting on the seat: a half-done scarf, two needles, yarn balls (one rolled off, string trailing)
    bx(0.6, 0.6, 2.95, 1.3, 1.0, 0.1, M["aw_pink"])
    for k in range(5):
        bx(0.6, 0.15 + k * 0.22, 3.0, 1.3, 0.04, 0.06, M["aw_red"])
    for su in (-1, 1):
        C.box(P(0.6 + su * 0.25, 0.3, 3.05), (0.05 * s, 1.8 * s, 0.05 * s), M["brass"], yaw=su * 18)
        C.sphere(P(0.6 + su * 0.25 - su * 0.28, -0.55, 3.05), 0.07 * s, M["aw_purple"], seg=6, rings=4)
    C.sphere(P(-0.8, 0.5, 3.05), 0.32 * s, M["fl_y"], seg=10, rings=6)
    C.sphere(P(-0.8, 0.5, 3.05), 0.33 * s, M["cane_dk"], seg=5, rings=3, scale=(1, 0.05, 1))
    obs = C.build()
    pv = _pivot("bt_chair_rock", (ox, oy, oz + 0.12 * s), obs)
    _cyclic(pv, "rotation_euler", [(0, (math.radians(-2.2), 0, 0)), (60, (math.radians(2.2), 0, 0)),
                                   (120, (math.radians(-2.2), 0, 0))])
    # things on the ground beside it: a yarn ball that rolled off with its string, a side table with a mug and lamp
    G = Batch("bt_chair_side")
    for k in range(12):
        t = k / 11
        G.box((ox + (-0.8 - t * 1.8) * s, oy + (0.5 + t * 2.2) * s, oz + (3.0 * (1 - t) ** 3 + 0.05) * s),
              (0.05 * s, 0.25 * s, 0.05 * s), M["fl_y"], yaw=40)
    G.sphere((ox - 2.8 * s, oy + 2.9 * s, oz + 0.3 * s), 0.3 * s, M["fl_y"], seg=10, rings=6)
    tx, ty = ox + 3.6 * s, oy + 0.4 * s
    G.cone((tx, ty, oz), 0.5 * s, 0.15 * s, 0.3 * s, M["chair"], sides=10)
    G.cone((tx, ty, oz + 0.3 * s), 0.12 * s, 0.12 * s, 2.4 * s, M["chair"], sides=10)
    G.cone((tx, ty, oz + 2.7 * s), 0.8 * s, 0.8 * s, 0.15 * s, M["chair"], sides=18)
    G.cone((tx, ty, oz + 2.68 * s), 0.85 * s, 0.85 * s, 0.05 * s, M["paper"], sides=18)      # doily
    G.cone((tx - 0.3 * s, ty, oz + 2.85 * s), 0.22 * s, 0.24 * s, 0.45 * s, M["mug"], sides=10)
    G.box((tx - 0.56 * s, ty, oz + 3.07 * s), (0.08 * s, 0.06 * s, 0.25 * s), M["mug"])
    G.cone((tx + 0.3 * s, ty, oz + 2.85 * s), 0.25 * s, 0.25 * s, 0.1 * s, M["iron"], sides=10)
    G.cone((tx + 0.3 * s, ty, oz + 2.95 * s), 0.18 * s, 0.18 * s, 0.6 * s, M["lamp_on"], sides=10)
    G.cone((tx + 0.3 * s, ty, oz + 3.55 * s), 0.25 * s, 0.05 * s, 0.25 * s, M["iron"], sides=10)
    G.build()
    point((tx + 0.3 * s, ty, oz + 3.3 * s), "#ffc988", 900.0, 1.0)


def laundry_line(rng, M, x0, x1, y, z, name):
    Bt = Batch(name)
    n = int(abs(x1 - x0) / 2.6)
    Bt.box(((x0 + x1) / 2, y, z), (abs(x1 - x0), 0.06, 0.06), M["iron"])
    for k in range(n):
        xx = min(x0, x1) + 1.3 + k * 2.6
        kind = rng.randrange(4)
        col = M[rng.choice(("pj_blue", "pj_pink", "pj_yellow", "pj_green", "blanket"))]
        if kind == 0:
            Bt.box((xx, y, z - 1.0), (1.6, 0.08, 1.8), col)
            Bt.box((xx - 1.0, y, z - 0.6), (0.5, 0.08, 1.0), col)
            Bt.box((xx + 1.0, y, z - 0.6), (0.5, 0.08, 1.0), col)
            for b in range(3):
                Bt.box((xx, y + 0.06, z - 0.5 - b * 0.5), (0.12, 0.04, 0.12), M["paper"])
        elif kind == 1:
            Bt.box((xx - 0.4, y, z - 1.3), (0.7, 0.08, 2.4), col)
            Bt.box((xx + 0.4, y, z - 1.3), (0.7, 0.08, 2.4), col)
        elif kind == 2:
            Bt.box((xx, y, z - 1.1), (2.0, 0.08, 2.0), col)
            for b in range(3):
                Bt.box((xx - 0.6 + b * 0.6, y + 0.06, z - 1.1), (0.3, 0.04, 0.3), M["paper"])
        else:
            Bt.cone((xx, y, z - 1.4), 0.5, 0.0, 1.3, col, sides=8)
            Bt.sphere((xx, y, z - 0.1), 0.2, M["paper"])
        Bt.box((xx - 0.6, y, z + 0.1), (0.12, 0.2, 0.35), M["peg"])
    return Bt


def build(rng, lk):
    night = bool(lk.get("night")) or lk.get("name") in ("night", "real_night")
    dusk = "dusk" in str(lk.get("name", ""))
    lit = night or dusk
    M = dict(
        found=_noise_mat("bt_found", "#8d8a86", "#a9a6a1", scale=220, rough=0.95, bump=0.6, detail=8),
        gutter=_noise_mat("bt_gutter", "#d8d4cc", "#eeebe4", scale=400, rough=0.5, bump=0.2),
        glass_on=QS.glass_mat("bt_glass_on", True, True), glass_off=QS.glass_mat("bt_glass_off", False, night),
        shop_glass=emit_mat("bt_shop_glass", "#ffe2b0", 0.25, alpha=0.18),
        interior=emit_mat("bt_interior", "#f4c894", 1.6 if night else (1.1 if dusk else 0.5)),
        _lit=lit,
        shutter=QS.wood_mat("bt_shutter", "#2f4a5e", "#3c5b72", rough=0.6),
        shutter_dk=mat("bt_shutter_dk", "#22384a", 0.6), shadow=mat("bt_shadow", "#1e2a36", 0.7),
        door=QS.wood_mat("bt_door", "#5e2a1c", "#7a3a26", rough=0.45), door_dk=mat("bt_door_dk", "#3a160e", 0.5),
        door2=QS.wood_mat("bt_door2", "#1f3d2c", "#2d5640", rough=0.45),
        door_shop=QS.wood_mat("bt_door_shop", "#2e5d73", "#3a7290", rough=0.45),
        brass=_noise_mat("bt_brass", "#a8822f", "#d8b25a", scale=600, rough=0.25, bump=0.2),
        bell=_noise_mat("bt_bell", "#8a6a2a", "#c9963a", scale=300, rough=0.3, speck="#4a6a4a", bump=0.4, detail=6),
        deck=QS.wood_mat("bt_deck", "#7a5638", "#9a7048", rough=0.75),
        wood=QS.wood_mat("bt_wood", "#7a5638", "#9a7048", rough=0.75),
        wood_dk=QS.wood_mat("bt_wood_dk", "#3d2a1c", "#54392a", rough=0.8),
        brick=S._brick_mat("bt_brick", "#9a4f3e", "#874232", "#cdbfb5", scale=2.0),
        ashlar=ashlar_mat("bt_ashlar", "#c9c0b0", "#dcd4c6", "#8f877c"),
        stone=_noise_mat("bt_stone", "#c4bcae", "#e6dfd2", scale=160, rough=0.9, speck="#9a9284", bump=0.7, detail=8),
        stone_wall=plaster_mat("bt_stone_wall", "#d8d0c2", "#ebe4d8", grime="#8f8676"),
        groove=mat("bt_groove", "#a59d90", 0.9),
        white=plaster_mat("bt_white", "#ebe6dc", "#faf8f3", grime="#a39a8a"),
        dome=_noise_mat("bt_dome", "#4f8a7a", "#6aa898", scale=90, rough=0.5, speck="#3a6a5a", bump=0.4, detail=6),
        roof_flat=_noise_mat("bt_roof_flat", "#403a3e", "#5a5458", scale=300, rough=0.95, bump=0.6, detail=8),
        roof_tower=QS.shingle_mat("bt_roof_tower", "#2d5a6b", "#3a6f82"),
        roof_ch=QS.shingle_mat("bt_roof_ch", "#5a3a4a", "#6d4859"), roof_ridge=mat("bt_roof_ridge", "#3d2833", 0.8),
        louvre=QS.wood_mat("bt_louvre", "#5a4636", "#6e5643", rough=0.8),
        clock=mat("bt_clock", "#fbf6e6", 0.4, emit=1.6 if night else 0.2),
        clay=_noise_mat("bt_clay", "#a8583a", "#c2704c", scale=300, rough=0.8, bump=0.3),
        bark=QS.wood_mat("bt_bark", "#3a2b22", "#5a4535", scale=3.0, rough=0.95),
        leaf0=_noise_mat("bt_leaf0", "#2c5a24", "#4f8a34", scale=260, rough=0.8, speck="#1d3a18", bump=0.9, detail=8),
        leaf1=_noise_mat("bt_leaf1", "#3a6a2a", "#6aa242", scale=260, rough=0.8, speck="#24461c", bump=0.9, detail=8),
        leaf2=_noise_mat("bt_leaf2", "#2a4f2a", "#4f7e3c", scale=260, rough=0.8, speck="#18331a", bump=0.9, detail=8),
        ivy=_noise_mat("bt_ivy", "#2a5a26", "#46803a", scale=300, rough=0.8, speck="#1a3a18", bump=0.9, detail=8),
        fl_w=mat("bt_fl_w", "#f4f1ea", 0.6), fl_p=mat("bt_fl_p", "#e37aaa", 0.6), fl_y=mat("bt_fl_y", "#f2c94c", 0.6),
        fl_r=mat("bt_fl_r", "#e0554f", 0.6),
        iron=_noise_mat("bt_iron", "#1c1e22", "#30333a", scale=500, rough=0.45, speck="#5a3a28", bump=0.3, detail=5),
        lamp_on=emit_mat("bt_lamp_on", "#ffd79a", 12.0), lamp_off=mat("bt_lamp_off", "#e8e4d8", 0.3),
        lamp_glass=mat("bt_lamp_glass", "#f3ead0", 0.2, emit=0.3),
        fence=_noise_mat("bt_fence", "#e2e0da", "#f4f2ee", scale=500, rough=0.7, bump=0.25),
        mailbox=mat("bt_mailbox", "#3a3f46", 0.35), flag=mat("bt_flagr", "#c8352b", 0.5),
        mulch=_noise_mat("bt_mulch", "#3e2a1e", "#5e3f2a", scale=300, rough=0.98, bump=0.8, detail=8),
        trim=_noise_mat("bt_trim", "#e8e5de", "#f6f4ef", scale=400, rough=0.55, bump=0.15),
        planter=QS.wood_mat("bt_planter", "#5a3d28", "#6e4c33", rough=0.8),
        mat=_noise_mat("bt_mat", "#6a4a2a", "#8a6a3a", scale=1200, rough=1.0, bump=0.5),
        cur_a=mat("bt_cur_a", "#f5b7c9", 0.9, emit=0.4 if lit else 0.0),
        cur_b=mat("bt_cur_b", "#fff1c9", 0.9, emit=0.4 if lit else 0.0),
        cur_c=mat("bt_cur_c", "#b9d7f2", 0.9, emit=0.4 if lit else 0.0),
        sign_open=emit_mat("bt_sign_open", "#ff6b6b", 2.0 if lit else 0.8),
        bread=_noise_mat("bt_bread", "#b8742e", "#dc9a4c", scale=200, rough=0.7, speck="#7a4a1a", bump=0.6, detail=6),
        aw_red=fabric_mat("bt_aw_red", "#d9443a"), aw_white=fabric_mat("bt_aw_white", "#f7f3ea"),
        aw_green=fabric_mat("bt_aw_green", "#3f9b5a"), aw_blue=fabric_mat("bt_aw_blue", "#3f7fd1"),
        aw_purple=fabric_mat("bt_aw_purple", "#8a5cc7"), aw_pink=fabric_mat("bt_aw_pink", "#ef7fb0"),
        sg_brown=QS.wood_mat("bt_sg_brown", "#5e2a24", "#7a3a30", rough=0.5),
        sg_green=QS.wood_mat("bt_sg_green", "#1e4a30", "#2a6040", rough=0.5),
        sg_blue=QS.wood_mat("bt_sg_blue", "#1a3e72", "#26508e", rough=0.5),
        sg_purple=QS.wood_mat("bt_sg_purple", "#3e2868", "#503686", rough=0.5),
        sg_pink=QS.wood_mat("bt_sg_pink", "#8a2c5e", "#a83a74", rough=0.5),
        sid_cream=QS.siding_mat("bt_sid_cream", "#f1dfc0", "#a8977a"),
        sid_mint=QS.siding_mat("bt_sid_mint", "#cfe8d6", "#88a593"),
        sid_sky=QS.siding_mat("bt_sid_sky", "#cfe0f2", "#8798aa"),
        sid_lav=QS.siding_mat("bt_sid_lav", "#dccdf0", "#968aa8"),
        sid_rose=QS.siding_mat("bt_sid_rose", "#f2d0d8", "#a88d94"),
        plaster_y=plaster_mat("bt_plaster_y", "#efd496", "#f8e8bc"),
        plaster_g=plaster_mat("bt_plaster_g", "#b6d6b8", "#d4ead4"),
        plaster_b=plaster_mat("bt_plaster_b", "#bcd0ea", "#d8e4f4"),
        plaster_p=plaster_mat("bt_plaster_p", "#d2bfe8", "#e6daf4"),
        glass_r=emit_mat("bt_glass_r", "#e0554f", 2.5 if night else 0.9),
        glass_b=emit_mat("bt_glass_b", "#4f8fe0", 2.5 if night else 0.9),
        glass_y=emit_mat("bt_glass_y", "#f2c94c", 2.5 if night else 0.9),
        glass_g=emit_mat("bt_glass_g", "#5fc46e", 2.5 if night else 0.9),
        flag_pj=fabric_mat("bt_flag_pj", "#7fb2e0"), book=mat("bt_book", "#3a6ea5", 0.6),
        banner=fabric_mat("bt_banner", "#3a4f9a"),
        pj_blue=fabric_mat("bt_pj_blue", "#8ec5ff"), pj_pink=fabric_mat("bt_pj_pink", "#ffaed0"),
        pj_yellow=fabric_mat("bt_pj_yellow", "#ffe28a"), pj_green=fabric_mat("bt_pj_green", "#b6ec9c"),
        blanket=fabric_mat("bt_blanket", "#d7aefb"), peg=mat("bt_peg", "#c9a26a", 0.6),
        cob=[_noise_mat("bt_cob%d" % i, c1, c2, scale=900, rough=0.85, bump=0.9, detail=6)
             for i, (c1, c2) in enumerate((("#7e776e", "#958c80"), ("#6e675f", "#857c72"), ("#8a8276", "#a0978a"),
                                           ("#655e56", "#7a736b"), ("#958d82", "#aca396")))],
        mortar=_noise_mat("bt_mortar", "#3e3833", "#544c44", scale=600, rough=0.95, bump=0.5),
        water=mat("bt_water", "#52c6ff", 0.05, spec=0.9), puddle=mat("bt_puddle", "#57c2ff", 0.03, emit=0.22, spec=1.0),
        bunt_r=fabric_mat("bt_bunt_r", "#ff6b6b"), bunt_y=fabric_mat("bt_bunt_y", "#ffd93d"),
        bunt_b=fabric_mat("bt_bunt_b", "#6bcbff"), bunt_p=fabric_mat("bt_bunt_p", "#d7aefb"),
        paper=mat("bt_paper", "#fbf6e6", 0.8), board=QS.wood_mat("bt_board", "#9a6a40", "#b07c4e", rough=0.8),
        milk=mat("bt_milk", "#f8f8f5", 0.2),
        cat=_noise_mat("bt_cat", "#e08a2e", "#f4a850", scale=500, rough=0.9, bump=0.3),
        chair=QS.wood_mat("bt_chair", "#8a5a34", "#a8703f", rough=0.55),
        chair_dk=QS.wood_mat("bt_chair_dk", "#5a3a22", "#6e4a2c", rough=0.6),
        chair_moon=mat("bt_chair_moon", "#f6e3a1", 0.5, emit=0.4),
        cane=_noise_mat("bt_cane", "#d9b97a", "#ecd29a", scale=900, rough=0.8, bump=0.4),
        cane_dk=mat("bt_cane_dk", "#b8955a", 0.8),
        cushion=fabric_mat("bt_cushion", "#e98aa8"), button=mat("bt_button", "#fbf6e6", 0.4),
        mug=mat("bt_mug", "#5fa8d3", 0.3),
        basket=QS.wood_mat("bt_basket", "#b78b4f", "#d2a866", scale=6.0, rough=0.9),
        hill=_noise_mat("bt_hill", "#3f7a3a", "#5d9a48", scale=50, rough=0.95, bump=0.3),
        path=_noise_mat("bt_path", "#a88e68", "#cdb48c", scale=200, rough=0.95, speck="#7a6448", bump=0.7, detail=7),
        pigeon=mat("bt_pigeon", "#8f95a3", 0.7), pigeon_dk=mat("bt_pigeon_dk", "#5d6474", 0.6), beak=mat("bt_beak", "#e0a040", 0.5),
        tire=_noise_mat("bt_tire", "#18181b", "#26262a", scale=800, rough=0.85, bump=0.4),
        hub=mat("bt_hub", "#c9ccd2", 0.3), chrome=mat("bt_chrome", "#d9dde3", 0.2, spec=0.9),
        car_glass=mat("bt_car_glass", "#2a3a4a", 0.05, spec=0.9),
        headlight=emit_mat("bt_headlight", "#fff6d8", 3.0 if night else 0.6),
        taillight=emit_mat("bt_taillight", "#ff3b3b", 2.0 if night else 0.5),
        car_r=mat("bt_car_r", "#d94848", 0.25, spec=0.7), car_b=mat("bt_car_b", "#4a7fd1", 0.25, spec=0.7),
        car_y=mat("bt_car_y", "#f2c14c", 0.25, spec=0.7), car_g=mat("bt_car_g", "#5fae7a", 0.25, spec=0.7),
        chalk=mat("bt_chalk", "#f5f5f0", 0.9), chalk_p=mat("bt_chalk_p", "#f7a8d0", 0.9), chalk_b=mat("bt_chalk_b", "#9fd0ff", 0.9),
        hydrant=_noise_mat("bt_hydrant", "#c2362f", "#e04a42", scale=500, rough=0.45, speck="#6a2a1a", bump=0.3),
        bin=_noise_mat("bt_bin", "#355a3e", "#4a7a55", scale=500, rough=0.5, bump=0.3),
        leafy=mat("bt_leafy", "#c97a2a", 0.8),
        cake=mat("bt_cake", "#f7c6d9", 0.6), cake2=mat("bt_cake2", "#fff3e0", 0.6), cup=mat("bt_cup", "#ffffff", 0.3),
        tooth=mat("bt_tooth", "#ffffff", 0.3), brush=mat("bt_brush", "#3fb6e0", 0.4), bristle=mat("bt_bristle", "#f4f4f4", 0.8),
        teddy=_noise_mat("bt_teddy", "#9a6a3a", "#b88a5a", scale=900, rough=1.0, bump=0.6),
        spool=QS.wood_mat("bt_spool", "#d0a060", "#e8b878", rough=0.6),
        mirror=mat("lu_mirror", "#cfe9ff", 0.02, emit=0.35, spec=1.0), mirror_hi=emit_mat("lu_mirror_hi", "#ffffff", 2.0),
        hat_y=fabric_mat("lu_hat_y", "#ffd21f"), hat_p=fabric_mat("lu_hat_p", "#ff7ab8"), hat_b=fabric_mat("lu_hat_b", "#38bdf8"),
        tv_on=emit_mat("lu_tv_on", "#5ab4ff", 1.2), court=_noise_mat("lu_court", "#e8743a", "#f08a4c", scale=300, rough=0.7, bump=0.2),
        hoop=mat("lu_hoop", "#ff4b2b", 0.4), net=mat("lu_net", "#ffffff", 0.9), ball=mat("lu_ball", "#f07a24", 0.6),
        sand=_noise_mat("lu_sand", "#f2d79a", "#fbe7b8", scale=200, rough=0.95, speck="#d2b070", bump=0.5, detail=6),
        lake=mat("lu_lake", "#2fb4ff", 0.04, emit=0.12, spec=1.0), lake_rim=mat("lu_lake_rim", "#7fd8ff", 0.1, emit=0.15),
        reed=mat("lu_reed", "#5aa83c", 0.8), cattail=mat("lu_cattail", "#7a4a26", 0.8),
        duck=mat("lu_duck", "#fff3c4", 0.6), duck_g=mat("lu_duck_g", "#2f8f4f", 0.4),
        lily=mat("lu_lily", "#4fbf5a", 0.6), boat=QS.wood_mat("lu_boat", "#b2542a", "#cc6a38", rough=0.6),
        camera=mat("lu_camera", "#2a2d34", 0.35), cam_red=emit_mat("lu_cam_red", "#ff2a2a", 2.5),
    )
    sid = [QS.siding_mat("bt_sid_a", "#d9d2c3", "#8f887a"), QS.siding_mat("bt_sid_b", "#9bb0bf", "#5f6f7c"),
           QS.siding_mat("bt_sid_c", "#e8c4a6", "#9a7f66"), QS.siding_mat("bt_sid_d", "#b9c4ad", "#79846c"),
           QS.siding_mat("bt_sid_e", "#c9b6dd", "#8a7a9c")]
    roofs = [QS.shingle_mat("bt_roof_a", "#3b3a3f", "#4a484d"), QS.shingle_mat("bt_roof_b", "#4a3530", "#5a413a"),
             QS.shingle_mat("bt_roof_c", "#2f3538", "#3c4347")]
    keys = ("found", "glass_on", "glass_off", "shutter", "door", "brass", "deck", "brick", "bark", "leaf", "flower",
            "iron", "lamp", "fence", "mulch", "ground", "shadow")
    BH = {k: Batch("bt_h_" + k) for k in keys}                         # quiet_street's house/tree helpers use this
    for m in sid + [M["trim"]]:
        BH[m] = Batch("bt_hwalls")
    Bt = Batch("bt_town")
    lights, smoke_at = [], []
    # ---------------- ground: lawn, a real cobbled square with mortar, puddles, leaves and weeds; sidewalk, street
    plane("bt_lawn", -800, -800, 800, 800, 0.0, S.grass_mat("bt_lawn"))
    G = Batch("bt_cobbles")
    G.box((0, 0.0, 0.03), (196.0, 36.0, 0.06), M["mortar"])
    yy, row = -17.6, 0
    while yy < 17.8:
        xx = -97.6 + (0.6 if row % 2 else 0.0)
        while xx < 97.7:
            r = rng.uniform(0.48, 0.58)
            G.cone((xx + rng.uniform(-0.07, 0.07), yy + rng.uniform(-0.07, 0.07), 0.04), r, r * 0.82,
                   rng.uniform(0.08, 0.12), rng.choice(M["cob"]), sides=6, rot=rng.uniform(0, 1))
            xx += 1.2
        yy += 1.1
        row += 1
    for (px, py, pr) in ((-14.0, -4.0, 1.4), (19.0, 6.0, 1.0), (-4.0, 14.0, 1.2), (8.0, -10.0, 1.6), (-28.0, 10.0, 1.1),
                         (31.0, -2.0, 1.3)):
        G.cone((px, py, 0.17), pr, pr * 0.95, 0.01, M["puddle"], sides=16)
    G.cone((19.0, 6.0, 0.165), 2.85, 2.7, 0.01, M["lake_rim"], sides=24)
    G.cone((19.0, 6.0, 0.17), 2.6, 2.4, 0.012, M["puddle"], sides=24)                       # the weather puddle
    for _ in range(90):
        G.box((rng.uniform(-50, 50), rng.uniform(-16, 17), 0.17), (0.45, 0.3, 0.02),
              M[rng.choice(("leafy", "fl_y", "leafy"))], yaw=rng.uniform(0, 180))
    for _ in range(60):
        G.cone((rng.uniform(-50, 50), rng.uniform(-16, 17), 0.12), 0.22, 0.05, rng.uniform(0.3, 0.55), M["leaf1"], sides=5)
    G.build()
    walk = S.concrete_mat("bt_walk", "#c9c3b8")
    Bt.box((0, 22.0, 0.08), (800, 8.0, 0.16), walk)
    for k in range(-80, 81):
        Bt.box((k * 5.0, 22.0, 0.17), (0.1, 8.0, 0.02), M["found"])
    Bt.box((0, 26.3, 0.22), (800, 0.6, 0.44), M["found"])
    Bt.box((0, 33.0, 0.03), (800, 13.0, 0.06), S.asphalt_mat("bt_asphalt"))
    for k in range(-50, 51):
        Bt.box((k * 8.0, 33.0, 0.07), (4.0, 0.25, 0.02), mat("bt_yline", "#f2f0e8", 0.6))
    for k in range(7):
        Bt.box((-2.0, 27.6 + k * 1.7, 0.08), (6.0, 0.9, 0.02), M["chalk"])
    for (mx, my) in ((-30.0, 31.0), (24.0, 35.0), (70.0, 31.5)):
        Bt.cone((mx, my, 0.06), 1.1, 1.1, 0.05, M["iron"], sides=16)
    Bt.box((0, 39.7, 0.22), (800, 0.6, 0.44), M["found"])
    Bt.box((0, 43.0, 0.08), (800, 6.0, 0.16), walk)
    for (cx, cy, yw, cm) in ((-46.0, 29.5, 0, "car_r"), (-20.0, 29.5, 0, "car_b"), (40.0, 29.5, 180, "car_y"),
                             (78.0, 36.6, 180, "car_g"), (-70.0, 36.6, 0, "car_y")):
        car(Bt, M, cx, cy, yw, M[cm])
    # ---------------- the buildings around the square
    clock_tower(Bt, M, 0.0, -40.0, night, lights, rng)
    church(Bt, M, 40.0, -20.0, night, lights, rng, BH)
    flag_at = town_hall(Bt, M, -82.0, -22.0, night, lights, rng)
    shop(Bt, M, rng, -58.0, 16.0, "BIG BRIMS", M["plaster_p"], M["sid_lav"], ("aw_purple", "aw_white"), "sg_purple",
         night, lights, smoke_at)
    shop(Bt, M, rng, -38.0, 20.0, "BAKERY", M["brick"], M["sid_cream"], ("aw_red", "aw_white"), "sg_brown",
         night, lights, smoke_at, upper_n=3)
    shop(Bt, M, rng, -18.0, 15.0, "CAFE", M["plaster_g"], M["sid_mint"], ("aw_green", "aw_white"), "sg_green",
         night, lights, smoke_at)
    shop(Bt, M, rng, 18.0, 15.0, "BARBER", M["plaster_b"], M["sid_sky"], ("aw_red", "aw_white"), "sg_blue",
         night, lights, smoke_at)
    shop(Bt, M, rng, 64.0, 18.0, "WEATHER 5", M["plaster_y"], M["sid_rose"], ("aw_blue", "aw_white"), "sg_pink",
         night, lights, smoke_at, upper_n=3)
    y0 = ROW_Y
    # bakery window: bread shelves, a pink layer cake; pretzel sign; chalkboards; bread basket bench; a bike
    for k in range(3):
        Bt.box((-41.0, y0 - 0.9, 2.2 + k * 1.4), (8.5, 1.1, 0.18), M["wood"])
        for j in range(8):
            Bt.sphere((-44.6 + j * 1.0, y0 - 0.9, 2.6 + k * 1.4), 0.42, M["bread"], seg=8, rings=5, scale=(1.3, 0.8, 0.6))
    for t, (r, hh) in enumerate(((1.0, 0.7), (0.75, 0.6), (0.5, 0.5))):
        Bt.cone((-33.8, y0 - 0.8, 1.45 + t * 0.6), r * 0.7, r * 0.7, hh * 0.8, M["cake"] if t % 2 == 0 else M["cake2"], sides=16)
    Bt.sphere((-33.8, y0 - 0.8, 3.4), 0.2, M["fl_r"])
    px, pz = -25.4, 9.4
    Bt.box((-27.4, y0 + 0.9, 10.6), (2.4, 0.2, 0.2), M["iron"])
    for t in range(30):
        a = 2 * math.pi * t / 30
        Bt.sphere((px + math.sin(a) * 1.3, y0 + 0.9, pz + math.cos(a) * 1.1 + math.sin(2 * a) * 0.3), 0.36, M["bread"],
                  seg=7, rings=4)
    for (bx, label) in ((-31.0, "FRESH BREAD"), (-13.5, "HOT COCOA")):
        for s2 in (-1, 1):
            Bt.box((bx, y0 + 3.4 + s2 * 0.45, 1.6), (2.2, 0.12, 3.0), M["wood"])
        Bt.box((bx, y0 + 3.92, 1.8), (1.9, 0.05, 2.3), M["shadow"])
        _txt(label, (bx, y0 + 3.98, 2.3), 0.28, "#ffffff")
    Bt.box((-44.0, y0 + 2.2, 1.4), (4.5, 1.4, 0.3), M["wood"])
    Bt.box((-44.0, y0 + 1.6, 2.3), (4.5, 0.25, 1.4), M["wood"])
    for s2 in (-1, 1):
        Bt.box((-44.0 + s2 * 2.0, y0 + 2.2, 0.7), (0.3, 1.2, 1.4), M["iron"])
    Bt.box((-43.0, y0 + 2.2, 1.9), (1.6, 1.0, 0.7), M["basket"])
    for j in range(3):
        Bt.sphere((-43.4 + j * 0.4, y0 + 2.2, 2.35), 0.35, M["bread"], seg=6, rings=4, scale=(1.3, 0.7, 0.6))
    bike(Bt, M, -48.5, y0 + 2.4, 0, M["car_b"])
    # cafe: little tables, chairs, folded umbrellas, cups in the window
    for (tx, ty) in ((-22.0, y0 + 5.0), (-15.0, y0 + 5.5)):
        Bt.cone((tx, ty, 0), 0.6, 0.15, 2.6, M["iron"], sides=8)
        Bt.cone((tx, ty, 2.6), 1.2, 1.2, 0.15, M["white"], sides=16)
        Bt.box((tx, ty, 3.6), (0.12, 0.12, 6.0), M["iron"])
        Bt.cone((tx, ty, 4.0), 0.5, 0.15, 2.6, M["aw_green"], sides=8)
        Bt.cone((tx + 0.3, ty, 2.75), 0.18, 0.2, 0.35, M["cup"], sides=8)
        for s2 in (-1, 1):
            cx = tx + s2 * 1.7
            Bt.box((cx, ty, 1.6), (1.1, 1.1, 0.15), M["wood"])
            Bt.box((cx + s2 * 0.5, ty, 2.4), (0.12, 1.1, 1.6), M["wood"])
            for (ux, uy) in ((-0.45, -0.45), (0.45, -0.45), (-0.45, 0.45), (0.45, 0.45)):
                Bt.box((cx + ux, ty + uy, 0.8), (0.1, 0.1, 1.6), M["iron"])
    for j in range(6):
        Bt.cone((-22.5 + j * 1.1, y0 - 0.8, 1.45), 0.25, 0.3, 0.5, M["cup"], sides=8)
    for j in range(3):
        Bt.cone((-12.0 + j * 1.0, y0 + 1.2, 0.0), 0.45, 0.55, 0.9, M["clay"], sides=10)                   # flower pots
        Bt.sphere((-12.0 + j * 1.0, y0 + 1.2, 1.3), 0.5, M[("fl_r", "fl_y", "fl_p")[j]], seg=7, rings=4, jitter=rng)
    # barber: a spinning striped pole, THE GIANT MIRROR in the window (gold frame), a red barber chair, combs
    for k in range(10):                                                                 # pole: red/white/blue bands
        Bt.cone((25.2, y0 + 1.0, 3.0 + k * 0.5), 0.45, 0.45, 0.5,
                M[("aw_red", "aw_white", "aw_blue", "aw_white")[k % 4]], sides=16)
    Bt.sphere((25.2, y0 + 1.0, 8.2), 0.55, M["brass"])
    Bt.cone((25.2, y0 + 1.0, 2.6), 0.55, 0.55, 0.4, M["brass"], sides=16)
    Bt.box((25.2, y0 + 0.5, 5.4), (0.2, 1.0, 0.2), M["iron"])
    mx_, my_ = 13.2, y0 + 2.2                                    # THE GIANT MIRROR, on a wooden easel outside
    for s2 in (-1, 1):
        Bt.box((mx_ + s2 * 1.9, my_ + 0.5, 2.6), (0.3, 0.3, 5.4), M["wood_dk"], yaw=0)
    Bt.box((mx_, my_ + 1.3, 2.4), (0.3, 0.3, 5.0), M["wood_dk"])
    Bt.sphere((mx_, my_, 4.6), 2.7, M["brass"], seg=28, rings=10, scale=(0.82, 0.1, 1.15))                  # gold frame
    for k in range(16):                                                                                     # frame beads
        a = 2 * math.pi * k / 16
        Bt.sphere((mx_ + math.cos(a) * 2.2, my_ + 0.2, 4.6 + math.sin(a) * 3.1), 0.22, M["brass"])
    Bt.sphere((mx_, my_ + 0.12, 4.6), 2.35, M["mirror"], seg=28, rings=10, scale=(0.8, 0.08, 1.12))
    Bt.sphere((mx_ - 0.7, my_ + 0.36, 5.7), 0.5, M["mirror_hi"], scale=(0.35, 0.1, 1.5))                  # shine streaks
    Bt.sphere((mx_ - 0.1, my_ + 0.36, 6.3), 0.3, M["mirror_hi"], scale=(0.35, 0.1, 1.2))
    Bt.sphere((mx_, my_ + 0.2, 7.8), 0.55, M["brass"])
    Bt.box((mx_, my_ + 0.3, 0.9), (3.2, 0.12, 0.8), M["sg_blue"])
    Bt.box((18.6, y0 - 0.7, 1.9), (2.0, 1.6, 0.6), M["car_r"])                                          # barber chair
    Bt.box((18.6, y0 - 1.4, 3.1), (2.0, 0.4, 2.0), M["car_r"])
    Bt.cone((18.6, y0 - 0.7, 0.0), 0.6, 0.3, 1.6, M["chrome"], sides=12)
    for j in range(4):
        Bt.box((21.0 + j * 0.5, y0 - 0.5, 3.2), (0.12, 0.05, 1.0), M[("aw_blue", "fl_y", "aw_red", "fl_p")[j]])
    _txt("NOT FOR SALE", (13.2, y0 + 2.6, 0.9), 0.3, "#ffffff")
    # BIG BRIMS hat shop: hat stands with giant-brim hats in the window, a hat-shaped sign, hat boxes
    for j, (col, band) in enumerate((("hat_y", "aw_red"), ("hat_p", "aw_purple"), ("hat_b", "fl_y"))):
        mx = -63.0 + j * 2.9
        Bt.cone((mx, y0 - 0.8, 1.45), 0.12, 0.12, 2.0, M["iron"], sides=8)
        Bt.sphere((mx, y0 - 0.8, 3.7), 0.55, M["paper"])
        Bt.cone((mx, y0 - 0.8, 4.1), 1.6, 1.6, 0.12, M[col], sides=24)
        Bt.cone((mx, y0 - 0.8, 4.2), 0.62, 0.55, 0.8, M[col], sides=18)
        Bt.cone((mx, y0 - 0.8, 4.25), 0.64, 0.64, 0.22, M[band], sides=18)
    Bt.box((-53.0, y0 + 1.5, 10.6), (0.15, 2.4, 0.15), M["iron"])
    Bt.cone((-53.0, y0 + 2.6, 9.2), 1.8, 1.8, 0.2, M["hat_y"], sides=24)
    Bt.cone((-53.0, y0 + 2.6, 9.4), 0.8, 0.7, 1.2, M["hat_y"], sides=18)
    Bt.cone((-53.0, y0 + 2.6, 9.45), 0.82, 0.82, 0.3, M["aw_red"], sides=18)
    for j in range(4):
        Bt.cone((-66.0 + j * 1.3, y0 + 1.6, 0.0), 0.6, 0.6, 0.8 + (j % 2) * 0.3,
                M[("hat_p", "hat_b", "hat_y", "aw_pink")[j]], sides=14)
    # WEATHER 5: TV screens in the window (sun, cloud, umbrella), a satellite dish on the sign arm, a camera light
    for j, icon in enumerate(("fl_y", "paper", "aw_blue")):
        sx_ = 58.5 + j * 3.1
        Bt.box((sx_, y0 - 0.9, 3.4), (2.8, 0.8, 2.2), M["iron"])
        Bt.box((sx_, y0 - 0.45, 3.4), (2.4, 0.1, 1.8), M["tv_on"])
        Bt.sphere((sx_, y0 - 0.36, 3.4), 0.55, M[icon], scale=(1.2 if j == 1 else 1.0, 0.2, 0.9))
    Bt.box((70.5, y0 + 1.5, 10.6), (0.15, 2.4, 0.15), M["iron"])
    Bt.sphere((70.5, y0 + 2.6, 9.6), 1.4, M["chrome"], seg=16, rings=6, scale=(1, 0.35, 1))
    Bt.box((70.5, y0 + 3.2, 9.6), (0.15, 1.2, 0.15), M["iron"])
    Bt.sphere((70.5, y0 + 3.8, 9.6), 0.25, M["sign_open"])
    # the basketball court: painted lines, and the hoops ON the ground (nobody throws up)
    qx, qy = 52.0, 6.0
    Bt.box((qx, qy, 0.17), (16.0, 10.0, 0.04), M["court"])
    for (lx, ly, sx2, sy2) in ((0, -4.9, 16.0, 0.2), (0, 4.9, 16.0, 0.2), (-7.9, 0, 0.2, 10.0), (7.9, 0, 0.2, 10.0),
                               (0, 0, 0.2, 10.0)):
        Bt.box((qx + lx, qy + ly, 0.2), (sx2, sy2, 0.02), M["chalk"])
    Bt.cone((qx, qy, 0.2), 1.6, 1.6, 0.02, M["chalk"], sides=24)
    Bt.cone((qx, qy, 0.21), 1.4, 1.4, 0.02, M["court"], sides=24)
    for sx2 in (-1, 1):
        hx2 = qx + sx2 * 6.4
        Bt.box((hx2 + sx2 * 1.5, qy, 1.0), (0.25, 3.2, 2.0), M["paper"])                     # little backboard
        Bt.box((hx2 + sx2 * 1.36, qy, 0.9), (0.05, 1.4, 0.9), M["aw_red"])
        Bt.cone((hx2, qy, 0.22), 1.25, 1.25, 0.2, M["hoop"], sides=24)                       # big rim ON the ground
        Bt.cone((hx2, qy, 0.24), 1.05, 1.05, 0.2, M["net"], sides=24)
        Bt.cone((hx2, qy, 0.26), 0.8, 0.8, 0.2, M["mortar"], sides=20)
    Bt.sphere((qx - 2.5, qy + 2.0, 0.65), 0.45, M["ball"])
    Bt.sphere((qx + 3.1, qy - 2.6, 0.65), 0.45, M["ball"])
    # ---------------- houses along the row past the shops, and across Main Street
    for k in range(-6, 7):
        x = k * 34.0
        if abs(x) > 95:
            QS.house(BH, M, x, -14.0, 1, 24.0, 18.0, 12.5, sid[(k + 6) % 5], roofs[(k + 7) % 3], M["trim"],
                     porch=(k % 3 == 0), glow=lit)
            QS.picket_fence(BH, M, x - 16.0, x + 16.0, 14.0, gap=(x - 2.2, x + 2.2))
            smoke_at.append((x + 24.0 * 0.32, -14.0 - 9.0 + 2.7, 21.5))
            QS.bush(BH, M, rng, x - 8.0, -12.0, 1.0)
            QS.bush(BH, M, rng, x + 8.0, -12.0, 1.0)
        hx = x + 12.0
        QS.house(BH, M, hx, 56.0, -1, 24.0, 18.0, 12.5, sid[(k + 8) % 5], roofs[(k + 5) % 3], M["trim"],
                 porch=(k % 2 == 0), glow=lit)
        if k % 2 == 0:
            smoke_at.append((hx + 24.0 * 0.32, 56.0 + 9.0 - 2.7, 21.5))
        QS.mailbox(BH, M, hx + 3.4, 47.0)
        QS.picket_fence(BH, M, hx - 16.0, hx + 16.0, 47.8, gap=(hx - 2.2, hx + 2.2))
        QS.streetlight(BH, M, x + 9.0, 26.6, 1, night, lights)
        QS.streetlight(BH, M, x - 8.0, 39.6, -1, night, lights)
        QS.tree(BH, M, rng, x - 5.0, 51.0, rng.uniform(0.9, 1.2))
        for j in range(2):
            Bt.cone((hx + 1.0 + j * 0.6, 55.0, 0.2), 0.22, 0.15, 0.8, M["milk"], sides=8)
        if k % 3 == 0:
            Bt.box((hx - 6.0, 50.0, 0.9), (2.4, 1.4, 0.7), M["car_r"])
            for (ux, uy) in ((-0.8, -0.7), (0.8, -0.7), (-0.8, 0.7), (0.8, 0.7)):
                Bt.box((hx - 6.0 + ux, 50.0 + uy, 0.35), (0.6, 0.15, 0.6), M["tire"])
        if k % 3 == 1:
            Bt.sphere((hx + 7.0, 50.5, 0.6), 0.6, M["car_y"], seg=10, rings=6)
    # the weatherman's camera, pointed DOWN at the puddle
    for a in (0, 120, 240):
        r_ = math.radians(a)
        Bt.box((24.0 + math.cos(r_) * 0.9, 9.0 + math.sin(r_) * 0.9, 1.8), (0.12, 0.12, 3.8), M["iron"],
               yaw=a)
    Bt.cone((24.0, 9.0, 3.6), 0.35, 0.35, 0.4, M["chrome"], sides=10)                     # tripod head
    Bt.box((24.0, 9.2, 4.5), (1.3, 2.4, 1.3), M["aw_blue"])                                  # camera body (station blue)
    Bt.box((24.0, 9.2, 5.3), (0.3, 1.6, 0.3), M["camera"])                                   # top handle
    Bt.box((24.0, 7.6, 4.1), (0.9, 1.0, 0.9), M["camera"])                                   # lens barrel, tipped down
    Bt.cone((24.0, 7.2, 3.3), 0.5, 0.55, 0.5, M["camera"], sides=14)
    Bt.cone((24.0, 7.2, 3.05), 0.42, 0.42, 0.05, M["car_glass"], sides=14)
    Bt.box((24.0, 10.5, 4.6), (1.0, 0.3, 0.8), M["camera"])                                  # viewfinder
    Bt.sphere((24.5, 9.4, 5.25), 0.16, M["cam_red"])                                         # ON AIR light
    _txt("5", (24.66, 9.2, 4.3), 0.6, "#ffffff", rot_z=90)
    Bt.cone((20.5, 3.2, 0.0), 0.1, 0.1, 3.6, M["iron"], sides=6)                             # mic stand + mic
    Bt.sphere((20.5, 3.2, 3.8), 0.3, M["camera"])
    Bt.box((20.5, 3.2, 3.3), (0.5, 0.5, 0.35), M["aw_blue"])
    # ---------------- life on the square
    fx, fy = -18.0, 8.0                                                                                  # fountain
    Bt.cone((fx, fy, 0), 5.4, 5.4, 0.4, M["ashlar"], sides=24)
    Bt.cone((fx, fy, 0.4), 5.0, 5.0, 1.1, M["ashlar"], sides=24)
    Bt.cone((fx, fy, 1.5), 5.2, 5.2, 0.25, M["stone"], sides=24)
    Bt.cone((fx, fy, 1.25), 4.5, 4.5, 0.12, M["water"], sides=24)
    Bt.cone((fx, fy, 1.3), 0.9, 0.6, 3.0, M["stone"], sides=12)
    Bt.cone((fx, fy, 4.3), 2.4, 2.6, 0.5, M["stone"], sides=18)
    Bt.cone((fx, fy, 4.6), 2.0, 2.0, 0.1, M["water"], sides=18)
    Bt.cone((fx, fy, 4.8), 0.4, 0.3, 1.6, M["stone"], sides=10)
    Bt.sphere((fx, fy, 6.6), 0.6, M["stone"])
    for k in range(8):
        a = 2 * math.pi * k / 8
        Bt.box((fx + math.cos(a) * 1.9, fy + math.sin(a) * 1.9, 3.6), (0.1, 0.1, 1.4), M["water"])
    for k in range(3):
        pigeon(Bt, M, fx + 5.0 * math.cos(k * 2.0), fy + 5.0 * math.sin(k * 2.0), 1.75, k * 70)
    for (bx, by) in ((14.0, 10.0), (-34.0, 10.0), (32.0, 12.0)):                                       # benches
        Bt.box((bx, by, 1.6), (5.0, 1.6, 0.3), M["wood"])
        Bt.box((bx, by - 0.7, 2.6), (5.0, 0.25, 1.4), M["wood"])
        for s2 in (-1, 1):
            Bt.box((bx + s2 * 2.2, by, 0.8), (0.3, 1.4, 1.6), M["iron"])
    Bt.sphere((14.8, 10.0, 2.25), 0.6, M["cat"], seg=8, rings=5, scale=(1.3, 0.8, 0.7))                 # a cat
    Bt.sphere((13.7, 10.1, 2.35), 0.38, M["cat"], seg=8, rings=5)
    for s2 in (-1, 1):
        Bt.cone((13.6, 10.1 + s2 * 0.18, 2.6), 0.13, 0.0, 0.3, M["cat"], sides=4)
    Bt.box((15.6, 10.0, 2.1), (0.8, 0.15, 0.15), M["cat"])
    nx, ny = -31.0, -6.0                                                                                # NO KITES
    Bt.box((nx, ny, 2.5), (0.3, 0.3, 5.0), M["iron"])
    Bt.box((nx, ny + 0.15, 6.2), (6.4, 0.25, 3.8), M["aw_red"])
    Bt.box((nx, ny + 0.3, 6.2), (6.0, 0.3, 3.4), M["paper"])
    kx, kz = nx - 1.6, 6.6
    Bt.sphere((kx, ny + 0.5, kz), 1.35, M["aw_red"], seg=24, rings=8, scale=(1.0, 0.04, 1.0))           # red ring
    Bt.sphere((kx, ny + 0.56, kz), 1.08, M["paper"], seg=24, rings=8, scale=(1.0, 0.04, 1.0))
    for (dx_, dz_, c) in ((0, 0.38, "hat_b"), (0.38, 0, "hat_y"), (0, -0.38, "hat_p"), (-0.38, 0, "aw_green")):
        Bt.sphere((kx + dx_, ny + 0.62, kz + dz_), 0.36, M[c], seg=4, rings=2, scale=(1.0, 0.1, 1.0))    # diamond kite
    for t in range(9):                                                                                  # diagonal slash
        Bt.box((kx - 0.8 + t * 0.2, ny + 0.68, kz + 0.8 - t * 0.2), (0.32, 0.05, 0.32), M["aw_red"])
    _txt("NO", (nx + 1.4, ny + 0.5, 7.0), 0.7, "#c8352b")
    _txt("KITES", (nx + 1.4, ny + 0.5, 6.0), 0.55, "#c8352b")
    _txt("NO LOOKING UP!", (nx, ny + 0.5, 4.8), 0.42, "#1f4a86")
    Bt.box((-8.0, -8.0, 3.2), (5.0, 0.4, 3.6), M["board"])                                             # notice board
    Bt.box((-8.0, -8.0, 5.3), (5.6, 0.9, 0.3), M["roof_flat"])
    for k in range(6):
        Bt.box((-9.9 + k * 0.75, -7.75, 2.6 + (k % 2) * 1.1), (0.65, 0.05, 0.85), M[("paper", "cur_a", "cur_c")[k % 3]])
    for s2 in (-1, 1):
        Bt.box((-8.0 + s2 * 2.3, -8.0, 1.6), (0.3, 0.3, 3.2), M["wood"])
    for k in range(6):                                                                                  # bike rack
        Bt.box((26.0 + k * 1.0, -6.0, 1.0), (0.12, 0.8, 0.12), M["chrome"])
    Bt.box((28.5, -6.0, 1.6), (5.4, 0.12, 0.12), M["chrome"])
    bike(Bt, M, 27.5, -5.0, 90, M["car_r"])
    bike(Bt, M, 30.0, -5.0, 90, M["car_g"])
    Bt.cone((-30.0, 17.0, 0), 0.5, 0.45, 2.0, M["hydrant"], sides=10)                                  # hydrant
    Bt.sphere((-30.0, 17.0, 2.1), 0.45, M["hydrant"])
    Bt.box((-30.0, 17.0, 1.4), (1.3, 0.3, 0.3), M["hydrant"])
    for (bx, by) in ((6.0, 16.0), (-40.0, 16.5), (44.0, 16.0)):                                        # bins
        Bt.cone((bx, by, 0), 0.8, 0.9, 2.4, M["bin"], sides=12)
        Bt.cone((bx, by, 2.4), 0.95, 0.6, 0.3, M["bin"], sides=12)
    Bt.box((4.0, 18.6, 1.7), (1.2, 1.2, 3.4), M["car_b"])                                              # mailbox
    Bt.sphere((4.0, 18.6, 3.4), 0.6, M["car_b"], scale=(1, 1, 0.6))
    Bt.box((4.0, 19.2, 2.6), (0.7, 0.05, 0.12), M["iron"])
    for k, (hx2, hy2) in enumerate(((0, 0), (0, 1), (-0.5, 2), (0.5, 2), (0, 3), (-0.5, 4), (0.5, 4), (0, 5))):
        Bt.box((-2.0 + hx2 * 2.2, 2.0 + hy2 * 1.7, 0.17), (1.9, 1.5, 0.02), M["chalk" if k % 2 else "chalk_p"])
        Bt.box((-2.0 + hx2 * 2.2, 2.0 + hy2 * 1.7, 0.175), (1.6, 1.2, 0.02), M["mortar"])
    Bt.box((-6.0, 4.0, 0.18), (1.6, 0.4, 0.02), M["chalk_b"])
    for (px, py, yw) in ((3.0, 9.0, 30), (5.0, 7.5, 200), (-26.0, -2.0, 90), (22.0, 14.0, 300), (-4.0, -6.0, 120),
                         (38.0, 4.0, 10)):
        pigeon(Bt, M, px, py, 0.15, yw)
    cx_, cy_ = 36.0, 8.0                                                                                # blanket cart
    Bt.box((cx_, cy_, 2.0), (4.0, 2.4, 1.2), M["wood"])
    for s2 in (-1, 1):
        Bt.box((cx_ - 0.8, cy_ + s2 * 1.35, 1.2), (2.2, 0.2, 2.2), M["wood_dk"])
    Bt.box((cx_ + 3.0, cy_, 2.0), (2.4, 0.15, 0.15), M["wood"])
    for k in range(5):
        hc = M[("hat_y", "hat_p", "hat_b", "aw_pink", "aw_green")[k]]
        Bt.cone((cx_ + rng.uniform(-0.3, 0.3), cy_ + rng.uniform(-0.2, 0.2), 2.65 + k * 0.42), 1.9, 1.9, 0.12, hc, sides=24)
        Bt.cone((cx_, cy_, 2.77 + k * 0.42), 0.8, 0.75, 0.3, hc, sides=16)
    for (lx, ly) in ((-24.0, 17.0), (24.0, 17.0), (-48.0, 17.0), (48.0, 17.0)):
        QS.streetlight(BH, M, lx, ly, -1, night, lights)
        Bt.cone((lx, ly, 7.0), 0.5, 0.8, 0.8, M["basket"], sides=8)                                       # flower basket
        Bt.sphere((lx, ly, 8.0), 0.9, M["leaf1"], seg=8, rings=5, jitter=rng)
        for j in range(5):
            Bt.box((lx + math.cos(j) * 0.7, ly + math.sin(j) * 0.7, 7.9), (0.25, 0.25, 0.25), M[("fl_p", "fl_y", "fl_r")[j % 3]])
    for (tx, ty) in ((-48.0, 6.0), (48.0, 0.0), (-104.0, 30.0), (-8.0, -14.0), (8.0, -14.0)):           # planter trees
        Bt.box((tx, ty, 0.6), (3.2, 3.2, 1.2), M["ashlar"])
        QS.tree(BH, M, rng, tx, ty, rng.uniform(0.7, 0.85))
    for (bx, by) in ((-26.0, -14.6), (26.0, -14.6), (-48.0, -14.6), (56.0, -18.0)):
        QS.bush(BH, M, rng, bx, by, 0.9)
    for (px, pz) in ((-60.0, 17.4), (-56.0, 17.4), (-36.0, 17.4), (-20.0, 17.4), (16.0, 17.4), (66.0, 17.4)):
        pigeon(Bt, M, px, ROW_Y + 0.3, pz, 90)
    # ---------------- THE LAKE far behind the shops: the Cloud never floats over it (it's a mirror)
    lx, ly = LAKE
    Lk = Batch("lu_lake")
    Lk.sphere((lx, ly, 0.02), 130.0, M["sand"], seg=48, rings=6, scale=(1.0, 0.56, 0.001))
    Lk.sphere((lx, ly, 0.06), 116.0, M["lake_rim"], seg=48, rings=6, scale=(1.0, 0.54, 0.001))
    Lk.sphere((lx, ly, 0.1), 112.0, M["lake"], seg=48, rings=6, scale=(1.0, 0.53, 0.001))
    Lk.build(shadows=False)
    for k in range(60):                                                              # sun sparkles on the water
        Bt.box((lx + rng.uniform(-95, 95), ly + rng.uniform(-45, 45), 0.2), (rng.uniform(0.8, 2.4), 0.25, 0.02),
               M["mirror_hi"], yaw=rng.uniform(-10, 10))
    for k in range(9):                                                               # ripple rings
        cx2, cy2 = lx + rng.uniform(-80, 80), ly + rng.uniform(-35, 35)
        for t in range(12):
            a2 = 2 * math.pi * t / 12
            Bt.box((cx2 + math.cos(a2) * 2.2, cy2 + math.sin(a2) * 1.4, 0.19), (1.1, 0.12, 0.02), M["lake_rim"],
                   yaw=math.degrees(a2) + 90)
    for k in range(70):                                                              # reeds and cattails at the shore
        a_ = rng.uniform(0, 2 * math.pi)
        rx, ry = lx + math.cos(a_) * 114.0, ly + math.sin(a_) * 61.0
        for q in range(3):
            Bt.box((rx + rng.uniform(-1, 1), ry + rng.uniform(-1, 1), 1.6), (0.15, 0.15, 3.2 + rng.uniform(0, 1.2)),
                   M["reed"], yaw=rng.uniform(0, 90))
        Bt.cone((rx, ry, 3.4), 0.25, 0.25, 0.9, M["cattail"], sides=6)
    for k in range(12):                                                              # lily pads and flowers
        px_, py_ = lx + rng.uniform(-80, 80), ly + rng.uniform(-35, 35)
        Bt.cone((px_, py_, 0.16), 1.6, 1.6, 0.06, M["lily"], sides=12)
        if k % 3 == 0:
            Bt.sphere((px_ + 0.4, py_, 0.45), 0.4, M["fl_p"])
    dx, dy = lx + 30.0, ly + 58.0                                                    # the dock
    for k in range(12):
        Bt.box((dx, dy - k * 1.1, 1.2), (4.0, 1.0, 0.3), M["deck"])
    for k in range(0, 12, 3):
        for s2 in (-1, 1):
            Bt.box((dx + s2 * 1.8, dy - k * 1.1, 0.6), (0.35, 0.35, 1.8), M["wood_dk"])
    bx_, by_ = dx - 6.0, dy - 10.0                                                   # the rowboat with oars
    Bt.sphere((bx_, by_, 0.6), 3.2, M["boat"], seg=16, rings=6, scale=(0.5, 1.0, 0.25))
    Bt.box((bx_, by_, 0.75), (2.4, 0.4, 0.2), M["wood_dk"])
    for s2 in (-1, 1):
        Bt.box((bx_ + s2 * 2.0, by_, 0.8), (3.0, 0.2, 0.15), M["wood"], yaw=s2 * 25)
    for k in range(6):                                                               # ducks
        ux, uy = lx - 40 + k * 9.0, ly + 30 + (k % 2) * 6
        Bt.sphere((ux, uy, 0.55), 0.9, M["duck"], scale=(1.3, 0.9, 0.7))
        Bt.sphere((ux + 0.9, uy, 1.4), 0.5, M["duck_g" if k % 2 else "duck"])
        Bt.box((ux + 1.45, uy, 1.35), (0.5, 0.3, 0.18), M["beak"])
    for k in range(30):                                                              # trees around the lake
        a_ = rng.uniform(0, 2 * math.pi)
        tx, ty = lx + math.cos(a_) * rng.uniform(140, 175), ly + math.sin(a_) * rng.uniform(80, 100)
        if ty > -60:
            continue
        QS.tree(BH, M, rng, tx, ty, rng.uniform(1.3, 1.9))
    hx, hy = HILL                                                                    # green hills behind the lake
    Hh = Batch("bt_hill")
    Hh.sphere((hx, hy, -70.0), 150.0, M["hill"], seg=24, rings=12, scale=(2.0, 0.6, 0.6), jitter=rng)
    Hh.build(shadows=False)
    # ---------------- far: pines and rolling hills (no empty background)
    for i in range(190):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(110, 380)
        x, y = math.cos(a) * r, math.sin(a) * r * 0.8 + 10
        if -70 < y < 80 and abs(x) < 240:
            continue
        if math.hypot((x - LAKE[0]) / 1.15, (y - LAKE[1]) / 0.62) < 140:
            continue
        sc = rng.uniform(1.6, 2.6)
        BH["leaf"].cone((x, y, 0), 3.6 * sc, 0.0, 15 * sc, M["leaf2"], sides=8)
        BH["bark"].cone((x, y, 0), 0.5 * sc, 0.4 * sc, 2.5 * sc, M["bark"], sides=6)
    Hf = Batch("bt_hills")
    for i in range(12):
        for yy2 in (-420, 420):
            Hf.sphere((-480 + i * 88, yy2 + (i % 2) * 30, -10), 74 + (i % 3) * 12, M["hill"], seg=16, rings=8,
                      scale=(1.4, 1.0, 0.45 + 0.1 * (i % 2)), jitter=rng)
    Hf.build(shadows=False)
    # ---------------- moving life: bunting, laundry and flags sway; chimney smoke; birds
    for i, (x0, x1, yb, zb) in enumerate(((-30.0, 30.0, -10.0, 12.0), (-66.0, -30.0, -10.0, 12.5),
                                          (30.0, 74.0, -10.0, 12.5))):
        Bn = Batch("bt_bunting%d" % i)
        n = int((x1 - x0) / 1.6)
        for k in range(n):
            col = M[("bunt_r", "bunt_y", "bunt_b", "bunt_p")[k % 4]]
            sag = 1.4 * math.sin(math.pi * k / max(1, n - 1))
            Bn.cone((x0 + 0.8 + k * 1.6, yb, zb - sag - 1.0), 0.0, 0.6, 0.9, col, sides=3)
            Bn.box((x0 + 0.8 + k * 1.6, yb, zb - sag), (1.6, 0.05, 0.05), M["iron"])
        sway("bt_bunt_p%d" % i, Bn, ((x0 + x1) / 2, yb, zb), deg=5.0, period=80 + i * 9, axis=0, phase=i * 13)
    for i, (x0, x1, yl, zl) in enumerate(((-75.0, -64.0, -8.0, 7.5), (76.0, 92.0, -8.0, 7.5), (100.0, 120.0, 8.0, 7.0),
                                          (-120.0, -104.0, 8.0, 7.0))):
        for xx in (x0, x1):
            Bt.box((xx, yl, zl / 2), (0.4, 0.4, zl), M["wood"])
        Ln = laundry_line(rng, M, x0, x1, yl, zl, "bt_laundry%d" % i)
        sway("bt_laundry_p%d" % i, Ln, ((x0 + x1) / 2, yl, zl), deg=7.0, period=64 + i * 7, axis=0, phase=i * 11)
    for i, (fx_, fy_, fz_) in enumerate(flag_at):
        Fl = Batch("bt_flag%d" % i)
        side = 1 if i else -1
        Fl.box((fx_ + side * 2.0, fy_, fz_ + 6.0), (4.0, 0.08, 2.4), M["flag_pj"] if i else M["banner"])
        Fl.sphere((fx_ + side * 2.5, fy_ + 0.05, fz_ + 6.2), 0.6, M["paper"], scale=(1, 0.15, 1))
        sway("bt_flag_p%d" % i, Fl, (fx_, fy_, fz_ + 6.0), deg=12.0, period=40, axis=2, phase=i * 9)
        Bt.box((fx_, fy_, fz_ + 3.6), (0.2, 0.2, 7.2), M["iron"])
        Bt.sphere((fx_, fy_, fz_ + 7.3), 0.3, M["brass"])
    puff = emit_mat("bt_smoke", "#8c8a96" if night else "#d8cfd4", 0.2 if night else 0.45, alpha=0.14)
    for (x, y, z) in smoke_at:
        smoke(x, y, z, rng, puff)
    birds(0.0, -10.0, 60.0, 40.0, 6, M["iron"], rng=rng)
    # ---------------- build everything, light it
    Bt.build()
    for k, b in BH.items():
        b.build()
    if night:
        S.ground_fog("bt_fog", lk, "#5a6b86", strength=1.4,
                     layers=((0.4, 0.26, 0.05), (1.4, 0.2, 0.04), (3.0, 0.14, 0.03), (6.0, 0.08, 0.025)))
        point((0, 20, 40), "#9fb4ff", 5000.0, 10.0)
        for (lx, ly) in ((-38.0, -8.0), (-18.0, -8.0), (18.0, -8.0), (40.0, -8.0), (64.0, -8.0), (-58.0, -8.0),
                         (0.0, -26.0), (-82.0, -6.0), (0.0, 30.0)):
            point((lx, ly, 6.0), "#ffc988", 2000.0, 3.0)
    elif dusk:
        S.ground_fog("bt_fog", lk, "#c79aa6", strength=0.5, layers=((0.5, 0.14, 0.05), (2.0, 0.08, 0.035)))
        for (lx, ly) in ((-38.0, -12.0), (-18.0, -12.0), (18.0, -12.0), (64.0, -12.0), (-58.0, -12.0)):
            point((lx, ly, 4.0), "#ffc988", 500.0, 2.0)
    # speed: dozens of lamp lights each drawing shadow maps made every frame ~5x slower on the render machine;
    # the little decorative lamps don't need shadows (the sun/moon and the big floodlights keep theirs)
    for ob in bpy.data.objects:
        if ob.type == "LIGHT" and ob.data.type == "POINT" and ob.name.startswith("glow") and ob.data.energy < 6000:
            ob.data.use_shadow = False
