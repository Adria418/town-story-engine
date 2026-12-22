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


if __name__ == "__main__":
    for n in (sys.argv[1:] or OUTFITS):
        build(n, OUTFITS[n])
