"""vane_square: the medieval town of Vane at dusk, its central square (saved set; metadata in vane_square.json).

Cobblestones around the origin with a white chalk line across them (y 0), a packed-dirt cart road across the front
(y 8.5), the Judge's stone stage behind (y -6), the big bell tower behind that (y -24) with a round clock and a bell
that hangs from a beam (object "vn_bell_pivot": the "swing" effect rings it), timber-framed houses with jettied upper
floors, shutters, flower boxes, chimneys with smoke and shop signs all round, iron lamp posts with the lantern on top,
a stone well, market stalls, a hay cart, bunting across the square, pine forest and mountains behind the town and
drifting ground fog. The camera comes from +y; the houses on that side stand far back.
"""
import math

import bpy

import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane, voxel_pine, hexcol

FPS = 24


# ------------------------------------------------------------------ geometry helpers (all world coordinates)

def _quad_box(B, corners_lo, corners_hi, m):
    """Box from 4 bottom + 4 top corners (counter-clockwise from above)."""
    vs, fs = B.parts.setdefault(m, ([], []))
    o = len(vs)
    vs.extend(corners_lo + corners_hi)
    fs.extend([(o, o + 3, o + 2, o + 1), (o + 4, o + 5, o + 6, o + 7)])
    for k in range(4):
        a, b = k, (k + 1) % 4
        fs.append((o + a, o + b, o + 4 + b, o + 4 + a))


def fbox(B, F, u, n, z, su, sn, sz, m, ang=0.0):
    """Box in a facade frame F = (ox, oy, tx, ty, nx, ny): u along the wall, n outward, z up; ang turns it in the
    wall's plane (degrees), for braces and clock hands."""
    ox, oy, tx, ty, nx, ny = F
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    pts = []
    for dn in (-sn / 2, sn / 2):
        for du, dz in ((-su / 2, -sz / 2), (su / 2, -sz / 2), (su / 2, sz / 2), (-su / 2, sz / 2)):
            ru, rz = du * c - dz * s, du * s + dz * c
            pts.append((ox + tx * (u + ru) + nx * (n + dn), oy + ty * (u + ru) + ny * (n + dn), z + rz))
    # pts: back face (4, around), front face (4, around) -> as a box: bottom = back, top = front (any closed hull)
    vs, fs = B.parts.setdefault(m, ([], []))
    o = len(vs)
    vs.extend(pts)
    fs.extend([(o, o + 1, o + 2, o + 3), (o + 7, o + 6, o + 5, o + 4)])
    for k in range(4):
        a, b = k, (k + 1) % 4
        fs.append((o + b, o + a, o + 4 + a, o + 4 + b))


def fdisc(B, F, u, n, z, r, t, m, sides=20):
    """Disc lying flat on a wall (clock face, round sign)."""
    ox, oy, tx, ty, nx, ny = F
    vs, fs = B.parts.setdefault(m, ([], []))
    o = len(vs)
    for dn in (n, n + t):
        for k in range(sides):
            a = 2 * math.pi * k / sides
            du, dz = math.cos(a) * r, math.sin(a) * r
            vs.append((ox + tx * (u + du) + nx * dn, oy + ty * (u + du) + ny * dn, z + dz))
    fs.append(tuple(o + k for k in range(sides)))
    fs.append(tuple(o + sides + k for k in reversed(range(sides))))
    for k in range(sides):
        a, b = k, (k + 1) % sides
        fs.append((o + a, o + b, o + sides + b, o + sides + a))


def gable_roof(B, cx, cy, w, d, z0, rh, m, wall_m, along_x=True, over=0.6):
    """Pitched roof (ridge along x or y) with an overhang, plus the plaster triangles that close the gable ends."""
    vs, fs = B.parts.setdefault(m, ([], []))
    hw, hd = w / 2 + over, d / 2 + over
    t = 0.35
    if along_x:
        P = lambda a, b, c: (cx + a, cy + b, c)
        L, Wd = hw, hd
    else:
        P = lambda a, b, c: (cx + b, cy + a, c)
        L, Wd = hd, hw
    for sgn in (-1, 1):                                   # two slopes, each a thick slab
        o = len(vs)
        lo = [P(-L, sgn * Wd, z0 - 0.3), P(L, sgn * Wd, z0 - 0.3), P(L, 0, z0 + rh), P(-L, 0, z0 + rh)]
        hi = [(x, y, zz + t) for (x, y, zz) in lo]
        vs.extend(lo + hi)
        fs.extend([(o, o + 1, o + 2, o + 3), (o + 7, o + 6, o + 5, o + 4)])
        for k in range(4):
            a, b = k, (k + 1) % 4
            fs.append((o + a, o + b, o + 4 + b, o + 4 + a))
    wv, wf = B.parts.setdefault(wall_m, ([], []))
    L2, W2 = (w / 2, d / 2) if along_x else (d / 2, w / 2)
    for sgn in (-1, 1):                                   # gable-end triangles
        o = len(wv)
        wv.extend([P(sgn * L2, -W2, z0), P(sgn * L2, W2, z0), P(sgn * L2, 0, z0 + rh * (W2 / Wd))])
        wf.append((o, o + 1, o + 2))
        wf.append((o + 2, o + 1, o))


# ------------------------------------------------------------------ gentle motion (loops forever: F-curve cycles)

def _cyclic(ob, path, keys):
    """keys: [(frame, value-tuple)], repeated forever."""
    for f, v in keys:
        setattr(ob, path, v)
        ob.keyframe_insert(path, frame=f)
    ad = ob.animation_data
    if ad and ad.action:
        try:
            curves = ad.action.fcurves
        except AttributeError:                            # Blender 4.4+: layered actions
            curves = [c for l in ad.action.layers for s in l.strips for cb in s.channelbags for c in cb.fcurves]
        for fc in curves:
            if fc.data_path == path:
                if not any(md.type == "CYCLES" for md in fc.modifiers):
                    fc.modifiers.new("CYCLES")
                for kp in fc.keyframe_points:
                    kp.interpolation = "SINE" if path == "rotation_euler" else "LINEAR"


def _pivot(name, loc, obs):
    """An empty at loc that the given objects hang from (rotate the empty to swing them)."""
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.location = loc
    bpy.context.view_layer.update()
    for ob in obs:
        ob.parent = e
        ob.matrix_parent_inverse = e.matrix_world.inverted()
    return e


