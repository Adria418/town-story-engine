"""lie_rooms: EVERY LIE COMES TRUE indoors (2026-12-30; metadata in lie_rooms.json), cutaway rooms.
  x 0    THE BANK: marble hall x -14..14, y -8..12; the round vault opening is the middle of the back wall (x -3.8..3.8), put the prop
         lc_vault at (-3.8, -7.4) with yaw 0 = shut, about 105 = open; gold and money glow behind it. Counters left (x -9) and right (x 9)
  x 60   DAD'S KITCHEN: sink under the window at (60, -6.6) counter top z 3.1, stove, fridge, table"""
import importlib.util
import math
import os

import bpy

import proplib
import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane, cutaway

_d = os.path.dirname(__file__)


def _load(n, f):
    sp = importlib.util.spec_from_file_location(n, os.path.join(_d, f)); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m


RM = _load("rm_base_lc", "mr_rooms.py")
BR, SR, QS, QH = RM.BR, RM.SR, RM.QS, RM.QH
H, BY, FY = QH.H, -8.0, 12.0
point = RM.point


def put(n, x, y, z=0.0, yaw=0.0, sc=1.0):
    return RM.put(n, x, y, z, yaw, sc)


def bank(M, rng):
    wall = _noise_mat("lcb_wall", "#e9dfc6", "#f3ecd8", scale=50, rough=.8, bump=.12); mar = _noise_mat("lcb_m1", "#f4efe4", "#fffdf6", scale=9, rough=.18, detail=8); mar2 = _noise_mat("lcb_m2", "#2f5d4a", "#3c7059", scale=9, rough=.2, detail=8)
    gold = mat("lc_gold", "#e0aa3e", .22, spec=.8); steel = mat("lcb_st", "#8f99a5", .28, spec=.7); steel2 = mat("lcb_st2", "#5f6a76", .35, spec=.6)
    QH._room("lcb", -14, 14, BY, FY, wall, M["trim"], holes=[("back", -4.0, 4.0, 0.0, 8.7)])
    B = Batch("lcb")
    for i in range(14):
        for j in range(18):
            B.box((-13 + i * 2, -7 + j * 2, .02), (1.98, 1.98, .06), mar if (i + j) % 2 else mar2)
    # the ring round the vault: square corners filled in so the opening is round
    n = 48; me = bpy.data.meshes.new("lcb_ring"); v, f = [], []
    for i in range(n):
        a = i * 2 * math.pi / n; c, s = math.cos(a), math.sin(a); q = 4.45 / max(abs(c), abs(s))
        v += [(3.75 * c, BY + .15, 4.4 + 3.75 * s), (q * c, BY + .15, 4.4 + q * s), (3.75 * c, BY - 1.2, 4.4 + 3.75 * s)]
    for i in range(n):
        p, q = i * 3, ((i + 1) % n) * 3; f += [(p, p + 1, q + 1, q), (p, q, q + 2, p + 2)]
    me.from_pydata(v, [], f); me.materials.append(steel); ob = bpy.data.objects.new("lcb_ring", me); S._link(ob)
    for i in range(24):
        a = i * math.pi / 12; B.sphere((4.12 * math.cos(a), BY + .2, 4.4 + 4.12 * math.sin(a)), .15, gold, seg=8, rings=6)
    # inside the vault
    B.box((0, -15, .0), (12, 13, .1), steel2); B.box((0, -21, 6), (12, .4, 13), steel); B.box((0, -15, 10.4), (12, 13, .3), steel2)
    for s in (-1, 1):
        B.box((s * 6, -15, 5.2), (.4, 13, 10.4), steel)
        for j in range(5):
            for z in range(6):
                B.box((s * 5.7, -10.6 - j * 2.0, 1.2 + z * 1.5), (.25, 1.8, 1.3), steel2); B.sphere((s * 5.5, -10.6 - j * 2.0, 1.2 + z * 1.5), .13, gold, seg=8, rings=5)
    for i in range(6):
        for z in range(6):
            B.box((-5 + i * 2.0, -20.7, 1.2 + z * 1.5), (1.8, .25, 1.3), steel2); B.sphere((-5 + i * 2.0, -20.5, 1.2 + z * 1.5), .13, gold, seg=8, rings=5)
    put("lc_moneypile", 0, -16.6, 0, 20, 1.15); put("lc_goldpile", -3.0, -12.0, 0, 20, 1.0); put("lc_goldpile", 3.0, -12.4, 0, -18, 1.05); put("lc_sack", 2.6, -10.2, 0, 160, .8)
    point((0, -13, 8.6), "#ffd77a", 900.0, 1.5); point((0, -10.0, 3.0), "#ffca5a", 260.0, 1.0)
    # counters with glass and brass bars
    for s in (-1, 1):
        cx = s * 9.4
        B.box((cx, -4.2, 1.7), (7.4, 1.8, 3.4), M["wood_dk"]); B.box((cx, -4.2, 3.5), (7.8, 2.3, .25), mar); B.box((cx, -3.25, 1.7), (6.8, .1, 2.6), M["wood"])
        for k in range(4):
            B.box((cx - 2.7 + k * 1.8, -3.18, 1.7), (1.4, .06, 2.0), mar2)
        for k in range(12):
            B.box((cx - 3.4 + k * .62, -3.9, 5.0), (.09, .09, 2.8), gold)
        B.box((cx, -3.9, 6.45), (7.6, .4, .3), gold); B.box((cx, -3.9, 3.75), (7.6, .3, .16), gold)
        B.box((cx, -4.6, 7.2), (3.6, .2, 1.0), mar2)
        B.cone((cx + 2.6, -3.6, 3.62), .5, .35, .3, gold, sides=16); B.box((cx - 2.0, -3.5, 3.72), (1.0, .7, .2), M["green"]); B.box((cx - 1.0, -3.6, 3.7), (.9, .6, .14), M["paper"])
        for k in range(3):                                                 # rope posts
            y = -.6 + k * 2.6; B.cone((s * 5.6, y, 0), .5, .45, .15, gold, sides=16); B.cone((s * 5.6, y, .1), .1, .1, 2.6, gold, sides=10); B.sphere((s * 5.6, y, 2.8), .22, gold, seg=10, rings=6)
            if k < 2:
                for q in range(9):
                    u = (q + .5) / 9; B.sphere((s * 5.6, y + 2.6 * u, 2.5 - .7 * math.sin(math.pi * u)), .17, M["red"], seg=8, rings=5)
        for y in (-7.0, 2.5, 10.8):                                         # wall columns
            B.box((s * 13.4, y, 6), (.9, 1.5, 12), mar); B.box((s * 13.3, y, .6), (1.2, 1.9, 1.2), mar2); B.box((s * 13.3, y, 11.2), (1.2, 1.9, .8), gold)
        RM.plant(B, M, s * 12.4, 6.4, rng, 1.15); B.box((s * 12.3, .2, 1.5), (1.9, 3.8, .4), M["green"]); B.box((s * 13.0, .2, 2.7), (.4, 3.8, 2.2), M["green"])
    RM.rug(B, 0, 3.0, 7.4, 13.5, ("#8f2a22", "#e0aa3e"), "lcb_rug")
    B.box((0, -7.72, 10.4), (7.6, .25, 2.0), M["wood_dk"])
    # fuller (user, 2026-12-30): beams and gold roses on the ceiling, panels, paintings, clock, banners, money lying about, a waiting corner
    for x in range(-12, 13, 4):
        B.box((x, 2, H - .25), (.5, 20, .5), M["wood_dk"])
    for y in range(-6, 13, 4):
        B.box((0, y, H - .22), (28, .5, .44), M["wood_dk"])
    for i in range(6):
        for j in range(4):
            B.sphere((-10 + i * 4, -4 + j * 4, H - .1), .55, gold, seg=14, rings=6, scale=(1, 1, .3))
    for s in (-1, 1):
        for k, x in enumerate((6.2, 9.4, 12.6)):
            B.box((s * x, -7.86, 11.6), (2.8, .16, 1.1), mar2); B.box((s * x, -7.8, 11.6), (2.5, .14, .8), gold)
        B.box((s * 5.35, -7.8, 7.4), (1.5, .14, 6.4), M["red"]); B.box((s * 5.35, -7.72, 7.4), (1.1, .1, 6.0), mar2); B.sphere((s * 5.35, -7.66, 8.6), .42, gold, seg=16, rings=8, scale=(1, .3, 1)); B.sphere((s * 5.35, -7.8, 4.1), .5, gold, seg=12, rings=8, scale=(1, .3, 1))
        for k in range(3):                                               # paintings and lamps on the side walls
            y = -4.6 + k * 4.6; B.box((s * 13.86, y, 7.6), (.2, 3.0, 2.5), gold); B.box((s * 13.78, y, 7.6), (.2, 2.6, 2.1), M[("blue", "green", "orange")[k]]); B.sphere((s * 13.7, y, 7.2), .8, M["cream"], seg=14, rings=8, scale=(.1, 1, .8))
        B.sphere((s * 7.2, -4.5, 4.4), .5, M["cream"], seg=12, rings=8); B.box((s * 11.2, -4.2, 3.95), (.9, .6, .6), M["pink"]); B.sphere((s * 11.2, -4.2, 4.3), .42, M["pink"], seg=12, rings=8)
    for k in range(30):                                                  # near the door too
        x, y = -9 + (k * 5.3) % 18, 4.5 + (k * 1.7) % 9
        B.box((x, y, .07), (.8, .4, .03), M["green"], yaw=k * 41)
    for k in range(34):                                                  # coins and notes on the floor
        a = k * 2.4; R = 3.2 + (k % 9) * .8; x, y = R * math.cos(a), -3.2 + R * .75 * math.sin(a)
        if k % 2:
            B.cone((x, y, .06), .24, .24, .06, gold, sides=14)
        else:
            B.box((x, y, .07), (.8, .4, .03), M["green"], yaw=k * 37)

    B.build()
    put("lc_sack", -5.0, -6.2, 0, 14, .85); put("lc_sack", 5.0, -6.2, 0, -14, .85); put("lc_goldpile", -11.6, 9.4, 0, 60, .8)
    SR.wall_img("lc_sign_bank.png", 0, BY + .52, 10.4, 7.2, 1.6, facing="-y", strength=.35); SR.wall_img("lc_believe.png", -9.4, BY + .3, 9.2, 4.6, 2.86, facing="-y", strength=.3); SR.wall_img("lc_rule.png", 9.4, BY + .3, 9.2, 2.6, 3.17, facing="-y", strength=.3)
    for x in (-11.6, 11.6):
        RM.pendant(x, 3.6, 9.2, H, "lcb_lamp%d" % (x > 0))
    K.area_light((0, 3.0, H - .6), (20, 14), 1050.0, "#fff2dc", shadow=False); point((0, -4.5, 9.0), "#fff0c8", 240.0, 1.5)


