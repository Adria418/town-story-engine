"""mr_rooms: the rooms of THE REFLECTION MOVES FIRST (2026-12-30; metadata in mr_rooms.json), cutaway rooms on one floor.
A mirror here is an OPENING in the wall with a bluish mirrored room behind it: put a second actor of the same avatar in it.
  x 0    THE BATHROOM: the big magic mirror x -4..4, z 0.7..10.7 in the back wall (glass at y -8.2; a reflection of someone at
         (x, y) stands at (x, -16.4 - y)), doorway to the hall x -12.2..-7.8, tub, sink, rubber duck
  x 60   THE BARBER SHOP: wide mirror x 53..67, z 3.6..10.6 over a counter with bottles, a red barber chair at (63, -2.4)
  x 120  THE HALLWAY OF COVERED MIRRORS: seven framed mirrors under sheets, a breakfast table at (126.5, 1.5)"""
import importlib.util
import math
import os

import bpy

import sets as S
import sets_school as K
import proplib
from sets import Batch, mat, emit_mat, _noise_mat, plane, cutaway

_d = os.path.dirname(__file__)



def point(*a, **k):
    """a warm glow without a shadow: soft lamp shadows come out speckled"""
    ob = S.point(*a, **k)
    ob.data.use_shadow = False
    return ob


def _load(n, f):
    sp = importlib.util.spec_from_file_location(n, os.path.join(_d, f))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


BR = _load("br_base_mr", "bedtime_rooms.py")
SR = _load("sr_base_mr", "sus_rooms.py")
QS, QH = BR.QS, BR.QH
H, BY, FY = 13.0, -8.0, 12.0


def put(name, x, y, z=0.0, yaw=0.0, sc=1.0):
    r = proplib.build(name)
    r.location = (x, y, z); r.rotation_euler = (0, 0, math.radians(yaw)); r.scale = (sc, sc, sc)
    return r


def tile_mat(name, c1, c2, sc=1.0):
    return S._brick_mat(name, c1, c2, "#ffffff", scale=sc)


def glass(x0, x1, z0, z1, y, frame, bulbs=False, night=False):
    """a faint cold pane with shine streaks and a thick frame"""
    G = Batch("mr_glass")
    G.box(((x0 + x1) / 2, y, (z0 + z1) / 2), (x1 - x0, 0.02, z1 - z0), emit_mat("mr_pane", "#9fd8ff", 0.5, alpha=0.10))
    G.build(shadows=False)
    st = emit_mat("mr_streak", "#ffffff", 1.2, alpha=0.20)
    w = z1 - z0
    for (sx, wd) in ((0.10, 0.34), (0.19, 0.14)):
        x = x0 + (x1 - x0) * sx
        me = bpy.data.meshes.new("mr_streak")
        me.from_pydata([(x, y + 0.03, z1 - w * 0.42), (x + wd, y + 0.03, z1 - w * 0.42), (x + wd + 1.1, y + 0.03, z1), (x + 1.1, y + 0.03, z1)], [], [(0, 1, 2, 3)])
        me.materials.append(st)
        ob = bpy.data.objects.new("mr_streak", me); S._link(ob); ob.visible_shadow = False
    B = Batch("mr_frame")
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    for s in (-1, 1):
        B.box((cx + s * ((x1 - x0) / 2 + 0.35), y + 0.35, cz), (0.8, 0.7, z1 - z0 + 1.5), frame)
        B.box((cx, y + 0.35, cz + s * ((z1 - z0) / 2 + 0.35)), (x1 - x0 + 1.5, 0.7, 0.8), frame)
        for t in (-1, 1):
            B.sphere((cx + s * ((x1 - x0) / 2 + 0.35), y + 0.75, cz + t * ((z1 - z0) / 2 + 0.35)), 0.55, frame, seg=14, rings=8)
    if bulbs:
        glow_bulbs(B, x0, x1, z0, z1, y, power=38.0 if night else 48.0, gain=0.5 if night else 1.0)
    return B


