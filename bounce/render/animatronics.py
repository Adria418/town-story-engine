"""NIGHT SHIFT: our own pizza-place animatronics, worn as a costume over a plain fur-coloured avatar so they walk,
run and turn like any character.  wear item "anim_bear" / "anim_hen" / "anim_bunny" / "anim_dog".

  Benny the Bear   teal fur, cream muzzle, a chef's hat with an orange band, an orange neckerchief, a pizza-slice badge
  Clucky the Hen   white feathers, red comb and wattle, a yellow beak, a red checked apron, roller skates
  Bongo the Bunny  lime fur, one tall ear and one snapped ear hanging by its wires, buck teeth, star shades, bongo drums
  Dash the Dog     white with black spots, floppy black ears, racing goggles, a blue racing bib, a torn cheek

All four: a big rounded mascot head over the avatar's head, glowing pupils (they stay lit in the dark), a row of
square teeth on a hinged jaw line, metal rings at the wrists and ankles and bolts on the jaw, so they read as machines.
Front is +y (the avatar faces +y in its own space).
"""
import math
import bpy
from mathutils import Vector

_M = {}


def _mat(bsets, col, rough=0.55, emit=0.0, metal=False):
    key = (col, rough, emit, metal)
    if key not in _M:
        m = bsets.mat("anim_%s_%d_%d" % (col.strip("#"), int(rough * 100), int(emit * 10)), col, rough, emit=emit)
        if metal:
            b = m.node_tree.nodes["Principled BSDF"]
            b.inputs["Metallic"].default_value = 0.85
        _M[key] = m
    return _M[key]


def _bbox(ob):
    bb = [Vector(c) for c in ob.bound_box]
    lo = Vector((min(c.x for c in bb), min(c.y for c in bb), min(c.z for c in bb)))
    hi = Vector((max(c.x for c in bb), max(c.y for c in bb), max(c.z for c in bb)))
    return lo, hi


class _Kit:
    def __init__(self, aname, rig, bsets, to_rig):
        self.aname, self.rig, self.bsets, self.to_rig = aname, rig, bsets, to_rig

    def _fin(self, o, part, m, smooth=True, bevel=0.0):
        o.data.materials.append(m)
        if smooth:
            for p in o.data.polygons:
                p.use_smooth = True
        if bevel:
            bv = o.modifiers.new("b", "BEVEL"); bv.width = bevel; bv.segments = 3
        o.name = "%s_anim" % self.aname
        par = self.rig["parts"].get(part)
        loc = o.location.copy(); rot = o.rotation_euler.copy()
        o.parent = par; o.location = loc; o.rotation_euler = rot
        self.to_rig(o, self.rig)
        return o

    def ball(self, part, loc, r, col, sc=(1, 1, 1), rot=(0, 0, 0), emit=0.0, rough=0.55, seg=20):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=max(8, seg // 2), radius=r, location=loc,
                                             rotation=rot)
        o = bpy.context.active_object; o.scale = sc
        return self._fin(o, part, _mat(self.bsets, col, rough, emit))

    def box(self, part, loc, size, col, rot=(0, 0, 0), bevel=0.0, emit=0.0, rough=0.55, metal=False):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
        o = bpy.context.active_object; o.scale = size
        return self._fin(o, part, _mat(self.bsets, col, rough, emit, metal), smooth=bevel > 0, bevel=bevel)

    def cyl(self, part, loc, r, depth, col, rot=(0, 0, 0), emit=0.0, rough=0.5, metal=False, verts=24, r2=None):
        if r2 is None:
            bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
        else:
            bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=depth, location=loc, rotation=rot)
        o = bpy.context.active_object
        return self._fin(o, part, _mat(self.bsets, col, rough, emit, metal))


R90 = math.radians(90)


