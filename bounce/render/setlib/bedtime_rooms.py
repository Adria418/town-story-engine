"""bedtime_rooms: the inside places of BEDTIME (2026-12-24, saved set; metadata in bedtime_rooms.json). Realistic-texture
rooms like quiet_house (borrows its cutaway room builder), each room 28 x 20 studs, ceiling 13, far apart on one floor:

  * MILO'S BEDROOM around x 0: a big window in the back wall (x 2..12, sill z 3.5) looks out at the night town and the
    hill far away (stand the babysitter outside at about (7, -150) scale 6 to see her watching). Bed on the left with a
    noob-blue quilt, nightstand with an alarm clock at 7:59, glow stars on the ceiling, desk, toys, a BED BY 8 chart.
  * THE TV GUY'S LIVING ROOM around x 70: a big couch facing a boxy TV (screen glowing), coffee table with popcorn and
    soda, armchair, fireplace with a clock, bookshelf, lamp, plant, pictures, curtained window.
  * THE CLASSROOM around x 140 (morning): chalkboard with stars drawn on it, teacher's desk with an apple, 3 x 3 kids'
    desks, alphabet and planet posters, sunny windows, cubbies with backpacks, a globe, a wall clock.
  * THE TOWN HALL BASEMENT around x 210: old stone walls, wooden stairs coming down, one bare bulb, pipes, mountains of
    a hundred old folded blankets, dusty shelves, cobwebs, an open trunk with her 70-year-old babysitting list and the
    note "Back by bedtime. Love, Mom and Dad." pinned on top, and bundles of the Friday letters tied with string.
Every wall and the ceiling is a cutaway, so any camera angle works.
"""
import importlib.util
import math
import os

import sets_school as K
import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane, cutaway

_here = os.path.dirname(__file__)
_spec = importlib.util.spec_from_file_location("qs_mats_br", os.path.join(_here, "quiet_street.py"))
QS = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(QS)
_spec2 = importlib.util.spec_from_file_location("qh_br", os.path.join(_here, "quiet_house.py"))
QH = importlib.util.module_from_spec(_spec2)
_spec2.loader.exec_module(QH)

H = QH.H
BY, FY = -8.0, 12.0                    # back wall face, front wall face


def txt(body, loc, size, color, emit=0.0, face="+y"):
    rz = {"+y": 180, "-y": 0, "+x": 90, "-x": -90}[face]
    return K.text(body, loc, size, color, rot=(math.radians(90), 0, math.radians(rz)), emit=emit)


def wall_batch(name, wall, ox):
    """Things on a wall hide with it (cutaway)."""
    return (Batch(name), {"back": ((ox, BY, 0), (0, 1, 0)), "front": ((ox, FY, 0), (0, -1, 0)),
                          "left": ((ox - 14, 2, 0), (1, 0, 0)), "right": ((ox + 14, 2, 0), (-1, 0, 0))}[wall])


def finish(pair):
    B, (p, n) = pair
    if B.parts:
        cutaway(B.build(), p, n)


def frame_pic(B, x, y, z, w, h, inner, frame, face="+y"):
    if face == "+y":
        B.box((x, y, z), (w + 0.4, 0.12, h + 0.4), frame)
        B.box((x, y + 0.08, z), (w, 0.06, h), inner)
    else:
        sx = 1 if face == "+x" else -1
        B.box((x, y, z), (0.12, w + 0.4, h + 0.4), frame)
        B.box((x + sx * 0.08, y, z), (0.06, w, h), inner)


def clock_face(B, M, x, y, z, r, hh, mm, face="+y"):
    """A round wall clock reading hh:mm (face toward +y or +x / -x)."""
    n = 20
    for k in range(n):
        a = 2 * math.pi * k / n
        if face == "+y":
            B.box((x + math.cos(a) * r, y, z + math.sin(a) * r), (r * 0.36, 0.18, r * 0.36), M["dark"])
        else:
            B.box((x, y + math.cos(a) * r, z + math.sin(a) * r), (0.18, r * 0.36, r * 0.36), M["dark"])
    if face == "+y":
        B.cone((x, y - 0.05, z), r, r, 0.2, M["white"], sides=24, rot=0) if False else B.box((x, y + 0.02, z), (r * 1.7, 0.1, r * 1.7), M["white"])
    else:
        B.box((x, y, z), (0.1, r * 1.7, r * 1.7), M["white"])
    for (ang, ln, wd) in (((hh % 12 + mm / 60) * 30, r * 0.5, 0.14), (mm * 6, r * 0.8, 0.09)):
        a = math.radians(ang)
        for k in range(6):
            t = (k + 0.5) / 6 * ln
            if face == "+y":
                B.box((x + math.sin(a) * t, y + 0.12, z + math.cos(a) * t), (wd, 0.05, wd), M["dark"])
            else:
                sx = 1 if face == "+x" else -1
                B.box((x + sx * 0.12, y - sx * math.sin(a) * t, z + math.cos(a) * t), (0.05, wd, wd), M["dark"])


def mats():
    return dict(
        white=mat("br_white", "#f4f1ea", 0.5), dark=mat("br_dark", "#24262b", 0.5),
        trim=mat("br_trim", "#efece4", 0.55),
        wood=QS.wood_mat("br_wood", "#7a5032", "#9a6a44", scale=2.0, rough=0.5),
        wood_lt=QS.wood_mat("br_wood_lt", "#b08a5a", "#c8a06c", scale=2.0, rough=0.5),
        wood_dk=QS.wood_mat("br_wood_dk", "#4a3020", "#5e3e2a", scale=2.0, rough=0.6),
        metal=mat("br_metal", "#9aa0a8", 0.3), brass=mat("br_brass", "#c9a24a", 0.3, spec=0.8),
        glass=mat("br_glass", "#9fc3dd", 0.05, spec=0.9),
        sheet=mat("br_sheet", "#eeebe4", 0.9),
        red=mat("br_red", "#d9443a", 0.5), blue=mat("br_blue", "#3f7fd1", 0.5), yellow=mat("br_yellow", "#f2c94c", 0.5),
        green=mat("br_green", "#4fae5a", 0.5), pink=mat("br_pink", "#ef8fb8", 0.5), purple=mat("br_purple", "#8a5cc7", 0.5),
        orange=mat("br_orange", "#f08a3a", 0.5), cream=mat("br_cream", "#fbf3df", 0.7),
        paper=_noise_mat("br_paper", "#efe6cf", "#fbf6e6", scale=600, rough=0.9, bump=0.2),
        oldpaper=_noise_mat("br_oldpaper", "#d6c49a", "#e8dab4", scale=500, rough=0.95, speck="#a8905e", bump=0.3),
        plant=_noise_mat("br_plant", "#2f6a2a", "#55993f", scale=260, rough=0.8, speck="#1d3a18", bump=0.9, detail=8),
        pot=_noise_mat("br_pot", "#a8583a", "#c2704c", scale=300, rough=0.8, bump=0.3),
    )


