"""sus_town: the rainy town in THE TOWN WHERE EVERYONE IS A SUSPECT (2026-12-27; metadata in sus_town.json).
The Listener's street (quiet_street: sidewalk at y -1..4, houses at y -16, street y 6..26) turned grim: heavy rain
over everything, wet shining puddles, low grey fog, and the CRIME SCENE at the principal's house (x -38): two police
cars with flashing red/blue light bars in the street at (-46, 12) and (-30, 19), police tape along the sidewalk
(y 4.2) and across his front walk, cones, an evidence marker, a flood lamp on a stand lighting the porch, and a
security camera on a pole by the curb at (-22, 4.6). Milo's house is still x 0 (the camera can stand on the
sidewalk around the origin). Thunder flashes about every 5 s.
"""
import importlib.util
import math
import os

import bpy

import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane, point

_d = os.path.dirname(__file__)
_spec = importlib.util.spec_from_file_location("qs_base_sus", os.path.join(_d, "quiet_street.py"))
QS = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(QS)
_spec = importlib.util.spec_from_file_location("lt_kit_sus", os.path.join(_d, "laugh_town.py"))
LT = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(LT)


def _kit_prop(spec, loc, yaw=0.0, scale=1.0):
    import proplib
    import creatures_sus as CS
    k = proplib.Kit("sus_set_" + spec.replace(":", "_"))
    what, _, pose = spec.partition(":")
    CS.sus(k, spec)
    k.root.location = loc
    k.root.rotation_euler = (0, 0, math.radians(yaw))
    k.root.scale = (scale, scale, scale)
    return k


def _cycles(data, path_keys, interp="CONSTANT"):
    for f, e in path_keys:
        data.energy = e
        data.keyframe_insert("energy", frame=f)
    act = data.animation_data.action if data.animation_data else None
    if act:
        try:
            curves = act.fcurves
        except AttributeError:
            curves = [c for l in act.layers for s_ in l.strips for cb in s_.channelbags for c in cb.fcurves]
        for fc in curves:
            fc.modifiers.new("CYCLES")
            for kp in fc.keyframe_points:
                kp.interpolation = interp


