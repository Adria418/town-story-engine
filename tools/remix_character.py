"""Make new characters WITHOUT Roblox installed: paint clothes straight onto the body and add simple hats.

    python tools/remix_character.py            builds every character in OUTFITS below
    python tools/remix_character.py officer    builds just this one

Each outfit starts from a built character (its body shape, face and hair), then paints the shirt and pants
with a small "paint" function that gets every point of the body (which part, where, which way it faces) and
returns a colour. So stripes, badges, short sleeves and belts are a few lines each. Hats are built from boxes
and cylinders (the same Mesh kit as the noob's propeller cap).

Roblox space here: x right (the character's left is -x), y up, the character faces -z. Body parts are 2 x 2 x 1
(torso) and 1 x 2 x 1 (arms, legs), centred on their own origin.
"""
import json
import os
import shutil
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from make_noob import Mesh  # noqa: E402

AV = os.path.join(ROOT, "assets", "avatars_classic")
SKIN = dict(light="#F5CDB0", fair="#EAB892", tan="#D49A6A", brown="#A8693F", dark="#6B4226", yellow="#F5CD30")


def rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


# ---------------------------------------------------------------- painting
def paint_body(data, paint, base_img):
    """Rasterise every body triangle in UV space; paint(part, pos[N,3], nrm[N,3]) -> [N,3] colours (NaN = keep)."""
    im = np.array(base_img.convert("RGBA")).astype(float)
    H, W = im.shape[:2]
    for name in ("Torso", "Left Arm", "Right Arm", "Left Leg", "Right Leg"):
        p = data["parts"][name]
        V, N, UV = np.array(p["verts"]), np.array(p["normals"]), np.array(p["uvs"])
        for f in p["faces"]:
            uv = UV[f] * [W, H]
            x0, y0 = np.floor(uv.min(0)).astype(int) - 1
            x1, y1 = np.ceil(uv.max(0)).astype(int) + 1
            x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W - 1), min(y1, H - 1)
            if x1 <= x0 or y1 <= y0:
                continue
            xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
            a, b, c = uv
            den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(den) < 1e-9:
                continue
            l1 = ((b[1] - c[1]) * (xs - c[0]) + (c[0] - b[0]) * (ys - c[1])) / den
            l2 = ((c[1] - a[1]) * (xs - c[0]) + (a[0] - c[0]) * (ys - c[1])) / den
            l3 = 1 - l1 - l2
            e = -1.5 / max(abs(den) ** .5, 1)             # grow a little so seams don't show
            m = (l1 >= e) & (l2 >= e) & (l3 >= e)
            if not m.any():
                continue
            L = np.stack([l1[m], l2[m], l3[m]], 1)
            pos = L @ V[f]
            nrm = L @ N[f]
            col = paint(name, pos, nrm)
            ok = ~np.isnan(col[:, 0])
            yy, xx = (ys[m] - .5).astype(int)[ok], (xs[m] - .5).astype(int)[ok]
            im[yy, xx, :3] = col[ok]
            im[yy, xx, 3] = 255
    return Image.fromarray(im.clip(0, 255).astype(np.uint8))


def fill(n, c):
    return np.tile(rgb(c), (n, 1))


def keep(n):
    return np.full((n, 3), np.nan)


def where(cond, a, b):
    return np.where(cond[:, None], a, b)


FRONT = lambda nrm: nrm[:, 2] < -.6          # noqa: E731  (the character faces -z)
BACK = lambda nrm: nrm[:, 2] > .6            # noqa: E731


def outfit(shirt, pants, skin, sleeves="long", shoes=None, extra=None):
    """A paint function: plain shirt + pants, optional short sleeves / shoes, then extra(part,pos,nrm,col)."""
    def paint(part, pos, nrm):
        n = len(pos)
        if part == "Torso":
            col = fill(n, shirt)
        elif "Arm" in part:
            col = fill(n, shirt)
            if sleeves == "short":
                col = where(pos[:, 1] < .25, fill(n, skin), col)
            elif sleeves == "none":
                col = fill(n, skin)
        else:
            col = fill(n, pants)
            if shoes:
                col = where(pos[:, 1] < -.75, fill(n, shoes), col)
        if extra:
            col = extra(part, pos, nrm, col)
        return col
    return paint


# ---------------------------------------------------------------- hats (head-local: head centre at 0, top at ~.6)
def swatches(cols):
    tex = Image.new("RGBA", (16 * len(cols), 16))
    for i, c in enumerate(cols):
        tex.paste(tuple(int(v) for v in rgb(c)) + (255,), (i * 16, 0, i * 16 + 16, 16))
    return tex


class HatMesh(Mesh):
    def __init__(self, ncols):
        super().__init__()
        self.ncols = ncols

    def tri(self, a, b, c, na, nb, nc, s):
        super().tri(a, b, c, na, nb, nc, s)
        self.uv[-3:] = [((s + .5) / self.ncols, .5)] * 3


def hat_police():
    cols = ["#1B2A4A", "#111111", "#E8C547"]
    m = HatMesh(len(cols))
    m.cyl([0, .48, 0], .66, .34, 0, seg=32)                 # crown
    m.box([0, .5, -.66], [.9, .06, .42], 1, rot_x=-.25)     # black visor
    m.box([0, .66, -.665], [.22, .2, .04], 2)               # gold badge
    m.box([0, .5, -.6], [1.1, .06, .1], 1)                   # band
    return m, cols


def hat_fire():
    cols = ["#C8231B", "#F5CD30", "#8E1812"]
    m = HatMesh(len(cols))
    m.dome([0, .35, 0], .7, .75, seg=32, rings=8, panel=lambda a: 0)
    m.cyl([0, .33, .0], .92, .06, 0, seg=32)                 # wide brim
    m.box([0, .62, -.66], [.36, .36, .06], 1)               # yellow shield
    m.box([0, .85, 0], [.12, .14, 1.35], 2)                  # comb ridge
    return m, cols


def hat_chef():
    cols = ["#FFFFFF", "#E9E9E9"]
    m = HatMesh(len(cols))
    m.cyl([0, .42, 0], .64, .55, 1, seg=32)                  # band
    for x, z in ((0, 0), (.32, .18), (-.32, .18), (.3, -.22), (-.3, -.22), (0, .35), (0, -.35)):
        m.dome([x, .95, z], .42, .9, seg=20, rings=6, panel=lambda a: 0)
    return m, cols


def hat_cap(color, brim):
    cols = [color, brim]
    m = HatMesh(len(cols))
    m.dome([0, .27, 0], .675, .62, seg=32, rings=8, panel=lambda a: 0)
    m.box([0, .29, -.74], [.92, .07, .56], 1, rot_x=-.1)
    return m, cols


def hat_antenna():
    cols = ["#9AA3AD", "#E8392B"]
    m = HatMesh(len(cols))
    m.cyl([0, .55, 0], .05, .45, 0)
    m.dome([0, 1.0, 0], .13, 1.0, seg=12, rings=4, panel=lambda a: 0)
    m.box([.62, 0, 0], [.12, .4, .4], 0)                     # ear bolts
    m.box([-.62, 0, 0], [.12, .4, .4], 0)
    return m, cols


# ---------------------------------------------------------------- the outfits
def jam_shirt(part, pos, nrm, col):
    if part == "Torso" or "Arm" in part:
        d = pos[:, 0] + pos[:, 1] * .8 if part == "Torso" else pos[:, 1]
        col = where(np.abs(d) < .22, fill(len(pos), "#F5CD30"), col)
        col = where((np.abs(d) >= .22) & (np.abs(d) < .3), fill(len(pos), "#111111"), col)
    return col


def police_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        f = FRONT(nrm)
        col = where(f & (np.hypot(pos[:, 0] + .5, pos[:, 1] - .45) < .17), fill(n, "#E8C547"), col)  # badge
        col = where(f & (np.abs(pos[:, 0]) < .06) & (pos[:, 1] > -.8), fill(n, "#0F1B33"), col)        # buttons line
        col = where(pos[:, 1] < -.75, fill(n, "#111111"), col)                                          # belt
        col = where((pos[:, 1] < -.75) & f & (np.abs(pos[:, 0]) < .16),
                    fill(n, "#C9CED6"), col)
    return col


def fire_extra(part, pos, nrm, col):
    n = len(pos)
    band = lambda y0: (pos[:, 1] > y0 - .09) & (pos[:, 1] < y0 + .09)  # noqa: E731
    if part == "Torso":
        col = where(band(-.45), fill(n, "#F5CD30"), col)
        col = where(band(-.45) & (np.abs((pos[:, 1] + .45)) < .03), fill(n, "#D9DDE2"), col)
        col = where(FRONT(nrm) & (np.abs(pos[:, 0]) < .07), fill(n, "#2A2A2A"), col)
    elif "Arm" in part:
        col = where(band(-.55), fill(n, "#F5CD30"), col)
    else:
        col = where(band(-.3), fill(n, "#F5CD30"), col)
    return col


def chef_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        f = FRONT(nrm)
        for x in (-.32, .32):
            for y in (.45, 0, -.45):
                col = where(f & (np.hypot(pos[:, 0] - x, pos[:, 1] - y) < .08), fill(n, "#2A2A2A"), col)
        col = where(f & (pos[:, 1] > .7) & (np.abs(pos[:, 0]) < .45), fill(n, "#E8392B"), col)  # red neckerchief
    return col


def coach_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        f = FRONT(nrm)
        col = where(f & (pos[:, 1] > .55) & (np.abs(pos[:, 0]) < .3) & (pos[:, 1] > 1.0 - np.abs(pos[:, 0]) * 1.5 - .3),
                    fill(n, "#FFFFFF"), col)                                                  # white collar V
        # whistle on a cord: cord down the chest, silver whistle
        cord = f & (np.abs(np.abs(pos[:, 0]) - (1 - pos[:, 1]) * .35) < .035) & (pos[:, 1] > .1)
        col = where(cord, fill(n, "#111111"), col)
        col = where(f & (np.hypot(pos[:, 0], pos[:, 1] - .05) < .12), fill(n, "#C9CED6"), col)
    elif "Leg" in part:
        col = where((np.abs(pos[:, 0] - np.sign(pos[:, 0]) * .45) < .07) & (np.abs(nrm[:, 0]) > .6),
                    fill(n, "#FFFFFF"), col)                                                  # side stripes
    return col


def grandpa_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        f = FRONT(nrm)
        col = where(f & (np.abs(pos[:, 0]) < .22), fill(n, "#F2EFE6"), col)                  # shirt under cardigan
        col = where(f & (np.abs(pos[:, 0]) < .05) & (pos[:, 1] > .3), fill(n, "#8E1812"), col)  # tie
        for y in (.3, -.1, -.5):
            col = where(f & (np.hypot(pos[:, 0] + .3, pos[:, 1] - y) < .06), fill(n, "#3B2A1A"), col)
    return col


def robot_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        f = FRONT(nrm)
        panel = f & (np.abs(pos[:, 0]) < .55) & (np.abs(pos[:, 1] - .05) < .5)
        col = where(panel, fill(n, "#3A4250"), col)
        for i, c in enumerate(("#E8392B", "#F5CD30", "#2E9E3A")):
            col = where(panel & (np.hypot(pos[:, 0] - (i - 1) * .3, pos[:, 1] - .25) < .1), fill(n, c), col)
        col = where(panel & (np.abs(pos[:, 1] + .2) < .05) & (np.abs(pos[:, 0]) < .4), fill(n, "#4FD1E8"), col)
    col = where(np.abs(pos[:, 1]) < .04, fill(n, "#6B7480"), col)                             # joint lines
    return col


def baby_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        f = FRONT(nrm)
        col = where(f & (pos[:, 1] > .45) & (np.abs(pos[:, 0]) < .55), fill(n, "#FFFFFF"), col)  # bib
        col = where(f & (np.hypot(pos[:, 0], pos[:, 1] - .7) < .12), fill(n, "#F2A7C3"), col)
    return col