def blanket_fabric(name, c):
    return QS.siding_mat(name, c, c, board=0.6) if False else _noise_mat(name, c, c, scale=1400, rough=0.95, bump=0.35, detail=3)


# ------------------------------------------------------------------ MILO'S BEDROOM (x 0)

def bedroom(M, rng, lk, ox=0.0):
    paper = _noise_mat("br_bed_paper", "#9fc6e8", "#b4d4ef", scale=140, rough=0.9, bump=0.2)
    WX0, WX1, WZ0, WZ1 = ox + 2.0, ox + 12.0, 3.5, 11.0
    QH._room("br_bed", ox - 14, ox + 14, BY, FY, paper, M["trim"], holes=[("back", WX0, WX1, WZ0, WZ1)])
    B = Batch("br_bedroom")
    floor = QS.wood_mat("br_bed_floor", "#6a4a30", "#8a6442", scale=1.0, rough=0.55)
    B.box((ox, 2, 0.02), (28, 20, 0.04), floor)
    B.box((ox + 1.0, 4.0, 0.06), (10.0, 7.0, 0.04), _noise_mat("br_rug_noob", "#e6b838", "#f2c94c", scale=900, rough=0.95, bump=0.4))
    B.box((ox + 1.0, 4.0, 0.07), (8.0, 5.0, 0.04), _noise_mat("br_rug_in", "#3f7fd1", "#4f8fe0", scale=900, rough=0.95, bump=0.4))
    cx = (WX0 + WX1) / 2
    # window: mullions, glass panes ajar, curtains with tiebacks, a window seat with a pillow and binoculars
    Wb = wall_batch("br_bed_win", "back", ox)
    W_ = Wb[0]
    W_.box((cx, BY + 0.1, (WZ0 + WZ1) / 2), (0.25, 0.3, WZ1 - WZ0), M["trim"])
    W_.box((cx, BY + 0.1, (WZ0 + WZ1) / 2 + 0.6), (WX1 - WX0, 0.3, 0.25), M["trim"])
    cur = _noise_mat("br_bed_cur", "#f2d27a", "#f8e2a0", scale=120, rough=0.95, bump=0.5, detail=5)
    for sx in (-1, 1):
        for k in range(5):
            W_.box((cx + sx * (5.6 + k * 0.35), BY + 0.6, 6.8), (0.45, 0.35 + 0.15 * (k % 2), 12.0), cur)
        W_.box((cx + sx * 5.9, BY + 0.9, 5.5), (2.0, 0.2, 0.3), M["red"])
    W_.box((cx, BY + 0.6, H - 0.6), (WX1 - WX0 + 6, 0.25, 0.25), M["dark"])
    for k in range(9):                                                                  # stars stuck on the glass
        W_.box((WX0 + 0.6 + k * 1.1, BY + 0.2, WZ1 - 0.6 - (k % 3) * 0.5), (0.25, 0.05, 0.25), M["yellow"])
    finish(Wb)
    B.box((cx, BY + 1.3, 1.75), (WX1 - WX0, 2.6, 3.5), M["wood"])                           # window seat
    B.box((cx, BY + 1.3, 3.6), (WX1 - WX0, 2.4, 0.4), _noise_mat("br_seat", "#d9443a", "#e65a50", scale=900, rough=0.95, bump=0.3))
    B.box((cx - 3.0, BY + 1.0, 4.4), (2.2, 1.0, 1.4), M["sheet"])
    for sx in (-0.3, 0.3):                                                               # binoculars
        B.cone((cx + 2.5 + sx, BY + 1.4, 3.8), 0.25, 0.25, 0.8, M["dark"], sides=10)
    # Milo's bed: frame, mattress, a blue-and-yellow noob quilt, pillow with a propeller-cap pattern, plush
    bx, by = ox - 8.0, BY + 5.0
    B.box((bx, by, 1.2), (6.4, 10.0, 1.4), M["wood"])
    B.box((bx, by, 2.2), (6.0, 9.6, 0.7), M["sheet"])
    for r in range(5):
        for c in range(3):
            B.box((bx - 2.0 + c * 2.0, by - 2.4 + r * 1.9 + 1.2, 2.68), (1.98, 1.88, 0.36), (M["blue"], M["yellow"], M["red"])[(r + c) % 3])
    B.box((bx + 3.15, by + 1.0, 1.9), (0.3, 7.0, 1.6), M["blue"])                         # quilt hangs over the side
    B.box((bx, by - 4.0, 3.0), (4.0, 1.6, 0.9), M["sheet"])
    for k in range(3):
        B.box((bx - 1.2 + k * 1.2, by - 3.3, 3.05), (0.5, 0.05, 0.5), M["red"])
    B.box((bx, BY + 0.2, 3.8), (6.6, 0.4, 5.2), M["wood"])                                # headboard
    B.box((bx, BY + 0.45, 6.5), (7.0, 0.6, 0.4), M["wood"])
    B.sphere((bx + 1.8, by - 3.0, 3.6), 0.6, _noise_mat("br_teddy", "#9a6a3a", "#b88a5a", scale=900, rough=1.0, bump=0.6), seg=8, rings=5)
    B.sphere((bx + 1.8, by - 3.0, 4.4), 0.42, _noise_mat("br_teddy2", "#9a6a3a", "#b88a5a", scale=900, rough=1.0, bump=0.6), seg=8, rings=5)
    for sx in (-1, 1):
        B.box((bx + sx * 3.0, by + 4.7, 0.9), (0.5, 0.5, 1.8), M["wood"])
    B.box((bx + 2.0, by + 6.0, 0.25), (1.4, 0.8, 0.5), M["blue"])                         # slippers
    B.box((bx + 3.6, by + 6.1, 0.25), (1.4, 0.8, 0.5), M["blue"])
    # nightstand: lamp, alarm clock at 7:59, a cup with a toothbrush, a glass of water, a book
    N = Batch("br_bed_ns")
    nx, ny = ox - 3.4, BY + 1.4
    N.box((nx, ny, 1.6), (2.4, 2.0, 3.2), M["wood"])
    N.box((nx, ny + 1.02, 2.3), (1.8, 0.05, 0.9), M["wood_dk"])
    N.box((nx, ny + 1.06, 2.3), (0.4, 0.08, 0.15), M["brass"])
    N.cone((nx - 0.5, ny, 3.2), 0.45, 0.35, 1.4, M["dark"], sides=12)
    N.cone((nx - 0.5, ny, 4.4), 1.0, 0.6, 1.1, emit_mat("br_shade", "#ffe2a8", 1.2 if lk.get("night") else 0.3), sides=14)
    N.box((nx + 0.6, ny + 0.2, 3.55), (0.9, 0.5, 0.7), M["red"])
    N.box((nx + 0.6, ny + 0.48, 3.55), (0.65, 0.05, 0.42), emit_mat("br_alarm", "#7dff9a", 2.0))
    N.cone((nx + 0.6, ny - 0.4, 3.2), 0.22, 0.25, 0.5, M["glass"], sides=10)
    N.box((nx + 0.6, ny - 0.4, 3.9), (0.08, 0.08, 0.8), M["blue"])
    N.box((nx - 0.4, ny + 0.6, 3.28), (0.9, 0.6, 0.16), M["green"])
    cutaway(N.build(), (ox, BY, 0), (0, 1, 0))
    txt("7:59", (nx + 0.6, ny + 0.53, 3.55), 0.28, "#0b2a12", emit=0.0)
    # desk with a lamp, crayons, drawings of the giant, a chair; toy shelf; a toy box with a propeller cap
    D = Batch("br_bed_desk")
    dx, dy = ox + 10.0, FY - 2.0
    D.box((dx, dy, 3.0), (7.0, 3.0, 0.4), M["wood"])
    for x in (dx - 3.1, dx + 3.1):
        for y in (dy - 1.2, dy + 1.2):
            D.box((x, y, 1.4), (0.4, 0.4, 2.8), M["wood"])
    D.box((dx - 1.5, dy, 3.25), (2.2, 1.6, 0.1), M["paper"])
    D.box((dx - 1.5, dy, 3.32), (1.0, 0.04, 1.3), M["pink"])                               # a drawing of her
    for k in range(6):
        D.box((dx + 1.0 + k * 0.25, dy - 0.6, 3.3), (0.12, 0.8, 0.12), (M["red"], M["blue"], M["yellow"], M["green"], M["purple"], M["orange"])[k])
    D.cone((dx + 2.5, dy + 0.6, 3.2), 0.4, 0.3, 0.3, M["dark"], sides=10)
    D.box((dx + 2.5, dy + 0.6, 4.2), (0.12, 0.12, 2.0), M["dark"])
    D.cone((dx + 2.0, dy + 0.6, 4.8), 0.5, 0.2, 0.6, M["yellow"], sides=10)
    D.box((dx, dy - 2.4, 2.0), (2.4, 2.2, 0.3), M["red"])                                  # chair
    D.box((dx, dy - 3.4, 3.4), (2.4, 0.3, 2.6), M["red"])
    for x in (dx - 1.0, dx + 1.0):
        for y in (dy - 3.3, dy - 1.5):
            D.box((x, y, 1.0), (0.2, 0.2, 2.0), M["dark"])
    cutaway(D.build(), (ox, FY, 0), (0, -1, 0))
    T = Batch("br_bed_toys")
    T.box((ox + 13.2, 1.0, 3.0), (1.4, 6.0, 6.0), M["wood"])
    for k, z in enumerate((1.0, 2.6, 4.2, 5.8)):
        T.box((ox + 13.2, 1.0, z - 0.6), (1.4, 6.0, 0.2), M["wood_dk"])
        for j in range(3):
            T.box((ox + 12.9, -1.0 + j * 2.0, z), (0.9, 1.1, 0.9 - 0.2 * (j % 2)), (M["red"], M["blue"], M["yellow"], M["green"])[(k + j) % 4])
    T.box((ox + 11.6, 6.0, 1.0), (2.4, 3.0, 2.0), M["blue"])                                # toy box
    T.box((ox + 11.6, 6.0, 2.1), (2.6, 3.2, 0.3), M["yellow"])
    T.sphere((ox + 11.4, 6.0, 2.6), 0.6, M["red"], seg=10, rings=6, scale=(1, 1, 0.6))     # a spare propeller cap
    T.box((ox + 11.4, 6.0, 3.1), (1.6, 0.15, 0.08), M["yellow"])
    cutaway(T.build(), (ox + 14, 2, 0), (-1, 0, 0))
    # walls: BED BY 8 sticker chart, posters, a door with a hoodie, glow stars on the ceiling
    Bw = wall_batch("br_bed_backw", "back", ox)
    Bw[0].box((ox - 11.6, BY + 0.08, 8.6), (3.6, 0.1, 4.6), M["cream"])
    for r in range(5):
        for c in range(4):
            if r * 4 + c < 13:
                Bw[0].box((ox - 12.8 + c * 0.8, BY + 0.15, 10.0 - r * 0.7), (0.4, 0.05, 0.4), M["yellow"])
            else:
                Bw[0].box((ox - 12.8 + c * 0.8, BY + 0.15, 10.0 - r * 0.7), (0.4, 0.05, 0.4), M["red"])
    finish(Bw)
    txt("BED BY 8", (ox - 11.6, BY + 0.2, 10.7), 0.42, "#3a2d6b")
    Fw = wall_batch("br_bed_front", "front", ox)
    Fw[0].box((ox - 5.0, FY - 0.05, 3.5), (4.2, 0.3, 7.2), M["trim"])
    Fw[0].box((ox - 5.0, FY - 0.15, 3.3), (3.4, 0.2, 6.6), QS.wood_mat("br_bed_door", "#8a6442", "#a07650", scale=1.5, rough=0.55))
    Fw[0].sphere((ox - 6.2, FY - 0.35, 3.3), 0.18, M["brass"])
    Fw[0].box((ox - 1.6, FY - 0.3, 6.0), (1.6, 0.4, 2.6), M["red"])                         # hoodie on a hook
    frame_pic(Fw[0], ox + 4.0, FY - 0.1, 8.0, 3.0, 2.2, M["blue"], M["wood"], "+y")
    finish(Fw)
    C = Batch("br_bed_stars")
    glow = emit_mat("br_glowstar", "#d8ffb0", 2.5 if lk.get("night") else 0.4)
    for k in range(26):
        C.box((ox + rng.uniform(-12, 12), rng.uniform(-6, 10), H - 0.05), (0.35, 0.35, 0.05), glow)
    C.sphere((ox - 6.0, 4.0, H - 0.4), 0.7, glow, seg=10, rings=6, scale=(1, 1, 0.4))
    cutaway(C.build(shadows=False), (ox, 2, H), (0, 0, -1))
    B.build()
    # outside the window: the night town's roofs with glowing windows, the clock tower, the hill and the moon
    O = Batch("br_bed_out")
    O.box((ox, -90, -0.1), (400, 160, 0.2), S.grass_mat("br_out_grass"))
    roof = QS.shingle_mat("br_out_roof", "#3b3a3f", "#4a484d")
    sid = QS.siding_mat("br_out_sid", "#c9b6dd", "#8a7a9c")
    lit = QS.glass_mat("br_out_glass", True, True)
    for k in range(7):
        hx = ox - 30 + k * 13.0
        hy = -36.0 - (k % 3) * 9
        O.box((hx, hy, 4.0), (9.0, 7.0, 8.0), sid)
        O.cone((hx, hy, 8.0), 6.6, 0.0, 4.0, roof, sides=4, rot=math.pi / 4)
        O.box((hx - 2.0, hy + 3.55, 4.8), (1.6, 0.1, 1.8), lit)
        O.box((hx + 2.0, hy + 3.55, 4.8), (1.6, 0.1, 1.8), lit)
    tx, ty = ox + 18.0, -70.0
    O.box((tx, ty, 18.0), (7.0, 7.0, 36.0), S._brick_mat("br_out_brick", "#7a3f32", "#6a352a", "#a8998f", scale=2.0))
    O.cone((tx, ty, 36.0), 6.0, 0.0, 10.0, QS.shingle_mat("br_out_troof", "#2d5a6b", "#3a6f82"), sides=4, rot=math.pi / 4)
    O.box((tx, ty + 3.6, 28.0), (5.0, 0.1, 5.0), emit_mat("br_out_clock", "#fff1c4", 1.6))
    O.sphere((ox + 10.0, -170.0, -40.0), 70.0, _noise_mat("br_out_hill", "#22362a", "#2e4836", scale=50, rough=0.95), seg=20, rings=10, scale=(1.6, 1.0, 0.85))
    for k in range(20):
        a = rng.uniform(0, 6.28)
        O.cone((ox + rng.uniform(-60, 70), rng.uniform(-110, -60), 0), 2.5, 0.0, rng.uniform(9, 14), mat("br_out_pine", "#1c2e22", 0.9), sides=7)
    O.sphere((ox - 20.0, -200.0, 70.0), 6.0, emit_mat("br_out_moon", "#fff4d0", 3.0), seg=16, rings=10)
    O.build()
    S.point((cx, -30, 22), "#9fb4ff", 4000.0, 8.0)
    K.area_light((cx, BY + 1.0, 7.0), (8.0, 7.0), 160.0, "#9fb8ff", shadow=True, rot=(math.radians(-90), 0, 0))
    K.area_light((ox, 2.0, H - 0.5), (22.0, 16.0), 160.0, "#8a94c0", shadow=False)
    S.point((nx - 0.5, ny, 4.6), "#ffc988", 120.0, 0.5)


