"""two_story_house: a simple two-story family house (user, 2026-12-30: "Make a house 2 story house simple"; metadata in
two_story_house.json). It stands on quiet_street's street (sidewalk y -1..4, street y 6..26) in place of the middle house:
x -16..16, front wall at y -16, front door at x 0. Ground floor z 0..9.5 (brick), upper floor z 9.5..19 (blue siding),
a gabled bay on the right (x 4..16, front wall y -14.4). Upstairs windows at x -10, 0 and 10, middle z 13.9.
Looks: real_day (default), lo_dusk, lo_night (windows and porch lamps glow)."""
import importlib.util
import math
import os

import bpy

import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, point

_sp = importlib.util.spec_from_file_location("qs_base_2s", os.path.join(os.path.dirname(__file__), "quiet_street.py"))
QS = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(QS)

FY, H1, H, W, D, PITCH = -16.0, 9.5, 19.0, 32.0, 22.0, math.radians(34)


def _roof(mat_, loc, size, axis, ang):
    r = S.box("roof", loc, size, mat_, bevel=0)
    r.rotation_euler[axis] = ang


def _tri(pts, m):
    me = bpy.data.meshes.new("gable")
    me.from_pydata(pts, [], [(0, 1, 2)])
    me.materials.append(m)
    S._link(bpy.data.objects.new("gable", me))


