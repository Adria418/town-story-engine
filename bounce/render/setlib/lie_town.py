"""lie_town: the town of EVERY LIE COMES TRUE (2026-12-30; metadata in lie_town.json), on quiet_street's street.
  x 0    north: Milo's two-story house (front y -16, Dad's hole in the roof at (-7, -21, 23)); south: the TOWN HALL (steps y 34..39, front y 41,
         faces the house) with BUILDER BROTHERS PIZZA (x 27) and the POST OFFICE (x -27) beside it. The street y 6..26 between them is the square.
  x 76   north, downtown: BAKERY (x 57), TOWN BANK (x 76, columns, steps), BIKES & TOYS (x 95), fronts at y -13, a wide pavement in front
Shops have real openings with goods inside. Looks: real_day, lo_dusk, lo_night."""
import importlib.util
import math
import os
import random

import bpy

import sets as S
from sets import Batch, mat, emit_mat, _noise_mat


def _load(n, f):
    sp = importlib.util.spec_from_file_location(n, os.path.join(os.path.dirname(__file__), f))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


TS = _load("ts_base_lc", "two_story_house.py")
SR = _load("sr_base_lc", "sus_rooms.py")
QS = TS.QS


def point(*a, **k):
    ob = S.point(*a, **k)
    ob.data.use_shadow = False
    return ob


def mats(night):
    return dict(trim=mat("lc_trim", "#fbf5e6", .55), stone=_noise_mat("lc_stone", "#a8a297", "#c2bcb0", scale=80, rough=.95, bump=.4), dark=mat("lc_dark", "#2b2a30", .5), wood=mat("lc_wood", "#6b4527", .6),
                gold=mat("lc_gold", "#e0aa3e", .22, spec=.8), iron=mat("lc_iron", "#22252b", .4), white=mat("lc_white", "#fffaf0", .6), red=mat("lc_red", "#d9332b", .5), blue=mat("lc_blue", "#2f6fe0", .5), yellow=mat("lc_yel", "#ffd23c", .5),
                green=mat("lc_grn", "#35a852", .5), pink=mat("lc_pnk", "#ff8fc4", .5), bread=mat("lc_bread", "#d9923f", .7), glass=mat("lc_win", "#8fd0ea", .08, spec=.8) if not night else emit_mat("lc_win_on", "#ffd07a", 2.0),
                inside=emit_mat("lc_inside", "#ffe2a8", .75 if not night else 1.5), leaf=_noise_mat("th_leaf", "#357a2c", "#5fae3e", scale=200, rough=.8, bump=.8, detail=8), pot=mat("th_pot", "#e0793c", .8),
                lamp=emit_mat("lc_lamp", "#ffd79a", 7.0 if night else 2.0))


def shop(B, M, cx, w, h, f, y0, wall, sign, aw, goods, flat=True):
    """one shop, front wall at y0, facing f (+1 = +y). A real window with a lit shop behind it, a door, awning, sign, flower boxes"""
    Y = lambda d: y0 + f * d                                            # d = studs in front of the wall
    x0, x1 = cx - w / 2, cx + w / 2
    dr = (x1 - 4.6, x1 - 1.2); wa, wb, z0, z1 = x0 + 1.2, x1 - 5.6, 1.7, 7.6
    B.box(((x0 + wa) / 2, Y(-.5), h / 2), (wa - x0, 1, h), wall); B.box(((wb + dr[0]) / 2, Y(-.5), h / 2), (dr[0] - wb, 1, h), wall); B.box(((dr[1] + x1) / 2, Y(-.5), h / 2), (x1 - dr[1], 1, h), wall)
    B.box(((wa + wb) / 2, Y(-.5), z0 / 2), (wb - wa, 1, z0), wall); B.box(((wa + dr[1]) / 2, Y(-.5), (z1 + h) / 2), (dr[1] - wa, 1, h - z1), wall)
    B.box((cx, Y(-7.6), h / 2), (w, 1, h), M["stone"]); B.box((cx, Y(-4), h - .3), (w, 8, .5), M["stone"])
    for x in (x0 + .2, x1 - .2):
        B.box((x, Y(-4), h / 2), (.4, 8, h), M["stone"])
    B.box((cx, Y(-6.9), 5.0), (w - 1, .2, 9), M["inside"]); B.box((cx, Y(-3.8), .1), (w - 1, 6.6, .2), M["wood"])
    for z in (2.6, 4.4, 6.2):                                           # shelves with goods
        B.box((cx, Y(-6.2), z), (w - 1.6, 1.0, .15), M["wood"])
        for i in range(int((w - 2) / .9)):
            goods(B, M, x0 + 1.4 + i * .9, Y(-6.1), z + .08, i + int(z))
    B.box((cx - 2, Y(-3.4), 1.3), (w - 8, 1.2, 2.4), M["wood"]); B.box((cx - 2, Y(-3.4), 2.6), (w - 7.6, 1.5, .2), M["trim"])
    for i in range(int((wb - wa) / 1.1)):                               # window display
        goods(B, M, wa + .6 + i * 1.1, Y(-1.5), 1.75, i * 3 + 1)
    B.box(((wa + wb) / 2, Y(-1.6), 1.6), (wb - wa, 1.6, .25), M["trim"])
    for x in (wa, (wa + wb) / 2, wb):
        B.box((x, Y(.05), (z0 + z1) / 2), (.28, .3, z1 - z0), M["trim"])
    for z in (z0, z1):
        B.box(((wa + wb) / 2, Y(.1), z), (wb - wa + .5, .5, .3), M["trim"])
    B.box(((dr[0] + dr[1]) / 2, Y(-.3), 3.6), (dr[1] - dr[0], .25, 7.2), M["red" if sign != "lc_sign_pizza.png" else "green"]); B.box(((dr[0] + dr[1]) / 2, Y(-.12), 4.7), (2.2, .12, 3.4), M["glass"])
    B.sphere((dr[0] + .45, Y(.05), 3.3), .18, M["gold"], seg=10, rings=6)
    n = 12
    for k in range(n):                                                  # awning
        me = bpy.data.meshes.new("lc_aw"); u0, u1 = x0 + .5 + (w - 1) * k / n, x0 + .5 + (w - 1) * (k + 1) / n; z = z1 + 1.9
        me.from_pydata([(u0, Y(.1), z), (u1, Y(.1), z), (u1, Y(2.6), z - 1.4), (u0, Y(2.6), z - 1.4), (u1, Y(2.62), z - 1.95), (u0, Y(2.62), z - 1.95)], [], [(0, 1, 2, 3), (3, 2, 4, 5)])
        me.materials.append(aw if k % 2 else M["white"]); S._link(bpy.data.objects.new("lc_aw", me))
    sw = min(w - 1.6, 11.0); sh = sw * .186; zs = z1 + 3.4
    B.box((cx, Y(.2), zs), (sw + .4, .35, sh + .4), M["wood"]); SR.wall_img(sign, cx, Y(.42), zs, sw, sh, facing="-y" if f > 0 else "+y", strength=.3 if M["night"] == 0 else .8)
    for k in range(3):                                                  # upstairs windows with flower boxes and curtains
        x, z = cx + (k - 1) * w / 3.1, h - 2.9
        B.box((x, Y(.1), z), (2.9, .3, 3.3), M["trim"]); B.box((x, Y(.24), z), (2.3, .2, 2.7), M["glass"]); B.box((x, Y(.38), z), (.14, .1, 2.7), M["trim"]); B.box((x, Y(.38), z), (2.3, .1, .14), M["trim"])
        for s in (-1, 1):
            B.box((x + s * .95, Y(.36), z), (.45, .06, 2.7), M["pink" if k % 2 else "white"])
        B.box((x, Y(.6), z - 1.9), (2.9, .9, .6), M["wood"])
        for j in range(6):
            B.sphere((x - 1.2 + j * .48, Y(.7), z - 1.45), .28, M["leaf"], seg=8, rings=5); B.sphere((x - 1.1 + j * .45, Y(.9), z - 1.2 + .1 * (j % 2)), .2, M[("red", "yellow", "white", "pink")[(j + k) % 4]], seg=8, rings=5)
    B.box((cx, Y(.15), h + .2), (w + .7, 1.6, .6), M["trim"]); B.box((cx, Y(.3), h - .35), (w + .3, .8, .35), M["trim"])
    for k in range(int(w)):
        B.box((x0 + .5 + k * (w - 1) / (int(w) - 1), Y(.75), h - .15), (.35, .4, .5), M["trim"])
    B.box((x0 + 2, Y(-4), h + 1.6), (1.6, 1.6, 3), M["dark"]); B.box((x1 - 3, Y(-3), h + .9), (2.4, 2.0, 1.4), M["stone"])           # rooftop chimney and box
    B.box((cx, Y(.12), .35), (w, .4, .7), M["stone"])
    if M["night"]:
        point((cx, Y(4.0), 7.5), "#ffc27a", 380.0, 1.0)