# ------------------------------------------------------------------ THE TV GUY'S LIVING ROOM (x 70)

def living_room(M, rng, lk, ox=70.0):
    paper = QS.siding_mat("br_lr_paper", "#e8c89a", "#c8a87a", board=1.6)
    WX0, WX1 = ox - 12.0, ox - 4.0
    QH._room("br_lr", ox - 14, ox + 14, BY, FY, paper, M["trim"], holes=[("back", WX0, WX1, 4.0, 10.5)])
    B = Batch("br_lr")
    B.box((ox, 2, 0.02), (28, 20, 0.04), QS.wood_mat("br_lr_floor", "#5e4028", "#7a5638", scale=1.0, rough=0.5))
    B.box((ox + 1.0, 4.0, 0.06), (14.0, 9.0, 0.04), _noise_mat("br_lr_rug", "#8a3a3a", "#a04646", scale=500, rough=0.95, speck="#e8c890", bump=0.4))
    B.box((ox + 1.0, 4.0, 0.07), (12.0, 7.0, 0.04), _noise_mat("br_lr_rug2", "#c88a4a", "#d89a5a", scale=500, rough=0.95, bump=0.4))
    # the couch (faces the back wall / TV): arms, seat cushions, back cushions, throw pillows, a blanket
    couch = _noise_mat("br_couch", "#4f7a5a", "#5f8c6a", scale=1200, rough=0.95, bump=0.4)
    cx, cy = ox + 1.0, 8.0
    B.box((cx, cy, 1.0), (11.0, 4.0, 2.0), couch)
    for k in range(3):
        B.box((cx - 3.5 + k * 3.5, cy - 0.3, 2.3), (3.4, 3.4, 0.7), couch)
        B.box((cx - 3.5 + k * 3.5, cy + 1.6, 3.6), (3.4, 1.0, 2.6), couch)
    for sx in (-1, 1):
        B.box((cx + sx * 5.8, cy, 2.4), (1.2, 4.2, 2.6), couch)
        B.box((cx + sx * 5.8, cy - 1.6, 0.3), (0.4, 0.4, 0.6), M["wood_dk"])
    B.box((cx - 4.0, cy + 0.6, 3.2), (1.4, 0.6, 1.4), M["orange"], yaw=15)
    B.box((cx + 4.0, cy + 0.6, 3.2), (1.4, 0.6, 1.4), M["yellow"], yaw=-15)
    B.box((cx + 4.5, cy - 0.5, 2.75), (2.5, 3.0, 0.25), blanket_fabric("br_lr_throw", "#7fb2e0"))
    # coffee table: popcorn bowl, soda cans, the remote, magazines
    B.box((cx, 3.0, 2.0), (6.0, 3.0, 0.3), M["wood"])
    for x in (cx - 2.7, cx + 2.7):
        for y in (1.8, 4.2):
            B.box((x, y, 1.0), (0.3, 0.3, 2.0), M["wood"])
    B.cone((cx - 1.2, 3.0, 2.15), 0.6, 1.0, 0.6, M["red"], sides=14)
    for k in range(14):
        B.sphere((cx - 1.2 + rng.uniform(-0.6, 0.6), 3.0 + rng.uniform(-0.6, 0.6), 2.85 + rng.uniform(0, 0.25)), 0.2, M["cream"], seg=6, rings=4)
    for k in range(3):
        B.cone((cx + 0.8 + k * 0.6, 2.6 + (k % 2) * 0.6, 2.15), 0.2, 0.2, 0.6, (M["red"], M["blue"], M["green"])[k], sides=10)
    B.box((cx + 2.2, 3.4, 2.2), (0.4, 1.2, 0.15), M["dark"])
    B.box((cx + 1.6, 2.4, 2.2), (1.6, 1.2, 0.1), M["pink"], yaw=12)
    # the TV against the back wall: a big boxy set on a cabinet, glowing screen, antenna, game console
    T = Batch("br_lr_tv")
    tx = ox + 2.0
    T.box((tx, BY + 1.6, 1.5), (9.0, 2.8, 3.0), M["wood_dk"])
    for k in range(2):
        T.box((tx - 2.2 + k * 4.4, BY + 3.02, 1.5), (3.8, 0.06, 2.4), M["wood"])
    T.box((tx, BY + 1.6, 5.4), (7.4, 3.0, 4.8), M["dark"])
    T.box((tx - 0.6, BY + 3.12, 5.5), (5.6, 0.06, 3.9), emit_mat("br_tv_screen", "#5fb8f0", 0.9))
    # a cartoon on the TV: green hills, a yellow sun, a little red car
    T.box((tx - 0.6, BY + 3.16, 4.15), (5.6, 0.02, 1.2), emit_mat("br_tv_hill", "#5fd06a", 0.9))
    T.sphere((tx - 2.3, BY + 3.17, 6.6), 0.55, emit_mat("br_tv_sun", "#ffe066", 1.2), seg=10, rings=6, scale=(1, 0.05, 1))
    T.box((tx + 0.4, BY + 3.18, 5.0), (1.4, 0.02, 0.6), emit_mat("br_tv_car", "#ff5a5a", 1.0))
    T.box((tx + 0.4, BY + 3.18, 5.45), (0.8, 0.02, 0.4), emit_mat("br_tv_car", "#ff5a5a", 1.0))
    for sx in (-0.45, 0.45):
        T.sphere((tx + 0.4 + sx, BY + 3.19, 4.7), 0.2, emit_mat("br_tv_tire", "#202020", 0.2), seg=8, rings=5, scale=(1, 0.05, 1))
    T.box((tx + 3.0, BY + 3.12, 6.6), (0.6, 0.06, 0.6), M["metal"])
    T.box((tx + 3.0, BY + 3.12, 5.5), (0.6, 0.06, 0.6), M["metal"])
    for sx in (-1, 1):
        T.box((tx + sx * 1.0, BY + 1.6, 8.8), (0.08, 0.08, 2.6), M["metal"], yaw=0)
    T.box((tx + 3.0, BY + 2.6, 3.15), (1.6, 1.0, 0.3), M["white"])
    cutaway(T.build(), (ox, BY, 0), (0, 1, 0))
    # armchair, floor lamp, plant, side table with a phone
    A = Batch("br_lr_arm")
    ax, ay = ox + 10.0, 3.0
    arm = _noise_mat("br_armchair", "#a0522d", "#b2623a", scale=1200, rough=0.95, bump=0.4)
    A.box((ax, ay, 1.4), (4.0, 4.0, 1.4), arm)
    A.box((ax + 1.6, ay, 3.3), (0.9, 4.0, 3.6), arm)
    for sy in (-1, 1):
        A.box((ax, ay + sy * 1.8, 2.6), (4.0, 0.6, 1.0), arm)
    A.cone((ax - 1.0, ay + 5.0, 0), 0.6, 0.3, 0.3, M["dark"], sides=10)
    A.box((ax - 1.0, ay + 5.0, 3.5), (0.14, 0.14, 6.8), M["brass"])
    A.cone((ax - 1.0, ay + 5.0, 6.8), 1.3, 0.8, 1.6, emit_mat("br_lr_shade", "#ffe2a8", 1.4), sides=14)
    A.cone((ax + 1.5, ay - 4.5, 0), 0.8, 1.0, 1.6, M["pot"], sides=12)
    for k in range(12):
        a = 2 * math.pi * k / 12
        A.sphere((ax + 1.5 + math.cos(a) * 0.6, ay - 4.5 + math.sin(a) * 0.6, 2.4 + (k % 3) * 0.7), 0.7, M["plant"], seg=6, rings=4, jitter=rng)
    cutaway(A.build(), (ox + 14, 2, 0), (-1, 0, 0))
    # fireplace on the left wall: brick, mantel with a clock (7:58), photos, a stocking, logs glowing
    F = Batch("br_lr_fire")
    fx = ox - 13.4
    brick = S._brick_mat("br_lr_brick", "#9a4f3e", "#874232", "#cdbfb5", scale=2.0)
    F.box((fx, 3.0, 3.5), (1.2, 7.0, 7.0), brick)
    F.box((fx + 0.62, 3.0, 2.0), (0.1, 3.6, 3.0), M["dark"])
    for k in range(3):
        F.cone((fx + 0.8, 2.0 + k * 1.0, 0.6), 0.25, 0.25, 0.25, M["wood_dk"], sides=8)
    F.sphere((fx + 0.9, 3.0, 1.1), 0.7, emit_mat("br_lr_embers", "#ff8a3a", 3.0), seg=8, rings=5, scale=(0.5, 1.3, 0.6))
    F.box((fx + 0.7, 3.0, 7.2), (1.6, 8.0, 0.4), M["wood"])
    for k, c in enumerate(("blue", "pink", "green")):
        frame_pic(F, fx + 0.9, 0.5 + k * 1.8, 8.2, 1.0, 1.2, M[c], M["wood_dk"], "+x")
    clock_face(F, M, fx + 0.9, 6.0, 8.6, 0.8, 7, 58, "+x")
    cutaway(F.build(), (ox - 14, 2, 0), (1, 0, 0))
    # back wall: bookshelf, curtained window with the night outside, family photos
    Bw = wall_batch("br_lr_back", "back", ox)
    for k in range(5):
        Bw[0].box((ox + 10.5, BY + 1.0, 1.0 + k * 2.2), (5.0, 2.0, 0.25), M["wood"])
        for j in range(10):
            Bw[0].box((ox + 8.4 + j * 0.45, BY + 1.0, 1.8 + k * 2.2), (0.38, 1.4, 1.3 + (j % 3) * 0.2),
                      (M["red"], M["blue"], M["green"], M["yellow"], M["purple"], M["orange"])[(j + k) % 6])
    for sx in (-1, 1):
        Bw[0].box((ox + 10.5 + sx * 2.5, BY + 1.0, 5.5), (0.25, 2.0, 11.0), M["wood"])
    cur = _noise_mat("br_lr_cur", "#7a2a3a", "#8e3446", scale=120, rough=0.95, bump=0.5, detail=5)
    for sx in (-1, 1):
        for k in range(4):
            Bw[0].box((ox - 8.0 + sx * (4.8 + k * 0.35), BY + 0.6, 6.4), (0.45, 0.35 + 0.15 * (k % 2), 12.0), cur)
    Bw[0].box((ox - 8.0, BY + 0.6, H - 0.6), (12, 0.25, 0.25), M["brass"])
    frame_pic(Bw[0], ox - 1.0, BY + 0.1, 10.0, 2.4, 1.8, M["yellow"], M["wood_dk"], "+y")
    finish(Bw)
    Fw = wall_batch("br_lr_front", "front", ox)
    Fw[0].box((ox - 6.0, FY - 0.05, 3.6), (4.4, 0.3, 7.2), M["trim"])
    Fw[0].box((ox - 6.0, FY - 0.15, 3.4), (3.6, 0.2, 6.8), QS.wood_mat("br_lr_door", "#6a4a2e", "#7e5838", scale=1.5, rough=0.55))
    frame_pic(Fw[0], ox + 4.0, FY - 0.1, 7.5, 5.0, 3.4, M["blue"], M["wood"], "+y")
    finish(Fw)
    B.build()
    O = Batch("br_lr_out")
    O.box((ox, -40, -0.1), (60, 40, 0.2), S.grass_mat("br_lr_grass"))
    O.sphere((ox - 8.0, -26.0, 4.0), 4.0, _noise_mat("br_lr_bush", "#1c2e22", "#2c4634", scale=200, rough=0.9), seg=10, rings=6, jitter=rng)
    O.build()
    S.point((tx - 0.6, BY + 6.0, 5.5), "#7fd0ff", 600.0, 3.0)                              # TV glow
    S.point((ox, 6.0, 10.0), "#ffd9a8", 900.0, 4.0)                                         # warm ceiling lamp
    S.point((ax - 1.0, ay + 5.0, 6.6), "#ffc988", 300.0, 1.0)
    S.point((fx + 2.0, 3.0, 1.5), "#ff8a3a", 200.0, 1.0)
    K.area_light((ox, 2.0, H - 0.5), (22.0, 16.0), 160.0, "#c8b8a0", shadow=False)


