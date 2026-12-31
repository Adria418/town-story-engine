"""Prop library (Blender side): chunky, bevelled, Roblox-style props built from code. Sizes and hand grips:
core/propinfo.py. Every builder makes its parts around a root empty: base at z = 0, front facing +y, 1 unit = 1 stud.

    root = build("cookie_jar")            # -> empty with the parts parented to it
"""
import math
import random

import bmesh
import bpy

import sets as S

_MATS = {}


def _m(color, rough=0.5, emit=0.0, spec=0.35):
    key = (color, rough, emit)
    if key not in _MATS:
        _MATS[key] = S.mat("prop_%s" % color.strip("#"), color, rough, emit, spec)
    return _MATS[key]


class Kit:
    def __init__(self, name):
        self.root = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(self.root)
        self.name = name

    def _ob(self, bm, color, loc, rot, rough, emit, bevel, smooth):
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        if smooth:
            for p in me.polygons:
                p.use_smooth = True
        me.materials.append(_m(color, rough, emit))
        ob = bpy.data.objects.new(self.name + "_part", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = self.root
        self._last = ob
        ob.location = loc
        ob.rotation_euler = tuple(math.radians(a) for a in rot)
        if bevel:
            md = ob.modifiers.new("bevel", "BEVEL")
            md.width = bevel
            md.segments = 2
            md.limit_method = "ANGLE"
        return ob

    def objects_last(self):
        return self._last

    def box(self, size, loc, color, rot=(0, 0, 0), rough=0.5, emit=0.0, bevel=0.05):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        return self._ob(bm, color, loc, rot, rough, emit, min(bevel, min(size) * 0.3), False)

    def cyl(self, r, h, loc, color, rot=(0, 0, 0), r2=None, sides=24, rough=0.5, emit=0.0, bevel=0.03):
        """Cylinder / frustum centred on loc (axis = local z before rot)."""
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=sides, radius1=r,
                              radius2=r if r2 is None else r2, depth=h)
        return self._ob(bm, color, loc, rot, rough, emit, min(bevel, h * 0.3, r * 0.3), True)

    def torus(self, R, r, loc, color, rot=(0, 0, 0), seg=28, ring=10, rough=0.6, emit=0.0):
        bm = bmesh.new()
        rows = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            row = []
            for j in range(ring):
                b = 2 * math.pi * j / ring
                x = (R + r * math.cos(b)) * math.cos(a)
                y = (R + r * math.cos(b)) * math.sin(a)
                z = r * math.sin(b)
                row.append(bm.verts.new((x, y, z)))
            rows.append(row)
        for i in range(seg):
            for j in range(ring):
                a, b = rows[i][j], rows[(i + 1) % seg][j]
                c, d = rows[(i + 1) % seg][(j + 1) % ring], rows[i][(j + 1) % ring]
                bm.faces.new((a, b, c, d))
        return self._ob(bm, color, loc, rot, rough, emit, 0.0, True)

    def sphere(self, r, loc, color, scale=(1, 1, 1), rough=0.5, emit=0.0):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=r)
        bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
        return self._ob(bm, color, loc, (0, 0, 0), rough, emit, 0.0, True)


# ------------------------------------------------------------------ hand props

def controller(k):
    k.box((1.1, 0.55, 0.32), (0, 0, 0.16), "#2b2f3a", bevel=0.12)
    for sx in (-1, 1):
        k.box((0.36, 0.5, 0.36), (sx * 0.52, -0.15, 0.16), "#2b2f3a", rot=(0, 0, sx * 18), bevel=0.14)
    k.cyl(0.11, 0.12, (-0.28, 0.08, 0.36), "#111318")                           # sticks
    k.cyl(0.11, 0.12, (0.12, -0.1, 0.36), "#111318")
    for (x, y, c) in ((0.38, 0.14, "#ef4444"), (0.48, 0.04, "#3b82f6"), (0.28, 0.04, "#22c55e"), (0.38, -0.06, "#facc15")):
        k.cyl(0.05, 0.06, (x, y, 0.34), c, bevel=0.01)
    k.box((0.3, 0.12, 0.04), (0, 0.12, 0.33), "#60a5fa", emit=0.8, bevel=0.01)  # light bar


def mug(k):
    k.cyl(0.32, 0.8, (0, 0, 0.4), "#f8fafc", sides=24)
    k.cyl(0.27, 0.05, (0, 0, 0.78), "#5b3a1e", bevel=0.0)                       # coffee
    k.torus(0.2, 0.06, (0.36, 0, 0.42), "#f8fafc", rot=(90, 0, 0))
    k.cyl(0.325, 0.12, (0, 0, 0.5), "#ef4444", bevel=0.01)                      # stripe


def briefcase(k):
    """A brown work briefcase held by its handle."""
    k.box((0.9, 0.28, 0.66), (0, 0, -0.45), "#6b3f22", bevel=0.05)
    k.box((0.92, 0.3, 0.06), (0, 0, -0.3), "#4e2c17", bevel=0.01)
    for sx in (-1, 1):
        k.box((0.08, 0.32, 0.08), (sx * 0.25, 0, -0.32), "#d4a84a", bevel=0.01)
    k.box((0.36, 0.08, 0.08), (0, 0, -0.06), "#3a2112", bevel=0.02)
    k.box((0.06, 0.08, 0.14), (-0.16, 0, -0.1), "#3a2112", bevel=0.01)
    k.box((0.06, 0.08, 0.14), (0.16, 0, -0.1), "#3a2112", bevel=0.01)


def teddy(k):
    """A small teddy bear (a grown-up in pajamas carrying it to work)."""
    k.sphere(0.3, (0, 0, 0.35), "#b07a4a", scale=(1, 0.8, 1.1))
    k.sphere(0.22, (0, 0, 0.78), "#b07a4a")
    for sx in (-1, 1):
        k.sphere(0.09, (sx * 0.16, 0, 0.98), "#b07a4a")
        k.sphere(0.03, (sx * 0.08, -0.2, 0.82), "#1a1a1a")
    k.sphere(0.07, (0, -0.21, 0.74), "#e8c8a0")


def knife(k):
    k.box((0.16, 0.8, 0.12), (0, -0.55, 0.06), "#3a2416", bevel=0.05)            # handle
    k.box((0.2, 0.08, 0.16), (0, -0.13, 0.06), "#9ca3af", bevel=0.02)            # bolster
    k.box((0.22, 1.05, 0.03), (0, 0.45, 0.06), "#e5e7eb", rough=0.2, bevel=0.01)  # blade
    k.box((0.12, 0.25, 0.03), (0.04, 0.95, 0.06), "#e5e7eb", rot=(0, 0, 20), rough=0.2, bevel=0.01)


def soda(k):
    k.cyl(0.26, 0.95, (0, 0, 0.475), "#dc2626", sides=24, rough=0.3)
    k.cyl(0.2, 0.05, (0, 0, 0.97), "#d1d5db", rough=0.25)
    k.cyl(0.265, 0.25, (0, 0, 0.55), "#f8fafc", bevel=0.0)                       # label band


def toothbrush(k):
    k.box((0.12, 1.2, 0.1), (0, 0, 0.05), "#38bdf8", bevel=0.04)
    k.box((0.16, 0.32, 0.12), (0, 0.55, 0.15), "#f8fafc", bevel=0.03)            # bristles
    k.box((0.14, 0.2, 0.05), (0, 0.6, 0.24), "#7dd3fc", bevel=0.02)             # toothpaste


def ticket(k):
    k.box((1.0, 0.03, 0.5), (0, 0, 0.25), "#fbbf24", bevel=0.01)
    k.box((0.04, 0.035, 0.5), (0.3, 0, 0.25), "#b45309", bevel=0.0)
    k.box((0.5, 0.035, 0.12), (-0.15, 0, 0.32), "#7c2d12", bevel=0.0)


def remote(k):
    k.box((0.36, 1.2, 0.16), (0, 0, 0.08), "#1f2937", bevel=0.08)
    k.cyl(0.07, 0.04, (0, 0.42, 0.17), "#ef4444", bevel=0.01)
    for i in range(3):
        for j in range(2):
            k.box((0.08, 0.08, 0.03), (-0.07 + j * 0.14, 0.1 - i * 0.16, 0.17), "#9ca3af", bevel=0.01)


def remote_floor(k):
    remote(k)


def cookie(k):
    k.cyl(0.28, 0.12, (0, 0, 0.06), "#c98a4b", sides=20, bevel=0.04)
    rng = random.Random(3)
    for _ in range(5):
        k.box((0.06, 0.06, 0.04), (rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 0.13), "#3b2314", bevel=0.01)


def pizza_slice(k):
    me = bmesh.new()
    v = [me.verts.new(p) for p in ((-0.5, 0.7, 0), (0.5, 0.7, 0), (0, -0.7, 0))]
    me.faces.new(v)
    ret = bmesh.ops.extrude_face_region(me, geom=me.faces[:])
    for vv in [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]:
        vv.co.z = 0.08
    k._ob(me, "#f59e0b", (0, 0, 0), (0, 0, 0), 0.6, 0.0, 0.02, False)
    k.box((1.0, 0.18, 0.14), (0, 0.66, 0.07), "#d97706", bevel=0.06)             # crust
    for (x, y) in ((-0.15, 0.3), (0.15, 0.25), (0.0, -0.05), (0.05, 0.45)):
        k.cyl(0.09, 0.03, (x, y, 0.1), "#b91c1c", bevel=0.0)                     # pepperoni