def glow_bulbs(B, x0, x1, z0, z1, y, top=True, power=60.0, gain=1.0):
    """warm make-up-mirror bulbs round the frame, their reflections just inside the glass, and the light they throw on both sides"""
    b, r = emit_mat("mr_bulb", "#ffd98a", 9.0 * gain), emit_mat("mr_bulb_r", "#ffe2a6", 4.5 * gain)
    halo = emit_mat("mr_halo", "#ffc766", 2.2 * gain, alpha=0.05)
    R = Batch("mr_bulb_refl")
    pts = [(x, z0 + 0.4 + k * (z1 - z0 - 0.8) / 7) for k in range(8) for x in (x0 - 0.35, x1 + 0.35)]
    if top:
        n = max(3, int((x1 - x0) / 1.4))
        pts += [(x0 + 0.7 + k * (x1 - x0 - 1.4) / (n - 1), z1 + 0.35) for k in range(n)]
    for (x, z) in pts:
        B.sphere((x, y + 0.80, z), 0.25, b, seg=12, rings=8)
        side = z <= z1
        rx, rz = (x + (0.75 if x < (x0 + x1) / 2 else -0.75), z) if side else (x, z - 0.75)     # what the glass shows of the same bulb
        R.sphere((rx, y - 0.55, rz), 0.17, r, seg=10, rings=6)
        for (hx, hy, hz, hr) in [(x, y + 1.02 + 0.015 * q, z, 0.30 + 0.13 * q) for q in range(5)] + [(rx, y - 0.30 + 0.015 * q, rz, 0.20 + 0.09 * q) for q in range(5)]:   # nested discs = a soft glow
            me = bpy.data.meshes.new("mr_halo")
            v = [(hx, hy, hz)] + [(hx + hr * math.cos(i * math.pi / 10), hy, hz + hr * math.sin(i * math.pi / 10)) for i in range(20)]
            me.from_pydata(v, [], [(0, 1 + (i + 1) % 20, 1 + i) for i in range(20)])
            me.materials.append(halo)
            ob = bpy.data.objects.new("mr_halo", me); S._link(ob); ob.visible_shadow = False
    R.build(shadows=False)
    zm = (z0 + z1) / 2
    for x in (x0 - 0.35, x1 + 0.35):
        for z in (zm - (z1 - z0) * 0.28, zm + (z1 - z0) * 0.28):
            point((x, y + 1.7, z), "#ffb84d", power, 0.5)                                       # onto the wall round the frame and the people in front
            point((x * 0.9 + (x0 + x1) * 0.05, y - 1.8, z), "#ffc46a", power * 1.2, 0.5)             # and into the mirrored room


def pendant(x, y, z, h, name, power=0.0):
    """a round glass lamp on a cord from the ceiling (z = globe centre)"""
    P = Batch(name)
    P.cone((x, y, z), 0.05, 0.05, h - z, mat("mr_cord", "#4a3a30", 0.8), sides=6)
    P.cone((x, y, z + 0.62), 0.5, 0.16, 0.35, mat("mr_gold", "#e0aa3e", 0.25, spec=0.8), sides=18)
    P.sphere((x, y, z), 0.75, emit_mat("mr_globe", "#ffdf9c", 4.0), seg=20, rings=12)
    P.build(shadows=False)
    if power:
        point((x, y, z - 1.0), "#ffc873", power, 0.8)


def rug(B, x, y, w, d, c, name):
    for k, (dw, col) in enumerate(((0, c[0]), (0.9, c[1]), (1.6, c[0]))):
        B.box((x, y, 0.06 + k * 0.02), (w - dw, d - dw, 0.05), _noise_mat("%s%d" % (name, k), col, col, scale=300, rough=0.97, bump=0.35))


def plant(B, M, x, y, rng, s=1.0):
    B.cone((x, y, 0), 0.75 * s, 0.95 * s, 1.5 * s, M["pot"], sides=16)
    for k in range(16):
        a = k * 0.9
        B.sphere((x + math.cos(a) * 0.55 * s, y + math.sin(a) * 0.55 * s, (1.9 + (k % 5) * 0.45) * s), 0.52 * s, M["plant"], seg=8, rings=5, jitter=rng)


