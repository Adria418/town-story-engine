"""NEVER STOP WALKING props (2026-12-31), library props "wk_<name>". Houses on sleds, ropes, the wall light, the giant's
book and the treadmill's button panel. NIGHT is switched on by the set (windows and lamps glow)."""
import math
import random

import bpy

import sets as S
from sets import Batch, mat
from creatures_mr import img_mat, mesh
from creatures_pizza import picture, tube, _mat

NIGHT = False
_M = {}


def M(name, col, rough=.6, emit=0.0):
    if name not in _M:
        _M[name] = mat("wk_" + name, col, rough, emit)
    return _M[name]


def _pic(k, tex, corners, em=.2):
    return picture(k, tex, tex + ".png", corners, em)


def _shade(h, f):
    c = [int(h[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(v * f if f < 1 else v + (255 - v) * (f - 1)))) for v in c)


def _wobble(ob, key, z0, h, d, hw, zt):
    """cartoon shape: narrow feet, wide shoulders, a pointy roof with swooping eaves, a crooked lean"""
    ln = {"pink": .55, "blue": -.5, "yellow": .5, "green": -.6}.get(key, .4)
    for v in ob.data.vertices:
        x, y, z = v.co
        t = max(0.0, min(1.0, (z - z0) / h)); s = .90 + .20 * t
        if z > zt - 1.2:                                          # the roof: concave sides, tall tip
            q = max(0.0, 1 - abs(x) / hw); z += 2.6 * q * q + .25 * (1 - q)
        u = max(0.0, (z - z0) / h); v.co = (x * s + ln * u * u * .55, y * s, z + (.35 * math.sin(x * .42) if z < zt + 1.4 and z > zt - 2 and abs(y) > d / 2 + 1.1 else 0))
    ob.data.update()


