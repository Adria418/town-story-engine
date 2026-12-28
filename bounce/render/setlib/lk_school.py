"""lk_school: every place in THE LAST KID OUT (2026-12-28; metadata in lk_school.json). Maple Hill School on a sunny
afternoon, inside and out. Camera side is +y everywhere. The doors, ceiling lights and clocks are PROPS (lk_door_front,
lk_tube, lk_clock_259/300) so the plan can slam the doors and switch the lights off one by one.

  x 0    OUTSIDE THE FRONT: a three-storey red-brick school (front wall at y -14), a white portico over the double
         front doors (doorway x -3.6..3.6, z 0..8, hinges for the door props at x -3.6 and 3.6, y -14), the MAPLE HILL
         SCHOOL sign, a clock spot over the portico (prop at (0, -13.6, 15)), flagpole, lawns, hedges, trees, bike
         rack, benches, the front path to the sidewalk (y 18..22), the street (y 22..34) with a parked school bus,
         houses and trees across the street.
  x 100  MAIN HALLWAY (afternoon): X 93..107, Y -60..14, H 12. The FRONT DOORS at the far end (doorway x 96.4..103.6,
         y -60, hinges x 96.4 / 103.6) with bright daylight outside; lockers down both sides, posters, bulletin board
         of drawings, banner and EXIT sign over the doors, a clock spot over the doors (prop at (100, -59.6, 9.2)),
         trophy case, water fountain, bins. Ceiling light spots every 10 studs at z 11.85 (props lk_tube).
  x 200  STAIRWELL: X 192..208, Y -20..14, H 18. Stairs climb along the left wall from y 10 (bottom) to y -8 (z 9),
         a landing over the back-left corner. The open space UNDER THE STAIRS (x 193..198, y -18..-6) is where the
         little brother hides at about (197.5, -14). The PRINCIPAL'S OFFICE door is in the back wall right behind it
         (doorway x 199..202.2, y -20, hinge at x 199, prop lk_door_office). Lost + found bin, mop bucket, boxes, a
         high window with a sunbeam, an OFFICE sign.
  x 300  PRINCIPAL'S OFFICE: X 292..308, Y -16..12, H 11. A big desk along x at (300, -8) (top z 3.1, the drawer
         prop goes at (302, -6.1)), leather chair, bookshelves, flags, certificates, filing cabinets, window with
         blinds and daylight, plant, globe, trophy shelf. The door (from the stairwell) is on the right wall.
"""
import importlib.util
import math
import os
import random

import bpy

import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane, point

_spec = importlib.util.spec_from_file_location("qs_mats_lk", os.path.join(os.path.dirname(__file__), "quiet_street.py"))
QS = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(QS)
_spec2 = importlib.util.spec_from_file_location("sr_lk", os.path.join(os.path.dirname(__file__), "sus_rooms.py"))
SR = importlib.util.module_from_spec(_spec2)
_spec2.loader.exec_module(SR)
wall_img, glow, spot = SR.wall_img, SR.glow, SR.spot


