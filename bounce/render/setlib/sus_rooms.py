"""sus_rooms: every inside place in THE TOWN WHERE EVERYONE IS A SUSPECT (2026-12-27; metadata in sus_rooms.json).
Gloomy, grimy and rainy: cold grey-blue light, one hard practical light per room, dust in the beams, rain running
down every window. Each room is closed on all sides (the camera stays inside); camera side is +y.

  x 0    INTERROGATION ROOM (like the user's reference): painted grey cinder-block walls over a band of dark tiles,
         a scratched steel table along x at (0, -2) (top z 3.05), two steel chairs (seats "m_chair" at x -4.4 facing
         +x, "d_chair" at x 4.4 facing -x), one hard lamp hanging over the table, a one-way mirror on the left wall,
         a steel door with a wire window, wall camera, clock, case files and a coffee cup on the table.
  x 90   DETECTIVE'S OFFICE: the EVIDENCE BOARD on the back wall (cork, photos, newspaper clippings, a town map,
         red string between pins, "FRIDAY" notes), a wooden desk in front of it at (90, -3) with a green desk lamp,
         an old radio, files, a mug and an ashtray-free clutter; rain window with blinds, filing cabinets, coat rack.
  x 180  SCHOOL HALLWAY at night: a long hall running back along -y (x 173..187, y -70..16), lockers down both
         sides, Milo's locker spot on the left wall at (174.0, -2) is left EMPTY for a "sus:locker" prop, MISSING
         posters of the principal, flickering ceiling lights, rain on the high windows, a trophy case, exit sign.
  x 270  MILO'S BEDROOM at night: desk under the rainy window with a lamp (the yearbook goes on it at
         (270, -6.2), top z 3.1), bed with the noob quilt, an open OLD STUFF box, posters, shelves, rug.
  x 360  KITCHEN: counter and cabinets on the back wall, fridge, a small table at (362, -3) with Dad's chair, the
         staircase coming down on the left (bottom step at (350, 2)), a hanging lamp, rainy window over the sink.
  x 450  LIVING ROOM: the FRONT WINDOW in the back wall (x 444..456, z 2.2..9.5) looking out at the front yard in
         the rain: wet lawn, path, picket fence, a streetlight pool at (450, -26) where the detective stands
         (facing +y, toward the house). Curtains, couch, lamp, the front door on the right wall with its doorbell.
"""
import math
import os
import random

import bpy

import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane, point

TEX = os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "textures")
LIGHTS = []


def img(name, tex, corners, strength=0.2, rough=0.7):
    """a textured quad in the world: corners = bottom-left, bottom-right, top-right, top-left."""
    m = bpy.data.materials.get("srm_" + tex)
    if m is None:
        m = bpy.data.materials.new("srm_" + tex)
        m.use_nodes = True
        nt = m.node_tree
        bs = nt.nodes.get("Principled BSDF")
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = bpy.data.images.load(os.path.join(TEX, tex), check_existing=True)
        nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = rough
        if strength:
            nt.links.new(tx.outputs["Color"], bs.inputs["Emission Color"])
            bs.inputs["Emission Strength"].default_value = strength
    me = bpy.data.meshes.new(name)
    me.from_pydata(list(corners), [], [(0, 1, 2, 3)])
    me.uv_layers.new(name="UVMap")
    for li, uv in zip(me.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        me.uv_layers[0].data[li.index].uv = uv
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def wall_img(tex, x, y, z, w, h, facing="+y", strength=0.2, tilt=0.0):
    """a picture on a wall: facing +y (back wall), +x (left wall) or -x (right wall). tilt = degrees."""
    t = math.radians(tilt)
    pts = []
    for (u, v) in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)):
        uu, vv = u * math.cos(t) - v * math.sin(t), u * math.sin(t) + v * math.cos(t)
        if facing == "+y":
            pts.append((x + uu, y, z + vv))
        elif facing == "-y":                                   # a picture on a y-min wall, read from +y
            pts.append((x - uu, y, z + vv))
        elif facing == "+x":                                   # read from +x: left-to-right runs toward +y
            pts.append((x, y + uu, z + vv))
        else:
            pts.append((x, y - uu, z + vv))
    return img("sr_img", tex, pts, strength)


def spot(loc, color, energy, size_deg=70, blend=0.35, radius=0.3, rot=(0, 0, 0), shadow=True):
    L = bpy.data.lights.new("sr_spot", "SPOT")
    L.energy = energy
    h = color.lstrip("#")
    L.color = tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    L.spot_size = math.radians(size_deg)
    L.spot_blend = blend
    L.shadow_soft_size = radius
    try:
        L.use_shadow = shadow
    except AttributeError:
        pass
    ob = bpy.data.objects.new("sr_spot", L)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = tuple(math.radians(a) for a in rot)
    return ob


def glow(loc, color, energy, radius=0.5, shadow=False):
    ob = point(loc, color, energy, radius)
    try:
        ob.data.use_shadow = shadow
    except AttributeError:
        pass
    LIGHTS.append(ob)
    return ob


def _cycle_energy(light_data, keys):
    for f, e in keys:
        light_data.energy = e
        light_data.keyframe_insert("energy", frame=f)
    act = light_data.animation_data.action if light_data.animation_data else None
    if act:
        try:
            curves = act.fcurves
        except AttributeError:
            curves = [c for l in act.layers for s_ in l.strips for cb in s_.channelbags for c in cb.fcurves]
        for fc in curves:
            fc.modifiers.new("CYCLES")
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


def room_shell(B, M, x0, x1, y0, y1, h, wall_lo, wall_hi, band=3.0, floor="floor", ceil="ceil", holes=()):
    """four walls (lower band material wall_lo up to `band`, wall_hi above), floor, ceiling. holes: list of
    (side, u0, u1, z0, z1) with side in back/front/left/right, u along the wall (x for back/front, y for sides)."""
    T = 0.6
    plane("sr_floor", x0, y0, x1, y1, 0.0, M[floor])
    B.box(((x0 + x1) / 2, (y0 + y1) / 2, h + T / 2), (x1 - x0 + 2 * T, y1 - y0 + 2 * T, T), M[ceil])

    def wall(side, a0, a1, c, z0, z1, m):
        segs = [(a0, a1, z0, z1)]
        for (sd, u0, u1, hz0, hz1) in holes:
            if sd != side:
                continue
            out = []
            for (p, q, za, zb) in segs:
                if u1 <= p or u0 >= q or hz1 <= za or hz0 >= zb:
                    out.append((p, q, za, zb)); continue
                if u0 > p: out.append((p, u0, za, zb))
                if u1 < q: out.append((u1, q, za, zb))
                if hz0 > za: out.append((max(p, u0), min(q, u1), za, hz0))
                if hz1 < zb: out.append((max(p, u0), min(q, u1), hz1, zb))
            segs = out
        for (p, q, za, zb) in segs:
            if q - p < 0.02 or zb - za < 0.02:
                continue
            if side in ("back", "front"):
                B.box(((p + q) / 2, c, (za + zb) / 2), (q - p, T, zb - za), M[m])
            else:
                B.box((c, (p + q) / 2, (za + zb) / 2), (T, q - p, zb - za), M[m])

    for side, c, a0, a1 in (("back", y0 - T / 2, x0 - T, x1 + T), ("front", y1 + T / 2, x0 - T, x1 + T),
                            ("left", x0 - T / 2, y0, y1), ("right", x1 + T / 2, y0, y1)):
        wall(side, a0, a1, c, 0.0, band, wall_lo)
        wall(side, a0, a1, c, band, h, wall_hi)


def rain_window(B, M, x0, x1, z0, z1, y=None, x=None, rng=None, blinds=False, outside="night_out"):
    """a window frame + glass with rain streaks + the dark wet night outside. On the back wall (y given, glass faces
    +y) or a side wall (x given)."""
    rng = rng or random.Random(3)
    w, h = x1 - x0, z1 - z0
    if y is not None:
        cx = (x0 + x1) / 2
        B.box((cx, y - 1.4, (z0 + z1) / 2), (w + 4, 0.2, h + 4), M[outside])           # the night outside
        B.box((cx, y + 0.02, (z0 + z1) / 2), (w, 0.05, h), M["glass"])
        for (bx, bz, bw, bh) in ((cx, z0 - 0.15, w + 0.6, 0.3), (cx, z1 + 0.15, w + 0.6, 0.3),
                                 (x0 - 0.15, (z0 + z1) / 2, 0.3, h + 0.6), (x1 + 0.15, (z0 + z1) / 2, 0.3, h + 0.6),
                                 (cx, (z0 + z1) / 2, 0.16, h), (cx, (z0 + z1) / 2, w, 0.16)):
            B.box((bx, y + 0.1, bz), (bw, 0.3, bh), M["frame"])
        B.box((cx, y + 0.45, z0 - 0.35), (w + 1.0, 0.9, 0.18), M["frame"])                 # sill
        for k in range(int(w * 9)):
            sx = rng.uniform(x0 + 0.1, x1 - 0.1)
            sz = rng.uniform(z0 + 0.3, z1 - 0.2)
            B.box((sx, y + 0.06, sz), (0.04, 0.02, rng.uniform(0.3, 1.4)), M["streak"])
        for k in range(int(w * 14)):
            B.box((rng.uniform(x0, x1), y + 0.06, rng.uniform(z0, z1)), (0.07, 0.02, 0.07), M["streak"])
        if blinds:
            for k in range(int(h / 0.45)):
                B.box((cx, y + 0.5, z0 + 0.2 + k * 0.45), (w + 0.2, 0.05, 0.14), M["blind"])
    else:
        cy = (x0 + x1) / 2                                                               # x0/x1 are y bounds here
        sgn = 1 if x < 0 or (x % 90) < 45 else -1
        B.box((x - sgn * 1.4, cy, (z0 + z1) / 2), (0.2, w + 4, h + 4), M[outside])
        B.box((x + sgn * 0.02, cy, (z0 + z1) / 2), (0.05, w, h), M["glass"])
        for (by, bz, bw, bh) in ((cy, z0 - 0.15, w + 0.6, 0.3), (cy, z1 + 0.15, w + 0.6, 0.3),
                                 (x0 - 0.15, (z0 + z1) / 2, 0.3, h + 0.6), (x1 + 0.15, (z0 + z1) / 2, 0.3, h + 0.6),
                                 (cy, (z0 + z1) / 2, 0.16, h)):
            B.box((x + sgn * 0.1, by, bz), (0.3, bw, bh), M["frame"])
        for k in range(int(w * 9)):
            B.box((x + sgn * 0.06, rng.uniform(x0 + 0.1, x1 - 0.1), rng.uniform(z0 + 0.3, z1 - 0.2)),
                  (0.02, 0.04, rng.uniform(0.3, 1.4)), M["streak"])
        if blinds:
            for k in range(int(h / 0.45)):
                B.box((x + sgn * 0.5, cy, z0 + 0.2 + k * 0.45), (0.05, w + 0.2, 0.14), M["blind"])