def kitchen(M, rng, ox=60.0, table=(6.8, 3.4)):
    paper = QS.siding_mat("lck_wall", "#ffe08a", "#f2c860", board=2.6); tile = S._brick_mat("lck_tile", "#ffffff", "#eaf4f8", "#b9d3de", scale=1.8); cab = mat("lck_cab", "#3f9bb0", .45); cab2 = mat("lck_cab2", "#57b4c8", .4); top = _noise_mat("lck_top", "#e9e2d4", "#fbf7ee", scale=60, rough=.3); st = mat("lck_st", "#c9d0d8", .22, spec=.7)
    QH._room("lck", ox - 13, ox + 13, BY, FY, paper, M["trim"], holes=[("back", ox - 3.0, ox + 3.0, 5.2, 9.6)])
    W = Batch("lck_w")
    W.box((ox, BY - 3.0, 7.5), (16, .1, 9), emit_mat("lck_sky", "#8fd0f4", 1.0)); W.sphere((ox - 2.5, BY - 2.6, 4.6), 2.2, M["plant"], seg=12, rings=8); W.sphere((ox + 2.8, BY - 2.6, 4.4), 2.0, M["plant"], seg=12, rings=8)
    W.box((ox, BY + .05, 7.4), (.2, .2, 4.4), M["trim"]); W.box((ox, BY + .05, 7.4), (6, .2, .2), M["trim"])
    for s in (-1, 1):
        for k in range(4):
            W.box((ox + s * (3.0 - k * .28), BY + .35 + .08 * (k % 2), 7.4), (.3, .16, 4.8), M["red"] if k % 2 else M["white"])
    W.build()
    B = Batch("lck")
    for i in range(13):
        for j in range(18):
            B.box((ox - 12 + i * 2, -7 + j * 2, .02), (1.97, 1.97, .06), M["cream"] if (i + j) % 2 else M["orange"])
    B.box((ox - 2.5, BY + .1, 4.2), (20, .12, 2.0), tile); B.box((ox - 2.5, -6.7, 1.45), (20, 2.4, 2.9), cab); B.box((ox - 2.5, -6.65, 3.02), (20.4, 2.7, .25), top)
    for k in range(10):
        B.box((ox - 11.5 + k * 2.0, -5.46, 1.4), (1.8, .08, 2.3), cab2); B.sphere((ox - 10.9 + k * 2.0, -5.36, 1.9), .12, M["brass"], seg=8, rings=5)
    for x in (ox - 9.4, ox - 6.2, ox + 5.8):                                 # wall cupboards with plates, jars
        B.box((x, -7.2, 9.0), (3.0, 1.5, 3.4), cab); B.box((x - .73, -6.4, 9.0), (1.3, .08, 3.0), cab2); B.box((x + .73, -6.4, 9.0), (1.3, .08, 3.0), cab2)
        for q in (-.15, .15):
            B.sphere((x + q, -6.3, 8.0), .1, M["brass"], seg=8, rings=5)
    B.box((ox, -6.5, 3.05), (3.6, 1.9, .28), st); B.box((ox, -6.5, 3.2), (3.0, 1.4, .06), mat("lck_wat", "#a9e2f7", .05, spec=1.0)); B.cone((ox, -7.5, 3.1), .14, .14, 1.7, st, sides=12); B.box((ox, -7.0, 4.75), (.24, 1.2, .24), st)
    for k in range(26):                                                      # suds
        a = k * 2.4; B.sphere((ox + 1.3 * math.cos(a) * (k % 5) / 4, -6.5 + .6 * math.sin(a), 3.28 + .1 * (k % 3)), .22 + .05 * (k % 3), M["white"], seg=8, rings=6)
    B.cone((ox + 2.3, -7.3, 3.15), .24, .2, .9, M["green"], sides=12); B.box((ox + 2.9, -6.3, 3.25), (.7, .45, .25), M["yellow"])
    B.box((ox - 8.6, -6.6, 1.6), (3.0, 2.7, 3.2), M["white"]); B.box((ox - 8.6, -5.2, 1.3), (2.4, .08, 1.7), M["dark"])                      # stove, pot
    for q in (-.7, .7):
        B.cone((ox - 8.6 + q, -6.6, 3.2), .5, .5, .07, M["dark"], sides=16); B.sphere((ox - 8.6 + q, -5.18, 2.6), .16, M["red"], seg=8, rings=5)
    B.cone((ox - 9.3, -6.6, 3.27), .62, .66, 1.0, M["red"], sides=18); B.cone((ox - 9.3, -6.6, 4.27), .7, .3, .22, M["red"], sides=18)
    B.box((ox + 10.3, -6.3, 4.1), (3.8, 3.2, 8.2), mat("lck_fr", "#ff9a8a", .35)); B.box((ox + 10.3, -4.65, 5.4), (3.6, .12, .1), M["dark"]); B.box((ox + 8.9, -4.5, 6.6), (.2, .3, 1.6), st); B.box((ox + 8.9, -4.5, 3.8), (.2, .3, 1.8), st)
    for k, c in enumerate(("yellow", "blue", "green", "white", "pink")):
        B.box((ox + 9.8 + (k % 3) * .75, -4.62, 6.0 + .75 * (k // 3) + .2 * (k % 2)), (.5, .06, .55), M[c], yaw=0)
    tx, ty = ox + table[0], table[1]
    B.cone((tx, ty, 2.7), 2.5, 2.5, .22, M["wood_lt"], sides=28); B.cone((tx, ty, 0), 1.0, .35, 2.7, M["wood_lt"], sides=14); B.cone((tx, ty, 2.92), .7, .95, .5, M["blue"], sides=18)
    for k, c in enumerate(("red", "green", "yellow", "orange", "red")):
        B.sphere((tx + .4 * math.cos(k * 1.3), ty + .4 * math.sin(k * 1.3), 3.55), .33, M[c], seg=10, rings=7)
    # fuller (user, 2026-12-30): beams, rail with pans, jars, clock, drawings, bunting, bowls and toys on the floor
    for x in range(-12, 13, 4):
        B.box((ox + x, 2, H - .25), (.45, 20, .5), M["wood_lt"])
    B.box((ox - .2, -7.5, 11.0), (19, .7, .25), M["wood_lt"])
    for k in range(14):
        c = ("red", "yellow", "blue", "white", "green", "pink")[k % 6]; x = ox - 8.8 + k * 1.32
        if k % 3 == 0:
            B.cone((x, -7.5, 11.12), .34, .34, .9, M[c], sides=14); B.cone((x, -7.5, 12.02), .38, .38, .12, M["wood"], sides=14)
        elif k % 3 == 1:
            B.cone((x, -7.45, 11.12), .3, .42, .5, M["pot"], sides=12); B.sphere((x, -7.45, 11.85), .5, M["plant"], seg=10, rings=7)
        else:
            B.cone((x, -7.4, 11.5), .42, .42, .1, M[c], sides=18); B.sphere((x, -7.5, 11.5), .4, M[c], seg=12, rings=8)
    for k in range(17):
        x = ox - 9.6 + k * 1.2; me = bpy.data.meshes.new("lck_bu"); z = 10.75 - .5 * math.sin(k * .8 + .5) ** 2; me.from_pydata([(x - .5, -7.05, z), (x + .5, -7.05, z), (x, -7.05, z - .95)], [], [(0, 1, 2)]); me.materials.append(M[("red", "yellow", "blue", "white")[k % 4]])
        if abs(k * 1.2 - 9.6) > 3.4:
            S._link(bpy.data.objects.new("lck_bu", me))
    B.sphere((ox + 3.95, -7.7, 9.2), .8, M["wood"], seg=20, rings=10, scale=(1, .2, 1)); B.sphere((ox + 3.95, -7.6, 9.2), .66, M["white"], seg=20, rings=10, scale=(1, .2, 1)); B.box((ox + 3.95, -7.42, 9.42), (.08, .06, .45), M["dark"]); B.box((ox + 4.1, -7.42, 9.2), (.32, .06, .08), M["dark"])
    for k, x in enumerate((-4.6, -4.0, 8.0)):                             # towels, bottles
        B.box((ox + x, -5.3, 1.9), (.5, .1, 1.5), M[("red", "white", "yellow")[k]])
    for k in range(5):
        B.cone((ox - 1.9 - k * .42, -7.3, 3.15), .16, .16, .7 + .2 * (k % 2), M[("green", "red", "yellow", "blue", "orange")[k]], sides=10)
    B.cone((ox - 3.8, .6, .06), .6, .8, .35, M["blue"], sides=18); B.sphere((ox - 3.8, .6, .38), .5, M["wood"], seg=12, rings=6, scale=(1, 1, .3)); B.sphere((ox - 5.2, 2.2, .5), .5, M["red"], seg=14, rings=9); B.sphere((ox - 5.2, 2.2, .5), .51, M["white"], seg=14, rings=9, scale=(1, 1, .25))
    for k in range(6):
        B.box((ox + 4.6 + (k % 3) * .7, 1.8 + (k // 3) * .7, .3 + .6 * (k == 5)), (.6, .6, .6), M[("red", "blue", "yellow", "green", "pink", "orange")[k]], yaw=k * 17)
    for k in range(9):                                                    # drips and bubbles on the floor
        B.sphere((ox - 1.6 + (k * .83) % 4.2, -4.4 + (k * .57) % 1.8, .14), .16 + .05 * (k % 3), M["white"], seg=8, rings=6)
    RM.rug(B, ox, -2.6, 7, 3.4, ("#d9443a", "#fff3d8"), "lck_rug"); RM.plant(B, M, ox - 11.6, 4.0, rng)
    B.build()
    put("lc_dishes", ox - 5.6, -6.5, 3.15, 40, .95); put("lc_dishes", ox + 3.0, -.2, 0, 24, .9); put("lc_dishes", ox - 3.6, -6.4, 3.15, 10, 1.15); put("lc_dishes", ox + 4.6, -6.5, 3.15, -14, 1.0)
    SR.wall_img("mr_family.png", ox - 11.0, BY + .3, 6.2, 2.4, 1.8, facing="-y", strength=.2)
    RM.pendant(ox - 5, 1.4, 9.6, H, "lck_lamp0")
    K.area_light((ox, 3.0, H - .6), (20, 14), 1050.0, "#fff2dc", shadow=False); point((ox, -4.0, 9.0), "#fff0c8", 260.0, 1.5)


def build(rng, lk):
    M = BR.mats()
    plane("lc_under", -60, -60, 140, 60, -.05, mat("lc_under", "#3a3430", .9))
    bank(M, rng); kitchen(M, rng)
