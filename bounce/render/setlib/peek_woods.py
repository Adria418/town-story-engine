"""peek_woods: the village in the woods where you must never open your eyes outside (DON'T PEEK, 2026-12-26;
metadata in peek_woods.json). Looks: peek_mist (default), peek_night, peek_sepia (+ VARIANT "snow"), peek_sunset.

Layout (camera from +y). A clearing of packed dirt and moss around THE WELL at the origin (stone ring, shingle
roof, crank, bucket). Log cabins round it, every one with its windows painted black:
  MILO's cabin (-16, 2) facing +x (door at x -11), with a little scraped peephole in the front window; hollow, with
  a lived-in room inside (stove, table, beds, shelves, a lantern, Grandpa's chair, a mirror on the wall)
  cabin B (16, -2) facing -x | cabin C (-9, -18) | cabin D (10, -19) | cabin E (24, 14)
Guide ropes on knotted posts run from every door to the well (Milo's rope has ten big knots). Around the clearing:
woodpiles, a chopping stump, rain barrels, a laundry line, a fenced vegetable patch, lantern posts, a warning bell,
a carved EYES SHUT sign, bird feeders, ferns, mushrooms, rocks and fallen logs, and the PEOPLE TREES: trees whose
trunks still have the shape of a person (two legs, arms up, a knot face) with a cap, scarf or glasses caught in them.
Beyond: a thick misty forest of pines, oaks and bare trees out to the hills.
VARIANT: "base" (default) | "snow" (Grandpa's flashback: snow on the ground and roofs) | "mirrors" (mirrors hung
on posts round the well) | "down" (the mirrors pulled down, lying face-down in the dirt).
"""
import importlib.util
import math
import os
import random

import bpy

import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane, point

_d = os.path.dirname(__file__)
_spec = importlib.util.spec_from_file_location("qs_mats_pw", os.path.join(_d, "quiet_street.py"))
QS = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(QS)
_spec = importlib.util.spec_from_file_location("lt_kit_pw", os.path.join(_d, "laugh_town.py"))
LT = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(LT)

VARIANT = "base"
SNOWY = ("snow", "frost", "frost_still", "frost_cut")


def _fr():
    """NO COUNTDOWN's frozen town (frost = alive, frost_still = everything stopped, frost_cut = Milo's room open)."""
    return VARIANT.startswith("frost")
WELL = (0.0, 0.0)
CABINS = (("milo", (-16.0, 2.0), -90.0), ("b", (16.0, -2.0), 90.0), ("c", (-9.0, -18.0), -26.6),
          ("d", (10.0, -19.0), 28.0), ("e", (24.0, 14.0), 120.0))
CW, CD, CH = 10.0, 8.0, 5.6          # cabin width (u), depth (v), wall height
MILO_DOOR = (-11.0, 2.0)


def R(c, th, u, v):
    a = math.radians(th)
    return (c[0] + u * math.cos(a) - v * math.sin(a), c[1] + u * math.sin(a) + v * math.cos(a))


def tube(B, m, p0, p1, r, sides=8):
    """A round log / branch / pipe between two points."""
    vs, fs = B.parts.setdefault(m, ([], []))
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    L = math.sqrt(dx * dx + dy * dy + dz * dz) or 1.0
    d = (dx / L, dy / L, dz / L)
    up = (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0)
    a = (d[1] * up[2] - d[2] * up[1], d[2] * up[0] - d[0] * up[2], d[0] * up[1] - d[1] * up[0])
    la = math.sqrt(sum(c * c for c in a)) or 1.0
    a = tuple(c / la for c in a)
    b = (d[1] * a[2] - d[2] * a[1], d[2] * a[0] - d[0] * a[2], d[0] * a[1] - d[1] * a[0])
    o = len(vs)
    r0, r1 = (r, r) if not isinstance(r, tuple) else r
    for p, rr in ((p0, r0), (p1, r1)):
        for k in range(sides):
            t = 2 * math.pi * k / sides
            ca, sa = math.cos(t) * rr, math.sin(t) * rr
            vs.append((p[0] + a[0] * ca + b[0] * sa, p[1] + a[1] * ca + b[1] * sa, p[2] + a[2] * ca + b[2] * sa))
    for k in range(sides):
        k2 = (k + 1) % sides
        fs.append((o + k, o + k2, o + sides + k2, o + sides + k))
    fs.append(tuple(o + k for k in reversed(range(sides))))
    fs.append(tuple(o + sides + k for k in range(sides)))


# ------------------------------------------------------------------ pieces