OUTFITS = {
    "desmond": dict(like="dad", role="Desmond, the funny Jamaican neighbour", height=1.15, skin="dark",
                    paint=lambda s: outfit("#1F8F3A", "#2B2B2B", s, sleeves="short", shoes="#F2F2F2", extra=jam_shirt),
                    hat=lambda: hat_cap("#1F8F3A", "#F5CD30")),
    "officer": dict(like="dad", role="police officer", height=1.15, skin="tan",
                    paint=lambda s: outfit("#24406E", "#1B2A4A", s, shoes="#111111", extra=police_extra),
                    hat=hat_police),
    "firefighter": dict(like="dad", role="firefighter", height=1.15, skin="brown",
                        paint=lambda s: outfit("#C8231B", "#C8231B", s, shoes="#111111", extra=fire_extra),
                        hat=hat_fire),
    "chef": dict(like="dad", role="chef", height=1.15, skin="light",
                 paint=lambda s: outfit("#FFFFFF", "#2A2A2A", s, shoes="#111111", extra=chef_extra),
                 hat=hat_chef),
    "coach": dict(like="dad", role="gym coach with a whistle", height=1.15, skin="fair",
                  paint=lambda s: outfit("#E8392B", "#1E3A8A", s, sleeves="short", shoes="#F2F2F2", extra=coach_extra),
                  hat=lambda: hat_cap("#1E3A8A", "#1E3A8A")),
    "grandpa": dict(like="gary", role="grandpa (cardigan and tie)", height=1.1, skin="light", keep_hair=True, grey_hair=True,
                    paint=lambda s: outfit("#7A5A3A", "#5A5F66", s, shoes="#3B2A1A", extra=grandpa_extra)),
    "baby": dict(like="ben", role="baby sibling in a onesie", height=.8, skin="fair", bald=True,
                 paint=lambda s: outfit("#8EC9F2", "#8EC9F2", s, sleeves="short", shoes="#FFFFFF", extra=baby_extra)),
    "robot": dict(like="ben", role="robot kid", height=1.0, skin="#B8C0CA", bald=True,
                  paint=lambda s: outfit("#B8C0CA", "#8C95A1", s, sleeves="none", shoes="#3A4250", extra=robot_extra),
                  hat=hat_antenna),
}


# ---------------------------------------------------------------- batch 2
def hat_pirate():
    cols = ["#1A1A1A", "#FFFFFF", "#E8C547"]
    m = HatMesh(len(cols))
    m.cyl([0, .45, 0], .66, .32, 0, seg=32)                   # crown
    m.box([0, .52, 0], [1.9, .1, 1.1], 0)                      # wide brim
    m.box([0, .72, -.5], [1.7, .45, .1], 0, rot_x=-.2)         # front flap up
    m.box([0, .76, -.57], [.24, .24, .04], 1)                  # white skull
    m.box([0, .53, -.56], [1.72, .05, .04], 2)                 # gold trim
    return m, cols


def eyepatch():
    cols = ["#111111"]
    m = HatMesh(1)
    m.box([.2, .08, -.62], [.3, .28, .05], 0)                  # the patch
    m.box([0, .2, -.61], [1.25, .05, .03], 0, rot_x=0)         # strap
    return m, cols


def shades():
    cols = ["#111111", "#E8C547"]
    m = HatMesh(len(cols))
    for x in (-.22, .22):
        m.box([x, .08, -.62], [.34, .2, .05], 0)
    m.box([0, .14, -.62], [.9, .05, .05], 1)
    return m, cols


def crown():
    cols = ["#E8C547", "#E8392B", "#2F6FE4"]
    m = HatMesh(len(cols))
    m.cyl([0, .48, 0], .6, .22, 0, seg=24)
    import math
    for i in range(8):
        a = 2 * math.pi * i / 8
        m.box([.55 * math.sin(a), .8, -.55 * math.cos(a)], [.16, .26, .16], 0)
    m.box([0, .59, -.6], [.16, .14, .05], 1)
    m.box([.35, .59, -.48], [.12, .12, .05], 2)
    m.box([-.35, .59, -.48], [.12, .12, .05], 2)
    return m, cols


def cowboy_hat():
    cols = ["#8B5A2B", "#3B2A1A"]
    m = HatMesh(len(cols))
    m.cyl([0, .38, 0], 1.05, .07, 0, seg=32)                    # wide brim
    m.cyl([0, .44, 0], .6, .45, 0, seg=32)                      # crown
    m.cyl([0, .44, 0], .615, .1, 1, seg=32)                     # band
    return m, cols


def ninja_hood():
    cols = ["#1A1A1A", "#C8231B"]
    m = HatMesh(len(cols))
    m.dome([0, .42, 0], .66, .6, seg=32, rings=8, panel=lambda a: 0)   # top of the hood
    m.box([0, -.29, 0], [1.28, .5, 1.25], 0)                   # mask over mouth and chin
    m.box([0, .5, 0], [1.3, .12, 1.27], 1)                      # red headband
    m.box([.15, .5, .72], [.12, .4, .06], 1, rot_x=.4)           # band tails at the back
    m.box([-.1, .48, .74], [.12, .4, .06], 1, rot_x=.6)
    return m, cols


def antennas():
    cols = ["#7CE04A", "#F5CD30"]
    m = HatMesh(len(cols))
    for x in (-.3, .3):
        m.box([x * 1.3, .78, 0], [.07, .5, .07], 0, rot_y=0)
        m.dome([x * 1.6, 1.05, 0], .14, 1.0, seg=12, rings=4, panel=lambda a: 1)
        m.dome([x * 1.6, 1.05, 0], .14, -1.0, seg=12, rings=4, panel=lambda a: 1)
    return m, cols


def cape(color):
    def fn():
        m = HatMesh(1)
        m.box([0, -.25, .6], [1.9, 2.4, .06], 0, rot_x=.12)
        m.box([0, .95, .45], [1.9, .12, .3], 0)
        return m, [color]
    return fn


def pirate_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        f = FRONT(nrm)
        col = where(f & (np.abs(pos[:, 0]) < .3) & (pos[:, 1] > 1 - np.abs(pos[:, 0]) * 2 - .5), fill(n, "#E8392B"), col)
        col = where((pos[:, 1] < -.55) & (pos[:, 1] > -.8), fill(n, "#3B2A1A"), col)              # belt
        col = where(f & (pos[:, 1] < -.55) & (pos[:, 1] > -.8) & (np.abs(pos[:, 0]) < .15), fill(n, "#E8C547"), col)
    elif "Arm" in part:
        col = where(((pos[:, 1] * 4).astype(int) % 2 == 0), fill(n, "#FFFFFF"), fill(n, "#E8392B"))  # striped sleeves
        col = where(pos[:, 1] < -.75, fill(n, SKIN["tan"]), col)
    return col


def zombie_extra(part, pos, nrm, col):
    n = len(pos)
    rag = np.sin(pos[:, 0] * 23 + pos[:, 2] * 17) * .12
    if part == "Torso":
        col = where(pos[:, 1] < -.7 + rag, fill(n, "#7FA36A"), col)                         # torn hem shows skin
        col = where(FRONT(nrm) & (np.hypot(pos[:, 0] - .35, pos[:, 1] - .2) < .14), fill(n, "#7FA36A"), col)  # hole
        col = where(FRONT(nrm) & (np.hypot(pos[:, 0] + .3, pos[:, 1] + .2) < .1), fill(n, "#5B3A29"), col)   # stain
    elif "Arm" in part:
        col = where(pos[:, 1] < .1 + rag, fill(n, "#7FA36A"), col)
    else:
        col = where(pos[:, 1] < -.35 + rag, fill(n, "#7FA36A"), col)                       # ripped shorts
    return col


def rich_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        f = FRONT(nrm)
        col = where(f & (np.abs(pos[:, 0]) < .3), fill(n, "#111111"), col)                 # black shirt
        col = where(f & (np.abs(pos[:, 0]) < .3) & (np.abs(pos[:, 0]) > .22), fill(n, "#B8932F"), col)
        chain = f & (np.abs(np.hypot(pos[:, 0], pos[:, 1] - 1.0) - .6) < .05) & (pos[:, 1] < .9)
        col = where(chain, fill(n, "#FFD84D"), col)                                        # gold chain
        col = where(f & (np.hypot(pos[:, 0], pos[:, 1] - .35) < .14), fill(n, "#FFD84D"), col)
    return col


def ninja_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        col = where((pos[:, 1] < -.5) & (pos[:, 1] > -.75), fill(n, "#C8231B"), col)       # red sash
        col = where(FRONT(nrm) & (np.abs(pos[:, 0] + pos[:, 1] * .5) < .06), fill(n, "#333333"), col)
    elif "Leg" in part:
        col = where(pos[:, 1] < -.5, fill(n, "#333333"), col)                              # wraps
    elif "Arm" in part:
        col = where(pos[:, 1] < -.5, fill(n, "#333333"), col)
    return col


def hero_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        f = FRONT(nrm)
        x, y = pos[:, 0], pos[:, 1] - .2
        disc = f & (np.hypot(x, y) < .45)
        col = where(disc, fill(n, "#F5CD30"), col)
        bolt = disc & (((np.abs(x + y * .35 - .02) < .09) & (y > 0)) | ((np.abs(x + y * .35 + .02) < .09) & (y <= 0))
                       | (np.abs(y) < .05) & (np.abs(x) < .14))
        col = where(bolt, fill(n, "#E8392B"), col)
        col = where((pos[:, 1] < -.6) & (pos[:, 1] > -.8), fill(n, "#F5CD30"), col)        # belt
    elif "Arm" in part:
        col = where(pos[:, 1] < -.5, fill(n, "#E8392B"), col)                              # gloves
    else:
        col = where(pos[:, 1] < -.4, fill(n, "#E8392B"), col)                              # boots
    return col


def alien_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        f = FRONT(nrm)
        col = where(np.abs(pos[:, 1] - .55) < .07, fill(n, "#7CE04A"), col)
        col = where(f & (np.hypot(pos[:, 0], pos[:, 1] + .1) < .3), fill(n, "#7C3AED"), col)
        col = where(f & (np.hypot(pos[:, 0], pos[:, 1] + .1) < .14), fill(n, "#C4B5FD"), col)
    elif "Leg" in part:
        col = where(np.abs(pos[:, 1] + .2) < .06, fill(n, "#7CE04A"), col)
    return col


def king_extra(part, pos, nrm, col):
    n = len(pos)
    spots = (np.sin(pos[:, 0] * 30) * np.sin(pos[:, 1] * 30 + pos[:, 2] * 30) > .85)
    if part == "Torso":
        f = FRONT(nrm)
        col = where(f & (np.abs(pos[:, 0]) < .35), fill(n, "#F2EFE6"), col)               # fur front
        col = where(f & (np.abs(pos[:, 0]) < .35) & spots, fill(n, "#111111"), col)
        col = where(pos[:, 1] > .75, fill(n, "#F2EFE6"), col)                              # fur collar
        col = where((pos[:, 1] > .75) & spots, fill(n, "#111111"), col)
        col = where(f & (np.abs(pos[:, 0]) < .35) & (np.abs(pos[:, 1] + .55) < .07), fill(n, "#E8C547"), col)
    elif "Arm" in part:
        col = where(pos[:, 1] < -.7, fill(n, "#F2EFE6"), col)                              # fur cuffs
    return col


def cowboy_extra(part, pos, nrm, col):
    n = len(pos)
    plaid = ((np.floor(pos[:, 0] * 4) + np.floor(pos[:, 1] * 4) + np.floor(pos[:, 2] * 4)) % 2 == 0)
    if part == "Torso" or "Arm" in part:
        col = where(plaid, fill(n, "#B3261E"), fill(n, "#E35D4F"))                         # red plaid
    if part == "Torso":
        f = FRONT(nrm)
        vest = (~f) | (np.abs(pos[:, 0]) > .3)
        col = where(vest, fill(n, "#8B5A2B"), col)                                         # brown vest
        col = where(f & (np.abs(pos[:, 0] - .55) < .12) & (np.abs(pos[:, 1] - .35) < .12), fill(n, "#E8C547"), col)  # star
        col = where((pos[:, 1] < -.6) & (pos[:, 1] > -.8), fill(n, "#3B2A1A"), col)
        col = where(f & (pos[:, 1] < -.6) & (pos[:, 1] > -.8) & (np.abs(pos[:, 0]) < .15), fill(n, "#C9CED6"), col)
    return col


