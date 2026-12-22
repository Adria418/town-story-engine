"""theater: a dark old movie theater in the grey "Blink" world (saved set; metadata in theater.json).

The giant screen hangs high on the front wall (y = +19.5, z 6-15, facing -y, so it is behind the default camera
and above it): put the big_screen prop there in the plan, or the set's own frame stays empty. Two rows of red
seats face +y (the camera and the screen); row 2 stands on a riser. Red curtains on both sides, a sticky carpet,
dim wall lamps. Every wall and the ceiling are cutaways.
"""
import sets as S
from sets import Batch, mat, emit_mat, plane, cutaway

ROWS = ((-2.0, 0.0), (-6.0, 1.2))                       # (y of the seat front, riser height)
XS = (-7.5, -4.5, -1.5, 1.5, 4.5, 7.5)


def build(rng, lk):
    X0, X1, Y0, Y1, H = -16.0, 16.0, -12.0, 21.0, 17.0
    plane("th_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0, mat("th_carpet", "#4c1d2a", 0.9))
    wall, low = mat("th_wall", "#2a1b2e", 0.85), mat("th_low", "#3b1f2b", 0.8)
    curtain = mat("th_curtain", "#9f1239", 0.75)
    lamp = emit_mat("th_lamp", "#ffd9a0", 2.2)

    def wall_group(name, center, size, p, n, extra=None):
        B = Batch(name)
        cx, cy = center
        B.box((cx, cy, 1.5), (size[0], size[1], 3.0), low)
        B.box((cx, cy, 3.0 + (H - 3.0) / 2), (size[0], size[1], H - 3.0), wall)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def sides(x, sgn):
        def f(B):
            for i, y in enumerate((-9.0, -5.0, -1.0, 3.0, 7.0)):
                B.box((x + sgn * 0.35, y, 1.2 + H / 2), (0.3, 1.6 + 0.3 * (i % 2), H - 2.0), curtain)   # folds
            for y in (-7.0, 1.0, 9.0):
                B.box((x + sgn * 0.4, y, 7.5), (0.2, 0.6, 0.9), lamp)
        return f

    def back(B):
        B.box((0.0, Y0 + 0.35, 13.0), (3.0, 0.2, 1.6), mat("th_booth", "#0b0b10", 0.5))      # projector window
        B.box((0.0, Y0 + 0.45, 13.0), (2.2, 0.1, 1.0), emit_mat("th_beam", "#e0e7ff", 1.4))

    wall_group("th_back", (0, Y0 - 0.25), (X1 - X0, 0.5), (0, Y0, 0), (0, 1, 0), back)
    wall_group("th_front", (0, Y1 + 0.25), (X1 - X0, 0.5), (0, Y1, 0), (0, -1, 0))
    wall_group("th_left", (X0 - 0.25, 0), (0.5, Y1 - Y0), (X0, 0, 0), (1, 0, 0), sides(X0, 1))
    wall_group("th_right", (X1 + 0.25, 0), (0.5, Y1 - Y0), (X1, 0, 0), (-1, 0, 0), sides(X1, -1))
    T = Batch("th_seats")
    red, arm, base = mat("th_seat", "#b91c1c", 0.6), mat("th_arm", "#1f2937", 0.5), mat("th_riser", "#2b1520", 0.9)
    for (y, rz) in ROWS:
        if rz:
            T.box((0, y - 0.8, rz / 2), (22.0, 4.0, rz), base)
        for x in XS:
            T.box((x, y - 0.3, rz + 0.75), (2.1, 1.6, 1.5), arm)                    # seat block
            T.box((x, y - 0.3, rz + 1.45), (1.9, 1.5, 0.3), red)                    # cushion
            T.box((x, y - 1.25, rz + 2.6), (1.9, 0.4, 2.6), red)                    # backrest
    T.build()
    C = Batch("th_ceiling")
    C.box((0, 0, H + 0.2), (X1 - X0 + 60, Y1 - Y0 + 60, 0.4), mat("th_ceiling", "#120c16", 0.9))
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    S.point((0, 9.0, 12.0), "#93c5fd", 3200.0, 6.0)          # the screen's blue glow on the audience
    S.point((0, -4.0, 10.0), "#ffd9a0", 700.0, 3.0)
