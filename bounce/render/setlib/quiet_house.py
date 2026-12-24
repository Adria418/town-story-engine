"""quiet_house: inside Milo's house at night, in the Listener's town (2026-12-24, saved set; metadata in
quiet_house.json). Realistic-texture experiment (see quiet_street).

Two rooms, far apart:
  * Milo's bedroom around the origin (x -14..14, y -8..12, ceiling 13). The back wall (y -8) has a BIG open window at
    x 4..12 (sill z 3.5, top z 11) looking onto the dark back yard: put the Listener outside at about (8, -20) and its
    head fills the window. Milo's bed on the left, Rex's sleeping bag on the floor, nightstand, desk, posters, toys.
  * The old storage room around x 70 (x 56..84, y -8..12): shelves of boxes and jars, a bike, paint cans, a covered
    armchair. Its back wall has an open doorway at x 76..80 (to the moonlit hall) where Mrs. Bell stands.
Every wall and the ceiling is a cutaway, so any camera angle works.
"""
import importlib.util
import math
import os

import sets_school as K
import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane, cutaway

_spec = importlib.util.spec_from_file_location("qs_mats", os.path.join(os.path.dirname(__file__), "quiet_street.py"))
QS = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(QS)

H = 13.0


def _room(name, X0, X1, Y0, Y1, wallpaper, trim, holes=()):
    """Four cutaway walls with baseboards and crown trim. holes: (wall, a, b, z0, z1) openings (wall 'back')."""
    def wall(nm, c, size, p, n, extra=None):
        B = Batch(nm)
        B.box((c[0], c[1], H / 2), (size[0], size[1], H), wallpaper)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def back(B):
        pass

    # back wall built in pieces around its openings
    Bk = Batch(name + "_back")
    xs = [X0]
    for (_, a, b, z0, z1) in holes:
        xs += [a, b]
    xs.append(X1)
    for i in range(0, len(xs), 2):
        a, b = xs[i], xs[i + 1]
        if b - a > 0.05:
            Bk.box(((a + b) / 2, Y0 - 0.25, H / 2), (b - a, 0.5, H), wallpaper)
    for (_, a, b, z0, z1) in holes:
        if z0 > 0.05:
            Bk.box(((a + b) / 2, Y0 - 0.25, z0 / 2), (b - a, 0.5, z0), wallpaper)
        Bk.box(((a + b) / 2, Y0 - 0.25, (z1 + H) / 2), (b - a, 0.5, H - z1), wallpaper)
        for x in (a - 0.25, b + 0.25):                                                  # frame
            Bk.box((x, Y0 + 0.05, (z0 + z1) / 2), (0.5, 0.4, z1 - z0 + 0.5), trim)
        Bk.box(((a + b) / 2, Y0 + 0.05, z1 + 0.25), (b - a + 1.0, 0.4, 0.5), trim)
        if z0 > 0.05:
            Bk.box(((a + b) / 2, Y0 + 0.25, z0 - 0.15), (b - a + 1.2, 0.9, 0.3), trim)  # sill
    Bk.box(((X0 + X1) / 2, Y0 + 0.05, 0.4), (X1 - X0, 0.3, 0.8), trim)                  # baseboard
    Bk.box(((X0 + X1) / 2, Y0 + 0.05, H - 0.3), (X1 - X0, 0.4, 0.6), trim)
    cutaway(Bk.build(), ((X0 + X1) / 2, Y0, 0), (0, 1, 0))
    wall(name + "_front", ((X0 + X1) / 2, Y1 + 0.25), (X1 - X0, 0.5), ((X0 + X1) / 2, Y1, 0), (0, -1, 0))
    for sx, xx in ((1, X0), (-1, X1)):
        def ex(B, xx=xx, sx=sx):
            B.box((xx + sx * 0.2, (Y0 + Y1) / 2, 0.4), (0.3, Y1 - Y0, 0.8), trim)
            B.box((xx + sx * 0.2, (Y0 + Y1) / 2, H - 0.3), (0.4, Y1 - Y0, 0.6), trim)
        wall(name + ("_left" if sx > 0 else "_right"), (xx - sx * 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0),
             (xx, (Y0 + Y1) / 2, 0), (sx, 0, 0), ex)
    C = Batch(name + "_ceil")
    C.box(((X0 + X1) / 2, (Y0 + Y1) / 2, H + 0.2), (X1 - X0 + 2, Y1 - Y0 + 2, 0.4), mat(name + "_ceilm", "#d9d4cc", 0.9))
    cutaway(C.build(shadows=False), ((X0 + X1) / 2, (Y0 + Y1) / 2, H), (0, 0, -1))