OUTFITS.update({
    "pirate": dict(like="dad", role="pirate captain", height=1.15, skin="tan", keep_hair=True,
                   paint=lambda s: outfit("#F2EFE6", "#2B2B2B", s, shoes="#3B2A1A", extra=pirate_extra),
                   hat=hat_pirate, accs=[("Head", eyepatch)]),
    "zombie": dict(like="ben", role="zombie kid (friendly)", height=1.0, skin="#7FA36A", keep_hair=True,
                   paint=lambda s: outfit("#5B7FA3", "#5A4A3A", s, extra=zombie_extra)),
    "richkid": dict(like="jax", role="rich kid in a gold suit", height=1.0, skin="fair", keep_hair=True,
                    paint=lambda s: outfit("#D4A82F", "#D4A82F", s, shoes="#FFFFFF", extra=rich_extra),
                    accs=[("Head", shades)]),
    "ninja": dict(like="ben", role="ninja", height=1.05, skin="tan",
                  paint=lambda s: outfit("#1A1A1A", "#1A1A1A", s, extra=ninja_extra), hat=ninja_hood),
    "hero": dict(like="dad", role="superhero (lightning bolt)", height=1.15, skin="fair", keep_hair=True,
                 paint=lambda s: outfit("#2F6FE4", "#2F6FE4", s, extra=hero_extra),
                 accs=[("Torso", cape("#E8392B"))]),
    "alien": dict(like="ben", role="friendly alien", height=1.0, skin="#7CE04A",
                  paint=lambda s: outfit("#C9CED6", "#C9CED6", s, shoes="#7C3AED", extra=alien_extra),
                  hat=antennas),
    "king": dict(like="gary", role="the king", height=1.15, skin="light", keep_hair=True, grey_hair=True,
                 paint=lambda s: outfit("#9B1B30", "#5A1424", s, shoes="#111111", extra=king_extra),
                 hat=crown, accs=[("Torso", cape("#9B1B30"))]),
    "cowboy": dict(like="dad", role="cowboy sheriff", height=1.15, skin="brown",
                   paint=lambda s: outfit("#B3261E", "#3B5B8C", s, shoes="#5A3A1A", extra=cowboy_extra),
                   hat=cowboy_hat),
})


# ---------------------------------------------------------------- the grey town
def scarf():
    m = HatMesh(2)
    m.box([0, .98, 0], [2.15, .36, 1.18], 0)                    # wrapped round the neck
    m.box([.45, .35, -.57], [.42, 1.05, .1], 0, rot_x=-.05)      # the hanging end
    m.box([.45, -.15, -.6], [.42, .08, .1], 1)                   # fringe
    return m, ["#FACC15", "#EAB308"]


def pacifier():
    m = HatMesh(1)
    m.box([0, -.2, -.63], [.44, .26, .06], 0)                   # shield
    m.box([0, -.2, -.69], [.12, .12, .08], 0)                   # knob
    m.box([0, -.2, -.76], [.3, .3, .05], 0)                      # ring
    return m, ["#3B82F6"]


def top_hat_red():
    m = HatMesh(2)
    m.cyl([0, .42, 0], .9, .07, 0, seg=32)                      # brim
    m.cyl([0, .45, 0], .52, .85, 0, seg=32)                     # tall crown
    m.cyl([0, .5, 0], .535, .16, 1, seg=32)                     # black band
    return m, ["#DC2626", "#111111"]


OUTFITS.update({
    "mom_scarf": dict(like="mom", role="mom with a yellow scarf (the grey town)", height=1.15, skin="light",
                      keep_hair=True, accs=[("Torso", scarf)]),
    "baby_paci": dict(like="baby", role="little brother with a blue pacifier", height=.8, skin="fair",
                      accs=[("Head", pacifier)]),
    "tophat": dict(like="ben", role="the boy in the red top hat (50 years ago)", height=1.0, skin="light",
                   hat=top_hat_red),
})


# ---------------------------------------------------------------- the yellow glasses story
def yellow_glasses(y=.12, w=.3):
    def fn():
        m = HatMesh(2)
        for x in (-w, w):
            m.box([x, y, -.63], [.42, .3, .05], 0)                 # frame
            m.box([x, y, -.655], [.3, .19, .02], 1)                # dark lens
        m.box([0, y + .05, -.63], [.2, .06, .05], 0)                # bridge
        for x in (-.62, .62):
            m.box([x, y + .05, -.3], [.05, .06, .65], 0)            # arms back to the ears
        return m, ["#FACC15", "#334155"]
    return fn


def mustache():
    m = HatMesh(1)
    m.box([0, -.08, -.625], [.5, .12, .06], 0)
    for x in (-.28, .28):
        m.box([x, -.12, -.62], [.16, .14, .06], 0, rot_y=0)
    return m, ["#3B2A1A"]


OUTFITS.update({
    "noob_glasses": dict(like="noob", role="Milo in his yellow glasses (the freezing eyes story)", height=1.0,
                         skin="yellow", keep_hair=True, accs=[("Head", yellow_glasses(.08, .33))]),
    "mom_glasses": dict(like="mom", role="mom in yellow glasses (she has the freezing eyes too)", height=1.16,
                        skin="light", keep_hair=True, accs=[("Head", yellow_glasses())]),
    "noob_baby": dict(like="noob", role="baby Milo at his first birthday (no glasses)", height=.72, skin="yellow",
                      keep_hair=True),
    "dad_stache": dict(like="dad", role="dad with a mustache (followed them for 11 years with the cake)", height=1.2,
                       skin="light", keep_hair=True, accs=[("Head", mustache)]),
})


# ---------------------------------------------------------------- Mila: Milo's partner, the girl noob
def mila_bow():
    """A big red bow on top of a teal headband, two blocky brown pigtails with yellow ties (her propeller cap)."""
    cols = ["#E8392B", "#B91C1C", "#14B8A6", "#7A4A24", "#F5CD30"]
    m = HatMesh(len(cols))
    m.box([0, .6, 0], [1.3, .12, .42], 2)                       # headband over the top
    for sx in (1, -1):
        m.box([sx * .63, .3, 0], [.1, .62, .42], 2)              # headband down the sides
    for sx in (1, -1):                                           # the two big loops
        m.box([sx * .36, .86, -.02], [.6, .42, .28], 0, rot_y=0, rot_x=0)
        m.box([sx * .62, .86, -.02], [.14, .5, .3], 1)           # loop ends (darker)
        m.box([sx * .22, .62, -.05], [.16, .36, .14], 0, rot_x=.3)   # ribbon tails hanging down
    m.box([0, .86, -.02], [.24, .3, .32], 1)                      # the knot
    for sx in (1, -1):                                           # pigtails
        m.box([sx * .82, -.05, .18], [.32, .7, .34], 3)
        m.box([sx * .78, .33, .18], [.36, .14, .38], 4)           # yellow hair tie
    m.box([0, .38, .3], [1.25, .5, .7], 3)                        # hair at the back of the head
    return m, cols


OUTFITS.update({
    "mila": dict(like="noob", role="Mila, Milo's best friend (the girl noob: big red bow, pink and teal)", height=1.0,
                 skin="yellow", own_face=True,
                 paint=lambda s: outfit("#EC4899", "#14B8A6", s, sleeves="none"),
                 hat=mila_bow),
})


# ---------------------------------------------------------------- teens / students (20)
def specs(col, frame="#111111", y=.1, w=.3, round_=False):
    """Plain glasses in any colour (round_: little round lenses)."""
    def fn():
        m = HatMesh(2)
        for x in (-w, w):
            if round_:
                m.cyl([x, y - .13, -.63], .17, .26, 0, seg=14)
            else:
                m.box([x, y, -.63], [.4, .26, .05], 0)
            m.box([x, y, -.66], [.28, .16, .02], 1)
        m.box([0, y + .04, -.63], [.2, .05, .05], 0)
        for x in (-.62, .62):
            m.box([x, y + .04, -.3], [.05, .05, .65], 0)
        return m, [frame, col]
    return fn


def headset():
    m = HatMesh(3)
    m.box([0, .8, 0], [1.4, .12, .22], 0)                         # band over the hair
    for x in (-.66, .66):
        m.box([x, .4, 0], [.1, .8, .22], 0)
        m.box([x * 1.03, .02, 0], [.22, .5, .5], 1)               # ear cups
    m.box([-.5, -.25, -.4], [.06, .06, .55], 0, rot_y=.5)           # mic boom
    m.box([-.28, -.3, -.66], [.14, .12, .12], 2)
    return m, ["#1F2937", "#7C3AED", "#22D3EE"]


def big_headphones(c1, c2):
    def fn():
        m = HatMesh(2)
        m.box([0, .82, 0], [1.45, .16, .3], 0)
        for x in (-.7, .7):
            m.box([x, .45, 0], [.12, .75, .3], 0)
            m.cyl([x * 1.02, -.25, 0], .34, .55, 1, seg=16) if False else m.box([x * 1.04, .05, 0], [.3, .62, .62], 1)
        return m, [c1, c2]
    return fn


def beanie(c1, c2):
    def fn():
        m = HatMesh(2)
        m.dome([0, .22, 0], .7, .72, seg=32, rings=8, panel=lambda a: 0)
        m.cyl([0, .12, 0], .72, .26, 1, seg=32)                    # folded cuff
        m.dome([0, .74, 0], .14, 1.0, seg=10, rings=4, panel=lambda a: 1)   # pom-pom
        return m, [c1, c2]
    return fn


def cap_back(c1, c2):
    def fn():
        m = HatMesh(2)
        m.dome([0, .27, 0], .675, .62, seg=32, rings=8, panel=lambda a: 0)
        m.box([0, .29, .74], [.92, .07, .56], 1, rot_x=.1)         # brim at the back
        return m, [c1, c2]
    return fn


def backpack(c1, c2):
    def fn():
        m = HatMesh(2)
        m.box([0, .05, .78], [1.3, 1.5, .55], 0)
        m.box([0, -.3, 1.08], [.9, .6, .12], 1)                    # front pocket
        for x in (-.55, .55):
            m.box([x, .55, -.02], [.2, .9, 1.06], 1)               # straps over the shoulders
        return m, [c1, c2]
    return fn


def beret(c):
    def fn():
        m = HatMesh(1)
        m.cyl([.1, .58, 0], .72, .16, 0, seg=28)
        m.dome([.1, .7, 0], .7, .25, seg=28, rings=5, panel=lambda a: 0)
        m.box([.1, .98, 0], [.06, .14, .06], 0)
        return m, [c]
    return fn


def headband(c, y=.42):
    def fn():
        m = HatMesh(1)
        m.cyl([0, y, 0], .66, .16, 0, seg=32)
        return m, [c]
    return fn


def bow_band(c1, c2):
    def fn():
        m = HatMesh(2)
        m.box([0, .66, 0], [1.3, .1, .3], 0)
        for x in (-.62, .62):
            m.box([x, .35, 0], [.08, .6, .3], 0)
        for x in (-.2, .2):
            m.box([x + .3, .8, -.1], [.32, .26, .16], 1)
        m.box([.3, .8, -.1], [.12, .16, .18], 0)
        return m, [c1, c2]
    return fn


def shades_up(c1, c2):
    def fn():
        m = HatMesh(2)
        for x in (-.24, .24):
            m.box([x, .62, -.38], [.36, .1, .26], 1, rot_x=-.6)
        m.box([0, .64, -.42], [.9, .06, .06], 0)
        return m, [c1, c2]
    return fn


def shako():
    m = HatMesh(3)
    m.cyl([0, .45, 0], .64, .8, 0, seg=28)
    m.cyl([0, .45, 0], .66, .1, 2, seg=28)
    m.box([0, .5, -.75], [.9, .07, .4], 0, rot_x=-.15)          # visor
    m.box([0, 1.35, -.45], [.16, .55, .16], 1)                   # plume
    m.box([0, .85, -.66], [.3, .3, .05], 2)                      # gold badge
    return m, ["#1E3A8A", "#FFFFFF", "#E8C547"]


def goggles_up():
    m = HatMesh(3)
    m.cyl([0, .38, 0], .665, .14, 0, seg=32)
    for x in (-.24, .24):
        m.box([x, .45, -.66], [.38, .26, .1], 1)
        m.box([x, .45, -.72], [.28, .17, .03], 2)
    return m, ["#1F2937", "#F97316", "#7DD3FC"]


def bandana(c):
    def fn():
        m = HatMesh(1)
        m.dome([0, .3, 0], .67, .5, seg=32, rings=6, panel=lambda a: 0)
        m.box([0, .3, .72], [.22, .22, .14], 0)                    # knot
        m.box([.08, .05, .8], [.16, .4, .06], 0, rot_x=.3)        # tails
        return m, [c]
    return fn


def mohawk(c):
    def fn():
        m = HatMesh(2)
        for i, z in enumerate((-.45, -.2, .05, .3, .52)):
            h = .5 - abs(i - 2) * .06
            m.box([0, .6 + h / 2, z], [.22, h, .2], 0)
        m.dome([0, .33, 0], .63, .5, seg=24, rings=5, panel=lambda a: 1)   # shaved sides
        return m, [c, "#3B2A1A"]
    return fn