def _house(k, key, wall, roof, door, tip=False, sign=None):
    """a small cartoon cottage, 15 x 12, front +y, standing on a wooden sled with a hook on the -x side"""
    g = bpy.data.objects.new("wk_h", None); S._link(g); g.parent = k.root
    if tip:
        g.rotation_euler[2] = math.radians(-90)                    # the prop is placed with yaw 90 so "pitch" tips it over the cliff
    B = Batch("wk_house"); r = random.Random(len(key))
    W, W2 = M(key + "_w", wall, .8), M(key + "_w2", _shade(wall, .87), .8)
    RF, RF2, TR = M(key + "_r", roof, .75), M(key + "_r2", _shade(roof, .82), .75), M("trim", "#fffaf0", .6)
    WD, WD2, DR = M("wood", "#8a5a34", .85), M("wood2", "#6b4326", .85), M(key + "_d", door, .5)
    GL = M("glassN", "#ffcf6b", .3, 3.0) if NIGHT else M("glassD", "#8fdcff", .08)
    ST, GR, FL = M("stone", "#a9a4a0", .9), M("leaf", "#4fae3c", .8), [M("f1", "#ff5d8f"), M("f2", "#ffd23e"), M("f3", "#ffffff")]
    w, d, h, z0 = 15.0, 12.0, 9.0, 1.1
    for y in (-4.4, 4.4):                                          # sled runners and deck
        B.box((0, y, .35), (w + 2.4, .9, .7), WD2)
    for i in range(9):
        B.box((-w / 2 - .4 + i * (w + .8) / 8, 0, .86), (1.75, d + 1.0, .42), WD if i % 2 else WD2)
    B.box((0, 0, z0 + h / 2), (w, d, h), W)
    for i in range(1, 7):                                          # board lines, all round
        z = z0 + i * h / 7
        B.box((0, 0, z), (w + .1, d + .1, .1), W2)
    B.box((0, 0, z0 + .35), (w + .4, d + .4, .7), ST)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box((sx * w / 2, sy * d / 2, z0 + h / 2), (.8, .8, h), TR)
    zt, rise, ov = z0 + h, 6.4, 1.3                                # gable faces the street
    hw = w / 2 + ov
    for ob, col in ((1, RF), (-1, RF)):
        n = 7
        for i in range(n):                                         # shingle steps
            a0, a1 = i / n, (i + 1) / n
            x0, x1 = hw * (1 - a0), hw * (1 - a1)
            zz0, zz1 = zt - .9 + (rise + 1.3) * a0, zt - .9 + (rise + 1.3) * a1
            y = d / 2 + ov
            v = [(ob * x0, -y, zz0), (ob * x0, y, zz0), (ob * x1, y, zz1), (ob * x1, -y, zz1)]
            v += [(a, b, c + .62) for a, b, c in v]
            vs, fs = B.parts.setdefault(RF if i % 2 else RF2, ([], [])); o = len(vs); vs += v
            f = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
            fs += [tuple(o + q for q in (t if ob < 0 else t[::-1])) for t in f]
    for sy in (-1, 1):                                             # gable walls
        vs, fs = B.parts.setdefault(W, ([], [])); o = len(vs)
        vs += [(-w / 2, sy * d / 2, zt), (w / 2, sy * d / 2, zt), (0, sy * d / 2, zt + rise - .3)]; fs.append((o, o + 1, o + 2) if sy < 0 else (o, o + 2, o + 1))
    B.box((4.2, -1.6, zt + 5.2), (1.9, 1.9, 6.0), M("brick", "#b5563f", .9)); B.box((4.2, -1.6, zt + 8.3), (2.4, 2.4, .5), ST)

    def window(x, y, z, sx, sy, ww=2.9, hh=3.1):
        """sx/sy: outward normal"""
        if sy:
            bx = lambda a, b, c, q, e, f, m: B.box((x + a, y + sy * b, z + c), (q, e, f), m)
        else:
            bx = lambda a, b, c, q, e, f, m: B.box((x + sx * b, y + a, z + c), (e, q, f), m)
        bx(0, .1, 0, ww + .8, .35, hh + .8, TR); bx(0, .22, 0, ww, .3, hh, GL)
        bx(0, .32, 0, .22, .3, hh, TR); bx(0, .32, 0, ww, .3, .22, TR)
        bx(0, .6, -hh / 2 - .5, ww + 1.0, 1.0, .75, WD)
        for i in range(4):
            q = -ww / 2 + .3 + i * (ww - .5) / 3
            bx(q, .65, -hh / 2 + .05, .7, .7, .55, GR); bx(q, .75, -hh / 2 + .42, .5, .5, .4, FL[(i + len(key)) % 3])
        for s in (-1, 1):
            bx(s * (ww / 2 + 1.0), .12, 0, 1.1, .3, hh + .5, DR)
    y = d / 2
    window(-4.4, y, z0 + 5.0, 0, 1); window(4.4, y, z0 + 5.0, 0, 1)
    window(-w / 2, 0, z0 + 5.0, -1, 0); window(w / 2, 0, z0 + 5.0, 1, 0)
    B.box((0, y + .12, z0 + 3.5), (4.0, .4, 7.0), TR); B.box((0, y + .3, z0 + 3.3), (3.1, .4, 6.4), DR)
    B.box((0, y + .52, z0 + 5.0), (1.5, .2, 1.7), GL); B.sphere((1.1, y + .65, z0 + 3.0), .24, M("brass", "#e6b43c", .3))
    B.box((0, y + 1.1, z0 + .2), (4.8, 2.2, .5), ST)
    for i in range(8):                                             # striped awning over the door
        B.box((-2.1 + i * .6, y + 1.0, z0 + 7.5), (.6, 2.0, .3), TR if i % 2 else DR)
    B.cone((0, y + .05, zt + 2.2), 0, 0, .01, TR)
    vs, fs = B.parts.setdefault(TR, ([], [])); vs2, fs2 = B.parts.setdefault(GL, ([], []))
    for rr, yy, (a, b) in ((1.45, y + .12, (vs, fs)), (1.1, y + .2, (vs2, fs2))):          # round attic window
        o = len(a); a += [(rr * math.cos(q * math.pi / 10), yy, zt + 2.5 + rr * math.sin(q * math.pi / 10)) for q in range(20)]; b.append(tuple(o + q for q in reversed(range(20))))
    B.box((-w / 2 - 1.0, 4.5, 1.3), (1.4, .5, .5), M("iron", "#3a3d45", .4))               # the hook the rope hangs on
    for ob in B.build():
        ob.parent = g; _wobble(ob, key, z0, h, d, hw, zt)
    if sign:
        q = z0 + 8.75; SG = (.3, .72, .75); s = Batch("wk_sg"); s.box((0, y + .35, q), (8.6, .4, 1.9), WD2)
        for ob in s.build():
            ob.parent = g; ob.location = SG                       # the sign stays a flat board
        p = _pic(k, sign, [(4.1, y + .57, q - .75), (-4.1, y + .57, q - .75), (-4.1, y + .57, q + .75), (4.1, y + .57, q + .75)], .25); p.parent = g; p.location = SG


def house_pink(k): _house(k, "pink", "#ff9cc4", "#c2356b", "#8d2f5b", tip=True, sign="wk_grandma")
def house_blue(k): _house(k, "blue", "#7cc4f5", "#2f5fc4", "#f28c28")
def house_yellow(k): _house(k, "yellow", "#ffdf6e", "#d9512c", "#2f7fd1", sign="wk_milo")
def house_green(k): _house(k, "green", "#9be08a", "#7a4bc2", "#e8483f")