def dust(B, M, rng, cx, cy, z0, z1, r, n=160):
    for k in range(n):
        a, rr = rng.uniform(0, 6.28), r * math.sqrt(rng.random())
        B.box((cx + math.cos(a) * rr, cy + math.sin(a) * rr, rng.uniform(z0, z1)), (0.022, 0.022, 0.022), M["dust"])


def chair(B, M, x, y, face_x, m="steel"):
    """a steel chair; face_x = +1 sitter faces +x (back of the chair at -x)."""
    B.box((x, y, 1.45), (1.9, 1.9, 0.14), M[m])
    for sx in (-0.8, 0.8):
        for sy in (-0.8, 0.8):
            B.box((x + sx, y + sy, 0.7), (0.12, 0.12, 1.4), M[m])
    B.box((x - face_x * 0.92, y, 2.9), (0.12, 1.9, 1.6), M[m])
    B.box((x - face_x * 0.92, y, 3.75), (0.18, 1.95, 0.2), M[m])


# ================================================================== rooms
def interrogation(B, M, rng, OX=0.0):
    X0, X1, Y0, Y1, H = OX - 13, OX + 13, -10.0, 26.0, 11.0
    room_shell(B, M, X0, X1, Y0, Y1, H, "tile_dk", "block", band=3.2, floor="floor_conc", ceil="ceil_dk",
               holes=[("left", -6.0, 3.0, 3.6, 8.6), ("right", 6.0, 10.0, 0.0, 8.0)])
    M.setdefault("cabinet", M["steel"])
    B.box((OX, Y0 + 0.05, 3.25), (X1 - X0, 0.25, 0.14), M["trim_dk"])                    # tile cap
    for (cx, c) in ((X0 + 0.05, "x"), (X1 - 0.05, "x")):
        B.box((cx, (Y0 + Y1) / 2, 3.25), (0.25, Y1 - Y0, 0.14), M["trim_dk"])
    # the steel table (scratched), along x
    T = (OX, -2.0)
    B.box((T[0], T[1], 3.0), (6.0, 4.4, 0.16), M["steel_top"])
    B.box((T[0], T[1], 2.86), (5.6, 4.0, 0.12), M["steel"])
    for sx in (-2.6, 2.6):
        for sy in (-1.8, 1.8):
            B.box((T[0] + sx, T[1] + sy, 1.45), (0.18, 0.18, 2.9), M["steel"])
    for k in range(26):                                                                    # scratches and stains
        B.box((T[0] + rng.uniform(-2.7, 2.7), T[1] + rng.uniform(-1.9, 1.9), 3.085),
              (rng.uniform(0.3, 1.4), 0.025, 0.004), M["scratch"], yaw=rng.uniform(-30, 30))
    B.box((T[0] + 1.8, T[1] - 1.2, 3.085), (0.9, 0.9, 0.004), M["stain"])
    B.box((T[0] - 0.4, T[1] + 1.6, 3.09), (0.6, 0.6, 0.02), M["steel_dk"])                 # cuff bar ring
    chair(B, M, OX - 3.6, -2.0, 1)
    chair(B, M, OX + 3.6, -2.0, -1)
    # on the table: a case folder, a paper cup, a pen, a tape recorder
    B.box((OX + 1.6, -3.2, 3.12), (1.6, 2.0, 0.06), M["manila"], yaw=8)
    B.box((OX + 1.6, -3.2, 3.16), (1.3, 0.25, 0.02), M["paper"], yaw=8)
    B.box((OX + 1.8, -2.2, 3.13), (0.6, 0.06, 0.04), M["red_tab"], yaw=8)
    S_cup = M["cup"]
    B.cone((OX + 2.3, -0.4, 3.08), 0.28, 0.36, 0.85, S_cup, sides=14)
    B.box((OX - 1.4, -3.4, 3.25), (1.4, 0.9, 0.36), M["recorder"])
    B.box((OX - 1.7, -2.95, 3.3), (0.35, 0.02, 0.18), M["red_led"])
    # the hanging lamp: wide cone shade, chain, bright bulb; one hard light straight down
    B.cone((OX, -2.0, 8.4), 1.7, 0.4, 1.0, M["shade"], sides=20)
    B.box((OX, -2.0, 9.8), (0.08, 0.08, 2.4), M["steel_dk"])
    B.sphere((OX, -2.0, 8.35), 0.35, M["bulb"], seg=10, rings=6)
    spot((OX, -2.0, 8.2), "#e8eeff", 14000.0, size_deg=135, blend=0.6, radius=0.35)
    spot((OX, -9.0, 7.0), "#c8d4ff", 4000.0, size_deg=90, blend=0.7, radius=1.2, rot=(math.radians(60), 0, 0), shadow=False)   # soft face fill from the camera side
    dust(B, M, rng, OX, -2.0, 3.4, 8.2, 3.2, n=120)
    # one-way mirror on the left wall
    B.box((X0 + 0.02, -1.5, 6.1), (0.06, 9.0, 5.0), M["mirror"])
    for (yy, zz, ww, hh) in ((-1.5, 3.5, 9.4, 0.25), (-1.5, 8.7, 9.4, 0.25), (-6.1, 6.1, 0.25, 5.4), (3.1, 6.1, 0.25, 5.4)):
        B.box((X0 + 0.12, yy, zz), (0.25, ww, hh), M["steel"])
    # steel door on the right wall with a wire window
    B.box((X1 - 0.05, 8.0, 4.0), (0.12, 4.0, 8.0), M["door_steel"])
    B.box((X1 - 0.12, 8.0, 5.8), (0.06, 1.4, 1.6), M["wire_glass"])
    B.box((X1 - 0.2, 6.5, 3.9), (0.3, 0.25, 0.5), M["steel_dk"])
    for zz in (1.6, 6.4):
        B.box((X1 - 0.15, 9.9, zz), (0.2, 0.2, 0.7), M["steel_dk"])                          # hinges
    # wall camera in the corner, clock, vent, a light switch, sign
    B.box((X0 + 1.0, Y0 + 1.0, 10.2), (1.0, 1.0, 0.6), M["cam"], yaw=45)
    B.sphere((X0 + 1.35, Y0 + 1.35, 9.95), 0.08, M["red_led"], seg=6, rings=4)
    B.cone((OX + 8.0, Y0 + 0.35, 8.6), 0.9, 0.9, 0.2, M["clock"], sides=24, rot=90)
    B.box((OX + 8.0, Y0 + 0.5, 8.75), (0.06, 0.04, 0.6), M["steel_dk"])
    B.box((OX + 8.2, Y0 + 0.5, 8.55), (0.45, 0.04, 0.06), M["steel_dk"])
    B.box((OX - 8.0, Y0 + 0.31, 9.4), (2.4, 0.05, 1.0), M["vent"])
    for k in range(6):
        B.box((OX - 8.0, Y0 + 0.36, 9.0 + k * 0.16), (2.2, 0.04, 0.05), M["steel_dk"])
    # pipes along the ceiling, a water stain, cracks in the blocks
    for yy in (-8.6, -7.8):
        B.box((OX, yy, 10.3), (X1 - X0, 0.35, 0.35), M["pipe"])
    B.box((OX - 4.0, Y0 + 0.31, 9.6), (3.0, 0.03, 2.4), M["stain"])
    for k in range(10):
        B.box((OX + rng.uniform(-11, 11), Y0 + 0.31, rng.uniform(3.6, 10)), (rng.uniform(0.4, 1.2), 0.03, 0.05),
              M["crack"], yaw=0)
    # the far (front) wall behind the camera: a bench and a notice board, so a reverse shot is never bare
    B.box((OX, Y1 - 0.8, 1.6), (8.0, 1.2, 0.2), M["steel"])
    for (yy, c_) in ((12.0, "steel"),):
        B.box((X0 + 0.8, yy, 2.2), (1.2, 6.0, 4.4), M["cabinet"])
    wall_img("sus_rules.png", OX - 6.0, Y1 - 0.31, 6.0, 3.0, 2.2, facing="+y", strength=0.05)
    interrogation_extra(B, rng, OX, X0, X1, Y0, Y1, H)
    glow((OX, 6.0, 9.5), "#7f8fb0", 700.0, 3.0)                                            # cold fill
    glow((OX + 6.0, 10.0, 5.0), "#5a6a90", 300.0, 3.0)
    glow((X0 + 0.8, -1.5, 6.0), "#5a6a8a", 40.0, 2.0)