def g_bread(B, M, x, y, z, i):
    if i % 3 == 0:
        B.sphere((x, y, z + .3), .38, M["bread"], seg=10, rings=6, scale=(1.05, .8, .75))
    elif i % 3 == 1:
        B.cone((x, y, z), .3, .36, .35, M["pink"], sides=12); B.sphere((x, y, z + .5), .34, M["white"], seg=10, rings=6); B.sphere((x, y, z + .85), .1, M["red"], seg=6, rings=4)
    else:
        B.cone((x, y, z), .42, .42, .4, M["yellow"], sides=14); B.cone((x, y, z + .4), .43, .43, .14, M["white"], sides=14)


def g_toys(B, M, x, y, z, i):
    c = M[("red", "blue", "yellow", "green", "pink")[i % 5]]
    if i % 3 == 0:
        B.sphere((x, y, z + .38), .38, c, seg=12, rings=8)
    elif i % 3 == 1:
        B.sphere((x, y, z + .35), .32, M["wood"], seg=10, rings=6); B.sphere((x, y, z + .8), .25, M["wood"], seg=10, rings=6); B.sphere((x - .2, y, z + 1.02), .1, M["wood"], seg=6, rings=4); B.sphere((x + .2, y, z + 1.02), .1, M["wood"], seg=6, rings=4)
    else:
        B.box((x, y, z + .3), (.6, .5, .6), c); B.box((x, y, z + .3), (.62, .1, .62), M["white"])


def g_pizza(B, M, x, y, z, i):
    for k in range(2 + i % 3):
        B.box((x, y, z + .1 + k * .19), (.8, .8, .17), M["white"], yaw=(k * 7 + i * 5) % 11 - 5); B.box((x, y, z + .1 + k * .19), (.5, .82, .08), M["red"], yaw=(k * 7 + i * 5) % 11 - 5)


def g_post(B, M, x, y, z, i):
    B.box((x, y, z + .3), (.7, .6, .6), M["bread"], yaw=i * 9 % 14 - 7); B.box((x, y, z + .3), (.14, .62, .62), M["trim"], yaw=i * 9 % 14 - 7)


def _disc(tex, x, y, z, r):
    """the round middle of a picture, facing +y"""
    me = bpy.data.meshes.new("lc_disc"); n = 32; a = [2 * math.pi * i / n for i in range(n)]
    me.from_pydata([(x + r * math.cos(t), y, z + r * math.sin(t)) for t in a], [], [tuple(range(n))]); uv = me.uv_layers.new(name="uv")
    for i, l in enumerate(me.loops):
        t = a[l.vertex_index]; uv.data[l.index].uv = (.5 - .145 * math.cos(t), .5 + .31 * math.sin(t))
    m = bpy.data.materials.new("lc_disc"); m.use_nodes = True; nt = m.node_tree; q = nt.nodes.new("ShaderNodeTexImage"); q.image = bpy.data.images.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "textures", tex), check_existing=True)
    nt.links.new(q.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"]); me.materials.append(m); me.polygons[0].flip()
    return bpy.data.objects.new("lc_disc", me)


def tub(B, M, x, y, s=1.0):
    B.cone((x, y, .1), .95 * s, 1.2 * s, 1.5 * s, M["pot"], sides=18)
    for k in range(12):
        a = k * .55
        B.sphere((x + math.cos(a) * .75 * s, y + math.sin(a) * .75 * s, (1.9 + .2 * (k % 3)) * s), .5 * s, M["leaf"], seg=8, rings=6); B.sphere((x + math.cos(a) * .85 * s, y + math.sin(a) * .85 * s, (2.35 + .2 * (k % 2)) * s), .25 * s, M[("red", "yellow", "white", "pink")[k % 4]], seg=8, rings=6)


def bench(B, M, x, y, yaw=0):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); P = lambda a, b: (x + a * c - b * s, y + a * s + b * c)
    B.box((*P(0, 0), 1.6), (4.4, 1.5, .25), M["wood"], yaw); B.box((*P(0, -.75), 2.7), (4.4, .2, 1.5), M["wood"], yaw)
    for q in (-1.9, 1.9):
        B.box((*P(q, 0), .8), (.25, 1.4, 1.6), M["iron"], yaw)


