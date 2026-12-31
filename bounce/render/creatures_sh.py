"""NEVER SHAKE HIS HAND props (2026-12-31), library props "sh_<name>". Fronts face +y, base at z 0."""
import math
import random

import bpy

from creatures_lc import _bubble, gloss
from creatures_mr import img_mat, mesh
from creatures_pizza import loft, picture, _mat

INK, GOLD = "#15161a", "#e0aa3e"


def _pic(k, tex, w, z0, h, y=.09, x=0.0, em=.25):
    picture(k, tex, tex + ".png", [(x + w / 2, y, z0), (x - w / 2, y, z0), (x - w / 2, y, z0 + h), (x + w / 2, y, z0 + h)], em)


def potato(k):
    """one big lumpy potato"""
    m = _mat("sh_pot", "#c08a4c", .9)
    for x, z, r, s in ((0, .62, .62, (1.0, .82, 1.0)), (.16, 1.0, .5, (1.0, .84, 1.0)), (-.12, .42, .5, (1.05, .86, .8))):
        q = k.sphere(r, (x, 0, z), "#c08a4c", rough=.9); q.scale = s; q.data.materials[0] = m
    for x, y, z in ((.25, .46, .9), (-.26, .5, .62), (.1, .52, .4), (-.05, .44, 1.2), (.42, .3, .55), (-.4, .3, .95)):
        q = k.sphere(.075, (x, y, z), "#7d5228", rough=.9); q.scale = (1.3, .5, .8)
    k.sphere(.1, (.3, .12, 1.42), "#7fbf4a", rough=.7); k.sphere(.08, (.42, .1, 1.5), "#9ad862", rough=.7)


def potatoes(k):
    """an open sack full of potatoes"""
    loft(k, "sh_sack", [(0, .05, 1.1, .95, 0), (0, .5, 1.45, 1.25, 0), (0, 1.5, 1.35, 1.15, 0), (0, 2.2, 1.2, 1.05, 0), (0, 2.45, 1.32, 1.15, 0)], _mat("sh_sackm", "#c9a068", .95), seg=22, power=2.2)
    r = random.Random(2)
    for i in range(15):
        a = i * 2.4; R = .28 * math.sqrt(i); q = k.sphere(.4, (R * math.cos(a), R * .85 * math.sin(a), 2.5 + .25 * (i < 5) + r.uniform(-.08, .08)), ("#c08a4c", "#b57f43", "#cb9658")[i % 3], rough=.9); q.scale = (1.2, .9, .85)
    _pic(k, "sh_potato", 1.7, .75, .97, 1.27)


def ball(k, r=.62):
    """his old ball: faded red and white panels, a star, two patches, a bit squashed"""
    k.sphere(r, (0, 0, r), "#d8503f", rough=.75)
    for a in range(3):
        k.torus(r * .985, .045, (0, 0, r), "#f3e6d0", rot=(90, a * 60, a * 60), seg=36, ring=8, rough=.8)
    for x, y, z in ((.36, .4, .3), (-.42, .34, -.3)):                                              # patches: flat round spots with stitches
        n = math.sqrt(x * x + y * y + z * z); x, y, z = x / n, y / n, z / n; q = k.sphere(.2, (x * r * .86, y * r * .86, r + z * r * .86), "#c9a068", rough=.95)
    for i in range(5):
        a = math.pi / 2 + i * 2 * math.pi / 5; q = k.sphere(.1, (-.02 + .15 * math.cos(a), r * .97, r + .15 * math.sin(a)), "#f5cd30", rough=.7); q.scale = (1, .35, 1)
    q = k.sphere(.13, (-.02, r * .99, r), "#f5cd30", rough=.7); q.scale = (1, .3, 1)