def homework(k):
    k.box((1.3, 1.7, 0.08), (0, 0, 0.04), "#2563eb", bevel=0.03)                 # notebook cover
    k.box((1.2, 1.6, 0.04), (0.02, 0, 0.09), "#f8fafc", bevel=0.01)
    for i in range(6):
        k.box((1.0, 0.025, 0.005), (0.05, 0.6 - i * 0.22, 0.112), "#93c5fd", bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.3, -0.1, 0.16), "#facc15", rot=(0, 0, 30), bevel=0.02)  # pencil


def homework_desk(k):
    for i, (dx, dy, r) in enumerate(((0, 0, 0), (0.25, 0.1, 12), (-0.3, -0.05, -9))):
        k.box((1.2, 1.55, 0.02), (dx, dy, 0.012 + i * 0.022), "#f8fafc", rot=(0, 0, r), bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.5, 0.2, 0.1), "#facc15", rot=(0, 0, 30), bevel=0.02)


# ------------------------------------------------------------------ table / floor props

def lamp(k):
    k.cyl(0.55, 0.15, (0, 0, 0.075), "#374151", bevel=0.05)
    k.cyl(0.08, 2.2, (0, 0, 1.25), "#9ca3af")
    k.cyl(0.65, 0.8, (0, 0, 2.7), "#fde68a", r2=0.38, rough=0.8, emit=0.6)
    k.sphere(0.2, (0, 0, 2.45), "#fff7d6", emit=2.0)


def lamp_broken(k):
    k.cyl(0.55, 0.15, (-0.6, 0.2, 0.075), "#374151", bevel=0.05)                  # base on its side
    k.cyl(0.08, 2.0, (0.2, -0.1, 0.12), "#9ca3af", rot=(0, 90, 25))               # pole lying down
    k.cyl(0.65, 0.8, (1.2, -0.4, 0.45), "#fde68a", r2=0.38, rot=(80, 0, 40), rough=0.8)   # shade tipped over
    rng = random.Random(7)
    for _ in range(6):                                                             # bulb glass shards
        s = rng.uniform(0.1, 0.22)
        k.box((s, s * 0.7, 0.03), (rng.uniform(-1.2, 1.4), rng.uniform(-1.0, 1.0), 0.02), "#e0f2fe",
              rot=(0, 0, rng.uniform(0, 90)), rough=0.15, bevel=0.0)


def mud(k):
    k.cyl(1.4, 0.04, (0, 0, 0.02), "#5b3a1e", sides=14, rough=0.9, bevel=0.0)
    k.cyl(0.8, 0.045, (1.2, 0.6, 0.022), "#4a2e17", sides=11, rough=0.9, bevel=0.0)
    for i in range(4):                                                              # muddy footprints leading off
        side = 0.35 if i % 2 else -0.35
        k.box((0.45, 0.75, 0.02), (1.6 + i * 0.75, -0.6 + side * 0.3, 0.012), "#5b3a1e", rot=(0, 0, -70), rough=0.9,
              bevel=0.0)


def cookie_jar(k):
    k.cyl(0.6, 1.2, (0, 0, 0.6), "#bfe3f5", rough=0.15, sides=28)                  # glass
    k.cyl(0.66, 0.2, (0, 0, 1.3), "#b45309", sides=28)                             # lid
    k.sphere(0.16, (0, 0, 1.48), "#92400e")
    k.box((0.7, 0.04, 0.35), (0, 0.6, 0.65), "#fef3c7", bevel=0.02)                # label
    k.box((0.5, 0.045, 0.08), (0, 0.61, 0.7), "#b45309", bevel=0.0)


def plates_broken(k):
    rng = random.Random(11)
    for _ in range(9):
        s = rng.uniform(0.3, 0.7)
        x, y = rng.uniform(-1.4, 1.4), rng.uniform(-1.1, 1.1)
        k.box((s, s * 0.6, 0.05), (x, y, 0.03), "#f8fafc", rot=(rng.uniform(-8, 8), 0, rng.uniform(0, 180)), rough=0.7,
              bevel=0.01)
        k.box((s * 0.9, 0.04, 0.055), (x, y + s * 0.25, 0.035), "#2563eb", rot=(0, 0, rng.uniform(0, 180)), bevel=0.0)
    k.cyl(0.5, 0.06, (1.0, -0.8, 0.03), "#f8fafc", r2=0.4, rough=0.7)               # one plate still whole


def tray(k):
    k.box((1.8, 1.3, 0.1), (0, 0, 0.05), "#ff7a59", bevel=0.05)
    for sx in (-1, 1):
        k.box((0.08, 1.3, 0.16), (sx * 0.86, 0, 0.12), "#e8663f", bevel=0.03)
    k.cyl(0.35, 0.08, (-0.45, 0.15, 0.14), "#f8fafc", rough=0.6)                     # plate
    k.sphere(0.24, (-0.45, 0.15, 0.24), "#fbbf24", scale=(1, 1, 0.5))               # mac and cheese
    k.box((0.55, 0.4, 0.22), (0.35, 0.25, 0.21), "#7cb342", bevel=0.06)              # salad cup
    k.box((0.3, 0.3, 0.45), (0.45, -0.35, 0.32), "#f8fafc", bevel=0.05)              # milk carton
    k.box((0.31, 0.31, 0.12), (0.45, -0.35, 0.4), "#3b82f6", bevel=0.02)
    k.box((0.5, 0.35, 0.1), (-0.3, -0.35, 0.15), "#c98a4b", bevel=0.04)              # cookie


def plate_stack(k):
    for i in range(5):
        k.cyl(0.75, 0.08, (0, 0, 0.05 + i * 0.1), "#f8fafc", r2=0.65, rough=0.7)
        k.cyl(0.76, 0.02, (0, 0, 0.08 + i * 0.1), "#60a5fa", bevel=0.0)


def pizza_box(k):
    k.box((2.4, 2.4, 0.3), (0, 0, 0.15), "#d4a373", rough=0.8)
    k.box((2.4, 0.06, 2.4), (0, -1.2, 1.3), "#d4a373", rot=(-15, 0, 0), rough=0.8)  # open lid
    k.box((1.2, 0.07, 0.5), (0, -1.22, 1.6), "#dc2626", rot=(-15, 0, 0), rough=0.8)
    k.cyl(1.05, 0.08, (0, 0, 0.34), "#d97706")
    k.cyl(0.95, 0.06, (0, 0, 0.39), "#f59e0b")
    for a in range(8):
        r = 0.55 if a % 2 else 0.3
        k.cyl(0.13, 0.04, (r * math.cos(a), r * math.sin(a), 0.43), "#b91c1c", bevel=0.0)


def nest(k):
    for i in range(3):
        k.torus(0.7 - i * 0.05, 0.16, (0, 0, 0.18 + i * 0.13), ("#7a5230", "#8b6238", "#6b4423")[i])
    k.cyl(0.62, 0.12, (0, 0, 0.12), "#6b4423")
    for (x, y) in ((-0.18, 0.1), (0.15, 0.12), (0.0, -0.18)):
        k.sphere(0.17, (x, y, 0.32), "#bfdbfe", scale=(1, 1, 1.3))                   # eggs


def night_light(k):
    k.box((0.5, 0.15, 0.5), (0, 0, 0.25), "#f8fafc", bevel=0.06)
    k.sphere(0.2, (0, 0.1, 0.3), "#fff3a0", scale=(1, 0.6, 1), emit=4.0)


def console(k):
    k.box((3.0, 1.4, 1.2), (0, 0, 0.6), "#8b5a2b", rough=0.7)                    # TV stand
    k.box((2.8, 0.25, 1.6), (0, -0.2, 2.0), "#111318", rough=0.3, bevel=0.06)     # TV
    k.box((2.5, 0.05, 1.35), (0, -0.06, 2.0), "#38bdf8", emit=1.2, bevel=0.0)     # game on screen
    k.box((1.6, 0.06, 0.35), (0, -0.04, 2.25), "#22c55e", emit=1.4, bevel=0.0)
    k.box((0.9, 0.8, 0.25), (0.6, 0.1, 1.33), "#f8fafc", bevel=0.06)              # console


def skateboard(k):
    k.box((0.8, 2.6, 0.08), (0, 0, 0.36), "#7c3aed", bevel=0.04)
    k.box((0.78, 2.4, 0.01), (0, 0, 0.405), "#1f2937", bevel=0.0)                 # grip tape
    for y in (-0.85, 0.85):
        k.box((0.6, 0.12, 0.12), (0, y, 0.26), "#9ca3af", bevel=0.02)
        for x in (-0.33, 0.33):
            k.cyl(0.12, 0.12, (x, y, 0.13), "#facc15", rot=(0, 90, 0))


