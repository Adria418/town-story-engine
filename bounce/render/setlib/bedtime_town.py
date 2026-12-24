"""bedtime_town: the Giant Babysitter's town (BEDTIME, 2026-12-24, saved set; metadata in bedtime_town.json).
Same realistic-texture style as quiet_street (it borrows its houses, trees, lamps and materials) and the bright
dusk/night looks.

Layout (camera from +y): a cobblestone town square around the origin where people stand (y -8..20). Behind it
the CLOCK TOWER (x 0, y -40), its four clocks stuck at 7:59, a bell in the belfry. Left of the tower the BAKERY
(x -34, striped awning, bread in the window, a giant pretzel sign); right of it the white CHURCH with its steeple
and bell (x 36). Far left the TOWN HALL (x -78, columns, flag, the mayor's megaphone podium on the steps). Main
Street runs along x in front of the square (y 26..40) with houses on both sides farther out, and a row of houses
across the street (y 56) for reverse shots. Laundry lines of pajamas and baby blankets, bunting, a "BED BY 8" sign,
a notice board, benches, flower boxes, a fountain, milk bottles, a cat. Far behind (y -230) THE HILL where she
stands watch: a path up, a giant empty rocking chair (she never sits) and a giant basket of blankets.
Stand the babysitter at (0, -230, 0) scale 6 on the hill, or in town for the rampage.
"""
import importlib.util
import math
import os

import bpy

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane, point

_spec = importlib.util.spec_from_file_location("qs_mats_bt", os.path.join(os.path.dirname(__file__), "quiet_street.py"))
QS = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(QS)

HILL = (0.0, -230.0)
HILL_TOP = 34.0


def _txt(body, loc, size, color, emit=0.0, rot_z=180):
    return K.text(body, loc, size, color, rot=(math.radians(90), 0, math.radians(rot_z)), emit=emit)


def clock_tower(B, M, x, y, night, lights):
    w, h = 12.0, 44.0
    B["brick"].box((x, y, h / 2), (w, w, h), M["brick"])
    for z in (12.0, 26.0, h - 0.5):                                                           # stone bands
        B["stone"].box((x, y, z), (w + 0.8, w + 0.8, 1.0), M["stone"])
    B["stone"].box((x, y, 0.8), (w + 1.6, w + 1.6, 1.6), M["stone"])
    # belfry: four corner posts, the bell inside, a pointed roof with a weather vane
    for cx in (-1, 1):
        for cy in (-1, 1):
            B["stone"].box((x + cx * (w / 2 - 0.9), y + cy * (w / 2 - 0.9), h + 4.5), (1.8, 1.8, 9.0), M["stone"])
    B["stone"].box((x, y, h + 9.3), (w + 1.0, w + 1.0, 1.0), M["stone"])
    B["brass"].cone((x, y, h + 2.2), 3.2, 1.4, 4.6, M["bell"], sides=16)
    B["brass"].sphere((x, y, h + 6.9), 1.0, M["bell"])
    B["roof"].cone((x, y, h + 9.8), w * 0.78, 0.0, 15.0, M["roof_tower"], sides=4, rot=math.pi / 4)
    B["iron"].box((x, y, h + 26.0), (0.25, 0.25, 3.0), M["iron"])
    B["iron"].box((x + 0.8, y, h + 26.8), (2.4, 0.12, 0.9), M["iron"])                    # vane
    # four clocks at 7:59 (hour hand nearly on 8, minute hand nearly on 12)
    zc = 33.0
    for (nx, ny) in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        cx, cy = x + nx * (w / 2 + 0.25), y + ny * (w / 2 + 0.25)
        yaw = math.degrees(math.atan2(nx, ny))
        face = S.box("clock_face", (cx, cy, zc), (8.4 if ny else 0.5, 0.5 if ny else 8.4, 8.4), M["clock"], bevel=0.0)
        rim = S.box("clock_rim", (cx - nx * 0.1, cy - ny * 0.1, zc), (9.4 if ny else 0.4, 0.4 if ny else 9.4, 9.4),
                    M["stone"], bevel=0.2)
        for t in range(12):                                                                  # hour marks
            a = math.radians(t * 30)
            r = 3.4
            dx, dz = math.sin(a) * r, math.cos(a) * r
            if ny:
                B["iron"].box((cx + dx * ny, cy + ny * 0.3, zc + dz), (0.35, 0.2, 0.9 if t % 3 == 0 else 0.5), M["iron"])
            else:
                B["iron"].box((cx + nx * 0.3, cy - dx * nx, zc + dz), (0.2, 0.35, 0.9 if t % 3 == 0 else 0.5), M["iron"])
        for (ang, ln, wd) in ((239.5, 2.2, 0.45), (354.0, 3.3, 0.3)):                         # hands (deg clockwise)
            a = math.radians(ang)
            dx, dz = math.sin(a) * ln / 2, math.cos(a) * ln / 2
            hand = S.box("clock_hand", (0, 0, 0), (wd, 0.15, ln), M["iron"], bevel=0.0)
            if ny:                                       # seen from outside: clockwise runs toward -x on the +y face
                hand.location = (cx - dx * ny, cy + ny * 0.45, zc + dz)
                hand.rotation_euler = (0, -a * ny, 0)
            else:
                hand.location = (cx + nx * 0.45, cy + dx * nx, zc + dz)
                hand.rotation_euler = (0, a * nx, math.radians(90))
        if night:
            lights.append(point((cx + nx * 4, cy + ny * 4, zc), "#fff1c4", 900.0, 3.0))
    # a door and two tall windows on the front
    B["door"].box((x, y + w / 2 + 0.1, 4.0), (4.0, 0.5, 8.0), M["door"])
    for z in (17.0, 22.0):
        B["glass"].box((x, y + w / 2 + 0.1, z), (2.2, 0.4, 3.4), M["glass_on"] if night else M["glass_off"])