def office(B, M, rng, OX=90.0):
    X0, X1, Y0, Y1, H = OX - 13, OX + 13, -10.0, 14.0, 11.0
    glow((OX, -3.0, 8.5), "#ffd8a8", 600.0, 3.0)
    spot((OX, -1.0, 10.4), "#ffe2b0", 9000.0, size_deg=75, blend=0.6, radius=0.4, rot=(math.radians(-68), 0, 0))  # lamp on the board
    room_shell(B, M, X0, X1, Y0, Y1, H, "panel", "plaster_grey", band=3.2, floor="floor_wood_dk", ceil="ceil_dk",
               holes=[("left", -7.0, -1.0, 3.6, 9.2)])
    B.box((OX, Y0 + 0.05, 3.25), (X1 - X0, 0.25, 0.16), M["wood_dk"])
    rain_window(B, M, -7.0, -1.0, 3.6, 9.2, x=X0, rng=rng, blinds=True)
    # the evidence board: big cork board, wooden frame
    bx0, bx1, bz0, bz1 = OX - 8.0, OX + 8.0, 3.4, 10.0
    B.box((OX, Y0 + 0.35, (bz0 + bz1) / 2), (bx1 - bx0, 0.12, bz1 - bz0), M["cork"])
    for (cx, cz, w, h) in ((OX, bz0 - 0.1, 16.4, 0.25), (OX, bz1 + 0.1, 16.4, 0.25),
                           (bx0 - 0.1, (bz0 + bz1) / 2, 0.25, 6.8), (bx1 + 0.1, (bz0 + bz1) / 2, 0.25, 6.8)):
        B.box((cx, Y0 + 0.42, cz), (w, 0.2, h), M["wood_dk"])
    yb = Y0 + 0.43
    pins = []
    for (tex, x, z, w, h, t) in (("sus_photo_v1.png", -6.4, 8.6, 1.5, 1.85, -4), ("sus_photo_v2.png", -3.6, 8.9, 1.5, 1.85, 5),
                                 ("sus_photo_v3.png", 3.4, 8.8, 1.5, 1.85, -3), ("sus_photo_v4.png", 6.3, 8.5, 1.5, 1.85, 6),
                                 ("sus_photo_v5.png", -6.0, 5.3, 1.5, 1.85, 3), ("sus_map.png", 0.0, 6.4, 4.2, 3.2, 0),
                                 ("sus_news1.png", 5.6, 5.4, 2.2, 2.6, -5), ("sus_news2.png", -3.4, 5.0, 2.0, 2.2, 4),
                                 ("sus_note_friday.png", 2.6, 4.2, 1.2, 1.0, -8), ("sus_note_10y.png", -1.0, 9.3, 1.4, 0.9, 6),
                                 ("sus_photo_school.png", 3.0, 9.3, 1.8, 1.3, -2)):
        wall_img(tex, OX + x, yb, z, w, h, facing="-y", strength=0.06, tilt=t)
        pins.append((OX + x, z + h * 0.42))
    for (px, pz) in pins:
        B.sphere((px, yb + 0.08, pz), 0.11, M["pin"], seg=8, rings=5)
    # red string from the map (middle) to every pin, and around the victims
    def string(a, b):
        (x0, z0), (x1, z1) = a, b
        L = math.hypot(x1 - x0, z1 - z0)
        ang = math.degrees(math.atan2(z1 - z0, x1 - x0))
        ob_ = Batch("sr_string")
        B.box(((x0 + x1) / 2, yb + 0.12, (z0 + z1) / 2), (L, 0.03, 0.035), M["string"], yaw=0)
        return ang, L
    strs = []
    for i in range(len(pins)):
        for j in (5,):
            if i != j:
                strs.append((pins[i], pins[j]))
    strs += [(pins[0], pins[1]), (pins[2], pins[3]), (pins[0], pins[4]), (pins[1], pins[2])]
    for (a, b) in strs:                                                                    # rotated thin boxes
        (x0, z0), (x1, z1) = a, b
        L = math.hypot(x1 - x0, z1 - z0)
        ang = math.atan2(z1 - z0, x1 - x0)
        n = max(1, int(L / 0.25))
        for k in range(n):
            u = (k + 0.5) / n
            B.box((x0 + (x1 - x0) * u, yb + 0.13, z0 + (z1 - z0) * u), (L / n + 0.02, 0.03, 0.04), M["string"])
    # the desk, lamp, radio, files, mug, typewriter-ish clutter
    D = (OX, -3.2)
    B.box((D[0], D[1], 3.0), (9.0, 4.0, 0.24), M["wood"])
    for sx in (-4.2, 4.2):
        B.box((D[0] + sx, D[1], 1.45), (0.5, 3.8, 2.9), M["wood_dk"])
    B.box((D[0] - 3.0, D[1] + 1.95, 1.9), (2.8, 0.1, 1.6), M["wood_dk"])
    for k in range(3):
        B.box((D[0] - 3.0, D[1] + 2.02, 1.4 + k * 0.6), (0.5, 0.06, 0.08), M["brass"])
    # desk lamp (green banker's shade) with its warm pool of light
    B.box((D[0] - 3.0, D[1] - 0.6, 3.18), (1.0, 0.7, 0.12), M["brass"])
    B.box((D[0] - 3.0, D[1] - 0.6, 3.8), (0.1, 0.1, 1.2), M["brass"])
    B.box((D[0] - 2.6, D[1] - 0.4, 4.45), (1.5, 0.7, 0.4), M["lamp_green"])
    B.box((D[0] - 2.6, D[1] - 0.4, 4.22), (1.3, 0.5, 0.06), M["bulb_warm"])
    spot((D[0] - 2.6, D[1] - 0.4, 4.15), "#ffc27a", 900.0, size_deg=110, blend=0.6, radius=0.2)
    # old radio
    B.box((D[0] + 2.6, D[1] - 0.9, 3.65), (2.0, 1.0, 1.1), M["radio"])
    B.box((D[0] + 2.2, D[1] - 0.38, 3.75), (0.9, 0.04, 0.6), M["radio_grille"])
    B.box((D[0] + 3.2, D[1] - 0.38, 3.85), (0.6, 0.04, 0.25), M["radio_dial"])
    for xx in (2.95, 3.45):
        B.cone((D[0] + xx, D[1] - 0.36, 3.45), 0.11, 0.11, 0.12, M["steel_dk"], sides=10, rot=90)
    B.box((D[0] + 3.1, D[1] - 1.1, 4.7), (0.04, 0.04, 1.0), M["steel_dk"])                    # aerial
    for k in range(4):
        B.box((D[0] + 0.4 + k * 0.1, D[1] + 0.4, 3.16 + k * 0.08), (2.0, 2.6, 0.07),
              M["manila" if k % 2 == 0 else "paper"], yaw=rng.uniform(-12, 12))
    B.cone((D[0] - 0.9, D[1] + 0.8, 3.12), 0.3, 0.3, 0.75, M["mug_dk"], sides=14)
    B.box((D[0] + 1.6, D[1] + 1.2, 3.13), (1.1, 1.3, 0.04), M["paper"], yaw=20)
    # wall clock, filing cabinets, coat rack with a trench coat, a flag, a framed badge
    B.cone((OX + 10.0, Y0 + 0.35, 8.8), 0.8, 0.8, 0.2, M["clock"], sides=24, rot=90)
    for k in range(2):
        cx = X1 - 1.4
        cy = -6.0 + k * 2.6
        B.box((cx, cy, 2.6), (2.0, 2.4, 5.2), M["cabinet"])
        for j in range(4):
            B.box((cx - 1.02, cy, 0.8 + j * 1.25), (0.05, 2.0, 1.05), M["cabinet_dk"])
            B.box((cx - 1.08, cy, 1.15 + j * 1.25), (0.08, 0.6, 0.1), M["brass"])
    B.box((X1 - 1.4, -4.7, 5.35), (2.0, 5.2, 0.1), M["paper"])
    B.cone((X0 + 2.0, 8.0, 0.0), 0.6, 0.6, 0.12, M["wood_dk"], sides=12)
    B.box((X0 + 2.0, 8.0, 3.4), (0.16, 0.16, 6.8), M["wood_dk"])
    B.box((X0 + 2.3, 8.0, 4.6), (0.9, 1.5, 3.4), M["trench"])
    B.box((X0 + 2.0, 8.0, 6.9), (1.4, 1.4, 0.5), M["hat"])
    glow((OX + 4, 4.0, 9.8), "#7888a8", 700.0, 3.0)
    glow((X0 + 1.5, -4.0, 6.0), "#5f73a0", 70.0, 2.0)
    dust(B, M, rng, D[0] - 2.6, D[1] - 0.4, 3.2, 4.0, 1.4, n=60)


def hallway(B, M, rng, OX=180.0):
    X0, X1, Y0, Y1, H = OX - 7.0, OX + 7.0, -70.0, 16.0, 11.0
    room_shell(B, M, X0, X1, Y0, Y1, H, "tile_school", "plaster_green", band=3.4, floor="floor_school",
               ceil="ceil_tile")
    # lockers down both walls (Milo's spot left empty at y -2 on the left)
    for side, xw in ((-1, X0 + 1.0), (1, X1 - 1.0)):
        y = Y0 + 2.0
        k = 0
        while y < Y1 - 6.0:
            if side == -1 and abs(y - (-2.0)) < 1.2:
                y += 2.3; k += 1; continue
            col = "locker" if k % 7 != 3 else "locker_dent"
            B.box((xw, y, 3.9), (2.0, 2.2, 7.6), M[col])
            B.box((xw - side * 1.01, y, 3.9), (0.04, 2.0, 7.3), M["locker_seam"])
            for j in range(5):
                B.box((xw - side * 1.04, y, 6.7 - j * 0.22), (0.03, 1.2, 0.08), M["vent_dk"])
            B.box((xw - side * 1.05, y + 0.6, 3.6), (0.08, 0.14, 0.9), M["steel"])
            B.box((xw - side * 1.05, y, 4.3), (0.04, 0.6, 0.4), M["paper"])
            y += 2.3; k += 1
        B.box((xw, (Y0 + Y1) / 2, 7.85), (2.0, Y1 - Y0, 0.3), M["locker_seam"])
    # the empty spot frame (where the prop locker goes)
    B.box((X0 + 0.2, -2.0, 3.9), (0.3, 2.4, 7.8), M["locker_seam"])
    # MISSING posters on the lockers/walls, a school banner, notices
    for (tex, side, y, z, t) in (("sus_missing.png", -1, -8.0, 5.8, -3), ("sus_missing.png", 1, -4.5, 5.6, 4),
                                 ("sus_missing.png", 1, -16.0, 5.9, -2), ("sus_missing.png", -1, -22.0, 5.7, 5),
                                 ("sus_notice.png", -1, 6.0, 5.6, 2)):
        if side == -1:
            wall_img(tex, X0 + 2.06, y, z, 1.6, 2.0, facing="+x", strength=0.08, tilt=t)
        else:
            wall_img(tex, X1 - 2.06, y, z, 1.6, 2.0, facing="-x", strength=0.08, tilt=t)
    wall_img("sus_banner.png", OX, Y0 + 0.32, 9.2, 9.0, 1.6, facing="-y", strength=0.1)
    # high windows with rain over the lockers, flickering ceiling lights, exit sign, trophy case at the end
    for yy in range(-60, 8, 12):
        B.box((X0 + 0.32, yy, 9.6), (0.05, 5.0, 1.6), M["glass"])
        B.box((X1 - 0.32, yy, 9.6), (0.05, 5.0, 1.6), M["glass"])
        for k in range(12):
            B.box((X0 + 0.36, yy + rng.uniform(-2.4, 2.4), 9.6 + rng.uniform(-0.6, 0.6)), (0.02, 0.04, 0.5), M["streak"])
            B.box((X1 - 0.36, yy + rng.uniform(-2.4, 2.4), 9.6 + rng.uniform(-0.6, 0.6)), (0.02, 0.04, 0.5), M["streak"])
    for i, yy in enumerate(range(-62, 14, 9)):
        flick = i in (2, 5)
        B.box((OX, yy, H - 0.12), (2.0, 5.0, 0.2), M["tube_off" if (i % 3 == 1) else "tube"])
        if i % 3 != 1:
            g = glow((OX, yy, H - 1.2), "#cfe0e8", 1500.0 if not flick else 0.0, 1.2, shadow=False)
            if flick:
                _cycle_energy(g.data, [(0, 520.0), (5, 60.0), (7, 520.0), (31, 0.0), (33, 520.0), (47, 520.0)])
    B.box((OX, Y0 + 0.4, 10.3), (2.4, 0.3, 0.8), M["exit"])
    B.box((OX, Y0 + 0.7, 3.5), (8.0, 1.6, 7.0), M["wood_dk"])                               # trophy case at the end
    B.box((OX, Y0 + 1.52, 3.8), (7.6, 0.05, 6.0), M["glass"])
    for k in range(6):
        B.cone((OX - 3 + k * 1.2, Y0 + 0.9, 2.4 + (k % 2) * 2.2), 0.3, 0.12, 1.0, M["brass"], sides=10)
    for k in range(8):                                                                       # puddle by the door
        B.box((OX + rng.uniform(-5, 5), rng.uniform(-60, 10), 0.012), (rng.uniform(1.0, 2.6), rng.uniform(0.8, 2.0),
              0.01), M["puddle"])
    hallway_extra(B, rng, OX, X0, X1, Y0, Y1, H)
    glow((OX, 8.0, 7.0), "#6a7c94", 500.0, 3.0)


