"""lo_house: the rooms of LEFT OUTSIDE (2026-12-29; metadata in lo_house.json), each a cutaway room on one floor:
  x 0    MILO'S LIVING ROOM: couch on the back wall with a gap under it (lost socks, crumbs), front door at x 10 with the
         LEASH on its hook at (6.3, -7.6, 5.4), shoes, family photos with a gap, and everything dragged in for the
         night (a bike, a bin, the trampoline leaning on the wall)
  x 70   THE NEIGHBOUR'S GNOME BEDROOM: five tiny beds with garden gnomes tucked in, night light, story book
  x 130  MILO'S BEDROOM: noob quilt, moon window, Biscuit's bowl by the bed
  x 200  THE BREAKFAST KITCHEN: table with FOUR chairs (seats milo, empty, mom, dad), pancakes, fridge with a drawing"""
import importlib.util
import math
import os

import bpy

import sets as S
import sets_school as K
import proplib
from sets import Batch, mat, emit_mat, _noise_mat, plane, cutaway, point

_d = os.path.dirname(__file__)


def _load(n, f):
    sp = importlib.util.spec_from_file_location(n, os.path.join(_d, f))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


BR = _load("br_base_lo", "bedtime_rooms.py")
SR = _load("sr_base_lo2", "sus_rooms.py")
QS, QH = BR.QS, BR.QH
H = 13.0


def put(name, x, y, z=0.0, yaw=0.0, sc=1.0, rx=0.0, ry=0.0):
    r = proplib.build(name)
    r.location = (x, y, z)
    r.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(yaw))
    r.scale = (sc, sc, sc)
    return r


def outside(ox, x0, x1, z0, z1, y, night, tag):
    """what the window looks at: sky, hills, a hedge, a neighbour's lit window or the sun."""
    B = Batch("lo_out" + tag)
    cx, w = (x0 + x1) / 2, x1 - x0 + 16
    bands = (("#1a2450", "#26326a", "#3a4584") if night else ("#6fb8f0", "#a0d4f8", "#d8eefc"))
    for j, c in enumerate(bands):
        B.box((cx, y - 9, z1 + 3 - j * 3.4), (w, 0.1, 3.5), emit_mat("lo_sky%d%d" % (night, j), c, 0.9 if night else 1.3))
    B.box((cx, y - 9, 0), (w, 0.1, 9), emit_mat("lo_skyl%d" % night, bands[2], 0.9 if night else 1.3))
    g = emit_mat("lo_hill%d" % night, "#1c3a34" if night else "#6cba58", 0.7)
    for j in range(5):
        B.sphere((cx - 9 + j * 4.6, y - 7.5, z0 - 1.5), 3.4, g, seg=14, rings=8, scale=(1.3, 0.3, 0.8 + 0.2 * (j % 2)))
    if night:
        B.sphere((cx + 1.6, y - 8.5, z1 - 1.3), 0.95, emit_mat("lo_moonw", "#fff3cf", 3.0), seg=20, rings=12)
        for j in range(14):
            B.sphere((x0 + (j * 1.7) % (x1 - x0), y - 8.6, z0 + 1.6 + (j * 2.3) % (z1 - z0 - 1.2)), 0.07, emit_mat("lo_starw", "#ffffff", 4.0), seg=6, rings=4)
    else:
        for (dx, dz) in ((-2.0, -1.2), (2.2, -0.6)):
            for j in range(4):
                B.sphere((cx + dx + j * 0.7, y - 8.4, z1 + dz + 0.25 * (j % 2)), 0.6, emit_mat("lo_cloudw", "#ffffff", 1.4), seg=10, rings=6, scale=(1, 0.2, 0.7))
    B.build(shadows=False)


def seams(B, ox, y0=-8.0, y1=12.0):
    """floor boards: thin dark joints"""
    m = mat("lo_seam", "#3e2816", 0.9)
    for k in range(1, 14):
        B.box((ox, y0 + k * (y1 - y0) / 14, 0.045), (28, 0.06, 0.012), m)
        for j in range(4):
            B.box((ox - 12 + j * 7 + (k % 3) * 2.1, y0 + (k - 0.5) * (y1 - y0) / 14, 0.045), (0.06, (y1 - y0) / 14, 0.012), m)


def window(B, M, x0, x1, z0, z1, y, cur):
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    B.box((cx, y, cz), (0.2, 0.25, z1 - z0), M["trim"]); B.box((cx, y, cz), (x1 - x0, 0.25, 0.2), M["trim"])
    B.box((cx, y + 0.7, z1 + 0.9), (x1 - x0 + 3.6, 0.2, 0.2), M["brass"])
    for sx in (-1, 1):
        for k in range(4):
            B.box((cx + sx * ((x1 - x0) / 2 + 0.2 + k * 0.4), y + 0.65, cz + 0.1), (0.46, 0.3 + 0.16 * (k % 2), z1 - z0 + 1.8), cur)
        B.box((cx + sx * ((x1 - x0) / 2 + 0.8), y + 0.92, cz - 0.9), (1.75, 0.14, 0.3), M["brass"])


def photo(B, M, tex, x, y, z, w, h, tilt=0):
    B.box((x, y, z), (w + 0.4, 0.16, h + 0.4), M["wood_dk"])
    SR.wall_img(tex, x, y + 0.1, z, w, h, facing="-y", strength=0.12, tilt=tilt)