def bakery(B, M, x, y0, night, lights):
    w, d, h = 22.0, 14.0, 13.0
    B["walls"].box((x, y0 - d / 2, h / 2), (w, d, h), M["sid_cream"])
    B["roof"].box((x, y0 - d / 2, h + 0.6), (w + 1.0, d + 1.0, 1.2), M["trim"])               # flat roof + parapet
    B["walls"].box((x, y0 + 0.3, h + 2.0), (w, 0.6, 2.6), M["sid_cream"])
    # big shop window with loaves, a door, the striped awning, the sign and the giant pretzel
    B["trim"].box((x - 4.0, y0 + 0.15, 4.4), (11.0, 0.4, 6.0), M["trim"])
    B["glass"].box((x - 4.0, y0 + 0.3, 4.4), (10.0, 0.3, 5.0), M["glass_on"] if night else M["glass_shop"])
    for k in range(3):                                                                          # shelves of bread
        B["wood"].box((x - 4.0, y0 + 0.9, 2.4 + k * 1.6), (9.4, 1.4, 0.2), M["wood"])
        for j in range(6):
            B["bread"].sphere((x - 8.0 + j * 1.6, y0 + 0.9, 2.85 + k * 1.6), 0.6, M["bread"], scale=(1.3, 0.8, 0.6))
    B["door"].box((x + 6.0, y0 + 0.2, 3.3), (3.4, 0.4, 6.6), M["door_bk"])
    B["glass"].box((x + 6.0, y0 + 0.4, 4.6), (2.2, 0.2, 2.6), M["glass_on"] if night else M["glass_shop"])
    for k in range(11):                                                                         # striped awning
        col = M["aw_red"] if k % 2 == 0 else M["aw_white"]
        a = S.box("awning", (x - w / 2 + 1.0 + k * 2.0, y0 + 2.0, 8.4), (2.0, 4.2, 0.25), col, bevel=0.0)
        a.rotation_euler[0] = math.radians(-22)
        B["aw"].box((x - w / 2 + 1.0 + k * 2.0, y0 + 3.9, 7.4), (2.0, 0.2, 0.9), col)
    B["sign"].box((x, y0 + 0.5, 11.0), (12.0, 0.4, 2.6), M["sign_bg"])
    _txt("BAKERY", (x, y0 + 0.75, 11.0), 1.9, "#f8e7c0", emit=0.6 if night else 0.0)
    # giant pretzel on a bracket
    B["iron"].box((x + w / 2 + 1.0, y0 + 1.0, 10.0), (2.4, 0.2, 0.2), M["iron"])
    px, pz = x + w / 2 + 2.2, 8.4
    for t in range(28):
        a = 2 * math.pi * t / 28
        rx, rz = math.sin(a) * 1.3, math.cos(a) * 1.1 + math.sin(2 * a) * 0.3
        B["bread"].sphere((px + rx, y0 + 1.0, pz + rz), 0.36, M["bread"])
    if night:
        lights.append(point((x - 4.0, y0 + 3.0, 4.0), "#ffc37a", 1200.0, 2.0))
    # flower boxes, a bench, a bread cart
    for fx in (-8.5, 0.5):
        B["wood"].box((x + fx, y0 + 0.8, 1.6), (3.0, 1.0, 0.8), M["wood"])
        for j in range(5):
            B["flower"].sphere((x + fx - 1.2 + j * 0.6, y0 + 0.9, 2.2), 0.32, M[("fl_p", "fl_y", "fl_w")[j % 3]])