def lamppost(B, M, x, y):
    B.cone((x, y, 0), .55, .3, .9, M["iron"], sides=12); B.cone((x, y, .9), .17, .14, 8.6, M["iron"], sides=10); B.sphere((x, y, 10.2), .8, M["lamp"], seg=16, rings=10); B.cone((x, y, 10.75), .75, 0, .7, M["iron"], sides=12); B.cone((x, y, 9.3), .3, .6, .4, M["iron"], sides=12)
    if M["night"]:
        point((x, y, 9.0), "#ffc27a", 700.0, 1.0)


def rule_board(B, M, x, y, f=1, up=0.0):
    B.box((x, y, 4.2 + up), (4.6, .3, 5.6), M["wood"])
    for s in (-1, 1):
        B.box((x + s * 2.4, y, 3.6 + up / 2), (.4, .4, 7.2 + up), M["iron"]); B.sphere((x + s * 2.4, y, 7.4 + up), .34, M["gold"], seg=10, rings=6)
    SR.wall_img("lc_rule.png", x, y + f * .2, 4.2 + up, 4.2, 5.1, facing="-y" if f > 0 else "+y", strength=.3)


def paving(B, x0, x1, y0, y1, tag):
    pv = [_noise_mat("lc_p%d" % i, a, b, scale=60, rough=.95, bump=.45) for i, (a, b) in enumerate((("#c9b79a", "#d8c8ac"), ("#bda88a", "#ccb898"), ("#d6c6aa", "#e2d4ba")))]
    B.box(((x0 + x1) / 2, (y0 + y1) / 2, .06), (x1 - x0, y1 - y0, .12), mat("lc_grout", "#8f7f68", .95))
    nx, ny = int((x1 - x0) / 2.2), int((y1 - y0) / 2.0); sx, sy = (x1 - x0) / nx, (y1 - y0) / ny
    for i in range(nx):
        for j in range(ny):
            B.box((x0 + (i + .5) * sx, y0 + (j + .5) * sy, .1), (sx - .1, sy - .1, .14), pv[(i * 7 + j * 3 + i * j) % 3])


def bank_front(B, M, cx=76.0, y=-13.0):
    w, h = 22.0, 17.0; Y = lambda d: y + d
    wall = _noise_mat("lc_bankw", "#e6dcc6", "#f2ead8", scale=60, rough=.9, bump=.2)
    B.box((cx, Y(-5), h / 2), (w, 8, h), wall)
    for k in range(3):
        B.box((cx, Y(1.6 + (2 - k) * .9), .3 + k * .5 - .05 * 0), (14 - k * .8, 1.0 + 3.2 * (k == 2), .5), M["stone"])
    B.box((cx, Y(.8), .65), (w - 2, 3.6, 1.3), M["stone"])
    for k in range(6):
        x = cx - 9 + k * 3.6
        B.box((x, Y(1.4), 1.6), (1.7, 1.7, .6), M["trim"]); B.cone((x, Y(1.4), 1.9), .68, .56, 9.0, M["trim"], sides=20); B.box((x, Y(1.4), 11.1), (1.7, 1.7, .5), M["trim"])
        for a in range(10):
            B.box((x + .62 * math.cos(a * .628), Y(1.4) + .62 * math.sin(a * .628), 6.2), (.1, .1, 8.2), wall)
    B.box((cx, Y(.6), 12.4), (w + .4, 3.6, 2.2), M["trim"]); B.box((cx, Y(.6), 13.7), (w + 1.4, 4.4, .5), M["trim"])
    me = bpy.data.meshes.new("lc_ped"); a, b, t = cx - w / 2 - .7, cx + w / 2 + .7, 19.4
    me.from_pydata([(a, Y(2.6), 13.9), (b, Y(2.6), 13.9), (cx, Y(2.6), t), (a, Y(-9), 13.9), (b, Y(-9), 13.9), (cx, Y(-9), t)], [], [(0, 1, 2), (0, 2, 5, 3), (1, 4, 5, 2)]); me.materials.append(M["trim"]); S._link(bpy.data.objects.new("lc_ped", me))
    B.cone((cx, Y(2.6), 14.6), 0, 0, 0, M["gold"], sides=4) if 0 else None
    B.sphere((cx, Y(2.7), 16.2), 1.35, M["gold"], seg=24, rings=12, scale=(1, .2, 1)); B.sphere((cx, Y(2.85), 16.2), 1.05, M["green"], seg=24, rings=12, scale=(1, .2, 1)); S._link(_disc("lc_bill.png", cx, Y(3.16), 16.2, 1.0))
    B.box((cx, Y(2.46), 12.4), (12.4, .25, 2.4), M["wood"]); SR.wall_img("lc_sign_bank.png", cx, Y(2.62), 12.4, 12, 2.1, facing="-y", strength=.35)
    B.box((cx, Y(-.95), 5.2), (5.4, .3, 8), M["gold"])
    for s in (-1, 1):
        B.box((cx + s * 1.25, Y(-.75), 5.0), (2.3, .25, 7.4), M["wood"]); B.box((cx + s * 1.25, Y(-.6), 5.8), (1.6, .1, 4.4), M["glass"]); B.box((cx + s * .3, Y(-.5), 4.4), (.12, .25, 1.6), M["gold"])
        B.box((cx + s * 6.6, Y(-.95), 6.2), (3.4, .2, 6), M["trim"]); B.box((cx + s * 6.6, Y(-.82), 6.2), (2.8, .15, 5.4), M["glass"])
        for k in range(5):
            B.box((cx + s * 6.6 - 1.1 + k * .55, Y(-.6), 6.2), (.1, .1, 5.4), M["gold"])
        tub(B, M, cx + s * 9.4, Y(4.6)); B.box((cx + s * 3.6, Y(-.7), 7.4), (.5, .4, 1.0), M["lamp"])
    SR.wall_img("lc_believe.png", cx - 6.6, Y(-.45), 4.6, 2.6, 1.62, facing="-y", strength=.3)