def cabin(B, M, rng, name, c, th, snow, lights):
    """A log cabin: round logs with notched corners, a stone base, a plank gable roof, a stone chimney, a porch with
    steps and a railing, a plank door, windows painted black (Milo's has a scraped peephole)."""
    hw, hd = CW / 2, CD / 2
    P = lambda u, v: R(c, th, u, v)
    B.box(P(0, 0) + (0.3,), (CW + 0.6, CD + 0.6, 0.6), M["stone"], yaw=th)          # stone footing
    n = 11
    for i in range(n):                                                                # wall logs
        z = 0.75 + i * (CH - 0.6) / n
        lg = M["log"] if i % 3 else M["log2"]
        for (u0, v0, u1, v1) in ((-hw - 0.5, hd, hw + 0.5, hd), (-hw - 0.5, -hd, hw + 0.5, -hd)):
            if name == "milo" and v0 > 0 and z < 5.0:                                 # Milo's front: door + window
                segs = [(-hw - 0.5, -4.4), (-2.2, -1.4), (1.4, hw + 0.5)]
                if not (2.3 < z < 4.45):
                    segs.append((-4.4, -2.2))
                if z >= 4.2:
                    segs.append((-1.4, 1.4))
                for (a0, a1) in segs:
                    tube(B, lg, P(a0, v0) + (z + 0.27,), P(a1, v0) + (z + 0.27,), 0.3, 7)
                continue
            tube(B, lg, P(u0, v0) + (z + 0.27,), P(u1, v1) + (z + 0.27,), 0.3, 7)
        for (u0, v0, u1, v1) in ((-hw, -hd - 0.5, -hw, hd + 0.5), (hw, -hd - 0.5, hw, hd + 0.5)):
            if name == "milo" and VARIANT in ("cut", "frost_cut") and u0 < 0:                        # the side wall taken away
                continue
            tube(B, lg, P(u0, v0) + (z,), P(u1, v1) + (z,), 0.3, 7)
    for u in ((-hw, hw) if not (name == "milo" and VARIANT in ("cut", "frost_cut")) else (hw,)):    # gable ends
        for j in range(5):
            z = CH + 0.3 + j * 0.55
            half = hd * (1 - (j + 0.5) / 5.5)
            tube(B, M["log"], P(u, -half) + (z,), P(u, half) + (z,), 0.28, 7)
    roof_m = M["snow"] if snow else M["roof"]
    for sv in (-1, 1):                                                                # plank roof
        rise, run = 3.0, hd + 1.0
        L = math.hypot(rise, run)
        pitch = math.degrees(math.atan2(rise, run))
        for k in range(9):
            u = -hw - 0.9 + k * (CW + 1.8) / 9 + (CW + 1.8) / 18
            vm, zm = sv * run / 2, CH + 0.3 + rise / 2
            # each plank is a thin box tilted down toward the eave: build with a quad strip
            pts = []
            for (uu, vv, zz) in ((u - (CW + 1.8) / 18 + 0.03, 0, CH + 0.3 + rise), (u + (CW + 1.8) / 18 - 0.03, 0, CH + 0.3 + rise),
                                 (u + (CW + 1.8) / 18 - 0.03, sv * run, CH + 0.3), (u - (CW + 1.8) / 18 + 0.03, sv * run, CH + 0.3)):
                x, y = P(uu, vv)
                pts.append((x, y, zz + 0.12 + (0.04 if k % 2 else 0)))
            LT.quad(B, roof_m if snow else (M["roof"] if k % 3 else M["roof2"]), pts if sv > 0 else pts[::-1])
            pts2 = [(p[0], p[1], p[2] - 0.12) for p in pts]
            LT.quad(B, M["roof_under"], pts2[::-1] if sv > 0 else pts2)
    tube(B, M["log2"], P(-hw - 1.0, 0) + (CH + 3.35,), P(hw + 1.0, 0) + (CH + 3.35,), 0.32, 7)   # ridge log
    cu, cv = (hw - 1.6, -hd + 1.6)                                                    # stone chimney
    for j in range(9):
        x, y = P(cu, cv)
        B.box((x, y, CH - 1.0 + j * 0.8), (1.8 - (j % 2) * 0.1, 1.8, 0.8), M["stone" if j % 2 else "stone2"], yaw=th + j * 3)
    x, y = P(cu, cv)
    B.box((x, y, CH + 6.3), (2.1, 2.1, 0.35), M["stone2"], yaw=th)
    smoke_at = (x, y, CH + 6.7)
    # porch: deck, steps, posts, railing, a little roof
    for k in range(7):
        x, y = P(-hw + 0.7 + k * (CW - 1.4) / 6.2, hd + 1.4)
        B.box((x, y, 0.55), ((CW - 1.4) / 6.6, 2.6, 0.18), M["plank"] if k % 2 else M["plank2"], yaw=th)
    for k in range(2):
        x, y = P(0, hd + 3.0 + k * 0.7)
        B.box((x, y, 0.32 - k * 0.16), (2.6, 0.7, 0.18), M["plank2"], yaw=th)
    for u in (-hw + 0.4, -1.8, 1.8, hw - 0.4):
        x, y = P(u, hd + 2.5)
        tube(B, M["log2"], (x, y, 0.6), (x, y, 4.2), 0.18, 6)
    for (a0, a1) in ((-hw + 0.4, -1.8), (1.8, hw - 0.4)):
        tube(B, M["log2"], P(a0, hd + 2.5) + (1.7,), P(a1, hd + 2.5) + (1.7,), 0.1, 6)
    x, y = P(0, hd + 1.5)
    B.box((x, y, 4.35), (CW + 0.4, 3.6, 0.16), M["roof2"], yaw=th)
    # door (Milo's is open a crack so the room shows), windows painted black
    dx, dy = P(0, hd + 0.05)
    B.box((dx, dy, 2.0), (2.8, 0.25, 3.6), M["plank3"], yaw=th) if name != "milo" else None
    if name == "milo":
        x, y = P(-1.2, hd + 0.9)
        B.box((x, y, 2.0), (0.22, 2.6, 3.6), M["plank3"], yaw=th + 8)                 # door swung open
        x, y = P(-1.2 + 0.25, hd + 1.6)
        B.box((x, y, 2.0), (0.12, 0.25, 0.25), M["iron"], yaw=th)
    else:
        for z in (0.9, 3.1):
            x, y = P(0, hd + 0.2)
            B.box((x, y, z), (2.6, 0.1, 0.18), M["iron"], yaw=th)
        x, y = P(0.9, hd + 0.25)
        B.sphere((x, y, 2.0), 0.13, M["brass"], seg=6, rings=4)
    for wu in ((-3.3, 3.1) if (name != "milo" or _fr()) else (3.1,)):
        x, y = P(wu, hd + 0.12)
        B.box((x, y, 2.7), (2.0, 0.12, 1.8), M["blackpaint"], yaw=th)
        for (fu, fz, sw, sh) in ((0, 1.75, 2.4, 0.22), (0, 3.65, 2.4, 0.22), (-1.1, 2.7, 0.22, 2.1), (1.1, 2.7, 0.22, 2.1),
                                 (0, 2.7, 0.12, 1.8), (0, 2.7, 2.0, 0.12)):
            x, y = P(wu + fu, hd + 0.2)
            B.box((x, y, fz), (sw, 0.14, sh), M["frame"], yaw=th)
        x, y = P(wu, hd + 0.5)
        B.box((x, y, 1.55), (2.6, 0.8, 0.2), M["plank2"], yaw=th)                     # window box with herbs
        for f in range(4):
            x, y = P(wu - 0.9 + f * 0.6, hd + 0.5)
            B.sphere((x, y, 1.85), 0.32, M["leaf%d" % (f % 3)], seg=7, rings=5, jitter=rng)
    if name == "milo" and not _fr():                                                  # the peephole window
        wu = -3.3
        WZ = 3.5                                                                      # at Milo's eye height
        for (pu, pz, pw, ph) in ((-0.7, WZ, 0.6, 1.8), (0.7, WZ, 0.6, 1.8), (0, WZ + 0.65, 0.8, 0.5), (0, WZ - 0.65, 0.8, 0.5)):
            x, y = P(wu + pu, hd + 0.12)
            B.box((x, y, pz), (pw, 0.12, ph), M["blackpaint"], yaw=th)
        for (fu, fz, sw, sh) in ((0, WZ - 0.95, 2.4, 0.22), (0, WZ + 0.95, 2.4, 0.22), (-1.1, WZ, 0.22, 2.1), (1.1, WZ, 0.22, 2.1)):
            x, y = P(wu + fu, hd + 0.2)
            B.box((x, y, fz), (sw, 0.14, sh), M["frame"], yaw=th)
        x, y = P(wu, hd + 0.5)
        B.box((x, y, WZ - 1.15), (2.6, 0.8, 0.2), M["plank2"], yaw=th)
        for k in range(10):                                                           # paint flakes round the hole
            a = 2 * math.pi * k / 10
            x, y = P(wu + math.cos(a) * 0.48, hd + 0.16)
            B.box((x, y, WZ + math.sin(a) * 0.3), (0.16, 0.05, 0.12), M["blackpaint"], yaw=th + k * 17)
    # lived-in clutter round the cabin
    x, y = P(-hw - 1.3, hd - 1.0) if not (name == "milo" and VARIANT in ("cut", "frost_cut")) else P(hw + 1.3, hd - 1.0)
    B.cone((x, y, 0), 0.7, 0.75, 1.8, M["barrel"], sides=10)                          # rain barrel
    B.cone((x, y, 1.8), 0.76, 0.76, 0.08, M["iron"], sides=10)
    B.cone((x, y, 1.86), 0.62, 0.62, 0.02, M["water"], sides=10)
    for j in range(3):                                                                # woodpile under the side eave
        for k in range(6 - j):
            x, y = P(hw + 1.2, -hd + 1.2 + k * 0.62 + j * 0.31)
            tube(B, M["logend"] if (k + j) % 2 else M["log2"], (x - 0.5, y, 0.3 + j * 0.55), (x + 0.5, y, 0.3 + j * 0.55), 0.28, 7)
    if lights:
        x, y = P(2.6, hd + 2.2)
        B.box((x, y, 3.6), (0.5, 0.5, 0.7), M["lamp_on"], yaw=th)
    else:
        x, y = P(2.6, hd + 2.2)
        B.box((x, y, 3.6), (0.5, 0.5, 0.7), M["lamp_glass"], yaw=th)
    x, y = P(2.6, hd + 2.2)
    B.box((x, y, 4.0), (0.62, 0.62, 0.1), M["iron"], yaw=th)
    return smoke_at


def milo_room(B, M, rng, c, th, lights):
    """Inside Milo's cabin: plank floor, iron stove, table and stools, two beds with quilts, shelves of jars, a rug,
    Grandpa's rocking chair, a small mirror on the wall, coats and blindfolds on pegs by the door."""
    P = lambda u, v: R(c, th, u, v)
    hw, hd = CW / 2 - 0.35, CD / 2 - 0.35
    for k in range(10):
        x, y = P(-hw + (k + 0.5) * 2 * hw / 10, 0)
        B.box((x, y, 0.62), (2 * hw / 10 - 0.04, 2 * hd, 0.08), M["plank" if k % 2 else "plank2"], yaw=th)
    x, y = P(0, 0)
    B.box((x, y, 0.68), (4.0, 3.0, 0.04), M["rug"], yaw=th)
    x, y = P(-hw + 1.2, -hd + 1.2)                                                     # stove
    B.box((x, y, 1.4), (1.6, 1.4, 1.6), M["iron"], yaw=th)
    B.box((x, y, 1.1), (0.8, 0.1, 0.5), M["fire"] if lights else M["iron"], yaw=th)
    tube(B, M["iron"], (x, y, 2.2), (x, y, CH + 1.0), 0.22, 8)
    x, y = P(1.5, -1.0)                                                                # table, stools, things on it
    B.box((x, y, 2.0), (3.0, 1.8, 0.16), M["plank3"], yaw=th)
    for (du, dv) in ((-1.3, -0.7), (1.3, -0.7), (-1.3, 0.7), (1.3, 0.7)):
        xx, yy = P(1.5 + du, -1.0 + dv)
        B.box((xx, yy, 1.3), (0.18, 0.18, 1.4), M["plank3"], yaw=th)
    for du in (-1.0, 1.0):
        xx, yy = P(1.5 + du, -2.4)
        B.cone((xx, yy, 0.62), 0.4, 0.4, 0.9, M["plank2"], sides=8)
    xx, yy = P(1.0, -1.0)
    B.cone((xx, yy, 2.1), 0.25, 0.22, 0.4, M["mug"], sides=8)
    xx, yy = P(2.2, -0.8)
    B.cone((xx, yy, 2.1), 0.35, 0.25, 0.5, M["jar"], sides=8)
    lx, ly = P(1.8, -1.2)                                                              # the lantern
    B.box((lx, ly, 2.45), (0.4, 0.4, 0.55), M["lamp_on"] if lights else M["lamp_glass"], yaw=th)
    B.box((lx, ly, 2.77), (0.5, 0.5, 0.08), M["iron"], yaw=th)
    for sv, col in ((-1, "quilt_a"), (1, "quilt_b")):                                 # bunk beds along the back
        for z in (1.1, 3.3):
            x, y = P(sv * 2.4 - 0.8, -hd + 1.1)
            B.box((x, y, z), (3.8, 1.9, 0.35), M["plank2"], yaw=th)
            B.box((x, y, z + 0.3), (3.6, 1.8, 0.3), M[col if z < 2 else ("quilt_b" if col == "quilt_a" else "quilt_a")], yaw=th)
            x2, y2 = P(sv * 2.4 - 0.8 - 1.4, -hd + 1.1)
            B.box((x2, y2, z + 0.55), (0.8, 1.4, 0.3), M["pillow"], yaw=th)
    for z in (2.6, 3.6):                                                               # shelves of jars
        x, y = P(hw - 0.4, -1.0)
        B.box((x, y, z), (0.6, 3.2, 0.1), M["plank3"], yaw=th)
        for j in range(5):
            xx, yy = P(hw - 0.4, -2.3 + j * 0.65)
            B.cone((xx, yy, z + 0.05), 0.2, 0.18, 0.5, M[("jar", "jar2", "jar3")[(j + int(z)) % 3]], sides=8)
    x, y = P(-3.5, -hd + 0.25)                                                         # mirror on the back wall
    B.box((x, y, 3.0), (1.3, 0.08, 1.7), M["frame"], yaw=th)
    B.box((x, y, 3.0), (1.05, 0.1, 1.45), M["mirror"], yaw=th)
    for j in range(4):                                                                 # pegs: coats + blindfolds
        x, y = P(-2.6 + j * 0.8, hd - 0.15)
        B.box((x, y, 3.7), (0.12, 0.3, 0.12), M["plank3"], yaw=th)
        B.box((x, y, 3.35), (0.5, 0.12, 0.7 if j % 2 else 0.25), M[("cloth_a", "coat", "cloth_b", "coat2")[j]], yaw=th)
    cu0, cv0 = -3.2, -1.8                                                              # Grandpa's chair
    x, y = P(cu0, cv0)
    B.box((x, y, 1.4), (1.4, 1.4, 0.16), M["plank3"], yaw=th + 30)
    xb, yb = P(cu0 - 0.4, cv0 - 0.4)
    B.box((xb, yb, 2.3), (1.4, 0.16, 1.8), M["plank3"], yaw=th + 30)
    for sgn in (-1, 1):
        xr, yr = P(cu0 + sgn * 0.5, cv0 + sgn * 0.4)
        B.box((xr, yr, 0.85), (0.12, 1.8, 0.2), M["plank2"], yaw=th + 30)
    B.box((x, y, 1.55), (1.3, 1.3, 0.12), M["quilt_a"], yaw=th + 30)
    if lights:
        return (lx, ly, 3.0)
    return None