def tiara():
    m = HatMesh(2)
    m.cyl([0, .62, 0], .6, .07, 0, seg=28)
    for i in range(5):
        x = -.36 + i * .18
        h = .22 if i == 2 else .14
        m.box([x, .7 + h / 2, -.5 + abs(x) * .3], [.07, h, .05], 0)
    m.box([0, .95, -.5], [.1, .1, .07], 1)
    return m, ["#F5D76E", "#EC4899"]


SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc",
       "8": "abcdefg", "9": "abcdfg"}


def digits(pos, text, x0, y0, w=.32, h=.6, t=.08):
    """Mask of 7-segment digits drawn on (x, y) of the front of a part: x0 = left edge, y0 = top."""
    x, y = pos[:, 0], pos[:, 1]
    m = np.zeros(len(pos), bool)
    for i, ch in enumerate(text):
        L = x0 + i * (w + .12)
        R, T, Bo, M = L + w, y0, y0 - h, y0 - h / 2
        box = lambda a, b, c, d: (x >= a) & (x <= b) & (y >= c) & (y <= d)  # noqa: E731
        seg = dict(a=box(L, R, T - t, T), d=box(L, R, Bo, Bo + t), g=box(L, R, M - t / 2, M + t / 2),
                   f=box(L, L + t, M, T), b=box(R - t, R, M, T), e=box(L, L + t, Bo, M), c=box(R - t, R, Bo, M))
        for k in SEG[ch]:
            m |= seg[k]
    return m


def mirror_x(part, pos):
    """Digits read right on the front: the character faces -z, so its front x runs the other way."""
    q = pos.copy()
    q[:, 0] = -q[:, 0]
    return q


def T(part, nrm):
    return (part == "Torso") & FRONT(nrm)


def jock_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        col = where(pos[:, 1] < -.82, fill(n, "#FFFFFF"), col)                     # white waistband
        col = where(FRONT(nrm) & (np.abs(pos[:, 0]) < .1), fill(n, "#FFFFFF"), col)  # zip
        col = where(FRONT(nrm) & (np.hypot(pos[:, 0] - .5, pos[:, 1] - .4) < .26), fill(n, "#FACC15"), col)  # letter patch
    elif "Arm" in part:
        col = where(pos[:, 1] < -.78, fill(n, "#B91C1C"), fill(n, "#F3F4F6"))       # white sleeves, red cuffs
    return col


def nerd_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        f = FRONT(nrm)
        v = f & (np.abs(pos[:, 0]) < (1 - pos[:, 1]) * .35) & (pos[:, 1] > .1)
        col = where(v, fill(n, "#FFFFFF"), col)                                     # V neck shirt
        col = where(f & (np.abs(pos[:, 0]) < .07) & (pos[:, 1] > .1) & (pos[:, 1] < .9), fill(n, "#B91C1C"), col)  # tie
        col = where(f & (np.abs(pos[:, 0] + .55) < .14) & (np.abs(pos[:, 1] - .45) < .2), fill(n, "#FFFFFF"), col)
        col = where(f & (np.abs(pos[:, 0] + .58) < .03) & (pos[:, 1] > .35) & (pos[:, 1] < .7), fill(n, "#2563EB"), col)  # pen
    elif "Arm" in part:
        col = fill(n, "#FFFFFF")
    return col


def gamer_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        f = FRONT(nrm)
        col = where(f & (np.abs(pos[:, 1] + .55) < .22) & (np.abs(pos[:, 0]) < .55), fill(n, "#5B21B6"), col)  # pocket
        pad = f & (np.abs(pos[:, 1] - .25) < .17) & (np.abs(pos[:, 0]) < .42)
        col = where(pad, fill(n, "#22D3EE"), col)                                   # controller logo
        col = where(pad & (np.hypot(pos[:, 0] - .22, pos[:, 1] - .25) < .07), fill(n, "#5B21B6"), col)
        col = where(pad & (np.abs(pos[:, 0] + .22) < .1) & (np.abs(pos[:, 1] - .25) < .03), fill(n, "#5B21B6"), col)
        col = where(f & (np.abs(pos[:, 0]) - .25 < .03) & (np.abs(pos[:, 0]) > .2) & (pos[:, 1] > .6), fill(n, "#E5E7EB"), col)  # strings
    return col


def skater_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso" or "Arm" in part:
        gx = ((pos[:, 0] + pos[:, 2] + 3) * 3).astype(int) % 2
        gy = ((pos[:, 1] + 3) * 3).astype(int) % 2
        col = where((gx ^ gy) == 1, fill(n, "#7F1D1D"), col)                       # flannel checks
        col = where(((pos[:, 1] * 9).astype(int) % 3 == 0) & (gy == 0), fill(n, "#111111"), col)
        if part == "Torso":
            col = where(FRONT(nrm) & (np.abs(pos[:, 0]) < .35), fill(n, "#F3F4F6"), col)   # white tee under it
    elif "Leg" in part:
        col = where(FRONT(nrm) & (np.abs(pos[:, 1] - .05) < .1) & (np.abs(pos[:, 0]) < .3), fill(n, "#D6E4F0"), col)  # ripped knee
    return col


def cheer_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        f = FRONT(nrm)
        col = where(np.abs(pos[:, 1] + .35) < .1, fill(n, "#FFFFFF"), col)
        col = where(f & (np.abs(np.abs(pos[:, 0]) - (pos[:, 1] - .35) * .6) < .07) & (pos[:, 1] > .35), fill(n, "#FFFFFF"), col)  # V
        col = where(pos[:, 1] < -.7, fill(n, "#DC2626"), col)
    elif "Leg" in part:
        pleat = ((pos[:, 0] + pos[:, 2] + 3) * 5).astype(int) % 2 == 0
        col = where(pos[:, 1] > .15, where(pleat, fill(n, "#DC2626"), fill(n, "#FFFFFF")), col)   # pleated skirt
    return col


def goth_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        f = FRONT(nrm)
        skull = f & (np.hypot(pos[:, 0], pos[:, 1] - .3) < .24)
        col = where(skull, fill(n, "#E5E7EB"), col)
        col = where(skull & ((np.hypot(pos[:, 0] - .09, pos[:, 1] - .33) < .06) | (np.hypot(pos[:, 0] + .09, pos[:, 1] - .33) < .06)),
                    fill(n, "#111111"), col)
        col = where(np.abs(pos[:, 1] + .75) < .06, fill(n, "#991B1B"), col)
    elif "Arm" in part:
        col = where(((pos[:, 1] + 3) * 4).astype(int) % 2 == 0, fill(n, "#111111"), fill(n, "#991B1B"))   # striped sleeves
    elif "Leg" in part:
        col = where(np.abs(pos[:, 1] - .4) < .05, fill(n, "#9CA3AF"), col)        # chain
    return col


def bully_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        f = FRONT(nrm)
        col = where(f & (np.abs(pos[:, 0]) < .38), fill(n, "#E5E7EB"), col)        # white tee, open jacket
        col = where(f & (np.abs(np.abs(pos[:, 0]) - .42) < .05), fill(n, "#9CA3AF"), col)   # zips
        col = where(pos[:, 1] < -.82, fill(n, "#111111"), col)
    elif "Arm" in part:
        col = where(pos[:, 1] < -.8, fill(n, "#111111"), col)
    return col


def newkid_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        f = FRONT(nrm)
        col = where(f & (np.abs(pos[:, 1] + .55) < .22) & (np.abs(pos[:, 0]) < .55), fill(n, "#6B7280"), col)
        col = where(f & (np.abs(np.abs(pos[:, 0]) - .22) < .03) & (pos[:, 1] > .55), fill(n, "#FFFFFF"), col)
        col = where(f & (np.abs(pos[:, 0] + .5) < .22) & (np.abs(pos[:, 1] - .45) < .14), fill(n, "#FFFFFF"), col)   # HELLO tag
        col = where(f & (np.abs(pos[:, 0] + .5) < .22) & (np.abs(pos[:, 1] - .54) < .05), fill(n, "#DC2626"), col)
    return col


def artist_extra(part, pos, nrm, col):
    n = len(pos)
    spl = np.sin(pos[:, 0] * 13.1 + pos[:, 1] * 7.7 + pos[:, 2] * 5) * np.sin(pos[:, 1] * 11.3 - pos[:, 0] * 3)
    pal = [fill(n, c) for c in ("#EF4444", "#3B82F6", "#FACC15", "#22C55E")]
    pick = ((pos[:, 0] * 5 + pos[:, 1] * 3 + 9).astype(int)) % 4
    sp = np.choose(pick[:, None] * np.ones((1, 3), int), pal)
    if part == "Torso":
        f = FRONT(nrm)
        col = where(f & (np.abs(pos[:, 0]) < .55) & (pos[:, 1] < .35), fill(n, "#60A5FA"), col)     # overall bib
        col = where(np.abs(np.abs(pos[:, 0]) - .4) < .08, fill(n, "#60A5FA"), col)             # straps
        col = where(f & (np.abs(np.abs(pos[:, 0]) - .4) < .06) & (np.abs(pos[:, 1] - .3) < .06), fill(n, "#FACC15"), col)
    if part != "Head":
        col = where(spl > .82, sp, col)                                            # paint splats
    return col


def hooper_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        q = mirror_x(part, pos)
        f = FRONT(nrm) | BACK(nrm)
        col = where(f & digits(q if FRONT(nrm).any() else pos, "23", -.38, .55), fill(n, "#FFFFFF"), col)
        col = where(np.abs(np.abs(pos[:, 0]) - .78) < .06, fill(n, "#FFFFFF"), col)
    elif "Arm" in part:
        col = where(pos[:, 1] > .55, fill(n, "#FFFFFF"), col)                      # sweatband shoulder line
        col = where(np.abs(pos[:, 1] + .55) < .12, fill(n, "#FFFFFF"), col)        # wristband
    elif "Leg" in part:
        col = where(np.abs(np.abs(pos[:, 0]) - .44) < .05, fill(n, "#FFFFFF"), col)
    return col


def soccer_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso" or "Arm" in part:
        if part == "Torso":
            col = where(((pos[:, 0] + 3) * 3).astype(int) % 2 == 0, fill(n, "#16A34A"), col)   # stripes
            q = pos.copy(); q[:, 0] = -q[:, 0]
            col = where(FRONT(nrm) & digits(q, "9", -.16, .5, w=.32, h=.6), fill(n, "#FFFFFF"), col)
    elif "Leg" in part:
        col = where((pos[:, 1] < .2) & (pos[:, 1] > -.75), fill(n, "#FFFFFF"), col)   # long socks
        col = where(FRONT(nrm) & (pos[:, 1] < .05) & (pos[:, 1] > -.55) & (np.abs(pos[:, 0]) < .32), fill(n, "#FACC15"), col)  # shin guards
    return col


def influencer_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        f = FRONT(nrm)
        col = where(pos[:, 1] < -.45, fill(n, SKIN["light"]), col)                # crop top
        heart = f & (np.hypot(np.abs(pos[:, 0]) - .1, pos[:, 1] - .3) < .13) | f & (np.abs(pos[:, 0]) < .23 - (.2 - pos[:, 1]) * .1) & (pos[:, 1] < .3) & (pos[:, 1] > .3 - .25 + np.abs(pos[:, 0]))
        col = where(heart, fill(n, "#FFFFFF"), col)
    elif "Leg" in part:
        col = where(pos[:, 1] > .65, fill(n, "#FFFFFF"), col)                     # belt
    return col


def band_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        f = FRONT(nrm)
        x = np.abs(np.abs(pos[:, 0]) - (1 - pos[:, 1]) * .45)
        col = where(f & (x < .08), fill(n, "#FFFFFF"), col)                        # white cross straps
        for yy in (.55, .1, -.35):
            col = where(f & (np.hypot(np.abs(pos[:, 0]) - .3, pos[:, 1] - yy) < .07), fill(n, "#E8C547"), col)   # buttons
        col = where(pos[:, 1] < -.8, fill(n, "#E8C547"), col)
    elif "Arm" in part:
        col = where(pos[:, 1] > .6, fill(n, "#E8C547"), col)                       # epaulettes
        col = where(pos[:, 1] < -.85, fill(n, "#FFFFFF"), col)
    elif "Leg" in part:
        col = where(np.abs(np.abs(pos[:, 0]) - .44) < .07, fill(n, "#FFFFFF"), col)
    return col