def town_hall(B, M):
    """faces -y: front wall y 41, steps down to y 33, clock tower"""
    y, w, h = 41.0, 34.0, 15.0; Y = lambda d: y - d
    wall = S._brick_mat("lc_hallw", "#c9684a", "#b85a3f", "#ecdcc8", scale=1.6); roof = QS.shingle_mat("lc_hallr", "#3a6f8f", "#4a82a4")
    B.box((0, Y(-7), h / 2), (w, 14, h), wall); B.box((0, Y(-7), .8), (w + .8, 14.8, 1.6), M["stone"]); B.box((0, Y(-7), h + .3), (w + 1.4, 15.4, .8), M["trim"])
    for s in (-1, 1):
        r = S.box("lc_hr", (s * 0, Y(-7) + s * 3.9, h + 3.0), (w + 1.6, 9.4, .5), roof, bevel=0); r.rotation_euler[0] = -s * math.radians(34)
        me = bpy.data.meshes.new("lc_hg"); x = s * w / 2; me.from_pydata([(x, Y(0), h + .6), (x, Y(-14), h + .6), (x, Y(-7), h + 5.4)], [], [(0, 1, 2)]); me.materials.append(wall); S._link(bpy.data.objects.new("lc_hg", me))
    for k in range(5):                                                  # steps
        B.box((0, Y(7.4 - k * .9), .2 + k * .3), (17 - k * .3, 1.0, .4 + k * .6 * .5), M["stone"])
    B.box((0, Y(1.7), .8), (17, 3.6, 1.6), M["stone"])
    for k in range(6):                                                  # portico
        x = -7.5 + k * 3.0
        B.box((x, Y(2.6), 1.9), (1.5, 1.5, .6), M["trim"]); B.cone((x, Y(2.6), 2.2), .6, .5, 8.2, M["trim"], sides=18); B.box((x, Y(2.6), 10.6), (1.5, 1.5, .5), M["trim"])
    B.box((0, Y(1.6), 11.7), (18, 4.0, 1.8), M["trim"]); B.box((0, Y(1.6), 12.8), (19, 4.8, .5), M["trim"])
    me = bpy.data.meshes.new("lc_hp"); me.from_pydata([(-9.5, Y(4.0), 13), (9.5, Y(4.0), 13), (0, Y(4.0), 17.4), (-9.5, Y(-3), 13), (9.5, Y(-3), 13), (0, Y(-3), 17.4)], [], [(1, 0, 2), (0, 3, 5, 2), (4, 1, 2, 5)]); me.materials.append(M["trim"]); S._link(bpy.data.objects.new("lc_hp", me))
    B.box((0, Y(3.7), 11.7), (10.8, .2, 1.75), M["wood"]); SR.wall_img("lc_sign_hall.png", 0, Y(3.86), 11.7, 9.4, 1.75, facing="+y", strength=.35)
    B.sphere((0, Y(4.05), 14.7), 1.0, M["gold"], seg=20, rings=10, scale=(1, .2, 1))
    B.box((0, Y(.1), 5.6), (6.2, .4, 8.4), M["trim"])
    for s in (-1, 1):
        B.box((s * 1.4, Y(.3), 5.2), (2.6, .3, 7.4), M["blue"]); B.sphere((s * .3, Y(.5), 5.0), .17, M["gold"], seg=8, rings=6)
        for z in (3.4, 6.6):
            B.box((s * 1.4, Y(.48), z), (1.8, .1, 2.4), mat("lc_hd", "#2458a8", .5))
        for xx in (11.6,):
            for z in (5.2, 11.4):
                x = s * xx
                B.box((x, Y(.1), z), (4.8, .4, 4.6), M["trim"]); B.box((x, Y(.28), z), (4.0, .25, 3.8), M["glass"]); B.box((x, Y(.44), z), (.18, .1, 3.8), M["trim"]); B.box((x, Y(.44), z), (4.0, .1, .18), M["trim"]); B.box((x, Y(.5), z - 2.5), (5.2, .8, .3), M["trim"])
                for j in range(8):
                    B.sphere((x - 1.9 + j * .54, Y(.8), z - 2.0), .3, M["leaf"], seg=8, rings=5); B.sphere((x - 1.8 + j * .52, Y(1.05), z - 1.75), .2, M[("red", "yellow", "white")[j % 3]], seg=8, rings=5)
        B.box((s * 14.8, Y(.5), 9.6), (1.6, .12, 5.2), M["blue"]); B.box((s * 14.8, Y(.6), 9.6), (1.2, .1, .3), M["gold"]); B.sphere((s * 14.8, Y(.6), 10.6), .4, M["gold"], seg=12, rings=8, scale=(1, .3, 1))   # banners
        tub(B, M, s * 10.2, Y(5.2), 1.2); lamppost(B, M, s * 13.5, Y(8.6)); bench(B, M, s * 17.5, Y(7.6), 180)
        for k in range(6):
            B.sphere((s * (11.8 + k * 1.1), Y(1.8), 1.0), .95, M["leaf"], seg=10, rings=7)
    # clock tower
    B.box((0, Y(-4), h + 8), (8.4, 8.4, 11), wall); B.box((0, Y(-4), h + 13.6), (9.6, 9.6, .7), M["trim"])
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        B.box((sx * 4.1, Y(-4) + sy * 4.1, h + 8), (.8, .8, 11), M["trim"]); B.cone((sx * 3.4, Y(-4) + sy * 3.4, h + 14), .4, .4, 3.8, M["trim"], sides=10)
    fy = Y(.35)
    B.sphere((0, fy, h + 9.4), 3.2, M["gold"], seg=36, rings=16, scale=(1, .1, 1)); B.sphere((0, fy - .16, h + 9.4), 2.8, M["white"], seg=36, rings=16, scale=(1, .1, 1))
    for k in range(12):
        a = k * math.pi / 6; B.box((2.3 * math.sin(a), fy - .48, h + 9.4 + 2.3 * math.cos(a)), (.24, .1, .24), M["dark"])
    B.box((.0, fy - .5, h + 10.2), (.26, .1, 1.7), M["dark"]); B.box((-.7, fy - .5, h + 9.4), (1.5, .1, .24), M["dark"]); B.sphere((0, fy - .5, h + 9.4), .26, M["gold"], seg=10, rings=6)
    B.cone((0, Y(-4), h + 14.4), 1.5, 1.0, .5, M["gold"], sides=16); B.sphere((0, Y(-4), h + 15.7), 1.3, M["gold"], seg=16, rings=10, scale=(1, 1, .9))
    B.box((0, Y(-4), h + 17.9), (9.4, 9.4, .6), M["trim"]); B.cone((0, Y(-4), h + 18.2), 5.6, 0, 6.0, roof, sides=4, rot=math.pi / 4); B.cone((0, Y(-4), h + 24), .1, .06, 2.4, M["gold"], sides=8); B.sphere((0, Y(-4), h + 26.5), .35, M["gold"], seg=10, rings=6)
    if M["night"]:
        point((0, Y(8), 7), "#ffc27a", 900.0, 1.5); point((0, Y(5), h + 9), "#ffd79a", 420.0, 1.5)


