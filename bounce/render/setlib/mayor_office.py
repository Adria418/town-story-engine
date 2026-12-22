"""mayor_office: the mayor's office high above the town (saved set; metadata in mayor_office.json).

A big window fills the back wall (y = -10): the town's buildings and sky outside, so "he watched from his office"
reads at once. A heavy wooden desk with a gold MAYOR nameplate stands at y -3, a red rug, two flags, bookshelves on
the side walls, a framed portrait. Every wall and the ceiling are cutaways; the camera comes from +y.
"""
import sets as S
from sets import Batch, mat, emit_mat, plane, cutaway
from sets_school import text


def build(rng, lk):
    X0, X1, Y0, Y1, H = -13.0, 13.0, -10.0, 15.0, 12.0
    plane("mo_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0, mat("mo_wood", "#7c4a26", 0.55))
    wall, trim = mat("mo_wall", "#e7dcc4", 0.85), mat("mo_trim", "#5b3417", 0.6)
    glass_frame = mat("mo_frame", "#3f2a18", 0.5)

    def wall_group(name, center, size, p, n, extra=None):
        B = Batch(name)
        cx, cy = center
        if extra is None:
            B.box((cx, cy, H / 2), (size[0], size[1], H), wall)
            B.box((cx + (0.3 * n[0]), cy + (0.3 * n[1]), 0.5), (max(size[0], 0.6), max(size[1], 0.6), 1.0), trim)
        else:
            extra(B)
        cutaway(B.build(), p, n)

    def back(B):                                       # window wall: frame around a big opening (x -8..8, z 2..10)
        y = Y0 - 0.25
        B.box((-10.5, y, H / 2), (5.0, 0.5, H), wall)
        B.box((10.5, y, H / 2), (5.0, 0.5, H), wall)
        B.box((0, y, 1.0), (16.0, 0.5, 2.0), wall)
        B.box((0, y, 11.0), (16.0, 0.5, 2.0), wall)
        for x in (-8.0, -2.7, 2.7, 8.0):
            B.box((x, Y0 + 0.05, 6.0), (0.35, 0.4, 8.0), glass_frame)
        B.box((0, Y0 + 0.05, 6.0), (16.4, 0.4, 0.3), glass_frame)
        B.box((0, Y0 + 0.4, 2.1), (16.6, 0.9, 0.25), trim)                     # sill

    wall_group("mo_back", (0, Y0 - 0.25), (X1 - X0, 0.5), (0, Y0, 0), (0, 1, 0), back)
    wall_group("mo_front", (0, Y1 + 0.25), (X1 - X0, 0.5), (0, Y1, 0), (0, -1, 0))
    wall_group("mo_left", (X0 - 0.25, 2.5), (0.5, Y1 - Y0), (X0, 0, 0), (1, 0, 0))
    wall_group("mo_right", (X1 + 0.25, 2.5), (0.5, Y1 - Y0), (X1, 0, 0), (-1, 0, 0))
    C = Batch("mo_ceiling")
    C.box((0, 2.5, H + 0.2), (X1 - X0 + 2, Y1 - Y0 + 2, 0.4), mat("mo_ceil", "#f5efe0", 0.9))
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))

    # outside the window: sky and the town's buildings (below: the office is high up)
    O = Batch("mo_town")
    O.box((0, -60, 10), (220, 0.5, 70), emit_mat("mo_skycol", "#9ccfff", 1.0))
    cols = ("#e2e8f0", "#fca5a5", "#fde68a", "#a7f3d0", "#bfdbfe", "#ddd6fe")
    for i in range(14):
        x = -42 + i * 6.3 + rng.uniform(-1, 1)
        h = rng.uniform(10, 22)
        y = -22 - rng.uniform(0, 14)
        O.box((x, y, h / 2 - 1), (rng.uniform(4, 6), 4, h), mat("mo_bld%d" % i, cols[i % len(cols)], 0.8))
        for k in range(int(h // 3)):
            O.box((x, y + 2.05, 1 + k * 3), (2.2, 0.1, 1.0), mat("mo_win", "#475569", 0.4))
    O.build()

    # furniture
    D = Batch("mo_desk")
    desk, gold = mat("mo_desk", "#4a2a12", 0.45), mat("mo_gold", "#e8c547", 0.3)
    D.box((0, -3.0, 1.6), (8.0, 3.2, 0.35), desk)                               # top
    D.box((0, -1.55, 0.75), (7.6, 0.3, 1.5), desk)                              # front panel
    for x in (-3.6, 3.6):
        D.box((x, -3.0, 0.75), (0.8, 3.0, 1.5), desk)
    D.box((0, -1.5, 1.9), (2.4, 0.25, 0.5), gold)                               # nameplate
    D.box((-2.6, -3.2, 1.95), (1.2, 0.9, 0.35), mat("mo_papers", "#f8fafc", 0.9))
    D.box((2.8, -3.4, 2.2), (0.5, 0.5, 0.9), gold)                              # trophy
    D.box((0, -6.4, 2.6), (2.6, 0.6, 3.6), mat("mo_chair", "#7f1d1d", 0.6))      # chair back
    D.box((0, -5.7, 1.2), (2.6, 1.8, 0.5), mat("mo_chair2", "#7f1d1d", 0.6))
    rug = mat("mo_rug", "#991b1b", 0.95)
    D.box((0, 1.0, 0.04), (14.0, 12.0, 0.08), rug)
    D.box((0, 1.0, 0.05), (12.6, 10.6, 0.08), mat("mo_rug2", "#b91c1c", 0.95))
    for x, c in ((-10.5, "#2563eb"), (10.5, "#16a34a")):                         # flags on poles
        D.box((x, -7.5, 4.0), (0.2, 0.2, 8.0), gold)
        D.box((x + 1.2 * (1 if x < 0 else -1), -7.5, 6.6), (2.2, 0.08, 1.5), mat("mo_flag%d" % int(x), c, 0.8))
    for x0 in (X0 + 0.8, X1 - 0.8):                                            # bookshelves
        for yc in (3.0, 8.5):
            D.box((x0, yc, 4.0), (1.2, 4.6, 8.0), mat("mo_shelf", "#5b3417", 0.6))
            for z in (1.5, 3.5, 5.5, 7.3):
                for j in range(6):
                    c = ("#b91c1c", "#1d4ed8", "#15803d", "#a16207", "#6b21a8", "#0f766e")[(j + int(z)) % 6]
                    D.box((x0 + (0.5 if x0 < 0 else -0.5), yc - 1.8 + j * 0.7, z), (0.4, 0.5, 1.3), mat("mo_book%s" % c, c, 0.7))
    D.box((X0 + 0.3, -4.0, 7.0), (0.15, 3.6, 4.4), gold)                          # portrait frame (left wall)
    D.box((X0 + 0.4, -4.0, 7.0), (0.12, 3.0, 3.8), mat("mo_portrait", "#334155", 0.7))
    D.build()
    text("MAYOR", (0, -1.36, 1.92), 0.34, "#3b2a12")
    S.point((0, 4.0, 10.5), "#fff1d6", 900.0, 3.0)
    S.point((0, -8.0, 7.0), "#dbeafe", 600.0, 4.0)
