"""trade_town: the town of NEVER SHAKE HIS HAND (2026-12-31; metadata in trade_town.json), on lie_town's streets.
  x 0    north: Milo's house (front y -16); south: MILO'S CASTLE (steps y 33..39, gate at (0, 41), faces the house), pizza shop x 27, post office x -27
  x 76   downtown: BAKERY (x 57), TOWN BANK (x 76), BIKES & TOYS (x 95), fronts at y -13
trade_town_gone (VARIANT "gone"): the same street the morning after, an empty green lot where the castle stood."""
import importlib.util
import math
import os
import random

import bpy

import sets as S
from sets import Batch, mat, emit_mat, _noise_mat

_d = os.path.dirname(__file__)
VARIANT = "base"


def _load(n, f):
    sp = importlib.util.spec_from_file_location(n, os.path.join(_d, f)); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m


LT = _load("lt_base_sh", "lie_town.py")
SR, QS = LT.SR, LT.QS
SWAP = {"lc_rule.png": "sh_rule.png", "lc_believe.png": "sh_believe.png", "lc_flowers.png": "sh_flowers.png"}
_wall, _flat = SR.wall_img, LT.flat
SR.wall_img = lambda t, *a, **k: _wall(SWAP.get(t, t), *a, **k)
LT.flat = lambda t, *a, **k: None if t in ("lc_wanted.png", "lc_news.png") else _flat(t, *a, **k)
LT.roof_hole = lambda B, M: None


def put(n, x, y, z=0.0, yaw=0.0, sc=1.0):
    return _load("rm_sh_put", "mr_rooms.py").put(n, x, y, z, yaw, sc)


def _cone_roof(B, m, trim, x, y, z, r, h, flag, gold):
    B.cone((x, y, z), r + .5, r + .5, .5, trim, sides=28); B.cone((x, y, z + .5), r + .7, 0, h, m, sides=28)
    B.cone((x, y, z + h * .94), .12, .08, 4.2, gold, sides=8); B.sphere((x, y, z + h * .94 + 4.3), .3, gold, seg=10, rings=6)
    me = bpy.data.meshes.new("tt_flag"); n = 9; v, f = [], []
    for i in range(n):
        u = i / (n - 1); w = .28 * math.sin(u * 7); q = z + h * .94 + 3.0; v += [(x + .1 + u * 3.2, y + w, q - .85 * (1 - u)), (x + .1 + u * 3.2, y + w, q + .85 * (1 - u))]
    f = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n - 1)]; me.from_pydata(v, [], f); me.materials.append(flag); S._link(bpy.data.objects.new("tt_flag", me))


def _merlons(B, m, x0, x1, y, z, along="x", step=1.9):
    n = max(1, int(round((x1 - x0) / step))); s = (x1 - x0) / n
    for i in range(n + 1):
        if i % 2 == 0:
            p = x0 + i * s; B.box((p, y, z + .7) if along == "x" else (y, p, z + .7), (1.25, 1.25, 1.4), m); B.box((p, y, z + 1.45) if along == "x" else (y, p, z + 1.45), (1.4, 1.4, .18), m)


def _window(B, M, x, y, z, w, h, night, f=-1, cur="red"):
    """pointed lit window with a stone frame, curtains and a flower box"""
    on = M["glass"]
    B.box((x, y + f * .12, z), (w + .7, .3, h + .5), M["ctrim"]); B.box((x, y + f * .28, z), (w, .2, h), on)
    me = bpy.data.meshes.new("tt_arch"); r = w / 2; q = z + h / 2
    for rr, yy, mm in ((r + .35, y + f * .28, M["ctrim"]), (r, y + f * .39, on)):
        me = bpy.data.meshes.new("tt_arch"); n = 12; v = [(x + rr * math.cos(math.pi * i / n), yy, q + rr * 1.15 * math.sin(math.pi * i / n)) for i in range(n + 1)]
        me.from_pydata(v, [], [tuple(range(n + 1)) if f > 0 else tuple(reversed(range(n + 1)))]); me.materials.append(mm); S._link(bpy.data.objects.new("tt_arch", me))
    B.box((x, y + f * .42, z + r * .4), (.13, .1, h + r * .9), M["ctrim"]); B.box((x, y + f * .42, z + h * .2), (w, .1, .13), M["ctrim"])
    for s in (-1, 1):
        B.box((x + s * w * .4, y + f * .4, z), (w * .2, .08, h), M[cur])
    B.box((x, y + f * .6, z - h / 2 - .45), (w + .9, 1.0, .55), M["wood"])
    for j in range(int(w * 2.4) + 1):
        u = x - w / 2 + j * w / int(w * 2.4); B.sphere((u, y + f * .7, z - h / 2 - .05), .3, M["leaf"], seg=8, rings=5); B.sphere((u + .05, y + f * .95, z - h / 2 + .2 + .1 * (j % 2)), .19, M[("red", "yellow", "white", "pink")[j % 4]], seg=8, rings=5)