def lab_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        f = FRONT(nrm)
        col = where(f & (np.abs(pos[:, 0]) < .22), fill(n, "#16A34A"), col)        # green tee under the open coat
        col = where(f & (np.abs(pos[:, 0] + .58) < .15) & (np.abs(pos[:, 1] - .4) < .15), fill(n, "#D1D5DB"), col)
        col = where(f & (np.abs(pos[:, 0] + .62) < .03) & (np.abs(pos[:, 1] - .55) < .12), fill(n, "#EF4444"), col)
        col = where(f & (np.abs(pos[:, 0] + .52) < .03) & (np.abs(pos[:, 1] - .55) < .12), fill(n, "#2563EB"), col)
    return col


def dj_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        f = FRONT(nrm)
        r = np.hypot(pos[:, 0], pos[:, 1] - .15)
        col = where(f & (r < .45), fill(n, "#111111"), col)                        # record print
        col = where(f & (np.abs(r - .3) < .02), fill(n, "#374151"), col)
        col = where(f & (r < .14), fill(n, "#F97316"), col)
    return col


def prank_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        f = FRONT(nrm)
        q = -pos[:, 0]
        hook = f & (np.abs(np.hypot(q, pos[:, 1] - .45) - .25) < .07) & ~((q < 0) & (pos[:, 1] < .45))
        stem = f & (np.abs(q) < .07) & (pos[:, 1] > -.05) & (pos[:, 1] < .22)
        dot = f & (np.hypot(q, pos[:, 1] + .25) < .08)
        col = where(hook | stem | dot, fill(n, "#FACC15"), col)                    # big "?" (they're up to something)
        col = where(f & (np.abs(pos[:, 1] + .55) < .22) & (np.abs(pos[:, 0]) < .55), fill(n, "#15803D"), col)
    return col


def book_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        f = FRONT(nrm)
        col = where(f & (np.abs(pos[:, 0]) < .3), fill(n, "#FDF2F8"), col)         # blouse under the cardigan
        col = where(f & (np.abs(np.abs(pos[:, 0]) - .38) < .06) & ((pos[:, 1] * 5).astype(int) % 2 == 0), fill(n, "#E8C547"), col)
    elif "Leg" in part:
        col = where(((pos[:, 0] + pos[:, 2] + 3) * 4).astype(int) % 2 == 0, fill(n, "#4B5563"), col)   # plaid skirt-ish
        col = where(pos[:, 1] < .1, fill(n, "#E5E7EB"), col)                     # tights
        col = where(pos[:, 1] < -.75, fill(n, "#3B2A1A"), col)
    return col


def monitor_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        sash = np.abs(pos[:, 0] + pos[:, 1] * .9) < .22                           # orange safety sash
        col = where(sash, fill(n, "#F97316"), col)
        col = where(sash & (np.abs(pos[:, 0] + pos[:, 1] * .9) < .05), fill(n, "#E5E7EB"), col)
        col = where(FRONT(nrm) & (np.abs(np.hypot(pos[:, 0] - .1, pos[:, 1] - 1.05) - .55) < .04) & (pos[:, 1] < .95), fill(n, "#DC2626"), col)  # lanyard
        col = where(FRONT(nrm) & (np.hypot(pos[:, 0] - .1, pos[:, 1] - .45) < .1), fill(n, "#9CA3AF"), col)    # whistle
    return col


def punk_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        f = FRONT(nrm)
        col = where(f & (np.abs(pos[:, 0]) < .4), fill(n, "#DC2626"), col)
        star = f & (np.hypot(pos[:, 0], pos[:, 1] - .2) < .2)
        col = where(star, fill(n, "#111111"), col)
        for xx, yy in ((-.75, .7), (.75, .7), (-.75, .2), (.75, .2)):
            col = where(f & (np.hypot(pos[:, 0] - xx, pos[:, 1] - yy) < .06), fill(n, "#D1D5DB"), col)   # studs
    elif "Arm" in part:
        col = where(np.abs(pos[:, 1] + .6) < .1, fill(n, "#111111"), col)
        col = where((np.abs(pos[:, 1] + .6) < .1) & ((pos[:, 0] + pos[:, 2]) * 8 % 1 < .3), fill(n, "#D1D5DB"), col)
    return col


TEEN = 1.08
OUTFITS.update({
    "jock": dict(like="jax", role="teen jock in a letterman jacket", height=1.12, skin="fair", keep_hair=True,
                 paint=lambda s: outfit("#B91C1C", "#1F2937", s, shoes="#FFFFFF", extra=jock_extra)),
    "nerd": dict(like="theo", role="teen nerd (sweater vest, tie, glasses)", height=TEEN, skin="light", keep_hair=True,
                 paint=lambda s: outfit("#9A3412", "#78716C", s, shoes="#3B2A1A", extra=nerd_extra),
                 accs=[("Head", specs("#BFDBFE", "#111111"))]),
    "gamer": dict(like="kai", role="teen gamer with a headset", height=TEEN, skin="tan", keep_hair=True,
                  paint=lambda s: outfit("#7C3AED", "#111827", s, shoes="#22D3EE", extra=gamer_extra),
                  accs=[("Head", headset)]),
    "skater": dict(like="dex", role="skater teen (beanie, flannel)", height=TEEN, skin="fair",
                   paint=lambda s: outfit("#DC2626", "#93C5FD", s, shoes="#111111", extra=skater_extra),
                   hat=beanie("#111827", "#F97316")),
    "cheer": dict(like="skye", role="cheerleader", height=TEEN, skin="light", keep_hair=True,
                  paint=lambda s: outfit("#DC2626", s, s, sleeves="none", shoes="#FFFFFF", extra=cheer_extra),
                  accs=[("Head", bow_band("#FFFFFF", "#DC2626"))]),
    "goth": dict(like="nora", role="goth teen (black and red stripes)", height=TEEN, skin="light", keep_hair=True,
                 paint=lambda s: outfit("#111111", "#1F2937", s, shoes="#111111", extra=goth_extra),
                 accs=[("Head", specs("#111111", "#7F1D1D", round_=True))]),
    "bully": dict(like="ben", role="the school bully (leather jacket, backwards cap)", height=1.15, skin="fair",
                  paint=lambda s: outfit("#1F1F1F", "#1E40AF", s, shoes="#111111", extra=bully_extra),
                  hat=cap_back("#DC2626", "#111111")),
    "newkid": dict(like="remy", role="the new kid (grey hoodie, backpack, HELLO sticker)", height=TEEN, skin="dark",
                   keep_hair=True, paint=lambda s: outfit("#9CA3AF", "#1E3A8A", s, shoes="#FFFFFF", extra=newkid_extra),
                   accs=[("Torso", backpack("#F97316", "#C2410C"))]),
    "artist": dict(like="lily", role="art kid (paint-splattered overalls, beret)", height=TEEN, skin="tan", keep_hair=True,
                   paint=lambda s: outfit("#FDE68A", "#60A5FA", s, sleeves="short", shoes="#FFFFFF", extra=artist_extra),
                   accs=[("Head", beret("#DC2626"))]),
    "hooper": dict(like="dex", role="basketball player (#23, headband)", height=1.15, skin="dark", keep_hair=True,
                   paint=lambda s: outfit("#F97316", "#F97316", s, sleeves="none", shoes="#FFFFFF", extra=hooper_extra),
                   accs=[("Head", headband("#FFFFFF", .42))]),
    "soccer": dict(like="zoe", role="soccer girl (green stripes, #9)", height=TEEN, skin="brown", keep_hair=True,
                   paint=lambda s: outfit("#FFFFFF", "#111827", s, sleeves="short", shoes="#111111", extra=soccer_extra),
                   accs=[("Head", headband("#16A34A", .45))]),
    "influencer": dict(like="mia", role="influencer teen (pink crop top, shades on her head)", height=TEEN, skin="light",
                       keep_hair=True, paint=lambda s: outfit("#F472B6", "#E0E7FF", s, sleeves="none", shoes="#FFFFFF",
                                                              extra=influencer_extra),
                       accs=[("Head", shades_up("#F5D76E", "#111111"))]),
    "bandkid": dict(like="ben", role="marching band kid (tall hat with plume)", height=TEEN, skin="fair",
                    paint=lambda s: outfit("#1E3A8A", "#1E3A8A", s, shoes="#111111", extra=band_extra), hat=shako),
    "scientist": dict(like="kai", role="science kid (lab coat, goggles)", height=TEEN, skin="light", keep_hair=True,
                      paint=lambda s: outfit("#F9FAFB", "#374151", s, shoes="#111111", extra=lab_extra),
                      accs=[("Head", goggles_up)]),
    "dj": dict(like="remy", role="music teen (big headphones)", height=TEEN, skin="brown", keep_hair=True,
               paint=lambda s: outfit("#FACC15", "#111827", s, sleeves="short", shoes="#F97316", extra=dj_extra),
               accs=[("Head", big_headphones("#111827", "#F97316"))]),
    "prankster": dict(like="red", role="the prankster (green hoodie with a ?, bandana)", height=TEEN, skin="fair",
                      paint=lambda s: outfit("#22C55E", "#57534E", s, shoes="#DC2626", extra=prank_extra),
                      hat=bandana("#DC2626")),
    "bookworm": dict(like="tess", role="bookworm (cardigan, round glasses)", height=TEEN, skin="light", keep_hair=True,
                     paint=lambda s: outfit("#BE185D", "#6B7280", s, extra=book_extra),
                     accs=[("Head", specs("#E0F2FE", "#B45309", round_=True))]),
    "monitor": dict(like="nora", role="hall monitor (orange sash, whistle)", height=TEEN, skin="tan", keep_hair=True,
                    paint=lambda s: outfit("#FFFFFF", "#1E3A8A", s, sleeves="short", shoes="#111111", extra=monitor_extra),
                    hat=lambda: hat_cap("#F97316", "#C2410C")),
    "punk": dict(like="theo", role="punk teen (green mohawk, studs)", height=TEEN, skin="fair",
                 paint=lambda s: outfit("#111111", "#7F1D1D", s, shoes="#111111", extra=punk_extra),
                 hat=mohawk("#22C55E")),
})
TEENS = ["jock", "nerd", "gamer", "skater", "cheer", "goth", "bully", "newkid", "artist", "hooper", "soccer",
         "influencer", "bandkid", "scientist", "dj", "prankster", "bookworm", "monitor", "punk"]


# ---------------------------------------------------------------- medieval (the shadow story)
def hood(c, c2):
    """A deep blocky hood: top, sides and back, with a peak that shades the forehead."""
    def fn():
        m = HatMesh(2)
        m.box([0, .7, .02], [1.5, .16, 1.46], 0)
        for x in (-.74, .74):
            m.box([x, .12, .02], [.14, 1.3, 1.46], 0)
        m.box([0, .12, .74], [1.5, 1.3, .14], 0)
        m.box([0, .66, -.7], [1.5, .22, .14], 1)                     # peak over the forehead
        m.box([0, -.62, .3], [1.6, .14, 1.0], 0)                     # drape on the shoulders
        return m, [c, c2]
    return fn


def cloak(c):
    def fn():
        m = HatMesh(1)
        m.box([0, -.55, .62], [2.1, 3.0, .08], 0, rot_x=.1)          # long, to the knees
        for i, x in enumerate((-.85, -.45, -.05, .35, .75)):          # torn hem
            m.box([x, -2.12 - (i % 2) * .12, .78], [.3, .3, .08], 0, rot_x=.1)
        m.box([0, .95, .45], [2.1, .14, .3], 0)
        return m, [c]
    return fn


def belt_candle():
    m = HatMesh(3)
    m.box([.7, -.65, -.62], [.14, .45, .14], 0)                       # unlit candle on his belt
    m.box([.7, -.38, -.62], [.03, .1, .03], 2)                        # wick
    m.box([.42, -.75, -.6], [.24, .16, .1], 1)                        # matchbox
    return m, ["#F5F0E1", "#B91C1C", "#111111"]


def judge_cap():
    m = HatMesh(2)
    m.cyl([0, .5, 0], .66, .26, 0, seg=28)
    m.box([0, .82, 0], [1.4, .1, 1.4], 0)                             # square top board
    m.box([.55, .62, -.55], [.05, .35, .05], 1)                       # tassel
    return m, ["#1F1B24", "#E8C547"]