def roof_hole(B, M):
    """broken shingles and planks round Dad's neck (his head comes out at (-7, -21, 22.6))"""
    r = random.Random(3); sh = QS.shingle_mat("th_roof", "#4a4654", "#5a5566"); wd = M["wood"]
    for k in range(26):
        a = k / 26 * 6.283; R = 2.6 + r.uniform(-.2, .7); x, y = -7 + R * math.cos(a), -21.2 + R * .8 * math.sin(a); z = 19 + 7.42 - (abs(y + 27) * math.tan(math.radians(34))) + .75
        o = S.box("lc_rh", (x, y, z), (r.uniform(.7, 1.5), r.uniform(.5, 1.1), .2), sh if k % 3 else wd, bevel=0); o.rotation_euler = (r.uniform(-.9, .4), r.uniform(-.6, .6), a)


def flat(tex, x, y, w, d, yaw=0.0, z=.1, alpha=True, B=None):
    """a picture lying on the ground (chalk, flyers, newspapers)"""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); me = bpy.data.meshes.new("lc_flat")
    me.from_pydata([(x + a * c - b * s, y + a * s + b * c, z) for a, b in ((w / 2, d / 2), (-w / 2, d / 2), (-w / 2, -d / 2), (w / 2, -d / 2))], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name="uv")
    for l, q in zip(me.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[l.index].uv = q
    m = bpy.data.materials.get("lc_f_" + tex)
    if not m:
        m = bpy.data.materials.new("lc_f_" + tex); m.use_nodes = True; nt = m.node_tree; q = nt.nodes.new("ShaderNodeTexImage"); q.image = bpy.data.images.load(os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "textures", tex), check_existing=True)
        b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .95; nt.links.new(q.outputs["Color"], b.inputs["Base Color"])
        if alpha:
            nt.links.new(q.outputs["Alpha"], b.inputs["Alpha"])
    me.materials.append(m); ob = bpy.data.objects.new("lc_flat", me); S._link(ob); ob.visible_shadow = False


def cafe(B, M, x, y, c="red"):
    """round table, two stools, cups and cake (kept low so no sign is covered)"""
    B.cone((x, y, 0), .7, .5, .15, M["iron"], sides=14); B.cone((x, y, .1), .12, .12, 2.3, M["iron"], sides=8); B.cone((x, y, 2.35), 1.35, 1.35, .15, M["white"], sides=24); B.cone((x, y, 2.3), 1.42, 1.42, .1, M[c], sides=24)
    for s in (-1, 1):
        B.cone((x + s * 1.9, y + .3, 0), .5, .45, 1.5, M["wood"], sides=12); B.cone((x + s * 1.9, y + .3, 1.5), .65, .65, .2, M[c], sides=16); B.cone((x + s * .6, y + .2, 2.5), .16, .2, .35, M["blue"], sides=10)
    B.cone((x, y - .2, 2.5), .4, .4, .4, M["pink"], sides=14); B.sphere((x, y - .2, 3.0), .13, M["red"], seg=8, rings=5)


def flower_stall(B, M, x, y):
    for r in range(3):
        B.box((x, y - r * .8, .4 + r * .45), (4.4, .8, .8 + r * .9), M["wood"])
        for i in range(5):
            u = x - 1.8 + i * .9; z = .8 + r * .9; B.cone((u, y - r * .8, z), .26, .34, .5, M["blue" if (i + r) % 2 else "white"], sides=10)
            for j in range(5):
                B.sphere((u + .2 * math.cos(j * 1.26), y - r * .8 + .2 * math.sin(j * 1.26), z + .72 + .1 * (j % 2)), .17, M[("red", "yellow", "pink", "white", "blue")[(i + r) % 5]], seg=7, rings=5)
    SR.wall_img("lc_flowers.png", x, y + .43, .42, 1.8, .74, facing="-y", strength=.3)


def balloon_cart(B, M, x, y):
    B.box((x, y, 1.6), (2.6, 1.7, 1.5), M["red"]); B.box((x, y, 2.45), (2.9, 2.0, .2), M["white"])
    for s in (-1, 1):
        B.cone((x + s * 1.0, y + .9, .55), .1, .1, .3, M["iron"], sides=8); B.sphere((x + s * 1.0, y + .95, .6), .6, M["iron"], seg=16, rings=10, scale=(1, .18, 1)); B.sphere((x + s * 1.0, y + 1.04, .6), .42, M["gold"], seg=14, rings=8, scale=(1, .18, 1))
    for i in range(11):
        a = i * 2.4; R = .35 + .11 * i; u, v, z = x + R * math.cos(a), y + .6 * R * math.sin(a), 6.0 + .28 * (i % 4) + .1 * i
        B.sphere((u, v, z), .62, M[("red", "yellow", "blue", "pink", "green")[i % 5]], seg=14, rings=10, scale=(1, 1, 1.18)); B.box(((x + u) / 2, (y + v) / 2, (2.5 + z) / 2), (.04, .04, z - 2.6), M["white"])


