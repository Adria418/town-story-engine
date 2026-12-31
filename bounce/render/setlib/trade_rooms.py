"""trade_rooms: NEVER SHAKE HIS HAND indoors (2026-12-31; metadata in trade_rooms.json), cutaway rooms.
  x 0    MILO'S CASTLE HALL x -14..14, y -8..12: golden throne on two steps at (-7.4, -5.2), the big doorway at x 4.5..9.5 in the back wall
         (evening street outside; door leaf = prop sh_door, hinge at (4.5, -7.9), yaw 0 shut, about -100 open), birthday calendar at x 1.4
  x 60   MILO'S KITCHEN dressed for a birthday: round party table at (60, 1.4), top z 2.93"""
import importlib.util
import math
import os
import random

import bpy

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane

_d = os.path.dirname(__file__)


def _load(n, f):
    sp = importlib.util.spec_from_file_location(n, os.path.join(_d, f)); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m


LR = _load("lr_base_sh", "lie_rooms.py")
RM, BR, SR, QS, QH = LR.RM, LR.BR, LR.SR, LR.QS, LR.QH
H, BY, FY, point = LR.H, LR.BY, LR.FY, LR.point
_put = LR.put
LR.put = lambda n, x, y, z=0.0, *a, **k: None if n == "lc_dishes" else _put(n, x, y, z, *a, **k)      # no dishes on the floor this time


def throne(B, M, x, y, gold):
    for k, (w, d) in enumerate(((7.4, 5.4), (6.0, 4.2))):
        B.box((x, y, .3 + k * .45), (w, d, .5), M["marble"]); B.box((x, y + d / 2 - .06, .3 + k * .45), (w + .06, .2, .18), gold)
    z = 1.0; vel = _noise_mat("tr_velvet", "#7a35b8", "#8c46cc", scale=260, rough=.95, bump=.25)
    B.box((x, y - .1, z + .05), (2.6, 4.1, .08), M["carpet"])
    B.box((x, y - .5, z + .8), (3.0, 2.2, 1.6), gold); B.box((x, y - .4, z + 1.65), (2.5, 2.0, .3), vel); B.box((x, y - 1.6, z + 4.1), (3.2, .5, 6.4), gold); B.box((x, y - 1.32, z + 4.2), (2.4, .12, 4.8), vel)
    for s in (-1, 1):
        B.box((x + s * 1.6, y - .5, z + 2.4), (.5, 2.3, .4), gold); B.box((x + s * 1.6, y + .45, z + 1.4), (.45, .45, 2.4), gold); B.sphere((x + s * 1.6, y + .6, z + 2.7), .38, gold, seg=14, rings=9)
        B.cone((x + s * 1.6, y - 1.6, z + 6.6), .42, .3, 1.0, gold, sides=14); B.sphere((x + s * 1.6, y - 1.6, z + 7.9), .4, M["red"], seg=12, rings=8)
        for q in range(4):
            B.sphere((x + s * .7, y - 1.24, z + 2.9 + q * .85), .1, gold, seg=8, rings=5)
    B.sphere((x, y - 1.6, z + 7.7), .85, gold, seg=18, rings=10, scale=(1.2, .4, 1)); B.sphere((x, y - 1.25, z + 7.7), .35, M["red"], seg=12, rings=8)


def armor(B, M, x, y, st, gold):
    """a shiny suit of armour with a shield and a spear, on a block"""
    B.box((x, y, .3), (1.9, 1.6, .6), M["marble"])
    for s in (-1, 1):
        B.cone((x + s * .38, y, .6), .3, .36, 2.0, st, sides=12); B.sphere((x + s * .38, y + .35, .75), .33, st, seg=10, rings=6, scale=(1, 1.5, .7)); B.sphere((x + s * .95, y, 4.3), .45, st, seg=12, rings=8); B.cone((x + s * 1.0, y + .1, 2.7), .22, .27, 1.5, st, sides=10); B.sphere((x + s * 1.0, y + .15, 2.6), .28, st, seg=8, rings=6)
    B.cone((x, y, 2.5), .68, .85, 1.9, st, sides=18); B.cone((x, y, 2.45), .72, .72, .2, gold, sides=18); B.sphere((x, y, 5.1), .56, st, seg=16, rings=10, scale=(1, 1, 1.1)); B.box((x, y + .5, 5.12), (.75, .16, .12), M["dark"]); B.box((x, y, 5.95), (.14, .9, .7), M["red"])
    B.cone((x + 1.35, y + .2, .6), .07, .07, 6.6, M["wood_dk"], sides=8); B.cone((x + 1.35, y + .2, 7.2), .22, 0, .8, st, sides=8)
    B.sphere((x - .9, y + .55, 3.3), .75, M["purple"], seg=18, rings=8, scale=(1, .25, 1.25)); B.sphere((x - .9, y + .68, 3.3), .3, gold, seg=12, rings=6, scale=(1, .4, 1))


