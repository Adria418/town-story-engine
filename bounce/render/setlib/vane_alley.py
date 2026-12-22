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
    G.box((0, -20, 0.03), (14.2, 120.0, 0.06), checker_mat("va_cobble", "#5a534d", "#4b4540", 0.9, rough=0.85))
    G.box((0, -20, 0.07), (0.6, 120.0, 0.04), mat("va_gutter", "#2b2724", 0.4))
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
    for x, c in ((-3.5, "#7a6a9a"), (-1.0, "#c9b89a"), (1.6, "#6a8a7a"), (4.0, "#9a5a4a")):
        P.box((x, -14.0, 10.1), (1.6, 0.08, 1.7), mat("va_cloth%d" % int(x * 10), c, 0.9))
    P.box((6.4, -4.0, 9.0), (1.4, 0.2, 0.2), iron)                       # hanging tavern sign
    P.box((5.9, -4.0, 8.0), (0.1, 1.8, 1.4), mat("va_sign", "#5a3a22", 0.8))
    P.box((-6.2, -2.0, 7.0), (1.0, 0.2, 0.2), iron)                      # one wall lantern, low and dim
    P.box((-5.6, -2.0, 6.5), (0.5, 0.5, 0.8), emit_mat("va_lantern", "#ffa94a", 3.0))
    P.build()
    S.point((-5.4, -2.0, 6.4), "#ff9f48", 160.0, 0.4)
    S.point((0.0, -38.0, 8.0), "#8f88c8", 500.0, 4.0)                    # cold glow deep in the fog