def people_tree(B, M, rng, x, y, s=1.0, item=None, yaw=None):
    """A tree that used to be a person: two root-legs, a trunk body, two branch-arms raised up, a knot face, a crown;
    sometimes a cap, scarf or glasses still caught on it."""
    yaw = rng.uniform(0, 360) if yaw is None else yaw
    a = math.radians(yaw)
    fx, fy = -math.sin(a), math.cos(a)                    # the way the face looks
    sx, sy = math.cos(a), math.sin(a)
    bark = M["bark"] if rng.random() < 0.6 else M["bark2"]
    for sg in (-1, 1):                                    # legs, splayed into roots
        tube(B, bark, (x + sg * sx * 0.9 * s, y + sg * sy * 0.9 * s, 0), (x + sg * sx * 0.35 * s, y + sg * sy * 0.35 * s, 3.2 * s),
             (0.55 * s, 0.4 * s), 8)
        tube(B, bark, (x + sg * sx * 0.9 * s, y + sg * sy * 0.9 * s, 0.1), (x + sg * sx * 1.9 * s + fx * 0.6, y + sg * sy * 1.9 * s + fy * 0.6, 0),
             (0.35 * s, 0.15 * s), 6)
    tube(B, bark, (x, y, 2.8 * s), (x, y, 8.0 * s), (0.85 * s, 0.6 * s), 9)            # the body
    hx, hy, hz = x, y, 8.6 * s                                                          # the head bulge
    B.sphere((hx, hy, hz), 1.0 * s, bark, seg=9, rings=6, scale=(1, 1, 1.15), jitter=rng)
    for (du, dz) in ((-0.38, 0.25), (0.38, 0.25)):                                     # hollow eyes + mouth
        B.sphere((hx + sx * du * s + fx * 0.82 * s, hy + sy * du * s + fy * 0.82 * s, hz + dz * s), 0.2 * s, M["hollow"], seg=6, rings=4,
                 scale=(1, 1, 1.3))
    B.sphere((hx + fx * 0.86 * s, hy + fy * 0.86 * s, hz - 0.4 * s), 0.24 * s, M["hollow"], seg=6, rings=4, scale=(1.4, 1, 0.8))
    for sg in (-1, 1):                                    # arms up, ending in twig fingers and a crown
        ex, ey, ez = x + sg * sx * 2.6 * s, y + sg * sy * 2.6 * s, 10.5 * s
        tube(B, bark, (x + sg * sx * 0.6 * s, y + sg * sy * 0.6 * s, 7.2 * s), (ex, ey, ez), (0.4 * s, 0.2 * s), 7)
        for t in range(3):
            tt = (t - 1) * 0.6
            tube(B, bark, (ex, ey, ez), (ex + sg * sx * (0.6 + 0.3 * t) * s + fx * tt, ey + sg * sy * (0.6 + 0.3 * t) * s + fy * tt,
                                         ez + (1.4 - 0.3 * abs(t - 1)) * s), (0.16 * s, 0.05 * s), 5)
        for k in range(6):
            B.sphere((ex + rng.uniform(-1.4, 1.4) * s, ey + rng.uniform(-1.4, 1.4) * s, ez + rng.uniform(0.6, 2.6) * s),
                     rng.uniform(1.1, 1.7) * s, M["leaf%d" % rng.randrange(3)], seg=7, rings=5, jitter=rng)
    for k in range(5):
        B.sphere((x + rng.uniform(-1.6, 1.6) * s, y + rng.uniform(-1.6, 1.6) * s, 11.0 * s + rng.uniform(0, 2.0) * s),
                 rng.uniform(1.4, 2.0) * s, M["leaf%d" % rng.randrange(3)], seg=7, rings=5, jitter=rng)
    B.sphere((x + fx * 0.5, y + fy * 0.5, 4.5 * s), 0.5 * s, M["moss"], seg=6, rings=4, scale=(1.3, 0.5, 1.6), jitter=rng)
    if item == "cap":
        B.sphere((hx, hy, hz + 0.9 * s), 0.85 * s, M["cap"], seg=10, rings=5, scale=(1, 1, 0.55))
        B.box((hx + fx * 0.85 * s, hy + fy * 0.85 * s, hz + 0.7 * s), (1.0 * s, 1.0 * s, 0.1), M["cap"], yaw=yaw)
    elif item == "scarf":
        B.cone((x, y, 7.2 * s), 1.0 * s, 0.9 * s, 0.6 * s, M["scarf_b"], sides=10)
        B.box((x + fx * 0.9 * s, y + fy * 0.9 * s, 6.2 * s), (0.45 * s, 0.2, 1.6 * s), M["scarf_b"], yaw=yaw)
    elif item == "glasses":
        for sg in (-1, 1):
            B.cone((hx + sx * sg * 0.38 * s + fx * 0.95 * s, hy + sy * sg * 0.38 * s + fy * 0.95 * s, hz + 0.25 * s - 0.04),
                   0.27 * s, 0.27 * s, 0.06, M["iron"], sides=10)
    elif item == "bag":
        B.box((x + fx * 0.7 * s, y + fy * 0.7 * s, 5.0 * s), (1.0 * s, 0.4 * s, 1.0 * s), M["cloth_a"], yaw=yaw)


def pine(B, M, rng, x, y, s=1.0, snow=False):
    th = 3.0 * s
    B.cone((x, y, 0), 0.55 * s, 0.35 * s, th + 1.5 * s, M["bark2"], sides=7)
    for k in range(5):
        r = (3.2 - k * 0.55) * s
        B.cone((x, y, th + k * 2.1 * s), r, 0.0, 3.6 * s, M["snowpine"] if (snow and k % 2) else M["pine%d" % ((k + int(x)) % 2)],
               sides=8, rot=rng.uniform(0, 1))


def oak(B, M, rng, x, y, s=1.0):
    QS.tree({"bark": B, "leaf": B}, M, rng, x, y, s)


def bare(B, M, rng, x, y, s=1.0):
    tube(B, M["bark"], (x, y, 0), (x, y, 9 * s), (0.6 * s, 0.25 * s), 8)
    for k in range(6):
        a = rng.uniform(0, 2 * math.pi)
        z = rng.uniform(4, 8.5) * s
        L = rng.uniform(2.0, 4.0) * s
        tube(B, M["bark"], (x, y, z), (x + math.cos(a) * L, y + math.sin(a) * L, z + rng.uniform(1.0, 2.5) * s), (0.22 * s, 0.05), 5)


