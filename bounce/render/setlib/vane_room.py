"""vane_room: Milo's little medieval cottage room at night (saved set; metadata in vane_room.json).

A big plain plaster back wall (y -8) for shadows to play on, a heavy plank door with an iron bolt on the left of it,
a small moonlit window on the left wall, a straw bed and a chest on screen-right, a stool and a little table.
Lit only by moonlight and whatever lantern someone carries. Indoor: every wall and the ceiling are cutaways.
"""
import math

import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane, cutaway


def build(rng, lk):
    X0, X1, Y0, Y1, H = -15.0, 15.0, -8.0, 14.0, 16.0
    planks = _noise_mat("vr_planks", "#5a3a22", "#4a2f1b", scale=6.0, rough=0.8, bump=0.15, detail=2)
    plane("vr_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0, planks)
    stone = _noise_mat("vr_stone", "#7d756b", "#958c80", scale=5.0, rough=0.9, bump=0.3)
    plaster = mat("vr_plaster", "#e9dcc2", 0.95)
    beam = mat("vr_beam", "#3a2617", 0.75)
    iron = mat("vr_iron", "#1d1d22", 0.5)
    door_wood = mat("vr_door", "#6b4426", 0.8)
    moon = emit_mat("vr_moon", "#9fb8ff", 1.8)

    def wall_group(name, center, size, p, n, extra=None, beams=True):
        B = Batch(name)
        cx, cy = center
        B.box((cx, cy, 1.25), (size[0], size[1], 2.5), stone)                         # stone footing
        B.box((cx, cy, 2.5 + (H - 2.5) / 2), (size[0], size[1], H - 2.5), plaster)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def back(B):
        fy = Y0 + 0.3
        for x in (-14.0, 14.0):                                                          # beams at the corners only:
            B.box((x, fy, H / 2), (0.6, 0.3, H), beam)                                   # the middle stays plain
        B.box((0, fy, H - 0.4), (X1 - X0, 0.3, 0.6), beam)
        # the door (left part of the back wall), with its iron bands and the bolt
        dx = -10.0
        B.box((dx, Y0 + 0.2, 3.4), (4.4, 0.4, 6.8), beam)                               # frame
        B.box((dx, Y0 + 0.5, 3.2), (3.6, 0.3, 6.4), door_wood)
        for z in (1.3, 3.2, 5.2):
            B.box((dx, Y0 + 0.7, z), (3.6, 0.1, 0.3), iron)
        B.box((dx + 1.2, Y0 + 0.75, 3.4), (0.3, 0.2, 0.3), iron)                        # handle ring
        B.box((dx + 2.1, Y0 + 0.75, 3.9), (2.4, 0.25, 0.3), iron)                       # the bolt across the frame
        B.box((dx + 3.0, Y0 + 0.75, 3.9), (0.35, 0.35, 0.6), iron)                      # bolt keeper

    def left(B):                                                                         # small moonlit window
        fx = X0 + 0.3
        B.box((fx, -1.0, 6.8), (0.3, 3.4, 3.4), beam)
        B.box((fx + 0.12, -1.0, 6.8), (0.1, 2.8, 2.8), moon)
        B.box((fx + 0.25, -1.0, 6.8), (0.1, 0.2, 2.8), iron)
        B.box((fx + 0.25, -1.0, 6.8), (0.1, 2.8, 0.2), iron)
        for y in (-6.0, 4.0, 10.0):
            B.box((fx, y, H / 2), (0.3, 0.6, H), beam)

    wall_group("vr_back", (0, Y0 - 0.25), (X1 - X0, 0.5), (0, Y0, 0), (0, 1, 0), back)
    wall_group("vr_front", (0, Y1 + 0.25), (X1 - X0, 0.5), (0, Y1, 0), (0, -1, 0))
    wall_group("vr_left", (X0 - 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X0, 0, 0), (1, 0, 0), left)
    wall_group("vr_right", (X1 + 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X1, 0, 0), (-1, 0, 0))

    F = Batch("vr_furniture")
    straw = _noise_mat("vr_straw", "#d9b45a", "#c79c3e", scale=12.0, rough=0.95, bump=0.2)
    blanket = mat("vr_blanket", "#7a2e2e", 0.85)
    # straw bed on screen-right, along the right wall (head toward the back)
    F.box((12.0, -1.5, 0.6), (4.6, 8.4, 1.2), beam)                                     # frame
    for x in (10.0, 14.0):
        for y in (-5.5, 2.5):
            F.box((x, y, 0.35), (0.5, 0.5, 0.7), beam)
    F.box((12.0, -1.5, 1.45), (4.2, 8.0, 0.5), straw)
    F.box((12.0, 0.4, 1.78), (4.3, 4.2, 0.2), blanket)
    F.box((12.0, -4.6, 1.9), (2.6, 1.4, 0.45), mat("vr_pillow", "#efe4cf", 0.9))
    F.box((12.0, -5.9, 2.4), (4.6, 0.4, 3.2), beam)                                     # headboard
    # wooden chest at the foot of the bed
    F.box((12.0, 4.6, 1.0), (3.4, 1.8, 2.0), door_wood)
    F.box((12.0, 4.6, 2.05), (3.5, 1.9, 0.15), iron)
    # little table with a jug and a bowl, and a stool, by the back wall on the right
    F.box((6.5, -5.8, 2.4), (4.0, 2.4, 0.3), beam)
    for x in (4.8, 8.2):
        for y in (-6.7, -4.9):
            F.box((x, y, 1.12), (0.3, 0.3, 2.25), beam)
    F.cone((5.6, -5.8, 2.55), 0.5, 0.35, 1.0, mat("vr_jug", "#9a5b34", 0.6), sides=10)
    F.cone((7.4, -5.8, 2.55), 0.6, 0.7, 0.35, mat("vr_bowl", "#b08d57", 0.6), sides=12)
    F.box((6.5, -3.2, 0.9), (1.4, 1.4, 0.25), beam)
    for lx in (-0.5, 0.5):
        for ly in (-0.5, 0.5):
            F.box((6.5 + lx, -3.2 + ly, 0.4), (0.2, 0.2, 0.8), beam)
    # a rug and a hook with a cloak by the door
    F.box((-1.0, 2.0, 0.03), (8.0, 5.0, 0.04), mat("vr_rug", "#3e5a7a", 0.95))
    F.box((-13.0, -7.3, 6.0), (0.4, 0.6, 0.3), iron)
    F.box((-13.0, -7.1, 4.6), (1.4, 0.3, 2.6), mat("vr_cloak", "#4b3a5e", 0.9))
    F.build()

    # ---- lived-in details (kept to the edges: the middle of the back wall stays plain for the shadows)
    Dt = Batch("vr_details")
    seam = mat("vr_seam", "#3a2614", 0.9)
    for x in [i * 1.2 - 14.4 for i in range(25)]:                                                          # floor-board seams
        Dt.box((x + 0.5, (Y0 + Y1) / 2, 0.012), (0.07, Y1 - Y0, 0.02), seam)
    for (x, y) in ((-6.5, -2.0), (3.5, 5.0), (9.0, 9.0)):                                # board ends / nails
        Dt.box((x, y, 0.014), (2.0, 0.07, 0.02), seam)
    Dt.box((-1.0, 2.0, 0.055), (8.4, 5.4, 0.03), mat("vr_rugedge", "#c9a227", 0.9))       # rug border
    Dt.box((-1.0, 2.0, 0.07), (7.2, 4.2, 0.03), mat("vr_rug2", "#3e5a7a", 0.95))
    for dx in (-2.4, 0.0, 2.4):
        Dt.box((-1.0 + dx, 2.0, 0.09), (0.8, 0.8, 0.02), mat("vr_rugdot", "#a33b3b", 0.9), yaw=45)
    # shelf above the table with jars, books and a little clay pot
    Dt.box((7.0, Y0 + 0.75, 7.6), (5.0, 1.0, 0.25), beam)
    for x in (5.0, 9.0):
        Dt.box((x, Y0 + 0.6, 7.2), (0.25, 0.7, 0.6), iron)
    for i, (x, c, h) in enumerate(((5.0, "#5a7a4a", 0.9), (5.8, "#8a5a34", 1.2), (6.6, "#c9b28a", 0.7))):
        Dt.cone((x, Y0 + 0.75, 7.72), 0.32, 0.26, h, mat("vr_jar%d" % i, c, 0.5), sides=10)
    for i, (x, c) in enumerate(((7.6, "#7a2e2e"), (7.95, "#2e4a7a"), (8.3, "#4a6b35"))):
        Dt.box((x, Y0 + 0.75, 8.4), (0.3, 0.8, 1.1), mat("vr_book%d" % i, c, 0.7))
    Dt.box((8.85, Y0 + 0.75, 8.2), (0.3, 0.8, 0.9), mat("vr_book3", "#b08d57", 0.7), yaw=0)
    # hanging dried herbs from the ceiling beam, near the window
    for i, y in enumerate((-5.0, -3.6, -2.2)):
        Dt.box((-12.5, y, H - 1.4), (0.05, 0.05, 1.6), mat("vr_string", "#a3865a", 0.9))
        Dt.cone((-12.5, y, H - 3.4), 0.1, 0.45, 1.4, mat("vr_herb%d" % (i % 2), ("#6b7a3a", "#8a6b3a")[i % 2], 0.9),
                sides=6)
    # window: sill, open shutters, a moon and stars in the glass
    fx = X0 + 0.3
    Dt.box((fx + 0.6, -1.0, 5.0), (1.2, 3.8, 0.3), beam)                                 # sill
    for y in (-3.3, 1.3):
        Dt.box((fx + 0.45, y, 6.8), (0.15, 1.5, 3.2), mat("vr_shutter", "#2f4a5a", 0.8))
    Dt.cone((fx + 0.75, -0.2, 5.15), 0.22, 0.2, 0.5, mat("vr_stub", "#efe4cf", 0.7), sides=10)  # an old candle stub
    Dt.cone((fx + 0.18, -0.4, 7.5), 0.55, 0.55, 0.02, emit_mat("vr_moondisc", "#f4f6ff", 4.0), sides=16)
    # corner: a broom, a bucket, a stack of firewood
    Dt.box((-14.2, 12.6, 3.0), (0.15, 0.15, 6.0), beam, yaw=0)
    Dt.cone((-14.2, 12.6, 0.0), 0.7, 0.25, 1.4, mat("vr_broom", "#c9a45a", 0.95), sides=8)
    Dt.cone((-12.6, 12.4, 0.0), 0.6, 0.7, 1.1, door_wood, sides=10)
    Dt.cone((-12.6, 12.4, 0.35), 0.66, 0.66, 0.1, iron, sides=10)
    for i in range(3):
        for j in range(3 - i):
            Dt.cone((13.9, 9.0 + j * 0.65 + i * 0.32, 0.32 + i * 0.6), 0.32, 0.32, 0.01, beam, sides=8)
            Dt.box((13.2, 9.0 + j * 0.65 + i * 0.32, 0.32 + i * 0.6), (1.8, 0.6, 0.6), mat("vr_log", "#5a3a22", 0.9))
    # bed: a folded blanket and a little straw doll
    Dt.box((12.0, 2.3, 1.95), (4.3, 0.9, 0.25), mat("vr_fold", "#9a3e3e", 0.85))
    Dt.box((11.2, -3.0, 2.1), (0.5, 0.35, 0.8), straw)
    Dt.box((11.2, -3.0, 2.65), (0.45, 0.35, 0.4), straw)
    # pegs on the right wall with a satchel strap and a wooden sword
    for y in (6.5, 8.0):
        Dt.box((X1 - 0.5, y, 6.5), (0.6, 0.2, 0.2), beam)
    Dt.box((X1 - 0.35, 8.0, 5.3), (0.15, 0.25, 2.6), mat("vr_sword", "#9a7a4a", 0.7))
    Dt.box((X1 - 0.35, 8.0, 6.1), (0.15, 0.9, 0.18), beam)
    Dt.box((X1 - 0.35, 6.5, 5.6), (0.3, 1.2, 1.4), mat("vr_bag", "#6b4226", 0.8))
    # a cobweb in the top corner
    Dt.box((X1 - 0.6, Y0 + 0.6, H - 0.9), (1.4, 0.02, 1.4), emit_mat("vr_web", "#c8c8d8", 0.4, alpha=0.25), yaw=45)
    Dt.build()
    # a soft moonbeam from the window across the floor, with dust floating in it
    import bpy
    Mb = Batch("vr_moonbeam")
    Mb.cone((0, 0, 0), 1.6, 3.0, 9.0, emit_mat("vr_beam_glow", "#aabfff", 0.6, alpha=0.06), sides=12)
    for ob in Mb.build(shadows=False):
        ob.location = (X0 + 0.6, -1.0, 6.8)
        ob.rotation_euler = (0, math.radians(122), 0)
        ob["no_haze"] = True
    dust = emit_mat("vr_dust", "#dfe6ff", 3.0)
    for i in range(14):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.045,
                                              location=(X0 + 2.0 + rng.uniform(0, 5.5), -1.0 + rng.uniform(-1.4, 1.4),
                                                        rng.uniform(2.0, 6.5)))
        ob = bpy.context.object
        ob.data.materials.append(dust)
        ob.visible_shadow = False
        x0, y0, z0 = ob.location
        per = int(rng.uniform(90, 150))
        for f, dz in ((0, 0.0), (per // 2, rng.uniform(0.4, 0.9)), (per, 0.0)):
            ob.location = (x0 + 0.3 * math.sin(f / per * 6.28 + i), y0, z0 + dz)
            ob.keyframe_insert("location", frame=f)
        act = ob.animation_data.action
        try:
            curves = act.fcurves
        except AttributeError:                                                           # Blender 4.4+ layered actions
            curves = [c for l in act.layers for st in l.strips for cb in st.channelbags for c in cb.fcurves]
        for fc in curves:
            fc.modifiers.new("CYCLES")

    C = Batch("vr_ceiling")
    C.box((0, 0, H + 0.2), (X1 - X0 + 60, Y1 - Y0 + 60, 0.4), emit_mat("vr_ceil", "#4a3628", 0.5))
    for y in (-4.0, 2.0, 8.0):
        C.box((0, y, H - 0.4), (X1 - X0, 0.6, 0.6), beam)
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    # moonlight from the window, and a faint cool fill so the room reads at night
    K.area_light((X0 + 1.0, -1.0, 6.8), (3.0, 3.0), 260.0, "#9fb8ff", shadow=True, rot=(0, math.radians(90), 0))
    K.area_light((0, 2.0, H - 0.5), (16.0, 12.0), 420.0, "#7f8fd0", shadow=False, square=True)
    K.area_light((0, 6.0, 7.0), (14.0, 6.0), 380.0, "#ffcf9a", shadow=False, rot=(math.radians(-90), 0, 0))  # warm wash on the wall