def sandwich(k):
    for z, s, c, h in ((0, 1.5, "#e0a860", .3), (.32, 1.62, "#58b048", .1), (.42, 1.52, "#ffcf3a", .1), (.52, 1.46, "#ef8a7a", .16), (.68, 1.56, "#e0402f", .13), (.8, 1.62, "#6cc458", .1), (.9, 1.5, "#e6b26c", .36)):
        k.box((s, s * .92, h), (0, 0, z + h / 2 + .05), c, rough=.8, bevel=.06 if h > .2 else .03)
    k.cyl(.035, .9, (0, 0, 1.55), "#d8b070", sides=8, bevel=0); k.sphere(.13, (0, 0, 2.02), "#5fae3e", rough=.4)


def duck(k):
    """the duck with the mayor's voice: white, a top hat and a red sash"""
    w = "#fbfaf4"
    q = k.sphere(.85, (0, -.1, .95), w, rough=.7); q.scale = (.92, 1.25, .85); q = k.sphere(.35, (0, -1.1, 1.3), w, rough=.7); q.scale = (.7, 1, .8)
    k.cyl(.33, 1.0, (0, .55, 1.75), w, r2=.3, sides=18, bevel=0, rough=.7); k.sphere(.52, (0, .62, 2.4), w, rough=.7)
    for s in (-1, 1):
        q = k.sphere(.55, (s * .72, -.15, 1.05), "#eeeade", rough=.7); q.scale = (.3, 1.15, .7); k.sphere(.085, (s * .3, 1.0, 2.52), "#111111", rough=.15); k.sphere(.028, (s * .32, 1.075, 2.56), "#ffffff")
        k.cyl(.07, .35, (s * .32, 0, .2), "#f08a00", bevel=0, sides=8); k.box((.42, .6, .1), (s * .32, .15, .05), "#f08a00", bevel=.03)
    for z, h, r in ((2.33, .13, -8), (2.2, .1, 10)):
        k.box((.44, .62, h), (0, 1.28, z), "#ff9a1a", rot=(r, 0, 0), bevel=.05)
    k.cyl(.52, .07, (0, .56, 2.84), INK, sides=24, rough=.4); k.cyl(.34, .55, (0, .56, 3.13), INK, sides=24, rough=.4); k.cyl(.35, .12, (0, .56, 2.95), "#d9332b", sides=24)
    k.torus(.72, .1, (0, .12, 1.2), "#d9332b", rot=(38, 34, 0), rough=.6); k.sphere(.16, (.1, 1.0, 1.35), GOLD, rough=.2)


def podium(k):
    k.box((3.0, 1.7, .4), (0, 0, .2), "#5a3a1c", bevel=.05); k.box((2.5, 1.35, 2.9), (0, 0, 1.75), "#8a5a36", bevel=.05); k.box((3.1, 1.8, .22), (0, .02, 3.25), "#5a3a1c", rot=(6, 0, 0), bevel=.05)
    k.box((2.0, .1, 2.1), (0, .69, 1.75), "#6b4527", bevel=.03); k.cyl(.62, .1, (0, .76, 1.8), GOLD, rot=(90, 0, 0), sides=28, rough=.2); k.cyl(.48, .1, (0, .8, 1.8), "#2458a8", rot=(90, 0, 0), sides=28)
    for i in range(5):
        a = math.pi / 2 + i * 2 * math.pi / 5; k.sphere(.09, (.24 * math.cos(a), .86, 1.8 + .24 * math.sin(a)), GOLD, rough=.2)
    for s in (-1, 1):
        k.cyl(.04, .9, (s * 1.1, .3, 3.75), "#9aa2ab", rot=(-20, 0, 0), bevel=0); k.sphere(.19, (s * 1.1, .46, 4.25), INK, rough=.6)


def bub_quack(k): _bubble(k, "sh_bub_quack")
def bub_quack2(k): _bubble(k, "sh_bub_quack2")
def bub_duck(k): _bubble(k, "sh_bub_duck")
def bub_catch(k): _bubble(k, "sh_bub_catch")