def church(B, M, x, y0, night, lights):
    w, d, h = 22.0, 30.0, 15.0
    yc = y0 - d / 2
    B["walls"].box((x, yc, h / 2), (w, d, h), M["white"])
    pitch = math.radians(40)
    rise = w / 2 * math.tan(pitch)
    slab = w / 2 / math.cos(pitch) + 1.0
    for side in (-1, 1):                                                                         # roof, ridge along y
        r = S.box("church_roof", (x + side * (w / 4 + 0.3), yc, h + rise / 2 + 0.3), (slab, d + 1.5, 0.6), M["roof_ch"],
                  bevel=0)
        r.rotation_euler[1] = side * pitch
    for yy in (y0 + 0.01, y0 - d - 0.01):
        me = bpy.data.meshes.new("cgable")
        me.from_pydata([(x - w / 2, yy, h), (x + w / 2, yy, h), (x, yy, h + rise)], [], [(0, 1, 2)])
        me.materials.append(M["white"])
        S._link(bpy.data.objects.new("cgable", me))
    # the steeple in front: tower, open belfry with a bell, spire, a weather vane on top
    sx, sy = x, y0 + 2.0
    B["walls"].box((sx, sy, 13.0), (8.0, 8.0, 26.0), M["white"])
    for cx in (-1, 1):
        for cy in (-1, 1):
            B["walls"].box((sx + cx * 3.4, sy + cy * 3.4, 29.5), (1.2, 1.2, 7.0), M["white"])
    B["brass"].cone((sx, sy, 27.0), 2.2, 1.0, 3.4, M["bell"], sides=14)
    B["roof"].box((sx, sy, 33.2), (9.0, 9.0, 0.8), M["roof_ch"])
    B["roof"].cone((sx, sy, 33.6), 5.6, 0.0, 16.0, M["roof_ch"], sides=8)
    B["iron"].box((sx, sy, 51.0), (0.2, 0.2, 2.6), M["iron"])
    B["iron"].box((sx + 0.6, sy, 51.6), (1.8, 0.1, 0.7), M["iron"])
    B["door"].box((sx, sy + 4.1, 4.5), (4.0, 0.4, 9.0), M["door"])
    B["door"].cone((sx, sy + 4.1, 9.0), 2.0, 2.0, 0.4, M["door"], sides=16, rot=0)
    # tall arched coloured windows down both sides
    cols = ("glass_r", "glass_b", "glass_y", "glass_g")
    for k in range(4):
        for side in (-1, 1):
            wy = y0 - 5.0 - k * 6.5
            B["glass"].box((x + side * (w / 2 + 0.05), wy, 7.5), (0.3, 2.6, 6.0), M[cols[(k + (side > 0)) % 4]])
            B["trim"].box((x + side * (w / 2 + 0.1), wy, 10.7), (0.4, 2.9, 0.4), M["trim"])
    B["glass"].sphere((sx, sy + 4.15, 19.0), 1.8, M["glass_b"], scale=(1, 0.1, 1))                  # round window
    if night:
        lights.append(point((x, y0 + 6, 8), "#ffd6a0", 900.0, 3.0))