def bike(k):
    for y in (-1.6, 1.6):
        k.torus(0.8, 0.12, (0, y, 0.92), "#111318", rot=(0, 90, 0))
        k.cyl(0.08, 0.2, (0, y, 0.92), "#9ca3af", rot=(0, 90, 0))
        for a in range(0, 180, 45):                                                   # spokes
            k.box((0.03, 1.5, 0.03), (0, y, 0.92), "#d1d5db", rot=(a, 0, 0), bevel=0.0)
    col = "#ef4444"
    k.box((0.14, 2.1, 0.14), (0, 0.1, 1.75), col, rot=(-8, 0, 0), bevel=0.05)        # top tube
    k.box((0.14, 1.8, 0.14), (0, -0.6, 1.25), col, rot=(38, 0, 0), bevel=0.05)        # down tube
    k.box((0.14, 0.14, 1.3), (0, -0.55, 1.55), col, rot=(-15, 0, 0), bevel=0.05)      # seat tube
    k.box((0.14, 0.14, 1.2), (0, 1.35, 1.45), col, rot=(18, 0, 0), bevel=0.05)        # fork
    k.box((0.4, 0.8, 0.14), (0, -0.75, 2.27), "#1f2937", bevel=0.06)                   # seat
    k.box((1.4, 0.12, 0.12), (0, 1.15, 2.2), "#1f2937", bevel=0.04)                    # handlebar
    k.cyl(0.18, 0.2, (0, -0.1, 0.92), "#9ca3af", rot=(0, 90, 0))                        # pedals hub


def swing_set(k):
    wood, rope = "#8b5a2b", "#d6c4a8"
    for x in (-4.8, 4.8):
        for dy in (-1.6, 1.6):
            k.box((0.35, 0.35, 7.3), (x, dy * 0.5, 3.4), wood, rot=(math.degrees(math.atan2(dy, 7.0)) * -1, 0, 0),
                  bevel=0.06)
    k.box((10.0, 0.4, 0.4), (0, 0, 6.9), wood, bevel=0.06)
    for x in (-2.2, 2.2):
        for dx in (-0.55, 0.55):
            k.cyl(0.05, 5.2, (x + dx, 0, 4.25), rope, sides=8)
        k.box((1.4, 0.6, 0.12), (x, 0, 1.6), "#ef4444" if x < 0 else "#3b82f6", bevel=0.04)   # seats


def bleachers(k):
    for i in range(4):
        z = 0.9 + i * 1.0
        y = 2.0 - i * 1.3
        k.box((12.0, 1.0, 0.18), (0, y, z), "#cbd5e1", rough=0.3, bevel=0.03)              # bench plank
        k.box((12.0, 0.12, z - 0.1), (0, y + 0.55, (z - 0.1) / 2), "#64748b", bevel=0.0)      # riser
    for x in (-5.8, -2, 2, 5.8):
        k.box((0.2, 5.4, 0.2), (x, 0.0, 2.2), "#475569", rot=(-37, 0, 0), bevel=0.03)


def stairs(k):
    for i in range(6):
        k.box((5.0, 1.0, 0.5 * (i + 1)), (0, 2.5 - i * 1.0, 0.25 * (i + 1)), "#d6d3d1", rough=0.8, bevel=0.04)
    for x in (-2.6, 2.6):
        k.box((0.15, 6.4, 0.15), (x, 0, 3.4), "#9ca3af", rot=(-26, 0, 0), bevel=0.04)       # rails
        for i in range(4):
            k.box((0.12, 0.12, 1.2), (x, 2.2 - i * 1.6, 0.5 * (2 + i * 1.6) + 0.6), "#9ca3af", bevel=0.03)


# ------------------------------------------------------------------ cooties props (2026-11-19)

def marker(k):
    # chunky cartoon marker (about 1.7x real size, so it reads in a medium shot)
    k.cyl(0.24, 1.9, (0, 0, 0.95), "#f8fafc", sides=16, bevel=0.05)                    # barrel
    k.cyl(0.26, 0.7, (0, 0, 2.15), "#16a34a", sides=16, bevel=0.05)                     # cap
    k.cyl(0.25, 0.3, (0, 0, 0.6), "#16a34a", sides=16, bevel=0.03)                      # colour band
    k.cyl(0.11, 0.24, (0, 0, 2.62), "#16a34a", r2=0.04, sides=12, bevel=0.0)            # nib


def pool_noodle(k):
    k.cyl(0.32, 5.0, (0, 1.9, 0.32), "#f472b6", rot=(90, 0, 0), sides=10, rough=0.7, bevel=0.06)
    k.cyl(0.12, 5.02, (0, 1.9, 0.32), "#be185d", rot=(90, 0, 0), sides=10, bevel=0.0)   # hollow core


def oven_mitt(k):
    k.box((0.75, 0.6, 1.0), (0, 0, 0.5), "#ef4444", rough=0.9, bevel=0.22)
    k.box((0.3, 0.45, 0.55), (0.42, 0.05, 0.62), "#ef4444", rot=(0, 25, 0), rough=0.9, bevel=0.12)  # thumb
    k.box((0.8, 0.65, 0.25), (0, 0, 0.05), "#fde68a", rough=0.9, bevel=0.08)            # cuff


def mailbag(k):
    k.box((1.5, 0.6, 1.2), (0, 0, 0.6), "#1e3a8a", rough=0.8, bevel=0.15)
    k.box((1.52, 0.62, 0.45), (0, 0.02, 1.0), "#1e40af", rough=0.8, bevel=0.1)          # flap
    for i, c in enumerate(("#f8fafc", "#fde68a", "#f8fafc")):                            # letters poking out
        k.box((0.5, 0.06, 0.4), (-0.4 + i * 0.4, -0.1, 1.3), c, rot=(0, 0, 6 - i * 6), bevel=0.01)


def megaphone(k):
    """A red-and-white megaphone held by its handle (cone points +y)."""
    k.cyl(0.18, 0.5, (0, 0, 0.25), "#222222", sides=10)                                   # handle
    k.box((0.12, 0.3, 0.12), (0, 0.18, 0.42), "#facc15", bevel=0.02)                       # trigger
    k.cyl(0.22, 0.6, (0, -0.15, 0.75), "#f8fafc", rot=(90, 0, 0), sides=16)                # mouthpiece
    k.cyl(0.25, 1.4, (0, 0.85, 0.75), "#ef4444", r2=0.62, rot=(-90, 0, 0), sides=20)       # the horn
    k.cyl(0.64, 0.12, (0, 1.58, 0.75), "#f8fafc", rot=(90, 0, 0), sides=20)                # white rim


def mic_hand(k):
    """A reporter's handheld microphone with a station flag (WEATHER 5 blue), held by the grip (head +z)."""
    k.cyl(0.13, 1.0, (0, 0, 0.5), "#1f2937", sides=12)                                      # grip
    k.box((0.42, 0.42, 0.36), (0, 0, 1.1), "#2563eb", bevel=0.04)                            # station flag cube
    k.box((0.44, 0.05, 0.2), (0, 0.22, 1.1), "#ffffff", emit=0.3)
    k.sphere(0.26, (0, 0, 1.5), "#9ca3af", rough=0.3)                                        # mesh head


def big_mirror(k):
    """LOOK UP: the barber's giant mirror, carried by its bottom handle: gold oval frame with beads, shiny glass (+y)."""
    k.cyl(0.16, 0.9, (0, 0, 0.45), "#7a4a26", sides=10)                                    # handle
    k.sphere(1.6, (0, 0, 2.6), "#d8a93a", scale=(0.82, 0.1, 1.15), rough=0.25)               # frame
    k.sphere(1.38, (0, 0.06, 2.6), "#cfe9ff", scale=(0.8, 0.08, 1.12), rough=0.02, emit=0.35)  # glass
    k.sphere(0.3, (-0.45, 0.2, 3.3), "#ffffff", scale=(0.35, 0.1, 1.5), emit=2.0)             # shine streaks
    k.sphere(0.18, (-0.05, 0.2, 3.65), "#ffffff", scale=(0.35, 0.1, 1.2), emit=2.0)
    for i in range(14):
        a = 2 * math.pi * i / 14
        k.sphere(0.13, (math.cos(a) * 1.3, 0.12, 2.6 + math.sin(a) * 1.82), "#f2c94c", rough=0.3)
    k.sphere(0.3, (0, 0.1, 4.55), "#d8a93a")


def microphone(k):
    k.cyl(0.6, 0.12, (0, 0, 0.06), "#1f2937", sides=20)
    k.cyl(0.07, 4.2, (0, 0, 2.15), "#4b5563", sides=10, bevel=0.0)
    k.cyl(0.12, 0.6, (0, 0.1, 4.35), "#111827", rot=(-25, 0, 0), sides=12)
    k.sphere(0.2, (0, 0.25, 4.65), "#9ca3af", rough=0.3)


def soccer_ball(k):
    k.sphere(0.65, (0, 0, 0.65), "#f8fafc", rough=0.4)
    for i in range(12):                                   # small dark patches spread over the whole ball
        th = math.acos(1 - 2 * (i + 0.5) / 12)
        ph = math.pi * (1 + 5 ** 0.5) * i
        x, y, z = math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)
        k.sphere(0.13, (0.6 * x, 0.6 * y, 0.65 + 0.6 * z), "#111827", rough=0.4)


def cereal_bowl(k):
    k.cyl(0.65, 0.5, (0, 0, 0.25), "#60a5fa", r2=0.8, sides=24, bevel=0.04)
    k.cyl(0.72, 0.06, (0, 0, 0.47), "#fef3c7", sides=24, bevel=0.0)                     # milk
    for i in range(9):
        a = i * 0.7
        k.torus(0.1, 0.04, (math.cos(a) * 0.4 * (i % 3) / 2, math.sin(a) * 0.4 * (i % 3) / 2, 0.52),
                ("#f59e0b", "#ef4444", "#22c55e")[i % 3], seg=10, ring=6)
    k.box((0.12, 1.1, 0.06), (0.35, 0.2, 0.62), "#d1d5db", rot=(20, 0, 30), rough=0.25, bevel=0.02)  # spoon