def wear_anim(aname, rig, kind, bsets, to_rig):
    k = _Kit(aname, rig, bsets, to_rig)
    head, tor = rig["parts"].get("Head"), rig["parts"].get("Torso")
    if head is None or tor is None:
        return
    lo, hi = _bbox(head)
    w, hh = hi.x - lo.x, hi.z - lo.z
    cx, cy, cz = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2, (lo.z + hi.z) / 2 + hh * 0.06
    fur, muz, accent, pupil = {
        "bear": ("#2f9e8f", "#f4e3b5", "#ff7a1a", "#fff4c2"),
        "hen": ("#f6f2ea", "#ffd24a", "#e2283a", "#ffe08a"),
        "bunny": ("#7ed957", "#fff3c4", "#7c3aed", "#d9ffd0"),
        "dog": ("#eeeae2", "#ffffff", "#1d4ed8", "#ffd1d1"),
    }[kind]
    HW, HD, HH = w * 1.36, w * 1.24, hh * 1.3            # the mascot head
    k.box("Head", (cx, cy, cz), (HW, HD, HH), fur, bevel=w * 0.3, rough=0.85)
    fy = cy + HD / 2                                      # front of the head
    ez = cz + HH * 0.14
    # eyes: big white balls with dark rims, glowing pupils, heavy lids for the creepy look
    for sx in (-1, 1):
        ex = cx + sx * HW * 0.21
        k.ball("Head", (ex, fy - w * 0.06, ez), w * 0.2, "#22201e", sc=(1, 0.55, 1))
        k.ball("Head", (ex, fy - w * 0.03, ez), w * 0.175, "#fbfbf5", sc=(1, 0.6, 1), rough=0.25)
        k.ball("Head", (ex - sx * w * 0.02, fy + w * 0.055, ez - w * 0.02), w * 0.095, "#0c0a0a", sc=(1, 0.42, 1),
               rough=0.2)                                                  # big black pupil...
        k.ball("Head", (ex - sx * w * 0.02, fy + w * 0.085, ez - w * 0.02), w * 0.042, pupil, sc=(1, 0.5, 1),
               emit=6.0, rough=0.2)                                        # ...with a glowing dot
        k.ball("Head", (ex, fy - w * 0.02, ez + w * 0.15), w * 0.19, fur, sc=(1.05, 0.62, 0.36),
               rot=(math.radians(-8), 0, sx * math.radians(-12)), rough=0.85)                # heavy brow lid
    # jaw: a dark mouth slot with square teeth, and bolts on the hinge
    mz = cz - HH * 0.22
    k.box("Head", (cx, fy - w * 0.02, mz), (HW * 0.56, w * 0.16, w * 0.14), "#1c1214")
    for t in range(6):
        tx = cx - HW * 0.24 + t * HW * 0.096
        k.box("Head", (tx, fy + w * 0.035, mz + w * 0.045), (w * 0.07, w * 0.05, w * 0.06), "#f3eedf", bevel=0.01)
        k.box("Head", (tx, fy + w * 0.035, mz - w * 0.05), (w * 0.07, w * 0.05, w * 0.05), "#e8e1cf", bevel=0.01)
    for sx in (-1, 1):
        k.cyl("Head", (cx + sx * HW / 2, cy + HD * 0.12, mz), w * 0.07, w * 0.06, "#8d939c", rot=(0, R90, 0), metal=True)
        k.cyl("Head", (cx + sx * (HW / 2 + w * 0.03), cy + HD * 0.12, mz), w * 0.035, w * 0.04, "#5b616a",
              rot=(0, R90, 0), metal=True)

    tlo, thi = _bbox(tor)
    tw, th = thi.x - tlo.x, thi.z - tlo.z
    tcx, tcz, tfy = (tlo.x + thi.x) / 2, (tlo.z + thi.z) / 2, thi.y
    for part in ("Left Arm", "Right Arm", "Left Leg", "Right Leg"):    # metal rings at wrists and ankles
        ob = rig["parts"].get(part)
        if ob is None:
            continue
        a, b = _bbox(ob)
        pw = max(b.x - a.x, b.y - a.y)
        z = a.z + (b.z - a.z) * (0.2 if "Arm" in part else 0.1)
        k.cyl(part, ((a.x + b.x) / 2, (a.y + b.y) / 2, z), pw * 0.58, pw * 0.14, "#9aa1ab", metal=True, rough=0.3)

    if kind == "bear":
        k.ball("Head", (cx, fy + w * 0.02, cz - HH * 0.12), w * 0.36, muz, sc=(1.25, 0.62, 0.78), rough=0.8)
        k.ball("Head", (cx, fy + w * 0.2, cz - HH * 0.02), w * 0.11, "#1b1414", sc=(1.4, 0.8, 0.9), rough=0.3)
        for sx in (-1, 1):                                                 # round ears
            k.ball("Head", (cx + sx * HW * 0.4, cy, cz + HH * 0.5), w * 0.22, fur, sc=(1, 0.5, 1), rough=0.85)
            k.ball("Head", (cx + sx * HW * 0.4, cy + w * 0.07, cz + HH * 0.5), w * 0.13, muz, sc=(1, 0.3, 1))
        top = cz + HH / 2                                                  # chef's hat
        k.cyl("Head", (cx, cy, top + w * 0.16), w * 0.42, w * 0.34, "#fbfaf6", rough=0.9)
        k.cyl("Head", (cx, cy, top + w * 0.04), w * 0.44, w * 0.1, accent, rough=0.6)
        for j, (dx, dy) in enumerate(((0, 0), (-0.25, 0.05), (0.25, -0.03), (0.05, 0.22), (-0.06, -0.24))):
            k.ball("Head", (cx + dx * w, cy + dy * w, top + w * 0.42), w * 0.26, "#fbfaf6", rough=0.9)
        k.cyl("Torso", (tcx, tlo.y + (thi.y - tlo.y) / 2, thi.z - th * 0.02), tw * 0.5, th * 0.14, accent,
              r2=tw * 0.36, rough=0.7)                                     # neckerchief
        k.box("Torso", (tcx, tfy + 0.03, thi.z - th * 0.22), (tw * 0.2, 0.06, th * 0.28), accent,
              rot=(0, 0, 0), bevel=0.02)
        k.ball("Torso", (tcx, tfy + 0.02, tcz - th * 0.12), tw * 0.33, muz, sc=(1, 0.18, 1.15), rough=0.85)  # belly
        k.box("Torso", (tcx - tw * 0.26, tfy + 0.06, tcz + th * 0.18), (tw * 0.16, 0.05, tw * 0.16), "#ffc93c",
              rot=(0, math.radians(45), 0))                                # pizza-slice badge
        k.ball("Torso", (tcx - tw * 0.26, tfy + 0.09, tcz + th * 0.2), tw * 0.03, "#d6342c")
    elif kind == "hen":
        k.cyl("Head", (cx, fy + w * 0.14, cz - HH * 0.02), w * 0.22, w * 0.42, muz, rot=(-R90, 0, 0), r2=0.0, rough=0.4)
        k.cyl("Head", (cx, fy + w * 0.1, cz - HH * 0.14), w * 0.15, w * 0.3, "#f0a81c", rot=(-R90, 0, 0), r2=0.0,
              rough=0.4)
        k.ball("Head", (cx, fy + w * 0.02, cz - HH * 0.3), w * 0.12, accent, sc=(0.8, 0.6, 1.3))     # wattle
        for j in range(3):                                                 # comb
            k.ball("Head", (cx, cy + (j - 1) * w * 0.22, cz + HH / 2 + w * 0.1 + (0.06 if j == 1 else 0) * w),
                   w * 0.16, accent, sc=(0.6, 1, 1.1))
        for sx in (-1, 1):                                                 # cheek feather tufts
            k.ball("Head", (cx + sx * HW * 0.5, cy + w * 0.1, cz + HH * 0.05), w * 0.14, fur, sc=(0.6, 1, 1.4),
                   rot=(0, sx * math.radians(25), 0), rough=0.9)
        k.box("Torso", (tcx, tfy + 0.04, tcz - th * 0.1), (tw * 0.78, 0.06, th * 0.72), accent, bevel=0.02)  # apron
        for i in range(4):
            for j in range(4):
                if (i + j) % 2 == 0:
                    k.box("Torso", (tcx - tw * 0.29 + i * tw * 0.195, tfy + 0.075, tcz - th * 0.37 + j * th * 0.17),
                          (tw * 0.18, 0.02, th * 0.15), "#fbf4ea")
        k.box("Torso", (tcx, tfy + 0.04, tcz + th * 0.3), (tw * 0.85, 0.07, th * 0.06), "#fbf4ea")
        for part in ("Left Leg", "Right Leg"):                             # roller skates
            ob = rig["parts"].get(part)
            a, b = _bbox(ob)
            lx, ly = (a.x + b.x) / 2, (a.y + b.y) / 2
            k.box(part, (lx, ly + 0.08, a.z + 0.05), (b.x - a.x + 0.06, b.y - a.y + 0.3, 0.14), "#ff5fa2", bevel=0.04)
            for dy in (-0.28, 0.42):
                for sx in (-1, 1):
                    k.cyl(part, (lx + sx * (b.x - a.x) * 0.42, ly + dy, a.z - 0.07), 0.11, 0.1, "#fff27a",
                          rot=(0, R90, 0), emit=0.3)
    elif kind == "bunny":
        k.ball("Head", (cx, fy + w * 0.03, cz - HH * 0.12), w * 0.3, muz, sc=(1.25, 0.55, 0.75), rough=0.8)
        k.ball("Head", (cx, fy + w * 0.17, cz - HH * 0.04), w * 0.07, "#ff7ab8", sc=(1.3, 0.8, 0.9))
        for sx in (-1, 1):                                                 # buck teeth
            k.box("Head", (cx + sx * w * 0.055, fy + w * 0.08, mz - w * 0.02), (w * 0.1, w * 0.05, w * 0.18),
                  "#fffdf5", bevel=0.01)
        top = cz + HH / 2
        k.box("Head", (cx - HW * 0.24, cy, top + w * 0.6), (w * 0.26, w * 0.12, w * 1.2), fur, bevel=w * 0.1,
              rot=(0, math.radians(-6), 0), rough=0.85)                    # the tall ear
        k.box("Head", (cx - HW * 0.24, cy + w * 0.05, top + w * 0.6), (w * 0.14, w * 0.04, w * 0.95), "#ffb3d1",
              rot=(0, math.radians(-6), 0))
        k.box("Head", (cx + HW * 0.24, cy, top + w * 0.2), (w * 0.26, w * 0.12, w * 0.4), fur, bevel=w * 0.08,
              rough=0.85)                                                  # the snapped ear: a stump...
        for c, dx in (("#e11d48", -0.04), ("#2563eb", 0.0), ("#facc15", 0.04)):     # ...its wires...
            k.cyl("Head", (cx + HW * 0.24 + dx * w + w * 0.12, cy, top + w * 0.36), w * 0.018, w * 0.3, c,
                  rot=(0, math.radians(60), 0), emit=0.2)
        k.box("Head", (cx + HW * 0.24 + w * 0.42, cy, top + w * 0.06), (w * 0.26, w * 0.12, w * 0.8), fur,
              bevel=w * 0.08, rot=(0, math.radians(118), 0), rough=0.85)  # ...and the ear hanging off them
        for sx in (-1, 1):                                                 # star shades pushed up on the forehead
            k.cyl("Head", (cx + sx * HW * 0.22, fy - w * 0.02, top - w * 0.06), w * 0.16, w * 0.05, accent,
                  rot=(R90, 0, 0), verts=5, emit=0.3)
        k.box("Head", (cx, fy - w * 0.02, top - w * 0.06), (HW * 0.2, w * 0.04, w * 0.04), accent)
        k.box("Torso", (tcx, tfy + 0.02, tcz), (tw * 0.03, 0.04, th * 1.05), "#5b3b1f",
              rot=(0, math.radians(38), 0))                                # drum strap
        for sx in (-1, 1):                                                 # bongo drums at the belly
            dx = tcx + sx * tw * 0.2
            k.cyl("Torso", (dx, tfy + tw * 0.2, tlo.z + th * 0.18), tw * (0.2 if sx < 0 else 0.16), th * 0.32,
                  "#b5652b", rough=0.45)
            k.cyl("Torso", (dx, tfy + tw * 0.2, tlo.z + th * 0.35), tw * (0.205 if sx < 0 else 0.165), th * 0.03,
                  "#fbefd5", rough=0.8)
            k.cyl("Torso", (dx, tfy + tw * 0.2, tlo.z + th * 0.12), tw * (0.21 if sx < 0 else 0.17), th * 0.04,
                  "#e9c46a", metal=True)
        k.ball("Torso", (tcx, tfy + 0.02, tcz + th * 0.12), tw * 0.28, muz, sc=(1, 0.16, 1), rough=0.85)
    elif kind == "dog":
        k.ball("Head", (cx, fy + w * 0.12, cz - HH * 0.12), w * 0.33, muz, sc=(1.0, 1.0, 0.7), rough=0.8)  # snout
        k.ball("Head", (cx, fy + w * 0.42, cz - HH * 0.04), w * 0.11, "#141010", sc=(1.4, 0.9, 0.9), rough=0.3)
        k.box("Head", (cx + w * 0.1, fy + w * 0.3, cz - HH * 0.32), (w * 0.14, w * 0.2, w * 0.03), "#ff6b8a",
              rot=(math.radians(-25), 0, 0), bevel=0.01)                   # tongue out
        for sx in (-1, 1):                                                 # floppy black ears
            k.box("Head", (cx + sx * (HW / 2 + w * 0.04), cy, cz + HH * 0.05), (w * 0.12, w * 0.38, w * 0.72),
                  "#1a1717", bevel=w * 0.05, rot=(0, sx * math.radians(12), 0), rough=0.85)
        for (sx, sz, r) in ((-0.32, 0.36, 0.1), (0.35, -0.05, 0.08), (0.12, 0.42, 0.06), (-0.4, -0.18, 0.07)):
            k.ball("Head", (cx + sx * HW, fy - w * 0.02, cz + sz * HH), w * r, "#1a1717", sc=(1, 0.3, 1))  # spots
        k.ball("Head", (cx + HW * 0.36, fy - w * 0.01, cz - HH * 0.2), w * 0.11, "#7b828c", sc=(1, 0.3, 0.8),
               rough=0.3)                                                  # torn cheek: metal underneath
        for j in range(3):
            k.cyl("Head", (cx + HW * 0.31 + j * w * 0.05, fy + w * 0.02, cz - HH * 0.2), w * 0.012, w * 0.1,
                  ("#e11d48", "#2563eb", "#facc15")[j], rot=(R90, 0, 0))
        top = cz + HH / 2                                                  # racing goggles on the forehead
        k.box("Head", (cx, cy, top - w * 0.12), (HW * 1.02, HD * 1.02, w * 0.08), "#2b2b2b", bevel=0.01)
        for sx in (-1, 1):
            k.cyl("Head", (cx + sx * HW * 0.2, fy, top - w * 0.12), w * 0.13, w * 0.08, "#c7ccd4", rot=(R90, 0, 0),
                  metal=True, rough=0.25)
            k.cyl("Head", (cx + sx * HW * 0.2, fy + w * 0.04, top - w * 0.12), w * 0.1, w * 0.02, "#7dd3fc",
                  rot=(R90, 0, 0), emit=0.6, rough=0.1)
        k.box("Torso", (tcx, tfy + 0.04, tcz), (tw * 0.66, 0.05, th * 0.56), accent, bevel=0.02)   # racing bib
        k.cyl("Torso", (tcx, tfy + 0.075, tcz), tw * 0.18, 0.02, "#ffffff", rot=(R90, 0, 0), verts=32)
        k.box("Torso", (tcx + tw * 0.02, tfy + 0.095, tcz + tw * 0.1), (tw * 0.16, 0.02, tw * 0.04), accent)  # a "7"
        k.box("Torso", (tcx + tw * 0.03, tfy + 0.095, tcz - tw * 0.03), (tw * 0.04, 0.02, tw * 0.25), accent,
              rot=(0, math.radians(-22), 0))
        k.cyl("Torso", (tcx, (tlo.y + thi.y) / 2, thi.z - th * 0.03), tw * 0.5, th * 0.1, "#e11d48", rough=0.6)
        k.box("Torso", (tcx + tw * 0.3, tlo.y - 0.25, thi.z - th * 0.18), (tw * 0.18, 0.5, th * 0.12), "#e11d48",
              rot=(math.radians(-20), 0, math.radians(15)), bevel=0.02)  # scarf tail flying back
        for (sx, sz) in ((-0.3, 0.3), (0.32, -0.25), (-0.2, -0.38)):
            k.ball("Torso", (tcx + sx * tw, tfy + 0.01, tcz + sz * th), tw * 0.08, "#1a1717", sc=(1, 0.2, 1))