def castle(B, M):
    """MILO'S CASTLE: gatehouse with a real open arch and a lit hall behind, two round towers, wings, a tall keep; faces -y"""
    night = M["night"]; y = 41.0
    wall = S._brick_mat("tt_wall", "#ecdcc0", "#dfcba9", "#c4ae8c", scale=.62); wall2 = _noise_mat("tt_wall2", "#d8c4a2", "#e9d9bb", scale=40, rough=.9, bump=.3); M["ctrim"] = mat("tt_trim", "#fff8e8", .6)
    roof = QS.shingle_mat("tt_roof", "#6a3fb0", "#7d52c4"); red = mat("tt_flag", "#e0342b", .8); gold = M["gold"]; car = _noise_mat("tt_carpet", "#b8241d", "#cc3329", scale=300, rough=.97, bump=.3)
    fire = emit_mat("tt_fire", "#ffb040", 9.0 if night else 4.0); purple = _noise_mat("tt_ban", "#6a3fb0", "#7748bd", scale=200, rough=.95, bump=.2)
    # wings
    for s in (-1, 1):
        B.box((s * 11.6, y + 5, 7.5), (12.4, 9.4, 15), wall); B.box((s * 11.6, y + .1, .6), (12.8, 1.2, 1.2), wall2); B.box((s * 11.6, y + .15, 9.4), (12.4, .7, .4), M["ctrim"]); B.box((s * 11.6, y + .2, 15.1), (12.8, 1.2, .7), M["ctrim"])
        _merlons(B, wall, s * 11.6 - 5.6, s * 11.6 + 5.6, y + .5, 15.4)
        for x, c in ((s * 9.0, "red"), (s * 13.0, "red")):
            _window(B, M, x, y + .3, 5.0, 1.9, 2.8, night, cur=c); _window(B, M, x, y + .3, 11.7, 1.6, 2.1, night, cur=c)
        for z in (7.6, 9.2):                                             # ivy
            pass
        r = random.Random(5 + s)
        for i in range(56):                                              # ivy climbing the corner by the tower
            q = r.random(); B.sphere((s * (15.6 - q * 2.2 * r.random()), y - .05, .6 + 12.5 * (1 - q) * r.random()), r.uniform(.28, .5), M["leaf"], seg=7, rings=5, scale=(1, .5, 1))
        # round corner towers
        tx, ty = s * 18.4, y + 1.6
        B.cone((tx, ty, 0), 4.3, 3.8, 1.4, wall2, sides=36); B.cone((tx, ty, 1.4), 3.6, 3.5, 18.4, wall, sides=36); B.cone((tx, ty, 19.4), 3.6, 4.3, 1.3, M["ctrim"], sides=36); B.cone((tx, ty, 20.7), 4.3, 4.3, 1.2, wall, sides=36)
        for k in range(14):
            a = k * math.pi / 7; B.box((tx + 4.0 * math.cos(a), ty + 4.0 * math.sin(a), 22.4), (1.0, 1.0, 1.3), wall, yaw=math.degrees(a))
        _cone_roof(B, roof, M["ctrim"], tx, ty, 22.2, 3.3, 9.5, red, gold)
        for z in (6.0, 12.0, 17.2):
            _window(B, M, tx, ty - 3.62, z, 1.4, 2.0, night, cur="yellow")
        # banners by the gate, torches
        B.box((s * 5.9, y - .75, 9.2), (1.9, .1, 6.0), purple); B.box((s * 5.9, y - .8, 12.3), (2.3, .3, .3), gold); B.sphere((s * 5.9, y - .83, 10.0), .58, gold, seg=16, rings=8, scale=(1, .15, 1)); B.box((s * 5.9, y - .82, 7.4), (1.3, .06, .3), gold)
        me = bpy.data.meshes.new("tt_bt"); me.from_pydata([(s * 5.9 - .95, y - .75, 6.2), (s * 5.9 + .95, y - .75, 6.2), (s * 5.9, y - .75, 5.0)], [], [(0, 1, 2)]); me.materials.append(purple); S._link(bpy.data.objects.new("tt_bt", me))
        B.cone((s * 3.95, y - 1.35, 5.2), .12, .3, 1.5, M["iron"], sides=10); B.sphere((s * 3.95, y - 1.35, 7.0), .36, fire, seg=12, rings=8, scale=(1, 1, 1.5))
        if night:
            LT.point((s * 4.4, y - 3.0, 7.4), "#ffb060", 420.0, .8)
    # gatehouse: two square piers, an arch, a balcony with the sign
    for s in (-1, 1):
        B.box((s * 5.0, y + 3.2, 9.5), (4.2, 8.6, 19), wall); B.box((s * 5.0, y - 1.15, .7), (4.6, .9, 1.4), wall2)
        B.box((s * 2.75, y - 1.0, 4.4), (.5, .5, 8.8), M["ctrim"])
    n = 18
    for i in range(n):                                                   # stone arch over the gate
        a = math.pi * (i + .5) / n; B.box((2.95 * math.cos(a), y - 1.0, 8.0 + 2.5 * math.sin(a)), (.75, .6, .75), M["ctrim"] if i % 2 else wall2)
    B.box((0, y + 3.0, 14.8), (6.2, 8.0, 8.4), wall); B.box((0, y + 1.0, 10.55), (5.9, 3.0, .5), wall)
    B.box((0, y - 1.45, 12.15), (11.6, .28, 2.2), M["wood"]); _wall("sh_castle.png", 0, y - 1.62, 12.15, 11.2, 1.95, facing="+y", strength=.35 if not night else .8)
    B.box((0, y - .9, 19.1), (14.8, 1.0, .8), M["ctrim"]); _merlons(B, wall, -6.4, 6.4, y - .4, 19.4); _window(B, M, 0, y - 1.0, 16.2, 2.6, 2.0, night)
    for s in (-1, 1):
        _window(B, M, s * 5.0, y - 1.1, 16.0, 1.4, 2.0, night)
    # the hall behind the open gate
    glow = emit_mat("tt_hall", "#ffd48a", 1.6 if night else .9); B.box((0, y + 7.0, 4.8), (5.4, .2, 9.6), glow); B.box((0, y + 3.0, .7), (5.4, 8.0, 1.4), M["stone"]); B.box((0, y + 2.6, 1.43), (3.4, 8.0, .08), car)
    for s in (-1, 1):
        B.box((s * 2.86, y + 2.8, 5), (.1, 7.0, 9.4), wall2); B.box((s * 2.4, y + 5.6, 3.9), (.5, .5, 5.2), gold); B.sphere((s * 2.4, y + 5.6, 6.8), .4, fire, seg=10, rings=8, scale=(1, 1, 1.4))
        d = put("sh_door", s * 2.6, y - .9, 1.4, -78 if s > 0 else 78, .9); d.scale = (-.52 if s > 0 else .52, .8, .82)
    LT.point((0, y + 2.5, 6.5), "#ffcf8a", 650.0 if night else 260.0, 1.2)
    # steps and the red carpet
    for k in range(5):
        B.box((0, y - 7.2 + k * 1.0, .14 + k * .14), (13 - k * .5, 1.05, .28 + k * .28), M["stone"]); B.box((0, y - 7.2 + k * 1.0, .3 + k * .28), (4.4, 1.07, .05), car)
        for s in (-1, 1):
            B.box((s * 2.0, y - 7.2 + k * 1.0, .33 + k * .28), (.28, 1.08, .04), gold)
    B.box((0, y - 1.9, .7), (13, 1.8, 1.4), M["stone"]); B.box((0, y - 1.9, 1.42), (4.4, 1.9, .06), car); B.box((0, y - 10.2, .19), (4.4, 5.2, .05), car)
    for s in (-1, 1):
        B.box((s * 2.0, y - 10.2, .2), (.28, 5.2, .05), gold)
        for k in range(3):
            q = y - 4.2 - k * 3.6; B.cone((s * 3.4, q, .1 + (.8 if k == 0 else 0)), .42, .36, .15, gold, sides=16); B.cone((s * 3.4, q, .2 + (.8 if k == 0 else 0)), .09, .09, 2.5, gold, sides=10); B.sphere((s * 3.4, q, 2.85 + (.8 if k == 0 else 0)), .22, gold, seg=10, rings=6)
            if k < 2:
                for i in range(12):
                    u = (i + .5) / 12; B.sphere((s * 3.4, q - 3.6 * u, 2.6 + (.8 * (1 - u) if k == 0 else 0) - .75 * math.sin(math.pi * u)), .16, M["red"], seg=8, rings=5)
        LT.tub(B, M, s * 7.4, y - 3.6, 1.25); LT.lamppost(B, M, s * 14.0, y - 8.8); LT.bench(B, M, s * 18.6, y - 7.4, 180)
        for k in range(9):                                               # hedges, round and cone trees, flower beds
            B.sphere((s * (8.4 + k * 1.0), y - 1.5, .9), .92, M["leaf"], seg=10, rings=7); B.sphere((s * (8.4 + k * 1.0), y - 2.3, .8), .2, M[("red", "yellow", "white", "pink")[k % 4]], seg=8, rings=5)
        B.cone((s * 9.4, y - 5.4, 0), .9, 1.0, 1.3, M["pot"], sides=16); B.cone((s * 9.4, y - 5.4, 1.2), 1.3, 0, 4.6, M["leaf"], sides=14); B.sphere((s * 9.4, y - 5.4, 5.9), .28, gold, seg=8, rings=6)
        put("sh_statue", s * 11.9, y - 6.4, .1, 180, .92)
    # the keep and two slim towers behind
    B.box((0, y + 15, 14), (15, 11, 28), wall); B.box((0, y + 9.4, 27.7), (15.6, .8, .7), M["ctrim"]); _merlons(B, wall, -7, 7, y + 9.8, 28)
    for x in (-4, 0, 4):
        _window(B, M, x, y + 9.4, 23.4, 1.6, 2.4, night, cur="pink")
    B.cone((0, y + 15, 28), 4.4, 4.2, 10, wall, sides=32); B.cone((0, y + 15, 37.6), 4.3, 5.0, 1.2, M["ctrim"], sides=32); _cone_roof(B, roof, M["ctrim"], 0, y + 15, 38.8, 4.4, 12.5, red, gold); _window(B, M, 0, y + 10.7, 33.6, 1.7, 2.6, night, cur="yellow")
    for s in (-1, 1):
        B.cone((s * 9.6, y + 12, 0), 2.5, 2.4, 27, wall, sides=26); B.cone((s * 9.6, y + 12, 27), 2.4, 3.0, 1.0, M["ctrim"], sides=26); _cone_roof(B, roof, M["ctrim"], s * 9.6, y + 12, 28, 2.4, 8.5, red, gold); _window(B, M, s * 9.6, y + 9.45, 23.6, 1.1, 1.8, night, cur="yellow")