def bedroom(B, M, rng, OX=270.0):
    X0, X1, Y0, Y1, H = OX - 11, OX + 11, -9.0, 15.0, 10.0
    room_shell(B, M, X0, X1, Y0, Y1, H, "wainscot", "wallpaper", band=3.0, floor="floor_wood", ceil="ceil",
               holes=[("back", OX - 3.5, OX + 3.5, 3.8, 8.6)])
    rain_window(B, M, OX - 3.5, OX + 3.5, 3.8, 8.6, y=Y0, rng=rng, outside="night_out_lit")
    # desk under the window, the lamp, pencils, a stack of books
    B.box((OX, -6.2, 3.0), (7.0, 3.4, 0.2), M["wood"])
    for sx in (-3.2, 3.2):
        B.box((OX + sx, -6.2, 1.45), (0.4, 3.2, 2.9), M["wood_dk"])
    B.box((OX + 2.6, -7.2, 3.15), (0.9, 0.7, 0.1), M["steel_dk"])
    B.box((OX + 2.6, -7.2, 3.9), (0.08, 0.08, 1.4), M["steel_dk"])
    B.cone((OX + 2.2, -6.9, 4.4), 0.7, 0.3, 0.6, M["lamp_shade_r"], sides=16)
    spot((OX + 2.2, -6.9, 4.3), "#ffc78a", 700.0, size_deg=110, blend=0.6, radius=0.2)
    for k in range(4):
        B.box((OX - 2.6, -7.0, 3.2 + k * 0.32), (1.6, 2.0, 0.3), M["book%d" % (k % 3)], yaw=rng.uniform(-8, 8))
    B.cone((OX - 1.2, -7.4, 3.1), 0.25, 0.25, 0.7, M["cup"], sides=12)
    # the bed with the noob quilt, along the right wall
    B.box((X1 - 3.2, 4.0, 0.8), (5.4, 9.0, 1.6), M["wood_dk"])
    B.box((X1 - 3.2, 4.0, 1.9), (5.2, 8.8, 0.6), M["sheet"])
    B.box((X1 - 3.2, 4.8, 2.25), (5.3, 7.0, 0.3), M["quilt"])
    for (dx, dy, c) in ((-1.2, 3.0, "q_yel"), (1.2, 3.0, "q_red"), (-1.2, 6.0, "q_blu"), (1.2, 6.0, "q_yel")):
        B.box((X1 - 3.2 + dx, 4.8 + dy - 3.0, 2.42), (2.0, 2.4, 0.04), M[c])
    B.box((X1 - 3.2, 0.2, 2.4), (4.0, 1.6, 0.7), M["sheet"])
    B.box((X1 - 3.2, -0.6, 2.9), (5.4, 0.4, 2.8), M["wood_dk"])
    # the OLD STUFF box on the floor, open, papers spilling out
    B.box((OX - 6.0, -2.0, 0.9), (3.2, 2.6, 1.8), M["cardboard"])
    B.box((OX - 6.0, -3.35, 2.0), (3.2, 0.1, 1.2), M["cardboard"], yaw=0)
    wall_img("sus_oldstuff.png", OX - 6.0, -3.32, 1.0, 2.2, 0.8, strength=0.05)
    for k in range(5):
        B.box((OX - 6.0 + rng.uniform(-2.5, 2.5), -2.0 + rng.uniform(-2.5, 2.5), 0.02), (1.0, 1.3, 0.02), M["paper"],
              yaw=rng.uniform(0, 90))
    # posters, a shelf with toys, a rug, dirty clothes
    wall_img("sus_poster1.png", X0 + 0.32, -2.0, 6.0, 2.4, 3.2, facing="+x", strength=0.05)
    wall_img("sus_poster2.png", OX - 7.0, Y0 + 0.32, 6.4, 2.2, 2.8, facing="-y", strength=0.05)
    B.box((OX + 7.0, Y0 + 0.8, 6.0), (5.0, 1.2, 0.2), M["wood"])
    for k in range(5):
        B.box((OX + 5.0 + k * 1.0, Y0 + 0.8, 6.5), (0.6, 0.6, 0.8), M["toy%d" % (k % 3)])
    B.cone((OX, 2.0, 0.0), 4.0, 4.0, 0.05, M["rug"], sides=24)
    B.box((OX - 2.0, 4.0, 0.15), (1.6, 1.2, 0.3), M["q_red"], yaw=30)
    glow((OX, 4.0, 9.0), "#4a5a80", 380.0, 3.0)
    dust(B, M, rng, OX + 2.2, -6.9, 3.2, 4.2, 1.4, n=50)


def kitchen(B, M, rng, OX=360.0):
    X0, X1, Y0, Y1, H = OX - 13, OX + 13, -10.0, 14.0, 10.5
    room_shell(B, M, X0, X1, Y0, Y1, H, "tile_kitchen", "plaster_warm", band=3.6, floor="floor_check", ceil="ceil",
               holes=[("back", OX + 3.0, OX + 9.0, 5.0, 9.0)])
    rain_window(B, M, OX + 3.0, OX + 9.0, 5.0, 9.0, y=Y0, rng=rng)
    # counter + cabinets along the back wall, sink under the window, stove, upper cabinets
    B.box((OX + 2.0, Y0 + 1.3, 1.6), (20.0, 2.6, 3.2), M["cabinet_k"])
    B.box((OX + 2.0, Y0 + 1.3, 3.3), (20.4, 2.8, 0.2), M["counter"])
    for k in range(9):
        B.box((OX - 7.0 + k * 2.2, Y0 + 2.62, 1.6), (2.0, 0.05, 2.8), M["cabinet_k2"])
        B.box((OX - 6.4 + k * 2.2, Y0 + 2.68, 2.6), (0.08, 0.08, 0.5), M["steel"])
    B.box((OX + 6.0, Y0 + 1.3, 3.33), (3.0, 1.8, 0.12), M["steel"])                          # sink
    B.box((OX + 6.0, Y0 + 0.6, 4.0), (0.15, 0.15, 1.3), M["steel"])
    B.box((OX - 4.0, Y0 + 1.3, 3.45), (3.0, 2.2, 0.12), M["stove"])
    for (dx, dy) in ((-0.7, -0.5), (0.7, -0.5), (-0.7, 0.5), (0.7, 0.5)):
        B.cone((OX - 4.0 + dx, Y0 + 1.3 + dy, 3.5), 0.4, 0.4, 0.04, M["steel_dk"], sides=14)
    B.box((OX - 4.0, Y0 + 1.9, 4.4), (1.2, 0.9, 1.4), M["kettle"])
    for k in range(4):
        B.box((OX - 8.0 + k * 3.0, Y0 + 0.9, 7.6), (2.8, 1.8, 2.6), M["cabinet_k"])
    # fridge with magnets and a family photo, a calendar
    B.box((X1 - 1.8, Y0 + 1.6, 4.0), (3.2, 3.0, 8.0), M["fridge"])
    B.box((X1 - 3.42, Y0 + 1.6, 5.3), (0.05, 2.8, 0.06), M["steel_dk"])
    wall_img("sus_family.png", X1 - 1.8, Y0 + 3.12, 6.5, 1.4, 1.1, facing="-y", strength=0.05)
    wall_img("sus_calendar.png", OX - 10.5, Y0 + 0.32, 6.6, 1.8, 2.2, facing="-y", strength=0.05)
    # the table with Dad's chair and his coffee
    B.box((OX + 2.0, -3.0, 3.0), (5.6, 4.0, 0.2), M["wood"])
    for sx in (-2.5, 2.5):
        for sy in (-1.7, 1.7):
            B.box((OX + 2.0 + sx, -3.0 + sy, 1.45), (0.25, 0.25, 2.9), M["wood_dk"])
    B.box((OX + 2.0, -3.0, 3.12), (3.0, 1.2, 0.03), M["placemat"])
    B.box((OX + 3.2, -2.6, 3.13), (1.8, 1.2, 0.04), M["paper"], yaw=12)                   # newspaper
    # stairs coming down on the left
    for k in range(12):
        B.box((X0 + 3.0, 2.0 - k * 1.1 - 0.55, 0.42 + k * 0.84), (5.0, 1.1, 0.84 + k * 0.0), M["wood"])
        B.box((X0 + 3.0, 2.0 - k * 1.1 - 0.55, k * 0.42), (5.0, 1.1, max(0.05, k * 0.84)), M["wood_dk"])
    B.box((X0 + 5.6, -4.0, 5.5), (0.15, 13.0, 0.15), M["wood_dk"])
    for k in range(0, 12, 2):
        B.box((X0 + 5.6, 2.0 - k * 1.1, 1.6 + k * 0.84), (0.1, 0.1, 2.2), M["wood_dk"])
    # hanging lamp over the table
    B.cone((OX + 2.0, -3.0, 7.6), 1.2, 0.3, 0.7, M["shade_k"], sides=18)
    B.box((OX + 2.0, -3.0, 9.0), (0.06, 0.06, 2.6), M["steel_dk"])
    spot((OX + 2.0, -3.0, 7.5), "#ffd29a", 3800.0, size_deg=100, blend=0.55, radius=0.3)
    glow((OX - 6.0, 6.0, 9.0), "#5c6c90", 450.0, 3.0)