def chain_of_office():
    m = HatMesh(1)
    for i in range(9):
        a = -1.1 + i * .275
        import math
        m.box([math.sin(a) * .62, .86 - (1 - math.cos(a)) * 1.1, -.53], [.14, .14, .06], 0)
    m.box([0, .1, -.56], [.34, .34, .06], 0)
    return m, ["#E8C547"]


def baker_cap():
    m = HatMesh(2)
    m.cyl([0, .42, 0], .66, .2, 1, seg=28)
    m.dome([.12, .62, .05], .72, .55, seg=24, rings=6, panel=lambda a: 0)    # floppy cloth cap
    return m, ["#F8F5EE", "#E7E1D3"]


def straw_hat():
    m = HatMesh(2)
    m.cyl([0, .44, 0], 1.15, .06, 0, seg=32)
    m.cyl([0, .46, 0], .62, .42, 0, seg=24)
    m.cyl([0, .5, 0], .63, .1, 1, seg=24)
    return m, ["#E6C766", "#8B5A2B"]


def veil_circlet():
    m = HatMesh(2)
    m.cyl([0, .5, 0], .665, .08, 1, seg=32)                           # gold circlet
    m.box([0, .1, .72], [1.3, 1.5, .08], 0)                          # veil down the back
    m.box([0, .64, .05], [1.35, .1, 1.3], 0)
    return m, ["#FDF2F8", "#E8C547"]


def kettle_helm():
    m = HatMesh(2)
    m.dome([0, .32, 0], .7, .7, seg=28, rings=7, panel=lambda a: 0)
    m.cyl([0, .3, 0], 1.0, .07, 1, seg=28)                            # wide iron brim
    return m, ["#9CA3AF", "#6B7280"]


def headscarf(c):
    def fn():
        m = HatMesh(1)
        m.dome([0, .25, .03], .7, .62, seg=28, rings=6, panel=lambda a: 0)
        m.box([0, -.5, -.42], [.3, .3, .08], 0)                      # knot under the chin
        return m, [c]
    return fn


def shawl(c):
    def fn():
        m = HatMesh(1)
        m.box([0, .92, 0], [2.15, .24, 1.15], 0)
        m.box([0, .5, .57], [2.1, .9, .08], 0)
        m.box([0, .58, -.57], [1.1, .7, .08], 0, rot_x=-.05)
        return m, [c]
    return fn


def satchel():
    m = HatMesh(2)
    m.box([-.75, -.7, -.3], [.55, .5, .4], 0)                         # bag at the hip
    m.box([-.75, -.5, -.5], [.56, .2, .06], 1)                        # flap
    for t in range(10):                                               # strap across the chest and back
        y = .9 - t * .17
        x = .8 - t * .16
        m.box([x, y, -.53], [.22, .2, .05], 1)
        m.box([x, y, .53], [.22, .2, .05], 1)
    return m, ["#8B5A2B", "#5A3A1A"]


def chin_strap():
    m = HatMesh(1)
    for x in (-.63, .63):
        m.box([x, -.02, -.12], [.05, .9, .1], 0)
    m.box([0, -.48, -.12], [1.31, .06, .1], 0)
    return m, ["#6B4226"]


def stranger_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        f = FRONT(nrm)
        col = where(np.abs(pos[:, 1] + .7) < .12, fill(n, "#1A1410"), col)            # belt
        for xx in (-.6, -.25, .15):
            col = where(f & (np.abs(pos[:, 0] - xx) < .12) & (np.abs(pos[:, 1] + .85) < .13), fill(n, "#4A3420"), col)  # pouches
        stud = (((pos[:, 0] + 3) * 5 % 1) < .22) & (((pos[:, 1] + 3) * 5 % 1) < .22) & (pos[:, 1] > -.5)
        col = where(stud, fill(n, "#9CA3AF"), col)
    elif "Arm" in part:
        band = ((pos[:, 1] + pos[:, 0] * .4 + pos[:, 2] * .4 + 3) * 5 % 1) < .25
        col = where(pos[:, 1] < .3, where(band, fill(n, "#6B6B6B"), fill(n, "#8A8578")), col)   # bandages
        col = where(pos[:, 1] < -.8, fill(n, "#9CA3AF"), col)
    elif "Leg" in part:
        col = where(pos[:, 1] < -.05, fill(n, "#111111"), col)                         # tall boots
        col = where(np.abs(pos[:, 1] + .3) < .05, fill(n, "#9CA3AF"), col)             # buckle strap
    return col


def judge_extra(part, pos, nrm, col):
    n = len(pos)
    soot = np.sin(pos[:, 0] * 17 + pos[:, 1] * 9) * np.sin(pos[:, 1] * 13 - pos[:, 2] * 7) > .7
    col = where(soot, fill(n, "#141116"), col)
    if part == "Torso":
        col = where(FRONT(nrm) & (np.abs(pos[:, 0]) < .06), fill(n, "#7F1D1D"), col)
    elif "Arm" in part:
        col = where(pos[:, 1] < -.7, fill(n, "#7F1D1D"), col)                           # red cuffs
    elif "Leg" in part:
        col = where(pos[:, 1] < -.82, fill(n, "#111111"), col)
    return col


def apron(c, top=.35):
    def ex(part, pos, nrm, col):
        n = len(pos)
        if part == "Torso":
            col = where(FRONT(nrm) & (np.abs(pos[:, 0]) < .65) & (pos[:, 1] < top), fill(n, c), col)
            col = where(np.abs(pos[:, 1] + .3) < .06, fill(n, c), col)                 # apron ties
            col = where(FRONT(nrm) & (np.abs(np.abs(pos[:, 0]) - .5) < .07) & (pos[:, 1] > top), fill(n, c), col)
        elif "Leg" in part:
            col = where(FRONT(nrm) & (pos[:, 1] > -.2), fill(n, c), col)
        return col
    return ex


def baker_extra(part, pos, nrm, col):
    col = apron("#F8F5EE")(part, pos, nrm, col)
    n = len(pos)
    flour = np.sin(pos[:, 0] * 21 + pos[:, 1] * 15 + pos[:, 2] * 3) * np.sin(pos[:, 1] * 19) > .8
    if "Arm" in part:
        col = where(flour | (pos[:, 1] < -.6), fill(n, "#F3EEE2"), col)
    return col


def farmer_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        col = where(np.abs(pos[:, 1] + .55) < .07, fill(n, "#C8A86B"), col)            # rope belt
        col = where(FRONT(nrm) & (np.abs(pos[:, 0]) < .05) & (pos[:, 1] > .5), fill(n, "#C8A86B"), col)
    elif "Leg" in part:
        col = where(FRONT(nrm) & (np.hypot(pos[:, 0], pos[:, 1] - .05) < .2), fill(n, "#6B4F2A"), col)   # knee patch
        col = where(pos[:, 1] < -.75, fill(n, "#4A3420"), col)
    return col


def smith_extra(part, pos, nrm, col):
    col = apron("#5A3A1A", top=.75)(part, pos, nrm, col)
    n = len(pos)
    soot = np.sin(pos[:, 0] * 15 + pos[:, 1] * 11) * np.sin(pos[:, 1] * 17 + pos[:, 2] * 5) > .88
    if part == "Torso":
        col = where(soot, fill(n, "#2A2A2A"), col)
    if "Arm" in part:
        col = where(pos[:, 1] < -.55, fill(n, "#3B2A1A"), col)                         # thick gloves
    return col


def lady_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        f = FRONT(nrm)
        col = where(f & (np.abs(pos[:, 0]) < (pos[:, 1] + 1) * .25) & (pos[:, 1] > -.2), fill(n, "#FDE68A"), col)   # laced bodice
        lace = f & (np.abs(pos[:, 0]) < .03 + 0 * pos[:, 1]) & (pos[:, 1] > -.2)
        col = where(lace, fill(n, "#7C2D12"), col)
        col = where(np.abs(pos[:, 1] + .62) < .07, fill(n, "#E8C547"), col)
    elif "Arm" in part:
        col = where(pos[:, 1] < -.55, fill(n, "#FDF2F8"), col)                          # lace cuffs
    elif "Leg" in part:
        col = where(np.abs(pos[:, 1] + .7) < .06, fill(n, "#E8C547"), col)             # trim at the hem
    return col


def guard_extra(part, pos, nrm, col):
    n = len(pos)
    mail = (((pos[:, 0] + pos[:, 2] + 3) * 8 % 1) < .5) ^ (((pos[:, 1] + 3) * 8 % 1) < .5)
    if part == "Torso":
        tab = (np.abs(pos[:, 0]) < .62)
        col = where(mail, fill(n, "#9CA3AF"), fill(n, "#6B7280"))
        col = where(tab & (FRONT(nrm) | BACK(nrm)), fill(n, "#B91C1C"), col)               # red tabard
        cross = (FRONT(nrm) | BACK(nrm)) & ((np.abs(pos[:, 0]) < .1) | (np.abs(pos[:, 1] - .25) < .1)) & tab
        col = where(cross, fill(n, "#FACC15"), col)
        col = where(np.abs(pos[:, 1] + .72) < .08, fill(n, "#3B2A1A"), col)
    elif "Arm" in part:
        col = where(mail, fill(n, "#9CA3AF"), fill(n, "#6B7280"))
        col = where(pos[:, 1] < -.65, fill(n, "#3B2A1A"), col)
    elif "Leg" in part:
        col = where(pos[:, 1] < -.2, fill(n, "#3B2A1A"), col)
    return col