def living(M, rng, night, ox=0.0):
    BY, FY = -8.0, 12.0
    paper = QS.siding_mat("lo_lr_paper", "#efc98f", "#d9ae74", board=2.4)
    QH._room("lo_lr", ox - 14, ox + 14, BY, FY, paper, M["trim"], holes=[("back", ox - 7.4, ox - 1.6, 5.8, 10.4)])
    outside(ox, ox - 7.4, ox - 1.6, 5.8, 10.4, BY, night, "lr")
    W, wl = BR.wall_batch("lo_lr_w", "back", ox)
    window(W, M, ox - 7.4, ox - 1.6, 5.8, 10.4, BY + 0.1, _noise_mat("lo_cur1", "#3f7f86", "#4f939a", scale=60, rough=0.95, bump=0.3))
    # front door
    dx = ox + 10.0
    W.box((dx, BY + 0.12, 3.95), (4.0, 0.25, 7.9), QS.wood_mat("lo_door", "#8a2f26", "#a03a2e", scale=1.0, rough=0.45))
    for (px, pz, w, h) in ((-0.9, 1.9, 1.3, 2.3), (0.9, 1.9, 1.3, 2.3), (-0.9, 5.2, 1.3, 2.6), (0.9, 5.2, 1.3, 2.6)):
        W.box((dx + px, BY + 0.27, pz), (w, 0.08, h), mat("lo_doorp", "#742820", 0.5))
    for sx in (-1, 1):
        W.box((dx + sx * 2.25, BY + 0.2, 4.1), (0.5, 0.4, 8.2), M["trim"])
    W.box((dx, BY + 0.2, 8.35), (5.0, 0.4, 0.5), M["trim"])
    W.sphere((dx - 1.55, BY + 0.5, 3.7), 0.24, M["brass"], seg=12, rings=8); W.box((dx - 1.55, BY + 0.3, 4.6), (0.4, 0.1, 0.6), M["brass"])
    SR.wall_img("lo_calendar.png", dx + 0.0, BY + 0.36, 5.6, 1.7, 2.1, facing="-y", strength=0.12)
    # coat rail: raincoat, cap, umbrella, and THE LEASH on its own hook
    W.box((ox + 5.9, BY + 0.12, 6.4), (3.4, 0.2, 0.7), M["wood"])
    for hx in (4.6, 6.3, 7.3):
        W.box((ox + hx, BY + 0.4, 6.35), (0.14, 0.5, 0.14), M["brass"]); W.sphere((ox + hx, BY + 0.66, 6.42), 0.13, M["brass"], seg=8, rings=6)
    W.box((ox + 4.6, BY + 0.55, 4.9), (1.2, 0.45, 2.7), mat("lo_rain", "#f2c62e", 0.4)); W.box((ox + 4.6, BY + 0.8, 5.0), (0.07, 0.05, 2.2), M["dark"])
    for sx in (-1, 1):
        W.box((ox + 4.6 + sx * 0.72, BY + 0.55, 5.1), (0.4, 0.4, 2.1), mat("lo_rain", "#f2c62e", 0.4))
    lr = mat("lo_leash", "#d9332b", 0.55)
    put("lo_leash", ox + 6.3, BY + 0.62, 6.45)
    W.box((ox + 7.3, BY + 0.6, 5.5), (0.75, 0.6, 0.5), M["blue"]); W.box((ox + 7.3, BY + 0.95, 5.35), (0.75, 0.6, 0.1), M["blue"])
    # the photos (somebody is missing in the middle) and a pale empty patch where one hung
    photo(W, M, "lo_family0.png", ox + 1.3, BY + 0.12, 8.6, 2.6, 1.95, 1.5); photo(W, M, "lo_family1.png", ox + 1.3, BY + 0.12, 5.7, 2.3, 1.75, -2)
    W.box((ox - 10.8, BY + 0.1, 8.4), (2.0, 0.12, 2.0), M["dark"]); W.box((ox - 10.8, BY + 0.18, 8.4), (1.75, 0.1, 1.75), M["white"])
    W.box((ox - 10.8, BY + 0.26, 8.65), (0.1, 0.04, 0.6), M["dark"]); W.box((ox - 10.55, BY + 0.26, 8.4), (0.5, 0.04, 0.1), M["dark"])
    BR.finish((W, wl))
    B = Batch("lo_lr")
    seams(B, ox)
    B.box((ox, 2, 0.02), (28, 20, 0.04), QS.wood_mat("lo_lr_floor", "#7a5232", "#93663f", scale=0.8, rough=0.55))
    B.box((ox - 2.5, 2.0, 0.06), (15, 9.0, 0.05), _noise_mat("lo_rug1", "#a53d3d", "#b84a48", scale=300, rough=0.97, bump=0.3))
    B.box((ox - 2.5, 2.0, 0.08), (13.4, 7.4, 0.05), _noise_mat("lo_rug2", "#e8c27a", "#f0ce8c", scale=300, rough=0.97, bump=0.3))
    B.box((ox - 2.5, 2.0, 0.10), (12.4, 6.4, 0.05), _noise_mat("lo_rug3", "#2f6f73", "#3a8086", scale=300, rough=0.97, bump=0.3))
    B.box((dx, BY + 2.0, 0.08), (3.4, 1.9, 0.08), _noise_mat("lo_matd", "#6a4a2a", "#80603a", scale=300, rough=0.98))
    # couch with a real gap under it
    c = _noise_mat("lo_couch", "#4a7fb0", "#5a90c0", scale=400, rough=0.95, bump=0.35); cx, cy = ox - 4.5, -5.6
    B.box((cx, cy, 1.6), (10.0, 3.8, 0.9), c)
    for sx in (-4.6, 4.6):
        for sy in (-1.5, 1.6):
            B.cone((cx + sx, cy + sy, 0), 0.16, 0.26, 1.15, M["wood_dk"], sides=10)
        B.box((cx + sx, cy, 2.8), (1.1, 4.0, 1.9), c)
    for k in range(3):
        B.box((cx - 2.75 + k * 2.75, cy + 0.3, 2.35), (2.65, 3.3, 0.65), c); B.box((cx - 2.75 + k * 2.75, cy - 1.3, 3.9), (2.65, 1.0, 2.6), c)
    B.box((cx - 3.2, cy - 0.4, 3.4), (1.5, 0.6, 1.5), M["orange"], yaw=12); B.box((cx + 3.1, cy - 0.4, 3.4), (1.5, 0.6, 1.5), M["yellow"], yaw=-14)
    B.box((cx + 1.0, cy + 1.0, 2.72), (2.4, 2.2, 0.14), _noise_mat("lo_throw", "#c8553d", "#d86a50", scale=200, rough=0.97)); B.box((cx + 1.0, cy + 2.05, 2.0), (2.4, 0.14, 1.4), _noise_mat("lo_throw", "#c8553d", "#d86a50", scale=200, rough=0.97))
    for (sx, sy, m) in ((-3.0, 0.9, M["red"]), (-2.2, 0.3, M["green"]), (3.2, 1.1, M["yellow"])):       # lost things under it
        B.box((cx + sx, cy + sy, 0.14), (0.3, 0.8, 0.24), m, yaw=sx * 20); B.box((cx + sx + 0.2, cy + sy + 0.35, 0.14), (0.55, 0.3, 0.24), m, yaw=sx * 20)
    for k in range(34):
        B.box((cx + rng.uniform(-4.2, 4.2), cy + rng.uniform(0.2, 2.6), 0.13), (0.12, 0.1, 0.06), M["orange"] if k % 3 else M["cream"], yaw=k * 40)
    B.sphere((cx + 2.2, cy + 1.4, 0.32), 0.3, M["blue"], seg=12, rings=8); B.box((cx - 1.0, cy + 0.6, 0.12), (0.9, 0.65, 0.04), M["white"], yaw=20)
    # shoes by the door
    for k, m in enumerate((M["blue"], M["red"], M["dark"])):
        for s_ in (0, 0.55):
            B.box((ox + 4.0 + k * 1.35 + s_, BY + 1.5, 0.22), (0.45, 1.15, 0.36), m); B.box((ox + 4.0 + k * 1.35 + s_, BY + 1.55, 0.08), (0.5, 1.25, 0.12), M["white"])
    # lamp, side table, plant, toys, bookcase
    B.cone((ox - 11.6, -5.6, 0), 0.8, 0.5, 0.25, M["dark"], sides=16); B.box((ox - 11.6, -5.6, 3.4), (0.16, 0.16, 6.6), M["brass"])
    B.cone((ox - 11.6, -5.6, 6.4), 1.35, 0.85, 1.7, emit_mat("lo_shade", "#ffdca0", 2.0), sides=20)
    B.box((ox + 13.0, 0.0, 4.0), (1.8, 6.0, 0.25), M["wood"])
    for z in (0.3, 2.4, 4.4, 6.4, 8.2):
        B.box((ox + 12.9, 1.0, z), (1.8, 6.0, 0.2), M["wood"])
    for sy in (-2.0, 4.0):
        B.box((ox + 12.9, sy, 4.2), (1.8, 0.2, 8.2), M["wood"])
    B.box((ox + 13.75, 1.0, 4.2), (0.1, 6.0, 8.2), M["wood_dk"])
    for r, z in enumerate((0.4, 2.5, 4.5, 6.5)):
        y = -1.7
        while y < 3.4:
            w = rng.uniform(0.25, 0.45); hh = rng.uniform(1.1, 1.6)
            if rng.random() < 0.85:
                B.box((ox + 12.7, y + w / 2, z + hh / 2), (1.1, w * 0.92, hh), (M["red"], M["blue"], M["green"], M["yellow"], M["purple"], M["cream"])[rng.randrange(6)])
            y += w
    for (x, y, s_, m) in ((3.4, 4.6, 0.7, M["red"]), (4.2, 4.8, 0.7, M["blue"]), (3.8, 4.7, 0.7, M["yellow"])):
        B.box((ox + x, y, 0.45 + (0.72 if m is M["yellow"] else 0)), (s_, s_, s_), m, yaw=x * 20)
    B.cone((ox + 2.3, -6.6, 0), 0.75, 0.95, 1.5, M["pot"], sides=16)
    for k in range(14):
        a = k * 0.9
        B.sphere((ox + 2.3 + math.cos(a) * 0.5, -6.6 + math.sin(a) * 0.5, 2.0 + (k % 4) * 0.42), 0.5, M["plant"], seg=8, rings=5, jitter=rng)
    B.build()
    C = Batch("lo_lr_ceil")                                                     # ceiling lamp and beams
    for x in (-9, 0, 9):
        C.box((ox + x, 2, H - 0.35), (0.7, 20, 0.7), M["wood"])
    C.box((ox, 2.0, H - 1.4), (0.12, 0.12, 1.6), M["brass"]); C.cone((ox, 2.0, H - 2.9), 1.7, 0.7, 0.8, M["orange"], sides=22); C.sphere((ox, 2.0, H - 2.9), 0.5, emit_mat("lo_bulb", "#fff0c0", 5.0), seg=12, rings=8)
    cutaway(C.build(shadows=False), (ox, 2, H), (0, 0, -1))
    # dragged in for the night
    put("lo_trampoline", ox - 12.5, 9.8, 3.4, yaw=0, ry=72, sc=0.95); put("bike", ox + 11.4, -3.4, 0.05, yaw=8); put("lo_trashcan", ox - 12.2, -2.2, 0.05, sc=0.95)
    put("lo_flamingo", ox - 9.9, -1.2, 0.05, yaw=-30, sc=0.9)
    if night:
        point((ox - 11.4, -3.8, 7.0), "#ffc27a", 900.0, 0.7); point((ox + 6, 4, 9.0), "#ffc98a", 800.0, 1.5); point((ox - 4.5, 0.5, 9.5), "#b8c4ff", 340.0, 2.0)
        point((ox - 4.0, 3.5, 2.0), "#ffd9a8", 60.0, 1.5)
    else:
        K.area_light((ox, 3.0, H - 0.6), (20, 14), 1050.0, "#fff2dc", shadow=False); point((ox - 4.5, -4.5, 8.5), "#fff0c8", 260.0, 1.5); point((ox - 11.4, -3.8, 7.0), "#ffc27a", 160.0, 0.7)