def living(B, M, rng, OX=450.0):
    X0, X1, Y0, Y1, H = OX - 12, OX + 12, -10.0, 14.0, 10.5
    room_shell(B, M, X0, X1, Y0, Y1, H, "wainscot", "wallpaper2", band=3.0, floor="floor_wood", ceil="ceil",
               holes=[("back", OX - 6.0, OX + 6.0, 2.2, 9.5), ("right", -2.0, 2.5, 0.0, 7.8)])
    # the front window: frame, mullions, rain on the glass
    w0, w1, z0, z1 = OX - 6.0, OX + 6.0, 2.2, 9.5
    B.box((OX, Y0 + 0.02, (z0 + z1) / 2), (w1 - w0, 0.05, z1 - z0), M["glass_clear"])
    for (bx, bz, bw, bh) in ((OX, z0 - 0.15, 12.6, 0.3), (OX, z1 + 0.15, 12.6, 0.3), (w0 - 0.15, (z0 + z1) / 2, 0.3, 7.9),
                             (w1 + 0.15, (z0 + z1) / 2, 0.3, 7.9), (OX - 2.0, (z0 + z1) / 2, 0.16, 7.3),
                             (OX + 2.0, (z0 + z1) / 2, 0.16, 7.3), (OX, 6.0, 12.0, 0.16)):
        B.box((bx, Y0 + 0.1, bz), (bw, 0.3, bh), M["frame"])
    B.box((OX, Y0 + 0.5, z0 - 0.35), (13.0, 1.0, 0.2), M["frame"])
    for k in range(110):
        B.box((rng.uniform(w0 + 0.1, w1 - 0.1), Y0 + 0.06, rng.uniform(z0 + 0.3, z1 - 0.2)),
              (0.04, 0.02, rng.uniform(0.3, 1.3)), M["streak"])
    for k in range(160):
        B.box((rng.uniform(w0, w1), Y0 + 0.06, rng.uniform(z0, z1)), (0.07, 0.02, 0.07), M["streak"])
    # heavy curtains on both sides, a rod
    for sx in (-1, 1):
        for j in range(5):
            B.box((OX + sx * (6.9 + j * 0.3), Y0 + 0.9, 5.4), (0.32, 0.4 + (j % 2) * 0.2, 9.6), M["curtain"])
    B.box((OX, Y0 + 0.9, 10.0), (17.0, 0.12, 0.12), M["brass"])
    # couch, side lamp (the only warm light), coffee table, TV glow off, picture frames
    B.box((OX - 3.0, 6.5, 0.9), (9.0, 3.4, 1.8), M["couch"])
    B.box((OX - 3.0, 8.0, 2.6), (9.0, 0.8, 2.2), M["couch"])
    for sx in (-4.4, 4.4):
        B.box((OX - 3.0 + sx, 6.5, 2.1), (0.8, 3.4, 1.0), M["couch"])
    B.box((OX - 3.0, 2.5, 1.3), (5.0, 2.4, 0.16), M["wood"])
    B.box((X0 + 1.4, 7.5, 1.4), (1.6, 1.6, 2.8), M["wood_dk"])
    B.cone((X0 + 1.4, 7.5, 3.0), 0.8, 0.5, 1.2, M["lamp_shade"], sides=16)
    glow((X0 + 1.4, 7.5, 3.6), "#ffbf7a", 220.0, 0.4)
    for k in range(3):
        wall_img("sus_frame%d.png" % (k % 2), X0 + 0.32, -4.0 + k * 3.0, 6.5 + (k % 2) * 0.6, 1.8, 1.4, facing="+x",
                 strength=0.04)
    # the front door on the right wall, the doorbell chime box, a coat on a hook, wet boots
    B.box((X1 + 0.1, 0.25, 3.9), (0.15, 4.5, 7.8), M["door_wood"])
    B.box((X1 - 0.1, -1.5, 3.8), (0.2, 0.3, 0.3), M["brass"])
    B.box((X1 - 0.12, 4.5, 8.0), (0.2, 1.0, 0.6), M["chime"])
    B.box((X1 - 0.6, 3.6, 0.3), (0.7, 1.2, 0.6), M["boots"])
    # OUTSIDE the window: the front yard in the rain, the path, a picket fence, the streetlight
    yard = Batch("sr_yard")
    plane("sr_lawn_out", OX - 60, -90, OX + 60, Y0 - 0.7, 0.0, M["lawn_wet"])
    yard.box((OX, -30.0, 0.05), (3.4, 40.0, 0.1), M["path_wet"])
    for k in range(-14, 15):
        yard.box((OX + k * 1.4, -33.0, 1.6), (0.5, 0.25, 3.2), M["fence"])
    yard.box((OX, -33.0, 2.5), (40.0, 0.2, 0.3), M["fence"])
    yard.box((OX, -33.0, 1.0), (40.0, 0.2, 0.3), M["fence"])
    yard.box((OX + 6.0, -27.0, 7.5), (0.4, 0.4, 15.0), M["steel_dk"])                          # streetlight
    yard.box((OX + 5.0, -27.0, 15.0), (2.4, 0.4, 0.3), M["steel_dk"])
    yard.box((OX + 4.0, -27.0, 14.7), (1.2, 0.9, 0.4), M["lamp_on"])
    spot((OX + 4.0, -27.0, 14.5), "#ffd6a0", 30000.0, size_deg=80, blend=0.5, radius=0.5)
    spot((OX, -9.0, 6.5), "#ffcf98", 2600.0, size_deg=40, blend=0.7, radius=0.8, rot=(math.radians(-80), 0, 0))  # window light on the visitor
    for k in range(22):
        yard.box((OX + rng.uniform(-14, 14), rng.uniform(-40, -14), 0.02), (rng.uniform(0.6, 2.0), rng.uniform(0.4, 1.4),
                 0.01), M["puddle"])
    for k in range(12):
        a = rng.uniform(-40, 40)
        yard.cone((OX + a, rng.uniform(-70, -45), 0), 3.0, 0.0, 14.0, M["pine"], sides=7)
    yard.box((OX, -90, 20), (200, 1, 40), M["night_out"])
    for k in range(5):                                                                        # houses across the street
        yard.box((OX - 40 + k * 20, -62, 5), (14, 8, 10), M["house_far"])
        yard.box((OX - 40 + k * 20, -57.9, 4.5), (2.0, 0.1, 2.0), M["win_far"])
    yard_extra(yard, rng, OX)                                     # user 2026-12-28: more detail outside the house
    yard.build(shadows=False)
    Br = Batch("sr_rain")
    for k in range(900):
        Br.box((OX + rng.uniform(-16, 16), rng.uniform(-40, -11), rng.uniform(0, 30)), (0.03, 0.03, rng.uniform(0.8, 1.4)),
               M["rainm"])
    obs = Br.build(shadows=False)
    piv = bpy.data.objects.new("sr_rain_p", None)
    bpy.context.scene.collection.objects.link(piv)
    for ob in obs:
        ob.parent = piv
        c = ob.copy(); c.location = (0, 0, 30.0)
        bpy.context.scene.collection.objects.link(c); c.parent = piv
    for f, v in ((0, (0.0, 0.0, 0.0)), (14, (0.5, 0.0, -30.0))):
        piv.location = v
        piv.keyframe_insert("location", frame=f)
    act = piv.animation_data.action
    try:
        curves = act.fcurves
    except AttributeError:
        curves = [c for l in act.layers for s_ in l.strips for cb in s_.channelbags for c in cb.fcurves]
    for fc in curves:
        fc.modifiers.new("CYCLES")
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    glow((OX, -22.0, 6.0), "#6f86b8", 600.0, 4.0)
    glow((OX, 4.0, 9.0), "#4a5a80", 300.0, 3.0)


