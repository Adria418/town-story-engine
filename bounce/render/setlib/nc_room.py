"""nc_room: Milo's bedroom inside his log cabin (NO COUNTDOWN, 2026-12-27; metadata in nc_room.json). A closed room
built properly on every side (log walls, plank floor, beamed ceiling), so the camera always stays inside.

Room x -10..10, y -9..9 (the camera side is +y), ceiling 10. Milo's BED along the back wall: centre (0, -6.6), long
along x, pillow at the -x end, mattress top z 1.6. Window on the back wall over the bed (frosty, moonlit snow and
pines outside), nightstand with a cold lantern at (-4.2, -7.2), toy chest at (4.4, -7.2), shelves of jars and books on
the left wall, a little iron stove with a dim glow in the right-back corner, rug, chair with clothes, boots, coat pegs,
a wall clock stopped, drawings pinned up, icicles outside the window. Open floor in front of the bed: y -4..6.
"""
import importlib.util
import math
import os

import bpy

import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane, point

_d = os.path.dirname(__file__)
_spec = importlib.util.spec_from_file_location("qs_mats_ncr", os.path.join(_d, "quiet_street.py"))
QS = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(QS)
_spec = importlib.util.spec_from_file_location("lt_kit_ncr", os.path.join(_d, "laugh_town.py"))
LT = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(LT)

X0, X1, Y0, Y1, H = -11.0, 11.0, -9.0, 17.0, 10.0


def log_wall(B, M, axis, c, a0, a1, holes=()):
    """a wall of stacked round-ish logs (boxes with a rounded cap) along x (axis 'x', at y=c) or y (axis 'y', at x=c);
    holes = [(u0, u1, z0, z1)] left open (windows/doors)."""
    n = 14
    hz = H / n
    for i in range(n):
        z = (i + 0.5) * hz
        segs = [(a0, a1)]
        for (u0, u1, z0, z1) in holes:
            if z0 < z < z1:
                segs = [s for (p, q) in segs for s in ((p, min(q, u0)), (max(p, u1), q)) if s[1] - s[0] > 0.05]
        for (p, q) in segs:
            L, m = q - p, (p + q) / 2
            mk = M["log" if i % 2 else "log2"]
            if axis == "x":
                B.box((m, c, z), (L, 0.7, hz * 0.96), mk)
                B.box((m, c + (0.36 if c < 0 else -0.36), z), (L, 0.1, hz * 0.6), mk)   # the round of the log
            else:
                B.box((c, m, z), (0.7, L, hz * 0.96), mk)
                B.box((c + (0.36 if c < 0 else -0.36), m, z), (0.1, L, hz * 0.6), mk)
        for (p, q) in segs:                                                   # chinking between logs
            m = (p + q) / 2
            if axis == "x":
                B.box((m, c + (0.3 if c < 0 else -0.3), (i + 1) * hz), (q - p, 0.08, 0.07), M["chink"])
            else:
                B.box((c + (0.3 if c < 0 else -0.3), m, (i + 1) * hz), (0.08, q - p, 0.07), M["chink"])


