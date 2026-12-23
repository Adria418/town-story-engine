"""maze_camp: the camp in the middle of the maze, where the twelve kids live (saved set; metadata in maze_camp.json).
Day by default (looks day / dusk / night).

A big grass square closed in by the 36-stud maze walls: back wall y -42..-39 (behind the actors at az 0) with the
great gate (x -8..8) open between two pillars, its two huge stone door slabs pulled aside and covered in claw
marks; a dark hall runs from the gate into the maze. Side walls at x +-58 (gates at y -6..10) and a front wall at
y 78 (behind the camera). Every inner wall face is overgrown (ivy curtains, creepers, moss, bushes, flowers) and
scratched. The camp: a campfire at (0, 2) with log benches (the kids sit around it), four log huts with thatch
roofs (x +-30, y -24 / 22), a garden with crop rows (32..50, -4..12), a lookout tower (-44, -30), a long table
(-22, 8), the kids' map board (15, -10), water barrels, crates, firewood, a clothesline, torches on poles and two
big oak trees. The real maze fills everything beyond the walls (aerial shots).
Gate doors that slide shut: plan props are not needed for stills; the slabs here stand open at x +-13.
Built for "never let the music stop" (2026-12-23).
"""
import math

import maze_kit as M
import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane

BY0, BY1 = -42.0, -39.0          # back wall
SX = 58.0                        # side walls at x = +-SX (inner face)
FY = 78.0                        # front wall (inner face)
GX = 8.0                         # gate half width


