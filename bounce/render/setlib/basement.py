"""basement: the mayor's secret basement (saved set; metadata in basement.json).

Low, dim and dusty: grey concrete floor, brick walls, pipes along the ceiling, wooden stairs coming down on the
left (x -11), a bare hanging bulb, cobwebs, crates. Put the story things in the plan as props: jar_shelf ("jars"),
film_reels ("reels"), old_film (the screen). Walls and ceiling are cutaways; the camera comes from +y.
"""
import sets as S
from sets import Batch, mat, emit_mat, plane, cutaway


def build(rng, lk):
    X0, X1, Y0, Y1, H = -14.0, 14.0, -10.0, 14.0, 10.0
    plane("bs_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0, mat("bs_conc", "#6b6660", 0.95))
    brick, mortar = mat("bs_brick", "#7c3a2a", 0.95), mat("bs_mortar", "#4a3a33", 0.95)

    def brick_wall(name, horiz, fixed, lo, hi, p, n):
        B = Batch(name)
        if horiz:
            B.box(((lo + hi) / 2, fixed, H / 2), (hi - lo, 0.5, H), mortar)
        else:
            B.box((fixed, (lo + hi) / 2, H / 2), (0.5, hi - lo, H), mortar)
        off = -0.3 * n[0] if not horiz else 0.0
        offy = 0.3 * n[1] if horiz else 0.0
        for row in range(int(H / 0.6)):
            z = 0.3 + row * 0.6
            sh = 0.6 if row % 2 else 0.0
            u = lo + sh
            while u < hi - 0.2:
                w = min(1.15, hi - u)
                c = brick if rng.random() > 0.15 else mat("bs_brick2", "#5f2b1f", 0.95)
                if horiz:
                    B.box((u + w / 2, fixed + offy, z), (w - 0.08, 0.12, 0.52), c)
                else:
                    B.box((fixed - off * -1 + 0.3 * n[0], u + w / 2, z), (0.12, w - 0.08, 0.52), c)
                u += 1.2
        cutaway(B.build(), p, n)

    brick_wall("bs_back", True, Y0 - 0.25, X0, X1, (0, Y0, 0), (0, 1, 0))
    brick_wall("bs_front", True, Y1 + 0.25, X0, X1, (0, Y1, 0), (0, -1, 0))
    brick_wall("bs_left", False, X0 - 0.25, Y0, Y1, (X0, 0, 0), (1, 0, 0))
    brick_wall("bs_right", False, X1 + 0.25, Y0, Y1, (X1, 0, 0), (-1, 0, 0))
    C = Batch("bs_ceiling")
    C.box((0, 2, H + 0.2), (X1 - X0 + 2, Y1 - Y0 + 2, 0.4), mat("bs_ceil", "#3a3532", 0.95))
    pipe = mat("bs_pipe", "#71717a", 0.35)
    for x in (-6.0, 5.0):
        C.box((x, 2, H - 0.6), (0.45, Y1 - Y0, 0.45), pipe)
    for x in (-9.0, -2.0, 8.0):                                       # wooden beams
        C.box((x, 2, H - 0.3), (0.8, Y1 - Y0, 0.6), mat("bs_beam", "#4a3020", 0.9))
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))

    F = Batch("bs_stuff")
    wood = mat("bs_wood", "#7a5230", 0.85)
    for i in range(9):                                                # stairs down along the left wall
        F.box((X0 + 1.6, Y0 + 2.0 + i * 1.0, 0.55 * (9 - i) - 0.25), (3.0, 1.0, 0.25), wood)
    F.box((X0 + 3.2, Y0 + 6.5, 3.0), (0.15, 9.0, 0.15), wood)
    for (x, y, s) in ((9.5, -7.5, 2.0), (11.2, -7.0, 1.4), (10.0, -5.6, 1.2), (-8.8, 10.5, 1.6)):   # crates
        F.box((x, y, s / 2), (s, s, s), mat("bs_crate", "#8b6a3e", 0.9))
        F.box((x, y - s / 2 - 0.02, s / 2), (s * 0.9, 0.06, 0.15), mat("bs_crate2", "#5c4426", 0.9))
    web = mat("bs_web", "#d6d3d1", 0.9)
    for (x, y) in ((X0 + 0.4, Y0 + 0.4), (X1 - 0.4, Y0 + 0.4)):
        F.box((x, y, H - 0.8), (1.6, 0.05, 1.6), web)
    F.box((0, -1.0, H - 1.4), (0.05, 0.05, 2.8), mat("bs_cord", "#111111", 0.6))   # hanging bulb
    F.box((0, -1.0, H - 3.0), (0.45, 0.45, 0.55), emit_mat("bs_bulb", "#ffe2a8", 6.0))
    F.build()
    S.point((0, -1.0, H - 3.4), "#ffcf8a", 1100.0, 0.4)
    S.point((0, 8.0, 7.0), "#9db4d6", 250.0, 4.0)