def lot(B, M):
    """the morning after: nothing but grass, flowers, a bit of red carpet and a view of the hills"""
    r = random.Random(12); y = 41
    grass = _noise_mat("tt_newgrass", "#58a83a", "#86cf52", scale=46.0, rough=.95, speck="#3c7f2c", speck_scale=420.0, bump=.7, detail=8)
    B.box((0, y + 8, .06), (39, 27, .12), grass)
    put("sh_carpet", 0, y - 9.4, .12, 0, 1.0); put("sh_carpet", 0, y - .6, .2, 3, 1.0)
    for i in range(170):
        x, q = r.uniform(-19, 19), y + r.uniform(-4, 21)
        if abs(x) < 2.6 and q < y + 5:
            continue
        s = r.uniform(.7, 1.3); B.box((x, q, .35 * s), (.07, .07, .7 * s), M["leaf"]); B.sphere((x, q, .75 * s), .2 * s, M[("red", "yellow", "white", "pink", "blue")[i % 5]], seg=8, rings=5); B.sphere((x, q - .15, .78 * s), .09 * s, M["yellow"], seg=6, rings=4)
    for i in range(260):
        x, q = r.uniform(-19, 19), y + r.uniform(-4, 21); B.cone((x, q, 0), .13, 0, r.uniform(.35, .8), M["leaf"], sides=4)
    for x, q, s in ((-14, y + 15, 1.35), (13.5, y + 17, 1.5), (-6, y + 23, 1.25), (6.5, y + 24, 1.4), (18, y + 8, 1.0), (-18, y + 6, 1.0)):
        B.cone((x, q, 0), .7 * s, .45 * s, 6 * s, M["wood"], sides=12)
        for k in range(9):
            a = k * 2.4; B.sphere((x + 1.7 * s * math.cos(a) * (k > 0), q + 1.7 * s * math.sin(a) * (k > 0), (7.4 + .55 * (k % 3)) * s), 1.9 * s, M["leaf"], seg=12, rings=9)
    for i in range(12):                                                  # butterflies
        x, q, z = r.uniform(-9, 9), y + r.uniform(-3, 8), r.uniform(1.6, 6)
        for s in (-1, 1):
            B.sphere((x + s * .17, q, z), .2, M[("yellow", "pink", "white", "blue")[i % 4]], seg=8, rings=5, scale=(1, .2, 1.3))
    for s in (-1, 1):
        LT.tub(B, M, s * 7.4, y - 5.6, 1.25); LT.lamppost(B, M, s * 14.0, y - 8.8); LT.bench(B, M, s * 18.6, y - 7.4, 180)


