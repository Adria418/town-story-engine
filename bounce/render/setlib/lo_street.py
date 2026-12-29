"""lo_street: the town of LEFT OUTSIDE (2026-12-29; metadata in lo_street.json). The realistic street of quiet_street
(sidewalk y -1..4, street y 6..26, houses at y -16 every 38 studs, Milo's at x 0) plus the things that belong to this
town: NOTHING OUTSIDE AFTER DARK lawn signs, a notice board at (-20, -1.6), porch lamps, power lines, hydrant,
hopscotch chalk, flower beds, a basketball hoop, and at night a moon, stars and noticeable low fog. Loose things
(bikes, bins, toys) are NOT part of the set: people drag them in, so beats add them as props."""
import importlib.util
import math
import os

import bpy

import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, point

_d = os.path.dirname(__file__)


def _load(n, f):
    sp = importlib.util.spec_from_file_location(n, os.path.join(_d, f))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


QS = _load("qs_base_lo", "quiet_street.py")
SR = _load("sr_base_lo", "sus_rooms.py")
_house = QS.house
QS.house = lambda *a, **k: _house(*a, **dict(k, glow=True))          # somebody is home everywhere


_tree = QS.tree
QS.tree = lambda B, M, rng, x, y, s=1.0: None if (y == 36.5 and abs(x) < 1) else _tree(B, M, rng, x, y, s)   # the camera stands there


def sign(B, x, y, sc=1.0):
    w, h = 4.4 * sc, 3.08 * sc
    wood = QS.wood_mat("lo_post", "#6a4a30", "#8a6442", scale=2.0)
    for sx in (-1, 1):
        B.box((x + sx * w * 0.36, y - 0.1, 1.6 * sc), (0.28, 0.28, 3.2 * sc), wood)
    z = 1.5 * sc + h / 2
    B.box((x, y, z), (w + 0.35, 0.2, h + 0.35), wood)
    SR.wall_img("lo_sign.png", x, y + 0.115, z, w, h, facing="-y", strength=0.22)