def pool(k):
    """a big round garden pool: 11 wide, striped wall, clear water with ripples, ladder, swim ring, toy boat"""
    R = 5.4
    for i in range(36):
        a = (i + .5) * math.pi / 18; k.box((.98, .3, 2.5), (R * math.cos(a), R * math.sin(a), 1.25), "#2f8fe6" if i % 2 else "#ffffff", rot=(0, 0, math.degrees(a) + 90), bevel=.03, rough=.4)
    k.torus(R, .26, (0, 0, 2.55), "#ffd23c", seg=64, ring=12, rough=.35); k.torus(R + .12, .18, (0, 0, .2), "#ffd23c", seg=72, ring=10)
    w = k.cyl(R - .1, .1, (0, 0, 2.15), "#38c4ee", sides=64, rough=.06, bevel=0, emit=.12)
    for x, y, q in ((-2, 1.5, .9), (1.8, 2.4, .7), (2.4, -1.6, 1.0), (-1.4, -2.4, .8), (-3.4, -.4, .6)):
        k.torus(q, .035, (x, y, 2.215), "#dff6ff", seg=30, ring=6); k.torus(q * .55, .03, (x, y, 2.215), "#dff6ff", seg=24, ring=6)
    for i in range(12):                                                    # striped swim ring
        a = i * math.pi / 6; k.sphere(.36, (1.9 + .85 * math.cos(a), 1.2 + .85 * math.sin(a), 2.4), "#ff5a5a" if i % 2 else "#ffffff", rough=.3)
    k.sphere(.75, (-2.3, .4, 2.75), "#ffffff", rough=.3); q = k.sphere(.76, (-2.3, .4, 2.75), "#ff8fc4", rough=.3); q.scale = (1.005, .45, 1.005); q = k.sphere(.765, (-2.3, .4, 2.75), "#ffd23c", rough=.3); q.scale = (.4, 1.0, 1.0)
    for s in (-.65, .65):
        k.cyl(.09, 3.7, (s, R + .35, 1.85), "#d5dbe2", rough=.2, bevel=0); k.torus(.33, .09, (s, R + .02, 3.65), "#d5dbe2", rot=(0, 90, 0), seg=18, ring=8, rough=.2)
    for z in (.6, 1.25, 1.9, 2.5):
        k.box((1.4, .4, .12), (0, R + .38, z), "#d5dbe2", rough=.3, bevel=.03)


def umbrella(k):
    """striped sun umbrella with a deck chair under it"""
    k.cyl(.11, 7.0, (0, 0, 3.5), "#ffffff", bevel=0)
    for i in range(12):
        a0, a1 = i * math.pi / 6, (i + 1) * math.pi / 6; R = 3.5
        mesh(k, "sh_um", [(0, 0, 7.5), (R * math.cos(a0), R * math.sin(a0), 6.0), (R * math.cos(a1), R * math.sin(a1), 6.0), (R * math.cos(a0), R * math.sin(a0), 5.6), (R * math.cos(a1), R * math.sin(a1), 5.6)], [(0, 1, 2), (1, 3, 4, 2)], _mat("sh_um%d" % (i % 2), ("#ff5a5a", "#fffaf0")[i % 2], .8), smooth=False)
    k.sphere(.2, (0, 0, 7.55), GOLD)
    for i in range(7):
        k.box((1.9, .5, .1), (1.7, -1.2 + i * .52, .85 + max(0, i - 3) * .38), "#2f8fe6" if i % 2 else "#ffffff", rot=(40 if i > 3 else 0, 0, 0), bevel=.03)
    for s in (-.9, .9):
        k.box((.12, 3.4, .14), (1.7 + s, .1, .72), "#a87a52", bevel=.02); k.box((.12, .12, .8), (1.7 + s, -1.3, .4), "#a87a52", bevel=.02); k.box((.12, .12, 1.0), (1.7 + s, 1.0, .45), "#a87a52", bevel=.02)


def sign(k):
    """MILO'S TRADED! board on a post"""
    k.box((.28, .28, 5.2), (0, -.1, 2.6), "#6b4527", bevel=.04); k.box((4.3, .2, 2.75), (0, 0, 4.4), "#5a3a1c", bevel=.05); _pic(k, "sh_milos", 4.0, 3.17, 2.48, .12, em=.3)


