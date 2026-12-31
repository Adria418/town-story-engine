"""NEVER SHAKE HIS HAND characters (2026-12-31): python tools/shake_cast.py
lil_bro (Milo's little brother with the classic smile faces: only Milo has Milo's faces), gray_man (tall, gray suit and hat),
grandpa_bald, chef_hair (the sandwich man wearing Grandpa's hair)"""
import json
import os
import shutil
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import remix_character as R  # noqa: E402
from remix_character import AV, FRONT, HatMesh, fill, outfit, where  # noqa: E402


def suit(part, pos, nrm, col):
    n = len(pos); f = FRONT(nrm); x, y, ax = pos[:, 0], pos[:, 1], np.abs(pos[:, 0])
    if part == "Torso":
        v = f & (ax < (y - .02) * .46) & (y > .02)                                       # white shirt in the open collar
        lap = f & (ax < (y + .12) * .62 + .06) & (y > -.08) & ~v
        col = where(lap, fill(n, "#8D95A1"), col); col = where(v, fill(n, "#F6F7F9"), col)
        col = where(f & (np.abs(ax - ((y + .12) * .62 + .06)) < .018) & (y > -.08), fill(n, "#4B515B"), col)
        tie = f & (ax < np.where(y > .82, .11, .05 + (.82 - y) * .09)) & (y > .06)
        col = where(tie, fill(n, "#1C1F26"), col)
        col = where(f & (ax < .014) & (y < -.08), fill(n, "#4B515B"), col)
        for by in (-.28, -.58):
            col = where(f & (np.hypot(x, y - by) < .05), fill(n, "#22262D"), col)
        col = where(f & (np.abs(y + .42) < .022) & (ax > .42) & (ax < .86), fill(n, "#4B515B"), col)          # pockets
        col = where(f & (x < -.44) & (x > -.76) & (y > .3) & (y < .42), fill(n, "#F6F7F9"), col)              # handkerchief
    elif "Arm" in part:
        col = where((y < -.62) & (y > -.7), fill(n, "#F6F7F9"), col); col = where(y <= -.7, fill(n, "#C3CAD6"), col)
    else:
        col = where(f & (np.abs(x) < .02), fill(n, "#565D68"), col); col = where(y < -.78, fill(n, "#15171B"), col)
    return col


def gray_hat():
    cols = ["#6E7682", "#22262D", "#7D8591"]
    m = HatMesh(len(cols))
    m.cyl([0, .56, 0], 1.0, .07, 2, seg=40); m.cyl([0, .62, 0], .67, .16, 1, seg=36); m.cyl([0, .77, 0], .66, .42, 0, seg=36)
    return m, cols


R.OUTFITS.update({
    "lil_bro": dict(like="dad", role="Milo's little brother: green star shirt, backwards red cap, classic smile faces", height=.76, skin="yellow",
                    paint=lambda s: outfit("#3BA55C", "#3B5A9A", s, sleeves="short", shoes="#D33A2C", extra=R.brother_extra), hat=R.cap_back("#D33A2C", "#B02A1E")),
    "gray_man": dict(like="dad", role="the tall man in the gray suit (no shadow)", height=1.34, skin="#C3CAD6", bald=True,
                     paint=lambda s: outfit("#747C88", "#69717C", s, extra=suit), hat=gray_hat),
    "grandpa_bald": dict(like="gary", role="Grandpa after he traded his hair", height=1.1, skin="light", bald=True, paint=R.OUTFITS["grandpa"]["paint"]),
})
for n in ("lil_bro", "gray_man", "grandpa_bald"):
    R.build(n, R.OUTFITS[n])
p = os.path.join(AV, "lil_bro", "avatar.json"); d = json.load(open(p))                     # the cap a bit higher: his eyes always show
for a in d["accessories"]:
    a["verts"] = [[v[0], v[1] + .17, v[2] + .04] for v in a["verts"]]
json.dump(d, open(p, "w"))
for n, h in (("lil_bro", .76), ("gray_man", 1.34)):                                      # really drawn that size
    p = os.path.join(AV, n, "avatar.json"); d = json.load(open(p)); d["draw_scale"] = h; json.dump(d, open(p, "w"))
src, dst, gp = (os.path.join(AV, k) for k in ("chef", "chef_hair", "grandpa"))
shutil.copytree(src, dst, dirs_exist_ok=True); d = json.load(open(os.path.join(src, "avatar.json"))); g = json.load(open(os.path.join(gp, "avatar.json")))
d["name"] = "chef_hair"; d["accessories"] = g["accessories"]
for a in g["accessories"]:
    shutil.copy(os.path.join(gp, a["texture"]), os.path.join(dst, a["texture"]))
json.dump(d, open(os.path.join(dst, "avatar.json"), "w"))
r = json.load(open(os.path.join(R.ROOT, "avatars_classic", "chef.json"))); r.update(name="chef_hair", role="the sandwich man wearing Grandpa's hair"); json.dump(r, open(os.path.join(R.ROOT, "avatars_classic", "chef_hair.json"), "w"), indent=2)