def _rope(k, L):
    m = _mat("wk_rope", "#d9b077", .95); dk = _mat("wk_rope2", "#b98d52", .95)
    pts = [(-L * t, 0, 1.35 + 1.65 * t - .55 * math.sin(math.pi * t) * (1 - .4 * t)) for t in (0, .25, .5, .75, .94)]
    tube(k, pts, .17, m)
    for i in range(int(L * 1.6)):                                  # twist marks
        t = (i + .5) / (L * 1.6) * .94; k.box((.1, .37, .37), (-L * t, 0, 1.35 + 1.65 * t - .55 * math.sin(math.pi * t) * (1 - .4 * t)), "#b98d52", rot=(0, 25, 0), bevel=.03)
    c = [(-L + s * .72, t * 1.2, 2.95) for s, t in ((1, 0), (1, .82), (0, 1), (-1, .82), (-1, 0), (-1, -.82), (0, -1), (1, -.82), (1, 0))]
    tube(k, c, .2, m)
    k.sphere(.34, (-L + .85, 0, 2.95), "#b98d52", rough=.9)


def rope(k): _rope(k, 9.0)
def rope_long(k): _rope(k, 15.0)


def _bulb(k, on):
    k.cyl(1.7, .7, (0, 0, .35), "#4a4e58", sides=28, rough=.4); k.cyl(1.0, 1.7, (0, 0, 1.5), "#c9ccd4", r2=.85, sides=28, rough=.3)
    for i in range(4):
        k.cyl(1.05, .16, (0, 0, .95 + i * .36), "#8b909c", sides=28, rough=.3)
    if on:
        m = S.emit_mat("wk_bulbglow", "#ffe27a", 2.6)
    else:
        m = _mat("wk_bulboff", "#6d7480", .12, coat=.6)
    B = Batch("wk_bulb"); B.sphere((0, 0, 5.1), 2.6, m, seg=28, rings=16); B.cone((0, 0, 2.2), .85, 1.7, 1.2, m, sides=28)
    for ob in B.build(shadows=not on):
        ob.parent = k.root
        for p in ob.data.polygons:
            p.use_smooth = True
    if on:
        L = S.point((0, 0, 10.4), "#ffd98a", 1500.0 if NIGHT else 300.0, 2.0); L.parent = k.root; L.data.use_shadow = False


def bulb_on(k): _bulb(k, True)
def bulb_off(k): _bulb(k, False)


def bulb_hand(k):
    k.cyl(.36, .7, (0, 0, .35), "#c9ccd4", sides=20, rough=.3)
    for i in range(3):
        k.cyl(.4, .07, (0, 0, .2 + i * .18), "#8b909c", sides=20)
    k.sphere(.8, (0, 0, 1.4), "#fff0a8", rough=.15, emit=.8)


def console(k):
    """the treadmill's front end: two leaning posts, a bar to hold, a panel with SLOW / FAST / FASTER; front +y"""
    D, D2, SV = "#2c2f3a", "#3d4150", "#c5cad6"
    for s in (-1, 1):
        k.box((4.0, 5.0, 40), (s * 25.5, 0, 19.0), D, bevel=.8, rough=.35); k.box((1.0, 5.3, 34), (s * 25.5, 0, 18), "#8f5bd8", bevel=.3, rough=.3)
        k.box((7.0, 11.0, 4.0), (s * 25.5, 1.0, 1.0), D2, bevel=.8, rough=.4)
        k.cyl(1.2, 13, (s * 17.0, 7.0, 34.5), "#1d1f27", rot=(90, 0, 0), sides=24, rough=.8)
        k.cyl(1.0, 9.5, (s * 21.0, 1.6, 34.5), SV, rot=(0, 90, 0), sides=24, rough=.25)
    k.box((55, 3.6, 4.0), (0, 0, 33.4), D, bevel=.8, rough=.35)
    k.box((31, 4.6, 32), (0, 0, 49), D, bevel=1.6, rough=.35); k.box((28.6, .5, 29.6), (0, 2.3, 49), D2, bevel=.2, rough=.5)
    for i, (t, c) in enumerate((("wk_slow", "#35b14c"), ("wk_fast", "#ff9f1a"), ("wk_faster", "#e6302e"))):
        z = 57.6 - i * 8.6
        k.box((26.4, 1.0, 7.9), (0, 2.6, z), "#15161c", bevel=.7, rough=.5)
        k.box((25.0, 2.0, 6.7), (0, 3.2, z), c, bevel=.9, rough=.3)
        _pic(k, t, [(11.4, 4.23, z - 2.75), (-11.4, 4.23, z - 2.75), (-11.4, 4.23, z + 2.75), (11.4, 4.23, z + 2.75)], .5)