def _prot(k, t):
    k.box((.18, .18, 7.0), (0, 0, 2.7), "#8a5a36", bevel=.03); k.box((2.9, .14, 2.0), (0, .1, 6.6), "#e8dcc0", bevel=.03); _pic(k, "sh_sign_" + t, 2.8, 5.65, 1.9, .19)


def sign_trade(k): _prot(k, "trade")
def sign_socks(k): _prot(k, "socks")
def sign_cat(k): _prot(k, "cat")


def door(k):
    """castle door leaf: hinge at x 0, 5 wide, 9 tall, planks, iron straps, a ring"""
    for i in range(5):
        k.box((.98, .4, 9.0), (.5 + i, 0, 4.5), "#8a5a36" if i % 2 else "#7a4c2a", bevel=.05, rough=.7)
    for z in (1.4, 4.5, 7.6):
        k.box((4.9, .5, .5), (2.5, 0, z), "#2b2e35", bevel=.05, rough=.4)
        for i in range(6):
            k.sphere(.12, (.4 + i * .84, .27, z), GOLD, rough=.25)
    k.torus(.42, .08, (4.3, .38, 4.4), GOLD, rot=(90, 0, 0), rough=.2)


def _book(k, left, right):
    k.box((4.7, 3.1, .16), (0, 0, .08), INK, bevel=.05, rough=.5); k.box((.4, 3.12, .3), (0, 0, .1), INK, bevel=.05)
    for s, t in ((-1, left), (1, right)):
        k.box((2.16, 2.8, .26), (s * 1.12, 0, .27), "#efe2c4", rot=(0, s * -3, 0), bevel=.03, rough=.9)
        z = .41; x0, x1 = (-2.18, -.06) if s < 0 else (.06, 2.18); q = -.057 * s
        picture(k, "sh_b" + t, t + ".png", [(x0, -1.36, z + .055 * (s < 0) * 1.0 if 0 else z + (.056 if s < 0 else 0) * 0 + .07), (x1, -1.36, z + .07), (x1, 1.36, z + .07), (x0, 1.36, z + .07)], .02)
    for x in (-2.3, 2.3):
        for y in (-1.5, 1.5):
            k.box((.3, .3, .2), (x * .97, y * .97, .08), GOLD, bevel=.03, rough=.25)


def book_flat(k):
    """the little black book lying open, read from -y side up (top edge at +y)"""
    _book(k, "sh_page_l", "sh_page")


def book_hand(k):
    """the open book held up in a hand: covers toward the reader's far side (cover faces +y)"""
    for s in (-1, 1):
        k.box((1.05, .12, 1.45), (s * .52, 0, .75), INK, rot=(0, 0, s * 16), bevel=.04, rough=.45); k.box((.95, .14, 1.3), (s * .5, -.1, .75), "#efe2c4", rot=(0, 0, s * 16), bevel=.02, rough=.9)
        for z in (.12, 1.38):
            k.box((.18, .1, .18), (s * .92, .02 + .1, z), GOLD, rot=(0, 0, s * 16), bevel=.02, rough=.25)
    k.box((.16, .16, 1.47), (0, -.04, .75), INK, bevel=.04)


def page(k):
    """the torn out page, held up, writing toward +y"""
    m = _mat("sh_pg", "#f7ecd2", .95); r = random.Random(6); n = 9; v = [(-.8, 0, 0), (.8, 0, 0), (.8, 0, 2.0), (-.8, 0, 2.0)]
    k.box((1.6, .03, 2.0), (0, 0, 1.0), "#f7ecd2", bevel=0, rough=.95); _pic(k, "sh_page", 1.56, .03, 1.94, .02, em=.03); _pic(k, "sh_page", -1.56, .03, 1.94, -.02, em=.35) if 0 else None
    for i in range(n):
        k.box((.05 + r.uniform(0, .12), .03, .22), (.82, 0, .12 + i * .22), "#f7ecd2", bevel=0)