def wedding_arch(k):
    for x in (-3.4, 3.4):
        k.box((0.4, 0.4, 6.0), (x, 0, 3.0), "#f8fafc", bevel=0.08)
    for i in range(9):                                                                   # arched top
        a = math.radians(180 * i / 8)
        k.box((0.5, 0.5, 0.9), (-3.4 * math.cos(a), 0, 6.0 + 1.6 * math.sin(a)), "#f8fafc", rot=(0, -90 + 180 * i / 8, 0), bevel=0.08)
    for i in range(14):                                                                  # flowers
        a = math.radians(180 * i / 13)
        k.sphere(0.32, (-3.4 * math.cos(a), 0.25, 6.0 + 1.6 * math.sin(a)), ("#f9a8d4", "#fde68a", "#f8fafc")[i % 3])
    for x in (-3.4, 3.4):
        for j in range(4):
            k.sphere(0.28, (x, 0.25, 1.2 + j * 1.3), ("#f9a8d4", "#86efac")[j % 2])


def rocking_chair(k):
    wood = "#92400e"
    for x in (-0.9, 0.9):
        k.box((0.2, 2.6, 0.2), (x, 0, 0.15), wood, rot=(0, 0, 0), bevel=0.06)           # rockers
        k.box((0.2, 0.2, 1.4), (x, 0.8, 0.85), wood, bevel=0.05)
        k.box((0.2, 0.2, 3.4), (x, -0.8, 1.9), wood, rot=(-8, 0, 0), bevel=0.05)
        k.box((0.18, 1.6, 0.18), (x, 0.05, 2.3), wood, bevel=0.05)                     # arms
    k.box((2.0, 1.8, 0.25), (0, 0, 1.55), wood, bevel=0.06)                             # seat
    k.box((1.6, 0.18, 2.0), (0, -0.85, 2.9), wood, rot=(-8, 0, 0), bevel=0.06)          # back
    k.box((1.7, 1.5, 0.2), (0, 0.05, 1.75), "#dc2626", rough=0.9, bevel=0.08)           # cushion


def shelf_photo(k):
    k.box((3.0, 0.9, 0.18), (0, 0, 0), "#a16207", bevel=0.04)
    k.box((1.0, 0.12, 1.2), (-0.6, 0.0, 0.7), "#78350f", rot=(-8, 0, 0), bevel=0.04)    # frame
    k.box((0.8, 0.04, 1.0), (-0.6, 0.07, 0.7), "#93c5fd", rot=(-8, 0, 0), bevel=0.0)    # photo
    k.box((0.3, 0.05, 0.45), (-0.6, 0.1, 0.6), "#ef4444", rot=(-8, 0, 0), bevel=0.0)    # kid in the photo
    k.box((0.22, 0.05, 0.22), (-0.6, 0.1, 0.92), "#facc15", rot=(-8, 0, 0), bevel=0.0)


def sandbox(k):
    for (sx, sy, x, y) in ((9.0, 0.6, 0, 3.9), (9.0, 0.6, 0, -3.9), (0.6, 8.4, 4.2, 0), (0.6, 8.4, -4.2, 0)):
        k.box((sx, sy, 0.9), (x, y, 0.45), "#a16207", rough=0.8, bevel=0.08)
    k.box((7.8, 7.2, 0.5), (0, 0, 0.3), "#f2d48a", rough=1.0, bevel=0.0)                # sand
    k.box((1.0, 1.0, 0.8), (-2.5, 1.5, 0.75), "#ef4444", rot=(0, 0, 20), bevel=0.12)    # toy bucket
    k.box((0.4, 1.2, 0.15), (2.0, -1.8, 0.6), "#3b82f6", rot=(10, 0, -30), bevel=0.05)  # spade
    for i in range(5):                                                                   # mounds
        k.sphere(0.9, (-2.6 + i * 1.3, -0.6 + (i % 2) * 1.4, 0.45), "#ebc877", scale=(1, 1, 0.45), rough=1.0)


def slide(k):
    k.box((3.0, 3.0, 0.3), (0, -3.0, 5.0), "#f59e0b", bevel=0.08)                       # deck
    for (x, y) in ((-1.4, -4.4), (1.4, -4.4), (-1.4, -1.6), (1.4, -1.6)):
        k.cyl(0.18, 5.0, (x, y, 2.5), "#2563eb", sides=12)
    for i in range(6):                                                                   # ladder
        k.box((2.0, 0.2, 0.2), (0, -4.6, 0.8 * (i + 1)), "#2563eb", bevel=0.05)
    k.box((2.4, 8.0, 0.25), (0, 2.4, 2.6), "#ef4444", rot=(-35, 0, 0), bevel=0.06)       # chute
    for x in (-1.25, 1.25):
        k.box((0.18, 8.0, 0.6), (x, 2.4, 2.9), "#dc2626", rot=(-35, 0, 0), bevel=0.05)
    for x in (-1.4, 1.4):
        k.box((0.15, 3.0, 0.15), (x, -3.0, 6.2), "#2563eb", bevel=0.04)                 # rails


def jungle_gym(k):
    blue, yel = "#2563eb", "#facc15"
    for x in (-3.0, 0.0, 3.0):
        for y in (-1.5, 1.5):
            k.cyl(0.14, 5.0, (x, y, 2.5), blue, sides=10)
    for z in (1.6, 3.2, 4.8):
        for y in (-1.5, 1.5):
            k.cyl(0.11, 6.0, (0, y, z), yel, rot=(0, 90, 0), sides=10)
        for x in (-3.0, 0.0, 3.0):
            k.cyl(0.11, 3.0, (x, 0, z), yel, rot=(90, 0, 0), sides=10)


def exam_bed(k):
    k.box((2.6, 6.0, 0.5), (0, 0, 2.6), "#93c5fd", rough=0.7, bevel=0.12)                # padded top
    k.box((2.7, 6.1, 0.2), (0, 0, 2.3), "#e5e7eb", bevel=0.05)
    for (x, y) in ((-1.1, -2.6), (1.1, -2.6), (-1.1, 2.6), (1.1, 2.6)):
        k.box((0.25, 0.25, 2.2), (x, y, 1.1), "#9ca3af", bevel=0.04)
    k.box((2.4, 1.6, 0.2), (0, -2.3, 3.1), "#bfdbfe", rot=(-20, 0, 0), bevel=0.08)       # pillow end
    k.box((2.5, 5.8, 0.04), (0, 0.3, 2.87), "#f8fafc", rough=0.9, bevel=0.0)           # paper sheet


def medical_cabinet(k):
    k.box((4.0, 1.6, 3.2), (0, 0, 1.6), "#f8fafc", bevel=0.06)
    k.box((4.1, 1.7, 0.15), (0, 0, 3.25), "#cbd5e1", bevel=0.04)
    for x in (-1.0, 1.0):
        k.box((1.85, 0.06, 2.8), (x, 0.82, 1.6), "#e2e8f0", bevel=0.02)
        k.box((0.12, 0.1, 0.6), (x * 0.2, 0.88, 1.8), "#94a3b8", bevel=0.02)
    k.box((1.2, 0.1, 1.2), (0, 0.85, 4.6), "#f8fafc", bevel=0.04)                       # red cross sign
    k.box((0.8, 0.12, 0.25), (0, 0.9, 4.6), "#ef4444", bevel=0.0)
    k.box((0.25, 0.12, 0.8), (0, 0.9, 4.6), "#ef4444", bevel=0.0)
    k.cyl(0.3, 0.7, (1.3, 0, 3.7), "#fbbf24", sides=12)                                  # jar of lollipops
    for i in range(4):
        k.sphere(0.13, (1.15 + i * 0.1, 0.1 * (i % 2), 4.25), ("#ef4444", "#22c55e", "#3b82f6", "#f472b6")[i])



# ------------------------------------------------------------------ the maze (2026-11-20)

STONE, STONE2, GROOVE, IVY = "#8a8e93", "#9da0a3", "#55595e", "#2f8f3a"


def maze_door(k):
    """One leaf of the great gate: a 36-stud stone slab with iron bands (slides sideways to shut)."""
    k.box((7.4, 2.0, 36.0), (0, 0, 18.0), STONE, rough=0.9, bevel=0.1)
    for z in range(3, 36, 3):
        k.box((7.5, 2.06, 0.18), (0, 0, z), GROOVE, rough=0.9, bevel=0.0)
    for z in (6.0, 18.0, 30.0):
        k.box((7.6, 2.3, 0.8), (0, 0, z), "#3a3f47", rough=0.45, bevel=0.06)
        for x in (-2.8, 0.0, 2.8):
            k.sphere(0.28, (x, 1.18, z), "#2b2f36", rough=0.4)
    k.box((1.2, 0.3, 14.0), (2.4, 1.05, 22.0), IVY, rough=0.9, bevel=0.05)


def maze_slab(k):
    """A moving maze wall segment, 16 long x 3 thick x 36 tall (slides across a hall at night)."""
    k.box((16.0, 3.0, 36.0), (0, 0, 18.0), STONE, rough=0.9, bevel=0.1)
    for z in range(3, 36, 3):
        k.box((16.1, 3.06, 0.18), (0, 0, z), GROOVE, rough=0.9, bevel=0.0)
    k.box((16.6, 3.6, 0.8), (0, 0, 36.4), "#b9bcbf", rough=0.85, bevel=0.05)
    k.box((16.5, 3.5, 1.2), (0, 0, 0.6), "#3f7d36", rough=0.95, bevel=0.05)
    for (x, L) in ((-5.0, 16.0), (3.5, 11.0)):
        k.box((2.2, 3.4, L), (x, 0, 36 - L / 2), IVY, rough=0.9, bevel=0.05)