def chandelier(B, x, y, z, gold, fire):
    B.cone((x, y, z), .06, .06, H - z, gold, sides=6)
    for R, q in ((1.7, 0.0), (1.0, .8)):
        n = 24
        for i in range(n):
            a = i * 2 * math.pi / n; B.box((x + R * math.cos(a), y + R * math.sin(a), z + q), (.12, 2 * math.pi * R / n + .03, .16), gold, yaw=math.degrees(a))
        for i in range(8 if R > 1.2 else 5):
            a = i * 2 * math.pi / (8 if R > 1.2 else 5); u, v = x + R * math.cos(a), y + R * math.sin(a)
            B.cone((u, v, z + q + .08), .16, .1, .1, gold, sides=10); B.cone((u, v, z + q + .16), .07, .07, .45, mat("tr_wax", "#fff6dc", .6), sides=8); B.sphere((u, v, z + q + .75), .11, fire, seg=8, rings=6, scale=(1, 1, 1.6))
    for i in range(4):
        a = i * math.pi / 2; B.box((x + .85 * math.cos(a), y + .85 * math.sin(a), z), (1.7, .08, .08), gold, yaw=math.degrees(a))


def hall(M, rng):
    r = random.Random(17); gold = mat("lc_gold", "#e0aa3e", .22, spec=.8); st = mat("tr_steel", "#b9c4d0", .2, spec=.8); fire = emit_mat("tr_fire", "#ffb648", 7.0)
    M["marble"] = _noise_mat("tr_marble", "#f4efe4", "#fffdf6", scale=9, rough=.2, detail=8); M["carpet"] = _noise_mat("tr_carpet", "#b8241d", "#cc3329", scale=300, rough=.97, bump=.3); M["purple"] = _noise_mat("tr_purple", "#6a3fb0", "#7a4cc4", scale=200, rough=.95, bump=.2)
    wall = S._brick_mat("tr_wall", "#efdfc2", "#e4d0ac", "#cbb691", scale=.6); tile_a = _noise_mat("tr_ta", "#e9d8b8", "#f4e8cf", scale=9, rough=.22, detail=8); tile_b = _noise_mat("tr_tb", "#8a5fc0", "#9a70d0", scale=9, rough=.25, detail=8)
    QH._room("tr", -14, 14, BY, FY, wall, M["wood_lt"], holes=[("back", 4.5, 9.5, 0.0, 9.0)])
    B = Batch("tr")
    for i in range(14):
        for j in range(18):
            B.box((-13 + i * 2, -7 + j * 2, .02), (1.98, 1.98, .06), tile_a if (i + j) % 2 else tile_b)
    # ---- outside the doorway: a purple evening street with lamps, stars, hedges and the steps
    B.box((7, -11.4, .0), (9, 7, .1), _noise_mat("tr_step", "#b8b0a2", "#ccc4b6", scale=70, rough=.95, bump=.3)); B.box((7, -20, -.1), (40, 12, .1), mat("tr_grass", "#3f7a48", .95))
    sky = bpy.data.meshes.new("tr_sky"); cols = ("#ff9a6a", "#e8709a", "#8a4fc0", "#3a3a98", "#232a70"); y = -27.0
    for k in range(4):
        me = bpy.data.meshes.new("tr_sky"); z0, z1 = k * 4.2 - .4, k * 4.2 + 3.8 + .02; me.from_pydata([(-16, y, z0), (30, y, z0), (30, y, z1), (-16, y, z1)], [], [(0, 1, 2, 3), (3, 2, 1, 0)][:1]); ca = me.color_attributes.new("c", "FLOAT_COLOR", "POINT")
        for i, c in enumerate((cols[k], cols[k], cols[k + 1], cols[k + 1])):
            v = [int(c[q:q + 2], 16) / 255 for q in (1, 3, 5)]; ca.data[i].color = [((u + .055) / 1.055) ** 2.4 for u in v] + [1]
        m = bpy.data.materials.get("tr_skym")
        if not m:
            m = bpy.data.materials.new("tr_skym"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); e = nt.nodes.new("ShaderNodeEmission"); a = nt.nodes.new("ShaderNodeVertexColor"); a.layer_name = "c"; nt.links.new(a.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0])
        me.materials.append(m); ob = bpy.data.objects.new("tr_sky", me); S._link(ob); ob.visible_shadow = False
    star = emit_mat("tr_star", "#ffffff", 3.0); lamp = emit_mat("tr_lamp", "#ffd79a", 7.0); win = emit_mat("tr_win", "#ffd07a", 2.0); hs = mat("tr_hs", "#3a3560", .9)
    for i in range(46):
        B.sphere((r.uniform(-4, 18), -26.6, r.uniform(7, 15)), r.uniform(.04, .09), star, seg=6, rings=4)
    for x, w, h in ((1.0, 5, 6.0), (7.2, 5, 4.8), (12.8, 5, 6.6)):
        B.box((x, -24.5, h / 2), (w, 2, h), hs); B.cone((x, -24.5, h), w * .75, 0, 2.6, mat("tr_hr", "#2a2450", .9), sides=4, rot=math.pi / 4)
        for s in (-1, 1):
            B.box((x + s * 1.1, -23.4, h * .55), (.9, .1, 1.2), win)
    for x in (3.4, 10.6):
        B.cone((x, -14.5, 0), .16, .13, 6.4, M["dark"], sides=8); B.sphere((x, -14.5, 6.8), .6, lamp, seg=14, rings=9)
        for k in range(4):
            B.sphere((x + (-1 if x < 7 else 1) * (k * .5 - .6), -12.6 + k * .2, .8), .85, M["plant"], seg=10, rings=7)
    point((7, -11.5, 6.5), "#ffb8a0", 380.0, 1.5)
    # stone frame of the doorway with torches
    for s in (-1, 1):
        for k in range(9):
            B.box((7 + s * 2.95, BY + .2, .5 + k), (.95 if k % 2 else .75, .5, .96), M["marble"])
        B.cone((7 + s * 3.85, BY + .7, 6.4), .1, .28, 1.2, M["dark"], sides=10); B.sphere((7 + s * 3.85, BY + .7, 7.9), .3, fire, seg=10, rings=8, scale=(1, 1, 1.5)); point((7 + s * 3.85, BY + 2.4, 7.3), "#ffb868", 40.0, .6)
    B.box((7, BY + .2, 9.5), (7.2, .55, 1.0), M["marble"]); B.sphere((7, BY + .55, 9.6), .7, gold, seg=16, rings=9, scale=(1, .3, 1))
    throne(B, M, -7.4, -5.2, gold)
    B.box((-7.4, BY + .12, 6.6), (6.0, .12, 11.6), M["purple"])                                  # the big cloth behind the throne
    for s in (-1, 1):
        B.box((-7.4 + s * 2.8, BY + .2, 6.6), (.25, .1, 11.6), gold)
    for x, t in ((-12.2, "sh_glass_a.png"), (-1.9, "sh_glass_b.png"), (12.4, "sh_glass_a.png")):  # stained glass
        B.box((x, BY + .1, 7.3), (3.0, .3, 6.2), M["marble"]); SR.wall_img(t, x, BY + .3, 7.3, 2.6, 5.7, facing="-y", strength=.75); B.box((x, BY + .45, 4.05), (3.4, .9, .3), M["marble"])
    B.box((1.25, BY + .12, 6.2), (3.1, .2, 3.4), M["wood_dk"]); SR.wall_img("sh_calendar.png", 1.25, BY + .28, 6.2, 2.8, 3.1, facing="-y", strength=.3)
    armor(B, M, -3.75, -6.9, st, gold); armor(B, M, 12.4, -6.4, st, gold)
    for x in range(-12, 13, 4):                                                                 # beams, gold roses
        B.box((x, 2, H - .3), (.6, 20, .6), M["wood_dk"])
    for yy in range(-6, 13, 4):
        B.box((0, yy, H - .22), (28, .5, .44), M["wood_dk"])
    for s in (-1, 1):                                                                           # side walls: columns, banners, paintings, tables
        for y in (-7.0, -.5, 6.0, 11.4):
            B.cone((s * 13.4, y, .8), .62, .54, 10.6, M["marble"], sides=20); B.box((s * 13.4, y, .4), (1.5, 1.5, .8), M["marble"]); B.box((s * 13.4, y, 11.7), (1.5, 1.5, .7), gold)
        for y, c in ((-3.7, "red"), (2.7, "purple"), (8.8, "red")):
            B.box((s * 13.85, y, 7.8), (.12, 2.4, 6.4), M[c]); B.sphere((s * 13.75, y, 8.6), .62, gold, seg=14, rings=8, scale=(.15, 1, 1)); B.box((s * 13.7, y, 11.1), (.25, 2.9, .25), gold)
        chandelier(B, s * 5.0, -2.2, 10.6, gold, fire)
        RM.plant(B, M, s * 12.6, 4.6 if s > 0 else 8.8, rng, 1.0)
    # treasure he traded for: chests, coins, a globe, a drum, a crown on a cushion, trophies
    for x, y, w in ((-12.0, -2.2, 24), (11.8, -1.4, -30)):
        c, s = math.cos(math.radians(w)), math.sin(math.radians(w))
        B.box((x, y, .8), (2.8, 1.8, 1.6), M["wood_dk"], w)
        for q in (-1, 0, 1):
            B.box((x + q * 1.1 * c, y + q * 1.1 * s, .82), (.22, 1.9, 1.64), gold, w)
        for i in range(16):
            a = i * 2.4; R = .2 * math.sqrt(i); B.sphere((x + 1.3 * R * math.cos(a), y + .9 * R * math.sin(a), 1.72 + .1 * (i < 6)), .24, (gold, M["red"], gold, M["blue"])[i % 4], seg=8, rings=6)
    for i in range(40):
        s = -1 if i % 2 else 1; a, R = r.uniform(0, 6.28), r.uniform(1.6, 3.0); x, y = s * 11.9 + R * math.cos(a) * .8, -1.8 + R * math.sin(a)
        if abs(x) < 13:
            B.cone((x, y, .06), .23, .23, .07, gold, sides=14)
    B.cone((-12.2, 1.0, 0), .5, .3, 2.4, M["wood_dk"], sides=12); B.sphere((-12.2, 1.0, 3.3), 1.0, M["blue"], seg=20, rings=12); B.sphere((-12.4, 1.4, 3.5), .8, M["green"], seg=12, rings=8)
    B.cone((10.8, 3.8, 0), .55, .5, 2.4, M["marble"], sides=16); B.box((10.8, 3.8, 2.55), (1.5, 1.5, .35), M["purple"]); B.cone((10.8, 3.8, 2.75), .5, .58, .5, gold, sides=16)
    for i in range(6):
        a = i * math.pi / 3; B.cone((10.8 + .54 * math.cos(a), 3.8 + .54 * math.sin(a), 3.2), .14, 0, .5, gold, sides=8)
    # carpets: up to the throne and out of the door, toys of the little brother by the wall
    for x, y, w, d in ((-7.4, 4.6, 3.6, 15.0), (7.0, 2.0, 4.2, 20.0)):
        B.box((x, y, .07), (w, d, .05), M["carpet"])
        for s in (-1, 1):
            B.box((x + s * (w / 2 - .22), y, .085), (.24, d, .05), gold)
    for i in range(7):
        B.box((-1.6 + (i % 4) * .72, -6.6 + (i // 4) * .7, .36 + .62 * (i == 6)), (.62, .62, .62), M[("red", "blue", "yellow", "green", "pink", "orange", "white")[i]], yaw=i * 23)
    B.box((-1.9, -4.9, .3), (1.0, .5, .3), M["red"]); B.box((-1.8, -4.9, .55), (.5, .45, .3), M["blue"])
    for s in (-.32, .32):
        for q in (-.3, .3):
            B.sphere((-1.9 + s, -4.9 + q, .2), .17, M["dark"], seg=8, rings=5)
    B.build()
    K.area_light((0, 3.0, H - .6), (20, 14), 760.0, "#fff0dc", shadow=False); K.area_light((-3.5, 9.5, 11.6), (1.6, 1.6), 900.0, "#ffe8c4", shadow=True); point((0, -3.0, 9.0), "#fff0c8", 130.0, 1.5); point((-7.4, -1.0, 6.5), "#ffd9a0", 160.0, 1.0)


def party(M, rng, ox=60.0):
    """the birthday: banner, balloons, table with a cloth, plates, hats, streamers, gifts"""
    r = random.Random(9); B = Batch("tr_party"); tx, ty = ox, 1.4; cols = ("red", "yellow", "blue", "pink", "green")
    B.cone((tx, ty, 2.7), 3.1, 3.1, .2, M["wood_lt"], sides=36); B.cone((tx, ty, 0), 1.2, .45, 2.7, M["wood_lt"], sides=16); B.cone((tx, ty, 1.9), 3.3, 3.16, 1.0, M["white"], sides=36); B.cone((tx, ty, 2.88), 3.16, 3.16, .05, M["pink"], sides=36)
    for i in range(18):
        a = i * math.pi / 9; B.sphere((tx + 3.24 * math.cos(a), ty + 3.24 * math.sin(a), 2.1), .24, M[cols[i % 5]], seg=8, rings=6, scale=(1, 1, 1))
    for i in range(5):                                                     # plates, cups, hats round the cake
        a = i * 2 * math.pi / 5 + .95; x, y = tx + 2.45 * math.cos(a), ty + 2.45 * math.sin(a); B.cone((x, y, 2.93), .45, .52, .06, M["white"], sides=18)
        x, y = tx + 2.6 * math.cos(a + .5), ty + 2.6 * math.sin(a + .5); B.cone((x, y, 2.93), .2, .26, .55, M[cols[i]], sides=12)
    for i in range(8):                                                     # paper streamers and dots in the air, from the ceiling
        x = ox + (-1 if i % 2 else 1) * (5.6 + (i // 2) * 1.5); me = bpy.data.meshes.new("tr_st"); v = []
        for j in range(30):
            a = j * .55; z = H - .4 - j * .115; v += [(x + .28 * math.cos(a), -4.6 + .28 * math.sin(a), z), (x + .28 * math.cos(a), -4.6 + .28 * math.sin(a), z - .22)]
        me.from_pydata(v, [], [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(29)]); me.materials.append(M[cols[i % 5]]); S._link(bpy.data.objects.new("tr_st", me))
    for cx, cy in ((ox - 9.6, 2.6), (ox + 9.8, -1.6), (ox - 5.4, -4.4), (ox + 5.6, -4.4)):       # balloon bunches
        B.sphere((cx, cy, .3), .32, M["red"], seg=10, rings=7)
        for i in range(6):
            a = i * 1.05; u, v, z = cx + .95 * math.cos(a), cy + .55 * math.sin(a), 6.6 + .75 * (i % 3) + .2 * i; B.sphere((u, v, z), .72, M[cols[(i + int(cx)) % 5]], seg=16, rings=11, scale=(1, 1, 1.18)); B.cone((u, v, z - .95), .1, .02, .14, M[cols[(i + int(cx)) % 5]], sides=8)
            L = z - 1.2; B.box(((cx + u) / 2, (cy + v) / 2, .4 + L / 2), (.03, .03, L), M["white"])
    for i in range(130):                                                   # confetti on the floor
        x, y = ox + r.uniform(-10, 10), r.uniform(-4.6, 9); B.box((x, y, .075), (.2, .12, .02), M[cols[i % 5]], yaw=r.uniform(0, 180))
    B.build()
    n = 8.8; SR.wall_img("sh_banner.png", ox, -5.2, 11.0, n, n * 360 / 2200, facing="-y", strength=.35)
    for x, y, w in ((ox - 6.8, .2, 14), (ox + 5.2, -2.6, -16)):
        _put("sh_gifts", x, y, 0.06, w, 1.1)
    point((ox, 1.4, 6.0), "#ffd9a0", 120.0, .8)


def build(rng, lk):
    M = BR.mats()
    plane("tr_under", -60, -60, 140, 60, -.12, mat("tr_under", "#3a3430", .9))
    hall(M, rng); LR.kitchen(M, rng, table=(6.8, 70.0));      # the breakfast table is out of the way: the party table stands here
    party(M, rng)
