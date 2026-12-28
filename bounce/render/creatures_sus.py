"""THE TOWN WHERE EVERYONE IS A SUSPECT props (style "sus:<what>[:<pose>]"), built with proplib.Kit. Front is +y.

  photo:<tex>        a printed photo lying flat (1.6 x 2.0 at scale 1): white border, a picture from
                     assets/textures/sus_photo_<tex>.png, a little curl and rain spots. tex: me, principal, back, v1..v5
  photo_up:<tex>     the same photo standing up (facing +y), for close-ups / held in front of the camera
  photos5            five victim photos fanned out on a table (v1..v5)
  yearbook[:open]    an old class yearbook; open = lying open with the class photo page (sus_yearbook.png)
  yearbook_up        the yearbook held up open, page facing +y (the detective at the window)
  locker[:open]      one tall school locker (2.2 wide, 7.6 tall), dented, with vents and a name card; open = door
                     swung out to +x with books, a backpack and a photo taped inside
  spill              Dad's coffee mug smashed on the floor: shards, a spreading coffee puddle, steam
  police_car[:on]    a blocky police car (12 long, along x), light bar; on = flashing red/blue (lights included)
  tape:<len>         a sagging POLICE LINE DO NOT CROSS tape between two posts, len studs long (along x)
  cone               an orange traffic cone with white bands
  cctv               a security camera on a short wall arm with a blinking red light
"""
import math
import os
import random

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "..", "..", "assets", "textures")


def _img_mat(name, tex, strength=0.0, rough=0.6):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes.get("Principled BSDF")
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(os.path.join(TEX, tex), check_existing=True)
    nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = rough
    if strength:
        try:
            nt.links.new(tx.outputs["Color"], bs.inputs["Emission Color"])
            bs.inputs["Emission Strength"].default_value = strength
        except KeyError:
            pass
    return m