def door_leaf(k):
    """The tiny door's wooden leaf, hinged at x = 0 and extending to +x (swing it with path yaw)."""
    k.box((3.5, 0.3, 5.5), (1.8, 0, 2.75), "#7c4a24", rough=0.7, bevel=0.06)
    for z in (1.0, 4.4):
        k.box((3.6, 0.42, 0.35), (1.8, 0, z), "#3a3f47", rough=0.45, bevel=0.04)
    k.sphere(0.2, (3.1, 0.28, 2.7), "#facc15", rough=0.3)


def statue_broken(k):
    """A broken stone statue on a pedestal: legs and half a torso standing, the head on the ground."""
    k.box((4.0, 4.0, 2.4), (0, 0, 1.2), STONE2, rough=0.9, bevel=0.15)
    k.box((4.4, 4.4, 0.4), (0, 0, 2.5), STONE, rough=0.9, bevel=0.1)
    for x in (-0.6, 0.6):
        k.box((1.0, 1.0, 3.0), (x, 0, 4.2), STONE2, rough=0.9, bevel=0.1)
    k.box((2.4, 1.2, 2.0), (0, 0, 6.6), STONE2, rough=0.9, bevel=0.1)
    k.box((1.2, 1.1, 0.8), (-0.4, 0.1, 7.9), STONE2, rot=(0, 25, 10), rough=0.9, bevel=0.1)
    k.box((1.0, 1.0, 1.0), (1.5, 0.2, 3.2), STONE2, rot=(30, 10, 0), rough=0.9, bevel=0.1)
    k.box((1.6, 1.6, 1.6), (2.6, 2.0, 0.8), STONE2, rot=(15, 0, 35), rough=0.9, bevel=0.2)
    for x in (2.3, 2.9):
        k.box((0.3, 0.1, 0.3), (x, 2.75, 1.05), "#3b3f45", rot=(15, 0, 35), rough=0.9, bevel=0.0)
    k.box((1.5, 0.35, 6.0), (-1.4, 2.0, 4.0), IVY, rough=0.9, bevel=0.05)


def puddle(k):
    """A dark, shiny puddle with two ripple rings (the stomps make it ripple)."""
    k.cyl(2.2, 0.05, (0, 0, 0.04), "#1e3a5f", rough=0.05, bevel=0.0, sides=28)
    k.cyl(1.4, 0.06, (0.4, -0.5, 0.045), "#27507d", rough=0.04, bevel=0.0, sides=24)
    k.torus(1.0, 0.05, (0.3, 0.2, 0.08), "#9cc3e6", rough=0.1)
    k.torus(1.6, 0.04, (0.3, 0.2, 0.08), "#7ea7cf", rough=0.1)


def fallen_slab(k):
    """A big wall slab fallen against the wall behind it (-y), leaving a low gap underneath to hide in."""
    k.box((9.0, 1.6, 9.5), (0, -1.8, 3.6), STONE, rot=(-48, 0, 0), rough=0.9, bevel=0.12)
    for (x, y, sz) in ((-4.0, 1.2, 1.2), (4.2, 0.8, 1.0), (3.4, 2.0, 0.7), (-3.0, 2.1, 0.6)):
        k.box((sz, sz, sz), (x, y, sz / 2), STONE2, rot=(0, 0, 25), rough=0.9, bevel=0.1)
    k.box((2.0, 0.4, 5.0), (-2.5, -0.2, 6.0), IVY, rot=(-48, 0, 0), rough=0.9, bevel=0.05)


def _maze_lines(k, w, h, y, z0, color="#3b2f2f", seed=3):
    r = random.Random(seed)
    for i in range(7):
        horiz = r.random() < 0.5
        L = r.uniform(0.25, 0.7) * (w if horiz else h)
        x, z = r.uniform(-w / 2 + 0.1, w / 2 - 0.1), r.uniform(z0 - h / 2 + 0.1, z0 + h / 2 - 0.1)
        sx, sz = (L, 0.05) if horiz else (0.05, L)
        x = max(-w / 2 + sx / 2, min(w / 2 - sx / 2, x))
        z = max(z0 - h / 2 + sz / 2, min(z0 + h / 2 - sz / 2, z))
        k.box((sx, 0.02, sz), (x, y, z), color, rough=0.8, bevel=0.0)


def map_paper(k):
    """A hand-drawn paper map of the maze (held up in the fist, face toward +y)."""
    k.box((1.5, 0.04, 1.15), (0, 0, 0.58), "#f3e3bf", rough=0.85, bevel=0.0)
    _maze_lines(k, 1.4, 1.05, 0.03, 0.58)


def map_stack(k):
    """A tall wobbly stack of paper maps (stack several to reach a ceiling)."""
    r = random.Random(9)
    z = 0.0
    while z < 9.6:
        t = r.uniform(0.25, 0.6)
        k.box((2.4, 1.8, t), (r.uniform(-0.15, 0.15), r.uniform(-0.12, 0.12), z + t / 2),
              r.choice(("#f3e3bf", "#efe0bb", "#f8ecd0", "#e9d6aa")), rot=(0, 0, r.uniform(-6, 6)), rough=0.9, bevel=0.0)
        z += t
    k.box((2.0, 0.02, 1.4), (0.1, 0.92, 9.0), "#f3e3bf", rot=(70, 0, 8), rough=0.9, bevel=0.0)


def map_pile(k):
    """Maps spread on a desk, the same corner circled in red on every one (top at z ~0.3)."""
    r = random.Random(4)
    for i in range(6):
        x, y = r.uniform(-1.1, 1.1), r.uniform(-0.6, 0.6)
        k.box((1.5, 1.15, 0.04), (x, y, 0.05 + i * 0.045), "#f3e3bf", rot=(0, 0, r.uniform(-20, 20)), rough=0.9, bevel=0.0)
        k.torus(0.18, 0.025, (x + 0.45, y - 0.3, 0.09 + i * 0.045), "#dc2626", rough=0.6)


def pizza_box_open(k):
    """An open pizza box, lid up, completely empty except crumbs."""
    k.box((2.4, 2.4, 0.3), (0, 0, 0.15), "#d4a373", rough=0.8)
    k.box((2.2, 2.2, 0.04), (0, 0, 0.31), "#c08a5a", rough=0.85, bevel=0.0)
    k.box((2.4, 0.06, 2.4), (0, -1.2, 1.3), "#d4a373", rot=(-15, 0, 0), rough=0.8)
    k.box((1.2, 0.07, 0.5), (0, -1.22, 1.6), "#dc2626", rot=(-15, 0, 0), rough=0.8)
    for (x, y) in ((0.3, 0.2), (-0.5, -0.1), (0.1, -0.6)):
        k.box((0.12, 0.12, 0.06), (x, y, 0.35), "#b45309", rough=0.9, bevel=0.0)


def finish_ribbon(k):
    """Two posts with a finish banner on top and a ribbon across (race finish line)."""
    for x in (-4.0, 4.0):
        k.box((0.35, 0.35, 4.6), (x, 0, 2.3), "#f8fafc", rough=0.5, bevel=0.05)
    k.box((8.4, 0.2, 1.0), (0, 0, 4.3), "#16a34a", rough=0.6, bevel=0.05)
    k.box((8.0, 0.06, 0.14), (0, 0, 2.7), "#ef4444", rough=0.6, bevel=0.0)
    for x in range(-3, 4):
        k.box((0.45, 0.22, 0.45), (x * 1.1, 0.02, 4.3), "#111827" if x % 2 else "#ffffff", rough=0.6, bevel=0.0)


# ------------------------------------------------------------------ the blink (2026-12-22)

def onion(k):
    k.sphere(0.55, (0, 0, 0.5), "#a855f7", scale=(1, 1, 0.92), rough=0.35)
    k.cyl(0.12, 0.45, (0, 0, 1.1), "#d8b4fe", r2=0.03, sides=10, bevel=0.0)          # sprout tip
    for a in (0, 60, 120):
        k.box((0.04, 1.06, 0.9), (0, 0, 0.5), "#c084fc", rot=(0, 0, a), rough=0.4, bevel=0.0)


def pepper_shaker(k):
    k.cyl(0.32, 1.0, (0, 0, 0.5), "#1f2937", r2=0.26, sides=16, bevel=0.04)
    k.sphere(0.27, (0, 0, 1.02), "#d1d5db", scale=(1, 1, 0.6), rough=0.25)
    for (x, y) in ((0, 0), (0.1, 0.05), (-0.1, 0.05), (0, -0.1)):
        k.cyl(0.03, 0.04, (x, y, 1.16), "#111827", sides=6, bevel=0.0)


def flower_pot(k):
    k.cyl(0.6, 0.9, (0, 0, 0.45), "#c2410c", r2=0.75, sides=18, bevel=0.04)
    k.cyl(0.68, 0.06, (0, 0, 0.88), "#5b3a1e", sides=18, bevel=0.0)
    for i, (x, y, h, c) in enumerate(((0, 0, 2.0, "#f43f5e"), (0.35, 0.1, 1.6, "#facc15"), (-0.3, 0.15, 1.75, "#a855f7"))):
        k.cyl(0.05, h - 0.9, (x, y, 0.9 + (h - 0.9) / 2), "#16a34a", sides=6, bevel=0.0)
        k.sphere(0.12, (x, y, h), "#fde68a")
        for j in range(6):
            a = j * math.pi / 3
            k.sphere(0.16, (x + 0.2 * math.cos(a), y + 0.08, h + 0.2 * math.sin(a)), c, scale=(1, 0.4, 1))
        k.box((0.35, 0.05, 0.18), (x + 0.15, y, 0.9 + (h - 0.9) * 0.4), "#22c55e", rot=(0, -30, 0), bevel=0.0)