def _storage_details(D, rng, shelf, card, sheetm):
    """The lived-in clutter of the old storage room (x 56..84, y -8..12). The middle (x 62..76, y -3..12) stays clear:
    Milo and Rex stand there and the camera looks at them from +y, so the back wall behind them carries the detail."""
    import bpy
    BY = -7.7                                                    # face of the back wall
    tape = mat("qh_tape", "#c9a86a", 0.5)
    label = mat("qh_label", "#efe9da", 0.8)
    ink = mat("qh_ink", "#2a2622", 0.8)
    metal = mat("qh_metal", "#7d838a", 0.35)
    rust = _noise_mat("qh_rust", "#6a4a36", "#8a5a3a", scale=200, rough=0.9, bump=0.5, detail=6)
    dark = mat("qh_darkwood", "#3e2c20", 0.7)
    # tape strips and labels on the boxes already on the shelves and floor
    for (x, y, sz) in ((64, -5.5, 2.4), (66.5, -5.8, 2.0), (73.5, -5.6, 2.2)):
        top = sz if sz > 2 else 2.4 + sz
        D.box((x, y, top + 0.01), (0.35, sz * 1.02, 0.03), tape)
        D.box((x, y + sz / 2 + 0.01, top * 0.55), (sz * 0.55, 0.03, sz * 0.32), label)
        D.box((x - sz * 0.1, y + sz / 2 + 0.03, top * 0.58), (sz * 0.35, 0.02, 0.07), ink)
    # pegboard with tools (left of the middle)
    D.box((61.2, BY + 0.05, 5.6), (4.6, 0.15, 4.2), mat("qh_peg", "#b49a72", 0.85))
    for i in range(10):
        for j in range(8):
            D.box((59.3 + i * 0.42, BY + 0.14, 3.8 + j * 0.5), (0.07, 0.02, 0.07), dark)
    D.box((59.9, BY + 0.3, 6.0), (0.18, 0.15, 2.2), mat("qh_handle", "#8a5a34", 0.6))      # hammer
    D.box((59.9, BY + 0.3, 7.1), (0.9, 0.25, 0.35), metal)
    D.box((61.2, BY + 0.25, 5.3), (1.5, 0.06, 2.6), metal)                                  # saw blade
    D.box((61.2, BY + 0.3, 6.9), (0.5, 0.2, 0.8), mat("qh_sawgrip", "#6b3a22", 0.6))
    D.box((62.5, BY + 0.3, 5.8), (0.22, 0.12, 2.0), metal)                                  # wrench
    D.cone((62.5, BY + 0.3, 6.8), 0.3, 0.3, 0.12, metal, sides=8, rot=1.57)
    D.cone((62.3, BY + 0.35, 4.3), 0.5, 0.5, 0.25, mat("qh_tape2", "#3a5a8a", 0.5), sides=12, rot=1.57)  # tape roll
    # a small high window: frosted, moonlit, with a cobweb in its corner
    D.box((69.0, BY + 0.05, 9.6), (4.0, 0.2, 2.6), mat("qh_wframe", "#6a5a48", 0.8))
    D.box((69.0, BY + 0.12, 9.6), (3.4, 0.1, 2.0), emit_mat("qh_frost", "#a9bce8", 1.4))
    D.box((69.0, BY + 0.2, 9.6), (0.12, 0.08, 2.0), mat("qh_wframe", "#6a5a48", 0.8))
    D.box((69.0, BY + 0.5, 8.35), (4.2, 0.9, 0.2), mat("qh_wframe", "#6a5a48", 0.8))          # sill
    D.cone((68.0, BY + 0.6, 8.45), 0.22, 0.2, 0.6, mat("qh_candle", "#efe4cf", 0.7), sides=10)  # old candle
    D.cone((70.4, BY + 0.6, 8.45), 0.3, 0.4, 0.5, mat("qh_pot", "#9a5b34", 0.6), sides=10)     # dead plant pot
    for k in range(4):
        D.box((70.4 + (k - 1.5) * 0.12, BY + 0.6, 9.2), (0.05, 0.05, 1.0), mat("qh_stick", "#5a4a30", 0.9))
    # an old ladder leaning on the wall, a rolled-up mattress, a toolbox, an old radio on a crate
    for sx in (-0.7, 0.7):
        D.box((71.6 + sx, BY + 1.0, 4.5), (0.22, 0.22, 9.0), mat("qh_ladder", "#8a7050", 0.8))
    for k in range(7):
        D.box((71.6, BY + 1.0 - (k - 3) * 0.04, 1.0 + k * 1.15), (1.4, 0.18, 0.18), mat("qh_ladder", "#8a7050", 0.8))
    D.box((68.5, -6.2, 1.0), (2.2, 2.2, 2.0), QS.wood_mat("qh_crate", "#8a6a44", "#a8845a", scale=2.5, rough=0.85))
    for z in (0.5, 1.5):
        D.box((68.5, -5.08, z), (2.25, 0.06, 0.2), dark)
    D.box((68.3, -6.2, 2.35), (1.5, 0.8, 0.7), mat("qh_radio", "#7a4a2a", 0.45))           # old radio
    D.box((68.3, -5.78, 2.35), (0.9, 0.04, 0.45), mat("qh_grille", "#c9b28a", 0.7))
    D.cone((68.95, -5.75, 2.35), 0.14, 0.14, 0.08, metal, sides=10, rot=1.57)
    D.box((62.2, -6.4, 0.55), (2.4, 1.1, 1.1), mat("qh_toolbox", "#b8352a", 0.4))         # red toolbox
    D.box((62.2, -6.4, 1.2), (1.2, 0.2, 0.25), metal)
    # suitcases stacked by the left shelves, a rocking horse, a hat box
    for k, (c, h) in enumerate((("#5a3a2a", 1.0), ("#2f4a5e", 0.85), ("#7a6a3a", 0.7))):
        z = sum((1.0, 0.85, 0.7)[:k])
        D.box((60.2, 9.0, z + h / 2), (2.8 - k * 0.3, 1.8 - k * 0.15, h), mat("qh_case%d" % k, c, 0.55))
        D.box((60.2, 9.0, z + h + 0.05), (0.5, 0.2, 0.15), metal)
    horse = mat("qh_horse", "#e9e2d2", 0.6)
    D.box((79.0, -4.5, 2.2), (2.6, 0.9, 1.1), horse)                                       # rocking horse body
    D.box((80.2, -4.5, 3.2), (0.7, 0.8, 1.4), horse)                                       # neck
    D.box((80.7, -4.5, 3.8), (1.2, 0.75, 0.65), horse)                                     # head
    D.box((80.0, -4.5, 3.5), (0.4, 0.95, 1.4), mat("qh_mane", "#7a3a22", 0.8))
    D.box((79.0, -4.5, 2.75), (1.0, 1.0, 0.12), mat("qh_saddle", "#b8352a", 0.5))
    for sy in (-0.45, 0.45):
        for sx in (-0.9, 0.9):
            D.box((79.0 + sx, -4.5 + sy, 1.15), (0.22, 0.22, 1.2), horse)
        D.box((79.0, -4.5 + sy, 0.35), (3.6, 0.2, 0.3), mat("qh_rocker", "#8a5a34", 0.6))
    # a coat rack with old coats, an umbrella, and a hat box
    D.cone((82.6, -6.4, 0.0), 0.6, 0.15, 0.3, dark, sides=10)
    D.cone((82.6, -6.4, 0.3), 0.12, 0.12, 7.4, dark, sides=8)
    D.box((82.6, -6.0, 6.0), (1.2, 0.8, 3.4), mat("qh_coat", "#4a5a3a", 0.9))
    D.box((82.4, -6.8, 5.6), (1.0, 0.7, 3.8), mat("qh_coat2", "#6a3a3a", 0.9))
    D.cone((83.2, -5.5, 0.0), 0.1, 0.35, 3.6, mat("qh_umbrella", "#2a2a3a", 0.5), sides=8)
    D.cone((58.8, 9.8, 2.55), 0.75, 0.75, 0.9, mat("qh_hatbox", "#c87a8a", 0.7), sides=16)
    # a worn rug under the middle, and a rolled carpet by the right shelves
    D.box((69.0, 1.5, 0.03), (10.0, 7.0, 0.04), _noise_mat("qh_oldrug", "#6a3a32", "#8a4f3e", scale=160, rough=0.95,
                                                          bump=0.4, detail=6))
    D.box((69.0, 1.5, 0.05), (9.0, 6.0, 0.03), _noise_mat("qh_oldrug2", "#7f5a3a", "#9a7048", scale=160, rough=0.95))
    D.box((80.6, 1.6, 0.6), (1.2, 6.5, 1.2), _noise_mat("qh_roll", "#4a5a7a", "#5e6f90", scale=120, rough=0.95))
    # a stack of old books and a mouse hole in the baseboard (a little secret for sharp eyes)
    for k in range(5):
        D.box((74.6, -5.0, 0.2 + k * 0.38), (1.4 - (k % 2) * 0.15, 1.0, 0.36),
              mat("qh_oldbook%d" % (k % 3), ("#5a2a2a", "#2a4a3a", "#7a6a4a")[k % 3], 0.7), yaw=(k * 7) % 15)
    D.box((65.6, BY + 0.06, 0.35), (0.6, 0.06, 0.7), mat("qh_hole", "#0e0b0a", 0.9))
    # cobwebs in the top corners
    web = emit_mat("qh_web", "#c8c8d8", 0.35, alpha=0.22)
    for (x, y, yaw) in ((56.6, -7.4, 45), (83.4, -7.4, -45), (56.6, 11.4, -45)):
        D.box((x, y, H - 1.0), (1.8, 0.02, 1.8), web, yaw=yaw)
    # the bare bulb on its cord swings a tiny bit; dust floats in the light from the little window
    import sets as _S
    Lb = Batch("qh_bulb")
    Lb.cone((0, 0, -2.0), 0.05, 0.05, 2.0, mat("qh_cord", "#1d1d20", 0.6), sides=6)
    Lb.sphere((0, 0, -2.3), 0.45, mat("qh_bulb", "#e8e2c8", 0.2))
    for ob in Lb.build():
        ob.location = (70.0, 2.0, H)
        for f, a in ((0, -3.0), (60, 3.0), (120, -3.0)):
            ob.rotation_euler = (math.radians(a), math.radians(a * 0.4), 0)
            ob.keyframe_insert("rotation_euler", frame=f)
        _cycle(ob)
    dust = emit_mat("qh_dust", "#dfe6ff", 2.5)
    for i in range(18):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.04,
                                              location=(rng.uniform(66.5, 71.5), rng.uniform(-7.0, -2.0),
                                                        rng.uniform(2.0, 9.0)))
        ob = bpy.context.object
        ob.data.materials.append(dust)
        ob.visible_shadow = False
        x0, y0, z0 = ob.location
        per = int(rng.uniform(90, 150))
        for f, dz in ((0, 0.0), (per // 2, rng.uniform(0.4, 0.9)), (per, 0.0)):
            ob.location = (x0 + 0.3 * math.sin(f / per * 6.28 + i), y0, z0 + dz)
            ob.keyframe_insert("location", frame=f)
        _cycle(ob)
    K.area_light((69.0, -6.5, 9.4), (3.0, 2.0), 90.0, "#a9bce8", shadow=True, rot=(math.radians(-70), 0, 0))


def _bedroom_details(B, rng, wood, sheet):
    """Milo's bedroom, lived in. Kept off the middle of the floor (x -6..9, y -4..8), where Milo and Rex stand, and off
    the window (x 4..12 on the back wall). The front wall (y 12) is what the reverse shots see, so it gets the most."""
    FY = 11.75                                                   # face of the front wall
    RX = 13.75                                                   # face of the right wall
    dark = mat("qb_dark", "#2a2622", 0.6)
    white = mat("qb_white", "#efece4", 0.6)
    metal = mat("qb_metal", "#9aa0a8", 0.3)
    # wall things hide with their wall (cutaway) so a camera behind that wall never looks through them
    Fw, Rw, Bw, Cw = Batch("qb_front"), Batch("qb_right"), Batch("qb_backw"), Batch("qb_ceil")
    # --- front wall: the door, a hoodie on a hook, a wall clock
    Fw.box((-5.0, FY - 0.05, 3.5), (4.2, 0.3, 7.2), mat("qb_doorframe", "#efece4", 0.55))
    door = QS.wood_mat("qb_door", "#8a6442", "#a07650", scale=1.5, rough=0.55)
    Fw.box((-5.0, FY - 0.2, 3.3), (3.4, 0.2, 6.6), door)
    for k in range(2):
        Fw.box((-5.0, FY - 0.32, 1.9 + k * 2.9), (2.6, 0.06, 2.2), mat("qb_doorpanel", "#7a5638", 0.6))
    Fw.sphere((-6.3, FY - 0.45, 3.3), 0.18, mat("qb_knob", "#c9a24a", 0.25))
    Fw.box((-8.0, FY - 0.2, 6.2), (0.25, 0.4, 0.25), dark)                                   # hook
    Fw.box((-8.0, FY - 0.45, 4.9), (1.6, 0.5, 2.6), mat("qb_hoodie", "#d9622b", 0.9))        # orange hoodie
    Fw.box((-8.0, FY - 0.45, 6.0), (0.9, 0.55, 0.6), mat("qb_hood", "#c25424", 0.9))
    Fw.cone((-5.0, FY - 0.15, 9.2), 0.9, 0.9, 0.15, white, sides=20, rot=1.57)                # clock
    Fw.cone((-5.0, FY - 0.08, 9.2), 1.0, 1.0, 0.12, mat("qb_clockrim", "#3b82c4", 0.4), sides=20, rot=1.57)
    Fw.box((-5.0, FY - 0.25, 9.45), (0.08, 0.04, 0.55), dark)
    Fw.box((-4.8, FY - 0.25, 9.2), (0.45, 0.04, 0.08), dark)
    # sneakers by the door, a basketball, a laundry basket with clothes spilling out
    for k, x in enumerate((-2.6, -1.8)):
        Fw.box((x, 10.4, 0.3), (0.6, 1.3, 0.55), mat("qb_shoe", "#e9e6df", 0.6), yaw=10 * k)
        Fw.box((x, 10.4, 0.06), (0.65, 1.35, 0.12), mat("qb_sole", "#c8352b", 0.6), yaw=10 * k)
    Fw.sphere((0.2, 10.3, 0.75), 0.75, _noise_mat("qb_ball", "#d9622b", "#c25424", scale=60, rough=0.7))
    Fw.cone((-12.2, 10.2, 0.0), 1.2, 1.4, 2.2, mat("qb_basket", "#b9a07a", 0.85), sides=12)
    for k, c in enumerate(("#3b82c4", "#e9e6df", "#c8352b")):
        Fw.box((-12.2 + (k - 1) * 0.5, 10.2 + (k % 2) * 0.3, 2.2 + k * 0.15), (1.2, 1.0, 0.35),
              mat("qb_cloth%d" % k, c, 0.9), yaw=k * 30)
    Fw.box((-11.0, 8.6, 0.08), (1.6, 1.2, 0.12), mat("qb_cloth0", "#3b82c4", 0.9), yaw=25)    # a sock trail
    # dresser with drawers, and on top: a lamp, a trophy, a piggy bank, a fishbowl
    Fw.box((4.0, 10.7, 2.0), (5.4, 2.0, 4.0), wood)
    for z in (0.9, 2.1, 3.3):
        Fw.box((4.0, 9.68, z), (5.0, 0.06, 1.0), mat("qb_drawer", "#8a5a34", 0.55))
        for dx in (-1.3, 1.3):
            Fw.box((4.0 + dx, 9.6, z), (0.5, 0.12, 0.15), metal)
    Fw.cone((2.2, 10.7, 4.0), 0.4, 0.3, 1.2, mat("qb_lampb", "#3a3a40", 0.4), sides=12)
    Fw.cone((2.2, 10.7, 5.1), 0.95, 0.55, 1.0, mat("qb_shade", "#e9dcc0", 0.9), sides=14)
    Fw.box((3.7, 10.8, 4.2), (0.8, 0.8, 0.4), mat("qb_trophyb", "#3a3a40", 0.4))
    Fw.cone((3.7, 10.8, 4.4), 0.12, 0.12, 0.8, mat("qb_gold", "#e6b838", 0.2), sides=8)
    Fw.cone((3.7, 10.8, 5.2), 0.15, 0.45, 0.6, mat("qb_gold", "#e6b838", 0.2), sides=10)
    Fw.sphere((5.0, 10.6, 4.45), 0.45, mat("qb_piggy", "#f2a0b8", 0.4), scale=(1.3, 0.9, 0.9))
    Fw.sphere((6.3, 10.7, 4.6), 0.6, mat("qb_bowl", "#bfe3ff", 0.05), scale=(1.0, 1.0, 0.9))
    Fw.box((6.3, 10.7, 4.55), (0.3, 0.12, 0.2), mat("qb_fish", "#f08a24", 0.4))
    # a cork board above the dresser with pinned drawings and photos, and string lights along the top of the wall
    Fw.box((4.0, FY - 0.08, 7.4), (5.0, 0.15, 3.2), _noise_mat("qb_cork", "#b08a5a", "#c49c68", scale=200, rough=0.95))
    for k, (x, z, c) in enumerate(((2.4, 8.2, "#f4efe2"), (3.6, 7.0, "#bfe3ff"), (5.0, 8.1, "#f2e2a0"),
                                   (5.9, 6.8, "#f4efe2"), (2.9, 6.6, "#f2c0d0"))):
        Fw.box((x, FY - 0.2, z), (1.1, 0.04, 0.9), mat("qb_note%d" % k, c, 0.8), yaw=(k - 2) * 4)
        Fw.sphere((x, FY - 0.25, z + 0.35), 0.08, mat("qb_pin", "#c8352b", 0.4))
    glow = emit_mat("qb_bulbs", "#ffcf8a", 3.0)
    for k in range(26):
        x = -13.0 + k * 1.04
        sag = 0.35 * math.sin(math.pi * ((k % 6) / 6.0))
        Fw.sphere((x, FY - 0.3, H - 1.2 - sag), 0.12, glow)
    Fw.box((0.0, FY - 0.25, H - 1.15), (26.5, 0.03, 0.03), dark)
    S.point((-6.0, 10.5, H - 1.6), "#ffb870", 40.0, 2.0)
    S.point((6.0, 10.5, H - 1.6), "#ffb870", 40.0, 2.0)
    # a pennant over the desk; a world map and framed pictures on the right wall; a skateboard leaning on it
    Fw.box((10.0, FY - 0.1, 7.8), (3.4, 0.05, 1.2), mat("qb_pennant", "#c8352b", 0.6))
    Fw.box((10.0, FY - 0.14, 7.8), (2.2, 0.04, 0.35), white)
    Rw.box((RX - 0.06, -3.0, 7.6), (0.1, 5.0, 3.4), mat("qb_mapframe", "#3a2a1e", 0.6))
    Rw.box((RX - 0.12, -3.0, 7.6), (0.06, 4.6, 3.0), _noise_mat("qb_map", "#5a8ac0", "#7aa0c8", scale=8, rough=0.8))
    for (y, z, w, h) in ((-3.8, 7.9, 1.4, 1.0), (-2.0, 7.2, 1.2, 0.9), (-3.0, 8.4, 0.8, 0.5)):
        Rw.box((RX - 0.16, y, z), (0.05, w, h), mat("qb_land", "#7aa04a", 0.8))
    for k, (y, z) in enumerate(((2.0, 9.0), (4.0, 9.4), (6.0, 8.8))):
        Rw.box((RX - 0.08, y, z), (0.1, 1.5, 1.8), dark)
        Rw.box((RX - 0.14, y, z), (0.05, 1.2, 1.5), mat("qb_photo%d" % k, ("#e0a060", "#80b0d0", "#a0c080")[k], 0.5))
    Rw.box((RX - 0.5, -6.6, 2.0), (0.4, 1.0, 3.8), mat("qb_deck", "#2a5a3a", 0.5), yaw=0)
    for z in (0.7, 3.3):
        for dy in (-0.35, 0.35):
            Rw.cone((RX - 0.85, -6.6 + dy, z), 0.22, 0.22, 0.25, mat("qb_wheel", "#e6b838", 0.5), sides=10)
    # a beanbag in the corner under the window, a comic book on it; a trash can with paper balls under the desk
    Bw.sphere((12.0, -5.2, 1.2), 1.6, _noise_mat("qb_beanbag", "#6a3aa0", "#7d4ab8", scale=120, rough=0.9, bump=0.4),
             scale=(1.1, 1.1, 0.75), jitter=rng)
    Bw.box((11.8, -5.0, 2.35), (1.0, 1.3, 0.1), mat("qb_comic", "#e6b838", 0.6), yaw=20)
    Fw.cone((11.5, 10.4, 0.0), 0.7, 0.8, 1.6, mat("qb_bin", "#3a5a8a", 0.5), sides=12)
    for k in range(4):
        Bw.sphere((11.5 + (k - 1.5) * 0.3, 10.4 + (k % 2) * 0.3, 1.7 + (k % 2) * 0.2), 0.3, white, seg=7, rings=5,
                 jitter=rng)
    Fw.sphere((9.6, 10.9, 0.25), 0.3, white, seg=7, rings=5, jitter=rng)                     # one that missed
    # a shelf on the back wall between the posters and the window, with a model rocket and a snow globe
    Bw.box((0.0, -7.4, 8.2), (4.0, 0.9, 0.25), wood)
    Bw.cone((-1.0, -7.3, 8.33), 0.3, 0.3, 1.6, white, sides=10)
    Bw.cone((-1.0, -7.3, 9.93), 0.3, 0.0, 0.6, mat("qb_rocket", "#c8352b", 0.4), sides=10)
    Bw.sphere((0.6, -7.3, 8.8), 0.45, mat("qb_globe", "#dff0ff", 0.05))
    Bw.box((1.4, -7.3, 8.7), (0.6, 0.6, 0.7), mat("qb_dino", "#4f9a4a", 0.5))
    # glow-in-the-dark stars on the ceiling
    star = emit_mat("qb_star", "#c8ffb0", 1.6)
    for k in range(14):
        Cw.box((rng.uniform(-12, 12), rng.uniform(-6, 10), H - 0.02), (0.35, 0.35, 0.02), star, yaw=rng.uniform(0, 90))
    cutaway(Fw.build(), (0, 12.0, 0), (0, -1, 0))
    cutaway(Rw.build(), (14.0, 2.0, 0), (-1, 0, 0))
    cutaway(Bw.build(), (0, -8.0, 0), (0, 1, 0))
    cutaway(Cw.build(shadows=False), (0, 2.0, H), (0, 0, -1))


def _cycle(ob):
    act = ob.animation_data.action
    try:
        curves = act.fcurves
    except AttributeError:                                                           # Blender 4.4+ layered actions
        curves = [c for l in act.layers for st in l.strips for cb in st.channelbags for c in cb.fcurves]
    for fc in curves:
        fc.modifiers.new("CYCLES")


def build(rng, lk):
    floor = QS.wood_mat("qh_floor", "#6a4a30", "#8a6442", scale=1.0, rough=0.55)
    plane("qh_floor", -40, -40, 110, 40, 0.0, floor)
    seam = mat("qh_seam", "#2e2016", 0.9)
    F = Batch("qh_floor_seams")
    for k in range(-30, 92):
        F.box((k * 1.3, 2.0, 0.012), (0.06, 20.0, 0.02), seam)
    F.build(shadows=False)
    trim = mat("qh_trim", "#efece4", 0.55)
    paper = QS.siding_mat("qh_paper", "#b5a68c", "#9c8e76", board=2.0)              # striped blue wallpaper
    paper2 = _noise_mat("qh_paper2", "#8a8276", "#a39a8c", scale=160, rough=0.9, bump=0.4, detail=8)   # old plaster
    # ---------------- Milo's bedroom
    WX0, WX1, WZ0, WZ1 = 4.0, 12.0, 3.5, 11.0
    _room("qh_bed", -14.0, 14.0, -8.0, 12.0, paper, trim, holes=[("back", WX0, WX1, WZ0, WZ1)])
    B = Batch("qh_bedroom")
    wood = QS.wood_mat("qh_wood", "#7a5032", "#9a6a44", scale=2.0, rough=0.5)
    blanket = _noise_mat("qh_blanket", "#2f5fa0", "#3b72bb", scale=200, rough=0.95, bump=0.5, detail=6)
    sheet = mat("qh_sheet", "#e9e6df", 0.9)
    # window: mullions (open, no glass) and curtains blowing a little
    cx = (WX0 + WX1) / 2
    B.box((cx, -8.0, (WZ0 + WZ1) / 2), (0.25, 0.3, WZ1 - WZ0), trim)
    B.box((cx, -8.0, (WZ0 + WZ1) / 2), (WX1 - WX0, 0.3, 0.25), trim)
    cur = _noise_mat("qh_curtain", "#c9c2b2", "#e2dccd", scale=90, rough=0.95, bump=0.6, detail=5)
    Cu = Batch("qh_curtains")
    for sx in (-1, 1):
        for k in range(5):
            Cu.box((cx + sx * (4.6 + k * 0.35), -7.4, 6.8), (0.45, 0.35 + 0.15 * (k % 2), 12.0), cur)
    Cu.box((cx, -7.3, H - 0.6), (WX1 - WX0 + 5, 0.25, 0.25), mat("qh_rod", "#2a2a2e", 0.4))
    cutaway(Cu.build(), (0, -8.0, 0), (0, 1, 0))                    # curtains hide with the back wall
    # Milo's bed (left), headboard on the back wall
    B.box((-8.0, -3.0, 1.2), (6.0, 10.0, 1.4), wood)
    B.box((-8.0, -3.0, 2.2), (5.6, 9.6, 0.7), sheet)
    B.box((-8.0, -1.5, 2.65), (5.8, 6.8, 0.35), blanket)
    B.box((-8.0, -6.7, 2.9), (3.6, 1.6, 0.8), sheet)                                      # pillow
    B.box((-8.0, -7.8, 3.4), (6.2, 0.4, 4.4), wood)                                       # headboard
    for x in (-10.8, -5.2):
        B.box((x, 1.8, 0.6), (0.5, 0.5, 1.2), wood)
    # Rex's sleeping bag on the floor (right of the bed) with a pillow
    bag = _noise_mat("qh_bag", "#b8452e", "#d0583a", scale=150, rough=0.9, bump=0.6, detail=6)
    B.box((-9.8, 7.0, 0.35), (3.6, 8.0, 0.7), bag)                                        # along the left wall,
    B.box((-9.8, 3.4, 0.75), (2.6, 1.2, 0.5), sheet)                                      # out of every shot's way
    Ns = Batch("qh_nightstand")                                         # hides with the back wall
    # nightstand with a lamp (off) and an alarm clock
    Ns.box((-3.6, -6.5, 1.6), (2.4, 2.0, 3.2), wood)
    Ns.cone((-3.6, -6.5, 3.2), 0.45, 0.35, 1.4, mat("qh_lampbase", "#3a3a40", 0.4), sides=12)
    Ns.cone((-3.6, -6.5, 4.4), 1.0, 0.6, 1.1, mat("qh_shade", "#e9dcc0", 0.9), sides=14)
    Ns.box((-3.0, -6.6, 3.6), (0.9, 0.5, 0.7), mat("qh_clock", "#c8352b", 0.5))
    Ns.box((-3.0, -6.32, 3.6), (0.6, 0.05, 0.4), emit_mat("qh_clockface", "#7dff9a", 2.0))
    cutaway(Ns.build(), (0, -8.0, 0), (0, 1, 0))
    # desk + toys on the right (they hide with their walls, like the wall things)
    Dk, Ts = Batch("qh_desk"), Batch("qh_toys")
    Dk.box((10.0, 8.5, 3.0), (7.0, 3.0, 0.4), wood)
    for x in (7.0, 13.0):
        for y in (7.3, 9.7):
            Dk.box((x, y, 1.4), (0.4, 0.4, 2.8), wood)
    Dk.box((9.0, 8.4, 3.6), (2.2, 1.6, 0.8), mat("qh_books", "#3c6a3a", 0.7))
    Dk.box((11.5, 8.6, 3.9), (1.6, 0.3, 1.4), mat("qh_frame", "#22252b", 0.4))
    Ts.box((13.2, 2.0, 2.4), (1.4, 5.0, 4.8), wood)                                       # toy shelf
    for z, c in ((1.2, "#e6b838"), (2.8, "#3b82c4"), (4.4, "#d64545")):
        Ts.box((12.9, 1.0, z), (0.9, 1.2, 1.0), mat("qh_toy" + c.strip("#"), c, 0.5))
        Ts.box((12.9, 3.0, z), (0.9, 1.0, 0.8), mat("qh_toyb" + c.strip("#"), c, 0.5))
    cutaway(Dk.build(), (0, 12.0, 0), (0, -1, 0))
    cutaway(Ts.build(), (14.0, 2.0, 0), (-1, 0, 0))
    Po = Batch("qh_posters")                                             # hide with the back wall
    for i, (x, c) in enumerate(((-11.0, "#e06a3a"), (-4.0, "#3aa0c8"))):                 # posters
        Po.box((x, -7.7, 9.0), (3.2, 0.1, 4.2), mat("qh_poster%d" % i, c, 0.6))
        Po.box((x, -7.62, 9.3), (2.4, 0.08, 2.0), mat("qh_postin%d" % i, "#f4efe2", 0.6))
    cutaway(Po.build(), (0, -8.0, 0), (0, 1, 0))
    B.box((-1.0, 4.0, 0.03), (9.0, 6.0, 0.04), _noise_mat("qh_rug", "#6a3a5a", "#82476e", scale=200, rough=0.95))
    _bedroom_details(B, rng, wood, sheet)
    B.build()
    # the back yard outside the window: a fence, a tree and the moon (so the window is never a black hole)
    Y = Batch("qh_yard")
    Y.box((0, -60, 0.0), (200, 100, 0.2), S.grass_mat("qh_yardgrass"))
    for k in range(40):
        Y.box((-30 + k * 1.5, -34.0, 1.8), (0.5, 0.25, 3.6), mat("qh_yfence", "#8a8478", 0.8))
    Y.box((0, -34.2, 1.4), (62, 0.2, 0.3), mat("qh_yfence", "#8a8478", 0.8))
    leaf = _noise_mat("qh_yleaf", "#1c2e22", "#2c4634", scale=200, rough=0.9, bump=0.8, detail=6)
    for (x, y, s) in ((-4, -44, 1.3), (22, -48, 1.5), (40, -40, 1.2)):
        Y.cone((x, y, 0), 0.8 * s, 0.5 * s, 9 * s, mat("qh_ytrunk", "#2a2018", 0.9), sides=8)
        for k in range(18):
            a, r = rng.uniform(0, 6.28), rng.uniform(0, 4.5 * s)
            Y.sphere((x + math.cos(a) * r, y + math.sin(a) * r, 9 * s + rng.uniform(0, 6) * s), 2.6 * s, leaf, jitter=rng)
    Y.build()
    S.point((cx, -30, 22), "#9fb4ff", 5000.0, 8.0)                                       # moonlight in the yard
    K.area_light((cx, -7.0, 7.0), (7.0, 7.0), 220.0, "#9fb8ff", shadow=True, rot=(math.radians(-90), 0, 0))  # through window
    K.area_light((0, 2.0, H - 0.5), (22.0, 16.0), 200.0, "#8a94c0", shadow=False)        # dim night fill
    S.point((-3.0, -5.6, 3.8), "#7dff9a", 6.0, 0.3)                                     # tiny glow from the clock
    # ---------------- the storage room (x 56..84)
    DX0, DX1 = 76.0, 80.0
    _room("qh_store", 56.0, 84.0, -8.0, 12.0, paper2, mat("qh_trim2", "#8a7a66", 0.7), holes=[("back", DX0, DX1, 0.0, 8.5)])
    D = Batch("qh_storage")
    shelf = QS.wood_mat("qh_shelf", "#5a4130", "#6f5039", scale=2.0, rough=0.8)
    card = _noise_mat("qh_card", "#a27a4e", "#b88f5f", scale=180, rough=0.95, bump=0.5, detail=6)
    for sx0, sy, w in ((57.2, -3.0, 2.0), (82.8, 3.0, 2.0)):                              # tall shelves on the walls
        for z in (0.2, 3.2, 6.2, 9.2):
            D.box((sx0, sy, z), (w, 9.0, 0.3), shelf)
        for y in (sy - 4.3, sy + 4.3):
            D.box((sx0, y, 5.0), (w, 0.3, 10.0), shelf)
        for z in (0.35, 3.35, 6.35, 9.35):
            y = sy - 3.6
            while y < sy + 3.4:
                bw, bh = rng.uniform(1.2, 2.2), rng.uniform(1.0, 2.4)
                D.box((sx0, y + bw / 2, z + bh / 2), (w * 0.9, bw, bh), card if rng.random() < 0.7 else
                      mat("qh_jar%d" % rng.randrange(3), ("#6b7a3a", "#8a3a2a", "#c9b28a")[rng.randrange(3)], 0.4))
                y += bw + 0.15
    for (x, y, s) in ((64, -5.5, 2.4), (66.5, -5.8, 2.0), (65, -5.6, 1.6), (73.5, -5.6, 2.2)):
        D.box((x, y, s / 2 if s > 2 else 2.4 + s / 2), (s * 1.2, s, s), card)                  # box stacks
    for (x, y) in ((71, -6.5), (72.4, -6.6)):
        D.cone((x, y, 0), 0.6, 0.6, 1.2, mat("qh_can", "#8a8f96", 0.4), sides=12)           # paint cans
    sheetm = _noise_mat("qh_dustsheet", "#c8c2b4", "#ddd7c9", scale=80, rough=0.95, bump=0.8, detail=6)
    D.sphere((80.0, 8.5, 2.0), 2.6, sheetm, scale=(1.2, 1.0, 0.9), jitter=rng)               # covered armchair
    D.box((60.0, 3.0, 2.2), (0.3, 4.6, 3.0), mat("qh_bike", "#b83a2e", 0.4))                 # a bike on the wall
    for y in (1.2, 4.8):
        D.cone((60.0, y, 2.2), 1.3, 1.3, 0.25, mat("qh_tire", "#1d1d20", 0.7), sides=16)
    _storage_details(D, rng, shelf, card, sheetm)
    D.build()
    # the moonlit hall beyond the doorway
    Hb = Batch("qh_hall")
    Hb.box(((DX0 + DX1) / 2, -14, H / 2), (14, 0.5, H), paper2)
    Hb.box(((DX0 + DX1) / 2, -12, 0.02), (14, 8, 0.04), floor)
    Hb.build()
    K.area_light(((DX0 + DX1) / 2, -11.0, 9.0), (4.0, 4.0), 300.0, "#9fb8ff", shadow=True,
                 rot=(math.radians(-50), 0, 0))
    K.area_light((70.0, 2.0, H - 0.5), (24.0, 16.0), 220.0, "#6f80c8", shadow=False)
    K.area_light((70.0, 8.0, 6.0), (10.0, 6.0), 120.0, "#ffcf9a", shadow=False, rot=(math.radians(-90), 0, 0))
