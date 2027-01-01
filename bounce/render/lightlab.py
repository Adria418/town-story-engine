"""BETTER LIGHTING (user, 2026-12-29: "I want better lighting", "how can we maintain this type of lighting throughout
the rest of the videos"). On when the clip folder has a file called new_light (make_video.py new adds it); older videos
keep their own light. TSE_LIGHT=1 / 0 forces it on / off for a test.
New indoor set: add its windows to WINDOWS so the light beam lands on the floor.

  before_set(LOOK)   less flat fill, a stronger and softer main light from the side, warmer / wider glow
  after_set(LOOK)    lamps, windows and glows get richer
  cast_rig(...)      two lights that only touch the characters and story props and follow the camera:
                     a rim light from behind (bright outline, separates them from the background) and a soft key
                     from the front side (faces always readable)
"""
import math
import os

import bpy
from mathutils import Vector


def on(lk):
    v = os.environ.get("TSE_LIGHT")
    return (v not in (None, "", "0")) if v is not None else bool(lk.get("light_lab"))


def _kind(lk):
    if lk.get("night"):
        return "room_night" if lk["sun"]["energy"] <= 0 else "night"
    if lk["sun"]["energy"] <= 0 or "room" in lk.get("name", ""):
        return "room"
    return "low" if lk["sun"]["elev"] < 35 else "day"


# Rooms (user 2026-12-29: "everything's like brighter"): the WHOLE room is lit and vibrant, never one small light.
# fill = ambient factor, sun = main light factor, lamps = point/area factor, rim / key = energies of the cast rig
SETUP = {
    "night": dict(fill=0.5, sun=1.5, az=72.0, elev=36.0, lamps=1.1, rim=2.6, rimc="#a8c4ff", key=0.55, keyc="#ffdcb4", bloom=1.0),
    "room_night": dict(fill=0.8, sun=1.0, lamps=1.15, rim=3.4, rimc="#8fb0ff", key=0.55, keyc="#ffd0a0", bloom=1.15, win=8000.0, winc="#a9c0ff"),
    "room": dict(fill=1.08, sun=1.0, lamps=1.0, sat=1.05, rim=2.2, rimc="#fff0d0", key=0.35, keyc="#fff0dc", bloom=1.05, win=20000.0, winc="#ffd68a"),
    "low": dict(fill=0.85, sun=1.45, lamps=1.6, rim=3.0, rimc="#ffb070", key=0.7, keyc="#ffe2d0", bloom=1.15),
    "day": dict(fill=0.75, sun=1.2, lamps=1.0, rim=2.6, rimc="#fff2d8", key=0.5, keyc="#fff4e8", bloom=1.1),
}


def before_set(lk):
    s = SETUP[_kind(lk)]
    lk["ambient"]["strength"] *= s["fill"]
    lk["sun"]["energy"] *= s["sun"]
    for k in ("az", "elev"):
        if k in s and not lk["sun"].get("fixed"):          # "fixed": the look chose its own sun / moon direction
            lk["sun"][k] = s[k]
    lk["sat"] = lk.get("sat", 1.0) * s.get("sat", 1.0)
    if lk.get("bloom"):
        lk["bloom"] *= s["bloom"]
    lk["_lab"] = s


# windows the light pours through (set name -> x, y, z of the glass, where it lands, strength): one soft shadow-casting beam
WINDOWS = {"lo_house": [((-4.5, -6.6, 9.4), (-1.0, 5.0, 0.0), 1.0), ((77.5, -6.6, 9.2), (71.0, 4.0, 0.0), 0.2),
                        ((137.2, -6.6, 9.4), (131.0, 1.0, 2.0), 0.28)]}


def after_set(lk, set_name=""):
    s = lk["_lab"]
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type != "SUN":
            o.data.energy *= s["lamps"]
    for a, b, power in (WINDOWS.get(set_name, []) if s.get("win") else []):
        d = bpy.data.lights.new("lab_window", "SPOT")
        d.energy, d.color, d.spot_size, d.spot_blend, d.shadow_soft_size = s["win"] * power, _rgb(s["winc"]), math.radians(62), 0.12, 0.06
        o = bpy.data.objects.new("lab_window", d)
        bpy.context.scene.collection.objects.link(o)
        o.location = a
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = (Vector(a) - Vector(b)).to_track_quat("Z", "Y")
        bpy.ops.mesh.primitive_cube_add(size=1)           # window bars: they only cast a shadow, the camera never sees them
        g = bpy.context.object
        g.scale = (0.09, 3.0, 0.02)
        bpy.ops.mesh.primitive_cube_add(size=1)
        h = bpy.context.object
        h.scale = (3.0, 0.09, 0.02)
        for bar in (g, h):
            bar.rotation_mode = "QUATERNION"
            bar.rotation_quaternion = o.rotation_quaternion
            bar.location = Vector(a) + (Vector(b) - Vector(a)).normalized() * 1.2
            bar.visible_camera = False


def _rgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]


def cast_rig(scene, lk, frames, objects):
    s = lk["_lab"]
    col = bpy.data.collections.new("lab_cast")
    for o in objects:
        if o.type == "MESH" and o.name not in col.objects:
            col.objects.link(o)
    # (name, energy, colour, degrees round from the camera, height, softness)
    for name, e, c, turn, elev, soft in (("rimA", s["rim"], s["rimc"], 146.0, 34.0, 4.0),
                                         ("rimB", s["rim"] * 0.55, s["rimc"], -150.0, 26.0, 4.0),
                                         ("key", s["key"], s["keyc"], -42.0, 24.0, 12.0)):
        d = bpy.data.lights.new("lab_" + name, "SUN")
        d.energy, d.color, d.angle, d.use_shadow = e, _rgb(c), math.radians(soft), False
        if name == "key":
            d.specular_factor = 0.0
        ob = bpy.data.objects.new("lab_" + name, d)
        scene.collection.objects.link(ob)
        ob.light_linking.receiver_collection = col
        ob.rotation_mode = "QUATERNION"
        last = None
        for i, fr in enumerate(frames):
            v = Vector(fr["cam"]["pos"]) - Vector(fr["cam"]["target"])
            a = math.atan2(v.y, v.x) + math.radians(turn)
            el = math.radians(elev)
            q = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el))).to_track_quat("Z", "Y")
            if last is not None:
                q.make_compatible(last)
            last = q
            ob.rotation_quaternion = q
            ob.keyframe_insert("rotation_quaternion", frame=i + 1)
    print("LIGHTLAB cast objects", len(col.objects))