def _hut(B, m, rng, x, y, yaw, w=11.0, d=9.0, h=6.5):
    """A log hut: log walls (alternating tones), a door, a small window with shutters, thatch pyramid roof."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def P(u, v):
        return (x + u * c - v * s, y + u * s + v * c)
    logs = (m["log1"], m["log2"])
    for k in range(int(h / 0.9)):
        z = 0.45 + k * 0.9
        lm = logs[k % 2]
        for (u, v, su, sv) in ((0, d / 2, w + 0.8, 0.9), (0, -d / 2, w + 0.8, 0.9), (w / 2, 0, 0.9, d + 0.8),
                               (-w / 2, 0, 0.9, d + 0.8)):
            if v > 0 and abs(u) < 0.1 and z < 4.6:                     # door gap in the front
                for uu in (-w / 4 - 0.6, w / 4 + 0.6):
                    B.box(P(uu, v) + (z,), (w / 2 - 1.2, su * 0 + 0.9, 0.86), lm, yaw=yaw)
                continue
            B.box(P(u, v) + (z,), (su, sv, 0.86) if su > sv else (sv, su, 0.86), lm,
                  yaw=yaw if su > sv else yaw + 90)
    B.box(P(0, d / 2 - 0.1) + (2.3,), (2.4, 0.3, 4.6), m["dark"], yaw=yaw)            # dark doorway
    B.box(P(0, d / 2 + 0.2) + (4.75,), (3.0, 0.5, 0.4), m["wood"], yaw=yaw)           # lintel
    B.box(P(w / 4 + 0.5, d / 2 + 0.3) + (3.6,), (1.8, 0.25, 1.4), m["warm"], yaw=yaw)  # window glow
    for e in (-1, 1):
        B.box(P(w / 4 + 0.5 + e * 1.4, d / 2 + 0.45) + (3.6,), (0.9, 0.15, 1.6), m["wood"], yaw=yaw)  # shutters
    B.cone((x, y, h), max(w, d) * 0.82, 0.15, 4.8, m["thatch"], sides=4, rot=math.radians(yaw + 45))
    B.cone((x, y, h - 0.4), max(w, d) * 0.86, max(w, d) * 0.8, 0.5, m["thatch2"], sides=4,
           rot=math.radians(yaw + 45))
    for _ in range(3):                                                                 # straw tufts
        u, v = rng.uniform(-w / 2, w / 2), d / 2 + 1.2
        B.box(P(u, v) + (h - 0.6,), (0.9, 0.4, 0.5), m["thatch2"], yaw=yaw + rng.uniform(-20, 20))


def build(rng, lk):
    m = M.materials(lk)
    night = m["night"]
    dusk = lk.get("name") == "dusk"
    m.update(log1=mat("mc_log1", "#7a5233", 0.85), log2=mat("mc_log2", "#6a4529", 0.85),
             dark=mat("mc_dark", "#1b1410", 0.95), thatch=mat("mc_thatch", "#b99350", 0.95),
             thatch2=mat("mc_thatch2", "#a07c3f", 0.95), soil=mat("mc_soil", "#5a3e26", 0.95),
             warm=emit_mat("mc_window", "#ffcf7a", 3.0 if (night or dusk) else 0.6),
             board=mat("mc_board", "#2f3a33", 0.9), chalk=mat("mc_chalk", "#e8e6dc", 0.8),
             carrot=mat("mc_carrot", "#f07a1e", 0.7), tomato=mat("mc_tomato", "#d93a2b", 0.6),
             cloth1=mat("mc_cloth1", "#c9b98f", 0.9), cloth2=mat("mc_cloth2", "#6f8fa8", 0.9),
             cloth3=mat("mc_cloth3", "#a8553a", 0.9), rock=mat("mc_rock", "#6d7074", 0.9),
             ash=mat("mc_ash", "#2b2522", 0.95))
    plane("mc_grass", -700, -700, 700, 700, 0.0, m["grass"])

    # ---------------------------------------------------------------- ground: worn paths, fire circle, litter
    G = Batch("mc_ground")
    G.box((0, -21.0, 0.03), (12, 38, 0.06), m["dirt"])                                # path to the back gate
    G.box((-29, 2.0, 0.03), (58, 7, 0.06), m["dirt"])                                 # paths to the side gates
    G.box((29, 2.0, 0.03), (58, 7, 0.06), m["dirt"])
    G.box((0, 40.0, 0.03), (7, 76, 0.06), m["dirt"])
    G.cone((0, 2.0, 0.0), 11.0, 11.0, 0.07, m["dirt"], sides=24)                       # trampled fire circle
    G.box((0, -75.0, 0.03), (2 * GX + 2, 70, 0.06), m["dirt"])                        # hall floor beyond the gate
    for _ in range(26):                                                                # flower patches
        x, y = rng.uniform(-54, 54), rng.uniform(-36, 74)
        if abs(x) < 12 or abs(y - 2) < 5:
            continue
        fl = rng.choice((m["fl_w"], m["fl_y"], m["fl_p"]))
        for _k in range(rng.randint(4, 9)):
            px, py = x + rng.uniform(-2, 2), y + rng.uniform(-2, 2)
            G.box((px, py, 0.4), (0.1, 0.1, 0.8), m["leaf2"])
            G.box((px, py, 0.85), (0.38, 0.38, 0.22), fl)
    M.floor_litter(G, m, rng, -55, 55, -38, 75, dense=0.5, patches=False)
    M.meadow(G, m, rng, -56, 56, -38, 76, avoid=[(-6, -40, 6, 0), (-58, -1.5, 58, 5.5), (-3.5, 2, 3.5, 78),
                                                 (-11, -9, 11, 13)], dense=1.0)
    G.build(shadows=False)

    # ---------------------------------------------------------------- the walls, gates, overgrowth and claw marks
    W = Batch("mc_walls")
    O = Batch("mc_overgrowth")
    M.wall(W, m, -SX - 3, BY0, -GX - 3.5, BY1, grooves=True)
    M.wall(W, m, GX + 3.5, BY0, SX + 3, BY1, grooves=True)
    for sx in (-1, 1):                                                                 # side walls with gates
        x0, x1 = sorted((sx * SX, sx * (SX + 3)))
        M.wall(W, m, x0, BY0, x1, -6.0, grooves=True)
        M.wall(W, m, x0, 10.0, x1, FY + 3, grooves=True)
    M.wall(W, m, -SX - 3, FY, SX + 3, FY + 3, grooves=True)
    for sx in (-1, 1):                                                                 # great gate pillars + arch
        x0, x1 = sorted((sx * GX, sx * (GX + 3.5)))
        W.box(((x0 + x1) / 2, (BY0 + BY1) / 2, (M.H + 6) / 2), (x1 - x0, 5.0, M.H + 6), m["stone"])
        W.box(((x0 + x1) / 2, (BY0 + BY1) / 2, M.H + 6.4), (x1 - x0 + 1, 6.0, 0.8), m["cap"])
    W.box((0, (BY0 + BY1) / 2, M.H + 2.5), (2 * GX + 1, 5.0, 5.0), m["stone"])
    for sx in (-1, 1):                                                                 # door slabs pulled aside
        W.box((sx * (GX + 9.0), BY1 + 1.6, M.H / 2 - 1), (10.0, 2.2, M.H - 2), m["stone"])
        W.box((sx * (GX + 9.0), BY1 + 2.75, M.H / 2 - 1), (8.6, 0.12, M.H - 5), m["groove"])
        for zz in (8.0, 20.0):                                                         # iron bands
            W.box((sx * (GX + 9.0), BY1 + 2.75, zz), (10.2, 0.25, 0.9), m["iron"])
    for sx in (-1, 1):                                                                 # hall into the maze
        x0, x1 = sorted((sx * GX, sx * (GX + 3)))
        M.wall(W, m, x0, -112.0, x1, BY0, grooves=True)
    M.wall(W, m, -GX - 3, -115.0, GX + 3, -112.0)
    # overgrowth on every inner face (frames: u along the wall, n into the camp)
    faces = [((0.0, BY1, 1.0, 0.0, 0.0, 1.0), [(-SX, -GX - 3.5), (GX + 3.5, SX)]),       # back wall (+y face)
             ((-SX, 0.0, 0.0, 1.0, 1.0, 0.0), [(BY1, -6.0), (10.0, FY)]),               # left wall (+x face)
             ((SX, 0.0, 0.0, 1.0, -1.0, 0.0), [(BY1, -6.0), (10.0, FY)]),               # right wall (-x face)
             ((0.0, FY, 1.0, 0.0, 0.0, -1.0), [(-SX, SX)])]                             # front wall (-y face)
    for F, runs in faces:
        for (a, b) in runs:
            M.overgrow(O, m, rng, F, a, b, dense=1.5)
            u = a + rng.uniform(3, 9)
            while u < b - 3:
                M.scratches(O, m, rng, F, u, rng.uniform(6, 26), size=rng.uniform(1.0, 1.8))
                u += rng.uniform(10, 22)
    for sx in (-1, 1):                                                                 # the gate: covered in marks
        Fd = (0.0, BY1 + 2.83, 1.0, 0.0, 0.0, 1.0)
        for (u, z, sz) in ((sx * (GX + 6.5), 22, 1.9), (sx * (GX + 11), 13, 1.6), (sx * (GX + 8), 6, 1.3),
                           (sx * (GX + 12.5), 28, 1.4)):
            M.scratches(O, m, rng, Fd, u, z, size=sz)
        Fp = (sx * (GX + 1.75), BY1 + 0.02, 1.0, 0.0, 0.0, 1.0)
        M.scratches(O, m, rng, Fp, 0.0, 16.0, size=1.2)
        M.ivy_x(O, m, rng, -110, BY0, sx * GX, M.H, -sx, n=5)
    M.grid(W, m, rng, -250.0, -260.0, 250.0, 280.0, 16.0,
           clear=[(-SX - 4, BY0 - 1, SX + 4, FY + 4), (-GX - 4, -116, GX + 4, BY0)], seed=41, outer=True)
    W.build()
    O.build()

    # ---------------------------------------------------------------- the camp
    C = Batch("mc_camp")
    # campfire: stone ring, logs, ash, embers; log benches in a ring
    for k in range(10):
        a = 2 * math.pi * k / 10
        C.box((math.cos(a) * 2.0, 2.0 + math.sin(a) * 2.0, 0.35), (1.0, 0.8, 0.7), m["rock"], yaw=math.degrees(a))
    C.cone((0, 2.0, 0.0), 1.7, 1.5, 0.15, m["ash"], sides=12)
    for k in range(4):
        C.box((0, 2.0, 0.55), (3.2, 0.5, 0.5), m["log2"], yaw=k * 45 + 10)
    for (a, ln) in ((90, 7.0), (210, 6.5), (330, 6.5), (150, 5.0), (30, 5.0)):
        rr = math.radians(a)
        C.box((math.cos(rr) * 7.5, 2.0 + math.sin(rr) * 7.5, 0.55), (ln, 1.1, 1.1), m["log1"], yaw=a + 90)
    # huts
    for (x, y, yaw) in ((-30, -24, 0), (30, -24, 0), (-34, 24, -90), (34, 24, 90)):
        _hut(C, m, rng, x, y, yaw)
    # garden: soil rows with crops, a little fence
    for k in range(5):
        y = -2.0 + k * 3.2
        C.box((41, y, 0.3), (16, 1.6, 0.6), m["soil"])
        for j in range(9):
            x = 34 + j * 1.75
            kind = (k + j) % 3
            if kind == 0:
                C.box((x, y, 1.0), (0.8, 0.8, 0.9), m["leaf2"], yaw=rng.uniform(0, 45))
            elif kind == 1:
                C.box((x, y, 0.85), (0.3, 0.3, 0.7), m["leaf3"])
                C.box((x, y, 0.62), (0.35, 0.35, 0.25), m["carrot"])
            else:
                C.box((x, y, 1.2), (0.12, 0.12, 1.6), m["wood"])
                C.box((x, y, 1.3), (0.9, 0.9, 1.1), m["leaf1"])
                C.box((x + 0.3, y + 0.3, 1.0), (0.32, 0.32, 0.32), m["tomato"])
    for (x0, y0, x1, y1) in ((32.5, -4, 49.5, -4), (32.5, 14, 49.5, 14), (32.5, -4, 32.5, 14)):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) / 2) + 1
        for k in range(n):
            t = k / max(1, n - 1)
            C.box((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 0.8), (0.25, 0.25, 1.6), m["wood"])
        C.box(((x0 + x1) / 2, (y0 + y1) / 2, 1.3), (abs(x1 - x0) + 0.3, abs(y1 - y0) + 0.3, 0.2), m["wood"])
    # lookout tower
    tx, ty = -44.0, -28.0
    for (dx, dy) in ((-2.5, -2.5), (2.5, -2.5), (2.5, 2.5), (-2.5, 2.5)):
        C.box((tx + dx, ty + dy, 8.0), (0.7, 0.7, 16.0), m["log1"])
    for z in (5.0, 10.0):
        for (dx, dy, sx_, sy_) in ((0, -2.5, 5.6, 0.4), (0, 2.5, 5.6, 0.4)):
            C.box((tx + dx, ty + dy, z), (sx_, sy_, 0.4), m["log2"])
    C.box((tx, ty, 14.2), (6.6, 6.6, 0.5), m["wood"])                                  # platform
    for (dx, dy, sx_, sy_) in ((0, -3.2, 6.6, 0.3), (0, 3.2, 6.6, 0.3), (-3.2, 0, 0.3, 6.6), (3.2, 0, 0.3, 6.6)):
        C.box((tx + dx, ty + dy, 15.5), (sx_, sy_, 0.3), m["log2"])
    C.cone((tx, ty, 18.0), 4.8, 0.1, 3.0, m["thatch"], sides=4, rot=math.radians(45))
    for (dx, dy) in ((-3, -3), (3, -3), (3, 3), (-3, 3)):
        C.box((tx + dx, ty + dy, 16.6), (0.3, 0.3, 2.6), m["log1"])
    for k in range(14):                                                                # ladder
        C.box((tx + 3.3, ty + 0.0, 0.6 + k * 1.0), (0.2, 1.6, 0.18), m["wood"])
    for e in (-0.8, 0.8):
        C.box((tx + 3.3, ty + e, 7.2), (0.2, 0.2, 14.4), m["wood"])
    # long table with benches, bowls and a pot
    C.box((-22, 8, 2.0), (10, 3, 0.35), m["wood"])
    for (dx, dy) in ((-4.5, -1.2), (4.5, -1.2), (-4.5, 1.2), (4.5, 1.2)):
        C.box((-22 + dx, 8 + dy, 1.0), (0.35, 0.35, 2.0), m["log2"])
    for e in (-2.6, 2.6):
        C.box((-22, 8 + e, 1.0), (10, 0.9, 0.3), m["wood"])
        for dx in (-4.2, 4.2):
            C.box((-22 + dx, 8 + e, 0.5), (0.3, 0.6, 1.0), m["log2"])
    for k in range(5):
        C.cone((-25.5 + k * 1.8, 8 + (0.6 if k % 2 else -0.6), 2.2), 0.45, 0.3, 0.35, m["log1"], sides=8)
    C.cone((-18.5, 8, 2.2), 0.8, 0.7, 1.0, m["iron"], sides=10)
    # the map board: maze lines drawn in chalk
    bx, by = 15.0, -10.0
    C.box((bx, by, 4.2), (7.0, 0.3, 4.6), m["board"])
    C.box((bx, by + 0.17, 6.55), (7.4, 0.35, 0.3), m["wood"])
    C.box((bx, by + 0.17, 1.85), (7.4, 0.35, 0.3), m["wood"])
    for e in (-3.2, 3.2):
        C.box((bx + e, by, 3.0), (0.35, 0.35, 6.0), m["log2"])
    r2 = __import__("random").Random(9)
    for _ in range(26):                                                                # chalk maze lines
        horiz = r2.random() < 0.5
        x, z = bx + r2.uniform(-3.0, 3.0), r2.uniform(2.3, 6.1)
        ln = r2.uniform(0.6, 2.2)
        C.box((max(bx - 3.1, min(bx + 3.1, x)), by + 0.17, z), (ln, 0.04, 0.09) if horiz else (0.09, 0.04, ln * 0.6),
              m["chalk"])
    C.box((bx + 2.4, by + 0.18, 5.6), (0.5, 0.04, 0.5), m["tomato"])                   # a red X
    # barrels, crates, firewood, sacks
    for (x, y) in ((-14, -14), (-12.4, -15.2), (-13.2, -12.4), (22, 14), (23.6, 15.0)):
        C.cone((x, y, 0), 0.85, 0.85, 2.2, m["log1"], sides=12)
        C.cone((x, y, 0.5), 0.9, 0.9, 0.2, m["iron"], sides=12)
        C.cone((x, y, 1.6), 0.9, 0.9, 0.2, m["iron"], sides=12)
    for (x, y, sz, yw) in ((-36, -14, 2.0, 10), (-34, -14.5, 1.6, 30), (-35, -14, 1.4, 0), (40, -14, 2.0, 0),
                           (42, -13, 1.5, 20), (-8, 18, 1.6, 15)):
        C.box((x, y, sz / 2 + (1.6 if (x, y) == (-35, -14) else 0)), (sz, sz, sz), m["wood"], yaw=yw)
    for k in range(4):                                                                 # firewood stack
        for j in range(5 - k):
            C.box((-8 + j * 0.9 + k * 0.45, -16, 0.4 + k * 0.75), (0.8, 3.0, 0.75), m["log2" if (j + k) % 2 else "log1"])
    # clothesline between two poles with shirts
    for x in (-50, -38):
        C.box((x, 42, 3.5), (0.35, 0.35, 7.0), m["log2"])
    C.box((-44, 42, 6.6), (12, 0.08, 0.08), m["chalk"])
    for k, cm in enumerate((m["cloth1"], m["cloth2"], m["cloth3"], m["cloth1"])):
        C.box((-48.5 + k * 3.0, 42, 5.6), (2.2, 0.12, 2.0), cm)
    # torches on poles around the fire and the paths
    torch_pts = [(-12, -8), (12, -8), (-12, 13), (12, 13), (-5, -32), (5, -32), (-42, 4), (42, 4)]
    for (x, y) in torch_pts:
        C.box((x, y, 2.5), (0.3, 0.3, 5.0), m["log2"])
        C.cone((x, y, 5.0), 0.35, 0.5, 0.6, m["iron"], sides=6)
    # ---- more life so no corner of the camp is empty
    canvas, canvas2 = mat("mc_canvas", "#d8cba8", 0.9), mat("mc_canvas2", "#8f9a6e", 0.9)
    for (x, y, yaw, cm) in ((-48, 30, 90, canvas), (-48, 44, 90, canvas2), (-46, 58, 80, canvas), (-36, 66, 0, canvas2),
                            (48, 62, -90, canvas), (12, 66, 0, canvas2)):
        C.cone((x, y, 0), 3.6, 0.15, 4.2, cm, sides=4, rot=math.radians(yaw + 45))      # canvas tents
        C.box((x + 2.2 * math.cos(math.radians(yaw)), y + 2.2 * math.sin(math.radians(yaw)), 0.9), (0.2, 0.2, 1.8), m["wood"])
        C.box((x, y, 0.25), (2.0, 0.9, 0.4), m["cloth2"], yaw=yaw)                        # bedroll
    # animal pen with hay
    px, py = -26.0, 52.0
    for k in range(9):
        for (ax, ay, bx, by) in ((px - 8, py - 6, px + 8, py - 6), (px - 8, py + 6, px + 8, py + 6),
                                 (px - 8, py - 6, px - 8, py + 6), (px + 8, py - 6, px + 8, py + 6)):
            t = k / 8
            C.box((ax + (bx - ax) * t, ay + (by - ay) * t, 0.9), (0.3, 0.3, 1.8), m["log2"])
    for (ax, ay, sx_, sy_) in ((px, py - 6, 16.3, 0.2), (px, py + 6, 16.3, 0.2), (px - 8, py, 0.2, 12.3), (px + 8, py, 0.2, 12.3)):
        for z in (0.8, 1.5):
            C.box((ax, ay, z), (sx_, sy_, 0.2), m["wood"])
    hay = mat("mc_hay", "#d9b65c", 0.95)
    for (x, y) in ((px - 4, py - 2), (px - 2, py - 2.5), (px + 3, py + 3), (-13, 40), (-12.5, 42.3), (-12.8, 41.2)):
        C.box((x, y, 0.7 if (x, y) != (-12.8, 41.2) else 2.1), (2.0, 1.4, 1.4), hay, yaw=10)
    C.box((px + 4, py - 3, 0.5), (3.0, 1.0, 0.9), m["log1"])                             # trough
    C.box((px + 4, py - 3, 0.95), (2.6, 0.7, 0.1), m["puddle"])
    # workshop: sawhorses, plank stacks, a half-built wall of planks
    wx, wy = 20.0, 32.0
    C.box((wx, wy - 3, 3.0), (8, 6, 0.3), m["thatch2"])                                 # lean-to roof
    for (dx, dy) in ((-3.8, -5.8), (3.8, -5.8), (-3.8, -0.2), (3.8, -0.2)):
        C.box((wx + dx, wy + dy, 1.5 if dy > -1 else 1.6), (0.35, 0.35, 3.0), m["log2"])
    for k in range(6):
        C.box((wx - 1.5, wy - 3.5, 0.2 + k * 0.32), (5.0, 1.2, 0.28), m["wood" if k % 2 else "log1"], yaw=4 * (k % 3))
    for dx in (1.5, 4.0):
        C.box((wx + dx, wy + 2.5, 1.0), (0.25, 2.2, 0.25), m["log2"])
    C.box((wx + 2.75, wy + 2.5, 1.2), (3.2, 0.3, 0.3), m["log1"])
    # a handcart, a well, water barrels, a weapon-less tool rack, benches
    cx_, cy_ = 44.0, 38.0
    C.box((cx_, cy_, 1.3), (4.0, 2.4, 0.3), m["wood"])
    for e in (-1.2, 1.2):
        C.box((cx_, cy_ + e, 1.8), (4.0, 0.2, 0.8), m["log1"])
    for e in (-1.4, 1.4):
        C.cone((cx_ - 0.8, cy_ + e, 0.0), 0.9, 0.9, 0.2, m["log2"], sides=10)
    C.box((cx_ + 3.2, cy_, 1.3), (2.8, 0.2, 0.2), m["wood"], yaw=8)
    wlx, wly = 46.0, -28.0
    C.cone((wlx, wly, 0), 2.0, 2.0, 1.6, m["rock1"], sides=10)
    C.cone((wlx, wly, 1.6), 1.6, 1.6, 0.05, m["puddle"], sides=10)
    for e in (-1.8, 1.8):
        C.box((wlx + e, wly, 3.0), (0.3, 0.3, 3.0), m["log2"])
    C.box((wlx, wly, 4.6), (4.2, 0.3, 0.3), m["log1"])
    C.cone((wlx, wly, 3.6), 0.4, 0.4, 0.6, m["log1"], sides=8)
    for (x, y) in ((-20, 30), (14, 18), (-16, -22), (24, -10)):
        C.box((x, y, 0.55), (4.5, 1.0, 1.0), m["log1"], yaw=rng.uniform(0, 90))         # log seats
    for (x, y, s_) in ((-54, 70, 2.2), (54, 72, 2.0), (-54, 14, 1.4), (54, 16, 1.3), (-28, 72, 1.5), (30, 74, 1.6),
                       (-54, -34, 1.5), (0, 72, 1.4), (-38, 20, 1.2), (38, -36, 1.3)):
        K._round_tree(C, x, y, s_, mat("mc_oak", "#3f8f36", 0.85), mat("mc_oak_trunk", "#6b4426", 0.85), rng)
    for _ in range(40):                                                                # bushes everywhere along edges
        x, y = rng.uniform(-55, 55), rng.uniform(-36, 75)
        if abs(x) < 50 and -36 < y < 70 and rng.random() < 0.7:
            continue
        for _k in range(rng.randint(3, 5)):
            sz = rng.uniform(1.0, 2.0)
            C.box((x + rng.uniform(-1, 1), y + rng.uniform(-1, 1), sz * 0.45), (sz, sz, sz * 0.9),
                  rng.choice((m["leaf1"], m["leaf2"], m["leaf3"])), yaw=rng.uniform(0, 45))
    # big oaks
    leaf, trunk = mat("mc_oak", "#3f8f36", 0.85), mat("mc_oak_trunk", "#6b4426", 0.85)
    for (x, y, s) in ((-46, 60, 2.6), (47, 58, 2.4), (-20, 50, 1.6), (24, 46, 1.7), (50, -32, 1.8)):
        K._round_tree(C, x, y, s, leaf, trunk, rng)
    C.build()
    # fire + torch flames (emissive) with lights at dusk / night
    Fl = Batch("mc_flames")
    fire = emit_mat("mc_fire", "#ff9a2e", 6.0)
    fire2 = emit_mat("mc_fire2", "#ffd36a", 8.0)
    Fl.cone((0, 2.0, 0.6), 1.2, 0.0, 2.6, fire, sides=7)
    Fl.cone((0.4, 2.3, 0.6), 0.7, 0.0, 1.9, fire2, sides=6, rot=0.4)
    Fl.cone((-0.5, 1.7, 0.6), 0.6, 0.0, 1.6, fire2, sides=6, rot=1.1)
    for (x, y) in torch_pts:
        Fl.cone((x, y, 5.5), 0.35, 0.0, 1.0, fire, sides=6)
    Fl.build(shadows=False)
    try:
        import bpy
        lights = [((0, 2.0, 3.0), 900.0 if (night or dusk) else 250.0)]
        if night or dusk:
            lights += [((x, y, 5.8), 180.0) for (x, y) in torch_pts]
        for (p, e) in lights:
            Lt = bpy.data.lights.new("mc_fire", "POINT")
            Lt.energy, Lt.color, Lt.shadow_soft_size = e, (1.0, 0.62, 0.28), 1.0
            ob = bpy.data.objects.new("mc_fire", Lt)
            bpy.context.scene.collection.objects.link(ob)
            ob.location = p
    except Exception:
        pass
    pts = [(sx * (GX + 1.75), BY1 + 2.6, 9.0, 0, 1) for sx in (-1, 1)]
    pts += [(sx * GX, y, 8.0, -sx, 0) for sx in (-1, 1) for y in (-60, -90)]
    M.lanterns(pts, night or dusk, energy=300.0)
    if night:
        M.fill_lights([(-8, 16, 9, 380), (8, 16, 9, 380), (0, 6, 10, 200)])
    S.ground_fog("mc_fog", lk, "#30455a" if night else ("#c9a98f" if dusk else "#e3ecee"),
                 strength=0.9 if (night or dusk) else 0.45)