def big_house(night):
    trim = mat("th_trim", "#fbf8f0", 0.55)
    brick = S._brick_mat("th_brick", "#b4553f", "#9c4433", "#dccfc2", scale=2.0)
    blue = QS.siding_mat("th_blue", "#6fb4dc", "#437fa6")
    roof = QS.shingle_mat("th_roof", "#4a4654", "#5a5566")
    wood = QS.wood_mat("th_deck", "#8a6040", "#a87a52", rough=0.75)
    door = mat("th_door", "#ffc42e", 0.4); door2 = mat("th_door2", "#e6a312", 0.45)
    glass = emit_mat("th_glass_on", "#ffd07a", 2.4) if night else mat("th_glass", "#8fd0ea", 0.08, spec=0.8)
    shine = emit_mat("th_shine_on", "#ffe6b0", 3.0) if night else mat("th_shine", "#d8f2fb", 0.1)
    shut = mat("th_shut", "#23486b", 0.6); shut2 = mat("th_shut2", "#19344f", 0.6)
    cur = emit_mat("th_cur_on", "#ffb060", 1.3) if night else mat("th_cur", "#fff0d6", 0.85)
    stone = _noise_mat("th_stone", "#9a968e", "#b4b0a8", scale=80, rough=0.95, bump=0.4)
    iron = mat("th_iron", "#22252b", 0.4); brass = mat("th_brass", "#d9ae4a", 0.25)
    lamp = emit_mat("th_lamp", "#ffcf87", 8.0 if night else 2.5)
    stem = mat("th_stem", "#3f8a38", 0.8)
    fl = [mat("th_f%d" % i, c, 0.6) for i, c in enumerate(("#ff5a5a", "#ffd23c", "#ffffff", "#ff8fc4"))]
    leaf = _noise_mat("th_leaf", "#357a2c", "#5fae3e", scale=200, rough=0.8, bump=0.8, detail=8)
    red = mat("th_red", "#e23b30", 0.4)
    B = Batch("two_story")
    yc = FY - D / 2
    # ---- walls: brick downstairs, blue boards upstairs, a white band between the floors
    B.box((0, yc, H1 / 2), (W, D, H1), brick)
    B.box((0, yc, (H1 + H) / 2), (W, D, H - H1), blue)
    B.box((0, yc, 0.4), (W + 0.5, D + 0.5, 0.8), stone)
    B.box((0, yc, H1), (W + 0.5, D + 0.5, 0.7), trim)
    B.box((0, yc, H - 0.25), (W + 0.4, D + 0.4, 0.5), trim)
    bx, bw, by = 10.0, 12.0, FY + 1.6                                       # the bay on the right
    B.box((bx, FY + 0.6, H1 / 2), (bw, 2.0, H1), brick)
    B.box((bx, FY + 0.6, (H1 + H) / 2), (bw, 2.0, H - H1), blue)
    B.box((bx, FY + 0.7, 0.4), (bw + 0.5, 2.3, 0.8), stone)
    B.box((bx, FY + 0.7, H1), (bw + 0.5, 2.3, 0.7), trim)
    for cx, y in ((-W / 2, FY), (4.0, by), (16.0, by)):
        B.box((cx, y, (H1 + H) / 2), (0.7, 0.7, H - H1), trim)
        for k in range(9):                                                  # stone corner blocks downstairs
            B.box((cx, y, 1.3 + k * 0.95), (1.5 if k % 2 else 1.0, 0.45, 0.8), stone)
    # ---- roof: ridge along x, a second gable over the bay
    rise = D / 2 * math.tan(PITCH)
    for s in (-1, 1):
        _roof(roof, (0, yc + s * (D / 4 + 0.35), H + rise / 2 + 0.15), (W + 2.4, D / 2 / math.cos(PITCH) + 1.4, 0.55), 0, -s * PITCH)
        x = s * (W / 2 - 0.02)
        _tri([(x, yc - D / 2, H), (x, yc + D / 2, H), (x, yc, H + rise)], blue)
    B.box((0, yc, H + rise + 0.45), (W + 2.4, 0.8, 0.5), trim)
    rb = bw / 2 * math.tan(PITCH)
    for s in (-1, 1):
        _roof(roof, (bx + s * (bw / 4 + 0.3), by - 4.2, H + rb / 2 + 0.2), (bw / 2 / math.cos(PITCH) + 1.3, 10.4, 0.55), 1, s * PITCH)
        t = S.box("roof", (bx + s * (bw / 4 + 0.3), by + 1.02, H + rb / 2 + 0.1), (bw / 2 / math.cos(PITCH) + 1.3, 0.25, 0.75), trim, bevel=0)
        t.rotation_euler[1] = s * PITCH
    _tri([(bx - bw / 2, by + 0.02, H), (bx + bw / 2, by + 0.02, H), (bx, by + 0.02, H + rb)], blue)
    B.sphere((bx, by + 0.05, H + 1.5), 1.05, trim, seg=20, rings=12, scale=(1, 0.22, 1))
    B.sphere((bx, by + 0.18, H + 1.5), 0.78, glass, seg=20, rings=12, scale=(1, 0.22, 1))
    B.box((bx, by + 0.38, H + 1.5), (0.14, 0.1, 1.6), trim); B.box((bx, by + 0.38, H + 1.5), (1.6, 0.1, 0.14), trim)
    B.box((-W / 2 - 0.0, FY + 0.95, H - 0.05), (0.5, 0.6, 0.4), trim); B.box((-6.3, FY + 1.0, H - 0.05), (W / 2 + 4.6, 0.6, 0.4), trim)
    B.box((-W / 2 + 0.9, FY + 0.35, H / 2), (0.45, 0.45, H), trim)             # drain pipe
    # ---- chimney
    B.box((-9.5, yc - 1, H + rise), (3.0, 2.6, rise * 1.4 + 2), brick); B.box((-9.5, yc - 1, H + rise * 1.7 + 1.2), (3.6, 3.2, 0.6), stone)
    puff = emit_mat("th_puff", "#ffffff" if not night else "#8f9ab8", 0.5, alpha=0.07)
    PF = Batch("th_smoke")
    for k in range(16):
        PF.sphere((-9.5 + k * 0.32 + 0.4 * math.sin(k * 1.3), yc - 1, H + rise * 1.7 + 2.2 + k * 0.62), 0.8 + 0.12 * k, puff, seg=18, rings=12)
    PF.build(shadows=False)

    # ---- windows
    def window(x, y, z, w=4.4, h=5.0, box=True, shutters=True):
        B.box((x, y + 0.1, z), (w + 0.8, 0.4, h + 0.8), trim)
        B.box((x, y + 0.26, z), (w, 0.25, h), glass)
        B.box((x - w * 0.18, y + 0.395, z + h * 0.2), (0.3, 0.02, 1.5), shine, yaw=0)
        for s in (-1, 1):                                                       # curtains
            B.box((x + s * (w / 2 - 0.42), y + 0.4, z), (0.84, 0.05, h), cur)
        B.box((x, y + 0.42, z + h / 2 - 0.35), (w, 0.06, 0.7), cur)
        B.box((x, y + 0.48, z), (0.2, 0.14, h), trim); B.box((x, y + 0.48, z), (w, 0.14, 0.2), trim)
        B.box((x, y + 0.5, z - h / 2 - 0.4), (w + 1.3, 0.9, 0.32), trim)
        if shutters:
            for s in (-1, 1):
                B.box((x + s * (w / 2 + 1.1), y + 0.15, z), (1.3, 0.3, h + 0.5), shut)
                for k in range(8):
                    B.box((x + s * (w / 2 + 1.1), y + 0.33, z - h / 2 + 0.3 + k * 0.63), (1.0, 0.1, 0.16), shut2)
        if box:                                                                 # flower box
            zb = z - h / 2 - 0.95
            B.box((x, y + 0.75, zb), (w + 0.4, 1.0, 0.85), wood)
            for k in range(9):
                fx = x - w / 2 + 0.25 + k * (w - 0.5) / 8
                B.sphere((fx, y + 0.8, zb + 0.55), 0.36, leaf, seg=8, rings=6)
                B.sphere((fx, y + 1.0 + 0.12 * (k % 2), zb + 0.85 + 0.14 * (k % 3)), 0.24, fl[k % 4], seg=8, rings=6)

    window(-10.0, FY, 4.9); window(bx, by, 4.9, w=6.0, shutters=False)
    window(-10.0, FY, 13.9); window(0.0, FY, 13.9, w=3.4, box=False); window(bx, by, 13.9)
    # ---- porch: deck, two steps, posts, a little roof, the door, lamps, mat, bench
    B.box((-1.0, FY + 2.6, 0.35), (9.4, 5.2, 0.7), wood)
    for k in range(6):
        B.box((-1.0, FY + 0.45 + k * 0.9, 0.71), (9.4, 0.06, 0.03), iron)
    B.box((0, FY + 5.7, 0.22), (5.2, 1.0, 0.44), stone)
    for px in (-5.2, 3.2):
        B.box((px, FY + 4.7, 4.5), (0.65, 0.65, 7.6), trim); B.box((px, FY + 4.7, 0.95), (1.05, 1.05, 0.6), trim); B.box((px, FY + 4.7, 8.0), (1.05, 1.05, 0.4), trim)
    B.box((-1.0, FY + 4.7, 8.45), (9.6, 0.6, 0.6), trim)
    _roof(roof, (-1.0, FY + 2.85, 9.35), (10.6, 6.6, 0.45), 0, math.radians(-14))
    for a, b in ((-5.2, -2.9),):
        B.box(((a + b) / 2, FY + 4.7, 3.3), (b - a, 0.25, 0.25), trim)
        for k in range(4):
            B.box((a + 0.45 + k * 0.6, FY + 4.7, 2.0), (0.2, 0.2, 2.5), trim)
    B.box((0, FY + 0.12, 4.4), (4.8, 0.4, 7.9), trim)
    B.box((0, FY + 0.3, 4.2), (3.7, 0.3, 7.0), door)
    for i in (-1, 1):
        for z, h in ((2.5, 2.7), (5.0, 1.4)):
            B.box((i * 0.86, FY + 0.47, z), (1.3, 0.08, h), door2)
    B.box((0, FY + 0.47, 6.75), (2.8, 0.08, 1.2), glass); B.box((0, FY + 0.52, 6.75), (0.14, 0.08, 1.2), door)
    B.sphere((1.45, FY + 0.65, 3.9), 0.2, brass, seg=12, rings=8)
    for s in (-1, 1):
        B.box((s * 3.0, FY + 0.35, 6.0), (0.5, 0.5, 0.2), iron); B.box((s * 3.0, FY + 0.45, 5.5), (0.42, 0.42, 0.85), lamp); B.box((s * 3.0, FY + 0.45, 5.0), (0.55, 0.55, 0.14), iron)
    B.box((0, FY + 2.0, 0.76), (3.0, 1.7, 0.1), red)
    B.box((-4.0, FY + 1.6, 1.8), (2.6, 1.5, 0.22), shut); B.box((-4.0, FY + 0.9, 2.8), (2.6, 0.2, 1.6), shut)
    for s in (-1, 1):
        B.box((-4.0 + s * 1.15, FY + 1.6, 1.2), (0.2, 1.4, 1.1), shut2)
    for x, y, zz in ((-2.6, -9.6, 0.0), (2.6, -9.6, 0.0)):                      # flower pots by the step
        B.cone((x, y, zz), 0.6, 0.85, 1.2, mat("th_pot", "#e0793c", 0.8), sides=16)
        for k in range(7):
            a = k * 0.9
            B.sphere((x + math.cos(a) * 0.45, y + math.sin(a) * 0.45, 1.45 + 0.1 * (k % 3)), 0.34, leaf, seg=8, rings=6)
            B.sphere((x + math.cos(a) * 0.55, y + math.sin(a) * 0.55, 1.85 + 0.12 * (k % 2)), 0.24, fl[k % 4], seg=8, rings=6)
    # ---- front yard: hedges with flowers, a ball
    for k in range(7):
        B.sphere((4.8 + k * 1.8, by + 1.7, 0.9), 1.25, leaf, seg=12, rings=8, scale=(1.1, 0.9, 0.95))
        B.sphere((4.8 + k * 1.8 + 0.3, by + 2.75, 1.2 + 0.25 * (k % 2)), 0.22, fl[k % 4], seg=8, rings=6)
    for k in range(5):
        B.sphere((-14.4 + k * 1.8, FY + 1.7, 0.9), 1.2, leaf, seg=12, rings=8, scale=(1.1, 0.9, 0.95))
        B.sphere((-14.1 + k * 1.8, FY + 2.7, 1.2 + 0.25 * (k % 2)), 0.22, fl[(k + 2) % 4], seg=8, rings=6)
    B.sphere((6.6, -7.2, 0.75), 0.75, red, seg=18, rings=12); B.sphere((6.6, -7.2, 0.75), 0.765, fl[2], seg=18, rings=12, scale=(1.0, 1.0, 0.22))
    B.build()
    if night:
        point((0, FY + 6.5, 6.5), "#ffc27a", 520.0, 0.8); point((bx, by + 4.5, 5.0), "#ffc27a", 260.0, 1.0)
        point((-10, FY + 5, 13), "#ffc27a", 260.0, 1.0)


def build(rng, lk):
    night = bool(lk.get("night"))
    plain_house, plain_tree = QS.house, QS.tree

    def house(B, M, x, y0, face, *a, **k):
        if x == 0 and face == 1:
            return big_house(night)
        return plain_house(B, M, x, y0, face, *a, **k)
    QS.house = house
    plain_grass = S.grass_mat
    S.grass_mat = lambda name="grass": _noise_mat(name, "#4f9a35", "#72bb45", scale=46.0, rough=0.95, speck="#3c7f2c", speck_scale=420.0, bump=0.7, detail=8)
    QS.tree = lambda B, M, r, x, y, s=1.0: None if (y == 36.5 and abs(x) < 1) else plain_tree(B, M, r, x, y, s)   # camera spot
    try:
        QS.build(rng, lk)
    finally:
        QS.house, QS.tree, S.grass_mat = plain_house, plain_tree, plain_grass