def oldwoman_extra(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        col = where(FRONT(nrm) & (np.abs(pos[:, 0]) < .55) & (pos[:, 1] < .1), fill(n, "#D6CBB5"), col)   # apron
    elif "Leg" in part:
        col = where(FRONT(nrm) & (pos[:, 1] > -.6), fill(n, "#D6CBB5"), col)
        col = where(pos[:, 1] < -.85, fill(n, "#2A1F17"), col)
    return col


def milo_tunic(part, pos, nrm, col):
    n = len(pos)
    if part == "Torso":
        col = where(np.abs(pos[:, 1] + .62) < .08, fill(n, "#C8A86B"), col)            # rope belt
        col = where(FRONT(nrm) & (np.abs(pos[:, 0] + .2) < .04) & (pos[:, 1] > -.5), fill(n, "#C8A86B"), col)  # rope end
        col = where(FRONT(nrm) & (np.abs(pos[:, 0]) < .2) & (pos[:, 1] > .7), fill(n, "#B91C1C"), col)       # neck laces
        col = where(FRONT(nrm) & (np.abs(pos[:, 0]) < .03) & (pos[:, 1] > .4), fill(n, "#7F1D1D"), col)
        col = where(pos[:, 1] < -.82, fill(n, "#C81E1E"), col)
    elif "Arm" in part:
        col = where(pos[:, 1] > .15, fill(n, "#E8392B"), fill(n, SKIN["yellow"]))     # rolled-up sleeves
        col = where(np.abs(pos[:, 1] - .2) < .08, fill(n, "#B91C1C"), col)
        col = where((pos[:, 1] > .3) & (pos[:, 1] < .62) & BACK(nrm), fill(n, "#8B5A2B"), col)   # elbow patch
    elif "Leg" in part:
        col = where(pos[:, 1] < -.35, fill(n, "#6B4226"), col)                         # short leather boots
        col = where(np.abs(pos[:, 1] + .38) < .05, fill(n, "#3B2A1A"), col)
    return col


OUTFITS.update({
    "stranger": dict(like="dad", role="the Stranger (shadow story): hooded, scarred, glowing eyes, ragged cloak", height=1.42,
                     skin="#9CA3AF", own_face=True,
                     paint=lambda s: outfit("#3A3A40", "#4A3420", s, extra=stranger_extra),
                     hat=hood("#16161A", "#0C0C0F"), accs=[("Torso", cloak("#16161A")), ("Torso", belt_candle)]),
    "judge": dict(like="gary", role="the Judge / magistrate (soot-stained robe, gold chain)", height=1.18, skin="light",
                  keep_hair=True, grey_hair=True,
                  paint=lambda s: outfit("#2B2530", "#2B2530", s, extra=judge_extra),
                  hat=judge_cap, accs=[("Torso", chain_of_office)]),
    "baker": dict(like="dad", role="medieval baker (apron, flour)", height=1.15, skin="fair",
                  paint=lambda s: outfit("#B5835A", "#6B4F2A", s, sleeves="short", shoes="#3B2A1A", extra=baker_extra),
                  hat=baker_cap),
    "farmer": dict(like="ben", role="medieval farmer (straw hat, green tunic)", height=1.12, skin="tan",
                   paint=lambda s: outfit("#4D7C0F", "#8B6B3E", s, sleeves="short", extra=farmer_extra), hat=straw_hat),
    "blacksmith": dict(like="dad", role="medieval blacksmith (leather apron, soot)", height=1.22, skin="brown",
                       keep_hair=True, paint=lambda s: outfit("#4B5563", "#3F3F46", s, sleeves="none", shoes="#1F1F1F",
                                                             extra=smith_extra)),
    "lady": dict(like="mom", role="medieval lady (long blue dress, veil, circlet)", height=1.14, skin="light",
                 paint=lambda s: outfit("#1D4ED8", "#1D4ED8", s, extra=lady_extra), hat=veil_circlet),
    "guard": dict(like="dad", role="town guard (chainmail, red tabard, iron helmet)", height=1.2, skin="tan",
                  paint=lambda s: outfit("#9CA3AF", "#4B5563", s, extra=guard_extra), hat=kettle_helm),
    "oldwoman": dict(like="grandma", role="old village woman (headscarf, shawl)", height=1.05, skin="light",
                     paint=lambda s: outfit("#6B4F3A", "#6B4F3A", s, shoes="#2A1F17", extra=oldwoman_extra),
                     hat=headscarf("#9A3412"), accs=[("Torso", shawl("#57534E"))]),
    "milo_medieval": dict(like="noob", role="Milo in medieval clothes (red tunic, rope belt, satchel, propeller cap)",
                          height=1.0, skin="yellow", keep_hair=True,
                          paint=lambda s: outfit("#E8392B", "#3A5BB8", s, extra=milo_tunic),
                          accs=[("Head", chin_strap), ("Torso", satchel)]),
})
MEDIEVAL = ["stranger", "judge", "baker", "farmer", "blacksmith", "lady", "guard", "oldwoman", "milo_medieval"]



# ---------------------------------------------------------------- the maze kids (2026-12-23, "never let the music stop")
def _noise(pos, k=1.0):
    v = np.sin(pos[:, 0] * 12.9898 * k + pos[:, 1] * 78.233 * k + pos[:, 2] * 37.719 * k) * 43758.5453
    return v - np.floor(v)


def _blob(pos, k):
    """Smooth blotches (dirt, stains): 0..1 low-frequency pattern from a few sines."""
    x, y, z = pos[:, 0] * k, pos[:, 1] * k, pos[:, 2] * k
    return (np.sin(x * 3.1 + y * 1.7) + np.sin(y * 2.3 - z * 2.9 + 1.3) + np.sin(z * 3.7 + x * 1.1 + 2.1)) / 6 + .5


def maze_wear(top, skin, dirt="#6B5A45", torn=True, sleeve_y=.2, belt=None, wrap=None, knee=None, plaid=None,
              straps=None, apron=None, watch=False):
    """Camp clothes for the maze kids: worn and dirty (blotchy dirt and grass stains), ragged torn sleeve ends,
    optional belt with a pouch, cloth wrap on the right forearm, torn knee patch, plaid shirt, overall straps,
    apron, wristwatch."""
    def extra(part, pos, nrm, col):
        n = len(pos)
        if plaid and part in ("Torso", "Left Arm", "Right Arm"):
            a = (np.floor(pos[:, 0] * 4 + pos[:, 2] * 4) % 2 == 0) | (np.floor(pos[:, 1] * 4) % 2 == 0)
            col = where(a & (pos[:, 1] > -1.1), fill(n, plaid), col)
        if straps and part == "Torso":
            col = where((np.abs(np.abs(pos[:, 0]) - .5) < .12) & (pos[:, 1] > -.2), fill(n, straps), col)
            col = where(FRONT(nrm) & (pos[:, 1] < -.1) & (np.abs(pos[:, 0]) < .62), fill(n, straps), col)
        if apron and part == "Torso":
            col = where(FRONT(nrm) & (np.abs(pos[:, 0]) < .62) & (pos[:, 1] < .55), fill(n, apron), col)
            col = where(FRONT(nrm) & (np.abs(pos[:, 0]) < .3) & (np.abs(pos[:, 1] + .35) < .18), fill(n, "#3F3A2E"), col)
        if belt and part == "Torso":
            col = where(np.abs(pos[:, 1] + .8) < .1, fill(n, belt), col)
            col = where(FRONT(nrm) & (np.abs(pos[:, 1] + .8) < .1) & (np.abs(pos[:, 0]) < .1), fill(n, "#C9A227"), col)
            col = where(FRONT(nrm) & (np.abs(pos[:, 0] - .6) < .2) & (np.abs(pos[:, 1] + .62) < .2), fill(n, belt), col)
        if "Arm" in part and torn:                                         # ragged sleeve ends
            jag = sleeve_y + .07 * np.sin(pos[:, 0] * 23 + pos[:, 2] * 31) + .05 * np.sin(pos[:, 0] * 51)
            col = where(pos[:, 1] < jag, fill(n, skin), col)
        if wrap and part == "Right Arm":
            col = where((pos[:, 1] > -.75) & (pos[:, 1] < -.25), fill(n, wrap), col)
            col = where((np.abs(((pos[:, 1] + 1) * 10) % 1.0) < .18) & (pos[:, 1] > -.75) & (pos[:, 1] < -.25),
                        fill(n, "#A8A29E"), col)
        if watch and part == "Left Arm":
            col = where(np.abs(pos[:, 1] + .62) < .07, fill(n, "#1F2937"), col)
            col = where(FRONT(nrm) & (np.abs(pos[:, 1] + .62) < .09) & (np.abs(pos[:, 0]) < .16), fill(n, "#E5E7EB"), col)
        if knee and "Leg" in part:
            col = where(FRONT(nrm) & (np.abs(pos[:, 1] + .2) < .17) & (np.abs(pos[:, 0]) < .28), fill(n, knee), col)
        cloth = np.abs(col - rgb(skin)).sum(1) > 40                        # no dirt on bare skin
        if part != "Head":                                                  # dirt and grass stains
            d = np.where(cloth, 1.0, 0.0) * 0 + _blob(pos, 1.7) * (1.4 if "Leg" in part else 1.0) + _noise(pos) * .15
            col = where(cloth & (d > .8), col * .62 + rgb(dirt) * .38, col)
            g = _blob(pos + 3.1, 2.3)
            if "Leg" in part:
                col = where(cloth & (g > .8) & (pos[:, 1] < -.2), col * .6 + rgb("#4D7C3A") * .4, col)
            col = where(cloth & (_noise(pos, 3.7) > .985), col * .6, col)    # tiny specks
        return col
    return extra


def runner_pack():
    """Milo's runner pack: a small worn bag, a water flask on the side, a coiled rope at the bottom."""
    def fn():
        m = HatMesh(3)
        m.box([0, .1, .74], [1.2, 1.3, .48], 0)
        m.box([0, -.32, 1.0], [.85, .45, .1], 1)                     # pocket
        m.box([0, .78, .74], [1.24, .14, .52], 1)                    # flap
        for x in (-.52, .52):
            m.box([x, .55, -.02], [.18, .9, 1.06], 1)                # straps
        m.cyl([.72, .05, .74], .2, .7, 2, seg=12)                    # flask
        m.cyl([0, -.62, .78], .36, .22, 2, seg=14)                   # coiled rope
        return m, ["#5B4636", "#3B2C22", "#A89F91"]
    return fn


OUTFITS.update({
    "milo_maze": dict(like="noob", role="Milo in the maze: torn red tee, dirty jeans, belt pouch, arm wrap, runner pack, propeller cap",
                      height=1.0, skin="yellow", keep_hair=True,
                      paint=lambda s: outfit("#E8392B", "#3A5BB8", s, shoes="#5B3A24",
                                             extra=maze_wear("#E8392B", s, belt="#5B3A24", wrap="#E7E5E4",
                                                             knee="#2E4A8F", sleeve_y=.45)),
                      accs=[("Torso", runner_pack())]),
    "rex": dict(like="jax", role="Rex, the oldest maze kid and leader (olive tank, leather vest straps, cargo pants, wrist wraps, watch)",
                height=1.18, skin="tan", keep_hair=True,
                paint=lambda s: outfit("#4D5A3A", "#8A7F5E", s, sleeves="none", shoes="#3B2A1A",
                                       extra=maze_wear("#4D5A3A", s, torn=False, belt="#4A3322", straps="#5C4030",
                                                       wrap="#D6D3D1", knee="#6F6648", watch=True))),
    "mz_bean": dict(like="ben", role="maze kid: the littlest (oversized brown hoodie, beanie)", height=.88, skin="light",
                    paint=lambda s: outfit("#7A5A3A", "#5A5F66", s, shoes="#2F2A25",
                                           extra=maze_wear("#7A5A3A", s, torn=False, knee="#4B5059")),
                    hat=beanie("#9A3412", "#E7E5E4")),
    "mz_tank": dict(like="theo", role="maze kid: the big builder (green tee, blue overalls)", height=1.12, skin="dark",
                    keep_hair=True,
                    paint=lambda s: outfit("#5F7A44", "#3E5F8A", s, sleeves="short", shoes="#3B2A1A",
                                           extra=maze_wear("#5F7A44", s, straps="#3E5F8A", sleeve_y=.3))),
    "mz_sage": dict(like="lily", role="maze kid: the gardener (cream shirt, green apron)", height=1.0, skin="tan",
                    keep_hair=True,
                    paint=lambda s: outfit("#E9DFC5", "#6B5A45", s, shoes="#3B2A1A",
                                           extra=maze_wear("#E9DFC5", s, apron="#4D7C3A", sleeve_y=.1))),
    "mz_finn": dict(like="kai", role="maze kid: the fast one (rust tee, red bandana)", height=1.02, skin="fair",
                    paint=lambda s: outfit("#C2562B", "#6B7078", s, sleeves="short", shoes="#2F2A25",
                                           extra=maze_wear("#C2562B", s, sleeve_y=.3, knee="#585C63")),
                    hat=bandana("#B91C1C")),
    "mz_juno": dict(like="zoe", role="maze kid: the map maker (navy hoodie, khaki pants)", height=1.02, skin="brown",
                    keep_hair=True,
                    paint=lambda s: outfit("#2F3E5C", "#9C8F6B", s, shoes="#3B2A1A",
                                           extra=maze_wear("#2F3E5C", s, torn=False, belt="#5B3A24"))),
    "mz_ollie": dict(like="remy", role="maze kid: the worrier (grey tee, backpack)", height=.98, skin="light",
                     keep_hair=True,
                     paint=lambda s: outfit("#8D9298", "#6B4F3A", s, sleeves="short", shoes="#2F2A25",
                                            extra=maze_wear("#8D9298", s, sleeve_y=.32)),
                     accs=[("Torso", backpack("#4B5563", "#374151"))]),
    "mz_kit": dict(like="skye", role="maze kid: the climber (teal shirt, suspenders, rope)", height=1.0, skin="fair",
                   keep_hair=True,
                   paint=lambda s: outfit("#3F8F8A", "#6B5A45", s, shoes="#3B2A1A",
                                          extra=maze_wear("#3F8F8A", s, straps="#3B2A1A", wrap="#C8B68E"))),
    "mz_moss": dict(like="kai", role="maze kid: the quiet one (mossy green hoodie)", height=1.05, skin="tan",
                    keep_hair=True,
                    paint=lambda s: outfit("#4E6B3A", "#3A3F47", s, shoes="#2F2A25",
                                           extra=maze_wear("#4E6B3A", s, torn=False, knee="#2B3036"))),
    "mz_nova": dict(like="nora", role="maze kid: the tough girl (red and black flannel)", height=1.04, skin="light",
                    keep_hair=True,
                    paint=lambda s: outfit("#9F1D1D", "#2E3A55", s, shoes="#1F1A17",
                                           extra=maze_wear("#9F1D1D", s, plaid="#1F1A1D", sleeve_y=.05))),
    "mz_wes": dict(like="ben", role="maze kid: the cook (mustard tee, headband)", height=1.06, skin="dark",
                   keep_hair=True,
                   paint=lambda s: outfit("#C9A13B", "#6B7078", s, sleeves="short", shoes="#3B2A1A",
                                          extra=maze_wear("#C9A13B", s, belt="#5B3A24", sleeve_y=.3)),
                   accs=[("Head", headband("#E7E5E4", .45))]),
})
MAZE = ["milo_maze", "rex", "mz_bean", "mz_tank", "mz_sage", "mz_finn", "mz_juno", "mz_ollie", "mz_kit", "mz_moss",
        "mz_nova", "mz_wes"]

def build(name, spec):
    src = os.path.join(AV, spec["like"])
    dst = os.path.join(AV, name)
    os.makedirs(dst, exist_ok=True)
    data = json.load(open(os.path.join(src, "avatar.json")))
    data["name"] = name
    data["height"] = spec["height"]
    skin = SKIN.get(spec["skin"], spec["skin"])
    data["parts"]["Head"]["color"] = list(rgb(skin) / 255)
    base = Image.open(os.path.join(src, "body.png"))
    if spec.get("paint"):
        paint_body(data, spec["paint"](skin), base).save(os.path.join(dst, "body.png"))
    else:                                                    # keep the base character's own clothes
        base.save(os.path.join(dst, "body.png"))
        data["parts"]["Head"]["color"] = json.load(open(os.path.join(src, "avatar.json")))["parts"]["Head"]["color"]
    if not spec.get("own_face"):                             # own_face: keeps faces made by tools/<name>_faces.py
        shutil.copy(os.path.join(src, "face.png"), os.path.join(dst, "face.png"))
    if not spec.get("own_face") and os.path.isdir(os.path.join(src, "faces")):            # the noob's own expression set
        shutil.copytree(os.path.join(src, "faces"), os.path.join(dst, "faces"), dirs_exist_ok=True)
    accs = []
    if not spec.get("bald") and (spec.get("keep_hair") or "hat" not in spec):
        for a in data["accessories"]:
            shutil.copy(os.path.join(src, a["texture"]), os.path.join(dst, a["texture"]))
            if spec.get("grey_hair"):
                t = Image.open(os.path.join(dst, a["texture"])).convert("RGBA")
                g = np.array(t).astype(float)
                lum = g[..., :3].mean(2, keepdims=True)
                g[..., :3] = 150 + lum * .45            # silver-grey, keeps the strands' shading
                Image.fromarray(g.clip(0, 255).astype(np.uint8)).save(os.path.join(dst, a["texture"]))
            accs.append(a)
    extra = ([("Head", spec["hat"])] if "hat" in spec else []) + list(spec.get("accs", []))
    for i, (part, fn) in enumerate(extra):
        m, cols = fn()
        tex = "acc_hat.png" if i == 0 else "acc_extra%d.png" % i
        swatches(cols).save(os.path.join(dst, tex))
        accs.append(dict(id=i, name="%s extra %d" % (name, i), part=part, texture=tex, tint=[1.0, 1.0, 1.0],
                         verts=m.v, normals=m.n, uvs=m.uv, faces=m.f))
    data["accessories"] = accs
    json.dump(data, open(os.path.join(dst, "avatar.json"), "w"))
    recipe = dict(name=name, role=spec["role"], height=spec["height"],
                  body_colors={k: skin for k in ("head", "torso", "left_arm", "right_arm", "left_leg", "right_leg")},
                  face="assets/generated/faces_classic/neutral.png", accessories=[], shirt=None, pants=None,
                  built_by="tools/remix_character.py")
    json.dump(recipe, open(os.path.join(ROOT, "avatars_classic", name + ".json"), "w"), indent=2)
    print("built", name)



# ---------------------------------------------------------------- SUSPECT (2026-12-27): the detective
def detective_extra(part, pos, nrm, col):
    """the user's reference (2026-12-27): a worn brown tweed blazer with notch lapels, flap pockets and three
    buttons over a grey shirt and a dark tie, a brown belt, dark grey trousers, brown shoes."""
    n = len(pos)
    f = FRONT(nrm)
    rng = np.random.default_rng(4)
    if part == "Torso" or "Arm" in part:
        tw = (np.sin(pos[:, 0] * 60) * np.sin(pos[:, 1] * 60) > .55) | (np.sin((pos[:, 0] + pos[:, 1]) * 90) > .93)
        col = where(tw, fill(n, "#4A3C30"), col)                                             # tweed weave
    if part == "Torso":
        vw = .1 + np.clip(pos[:, 1] + .05, 0, 2) * .3
        v = f & (np.abs(pos[:, 0]) < vw) & (pos[:, 1] > -.05)
        col = where(v, fill(n, "#8C9096"), col)                                               # grey shirt
        col = where(f & (pos[:, 1] > .8) & (np.abs(pos[:, 0]) < .3), fill(n, "#9EA2A8"), col)   # collar
        col = where(f & (np.abs(pos[:, 0]) < .07 + (pos[:, 1] + .5) * .02) & (pos[:, 1] > -.5), fill(n, "#24272D"), col)
        col = where(f & (np.abs(pos[:, 0]) < .12) & (pos[:, 1] > .7) & (pos[:, 1] < .88), fill(n, "#1A1C21"), col)  # knot
        lap = f & (np.abs(np.abs(pos[:, 0]) - vw) < .1) & (pos[:, 1] > -.1)
        col = where(lap, fill(n, "#2E241C"), col)                                             # lapels (darker)
        col = where(f & (np.abs(np.abs(pos[:, 0]) - vw - .1) < .014) & (pos[:, 1] > -.1), fill(n, "#5A4A3C"), col)
        for sx in (-1, 1):
            col = where(f & (np.abs(pos[:, 0] - sx * .55) < .22) & (np.abs(pos[:, 1] + .45) < .04), fill(n, "#2E241C"), col)  # pockets
        col = where(f & (np.abs(pos[:, 0] - .55) < .16) & (np.abs(pos[:, 1] - .42) < .03), fill(n, "#2E241C"), col)
        for y in (-.2, -.45, -.7):
            col = where(f & (np.hypot(pos[:, 0] + .22, pos[:, 1] - y) < .045), fill(n, "#1A1410"), col)  # buttons
        col = where(np.abs(pos[:, 1] + .9) < .07, fill(n, "#3A2A1E"), col)                    # belt
        col = where(f & (np.abs(pos[:, 0]) < .09) & (np.abs(pos[:, 1] + .9) < .06), fill(n, "#8A8070"), col)
    if "Arm" in part:
        col = where(np.abs(pos[:, 1] + .3) < .02, fill(n, "#2E241C"), col)                   # elbow crease
        col = where(np.abs(pos[:, 1] + .78) < .03, fill(n, "#2E241C"), col)                  # cuff seam
    if "Leg" in part:
        col = where(f & (np.abs(pos[:, 0]) < .02), fill(n, "#1E2024"), col)
        col = where(pos[:, 1] < -.8, fill(n, "#2A1E16"), col)                                # brown shoes
    return col


def fedora():
    """a worn brown fedora: wide brim, pinched crown with a dent on top, dark band; plus a gold monocle."""
    cols = ["#33271E", "#1A1410", "#C9A24A", "#2A2018"]
    m = HatMesh(len(cols))
    m.cyl([0, .56, 0], .98, .06, 3, seg=32)                    # brim
    m.cyl([0, .6, 0], .7, .16, 1, seg=32)                      # band
    m.cyl([0, .6, 0], .67, .46, 0, seg=32)                     # crown
    m.box([0, 1.07, .02], [.36, .04, .9], 3)                   # the dent along the top
    for sx in (1, -1):
        m.box([sx * .4, .97, -.42], [.16, .16, .14], 3)         # front pinches
    # the monocle over the character's left eye: a small gold square ring + a chain
    ex, ey, ez = -.26, .17, -.635
    for (dx, dy, w, h) in ((0, .13, .3, .04), (0, -.13, .3, .04), (.13, 0, .04, .3), (-.13, 0, .04, .3)):
        m.box([ex + dx, ey + dy, ez], [w, h, .03], 2)
    m.box([ex - .14, ey - .35, ez], [.025, .45, .025], 2)
    return m, cols


OUTFITS.update({
    "detective": dict(like="dad", role="the detective (SUSPECT): brown tweed blazer, grey shirt, tie, fedora, monocle",
                      height=1.2, skin="#E6B48E", bald=True,
                      paint=lambda s: outfit("#3E3228", "#2A2C30", s, shoes="#2A1E16", extra=detective_extra),
                      hat=fedora),
})



# ---------------------------------------------------------------- THE LAST KID OUT (2026-12-28)
def janitor_extra(part, pos, nrm, col):
    """grey-green coveralls: chest pocket with a name patch, zip, tool belt with a big ring of keys, rolled cuffs,
    knee patches and work boots."""
    n = len(pos)
    f = FRONT(nrm)
    if part == "Torso":
        col = where(f & (np.abs(pos[:, 0]) < .03), fill(n, "#3E473C"), col)                        # zip
        col = where(f & (np.abs(pos[:, 0] + .5) < .26) & (np.abs(pos[:, 1] - .35) < .22), fill(n, "#4E594B"), col)
        col = where(f & (np.abs(pos[:, 0] + .5) < .22) & (np.abs(pos[:, 1] - .6) < .08), fill(n, "#E8E4D6"), col)  # name patch
        col = where(f & (np.abs(pos[:, 0] + .5) < .14) & (np.abs(pos[:, 1] - .6) < .025), fill(n, "#B3261E"), col)
        col = where(np.abs(pos[:, 1] + .82) < .1, fill(n, "#2A1E16"), col)                          # tool belt
        col = where(f & (np.abs(pos[:, 0]) < .1) & (np.abs(pos[:, 1] + .82) < .07), fill(n, "#B8B0A0"), col)
        ring = f & (np.hypot(pos[:, 0] - .55, pos[:, 1] + .95) < .2) & (np.hypot(pos[:, 0] - .55, pos[:, 1] + .95) > .13)
        col = where(ring, fill(n, "#C9B26A"), col)                                                  # key ring
        for k in range(5):
            col = where(f & (np.abs(pos[:, 0] - (.42 + k * .065)) < .02) & (pos[:, 1] < -1.0) & (pos[:, 1] > -1.22),
                        fill(n, "#B8B8B8" if k % 2 else "#C9A24A"), col)                             # hanging keys
        col = where(f & (np.abs(pos[:, 0] + .1) < .5) & (np.abs(pos[:, 1] - .12) < .015), fill(n, "#4E594B"), col)  # stain line
    if "Arm" in part:
        col = where(np.abs(pos[:, 1] + .6) < .12, fill(n, "#4E594B"), col)                          # rolled cuffs
    if "Leg" in part:
        col = where(f & (np.abs(pos[:, 1] + .25) < .2) & (np.abs(pos[:, 0]) < .3), fill(n, "#4E594B"), col)   # knee patch
        col = where(pos[:, 1] < -.8, fill(n, "#3A2A1E"), col)                                         # boots
    return col


def janitor_cap():
    """a worn grey-green work cap pulled low, plus a bushy grey mustache."""
    m, cols = hat_cap("#4A5547", "#3A4438")
    return m, cols


def brother_extra(part, pos, nrm, col):
    """Milo's little brother: green T-shirt with a yellow star, rolled jeans, red sneakers."""
    n = len(pos)
    f = FRONT(nrm)
    if part == "Torso":
        r = np.hypot(pos[:, 0], pos[:, 1] - .1)
        a = np.arctan2(pos[:, 1] - .1, pos[:, 0])
        star = r < .22 + .14 * np.cos(5 * (a - np.pi / 2))
        col = where(f & star, fill(n, "#F5CD30"), col)
        col = where(f & (np.abs(pos[:, 1] - .86) < .06) & (np.abs(pos[:, 0]) < .35), fill(n, "#2E8A4A"), col)   # collar
    if "Leg" in part:
        col = where(np.abs(pos[:, 1] + .62) < .08, fill(n, "#6E8FC4"), col)                         # rolled cuffs
        col = where(pos[:, 1] < -.8, fill(n, "#D33A2C"), col)                                         # red sneakers
    return col


OUTFITS.update({
    "janitor": dict(like="dad", role="the janitor (THE LAST KID OUT): grey-green coveralls, keys, cap, mustache",
                    height=1.22, skin="#D9A47C", bald=True,
                    paint=lambda s: outfit("#5E6B5A", "#5E6B5A", s, shoes="#3A2A1E", extra=janitor_extra),
                    hat=janitor_cap, accs=[("Head", mustache)]),
    "brother": dict(like="noob", role="Milo's little brother (THE LAST KID OUT): green star shirt, backwards red cap",
                    height=.78, skin="yellow",
                    paint=lambda s: outfit("#3BA55C", "#3B5A9A", s, sleeves="short", shoes="#D33A2C", extra=brother_extra),
                    hat=cap_back("#D33A2C", "#B02A1E")),
})

if __name__ == "__main__":
    for n in (sys.argv[1:] or OUTFITS):
        build(n, OUTFITS[n])