def back_street(B, M):
    """a second, taller row behind the shops, so a street goes on behind the roofs"""
    r = random.Random(21); cols = [S._brick_mat("lc_bk%d" % i, a, b, c, scale=1.7) for i, (a, b, c) in enumerate((("#b8654a", "#a85a42", "#e3cfbd"), ("#d8b27a", "#c9a36b", "#f0e2cc"), ("#8fa6b8", "#8098ab", "#dfe8ee"), ("#c98f9b", "#b9808c", "#f2dfe3")))]
    x = 40.0; k = 0
    while x < 116:
        w = r.uniform(9, 13); h = r.uniform(24, 34); y = -36
        B.box((x + w / 2, y - 5, h / 2), (w - .3, 10, h), cols[k % 4]); B.box((x + w / 2, y - 4.6, h + .3), (w + .5, 11, .7), M["trim"])
        for i in range(3):
            for z in range(int((h - 13) / 4.4)):
                u, q = x + w * (i + .5) / 3, h - 3.2 - z * 4.4; B.box((u, y + .1, q), (2.0, .3, 2.7), M["trim"]); B.box((u, y + .28, q), (1.5, .15, 2.2), M["glass"])
        if k % 3 == 0:                                                  # water tower
            for a in range(4):
                B.box((x + w / 2 + (1.3 if a % 2 else -1.3), y - 4 + (1.3 if a > 1 else -1.3), h + 2), (.3, .3, 3.6), M["wood"])
            B.cone((x + w / 2, y - 4, h + 3.6), 2.2, 2.2, 3.6, M["wood"], sides=18); B.cone((x + w / 2, y - 4, h + 7.2), 2.5, 0, 1.8, M["dark"], sides=18)
        elif k % 3 == 1:                                                # washing line
            B.box((x + 2, y, h + 1.8), (.2, .2, 3.4), M["iron"]); B.box((x + w - 2, y, h + 1.8), (.2, .2, 3.4), M["iron"]); B.box((x + w / 2, y, h + 3.3), (w - 4, .08, .08), M["white"])
            for i in range(5):
                B.box((x + 2.8 + i * (w - 5.4) / 4, y, h + 2.4), (1.1, .1, 1.6), M[("red", "white", "blue", "yellow", "pink")[i]])
        else:
            B.box((x + w / 2, y - 3, h + 1.4), (3, 3, 2.2), M["stone"]); B.box((x + w / 2 + 2.8, y - 2, h + 3), (.14, .14, 5), M["iron"]); B.box((x + w / 2 + 2.8, y - 2, h + 4.6), (2.0, .1, .1), M["iron"])
        x += w; k += 1


def sky_life(B, M):
    """hot air balloons and birds, day only"""
    for x, y, z, s, cs in ((62, -78, 47, 5.0, ("red", "yellow")), (90, -96, 62, 6.0, ("blue", "white")), (-14, -80, 52, 5.0, ("pink", "white")), (8, -110, 74, 6.4, ("green", "yellow"))):
        for i in range(12):
            a0, a1 = i * math.pi / 6, (i + 1) * math.pi / 6; v, f = [], []
            for j in range(9):
                t = j / 8 * math.pi; R = s * math.sin(t) * (1 if t < 1.7 else .92); q = z + s * 1.15 * math.cos(t); v += [(x + max(R, .7 if j == 8 else 0) * math.cos(a0), y + max(R, .7 if j == 8 else 0) * math.sin(a0), q), (x + max(R, .7 if j == 8 else 0) * math.cos(a1), y + max(R, .7 if j == 8 else 0) * math.sin(a1), q)]
            f = [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(8)]; me = bpy.data.meshes.new("lc_hab"); me.from_pydata(v, [], f); me.materials.append(M[cs[i % 2]]); S._link(bpy.data.objects.new("lc_hab", me))
        B.box((x, y, z - s * 1.15 - 2.6), (1.9, 1.9, 1.5), M["wood"])
        for a in (-.8, .8):
            for b in (-.8, .8):
                B.box((x + a, y + b, z - s * 1.15 - 1), (.1, .1, 2), M["dark"])
    r = random.Random(4)
    for x, y, z in ((70, -44, 40), (84, -40, 37), (-4, -44, 38), (14, -48, 43)):
        for i in range(5):
            u, w = x + r.uniform(-5, 5), z + r.uniform(-2.5, 2.5); me = bpy.data.meshes.new("lc_bird"); me.from_pydata([(u, y, w), (u - 1.0, y, w + .5), (u - .95, y, w + .25), (u + 1.0, y, w + .5), (u + .95, y, w + .25), (u, y, w - .25)], [], [(0, 1, 2, 5), (0, 5, 4, 3)]); me.materials.append(M["white"]); S._link(bpy.data.objects.new("lc_bird", me))


def pigeon(B, M, x, y, z=0.0, yaw=0):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); g = mat("lc_pig", "#8d97a6", .7)
    B.sphere((x, y, z + .42), .3, g, seg=10, rings=7, scale=(1.2, .9, .85)); B.sphere((x + .3 * c, y + .3 * s, z + .75), .18, g, seg=8, rings=6); B.box((x + .5 * c, y + .5 * s, z + .73), (.18, .08, .08), M["yellow"], yaw)
    B.box((x - .42 * c, y - .42 * s, z + .4), (.4, .24, .08), M["dark"], yaw)
    for q in (-.1, .1):
        B.box((x - q * s, y + q * c, z + .1), (.05, .05, .22), M["red"])