def build(rng, lk):
    LIGHTS.clear()
    N = _noise_mat
    M = dict(
        block=S._brick_mat("sr_block", "#8f949a", "#858a90", "#b3b7bb", scale=0.5),
        tile_dk=S._brick_mat("sr_tile_dk", "#25282d", "#1d2025", "#3a3e44", scale=0.75),
        trim_dk=mat("sr_trim_dk", "#16181c", 0.5),
        floor_conc=N("sr_floor_conc", "#3c3f44", "#4c5056", scale=40, rough=0.55, speck="#26282c", bump=0.5, detail=8),
        ceil_dk=N("sr_ceil_dk", "#4a4d52", "#5a5e63", scale=30, rough=0.9, bump=0.3),
        ceil=N("sr_ceil", "#8a8a86", "#9a9a95", scale=30, rough=0.9, bump=0.2),
        ceil_tile=S._brick_mat("sr_ceil_tile", "#a7aaa4", "#9fa29c", "#6a6d68", scale=0.4),
        steel=mat("sr_steel", "#6b7279", 0.38, spec=0.6), steel_dk=mat("sr_steel_dk", "#2c3036", 0.4, spec=0.5),
        steel_top=N("sr_steel_top", "#7a8188", "#8b9298", scale=60, rough=0.3, speck="#5a6066", bump=0.25, detail=8),
        scratch=mat("sr_scratch", "#a9b0b6", 0.3), stain=N("sr_stain", "#3a3222", "#4a4030", scale=20, rough=0.7),
        manila=mat("sr_manila", "#c9a868", 0.8), paper=N("sr_paper", "#e8e4d8", "#d8d2c2", scale=80, rough=0.85),
        red_tab=mat("sr_red_tab", "#b91c1c", 0.6), cup=mat("sr_cup", "#ece6da", 0.7),
        recorder=mat("sr_recorder", "#1e2126", 0.45), red_led=emit_mat("sr_red_led", "#ff2020", 6.0),
        shade=mat("sr_shade", "#2a3238", 0.4, spec=0.6), bulb=emit_mat("sr_bulb", "#f4f7ff", 30.0),
        dust=emit_mat("sr_dust", "#c8d0e0", 0.3),
        mirror=mat("sr_mirror", "#0a0e12", 0.04, spec=1.0), door_steel=N("sr_door_steel", "#4a5258", "#58616a", scale=40, rough=0.5, bump=0.3),
        wire_glass=mat("sr_wire_glass", "#2a3a40", 0.1, emit=0.15), cam=mat("sr_cam", "#d4d8de", 0.35),
        clock=mat("sr_clock", "#e8e6e0", 0.5), vent=mat("sr_vent", "#3a3f45", 0.5),
        pipe=mat("sr_pipe", "#4a4f54", 0.45, spec=0.5), crack=mat("sr_crack", "#3e4246", 0.9),
        panel=S._brick_mat("sr_panel", "#3a2a20", "#33251c", "#22180f", scale=0.3),
        plaster_grey=N("sr_plaster_grey", "#6a6e72", "#7a7e82", scale=24, rough=0.95, speck="#55595d", bump=0.5, detail=6),
        floor_wood_dk=N("sr_floor_wood_dk", "#3a2a1e", "#4a3626", scale=6, rough=0.6, bump=0.4),
        wood=N("sr_wood", "#5e4028", "#70502f", scale=8, rough=0.55, bump=0.4),
        wood_dk=N("sr_wood_dk", "#2e2018", "#3a2a1e", scale=8, rough=0.6, bump=0.4),
        cork=N("sr_cork", "#9a7448", "#b48a58", scale=120, rough=0.95, speck="#6a4a2a", bump=0.9, detail=8),
        pin=mat("sr_pin", "#d01818", 0.3), string=mat("sr_string", "#c01010", 0.6, emit=0.25),
        brass=mat("sr_brass", "#b58a3a", 0.3, spec=0.7), lamp_green=mat("sr_lamp_green", "#1f5a3a", 0.25, spec=0.7),
        bulb_warm=emit_mat("sr_bulb_warm", "#ffd8a0", 12.0), radio=N("sr_radio", "#5a3a22", "#6a4528", scale=10, rough=0.5),
        radio_grille=mat("sr_radio_grille", "#c8b48a", 0.8), radio_dial=emit_mat("sr_radio_dial", "#ffb84a", 2.0),
        mug_dk=mat("sr_mug_dk", "#2a3a50", 0.5),
        cabinet=mat("sr_cabinet", "#59616a", 0.45, spec=0.5), cabinet_dk=mat("sr_cabinet_dk", "#4a525a", 0.45),
        trench=N("sr_trench", "#7a6648", "#8a7452", scale=20, rough=0.9, bump=0.4), hat=mat("sr_hat", "#2a2622", 0.7),
        glass=mat("sr_glass", "#0c1a26", 0.05, spec=1.0), glass_clear=mat("sr_glass_clear", "#1a2a38", 0.02, spec=0.9),
        frame=mat("sr_frame", "#d8d4ca", 0.6), streak=mat("sr_streak", "#c8d8ec", 0.02, emit=0.35, spec=1.0),
        blind=mat("sr_blind", "#c8c2b2", 0.7), night_out=emit_mat("sr_night_out", "#0e1626", 1.0),
        night_out_lit=emit_mat("sr_night_out_lit", "#1a2a44", 1.0),
        tile_school=S._brick_mat("sr_tile_school", "#5c7064", "#53675b", "#2e3a34", scale=0.9),
        plaster_green=N("sr_plaster_green", "#8a968c", "#98a49a", scale=24, rough=0.95, speck="#6a766c", bump=0.4, detail=6),
        floor_school=S._brick_mat("sr_floor_school", "#6e726c", "#9a9c94", "#4a4c48", scale=0.55),
        locker=N("sr_locker", "#3e5664", "#46606e", scale=50, rough=0.45, speck="#2a3a44", bump=0.3, detail=6),
        locker_dent=N("sr_locker_dent", "#3a4e5a", "#4a6270", scale=12, rough=0.5, speck="#22303a", bump=1.2, detail=8),
        locker_seam=mat("sr_locker_seam", "#1c262e", 0.6), vent_dk=mat("sr_vent_dk", "#121a20", 0.6),
        tube=emit_mat("sr_tube", "#e4f0f4", 6.0), tube_off=mat("sr_tube_off", "#8a9094", 0.4),
        exit=emit_mat("sr_exit", "#30ff60", 3.0), puddle=mat("sr_puddle", "#0a0e14", 0.02, spec=1.0),
        wainscot=S._brick_mat("sr_wainscot", "#4a3a30", "#45362c", "#2a201a", scale=0.35),
        wallpaper=N("sr_wallpaper", "#3e4a5a", "#485466", scale=40, rough=0.9, speck="#2e3846", bump=0.2, detail=6),
        wallpaper2=N("sr_wallpaper2", "#5a4e44", "#665a4e", scale=40, rough=0.9, speck="#463a32", bump=0.2, detail=6),
        floor_wood=N("sr_floor_wood", "#4a3424", "#5a4030", scale=6, rough=0.5, bump=0.4),
        lamp_shade_r=mat("sr_lamp_shade_r", "#8a2a1e", 0.6, emit=0.3), lamp_shade=mat("sr_lamp_shade", "#e8d8b8", 0.8, emit=0.9),
        book0=mat("sr_book0", "#7a2a1e", 0.7), book1=mat("sr_book1", "#1e3a6a", 0.7), book2=mat("sr_book2", "#2a5a3a", 0.7),
        sheet=mat("sr_sheet", "#c8ccd4", 0.9), quilt=mat("sr_quilt", "#3a4a8a", 0.9),
        q_yel=mat("sr_q_yel", "#d8b030", 0.9), q_red=mat("sr_q_red", "#b8302a", 0.9), q_blu=mat("sr_q_blu", "#2a5ab0", 0.9),
        cardboard=N("sr_cardboard", "#8a6a44", "#9a7a50", scale=30, rough=0.95, bump=0.4),
        toy0=mat("sr_toy0", "#d8b030", 0.5), toy1=mat("sr_toy1", "#b8302a", 0.5), toy2=mat("sr_toy2", "#2a5ab0", 0.5),
        rug=N("sr_rug", "#4a2a2a", "#5a3434", scale=30, rough=0.95, bump=0.5),
        tile_kitchen=S._brick_mat("sr_tile_kitchen", "#c8c4b8", "#bcb8ac", "#8a867c", scale=1.4),
        plaster_warm=N("sr_plaster_warm", "#7a6e5e", "#867a6a", scale=24, rough=0.95, speck="#5e5446", bump=0.3, detail=6),
        floor_check=S._brick_mat("sr_floor_check", "#2a2c30", "#c8c4b8", "#2a2c30", scale=0.45),
        cabinet_k=N("sr_cabinet_k", "#4a5a52", "#52645a", scale=10, rough=0.6, bump=0.3), cabinet_k2=mat("sr_cabinet_k2", "#56685e", 0.55),
        counter=N("sr_counter", "#3a3a3c", "#4a4a4e", scale=60, rough=0.35, speck="#222224", bump=0.2, detail=8),
        stove=mat("sr_stove", "#d8d8d4", 0.4), kettle=mat("sr_kettle", "#8a2a1e", 0.35, spec=0.7),
        fridge=mat("sr_fridge", "#c8ccc8", 0.35, spec=0.6), placemat=mat("sr_placemat", "#6a2a22", 0.9),
        shade_k=mat("sr_shade_k", "#c8a060", 0.5, emit=0.6),
        curtain=N("sr_curtain", "#4a1e22", "#5a262a", scale=8, rough=0.95, bump=0.6),
        couch=N("sr_couch", "#4a4038", "#564a40", scale=20, rough=0.95, bump=0.5),
        door_wood=N("sr_door_wood", "#4a2a1a", "#5a3420", scale=6, rough=0.6, bump=0.4),
        chime=mat("sr_chime", "#d8d0b8", 0.5), boots=mat("sr_boots", "#2a1e16", 0.6),
        lawn_wet=N("sr_lawn_wet", "#1e3022", "#2a3e2c", scale=60, rough=0.4, speck="#142016", bump=0.6, detail=8),
        path_wet=N("sr_path_wet", "#4a4e54", "#5a5e64", scale=30, rough=0.15, bump=0.3),
        fence=mat("sr_fence", "#b8bcbc", 0.6), lamp_on=emit_mat("sr_lamp_on", "#ffd6a0", 14.0),
        pine=N("sr_pine", "#0e1c16", "#16261c", scale=40, rough=0.9), house_far=mat("sr_house_far", "#1a2230", 0.9),
        win_far=emit_mat("sr_win_far", "#ffc070", 2.0), rainm=emit_mat("sr_rainm", "#b8c8e0", 0.6, alpha=0.28),
        steel_chair=mat("sr_steel_chair", "#5a6168", 0.4),
    )
    M["mirror"]["no_haze"] = True
    B = Batch("sr_room")
    global M_
    M_ = M
    interrogation(B, M, rng, 0.0)
    office(B, M, rng, 90.0)
    hallway(B, M, rng, 180.0)
    bedroom(B, M, rng, 270.0)
    kitchen(B, M, rng, 360.0)
    living(B, M, rng, 450.0)
    B.build()
    for ob in bpy.data.objects:
        if ob.type == "LIGHT" and ob.data.type == "POINT":
            try:
                ob.data.use_shadow = False
            except AttributeError:
                pass