def gnomes(M, rng, ox=70.0):
    BY, FY = -8.0, 12.0
    paper = _noise_mat("lo_gn_paper", "#51669e", "#5a70aa", scale=40, rough=0.95)
    QH._room("lo_gn", ox - 14, ox + 14, BY, FY, paper, M["trim"], holes=[("back", ox + 5.0, ox + 10.0, 5.6, 10.2)])
    outside(ox, ox + 5.0, ox + 10.0, 5.6, 10.2, BY, True, "gn")
    W, wl = BR.wall_batch("lo_gn_w", "back", ox)
    window(W, M, ox + 5.0, ox + 10.0, 5.6, 10.2, BY + 0.1, _noise_mat("lo_cur2", "#c25a4a", "#d06a58", scale=60, rough=0.95, bump=0.3))
    st = emit_mat("lo_wstar", "#ffe9a0", 0.9)
    for k in range(30):
        x, z = -13 + (k * 5.3) % 17.0, 5.6 + (k * 2.9) % 6.4
        if x > 3.6:
            continue
        W.box((ox + x, BY + 0.06, z), (0.32, 0.05, 0.32), st, yaw=0)
    W.box((ox - 4.0, BY + 0.4, 6.9), (7.0, 0.9, 0.22), M["wood"])                                     # shelf of tiny things
    for k in range(9):
        W.cone((ox - 7.0 + k * 0.75, BY + 0.5, 7.02), 0.24, 0.02, 0.6 + 0.12 * (k % 3), (M["red"], M["green"], M["purple"], M["blue"])[k % 4], sides=12)
    photo(W, M, "lo_family1.png", ox - 11.2, BY + 0.12, 7.6, 2.2, 1.7, 2)
    BR.finish((W, wl))
    B = Batch("lo_gn")
    seams(B, ox)
    B.box((ox, 2, 0.02), (28, 20, 0.04), QS.wood_mat("lo_gn_floor", "#6a4a30", "#80593a", scale=0.8, rough=0.55))
    for j, (r, c) in enumerate(((5.6, "#d8a24a"), (4.7, "#8a4a6a"), (3.8, "#e8c88a"), (2.6, "#4a7f7a"))):
        B.cone((ox - 1, 4.2, 0.04 + j * 0.02), r, r, 0.03, _noise_mat("lo_grug%d" % j, c, c, scale=300, rough=0.97), sides=40)
    quilts = ("#d9443a", "#3f7fd1", "#4fae5a", "#f2c94c", "#8a5cc7")
    for k in range(5):
        x = ox - 9.2 + k * 3.55
        wd, y0, y1 = 2.7, -7.6, -3.0
        B.box((x, (y0 + y1) / 2, 0.75), (wd, y1 - y0, 0.5), M["wood_lt"]); B.box((x, y0 + 0.1, 1.6), (wd + 0.2, 0.25, 2.8), M["wood"]); B.box((x, y1, 1.0), (wd + 0.2, 0.25, 1.6), M["wood"])
        for sx in (-1, 1):
            B.sphere((x + sx * wd / 2, y0 + 0.1, 3.1), 0.24, M["brass"], seg=10, rings=6); B.sphere((x + sx * wd / 2, y1, 1.9), 0.2, M["brass"], seg=10, rings=6)
        B.box((x, (y0 + y1) / 2, 1.15), (wd - 0.15, y1 - y0 - 0.3, 0.4), M["white"]); B.box((x, y0 + 1.05, 1.5), (1.9, 1.2, 0.4), M["cream"])
        q = _noise_mat("lo_q%d" % k, quilts[k], quilts[k], scale=200, rough=0.97, bump=0.3)
        B.box((x, y1 - 1.42, 1.95), (wd + 0.05, 2.65, 1.4), q); B.box((x, y1 - 2.6, 1.98), (wd + 0.1, 0.4, 1.4), M["white"])          # tucked in up to the chin
        for a in range(3):
            for b in range(3):
                B.box((x - 0.8 + a * 0.8, y1 - 0.5 - b * 0.8, 2.67), (0.4, 0.4, 0.05), M["cream"], yaw=45)
        for s_ in (-0.25, 0.25):                                                                       # tiny slippers
            B.box((x + s_ + 0.2, y1 + 0.75, 0.16), (0.32, 0.6, 0.22), (M["red"], M["blue"], M["green"], M["yellow"], M["purple"])[k])
        put(("lo_gnome_a", "lo_gnome_b", "lo_gnome_c")[k % 3], x, y1 - 2.15, 2.0, rx=60)
    for x in (-11.7, 8.6):                                                                             # night stands and lamps
        B.box((ox + x, -6.6, 1.0), (1.9, 1.9, 2.0), M["wood_dk"]); B.cone((ox + x, -6.6, 2.0), 0.4, 0.2, 0.9, M["orange"], sides=14); B.cone((ox + x, -6.6, 2.8), 0.9, 0.5, 1.0, emit_mat("lo_shade2", "#ffd48a", 3.0), sides=18)
    for k in range(4):                                                                                 # basket of tiny hats, stacked books, watering can
        B.box((ox + 11.6, -2.6, 0.2 + k * 0.34), (1.6 - k * 0.12, 1.2, 0.3), (M["blue"], M["red"], M["green"], M["yellow"])[k], yaw=k * 9)
    B.cone((ox + 11.0, 1.0, 0), 0.9, 0.7, 1.4, M["green"], sides=16); B.box((ox + 10.0, 1.0, 1.2), (1.2, 0.2, 0.2), M["green"], yaw=0)
    B.box((ox - 12.4, 0.5, 1.4), (2.0, 5.0, 2.8), M["wood"]); B.box((ox - 12.0, 0.5, 3.0), (1.6, 4.2, 0.5), M["cream"])
    B.build()
    point((ox - 11.4, -5.0, 5.0), "#ffc27a", 420.0, 0.6); point((ox + 8.4, -5.0, 5.0), "#ffc27a", 420.0, 0.6); point((ox - 2, 3.5, 10.0), "#ffdcae", 700.0, 2.0); point((ox + 7.5, -5, 9), "#a9b8ff", 160.0, 1.0)


