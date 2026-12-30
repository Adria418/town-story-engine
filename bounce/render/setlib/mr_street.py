"""mr_street: the shopping street of THE REFLECTION MOVES FIRST (2026-12-30; metadata in mr_street.json), on quiet_street.
Shop fronts at y -14: HATS & CAPS x -6.5..6.5 with ONE bare, shiny window (an opening x -4.6..4.6, z 0.8..10.4, a reflection of someone
at (x, y) stands at (x, -28.4 - y)); BARBER on the left and BAKERY on the right have sheets over their glass. A paved square, a
puddle at (-15, -4.5), the CHECK THE HAND poster board at (14, -7.5), bunting, benches, flower tubs."""
import importlib.util
import math
import os

import bpy

import sets as S
from sets import Batch, mat, emit_mat, _noise_mat



def point(*a, **k):
    """a warm glow without a shadow: soft lamp shadows come out speckled"""
    ob = S.point(*a, **k)
    ob.data.use_shadow = False
    return ob


def _load(n, f):
    sp = importlib.util.spec_from_file_location(n, os.path.join(os.path.dirname(__file__), f))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


QS = _load("qs_base_mr", "quiet_street.py")
SR = _load("sr_base_mr2", "sus_rooms.py")
RM = _load("rm_base_mr2", "mr_rooms.py")
Y = -14.0


def front(B, M, x0, x1, h, wall, sign, aw, win, covered):
    """one shop: wall around its window, awning, sign, cornice"""
    cx, w = (x0 + x1) / 2, x1 - x0
    a, b, z0, z1 = win
    B.box(((x0 + a) / 2, Y - 0.6, h / 2), (a - x0, 1.2, h), wall); B.box(((b + x1) / 2, Y - 0.6, h / 2), (x1 - b, 1.2, h), wall)
    B.box(((a + b) / 2, Y - 0.6, z0 / 2), (b - a, 1.2, z0), wall); B.box(((a + b) / 2, Y - 0.6, (z1 + h) / 2), (b - a, 1.2, h - z1), wall)
    B.box((cx, Y + 0.1, h + 0.3), (w + 0.8, 2.0, 0.7), M["trim"]); B.box((cx, Y + 0.0, h - 0.5), (w + 0.4, 1.4, 0.4), M["trim"])
    for x in (x0 + 0.35, x1 - 0.35):
        B.box((x, Y + 0.12, h / 2), (0.7, 0.4, h), M["trim"])
    B.box((cx, Y + 0.12, 0.35), (w, 0.5, 0.7), M["stone"])
    for k in range(3):                                                                         # upstairs windows
        x = cx + (k - 1) * w / 3.2
        B.box((x, Y + 0.05, h - 2.7), (2.6, 0.3, 3.0), M["trim"]); B.box((x, Y + 0.18, h - 2.7), (2.0, 0.2, 2.5), M["sheetc"][k]); B.box((x, Y + 0.45, h - 4.3), (2.8, 0.8, 0.3), M["trim"])
        for j in range(5):
            B.sphere((x - 1.0 + j * 0.5, Y + 0.6, h - 3.95), 0.26, M["fl"][(j + k) % 4], seg=8, rings=6)
    n = 10                                                                                      # striped awning
    for k in range(n):
        me = bpy.data.meshes.new("mr_aw"); u0, u1 = a - 0.6 + (b - a + 1.2) * k / n, a - 0.6 + (b - a + 1.2) * (k + 1) / n
        z = z1 + 2.0
        me.from_pydata([(u0, Y + 0.1, z), (u1, Y + 0.1, z), (u1, Y + 2.6, z - 1.5), (u0, Y + 2.6, z - 1.5), (u1, Y + 2.62, z - 2.1), (u0, Y + 2.62, z - 2.1)], [], [(0, 1, 2, 3), (3, 2, 4, 5)])
        me.materials.append(aw if k % 2 else M["white"]); S._link(bpy.data.objects.new("mr_aw", me))
    SR.wall_img(sign, cx, Y + 0.42, z1 + 3.4, min(w - 1.6, 9.6), min(w - 1.6, 9.6) * 0.186, facing="-y", strength=0.25)
    B.box((cx, Y + 0.25, z1 + 3.4), (min(w - 1.6, 9.6) + 0.4, 0.3, min(w - 1.6, 9.6) * 0.186 + 0.4), M["wood_dk"])
    if covered is not None:
        m = int((b - a) / 0.42)
        for j in range(m):
            B.box((a + 0.21 + j * (b - a) / m, Y - 0.05 + 0.12 * math.sin(j * 1.4), (z0 + z1) / 2 + 0.1 * math.sin(j * 0.8)), ((b - a) / m + 0.05, 0.26, z1 - z0 + 0.3), covered)
        B.box(((a + b) / 2, Y + 0.2, z1 - 0.4), (b - a + 0.4, 0.1, 0.16), M["rope"])
        for s in (-1, 1):
            B.box(((a + b) / 2 + s * ((b - a) / 2 + 0.2), Y + 0.15, (z0 + z1) / 2), (0.4, 0.3, z1 - z0 + 0.8), M["trim"])