def water_fountain(k):
    """Drinking fountain on a post: steel bowl, little blue arc of 'water' (here: eye drops)."""
    k.box((0.7, 0.7, 3.0), (0, 0, 1.5), "#94a3b8", rough=0.3, bevel=0.06)
    k.cyl(0.75, 0.35, (0, 0.1, 3.15), "#cbd5e1", r2=0.9, sides=20, rough=0.2, bevel=0.04)
    k.cyl(0.55, 0.06, (0, 0.1, 3.3), "#38bdf8", sides=20, rough=0.05, emit=0.3, bevel=0.0)
    k.cyl(0.07, 0.35, (0, -0.25, 3.45), "#64748b", sides=8, bevel=0.0)
    k.torus(0.3, 0.05, (0, 0.05, 3.55), "#7dd3fc", rot=(0, 90, 0), seg=16, ring=6, rough=0.05)
    k.cyl(0.18, 0.45, (0.45, -0.2, 3.6), "#f8fafc", r2=0.1, sides=12, bevel=0.02)        # eye-drop bottle
    k.cyl(0.08, 0.2, (0.45, -0.2, 3.92), "#38bdf8", r2=0.03, sides=10, bevel=0.0)


def _image_plane(k, tex, x0, x1, z0, z1, y=0.0, strength=0.9, name="screen_img"):
    """A glowing picture (assets/textures/<tex>) facing +y, the right way round from the front."""
    import os
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [], [(0, 1, 2, 3)])
    me.uv_layers.new(name="UVMap")
    for li, uv in zip(me.loops, ((1, 0), (0, 0), (0, 1), (1, 1))):
        me.uv_layers[0].data[li.index].uv = uv
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    tx = nt.nodes.new("ShaderNodeTexImage")
    here = os.path.dirname(os.path.abspath(__file__))
    tx.image = bpy.data.images.load(os.path.join(here, "..", "..", "assets", "textures", tex), check_existing=True)
    nt.links.new(tx.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs[0])
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root


def big_screen(k):
    """Cinema screen (16 x 9 studs) showing assets/textures/mayor_screen.png, on two legs, glowing."""
    k.box((16.8, 0.5, 9.8), (0, -0.3, 6.4), "#111827", rough=0.6, bevel=0.1)
    for x in (-6.0, 6.0):
        k.box((0.6, 0.6, 1.6), (x, -0.3, 0.8), "#1f2937", bevel=0.05)
    _image_plane(k, "mayor_screen.png", -8, 8, 2, 11)


def old_film(k):
    """Pull-down projector screen on a tripod (8 x 4.5) showing the old film: assets/textures/old_film.png."""
    k.box((8.5, 0.25, 5.0), (0, -0.15, 5.0), "#e5e7eb", rough=0.7, bevel=0.05)
    k.cyl(0.18, 9.0, (0, -0.2, 7.65), "#374151", rot=(0, 90, 0), sides=10, bevel=0.0)       # roller case
    k.cyl(0.08, 7.6, (0, -0.3, 3.8), "#4b5563", sides=8, bevel=0.0)                        # pole
    for a in (0, 120, 240):
        k.box((0.12, 2.4, 0.12), (0.9 * math.sin(math.radians(a)), -0.3 - 0.9 * math.cos(math.radians(a)), 0.45),
              "#4b5563", rot=(25, 0, a), bevel=0.0)
    _image_plane(k, "old_film.png", -4.0, 4.0, 2.75, 7.25, y=0.0, strength=1.0, name="film_img")


def jar_dust(k):
    """A glass jar full of grey dust, cork lid and a paper label."""
    k.cyl(0.42, 1.0, (0, 0, 0.5), "#9ca3af", sides=16, rough=0.9, bevel=0.03)            # the dust
    k.cyl(0.46, 0.25, (0, 0, 1.12), "#d1d5db", sides=16, rough=0.1, bevel=0.03)          # glass shoulder
    k.cyl(0.34, 0.22, (0, 0, 1.33), "#92400e", sides=14, rough=0.8, bevel=0.03)          # cork
    k.box((0.5, 0.04, 0.32), (0, -0.44, 0.55), "#fef3c7", bevel=0.0)                     # label


def jar_shelf(k):
    """Wooden shelf unit (7 wide, 7 tall) packed with jars of grey dust."""
    wood, dark = "#6b4423", "#4a2e17"
    for x in (-3.4, 3.4):
        k.box((0.25, 1.3, 7.0), (x, 0, 3.5), dark, bevel=0.03)
    k.box((7.0, 0.15, 7.0), (0, 0.6, 3.5), dark, bevel=0.0)
    rng = __import__("random").Random(5)
    for z in (0.15, 2.45, 4.75):
        k.box((6.8, 1.3, 0.22), (0, 0, z), wood, bevel=0.03)
        for i in range(6):
            x = -2.75 + i * 1.1
            g = rng.choice(("#9ca3af", "#6b7280", "#a8a29e", "#78716c"))
            h = rng.uniform(0.9, 1.4)
            k.cyl(0.4, h, (x, -0.05, z + 0.11 + h / 2), g, sides=14, rough=0.9, bevel=0.03)
            k.cyl(0.43, 0.2, (x, -0.05, z + 0.11 + h + 0.1), "#d1d5db", sides=14, rough=0.1, bevel=0.02)
            k.cyl(0.3, 0.2, (x, -0.05, z + 0.11 + h + 0.3), "#92400e", sides=12, rough=0.8, bevel=0.02)
            k.box((0.45, 0.04, 0.3), (x, -0.46, z + 0.11 + h * 0.45), "#fef3c7", bevel=0.0)


def film_reels(k):
    """Old metal film reels: a stack of three and one standing up, with a loose strip of film."""
    for i in range(3):
        z = 0.12 + i * 0.26
        k.cyl(1.0, 0.22, (0, 0, z), "#9ca3af", sides=24, rough=0.3, bevel=0.03)
        k.cyl(0.62, 0.24, (0, 0, z), "#3f3f46", sides=24, rough=0.6, bevel=0.0)          # wound film
        k.cyl(0.18, 0.26, (0, 0, z), "#d4d4d8", sides=10, bevel=0.0)
    k.cyl(1.0, 0.22, (1.9, 0.3, 1.0), "#a1a1aa", rot=(90, 0, 0), sides=24, rough=0.3, bevel=0.03)
    k.cyl(0.6, 0.24, (1.9, 0.3, 1.0), "#27272a", rot=(90, 0, 0), sides=24, rough=0.6, bevel=0.0)
    for j in range(5):
        k.box((0.45, 0.02 + 0.01 * j, 0.34), (1.0 + 0.48 * j, -0.9 - 0.12 * j, 0.03), "#1c1917", rot=(0, 0, 8 * j),
              bevel=0.0)


def drawings(k):
    """100 crayon drawings pinned on a big board (10 x 10), every one a different colour."""
    import colorsys
    k.box((10.6, 0.3, 7.2), (0, 0.2, 4.6), "#b45309", rough=0.8, bevel=0.06)             # cork board
    for x in (-4.5, 4.5):
        k.box((0.35, 0.35, 1.2), (x, 0.2, 0.6), "#78350f", bevel=0.04)
    for r in range(10):
        for c in range(10):
            i = r * 10 + c
            col = "#%02x%02x%02x" % tuple(int(v * 255) for v in colorsys.hsv_to_rgb(i / 100.0, 0.85, 0.95))
            x, z = -4.5 + c * 1.0, 7.8 - r * 0.66
            k.box((0.88, 0.04, 0.56), (x, 0.0, z), "#ffffff", rough=0.9, bevel=0.0)
            k.box((0.5, 0.03, 0.3), (x - 0.08 * ((i % 3) - 1), -0.03, z), col, rough=0.8, bevel=0.0)


def cake(k):
    """Birthday cake with one candle (held like a tray, or on a table)."""
    k.cyl(0.95, 0.08, (0, 0, 0.04), "#e5e7eb", sides=24, rough=0.3, bevel=0.0)           # plate
    k.cyl(0.75, 0.55, (0, 0, 0.36), "#f9a8d4", sides=24, rough=0.6, bevel=0.06)          # pink frosting
    k.cyl(0.77, 0.1, (0, 0, 0.62), "#ffffff", sides=24, rough=0.5, bevel=0.03)           # white rim
    for i in range(8):
        a = i * math.pi / 4
        k.sphere(0.08, (0.6 * math.cos(a), 0.6 * math.sin(a), 0.7), ("#ef4444", "#3b82f6", "#facc15", "#22c55e")[i % 4])
    k.cyl(0.07, 0.5, (0, 0, 0.92), "#60a5fa", sides=8, bevel=0.0)                        # one candle
    k.sphere(0.1, (0, 0, 1.24), "#fbbf24", scale=(1, 1, 1.6), emit=3.0)                  # flame