def bedroom(M, rng, ox=130.0):
    BY, FY = -8.0, 12.0
    paper = _noise_mat("lo_bd_paper", "#3f7f9a", "#488aa6", scale=40, rough=0.95)
    QH._room("lo_bd", ox - 14, ox + 14, BY, FY, paper, M["trim"], holes=[("back", ox + 4.4, ox + 10.0, 5.0, 10.4)])
    outside(ox, ox + 4.4, ox + 10.0, 5.0, 10.4, BY, True, "bd")
    W, wl = BR.wall_batch("lo_bd_w", "back", ox)
    window(W, M, ox + 4.4, ox + 10.0, 5.0, 10.4, BY + 0.1, _noise_mat("lo_cur3", "#f2c94c", "#f6d468", scale=60, rough=0.95, bump=0.3))
    for k in range(22):
        W.box((ox - 12.5 + (k * 4.7) % 15, BY + 0.06, 8.4 + (k * 1.9) % 3.8), (0.28, 0.05, 0.28), emit_mat("lo_wstar2", "#d8ffb0", 1.6))
    photo(W, M, "lo_drawing.png", ox - 6.4, BY + 0.12, 6.4, 2.6, 1.95, -2); photo(W, M, "lk_poster4.png", ox - 10.2, BY + 0.12, 6.3, 1.9, 2.4, 1)
    W.box((ox, BY + 0.5, 7.7), (5.4, 0.9, 0.2), M["wood_lt"])
    W.sphere((ox - 2.0, BY + 0.55, 8.2), 0.42, M["orange"], seg=14, rings=8); W.box((ox - 0.9, BY + 0.55, 8.1), (0.7, 0.6, 0.6), M["green"]); W.cone((ox + 0.3, BY + 0.55, 7.8), 0.3, 0.1, 1.0, M["yellow"], sides=14)
    for k in range(4):
        W.box((ox + 1.2 + k * 0.3, BY + 0.55, 8.3), (0.26, 0.6, 1.0 + 0.1 * (k % 2)), (M["red"], M["blue"], M["cream"], M["purple"])[k])
    BR.finish((W, wl))
    B = Batch("lo_bd")
    seams(B, ox)
    B.box((ox, 2, 0.02), (28, 20, 0.04), QS.wood_mat("lo_bd_floor", "#80593a", "#966c48", scale=0.8, rough=0.55))
    B.box((ox + 1, 4.5, 0.06), (13, 7.5, 0.05), _noise_mat("lo_brug", "#d9443a", "#e2554a", scale=300, rough=0.97)); B.box((ox + 1, 4.5, 0.08), (11.4, 6, 0.05), _noise_mat("lo_brug2", "#f2c94c", "#f5d060", scale=300, rough=0.97))
    # bed: head against the back wall
    B.box((ox, -3.0, 1.1), (6.6, 9.6, 1.0), M["wood"]); B.box((ox, -7.6, 3.0), (7.0, 0.5, 5.6), M["wood"]); B.box((ox, 1.9, 1.7), (7.0, 0.4, 2.6), M["wood"])
    for sx in (-1, 1):
        B.sphere((ox + sx * 3.4, -7.6, 6.0), 0.4, M["yellow"], seg=12, rings=8); B.sphere((ox + sx * 3.4, 1.9, 3.2), 0.36, M["yellow"], seg=12, rings=8)
    B.box((ox, -3.0, 2.05), (6.3, 9.2, 1.0), M["white"]); B.box((ox, -6.2, 2.75), (4.6, 1.9, 0.35), M["cream"])
    for i in range(4):                                                                                 # noob patchwork quilt
        for j in range(4):
            B.box((ox - 2.46 + i * 1.64, -2.0 + j * 1.05, 3.62), (1.62, 1.03, 1.64), _noise_mat("lo_nq%d" % ((i + j) % 3), ("#d9443a", "#f2c94c", "#3f7fd1")[(i + j) % 3], ("#e2554a", "#f5d060", "#4c8cdc")[(i + j) % 3], scale=200, rough=0.97, bump=0.3))
    B.box((ox, -2.7, 3.7), (6.6, 0.55, 1.6), M["white"])
    # night stand, lamp, clock, glass of water; toy box, blocks, ball; Biscuit's bed that he never uses
    B.box((ox - 5.2, -6.4, 1.3), (2.2, 2.2, 2.6), M["wood_dk"]); B.box((ox - 5.2, -5.28, 1.6), (1.8, 0.06, 0.9), M["wood"]); B.sphere((ox - 5.2, -5.2, 1.6), 0.13, M["brass"], seg=8, rings=6)
    B.cone((ox - 5.5, -6.6, 2.6), 0.4, 0.25, 0.8, M["blue"], sides=14); B.cone((ox - 5.5, -6.6, 3.3), 0.95, 0.55, 1.1, emit_mat("lo_shade3", "#ffd48a", 3.0), sides=18)
    B.box((ox - 4.6, -5.8, 2.9), (0.8, 0.4, 0.5), M["dark"]); B.box((ox - 4.6, -5.58, 2.9), (0.6, 0.03, 0.28), emit_mat("lo_dig", "#ff5a4a", 2.0))
    B.cone((ox + 6.6, 0.6, 0.05), 1.9, 2.1, 0.7, M["blue"], sides=26); B.cone((ox + 6.6, 0.6, 0.5), 1.5, 1.5, 0.3, M["cream"], sides=24)
    B.box((ox + 11.4, -5.6, 1.3), (3.2, 2.6, 2.6), M["red"]); B.box((ox + 11.4, -6.6, 3.4), (3.2, 0.3, 2.2), M["red"], yaw=0)
    for (x, y, z, r, m) in ((10.8, -5.4, 2.9, 0.6, M["yellow"]), (12.0, -5.7, 2.9, 0.55, M["green"]), (11.5, -5.0, 3.0, 0.45, M["purple"]), (9.0, 3.0, 0.75, 0.7, M["orange"])):
        B.sphere((ox + x, y, z), r, m, seg=16, rings=10)
    for (x, y, z, m) in ((-6.0, 3.0, 0.4, M["red"]), (-6.9, 3.2, 0.4, M["blue"]), (-6.45, 3.1, 1.2, M["yellow"])):
        B.box((ox + x, y, z), (0.8, 0.8, 0.8), m, yaw=x * 10)
    B.build()
    put("lo_bowl", ox + 4.7, -2.6, 0.05, yaw=-20)
    point((ox - 5.3, -4.9, 5.2), "#ffc27a", 520.0, 0.6); point((ox + 5.4, -3.5, 8.5), "#a9b8ff", 420.0, 1.5); point((ox, 5.0, 10.0), "#c8ccff", 520.0, 2.0)