def shops(night):
    M = dict(trim=mat("ms_trim", "#fbf5e6", 0.55), stone=_noise_mat("ms_stone", "#9a968e", "#b4b0a8", scale=80, rough=0.95, bump=0.4), white=mat("ms_white", "#fffaf0", 0.7),
             wood_dk=mat("ms_wd", "#4a3020", 0.6), rope=mat("ms_rope", "#c9a068", 0.9), gold=mat("mr_gold", "#e0aa3e", 0.25, spec=0.8), iron=mat("ms_iron", "#22252b", 0.4),
             fl=[mat("ms_f%d" % i, c, 0.6) for i, c in enumerate(("#ff5a5a", "#ffd23c", "#ffffff", "#ff8fc4"))],
             sheetc=[_noise_mat("ms_sh%d" % i, a, b, scale=120, rough=0.95, bump=0.25) for i, (a, b) in enumerate((("#cfe0f7", "#e4eefc"), ("#ffd7e6", "#ffe6ef"), ("#fff0c4", "#fff7dc")))])
    leaf = _noise_mat("th_leaf", "#357a2c", "#5fae3e", scale=200, rough=0.8, bump=0.8, detail=8)
    B = Batch("mr_shops")
    front(B, M, -6.8, 6.8, 20.0, QS.siding_mat("ms_w1", "#8d5aa8", "#6d4286"), "mr_sign_hats.png", mat("ms_a1", "#7a2f6a", 0.7), (-4.6, 4.6, 0.8, 10.4), None)
    front(B, M, -21.0, -6.8, 18.6, S._brick_mat("ms_w2", "#c25a44", "#a84c3a", "#e0d2c4", scale=2.0), "mr_sign_barber.png", mat("ms_a2", "#2f6fe0", 0.7), (-18.4, -10.0, 1.6, 9.0), M["sheetc"][0])
    front(B, M, 6.8, 21.0, 18.6, QS.siding_mat("ms_w3", "#f0b84a", "#cf9630"), "mr_sign_bakery.png", mat("ms_a3", "#2f8a5a", 0.7), (10.0, 18.4, 1.6, 9.0), M["sheetc"][1])
    B.box((-14, -20, 8.7), (14.2, 10.8, 17.4), M["stone"]); B.box((14, -20, 8.7), (14.2, 10.8, 17.4), M["stone"]); B.box((0, -30, 10), (13.6, 1, 20), M["stone"])   # the houses behind the fronts
    fr = RM.glass(-4.6, 4.6, 0.8, 10.4, Y - 0.2, M["gold"], bulbs=True)
    fr.build()
    # the street seen in the glass: colder, backwards
    R = Batch("mr_refl")
    for j, c in enumerate(("#4f9fe0", "#79bdf0", "#a9dafa", "#d4effd")):
        R.box((0, -29.2, 17 - j * 4.2), (13.4, 0.1, 4.3), emit_mat("ms_rs%d" % j, c, 0.9))
    R.box((0, -21.8, 0.02), (13.2, 15, 0.05), mat("ms_rfl", "#8fb4cc", 0.5)); R.box((0, -26.5, 0.05), (13.2, 4.0, 0.05), mat("ms_rroad", "#5a7690", 0.6))
    for x, c, h in ((-4.4, "#7fa8c8", 7.0), (1.2, "#9a94c4", 8.6), (5.6, "#86b8b0", 6.6)):
        m = mat("ms_rh" + c, c, 0.8); R.box((x, -28.6, h / 2), (4.6, 0.6, h), m); R.box((x, -28.2, h * 0.62), (1.4, 0.1, 1.6), mat("ms_rw", "#dff2ff", 0.3)); R.cone((x, -28.5, h), 3.2, 0.0, 2.2, mat("ms_rr", "#5a6a8c", 0.8), sides=4, rot=math.pi / 4)
    for x in (-5.4, 4.2):
        R.sphere((x, -27.4, 3.0), 1.7, mat("ms_rl", "#5a9f8c", 0.9), seg=12, rings=8)
    for s in (-1, 1):
        R.box((s * 6.6, -21.8, 10), (0.2, 15, 20), emit_mat("ms_rside", "#8fc6ec", 0.6))
    for k, c in enumerate(("#d9443a", "#3f7fd1", "#f2c94c")):                                  # hats on stands in the shop window
        R.cone((-3.7 + k * 0.0 + (7.4 if k == 2 else 0), -15.4 - k * 0.9 if k < 2 else -15.4, 0.8), 0.14, 0.14, 1.5, M["gold"], sides=10)
        x, y = (-3.7 if k < 2 else 3.7), (-15.4 - k * 0.9 if k < 2 else -15.4)
        R.cone((x, y, 2.3), 0.85, 0.85, 0.12, mat("ms_h" + c, c, 0.6), sides=20); R.cone((x, y, 2.4), 0.5, 0.42, 0.7, mat("ms_h" + c, c, 0.6), sides=20)
    R.build(shadows=False)
    for lx in (-2.6, 2.4):
        RM.pendant(lx, -17.4, 8.6, 10.6, "ms_lamp%d" % (lx > 0), 220.0)                       # warm shop lamps glowing in the glass
    point((1.0, -17.6, 8.6), "#f4fbff", 1300.0, 1.5); point((-2.5, -16.6, 7.0), "#fff6e4", 600.0, 1.2)
    SR.wall_img("mr_rule.png", 5.95, Y + 1.5, 6.0, 1.9, 1.22, facing="-y", strength=0.3)   # hangs in front of the gold frame, so nothing covers it
    B.box((5.95, Y + 1.42, 6.0), (2.0, 0.1, 1.32), M["wood_dk"]); B.box((5.95, Y + 0.75, 6.45), (0.14, 1.3, 0.14), M["iron"])
    # the paved square
    pv = [_noise_mat("ms_p%d" % i, a, b, scale=60, rough=0.95, bump=0.45) for i, (a, b) in enumerate((("#c9b79a", "#d8c8ac"), ("#bda88a", "#ccb898"), ("#d6c6aa", "#e2d4ba")))]
    gm = mat("ms_grout", "#8f7f68", 0.95)
    B.box((0, -7.4, 0.06), (46, 13.0, 0.12), gm)
    for i in range(23):
        for j in range(7):
            B.box((-22 + i * 2.0 + (j % 2) * 0.9 - 0.45, -13.0 + j * 1.86, 0.1), (1.9, 1.76, 0.14), pv[(i * 7 + j * 3) % 3])
    pd = mat("ms_puddle", "#4d86ad", 0.03, emit=0.06, spec=1.0)
    for (x, y, r, sx) in ((-15.0, -4.6, 2.9, 1.25), (-12.6, -3.8, 1.6, 1.2), (-17.6, -5.4, 1.4, 1.2), (7.6, -2.6, 0.9, 1.3)):
        B.sphere((x, y, 0.175), r, pd, seg=32, rings=6, scale=(sx, 0.8, 0.006))
    # what the big puddle shows: bright sky patches, a cloud, the chief upside down (feet at y -7.2, head toward the camera)
    sk, cl_ = emit_mat("ms_psky", "#8fd0f4", 0.75), emit_mat("ms_pcl", "#ffffff", 0.9)
    for (x, y, rx, ry, m) in ((-15.6, -4.5, 2.6, 1.7, sk), (-13.0, -4.0, 1.3, 0.8, sk), (-16.9, -4.2, 0.7, 0.3, cl_), (-16.4, -4.0, 0.5, 0.35, cl_), (-13.2, -4.6, 0.8, 0.22, cl_), (-12.6, -3.7, 0.5, 0.16, cl_)):
        B.sphere((x, y, 0.194), 1.0, m, seg=26, rings=6, scale=(rx, ry, 0.003))
    ring = mat("ms_wet", "#9b8a70", 0.35)
    for (x, y, r, sx) in ((-15.0, -4.6, 3.15, 1.25), (-12.6, -3.8, 1.8, 1.2), (-17.6, -5.4, 1.6, 1.2)):
        B.sphere((x, y, 0.172), r, ring, seg=32, rings=6, scale=(sx, 0.8, 0.004))
    # the poster board
    B.box((14, -7.9, 4.6), (6.0, 0.35, 7.4), M["wood_dk"])
    for s in (-1, 1):
        B.box((14 + s * 3.1, -7.9, 4.3), (0.5, 0.5, 8.6), M["iron"]); B.sphere((14 + s * 3.1, -7.9, 8.8), 0.42, M["gold"], seg=12, rings=8)
    B.box((14, -7.8, 8.6), (7.2, 1.4, 0.35), mat("ms_a2", "#2f6fe0", 0.7))
    SR.wall_img("mr_poster.png", 14, -7.68, 4.7, 5.4, 6.6, facing="-y", strength=0.25)
    # tubs, benches, bunting, lamps, a parked scooter
    for x, y in ((-8.0, -11.8), (8.0, -11.8), (-20.5, -11.6), (20.5, -11.6)):
        B.cone((x, y, 0.1), 0.95, 1.2, 1.6, mat("th_pot", "#e0793c", 0.8), sides=18)
        for k in range(12):
            a = k * 0.55
            B.sphere((x + math.cos(a) * 0.75, y + math.sin(a) * 0.75, 2.0 + 0.2 * (k % 3)), 0.5, leaf, seg=8, rings=6); B.sphere((x + math.cos(a) * 0.8, y + math.sin(a) * 0.8, 2.5 + 0.2 * (k % 2)), 0.27, M["fl"][k % 4], seg=8, rings=6)
    for x in (-10.0,):
        B.box((x, -9.6, 1.6), (4.4, 1.5, 0.25), M["wood_dk"]); B.box((x, -10.3, 2.7), (4.4, 0.2, 1.5), M["wood_dk"])
        for s in (-1, 1):
            B.box((x + s * 1.9, -9.7, 0.8), (0.25, 1.4, 1.6), M["iron"])
    for x in (-25.5, 25.5):
        B.box((x, -3.0, 5.5), (0.3, 0.3, 11), M["iron"]); B.box((x, -3.0, 14.2), (0.18, 0.18, 7.0), M["iron"]); B.box((x, -3.0, 11.4), (1.1, 1.1, 1.3), emit_mat("ms_lamp", "#ffe0a0", 2.0)); B.cone((x, -3.0, 12.0), 0.9, 0.0, 0.8, M["iron"], sides=4)
    for k in range(30):                                                                         # bunting between the lamps
        x = -21.7 + k * 1.5; z = 17.5 - 1.6 * (1 - ((x) / 22.5) ** 2)
        me = bpy.data.meshes.new("mr_bunt"); me.from_pydata([(x - 0.55, -3.0, z), (x + 0.55, -3.0, z), (x, -3.0, z - 1.2)], [], [(0, 1, 2)]); me.materials.append(M["fl"][k % 4]); S._link(bpy.data.objects.new("mr_bunt", me))
        B.box((x, -3.0, z + 0.02), (1.55, 0.06, 0.06), M["rope"])
    B.build()