def south_sky(B, M):
    """balloons and birds behind the castle too"""
    r = random.Random(7)
    for x, y, z, s, cs in ((-34, 118, 46, 5.4, ("red", "yellow")), (30, 126, 58, 6.0, ("blue", "white")), (52, 104, 40, 4.6, ("pink", "white")), (-10, 150, 74, 6.4, ("green", "yellow"))):
        for i in range(12):
            a0, a1 = i * math.pi / 6, (i + 1) * math.pi / 6; v = []
            for j in range(9):
                t = j / 8 * math.pi; R = max(s * math.sin(t), .7 if j == 8 else 0); q = z + s * 1.15 * math.cos(t); v += [(x + R * math.cos(a0), y + R * math.sin(a0), q), (x + R * math.cos(a1), y + R * math.sin(a1), q)]
            me = bpy.data.meshes.new("tt_hab"); me.from_pydata(v, [], [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(8)]); me.materials.append(M[cs[i % 2]]); S._link(bpy.data.objects.new("tt_hab", me))
        B.box((x, y, z - s * 1.15 - 2.6), (1.9, 1.9, 1.5), M["wood"])


def trade_extras(B, M):
    """downtown: swap tables with odd things on them, signs of what people traded, so every wall and corner has a story"""
    r = random.Random(14)
    for x, y, c in ((72.4, -5.6, "red"), (81.6, -5.4, "blue"), (61.2, -5.0, "yellow"), (91.8, -9.0, "pink")):
        B.box((x, y, 2.5), (4.0, 1.8, .2), M["wood"]); B.box((x, y + .92, 1.95), (4.1, .08, 1.1), M[c]); B.box((x, y, 2.63), (4.2, 1.95, .06), M[c])
        for s in (-1, 1):
            B.box((x + s * 1.8, y, 1.2), (.2, 1.5, 2.4), M["wood"])
        for i in range(5):
            u, k = x - 1.5 + i * .75, (i + int(x)) % 6
            if k == 0:
                B.sphere((u, y, 3.0), .33, M["bread"], seg=10, rings=7, scale=(1.2, .9, .9))
            elif k == 1:
                B.cone((u, y, 2.66), .3, .22, .6, M["blue"], sides=12); B.sphere((u, y, 3.45), .3, M["yellow"], seg=10, rings=7)
            elif k == 2:
                B.box((u, y, 2.95), (.5, .5, .55), M["green"]); B.box((u, y, 2.95), (.52, .12, .57), M["white"])
            elif k == 3:
                B.cone((u, y, 2.66), .34, .34, .12, M["gold"], sides=16); B.cone((u, y, 2.78), .26, .3, .4, M["dark"], sides=16)
            elif k == 4:
                B.sphere((u, y, 2.98), .32, M["red"], seg=12, rings=8); B.sphere((u, y, 2.98), .325, M["white"], seg=12, rings=8, scale=(1, 1, .3))
            else:
                B.box((u, y, 2.75), (.6, .8, .16), M["pink"]); B.box((u + .05, y, 2.92), (.55, .75, .16), M["blue"], yaw=14)


def build(rng, lk):
    LT.town_hall = castle if VARIANT == "base" else lot
    keep = LT.fuller

    def fuller(B, M, night):
        keep(B, M, night); trade_extras(B, M)
        if not night:
            south_sky(B, M)
    LT.fuller = fuller
    try:
        LT.build(rng, dict(lk, night=True) if lk.get("lit") else lk)
    finally:
        LT.fuller = keep