def bathroom(M, rng, night, ox=0.0):
    wall = tile_mat("mr_bath_tile", "#8fd6d2", "#9fe0dc", 1.05); lo = tile_mat("mr_bath_tile2", "#ffffff", "#eef6f8", 1.5)
    gold = mat("mr_gold", "#e0aa3e", 0.25, spec=0.8)
    QH._room("mr_ba", ox - 14, ox + 14, BY, FY, wall, M["trim"], holes=[("back", ox - 12.2, ox - 7.8, 0.0, 8.4), ("back", ox - 4.0, ox + 4.0, 0.7, 10.7)])
    fr = glass(ox - 4.0, ox + 4.0, 0.7, 10.7, BY - 0.2, gold, bulbs=True, night=night)
    fr.box((ox, BY + 0.45, 11.75), (2.6, 0.5, 0.9), gold); fr.sphere((ox, BY + 0.6, 12.0), 0.7, gold, seg=16, rings=10)
    cutaway(fr.build(), (ox, BY, 0), (0, 1, 0))
    # the mirrored room behind the glass: same tiles, colder, the front wall's window seen backwards
    B = Batch("mr_ba_mir")
    cold = tile_mat("mr_mir_tile", "#6fb4cf", "#7cc0da", 1.05)
    B.box((ox + 1.5, -26.0, H / 2), (16, 0.4, H), cold); B.box((ox - 6.3, -17.3, H / 2), (0.4, 17.4, H), cold); B.box((ox + 9.6, -17.3, H / 2), (0.4, 17.4, H), cold)
    B.box((ox + 1.5, -17.3, H + 0.1), (16, 17.4, 0.2), mat("mr_mir_ceil", "#b8d4e2", 0.9))
    for i in range(8):
        for j in range(9):
            B.box((ox - 5.2 + i * 2.0, -9.5 - j * 2.0, 0.02), (1.96, 1.96, 0.06), M["m_t1"] if (i + j) % 2 else M["m_t2"])
    B.box((ox + 1.5, -25.7, 0.5), (16, 0.3, 1.0), M["m_trim"])
    B.box((ox + 0.2, -25.7, 7.2), (6.4, 0.25, 5.6), M["m_trim"]); B.box((ox + 0.2, -25.6, 7.2), (5.6, 0.2, 4.8), emit_mat("mr_win%d" % night, "#26326a" if night else "#bfeaff", 0.9 if night else 1.5))
    B.box((ox + 0.2, -25.45, 7.2), (0.2, 0.2, 4.8), M["m_trim"]); B.box((ox + 0.2, -25.45, 7.2), (5.6, 0.2, 0.2), M["m_trim"])
    if night:
        B.sphere((ox + 1.8, -25.5, 8.4), 0.6, emit_mat("mr_moon", "#fff3cf", 3.0), seg=18, rings=10, scale=(1, 0.2, 1))
    for z in (4.6, 5.3):
        B.box((ox + 6.6, -25.4, z), (3.2, 0.2, 0.18), M["brass"])
    B.box((ox + 6.6, -25.25, 3.7), (2.4, 0.25, 2.8), M["pink"]); B.box((ox + 6.6, -25.1, 3.0), (2.4, 0.1, 0.35), M["white"])
    plant(B, M, ox - 4.6, -24.0, rng); B.box((ox + 8.2, -20.0, 1.3), (2.6, 7.0, 2.6), M["m_trim"])
    B.build()
    # the hall seen through the doorway
    h = Batch("mr_ba_hall")
    h.box((ox - 10.3, -17.0, H / 2), (7.6, 0.4, H), _noise_mat("mr_hallw", "#f2c56a", "#f7d07c", scale=40, rough=0.95)); h.box((ox - 14.0, -12.6, H / 2), (0.4, 9.0, H), _noise_mat("mr_hallw", "#f2c56a", "#f7d07c", scale=40, rough=0.95))
    h.box((ox - 6.8, -12.6, H / 2), (0.4, 9.0, H), _noise_mat("mr_hallw", "#f2c56a", "#f7d07c", scale=40, rough=0.95))
    h.box((ox - 10.3, -12.6, 0.02), (7.4, 9.0, 0.05), M["wood"]); h.box((ox - 10.3, -12.6, 0.06), (3.4, 9.0, 0.05), _noise_mat("mr_runner", "#b0413a", "#c04c44", scale=300, rough=0.97, bump=0.3))
    h.box((ox - 10.3, -16.7, 0.4), (7.4, 0.3, 0.8), M["trim"]); h.box((ox - 10.3, -12.6, H), (7.4, 9.0, 0.2), M["white"])
    h.build(); SR.wall_img("mr_family.png", ox - 10.0, -16.7, 8.6, 3.0, 2.3, facing="-y", strength=0.2)
    f = Batch("mr_ba_picf"); f.box((ox - 10.0, -16.76, 8.6), (3.4, 0.1, 2.7), M["wood_dk"]); f.build()
    D = Batch("mr_ba_door")                                                                 # the open door leaf (into the hall)
    D.box((ox - 12.5, -10.2, 4.1), (0.3, 3.9, 8.0), M["wood_lt"]); D.sphere((ox - 12.2, -11.7, 3.9), 0.22, M["brass"], seg=10, rings=6); D.build()
    # floor, tub, sink, shelf, rugs, little things
    B = Batch("mr_ba")
    for i in range(14):
        for j in range(10):
            B.box((ox - 13 + i * 2.0, -7 + j * 2.0, 0.02), (1.96, 1.96, 0.06), M["t1"] if (i + j) % 2 else M["t2"])
    rug(B, ox, -3.6, 8.6, 4.2, ("#ff8f6b", "#fff0dc"), "mr_rug")
    tx = ox + 11.4                                                                           # tub along the right wall
    B.box((tx, 3.6, 1.55), (3.8, 9.2, 2.6), M["white"]); B.box((tx, 3.6, 2.82), (4.2, 9.6, 0.35), M["white"]); B.box((tx, 3.6, 3.0), (3.2, 8.4, 0.1), mat("mr_water", "#7fd0f0", 0.05, spec=0.9))
    for k in range(46):
        B.sphere((tx + rng.uniform(-1.4, 1.4), 3.6 + rng.uniform(-4.0, 4.0), 3.12), rng.uniform(0.22, 0.5), M["white"], seg=10, rings=6)
    B.sphere((tx - 0.7, 5.6, 3.55), 0.5, M["yellow"], seg=14, rings=8, scale=(1.2, 1, 0.8)); B.sphere((tx - 1.05, 5.6, 4.15), 0.34, M["yellow"], seg=12, rings=8); B.box((tx - 1.45, 5.6, 4.1), (0.3, 0.26, 0.12), M["orange"])
    for sx in (-1.5, 1.5):
        for sy in (-4.0, 4.0):
            B.sphere((tx + sx, 3.6 + sy, 0.2), 0.3, gold, seg=10, rings=6)
    B.box((ox + 8.4, -6.5, 1.6), (4.6, 2.6, 3.2), M["cab"]); B.box((ox + 8.4, -6.4, 3.35), (5.0, 3.0, 0.35), M["white"])           # sink cabinet
    for s in (-1, 1):
        B.box((ox + 8.4 + s * 1.1, -5.15, 1.7), (1.9, 0.1, 2.5), M["cab2"]); B.sphere((ox + 8.4 + s * 0.3, -5.05, 1.9), 0.12, gold, seg=8, rings=6)
    B.sphere((ox + 8.4, -6.2, 3.6), 1.15, M["white"], seg=20, rings=10, scale=(1.2, 0.85, 0.35)); B.box((ox + 8.4, -7.2, 4.1), (0.2, 0.2, 1.1), gold); B.box((ox + 8.4, -6.85, 4.6), (0.2, 0.8, 0.2), gold)
    B.cone((ox + 10.3, -6.4, 3.5), 0.3, 0.34, 0.75, M["blue"], sides=14)
    for k, c in enumerate(("red", "green", "yellow")):
        B.box((ox + 10.2 + k * 0.12, -6.4 + 0.1 * (k - 1), 4.3), (0.09, 0.09, 1.0), M[c], yaw=k * 20)
    B.cone((ox + 6.6, -6.4, 3.5), 0.26, 0.26, 0.9, M["pink"], sides=14); B.box((ox + 6.6, -6.4, 4.5), (0.16, 0.3, 0.25), M["white"])
    plant(B, M, ox - 6.0, -6.7, rng, 0.95)
    B.cone((ox - 12.6, 1.6, 0), 0.9, 1.15, 2.6, M["wood_lt"], sides=16); B.sphere((ox - 12.6, 1.6, 2.6), 0.95, M["pink"], seg=10, rings=6, jitter=rng); B.box((ox - 12.2, 2.4, 1.9), (0.8, 0.2, 1.9), M["blue"])   # laundry
    B.build()
    W, wl = BR.wall_batch("mr_ba_w", "back", ox)                                              # wainscot + the covered sink mirror + rail
    for a, b in ((-14, -12.75), (-7.3, -4.9), (4.9, 14)):
        W.box((ox + (a + b) / 2, BY + 0.06, 2.4), (b - a, 0.16, 3.4), lo); W.box((ox + (a + b) / 2, BY + 0.14, 4.2), (b - a, 0.3, 0.25), gold)
    BR.finish((W, wl))
    SM = Batch("mr_ba_sink")
    cov = _noise_mat("mr_cov1", "#ffd7e6", "#ffe6ef", scale=120, rough=0.95, bump=0.25)
    drape("mr_sinkcov", ox + 8.4, BY + 0.5, 7.4, 4.6, 4.8, cov, 2)
    SM.box((ox + 8.4, BY + 0.78, 9.55), (4.8, 0.12, 0.16), M["white"])
    cutaway(SM.build(), (ox, BY, 0), (0, 1, 0))
    SR.wall_img("mr_note.png", ox + 12.3, BY + 0.3, 8.0, 1.9, 2.45, facing="-y", strength=0.2, tilt=3)
    L, ll = BR.wall_batch("mr_ba_l", "left", ox)
    for z in (5.4, 7.6):
        L.box((ox - 13.3, 5.4, z), (1.4, 5.4, 0.2), M["wood_lt"])
    for k in range(4):
        L.box((ox - 13.3, 3.6 + k * 1.25, 5.9), (1.1, 1.1, 0.8), (M["pink"], M["blue"], M["yellow"], M["white"])[k]); L.cone((ox - 13.3, 3.4 + k * 1.3, 7.7), 0.28, 0.22, 1.0, (M["green"], M["orange"], M["purple"], M["red"])[k], sides=12)
    BR.finish((L, ll))
    F = Batch("mr_ba_front")                                                                  # the camera-side wall and corners (seen when a shot looks back)
    F.box((ox, FY - 0.15, 2.4), (28, 0.16, 3.4), lo); F.box((ox, FY - 0.25, 4.2), (28, 0.3, 0.25), gold)
    for k, c in enumerate(("blue", "pink", "yellow", "green")):                               # towels on hooks
        F.sphere((ox + 3.4 + k * 1.9, FY - 0.35, 8.2), 0.18, gold, seg=8, rings=6); F.box((ox + 3.4 + k * 1.9, FY - 0.4, 6.7), (1.3, 0.22, 2.9), M[c]); F.box((ox + 3.4 + k * 1.9, FY - 0.52, 5.7), (1.3, 0.06, 0.3), M["white"])
    for (x, z, w, c) in ((-3.2, 8.0, 2.4, "blue"), (-6.4, 7.4, 1.8, "orange"), (-9.4, 8.2, 2.4, "purple")):   # little framed duck pictures
        F.box((ox + x, FY - 0.3, z), (w + 0.5, 0.2, w + 0.5), M["wood_lt"]); F.box((ox + x, FY - 0.42, z), (w, 0.1, w), M["white"]); F.sphere((ox + x, FY - 0.5, z - 0.25), w * 0.24, M["yellow"], seg=12, rings=8, scale=(1.25, 0.15, 0.85)); F.sphere((ox + x - w * 0.2, FY - 0.52, z + w * 0.16), w * 0.15, M["yellow"], seg=10, rings=6, scale=(1, 0.2, 1)); F.box((ox + x, FY - 0.54, z - w * 0.36), (w * 0.9, 0.06, w * 0.12), M[c])
    F.cone((ox - 10.5, 10.4, 0), 0.75, 1.0, 1.6, M["blue"], sides=16); F.box((ox - 6.8, 10.8, 1.0), (3.0, 1.6, 0.3), M["wood_lt"]); F.box((ox - 8.0, 10.8, 0.5), (0.3, 1.4, 1.0), M["wood_lt"]); F.box((ox - 5.6, 10.8, 0.5), (0.3, 1.4, 1.0), M["wood_lt"])
    cutaway(F.build(), (ox, FY, 0), (0, -1, 0))
    for (y, z, w, c) in ((-3.6, 8.2, 2.2, "green"), (0.2, 7.6, 1.7, "orange")):
        G2 = Batch("mr_ba_lp"); G2.box((ox - 13.75, y, z), (0.2, w + 0.5, w + 0.5), M["wood_lt"]); G2.box((ox - 13.62, y, z), (0.1, w, w), M["white"]); G2.sphere((ox - 13.55, y, z), w * 0.27, M[c], seg=12, rings=8, scale=(0.2, 1, 1)); cutaway(G2.build(), (ox - 14, 0, 0), (1, 0, 0))
    pendant(ox + 2.0, -3.4, 11.7, H, "mr_ba_lamp", 160.0); pendant(ox + 2.0, -13.0, 9.2, H, "mr_ba_lamp2", 260.0)
    if night:
        K.area_light((ox, 3.0, H - 0.6), (20, 14), 700.0, "#b8c8ff", shadow=False); point((ox, -5.0, 9.5), "#ffe0a8", 420.0, 1.2); point((ox + 1, -16.0, 9.5), "#9fc4ff", 420.0, 2.0); point((ox - 10, -12.5, 9.5), "#ffc27a", 260.0, 1.0)
    else:
        K.area_light((ox, 3.0, H - 0.6), (20, 14), 1050.0, "#fff6ea", shadow=False); point((ox, -5.0, 10.0), "#fff0c8", 260.0, 1.5); point((ox + 1, -16.0, 10.0), "#d4f0ff", 620.0, 2.5); point((ox - 10, -12.5, 9.5), "#ffe0a8", 420.0, 1.2)