def build(rng, lk):
    name = str(lk.get("name", ""))
    night, dusk = "night" in name, "dusk" in name
    QS.build(rng, lk)
    M = dict(iron=mat("lo_iron", "#22252b", 0.4), wood=QS.wood_mat("lo_post", "#6a4a30", "#8a6442", scale=2.0),
             red=mat("lo_red", "#d0352b", 0.45), white=mat("lo_white", "#f3f1ea", 0.6), cork=_noise_mat("lo_cork", "#b98a56", "#c99a66", scale=200, rough=0.95),
             warm=emit_mat("lo_warm", "#ffcf87", 7.0 if night else 4.0), chalk1=mat("lo_ch1", "#f7b7d0", 0.95), chalk2=mat("lo_ch2", "#bfe3ff", 0.95), chalk3=mat("lo_ch3", "#fff0a8", 0.95),
             stone=_noise_mat("lo_stone", "#9a968e", "#b4b0a8", scale=80, rough=0.95, bump=0.4), mat_=_noise_mat("lo_mat", "#7a4a2a", "#8f5a36", scale=300, rough=0.98),
             water=mat("lo_water", "#6fb8d8", 0.05, spec=0.8), orange=mat("lo_or", "#f08a3a", 0.6), pumpkin=mat("lo_yel", "#ffd24a", 0.6), stem=mat("lo_stem", "#3f7a34", 0.8), soil=mat("lo_soil", "#4a3020", 0.98))
    B = Batch("lo_extra")
    for x in (-5.4, 33.0, -43.0, 70.0):
        sign(B, x, -1.55)
    # the notice board (LOST IT? CALL ITS NAME!) on the sidewalk's edge
    nx, ny = -20.0, -1.55
    for sx in (-1, 1):
        B.box((nx + sx * 3.6, ny - 0.1, 4.0), (0.4, 0.4, 8.0), M["wood"])
    B.box((nx, ny, 5.0), (7.4, 0.3, 5.8), M["wood"]); B.box((nx, ny + 0.12, 5.0), (6.8, 0.15, 5.2), M["cork"])
    for sy in (-1, 1):
        B.box((nx, ny + sy * 0.55, 8.35), (8.6, 1.3, 0.2), M["wood"], pitch=0) if False else B.box((nx, ny + sy * 0.5, 8.3), (8.6, 1.2, 0.22), M["wood"])
    SR.wall_img("lo_poster.png", nx, ny + 0.22, 5.0, 3.7, 4.8, facing="-y", strength=0.3)
    for k, (dx, dz, w, h) in enumerate(((-2.6, 6.3, 1.2, 1.5), (-2.6, 4.2, 1.2, 1.4), (2.6, 6.1, 1.2, 1.6), (2.6, 4.1, 1.1, 1.4))):
        B.box((nx + dx, ny + 0.22, dz), (w, 0.04, h), (M["white"], M["chalk3"], M["chalk2"], M["white"])[k])
        for j in range(4):
            B.box((nx + dx, ny + 0.25, dz + 0.4 - j * 0.24), (w * 0.7, 0.02, 0.07), M["iron"])
        B.sphere((nx + dx, ny + 0.28, dz + h / 2 - 0.12), 0.09, M["red"], seg=8, rings=5)
    # every home: porch lamps beside the door, a mat, pots, stepping stones, number plaque
    for k in range(-3, 4):
        x = k * 38.0
        for sx in (-1, 1):
            B.box((x + sx * 2.9, -15.75, 6.0), (0.5, 0.4, 0.9), M["iron"]); B.box((x + sx * 2.9, -15.6, 5.95), (0.34, 0.34, 0.6), M["warm"])
            B.cone((x + sx * 3.2, -14.2, 0.1), 0.6, 0.8, 1.2, M["orange"], sides=16)
            for j in range(6):
                a = j * 1.05
                B.box((x + sx * 3.2 + math.cos(a) * 0.35, -14.2 + math.sin(a) * 0.35, 1.7), (0.08, 0.08, 1.0), M["stem"])
                B.sphere((x + sx * 3.2 + math.cos(a) * 0.4, -14.2 + math.sin(a) * 0.4, 2.2 + 0.12 * (j % 3)), 0.24, (M["red"], M["pumpkin"], M["white"])[j % 3], seg=8, rings=6)
        B.box((x, -13.6, 0.24), (2.8, 1.5, 0.1), M["mat_"])
        for j in range(5):
            B.cone((x + 5.5 + j * 1.6, -12.5 + (j % 2) * 0.7, 0.0), 0.62, 0.55, 0.1, M["stone"], sides=10)
        if abs(k) < 2 and (night or dusk):
            point((x, -11.5, 6.0), "#ffc27a", 420.0 if night else 260.0, 0.8)
        # flowers along the fence
        for j in range(16):
            fx = x + (-1 if j % 2 else 1) * (4.6 + (j // 2) * 1.65)
            B.box((fx, -3.2, 0.5), (0.07, 0.07, 1.0), M["stem"])
            B.sphere((fx, -3.2, 1.1), 0.26, (M["pumpkin"], M["red"], M["white"], M["orange"])[(j + k) % 4], seg=8, rings=6)
    # hydrant, power poles and wires, a bird bath, hoop, hopscotch
    B.cone((25.5, 4.2, 0.2), 0.5, 0.45, 2.0, M["red"], sides=14); B.sphere((25.5, 4.2, 2.25), 0.5, M["red"], seg=12, rings=8)
    B.box((25.5, 4.2, 1.6), (1.5, 0.4, 0.4), M["red"])
    for k in range(-3, 4):
        px = k * 38.0 + 19
        B.box((px, 28.6, 11.0), (0.6, 0.6, 22.0), M["wood"]); B.box((px, 28.6, 20.0), (0.35, 5.0, 0.35), M["wood"])
        for sy in (-2, 0, 2):
            for j in range(8):
                u0, u1 = j / 8, (j + 1) / 8
                z0, z1 = 20.2 - 6 * u0 * (1 - u0), 20.2 - 6 * u1 * (1 - u1)
                B.box((px + (u0 + u1) * 19, 28.6 + sy, (z0 + z1) / 2), (4.85, 0.07, 0.07), M["iron"])
    B.cone((13.0, -9.0, 0), 0.8, 0.35, 0.4, M["stone"], sides=14); B.cone((13.0, -9.0, 0.4), 0.3, 0.3, 2.0, M["stone"], sides=12)
    B.cone((13.0, -9.0, 2.4), 0.6, 1.4, 0.5, M["stone"], sides=18); B.cone((13.0, -9.0, 2.86), 1.2, 1.2, 0.06, M["water"], sides=18)
    B.box((24.5, -14.0, 5.0), (0.4, 0.4, 10.0), M["iron"]); B.box((24.5, -13.6, 10.0), (4.2, 0.2, 2.8), M["white"]); B.box((24.5, -13.48, 9.7), (1.5, 0.04, 1.1), M["red"])
    for j in range(12):
        a = j * math.pi / 6
        B.box((24.5 + math.cos(a) * 0.8, -12.6 + math.sin(a) * 0.8, 9.1), (0.42, 0.14, 0.14), M["orange"], yaw=math.degrees(a) + 90)
    for j in range(7):
        cx = 9.0 + j * 1.5
        for o in ((-0.7, 0.7) if j in (2, 5) else (0,)):
            for (dx, dy, w, d) in ((0, 0.62, 1.3, 0.09), (0, -0.62, 1.3, 0.09), (0.62, 0, 0.09, 1.3), (-0.62, 0, 0.09, 1.3)):
                B.box((cx + dx, 1.3 + o + dy, 0.185), (w, d, 0.012), (M["chalk1"], M["chalk2"], M["chalk3"])[j % 3])
    B.build()
    if night:
        SK = Batch("lo_sky")
        star = emit_mat("lo_star", "#dfe8ff", 5.0)
        for i in range(260):
            a, e = rng.uniform(0, 2 * math.pi), rng.uniform(0.12, 1.2)
            r = 560
            s = rng.uniform(0.7, 1.7)
            SK.sphere((math.cos(a) * math.cos(e) * r, math.sin(a) * math.cos(e) * r, math.sin(e) * r), s, star, seg=6, rings=4)
        moon = emit_mat("lo_moon", "#fff3cf", 2.6); cr = emit_mat("lo_moon2", "#e8d6a4", 2.2)
        SK.sphere((-95, -420, 190), 34, moon, seg=28, rings=18)
        for (dx, dz, r) in ((-9, 8, 7), (10, -6, 9), (2, 16, 5), (-14, -10, 5)):
            SK.sphere((-95 + dx, -420 + math.sqrt(max(1, 34 ** 2 - dx * dx - dz * dz)) - 1.0, 190 + dz), r, cr, seg=14, rings=8, scale=(1, 0.18, 1))
        SK.build(shadows=False)
        F = Batch("lo_fire")
        ff = emit_mat("lo_ff", "#d8ff7a", 9.0)
        for i in range(46):
            F.sphere((rng.uniform(-45, 60), rng.uniform(-13, -3), rng.uniform(0.8, 5.0)), 0.07, ff, seg=6, rings=4)
        F.build(shadows=False)
        point((20, 12, 20), "#aab8ff", 1500.0, 5.0)
        point((-14, 10, 9), "#ffd6a0", 350.0, 2.0)