def town_hall(B, M, x, y0, night, lights):
    w, d, h = 28.0, 18.0, 16.0
    B["walls"].box((x, y0 - d / 2, h / 2), (w, d, h), M["stone_wall"])
    B["stone"].box((x, y0 + 3.4, h + 0.6), (w * 0.7, 8.0, 1.2), M["stone"])                         # portico roof
    me = bpy.data.meshes.new("pediment")
    yy = y0 + 7.4
    me.from_pydata([(x - w * 0.35, yy, h + 1.2), (x + w * 0.35, yy, h + 1.2), (x, yy, h + 6.0)], [], [(0, 1, 2)])
    me.materials.append(M["stone"])
    S._link(bpy.data.objects.new("pediment", me))
    for k in range(6):                                                                               # columns
        B["stone"].cone((x - w * 0.3 + k * w * 0.12, y0 + 6.5, 1.5), 0.9, 0.75, h - 1.5, M["stone"], sides=12)
    for k in range(3):                                                                               # steps
        B["stone"].box((x, y0 + 7.5 + k * 1.2, 1.2 - k * 0.4), (w * 0.75, 1.3, 2.4 - k * 0.8), M["stone"])
    B["door"].box((x, y0 + 0.2, 4.5), (4.4, 0.4, 9.0), M["door"])
    for wx in (-9.0, -5.0, 5.0, 9.0):
        for z in (5.0, 12.0):
            B["glass"].box((x + wx, y0 + 0.2, z), (2.4, 0.3, 4.0), M["glass_on"] if night else M["glass_off"])
    B["sign"].box((x, y0 + 7.6, h - 1.6), (14.0, 0.3, 1.8), M["stone"])
    _txt("TOWN HALL", (x, y0 + 7.8, h - 1.6), 1.3, "#3d3a36")
    B["iron"].box((x + w / 2 - 2, y0 + 9.0, 11.0), (0.25, 0.25, 22.0), M["iron"])                  # flag
    B["flag"].box((x + w / 2 - 2 + 2.2, y0 + 9.0, 20.2), (4.2, 0.1, 2.6), M["flag_pj"])
    # the mayor's podium + megaphone on the steps (the Friday bedtime story)
    B["wood"].box((x - 6.0, y0 + 10.6, 3.6), (2.0, 1.4, 2.6), M["wood"])
    B["brass"].cone((x - 6.0, y0 + 10.6, 5.0), 0.25, 1.0, 2.0, M["bell"], sides=14)
    B["book"].box((x - 6.0, y0 + 10.4, 5.0), (1.4, 1.0, 0.25), M["book"])


def laundry_line(B, M, rng, x0, x1, y, z):
    n = int(abs(x1 - x0) / 2.6)
    B["iron"].box(((x0 + x1) / 2, y, z), (abs(x1 - x0), 0.06, 0.06), M["iron"])
    for xx in (x0, x1):
        B["wood"].box((xx, y, z / 2), (0.4, 0.4, z), M["wood"])
    for k in range(n):
        xx = min(x0, x1) + 1.3 + k * 2.6
        kind = rng.randrange(4)
        col = M[rng.choice(("pj_blue", "pj_pink", "pj_yellow", "pj_green", "blanket"))]
        if kind == 0:                                                      # pajama top
            B["cloth"].box((xx, y, z - 1.0), (1.6, 0.08, 1.8), col)
            B["cloth"].box((xx - 1.0, y, z - 0.6), (0.5, 0.08, 1.0), col)
            B["cloth"].box((xx + 1.0, y, z - 0.6), (0.5, 0.08, 1.0), col)
        elif kind == 1:                                                    # pajama pants
            B["cloth"].box((xx - 0.4, y, z - 1.3), (0.7, 0.08, 2.4), col)
            B["cloth"].box((xx + 0.4, y, z - 1.3), (0.7, 0.08, 2.4), col)
        elif kind == 2:                                                    # baby blanket
            B["cloth"].box((xx, y, z - 1.1), (2.0, 0.08, 2.0), col)
        else:                                                              # nightcap
            B["cloth"].cone((xx, y, z - 1.4), 0.5, 0.0, 1.3, col, sides=8)
        B["iron"].box((xx - 0.6, y, z + 0.1), (0.12, 0.2, 0.35), M["peg"])