# ------------------------------------------------------------------ THE CLASSROOM (x 140)

def classroom(M, rng, lk, ox=140.0):
    paper = _noise_mat("br_cl_wall", "#f2e6c6", "#f8eed8", scale=140, rough=0.9, bump=0.2)
    QH._room("br_cl", ox - 14, ox + 14, BY, FY, paper, M["trim"],
             holes=[("back", ox + 8.0, ox + 13.0, 4.0, 11.0)])
    B = Batch("br_cl")
    tiles = [mat("br_cl_t0", "#d8d4cc", 0.6), mat("br_cl_t1", "#c4beb2", 0.6)]
    for i in range(14):
        for j in range(10):
            B.box((ox - 13 + i * 2.0, BY + 1.0 + j * 2.0, 0.02), (1.98, 1.98, 0.04), tiles[(i + j) % 2])
    # chalkboard on the back wall: green board, tray with chalk, stars and the word NIGHT SKY drawn on it
    Bw = wall_batch("br_cl_back", "back", ox)
    Bw[0].box((ox - 2.0, BY + 0.1, 6.8), (15.0, 0.2, 6.0), M["wood"])
    Bw[0].box((ox - 2.0, BY + 0.2, 6.8), (14.2, 0.1, 5.4), _noise_mat("br_cl_board", "#2f5a3f", "#3a6a4a", scale=300, rough=0.9, speck="#5a8a6a"))
    Bw[0].box((ox - 2.0, BY + 0.5, 3.9), (14.2, 0.8, 0.2), M["wood"])
    for k in range(4):
        Bw[0].box((ox - 5.0 + k * 0.6, BY + 0.5, 4.05), (0.4, 0.12, 0.12), (M["white"], M["yellow"], M["pink"], M["blue"])[k])
    chalk = mat("br_cl_chalk", "#f4f4ee", 0.9)
    for k in range(12):
        x, z = ox - 8.0 + rng.uniform(0, 12), rng.uniform(5.0, 9.0)
        for a in (0, 60, 120):
            Bw[0].box((x, BY + 0.27, z), (0.6, 0.04, 0.08), chalk, yaw=0) if a == 0 else None
        Bw[0].box((x, BY + 0.27, z), (0.08, 0.04, 0.6), chalk)
    Bw[0].sphere((ox + 3.5, BY + 0.27, 8.4), 0.8, chalk, seg=10, rings=6, scale=(1, 0.05, 1))
    # alphabet strip above the board, a planet poster, the flag, a clock (9:00)
    for k in range(13):
        Bw[0].box((ox - 13.0 + k * 2.0, BY + 0.1, 11.4), (1.8, 0.08, 1.2), (M["red"], M["blue"], M["yellow"], M["green"])[k % 4])
    frame_pic(Bw[0], ox - 11.8, BY + 0.1, 6.5, 2.6, 3.4, M["dark"], M["blue"], "+y")
    for k, c in enumerate(("orange", "yellow", "blue", "red", "purple")):
        Bw[0].sphere((ox - 11.8, BY + 0.3, 5.2 + k * 0.65), 0.25 + 0.05 * (k % 3), M[c], seg=8, rings=5)
    clock_face(Bw[0], M, ox + 6.4, BY + 0.15, 10.2, 0.9, 9, 0, "+y")
    finish(Bw)
    txt("NIGHT SKY", (ox - 2.0, BY + 0.3, 9.0), 0.9, "#f4f4ee")
    txt("ABCDEFGHIJKLM", (ox - 1.0, BY + 0.2, 11.4), 0.65, "#ffffff")
    # sunny windows (back right) with plants on the sill
    Wb = wall_batch("br_cl_win", "back", ox)
    Wb[0].box((ox + 10.5, BY + 0.1, 7.5), (0.25, 0.3, 7.0), M["trim"])
    Wb[0].box((ox + 10.5, BY + 0.1, 7.5), (5.0, 0.3, 0.25), M["trim"])
    for k in range(3):
        Wb[0].cone((ox + 9.0 + k * 1.5, BY + 0.5, 4.0), 0.4, 0.5, 0.7, M["pot"], sides=10)
        Wb[0].sphere((ox + 9.0 + k * 1.5, BY + 0.5, 5.1), 0.55, M["plant"], seg=8, rings=5, jitter=rng)
    finish(Wb)
    # teacher's desk with an apple, books, a mug of pencils, a bell
    tx, ty = ox + 7.0, BY + 4.0
    B.box((tx, ty, 3.0), (7.0, 3.4, 0.4), M["wood"])
    B.box((tx, ty + 1.5, 1.5), (6.8, 0.2, 2.8), M["wood_dk"])
    for sx in (-1, 1):
        B.box((tx + sx * 3.2, ty, 1.4), (0.5, 3.2, 2.8), M["wood_dk"])
    B.sphere((tx - 2.0, ty, 3.6), 0.4, M["red"], seg=10, rings=6)
    B.box((tx - 2.0, ty, 4.05), (0.06, 0.06, 0.3), M["wood_dk"])
    for k in range(3):
        B.box((tx + 1.0, ty - 0.4, 3.35 + k * 0.32), (1.8, 1.2, 0.3), (M["blue"], M["green"], M["purple"])[k], yaw=k * 8)
    B.cone((tx + 2.6, ty + 0.4, 3.2), 0.3, 0.3, 0.7, M["blue"], sides=10)
    for k in range(4):
        B.box((tx + 2.6 + (k - 1.5) * 0.12, ty + 0.4, 4.1), (0.07, 0.07, 0.7), M["yellow"])
    B.cone((tx, ty - 1.0, 3.2), 0.35, 0.1, 0.4, M["brass"], sides=12)
    # 3 x 3 kids' desks with chairs, pencils, notebooks; backpacks hung on some chairs
    for r in range(3):
        for c in range(3):
            dx, dy = ox - 8.0 + c * 6.0, 1.5 + r * 3.6
            B.box((dx, dy, 2.6), (3.6, 2.2, 0.25), M["wood_lt"])
            B.box((dx, dy + 0.2, 2.2), (3.4, 1.6, 0.5), M["metal"])
            for x in (dx - 1.6, dx + 1.6):
                for y in (dy - 0.9, dy + 0.9):
                    B.box((x, y, 1.25), (0.15, 0.15, 2.5), M["metal"])
            B.box((dx - 0.6, dy, 2.76), (1.4, 1.0, 0.06), (M["paper"], M["cream"])[(r + c) % 2])
            B.box((dx + 0.8, dy - 0.2, 2.78), (1.0, 0.08, 0.08), M["yellow"], yaw=30)
            B.box((dx, dy + 1.8, 1.7), (2.2, 1.8, 0.2), (M["red"], M["blue"], M["green"], M["orange"])[(r * 3 + c) % 4])
            B.box((dx, dy + 2.6, 2.8), (2.2, 0.2, 2.0), (M["red"], M["blue"], M["green"], M["orange"])[(r * 3 + c) % 4])
            for x in (dx - 0.9, dx + 0.9):
                B.box((x, dy + 1.8, 0.8), (0.12, 0.12, 1.6), M["metal"])
            if (r + c) % 3 == 0:
                B.box((dx + 1.2, dy + 2.8, 2.2), (1.0, 0.6, 1.3), (M["purple"], M["pink"], M["yellow"])[c % 3])
    # cubbies on the right wall with backpacks and lunchboxes, a globe, a reading rug with beanbags
    Cb = wall_batch("br_cl_cubby", "right", ox)
    for r in range(3):
        for c in range(5):
            y = -4.0 + c * 2.2
            Cb[0].box((ox + 13.2, y, 1.0 + r * 1.8), (1.4, 2.1, 0.15), M["wood_lt"])
            Cb[0].box((ox + 13.0, y, 1.8 + r * 1.8), (1.0, 1.5, 1.2), (M["red"], M["blue"], M["green"], M["yellow"], M["purple"])[(r + c) % 5])
    Cb[0].box((ox + 13.2, 0.4, 3.0), (1.4, 11.2, 0.2), M["wood_lt"]) if False else None
    frame_pic(Cb[0], ox + 13.8, 0.4, 9.5, 6.0, 2.2, M["cream"], M["red"], "-x")
    finish(Cb)
    txt("STAR KIDS", (ox + 13.6, 0.4, 9.5), 0.8, "#d9443a", face="-x")
    B.cone((ox - 12.0, 9.5, 0), 0.7, 0.3, 3.0, M["wood_dk"], sides=10)
    B.sphere((ox - 12.0, 9.5, 4.2), 1.2, _noise_mat("br_globe", "#3f7fd1", "#4fae5a", scale=150, rough=0.4), seg=14, rings=9)
    for k, c in enumerate(("red", "yellow", "blue")):
        B.sphere((ox - 9.0 + k * 2.4, 10.0, 0.8), 1.1, M[c], seg=10, rings=6, scale=(1, 1, 0.7))
    B.build()
    O = Batch("br_cl_out")
    O.box((ox, -40, -0.1), (60, 40, 0.2), S.grass_mat("br_cl_grass"))
    for k in range(3):
        O.cone((ox + 6 + k * 6, -24 - k * 3, 0), 0.6, 0.4, 5.0, mat("br_cl_trunk", "#5a4535", 0.9), sides=8)
        O.sphere((ox + 6 + k * 6, -24 - k * 3, 7.0), 3.0, M["plant"], seg=10, rings=6, jitter=rng)
    O.build()
    K.area_light((ox + 10.5, BY + 1.0, 7.5), (5.0, 7.0), 500.0, "#fff2d0", shadow=True, rot=(math.radians(-90), 0, 0))
    K.area_light((ox, 2.0, H - 0.5), (22.0, 16.0), 420.0, "#fff6e8", shadow=False)
    S.point((ox + 10.5, -20, 20), "#fff2d0", 6000.0, 6.0)