def smoke(x, y, z, rng, puff_m):
    """A chimney's smoke: a few soft puffs rising, growing and fading on a loop."""
    for i in range(4):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.55, location=(x, y, z))
        ob = bpy.context.object
        bpy.ops.object.shade_smooth()
        ob.data.materials.append(puff_m)
        ob.visible_shadow = False
        per = 96
        ph = i * per // 4
        drift = rng.uniform(1.5, 3.0)
        keys = []
        for j in range(5):                                  # bottom -> top, then snap back while tiny
            u = j / 4
            f = ph + int(u * per)
            keys.append((f, (x + drift * u, y + 0.3 * u, z + 0.2 + 5.5 * u)))
        _cyclic(ob, "location", [(f, v) for f, v in keys] + [(ph + per, keys[0][1])])
        sk = [(ph, (0.3,) * 3), (ph + per // 2, (1.3,) * 3), (ph + per - 2, (2.0,) * 3), (ph + per, (0.3,) * 3)]
        _cyclic(ob, "scale", sk)
        ob["no_haze"] = True


# ------------------------------------------------------------------ the set

def build(rng, lk):
    hz = (lk.get("haze") or {}).get("color", "#3e3a66")
    hzc = hexcol(hz)
    night = bool(lk.get("night")) or lk.get("exposure", 0.5) < 0.3

    # ---- ground: dirt everywhere, cobbles in the square, a cart road with ruts and mud
    plane("vn_ground", -400, -400, 400, 400, -0.02, _noise_mat("vn_dirt", "#4a3b2c", "#5c4a38", scale=18.0, rough=0.95,
                                                                bump=0.25))
    G = Batch("vn_square")
    G.box((0, 2, 0.02), (44.0, 48.0, 0.04), mat("vn_mortar", "#3a332d", 0.95))
    shades = [mat("vn_cob%d" % i, c, 0.85) for i, c in enumerate(("#7a7168", "#6b635b", "#857c72", "#5f5850",
                                                                   "#8f877c"))]
    y, row = -21.5, 0
    while y < 47.8:
        x = (-21.5 if y < 25.8 else -12.6) + (0.55 if row % 2 else 0.0)
        while x < (21.6 if y < 25.8 else 12.6):
            if abs(y - 8.5) > 2.9:                                                   # the road is packed dirt
                r = rng.uniform(0.44, 0.54)
                G.cone((x + rng.uniform(-0.08, 0.08), y + rng.uniform(-0.08, 0.08), 0.03), r, r * 0.8,
                       rng.uniform(0.07, 0.11), rng.choice(shades), sides=7, rot=rng.uniform(0, 1))
            x += 1.1
        y += 1.0
        row += 1
    G.box((0, 8.5, 0.04), (160.0, 5.6, 0.06), _noise_mat("vn_road", "#6e5638", "#7d6444", scale=14.0, rough=0.95,
                                                          bump=0.3))
    rut = mat("vn_rut", "#3f3020", 0.7)
    for ry in (7.4, 9.6):
        G.box((0, ry, 0.075), (160.0, 0.35, 0.012), rut)
    mud = mat("vn_mud", "#3b2c1e", 0.25, spec=0.6)
    for (mx, my, mr) in ((-9.0, 8.0, 1.6), (6.5, 9.2, 1.2), (15.0, 7.6, 1.9), (-18.0, 9.0, 1.3), (25.0, 8.8, 1.5)):
        G.cone((mx, my, 0.07), mr, mr, 0.025, mud, sides=12, rot=rng.uniform(0, 1))
    pud = mat("vn_puddle", "#2c3346", 0.04, spec=1.0)
    for (px, py, pr) in ((-14.0, -6.0, 1.1), (17.5, 3.0, 0.9), (-6.0, 14.5, 1.0), (10.0, -14.0, 1.2), (3.0, 13.0, 0.7)):
        G.cone((px, py, 0.13), pr, pr * 0.95, 0.01, pud, sides=14)
    G.box((0, 0.0, 0.14), (9.0, 0.22, 0.03), mat("vn_chalk", "#f5f5f0", 0.9))          # the chalk line
    straw = mat("vn_straw", "#d8b25a", 0.95)
    for _ in range(80):
        sx, sy = rng.uniform(-21, 21), rng.uniform(-19, 16)
        if -11 < sx < 11 and -9 < sy < 12:
            continue
        G.box((sx, sy, 0.15), (rng.uniform(0.5, 1.0), 0.06, 0.03), straw, yaw=rng.uniform(0, 180))
    for _ in range(40):                                                               # weeds between the stones
        sx, sy = rng.uniform(-21, 21), rng.uniform(-21, 17)
        if abs(sx) < 12 and -8 < sy < 6:
            continue
        G.cone((sx, sy, 0.1), 0.25, 0.05, rng.uniform(0.3, 0.6), mat("vn_weed", "#4d6b2f", 0.9), sides=5)
    G.build()

    stone = _noise_mat("vn_stone", "#8a837a", "#a39b90", scale=6.0, rough=0.9, bump=0.3)
    stone_lt = mat("vn_quoin", "#b3ab9e", 0.9)
    dark = mat("vn_darkstone", "#5b5650", 0.9)
    plaster = mat("vn_plaster", "#e8dcc0", 0.9)
    plaster2 = mat("vn_plaster2", "#d9c7a0", 0.9)
    plasters = [plaster, plaster2, mat("vn_plaster3", "#e6cfb0", 0.9), mat("vn_plaster4", "#cfd3c4", 0.9)]
    beam = mat("vn_beam", "#3e2a1a", 0.7)
    wood = mat("vn_wood", "#7a5230", 0.8)
    roofs = [mat("vn_roof%d" % i, c, 0.8) for i, c in enumerate(("#4b3b55", "#5a3a2a", "#3e4a5a", "#6b3a2e",
                                                                  "#4a5a3a"))]
    glow = emit_mat("vn_window", "#ffb347", 2.6)
    dark_win = mat("vn_darkwin", "#1d2233", 0.3)
    iron = mat("vn_iron", "#1f1f22", 0.5)
    gold = mat("vn_gold", "#c9a227", 0.3, spec=0.8)
    shutters = [mat("vn_shut%d" % i, c, 0.8) for i, c in enumerate(("#2f5d50", "#7a2e2e", "#3b4f7a", "#6b5a2e"))]
    flowers = [mat("vn_fl%d" % i, c, 0.8) for i, c in enumerate(("#e84a5f", "#f7b32b", "#e8e8f0", "#c86bd1"))]
    leaf = mat("vn_leaf", "#3f6b35", 0.9)
    puff = emit_mat("vn_smoke", "#8c8a96" if night else "#b9b2b0", 0.2 if night else 0.45, alpha=0.12)

    # ---- the Judge's stage
    D = Batch("vn_dais")
    D.box((0, -6.5, 0.6), (9.0, 4.0, 1.2), stone)
    D.box((0, -4.1, 0.3), (6.0, 0.8, 0.6), stone)                                     # step
    D.box((0, -8.2, 2.4), (9.4, 0.6, 2.4), dark)                                       # back wall of the stage
    D.box((0, -7.85, 2.6), (3.0, 0.1, 1.6), mat("vn_crest", "#7a1f2b", 0.8))          # red banner with a gold crest
    D.box((0, -7.78, 2.7), (0.8, 0.1, 0.8), gold, yaw=45)
    D.box((-3.2, -6.8, 1.9), (0.9, 0.9, 1.4), dark)                                    # lectern
    D.box((-3.2, -6.8, 2.7), (1.4, 1.1, 0.2), mat("vn_book", "#b08d57", 0.5))          # the brass ledger
    for x in (-4.8, 4.8):
        D.box((x, -6.5, 2.6), (0.6, 0.6, 2.8), dark)                                   # braziers
        D.cone((x, -6.5, 4.0), 0.7, 0.4, 0.5, iron, sides=8)
    D.build()
    for x in (-4.8, 4.8):
        B = Batch("vn_fire%d" % int(x))
        B.cone((x, -6.5, 4.5), 0.45, 0.0, 1.0, emit_mat("vn_flame", "#ff8a1f", 4.0), sides=6)
        fl = _pivot("vn_flame_pv", (x, -6.5, 4.5), B.build(shadows=False))
        _cyclic(fl, "scale", [(0, (1.0, 1.0, 1.0)), (5, (1.1, 0.95, 1.25)), (9, (0.92, 1.05, 0.9)),
                              (14, (1.05, 1.0, 1.15)), (18, (1.0, 1.0, 1.0))])
        S.point((x, -6.5, 5.2), "#ff9a3c", 380.0, 0.6)

    # ---- the bell tower: plinth, corner stones, door, arrow-slit windows, round clock, open belfry, hanging bell
    T = Batch("vn_tower")
    T.box((0, -25.0, 0.8), (8.4, 8.4, 1.6), dark)                                      # plinth
    T.box((0, -25.0, 11.0), (7.0, 7.0, 22.0), stone)
    for x in (-3.55, 3.55):                                                            # light corner stones
        for z in range(2, 22, 2):
            T.box((x, -21.45, z + 0.5), (0.8, 0.2, 0.9), stone_lt)
    T.box((0, -21.3, 1.9), (2.4, 0.3, 3.4), wood)                                      # tower door
    T.box((0, -21.2, 3.7), (2.8, 0.4, 0.4), dark)
    for x in (-0.55, 0.55):
        T.box((x, -21.15, 1.9), (0.08, 0.1, 3.2), iron)
    for z in (6.0, 10.0):                                                              # glowing arrow slits
        T.box((0, -21.45, z), (0.5, 0.1, 1.6), glow)
        T.box((0, -21.4, z + 0.95), (0.9, 0.2, 0.3), dark)
    T.box((0, -25.0, 21.6), (8.0, 8.0, 0.8), dark)                                     # belfry floor ledge
    for x in (-3.0, 3.0):                                                              # open belfry: 4 corner posts
        for yy in (-28.0, -22.0):
            T.box((x, yy, 25.0), (1.0, 1.0, 6.0), stone)
    for yy in (-28.0, -22.0):
        T.box((0, yy, 27.6), (7.0, 1.0, 0.8), stone)                                   # arches' lintels
        T.box((0, yy, 23.0), (5.0, 0.5, 0.9), stone)                                   # low parapet
    T.box((0, -25.0, 26.9), (0.5, 7.0, 0.5), beam)                                     # the bell's wooden axle beam
    T.box((0, -25.0, 28.4), (7.6, 7.6, 0.8), dark)
    T.cone((0, -25.0, 28.8), 5.4, 0.0, 7.0, roofs[0], sides=4, rot=math.pi / 4)
    T.box((0, -25.0, 36.6), (0.15, 0.15, 1.8), iron)                                   # weathervane
    T.box((0.5, -25.0, 37.2), (1.2, 0.08, 0.5), iron)
    F = (0, -21.5, 1, 0, 0, 1)                                                         # tower front facade frame
    fdisc(T, F, 0, 0.0, 15.0, 2.25, 0.25, dark, sides=24)                              # clock surround
    fdisc(T, F, 0, 0.25, 15.0, 1.95, 0.08, emit_mat("vn_clockface", "#f3e9cf", 0.9 if night else 0.35), sides=24)
    fdisc(T, F, 0, 0.33, 15.0, 1.8, 0.03, mat("vn_clockring", "#2a2a2a", 0.6), sides=24)
    fdisc(T, F, 0, 0.36, 15.0, 1.7, 0.03, emit_mat("vn_clockface2", "#f3e9cf", 0.9 if night else 0.35), sides=24)
    for h in range(12):                                                                # hour marks
        a = math.radians(90 - h * 30)
        big = h % 3 == 0
        fbox(T, F, math.cos(a) * 1.45, 0.42, 15.0 + math.sin(a) * 1.45, 0.14 if big else 0.08, 0.06,
             0.38 if big else 0.22, iron, ang=-(h * 30))
    fbox(T, F, 0.0 + math.sin(math.radians(300)) * 0.45, 0.48, 15.0 + math.cos(math.radians(300)) * 0.45,
         0.16, 0.06, 0.95, gold, ang=60)                                               # hour hand (about ten)
    fbox(T, F, 0.0 + math.sin(math.radians(60)) * 0.65, 0.52, 15.0 + math.cos(math.radians(60)) * 0.65,
         0.1, 0.06, 1.35, gold, ang=-60)                                               # minute hand (ten past)
    fdisc(T, F, 0, 0.5, 15.0, 0.14, 0.1, gold, sides=10)
    for x in (-2.6, 2.6):                                                              # hanging banners on the tower
        T.box((x, -21.35, 18.6), (1.3, 0.12, 0.2), iron)
    T.build()
    for x in (-2.6, 2.6):
        Bn = Batch("vn_tbanner%d" % int(x))
        Bn.box((x, -21.3, 17.0), (1.1, 0.06, 3.0), mat("vn_banner_red", "#8b1e2d", 0.8))
        Bn.box((x, -21.25, 17.2), (0.45, 0.06, 0.45), gold, yaw=0)
        Bn.box((x, -21.3, 15.4), (0.55, 0.06, 0.4), mat("vn_banner_red", "#8b1e2d", 0.8), yaw=0)
        e = _pivot("vn_tbanner_pv", (x, -21.3, 18.5), Bn.build())
        _cyclic(e, "rotation_euler", [(0, (math.radians(-4), 0, 0)), (40 + int(x * 3), (math.radians(4), 0, 0)),
                                       (80 + int(x * 6), (math.radians(-4), 0, 0))])
    # the bell: hangs from the axle beam; rotating "vn_bell_pivot" about y swings it side to side
    BB = Batch("vn_bell")
    bell_m = mat("vn_bell", "#b98a2e", 0.25, spec=0.9)
    BB.box((0, -25.0, 26.5), (0.9, 0.9, 0.5), beam)                                    # headstock
    BB.box((0, -25.0, 26.05), (0.6, 0.6, 0.45), bell_m)                                # crown
    BB.cone((0, -25.0, 24.1), 1.25, 0.75, 1.95, bell_m, sides=16)                      # shoulder and waist
    BB.cone((0, -25.0, 23.55), 1.75, 1.25, 0.6, bell_m, sides=16)                      # flared lip
    BB.cone((0, -25.0, 23.45), 1.8, 1.8, 0.12, mat("vn_bell_lip", "#8a6420", 0.3, spec=0.8), sides=16)
    BB.box((0, -25.0, 23.4), (0.12, 0.12, 2.2), iron)                                  # clapper rod
    BB.cone((0, -25.0, 23.0), 0.32, 0.32, 0.5, iron, sides=10)                         # clapper ball
    _pivot("vn_bell_pivot", (0, -25.0, 26.9), BB.build())
    S.point((0, -25.0, 24.0), "#ffcf80", 500.0, 1.0)

    # ---- timber-framed houses
    H = Batch("vn_houses")
    smoke_at = []
    signs = {0: "bread", 3: "mug", 5: "anvil", 9: "boot", 12: "bread"}

    sh_wood = mat("vn_shwood", "#8a5a34", 0.75)
    sh_dark = mat("vn_shdark", "#5e3b20", 0.75)
    curtain = emit_mat("vn_curtain", "#fff6e6", 1.6)
    geran = [mat("vn_geran%d" % i, c, 0.7) for i, c in enumerate(("#e3262b", "#c81d25", "#ff3b30"))]
    geran_leaf = mat("vn_geranleaf", "#3d8a2e", 0.85)

    def flower_window(F, u, wz):
        """Big wooden window (like an alpine chalet): 4 panes with white curtains, slatted shutters, a sill and two
        wooden flower boxes with heart cut-outs full of red geraniums."""
        W, Hh = 3.4, 2.3
        fbox(H, F, u, 0.08, wz, W, 0.08, Hh, glow)                                      # warm glass behind
        for pu in (-1.275, -0.425, 0.425, 1.275):                                        # curtains: plain top, lace
            fbox(H, F, u + pu, 0.13, wz + 0.45, 0.72, 0.04, 1.1, curtain)                 # bottom with a scallop
            fbox(H, F, u + pu, 0.13, wz - 0.3, 0.72, 0.04, 0.35, curtain)
            fbox(H, F, u + pu, 0.13, wz - 0.5, 0.36, 0.04, 0.2, curtain)
        fbox(H, F, u, 0.16, wz + Hh / 2 + 0.12, W + 0.5, 0.2, 0.26, sh_wood)            # head
        for pu, pw in ((-W / 2 - 0.1, 0.22), (W / 2 + 0.1, 0.22), (0, 0.24), (-0.85, 0.12), (0.85, 0.12)):
            fbox(H, F, u + pu, 0.16, wz, pw, 0.2, Hh, sh_wood)                           # posts and mullions
        fbox(H, F, u, 0.17, wz + 0.05, W, 0.14, 0.08, sh_wood)                          # transom
        fbox(H, F, u, 0.25, wz - Hh / 2 - 0.12, W + 0.9, 0.5, 0.2, sh_wood)             # sill
        for side in (-1, 1):                                                            # slatted shutters, open
            su = u + side * (W / 2 + 0.62)
            fbox(H, F, su, 0.12, wz, 0.95, 0.1, Hh + 0.1, sh_wood)
            for zz in (wz + Hh / 2 - 0.05, wz - 0.1, wz - Hh / 2 + 0.05):
                fbox(H, F, su, 0.18, zz, 0.95, 0.06, 0.12, sh_dark)                     # rails
            for j in range(7):                                                          # louvres
                fbox(H, F, su, 0.18, wz + 0.1 + j * 0.13, 0.75, 0.05, 0.05, sh_dark)
            fbox(H, F, su, 0.19, wz - 0.6, 0.45, 0.04, 0.04, iron)                      # latch
        for bu in (-0.85, 0.85):                                                        # two flower boxes
            bz = wz - Hh / 2 + 0.25
            fbox(H, F, u + bu, 0.45, bz, 1.6, 0.55, 0.5, sh_wood)
            for hu in (-0.07, 0.07):                                                    # heart cut-out
                fbox(H, F, u + bu + hu, 0.73, bz + 0.05, 0.13, 0.02, 0.13, sh_dark, ang=45)
            fbox(H, F, u + bu, 0.73, bz - 0.04, 0.12, 0.02, 0.12, sh_dark, ang=45)
            fbox(H, F, u + bu, 0.45, bz + 0.35, 1.5, 0.45, 0.2, geran_leaf)             # leaves
            for j in range(9):
                fu = u + bu - 0.62 + j * 0.155
                fz = bz + 0.5 + rng.uniform(0.0, 0.18)
                fbox(H, F, fu, 0.45 + rng.uniform(-0.12, 0.12), fz, 0.22, 0.22, 0.2, geran[j % 3])
                if j % 2 == 0:
                    fbox(H, F, fu + 0.07, 0.6, fz - 0.17, 0.2, 0.08, 0.14, geran_leaf, ang=25)
        S.point((F[0] + F[2] * u + F[4] * 1.2, F[1] + F[3] * u + F[5] * 1.2, wz), "#ffc27a", 90.0, 0.8)

    def house(cx, cy, w, d, h, face, k, special=False):
        """face: the side that looks at the square, '+x', '-x' or '+y'. w runs along the face. special: the
        big flower window (the two houses beside the tower that face the square camera)."""
        if face == "+y":
            F = (cx, cy + d / 2, 1, 0, 0, 1)
            bw, bd = w, d
        else:
            sx = 1 if face == "+x" else -1
            F = (cx + sx * d / 2, cy, 0, -sx, sx, 0)
            bw, bd = d, w
        pm = plasters[k % len(plasters)]
        z1 = h * 0.45                                                                  # first floor line
        H.box((cx, cy, z1 / 2), (bw, bd, z1), stone if k % 3 == 0 else pm)             # ground floor
        H.box((cx, cy, 0.6), (bw + 0.1, bd + 0.1, 1.2), dark)                          # stone footing
        fbox(H, F, 0, (0.5 - d) / 2, (z1 + h) / 2, w + 0.2, d + 0.5, h - z1, pm)        # jettied upper floor (0.5 out)
        F2 = (F[0] + F[4] * 0.5, F[1] + F[5] * 0.5) + F[2:]
        fbox(H, F, 0, 0.35, z1 - 0.1, w + 0.3, 0.7, 0.35, beam)                         # jetty beam
        for t in ((-.5, .5) if special else (-.5, -.17, .17, .5)):
            fbox(H, F2, t * w, 0.06, (z1 + h) / 2, 0.32, 0.12, h - z1, beam)             # upper posts
        for t in (-.5, -.17, .17, .5):
            fbox(H, F, t * w, 0.06, z1 / 2, 0.32, 0.12, z1, beam)                        # lower posts
        fbox(H, F2, 0, 0.06, h - 0.15, w, 0.12, 0.32, beam)
        wz = z1 + (h - z1) * 0.52
        if special:
            flower_window(F2, 0.0, wz)
        else:
            if k % 2 == 0:                                                             # diagonal braces (top only)
                for t, a in ((-.335, 30), (.335, -30)):
                    fbox(H, F2, t * w, 0.07, h - (h - z1) * 0.13, 0.2, 0.1, (h - z1) * 0.22, beam, ang=a)
            for t in (-.335, .335):                                                    # two tidy, lit windows
                fbox(H, F2, t * w, 0.08, wz, 1.3, 0.08, 1.6, glow)
                fbox(H, F2, t * w, 0.12, wz + 0.85, 1.6, 0.14, 0.18, beam)               # frame
                for side in (-1, 1):
                    fbox(H, F2, t * w + side * 0.72, 0.12, wz, 0.16, 0.14, 1.85, beam)
                fbox(H, F2, t * w, 0.13, wz, 0.1, 0.06, 1.6, beam)                      # cross bars
                fbox(H, F2, t * w, 0.13, wz, 1.3, 0.06, 0.1, beam)
                fbox(H, F2, t * w, 0.14, wz - 0.9, 1.7, 0.3, 0.16, beam)                 # sill
        # ground floor: a door with frame and step, one window
        fbox(H, F, -0.18 * w, 0.06, 1.5, 1.4, 0.12, 2.8, wood)
        fbox(H, F, -0.18 * w, 0.1, 3.0, 1.8, 0.16, 0.3, beam)
        fbox(H, F, -0.18 * w, 0.35, 0.1, 2.0, 0.7, 0.2, dark)                           # door step
        fbox(H, F, -0.18 * w + 0.45, 0.14, 1.45, 0.12, 0.08, 0.12, iron)               # handle
        fbox(H, F, 0.25 * w, 0.08, 2.2, 1.2, 0.08, 1.1, glow)
        fbox(H, F, 0.25 * w, 0.12, 2.2, 1.2, 0.06, 0.1, beam)
        # roof: gable (ridge along the face or across it), with a chimney
        along = (k % 3 != 1)
        ax = (along if face == "+y" else not along)
        gable_roof(H, cx + (F[4] * 0.25), cy + (F[5] * 0.25), bw + abs(F[4]) * 0.5, bd + abs(F[5]) * 0.5, h,
                   h * 0.42, roofs[k % len(roofs)], pm, along_x=ax)
        if k % 2 == 1 or k % 5 == 0:
            chx, chy = cx - F[2] * w * 0.28 - F[4] * 0.6, cy - F[3] * w * 0.28 - F[5] * 0.6
            H.box((chx, chy, h + h * 0.3), (0.9, 0.9, h * 0.55), dark)
            H.box((chx, chy, h + h * 0.58), (1.15, 1.15, 0.25), stone)
            smoke_at.append((chx, chy, h + h * 0.6))
        if k in signs:                                                                 # hanging shop sign
            kind = signs[k]
            fbox(H, F, 0.5 * w + 0.2, 0.9, 3.8, 0.12, 1.8, 0.12, iron)
            sg = Batch("vn_sign%d" % k)
            sx0, sy0 = F[0] + F[2] * (0.5 * w + 0.2) + F[4] * 1.4, F[1] + F[3] * (0.5 * w + 0.2) + F[5] * 1.4
            SF = (sx0, sy0, F[4], F[5], F[2], F[3])                                    # sign faces along the street
            fbox(sg, SF, 0, 0, 3.0, 1.3, 0.1, 1.0, wood)
            fbox(sg, SF, 0, 0, 3.0, 1.45, 0.06, 1.15, beam)
            ic = mat("vn_icon_" + kind, {"bread": "#d9a14e", "mug": "#c9a227", "anvil": "#3a3a40",
                                         "boot": "#5a3a22"}[kind], 0.7)
            for side in (-0.08, 0.08):
                if kind == "bread":
                    fbox(sg, SF, 0, side, 3.0, 0.8, 0.05, 0.4, ic)
                elif kind == "mug":
                    fbox(sg, SF, -0.05, side, 3.0, 0.45, 0.05, 0.6, ic)
                    fbox(sg, SF, 0.3, side, 3.0, 0.15, 0.05, 0.35, ic)
                elif kind == "anvil":
                    fbox(sg, SF, 0, side, 3.15, 0.8, 0.05, 0.22, ic)
                    fbox(sg, SF, 0, side, 2.85, 0.3, 0.05, 0.4, ic)
                else:
                    fbox(sg, SF, -0.1, side, 3.05, 0.25, 0.05, 0.55, ic)
                    fbox(sg, SF, 0.08, side, 2.83, 0.55, 0.05, 0.18, ic)
            e = _pivot("vn_sign_pv", (sx0, sy0, 3.75), sg.build())
            _cyclic(e, "rotation_euler", [(0, (0, 0, 0)), (50, (math.radians(5) * F[3], math.radians(5) * -F[2], 0)),
                                           (100, (0, 0, 0))])

    k = 0
    for y in (-14.0, -6.0, 2.0, 10.0):                                                # left and right rows
        for side in (-1, 1):
            w, d, h = 7.6, rng.uniform(6, 7.5), rng.uniform(8, 12)
            house(side * (22.0 + d / 2), y, w, d, h, "-x" if side > 0 else "+x", k)
            k += 1
    for x in (-15.0, -8.5, 8.5, 15.0):                                                # back row beside the tower
        house(x, -18.0, 6.2, 7.0, rng.uniform(9, 13), "+y", k, special=abs(x) < 10)
        k += 1
    for x in (-24.0, -16.0, 16.0, 24.0):                                              # behind the camera, far back
        house(x, 44.0, 7.0, 7.0, rng.uniform(8, 11), "+y", k)
        k += 1
    for y in (-16.0, -8.0, 0.0, 8.0, 16.0):                                           # second row, peeking over
        for side in (-1, 1):
            house(side * 33.0, y + rng.uniform(-1, 1), 7.4, 7.0, rng.uniform(12, 16), "-x" if side > 0 else "+x", k)
            k += 1
    for x in (-30.0, -22.0, 22.0, 30.0):
        house(x, -27.0, 7.0, 7.0, rng.uniform(12, 15), "+y", k)
        k += 1
    H.build()

    # ---- the rest of town (rooftops), a town wall, pine forest, mountains
    R = Batch("vn_town")
    for i in range(40):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(46, 100)
        x, y = math.cos(a) * r, math.sin(a) * r
        h = rng.uniform(8, 15)
        R.box((x, y, h / 2), (8, 8, h), plasters[i % 4])
        gable_roof(R, x, y, 8, 8, h, h * 0.4, roofs[i % len(roofs)], plasters[i % 4], along_x=bool(i % 2))
        R.box((x + 2, y + 4.06, h * .6), (1.4, 0.1, 1.6), glow if i % 3 else dark_win)
        R.box((x - 2, y + 4.06, h * .6), (1.4, 0.1, 1.6), glow if i % 2 else dark_win)
    for i in range(48):                                                                # the town wall ring
        a = 2 * math.pi * i / 48
        x, y = math.cos(a) * 112, math.sin(a) * 112
        R.box((x, y, 5.0), (15.5, 3.0, 10.0), stone, yaw=math.degrees(a) + 90)
        if i % 6 == 0:
            R.cone((x, y, 0), 5.0, 5.0, 15.0, stone, sides=10)
            R.cone((x, y, 15.0), 6.0, 0.0, 6.0, roofs[0], sides=10)
    R.build()
    trunk = mat("vn_trunk", "#4a3424", 0.9)
    pines = [mat("vn_pine%d" % i, c, 0.9) for i, c in enumerate(("#2f5233", "#3a6b3f", "#264a30"))]
    P = Batch("vn_forest")
    for i in range(170):                                                               # forest outside the wall
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(122, 190)
        voxel_pine(P, math.cos(a) * r, math.sin(a) * r, rng.uniform(1.4, 2.4), pines[i % 3], trunk,
                   rot=rng.uniform(0, 90))
    for (x, y) in ((-40, -45), (42, -40), (-45, 35), (48, 30), (-60, -10), (62, 5), (-30, -60), (35, -62)):
        voxel_pine(P, x, y, 1.3, pines[1], trunk, rot=rng.uniform(0, 90))                # a few trees inside town
    P.build()
    # mountains: their colour is pre-mixed toward the sky so they read as far away but stay visible in the fog
    def tint(c, toward, f):
        a, b = hexcol(c), toward
        return "#%02x%02x%02x" % tuple(int(255 * max(0.0, min(1.0, (a[i] * (1 - f) + b[i] * f)) ** (1 / 2.2)))
                                        for i in range(3))
    mtn = mat("vn_mtn", tint("#3a3f5a", hzc, 0.45), 0.95)
    snow = mat("vn_snow", tint("#f0f2ff", hzc, 0.35), 0.9)
    mtn["no_haze"] = True
    snow["no_haze"] = True
    M = Batch("vn_mountains")
    for i in range(22):
        a = 2 * math.pi * i / 22 + rng.uniform(-0.1, 0.1)
        r = rng.uniform(250, 330)
        hgt = rng.uniform(70, 130)
        rad = rng.uniform(70, 110)
        x, y = math.cos(a) * r, math.sin(a) * r
        M.cone((x, y, -2), rad, 0.0, hgt, mtn, sides=6, rot=rng.uniform(0, 1))
        M.cone((x, y, hgt * 0.72 - 2), rad * 0.28 + 0.5, 0.0, hgt * 0.28, snow, sides=6, rot=rng.uniform(0, 1))
    M.build(shadows=False)

    # ---- lamp posts: stone base, iron post, the lantern sitting centred on top
    L = Batch("vn_lamps")
    lamp_glow = emit_mat("vn_lantern", "#ffc266", 5.0)
    for x, y in ((-11.0, 4.0), (11.0, 4.0), (-12.0, -9.0), (12.0, -9.0), (-17.0, 15.0), (17.0, 15.0)):
        L.box((x, y, 0.35), (1.0, 1.0, 0.7), dark)                                     # base
        L.cone((x, y, 0.7), 0.3, 0.2, 4.6, iron, sides=8)                              # post
        L.cone((x, y, 5.3), 0.45, 0.45, 0.2, iron, sides=8)                            # collar / lantern seat
        L.box((x, y, 6.05), (0.75, 0.75, 1.1), lamp_glow)                              # glass
        for dx in (-0.4, 0.4):
            for dy in (-0.4, 0.4):
                L.box((x + dx, y + dy, 6.05), (0.1, 0.1, 1.2), iron)                   # frame corners
        L.cone((x, y, 6.6), 0.7, 0.1, 0.55, iron, sides=4, rot=math.pi / 4)            # roof
        L.cone((x, y, 7.1), 0.12, 0.12, 0.3, iron, sides=6)                            # finial
        S.point((x, y, 6.05), "#ffb45a", 260.0, 0.4)

    # ---- the well
    L.cone((13.5, -2.0, 0.0), 2.0, 2.0, 1.4, stone, sides=10)
    L.cone((13.5, -2.0, 1.35), 2.15, 2.15, 0.15, stone_lt, sides=10)
    L.cone((13.5, -2.0, 1.2), 1.6, 1.6, 0.05, mat("vn_water", "#1e293b", 0.05, spec=1.0), sides=10)
    for x in (12.0, 15.0):
        L.box((x, -2.0, 2.6), (0.3, 0.3, 2.6), beam)
    L.box((13.5, -2.0, 3.6), (3.4, 0.25, 0.25), beam)                                  # the winch
    L.box((13.5, -2.0, 2.9), (0.06, 0.06, 1.3), mat("vn_rope", "#a3865a", 0.9))
    L.cone((13.5, -2.0, 1.9), 0.35, 0.4, 0.5, wood, sides=8)                          # bucket
    L.cone((13.5, -2.0, 4.0), 2.4, 0.0, 1.3, roofs[1], sides=4, rot=math.pi / 4)
    # barrels, crates, sacks
    for x, y in ((-17.0, -11.0), (-18.4, -11.8), (9.0, 13.0), (-19.5, 4.0), (19.0, -7.0)):
        L.cone((x, y, 0.0), 0.7, 0.75, 0.8, wood, sides=12)
        L.cone((x, y, 0.8), 0.75, 0.7, 0.8, wood, sides=12)
        L.cone((x, y, 0.35), 0.76, 0.76, 0.1, iron, sides=12)
        L.cone((x, y, 1.25), 0.76, 0.76, 0.1, iron, sides=12)
    crate = mat("vn_crate", "#8a6238", 0.8)
    for x, y, s in ((-14.0, 7.5, 1.3), (-15.2, 6.2, 1.0), (-14.3, 7.4, 0.8)):
        L.box((x, y, s / 2 + (1.3 if s == 0.8 else 0)), (s, s, s), crate, yaw=rng.uniform(0, 30))
    sack = mat("vn_sack", "#b59b6b", 0.95)
    for x, y in ((-19.0, 5.5), (-19.8, 6.3), (18.5, -5.5)):
        L.cone((x, y, 0.0), 0.55, 0.3, 1.0, sack, sides=8)
    L.build()

    # ---- market stalls (left and right edges), with striped awnings and goods
    K = Batch("vn_stalls")
    for (sx, sy, face, stripe, goods) in ((-18.0, -2.0, 1, "#b91c1c", "veg"), (18.5, 2.5, -1, "#1d4ed8", "bread")):
        K.box((sx, sy, 0.9), (2.0, 4.2, 1.8), wood)                                    # counter
        K.box((sx + face * 0.2, sy, 1.85), (2.3, 4.5, 0.12), beam)
        for dy in (-2.0, 2.0):
            for dx in (-0.9, 0.9):
                K.box((sx + dx, sy + dy, 1.9), (0.18, 0.18, 3.8), beam)               # poles
        for i in range(6):                                                             # striped awning, sloped
            m = mat("vn_awn%d" % (i % 2) + stripe, stripe if i % 2 == 0 else "#f3ede0", 0.9)
            _quad_box(K, [(sx - face * 1.0, sy - 2.25 + i * 0.75, 3.8), (sx + face * 1.6, sy - 2.25 + i * 0.75, 3.2),
                          (sx + face * 1.6, sy - 1.5 + i * 0.75, 3.2), (sx - face * 1.0, sy - 1.5 + i * 0.75, 3.8)],
                      [(sx - face * 1.0, sy - 2.25 + i * 0.75, 3.9), (sx + face * 1.6, sy - 2.25 + i * 0.75, 3.3),
                       (sx + face * 1.6, sy - 1.5 + i * 0.75, 3.3), (sx - face * 1.0, sy - 1.5 + i * 0.75, 3.9)], m)
        for j in range(7):
            gy = sy - 1.8 + j * 0.6
            if goods == "veg":
                c = ("#e05a2b", "#7cb342", "#c62828", "#f9a825")[j % 4]
                K.cone((sx + face * 0.3, gy, 1.9), 0.25, 0.18, 0.3, mat("vn_veg%d" % (j % 4), c, 0.7), sides=8)
            else:
                K.box((sx + face * 0.3, gy, 2.05), (0.7, 0.4, 0.3), mat("vn_loaf", "#c98a3e", 0.8), yaw=20)
    K.build()

    # ---- a hay cart and bales by the back corner, a broken crate
    C = Batch("vn_cart")
    hay = _noise_mat("vn_hay", "#d9b45a", "#c79c3e", scale=10.0, rough=0.95, bump=0.25)
    C.box((16.5, -11.5, 2.0), (5.0, 3.0, 0.3), wood)
    for sx in (-1, 1):
        C.box((16.5, -11.5 + sx * 1.45, 2.7), (5.0, 0.15, 1.1), wood)
    C.box((19.6, -11.5, 1.9), (2.4, 0.2, 0.2), wood)
    whl = mat("vn_wheel", "#4a3220", 0.8)
    for (wx, wy) in ((15.0, -13.15), (15.0, -9.85), (18.0, -13.15), (18.0, -9.85)):
        fdisc(C, (wx, wy, 1, 0, 0, 1 if wy > -11.5 else -1), 0, 0, 1.0, 0.95, 0.25, whl, sides=12)
    C.cone((16.5, -11.5, 2.15), 2.2, 1.0, 1.6, hay, sides=8)
    for (hx, hy) in ((19.8, -8.6), (19.8, -6.6)):
        C.box((hx, hy, 0.6), (1.3, 1.9, 1.2), hay)
    C.box((-15.5, -12.8, 0.35), (1.4, 1.4, 0.7), crate)
    C.box((-15.0, -12.2, 0.15), (1.2, 0.2, 0.3), wood, yaw=35)
    C.build()

    # ---- bunting strung across the square (sways gently)
    for (y0, z0, cols) in ((-12.0, 9.0, ("#b91c1c", "#facc15", "#1d4ed8")), (13.0, 8.5, ("#15803d", "#f3ede0", "#b91c1c"))):
        Bu = Batch("vn_bunting%d" % int(y0))
        n = 22
        for i in range(n + 1):
            u = i / n
            x = -21.5 + 43.0 * u
            z = z0 - 1.6 * math.sin(math.pi * u)
            if i < n:
                Bu.box((x + 43.0 / n / 2, y0, z - 0.05 - 1.6 * (math.sin(math.pi * (u + 0.5 / n)) - math.sin(math.pi * u))),
                       (43.0 / n, 0.04, 0.04), iron)
                fl = mat("vn_flag%d%d" % (i % 3, int(y0)), cols[i % 3], 0.8)
                _quad_box(Bu, [(x + 0.35, y0 - 0.02, z - 0.1), (x + 1.6, y0 - 0.02, z - 0.1),
                               (x + 0.975, y0 - 0.02, z - 1.0), (x + 0.975, y0 - 0.02, z - 1.0)],
                          [(x + 0.35, y0 + 0.02, z - 0.1), (x + 1.6, y0 + 0.02, z - 0.1),
                           (x + 0.975, y0 + 0.02, z - 1.0), (x + 0.975, y0 + 0.02, z - 1.0)], fl)
        e = _pivot("vn_bunting_pv", (0, y0, z0), Bu.build(shadows=False))
        _cyclic(e, "rotation_euler", [(0, (math.radians(-3), 0, 0)), (60, (math.radians(3), 0, 0)),
                                       (120, (math.radians(-3), 0, 0))])

    # ---- the front of the square (what wide shots from the +y side see first): hay, barrels, planters, a bench
    Fr = Batch("vn_front")
    for (x, y, yaw) in ((-9.0, 20.0, 10), (-10.6, 21.2, -15), (12.5, 22.5, 5)):
        Fr.box((x, y, 0.6), (1.9, 1.3, 1.2), hay, yaw=yaw)                              # hay bales
        Fr.box((x, y, 0.62), (1.95, 0.08, 1.22), mat("vn_twine", "#8a6a3a", 0.9), yaw=yaw)
    Fr.box((-9.8, 20.6, 1.8), (1.8, 1.2, 1.1), hay, yaw=0)
    for (x, y) in ((8.0, 19.5), (9.4, 19.9), (8.7, 21.0), (-14.5, 24.0)):
        Fr.cone((x, y, 0.0), 0.7, 0.75, 0.8, wood, sides=12)                          # barrels
        Fr.cone((x, y, 0.8), 0.75, 0.7, 0.8, wood, sides=12)
        Fr.cone((x, y, 0.35), 0.76, 0.76, 0.1, iron, sides=12)
        Fr.cone((x, y, 1.25), 0.76, 0.76, 0.1, iron, sides=12)
    Fr.cone((8.7, 21.0, 1.6), 0.25, 0.3, 0.5, mat("vn_pot", "#9a5b34", 0.6), sides=10)   # a jug left on a barrel
    for (x, y) in ((-6.0, 17.0), (6.0, 17.0)):                                         # stone planters of flowers
        Fr.box((x, y, 0.45), (2.6, 1.2, 0.9), stone_lt)
        Fr.box((x, y, 1.0), (2.3, 0.9, 0.25), leaf)
        for j in range(7):
            Fr.box((x - 0.95 + j * 0.32, y + rng.uniform(-0.25, 0.25), 1.2 + rng.uniform(0, 0.12)), (0.24, 0.24, 0.22),
                   flowers[j % len(flowers)])
    Fr.box((15.5, 18.0, 0.9), (3.6, 1.0, 0.2), wood)                                    # a bench
    for dx in (-1.5, 1.5):
        Fr.box((15.5 + dx, 18.0, 0.45), (0.25, 0.8, 0.9), wood)
    Fr.box((15.5, 18.45, 1.5), (3.6, 0.15, 0.9), wood)
    for (x, y, h) in ((-18.0, 22.0, 1.3), (18.5, 24.5, 1.1)):                          # low wooden fences by the road
        for j in range(5):
            Fr.box((x + j * 0.9 - 1.8, y, h / 2), (0.18, 0.18, h), wood)
        Fr.box((x, y, h * 0.7), (4.0, 0.12, 0.16), wood)
    Fr.box((0, 37.0, 0.02), (26.0, 22.0, 0.04), mat("vn_mortar2", "#3a332d", 0.95))  # the street toward the camera
    for (x, y) in ((-8.5, 30.0), (8.5, 30.0), (-8.5, 40.0), (8.5, 40.0)):              # more planters along it
        Fr.box((x, y, 0.45), (1.4, 2.6, 0.9), stone_lt)
        Fr.box((x, y, 1.0), (1.1, 2.3, 0.25), leaf)
        for j in range(7):
            Fr.box((x + rng.uniform(-0.3, 0.3), y - 0.95 + j * 0.32, 1.2 + rng.uniform(0, 0.12)), (0.24, 0.24, 0.22),
                   flowers[(j + int(y)) % len(flowers)])
    for (x, y) in ((-10.5, 34.5), (10.5, 35.5)):                                       # lamp-lit crates and a sack
        Fr.box((x, y, 0.6), (1.2, 1.2, 1.2), crate, yaw=15)
        Fr.cone((x + 1.0, y + 0.8, 0.0), 0.55, 0.3, 1.0, sack, sides=8)
    for (px, py, pr) in ((-3.0, 33.0, 1.2), (4.0, 41.0, 0.9)):
        Fr.cone((px, py, 0.13), pr, pr * 0.95, 0.01, pud, sides=14)
    Fr.build()

    # ---- crows circling the bell tower (a slow loop, a few flaps)
    crow = mat("vn_crow", "#121216", 0.8)
    for i in range(5):
        Cw = Batch("vn_crow%d" % i)
        Cw.box((0, 0, 0), (0.5, 0.25, 0.22), crow)
        Cw.box((-0.35, 0, 0.02), (0.25, 0.22, 0.2), crow)                              # head
        Cw.box((0.05, 0.55, 0.0), (0.35, 0.9, 0.04), crow)                              # wings
        Cw.box((0.05, -0.55, 0.0), (0.35, 0.9, 0.04), crow)
        obs = Cw.build(shadows=False)
        e = _pivot("vn_crow_pv", (0, 0, 0), obs)
        r = rng.uniform(9, 16)
        zc = rng.uniform(30, 38)
        per = int(rng.uniform(220, 300))
        ph = rng.uniform(0, 2 * math.pi)
        keys = []
        for j in range(9):
            a = ph + 2 * math.pi * j / 8
            keys.append((int(per * j / 8), (math.cos(a) * r, -25.0 + math.sin(a) * r, zc + 1.2 * math.sin(a * 2))))
        _cyclic(e, "location", keys)
        rk = [(int(per * j / 8), (0, math.radians(8 * math.sin(j)), ph + 2 * math.pi * j / 8 - math.pi / 2)) for j in range(9)]
        _cyclic(e, "rotation_euler", rk)

    # ---- chimney smoke
    for (x, y, z) in smoke_at:
        smoke(x, y, z, rng, puff)

    # ---- ground fog: soft drifting layers, see-through, easy to notice (night and fog looks)
    fogc = tint("#cfd3ff", hzc, 0.55) if night else tint("#f5e6e0", hzc, 0.5)
    S.ground_fog("vn_fog", lk, fogc, 0.9 if night else 1.2)