def fuller(B, M, night):
    """everything that keeps the street from looking bare (user, 2026-12-30)"""
    r = random.Random(33); lib = lambda n, x, y, z=0.0, yaw=0.0, sc=1.0: _load("rm_lc_put", "mr_rooms.py").put(n, x, y, z, yaw, sc)
    back_street(B, M)
    if not night:
        sky_life(B, M)
    flower_stall(B, M, 69.6, -7.4); balloon_cart(B, M, 86.0, -7.0); cafe(B, M, 52.8, -9.8); cafe(B, M, 64.2, -3.4, "yellow") if 0 else cafe(B, M, 100.6, -7.0, "blue")
    for k, (x, y) in enumerate(((73.4, .4), (87.8, -.4), (66.0, 1.2), (60.6, -1.8), (90.2, 3.2), (55.0, 2.6), (-14.2, 1.4), (13.8, 1.8), (7.2, 29.6), (-13.0, 29.8))):
        pigeon(B, M, x, y, .18 if y < 5 or y > 27 else .08, k * 77)
    for x, y in ((68.6, 3.2), (83.0, 3.3), (91.2, 3.3), (57.4, 3.2)):    # low flower boxes along the kerb
        B.box((x, y, .5), (2.6, .8, .7), M["wood"])
        for j in range(7):
            B.sphere((x - 1.1 + j * .36, y, .95), .24, M["leaf"], seg=7, rings=5); B.sphere((x - 1.05 + j * .35, y + .15, 1.18), .16, M[("red", "yellow", "pink", "white")[j % 4]], seg=7, rings=5)
    # drawings and marks on the road and pavement: flat, so cars and feet pass over them
    for t, x, y, w, yaw in (("lc_hop.png", 76.2, 9.4, 5.4, 8), ("lc_chalkart.png", 80.8, 8.6, 5.0, -10), ("lc_chalkart.png", 60.0, 8.2, 5.0, 12), ("lc_hop.png", 94.0, 8.0, 5.0, -14), ("lc_hop.png", 88.0, 17.6, 5.0, 60), ("lc_chalkart.png", 96.6, 17.4, 5.0, 70), ("lc_chalkart.png", 88.4, 11.2, 4.4, 58), ("lc_chalkart.png", 7.6, 9.4, 4.6, -12), ("lc_hop.png", -7.4, 10.0, 5.0, 14), ("lc_chalkart.png", -6.8, 1.6, 3.6, 6), ("lc_chalkart.png", -8.8, 24.0, 4.6, 190), ("lc_hop.png", 8.4, 23.4, 4.8, 176)):
        flat(t, x, y, w, w, yaw, .2 if y < 4.4 else .095)
    pud = mat("lc_pud", "#7fb4dc" if not night else "#2d3f78", .04, spec=1.0)
    for x, y, s in ((66.8, 10.2, 1.5), (86.8, 9.6, 1.7), (77.4, 12.0, 1.3), (92.4, 15.0, 1.3), (99.4, 10.4, 1.5), (-11.6, 14.6, 1.7), (10.8, 14.0, 1.6), (5.4, 17.4, 1.2), (-4.8, 16.8, 1.0)):
        for dx, dy, q in ((0, 0, 1), (.8, .3, .7), (-.7, .35, .6)):
            B.sphere((x + dx * s, y + dy * s, .07), q * s, pud, seg=18, rings=5, scale=(1, .6, .012))
    for x in (69.6, 82.6, 94.6, 58.0, -9.8, 9.8, 20.0, -20.0):           # drains by the kerb
        B.box((x, 6.6, .08), (2.2, .9, .03), M["iron"])
        for k in range(6):
            B.box((x - .85 + k * .34, 6.6, .1), (.12, .7, .02), M["stone"])
    for k in range(150):                                                # leaves and petals blown over the road
        x = r.choice((r.uniform(48, 104), r.uniform(-20, 20))); y = r.uniform(5, 27)
        B.box((x, y, .09), (r.uniform(.18, .42), r.uniform(.12, .3), .02), M[("leaf", "bread", "yellow", "pink", "white")[k % 5]], yaw=r.uniform(0, 180))
    # Milo's roof and garden
    rz = lambda y: 26.42 - abs(y + 27) * math.tan(math.radians(34)) + .5
    for x, y in ((-12.4, -20.4), (-1.8, -19.2)):
        B.cone((x, y, rz(y) - .3), .32, .32, 1.7, M["stone"], sides=12); B.cone((x, y, rz(y) + 1.4), .5, .1, .35, M["dark"], sides=12)
    B.box((-11.6, -24.6, rz(-24.6) + .9), (.15, .15, 2.2), M["iron"]); B.sphere((-11.6, -24.0, rz(-24.6) + 2.2), 1.1, M["white"], seg=18, rings=10, scale=(1, .3, 1)); B.sphere((-2.4, -21.6, rz(-21.6) + .35), .55, M["red"], seg=14, rings=9); B.sphere((-2.4, -21.6, rz(-21.6) + .36), .56, M["white"], seg=14, rings=9, scale=(1, 1, .25))
    for x, y in ((-10.4, -26.8), (-9.2, -26.9), (-3.6, -26.8), (0.2, -26.9)):
        pigeon(B, M, x, y, rz(y) + .1, 200 + 40 * (x % 3))
    for k, x in enumerate((-13.0, -10.2, 5.2, 12.8)):                   # pinwheels in the lawn
        B.box((x, -3.4, 1.0), (.1, .1, 2.0), M["white"])
        for i in range(6):
            a = i * math.pi / 3 + k; B.box((x + .34 * math.cos(a), -3.3, 2.05 + .34 * math.sin(a)), (.3, .06, .3), M[("red", "yellow", "blue", "pink")[(i + k) % 4]])
    for n, x, y, yaw in (("lo_gnome_a", -11.6, -4.6, 10), ("lo_gnome_b", 6.6, -5.0, -14), ("lo_flamingo", 13.6, -6.0, 20), ("lo_flamingo", 11.6, -5.0, -30)):
        try:
            lib(n, x, y, .1, yaw, 1.0)
        except Exception as e:
            print("fuller: no", n, e)
    if night:                                                           # last night: flyers, newspapers and lost money all over the square, lights overhead
        for k in range(46):
            x, y = r.uniform(-14, 14), (r.uniform(5.4, 27) if k > 9 else r.uniform(-.6, 3.6))
            if math.hypot(x, y - 6) < 1.9:
                continue
            t, w, d = (("lc_wanted.png", 1.1, 1.45), ("lc_news.png", 1.1, 1.4), ("lc_bill.png", .9, .42))[k % 3]; flat(t, x, y, w, d, 180 + r.uniform(-70, 70), (.1 if y > 4.4 else .2) + k * .0006, False)
        bulb = emit_mat("lc_bulb", "#ffd890", 9.0)
        for y, z0, sag in ((27.0, 18.4, 2.4), (-14.6, 18.2, .5)):
            for k in range(-15, 16):
                x = k * 1.5; z = z0 - sag * (1 - (x / 22.5) ** 2); B.sphere((x, y, z), .2, bulb, seg=8, rings=6); B.box((x, y, z + .28), (1.5, .04, .04), M["dark"])