def _quad(k, tex, corners, strength=0.0, name="sus_img", rough=0.6):
    """a textured quad: corners = 4 points (bottom-left, bottom-right, top-right, top-left of the picture)."""
    me = bpy.data.meshes.new(name)
    me.from_pydata(list(corners), [], [(0, 1, 2, 3)])
    me.uv_layers.new(name="UVMap")
    for li, uv in zip(me.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        me.uv_layers[0].data[li.index].uv = uv
    me.materials.append(_img_mat("sus_m_" + tex, tex, strength, rough))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root
    return ob


def _light(k, loc, energy, color, radius=0.3, shadow=False):
    L = bpy.data.lights.new("sus_glow", "POINT")
    L.energy = energy
    h = color.lstrip("#")
    L.color = tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    L.shadow_soft_size = radius
    try:
        L.use_shadow = shadow
    except AttributeError:
        pass
    ob = bpy.data.objects.new("sus_glow", L)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root
    ob.location = loc
    return ob


def _flash(light_data, keys, period):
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


# ------------------------------------------------------------------ photos
def photo(k, tex, up=False, x=0.0, y=0.0, z=0.0, yaw=0.0, w=1.6, h=2.0):
    """a printed photo: white card, picture inset; flat on the ground/table (up=False) or standing up facing +y."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    if up:
        k.box((w, 0.03, h), (x, y, z + h / 2), "#ecebe4", rot=(0, 0, yaw), rough=0.7, bevel=0.0)
        pw, ph = w * 0.86, h * 0.72
        cx, cz = x - s * 0.02, z + h * 0.58
        cy = y + c * 0.02
        pts = []
        for (u, v) in ((-pw / 2, -ph / 2), (pw / 2, -ph / 2), (pw / 2, ph / 2), (-pw / 2, ph / 2)):
            pts.append((cx - u * c, cy - u * s, cz + v))       # read from the +y side, not mirrored
        _quad(k, "sus_photo_%s.png" % tex, pts, 0.15)
    else:
        k.box((w, h, 0.03), (x, y, z + 0.015), "#ecebe4", rot=(0, 0, yaw), rough=0.7, bevel=0.0)
        pw, ph = w * 0.86, h * 0.72
        cx, cy = x - s * (h * 0.08), y + c * (h * 0.08)
        pts = []
        for (u, v) in ((-pw / 2, -ph / 2), (pw / 2, -ph / 2), (pw / 2, ph / 2), (-pw / 2, ph / 2)):
            pts.append((cx + u * c - v * s, cy + u * s + v * c, z + 0.035))
        _quad(k, "sus_photo_%s.png" % tex, pts, 0.15)


def photos5(k):
    rr = random.Random(5)
    for i in range(5):
        a = (i - 2) * 1.85
        photo(k, "v%d" % (i + 1), x=a, y=rr.uniform(-0.25, 0.25), yaw=rr.uniform(-9, 9))


# ------------------------------------------------------------------ yearbook
def yearbook(k, pose=None, sc=1.0):
    navy, gold = "#1d2a4a", "#c9a24a"
    if pose == "open":
        for sx in (-1, 1):
            k.box((2.5, 3.3, 0.12), (sx * 1.27, 0, 0.06), navy, rough=0.7, bevel=0.02)          # covers
            k.box((2.36, 3.16, 0.16), (sx * 1.24, 0, 0.17), "#ece4cf", rough=0.85, bevel=0.01)   # page block
        k.box((0.12, 3.3, 0.22), (0, 0, 0.12), navy)
        _quad(k, "sus_yearbook.png", [(2.42, 1.58, 0.26), (-2.42, 1.58, 0.26), (-2.42, -1.58, 0.26), (2.42, -1.58, 0.26)],
              0.25, rough=0.8)
    elif pose == "up":
        for sx in (-1, 1):
            k.box((1.4, 0.08, 1.85), (sx * 0.71, 0, 0.93), navy, rough=0.7, bevel=0.02)
            k.box((1.34, 0.1, 1.78), (sx * 0.69, 0.05, 0.93), "#ece4cf", rough=0.85, bevel=0.0)
        _quad(k, "sus_yearbook.png", [(-1.36, 0.11, 0.08), (1.36, 0.11, 0.08), (1.36, 0.11, 1.78), (-1.36, 0.11, 1.78)],
              0.6, rough=0.8)
        if sc != 1.0:
            k.root.scale = (sc, sc, sc)
    else:
        k.box((2.5, 3.3, 0.5), (0, 0, 0.25), navy, rough=0.7, bevel=0.04)
        k.box((2.38, 3.2, 0.42), (0.06, 0, 0.25), "#ece4cf", rough=0.85)
        k.box((1.5, 0.02, 0.5), (0, 0, 0), navy)
        k.box((1.6, 0.4, 0.04), (0, 0.9, 0.51), gold, rough=0.3)                                  # gold title
        k.box((0.8, 0.8, 0.04), (0, -0.3, 0.51), gold, rough=0.3)                                 # crest


# ------------------------------------------------------------------ locker
def locker(k, pose=None):
    grey, dk, vent = "#4a5a66", "#2e3a44", "#1a2228"
    W, H, D = 2.2, 7.6, 2.0
    k.box((W, D, H), (0, -D / 2, H / 2), grey, rough=0.45, bevel=0.03)
    k.box((W - 0.2, 0.05, H - 0.3), (0, 0.01, H / 2), dk, rough=0.5)                               # dark inside
    inside = pose == "open"
    if inside:                                                                                     # the inside
        k.box((W - 0.25, D - 0.2, 0.06), (0, -D / 2, 5.6), "#3a4650")                              # shelf
        for i, c in enumerate(("#b45309", "#1e40af", "#166534")):
            k.box((0.32, 1.3, 1.25), (-0.6 + i * 0.36, -D / 2, 6.3), c, rough=0.7)                    # books
        k.box((1.4, 0.9, 2.0), (0.1, -D / 2 + 0.1, 1.2), "#991b1b", rough=0.8, bevel=0.2)          # backpack
        k.box((1.0, 0.35, 0.9), (0.1, -0.0, 1.0), "#7f1d1d", rough=0.8, bevel=0.1)
        photo(k, "me", up=True, x=0.0, y=-D + 0.25, z=3.2, w=1.2, h=1.5)                          # taped inside
        k.box((0.4, 0.02, 0.1), (0.0, -D + 0.3, 4.75), "#e8e2c8")                                 # tape
        L = _light(k, (0, -0.6, 4.5), 40.0, "#b8c8ff", 0.4)
        # the door, swung out to +x
        piv = (W / 2, 0.05)
        a = math.radians(-105)
        dx, dy = math.cos(a), math.sin(a)
        cx, cy = piv[0] + dx * W / 2 * -1, piv[1] - dy * W / 2
        cx, cy = W / 2 + 0.05 + math.sin(math.radians(105 - 90)) * 0.0 + 0.1, W / 2 * 1.0
        k.box((0.08, W, H - 0.2), (W / 2 + 0.06, W / 2, H / 2), grey, rough=0.45, bevel=0.02)
        door_y = W / 2
        for j in range(5):
            k.box((0.03, 1.2, 0.08), (W / 2 + 0.11, door_y, H - 0.9 - j * 0.22), vent)               # vents
        k.box((0.05, 0.6, 0.4), (W / 2 + 0.11, door_y, 4.0), "#e8e2c8", rough=0.8)                 # name card
    else:
        k.box((W - 0.06, 0.08, H - 0.2), (0, 0.04, H / 2), grey, rough=0.45, bevel=0.02)
        for j in range(5):
            k.box((1.2, 0.03, 0.08), (0, 0.1, H - 0.9 - j * 0.22), vent)
        k.box((0.6, 0.05, 0.4), (0, 0.1, 4.0), "#e8e2c8", rough=0.8)
        k.box((0.16, 0.12, 0.9), (0.75, 0.12, 3.6), "#9aa3ad", rough=0.25)                         # latch
        k.cyl(0.18, 0.1, (0.75, 0.14, 3.0), "#1b1f24", rot=(90, 0, 0), sides=14)                    # padlock dial
    k.box((W, 0.1, 0.1), (0, 0.05, 0.05), "#20282e")


# ------------------------------------------------------------------ spilled coffee
def spill(k):
    rr = random.Random(9)
    k.cyl(1.9, 0.02, (0.2, 0.3, 0.01), "#3b1f0f", sides=28, rough=0.05, bevel=0.0)                 # puddle
    for i in range(5):
        a = rr.uniform(0, 6.28)
        k.cyl(rr.uniform(0.4, 0.8), 0.02, (math.cos(a) * 1.6, math.sin(a) * 1.4, 0.012), "#3b1f0f", sides=16,
              rough=0.05, bevel=0.0)
    for i in range(9):                                                                             # shards
        a = rr.uniform(0, 6.28)
        r = rr.uniform(0.3, 2.2)
        k.box((rr.uniform(0.25, 0.6), rr.uniform(0.2, 0.45), 0.08), (math.cos(a) * r, math.sin(a) * r, 0.05),
              "#f8fafc" if i % 3 else "#ef4444", rot=(rr.uniform(-20, 20), rr.uniform(-20, 20), rr.uniform(0, 180)))
    k.cyl(0.32, 0.45, (-0.4, -0.3, 0.2), "#f8fafc", rot=(90, 0, 30), sides=20)                    # half the mug
    k.torus(0.2, 0.06, (-0.2, -0.65, 0.3), "#f8fafc", rot=(0, 0, 30))


# ------------------------------------------------------------------ police car
def police_car(k, pose=None):
    blk, wht, glass = "#121418", "#e8eaee", "#0f1820"
    k.box((12.0, 5.4, 1.9), (0, 0, 1.9), wht, rough=0.25, bevel=0.3)                              # body
    k.box((4.2, 5.42, 1.92), (-3.9, 0, 1.9), blk, rough=0.25, bevel=0.3)                          # black doors
    k.box((4.2, 5.42, 1.92), (3.9, 0, 1.9), blk, rough=0.25, bevel=0.3)
    k.box((6.6, 4.8, 1.7), (-0.3, 0, 3.6), wht, rough=0.25, bevel=0.35)                           # cabin
    for sy in (-1, 1):
        k.box((6.0, 0.05, 1.2), (-0.3, sy * 2.42, 3.65), glass, rough=0.05)                        # side windows
        k.box((0.12, 0.08, 1.3), (-0.3, sy * 2.43, 3.65), wht)
        for sx in (-1, 1):
            k.cyl(1.05, 0.8, (sx * 3.9, sy * 2.4, 1.0), "#0b0b0d", rot=(90, 0, 0), sides=20, rough=0.8)  # wheels
            k.cyl(0.55, 0.84, (sx * 3.9, sy * 2.4, 1.0), "#8a9099", rot=(90, 0, 0), sides=14, rough=0.3)
        k.box((3.0, 0.06, 0.5), (0.2, sy * 2.72, 2.1), "#1e40af", rough=0.4)                        # POLICE stripe
    k.box((0.05, 4.4, 1.3), (3.0, 0, 3.6), glass, rough=0.05)                                    # windscreen
    k.box((0.05, 4.4, 1.3), (-3.6, 0, 3.6), glass, rough=0.05)
    for sy in (-1, 1):
        k.box((0.1, 1.0, 0.45), (6.0, sy * 1.9, 2.1), "#fff6d8", emit=4.0)                         # headlights
        k.box((0.1, 1.0, 0.45), (-6.0, sy * 1.9, 2.1), "#ff2020", emit=2.5)                        # tail lights
    k.box((0.2, 3.6, 0.5), (6.05, 0, 1.4), "#22262c")                                             # bumper / grille
    k.box((1.2, 3.6, 0.35), (-0.3, 0, 4.62), blk)                                                 # light bar base
    on = pose == "on"
    k.box((1.0, 1.6, 0.42), (-0.3, -0.9, 4.95), "#ff2a2a", emit=6.0 if on else 0.4)
    k.box((1.0, 1.6, 0.42), (-0.3, 0.9, 4.95), "#2a5cff", emit=6.0 if on else 0.4)
    if on:
        for (yy, col, ph) in ((-0.9, "#ff2a2a", 0), (0.9, "#2a5cff", 6)):
            L = _light(k, (-0.3, yy * 2.2, 5.6), 0.0, col, 0.6)
            _flash(L.data, [(ph, 4000.0), ((ph + 3) % 12, 0.0), (12 if ph == 0 else 0, 0.0)] if ph else
                   [(0, 4000.0), (3, 0.0), (6, 0.0), (9, 0.0), (12, 4000.0)], 12)


# ------------------------------------------------------------------ tape, cone, camera
def tape(k, length=12.0):
    yel, blk = "#f2c318", "#111111"
    for sx in (-1, 1):
        k.cyl(0.14, 3.6, (sx * length / 2, 0, 1.8), "#e8eaee", sides=10)
        k.cyl(0.4, 0.2, (sx * length / 2, 0, 0.1), "#333840", sides=12)
    n = 10
    for i in range(n):
        u0, u1 = i / n, (i + 1) / n
        x0, x1 = -length / 2 + length * u0, -length / 2 + length * u1
        z0 = 3.2 - math.sin(math.pi * u0) * 0.55
        z1 = 3.2 - math.sin(math.pi * u1) * 0.55
        L = math.hypot(x1 - x0, z1 - z0)
        ang = math.degrees(math.atan2(z1 - z0, x1 - x0))
        k.box((L + 0.02, 0.03, 0.42), ((x0 + x1) / 2, 0, (z0 + z1) / 2), yel, rot=(0, -ang, 0), rough=0.4, bevel=0.0,
              emit=0.15)
        k.box((L * 0.45, 0.04, 0.16), ((x0 + x1) / 2, 0, (z0 + z1) / 2), blk, rot=(0, -ang, 0), bevel=0.0)


def cone(k):
    k.box((1.4, 1.4, 0.15), (0, 0, 0.075), "#ea580c", bevel=0.04)
    k.cyl(0.6, 2.0, (0, 0, 1.15), "#f97316", r2=0.12, sides=16, rough=0.5)
    for z, r in ((0.95, 0.5), (1.55, 0.33)):
        k.cyl(r + 0.02, 0.22, (0, 0, z), "#f1f5f9", r2=r - 0.03, sides=16, bevel=0.0)


def cctv(k):
    k.box((0.3, 1.2, 0.3), (0, -0.6, 0), "#2a2f36")
    k.box((0.9, 1.8, 0.8), (0, 0.4, -0.3), "#d4d8de", rot=(-18, 0, 0), rough=0.35, bevel=0.1)
    k.cyl(0.3, 0.1, (0, 1.32, -0.6), "#05070a", rot=(72, 0, 0), sides=16)
    k.sphere(0.08, (0.3, 1.2, -0.35), "#ff2020", emit=8.0)


def sus(k, arg):
    what, _, pose = str(arg).partition(":")
    if what == "photo":
        photo(k, pose or "me")
    elif what == "photo_up":
        photo(k, pose or "me", up=True)
    elif what == "photos5":
        photos5(k)
    elif what == "yearbook":
        yearbook(k, pose or None)
    elif what == "yearbook_up":
        yearbook(k, "up")
    elif what == "locker":
        locker(k, pose or None)
    elif what == "spill":
        spill(k)
    elif what == "police_car":
        police_car(k, pose or None)
    elif what == "tape":
        tape(k, float(pose or 12))
    elif what == "cone":
        cone(k)
    elif what == "cctv":
        cctv(k)
    else:
        raise ValueError("unknown sus prop %r" % arg)