def build(rng, lk):
    night = bool(lk.get("night")) or lk.get("name") in ("night", "real_night")
    dusk = "dusk" in str(lk.get("name", ""))
    M = dict(
        found=_noise_mat("bt_found", "#8d8a86", "#a9a6a1", scale=220, rough=0.95, bump=0.6, detail=8),
        gutter=mat("bt_gutter", "#e9e6e0", 0.5),
        glass_on=QS.glass_mat("bt_glass_on", True, night), glass_off=QS.glass_mat("bt_glass_off", False, night),
        glass_shop=mat("bt_glass_shop", "#ffe2a8", 0.1, emit=0.4),
        shutter=mat("bt_shutter", "#2f4a5e", 0.6), shutter_dk=mat("bt_shutter_dk", "#22384a", 0.6),
        door=QS.wood_mat("bt_door", "#5e2a1c", "#7a3a26", rough=0.45), door_dk=mat("bt_door_dk", "#4a2016", 0.5),
        door2=QS.wood_mat("bt_door2", "#1f3d2c", "#2d5640", rough=0.45),
        door_bk=mat("bt_door_bk", "#2e5d73", 0.45),
        brass=mat("bt_brass", "#c9a24a", 0.25), bell=mat("bt_bell", "#c9963a", 0.25, spec=0.8),
        deck=QS.wood_mat("bt_deck", "#7a5638", "#9a7048", rough=0.75),
        wood=QS.wood_mat("bt_wood", "#7a5638", "#9a7048", rough=0.75),
        brick=S._brick_mat("bt_brick", "#9a4f3e", "#874232", "#cdbfb5", scale=2.0),
        stone=_noise_mat("bt_stone", "#cfc8bb", "#e6dfd2", scale=160, rough=0.9, bump=0.5, detail=7),
        stone_wall=_noise_mat("bt_stone_wall", "#d8d0c2", "#ebe4d8", scale=120, rough=0.9, bump=0.4, detail=7),
        white=_noise_mat("bt_white", "#eeeae2", "#faf8f3", scale=140, rough=0.85, bump=0.3, detail=6),
        sid_cream=QS.siding_mat("bt_sid_cream", "#f1dfc0", "#a8977a"),
        roof_tower=QS.shingle_mat("bt_roof_tower", "#2d5a6b", "#3a6f82"),
        roof_ch=QS.shingle_mat("bt_roof_ch", "#5a3a4a", "#6d4859"),
        clock=mat("bt_clock", "#fbf6e6", 0.4, emit=1.5 if night else 0.15),
        bark=QS.wood_mat("bt_bark", "#3a2b22", "#5a4535", scale=3.0, rough=0.95),
        leaf0=_noise_mat("bt_leaf0", "#2c5a24", "#4f8a34", scale=260, rough=0.8, speck="#1d3a18", bump=0.9, detail=8),
        leaf1=_noise_mat("bt_leaf1", "#3a6a2a", "#6aa242", scale=260, rough=0.8, speck="#24461c", bump=0.9, detail=8),
        leaf2=_noise_mat("bt_leaf2", "#2a4f2a", "#4f7e3c", scale=260, rough=0.8, speck="#18331a", bump=0.9, detail=8),
        fl_w=mat("bt_fl_w", "#f4f1ea", 0.6), fl_p=mat("bt_fl_p", "#e37aaa", 0.6), fl_y=mat("bt_fl_y", "#f2c94c", 0.6),
        iron=mat("bt_iron", "#22252b", 0.4),
        lamp_on=emit_mat("bt_lamp_on", "#ffd79a", 12.0), lamp_off=mat("bt_lamp_off", "#e8e4d8", 0.3),
        fence=mat("bt_fence", "#ecebe6", 0.7), mailbox=mat("bt_mailbox", "#3a3f46", 0.35), flag=mat("bt_flagr", "#c8352b", 0.5),
        mulch=_noise_mat("bt_mulch", "#3e2a1e", "#5e3f2a", scale=300, rough=0.98, bump=0.8, detail=8),
        trim=mat("bt_trim", "#f1efe9", 0.55),
        bread=_noise_mat("bt_bread", "#b8742e", "#dc9a4c", scale=200, rough=0.7, bump=0.5, detail=6),
        aw_red=mat("bt_aw_red", "#d9443a", 0.7), aw_white=mat("bt_aw_white", "#f7f3ea", 0.7),
        sign_bg=mat("bt_sign_bg", "#6b2f2a", 0.5),
        glass_r=emit_mat("bt_glass_r", "#e0554f", 2.5 if night else 0.8),
        glass_b=emit_mat("bt_glass_b", "#4f8fe0", 2.5 if night else 0.8),
        glass_y=emit_mat("bt_glass_y", "#f2c94c", 2.5 if night else 0.8),
        glass_g=emit_mat("bt_glass_g", "#5fc46e", 2.5 if night else 0.8),
        flag_pj=mat("bt_flag_pj", "#7fb2e0", 0.7), book=mat("bt_book", "#3a6ea5", 0.6),
        pj_blue=mat("bt_pj_blue", "#8ec5ff", 0.9), pj_pink=mat("bt_pj_pink", "#ffaed0", 0.9),
        pj_yellow=mat("bt_pj_yellow", "#ffe28a", 0.9), pj_green=mat("bt_pj_green", "#b6ec9c", 0.9),
        blanket=mat("bt_blanket", "#d7aefb", 0.95), peg=mat("bt_peg", "#c9a26a", 0.6),
        cobble=_noise_mat("bt_cobble", "#8f8a84", "#b8b1a8", scale=24, rough=0.9, speck="#5e5a55", bump=1.2, detail=4),
        water=mat("bt_water", "#6fb6d9", 0.05, spec=0.9), bunt_r=mat("bt_bunt_r", "#ff6b6b", 0.7),
        bunt_y=mat("bt_bunt_y", "#ffd93d", 0.7), bunt_b=mat("bt_bunt_b", "#6bcBff", 0.7), bunt_p=mat("bt_bunt_p", "#d7aefb", 0.7),
        paper=mat("bt_paper", "#fbf6e6", 0.8), board=mat("bt_board", "#a9774a", 0.8), milk=mat("bt_milk", "#f8f8f5", 0.2),
        cat=mat("bt_cat", "#f29a3b", 0.8), chair=QS.wood_mat("bt_chair", "#8a5a34", "#a8703f", rough=0.7),
        basket=QS.wood_mat("bt_basket", "#b78b4f", "#d2a866", scale=6.0, rough=0.9),
        hill=_noise_mat("bt_hill", "#3f7a3a", "#5d9a48", scale=50, rough=0.95, bump=0.3),
        path=_noise_mat("bt_path", "#b49a74", "#cdb48c", scale=80, rough=0.95, bump=0.4),
    )
    sid = [QS.siding_mat("bt_sid_a", "#d9d2c3", "#8f887a"), QS.siding_mat("bt_sid_b", "#9bb0bf", "#5f6f7c"),
           QS.siding_mat("bt_sid_c", "#e8c4a6", "#9a7f66"), QS.siding_mat("bt_sid_d", "#b9c4ad", "#79846c"),
           QS.siding_mat("bt_sid_e", "#c9b6dd", "#8a7a9c")]
    roofs = [QS.shingle_mat("bt_roof_a", "#3b3a3f", "#4a484d"), QS.shingle_mat("bt_roof_b", "#4a3530", "#5a413a"),
             QS.shingle_mat("bt_roof_c", "#2f3538", "#3c4347")]
    keys = ("found", "glass_on", "glass_off", "shutter", "door", "brass", "deck", "brick", "bark", "leaf", "flower",
            "iron", "lamp", "fence", "mulch", "ground", "stone", "roof", "walls", "glass", "wood", "bread", "aw",
            "sign", "trim", "flag", "book", "cloth", "misc")
    B = {k: Batch("bt_" + k) for k in keys}
    for m in sid + [M["trim"]]:
        B[m] = Batch("bt_hwalls")
    lights = []
    # ---- ground: lawn everywhere, the cobblestone square, Main Street, sidewalks
    plane("bt_lawn", -800, -800, 800, 800, 0.0, S.grass_mat("bt_lawn"))
    G = B["ground"]
    G.box((0, -6.0, 0.06), (150.0, 40.0, 0.12), M["cobble"])                                 # the square
    walk = S.concrete_mat("bt_walk", "#c9c3b8")
    G.box((0, 22.0, 0.08), (800, 8.0, 0.16), walk)                                            # sidewalk
    G.box((0, 26.3, 0.22), (800, 0.6, 0.44), M["found"])
    G.box((0, 33.0, 0.03), (800, 13.0, 0.06), S.asphalt_mat("bt_asphalt"))                    # Main Street
    for k in range(-50, 51):
        G.box((k * 8.0, 33.0, 0.07), (4.0, 0.25, 0.02), mat("bt_yline", "#f2f0e8", 0.6))
    G.box((0, 39.7, 0.22), (800, 0.6, 0.44), M["found"])
    G.box((0, 43.0, 0.08), (800, 6.0, 0.16), walk)
    # ---- the buildings around the square
    clock_tower(B, M, 0.0, -40.0, night, lights)
    bakery(B, M, -36.0, -18.0, night, lights)
    church(B, M, 38.0, -20.0, night, lights)
    town_hall(B, M, -80.0, -22.0, night, lights)
    # ---- houses farther along Main Street, and across the street
    for k in range(-6, 7):
        x = k * 34.0
        if abs(x) > 95:
            QS.house(B, M, x, -14.0, 1, 24.0, 18.0, 12.5, sid[(k + 6) % 5], roofs[(k + 7) % 3], M["trim"],
                     porch=(k % 3 == 0), glow=night)
            QS.picket_fence(B, M, x - 16.0, x + 16.0, 14.0, gap=(x - 2.2, x + 2.2))
        QS.house(B, M, x + 12.0, 56.0, -1, 24.0, 18.0, 12.5, sid[(k + 8) % 5], roofs[(k + 5) % 3], M["trim"],
                 porch=(k % 2 == 0), glow=night)
        QS.streetlight(B, M, x + 9.0, 26.6, 1, night, lights)
        QS.tree(B, M, rng, x - 5.0, 52.0, rng.uniform(0.9, 1.2))
        # milk bottles on the doorsteps across the street
        for j in range(2):
            B["misc"].cone((x + 13.0 + j * 0.6, 54.5, 0.2), 0.22, 0.15, 0.8, M["milk"], sides=8)
    # ---- life on the square: fountain, benches, a BED BY 8 sign, notice board, bunting, laundry, trees, lamps, cat
    fx, fy = -18.0, 8.0
    B["stone"].cone((fx, fy, 0), 5.0, 5.0, 1.3, M["stone"], sides=20)
    B["ground"].cone((fx, fy, 1.25), 4.5, 4.5, 0.1, M["water"], sides=20)
    B["stone"].cone((fx, fy, 1.3), 0.8, 0.6, 3.2, M["stone"], sides=12)
    B["stone"].cone((fx, fy, 4.5), 2.2, 2.2, 0.5, M["stone"], sides=16)
    B["stone"].sphere((fx, fy, 5.5), 0.7, M["stone"])
    for (bx, by, yaw) in ((16.0, 10.0, 0.0), (24.0, 2.0, 90.0), (-30.0, 0.0, 90.0)):
        B["wood"].box((bx, by, 1.6), (5.0 if yaw == 0 else 1.6, 1.6 if yaw == 0 else 5.0, 0.3), M["wood"])
        B["wood"].box((bx, by - (0.7 if yaw == 0 else 0), 2.6) if yaw == 0 else (bx + 0.7, by, 2.6),
                      (5.0 if yaw == 0 else 0.25, 0.25 if yaw == 0 else 5.0, 1.6), M["wood"])
        for sx in (-1, 1):
            B["iron"].box((bx + (sx * 2.2 if yaw == 0 else 0), by + (0 if yaw == 0 else sx * 2.2), 0.8), (0.3, 0.3, 1.6),
                          M["iron"])
    B["misc"].sphere((16.8, 10.0, 2.25), 0.6, M["cat"], scale=(1.3, 0.8, 0.7))                 # a sleeping cat
    B["misc"].sphere((15.7, 10.1, 2.3), 0.38, M["cat"])
    B["iron"].box((10.0, -4.0, 2.5), (0.3, 0.3, 5.0), M["iron"])                              # BED BY 8 sign
    B["sign"].box((10.0, -3.8, 5.6), (6.0, 0.3, 2.2), M["paper"])
    _txt("BED BY 8", (10.0, -3.6, 5.6), 1.1, "#3a2d6b")
    B["wood"].box((-10.0, -6.0, 3.2), (5.0, 0.4, 3.6), M["board"])                           # notice board
    for k in range(5):
        B["misc"].box((-11.8 + k * 0.9, -5.75, 3.0 + (k % 2) * 0.8), (0.7, 0.05, 0.9), M["paper"])
    for sx in (-1, 1):
        B["wood"].box((-10.0 + sx * 2.3, -6.0, 1.6), (0.3, 0.3, 3.2), M["wood"])
    for (x0, x1, yb, zb) in ((-24.0, 26.0, -9.0, 11.0), (-60.0, -26.0, -9.0, 12.0)):        # bunting
        n = int((x1 - x0) / 1.6)
        B["iron"].box(((x0 + x1) / 2, yb, zb), (x1 - x0, 0.05, 0.05), M["iron"])
        for k in range(n):
            col = M[("bunt_r", "bunt_y", "bunt_b", "bunt_p")[k % 4]]
            sag = 1.2 * math.sin(math.pi * k / max(1, n - 1))
            B["cloth"].cone((x0 + 0.8 + k * 1.6, yb, zb - sag - 1.0), 0.0, 0.6, 0.9, col, sides=3)
    laundry_line(B, M, rng, -60.0, -50.0, -8.0, 7.5)
    laundry_line(B, M, rng, 52.0, 66.0, -6.0, 7.5)
    laundry_line(B, M, rng, 98.0, 118.0, 8.0, 7.0)
    for (lx, ly) in ((-22.0, 18.0), (22.0, 18.0), (-50.0, 18.0), (50.0, 18.0)):
        QS.streetlight(B, M, lx, ly, -1, night, lights)
    for (tx, ty) in ((-58.0, -2.0), (60.0, 4.0), (-104.0, 30.0)):
        QS.tree(B, M, rng, tx, ty, rng.uniform(1.0, 1.3))
    for (bx, by) in ((-26.0, -15.0), (26.0, -15.0), (-50.0, -15.0), (56.0, -18.0)):
        QS.bush(B, M, rng, bx, by, 1.0)
    # ---- THE HILL far behind the tower: a big round hill, a path, her giant empty rocking chair and blanket basket
    hx, hy = HILL
    Hh = Batch("bt_hill")
    Hh.sphere((hx, hy, -60.0), 120.0, M["hill"], seg=24, rings=12, scale=(1.6, 1.0, 0.78), jitter=rng)
    Hh.build(shadows=False)
    for k in range(30):                                                                       # winding path up
        t = k / 29.0
        px = hx + math.sin(t * 5.0) * 26.0 * (1 - t)
        py = -60.0 + (hy + 20 - (-60.0)) * t
        pz = max(0.2, max(0.0, 1 - ((py - hy) / 120.0) ** 2 - ((px - hx) / 192.0) ** 2) ** 0.5 * 93.6 - 60.0 + 0.4)
        B["ground"].box((px, py, pz), (6.0, 7.0, 0.4), M["path"])
    top = HILL_TOP
    cx, cy = hx + 45.0, hy + 8.0                                                              # rocking chair
    s = 6.0
    for sx in (-1, 1):
        B["misc"].box((cx + sx * 2.0 * s, cy, top + 0.4 * s), (0.4 * s, 4.6 * s, 0.35 * s), M["chair"])  # rockers
        for yy in (-1.5, 1.5):
            B["misc"].box((cx + sx * 1.8 * s, cy + yy * s, top + 1.4 * s), (0.35 * s, 0.35 * s, 2.2 * s), M["chair"])
        B["misc"].box((cx + sx * 1.8 * s, cy - 1.5 * s, top + 3.6 * s), (0.35 * s, 0.35 * s, 2.6 * s), M["chair"])
    B["misc"].box((cx, cy, top + 2.5 * s), (4.0 * s, 3.6 * s, 0.4 * s), M["chair"])
    B["misc"].box((cx, cy - 1.6 * s, top + 4.4 * s), (3.6 * s, 0.3 * s, 2.4 * s), M["chair"])
    B["misc"].box((cx, cy - 0.1 * s, top + 2.8 * s), (3.4 * s, 3.0 * s, 0.4 * s), M["blanket"])  # a folded cushion
    bx, by = hx - 40.0, hy + 14.0                                                             # blanket basket
    B["misc"].cone((bx, by, top - 2.0), 14.0, 16.0, 14.0, M["basket"], sides=18)
    cols = ("pj_blue", "pj_pink", "pj_yellow", "pj_green", "blanket")
    for k in range(7):
        B["cloth"].box((bx + rng.uniform(-6, 6), by + rng.uniform(-6, 6), top + 12.5 + k * 0.9), (18.0, 14.0, 1.6),
                       M[cols[k % 5]], yaw=rng.uniform(-30, 30))
    # ---- far: pines and rolling hills so no background is empty
    for i in range(170):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(110, 360)
        x, y = math.cos(a) * r, math.sin(a) * r * 0.8 + 10
        if -70 < y < 80 and abs(x) < 240:
            continue
        if math.hypot((x - hx) / 1.6, y - hy) < 125:
            continue
        sc = rng.uniform(1.6, 2.6)
        B["leaf"].cone((x, y, 0), 3.6 * sc, 0.0, 15 * sc, M["leaf2"], sides=8)
        B["bark"].cone((x, y, 0), 0.5 * sc, 0.4 * sc, 2.5 * sc, M["bark"], sides=6)
    Hf = Batch("bt_hills")
    for i in range(12):
        for yy in (-420, 420):
            Hf.sphere((-480 + i * 88, yy + (i % 2) * 30, -10), 74 + (i % 3) * 12, M["hill"], seg=16, rings=8,
                      scale=(1.4, 1.0, 0.45 + 0.1 * (i % 2)), jitter=rng)
    Hf.build(shadows=False)
    for k, b in B.items():
        b.build()
    if night:
        S.ground_fog("bt_fog", lk, "#5a6b86", strength=1.0,
                     layers=((0.4, 0.22, 0.05), (1.4, 0.18, 0.04), (3.0, 0.12, 0.03)))
        point((0, 20, 40), "#9fb4ff", 5000.0, 10.0)                                       # moonlight
        for (lx, ly) in ((-36.0, -8.0), (38.0, -8.0), (0.0, -26.0), (-80.0, -6.0), (0.0, 30.0)):
            point((lx, ly, 6.0), "#ffc988", 2500.0, 3.0)                                  # warm glow from windows
    elif dusk:
        S.ground_fog("bt_fog", lk, "#c79aa6", strength=0.5, layers=((0.5, 0.14, 0.05), (2.0, 0.08, 0.035)))