def build(rng, lk):
    night = bool(lk.get("night")); M = mats(night); M["night"] = int(night)
    ph, pt, pf, pm, pg, pb, pl = QS.house, QS.tree, QS.picket_fence, QS.mailbox, S.grass_mat, QS.bush, QS.streetlight

    def house(B, M_, x, y0, face, *a, **k):
        if x == 0 and face == 1:
            return TS.big_house(night)
        if (x == 76 and face == 1) or (abs(x) == 19 and face == -1):
            return None
        return ph(B, M_, x, y0, face, *a, **k)
    down = lambda x: 45 < x < 108
    QS.house = house
    QS.picket_fence = lambda B, M_, a, b, *r, **k: None if down((a + b) / 2) else pf(B, M_, max(a, 105.5) if b > 105.5 and a > 45 else a, min(b, 43.5) if a < 47 else b, *r, **k)
    QS.mailbox = lambda B, M_, x, y: None if down(x) else pm(B, M_, x, y)
    QS.bush = lambda B, M_, r, x, y, s: None if down(x) and y > -20 else pb(B, M_, r, x, y, s)
    QS.streetlight = lambda B, M_, x, y, *a: None if (abs(x) < 22 or down(x)) else pl(B, M_, x, y, *a)
    QS.tree = lambda B, M_, r, x, y, s=1.0: None if ((down(x) and -20 < y < 10) or (abs(x) < 36 and 30 < y < 60) or (55 < x < 100 and y == 36.5)) else pt(B, M_, r, x, y, s)
    S.grass_mat = lambda name="grass": _noise_mat(name, "#4f9a35", "#72bb45", scale=46.0, rough=.95, speck="#3c7f2c", speck_scale=420.0, bump=.7, detail=8)
    try:
        QS.build(rng, lk)
    finally:
        QS.house, QS.tree, QS.picket_fence, QS.mailbox, S.grass_mat, QS.bush, QS.streetlight = ph, pt, pf, pm, pg, pb, pl
    B = Batch("lie_town")
    roof_hole(B, M); town_hall(B, M)
    paving(B, -36, 36, 27.8, 41, "hall")
    shop(B, M, 27, 15, 18.6, -1, 41, S._brick_mat("lc_pzw", "#e8dcc6", "#d8cab0", "#ffffff", scale=2.0), "lc_sign_pizza.png", M["red"], g_pizza)
    shop(B, M, -27, 15, 18, -1, 41, QS.siding_mat("lc_pow", "#7fb2d9", "#5a86a8"), "lc_sign_post.png", M["blue"], g_post)
    paving(B, 47, 105, -13, -1.2, "down")
    shop(B, M, 57, 14, 18.6, 1, -13, S._brick_mat("lc_baw", "#d98a5a", "#c97a4c", "#f0e0cc", scale=2.0), "lc_sign_bakery.png", M["red"], g_bread)
    bank_front(B, M)
    shop(B, M, 95, 14, 18.2, 1, -13, QS.siding_mat("lc_biw", "#f0c04a", "#cf9c30"), "lc_sign_bikes.png", M["blue"], g_toys)
    for x in (42.6, 64.2, 103.0):
        lamppost(B, M, x, -3.2)
    bench(B, M, 64.6, -7.6, 0); bench(B, M, 92.5, -6.0); rule_board(B, M, 48.9, -8.5, 1, 1.5); rule_board(B, M, 14.8, 30.2, -1)
    B.box((70.0, 1.0, 1.0), (.0, .0, .0), M["red"]) if 0 else None
    for x, y in ((63.2, -10.6), (102.2, -10.4)):
        tub(B, M, x, y)
    for x, y, c in ((67.6, -2.0, "blue"), (-20.4, 30.0, "blue")):       # post boxes, bins, hydrants
        B.cone((x, y, 0), .9, .9, 3.0, M[c], sides=18); B.sphere((x, y, 3.0), .9, M[c], seg=16, rings=8); B.box((x, y + .85, 2.6), (1.0, .2, .2), M["dark"])
    for x, y in ((71.0, -2.2), (20.2, 29.6), (90.0, -2.4)):
        B.cone((x, y, 0), .7, .85, 2.2, M["green"], sides=14); B.cone((x, y, 2.2), .95, .95, .2, M["dark"], sides=14); B.sphere((x + .2, y, 2.4), .3, M["white"], seg=6, rings=4)
    for x, y in ((99.6, -2.0), (-9.4, 28.6)):
        B.cone((x, y, 0), .45, .4, 1.7, M["red"], sides=12); B.sphere((x, y, 1.75), .42, M["red"], seg=10, rings=6); B.box((x, y, 1.2), (1.3, .3, .3), M["yellow"])
    r = random.Random(9)
    for k in range(70):                                                 # fallen leaves, papers and little stones: used, not brand new
        x, y = r.uniform(-34, 104), r.choice((r.uniform(-.8, 3.8), r.uniform(5.2, 6.4), r.uniform(25.6, 29)))
        B.box((x, y, .2 if y < 4.4 or y > 27.6 else .08), (r.uniform(.2, .5), r.uniform(.15, .4), .03), (M["leaf"], M["bread"], M["white"], M["stone"])[k % 4], yaw=r.uniform(0, 180))
    asph = _noise_mat("lc_patch", "#3c3d44", "#4b4c54", scale=90, rough=.97, bump=.3)
    for x, y, w, d in ((-11, 12, 6, 3.4), (13, 21, 5, 4), (66, 13, 7, 3), (84, 20, 5, 3.4), (-3, 23, 3, 2)):    # patched road, manhole covers
        B.box((x, y, .065), (w, d, .012), asph, yaw=(x * 3) % 9 - 4)
    for x, y in ((8.5, 11.5), (72, 9.5), (-16, 20)):
        B.cone((x, y, .06), 1.3, 1.3, .04, M["iron"], sides=24); B.cone((x, y, .1), 1.0, 1.0, .015, M["stone"], sides=24)
    cw = mat("lc_cw", "#efeee8", .8)
    for y in range(9):                                                  # crosswalk between the house and the town hall
        B.box((0, 7.2 + y * 2.3, .085), (7.0, 1.2, .02), cw)
    for k in range(-17, 18):                                            # bunting across the square in front of the hall
        x = k * 1.55; z = 15.5 - 3.4 * (1 - (x / 27.0) ** 2); me = bpy.data.meshes.new("lc_bu"); me.from_pydata([(x - .6, 32.6, z), (x + .6, 32.6, z), (x, 32.6, z - 1.3)], [], [(0, 1, 2)]); me.materials.append(M[("red", "yellow", "white", "blue")[k % 4]])
        if abs(x) > 9:
            S._link(bpy.data.objects.new("lc_bu", me))
    fuller(B, M, night)
    B.build()
    for o in bpy.data.objects:                                          # only the moon / sun casts shadows: 21 lamps with shadows doubled the drawing time
        if o.type == "LIGHT" and o.data.type != "SUN":
            o.data.use_shadow = False