def chair(B, M, x, y, yaw, col):
    """seat top 1.75; the sitter faces yaw (0 = +y)"""
    a = math.radians(yaw)
    f = lambda dx, dy: (x + dx * math.cos(a) - dy * math.sin(a), y + dx * math.sin(a) + dy * math.cos(a))
    px, py = f(0, 0); B.box((px, py, 1.62), (2.1, 2.0, 0.26), M["wood_lt"], yaw=yaw); B.box((px, py, 1.72), (1.8, 1.7, 0.1), col, yaw=yaw)
    for sx in (-0.9, 0.9):
        for sy in (-0.85, 0.85):
            px, py = f(sx, sy); B.box((px, py, 0.76), (0.22, 0.22, 1.5), M["wood_lt"], yaw=yaw)
        px, py = f(sx, -0.95); B.box((px, py, 3.2), (0.22, 0.22, 3.2), M["wood_lt"], yaw=yaw)
    for z in (2.7, 3.5, 4.4):
        px, py = f(0, -0.95); B.box((px, py, z), (1.8, 0.14, 0.42), M["wood_lt"], yaw=yaw)


def kitchen(M, rng, ox=200.0):
    BY, FY = -12.0, 12.0
    paper = _noise_mat("lo_kt_paper", "#f6dc8e", "#f8e29c", scale=40, rough=0.95)
    QH._room("lo_kt", ox - 14, ox + 14, BY, FY, paper, M["trim"], holes=[("back", ox - 3.4, ox + 3.4, 5.6, 10.4)])
    outside(ox, ox - 3.4, ox + 3.4, 5.6, 10.4, BY, False, "kt")
    W = Batch("lo_kt_w")
    window(W, M, ox - 3.4, ox + 3.4, 5.6, 10.4, BY + 0.1, _noise_mat("lo_cur4", "#d9544a", "#e2645a", scale=60, rough=0.95, bump=0.3))
    cab, cab2, top = mat("lo_cab", "#4f9a94", 0.5), mat("lo_cab2", "#5fb0a8", 0.5), mat("lo_top", "#f1e6d0", 0.35)
    W.box((ox - 2.0, BY + 1.3, 1.6), (19.0, 2.6, 3.2), cab); W.box((ox - 2.0, BY + 1.35, 3.32), (19.4, 2.9, 0.24), top)
    for k in range(8):
        W.box((ox - 10.2 + k * 2.35, BY + 2.64, 1.65), (2.1, 0.08, 2.6), cab2); W.sphere((ox - 9.5 + k * 2.35, BY + 2.75, 2.5), 0.13, M["brass"], seg=8, rings=6)
    W.box((ox, BY + 1.4, 3.46), (3.2, 1.9, 0.1), M["metal"]); W.box((ox, BY + 0.6, 4.2), (0.18, 0.18, 1.4), M["metal"]); W.box((ox, BY + 1.1, 4.85), (0.18, 1.0, 0.18), M["metal"])
    for k in range(4):
        W.cone((ox - 2.6 + k * 1.75, BY + 0.35, 5.62), 0.3, 0.4, 0.55, M["pot"], sides=12); W.sphere((ox - 2.6 + k * 1.75, BY + 0.35, 6.35), 0.42, M["plant"], seg=10, rings=6, jitter=rng)
    for sx in (-1, 1):
        for k in range(2):
            x = ox + sx * (6.6 + k * 2.7)
            if x > ox + 8.6:
                continue
            W.box((x, BY + 0.9, 8.4), (2.6, 1.8, 3.6), cab); W.box((x, BY + 1.84, 8.4), (2.2, 0.08, 3.1), cab2); W.sphere((x + 0.8, BY + 1.95, 7.3), 0.13, M["brass"], seg=8, rings=6)
    # stove with a pan of pancakes and a kettle; toaster; fruit
    W.box((ox - 6.6, BY + 1.4, 3.5), (3.4, 2.4, 0.14), M["dark"]); W.box((ox - 6.6, BY + 2.72, 1.6), (3.0, 0.1, 2.2), M["dark"]); W.box((ox - 6.6, BY + 2.85, 2.8), (2.6, 0.14, 0.14), M["metal"])
    W.cone((ox - 7.3, BY + 1.6, 3.6), 0.8, 0.95, 0.3, M["dark"], sides=18); W.box((ox - 7.3, BY + 2.8, 3.8), (0.2, 1.4, 0.15), M["dark"]); W.cone((ox - 7.3, BY + 1.6, 3.8), 0.6, 0.6, 0.12, mat("lo_pck", "#d9964a", 0.8), sides=16)
    W.cone((ox - 5.7, BY + 1.3, 3.6), 0.7, 0.5, 1.0, M["red"], sides=16); W.sphere((ox - 5.7, BY + 1.3, 4.65), 0.16, M["dark"], seg=8, rings=6)
    W.box((ox + 4.2, BY + 1.3, 4.0), (1.7, 1.0, 1.2), M["metal"]); W.box((ox + 4.0, BY + 1.3, 4.7), (0.9, 0.22, 0.5), mat("lo_toast", "#c98a4a", 0.9))
    W.cone((ox + 7.4, BY + 1.4, 3.44), 0.6, 1.0, 0.5, M["wood_lt"], sides=16)
    for k in range(5):
        W.sphere((ox + 7.4 + math.cos(k * 1.3) * 0.45, BY + 1.4 + math.sin(k * 1.3) * 0.45, 4.1), 0.36, (M["red"], M["orange"], M["green"])[k % 3], seg=12, rings=8)
    # fridge: the drawing, magnets, calendar
    W.box((ox + 10.6, BY + 1.7, 4.2), (4.0, 3.3, 8.4), mat("lo_fr", "#e9eef0", 0.3)); W.box((ox + 10.6, BY + 3.37, 5.5), (3.9, 0.04, 0.08), M["metal"])
    for (z, h) in ((7.0, 1.6), (4.2, 1.8)):
        W.box((ox + 9.1, BY + 3.55, z), (0.18, 0.18, h), M["metal"])
    SR.wall_img("lo_drawing.png", ox + 10.95, BY + 3.42, 6.9, 2.3, 1.75, facing="-y", strength=0.15, tilt=-3); SR.wall_img("lo_calendar.png", ox + 10.3, BY + 3.42, 4.1, 1.4, 1.8, facing="-y", strength=0.12)
    for k, (dx, dz) in enumerate(((0.0, 7.65), (1.0, 7.7), (0.95, 4.6), (1.55, 3.6), (1.4, 4.9))):
        W.sphere((ox + 10.3 + dx, BY + 3.47, dz), 0.13, (M["red"], M["yellow"], M["blue"], M["green"], M["purple"])[k], seg=8, rings=6, scale=(1, 0.5, 1))
    cutaway(W.build(), (ox, BY, 0), (0, 1, 0))
    B = Batch("lo_kt")
    f1, f2 = mat("lo_f1", "#f3ead6", 0.35), mat("lo_f2", "#8fc4bd", 0.35)
    for i in range(14):
        for j in range(16):
            B.box((ox - 13 + i * 2, BY + 1 + j * 2, 0.02), (2, 2, 0.04), f1 if (i + j) % 2 else f2)
    tw = QS.wood_mat("lo_table", "#b5793f", "#c98b50", scale=1.0, rough=0.4)
    B.box((ox, -1.2, 2.95), (10.6, 4.6, 0.3), tw)
    for sx in (-4.8, 4.8):
        for sy in (-1.9, 1.9):
            B.box((ox + sx, -1.2 + sy, 1.4), (0.35, 0.35, 2.8), tw)
    chair(B, M, ox - 2.0, -4.6, 0, M["red"]); chair(B, M, ox + 2.0, -4.6, 0, M["purple"]); chair(B, M, ox - 6.8, -1.2, -90, M["yellow"]); chair(B, M, ox + 6.8, -1.2, 90, M["blue"])
    # a little backpack still hangs on the empty chair, a raincoat-yellow ribbon on it
    B.box((ox + 3.35, -5.45, 3.75), (0.75, 1.0, 1.5), M["pink"]); B.box((ox + 3.4, -4.88, 3.45), (0.6, 0.25, 0.75), M["purple"]); B.box((ox + 3.35, -5.45, 4.55), (0.8, 1.05, 0.16), M["purple"])
    B.box((ox + 2.95, -5.5, 4.75), (0.6, 0.14, 0.14), M["purple"]); B.sphere((ox + 3.4, -4.7, 3.5), 0.12, M["yellow"], seg=10, rings=6)
    # four places laid: plates, pancakes on three, juice, forks; a cup with a straw waiting at the fourth
    pc, sy_, bt = mat("lo_pck", "#d9964a", 0.8), mat("lo_syr", "#7a3a12", 0.15), mat("lo_but", "#ffe27a", 0.5)
    for n, (px, py) in enumerate(((-2.0, -2.5), (2.0, -2.5), (-4.3, -0.9), (4.3, -0.9))):
        B.cone((ox + px, py, 3.1), 0.75, 0.9, 0.08, M["white"], sides=24)
        if n != 1:
            for k in range(4):
                B.cone((ox + px, py, 3.18 + k * 0.17), 0.62 - 0.02 * k, 0.62 - 0.02 * k, 0.15, pc, sides=20)
            B.cone((ox + px, py, 3.86), 0.46, 0.4, 0.05, sy_, sides=16); B.box((ox + px, py, 3.95), (0.26, 0.26, 0.14), bt, yaw=20)
        gx = px + (1.25 if px < 0 else -1.25) * (-1 if abs(px) < 3 else 1)       # cups on the outside: the pup shows between
        B.cone((ox + gx, py + 0.2, 3.1), 0.26, 0.32, 0.85, M["orange"] if n != 1 else M["purple"], sides=14)
        if n == 1:
            B.box((ox + gx + 0.08, py + 0.2, 4.2), (0.07, 0.07, 0.8), M["white"])
        B.box((ox + px + 1.05 * (-1 if px < 0 else 1) * (-1 if abs(px) < 3 else 1), py, 3.12), (0.1, 1.0, 0.04), M["metal"])
    B.cone((ox - 4.3, 0.55, 3.1), 0.28, 0.2, 1.0, sy_, sides=14)
    B.cone((ox + 2.7, 0.45, 3.1), 0.7, 0.9, 0.3, M["blue"], sides=20)                                  # berries in a low bowl
    for k in range(9):
        B.sphere((ox + 2.7 + math.cos(k * 2.4) * 0.09 * k ** 0.8, 0.45 + math.sin(k * 2.4) * 0.09 * k ** 0.8, 3.46), 0.2, M["red"] if k % 3 else M["purple"], seg=10, rings=6)
    W2 = ox + 2.4                                                                                    # flowers on the counter
    B.cone((W2, BY + 1.6, 3.44), 0.4, 0.3, 1.0, M["white"], sides=18)
    for k in range(5):
        B.box((W2 + math.cos(k * 1.26) * 0.16, BY + 1.6 + math.sin(k * 1.26) * 0.16, 4.9), (0.05, 0.05, 0.9), M["plant"]); B.sphere((W2 + math.cos(k * 1.26) * 0.3, BY + 1.6 + math.sin(k * 1.26) * 0.3, 5.4), 0.24, (M["red"], M["yellow"], M["pink"])[k % 3], seg=10, rings=6)
    B.box((ox + 5.3, BY + 1.5, 4.1), (0.95, 0.4, 1.35), M["yellow"])
    # hanging lamp and side dresser
    C = Batch("lo_kt_ceil")
    for x in (-9, -3, 3, 9):
        C.box((ox + x, 6, H - 0.35), (0.6, 36, 0.7), M["wood_lt"])
    C.box((ox, 18, H + 0.1), (28, 12.6, 0.3), M["trim"])                     # the ceiling carries on over the camera
    cutaway(C.build(shadows=False), (ox, 0, H), (0, 0, -1))
    B.box((ox, -1.2, 11.4), (0.06, 0.06, 3.2), M["dark"]); B.cone((ox, -1.2, 9.0), 1.5, 0.4, 0.9, M["red"], sides=22); B.sphere((ox, -1.2, 9.0), 0.35, emit_mat("lo_bulb", "#fff0c0", 5.0), seg=12, rings=8)
    for (x, c) in ((-12.7, M["wood"]), (12.8, M["wood"])):
        B.box((ox + x, -1.0, 1.7), (2.0, 6.0, 3.4), c)
        for k in range(4):
            B.cone((ox + x, -3.0 + k * 1.4, 3.4), 0.5, 0.4, 0.9, (M["blue"], M["cream"], M["green"], M["orange"])[k], sides=14)
    B.build()
    SR.wall_img("lo_cereal.png", ox + 5.3, BY + 1.71, 4.1, 0.93, 1.33, facing="-y", strength=0.15)
    put("lo_bowl", ox - 8.0, 2.6, 0.05, yaw=15)
    K.area_light((ox, 3.0, H - 0.6), (20, 14), 1150.0, "#fff4de", shadow=False); point((ox, -8.5, 9.0), "#fff0c0", 420.0, 1.5); point((ox + 5, 7, 8), "#ffe2b8", 260.0, 2.0)


def build(rng, lk):
    M = BR.mats()
    plane("lo_under", -60, -60, 290, 60, -0.05, mat("lo_under", "#3a3430", 0.9))
    living(M, rng, "night" in str(lk.get("name", "")))
    gnomes(M, rng)
    bedroom(M, rng)
    kitchen(M, rng)