# ------------------------------------------------------------------ THE TOWN HALL BASEMENT (x 210)

def basement(M, rng, lk, ox=210.0):
    stone = S._brick_mat("br_bs_stone", "#6e6a62", "#5e5a52", "#3a3833", scale=0.8)
    QH._room("br_bs", ox - 14, ox + 14, BY, FY, stone, mat("br_bs_trim", "#4a4640", 0.9))
    B = Batch("br_bs")
    B.box((ox, 2, 0.02), (28, 20, 0.04), _noise_mat("br_bs_floor", "#4a4640", "#5e5952", scale=200, rough=0.95, speck="#2e2b27", bump=0.6, detail=8))
    # wooden stairs coming down along the left wall, with a railing
    for k in range(9):
        z = 0.7 + k * 1.3
        B.box((ox - 11.5, -4.0 + k * 1.5, z / 2), (4.0, 1.5, z), M["wood_dk"])
        B.box((ox - 11.5, -4.0 + k * 1.5 - 0.6, z + 0.05), (4.0, 0.3, 0.1), M["wood"])
    for k in range(5):
        B.box((ox - 9.4, -3.0 + k * 3.0, 1.8 + k * 2.6), (0.2, 0.2, 3.0), M["wood"])
    railing = Batch("br_bs_rail")
    for k in range(13):
        railing.box((ox - 9.4, -4.0 + k * 1.0, 3.6 + k * 0.87), (0.2, 1.0, 0.2), M["wood"])
    railing.build()
    # one bare bulb on a cord, pipes along the ceiling
    Cl = Batch("br_bs_ceil")
    Cl.box((ox + 2.0, 2.0, H - 1.6), (0.06, 0.06, 3.2), M["dark"])
    Cl.sphere((ox + 2.0, 2.0, H - 3.5), 0.45, emit_mat("br_bs_bulb", "#ffd79a", 8.0), seg=10, rings=6)
    Cl.box((ox + 2.0, 2.0, H - 3.0), (0.3, 0.3, 0.35), M["brass"])
    for k in range(3):
        Cl.cone((ox - 14, -6.0 + k * 1.2, H - 1.0 - k * 0.4), 0.0, 0.0, 0.0, M["dark"], sides=3)
        Cl.box((ox, -6.0 + k * 1.1, H - 0.8 - k * 0.5), (28.0, 0.5, 0.5), mat("br_bs_pipe%d" % k, ("#6b7280", "#8a5a3a", "#5a6a5a")[k], 0.4))
    cutaway(Cl.build(shadows=False), (ox, 2, H), (0, 0, -1))
    # mountains of a hundred old folded blankets, stacks and rolls, a few unfolded spilling down
    cols = ["#d7aefb", "#8ec5ff", "#ffaed0", "#ffe28a", "#b6ec9c", "#f2a65a", "#c8a0d8", "#9ad0c2", "#e6837a", "#d6c7a8"]
    fab = [blanket_fabric("br_bs_bl%d" % i, c) for i, c in enumerate(cols)]
    for (sx, sy, n) in ((ox + 3.0, BY + 2.4, 18), (ox + 8.0, BY + 2.2, 22), (ox + 12.0, BY + 3.0, 16), (ox - 3.0, BY + 2.2, 12),
                        (ox + 12.0, BY + 8.0, 14), (ox + 12.0, 9.5, 10)):
        z = 0.0
        for k in range(n):
            h = rng.uniform(0.32, 0.5)
            B.box((sx + rng.uniform(-0.25, 0.25), sy + rng.uniform(-0.2, 0.2), z + h / 2), (3.6, 2.6, h), rng.choice(fab), yaw=rng.uniform(-6, 6))
            z += h
    for k in range(10):
        B.cone((ox + rng.uniform(-6, 10), BY + 6.5 + rng.uniform(-0.5, 0.5), 0.0), 0.7, 0.7, 3.2, rng.choice(fab), sides=10)
    for k in range(6):
        B.box((ox + 5.0 + k * 0.7, BY + 6.0 + k * 0.5, 0.1 + k * 0.05), (3.0, 2.0, 0.12), rng.choice(fab), yaw=rng.uniform(0, 90))
    # dusty shelves on the back wall with jars, boxes and an old lantern
    Sh = wall_batch("br_bs_shelf", "back", ox)
    for k in range(4):
        Sh[0].box((ox - 3.0, BY + 0.8, 2.0 + k * 2.4), (8.0, 1.6, 0.25), M["wood_dk"])
        for j in range(6):
            if (j + k) % 2:
                Sh[0].cone((ox - 6.4 + j * 1.3, BY + 0.8, 2.15 + k * 2.4), 0.4, 0.35, 1.1, M["glass"], sides=10)
            else:
                Sh[0].box((ox - 6.4 + j * 1.3, BY + 0.8, 2.6 + k * 2.4), (1.0, 1.0, 0.9), M["oldpaper"])
    for sx in (-1, 1):
        Sh[0].box((ox - 3.0 + sx * 4.0, BY + 0.8, 5.0), (0.25, 1.6, 10.0), M["wood_dk"])
    web = mat("br_bs_web", "#e8e8e0", 0.9)
    for (wx, wz) in ((ox - 13.6, H - 0.4), (ox + 13.6, H - 0.4)):
        for k in range(6):
            a = math.radians(-90 + k * 18)
            Sh[0].box((wx + math.sin(a) * 1.0 * (1 if wx > ox else -1), BY + 0.3, wz - 1.0 + math.cos(a) * 1.0), (0.03, 0.03, 2.0), web)
    finish(Sh)
    # the old trunk in the middle: lid open, the 70-year-old babysitting list unrolled, the note pinned on top,
    # bundles of Friday letters tied with string, a candle stub
    tx, ty = ox - 1.0, 2.0
    trunk = QS.wood_mat("br_bs_trunk", "#5a3a22", "#6e4a2c", scale=2.0, rough=0.7)
    B.box((tx, ty, 1.3), (5.0, 3.0, 2.6), trunk)
    for sx in (-1.5, 1.5):
        B.box((tx + sx, ty, 1.3), (0.3, 3.1, 2.7), M["brass"])
    B.box((tx, ty - 1.7, 3.6), (5.0, 0.4, 2.8), trunk)                                       # open lid
    B.box((tx, ty - 1.95, 3.6), (4.6, 0.05, 2.4), mat("br_bs_lining", "#7a2a3a", 0.9))
    B.box((tx, ty, 2.62), (4.6, 2.6, 0.05), M["oldpaper"])
    B.box((tx + 0.2, ty + 2.6, 2.66), (2.8, 3.0, 0.03), M["oldpaper"])                         # the list unrolls down
    B.box((tx + 0.2, ty + 4.0, 1.4), (2.8, 0.04, 2.6), M["oldpaper"])
    B.cone((tx + 0.2, ty + 4.2, 0.2), 0.45, 0.45, 2.8, M["oldpaper"], sides=12) if False else B.box((tx + 0.2, ty + 4.4, 0.25), (2.8, 0.9, 0.5), M["oldpaper"])
    ink = mat("br_bs_ink", "#3a2a1a", 0.8)
    for k in range(9):
        B.box((tx + 0.2, ty + 1.4 + k * 0.28, 2.69), (2.0 - (k % 3) * 0.4, 0.06, 0.01), ink)
    for k in range(7):
        B.box((tx + 0.2, ty + 4.05, 2.5 - k * 0.3), (2.0 - (k % 2) * 0.5, 0.01, 0.06), ink)
    B.box((tx - 0.9, ty - 0.2, 2.68), (1.6, 1.1, 0.03), M["cream"])                           # the note
    B.sphere((tx - 0.9, ty - 0.6, 2.72), 0.1, M["red"], seg=6, rings=4)                       # its pin
    for k in range(4):
        B.box((tx - 0.9, ty - 0.35 + k * 0.22, 2.71), (1.2, 0.05, 0.01), M["red"] if k == 3 else ink)
    for k in range(6):                                                                        # bundles of letters
        bx, by = tx + 3.6 + (k % 3) * 1.6, ty - 0.6 + (k // 3) * 1.8
        for j in range(5):
            B.box((bx, by, 0.12 + j * 0.2), (1.3, 0.9, 0.18), M["cream"] if j % 2 else M["oldpaper"], yaw=rng.uniform(-8, 8))
        B.box((bx, by, 0.6), (1.35, 0.06, 1.1), mat("br_bs_string", "#b8945a", 0.8))
        B.box((bx, by, 0.6), (0.06, 0.95, 1.1), mat("br_bs_string", "#b8945a", 0.8))
    for k in range(5):                                                                        # loose letters
        B.box((tx + rng.uniform(-3, 6), ty + rng.uniform(1.5, 5.5), 0.06), (1.0, 0.7, 0.02), M["cream"], yaw=rng.uniform(0, 180))
    B.cone((tx + 2.0, ty + 1.2, 2.6), 0.2, 0.2, 0.4, M["cream"], sides=10)
    # crates and a broom in the corner
    for (cx, cy, cz) in ((ox - 6.5, 9.0, 0), (ox - 6.5, 9.0, 2.2), (ox - 3.8, 9.5, 0)):
        B.box((cx, cy, cz + 1.1), (2.4, 2.4, 2.2), M["wood_lt"])
        for k in range(3):
            B.box((cx, cy - 1.22, cz + 0.4 + k * 0.7), (2.4, 0.05, 0.12), M["wood_dk"])
    B.build()
    txt("BACK BY BEDTIME", (tx - 0.9, ty - 0.1, 2.75), 0.12, "#3a2a1a") if False else None
    S.point((ox + 2.0, 2.0, H - 3.8), "#ffc27a", 700.0, 0.4)
    K.area_light((ox, 2.0, H - 0.5), (22.0, 16.0), 40.0, "#6a7090", shadow=False)
    S.point((ox - 11.5, 8.0, H - 1.0), "#9fb4ff", 120.0, 2.0)                                  # light from the stair door


def build(rng, lk):
    M = mats()
    plane("br_floor_under", -60, -60, 290, 60, -0.05, mat("br_under", "#3a3430", 0.9))
    bedroom(M, rng, lk)
    living_room(M, rng, lk)
    classroom(M, rng, lk)
    basement(M, rng, lk)