def cake(k):
    """a homemade birthday cake on a stand, five candles (the flames are the prop sh_flame)"""
    k.cyl(1.75, .12, (0, 0, .75), "#ffffff", sides=40, rough=.2); k.cyl(.7, .7, (0, 0, .36), "#ffffff", r2=.4, sides=24, rough=.2)
    k.cyl(1.5, .95, (0, 0, 1.28), "#ff9fc8", sides=40, rough=.55, bevel=.1); k.cyl(1.52, .16, (0, 0, 1.72), "#ffffff", sides=40, rough=.5, bevel=.06); k.cyl(1.0, .75, (0, 0, 2.12), "#8fd8ff", sides=36, rough=.55, bevel=.08); k.cyl(1.02, .14, (0, 0, 2.48), "#ffffff", sides=36, rough=.5, bevel=.05)
    for i in range(18):
        a = i * math.pi / 9; k.sphere(.13, (1.5 * math.cos(a), 1.5 * math.sin(a), 1.62), "#ffffff", rough=.5); k.sphere(.09, (1.53 * math.cos(a + .17), 1.53 * math.sin(a + .17), 1.2 + .14 * (i % 3)), ("#ef4444", "#3b82f6", "#facc15", "#22c55e")[i % 4], rough=.4)
    for i in range(12):
        a = i * math.pi / 6; k.sphere(.1, (1.0 * math.cos(a), 1.0 * math.sin(a), 2.42), "#ffffff", rough=.5); k.sphere(.1, (1.25 * math.cos(a + .2), 1.25 * math.sin(a + .2), 1.85), "#e8323c", rough=.25)
    for i in range(5):
        a = i * 2 * math.pi / 5 + math.pi / 2; k.cyl(.065, .62, (.62 * math.cos(a), .62 * math.sin(a), 2.82), ("#ef4444", "#3b82f6", "#facc15", "#22c55e", "#a855f7")[i], sides=12, bevel=0)


def flame(k):
    q = k.sphere(.12, (0, 0, .18), "#ffb01f", rough=.4, emit=5.0); q.scale = (1, 1, 1.75); q = k.sphere(.065, (0, 0, .13), "#fff6c8", rough=.4, emit=8.0); q.scale = (1, 1, 1.5)


def match(k):
    k.box((.09, .09, 1.7), (0, 0, .85), "#e0b070", bevel=.01); k.sphere(.09, (0, 0, 1.72), "#d9332b"); q = k.sphere(.14, (0, 0, 1.94), "#ffb01f", rough=.4, emit=5.0); q.scale = (1, 1, 1.75)


def poof(k):
    """a round cartoon cloud with gold sparks: grow and hide it to swap two things"""
    r = random.Random(11)
    for i in range(34):
        z = 1 - 2 * (i + .5) / 34; a = i * 2.4; R = math.sqrt(1 - z * z); s = r.uniform(.62, .95)
        k.sphere(s, (1.7 * R * math.cos(a), 1.7 * R * math.sin(a), 2.3 + 1.6 * z), ("#ffffff", "#fff3d0", "#ffe3f0")[i % 3], rough=.9, emit=.22)
    k.sphere(1.9, (0, 0, 2.3), "#fffaf0", rough=.9, emit=.22)
    for i in range(14):
        a = i * 2.4; z = 2.3 + 2.4 * math.sin(i * 1.7); R = 2.9; k.sphere(.16, (R * math.cos(a), R * math.sin(a), z), "#ffd23c", emit=1.4)