def press(k):
    """the FASTER button lit up and pushed in (laid over the console's own; same origin)"""
    z = 57.6 - 2 * 8.6; k.box((25.3, 1.7, 7.0), (0, 3.4, z), "#ff5a4a", bevel=.9, rough=.3, emit=1.0)
    _pic(k, "wk_faster_on", [(11.4, 4.3, z - 2.75), (-11.4, 4.3, z - 2.75), (-11.4, 4.3, z + 2.75), (11.4, 4.3, z + 2.75)], 1.2)


def book(k):
    """the giant's open book, 16 wide, 12 tall: covers toward +y, pages toward the reader (-y)"""
    for s in (-1, 1):
        g = bpy.data.objects.new("wk_bk", None); S._link(g); g.parent = k.root; g.rotation_euler[2] = math.radians(-s * 20)
        for size, loc, c in (((8.2, .5, 12.0), (s * 4.1, 0, 6.0), "#b51f2a"), ((7.6, 1.1, 11.2), (s * 3.9, -.75, 6.0), "#f6ecd4")):
            k.box(size, loc, c, bevel=.12, rough=.6).parent = g
        a, b = (s * 4.1 + 3.7, s * 4.1 - 3.7)
        _pic(k, "wk_cover" if s > 0 else "wk_cover", [(a, .27, .5), (b, .27, .5), (b, .27, 11.5), (a, .27, 11.5)], .1).parent = g
        _pic(k, "wk_page", [(b, -1.32, .7), (a, -1.32, .7), (a, -1.32, 11.3), (b, -1.32, 11.3)], .1).parent = g
    k.cyl(.55, 12.1, (0, .1, 6.0), "#8f1620", sides=20, rough=.6)


def book_shut(k):
    k.box((8.2, 2.6, 11.4), (0, 0, 6.0), "#f6ecd4", bevel=.15, rough=.8)
    for s in (-1, 1):
        k.box((8.7, .45, 12.0), (0, s * 1.45, 6.0), "#b51f2a", bevel=.12, rough=.6)
    k.box((.5, 3.3, 12.0), (4.3, 0, 6.0), "#8f1620", bevel=.15, rough=.6)
    _pic(k, "wk_cover", [(3.9, 1.7, .5), (-3.9, 1.7, .5), (-3.9, 1.7, 11.5), (3.9, 1.7, 11.5)], .1)


def dust(k):
    m = _mat("wk_dustm", "#e9dcc6", 1.0); r = random.Random(3); B = Batch("wk_du")
    for i in range(7):
        B.sphere((r.uniform(-1, 1), r.uniform(-.8, .8), .5 + r.uniform(0, 1.4)), r.uniform(.6, 1.0), m, seg=12, rings=8)
    for o in B.build(shadows=False):
        o.parent = k.root


def streaks(k):
    """white speed lines over a road that shoots backwards"""
    m = S.emit_mat("wk_streak", "#ffffff", 1.0, alpha=.75); r = random.Random(4); B = Batch("wk_st")
    for i in range(16):
        B.box((r.uniform(-16, 16), r.uniform(-9, 9), r.uniform(.3, 6)), (r.uniform(4, 9), .07, .09), m)
    for o in B.build(shadows=False):
        o.parent = k.root


def drawing(k):
    """a kid's crayon drawing held up, picture toward +y"""
    k.box((3.0, .06, 2.3), (0, 0, 1.15), "#fffdf5", bevel=0, rough=.95)
    _pic(k, "wk_drawing", [(1.45, .05, .05), (-1.45, .05, .05), (-1.45, .05, 2.25), (1.45, .05, 2.25)], .15)


def armchair(k):
    """a comfy armchair somebody left on the road, front +y"""
    R, L, W = "#e8483f", "#ff6f61", "#7a4a26"
    k.box((5.4, 4.4, 1.7), (0, 0, 1.45), R, bevel=.45, rough=.9)
    k.box((5.2, 1.4, 4.6), (0, -1.7, 3.9), R, bevel=.6, rough=.9)
    for s in (-1, 1):
        k.box((1.2, 4.4, 2.3), (s * 2.5, .1, 2.6), R, bevel=.5, rough=.9)
        k.box((.5, .5, .7), (s * 2.1, 1.7, .35), W, bevel=.1); k.box((.5, .5, .7), (s * 2.1, -1.7, .35), W, bevel=.1)
    k.box((3.7, 3.4, .9), (0, .4, 2.65), L, bevel=.35, rough=.9)
    k.box((2.2, .7, 1.9), (0, -.75, 3.9), "#ffd23f", rot=(-14, 0, 12), bevel=.3, rough=.9)