def knot_rope(B, M, p0, p1, knots, z=3.0):
    """A guide rope on posts from p0 to p1 at hand height, with big knots along it."""
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(1, int(L // 4.5))
    for k in range(n + 1):
        t = k / n
        x, y = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
        tube(B, M["post"], (x, y, 0), (x, y, z + 0.4), 0.16, 6)
        B.sphere((x, y, z + 0.45), 0.2, M["post"], seg=6, rings=4)
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        a = (p0[0] + (p1[0] - p0[0]) * t0, p0[1] + (p1[1] - p0[1]) * t0, z)
        b = (p0[0] + (p1[0] - p0[0]) * t1, p0[1] + (p1[1] - p0[1]) * t1, z)
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z - 0.25)                        # a little sag
        LT.rope(B, M["rope"], a, m, 0.1)
        LT.rope(B, M["rope"], m, b, 0.1)
    for k in range(knots):
        t = (k + 0.5) / knots
        x, y = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
        sag = 0.25 * math.sin(math.pi * ((t * n) % 1.0))
        B.sphere((x, y, z - sag), 0.22, M["rope_knot"], seg=7, rings=5, scale=(1.2, 1.2, 1.0))


def well(B, M, rng):
    x, y = WELL
    for j in range(5):                                                                 # stone ring
        for k in range(16):
            a = 2 * math.pi * (k + 0.5 * (j % 2)) / 16
            B.box((x + math.cos(a) * 2.2, y + math.sin(a) * 2.2, 0.25 + j * 0.45), (1.0, 0.75, 0.45),
                  M["stone" if (j + k) % 3 else "stone2"], yaw=math.degrees(a) + 90)
    B.cone((x, y, 2.4), 2.65, 2.65, 0.25, M["stone2"], sides=16)
    B.cone((x, y, 0.5), 1.8, 1.8, 0.02, M["deep"], sides=16)
    B.cone((x, y, 1.2), 1.75, 1.75, 0.02, M["water_dk"], sides=16)
    for sx in (-1, 1):
        tube(B, M["log2"], (x + sx * 2.3, y, 2.5), (x + sx * 2.3, y, 6.6), 0.22, 7)
    tube(B, M["log2"], (x - 2.6, y, 5.2), (x + 2.6, y, 5.2), 0.2, 8)                    # crank axle + handle
    tube(B, M["iron"], (x + 2.6, y, 5.2), (x + 2.6, y + 0.8, 5.2), 0.06, 6)
    tube(B, M["iron"], (x + 2.6, y + 0.8, 5.2), (x + 3.1, y + 0.8, 5.2), 0.06, 6)
    B.cone((x, y, 5.0), 0.36, 0.36, 0.42, M["rope"], sides=10)
    LT.rope(B, M["rope"], (x, y, 5.0), (x, y, 3.4), 0.06)
    B.cone((x, y, 2.75), 0.5, 0.6, 0.7, M["barrel"], sides=10)                       # bucket resting on the rim
    B.cone((x, y, 3.42), 0.62, 0.62, 0.06, M["iron"], sides=10)
    for sv in (-1, 1):                                                                 # shingle roof
        for k in range(5):
            v0, v1 = sv * k * 0.7, sv * (k + 1) * 0.7 + sv * 0.1
            z0, z1 = 7.9 - k * 0.45, 7.9 - (k + 1) * 0.45
            pts = [(x - 3.2, y + v0, z0), (x + 3.2, y + v0, z0), (x + 3.2, y + v1, z1), (x - 3.2, y + v1, z1)]
            LT.quad(B, M["snow"] if VARIANT in SNOWY else M["shingle%d" % (k % 2)], pts if sv > 0 else pts[::-1])
    tube(B, M["log2"], (x - 3.3, y, 7.95), (x + 3.3, y, 7.95), 0.18, 7)


def build(rng, lk):
    name = str(lk.get("name", ""))
    night = bool(lk.get("night")) or "night" in name
    snow = VARIANT in SNOWY
    lights = night or "sunset" in name
    M = dict(
        floor=_noise_mat("pw_floor", "#4a3a2a", "#6a5434", scale=60, rough=0.98, speck="#2a3a1e", bump=0.8, detail=8),
        dirt=_noise_mat("pw_dirt", "#6a5236", "#8a6c48", scale=140, rough=0.97, speck="#4a3a26", bump=0.7, detail=7),
        moss=_noise_mat("pw_moss", "#3e6a2a", "#5f8f3a", scale=300, rough=0.95, speck="#2a4a1e", bump=0.8, detail=7),
        snowg=_noise_mat("pw_snowg", "#e8ecf0", "#ffffff", scale=120, rough=0.8, speck="#cdd6e0", bump=0.5, detail=6),
        snow=_noise_mat("pw_snow", "#eef2f6", "#ffffff", scale=200, rough=0.7, bump=0.4, detail=5),
        snowpine=_noise_mat("pw_snowpine", "#dfe8ee", "#f6fafc", scale=200, rough=0.8, bump=0.4),
        log=QS.wood_mat("pw_log", "#6a4a2e", "#8a6440", scale=2.0, rough=0.85),
        log2=QS.wood_mat("pw_log2", "#57391f", "#74502e", scale=2.0, rough=0.88),
        logend=_noise_mat("pw_logend", "#b08452", "#d2a66e", scale=500, rough=0.85, bump=0.4),
        plank=QS.wood_mat("pw_plank", "#7a5638", "#9a7048", rough=0.75),
        plank2=QS.wood_mat("pw_plank2", "#6a4a30", "#84603e", rough=0.8),
        plank3=QS.wood_mat("pw_plank3", "#4e3420", "#664630", rough=0.8),
        roof=QS.wood_mat("pw_roof", "#4a3a2e", "#5e4a3a", scale=3.0, rough=0.9),
        roof2=QS.wood_mat("pw_roof2", "#3e3026", "#52402f", scale=3.0, rough=0.9),
        roof_under=mat("pw_roof_under", "#2a1e16", 0.9),
        shingle0=QS.shingle_mat("pw_shingle0", "#4a4038", "#5c5046"), shingle1=QS.shingle_mat("pw_shingle1", "#3e3630", "#50463e"),
        stone=_noise_mat("pw_stone", "#7d7b76", "#9c9993", scale=300, rough=0.92, speck="#5a5a50", bump=0.9, detail=8),
        stone2=_noise_mat("pw_stone2", "#6a6964", "#86847e", scale=300, rough=0.92, speck="#4a5a3a", bump=0.9, detail=8),
        blackpaint=_noise_mat("pw_black", "#0c0c0e", "#1c1c20", scale=500, rough=0.6, bump=0.3),
        frame=QS.wood_mat("pw_frame", "#e7dcc6", "#f4ecdc", rough=0.6),
        iron=_noise_mat("pw_iron", "#1c1e22", "#30333a", scale=500, rough=0.45, speck="#5a3a28", bump=0.3, detail=5),
        brass=_noise_mat("pw_brass", "#a8822f", "#d8b25a", scale=600, rough=0.25, bump=0.2),
        barrel=QS.wood_mat("pw_barrel", "#7a4a26", "#94603a", rough=0.7),
        water=mat("pw_water", "#4a7a8a", 0.04, spec=0.9), water_dk=mat("pw_water_dk", "#1e3640", 0.03, spec=1.0),
        deep=mat("pw_deep", "#05080a", 1.0),
        lamp_on=emit_mat("pw_lamp_on", "#ffcf82", 10.0), lamp_glass=mat("pw_lamp_glass", "#efe2c0", 0.2, emit=0.4),
        fire=emit_mat("pw_fire", "#ff8a2a", 8.0),
        bark=QS.wood_mat("pw_bark", "#3a2b22", "#5a4535", scale=3.0, rough=0.95),
        bark2=QS.wood_mat("pw_bark2", "#2e241e", "#4a3a2e", scale=3.0, rough=0.95),
        hollow=mat("pw_hollow", "#0e0906", 1.0),
        leaf0=_noise_mat("pw_leaf0", "#2c5a24", "#4f8a34", scale=260, rough=0.8, speck="#1d3a18", bump=0.9, detail=8),
        leaf1=_noise_mat("pw_leaf1", "#3a6a2a", "#6aa242", scale=260, rough=0.8, speck="#24461c", bump=0.9, detail=8),
        leaf2=_noise_mat("pw_leaf2", "#5a6a2a", "#8a8a34", scale=260, rough=0.8, speck="#3a3a18", bump=0.9, detail=8),
        pine0=_noise_mat("pw_pine0", "#1f4a2e", "#2e6a3e", scale=200, rough=0.85, speck="#123020", bump=0.9, detail=7),
        pine1=_noise_mat("pw_pine1", "#26553a", "#357a4a", scale=200, rough=0.85, speck="#163a26", bump=0.9, detail=7),
        fern=_noise_mat("pw_fern", "#3f7a34", "#5f9a44", scale=300, rough=0.85, bump=0.6),
        shroom=mat("pw_shroom", "#d6342c", 0.5), shroom_w=mat("pw_shroom_w", "#f4ecdc", 0.6),
        post=QS.wood_mat("pw_post", "#6a4a2e", "#84603e", rough=0.85),
        rope=_noise_mat("pw_rope", "#b8995e", "#d4b678", scale=900, rough=0.95, bump=0.6),
        rope_knot=_noise_mat("pw_rope_knot", "#a8894e", "#c8a868", scale=900, rough=0.95, bump=0.8),
        cap=mat("pw_cap", "#2f6fd1", 0.7), scarf_b=mat("pw_scarf_b", "#e0a62a", 0.9),
        cloth_a=mat("pw_cloth_a", "#5a3b2e", 0.95), cloth_b=mat("pw_cloth_b", "#2e4a3b", 0.95),
        coat=mat("pw_coat", "#7a2e2e", 0.9), coat2=mat("pw_coat2", "#2e3e6a", 0.9),
        rug=_noise_mat("pw_rug", "#8a3a2a", "#b85a3a", scale=900, rough=1.0, bump=0.4),
        quilt_a=_noise_mat("pw_quilt_a", "#3a6aa8", "#e8d8b0", scale=60, rough=0.95, bump=0.3),
        quilt_b=_noise_mat("pw_quilt_b", "#a83a4a", "#f0d8a0", scale=60, rough=0.95, bump=0.3),
        pillow=mat("pw_pillow", "#f4efe4", 0.9),
        mug=mat("pw_mug", "#5fa8d3", 0.3), jar=mat("pw_jar", "#d9a441", 0.2, spec=0.8),
        jar2=mat("pw_jar2", "#a8343a", 0.2, spec=0.8), jar3=mat("pw_jar3", "#6aa85a", 0.2, spec=0.8),
        mirror=mat("pw_mirror", "#cfe9ff", 0.02, emit=0.35, spec=1.0),
        pumpkin=_noise_mat("pw_pumpkin", "#d9741f", "#f08a2a", scale=500, rough=0.6, bump=0.4),
        cabbage=_noise_mat("pw_cabbage", "#6aa84a", "#9ad46a", scale=500, rough=0.7, bump=0.6),
        bell=_noise_mat("pw_bell", "#8a6a2a", "#c9963a", scale=300, rough=0.3, speck="#4a6a4a", bump=0.4, detail=6),
        sheet=LT.fabric_mat("pw_sheet", "#e8e0d0"), hill=_noise_mat("pw_hill", "#2f5a34", "#45784a", scale=50, rough=0.95, bump=0.3),
        bird=mat("pw_bird", "#5a4a3e", 0.7), bird_r=mat("pw_bird_r", "#c8503a", 0.7),
    )
    # the laundry line needs the laugh_town pyjama/sheet materials
    for k, c in (("pj_blue", "#8ec5ff"), ("pj_pink", "#e9b0a0"), ("pj_yellow", "#e8d8a0"), ("pj_green", "#a8c89c"),
                 ("blanket", "#c8a8d8")):
        M[k] = LT.fabric_mat("pw_" + k, c)
    M["peg"] = mat("pw_peg", "#c9a26a", 0.6)
    M["paper"] = mat("pw_paper", "#f4efe4", 0.8)
    M["string"] = M["rope"]
    if _fr():
        M["blackpaint"] = emit_mat("pw_winlit", "#ffc06a", 3.0 if lights else 0.6)
    Bt = Batch("pw_main")
    Bf = Batch("pw_forest")
    # ---------------- ground: forest floor, the packed-dirt clearing, moss, paths to the well
    plane("pw_ground", -600, -600, 600, 600, 0.0, M["snowg"] if snow else M["floor"])
    Bt.cone((0, 0, 0.0), 30.0, 30.0, 0.03, M["snowg"] if snow else M["dirt"], sides=40)
    for k in range(40 if not snow else 0):
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(6, 40)
        Bt.sphere((math.cos(a) * r, math.sin(a) * r, 0.0), rng.uniform(1.0, 3.0), M["moss"], seg=8, rings=4,
                  scale=(1.0, 0.8, 0.05), jitter=rng)
    for k in range(260 if not snow else 0):                                            # fallen leaves and twigs
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(3, 45)
        Bt.box((math.cos(a) * r, math.sin(a) * r, 0.05), (0.35, 0.25, 0.02),
               M[rng.choice(("leaf2", "pumpkin", "shroom", "leaf1", "logend"))], yaw=rng.uniform(0, 180))
    for k in range(50):
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(4, 45)
        tube(Bt, M["bark"], (math.cos(a) * r, math.sin(a) * r, 0.06),
             (math.cos(a) * r + rng.uniform(-1, 1), math.sin(a) * r + rng.uniform(-1, 1), 0.06), 0.05, 4)
    # ---------------- the well, the cabins, Milo's room
    if not _fr():
        well(Bt, M, rng)
    smoke_at = []
    for (nm, c, th) in CABINS:
        smoke_at.append(cabin(Bt, M, rng, nm, c, th, snow, lights))
    room_lamp = milo_room(Bt, M, rng, CABINS[0][1], CABINS[0][2], True)
    # ---------------- guide ropes from every door to the well (Milo's: ten knots)
    for (nm, c, th) in (CABINS if not _fr() else ()):
        dx, dy = R(c, th, 1.8, CD / 2 + 3.6)
        dd = math.hypot(dx, dy)
        ex, ey = dx / dd * 3.4, dy / dd * 3.4
        knot_rope(Bt, M, (dx, dy), (ex, ey), 10 if nm == "milo" else rng.randrange(4, 8))
    # (no rope to the garden: it crossed the camera into the cut-away cabin)
    if not _fr():
        knot_rope(Bt, M, (3.4, 1.2), (12.0, 22.0), 6)                                       # to the woodshed / creek path
    # ---------------- around the clearing
    for (x, y) in ((-8.6, 8.2), (12.5, 6.5), (-24.0, -6.0), (22.0, -12.0), (2.0, -10.0)):   # lantern posts
        tube(Bt, M["post"], (x, y, 0), (x, y, 5.2), 0.18, 6)
        tube(Bt, M["post"], (x, y, 5.0), (x + 0.9, y, 5.0), 0.08, 5)
        Bt.box((x + 0.9, y, 4.3), (0.45, 0.45, 0.6), M["lamp_on"] if lights else M["lamp_glass"])
        Bt.box((x + 0.9, y, 4.67), (0.55, 0.55, 0.08), M["iron"])
    # warning bell on a frame by the well
    for sx in (-1, 1):
        tube(Bt, M["post"], (5.5 + sx * 1.1, -4.0, 0), (5.5 + sx * 1.1, -4.0, 5.0), 0.16, 6)
    tube(Bt, M["post"], (4.2, -4.0, 5.0), (6.8, -4.0, 5.0), 0.14, 6)
    Bb = Batch("pw_bell")
    Bb.cone((5.5, -4.0, 3.6), 0.7, 0.32, 1.1, M["bell"], sides=12)
    Bb.sphere((5.5, -4.0, 3.5), 0.14, M["iron"], seg=6, rings=4)
    LT.rope(Bb, M["rope"], (5.5, -4.0, 4.7), (5.5, -4.0, 5.0), 0.06)
    LT.sway("pw_bell_p", Bb, (5.5, -4.0, 5.0), deg=4.0, period=90, axis=0)
    # carved sign: a board on two posts
    for sx in (-1, 1):
        tube(Bt, M["post"], (-5.0 + sx * 1.6, 9.5, 0), (-5.0 + sx * 1.6, 9.5, 3.4), 0.14, 6)
    Bt.box((-5.0, 9.5, 2.8), (3.8, 0.2, 1.3), M["plank"])
    S_txt = LT._txt("KEEP YOUR" if not _fr() else "FROSTVALE", (-5.0, 9.62, 3.05), 0.38 if not _fr() else 0.5, "#f3e3c3")
    S_txt2 = LT._txt("EYES SHUT" if not _fr() else "est. 1 day", (-5.0, 9.62, 2.5), 0.44 if not _fr() else 0.3, "#f3e3c3")
    # woodshed + chopping stump with an axe stuck in it
    for (x, y) in ((11.0, 24.0), (16.0, 24.0), (11.0, 28.0), (16.0, 28.0)):
        tube(Bt, M["post"], (x, y, 0), (x, y, 4.0), 0.18, 6)
    Bt.box((13.5, 26.0, 4.1), (6.4, 5.0, 0.2), M["roof2"])
    for j in range(5):
        for k in range(7):
            tube(Bt, M["logend"] if (j + k) % 2 else M["log2"], (11.4 + k * 0.7, 25.0, 0.3 + j * 0.56), (11.4 + k * 0.7, 27.4, 0.3 + j * 0.56), 0.28, 7)
    Bt.cone((8.0, 21.0, 0), 0.9, 0.85, 1.2, M["log"], sides=10)
    Bt.cone((8.0, 21.0, 1.2), 0.86, 0.86, 0.02, M["logend"], sides=10)
    tube(Bt, M["plank3"], (8.0, 21.0, 1.25), (8.8, 21.4, 2.6), 0.07, 6)
    Bt.box((8.0, 21.0, 1.35), (0.5, 0.1, 0.4), M["iron"], yaw=25)
    # vegetable patch with a low fence
    for i in range(6):
        for j in range(3):
            x, y = -12.0 + i * 1.5, 13.0 + j * 1.8
            if (i + j) % 2:
                Bt.sphere((x, y, 0.45), 0.55, M["pumpkin"], seg=9, rings=5, scale=(1.1, 1.1, 0.8))
                Bt.cone((x, y, 0.85), 0.06, 0.04, 0.3, M["plank3"], sides=5)
            else:
                Bt.sphere((x, y, 0.4), 0.5, M["cabbage"], seg=8, rings=5, jitter=rng)
    for (x0, y0, x1, y1) in ((-13.2, 11.8, -3.6, 11.8), (-13.2, 18.6, -3.6, 18.6), (-13.2, 11.8, -13.2, 18.6), (-3.6, 11.8, -3.6, 18.6)):
        L = math.hypot(x1 - x0, y1 - y0)
        for k in range(int(L / 1.2) + 1):
            t = k / max(1, int(L / 1.2))
            tube(Bt, M["post"], (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 0), (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 1.3), 0.08, 5)
        tube(Bt, M["post"], (x0, y0, 1.0), (x1, y1, 1.0), 0.06, 5)
    # laundry line between cabins C and D
    for xx in (-4.0, 5.0):
        tube(Bt, M["post"], (xx, -14.0, 0), (xx, -14.0, 6.5), 0.18, 6)
    Ln = LT.laundry_line(rng, M, -4.0, 5.0, -14.0, 6.5, "pw_laundry")
    LT.sway("pw_laundry_p", Ln, (0.5, -14.0, 6.5), deg=6.0, period=70, axis=0)
    # bird feeders + a bench
    for (x, y) in ((-8.0, -6.0), (9.0, 5.0)):
        tube(Bt, M["post"], (x, y, 0), (x, y, 3.6), 0.12, 6)
        Bt.box((x, y, 3.7), (1.0, 1.0, 0.1), M["plank"])
        Bt.box((x, y, 4.3), (1.1, 1.1, 0.1), M["roof2"])
        Bt.cone((x, y, 3.75), 0.3, 0.3, 0.3, M["jar"], sides=8)
    Bt.box((-2.0, 10.5, 1.0), (4.0, 1.0, 0.2), M["plank"])
    for sx in (-1, 1):
        Bt.box((-2.0 + sx * 1.6, 10.5, 0.5), (0.3, 0.9, 1.0), M["plank2"])
    # ferns, mushrooms, rocks, stumps, fallen logs scattered around the clearing edge and into the woods
    for k in range(70):
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(9, 50)
        x, y = math.cos(a) * r, math.sin(a) * r
        if min(math.hypot(x - c[0], y - c[1]) for (_, c, _) in CABINS) < 8.0:
            continue
        kind = rng.random()
        if kind < 0.45 and not snow:
            for f in range(5):
                fa = 2 * math.pi * f / 5 + rng.uniform(-0.3, 0.3)
                tube(Bt, M["fern"], (x, y, 0.05), (x + math.cos(fa) * 1.2, y + math.sin(fa) * 1.2, 0.9), (0.14, 0.03), 4)
        elif kind < 0.6 and not snow:
            for f in range(3):
                mx, my = x + rng.uniform(-0.6, 0.6), y + rng.uniform(-0.6, 0.6)
                Bt.cone((mx, my, 0), 0.08, 0.07, 0.4, M["shroom_w"], sides=6)
                Bt.sphere((mx, my, 0.45), 0.28, M["shroom"], seg=8, rings=4, scale=(1, 1, 0.55))
        elif kind < 0.8:
            Bt.sphere((x, y, 0.3), rng.uniform(0.6, 1.4), M["stone" if k % 2 else "stone2"], seg=8, rings=5,
                      scale=(1.2, 1.0, 0.7), jitter=rng)
        elif kind < 0.9:
            Bt.cone((x, y, 0), 0.8, 0.7, 0.9, M["bark"], sides=9)
            Bt.cone((x, y, 0.9), 0.72, 0.72, 0.02, M["logend"], sides=9)
        else:
            a2 = rng.uniform(0, math.pi)
            tube(Bt, M["log2"], (x, y, 0.5), (x + math.cos(a2) * 5, y + math.sin(a2) * 5, 0.5), 0.5, 8)
            Bt.sphere((x + math.cos(a2) * 2.5, y + math.sin(a2) * 2.5, 0.95), 0.6, M["moss"], seg=6, rings=4,
                      scale=(1.6, 1.0, 0.4), jitter=rng)
    # ---------------- people trees: round the clearing and among the first trees
    items = ("cap", "scarf", "glasses", "bag", None, None)
    pts = [(-27.0, 4.0), (-25.0, -18.0), (-14.0, -30.0), (2.0, -32.0), (21.0, -27.0), (31.0, -9.0), (32.0, 4.0),
           (-31.0, 22.0), (-18.0, 26.0), (30.0, 26.0), (-36.0, -8.0), (38.0, 16.0), (-6.0, -38.0), (14.0, -36.0),
           (-40.0, 10.0), (26.0, -38.0)]
    for i, (x, y) in enumerate(pts if not _fr() else ()):
        face = math.degrees(math.atan2(-x, y)) if i % 3 else None                     # most stare at the well
        people_tree(Bf, M, rng, x, y, rng.uniform(0.85, 1.1), items[i % len(items)], yaw=face)
    # ---------------- the forest: thick ring of pines, oaks and bare trees out to the hills (no empty background)
    for k in range(380):
        a = rng.uniform(0, 2 * math.pi)
        r = 36 + (rng.random() ** 0.7) * 170
        x, y = math.cos(a) * r, math.sin(a) * r
        if math.hypot(x, y) < 36 or (_fr() and (_in_lake(x, y, 6) or _in_castle(x, y))):
            continue
        p = rng.random()
        s = rng.uniform(0.9, 1.6) * (1 + r / 260)
        if p < 0.58:
            pine(Bf, M, rng, x, y, s, snow)
        elif p < 0.85:
            oak(Bf, M, rng, x, y, s * 0.9) if not snow else bare(Bf, M, rng, x, y, s)
        else:
            bare(Bf, M, rng, x, y, s)
    Bh = Batch("pw_hills")
    for i in range(14):
        a = 2 * math.pi * i / 14
        Bh.sphere((math.cos(a) * 330, math.sin(a) * 330, -30), 120 + (i % 3) * 20, M["snowg"] if snow else M["hill"], seg=16,
                  rings=8, scale=(1.4, 1.0, 0.5), jitter=rng)
    for k in range(120):                                                                # far pine wall on the hills
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(220, 300)
        pine(Bh, M, rng, math.cos(a) * r, math.sin(a) * r, rng.uniform(2.4, 3.4), snow)
    # ---------------- variants: mirrors round the well (hung, or pulled down)
    if VARIANT in ("mirrors", "down"):
        for k in range(8):
            a = 2 * math.pi * (k + 0.5) / 8
            x, y = math.cos(a) * 6.5, math.sin(a) * 6.5
            if VARIANT == "mirrors":
                tube(Bt, M["post"], (x, y, 0), (x, y, 4.6), 0.15, 6)
                yaw = math.degrees(a) + 90
                Bt.box((x, y, 3.5), (1.4, 0.12, 1.9), M["frame"], yaw=yaw)
                ox, oy = math.cos(a) * -0.08, math.sin(a) * -0.08
                Bt.box((x + ox, y + oy, 3.5), (1.15, 0.1, 1.65), M["mirror"], yaw=yaw)
            else:
                tube(Bt, M["post"], (x, y, 0), (x + 1.5, y + 0.5, 0.3), 0.15, 6)
                Bt.box((x + 0.8, y - 0.6, 0.12), (1.4, 1.9, 0.1), M["frame"], yaw=math.degrees(a) + 30)
    # ---------------- life: chimney smoke, birds high over the trees, lights
    if _fr():
        frost_extras(Bt, M, rng, night)
    puff = emit_mat("pw_smoke", "#9a98a4" if night else "#f6f6f6", 0.3 if night else 0.9, alpha=0.09)
    M["smoke_still"] = emit_mat("pw_smoke_still", "#8a8a98", 0.25, alpha=0.35)
    for (x, y, z) in smoke_at:
        if VARIANT == "frost_still":                                                    # smoke stopped mid-air
            for j in range(7):
                Bt.sphere((x + j * 0.35, y + j * 0.15, z + 0.6 + j * 1.1), 0.5 + j * 0.22, M["smoke_still"], seg=8,
                          rings=5, jitter=rng)
        else:
            LT.smoke(x, y, z, rng, puff)
    if not night:
        LT.birds(0.0, -10.0, 40.0, 30.0, 5, M["bird"], rng=rng)
    Bt.build()
    Bf.build()
    Bh.build(shadows=False)
    fog_c = "#2a3e52" if night else ("#e8e4dc" if snow else ("#ffcfa0" if "sunset" in name else "#c8d6d2"))
    S.ground_fog("pw_fog", lk, fog_c, strength=1.4 if not snow else 0.8,
                 layers=((0.4, 0.26, 0.05), (1.4, 0.2, 0.04), (3.2, 0.12, 0.03)))
    if room_lamp:
        point(room_lamp, "#ffc27a", 600.0, 0.4)
    if lights:
        for (x, y) in ((-8.6, 8.2), (12.5, 6.5), (-24.0, -6.0), (22.0, -12.0), (2.0, -10.0)):
            point((x + 0.9, y, 4.3), "#ffc988", 900.0, 1.0)
        for (nm, c, th) in CABINS:
            x, y = R(c, th, 2.6, CD / 2 + 2.2)
            point((x, y, 3.4), "#ffc988", 500.0, 0.8)
    for ob in bpy.data.objects:
        if ob.type == "LIGHT" and ob.data.type == "POINT":
            ob.data.use_shadow = False


# ---------------------------------------------------------------- NO COUNTDOWN: the frozen town's extras
LAKE = (0.0, -64.0, 26.0, 15.0)                       # centre x, y, half-width, half-depth (behind cabins C and D)
CASTLE = (70.0, 150.0)                                # the abandoned castle on the ridge, seen over the trees


def _in_lake(x, y, pad=0.0):
    cx, cy, a, b = LAKE
    return ((x - cx) / (a + pad)) ** 2 + ((y - cy) / (b + pad)) ** 2 < 1.0


def _in_castle(x, y):
    return math.hypot(x - CASTLE[0], y - CASTLE[1]) < 34


def castle(B, M, rng, cx, cy, s=1.0, red=True):
    """A tall black abandoned castle: curtain wall with battlements, four round towers with pointed roofs, a keep
    with one very tall tower; cracked stone, broken window holes, a red glow high up (the red door's room)."""
    st, st2, dk = M["cstone"], M["cstone2"], M["cdark"]
    B.sphere((cx, cy, -18 * s), 40 * s, M["snowg"], seg=16, rings=8, scale=(1.3, 1.0, 0.75), jitter=rng)    # the ridge
    z0 = 9.0 * s
    W, D, H = 34 * s, 26 * s, 14 * s
    for (x0, y0, x1, y1) in ((-W, -D, W, -D), (-W, D, W, D), (-W, -D, -W, D), (W, -D, W, D)):
        L = math.hypot(x1 - x0, y1 - y0)
        mx, my = cx + (x0 + x1) / 4, cy + (y0 + y1) / 4
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
        B.box((mx, my, z0 + H / 2), (L / 2, 2.2 * s, H), st if x0 == x1 else st2, yaw=yaw)
        n = int(L / 2 / (2.4 * s))
        for k in range(n):                                                           # battlements
            t = (k + 0.5) / n
            bx, by = cx + x0 / 2 + (x1 - x0) / 2 * t, cy + y0 / 2 + (y1 - y0) / 2 * t
            if k % 2 == 0 and rng.random() > 0.12:                                   # a few broken off
                B.box((bx, by, z0 + H + 1.0 * s), (1.4 * s, 2.4 * s, 2.0 * s), st, yaw=yaw)
    for sx in (-1, 1):
        for sy in (-1, 1):                                                           # corner towers
            tx, ty = cx + sx * W / 2, cy + sy * D / 2
            h = (24 + rng.uniform(-3, 5)) * s
            B.cone((tx, ty, z0), 5.0 * s, 4.6 * s, h, st2, sides=14)
            B.cone((tx, ty, z0 + h), 5.6 * s, 0.0, 11 * s, M["croof"], sides=14)
            for j in range(3):                                                       # arrow slits
                a = math.atan2(cy - 1000 - ty, cx - tx) + (j - 1) * 0.6
                B.box((tx + math.cos(a) * 4.7 * s, ty + math.sin(a) * 4.7 * s, z0 + h * (0.35 + j * 0.2)),
                      (0.5 * s, 0.4 * s, 2.2 * s), dk, yaw=math.degrees(a) + 90)
    # the keep and the tall tower (the red door is at its top)
    B.box((cx, cy + 4 * s, z0 + 15 * s), (20 * s, 14 * s, 30 * s), st)
    for k in range(6):
        B.box((cx - 8 * s + k * 3.2 * s, cy - 3.1 * s, z0 + 31 * s), (1.6 * s, 1.4 * s, 2.4 * s), st)
    tx, ty = cx + 4 * s, cy + 6 * s
    B.cone((tx, ty, z0 + 30 * s), 6.0 * s, 5.2 * s, 30 * s, st2, sides=16)
    B.cone((tx, ty, z0 + 60 * s), 6.8 * s, 0.0, 16 * s, M["croof"], sides=16)
    win = M["cred"] if red else dk
    B.box((tx, ty - 5.4 * s, z0 + 52 * s), (2.2 * s, 0.6 * s, 4.4 * s), win)                     # the red window
    B.sphere((tx, ty - 5.4 * s, z0 + 54.2 * s), 1.1 * s, win, seg=10, rings=5, scale=(1, 0.3, 1))
    for (wx, wz) in ((-6, 10), (0, 10), (6, 10), (-6, 20), (6, 20), (0, 20)):                      # dead windows
        B.box((cx + wx * s, cy - 3.1 * s, z0 + wz * s), (1.8 * s, 0.4 * s, 3.4 * s), dk)
    B.box((cx, cy - D / 2 - 0.3 * s, z0 + 4 * s), (6 * s, 1.0 * s, 8 * s), dk)                      # the gate
    for k in range(30):                                                              # rubble and snow drifts
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(W * 0.5, W * 0.9)
        B.sphere((cx + math.cos(a) * r, cy + math.sin(a) * r * 0.8, z0 + 0.4), rng.uniform(0.8, 2.4) * s,
                 st if k % 3 else M["snowg"], seg=7, rings=4, jitter=rng)


def frost_extras(B, M, rng, night):
    M.setdefault("cstone", _noise_mat("pw_cstone", "#2a2a30", "#3e3e46", scale=90, rough=0.95, speck="#16161a", bump=1.0, detail=8))
    M.setdefault("cstone2", _noise_mat("pw_cstone2", "#24242a", "#36363e", scale=90, rough=0.95, speck="#121216", bump=1.0, detail=8))
    M.setdefault("croof", _noise_mat("pw_croof", "#1a1a20", "#2a2a32", scale=200, rough=0.8, bump=0.5))
    M.setdefault("cdark", mat("pw_cdark", "#050506", 1.0))
    M.setdefault("cred", emit_mat("pw_cred", "#ff2a2a", 14.0))
    M.setdefault("ice", mat("pw_ice", "#a8d4e6", 0.08, spec=1.0, emit=0.05))
    M.setdefault("ice_crack", mat("pw_ice_crack", "#e8f6ff", 0.2, emit=0.2))
    M.setdefault("icicle", mat("pw_icicle", "#d8eef8", 0.06, spec=1.0, emit=0.1))
    # the frozen lake: smooth ice with cracks, snowy reeds, a dock and a rowing boat stuck in the ice
    cx, cy, a, b = LAKE
    B.sphere((cx, cy, 0.03), 1.0, M["ice"], seg=40, rings=4, scale=(a, b, 0.02))
    for k in range(26):
        x0, y0 = cx + rng.uniform(-a * 0.8, a * 0.8), cy + rng.uniform(-b * 0.7, b * 0.7)
        if not _in_lake(x0, y0, -2):
            continue
        ang = rng.uniform(0, math.pi)
        for j in range(3):
            L = rng.uniform(1.5, 4.0)
            B.box((x0, y0, 0.06), (L, 0.06, 0.02), M["ice_crack"], yaw=math.degrees(ang) + j * 37)
    for k in range(70):
        t = rng.uniform(0, 2 * math.pi)
        x, y = cx + math.cos(t) * (a + rng.uniform(0, 2)), cy + math.sin(t) * (b + rng.uniform(0, 2))
        for f in range(3):
            tube(B, M["bark2"], (x + f * 0.2, y, 0), (x + f * 0.25 + 0.2, y + 0.1, rng.uniform(1.0, 2.2)), 0.05, 4)
    dx, dy = cx - 6.0, cy + b - 1.0
    for k in range(8):
        B.box((dx, dy - k * 1.0, 0.7), (2.4, 0.85, 0.12), M["plank" if k % 2 else "plank2"])
    for k in range(0, 8, 2):
        for sx in (-1, 1):
            tube(B, M["post"], (dx + sx * 1.1, dy - k, -0.5), (dx + sx * 1.1, dy - k, 1.3), 0.12, 6)
    bx, by = dx + 4.0, dy - 8.0
    B.sphere((bx, by, 0.25), 1.0, M["plank3"], seg=12, rings=6, scale=(1.1, 2.6, 0.55))
    B.sphere((bx, by, 0.55), 1.0, M["plank2"], seg=12, rings=6, scale=(0.95, 2.4, 0.3))
    tube(B, M["plank"], (bx + 0.6, by, 0.7), (bx + 2.6, by - 1.6, 0.2), 0.07, 5)                 # oar in the ice
    # icicles along every cabin's eaves
    for (nm, c, th) in CABINS:
        for side in (-1, 1):
            for k in range(14):
                u = -CW / 2 - 0.4 + k * (CW + 0.8) / 13
                x, y = R(c, th, u, side * (CD / 2 + 0.9))
                B.cone((x, y, CH - 0.4), 0.09, 0.0, -rng.uniform(0.4, 1.2), M["icicle"], sides=5)
    # snowman, sled, snow piles, a lamp-lit notice board of everyone's numbers
    B.sphere((6.0, 12.0, 0.9), 1.1, M["snowg"], seg=12, rings=8)
    B.sphere((6.0, 12.0, 2.5), 0.8, M["snowg"], seg=12, rings=8)
    B.sphere((6.0, 12.0, 3.6), 0.55, M["snowg"], seg=12, rings=8)
    B.box((6.0, 12.75, 3.62), (0.14, 0.5, 0.14), M["pumpkin"])
    for sx in (-1, 1):
        B.sphere((6.0 + sx * 0.2, 12.5, 3.8), 0.06, M["iron"], seg=6, rings=4)
        tube(B, M["bark"], (6.0 + sx * 0.7, 12.0, 2.6), (6.0 + sx * 1.8, 12.2, 3.4), 0.06, 4)
    tube(B, M["coat"], (6.0, 12.0, 3.15), (6.0, 12.0, 3.2), 0.6, 10)                              # scarf
    B.box((9.5, 13.5, 0.35), (1.0, 2.4, 0.12), M["plank"], yaw=20)
    for sx in (-1, 1):
        B.box((9.5 + sx * 0.4, 13.5, 0.15), (0.08, 2.6, 0.12), M["iron"], yaw=20)
    for k in range(40):
        a2, r = rng.uniform(0, 2 * math.pi), rng.uniform(10, 34)
        x, y = math.cos(a2) * r, math.sin(a2) * r
        if min(math.hypot(x - c[0], y - c[1]) for (_, c, _) in CABINS) < 7.5:
            continue
        B.sphere((x, y, 0.0), rng.uniform(0.8, 2.0), M["snowg"], seg=8, rings=4, scale=(1.4, 1.0, 0.45), jitter=rng)
    castle(B, M, rng, CASTLE[0], CASTLE[1], 1.0, red=night)
    town_more(B, M, rng, night)



def town_more(B, M, rng, night):
    """NO COUNTDOWN extra life for Frostvale: string lights over the square, lamp posts, a market cart, barrels and
    crates, firewood stacks, a bench, a mailbox, footprints in the snow, wreaths, and rounder birds."""
    M.setdefault("bulb_w", emit_mat("pw_bulb_w", "#ffcf6a", 6.0 if night else 1.5))
    M.setdefault("bulb_r", emit_mat("pw_bulb_r", "#ff5a4a", 6.0 if night else 1.5))
    M.setdefault("bulb_g", emit_mat("pw_bulb_g", "#6aff8a", 6.0 if night else 1.5))
    M.setdefault("bulb_b", emit_mat("pw_bulb_b", "#6ab0ff", 6.0 if night else 1.5))
    M.setdefault("lampglow", emit_mat("pw_lampglow", "#ffc06a", 8.0 if night else 2.0))
    M.setdefault("apple", mat("pw_apple", "#c8302a", 0.4))
    M.setdefault("wreath", mat("pw_wreath", "#1e5a2a", 0.8))
    M.setdefault("ribbon", mat("pw_ribbon", "#d8202a", 0.5))
    M.setdefault("track", mat("pw_track", "#a8b4c8", 0.9))
    M.setdefault("barrel", mat("pw_barrel", "#6a4426", 0.8))
    bulbs = ("bulb_w", "bulb_r", "bulb_g", "bulb_b")
    # string lights across the square, on tall poles
    for (p0, p1) in (((-11.5, 7.5), (11.5, 6.5)), ((-11.5, -5.0), (11.5, -6.5)), ((-11.5, 7.5), (-11.5, -5.0)),
                     ((11.5, 6.5), (11.5, -6.5))):
        n = 22
        for i in range(n + 1):
            t = i / n
            x, y = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
            z = 7.4 - math.sin(math.pi * t) * 1.2
            if i < n:
                t2 = (i + 1) / n
                x2, y2 = p0[0] + (p1[0] - p0[0]) * t2, p0[1] + (p1[1] - p0[1]) * t2
                tube(B, M["iron"], (x, y, z), (x2, y2, 7.4 - math.sin(math.pi * t2) * 1.2), 0.025, 4)
            if 0 < i < n:
                B.sphere((x, y, z - 0.18), 0.13, M[bulbs[i % 4]], seg=6, rings=4)
    for (x, y) in ((-11.5, 7.5), (11.5, 6.5), (-11.5, -5.0), (11.5, -6.5)):
        tube(B, M["post"], (x, y, 0), (x, y, 7.6), 0.14, 6)
    # lamp posts with glowing lanterns
    for (x, y) in ((-13.0, 11.0), (13.0, 11.0), (-13.0, -10.0), (13.0, -11.0), (0.0, 15.0)):
        tube(B, M["iron"], (x, y, 0), (x, y, 4.4), 0.1, 6)
        B.box((x, y, 4.75), (0.6, 0.6, 0.7), M["lampglow"])
        B.cone((x, y, 5.1), 0.5, 0.0, 0.45, M["iron"], sides=4)
        B.sphere((x, y, 5.6), 0.35, M["snowg"], seg=6, rings=4, scale=(1.2, 1.2, 0.5))
    # market cart full of apples, with crates and barrels
    cx, cy = -5.0, 13.0
    B.box((cx, cy, 1.2), (3.6, 2.0, 0.9), M["plank"])
    for sx in (-1, 1):
        tube(B, M["plank2"], (cx + sx * 1.5, cy - 1.15, 0.6), (cx + sx * 1.5, cy - 1.05, 0.62), 0.6, 10)
    tube(B, M["post"], (cx - 1.7, cy, 2.0), (cx - 1.7, cy, 4.0), 0.08, 5)
    tube(B, M["post"], (cx + 1.7, cy, 2.0), (cx + 1.7, cy, 4.0), 0.08, 5)
    B.box((cx, cy, 4.1), (4.2, 2.6, 0.12), M["coat"])
    for k in range(18):
        B.sphere((cx - 1.4 + (k % 6) * 0.55, cy - 0.6 + (k // 6) * 0.55, 1.8), 0.24, M["apple"], seg=6, rings=4)
    for (x, y) in ((cx + 2.6, cy + 0.2), (cx + 3.4, cy - 0.6), (cx + 2.9, cy - 0.3)):
        B.box((x, y, 0.45 if x != cx + 2.9 else 1.35), (0.9, 0.9, 0.9), M["plank2"], yaw=rng.uniform(-10, 10))
    for (x, y) in ((12.5, 9.0), (13.6, 8.2), (12.8, 7.6)):
        B.cone((x, y, 0), 0.55, 0.55, 1.4, M["barrel"], sides=12)
        B.cone((x, y, 1.4), 0.57, 0.57, 0.08, M["iron"], sides=12)
        B.sphere((x, y, 1.48), 0.5, M["snowg"], seg=6, rings=3, scale=(1, 1, 0.3))
    # firewood stacks and a chopping block by the cabins
    for (nm, c, th) in CABINS:
        x, y = R(c, th, CW / 2 + 1.4, 0.0)
        for j in range(3):
            for i in range(5 - j):
                B.cone((x, y - 1.0 + i * 0.45 + j * 0.22, 0.22 + j * 0.42), 0.21, 0.21, 0.0, M["plank3"], sides=6)
                tube(B, M["plank3"], (x - 0.8, y - 1.0 + i * 0.45 + j * 0.22, 0.22 + j * 0.42),
                     (x + 0.8, y - 1.0 + i * 0.45 + j * 0.22, 0.22 + j * 0.42), 0.2, 6)
        B.sphere((x, y, 1.45), 0.9, M["snowg"], seg=6, rings=3, scale=(1, 1.4, 0.25))
        # a holly wreath on the front wall
        wx, wy = R(c, th, -CW / 4, CD / 2 + 0.12)
        for i in range(10):
            a = 2 * math.pi * i / 10
            B.sphere((wx + math.cos(a) * 0.45 * math.cos(math.radians(th)), wy + math.cos(a) * 0.45 * math.sin(math.radians(th)),
                      3.6 + math.sin(a) * 0.45), 0.16, M["wreath"], seg=5, rings=3)
        B.sphere((wx, wy, 3.15), 0.12, M["ribbon"], seg=5, rings=3)
    # bench and mailbox
    B.box((4.0, 14.0, 0.9), (3.0, 0.8, 0.14), M["plank"])
    B.box((4.0, 14.4, 1.5), (3.0, 0.12, 0.8), M["plank"])
    for sx in (-1, 1):
        B.box((4.0 + sx * 1.3, 14.0, 0.45), (0.14, 0.7, 0.9), M["iron"])
    B.sphere((4.0, 14.0, 1.02), 0.5, M["snowg"], seg=6, rings=3, scale=(2.6, 0.7, 0.25))
    tube(B, M["post"], (-12.0, 9.0, 0), (-12.0, 9.0, 1.6), 0.1, 5)
    B.box((-12.0, 9.0, 1.85), (0.5, 0.9, 0.5), M["ribbon"])
    # footprints criss-crossing the snow
    for k in range(6):
        x0, y0 = rng.uniform(-12, 12), rng.uniform(-12, 14)
        ang = rng.uniform(0, 2 * math.pi)
        for s in range(14):
            x = x0 + math.cos(ang) * s * 0.7 + (-math.sin(ang)) * (0.18 if s % 2 else -0.18)
            y = y0 + math.sin(ang) * s * 0.7 + math.cos(ang) * (0.18 if s % 2 else -0.18)
            B.sphere((x, y, 0.01), 0.16, M["track"], seg=6, rings=3, scale=(1.6, 1.0, 0.05))
    # rounder birds: perched on the roofs (frost) or frozen in mid-air (frost_still)
    for k in range(9):
        if VARIANT == "frost_still":
            x, y, z = rng.uniform(-8, 8), rng.uniform(-5, 8), rng.uniform(6.5, 10)
        else:
            nm, c, th = CABINS[k % len(CABINS)]
            x, y = R(c, th, rng.uniform(-3, 3), 0.0)
            z = CH + 2.4
        yaw = rng.uniform(0, 360)
        hx, hy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        B.sphere((x, y, z), 0.45, M["bird"], seg=8, rings=5, scale=(1.5, 1.0, 0.9))
        B.sphere((x + hx * 0.6, y + hy * 0.6, z + 0.35), 0.3, M["bird"], seg=8, rings=5)
        B.cone((x + hx * 0.85, y + hy * 0.85, z + 0.33), 0.08, 0.0, 0.0, M["pumpkin"], sides=4)
        tube(B, M["pumpkin"], (x + hx * 0.85, y + hy * 0.85, z + 0.33), (x + hx * 1.1, y + hy * 1.1, z + 0.3), 0.06, 4)
        tube(B, M["bird"], (x - hx * 0.6, y - hy * 0.6, z), (x - hx * 1.1, y - hy * 1.1, z + 0.2), 0.12, 4)
        if VARIANT == "frost_still":
            for sx in (-1, 1):
                ox, oy = -hy * sx, hx * sx
                tube(B, M["bird"], (x + ox * 0.3, y + oy * 0.3, z + 0.2), (x + ox * 1.6, y + oy * 1.6, z + 0.9), 0.14, 4)