def build(rng, lk):
    lk = dict(lk)
    lk["night"] = True
    QS.build(rng, lk)
    lm = bpy.data.materials.get("qs_lamp_on")              # user 2026-12-28: lower exposure -> dimmer lamp heads
    if lm and lm.node_tree:
        for nd in lm.node_tree.nodes:
            if "Emission Strength" in nd.inputs:
                nd.inputs["Emission Strength"].default_value = 5.0
            elif nd.type == "EMISSION":
                nd.inputs["Strength"].default_value = 5.0
    M = dict(
        rainm=emit_mat("sus_rainm", "#b4c4dc", 0.7, alpha=0.32),
        puddle=mat("sus_puddle", "#1a2230", 0.04, spec=1.0),
        wet=mat("sus_wet", "#0c1016", 0.06, spec=1.0),
        bolt=emit_mat("sus_bolt", "#e6eeff", 40.0),
        flood=emit_mat("sus_flood", "#f4f6ff", 9.0), iron=mat("sus_iron", "#1c1f24", 0.4),
        marker=mat("sus_marker", "#f2c318", 0.5), black=mat("sus_black", "#111111", 0.5),
    )
    # wet ground: a thin glossy sheen over the street and sidewalk, lots of puddles
    W = Batch("sus_wet")
    W.box((0, 16.0, 0.075), (700, 21.4, 0.01), M["wet"])
    for k in range(150):
        x = rng.uniform(-120, 120)
        y = rng.choice((rng.uniform(-1, 4), rng.uniform(6, 26), rng.uniform(-14, -3)))
        z = 0.19 if -1 < y < 4 else (0.085 if y > 5 else 0.03)
        W.cone((x, y, z), rng.uniform(0.5, 1.8), rng.uniform(0.5, 1.8), 0.01, M["puddle"], sides=14)
    W.build(shadows=False)
    # heavy rain around the action (sliding down forever), two layers so it loops
    Br = Batch("sus_rain")
    for k in range(5200):
        Br.box((rng.uniform(-80, 60), rng.uniform(-30, 40), rng.uniform(0, 40)),
               (0.02, 0.02, rng.uniform(0.9, 1.6)), M["rainm"])
    obs = Br.build(shadows=False)
    p = LT._pivot("sus_rain_p", (0, 0, 0), obs)
    LT._cyclic(p, "location", [(0, (0.0, 0.0, 0.0)), (12, (0.5, 0.0, -40.0))])
    for ob in obs:
        c = ob.copy(); c.location = (ob.location[0], ob.location[1], ob.location[2] + 40.0)
        bpy.context.scene.collection.objects.link(c); c.parent = p
    # splashes on the ground (tiny white rings that blink)
    Bs = Batch("sus_splash")
    for k in range(500):
        Bs.box((rng.uniform(-70, 50), rng.uniform(-3, 28), 0.2), (0.25, 0.25, 0.02), M["rainm"])
    Bs.build(shadows=False)
    # ---- the crime scene at the principal's house (x -38)
    _kit_prop("police_car:on", (-46.0, 12.0, 0.0), yaw=8)
    _kit_prop("police_car:on", (-58.0, 19.5, 0.0), yaw=-172)
    for (x, y, yaw, L) in ((-50.0, 4.3, 0, 12.0), (-38.0, 4.3, 0, 12.0), (-26.0, 4.3, 0, 12.0),
                           (-38.0, -5.0, 0, 8.0), (-44.5, -8.5, 90, 7.0), (-31.5, -8.5, 90, 7.0)):
        _kit_prop("tape:%g" % L, (x, y, 0.16), yaw=yaw)
    for (x, y) in ((-44.0, 5.4), (-40.5, 6.0), (-35.0, 5.6), (-31.0, 6.2), (-38.0, 2.6)):
        _kit_prop("cone", (x, y, 0.16 if y < 4.5 else 0.06))
    for (x, y, n) in ((-37.0, -2.0, 1), (-39.6, -6.6, 2)):                      # yellow evidence markers
        B = Batch("sus_marker%d" % n)
        B.box((x, y, 0.45), (0.8, 0.5, 0.6), M["marker"])
        B.box((x, y + 0.26, 0.5), (0.3, 0.02, 0.3), M["black"])
        B.build()
    _kit_prop("photo:principal", (-38.4, 1.4, 0.17), yaw=18, scale=0.8)         # the photo left behind
    # flood lamp on a tripod lighting the porch
    F = Batch("sus_flood")
    for a in (0, 120, 240):
        F.box((-33.0 + math.cos(math.radians(a)) * 0.8, -6.0 + math.sin(math.radians(a)) * 0.8, 2.5), (0.12, 0.12, 5.0),
              M["iron"], yaw=a)
    F.box((-33.0, -6.0, 5.2), (1.4, 0.8, 1.0), M["iron"])
    F.box((-33.0, -6.45, 5.2), (1.1, 0.05, 0.7), M["flood"])
    F.build()
    L = bpy.data.lights.new("sus_flood_l", "SPOT")
    L.energy = 12000.0; L.color = (0.92, 0.95, 1.0); L.spot_size = math.radians(70); L.spot_blend = 0.3
    L.shadow_soft_size = 0.4
    ob = bpy.data.objects.new("sus_flood_l", L); bpy.context.scene.collection.objects.link(ob)
    ob.location = (-33.0, -6.6, 5.2); ob.rotation_euler = (math.radians(70), 0, math.radians(200))
    # security camera on a pole by the curb (and one on Milo's porch)
    P = Batch("sus_pole")
    P.box((-54.0, 4.6, 5.0), (0.3, 0.3, 10.0), M["iron"])
    P.build()
    _kit_prop("cctv", (-54.0, 4.2, 9.6), yaw=180)
    # big red/blue wash from the police cars over the whole scene (flashing, offset), and lightning
    for (x, y, col, ph) in ((-46, 14, "#ff2030", 0), (-28, 21, "#2050ff", 6), (-40, 8, "#2050ff", 0), (-34, 10, "#ff2030", 6)):
        lo = point((x, y, 7.0), col, 0.0, 6.0)
        try:
            lo.data.use_shadow = False
        except AttributeError:
            pass
        keys = [(0, 0.0), (ph, 1400.0), (ph + 3, 0.0), (12, 0.0)] if ph else [(0, 1400.0), (3, 0.0), (12, 1400.0)]
        _cycles(lo.data, keys)
    Bb = Batch("sus_bolt")
    x, z = 30.0, 140.0
    for j in range(9):
        nx, nz = x + rng.uniform(-6, 6), z - rng.uniform(8, 12)
        Bb.box(((x + nx) / 2, -160, (z + nz) / 2), (1.6, 1.6, math.hypot(nx - x, nz - z)), M["bolt"])
        if j in (3, 6):
            Bb.box((nx + 4, -160, nz - 4), (1.0, 1.0, 9), M["bolt"])
        x, z = nx, nz
    bobs = Bb.build(shadows=False)
    bp = LT._pivot("sus_bolt_p", (0, 0, 0), bobs)
    LT._cyclic(bp, "scale", [(0, (0, 0, 0)), (59, (0, 0, 0)), (60, (1, 1, 1)), (62, (1, 1, 1)), (63, (0, 0, 0)),
                             (64, (1, 1, 1)), (66, (0, 0, 0)), (120, (0, 0, 0))])
    fl = point((10, -40, 80), "#cfe0ff", 0.0, 30.0)
    _cycles(fl.data, [(0, 0), (59, 0), (60, 2.4e6), (62, 0.9e6), (63, 0), (64, 1.6e6), (66, 0), (120, 0)])
    S.ground_fog("sus_fog", lk, "#4a5670", strength=1.2,
                 layers=((0.4, 0.3, 0.05), (1.6, 0.22, 0.04), (3.5, 0.15, 0.03), (7.0, 0.09, 0.02)))
