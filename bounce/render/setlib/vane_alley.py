"""vane_alley: a narrow, foggy back alley of Vane at night (saved set; metadata in vane_alley.json).

Cobbles between two rows of tall timber houses (walls at x -7 and +7) that run off into thick fog toward -y, a few
dark windows and one lit one, barrels and crates, laundry on a line overhead, a hanging tavern sign. The camera
comes from +y and looks down the alley.
"""
import math

import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane
from sets_school import checker_mat


def build(rng, lk):
    plane("va_ground", -400, -400, 400, 400, -0.02, _noise_mat("va_dirt", "#2e2925", "#38312b", scale=30.0, rough=0.95))
    G = Batch("va_cobble")
    G.box((0, -20, 0.02), (14.2, 120.0, 0.04), mat("va_mortar", "#24201d", 0.95))
    shades = [mat("va_cob%d" % i, c, 0.8) for i, c in enumerate(("#5a534d", "#4b4540", "#655d55", "#524b45"))]
    y, row = 15.0, 0
    while y > -60.0:                                                    # rounded cobbles (far ones fade in fog)
        x = -6.6 + (0.55 if row % 2 else 0.0)
        while x < 6.7:
            if abs(x) > 0.45:
                r = rng.uniform(0.44, 0.54)
                G.cone((x + rng.uniform(-0.08, 0.08), y, 0.03), r, r * 0.8, rng.uniform(0.07, 0.1),
                       rng.choice(shades), sides=7, rot=rng.uniform(0, 1))
            x += 1.1
        y -= 1.0
        row += 1
    G.box((0, -20, 0.03), (0.7, 120.0, 0.04), mat("va_gutter", "#1c1a19", 0.15, spec=0.9))   # wet gutter
    for (px, py, pr) in ((-2.5, 2.5, 1.0), (3.0, -6.0, 1.3), (-1.5, -16.0, 1.1)):
        G.cone((px, py, 0.12), pr, pr, 0.01, mat("va_puddle", "#262c3e", 0.04, spec=1.0), sides=14)
    for (x, y) in ((-6.4, 6.0), (6.4, -2.0), (-6.3, -12.0), (6.4, -26.0)):
        G.cone((x, y, 0.08), 0.3, 0.05, 0.5, mat("va_weed", "#3f5a2a", 0.9), sides=5)
    G.build()
    plaster = mat("va_plaster", "#b9ab90", 0.95)
    plaster2 = mat("va_plaster2", "#a8987c", 0.95)
    dark = mat("va_darkstone", "#4d4843", 0.9)
    beam = mat("va_beam", "#2e1f14", 0.75)
    roofs = [mat("va_roof%d" % i, c, 0.85) for i, c in enumerate(("#3b3046", "#4a3024", "#33404e"))]
    glow = emit_mat("va_window", "#ffb347", 2.2)
    shut = mat("va_shutter", "#3c2c22", 0.8)
    iron = mat("va_iron", "#1f1f22", 0.5)
    H = Batch("va_houses")
    k = 0
    for side in (-1, 1):
        y = 14.0
        while y > -70.0:
            d = rng.uniform(7.0, 10.0)
            h = rng.uniform(13.0, 18.0)
            w = 8.0
            cx, cy = side * (7.0 + w / 2), y - d / 2
            H.box((cx, cy, h / 2), (w, d - 0.1, h), plaster if k % 2 else plaster2)
            H.box((cx, cy, 0.8), (w + 0.1, d, 1.6), dark)
            H.cone((cx, cy, h), max(w, d) * 0.78, 0.0, h * 0.4, roofs[k % 3], sides=4, rot=math.pi / 4)
            fx = side * 7.0 - side * 0.06
            for t in (-.5, 0.0, .5):
                H.box((fx, cy + t * (d - 0.4), h / 2), (0.12, 0.35, h), beam)
            for z in (h * .35, h * .68, h * .98):
                H.box((fx, cy, z), (0.12, d, 0.35), beam)
            for z in (h * .52, h * .84):                                   # windows: most shuttered, a few lit
                lit = rng.random() < 0.22
                H.box((fx - side * 0.02, cy, z), (0.08, 1.3, 1.5), glow if lit else shut)
            if rng.random() < 0.5:
                H.box((fx - side * 0.02, cy - d * 0.25, 1.9), (0.1, 1.5, 3.0), beam)   # door
            y -= d
            k += 1
    H.build()
    P = Batch("va_props")
    for (x, y) in ((-5.6, 3.0), (-5.0, 1.6), (5.6, -9.0), (5.4, -22.0), (-5.6, -30.0)):
        P.cone((x, y, 0.0), 0.75, 0.75, 1.7, beam, sides=10)
        P.cone((x, y, 1.7), 0.76, 0.76, 0.06, iron, sides=10)
    P.box((5.4, 4.5, 0.7), (1.5, 1.5, 1.4), mat("va_crate", "#6a4728", 0.8))
    P.box((5.0, 5.8, 0.5), (1.0, 1.0, 1.0), mat("va_crate", "#6a4728", 0.8))
    P.box((0, -14.0, 11.0), (14.0, 0.06, 0.06), iron)                     # a washing line overhead
    P.box((6.4, -4.0, 9.0), (1.4, 0.2, 0.2), iron)                       # hanging tavern sign
    P.box((5.9, -4.0, 8.0), (0.1, 1.8, 1.4), mat("va_sign", "#5a3a22", 0.8))
    lg = emit_mat("va_lantern", "#ffa94a", 3.0)
    for (lx, ly, sd) in ((-7.0, -2.0, 1), (7.0, -18.0, -1)):              # wall lanterns: bracket, lantern centred
        P.box((lx + sd * 0.6, ly, 7.4), (1.2, 0.18, 0.18), iron)          # bracket arm
        P.box((lx + sd * 0.15, ly, 6.8), (0.18, 0.18, 1.2), iron)
        P.box((lx + sd * 1.1, ly, 7.15), (0.06, 0.06, 0.5), iron)         # hanger
        P.box((lx + sd * 1.1, ly, 6.4), (0.55, 0.55, 0.8), lg)
        for dx in (-0.3, 0.3):
            for dy in (-0.3, 0.3):
                P.box((lx + sd * 1.1 + dx, ly + dy, 6.4), (0.08, 0.08, 0.86), iron)
        P.cone((lx + sd * 1.1, ly, 6.8), 0.5, 0.05, 0.4, iron, sides=4, rot=math.pi / 4)
    # mug icon on the tavern sign, a stair with a door, a sack, a sleeping cat on a barrel
    for sd in (-0.07, 0.07):
        P.box((5.9 + sd, -4.0, 8.05), (0.05, 0.6, 0.7), mat("va_mug", "#c9a227", 0.5))
        P.box((5.9 + sd, -3.55, 8.05), (0.05, 0.2, 0.4), mat("va_mug", "#c9a227", 0.5))
    for i in range(4):
        P.box((-6.2 + 0.0, -8.0 - i * 0.0, 0.25 + i * 0.5), (1.6, 2.4 - i * 0.5, 0.5), dark)
    P.box((-5.7, -8.5, 0.5), (0.9, 0.9, 1.0), mat("va_sack", "#9a8560", 0.95))
    cat = mat("va_cat", "#1c1c22", 0.9)
    P.box((5.6, -9.0, 1.95), (0.9, 0.6, 0.45), cat)
    P.box((5.15, -9.0, 2.15), (0.45, 0.5, 0.45), cat)
    for ey in (-9.12, -8.88):
        P.box((4.93, ey, 2.2), (0.02, 0.08, 0.06), emit_mat("va_cateye", "#c8ff5a", 3.0))
    P.box((5.15, -9.12, 2.45), (0.12, 0.12, 0.15), cat)
    P.box((5.15, -8.88, 2.45), (0.12, 0.12, 0.15), cat)
    P.build()
    import bpy
    W = Batch("va_laundry")                                               # laundry sways on the line
    for x, c in ((-3.5, "#7a6a9a"), (-1.0, "#c9b89a"), (1.6, "#6a8a7a"), (4.0, "#9a5a4a")):
        W.box((x, -14.0, 10.1), (1.6, 0.08, 1.7), mat("va_cloth%d" % int(x * 10), c, 0.9))
    e = bpy.data.objects.new("va_laundry_pv", None)
    bpy.context.scene.collection.objects.link(e)
    e.location = (0, -14.0, 11.0)
    bpy.context.view_layer.update()
    for ob in W.build():
        ob.parent = e
        ob.matrix_parent_inverse = e.matrix_world.inverted()
    for f, a in ((0, -6), (55, 6), (110, -6)):
        e.rotation_euler = (math.radians(a), 0, 0)
        e.keyframe_insert("rotation_euler", frame=f)
    act = e.animation_data.action
    try:
        curves = act.fcurves
    except AttributeError:
        curves = [c for l in act.layers for st in l.strips for cb in st.channelbags for c in cb.fcurves]
    for fc in curves:
        fc.modifiers.new("CYCLES")
    S.ground_fog("va_fog", lk, "#8f8fc8", 0.8, half=90.0,
                 layers=((0.35, 0.4, 0.07), (1.4, 0.3, 0.05), (2.8, 0.22, 0.04)))
    S.point((-5.9, -2.0, 6.4), "#ff9f48", 160.0, 0.4)
    S.point((5.9, -18.0, 6.4), "#ff9f48", 140.0, 0.4)
    S.point((0.0, -38.0, 8.0), "#8f88c8", 500.0, 4.0)                    # cold glow deep in the fog