def ice_cream(k):
    """Ice cream cone, standing in a little holder (Cubito's treat)."""
    k.cyl(0.32, 0.2, (0, 0, 0.1), "#94a3b8", sides=14, bevel=0.02)
    k.cyl(0.05, 0.9, (0, 0, 0.6), "#d97706", r2=0.3, sides=14, bevel=0.0)                # cone
    k.sphere(0.33, (0, 0, 1.15), "#fbcfe8", rough=0.6)                                    # strawberry scoop
    k.sphere(0.28, (0.05, 0, 1.45), "#fef3c7", rough=0.6)                                 # vanilla scoop
    k.sphere(0.07, (0.05, 0, 1.75), "#dc2626")                                            # cherry


def glasses(k):
    """Milo's yellow glasses (held in the hand when he takes them off)."""
    for x in (-0.3, 0.3):
        k.box((0.46, 0.06, 0.34), (x, 0, 0.2), "#facc15", rough=0.3, bevel=0.03)
        k.box((0.34, 0.07, 0.22), (x, 0, 0.2), "#1e293b", rough=0.1, bevel=0.0)
    k.box((0.16, 0.06, 0.06), (0, 0, 0.28), "#facc15", bevel=0.0)


def photo_wall(k):
    """47 photos pinned on a wall board: a different town in each, the same mustached man in the back of every one."""
    import colorsys
    k.box((11.0, 0.3, 7.4), (0, 0.2, 4.4), "#7c5a3a", rough=0.8, bevel=0.06)
    rng = random.Random(47)
    n = 0
    for r in range(6):
        for c in range(8):
            if n == 47:
                break
            n += 1
            x, z = -4.6 + c * 1.31 + rng.uniform(-0.08, 0.08), 7.4 - r * 1.12 + rng.uniform(-0.06, 0.06)
            sky = "#%02x%02x%02x" % tuple(int(v * 255) for v in colorsys.hsv_to_rgb(rng.uniform(0.5, 0.65), 0.35, 0.98))
            gnd = rng.choice(("#86efac", "#fcd34d", "#d6d3d1", "#a7f3d0", "#fde68a"))
            k.box((1.15, 0.04, 0.95), (x, 0.0, z), "#ffffff", rough=0.9, bevel=0.0)       # photo border
            k.box((1.0, 0.03, 0.5), (x, -0.02, z + 0.17), sky, rough=0.9, bevel=0.0)
            k.box((1.0, 0.03, 0.3), (x, -0.02, z - 0.23), gnd, rough=0.9, bevel=0.0)
            hx = x + rng.choice((-0.3, 0.3))
            k.box((0.16, 0.03, 0.16), (hx, -0.04, z + 0.02), "#f5cdb0", bevel=0.0)          # the man: head
            k.box((0.14, 0.03, 0.04), (hx, -0.05, z - 0.02), "#111111", bevel=0.0)          # mustache
            k.box((0.2, 0.03, 0.22), (hx, -0.04, z - 0.17), "#334155", bevel=0.0)           # body
            k.box((0.18, 0.03, 0.08), (hx + 0.17, -0.05, z - 0.13), "#f9a8d4", bevel=0.0)   # the cake
            k.box((0.06, 0.03, 0.06), (x, -0.05, z + 0.4), "#ef4444", bevel=0.0)            # pin
    # a red string between some of them
    for i in range(6):
        k.box((2.4, 0.02, 0.03), (-3.5 + i * 1.4, -0.07, 6.2 - i * 0.9), "#dc2626", rot=(0, rng.uniform(-30, 30), 0), bevel=0.0)


def car(k, body="#2563eb", dark="#1e3a8a"):
    """Family car, open top (a convertible) so the family shows; front = +y. Wide enough for two blocky
    passengers side by side (moves/use.py drive seats them at x -1.15 / +1.15), side mirrors on both doors."""
    W = 6.2
    k.box((W, 9.0, 1.6), (0, 0, 1.4), body, rough=0.35, bevel=0.25)                      # body
    k.box((W - 0.4, 2.4, 0.5), (0, 3.3, 2.35), body, rough=0.35, bevel=0.2)              # hood
    k.box((W - 0.4, 1.6, 0.4), (0, -3.6, 2.3), body, rough=0.35, bevel=0.2)              # trunk
    for sx in (-1, 1):                                                                    # door tops (sides)
        k.box((0.35, 5.0, 0.45), (sx * (W / 2 - 0.18), -0.65, 2.4), body, rough=0.35, bevel=0.12)
    k.box((W - 0.5, 0.2, 1.1), (0, 1.9, 2.9), "#bae6fd", rough=0.05, bevel=0.05, rot=(-20, 0, 0))   # windshield
    for sx in (-1, 1):
        for y in (2.9, -2.9):
            k.cyl(0.85, 0.6, (sx * (W / 2 - 0.1), y, 0.85), "#111827", rot=(0, 90, 0), sides=20, rough=0.8, bevel=0.05)
            k.cyl(0.42, 0.64, (sx * (W / 2 - 0.1), y, 0.85), "#cbd5e1", rot=(0, 90, 0), sides=14, rough=0.3, bevel=0.0)
        k.box((0.5, 0.25, 0.35), (sx * (W / 2 + 0.25), 1.7, 2.75), dark, bevel=0.06)          # side mirror arm
        k.box((0.06, 0.32, 0.28), (sx * (W / 2 + 0.52), 1.7, 2.75), "#e0f2fe", rough=0.02, emit=0.15, bevel=0.0)
        k.box((0.8, 0.12, 0.35), (sx * 2.1, 4.52, 1.6), "#fef9c3", emit=1.5, bevel=0.03)     # headlights
        k.box((0.8, 0.12, 0.3), (sx * 2.1, -4.52, 1.7), "#ef4444", emit=1.0, bevel=0.03)     # tail lights
    for y in (0.6, -1.9):                                                                 # seats inside
        k.box((W - 0.8, 1.4, 0.5), (0, y, 1.8), "#f5f5f4", bevel=0.1)
        k.box((W - 0.8, 0.35, 1.3), (0, y - 0.75, 2.5), "#e7e5e4", bevel=0.1)
    k.cyl(0.5, 0.08, (-1.15, 2.0, 3.0), "#111827", rot=(70, 0, 0), sides=18, bevel=0.0)  # steering wheel


def balloons(k):
    """A bunch of party balloons on strings, tied to a weight."""
    k.box((0.5, 0.5, 0.35), (0, 0, 0.18), "#6b7280", bevel=0.05)
    for i, (x, y, z, c) in enumerate(((0, 0, 6.2, "#ef4444"), (0.8, 0.2, 5.6, "#3b82f6"), (-0.8, -0.1, 5.7, "#facc15"),
                                      (0.4, -0.6, 6.8, "#22c55e"), (-0.5, 0.5, 6.7, "#a855f7"))):
        k.box((0.03, 0.03, z - 0.8), (x / 2, y / 2, (z - 0.8) / 2 + 0.3), "#f8fafc", rot=(0, math.degrees(math.atan2(x, z)) * 0.5, 0), bevel=0.0)
        k.sphere(0.6, (x, y, z), c, scale=(1, 1, 1.2), rough=0.25)


def _prop_light(k, loc, energy, color, radius=0.25):
    """A point light that moves with the prop (held lanterns and candles light the room)."""
    li = bpy.data.lights.new(k.name + "_light", "POINT")
    li.energy = energy
    li.color = S.hexcol(color)[:3] if hasattr(S, "hexcol") else (1.0, 0.75, 0.4)
    li.shadow_soft_size = radius
    ob = bpy.data.objects.new(k.name + "_light", li)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root
    ob.location = loc
    return ob


def _glow_mat(name, color, strength, alpha):
    """See-through glowing material (a light beam)."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = tuple(S.hexcol(color)[:3]) + (1.0,)
    em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = alpha
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        m.blend_method = "BLEND"
    return m


def brass_key(k):
    """A tiny brass wind-up key (two round loops, a shaft) with a smiley face punched into the loop's middle."""
    br, br2 = "#c9a23a", "#8a6a1e"
    k0 = k
    class _K:                                        # drawn 1.6x so it reads on camera
        def __getattr__(self, n):
            f = getattr(k0, n)
            def g(*a_, **kw):
                a_ = list(a_)
                if n == "box":
                    a_[0] = tuple(v * 1.6 for v in a_[0]); a_[1] = tuple(v * 1.6 for v in a_[1])
                elif n in ("cyl",):
                    a_[0] *= 1.6; a_[1] *= 1.6; a_[2] = tuple(v * 1.6 for v in a_[2])
                elif n == "torus":
                    a_[0] *= 1.6; a_[1] *= 1.6; a_[2] = tuple(v * 1.6 for v in a_[2])
                elif n == "sphere":
                    a_[0] *= 1.6; a_[1] = tuple(v * 1.6 for v in a_[1])
                return f(*a_, **kw)
            return g
    k = _K()
    for sx in (-1, 1):
        k.torus(0.2, 0.06, (sx * 0.2, 0, 1.05), br, rot=(90, 0, 0), seg=16, ring=6, rough=0.25)
    k.cyl(0.13, 0.12, (0, 0, 1.05), br, rot=(90, 0, 0), rough=0.25)
    for sx in (-1, 1):
        k.sphere(0.022, (sx * 0.045, 0.07, 1.09), "#1a1206")                                # smiley eyes
    for i in range(5):
        t = (i - 2) / 2.0
        k.box((0.025, 0.02, 0.02), (t * 0.06, 0.07, 1.01 + 0.02 * t * t), "#1a1206", bevel=0.0)   # smile
    k.cyl(0.05, 0.75, (0, 0, 0.55), br2, rough=0.3)                                         # shaft
    k.box((0.16, 0.06, 0.14), (0.06, 0, 0.22), br2, bevel=0.01)                            # bit
    k.box((0.12, 0.06, 0.1), (0.05, 0, 0.36), br2, bevel=0.01)