def barber(M, rng, ox=60.0):
    paper = QS.siding_mat("mr_bb_wall", "#f0e2c0", "#d8c79c", board=2.0)
    red = mat("mr_bbred", "#d9332b", 0.35); chrome = mat("mr_chrome", "#d6dde4", 0.15, spec=0.9)
    QH._room("mr_bb", ox - 14, ox + 14, BY, FY, paper, M["trim"], holes=[("back", ox - 7.0, ox + 7.0, 3.6, 10.6)])
    cutaway(glass(ox - 7.0, ox + 7.0, 3.6, 10.6, BY - 0.2, red, bulbs=True).build(), (ox, BY, 0), (0, 1, 0))
    B = Batch("mr_bb_mir")
    cold = QS.siding_mat("mr_bb_cold", "#a9cbd8", "#8fb4c4", board=2.0)
    B.box((ox, -26.0, H / 2), (30, 0.4, H), cold); B.box((ox, -17.3, 0.0), (30, 17.4, 0.05), M["m_t1"]); B.box((ox, -17.3, H + 0.1), (30, 17.4, 0.2), mat("mr_mir_ceil", "#b8d4e2", 0.9))
    for s in (-1, 1):
        B.box((ox + s * 15, -17.3, H / 2), (0.4, 17.4, H), cold)
    B.box((ox - 6, -25.7, 6.2), (9.0, 0.2, 6.4), M["m_trim"]); B.box((ox - 6, -25.6, 6.2), (8.2, 0.2, 5.6), emit_mat("mr_win0", "#bfeaff", 1.5)); B.box((ox - 6, -25.5, 6.2), (0.25, 0.2, 5.6), M["m_trim"])
    B.box((ox + 7, -25.7, 4.2), (4.4, 0.2, 8.4), M["m_trim"]); B.box((ox + 7, -25.6, 4.6), (3.4, 0.2, 6.6), emit_mat("mr_win0", "#bfeaff", 1.5))
    for k in range(3):
        B.box((ox - 9 + k * 3.0, -23.6, 1.2), (2.4, 2.2, 0.4), M["blue"]); B.box((ox - 9 + k * 3.0, -24.6, 2.4), (2.4, 0.4, 2.2), M["blue"])
    B.build()
    B = Batch("mr_bb")
    for i in range(14):
        for j in range(10):
            B.box((ox - 13 + i * 2.0, -7 + j * 2.0, 0.02), (1.96, 1.96, 0.06), M["bk"] if (i + j) % 2 else M["white"])
    B.box((ox, -7.0, 2.75), (16.0, 2.0, 0.35), M["wood"]); B.box((ox, -7.3, 1.3), (15.4, 1.4, 2.6), M["cab"])                      # counter
    for k in range(5):
        B.box((ox - 6.0 + k * 3.0, -6.55, 1.5), (2.6, 0.1, 1.9), M["cab2"]); B.sphere((ox - 6.0 + k * 3.0, -6.45, 1.7), 0.13, chrome, seg=8, rings=6)
    cols = (M["red"], M["blue"], M["green"], M["yellow"], M["purple"], M["orange"], M["pink"])
    for k in range(12):
        x = ox - 7.4 + k * 0.62 + (4.6 if k > 5 else 0)
        B.cone((x, -7.0 + 0.3 * (k % 2), 2.93), 0.22, 0.18, 0.7 + 0.25 * (k % 3), cols[k % 7], sides=12); B.cone((x, -7.0 + 0.3 * (k % 2), 3.6 + 0.25 * (k % 3)), 0.09, 0.09, 0.3, M["white"], sides=10)
    cx, cy = ox + 3.0, -2.4                                                                                                         # barber chair
    B.cone((cx, cy, 0), 1.35, 1.1, 0.25, chrome, sides=24); B.cone((cx, cy, 0.25), 0.4, 0.4, 1.3, chrome, sides=16)
    B.box((cx, cy, 1.75), (2.7, 2.6, 0.55), red); B.box((cx, cy - 1.35, 3.4), (2.6, 0.5, 3.2), red); B.box((cx, cy - 1.35, 5.3), (1.5, 0.45, 0.8), red)
    for s in (-1, 1):
        B.box((cx + s * 1.5, cy, 2.65), (0.35, 2.3, 0.3), chrome); B.box((cx + s * 1.5, cy + 0.6, 2.1), (0.22, 0.22, 0.9), chrome)
    B.box((cx, cy + 1.9, 0.75), (2.0, 0.9, 0.2), chrome)
    for k in range(60):                                                                                                              # hair clippings
        B.box((cx + rng.uniform(-4, 3), cy + rng.uniform(-1.5, 4.0), 0.08), (0.3, 0.07, 0.04), (M["dark"], M["wood"], M["orange"])[k % 3], yaw=k * 37)
    for k in range(3):                                                                                                               # waiting chairs on the left
        B.box((ox - 12.4, 1.0 + k * 3.0, 1.4), (2.2, 2.4, 0.4), M["blue"]); B.box((ox - 13.3, 1.0 + k * 3.0, 2.8), (0.4, 2.4, 2.4), M["blue"]); B.box((ox - 12.4, 1.0 + k * 3.0, 0.6), (0.3, 1.8, 1.2), chrome)
    plant(B, M, ox + 12.4, -6.2, rng); B.box((ox - 11.0, -6.6, 2.0), (3.4, 1.8, 0.2), M["wood"]); B.box((ox - 11.0, -6.6, 1.0), (3.0, 1.4, 1.9), M["wood_dk"])
    for k in range(6):
        B.box((ox - 12.0 + k * 0.4, -6.6, 2.5 + 0.0), (0.3, 1.0, 0.9), cols[k])
    px = ox + 11.6                                                                                                                   # barber pole
    B.cone((px, -7.2, 4.6), 0.55, 0.55, 4.2, M["white"], sides=20); B.sphere((px, -7.2, 9.1), 0.6, chrome, seg=14, rings=8); B.sphere((px, -7.2, 4.4), 0.6, chrome, seg=14, rings=8)
    for k in range(7):
        B.box((px, -6.68, 5.0 + k * 0.56), (1.0, 0.1, 0.26), red if k % 2 else M["blue"])
    B.build()
    SR.wall_img("mr_prices.png", ox - 10.6, BY + 0.3, 7.6, 3.6, 4.6, facing="-y", strength=0.2)
    f = Batch("mr_bb_f"); f.box((ox - 10.6, BY + 0.2, 7.6), (4.0, 0.12, 5.0), M["wood_dk"]); cutaway(f.build(), (ox, BY, 0), (0, 1, 0))
    for lx in (-3.0, 3.6):
        pendant(ox + lx, -13.4, 9.0, H, "mr_bb_lamp%d" % (lx > 0), 260.0)
    K.area_light((ox, 3.0, H - 0.6), (20, 14), 1050.0, "#fff4e4", shadow=False); point((ox, -5.0, 10.0), "#fff0c8", 260.0, 1.5); point((ox, -16.0, 10.0), "#d4f0ff", 700.0, 2.5)