# ================================================================== outside the front
def front(B, T, M, rng, dark):
    FY = -14.0                                                          # front face of the school
    # ground: lawn, path, sidewalk, curb, street, far sidewalk and lawns
    plane("lk_lawn", -88, -40, 88, 18, 0.0, M["lawn"])
    B.box((0, 2.0, 0.03), (9.0, 32.0, 0.06), M["path"])                  # front path
    B.box((0, -12.0, 0.05), (18.0, 4.0, 0.1), M["path"])                 # landing at the doors
    B.box((0, 20.0, 0.06), (176.0, 4.0, 0.12), M["path"])               # sidewalk
    B.box((0, 22.1, 0.1), (176.0, 0.3, 0.2), M["curb"])
    plane("lk_street", -88, 22.2, 88, 34, 0.0, M["asphalt"])
    for k in range(-8, 9):
        B.box((k * 10.0, 28.0, 0.02), (5.0, 0.35, 0.02), M["yellow"])
    for k in range(-3, 4):                                              # crosswalk in front of the school
        B.box((k * 1.3, 28.0, 0.025), (0.8, 11.0, 0.02), M["white"])
    B.box((0, 35.9, 0.06), (176.0, 3.6, 0.12), M["path"])
    plane("lk_lawn2", -88, 37.7, 88, 90, 0.0, M["lawn"])
    # the school: brick front, three floors of windows, white bands, parapet
    W0, W1, HT = -58.0, 58.0, 26.0
    for (x0_, x1_) in ((W0, -3.9), (3.9, W1)):                            # the block (front face at y -14), with
        B.box(((x0_ + x1_) / 2, FY - 9.0, HT / 2), (x1_ - x0_, 18.0, HT), M["brick"])   # a doorway passage
    B.box((0, FY - 9.0, (8.6 + HT) / 2), (7.8, 18.0, HT - 8.6), M["brick"])
    B.box((0, FY - 9.0, 8.5), (7.8, 18.0, 0.2), M["white"])
    B.box((0, FY + 0.05, 0.7), (W1 - W0 + 0.4, 0.3, 1.4), M["stone"])    # base course
    for z in (9.0, 17.5):
        B.box((0, FY + 0.15, z), (W1 - W0 + 0.4, 0.5, 0.5), M["white"])
    B.box((0, FY + 0.2, HT + 0.4), (W1 - W0 + 1.0, 0.8, 0.9), M["white"])
    B.box((0, FY - 9.0, HT + 1.2), (W1 - W0, 18.0, 0.8), M["roof"])
    for x in range(int(W0) + 4, int(W1), 8):                            # parapet blocks
        B.box((x, FY - 0.1, HT + 1.6), (2.0, 0.6, 0.8), M["white"])
    for fl, z0 in enumerate((2.6, 11.0, 19.4)):
        for x in range(-52, 53, 8):
            if fl == 0 and abs(x) < 10:
                continue
            if fl == 1 and abs(x) < 6:
                continue
            win = M["glass_class"] if (x // 8 + fl) % 3 else M["glass_class2"]
            B.box((x, FY + 0.06, z0 + 2.4), (4.2, 0.1, 4.6), win)
            for (bx, bz, bw, bh) in ((x, z0 + 0.05, 4.8, 0.3), (x, z0 + 4.75, 4.8, 0.3),
                                     (x - 2.25, z0 + 2.4, 0.3, 4.9), (x + 2.25, z0 + 2.4, 0.3, 4.9),
                                     (x, z0 + 2.4, 0.18, 4.6), (x, z0 + 3.6, 4.2, 0.16)):
                B.box((bx, FY + 0.2, bz), (bw, 0.3, bh), M["white"])
            B.box((x, FY + 0.45, z0 - 0.15), (5.2, 0.9, 0.3), M["stone"])          # sill
            if rng.random() < 0.45:                                                  # kids' drawings in the window
                wall_img("lk_draw%d.png" % rng.randrange(4), x + rng.uniform(-1.0, 1.0), FY + 0.13,
                         z0 + rng.uniform(1.4, 3.2), 1.1, 1.1, facing="-y", strength=0.15, tilt=rng.uniform(-6, 6))
    # the doorway (open: the door leaves are props) with a peek of the hall inside
    B.box((0, FY - 6.0, 0.02), (7.2, 12.0, 0.04), M["floor_tile"])
    B.box((0, FY - 12.0, 4.5), (7.2, 0.3, 9.0), M["hall_in"])
    for sx in (-1, 1):
        B.box((sx * 3.97, FY - 6.05, 1.8), (0.5, 11.9, 3.6), M["wall_lo"])
        B.box((sx * 3.97, FY - 6.05, 6.1), (0.5, 11.9, 5.0), M["wall_hi"])
    B.box((0, FY - 4.0, 8.4), (7.2, 8.0, 0.4), M["white"])
    B.box((0, FY + 0.1, 8.25), (8.0, 0.5, 0.5), M["white"])                          # door head
    for sx in (-1, 1):
        B.box((sx * 3.75, FY + 0.1, 4.0), (0.3, 0.5, 8.0), M["white"])                # door jambs
    # portico: columns, roof, sign
    for sx in (-1, 1):
        for x in (sx * 6.0, sx * 9.5):
            B.cone((x, -9.0, 0.0), 0.75, 0.62, 10.0, M["white"], sides=16)
            B.box((x, -9.0, 0.3), (1.9, 1.9, 0.6), M["stone"])
            B.box((x, -9.0, 10.2), (1.8, 1.8, 0.5), M["white"])
    B.box((0, -11.3, 10.9), (22.5, 6.2, 1.0), M["white"])
    B.box((0, -8.1, 11.9), (22.5, 0.4, 1.4), M["white"])
    wall_img("lk_sign.png", 0, -7.88, 11.9, 12.0, 1.95, facing="-y", strength=0.12)
    B.box((0, -11.3, 11.6), (21.5, 5.8, 0.4), M["roof"])
    B.box((0, -13.85, 15.4), (4.8, 0.3, 4.8), M["white"])                             # clock board (prop clock on it)
    # flagpole with the school flag
    B.cone((16.0, 2.0, 0.0), 0.22, 0.12, 22.0, M["steel"], sides=12)
    B.sphere((16.0, 2.0, 22.2), 0.35, M["brass"])
    B.box((19.0, 2.0, 19.8), (6.0, 0.08, 3.6), M["flag_g"])
    B.box((19.0, 2.03, 19.8), (6.0, 0.08, 0.9), M["flag_y"])
    B.box((16.0, 2.0, 0.3), (2.6, 2.6, 0.6), M["stone"])
    # hedges along the front, flower beds
    Bd = {"bark": T, "leaf": T, "flower": T}
    for x in list(range(-54, -12, 4)) + list(range(14, 56, 4)):
        T.box((x, FY + 1.6, 1.1), (3.9, 2.0, 2.2), M["hedge"])
        if rng.random() < 0.5:
            for j in range(3):
                T.box((x + rng.uniform(-1.6, 1.6), FY + 2.7, rng.uniform(1.0, 2.0)), (0.35, 0.35, 0.35),
                      M[rng.choice(("fl_w", "fl_p", "fl_y", "fl_r"))])
    B.box((-8.5, -9.0, 0.15), (3.0, 4.0, 0.3), M["mulch"])
    B.box((8.5, -9.0, 0.15), (3.0, 4.0, 0.3), M["mulch"])
    for (x, y, s) in ((-26, 4, 1.25), (26, 6, 1.3), (-48, 10, 1.1), (46, 2, 1.15), (-70, 0, 1.2), (70, 8, 1.2),
                      (-34, 48, 1.1), (-8, 52, 1.0), (22, 47, 1.15), (52, 50, 1.1), (-60, 52, 1.2)):
        QS.tree(Bd, M, rng, x, y, s)
    for (x, y) in ((-16, 12), (14, 13), (-40, 14), (38, 15)):
        QS.bush(Bd, M, rng, x, y, 1.0)
    # bike rack with bikes, benches, bins, a lost backpack, a sign board
    B.box((-15.0, -5.0, 0.05), (10.0, 3.0, 0.1), M["path"])
    for k in range(6):
        x = -19.0 + k * 1.6
        B.box((x, -5.0, 1.0), (0.12, 0.12, 2.0), M["steel"])
        B.box((x, -5.0, 2.0), (0.12, 1.6, 0.12), M["steel"])
    for k, col in enumerate(("bike_r", "bike_b", "bike_g", "bike_y")):
        x = -18.2 + k * 2.4
        for u in (-1.1, 1.1):
            B.box((x, -5.0 + u, 0.85), (0.14, 1.7, 1.7), M["tire"])
            B.box((x, -5.0 + u, 0.85), (0.16, 0.9, 0.9), M["hub"])
        B.box((x, -5.0, 1.6), (0.16, 2.2, 0.18), M[col])
        B.box((x, -5.4, 2.1), (0.2, 0.7, 0.16), M["tire"])
        B.box((x, -4.0, 2.3), (0.9, 0.12, 0.12), M["steel"])
    for (x, y) in ((-9.0, 8.0), (9.0, 8.0)):
        B.box((x, y, 1.3), (5.0, 1.4, 0.25), M["bench"])
        B.box((x, y - 0.65, 2.1), (5.0, 0.2, 1.0), M["bench"])
        for sx in (-2.1, 2.1):
            B.box((x + sx, y, 0.65), (0.25, 1.4, 1.3), M["steel"])
    for (x, y, c) in ((-6.0, 14.0, "bin_g"), (6.2, 14.0, "bin_b")):
        B.cone((x, y, 0.0), 0.8, 0.9, 2.4, M[c], sides=14)
        B.cone((x, y, 2.4), 0.95, 0.95, 0.2, M["steel"], sides=14)
    B.box((-12.0, 16.0, 1.6), (0.2, 0.2, 3.2), M["steel"])                              # sign board at the path
    wall_img("lk_poster2.png", -12.0, 16.12, 3.6, 1.6, 2.1, facing="-y", strength=0.12)
    B.box((-12.0, 16.0, 3.6), (1.8, 0.15, 2.3), M["white"])
    # the parked school bus at the curb
    bx, by = 24.0, 25.2
    B.box((bx, by, 3.2), (22.0, 4.4, 4.4), M["bus"])
    B.box((bx, by, 5.6), (21.6, 4.2, 0.5), M["bus"])
    B.box((bx, by, 1.05), (22.2, 4.5, 0.6), M["bus_dk"])
    for k in range(8):
        B.box((bx - 8.0 + k * 2.3, by + 2.22, 4.2), (1.8, 0.06, 1.6), M["bus_glass"])
        B.box((bx - 8.0 + k * 2.3, by - 2.22, 4.2), (1.8, 0.06, 1.6), M["bus_glass"])
    B.box((bx + 11.05, by, 4.0), (0.08, 3.8, 1.8), M["bus_glass"])
    for u in (-7.5, 7.5):
        for v in (2.1, -2.1):
            B.box((bx + u, by + v, 0.95), (1.9, 0.7, 1.9), M["tire"])
            B.box((bx + u, by + v * 1.04, 0.95), (0.9, 0.2, 0.9), M["hub"])
    B.box((bx + 6.0, by - 2.4, 3.6), (0.1, 1.1, 1.1), M["stop"])
    B.box((bx, by - 2.25, 2.4), (21.0, 0.06, 0.16), M["bus_dk"])
    B.box((bx, by + 2.25, 2.4), (21.0, 0.06, 0.16), M["bus_dk"])
    # houses across the street (lap siding, pitched roofs, porches)
    for k, x in enumerate(range(-80, 81, 22)):
        hy = 54.0
        col = ("sid_cream", "sid_mint", "sid_sky", "sid_rose", "sid_lav")[k % 5]
        B.box((x, hy, 5.0), (14.0, 10.0, 10.0), M[col])
        B.box((x, hy, 11.5), (15.0, 10.5, 3.0), M["roof_h"])
        B.box((x, hy, 13.6), (11.0, 8.5, 1.4), M["roof_h"])
        B.box((x, hy - 5.05, 3.6), (2.4, 0.1, 5.2), M["door_h"])
        for wx in (-4.0, 4.0):
            B.box((x + wx, hy - 5.05, 5.6), (2.6, 0.1, 2.8), M["glass_h"])
            B.box((x + wx, hy - 5.1, 5.6), (3.0, 0.08, 3.2), M["white"])
        B.box((x, hy - 6.5, 0.4), (8.0, 3.0, 0.8), M["porch"])
        for fx in range(-6, 7, 2):
            B.box((x + fx, hy - 9.5, 1.0), (0.25, 0.25, 2.0), M["white"])
        B.box((x, hy - 9.5, 1.7), (13.0, 0.2, 0.25), M["white"])
    # a few kids' bits on the lawn: a soccer ball, chalk drawings on the path
    B.sphere((-21.0, 9.0, 0.6), 0.6, M["white"])
    for k in range(6):
        B.box((-2.6 + k * 0.9, 9.0 + (k % 2) * 0.8, 0.07), (0.7, 0.7, 0.01), M[("chalk_p", "chalk_b", "chalk_y")[k % 3]])


# ================================================================== the main hallway
def hallway(B, M, rng, OX=100.0):
    X0, X1, Y0, Y1, H = OX - 7.0, OX + 7.0, -60.0, 14.0, 12.0
    SR.room_shell(B, M, X0, X1, Y0, Y1, H, "wall_lo", "wall_hi", band=3.6, floor="floor_tile", ceil="ceil_tile",
                  holes=[("back", OX - 3.6, OX + 3.6, 0.0, 8.0)])
    # door frame on the inside + daylight outside the front doors
    B.box((OX, Y0 + 0.1, 8.2), (8.0, 0.5, 0.4), M["frame_g"])
    for sx in (-1, 1):
        B.box((OX + sx * 3.75, Y0 + 0.1, 4.0), (0.3, 0.5, 8.0), M["frame_g"])
    plane("lk_out_lawn", OX - 30, Y0 - 40, OX + 30, Y0, 0.0, M["lawn"])
    B.box((OX, Y0 - 4.0, 0.03), (8.0, 8.0, 0.06), M["path"])
    B.box((OX, Y0 - 45.0, 15.0), (80.0, 1.0, 30.0), M["sky_out"])
    for (x, y, s) in ((OX - 12, Y0 - 16, 1.1), (OX + 10, Y0 - 22, 1.2), (OX - 2, Y0 - 34, 1.0)):
        QS.tree({"bark": B, "leaf": B, "flower": B}, M, rng, x, y, s)
    glow((OX, Y0 + 2.5, 6.0), "#fff2d4", 320.0, 3.0)                                  # daylight spilling in
    for (x0_, x1_) in ((OX - 30.0, OX - 3.9), (OX + 3.9, OX + 30.0)):                 # the school's brick front
        B.box(((x0_ + x1_) / 2, Y0 - 0.9, 9.0), (x1_ - x0_, 0.6, 18.0), M["brick"])
    B.box((OX, Y0 - 0.9, 13.3), (7.8, 0.6, 9.4), M["brick"])
    B.box((OX, Y0 - 1.25, 8.4), (8.6, 0.3, 0.5), M["white"])
    for sx in (-1, 1):
        B.box((OX + sx * 3.9, Y0 - 1.25, 4.2), (0.4, 0.3, 8.4), M["white"])
        B.cone((OX + sx * 6.0, Y0 - 4.0, 0.0), 0.7, 0.6, 12.0, M["white"], sides=14)
    B.box((OX, Y0 - 3.0, 12.4), (16.0, 5.0, 0.8), M["white"])
    # lockers down both walls, alternating colours, with locks, vents, stickers
    for side, xw in ((-1, X0 + 1.0), (1, X1 - 1.0)):
        y = Y0 + 4.0
        k = 0
        while y < Y1 - 4.0:
            if -36.0 < y < -30.0 and side == 1:                                       # gap: water fountain
                y += 2.3; k += 1; continue
            if -22.0 < y < -14.0 and side == -1:                                      # gap: bulletin board
                y += 2.3; k += 1; continue
            col = ("locker_r", "locker_b")[(k // 6) % 2]
            B.box((xw, y, 3.9), (2.0, 2.2, 7.6), M[col])
            B.box((xw - side * 1.01, y - 1.1, 3.9), (0.04, 0.08, 7.3), M["seam"])
            for j in range(4):
                B.box((xw - side * 1.04, y, 6.9 - j * 0.24), (0.03, 1.2, 0.08), M["seam"])
                B.box((xw - side * 1.04, y, 1.6 - j * 0.24), (0.03, 1.2, 0.08), M["seam"])
            B.box((xw - side * 1.06, y + 0.6, 3.7), (0.08, 0.14, 0.9), M["steel"])
            B.box((xw - side * 1.07, y + 0.6, 3.1), (0.12, 0.3, 0.36), M["lock"])
            B.box((xw - side * 1.04, y, 5.2), (0.03, 0.9, 0.25), M["white"])                    # name tag
            if rng.random() < 0.3:
                B.box((xw - side * 1.04, y + rng.uniform(-0.6, 0.6), rng.uniform(2.0, 6.0)), (0.03, 0.4, 0.4),
                      M[rng.choice(("chalk_p", "chalk_b", "chalk_y", "flag_g"))])           # stickers
            y += 2.3; k += 1
        B.box((xw, (Y0 + Y1) / 2, 7.85), (2.0, Y1 - Y0 - 5.8, 0.3), M["seam"])
        B.box((xw - side * 1.0, (Y0 + Y1) / 2, 0.15), (0.1, Y1 - Y0 - 5.8, 0.3), M["seam"])
    # bulletin board of drawings (left wall), water fountain (right wall)
    B.box((X0 + 0.35, -18.0, 5.2), (0.2, 7.0, 4.0), M["cork"])
    B.box((X0 + 0.3, -18.0, 5.2), (0.15, 7.4, 4.4), M["frame_w"])
    for j, (yy, zz) in enumerate(((-20.6, 6.2), (-18.6, 6.4), (-16.4, 6.1), (-19.8, 4.3), (-17.4, 4.2), (-15.6, 4.6))):
        wall_img("lk_draw%d.png" % (j % 4), X0 + 0.47, yy, zz, 1.5, 1.5, facing="+x", strength=0.1,
                 tilt=rng.uniform(-6, 6))
    B.box((X1 - 0.6, -33.0, 2.6), (0.9, 2.2, 0.5), M["steel"])
    B.box((X1 - 0.6, -33.0, 1.2), (0.5, 1.2, 2.4), M["steel"])
    B.box((X1 - 0.9, -33.0, 2.9), (0.4, 1.4, 0.1), M["water"])
    wall_img("lk_rules.png", X1 - 0.34, -33.0, 5.6, 1.8, 2.4, facing="-x", strength=0.12)
    # posters on the walls above the lockers and on the end walls
    for j, (side, y) in enumerate(((-1, -44), (1, -48), (-1, -6), (1, -12), (-1, 6), (1, 2), (1, -24), (-1, -30))):
        tex = "lk_poster%d.png" % (1 + j % 5)
        if side == -1:
            wall_img(tex, X0 + 2.06, y, 9.8, 1.6, 2.1, facing="+x", strength=0.1, tilt=rng.uniform(-3, 3))
        else:
            wall_img(tex, X1 - 2.06, y, 9.8, 1.6, 2.1, facing="-x", strength=0.1, tilt=rng.uniform(-3, 3))
    wall_img("lk_banner.png", OX, Y0 + 0.36, 10.6, 9.0, 1.5, facing="-y", strength=0.12)
    wall_img("lk_exit.png", OX + 5.2, Y0 + 0.36, 8.8, 1.6, 0.64, facing="-y", strength=1.2)
    wall_img("lk_rules.png", OX - 5.4, Y0 + 0.36, 3.4, 1.8, 2.4, facing="-y", strength=0.1)
    B.box((OX + 5.4, Y0 + 0.9, 3.4), (2.6, 1.4, 6.8), M["wood_dk"])                    # trophy case by the doors
    B.box((OX + 5.4, Y0 + 1.62, 3.6), (2.3, 0.05, 6.0), M["glass"])
    for k in range(4):
        B.cone((OX + 4.6 + (k % 2) * 1.4, Y0 + 0.9, 1.6 + (k // 2) * 2.6), 0.3, 0.12, 1.1, M["brass"], sides=10)
    # ceiling: tile grid; the light fixtures are props
    for yy in range(int(Y0) + 2, int(Y1), 4):
        B.box((OX, yy, H - 0.02), (14.0, 0.08, 0.04), M["seam_l"])
    # bins, a lost sneaker, papers on the floor, a backpack on a hook
    B.cone((X0 + 2.8, -50.0, 0.0), 0.7, 0.8, 2.2, M["bin_b"], sides=12)
    B.cone((X1 - 2.8, 4.0, 0.0), 0.7, 0.8, 2.2, M["bin_g"], sides=12)
    for k in range(7):
        B.box((OX + rng.uniform(-4.5, 4.5), rng.uniform(-50, 8), 0.02), (0.8, 1.0, 0.015), M["paper"],
              yaw=rng.uniform(0, 180))
    B.box((OX + 3.6, -8.0, 0.3), (0.6, 1.2, 0.6), M["chalk_b"])
    # dark-state lights: the red EXIT glow (always), a little daylight from the high windows
    glow((OX + 5.2, Y0 + 2.0, 8.8), "#ff4030", 120.0, 0.6)


# ================================================================== the stairwell
def stairwell(B, M, rng, OX=200.0):
    X0, X1, Y0, Y1, H = OX - 8.0, OX + 8.0, -20.0, 14.0, 18.0
    SR.room_shell(B, M, X0, X1, Y0, Y1, H, "wall_lo", "wall_hi", band=3.6, floor="floor_tile", ceil="ceil_tile",
                  holes=[("back", OX - 1.0, OX + 2.2, 0.0, 7.4)])
    # stairs along the left wall: bottom step at y 10, climbing toward -y to the landing (z 9) at y -8..-20
    SX0, SX1 = X0, X0 + 5.0
    n = 18
    for i in range(n):
        y = 10.0 - i * 1.0
        z = (i + 1) * 0.5
        B.box(((SX0 + SX1) / 2, y - 0.5, z - 0.12), (SX1 - SX0, 1.0, 0.24), M["step"])        # tread (thin)
        B.box(((SX0 + SX1) / 2, y - 0.02, z - 0.36), (SX1 - SX0, 0.06, 0.5), M["step_dk"])    # riser
        B.box(((SX0 + SX1) / 2, y - 0.95, z - 0.02), (SX1 - SX0, 0.12, 0.05), M["nosing"])
    B.box(((SX0 + SX1) / 2, -14.0, 9.0 - 0.15), (SX1 - SX0, 12.0, 0.3), M["step"])         # landing
    # the stringer (side of the stairs, facing the room) left OPEN underneath: a sloped beam only
    L = math.hypot(18.0, 9.0)
    ang = math.degrees(math.atan2(9.0, 18.0))
    for i in range(n):                                                                  # stepped stringer
        B.box((SX1 - 0.15, 10.0 - i * 1.0 - 0.5, (i + 1) * 0.5 - 0.5), (0.3, 1.02, 0.8), M["step_dk"])
    for i in range(0, 18, 2):                                                           # railing posts
        y = 10.0 - i * 1.0 - 0.5
        z = (i + 1) * 0.5
        B.box((SX1 - 0.2, y, z + 1.6), (0.12, 0.12, 3.2), M["steel"])
    B.box((SX1 - 0.2, -14.0, 9.0 + 1.6), (0.12, 12.0, 0.12), M["steel"])
    for y in range(-19, -8, 2):
        B.box((SX1 - 0.2, y, 9.0 + 0.8), (0.12, 0.12, 1.6), M["steel"])
    # the slanted handrail (made of short pieces)
    for i in range(18):
        y = 10.0 - i * 1.0 - 0.5
        B.box((SX1 - 0.2, y, (i + 1) * 0.5 + 3.2), (0.18, 1.05, 0.14), M["rail"])
    B.box((SX1 - 0.2, -14.0, 12.2), (0.18, 12.0, 0.14), M["rail"])
    # under the stairs: the hiding nook (dim): boxes, a mop bucket, lost + found bin, an old gym mat, cobwebs
    B.box((X0 + 1.2, -17.5, 0.9), (2.0, 2.0, 1.8), M["cardboard"])
    B.box((X0 + 1.0, -15.4, 0.7), (1.6, 1.6, 1.4), M["cardboard"])
    B.box((X0 + 1.1, -17.3, 2.3), (1.6, 1.6, 1.0), M["cardboard"])
    B.box((X0 + 2.6, -10.5, 0.25), (3.6, 4.0, 0.5), M["gym_mat"])
    B.cone((X0 + 3.4, -18.2, 0.0), 0.75, 0.85, 1.4, M["bucket"], sides=12)
    B.box((X0 + 3.4, -18.2, 3.0), (0.12, 0.12, 4.0), M["wood"])
    B.box((X0 + 3.4, -18.2, 1.0), (0.7, 0.7, 0.4), M["mop"])
    B.box((X1 - 3.0, -17.0, 1.4), (3.2, 2.0, 2.8), M["bin_lost"])                       # lost + found bin
    wall_img("lk_lost.png", X1 - 3.0, -15.98, 2.2, 2.8, 0.93, facing="-y", strength=0.1)
    for k, c in enumerate(("chalk_b", "chalk_p", "flag_g", "bike_r")):
        B.box((X1 - 4.2 + k * 0.8, -17.0, 2.95), (0.7, 0.9, 0.5), M[c])
    # the office door frame + sign in the back wall right behind the nook
    B.box((OX + 0.6, Y0 + 0.1, 7.6), (3.8, 0.4, 0.4), M["wood_dk"])
    for x in (OX - 1.15, OX + 2.35):
        B.box((x, Y0 + 0.1, 3.7), (0.3, 0.4, 7.4), M["wood_dk"])
    wall_img("lk_office_sign.png", OX + 0.6, Y0 + 0.33, 9.0, 3.0, 0.86, facing="-y", strength=0.12)
    B.box((OX + 0.6, Y0 - 2.0, 3.7), (3.2, 3.6, 7.4), M["office_in"])                    # the dark office beyond
    # walls: notices, a fire alarm, a radiator, a bench, a plant, a high window with a sunbeam
    for (tex, y, z) in (("lk_poster3.png", 4.0, 6.4), ("lk_poster1.png", -2.0, 6.2)):
        wall_img(tex, X1 - 0.34, y, z, 1.6, 2.1, facing="-x", strength=0.1, tilt=rng.uniform(-3, 3))
    B.box((X1 - 0.45, -6.0, 5.0), (0.3, 0.8, 1.0), M["alarm"])
    B.box((X1 - 0.6, 6.0, 1.3), (0.6, 4.0, 2.2), M["radiator"])
    for k in range(10):
        B.box((X1 - 0.95, 4.2 + k * 0.4, 1.3), (0.08, 0.2, 2.0), M["radiator"])
    B.box((X1 - 1.6, -4.0, 1.3), (1.6, 4.4, 0.25), M["bench"])
    B.cone((X1 - 1.6, 11.0, 0.0), 0.9, 1.0, 1.6, M["pot"], sides=14)
    for k in range(9):
        B.sphere((X1 - 1.6 + rng.uniform(-0.6, 0.6), 11.0 + rng.uniform(-0.6, 0.6), 2.2 + rng.uniform(0, 1.6)), 0.6,
                 M["hedge"])
    B.box((OX + 3.0, Y0 + 0.32, 14.0), (5.0, 0.05, 3.0), M["glass_day"])
    for (bx, bz, bw, bh) in ((OX + 3.0, 12.45, 5.4, 0.2), (OX + 3.0, 15.55, 5.4, 0.2), (OX + 0.4, 14.0, 0.2, 3.3),
                             (OX + 5.6, 14.0, 0.2, 3.3), (OX + 3.0, 14.0, 0.15, 3.0)):
        B.box((bx, Y0 + 0.42, bz), (bw, 0.2, bh), M["frame_w"])
    S_ = spot((OX + 3.0, Y0 + 0.8, 14.0), "#ffe6b0", 2600.0, size_deg=30, blend=0.4, radius=0.4, rot=(-55, 0, 0),
              shadow=False)
    for k in range(80):                                                                  # dust in the sunbeam
        t = rng.random()
        B.box((OX + 3.0 + rng.uniform(-1.4, 1.4), Y0 + 1.0 + t * 9.0, 14.0 - t * 12.0 + rng.uniform(-1, 1)),
              (0.03, 0.03, 0.03), M["dust"])
    glow((OX + 3.0, -14.0, 1.6), "#ffd890", 260.0, 1.5)                                  # the sun patch on the floor
    glow((X0 + 3.0, -13.0, 3.0), "#7a8ac0", 60.0, 1.0)                                   # so the nook is not black
    glow((OX + 4.0, 6.0, 9.0), "#9aa8d0", 200.0, 3.0)


# ================================================================== the principal's office
def office(B, M, rng, OX=300.0):
    X0, X1, Y0, Y1, H = OX - 8.0, OX + 8.0, -16.0, 12.0, 11.0
    SR.room_shell(B, M, X0, X1, Y0, Y1, H, "panel", "wall_off", band=3.4, floor="carpet", ceil="ceil_tile",
                  holes=[("right", -2.0, 1.2, 0.0, 7.4), ("back", OX + 1.0, OX + 7.0, 3.6, 8.6)])
    # desk along x at (300, -8): top z 3.1, pedestals, the drawer slot on the +y side at x 302
    B.box((OX, -8.0, 3.0), (8.4, 3.4, 0.24), M["desk_top"])
    B.box((OX - 3.0, -8.0, 1.45), (2.2, 3.2, 2.9), M["desk"])
    B.box((OX + 2.0, -8.0, 1.45), (3.8, 3.2, 2.9), M["desk"])
    B.box((OX, -9.5, 1.6), (8.2, 0.2, 2.6), M["desk"])
    B.box((OX, -6.38, 1.45), (8.4, 0.12, 2.9), M["desk"])                                   # plain wooden front
    B.box((OX + 2.6, -9.66, 1.1), (3.5, 0.08, 1.2), M["drawer_hole"])                      # drawer slot, sitter's side
    # on the desk: nameplate, phone, papers, a pen cup, apple, framed photo, lamp, in-tray
    B.box((OX - 2.2, -6.8, 3.36), (2.0, 0.4, 0.52), M["wood_dk"])
    B.box((OX - 2.2, -6.6, 3.4), (1.86, 0.05, 0.46), M["brass"])
    B.box((OX + 3.0, -8.4, 3.3), (1.2, 1.0, 0.36), M["phone"])
    B.box((OX + 0.6, -8.2, 3.14), (1.6, 1.2, 0.06), M["paper"])
    B.box((OX + 0.8, -8.0, 3.2), (1.6, 1.2, 0.06), M["paper"], yaw=8)
    B.cone((OX - 3.4, -8.6, 3.1), 0.28, 0.3, 0.7, M["chalk_b"], sides=10)
    B.sphere((OX - 3.4, -7.6, 3.4), 0.3, M["apple"])
    B.box((OX + 3.2, -9.2, 3.8), (1.2, 0.12, 1.0), M["wood_dk"])
    B.cone((OX - 3.6, -9.2, 3.1), 0.45, 0.2, 1.6, M["brass"], sides=12)
    B.cone((OX - 3.6, -9.2, 4.6), 0.9, 0.55, 0.9, M["lamp_shade"], sides=16)
    # big leather chair behind the desk
    B.box((OX - 0.6, -11.0, 1.9), (2.6, 2.4, 0.6), M["leather"])
    B.box((OX - 0.6, -12.1, 3.8), (2.6, 0.6, 3.6), M["leather"])
    for sx in (-1.4, 1.4):
        B.box((OX - 0.6 + sx, -11.0, 2.6), (0.4, 2.2, 0.8), M["leather"])
    B.box((OX - 0.6, -11.0, 0.8), (0.3, 0.3, 1.4), M["steel"])
    # bookshelves on the back wall (left part), flags, certificates, filing cabinets, globe, plant, trophies
    for sx in (X0 + 2.2, X0 + 6.2):
        B.box((sx, Y0 + 0.2, 4.0), (3.8, 0.2, 8.0), M["wood_dk"])
        for ex in (-1.82, 1.82):
            B.box((sx + ex, Y0 + 0.9, 4.0), (0.16, 1.6, 8.0), M["wood_dk"])
        B.box((sx, Y0 + 0.9, 7.92), (3.8, 1.6, 0.16), M["wood_dk"])
        for sh in range(5):
            z = 0.6 + sh * 1.55
            B.box((sx, Y0 + 0.95, z), (3.48, 1.3, 0.12), M["wood"])
            x = sx - 1.6
            while x < sx + 1.6:
                w = rng.uniform(0.22, 0.4)
                B.box((x + w / 2, Y0 + 1.0, z + 0.62), (w - 0.03, 1.1, rng.uniform(0.9, 1.2)),
                      M["book%d" % rng.randrange(4)])
                x += w
    for k, c in enumerate(("flag_g", "flag_b")):
        x = OX - 0.5 + k * 1.2
        B.box((x, Y0 + 1.3, 4.0), (0.12, 0.12, 8.0), M["brass"])
        B.box((x + 0.9, Y0 + 1.3, 6.4), (1.7, 0.1, 2.6), M[c])
    wall_img("lk_diploma.png", X0 + 0.34, -6.0, 6.6, 2.4, 1.8, facing="+x", strength=0.1)
    wall_img("lk_diploma.png", X0 + 0.34, -2.6, 6.6, 2.4, 1.8, facing="+x", strength=0.1, tilt=1.5)
    wall_img("lk_rules.png", X0 + 0.34, 2.0, 6.2, 1.8, 2.4, facing="+x", strength=0.1)
    for y in (6.0, 8.4):
        B.box((X0 + 1.2, y, 2.4), (2.0, 2.2, 4.8), M["cabinet"])
        for z in (1.0, 2.4, 3.8):
            B.box((X0 + 2.22, y, z), (0.06, 1.8, 1.1), M["cabinet_dk"])
            B.box((X0 + 2.28, y, z + 0.3), (0.08, 0.6, 0.12), M["steel"])
    B.sphere((X0 + 1.2, 6.0, 5.6), 0.7, M["globe"])
    B.box((X0 + 1.2, 6.0, 4.9), (0.5, 0.5, 0.2), M["wood_dk"])
    B.cone((X1 - 1.6, 9.0, 0.0), 0.9, 1.0, 1.6, M["pot"], sides=14)
    for k in range(10):
        B.sphere((X1 - 1.6 + rng.uniform(-0.6, 0.6), 9.0 + rng.uniform(-0.6, 0.6), 2.2 + rng.uniform(0, 2.0)), 0.6,
                 M["hedge"])
    B.box((X1 - 0.9, -10.0, 4.2), (1.0, 4.0, 0.16), M["wood"])                            # trophy shelf
    for k in range(3):
        B.cone((X1 - 0.9, -11.4 + k * 1.4, 4.3), 0.35, 0.15, 1.2, M["brass"], sides=10)
    # window in the back wall (right part) with blinds and the sunny lawn outside
    B.box((OX + 4.0, Y0 - 1.4, 6.1), (8.0, 0.2, 7.0), M["day_out"])
    B.box((OX + 4.0, Y0 + 0.02, 6.1), (6.0, 0.05, 5.0), M["glass_day"])
    for k in range(10):
        B.box((OX + 4.0, Y0 + 0.5, 3.9 + k * 0.48), (6.2, 0.05, 0.16), M["blind"])
    for (bx, bz, bw, bh) in ((OX + 4.0, 3.45, 6.6, 0.3), (OX + 4.0, 8.75, 6.6, 0.3), (OX + 0.85, 6.1, 0.3, 5.6),
                             (OX + 7.15, 6.1, 0.3, 5.6)):
        B.box((bx, Y0 + 0.1, bz), (bw, 0.3, bh), M["frame_w"])
    spot((OX + 4.0, Y0 + 0.4, 6.4), "#ffe2a8", 2400.0, size_deg=60, blend=0.5, radius=0.6, rot=(-75, 0, 0),
         shadow=False)
    for k in range(10):                                                                  # light stripes through blinds
        B.box((OX + 4.0 + k * 0.05, -10.0 + k * 0.9, 0.02), (5.0, 0.35, 0.01), M["sunstripe"])
    # rug, door frame on the right wall, the door is a prop
    B.box((OX - 0.6, -2.0, 0.02), (9.0, 7.0, 0.04), M["rug"])
    B.box((X1 - 0.1, -0.4, 7.6), (0.4, 3.8, 0.4), M["wood_dk"])
    glow((OX, 4.0, 8.0), "#a8b4d8", 350.0, 3.0)


# ================================================================== more detail (user 2026-12-28: "Add more detail to
# each set"). Kept off the paths the characters run along.
def _more_mats(M):
    N = _noise_mat
    M.update(
        gutter=mat("lk_gutter", "#d8d4cc", 0.4, spec=0.4), ac=N("lk_ac", "#a8acb0", "#b8bcc0", scale=60, rough=0.5, bump=0.3),
        lamp_post=mat("lk_lamp_post", "#2a3a2e", 0.4, spec=0.5), lamp_glass=mat("lk_lamp_glass", "#fff6dc", 0.3, emit=0.6),
        tulip_r=mat("lk_tulip_r", "#e8393a", 0.6), tulip_y=mat("lk_tulip_y", "#f5cd30", 0.6), tulip_p=mat("lk_tulip_p", "#e37aaa", 0.6),
        stem=mat("lk_stem", "#3a7a2a", 0.8), planter=QS.wood_mat("lk_planter", "#6a4a30", "#7a5838", rough=0.8),
        car_r=mat("lk_car_r", "#c8302a", 0.3, spec=0.7), car_b=mat("lk_car_b", "#2a5ab0", 0.3, spec=0.7),
        car_w=mat("lk_car_w", "#ece8e0", 0.3, spec=0.7), car_glass=mat("lk_car_glass", "#1e3040", 0.05, spec=0.9),
        sign_y=mat("lk_sign_y", "#f5cd30", 0.5), sign_post=mat("lk_sign_post", "#8a8f94", 0.4),
        bird=mat("lk_bird", "#2a2e34", 0.7), ball_r=mat("lk_ball_r", "#d83a2c", 0.5), helmet=mat("lk_helmet", "#2a8ad8", 0.3, spec=0.6),
        pennant0=mat("lk_pen0", "#e84a3a", 0.8), pennant1=mat("lk_pen1", "#f5cd30", 0.8), pennant2=mat("lk_pen2", "#2f7fd1", 0.8),
        pennant3=mat("lk_pen3", "#3ba55c", 0.8), string=mat("lk_string", "#e8e4d8", 0.8),
        ext=mat("lk_ext", "#d0201a", 0.35, spec=0.6), cart=mat("lk_cart", "#2a5ab0", 0.5), cart_grey=mat("lk_cart_grey", "#5a5e64", 0.5),
        bag0=mat("lk_bag0", "#8a3ac8", 0.7), bag1=mat("lk_bag1", "#e88a2a", 0.7), bag2=mat("lk_bag2", "#2aa88a", 0.7),
        jacket=mat("lk_jacket", "#3a5a8a", 0.9), jacket2=mat("lk_jacket2", "#b83a3a", 0.9), web=mat("lk_web", "#d8d8d8", 0.9, emit=0.1),
        fish_water=emit_mat("lk_fish_water", "#4ac8e8", 1.2, alpha=0.6), fish=mat("lk_fish", "#ff8a2a", 0.4, emit=0.4),
        sand=mat("lk_sand", "#e8d4a0", 0.9), couch=N("lk_couch", "#6a2a2a", "#7a3434", scale=20, rough=0.95, bump=0.5),
        red_btn=emit_mat("lk_red_btn", "#ff3020", 1.5), keybox=mat("lk_keybox", "#8a5a34", 0.6),
        swing=mat("lk_swing", "#d83a2c", 0.4, spec=0.5), slide=mat("lk_slide", "#f2b81a", 0.35, spec=0.6),
    )


def front_more(B, T, M, rng):
    FY = -14.0
    # gutters + downspouts, rooftop AC units and vents, birds on the parapet
    B.box((0, FY + 0.5, 26.0), (116.0, 0.5, 0.4), M["gutter"])
    for x in (-57.0, -30.0, 30.0, 57.0):
        B.box((x, FY + 0.6, 13.0), (0.4, 0.4, 26.0), M["gutter"])
    for (x, y) in ((-40, -22), (-18, -26), (22, -24), (44, -20)):
        B.box((x, y, 28.6), (4.0, 3.0, 2.4), M["ac"])
        for k in range(5):
            B.box((x - 1.6 + k * 0.8, y + 1.52, 28.6), (0.1, 0.05, 2.0), M["seam"])
    for k in range(7):
        x = rng.uniform(-50, 50)
        T.sphere((x, FY - 0.1, 27.5), 0.35, M["bird"], scale=(1.4, 0.8, 0.8))
        T.sphere((x + 0.4, FY - 0.1, 27.85), 0.2, M["bird"])
    # window planter boxes with flowers (first floor)
    for x in range(-52, 53, 8):
        if abs(x) < 10:
            continue
        B.box((x, FY + 0.9, 2.2), (4.4, 1.0, 0.8), M["planter"])
        for j in range(6):
            T.sphere((x - 1.8 + j * 0.7, FY + 0.9, 2.8), 0.32, M[("tulip_r", "tulip_y", "tulip_p", "hedge")[(j + x) % 4]])
    # tulip beds along both sides of the front path
    for sx in (-1, 1):
        B.box((sx * 5.6, 4.0, 0.15), (1.6, 26.0, 0.3), M["mulch"])
        for k in range(26):
            y = -8.5 + k * 1.0
            T.box((sx * 5.6 + rng.uniform(-0.3, 0.3), y, 0.7), (0.07, 0.07, 0.9), M["stem"])
            T.sphere((sx * 5.6 + rng.uniform(-0.3, 0.3), y, 1.25), 0.28, M[("tulip_r", "tulip_y", "tulip_p")[k % 3]],
                     scale=(1, 1, 1.3))
    # lamp posts along the path
    for sx in (-1, 1):
        for y in (-2.0, 12.0):
            x = sx * 10.8
            B.cone((x, y, 0.0), 0.22, 0.16, 7.5, M["lamp_post"], sides=10)
            B.box((x, y, 7.9), (0.9, 0.9, 1.0), M["lamp_glass"])
            B.box((x, y, 8.5), (1.2, 1.2, 0.25), M["lamp_post"])
    # the marquee sign board on the lawn
    B.box((-17.0, 12.0, 0.6), (7.6, 1.4, 1.2), M["brick"])
    for x in (-20.4, -13.6):
        B.box((x, 12.0, 2.8), (0.6, 0.8, 4.4), M["brick"])
    B.box((-17.0, 12.0, 3.4), (6.6, 0.5, 2.9), M["seam"])
    wall_img("lk_marquee.png", -17.0, 12.27, 3.4, 6.2, 2.65, facing="-y", strength=0.2)
    B.box((-17.0, 12.0, 5.1), (7.6, 1.0, 0.4), M["white"])
    # school-zone road sign and a crossing-guard sign, parked cars down the street
    B.box((12.0, 21.0, 2.4), (0.18, 0.18, 4.8), M["sign_post"])
    B.box((12.0, 21.0, 5.2), (1.6, 0.1, 1.6), M["sign_y"], yaw=45)
    B.box((-12.0, 21.0, 2.4), (0.18, 0.18, 4.8), M["sign_post"])
    B.box((-12.0, 21.0, 5.0), (1.4, 0.1, 1.4), M["stop"])
    for (x, c) in ((-30.0, "car_r"), (-48.0, "car_w"), (50.0, "car_b")):
        y = 25.6
        B.box((x, y, 1.6), (8.4, 3.8, 1.8), M[c])
        B.box((x - 0.4, y, 3.2), (4.6, 3.4, 1.6), M[c])
        B.box((x - 0.4, y, 3.2), (4.8, 3.5, 1.2), M["car_glass"])
        for (u, v) in ((2.8, 1.85), (2.8, -1.85), (-2.8, 1.85), (-2.8, -1.85)):
            B.box((x + u, y + v, 0.9), (1.8, 0.7, 1.8), M["tire"])
            B.box((x + u, y + v * 1.03, 0.9), (0.9, 0.2, 0.9), M["hub"])
    # a little playground at the side of the school: swing set and a slide
    PX = -38.0
    for x in (PX - 4.0, PX + 4.0):
        for dy in (-1.6, 1.6):
            B.box((x, 0.0 + dy * 0.5, 3.0), (0.25, 0.25, 6.4), M["swing"], yaw=0)
    B.box((PX, 0.0, 6.1), (8.4, 0.3, 0.3), M["swing"])
    for k, x in enumerate((PX - 2.0, PX + 2.0)):
        for dx in (-0.5, 0.5):
            B.box((x + dx, 0.0, 4.0), (0.05, 0.05, 4.2), M["steel"])
        B.box((x, 0.0, 1.9), (1.3, 0.7, 0.15), M[("bike_b", "bike_g")[k]])
    B.box((PX + 12.0, 1.0, 2.0), (1.6, 1.6, 4.0), M["slide"])
    for k in range(6):
        B.box((PX + 12.0, 2.0 + k * 0.7, 3.8 - k * 0.65), (1.4, 0.7, 0.15), M["slide"])
    B.box((PX + 4.0, 0.0, 0.05), (18.0, 7.0, 0.1), M["sand"])
    # kids' bits: hopscotch grid, a kickball, a bike helmet, a jump rope, a lunchbox on the bench
    for k in range(8):
        x = 9.6 + (k % 2) * 0.9 - (0.45 if k in (0, 3, 6) else 0)
        y = 2.0 + k * 0.8
        B.box((x, y, 0.03), (0.75, 0.7, 0.01), M[("chalk_p", "chalk_b", "chalk_y")[k % 3]])
    B.sphere((14.0, 7.0, 0.8), 0.8, M["ball_r"])
    B.sphere((-10.5, 4.5, 0.35), 0.5, M["helmet"], scale=(1.1, 1.3, 0.7))
    for k in range(10):
        B.box((-14.0 + k * 0.35, 6.0 + math.sin(k * 0.8) * 0.5, 0.05), (0.4, 0.08, 0.06), M["bike_r"])
    B.box((9.0, 8.0, 1.65), (1.0, 0.6, 0.7), M["bin_b"])


def hallway_more(B, M, rng, OX=100.0):
    X0, X1, Y0, Y1, H = OX - 7.0, OX + 7.0, -60.0, 14.0, 12.0
    # strings of pennant flags across the ceiling + a SPIRIT WEEK banner high on the right wall
    for y in (-40.0, -20.0, 0.0):
        for k in range(14):
            x = X0 + 0.5 + k * 1.0
            sag = 0.6 * math.sin(math.pi * (k + 0.5) / 14)
            B.box((x, y, 10.9 - sag), (1.0, 0.04, 0.04), M["string"])
            B.box((x, y, 10.6 - sag), (0.6, 0.04, 0.55), M["pennant%d" % (k % 4)])
    wall_img("lk_spirit.png", X1 - 0.34, -30.0, 9.9, 6.0, 1.0, facing="-x", strength=0.12)
    wall_img("lk_spirit.png", X0 + 0.34, 2.0, 9.9, 6.0, 1.0, facing="+x", strength=0.12)
    # fire extinguisher boxes, alarm pulls, a hand-sanitizer station, an EXIT arrow
    for (x, y, sd) in ((X0 + 0.45, -26.0, 1), (X1 - 0.45, -6.0, -1)):
        B.box((x, y, 8.6), (0.3, 1.2, 1.6), M["glass"])
        B.box((x + sd * 0.05, y, 8.5), (0.3, 0.5, 1.2), M["ext"])
        B.box((x, y + 1.4, 8.6), (0.3, 0.5, 0.7), M["alarm"])
    # a classroom door between locker banks (right wall, y 8) with a window and ROOM 7 sign
    B.box((X1 - 0.3, 8.5, 3.6), (0.3, 3.4, 7.2), M["wood"])
    B.box((X1 - 0.5, 8.5, 5.2), (0.1, 1.6, 2.0), M["glass_class"])
    B.sphere((X1 - 0.55, 7.2, 3.5), 0.18, M["brass"])
    wall_img("lk_room.png", X1 - 0.34, 8.5, 7.8, 1.4, 0.93, facing="-x", strength=0.12)
    # the janitor's cart parked at the far end of the hall (mop, bucket, bin bag, spray bottles)
    cx, cy = X0 + 3.2, 11.0
    B.box((cx, cy, 1.4), (3.2, 1.6, 0.15), M["cart"])
    B.box((cx, cy, 0.4), (3.2, 1.6, 0.15), M["cart"])
    for (u, v) in ((-1.5, -0.7), (1.5, -0.7), (-1.5, 0.7), (1.5, 0.7)):
        B.box((cx + u, cy + v, 0.9), (0.12, 0.12, 1.2), M["cart_grey"])
    B.cone((cx - 0.8, cy, 1.5), 0.6, 0.7, 1.0, M["bucket"], sides=12)
    B.box((cx - 0.8, cy, 3.0), (0.1, 0.1, 3.6), M["wood"])
    B.cone((cx + 0.9, cy, 0.5), 0.6, 0.5, 2.6, M["seam"], sides=10)
    for k in range(3):
        B.cone((cx + 0.2 + k * 0.3, cy - 0.5, 1.5), 0.12, 0.1, 0.6, M[("chalk_b", "flag_g", "chalk_y")[k]], sides=8)
    B.box((cx + 1.8, cy - 0.2, 0.9), (0.15, 1.2, 1.4), M["sign_y"])                              # wet-floor sign
    # an open locker with books, backpacks hanging on locker hooks, a jacket over a locker door
    for (y, c) in ((-10.0, "bag0"), (-2.0, "bag1"), (6.0, "bag2")):
        B.box((X0 + 2.35, y, 4.4), (0.7, 1.2, 1.5), M[c])
        B.box((X1 - 2.35, y - 3.0, 4.4), (0.7, 1.2, 1.5), M[("bag1", "bag2", "bag0")[int(y) % 3]])
    B.box((X0 + 2.6, -6.0, 4.0), (0.08, 1.9, 7.2), M["locker_b"], yaw=0)
    for k in range(4):
        B.box((X0 + 1.4, -6.0 + (k - 1.5) * 0.4, 5.6), (1.2, 0.3, 1.0), M["book%d" % k])
    B.box((X1 - 2.3, -14.0, 5.0), (0.3, 1.6, 2.0), M["jacket2"])
    # a row of kids' art along the top of the left lockers
    for k in range(6):
        wall_img("lk_draw%d.png" % (k % 4), X0 + 2.08, -56.0 + k * 3.0, 8.6, 1.1, 1.1, facing="+x", strength=0.1,
                 tilt=rng.uniform(-6, 6))
    # scuffs on the floor tiles
    for k in range(14):
        B.box((OX + rng.uniform(-4.5, 4.5), rng.uniform(-58, 12), 0.012), (rng.uniform(0.3, 0.9), 0.06, 0.005),
              M["seam"], yaw=rng.uniform(0, 180))


def stairwell_more(B, M, rng, OX=200.0):
    X0, X1, Y0, Y1, H = OX - 8.0, OX + 8.0, -20.0, 14.0, 18.0
    # class photos climbing the wall beside the stairs, a mural stripe
    for k in range(5):
        y = 8.0 - k * 4.0
        z = 4.6 + k * 2.0
        B.box((X0 + 0.32, y, z), (0.08, 2.6, 1.9), M["wood_dk"])
        wall_img("lk_class%d.png" % (k % 3), X0 + 0.38, y, z, 2.3, 1.6, facing="+x", strength=0.1)
    for k in range(18):
        B.box((X1 - 0.31, 13.0 - k * 1.8, 3.85), (0.04, 1.8, 0.4), M["pennant%d" % (k % 4)])
    # fire-hose cabinet, EXIT sign, coat hooks with jackets, a stack of old textbooks and chairs in the nook
    B.box((X1 - 0.4, 0.5, 4.2), (0.3, 2.0, 2.6), M["ext"])
    B.box((X1 - 0.56, 0.5, 4.2), (0.05, 1.6, 2.2), M["glass"])
    for k, c in enumerate(("jacket", "jacket2", "bag2")):
        B.box((X1 - 0.5, 9.0 - k * 1.2, 5.6), (0.2, 0.2, 0.2), M["steel"])
        B.box((X1 - 0.7, 9.0 - k * 1.2, 4.6), (0.35, 1.0, 2.0), M[c])
    for k in range(5):
        B.box((X0 + 1.4, -12.0, 0.2 + k * 0.42), (1.6, 1.2, 0.4), M["book%d" % (k % 4)], yaw=rng.uniform(-12, 12))
    for k in range(3):
        z = 0.0 + k * 0.5
        B.box((X1 - 2.4, -12.0, 1.45 + z), (1.6, 1.6, 0.12), M["chalk_b"])
        B.box((X1 - 2.4, -11.2, 2.2 + z), (1.6, 0.1, 1.4), M["chalk_b"])
    # cobwebs in the nook corners, dust on the floor under the stairs
    for (y, z) in ((-19.6, 5.6), (-19.6, 3.4), (-10.0, 4.8)):
        for k in range(5):
            B.box((X0 + 0.5, y + 0.3 * k, z - 0.2 * k), (0.02, 1.2 - 0.2 * k, 0.02), M["web"], yaw=30 * k)
    for k in range(20):
        B.box((X0 + rng.uniform(0.6, 4.6), rng.uniform(-19, -6), 0.01), (0.25, 0.25, 0.005), M["cardboard"])
    # a trophy shelf + a ceiling lamp hanging over the room
    B.box((X1 - 0.6, 12.0, 6.6), (0.8, 3.0, 0.16), M["wood"])
    for k in range(3):
        B.cone((X1 - 0.6, 11.0 + k * 1.0, 6.7), 0.3, 0.12, 1.0, M["brass"], sides=10)
    B.box((OX + 3.0, 4.0, 17.0), (0.08, 0.08, 2.0), M["seam"])
    B.cone((OX + 3.0, 4.0, 14.8), 1.4, 0.4, 1.2, M["cart_grey"], sides=16)


def office_more(B, M, rng, OX=300.0):
    X0, X1, Y0, Y1, H = OX - 8.0, OX + 8.0, -16.0, 12.0, 11.0
    # a fish tank glowing on the side cabinet, a coat stand with the principal's coat and hat
    B.box((X0 + 1.4, 1.0, 1.4), (2.2, 3.4, 2.8), M["cabinet"])
    B.box((X0 + 1.4, 1.0, 3.9), (1.8, 3.0, 2.0), M["fish_water"])
    for k in range(4):
        B.box((X0 + 1.4 + rng.uniform(-0.4, 0.4), 1.0 + rng.uniform(-1, 1), 3.5 + rng.uniform(0, 1.0)),
              (0.12, 0.4, 0.22), M["fish"])
    B.box((X0 + 1.4, 1.0, 3.0), (1.8, 3.0, 0.3), M["sand"])
    point((X0 + 1.4, 1.0, 4.4), "#6ad8ff", 60.0, 0.8)
    B.cone((X1 - 1.4, 7.0, 0.0), 0.5, 0.1, 0.3, M["wood_dk"], sides=10)
    B.box((X1 - 1.4, 7.0, 3.6), (0.18, 0.18, 7.2), M["wood_dk"])
    B.box((X1 - 1.6, 7.0, 5.0), (0.5, 1.4, 2.6), M["jacket"])
    B.cone((X1 - 1.4, 7.0, 7.2), 0.6, 0.45, 0.5, M["seam"], sides=14)
    # the BELL SYSTEM panel with a big red button, a key box with hooks, a world map, a wall clock
    B.box((X0 + 0.4, -10.0, 6.0), (0.3, 2.6, 1.8), M["cabinet_dk"])
    wall_img("lk_bell.png", X0 + 0.58, -10.0, 6.4, 1.6, 0.96, facing="+x", strength=0.15)
    B.sphere((X0 + 0.65, -10.0, 5.5), 0.22, M["red_btn"])
    B.box((X0 + 0.4, -13.4, 6.2), (0.3, 1.8, 2.2), M["keybox"])
    for k in range(6):
        B.box((X0 + 0.6, -14.0 + (k % 3) * 0.6, 6.7 - (k // 3) * 0.9), (0.08, 0.12, 0.4), M["brass"])
    wall_img("lk_map.png", X1 - 0.34, -9.0, 6.6, 3.6, 2.4, facing="-x", strength=0.1)
    B.box((OX - 4.0, Y0 + 1.8, 9.6), (0.3, 0.3, 0.3), M["seam"])
    # two visitor chairs (left of the desk, off the kids' path), a small couch, a pile of detention slips
    for x in (295.0,):
        B.box((x, -3.0, 1.5), (1.8, 1.8, 0.3), M["leather"])
        B.box((x, -3.8, 2.6), (1.8, 0.25, 2.0), M["leather"])
        for (u, v) in ((-0.8, -0.8), (0.8, -0.8), (-0.8, 0.8), (0.8, 0.8)):
            B.box((x + u, -3.0 + v, 0.7), (0.15, 0.15, 1.4), M["wood_dk"])
    B.box((OX - 3.0, 9.6, 1.0), (6.0, 2.2, 1.2), M["couch"])
    B.box((OX - 3.0, 10.7, 2.4), (6.0, 0.6, 2.2), M["couch"])
    for sx in (-3.2, 3.2):
        B.box((OX - 3.0 + sx, 9.8, 1.8), (0.5, 2.2, 1.0), M["couch"])
    B.box((OX - 2.0, -8.9, 3.25), (1.0, 0.8, 0.2), M["paper"])
    for k in range(5):
        B.box((OX - 2.0 + rng.uniform(-0.1, 0.1), -8.9, 3.38 + k * 0.03), (0.95, 0.72, 0.02), M["sunstripe"] if k == 4 else M["paper"])
    # a fern on the filing cabinet, a stack of folders, the principal's mug
    for k in range(8):
        B.sphere((X0 + 1.2 + rng.uniform(-0.5, 0.5), 8.4 + rng.uniform(-0.5, 0.5), 5.4 + rng.uniform(0, 0.8)), 0.45, M["hedge"])
    for k in range(4):
        B.box((OX + 1.5, -9.3, 3.15 + k * 0.12), (1.4, 1.0, 0.1), M[("bucket", "chalk_b", "bucket", "flag_g")[k]])
    B.cone((OX + 2.4, -7.4, 3.1), 0.18, 0.18, 0.4, M["white"], sides=12)


def _more_mats2(M):
    M.update(
        emerg=emit_mat("lk_emerg", "#ff3a2a", 2.0), smoke=mat("lk_smoke", "#f2f0ea", 0.5), vent=mat("lk_vent", "#c8ccd0", 0.5),
        tape=mat("lk_tape", "#f5cd30", 0.6), chain0=mat("lk_ch0", "#e84a3a", 0.8), chain1=mat("lk_ch1", "#3ba55c", 0.8),
        chain2=mat("lk_ch2", "#2f7fd1", 0.8), chain3=mat("lk_ch3", "#f5cd30", 0.8), plaque=mat("lk_plaque", "#c9a24a", 0.3, spec=0.7),
        balloon0=mat("lk_bal0", "#e84a3a", 0.25, spec=0.8), balloon1=mat("lk_bal1", "#2f7fd1", 0.25, spec=0.8),
        balloon2=mat("lk_bal2", "#f5cd30", 0.25, spec=0.8), clockface=mat("lk_clockface", "#fbfaf4", 0.5),
        hand=mat("lk_hand", "#1a1a1a", 0.5), vest=mat("lk_vest", "#ff8a1a", 0.6),
    )


def _wall_clock(B, M, p, facing, r=0.8):
    x, y, z = p
    if facing in ("+y", "-y"):
        B.box((x, y, z), (2 * r, 0.12, 2 * r), M["hand"])
        B.box((x, y + (0.07 if facing == "+y" else -0.07), z), (1.8 * r, 0.04, 1.8 * r), M["clockface"])
        d = 0.1 if facing == "+y" else -0.1
        B.box((x, y + d, z + 0.3 * r), (0.08, 0.02, 0.6 * r), M["hand"])
        B.box((x + 0.25 * r, y + d, z), (0.5 * r, 0.02, 0.08), M["hand"])
    else:
        d = 0.07 if facing == "+x" else -0.07
        B.box((x, y, z), (0.12, 2 * r, 2 * r), M["hand"])
        B.box((x + d, y, z), (0.04, 1.8 * r, 1.8 * r), M["clockface"])
        B.box((x + 1.5 * d, y, z + 0.3 * r), (0.02, 0.08, 0.6 * r), M["hand"])
        B.box((x + 1.5 * d, y + 0.25 * r, z), (0.02, 0.5 * r, 0.08), M["hand"])


def hallway_more2(B, M, rng, OX=100.0):
    X0, X1, Y0, Y1, H = OX - 7.0, OX + 7.0, -60.0, 14.0, 12.0
    # ceiling: smoke detectors, air vents, red emergency lights (they glow in the dark scenes), a hanging OFFICE sign
    for y in range(-54, 12, 12):
        B.cone((OX - 2.5, y, H - 0.25), 0.35, 0.3, 0.2, M["smoke"], sides=14)
        B.box((OX + 2.5, y + 6.0, H - 0.05), (1.6, 1.6, 0.1), M["vent"])
        for k in range(4):
            B.box((OX + 2.5, y + 5.4 + k * 0.4, H - 0.12), (1.4, 0.06, 0.04), M["seam"])
    for y in (-50.0, -26.0, -2.0):
        for sx in (-1, 1):
            B.box((OX + sx * 4.9, y, 11.4), (0.5, 0.3, 0.25), M["emerg"])
    # the far end wall (behind the janitor in the dark): a spirit banner, posters, a clock, a trophy shelf, an EXIT sign
    wall_img("lk_spirit.png", OX, Y1 - 0.36, 10.2, 7.0, 1.15, facing="+y", strength=0.12)
    for (tex, x, z) in (("lk_poster5.png", OX - 4.6, 6.0), ("lk_poster2.png", OX + 4.6, 6.0), ("lk_map.png", OX, 5.8)):
        w, h = (1.6, 2.1) if "poster" in tex else (3.0, 2.0)
        wall_img(tex, x, Y1 - 0.36, z, w, h, facing="+y", strength=0.1, tilt=rng.uniform(-3, 3))
    wall_img("lk_exit.png", OX + 4.6, Y1 - 0.36, 8.6, 1.6, 0.64, facing="+y", strength=1.2)
    _wall_clock(B, M, (OX - 4.6, Y1 - 0.32, 8.8), "-y", r=0.7)
    B.box((OX, Y1 - 0.7, 3.6), (4.0, 0.6, 0.15), M["wood"])
    for k in range(3):
        B.cone((OX - 1.2 + k * 1.2, Y1 - 0.7, 3.7), 0.3, 0.12, 1.0, M["brass"], sides=10)
    # wall clocks above the lockers
    _wall_clock(B, M, (X0 + 0.32, -38.0, 10.0), "+x")
    _wall_clock(B, M, (X1 - 0.32, -4.0, 10.0), "-x")
    # paper chains along the tops of the lockers
    for side, xw in ((-1, X0 + 1.9), (1, X1 - 1.9)):
        y = Y0 + 4.0
        k = 0
        while y < Y1 - 4.0:
            z = 8.0 - 0.35 * abs(math.sin(y * 0.4))
            B.box((xw, y, z), (0.08, 0.5, 0.22), M["chain%d" % (k % 4)], yaw=(k % 2) * 25)
            y += 0.55; k += 1
    # yellow floor tape lane lines + a "line up here" footprint row near the doors
    for sx in (-1, 1):
        B.box((OX + sx * 4.6, -23.0, 0.015), (0.18, 70.0, 0.01), M["tape"])
    for k in range(6):
        for sx in (-0.35, 0.35):
            B.box((OX + sx, -56.0 + k * 1.6, 0.016), (0.35, 0.6, 0.01), M["tape"])


def stairwell_more2(B, M, rng, OX=200.0):
    X0, X1, Y0, Y1, H = OX - 8.0, OX + 8.0, -20.0, 14.0, 18.0
    # the back wall around the office door (it's behind the brother): a clock, posters, award plaques, an alarm
    _wall_clock(B, M, (OX + 0.6, Y0 + 0.32, 10.6), "+y", r=0.7)
    for (tex, x, z) in (("lk_poster2.png", OX + 4.6, 5.6), ("lk_poster4.png", OX - 3.4, 6.2), ("lk_class1.png", OX + 4.6, 9.0)):
        w, h = (1.6, 2.1) if "poster" in tex else (2.2, 1.5)
        wall_img(tex, x, Y0 + 0.36, z, w, h, facing="-y", strength=0.1, tilt=rng.uniform(-3, 3))
    for k in range(3):
        B.box((OX + 6.8, Y0 + 0.36, 4.0 + k * 1.3), (1.0, 0.08, 0.8), M["plaque"])
    B.box((OX + 2.9, Y0 + 0.4, 4.0), (0.6, 0.25, 0.8), M["alarm"])
    B.box((OX + 3.2, Y0 + 0.4, 1.0), (0.5, 0.25, 1.4), M["ext"])
    for x in (OX - 2.4, OX + 4.2):
        B.box((x, Y0 + 0.36, 11.7), (0.4, 0.2, 0.25), M["emerg"])


def office_more2(B, M, rng, OX=300.0):
    X0, X1, Y0, Y1, H = OX - 8.0, OX + 8.0, -16.0, 12.0, 11.0
    # the wall behind the principal: a clock, gold plaques, a school photo, a pennant
    _wall_clock(B, M, (OX + 4.0, Y0 + 0.32, 9.85), "+y", r=0.55)
    wall_img("lk_class2.png", X0 + 0.36, 1.2, 7.2, 2.4, 1.7, facing="+x", strength=0.08)
    B.box((X0 + 0.32, 1.2, 7.2), (0.08, 2.7, 2.0), M["wood_dk"])
    # desk: a stack of books and a stapler
    for k in range(3):
        B.box((OX + 1.6, -9.0, 3.25 + k * 0.28), (1.0, 0.7, 0.26), M[("chain0", "chain2", "chain1")[k]])
    B.box((OX - 0.4, -9.2, 3.2), (0.8, 0.25, 0.2), M["hand"])


def front_more2(B, T, M, rng):
    # a bunch of "last day before the weekend" balloons tied to the sign board, a crossing guard's vest + sign on a post
    for k in range(5):
        x, y, z = -19.8 + k * 0.35, 12.0 + (k % 2) * 0.4, 7.2 + (k % 3) * 0.6
        B.box((-19.8 + k * 0.1, 12.0, 6.0 + (z - 6.4) / 2), (0.02, 0.02, z - 6.0), M["string"])
        B.sphere((x, y, z), 0.5, M["balloon%d" % (k % 3)], scale=(1, 1, 1.2))
    B.box((12.4, 21.0, 3.4), (0.7, 0.2, 1.2), M["vest"])


def stairwell_more3(B, M, rng, OX=200.0):
    X0, X1, Y0, Y1, H = OX - 8.0, OX + 8.0, -20.0, 14.0, 18.0
    SX0, SX1 = X0, X0 + 5.0
    # painted rainbow risers + step numbers strip, rubber anti-slip on each tread
    cols = ("chain0", "pennant1", "chain1", "chain2", "pennant0", "chain3")
    for i in range(18):
        y = 10.0 - i * 1.0
        z = (i + 1) * 0.5
        B.box(((SX0 + SX1) / 2 + 0.3, y + 0.03, z - 0.36), (SX1 - SX0 - 0.8, 0.02, 0.42), M[cols[i % 6]])
        B.box(((SX0 + SX1) / 2, y - 0.5, z + 0.005), (SX1 - SX0 - 1.0, 0.5, 0.02), M["seam"])
    # the wall above the stairs: a big painted mural band climbing with the steps, posters, a sign to the 2nd floor
    for i in range(0, 18, 1):
        y = 10.0 - i * 1.0 - 0.5
        z = (i + 1) * 0.5
        B.box((X0 + 0.31, y, z + 4.6), (0.03, 1.02, 0.5), M[cols[(i // 3) % 6]])
    for k, (tex, y) in enumerate((("lk_poster1.png", 6.0), ("lk_poster3.png", 1.0), ("lk_poster5.png", -4.0))):
        z = (10.0 - y) * 0.5 + 8.4
        wall_img(tex, X0 + 0.36, y, z, 1.6, 2.1, facing="+x", strength=0.1, tilt=rng.uniform(-4, 4))
    wall_img("lk_spirit.png", X0 + 0.36, -12.0, 14.4, 6.0, 1.0, facing="+x", strength=0.12)
    for k in range(3):                                                                    # "2ND FLOOR" arrow sign
        B.box((X0 + 0.35, -1.0 + k * 0.6, 13.6 - k * 0.3), (0.06, 0.6, 0.25), M["sign_y"])
    # the far wall (Y1): a classroom door with a window, a big bulletin board, a clock, EXIT sign, lockers, a fountain
    B.box((OX + 0.5, Y1 - 0.35, 3.6), (3.4, 0.3, 7.2), M["wood"])
    B.box((OX + 0.5, Y1 - 0.52, 5.2), (1.4, 0.06, 1.8), M["glass_class"])
    B.box((OX + 1.8, Y1 - 0.6, 3.5), (0.3, 0.2, 0.3), M["brass"])
    for x in (OX - 1.35, OX + 2.35):
        B.box((x, Y1 - 0.4, 3.7), (0.3, 0.4, 7.4), M["wood_dk"])
    B.box((OX + 0.5, Y1 - 0.4, 7.45), (4.0, 0.4, 0.3), M["wood_dk"])
    wall_img("lk_room.png", OX + 0.5, Y1 - 0.36, 8.4, 1.4, 0.93, facing="+y", strength=0.12)
    wall_img("lk_exit.png", OX + 0.5, Y1 - 0.36, 9.6, 1.6, 0.64, facing="+y", strength=1.2)
    B.box((OX + 5.2, Y1 - 0.35, 6.2), (4.2, 0.2, 3.4), M["cork"])
    B.box((OX + 5.2, Y1 - 0.3, 6.2), (4.6, 0.15, 3.8), M["frame_w"])
    for j, (dx, dz) in enumerate(((-1.4, 0.8), (0.0, 0.9), (1.4, 0.7), (-0.8, -0.7), (0.8, -0.8))):
        wall_img("lk_draw%d.png" % (j % 4), OX + 5.2 + dx, Y1 - 0.47, 6.2 + dz, 1.1, 1.1, facing="+y", strength=0.1,
                 tilt=rng.uniform(-8, 8))
    _wall_clock(B, M, (OX + 5.2, Y1 - 0.32, 9.6), "-y", r=0.7)
    for k in range(3):                                                                    # short locker bank
        x = OX - 2.2 - k * 1.1
        B.box((x, Y1 - 1.0, 3.9), (1.05, 1.6, 7.6), M[("locker_r", "locker_b")[k % 2]])
        for j in range(4):
            B.box((x, Y1 - 1.82, 6.9 - j * 0.24), (0.7, 0.03, 0.08), M["seam"])
        B.box((x + 0.3, Y1 - 1.85, 3.1), (0.2, 0.08, 0.3), M["lock"])
    B.box((OX + 3.4, Y1 - 0.7, 2.6), (1.4, 0.8, 0.4), M["steel"])                          # water fountain
    B.box((OX + 3.4, Y1 - 0.5, 1.3), (0.8, 0.4, 2.2), M["steel"])
    # a high window on the far wall with moonlight, a paper-chain garland under the ceiling, a doormat
    B.box((OX + 3.0, Y1 - 0.32, 14.2), (6.0, 0.05, 3.0), M["glass"])
    for (bx, bz, bw, bh) in ((OX + 3.0, 12.65, 6.4, 0.2), (OX + 3.0, 15.75, 6.4, 0.2), (OX, 14.2, 0.2, 3.3),
                             (OX + 6.0, 14.2, 0.2, 3.3), (OX + 3.0, 14.2, 0.15, 3.0)):
        B.box((bx, Y1 - 0.42, bz), (bw, 0.2, bh), M["frame_w"])
    for k in range(26):
        x = SX1 + 0.4 + k * 0.4
        z = 16.6 - 0.8 * math.sin(math.pi * k / 25)
        B.box((x, Y1 - 3.0, z), (0.4, 0.06, 0.24), M["chain%d" % (k % 4)], yaw=(k % 2) * 30)
    B.box((OX + 0.5, Y1 - 2.0, 0.02), (3.0, 1.8, 0.03), M["gym_mat"])

def _tex_mat(name, c1, c2, mortar, scale, bump=0.5, rough=0.7, width=1.1, row=0.42, msize=0.035, offset=0.5):
    """painted block / tile / stripe walls: the brick pattern + a real bump at the mortar lines"""
    m = S._brick_mat(name, c1, c2, mortar, scale=scale)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    br = [n for n in nt.nodes if n.type == "TEX_BRICK"][0]
    br.inputs["Brick Width"].default_value = width
    br.inputs["Row Height"].default_value = row
    br.inputs["Mortar Size"].default_value = msize
    br.offset = offset
    b.inputs["Roughness"].default_value = rough
    bp = nt.nodes.new("ShaderNodeBump")
    bp.invert = True
    bp.inputs["Strength"].default_value = bump
    bp.inputs["Distance"].default_value = 0.05
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def office_desk_more(B, M, rng, OX=300.0):
    FY = -6.3                                                     # the desk's front face (toward the camera)
    B.box((OX, FY + 0.02, 2.78), (8.6, 0.16, 0.22), M["desk_dk"])                    # top edge trim
    B.box((OX, FY + 0.02, 0.12), (8.6, 0.16, 0.24), M["desk_dk"])                    # base trim
    B.box((OX - 0.8, -8.2, 3.125), (3.0, 1.8, 0.02), M["leather"])                   # leather blotter
    wall_img("lk_principal.png", OX - 2.2, -6.57, 3.4, 1.35, 0.45, facing="-y", strength=0.15)
    B.box((OX - 3.4, -7.6, 3.75), (0.05, 0.05, 0.25), M["wood_dk"])                  # apple stem + leaf
    B.box((OX - 3.3, -7.6, 3.8), (0.22, 0.04, 0.1), M["stem"], yaw=0)


def front_more3(B, T, M, rng):
    FY = -14.0
    # the entry hall seen through the open doors: lockers both sides, a glowing ceiling light, a banner, posters
    for sx in (-1, 1):
        for k in range(4):
            y = FY - 4.2 - k * 1.9
            B.box((sx * 3.05, y, 3.6), (1.1, 1.8, 7.2), M[("locker_r", "locker_b")[(k + (sx > 0)) % 2]])
            for j in range(4):
                B.box((sx * 2.48, y, 6.6 - j * 0.24), (0.03, 1.0, 0.08), M["seam"])
            B.box((sx * 2.47, y + 0.55, 3.2), (0.06, 0.25, 0.35), M["lock"])
        wall_img("lk_poster%d.png" % (2 if sx < 0 else 4), sx * 3.58, FY - 2.4, 5.2, 1.3, 1.7,
                 facing="+x" if sx < 0 else "-x", strength=0.1)
    wall_img("lk_banner.png", 0, FY - 11.82, 6.6, 6.0, 1.0, facing="-y", strength=0.15)
    B.box((0, FY - 6.0, 8.15), (2.4, 1.2, 0.1), M["lamp_glass"])
    glow((0, FY - 6.0, 7.0), "#fff4dc", 140.0, 2.0)
    for k in range(6):
        B.box((0, FY - 1.0 - k * 1.8, 0.05), (6.6, 0.06, 0.01), M["seam"])
    # a welcome mat, porch lanterns beside the doors, flower pots, column bases + tops
    B.box((0, FY + 1.6, 0.06), (5.0, 2.0, 0.08), M["gym_mat"])
    for sx in (-1, 1):
        x = sx * 4.6
        B.box((x, FY + 0.3, 6.6), (0.25, 0.6, 0.25), M["lamp_post"])
        B.box((x, FY + 0.7, 6.0), (0.7, 0.7, 1.0), M["lamp_glass"])
        B.box((x, FY + 0.7, 6.6), (0.9, 0.9, 0.2), M["lamp_post"])
        B.cone((sx * 4.9, FY + 2.6, 0.0), 0.75, 0.95, 1.5, M["pot"], sides=14)
        for j in range(7):
            T.sphere((sx * 4.9 + rng.uniform(-0.5, 0.5), FY + 2.6 + rng.uniform(-0.5, 0.5), 1.7 + rng.uniform(0, 0.6)),
                     0.32, M[("tulip_r", "tulip_y", "tulip_p", "hedge")[j % 4]])
        for x in (sx * 6.0, sx * 9.5):
            B.cone((x, -9.0, 0.6), 0.95, 0.8, 0.4, M["white"], sides=16)
            B.cone((x, -9.0, 9.4), 0.66, 0.9, 0.5, M["white"], sides=16)
            for f in range(8):                                                    # fluting
                a = f * math.pi / 4
                B.box((x + 0.7 * math.cos(a), -9.0 + 0.7 * math.sin(a), 5.0), (0.08, 0.08, 8.4), M["stone"],
                      yaw=math.degrees(a))
    # the portico ceiling: beadboard strips and a hanging lantern
    for k in range(10):
        B.box((0, -13.6 + k * 0.6, 10.38), (21.0, 0.08, 0.04), M["stone"])
    B.box((0, -10.4, 9.4), (0.08, 0.08, 1.0), M["lamp_post"])
    B.box((0, -10.4, 8.6), (0.9, 0.9, 1.1), M["lamp_glass"])


# ================================================================== build
def build(rng, lk):
    N = _noise_mat
    dark = bool(lk.get("night")) or "dark" in str(lk.get("name", ""))
    M = dict(
        lawn=N("lk_lawn", "#4f9a3a", "#6cb84a", scale=300, rough=0.9, speck="#3a7a2a", bump=0.8, detail=8),
        path=N("lk_path", "#c8c2b6", "#ddd8cc", scale=120, rough=0.85, speck="#a8a296", bump=0.4, detail=6),
        curb=mat("lk_curb", "#b8b4ac", 0.8), asphalt=N("lk_asphalt", "#3a3c40", "#4a4c50", scale=200, rough=0.9,
                                                       speck="#2a2c30", bump=0.5, detail=8),
        yellow=mat("lk_yellow", "#f2c230", 0.7), white=N("lk_white", "#eeebe4", "#faf8f3", scale=80, rough=0.6, bump=0.2),
        brick=S._brick_mat("lk_brick", "#a84a36", "#963e2c", "#d8cfc4", scale=1.1),
        stone=N("lk_stone", "#c4bcae", "#d8d0c2", scale=160, rough=0.9, speck="#9a9284", bump=0.6, detail=8),
        roof=N("lk_roof", "#3e3a3e", "#4e4a4e", scale=200, rough=0.95, bump=0.5),
        glass_class=emit_mat("lk_glass_class", "#9cc8e8", 0.55), glass_class2=emit_mat("lk_glass_class2", "#f4dca0", 0.6),
        floor_tile=S._brick_mat("lk_floor_tile", "#e8e2d2", "#c84a3a", "#b8b2a2", scale=0.45),
        hall_in=emit_mat("lk_hall_in", "#c8d4dc", 0.7), locker_r=N("lk_locker_r", "#c8402e", "#d85038", scale=50, rough=0.4,
                                                                   speck="#a03022", bump=0.25, detail=6),
        locker_b=N("lk_locker_b", "#2e6ac8", "#3a7ad8", scale=50, rough=0.4, speck="#2050a0", bump=0.25, detail=6),
        seam=mat("lk_seam", "#1c222a", 0.6), seam_l=mat("lk_seam_l", "#b8bcc0", 0.7),
        steel=mat("lk_steel", "#a8aeb4", 0.3, spec=0.6), brass=mat("lk_brass", "#c9a24a", 0.3, spec=0.7),
        lock=mat("lk_lock", "#2a2e34", 0.4), flag_g=mat("lk_flag_g", "#2e8a4a", 0.7), flag_y=mat("lk_flag_y", "#f5cd30", 0.7),
        flag_b=mat("lk_flag_b", "#2a4a9a", 0.7),
        hedge=N("lk_hedge", "#2f6a2a", "#4a8a38", scale=260, rough=0.85, speck="#1f4a1c", bump=1.0, detail=8),
        mulch=N("lk_mulch", "#4a3222", "#6a4a30", scale=300, rough=1.0, bump=0.8, detail=8),
        bark=QS.wood_mat("lk_bark", "#3a2b22", "#5a4535", scale=3.0, rough=0.95),
        leaf0=N("lk_leaf0", "#2c6a24", "#4f9a34", scale=260, rough=0.8, speck="#1d3a18", bump=0.9, detail=8),
        leaf1=N("lk_leaf1", "#3a7a2a", "#6ab242", scale=260, rough=0.8, speck="#24461c", bump=0.9, detail=8),
        leaf2=N("lk_leaf2", "#2a5f2a", "#4f8e3c", scale=260, rough=0.8, speck="#18331a", bump=0.9, detail=8),
        fl_w=mat("lk_fl_w", "#f4f1ea", 0.6), fl_p=mat("lk_fl_p", "#e37aaa", 0.6), fl_y=mat("lk_fl_y", "#f2c94c", 0.6),
        fl_r=mat("lk_fl_r", "#e0554f", 0.6),
        tire=mat("lk_tire", "#1e2024", 0.8), hub=mat("lk_hub", "#b8bcc0", 0.3, spec=0.6),
        bike_r=mat("lk_bike_r", "#d8382a", 0.35, spec=0.6), bike_b=mat("lk_bike_b", "#2a6ad8", 0.35, spec=0.6),
        bike_g=mat("lk_bike_g", "#2ea84a", 0.35, spec=0.6), bike_y=mat("lk_bike_y", "#f2c230", 0.35, spec=0.6),
        bench=QS.wood_mat("lk_bench", "#8a5a34", "#a46e42", rough=0.7),
        bin_g=mat("lk_bin_g", "#2e7a4a", 0.5), bin_b=mat("lk_bin_b", "#2a5ab0", 0.5),
        bus=N("lk_bus", "#f2b81a", "#f8c42a", scale=60, rough=0.4, bump=0.2), bus_dk=mat("lk_bus_dk", "#1e1e20", 0.6),
        bus_glass=mat("lk_bus_glass", "#1e3040", 0.05, spec=0.9), stop=mat("lk_stop", "#d0201a", 0.5),
        sid_cream=QS.siding_mat("lk_sid_cream", "#f1dfc0", "#a8977a"), sid_mint=QS.siding_mat("lk_sid_mint", "#cfe8d6", "#88a593"),
        sid_sky=QS.siding_mat("lk_sid_sky", "#cfe0f2", "#8798aa"), sid_rose=QS.siding_mat("lk_sid_rose", "#f2d0d8", "#a88d94"),
        sid_lav=QS.siding_mat("lk_sid_lav", "#dccdf0", "#968aa8"),
        roof_h=N("lk_roof_h", "#5a3a3a", "#6a4646", scale=120, rough=0.9, bump=0.5),
        door_h=QS.wood_mat("lk_door_h", "#5e2a1c", "#7a3a26", rough=0.45), glass_h=mat("lk_glass_h", "#2a4050", 0.05, spec=0.9),
        porch=QS.wood_mat("lk_porch", "#8a6a4a", "#9a7a58", rough=0.7),
        chalk_p=mat("lk_chalk_p", "#f29ac4", 0.9), chalk_b=mat("lk_chalk_b", "#7ab8f2", 0.9),
        chalk_y=mat("lk_chalk_y", "#f8e070", 0.9),
        # inside
        wall_lo=_tex_mat("lk_wall_lo", "#3e7a8a", "#367c8c", "#e8e4d8", scale=1.1, bump=0.4, rough=0.22, width=0.8, row=0.4, msize=0.04),
        wall_hi=_tex_mat("lk_wall_hi", "#efe9d9", "#e6dfcc", "#cfc6b0", scale=0.55, bump=0.7, rough=0.8, width=1.0, row=0.5, msize=0.045),
        ceil_tile=_tex_mat("lk_ceil_tile", "#f2f1ec", "#e9e8e2", "#a8a8a2", scale=0.5, bump=0.5, rough=0.95, width=1.0, row=1.0, msize=0.03, offset=0.0),
        frame_g=mat("lk_frame_g", "#2e6a4a", 0.4), frame_w=mat("lk_frame_w", "#f2efe6", 0.6),
        sky_out=emit_mat("lk_sky_out", "#bfe2ff", 2.2), cork=N("lk_cork", "#b48a58", "#c89c68", scale=120, rough=0.95,
                                                              speck="#7a5a3a", bump=0.9, detail=8),
        water=mat("lk_water", "#9ad0f0", 0.05, spec=1.0), glass=mat("lk_glass", "#c8e4f0", 0.05, spec=0.9),
        wood_dk=QS.wood_mat("lk_wood_dk", "#4a2e1c", "#5e3a24", rough=0.6),
        wood=QS.wood_mat("lk_wood", "#8a5a34", "#a46e42", rough=0.6),
        paper=N("lk_paper", "#f4f1e6", "#e8e4d8", scale=80, rough=0.85),
        step=N("lk_step", "#b8b4aa", "#c8c4ba", scale=80, rough=0.8, speck="#9a968c", bump=0.3, detail=6),
        step_dk=mat("lk_step_dk", "#5a5e64", 0.5), nosing=mat("lk_nosing", "#f2c230", 0.6),
        rail=mat("lk_rail", "#2e6a4a", 0.35, spec=0.5),
        cardboard=N("lk_cardboard", "#9a7a50", "#aa8a5c", scale=30, rough=0.95, bump=0.4),
        gym_mat=N("lk_gym_mat", "#2a5ab0", "#3a6ac0", scale=30, rough=0.8, bump=0.3),
        bucket=mat("lk_bucket", "#f2c230", 0.5), mop=mat("lk_mop", "#d8d2c0", 0.95),
        bin_lost=N("lk_bin_lost", "#4a4e56", "#5a5e66", scale=40, rough=0.6, bump=0.3),
        office_in=emit_mat("lk_office_in", "#1a1e2a", 0.4), alarm=mat("lk_alarm", "#d0201a", 0.4),
        radiator=mat("lk_radiator", "#d8d4c8", 0.5), pot=mat("lk_pot", "#b8603a", 0.7),
        glass_day=emit_mat("lk_glass_day", "#fff2d0", 3.0), dust=emit_mat("lk_dust", "#fff0c8", 1.0),
        panel=S._brick_mat("lk_panel", "#6a4228", "#5e3a22", "#3a2416", scale=0.3),
        wall_off=_tex_mat("lk_wall_off", "#e2d8bc", "#e2d8bc", "#cbbf9c", scale=1.0, bump=0.15, rough=0.9, width=0.55, row=60.0, msize=0.18),
        carpet=N("lk_carpet", "#2e4a6a", "#365478", scale=200, rough=1.0, bump=0.6, detail=8),
        desk_top=QS.wood_mat("lk_desk_top", "#5a361e", "#6e4428", scale=1.2, rough=0.3),
        desk=QS.wood_mat("lk_desk", "#4a2c1a", "#5a3822", scale=1.2, rough=0.45), desk_dk=mat("lk_desk_dk", "#3a2416", 0.5),
        drawer_hole=mat("lk_drawer_hole", "#120c08", 0.9),
        phone=mat("lk_phone", "#2a2e34", 0.4), apple=mat("lk_apple", "#d0281e", 0.3, spec=0.6),
        lamp_shade=mat("lk_lamp_shade", "#2e6a4a", 0.4, spec=0.6),
        leather=N("lk_leather", "#4a2418", "#5a2e1e", scale=40, rough=0.4, bump=0.5),
        book0=mat("lk_book0", "#8a2a1e", 0.7), book1=mat("lk_book1", "#1e3a7a", 0.7), book2=mat("lk_book2", "#2a6a3a", 0.7),
        book3=mat("lk_book3", "#c8a040", 0.7),
        cabinet=mat("lk_cabinet", "#7a8288", 0.4, spec=0.5), cabinet_dk=mat("lk_cabinet_dk", "#6a7278", 0.4),
        globe=mat("lk_globe", "#3a8ac8", 0.4), blind=mat("lk_blind", "#e8e2d2", 0.7),
        day_out=emit_mat("lk_day_out", "#c8e6ff", 2.4), sunstripe=emit_mat("lk_sunstripe", "#ffe2a8", 0.8, alpha=0.35),
        rug=N("lk_rug", "#8a2a2a", "#9a3434", scale=40, rough=0.95, bump=0.5),
    )
    B = Batch("lk_set")
    T = Batch("lk_soft")
    front(B, T, M, rng, dark)
    hallway(B, M, rng, 100.0)
    stairwell(B, M, rng, 200.0)
    office(B, M, rng, 300.0)
    _more_mats(M)
    front_more(B, T, M, rng)
    hallway_more(B, M, rng, 100.0)
    stairwell_more(B, M, rng, 200.0)
    office_more(B, M, rng, 300.0)
    _more_mats2(M)
    front_more2(B, T, M, rng)
    front_more3(B, T, M, rng)
    hallway_more2(B, M, rng, 100.0)
    stairwell_more2(B, M, rng, 200.0)
    stairwell_more3(B, M, rng, 200.0)
    office_more2(B, M, rng, 300.0)
    office_desk_more(B, M, rng, 300.0)
    B.build()
    T.build(shadows=False)
    for ob in bpy.data.objects:
        if ob.type == "LIGHT" and ob.data.type in ("POINT", "SPOT"):
            try:
                ob.data.use_shadow = False
            except AttributeError:
                pass