def interrogation_extra(B, rng, OX, X0, X1, Y0, Y1, H):
    """user 2026-12-28 "Add detail to the interrogation scene": a lived-in police room around the steel table."""
    m = dict(
        cork=_noise_mat("sri_cork", "#6b4a2c", "#86603a", scale=30, rough=0.9),
        box=_noise_mat("sri_box", "#8a6a44", "#7a5c3a", scale=12, rough=0.9),
        wood=_noise_mat("sri_wood", "#4a3424", "#3a281c", scale=8, rough=0.7),
        green=mat("sri_green", "#3c4a3a", 0.5), beige=mat("sri_beige", "#a39a86", 0.6),
        black=mat("sri_black", "#121316", 0.4), glass=mat("sri_glass", "#9fb6c8", 0.05, spec=1.0),
        water=mat("sri_water", "#3d6f9a", 0.05, spec=1.0), white=mat("sri_white", "#d6d6cf", 0.6),
        coffee=mat("sri_coffee", "#2a1a10", 0.1, spec=0.8), tape=mat("sri_tape", "#e0b62a", 0.5),
        bag=mat("sri_bag", "#cfd6dc", 0.15, spec=0.7), red=mat("sri_red", "#8a1e1e", 0.5),
        paint=mat("sri_paint", "#6d7278", 0.8), led_g=emit_mat("sri_led_g", "#40ff70", 4.0),
        tube=emit_mat("sri_tube", "#dfe8f0", 6.0), tube_off=mat("sri_tube_off", "#b8bec4", 0.3),
        floor_mark=mat("sri_floor_mark", "#b49a2a", 0.6), puddle=mat("sri_puddle", "#1a1d22", 0.03, spec=1.0),
    )
    by = Y1 - 0.5                                                   # the back wall the two-shot looks at
    # back wall: evidence shelving with labelled boxes, a filing cabinet, a water cooler, a wall phone
    for zz in (0.25, 2.6, 4.95, 7.3):
        B.box((OX - 6.5, by - 0.9, zz), (6.0, 1.8, 0.12), m["paint"] if zz > 0.3 else M_["steel_dk"])
    for sx in (-9.4, -3.6):
        B.box((OX + sx, by - 0.9, 3.9), (0.15, 1.8, 7.8), M_["steel_dk"])
    for zz in (0.31, 2.66, 5.01):
        x = OX - 9.0
        while x < OX - 4.2:
            w = rng.uniform(0.9, 1.5)
            h = rng.uniform(1.0, 1.9)
            B.box((x + w / 2, by - 0.9 + rng.uniform(-0.2, 0.2), zz + h / 2), (w, 1.4, h), m["box"], yaw=rng.uniform(-4, 4))
            B.box((x + w / 2, by - 1.62, zz + h * 0.6), (w * 0.6, 0.02, 0.32), m["white"])          # case labels
            x += w + 0.08
    for k_ in range(3):
        B.box((OX - 1.5, by - 1.1, 1.0 + k_ * 1.7), (2.2, 2.2, 1.6), m["green"])                    # cabinet drawers
        B.box((OX - 1.5, by - 2.22, 1.3 + k_ * 1.7), (0.7, 0.06, 0.12), M_["steel"])
    B.box((OX - 1.5, by - 2.23, 5.3), (0.5, 0.02, 0.3), m["white"])
    B.box((OX - 1.5, by - 1.1, 5.2), (1.3, 0.7, 0.9), m["box"], yaw=6)                             # box on top
    B.box((OX + 3.0, by - 0.8, 1.4), (1.3, 1.3, 2.8), m["white"])                                    # water cooler
    B.cone((OX + 3.0, by - 0.8, 2.8), 0.55, 0.55, 1.8, m["water"], sides=14)
    B.box((OX + 3.0, by - 1.47, 2.0), (0.2, 0.06, 0.2), M_["steel_dk"])
    B.box((OX + 6.5, by - 0.05, 5.6), (0.8, 0.25, 1.3), m["beige"])                                  # wall phone
    B.box((OX + 6.5, by - 0.3, 5.8), (0.25, 0.25, 1.1), m["black"])
    B.box((OX + 6.5, by - 0.2, 4.4), (0.03, 0.03, 1.4), m["black"])
    # a cork board of wanted / missing notices by the door, a calendar
    B.box((OX + 9.5, by - 0.06, 6.2), (3.6, 0.12, 2.6), m["cork"])
    for k_ in range(6):
        B.box((OX + 8.2 + (k_ % 3) * 1.2, by - 0.14, 5.6 + (k_ // 3) * 1.2), (0.9, 0.02, 1.0), m["white"],
              yaw=rng.uniform(-6, 6))
    wall_img("sus_missing.png", OX + 6.4, by - 0.08, 8.5, 1.4, 1.8, facing="+y", strength=0.05)
    wall_img("sus_calendar.png", OX - 10.2, by - 0.08, 8.6, 1.4, 1.8, facing="+y", strength=0.05)
    # a side table with a coffee maker, mugs and a box of files on the floor
    B.box((OX + 8.5, 14.0, 2.6), (3.2, 2.0, 0.14), m["wood"])
    for sx in (-1.4, 1.4):
        for sy in (-0.8, 0.8):
            B.box((OX + 8.5 + sx, 14.0 + sy, 1.3), (0.12, 0.12, 2.6), M_["steel_dk"])
    B.box((OX + 8.0, 14.0, 3.4), (0.9, 0.9, 1.5), m["black"])
    B.cone((OX + 8.0, 13.7, 2.68), 0.32, 0.36, 0.6, m["glass"], sides=12)
    B.cone((OX + 8.0, 13.7, 2.7), 0.3, 0.3, 0.3, m["coffee"], sides=12)
    B.sphere((OX + 7.75, 13.55, 3.9), 0.05, m["led_g"], seg=6, rings=4)
    for (dx, dy) in ((0.9, -0.3), (1.4, 0.3)):
        B.cone((OX + 8.5 + dx, 14.0 + dy, 2.68), 0.18, 0.2, 0.42, m["white"], sides=10)
    B.box((OX + 7.0, 16.5, 0.6), (1.8, 1.4, 1.2), m["box"], yaw=-12)
    B.box((OX + 7.0, 16.5, 1.24), (1.5, 1.1, 0.1), m["white"], yaw=-14)
    # on the steel table: an evidence bag with tape, a notepad and pen, a desk fan on the floor nearby
    B.box((OX - 0.4, -0.6, 3.11), (1.1, 0.8, 0.03), m["bag"], yaw=-14)
    B.box((OX - 0.4, -0.6, 3.13), (1.1, 0.12, 0.01), m["red"], yaw=-14)
    B.box((OX + 0.9, -3.7, 3.11), (0.9, 1.2, 0.04), m["white"], yaw=-20)
    for r in range(5):
        B.box((OX + 0.9, -3.4 - r * 0.15, 3.135), (0.6, 0.02, 0.005), M_["steel_dk"], yaw=-20)
    B.box((OX + 1.5, -3.6, 3.13), (0.05, 0.9, 0.05), m["black"], yaw=-35)
    B.box((OX - 8.5, 6.0, 0.15), (1.4, 1.4, 0.3), m["black"])                                         # floor fan
    B.box((OX - 8.5, 6.0, 1.6), (0.12, 0.12, 2.8), m["black"])
    B.cone((OX - 8.5, 5.8, 3.4), 0.9, 0.9, 0.35, M_["steel_dk"], sides=16, rot=90)
    # floor: yellow tape lines for where the chairs go, a drain, a wet patch, scattered paper, a dropped pen
    for sx in (-1, 1):
        B.box((OX + sx * 3.6, -2.0, 0.02), (2.6, 0.12, 0.01), m["floor_mark"])
        B.box((OX + sx * 3.6, -2.0, 0.02), (0.12, 2.6, 0.01), m["floor_mark"])
    B.cone((OX + 1.5, 3.0, 0.01), 0.5, 0.5, 0.02, M_["steel_dk"], sides=16)
    for k_ in range(6):
        B.box((OX + 1.5 + (k_ - 2.5) * 0.14, 3.0, 0.03), (0.04, 0.8, 0.01), m["black"])
    B.cone((OX + 0.5, 5.5, 0.01), 2.2, 1.4, 0.01, m["puddle"], sides=18)
    for k_ in range(7):
        B.box((OX + rng.uniform(-9, 9), rng.uniform(-8, 20), 0.025), (0.9, 1.15, 0.01), m["white"],
              yaw=rng.uniform(0, 180))
    # ceiling: two fluorescent tubes (one dead), a speaker grille, conduit
    for (yy, on) in ((8.0, True), (16.0, False)):
        B.box((OX, yy, H - 0.12), (5.0, 1.2, 0.2), M_["steel"])
        B.box((OX, yy, H - 0.25), (4.6, 0.3, 0.12), m["tube"] if on else m["tube_off"])
    glow((OX, 8.0, H - 1.0), "#cfe0e8", 400.0, 1.2, shadow=False)
    B.cone((OX - 6.0, 2.0, H - 0.05), 0.6, 0.6, 0.1, m["black"], sides=14)
    B.box((OX + 10.0, (Y0 + Y1) / 2, H - 0.3), (0.2, Y1 - Y0, 0.2), m["paint"])
    # peeling paint patches and a height line on the block wall behind
    for k_ in range(8):
        B.box((OX + rng.uniform(-11, 11), by + 0.42, rng.uniform(3.6, 10)), (rng.uniform(0.5, 1.6), 0.02,
              rng.uniform(0.3, 1.0)), m["paint"])


def yard_extra(Y, rng, OX):
    """the front yard behind the detective: mailbox, hedges, bins, a parked car, a porch step, a tree with a
    tyre swing, a garden gnome, wet leaves, a lit porch across the street, puddles on the sidewalk and the street."""
    m = dict(
        hedge=_noise_mat("sry_hedge", "#1f3324", "#2a4430", scale=6, rough=0.9),
        bark=_noise_mat("sry_bark", "#2c2219", "#3a2c20", scale=10, rough=0.9),
        leaf=_noise_mat("sry_leaf", "#22331f", "#2f4528", scale=4, rough=0.9),
        mail=mat("sry_mail", "#1d2a44", 0.4, spec=0.6), flag=mat("sry_flag", "#9a1e1e", 0.5),
        post=mat("sry_post", "#e2ddd0", 0.6), bin=mat("sry_bin", "#26402c", 0.5), bin2=mat("sry_bin2", "#2a3a52", 0.5),
        car=mat("sry_car", "#5a1e22", 0.2, spec=0.9), glass=mat("sry_glass", "#0c1016", 0.03, spec=1.0),
        tyre=mat("sry_tyre", "#101114", 0.8), chrome=mat("sry_chrome", "#a8b0b8", 0.12, spec=1.0),
        street=mat("sry_street", "#15181d", 0.25, spec=0.8), curb=mat("sry_curb", "#5a5e64", 0.8),
        puddle=mat("sry_puddle", "#0b0e13", 0.02, spec=1.0), leaves=mat("sry_leaves", "#5a3a1e", 0.8),
        gnome=mat("sry_gnome", "#a3262a", 0.5), beard=mat("sry_beard", "#d8d4cc", 0.7),
        porch=emit_mat("sry_porch", "#ffb860", 6.0), tail=emit_mat("sry_tail", "#ff2a2a", 2.0),
        rope=mat("sry_rope", "#8a7450", 0.9), step=mat("sry_step", "#6a6460", 0.85),
    )
    # sidewalk + street beyond the fence, with a curb and puddles catching the streetlight
    Y.box((OX, -36.0, 0.06), (120.0, 4.0, 0.12), m["curb"])
    Y.box((OX, -44.0, 0.02), (120.0, 12.0, 0.04), m["street"])
    for k in range(14):
        Y.cone((OX + rng.uniform(-30, 30), rng.uniform(-48, -34), 0.07), rng.uniform(0.6, 2.0), rng.uniform(0.5, 1.6),
               0.01, m["puddle"], sides=14)
    # mailbox on a post by the gate, flag up
    Y.box((OX - 3.2, -32.6, 1.8), (0.3, 0.3, 3.6), m["post"])
    Y.box((OX - 3.2, -32.6, 3.85), (0.9, 1.6, 0.8), m["mail"])
    Y.cone((OX - 3.2, -32.6, 4.25), 0.45, 0.45, 1.6, m["mail"], sides=12, rot=90)
    Y.box((OX - 2.7, -32.3, 4.4), (0.06, 0.5, 0.3), m["flag"])
    # hedges along the fence, bushes by the path
    for k in range(10):
        x = OX + (-18 + k * 4.0)
        if abs(x - OX) < 3:
            continue
        Y.box((x, -31.8, 1.3), (3.6, 1.8, 2.6 + rng.uniform(-0.3, 0.4)), m["hedge"])
    for sx in (-1, 1):
        Y.sphere((OX + sx * 2.6, -20.0, 1.0), 1.4, m["hedge"], seg=10, rings=6)
        Y.sphere((OX + sx * 2.9, -24.5, 0.9), 1.2, m["hedge"], seg=10, rings=6)
    # bins at the curb
    for (dx, mm) in ((-7.5, "bin"), (-6.0, "bin2")):
        Y.box((OX + dx, -34.8, 1.5), (1.2, 1.2, 3.0), m[mm])
        Y.box((OX + dx, -34.8, 3.08), (1.35, 1.35, 0.16), m[mm], yaw=4)
    # a parked car across the street, tail lights on
    cx, cy = OX - 12.0, -45.0
    Y.box((cx, cy, 1.6), (9.0, 3.8, 1.8), m["car"])
    Y.box((cx + 0.6, cy, 3.1), (5.0, 3.4, 1.4), m["car"])
    Y.box((cx + 0.6, cy, 3.1), (5.1, 3.0, 1.0), m["glass"])
    for sx in (-3.0, 3.0):
        for sy in (-1.9, 1.9):
            Y.cone((cx + sx, cy + sy, 0.8), 0.8, 0.8, 0.5, m["tyre"], sides=14, rot=90)
    for sy in (-1.3, 1.3):
        Y.box((cx - 4.52, cy + sy, 2.0), (0.06, 0.7, 0.35), m["tail"])
    Y.box((cx + 4.52, cy, 1.4), (0.06, 3.0, 0.3), m["chrome"])
    # a big tree with a tyre swing, wet leaves under it
    tx, ty = OX + 12.0, -24.0
    Y.cone((tx, ty, 0), 1.0, 0.6, 12.0, m["bark"], sides=9)
    for (dx, dy, dz, r) in ((0, 0, 14.5, 5.0), (-3, 1, 12.5, 3.6), (3, -1, 13.0, 3.8), (0, 2, 16.5, 3.4)):
        Y.sphere((tx + dx, ty + dy, dz), r, m["leaf"], seg=10, rings=7)
    Y.box((tx - 3.0, ty, 11.0), (6.0, 0.5, 0.5), m["bark"])
    Y.box((tx - 5.0, ty, 7.0), (0.06, 0.06, 7.6), m["rope"])
    Y.cone((tx - 5.0, ty, 3.0), 0.9, 0.9, 0.4, m["tyre"], sides=14, rot=90)
    for k in range(40):
        Y.box((tx + rng.uniform(-6, 6), ty + rng.uniform(-6, 6), 0.03), (0.25, 0.18, 0.01), m["leaves"],
              yaw=rng.uniform(0, 180))
    # a garden gnome by the path (a bit creepy in the rain)
    gx, gy = OX - 2.4, -16.5
    Y.cone((gx, gy, 0.0), 0.35, 0.3, 0.7, m["mail"], sides=10)
    Y.sphere((gx, gy, 0.85), 0.25, m["post"], seg=8, rings=5)
    Y.cone((gx, gy, 0.75), 0.25, 0.0, 0.25, m["beard"], sides=8, rot=180)
    Y.cone((gx, gy, 1.0), 0.28, 0.0, 0.7, m["gnome"], sides=10)
    # front step under the window side, a lit porch across the street
    Y.box((OX, -14.6, 0.25), (5.0, 2.0, 0.5), m["step"])
    for k in range(5):
        Y.box((OX - 40 + k * 20 + 4.0, -57.8, 3.0), (0.6, 0.1, 0.6), m["porch"])


def hallway_extra(B, rng, OX, X0, X1, Y0, Y1, H):
    """user 2026-12-28 "Add detail into the locker scene": a real school hall after hours."""
    m = dict(
        dial=mat("srh_dial", "#15171b", 0.35, spec=0.7), dial_w=mat("srh_dial_w", "#d8dade", 0.4),
        bag_r=mat("srh_bag_r", "#7a2224", 0.7), bag_b=mat("srh_bag_b", "#22406e", 0.7), bag_g=mat("srh_bag_g", "#2e5a36", 0.7),
        strap=mat("srh_strap", "#1a1b1e", 0.7), sticker_y=mat("srh_sticker_y", "#e0c02a", 0.5),
        sticker_p=mat("srh_sticker_p", "#c04a8a", 0.5), sticker_c=mat("srh_sticker_c", "#2aa8c0", 0.5),
        wood=_noise_mat("srh_wood", "#6a4a2c", "#5a3e24", scale=10, rough=0.6), metal=mat("srh_metal", "#8a9096", 0.3, spec=0.7),
        yellow=mat("srh_yellow", "#e6c21e", 0.45), black=mat("srh_black", "#131417", 0.5), white=mat("srh_white", "#e2e2dc", 0.6),
        red=mat("srh_red", "#b4202a", 0.4), mop=mat("srh_mop", "#bcb6a4", 0.95), water=mat("srh_water", "#2a3a44", 0.05, spec=1.0),
        cork=_noise_mat("srh_cork", "#7a5632", "#946a40", scale=30, rough=0.9), clock=mat("srh_clock", "#e8e6de", 0.5),
        scuff=mat("srh_scuff", "#2a2e2c", 0.9), shoe=mat("srh_shoe", "#d8d8d8", 0.6), red_led=emit_mat("srh_alarm", "#ff2a2a", 3.0),
        book=mat("srh_book", "#3a5a8a", 0.6), book2=mat("srh_book2", "#8a6a2a", 0.6), lean=mat("srh_paint", "#7d8a7a", 0.8),
    )
    # combination locks + stickers on every locker, a few doors left a crack open
    for side, xw in ((-1, X0 + 1.0), (1, X1 - 1.0)):
        face = xw - side * 1.07
        y = Y0 + 2.0
        k = 0
        while y < Y1 - 6.0:
            if side == -1 and abs(y - (-2.0)) < 1.2:
                y += 2.3; k += 1; continue
            B.cone((face, y + 0.6, 4.25), 0.16, 0.16, 0.08, m["dial"], sides=14, rot=90 if side == 1 else -90)
            B.box((face, y + 0.6, 4.25), (0.02, 0.04, 0.2), m["dial_w"])
            if rng.random() < 0.35:
                B.box((face, y + rng.uniform(-0.5, 0.5), rng.uniform(5.0, 6.2)), (0.02, rng.uniform(0.3, 0.6),
                      rng.uniform(0.3, 0.5)), m[rng.choice(["sticker_y", "sticker_p", "sticker_c"])], yaw=0)
            if rng.random() < 0.25:
                B.box((face, y, rng.uniform(0.6, 2.5)), (0.02, rng.uniform(0.6, 1.4), 0.05), m["scuff"])   # kick marks
            y += 2.3; k += 1
    # a bench down the middle, backpacks on and under it, a dropped book and a single sneaker
    by = 6.0
    B.box((OX + 2.6, by, 1.6), (1.6, 7.0, 0.3), m["wood"])
    for yy in (by - 3.0, by + 3.0):
        B.box((OX + 2.6, yy, 0.75), (1.2, 0.2, 1.5), m["metal"])
    for (dy, mm, z) in ((-2.0, "bag_r", 2.4), (1.2, "bag_b", 2.4), (4.5, "bag_g", 0.7)):
        B.box((OX + 2.6, by + dy, z), (1.1, 0.9, 1.3), m[mm], yaw=rng.uniform(-15, 15))
        B.box((OX + 2.6, by + dy - 0.5, z - 0.1), (0.8, 0.2, 0.7), m[mm])
        B.box((OX + 3.15, by + dy, z + 0.2), (0.06, 0.15, 1.0), m["strap"])
    B.box((OX - 1.5, -6.0, 0.08), (1.2, 0.9, 0.15), m["book"], yaw=33)
    B.box((OX - 1.4, -6.4, 0.06), (1.0, 0.8, 0.02), m["white"], yaw=12)
    B.box((OX + 0.8, -9.5, 0.25), (0.6, 1.2, 0.5), m["shoe"], yaw=-25)
    for k in range(10):                                                                     # papers blown along
        B.box((OX + rng.uniform(-4, 4), rng.uniform(-30, 12), 0.02), (0.9, 1.15, 0.01), m["white"],
              yaw=rng.uniform(0, 180))
    # a backpack hanging from a hook on the right lockers; a locker left open with books
    B.box((X1 - 2.3, -9.0, 4.2), (0.9, 1.2, 1.6), m["bag_b"])
    B.box((X1 - 2.1, -9.0, 5.1), (0.3, 0.3, 0.3), m["metal"])
    oy = -13.6
    B.box((X1 - 1.0, oy, 3.9), (1.9, 2.0, 7.4), m["black"])                                 # dark open locker inside
    B.box((X1 - 2.6, oy - 1.5, 3.9), (0.06, 2.0, 7.4), M_["locker"], yaw=-50)               # its door swung open
    for (dz, mm) in ((1.0, "book"), (1.0, "book2"), (4.6, "book")):
        B.box((X1 - 1.2, oy + rng.uniform(-0.6, 0.6), dz + 0.6), (1.0, 0.3, 1.2), m[mm])
    B.box((X1 - 1.4, oy, 5.6), (0.1, 1.6, 0.1), m["metal"])
    # water fountain, trash can, mop bucket with a WET FLOOR sign near Milo's locker
    B.box((X0 + 0.5, 10.5, 3.0), (0.9, 1.6, 0.8), m["metal"])
    B.box((X0 + 0.9, 10.5, 3.45), (0.3, 1.0, 0.1), m["dial"])
    B.cone((X1 - 1.0, 9.5, 0.0), 0.9, 1.0, 3.0, m["lean"], sides=16)
    B.cone((X1 - 1.0, 9.5, 3.0), 1.0, 1.0, 0.12, m["black"], sides=16)
    B.cone((OX - 3.2, 8.0, 0.0), 0.9, 1.0, 1.6, m["yellow"], sides=14)
    B.cone((OX - 3.2, 8.0, 1.5), 0.82, 0.82, 0.04, m["water"], sides=14)
    B.box((OX - 3.2, 8.6, 2.8), (0.08, 0.08, 3.4), m["wood"], yaw=0)
    B.box((OX - 3.2, 8.6, 0.9), (0.6, 0.6, 0.8), m["mop"])
    for sx in (-1, 1):                                                                       # the A-frame sign
        B.box((OX - 2.0, 3.6 + sx * 0.35, 1.3), (1.1, 0.06, 2.6), m["yellow"], yaw=0)
    B.box((OX - 2.0, 3.22, 1.6), (0.9, 0.02, 0.35), m["black"])
    B.box((OX - 2.0, 3.22, 1.1), (0.5, 0.02, 0.5), m["black"])
    B.cone((OX - 1.0, 4.6, 0.011), 2.2, 1.6, 0.01, m["water"], sides=20)
    # bulletin board, a wall clock stopped at 11:52, a fire alarm, school posters
    B.box((X1 - 0.12, 2.5, 9.0), (0.1, 3.0, 1.0), m["cork"])
    for k in range(4):
        B.box((X1 - 0.2, 1.4 + k * 0.75, 9.0 + rng.uniform(-0.2, 0.2)), (0.02, 0.55, 0.6), m["white"])
    B.cone((OX, Y1 - 0.35, 9.4), 0.8, 0.8, 0.12, m["clock"], sides=24, rot=90)
    B.box((OX - 0.12, Y1 - 0.45, 9.55), (0.06, 0.02, 0.4), m["black"], yaw=0)
    B.box((OX + 0.12, Y1 - 0.45, 9.6), (0.04, 0.02, 0.55), m["black"])
    for yy in (-30.0, 4.0):
        B.box((X0 + 0.35, yy, 8.3), (0.15, 0.5, 0.7), m["red"])
        B.sphere((X0 + 0.45, yy, 8.5), 0.06, m["red_led"], seg=6, rings=4)
    wall_img("sus_poster1.png", X0 + 2.06, -14.0, 5.7, 1.4, 1.9, facing="+x", strength=0.08, tilt=2)
    wall_img("sus_poster2.png", X1 - 2.06, 0.5, 5.6, 1.4, 1.9, facing="-x", strength=0.08, tilt=-3)
    wall_img("sus_calendar.png", X0 + 2.06, 2.8, 5.5, 1.2, 1.5, facing="+x", strength=0.06)