def drape(name, x, y, z, w, h, m, seed=0):
    """one seamless sheet hanging over a mirror: soft vertical folds and a scalloped hem (centre x, z; front faces +y)"""
    n, r = 48, 14
    v, f = [], []
    for j in range(r + 1):
        q = j / r                                                      # 0 = hem, 1 = top
        for i in range(n + 1):
            u = i / n * 2 - 1
            fold = 0.13 * math.sin(i * 0.8 + seed + 0.4 * math.sin(j * 0.5)) * (1 - 0.6 * q)
            hem = 0.14 * math.sin(i * 0.8 + seed) + 0.2 * abs(math.sin(u * math.pi * 1.5)) if j == 0 else 0.0
            v.append((x + u * w / 2 * (1 + 0.05 * (1 - q)), y + fold, z - h / 2 + h * q - hem))
    for j in range(r):
        for i in range(n):
            a = j * (n + 1) + i
            f.append((a, a + n + 1, a + n + 2, a + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    md = ob.modifiers.new("t", "SOLIDIFY")
    md.thickness = 0.06
    return ob


def hallway(M, rng, ox=120.0):
    paper = QS.siding_mat("mr_hw_paper", "#f4b8a0", "#e29c84", board=2.8)
    QH._room("mr_hw", ox - 14, ox + 14, BY, FY, paper, M["trim"])
    gold = mat("mr_gold", "#e0aa3e", 0.25, spec=0.8)
    W, wl = BR.wall_batch("mr_hw_w", "back", ox)
    cl = [("#cfe0f7", "#e4eefc"), ("#ffd7e6", "#ffe6ef"), ("#fff0c4", "#fff7dc"), ("#d6f0d0", "#e6f8e2"), ("#e2d6f6", "#efe6fc")]
    for k, (x, z, w, h) in enumerate(((-11.0, 6.2, 3.6, 6.4), (-6.6, 8.6, 2.6, 3.0), (-6.6, 4.6, 2.6, 3.2), (-2.4, 6.8, 3.6, 5.2), (6.6, 8.8, 3.2, 2.8), (6.6, 5.4, 2.4, 2.8), (11.2, 6.6, 3.4, 5.6))):
        W.box((ox + x, BY + 0.2, z), (w + 0.5, 0.3, h + 0.5), gold)
        c = _noise_mat("mr_cov%d" % (k % 5 + 2), *cl[k % 5], scale=120, rough=0.95, bump=0.25)
        drape("mr_cov_%d" % k, ox + x, BY + 0.62, z + 0.1, w + 0.8, h + 0.9, c, k)
        W.box((ox + x, BY + 0.86, z + h / 2 - 0.2), (w + 0.9, 0.12, 0.16), M["cream"])                                                  # a rope round each sheet
    W.box((ox + 2.4, BY + 0.2, 6.4), (3.6, 0.3, 7.0), gold); W.box((ox + 2.4, BY + 0.38, 6.4), (3.0, 0.1, 6.4), emit_mat("mr_lastglass", "#b4e4ff", 0.7))   # the last one, still bare
    W.box((ox + 1.9, BY + 0.45, 7.6), (0.3, 0.03, 3.0), emit_mat("mr_streak2", "#ffffff", 1.4), yaw=0)
    BR.finish((W, wl))
    B = Batch("mr_hw")
    B.box((ox, 2, 0.02), (28, 20, 0.04), QS.wood_mat("mr_hw_floor", "#8a5a36", "#a56f45", scale=0.8, rough=0.5))
    sm = mat("mr_seam", "#4a2e1a", 0.9)
    for k in range(1, 14):
        B.box((ox, -8 + k * 20 / 14, 0.045), (28, 0.06, 0.012), sm)
    rug(B, ox - 1, 0.5, 15, 6.0, ("#3a6ea5", "#f2d9a0"), "mr_rug_h")
    B.box((ox - 9.0, -6.7, 2.7), (4.4, 1.6, 0.25), M["wood_dk"])
    for sx in (-1.9, 1.9):
        B.box((ox - 9.0 + sx, -6.7, 1.3), (0.25, 1.3, 2.6), M["wood_dk"])
    B.cone((ox - 9.8, -6.7, 2.83), 0.32, 0.45, 0.9, M["blue"], sides=14)
    for k in range(6):
        B.sphere((ox - 9.8 + 0.35 * math.cos(k), -6.7 + 0.3 * math.sin(k), 4.1 + 0.15 * (k % 3)), 0.24, (M["pink"], M["yellow"], M["white"])[k % 3], seg=8, rings=6)
    B.cone((ox - 7.9, -6.7, 2.83), 0.12, 0.12, 1.0, M["brass"], sides=10); B.cone((ox - 7.9, -6.7, 3.7), 0.75, 0.45, 1.0, emit_mat("mr_shade", "#ffdca0", 2.0), sides=18)
    for k in range(5):                                                                                                                    # spare sheets stacked
        B.box((ox + 10.6, -5.9, 0.35 + k * 0.42), (3.0, 1.9, 0.38), _noise_mat("mr_cov%d" % (k + 2), *cl[k], scale=120, rough=0.95, bump=0.25), yaw=k * 3 - 6)
    plant(B, M, ox + 13.0, -3.0, rng); plant(B, M, ox - 12.8, -3.4, rng, 1.1)
    tx, ty = ox + 6.5, 1.5                                                                                                                  # breakfast table
    B.box((tx, ty, 2.75), (6.4, 4.0, 0.3), M["wood_lt"])
    for sx in (-2.8, 2.8):
        for sy in (-1.6, 1.6):
            B.box((tx + sx, ty + sy, 1.3), (0.35, 0.35, 2.6), M["wood_lt"])
    B.box((tx, ty, 2.92), (3.0, 4.1, 0.04), mat("mr_tcloth", "#d9443a", 0.8)); B.box((tx, ty, 2.93), (1.0, 4.12, 0.04), M["white"])
    B.box((tx, ty - 3.4, 1.35), (2.0, 2.0, 0.25), M["wood_dk"]); B.box((tx, ty - 4.3, 3.0), (2.0, 0.25, 3.2), M["wood_dk"])                   # chair
    for sx in (-0.85, 0.85):
        for sy in (-0.85, 0.85):
            B.box((tx + sx, ty - 3.4 + sy, 0.65), (0.22, 0.22, 1.3), M["wood_dk"])
    B.cone((tx - 0.6, ty + 0.2, 2.95), 0.55, 0.95, 0.65, M["blue"], sides=20); B.cone((tx - 0.6, ty + 0.2, 3.5), 0.86, 0.86, 0.05, M["white"], sides=20)
    for k in range(9):
        B.sphere((tx - 0.6 + 0.5 * math.cos(k * 2.2), ty + 0.2 + 0.5 * math.sin(k * 2.2), 3.58), 0.14, (M["orange"], M["yellow"], M["red"])[k % 3], seg=8, rings=5)
    B.box((tx + 1.9, ty - 0.4, 3.8), (1.2, 0.5, 1.8), M["yellow"]); B.cone((tx + 1.6, ty + 1.0, 2.95), 0.3, 0.34, 0.95, M["white"], sides=14)
    B.build()
    C = Batch("mr_hw_lamp"); C.box((ox, 2, H - 1.0), (0.12, 0.12, 2.0), M["brass"]); C.sphere((ox, 2, H - 2.3), 0.9, emit_mat("mr_globe", "#fff2cc", 3.0), seg=18, rings=12); cutaway(C.build(shadows=False), (ox, 2, H), (0, 0, -1))
    K.area_light((ox, 3.0, H - 0.6), (20, 14), 1050.0, "#fff2dc", shadow=False); point((ox - 7.9, -5.0, 5.0), "#ffd08a", 90.0, 0.6); point((ox, -4.5, 9.0), "#fff0c8", 240.0, 1.5)


def build(rng, lk):
    M = BR.mats()
    M.update(t1=mat("mr_t1", "#ffffff", 0.25, spec=0.6), t2=mat("mr_t2", "#5cc2c4", 0.25, spec=0.6), m_t1=mat("mr_mt1", "#c4e2f2", 0.3), m_t2=mat("mr_mt2", "#4e9fc0", 0.3),
             m_trim=mat("mr_mtrim", "#cfe6f4", 0.5), cab=mat("mr_cab", "#2f6f9f", 0.45), cab2=mat("mr_cab2", "#3f83b6", 0.4), bk=mat("mr_bk", "#22262e", 0.25, spec=0.6))
    plane("mr_under", -60, -60, 200, 60, -0.05, mat("mr_under", "#3a3430", 0.9))
    bathroom(M, rng, "night" in str(lk.get("name", "")))
    barber(M, rng)
    hallway(M, rng)