def build(rng, lk):
    M = dict(
        log=QS.wood_mat("ncr_log", "#7a5434", "#9a6c44", scale=2.0, rough=0.85),
        log2=QS.wood_mat("ncr_log2", "#6a482c", "#86603c", scale=2.0, rough=0.88),
        chink=_noise_mat("ncr_chink", "#c8b8a0", "#e0d4c0", scale=300, rough=0.95, bump=0.4),
        plank=QS.wood_mat("ncr_plank", "#8a6440", "#a87c52", rough=0.7),
        plank2=QS.wood_mat("ncr_plank2", "#74522f", "#906844", rough=0.75),
        beam=QS.wood_mat("ncr_beam", "#5a3e26", "#74502f", scale=2.0, rough=0.8),
        quilt=_noise_mat("ncr_quilt", "#3a6aa8", "#e8d8b0", scale=40, rough=0.95, bump=0.4),
        quilt2=_noise_mat("ncr_quilt2", "#a83a4a", "#f0d8a0", scale=40, rough=0.95, bump=0.4),
        sheet=LT.fabric_mat("ncr_sheet", "#efe8da"), pillow=LT.fabric_mat("ncr_pillow", "#f6f1e6"),
        rug=_noise_mat("ncr_rug", "#8a3a2a", "#c86a3a", scale=60, rough=1.0, bump=0.5),
        rug2=_noise_mat("ncr_rug2", "#e0b050", "#f0d080", scale=80, rough=1.0, bump=0.4),
        iron=_noise_mat("ncr_iron", "#1c1e22", "#30333a", scale=500, rough=0.45, speck="#5a3a28", bump=0.3),
        glow=emit_mat("ncr_glow", "#ff7a2a", 4.0), ember=emit_mat("ncr_ember", "#ff4a1a", 2.0),
        glass=mat("ncr_glass", "#9fc4e8", 0.05, emit=0.25, spec=1.0), frost=emit_mat("ncr_frost", "#dfeeff", 0.5, alpha=0.5),
        night=emit_mat("ncr_night", "#1a2a48", 0.6), snow=emit_mat("ncr_snow", "#b8c8e8", 0.9),
        pine=emit_mat("ncr_pine", "#0e2236", 0.3), moon=emit_mat("ncr_moon", "#e8f0ff", 4.0),
        paper=mat("ncr_paper", "#f4efe4", 0.8), red=mat("ncr_red", "#d6342c", 0.5), blue=mat("ncr_blue", "#2f6fd1", 0.5),
        yellow=mat("ncr_yellow", "#f2c23a", 0.5), green=mat("ncr_green", "#3a9a4a", 0.5),
        jar=mat("ncr_jar", "#d9a441", 0.2, spec=0.8), jar2=mat("ncr_jar2", "#6aa85a", 0.2, spec=0.8),
        book=mat("ncr_book", "#6a2a3a", 0.7), book2=mat("ncr_book2", "#2a4a6a", 0.7), book3=mat("ncr_book3", "#4a6a2a", 0.7),
        coat=LT.fabric_mat("ncr_coat", "#7a2e2e"), coat2=LT.fabric_mat("ncr_coat2", "#2e3e6a"),
        leather=mat("ncr_leather", "#4a2e1e", 0.6), brass=mat("ncr_brass", "#c9a24a", 0.3, spec=0.8),
        stone=_noise_mat("ncr_stone", "#7d7b76", "#9c9993", scale=200, rough=0.92, bump=0.8),
        icicle=mat("ncr_icicle", "#d8eef8", 0.06, spec=1.0, emit=0.15),
    )
    B = Batch("ncr_main")
    # floor, walls (window over the bed in the back wall, a small window on the left wall), ceiling
    for k in range(20):
        x = X0 + (k + 0.5) * (X1 - X0) / 20
        B.box((x, (Y0 + Y1) / 2, -0.05), ((X1 - X0) / 20 - 0.04, Y1 - Y0, 0.12), M["plank" if k % 2 else "plank2"])
    WIN = (-2.2, 2.2, 3.6, 7.4)
    log_wall(B, M, "x", Y0, X0 - 0.35, X1 + 0.35, holes=[WIN])                                       # back
    log_wall(B, M, "x", Y1, X0 - 0.35, X1 + 0.35)                                                     # front (behind the camera)
    log_wall(B, M, "y", X0, Y0, Y1, holes=[(-1.0, 2.0, 4.0, 6.6)])                                   # left
    log_wall(B, M, "y", X1, Y0, Y1)                                                                   # right
    B.box((0, (Y0 + Y1) / 2, H + 0.2), (X1 - X0 + 1, Y1 - Y0 + 1, 0.4), M["plank2"])                             # ceiling boards
    for k in range(9):                                                                                # ceiling beams
        y = Y0 + 1.5 + k * 3.0
        B.box((0, y, H - 0.35), (X1 - X0, 0.6, 0.7), M["beam"])
    B.box((0, (Y0 + Y1) / 2, H - 0.9), (X1 - X0, 0.5, 0.5), M["beam"])
    for sx in (-1, 1):                                                                                # corner posts
        for yy in (Y0 + 0.4, Y1 - 0.4):
            B.box((sx * (X1 - 0.4), yy, H / 2), (0.8, 0.8, H), M["beam"])
    # the back window: frame, cross bars, frost, and the moonlit night outside (snowy hills, pines, moon)
    x0, x1, z0, z1 = WIN
    for (cx, cz, w, h) in ((0, z0 - 0.15, x1 - x0 + 0.8, 0.3), (0, z1 + 0.15, x1 - x0 + 0.8, 0.3),
                           (x0 - 0.15, (z0 + z1) / 2, 0.3, z1 - z0 + 0.6), (x1 + 0.15, (z0 + z1) / 2, 0.3, z1 - z0 + 0.6),
                           (0, (z0 + z1) / 2, 0.14, z1 - z0), (0, (z0 + z1) / 2, x1 - x0, 0.14)):
        B.box((cx, Y0 + 0.25, cz), (w, 0.3, h), M["beam"])
    B.box((0, Y0 + 0.45, z0 - 0.4), (x1 - x0 + 1.2, 0.7, 0.18), M["plank"])                          # sill
    B.box((0, Y0 + 0.1, (z0 + z1) / 2), (x1 - x0, 0.04, z1 - z0), M["glass"])
    for k in range(8):                                                                                # frost in the corners
        B.sphere((x0 + 0.3 + (k % 2) * (x1 - x0 - 0.6), Y0 + 0.14, z0 + 0.3 + (k // 2 % 2) * (z1 - z0 - 0.6)), 0.35,
                 M["frost"], seg=6, rings=4, scale=(1.4, 0.1, 1.0))
    B.box((0, Y0 - 6, 3.0), (30, 0.2, 14), M["night"])                                              # outside: sky
    B.sphere((0, Y0 - 5.5, 0.0), 6.0, M["snow"], seg=12, rings=6, scale=(3.0, 0.4, 0.7))             # snowy ground
    for k in range(7):
        px = -6 + k * 2.0
        B.cone((px, Y0 - 5.0, 2.5), 0.9, 0.0, 3.0 + (k % 3), M["pine"], sides=6)
    B.sphere((1.6, Y0 - 5.6, 6.6), 0.7, M["moon"], seg=10, rings=6)
    for k in range(9):                                                                                # icicles outside
        B.cone((x0 + 0.2 + k * 0.5, Y0 - 0.25, z1 + 0.3), 0.07, 0.0, -0.4 - (k % 3) * 0.25, M["icicle"], sides=5)
    # MILO'S BED along the back wall (pillow at -x)
    bx, by = 0.0, -6.6
    B.box((bx, by, 0.6), (6.4, 3.0, 0.5), M["beam"])                                                 # frame
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box((bx + sx * 3.05, by + sy * 1.35, 0.45), (0.35, 0.35, 0.9), M["beam"])
    B.box((bx - 3.25, by, 1.6), (0.35, 3.0, 2.6), M["beam"])                                         # headboard
    B.box((bx - 3.25, by, 2.95), (0.45, 3.2, 0.2), M["plank"])
    B.box((bx + 3.25, by, 1.2), (0.3, 3.0, 1.6), M["beam"])                                          # footboard
    B.box((bx, by, 1.05), (6.0, 2.8, 0.45), M["sheet"])                                              # mattress
    B.box((bx + 0.8, by, 1.35), (4.4, 2.9, 0.22), M["quilt"])                                        # quilt
    B.box((bx + 0.8, by + 1.42, 1.0), (4.4, 0.08, 0.6), M["quilt"])                                  # quilt hanging down
    B.box((bx - 2.2, by, 1.45), (1.2, 2.0, 0.45), M["pillow"])
    B.box((bx + 2.6, by + 0.4, 1.55), (0.9, 0.9, 0.5), M["quilt2"])                                  # folded blanket
    # nightstand + cold lantern + book + cup;  toy chest with a ball and a toy rocket
    nx, ny = -4.6, -7.2
    B.box((nx, ny, 1.0), (1.6, 1.4, 2.0), M["plank2"])
    B.box((nx, ny + 0.72, 1.3), (1.2, 0.05, 0.5), M["plank"])
    B.sphere((nx, ny + 0.76, 1.3), 0.08, M["brass"], seg=6, rings=4)
    B.box((nx - 0.3, ny, 2.25), (0.6, 0.6, 0.6), M["glass"])
    B.sphere((nx - 0.3, ny, 2.25), 0.16, M["glow"], seg=6, rings=4)
    B.box((nx - 0.3, ny, 2.62), (0.7, 0.7, 0.1), M["iron"])
    B.box((nx + 0.4, ny + 0.1, 2.06), (0.6, 0.45, 0.12), M["book"])
    B.cone((nx + 0.45, ny - 0.3, 2.0), 0.18, 0.2, 0.35, M["blue"], sides=10)
    tx, ty = 4.6, -7.4
    B.box((tx, ty, 0.8), (2.6, 1.4, 1.6), M["red"])
    B.box((tx, ty, 1.65), (2.7, 1.5, 0.12), M["plank"])
    B.sphere((tx - 0.6, ty + 0.1, 2.05), 0.35, M["yellow"], seg=10, rings=6)
    B.cone((tx + 0.5, ty, 1.72), 0.18, 0.0, 1.0, M["blue"], sides=8)
    B.cone((tx + 0.5, ty, 1.72), 0.32, 0.0, 0.25, M["red"], sides=4)
    # left wall: shelves of jars and books, the little window, a coat on a peg; drawings pinned up
    for z in (3.2, 4.6, 6.0) if False else (3.0, 4.4):
        B.box((X0 + 0.8, -5.0, z), (0.9, 4.0, 0.14), M["plank"])
        for k in range(6):
            yy = -6.6 + k * 0.6
            if k % 2:
                B.cone((X0 + 0.8, yy, z + 0.07), 0.2, 0.2, 0.5, M["jar" if k % 4 == 1 else "jar2"], sides=8)
            else:
                B.box((X0 + 0.8, yy, z + 0.4), (0.5, 0.18, 0.7), M[("book", "book2", "book3")[k % 3]])
    for (yy, zz, m) in ((4.0, 3.2, "coat"), (5.4, 3.0, "coat2")):
        B.box((X0 + 0.5, yy, 5.0), (0.4, 0.15, 0.15), M["beam"])
        B.box((X0 + 0.6, yy, zz + 0.5), (0.5, 1.2, 2.6), M[m])
    for k, (yy, zz) in enumerate(((-2.6, 6.8), (-1.2, 7.3), (0.6, 7.0))):
        B.box((X0 + 0.4, yy, zz), (0.04, 1.1, 0.9), M["paper"])
        B.box((X0 + 0.43, yy, zz), (0.04, 0.6, 0.4), M[("red", "blue", "green")[k]])
    # right-back corner: small iron stove with a dim ember glow, stovepipe up through the ceiling, firewood
    sx_, sy_ = 7.6, -6.6
    B.box((sx_, sy_, 1.2), (2.0, 1.8, 2.0), M["iron"])
    B.box((sx_, sy_ + 0.92, 1.0), (1.0, 0.05, 0.6), M["ember"])
    B.cone((sx_, sy_, 2.2), 0.3, 0.3, H - 2.2, M["iron"], sides=10)
    B.box((sx_, sy_, 0.1), (2.8, 2.6, 0.2), M["stone"])
    for k in range(6):
        B.cone((sx_ - 1.8 - (k % 3) * 0.5, sy_ + 2.2, 0.25 + (k // 3) * 0.45), 0.22, 0.22, 1.4, M["log2"], sides=8)
    # rug, a chair with clothes over it, boots, a wall clock (stopped) on the right wall
    B.box((0.5, -1.5, 0.04), (7.0, 4.6, 0.04), M["rug"])
    B.box((0.5, -1.5, 0.06), (5.6, 3.4, 0.04), M["rug2"])
    cx, cy = 6.4, -1.0
    B.box((cx, cy, 1.4), (1.6, 1.6, 0.18), M["plank"])
    for ax in (-1, 1):
        for ay in (-1, 1):
            B.box((cx + ax * 0.65, cy + ay * 0.65, 0.7), (0.16, 0.16, 1.4), M["beam"])
    B.box((cx + 0.7, cy, 2.4), (0.16, 1.6, 2.0), M["beam"])
    B.box((cx, cy, 1.6), (1.4, 1.7, 0.2), M["coat2"])
    for k in range(2):
        B.box((-6.0 + k * 0.7, 1.5, 0.45), (0.5, 1.0, 0.9), M["leather"])
    B.cone((X1 - 0.45, -2.0, 6.8), 0.9, 0.9, 0.2, M["beam"], sides=20)
    B.cone((X1 - 0.5, -2.0, 6.9), 0.75, 0.75, 0.12, M["paper"], sides=20)
    B.box((X1 - 0.58, -2.0, 7.25), (0.04, 0.06, 0.6), M["iron"])
    # more life: curtains, a candle on the sill, picture frames, a hanging plant, a ceiling lantern, slippers,
    # a toy noob doll on the shelf, a calendar with crossed-off days, quilt patches, cobweb-free cosy corners
    for sx in (-1, 1):
        for k in range(4):
            B.box((sx * (x1 + 0.7 + k * 0.18), Y0 + 0.75, (z0 + z1) / 2 + 0.2), (0.22, 0.12, z1 - z0 + 1.4),
                  M["red" if k % 2 else "coat"])
    B.box((0, Y0 + 0.75, z1 + 0.95), (x1 - x0 + 2.6, 0.14, 0.12), M["brass"])
    B.cone((1.4, Y0 + 0.55, z0 - 0.3), 0.14, 0.14, 0.5, M["paper"], sides=8)
    B.sphere((1.4, Y0 + 0.55, z0 + 0.32), 0.08, M["glow"], seg=6, rings=4)
    for (x, z, w, h, c) in ((-6.5, 6.4, 1.6, 1.2, "green"), (-4.0, 7.0, 1.0, 1.3, "blue"), (5.5, 6.6, 1.8, 1.2, "yellow")):
        B.box((x, Y0 + 0.4, z), (w + 0.25, 0.1, h + 0.25), M["beam"])
        B.box((x, Y0 + 0.46, z), (w, 0.06, h), M["paper"])
        B.box((x, Y0 + 0.5, z - 0.1), (w * 0.55, 0.04, h * 0.45), M[c])
        B.sphere((x + w * 0.25, Y0 + 0.5, z + h * 0.25), 0.12, M["yellow"], seg=5, rings=3)
    px, py = -8.2, -2.0                                                                # hanging plant
    tube_ = lambda a, b, r, m: B.cone(a, r, r, b[2] - a[2], m, sides=5)
    tube_((px, py, H - 2.2), (px, py, H), 0.03, M["iron"])
    B.cone((px, py, H - 2.9), 0.35, 0.5, 0.7, M["leather"], sides=10)
    for k in range(9):
        a = 2 * math.pi * k / 9
        B.sphere((px + math.cos(a) * 0.45, py + math.sin(a) * 0.45, H - 2.3 - (k % 3) * 0.35), 0.22, M["green"], seg=5, rings=3)
    lx, ly = 0.0, 1.0                                                                  # ceiling lantern (unlit)
    B.cone((lx, ly, H - 1.4), 0.02, 0.02, 1.4, M["iron"], sides=4)
    B.box((lx, ly, H - 1.8), (0.6, 0.6, 0.8), M["glass"])
    B.cone((lx, ly, H - 1.4), 0.45, 0.0, 0.35, M["iron"], sides=4)
    for k in range(2):
        B.box((-1.8 + k * 0.6, -4.4, 0.18), (0.4, 0.9, 0.3), M["quilt2"])
    B.box((X0 + 0.8, -3.6, 4.85), (0.5, 0.8, 0.6), M["yellow"])                            # toy noob doll
    B.box((X0 + 0.8, -3.6, 5.45), (0.4, 0.4, 0.4), M["yellow"])
    B.box((X0 + 0.8, -3.6, 4.6), (0.5, 0.8, 0.12), M["blue"])
    B.box((X1 - 0.42, 2.0, 5.2), (0.05, 1.6, 2.0), M["paper"])                             # calendar, days crossed off
    for k in range(12):
        B.box((X1 - 0.46, 1.5 + (k % 4) * 0.33, 4.9 + (k // 4) * 0.4), (0.04, 0.22, 0.04), M["red"])
    B.box((X1 - 0.46, 2.0, 5.95), (0.04, 1.5, 0.3), M["red"])
    for k in range(8):                                                                 # quilt patches
        B.box((bx - 0.9 + (k % 4) * 1.05, by - 0.7 + (k // 4) * 1.4, 1.47), (0.85, 1.1, 0.03), M["quilt2" if k % 3 else "rug2"])
    # front half of the room (seen in turnarounds): table, bench, door, bookcase
    B.box((-6.5, 10.0, 1.8), (3.6, 2.2, 0.2), M["plank"])
    for ax in (-1, 1):
        for ay in (-1, 1):
            B.box((-6.5 + ax * 1.6, 10.0 + ay * 0.9, 0.9), (0.2, 0.2, 1.8), M["beam"])
    B.cone((-6.0, 10.0, 1.9), 0.5, 0.35, 0.35, M["stone"], sides=12)
    B.sphere((-7.2, 9.8, 2.1), 0.22, M["red"], seg=8, rings=5)
    B.box((-6.5, 12.0, 0.9), (3.4, 0.9, 0.2), M["plank2"])
    B.box((0.0, Y1 - 0.4, 3.6), (3.2, 0.3, 7.2), M["plank2"])                    # the cabin door
    B.box((1.1, Y1 - 0.6, 3.6), (0.2, 0.2, 0.2), M["brass"])
    B.box((7.8, 12.0, 3.5), (1.2, 4.0, 7.0), M["beam"])                          # bookcase
    for z in (1.2, 2.8, 4.4, 6.0):
        B.box((7.6, 12.0, z), (1.0, 3.8, 0.12), M["plank"])
        for k in range(6):
            B.box((7.6, 10.5 + k * 0.6, z + 0.45), (0.6, 0.22, 0.8), M[("book", "book2", "book3")[(k + int(z)) % 3]])
    B.box((0.0, 9.0, 0.04), (6.0, 4.0, 0.04), M["rug2"])
    B.build()
    for ob in bpy.data.objects:                                                     # the clock face looks out from the wall
        pass
    S.ground_fog("ncr_fog", lk, "#1a2238", strength=0.25, layers=((0.4, 0.06, 0.02),))
    point((0.0, -8.0, 6.0), "#9ab8ff", 700.0, 2.0)                                  # moonlight through the window
    point((sx_, sy_ + 1.6, 1.4), "#ff8a3a", 900.0, 0.6)                             # stove embers (warm)
    point((nx - 0.3, ny + 0.6, 2.3), "#ffb060", 350.0, 0.3)                         # the lantern
    point((0.0, 6.0, 8.0), "#ffd8b0", 700.0, 4.0)                                   # warm soft fill
    point((-6.0, 12.0, 6.0), "#a8b8ff", 300.0, 3.0)
    for ob in bpy.data.objects:
        if ob.type == "LIGHT" and ob.data.type == "POINT":
            ob.data.use_shadow = False