def build(rng, lk):
    night = bool(lk.get("night"))
    ph, pt, pf, pm, pg, pb, pl = QS.house, QS.tree, QS.picket_fence, QS.mailbox, S.grass_mat, QS.bush, QS.streetlight
    QS.house = lambda B, M, x, y0, face, *a, **k: shops(night) if (x == 0 and face == 1) else ph(B, M, x, y0, face, *a, **k)
    QS.picket_fence = lambda B, M, a, b, *r, **k: None if abs((a + b) / 2) < 1 else pf(B, M, a, b, *r, **k)
    QS.mailbox = lambda B, M, x, y: None if abs(x) < 20 else pm(B, M, x, y)
    QS.bush = lambda B, M, r, x, y, s: None if abs(x) < 22 else pb(B, M, r, x, y, s)
    QS.streetlight = lambda B, M, x, y, *a: None if abs(x) < 24 else pl(B, M, x, y, *a)              # no pole between the camera and the shops
    QS.tree = lambda B, M, r, x, y, s=1.0: None if (abs(x) < 24 and y > -20) else pt(B, M, r, x, y, s)
    S.grass_mat = lambda name="grass": _noise_mat(name, "#4f9a35", "#72bb45", scale=46.0, rough=0.95, speck="#3c7f2c", speck_scale=420.0, bump=0.7, detail=8)
    try:
        QS.build(rng, lk)
    finally:
        QS.house, QS.tree, QS.picket_fence, QS.mailbox, S.grass_mat, QS.bush, QS.streetlight = ph, pt, pf, pm, pg, pb, pl
