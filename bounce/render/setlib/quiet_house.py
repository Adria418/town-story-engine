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
    for sx in (-1, 1):
        for k in range(5):
            B.box((cx + sx * (4.6 + k * 0.35), -7.4, 6.8), (0.45, 0.35 + 0.15 * (k % 2), 12.0), cur)
    B.box((cx, -7.3, H - 0.6), (WX1 - WX0 + 5, 0.25, 0.25), mat("qh_rod", "#2a2a2e", 0.4))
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
    B.box((1.0, 2.0, 0.35), (3.6, 8.0, 0.7), bag)
    B.box((1.0, -1.6, 0.75), (2.6, 1.2, 0.5), sheet)
    # nightstand with a lamp (off) and an alarm clock
    B.box((-3.6, -6.5, 1.6), (2.4, 2.0, 3.2), wood)
    B.cone((-3.6, -6.5, 3.2), 0.45, 0.35, 1.4, mat("qh_lampbase", "#3a3a40", 0.4), sides=12)
    B.cone((-3.6, -6.5, 4.4), 1.0, 0.6, 1.1, mat("qh_shade", "#e9dcc0", 0.9), sides=14)
    B.box((-3.0, -6.6, 3.6), (0.9, 0.5, 0.7), mat("qh_clock", "#c8352b", 0.5))
    B.box((-3.0, -6.32, 3.6), (0.6, 0.05, 0.4), emit_mat("qh_clockface", "#7dff9a", 2.0))
    # desk + chair + toys on the right
    B.box((10.0, 8.5, 3.0), (7.0, 3.0, 0.4), wood)
    for x in (7.0, 13.0):
        for y in (7.3, 9.7):
            B.box((x, y, 1.4), (0.4, 0.4, 2.8), wood)
    B.box((9.0, 8.4, 3.6), (2.2, 1.6, 0.8), mat("qh_books", "#3c6a3a", 0.7))
    B.box((11.5, 8.6, 3.9), (1.6, 0.3, 1.4), mat("qh_frame", "#22252b", 0.4))
    B.box((13.2, 2.0, 2.4), (1.4, 5.0, 4.8), wood)                                       # toy shelf
    for z, c in ((1.2, "#e6b838"), (2.8, "#3b82c4"), (4.4, "#d64545")):
        B.box((12.9, 1.0, z), (0.9, 1.2, 1.0), mat("qh_toy" + c.strip("#"), c, 0.5))
        B.box((12.9, 3.0, z), (0.9, 1.0, 0.8), mat("qh_toyb" + c.strip("#"), c, 0.5))
    for i, (x, c) in enumerate(((-11.0, "#e06a3a"), (-4.0, "#3aa0c8"))):                 # posters
        B.box((x, -7.7, 9.0), (3.2, 0.1, 4.2), mat("qh_poster%d" % i, c, 0.6))
        B.box((x, -7.62, 9.3), (2.4, 0.08, 2.0), mat("qh_postin%d" % i, "#f4efe2", 0.6))
    B.box((-1.0, 4.0, 0.03), (9.0, 6.0, 0.04), _noise_mat("qh_rug", "#6a3a5a", "#82476e", scale=200, rough=0.95))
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
    D.cone((70.0, 2.0, H - 2.0), 0.05, 0.05, 2.0, mat("qh_cord", "#1d1d20", 0.6), sides=6)    # bare bulb, off
    D.sphere((70.0, 2.0, H - 2.3), 0.45, mat("qh_bulb", "#e8e2c8", 0.2))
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