def lantern(k, bright=False):
    """Medieval iron lantern with a warm glowing glass (a light moves with it)."""
    iron = "#1f1f24"
    k.cyl(0.42, 0.18, (0, 0, 0.09), iron, sides=8, bevel=0.02)                              # base
    k.box((0.62, 0.62, 0.8), (0, 0, 0.6), "#ffcf6b" if bright else "#ffb347", rough=0.2,
          emit=14.0 if bright else 4.5, bevel=0.03)                                             # the glowing glass
    for x in (-0.34, 0.34):
        for y in (-0.34, 0.34):
            k.box((0.1, 0.1, 0.86), (x, y, 0.6), iron, bevel=0.0)                              # frame posts
    k.cyl(0.46, 0.35, (0, 0, 1.15), iron, r2=0.12, sides=8, bevel=0.02)                     # roof
    k.torus(0.16, 0.04, (0, 0, 1.45), iron, rot=(90, 0, 0), seg=12, ring=6)                 # ring
    _prop_light(k, (0, 0, 0.6), 2200.0 if bright else 450.0, "#ffb860", 0.3)
    if bright:                                                                                  # the beam, forward
        me = bpy.data.meshes.new("lantern_beam")
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=False, segments=20, radius1=0.35, radius2=1.5, depth=7.0)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(_glow_mat("lantern_beam", "#ffd27a", 1.6, 0.09))
        ob = bpy.data.objects.new("lantern_beam", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = k.root
        ob.location = (0, 3.9, 0.6)
        ob.rotation_euler = (math.radians(-90), 0, 0)
        ob.visible_shadow = False


def lantern_bright(k):
    """The lantern turned all the way up: blazing glass, a strong light and a beam of light forward (+y)."""
    lantern(k, bright=True)


def candle(k):
    """A candle in a little iron dish, lit."""
    k.cyl(0.36, 0.08, (0, 0, 0.04), "#2a2a2e", sides=14, bevel=0.0)
    k.cyl(0.17, 0.95, (0, 0, 0.55), "#f3ead6", sides=12, rough=0.6, bevel=0.02)
    k.sphere(0.12, (0, 0, 1.15), "#ffb347", scale=(1, 1, 1.8), emit=8.0)
    _prop_light(k, (0, 0, 1.25), 60.0, "#ff9a3c", 0.15)


def pocket_mirror(k):
    """DON'T PEEK: Milo's little round brass pocket mirror on a short handle, glass facing +y."""
    import creatures_peek
    creatures_peek.hmirror(k)


def water_bucket(k):
    """DON'T PEEK: a wooden water bucket with iron hoops and a handle."""
    import creatures_peek
    creatures_peek.bucket(k)


def peek_mirror(k):
    """DON'T PEEK: a square wooden-framed wall mirror (the villagers give theirs to Milo)."""
    k.box((1.3, 0.12, 1.7), (0, 0, 1.0), "#8a5a2a", rough=0.6)
    k.box((1.05, 0.05, 1.45), (0, 0.07, 1.0), "#9fc4d8", rough=0.02, emit=0.05)
    k.box((0.6, 0.01, 0.06), (0.1, 0.1, 1.3), "#e8f6ff", rot=(0, 35, 0), emit=0.8, bevel=0.0)


def photo_me(k):
    import creatures_sus
    creatures_sus.photo(k, "me", up=True, y=0.05)


def photo_back(k):
    import creatures_sus
    creatures_sus.photo(k, "back", up=True, y=0.05)


def yearbook_held(k):
    import creatures_sus
    creatures_sus.yearbook(k, "up", sc=0.62)


def flashlight(k):
    """a black police flashlight pointing forward (+y), lit lens and a beam of light."""
    k.cyl(0.16, 1.3, (0, 0.2, 0.2), "#1a1c20", rot=(90, 0, 0), sides=14, rough=0.4)
    k.cyl(0.24, 0.35, (0, 0.95, 0.2), "#24272c", rot=(90, 0, 0), sides=16, rough=0.4)
    k.cyl(0.2, 0.03, (0, 1.13, 0.2), "#fff8e0", rot=(90, 0, 0), sides=16, emit=12.0, bevel=0.0)
    L = bpy.data.lights.new("flash_beam", "SPOT")
    L.energy = 1800.0; L.color = (1.0, 0.97, 0.88); L.spot_size = math.radians(32); L.spot_blend = 0.4
    L.shadow_soft_size = 0.1
    ob = bpy.data.objects.new("flash_beam", L)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root
    ob.location = (0, 1.2, 0.2)
    ob.rotation_euler = (math.radians(-90), 0, 0)


# ------------------------------------------------------------------ THE LAST KID OUT (2026-12-28)
def _lk(name):
    def fn(k):
        import creatures_lk
        getattr(creatures_lk, name)(k)
    fn.__name__ = "lk_" + name
    return fn


for _n in ("door_front door_office tube clock_259 clock_300 pass_held keys pass_drawer").split():
    globals()["lk_" + _n] = _lk(_n)


# ------------------------------------------------------------------ LEFT OUTSIDE (2026-12-29)
def _lo(name):
    def fn(k):
        import creatures_lo
        getattr(creatures_lo, name)(k)
    fn.__name__ = "lo_" + name
    return fn


LO = ("finder_stand finder_flat finder_walk finder_bend finder_bendflat finder_wiggle dog_stand dog_run dog_sit dog_peek dog_sleep gnome_a gnome_b gnome_c hand bowl trampoline trashcan wagon flamingo boot lock leash").split()


BUILDERS = {name: fn for name, fn in globals().items() if callable(fn) and name in (
    "controller mug briefcase teddy megaphone big_mirror mic_hand knife soda toothbrush ticket remote remote_floor cookie pizza_slice homework homework_desk lamp "
    "lamp_broken mud cookie_jar plates_broken plate_stack tray pizza_box nest night_light console skateboard bike "
    "swing_set bleachers stairs marker pool_noodle oven_mitt mailbag microphone soccer_ball cereal_bowl wedding_arch "
    "rocking_chair shelf_photo sandbox slide jungle_gym exam_bed medical_cabinet maze_door maze_slab door_leaf "
    "statue_broken puddle fallen_slab map_paper map_stack map_pile pizza_box_open finish_ribbon onion pepper_shaker flower_pot water_fountain big_screen old_film jar_dust jar_shelf film_reels drawings cake ice_cream glasses photo_wall car balloons lantern lantern_bright candle brass_key pocket_mirror water_bucket peek_mirror photo_me photo_back yearbook_held flashlight lk_door_front lk_door_office lk_tube lk_clock_259 lk_clock_300 lk_pass_held lk_keys lk_pass_drawer").split()}

BUILDERS.update({"lo_" + n: _lo(n) for n in LO})


# ------------------------------------------------------------------ THE REFLECTION MOVES FIRST (2026-12-30)
def _mr(name):
    def fn(k):
        import creatures_mr
        getattr(creatures_mr, name)(k)
    fn.__name__ = "mr_" + name
    return fn


BUILDERS.update({"mr_" + n: _mr(n) for n in "sheet spoon swirl scissors cone".split()})


# ------------------------------------------------------------------ BUILDER BROTHERS PIZZA (every pizza, every video)
def _bb(name):
    def fn(k):
        import creatures_pizza
        getattr(creatures_pizza, name)(k)
    fn.__name__ = "bb_" + name
    return fn


BUILDERS.update({"bb_scooter": _bb("scooter"), "bb_box": _bb("box_open"), "bb_box_closed": _bb("box_closed")})


# ------------------------------------------------------------------ EVERY LIE COMES TRUE (2026-12-30)
def _lc(name):
    def fn(k):
        import creatures_lc
        getattr(creatures_lc, name)(k)
    fn.__name__ = "lc_" + name
    return fn


BUILDERS.update({"lc_" + n: _lc(n) for n in "sports car_blue car_green car_yellow car_white car_purple truck mayorcar key sack moneypile goldpile vault gum crack hat propeller wanted dishes bub_fly bub_nofly closed prot_give prot_lies prot_cars prot_shop".split()})


# ------------------------------------------------------------------ NEVER SHAKE HIS HAND (2026-12-31)
def _sh(name):
    def fn(k):
        import creatures_sh
        getattr(creatures_sh, name)(k)
    fn.__name__ = "sh_" + name
    return fn


BUILDERS.update({"sh_" + n: _sh(n) for n in "potato potatoes ball sandwich duck podium bub_quack bub_quack2 bub_duck bub_catch pool umbrella sign sign_trade sign_socks sign_cat door book_flat book_hand page cake flame match poof statue carpet gifts shadow".split()})


# ------------------------------------------------------------------ NEVER STOP WALKING (2026-12-31)
def _wk(name):
    def fn(k):
        import creatures_wk
        getattr(creatures_wk, name)(k)
    fn.__name__ = "wk_" + name
    return fn


BUILDERS.update({"wk_" + n: _wk(n) for n in "house_pink house_blue house_yellow house_green rope rope_long bulb_on bulb_off bulb_hand console press book book_shut dust streaks drawing armchair".split()})


def build(name, parent=None):
    k = Kit("prop_" + name)
    BUILDERS[name](k)
    if parent is not None:
        k.root.parent = parent
    return k.root