def statue(k):
    """a gold Milo, hands on hips, on a marble block"""
    k.box((3.4, 3.0, .5), (0, 0, .25), "#f4efe4", bevel=.06); k.box((2.8, 2.4, 2.0), (0, 0, 1.4), "#fffdf6", bevel=.06); k.box((3.2, 2.8, .35), (0, 0, 2.5), "#f4efe4", bevel=.06); z = 2.68; g = dict(rough=.22, bevel=.08)
    for s in (-1, 1):
        k.box((.96, .96, 2.0), (s * .5, 0, z + 1.0), GOLD, **g); k.box((.9, .9, 1.25), (s * 1.62, 0, z + 3.35), GOLD, rot=(0, s * 34, 0), **g); k.box((.86, .86, 1.2), (s * 1.6, .2, z + 2.55), GOLD, rot=(0, s * -36, 0), **g); k.sphere(.07, (s * .34, .62, z + 4.72), "#5a3a10")
    k.box((2.0, 1.0, 2.0), (0, 0, z + 3.0), GOLD, **g); k.cyl(.64, 1.2, (0, 0, z + 4.62), GOLD, sides=28, rough=.22, bevel=.18); k.box((.8, .05, .07), (0, .63, z + 4.45), "#5a3a10", bevel=0)
    k.cyl(.8, .1, (0, .1, z + 5.12), GOLD, sides=28, rough=.22); q = k.sphere(.66, (0, 0, z + 5.12), GOLD, rough=.22); q.scale = (1, 1, .75); k.cyl(.05, .35, (0, 0, z + 5.75), GOLD, bevel=0); k.box((1.7, .28, .07), (0, 0, z + 5.95), GOLD, rot=(0, 0, 24), **g)


def carpet(k):
    """a rolled out end of red carpet that leads nowhere"""
    k.box((4.4, 9.0, .06), (0, 0, .05), "#c0271f", bevel=0, rough=.95)
    for s in (-1, 1):
        k.box((.3, 9.0, .07), (s * 1.95, 0, .055), GOLD, bevel=0, rough=.6)


def shadow(k):
    """Milo's long shadow on the floor (feet at the origin, falls toward +y), soft purple"""
    m = bpy.data.materials.new("sh_shadow"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); x = nt.nodes.new("ShaderNodeMixShader"); t = nt.nodes.new("ShaderNodeBsdfTransparent"); e = nt.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value = (.035, .012, .09, 1); x.inputs[0].default_value = .62; nt.links.new(t.outputs[0], x.inputs[1]); nt.links.new(e.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs[0]); m.surface_render_method = "BLENDED"
    w = lambda y: 1 + .045 * y; pts = [(1, -.4), (1, 2.6), (2, 2.6), (2, 5.2), (.62, 5.2), (.62, 6.5), (1.0, 6.5), (.62, 7.4), (.1, 7.6), (.1, 7.9), (.9, 7.9), (.9, 8.1)]
    v = [(a * w(b), b, 0) for a, b in pts] + [(-a * w(b), b, 0) for a, b in reversed(pts)]; ob = mesh(k, "sh_shadow", v, [tuple(range(len(v)))], m, smooth=False); ob.visible_shadow = False


def gifts(k):
    for x, y, s, c, b, w in ((0, 0, 1.5, "#2f8fe6", "#ffffff", 8), (1.6, .3, 1.1, "#ffd23c", "#d9332b", -12), (.3, .2, .9, "#ff7eb0", "#ffffff", 20)):
        z = 1.5 if s == .9 else 0; k.box((s, s, s), (x, y, z + s / 2), c, rot=(0, 0, w), bevel=.05, rough=.4); k.box((s * 1.02, .2, s * 1.02), (x, y, z + s / 2), b, rot=(0, 0, w), bevel=.01); k.box((.2, s * 1.02, s * 1.02), (x, y, z + s / 2), b, rot=(0, 0, w), bevel=.01)
        for q in (-1, 1):
            k.torus(.2, .06, (x + q * .2, y, z + s + .14), b, rot=(90, 0, 0), seg=16, ring=6)


NAMES = "potato potatoes ball sandwich duck podium bub_quack bub_quack2 bub_duck bub_catch pool umbrella sign sign_trade sign_socks sign_cat door book_flat book_hand page cake flame match poof statue carpet gifts shadow".split()
