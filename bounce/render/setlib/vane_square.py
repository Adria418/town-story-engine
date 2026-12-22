"""vane_square: the medieval town of Vane at dusk, its central square (saved set; metadata in vane_square.json).

Cobblestones around the origin with a white chalk line across them (y 0), the Judge's stone stage behind (y -6), the
big bell tower behind that (y -24), timber-framed houses with glowing windows all round, iron lamp posts with lit
lanterns, a stone well on screen-right. The camera comes from +y; the houses on that side stand far back.
"""
import math

import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane
from sets_school import checker_mat


def build(rng, lk):
    plane("vn_ground", -400, -400, 400, 400, -0.02, _noise_mat("vn_dirt", "#3d3530", "#4a413a", scale=30.0, rough=0.95))
    G = Batch("vn_square")
    cob = checker_mat("vn_cobble", "#6e6660", "#5c5550", 0.9, rough=0.9)
    G.box((0, -2, 0.03), (44.0, 40.0, 0.06), cob)
    G.box((0, 0.0, 0.07), (9.0, 0.22, 0.03), mat("vn_chalk", "#f5f5f0", 0.9))          # the chalk line
    G.build()

    stone = _noise_mat("vn_stone", "#8a837a", "#a39b90", scale=6.0, rough=0.9, bump=0.3)
    dark = mat("vn_darkstone", "#5b5650", 0.9)
    plaster = mat("vn_plaster", "#e8dcc0", 0.9)
    plaster2 = mat("vn_plaster2", "#d9c7a0", 0.9)
    beam = mat("vn_beam", "#3e2a1a", 0.7)
    roofs = [mat("vn_roof%d" % i, c, 0.8) for i, c in enumerate(("#4b3b55", "#5a3a2a", "#3e4a5a", "#6b3a2e"))]
    glow = emit_mat("vn_window", "#ffb347", 2.6)
    iron = mat("vn_iron", "#1f1f22", 0.5)

    # ---- the Judge's stage
    D = Batch("vn_dais")
    D.box((0, -6.5, 0.6), (9.0, 4.0, 1.2), stone)
    D.box((0, -4.1, 0.3), (6.0, 0.8, 0.6), stone)                                     # step
    D.box((0, -8.2, 2.4), (9.4, 0.6, 2.4), dark)                                       # back wall of the stage
    D.box((-3.2, -6.8, 1.9), (0.9, 0.9, 1.4), dark)                                    # lectern
    D.box((-3.2, -6.8, 2.7), (1.4, 1.1, 0.2), mat("vn_book", "#b08d57", 0.5))          # the brass ledger
    for x in (-4.8, 4.8):
        D.box((x, -6.5, 2.6), (0.6, 0.6, 2.8), dark)                                   # braziers
        D.cone((x, -6.5, 4.0), 0.7, 0.4, 0.5, iron, sides=8)
    D.build()
    for x in (-4.8, 4.8):
        B = Batch("vn_fire%d" % int(x))
        B.cone((x, -6.5, 4.5), 0.45, 0.0, 1.0, emit_mat("vn_flame", "#ff8a1f", 4.0), sides=6)
        B.build(shadows=False)
        S.point((x, -6.5, 5.2), "#ff9a3c", 380.0, 0.6)

    # ---- the bell tower
    T = Batch("vn_tower")
    T.box((0, -25.0, 11.0), (7.0, 7.0, 22.0), stone)
    for x in (-3.0, 3.0):                                                              # open belfry: 4 corner posts
        for y in (-28.0, -22.0):
            T.box((x, y, 25.0), (1.0, 1.0, 6.0), stone)
    T.box((0, -25.0, 28.4), (7.6, 7.6, 0.8), dark)
    T.cone((0, -25.0, 28.8), 5.4, 0.0, 7.0, roofs[0], sides=4, rot=math.pi / 4)
    T.cone((0, -25.0, 22.2), 1.9, 0.9, 2.6, mat("vn_bell", "#b98a2e", 0.25, spec=0.8), sides=14)   # the iron bell
    T.box((0, -21.45, 15.0), (2.6, 0.1, 2.6), mat("vn_clock", "#efe6d0", 0.6))
    T.box((0, -21.4, 15.3), (0.12, 0.1, 1.1), iron)
    T.box((0.4, -21.4, 15.0), (0.8, 0.1, 0.12), iron)
    for z in (5.0, 9.5):
        T.box((0, -21.45, z), (1.0, 0.1, 1.6), glow)
    T.build()
    S.point((0, -25.0, 23.0), "#ffcf80", 500.0, 1.0)

    # ---- timber-framed houses
    H = Batch("vn_houses")

    def house(cx, cy, w, d, h, face, k):
        """face: the side that looks at the square, '+x', '-x' or '+y'."""
        H.box((cx, cy, h / 2), (w, d, h), plaster if k % 2 else plaster2)
        H.box((cx, cy, 0.6), (w + 0.1, d + 0.1, 1.2), dark)                           # stone footing
        H.cone((cx, cy, h), max(w, d) * 0.78, 0.0, h * 0.55, roofs[k % 4], sides=4, rot=math.pi / 4)
        if face == "+y":
            fy, span = cy + d / 2 + 0.06, w
            for t in (-.5, -.17, .17, .5):
                H.box((cx + t * span, fy, h / 2), (0.35, 0.12, h), beam)
            for z in (h * .45, h * .98):
                H.box((cx, fy, z), (span, 0.12, 0.35), beam)
            for t in (-.33, .33):
                H.box((cx + t * span, fy + 0.02, h * .7), (1.2, 0.08, 1.4), glow)
            H.box((cx, fy + 0.02, 1.6), (1.4, 0.1, 2.6), beam)                          # door
        else:
            sx = 1 if face == "+x" else -1
            fx, span = cx + sx * (w / 2 + 0.06), d
            for t in (-.5, -.17, .17, .5):
                H.box((fx, cy + t * span, h / 2), (0.12, 0.35, h), beam)
            for z in (h * .45, h * .98):
                H.box((fx, cy, z), (0.12, span, 0.35), beam)
            for t in (-.33, .33):
                H.box((fx + sx * 0.02, cy + t * span, h * .7), (0.08, 1.2, 1.4), glow)
            H.box((fx + sx * 0.02, cy, 1.6), (0.1, 1.4, 2.6), beam)

    k = 0
    for y in (-14.0, -6.0, 2.0, 10.0):                                                # left and right rows
        for side in (-1, 1):
            w, d, h = rng.uniform(6, 7.5), 7.6, rng.uniform(8, 12)
            house(side * (22.0 + w / 2), y, w, d, h, "-x" if side > 0 else "+x", k)
            k += 1
    for x in (-15.0, -8.5, 8.5, 15.0):                                                # back row beside the tower
        w, h = 6.2, rng.uniform(9, 13)
        house(x, -18.0, w, 7.0, h, "+y", k)
        k += 1
    for x in (-24.0, -16.0, 16.0, 24.0):                                              # behind the camera, far back
        house(x, 30.0, 7.0, 7.0, rng.uniform(8, 11), "+y", k)
        k += 1
    for i in range(26):                                                                # rooftops of the rest of town
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(45, 110)
        x, y = math.cos(a) * r, math.sin(a) * r
        h = rng.uniform(7, 14)
        H.box((x, y, h / 2), (8, 8, h), plaster2)
        H.cone((x, y, h), 6.3, 0.0, h * .5, roofs[i % 4], sides=4, rot=math.pi / 4)
        H.box((x, y + 4.06, h * .6), (1.4, 0.1, 1.6), glow)
    H.build()

    # ---- lamp posts with lanterns, and a well
    L = Batch("vn_lamps")
    lamp_glow = emit_mat("vn_lantern", "#ffc266", 5.0)
    for x, y in ((-11.0, 4.0), (11.0, 4.0), (-12.0, -9.0), (12.0, -9.0), (-17.0, 15.0), (17.0, 15.0)):
        L.box((x, y, 3.0), (0.3, 0.3, 6.0), iron)
        L.box((x, y, 6.1), (1.2, 0.3, 0.2), iron)
        L.box((x + 0.5, y, 5.5), (0.6, 0.6, 0.9), lamp_glow)
        L.box((x + 0.5, y, 6.05), (0.8, 0.8, 0.15), iron)
        S.point((x + 0.5, y, 5.4), "#ffb45a", 260.0, 0.4)
    L.cone((13.5, -2.0, 0.0), 2.0, 2.0, 1.4, stone, sides=10)                          # the well
    L.cone((13.5, -2.0, 1.4), 1.6, 1.6, 0.05, mat("vn_water", "#1e293b", 0.1), sides=10)
    for x in (12.0, 15.0):
        L.box((x, -2.0, 2.6), (0.3, 0.3, 2.6), beam)
    L.box((13.5, -2.0, 3.9), (3.6, 0.3, 0.3), beam)
    L.cone((13.5, -2.0, 4.0), 2.4, 0.0, 1.3, roofs[1], sides=4, rot=math.pi / 4)
    for x, y in ((-17.0, -11.0), (-18.4, -11.8), (9.0, 8.0)):                          # barrels and crates
        L.cone((x, y, 0.0), 0.7, 0.7, 1.6, beam, sides=10)
    L.box((-14.0, 7.5, 0.6), (1.4, 1.4, 1.2), mat("vn_crate", "#7a5230", 0.8))
    L.build()
