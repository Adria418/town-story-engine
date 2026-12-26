"""DON'T PEEK: things the woods people wear.  wear items:
  "pk_blind"    a cloth blindfold tied over the eyes, knot and two tails at the back (colour from the name)
  "pk_neck"     the same blindfold pulled down round the neck (indoors, where you can look)
  "pk_scarf"    Ivy's red knitted scarf: a thick ring round the neck and two striped tails down the front
  "pk_whistle"  a little carved wooden bird whistle on a string round the neck
Front is +y.
"""
import math
from animatronics import _Kit, _bbox

CLOTH = ("#3b3a5a", "#5a3b2e", "#2e4a3b", "#6b2e3b", "#4a4a4a", "#2e3b5a", "#5a4a2e")
R90 = math.radians(90)


def wear_peek(aname, rig, item, bsets, to_rig):
    k = _Kit(aname, rig, bsets, to_rig)
    head, tor = rig["parts"].get("Head"), rig["parts"].get("Torso")
    if head is None or tor is None:
        return
    lo, hi = _bbox(head)
    w, hh = hi.x - lo.x, hi.z - lo.z
    cx, cy = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2
    d = hi.y - lo.y
    tlo, thi = _bbox(tor)
    tw, th = thi.x - tlo.x, thi.z - tlo.z
    tcx, tcy = (tlo.x + thi.x) / 2, (tlo.y + thi.y) / 2
    col = "#7a1f2b" if aname == "milo" else CLOTH[sum(map(ord, aname)) % len(CLOTH)]
    if item == "pk_blind":
        z = lo.z + hh * (0.47 if aname == "milo" else 0.6)                 # the eye line (Milo: under the cap)
        k.box("Head", (cx, cy, z), (w * 1.06, d * 1.06, hh * 0.24), col, bevel=0.03, rough=0.95)
        for j in range(3):                                                 # cloth folds across the front
            k.box("Head", (cx, hi.y + d * 0.035, z + (j - 1) * hh * 0.07), (w * 1.0, 0.015, 0.02),
                  "#1a1a22", rough=0.95)
        k.ball("Head", (cx, lo.y - d * 0.05, z), w * 0.11, col, sc=(1.2, 0.8, 0.9), rough=0.95)   # knot
        for sx in (-1, 1):
            k.box("Head", (cx + sx * w * 0.08, lo.y - d * 0.08, z - hh * 0.22), (w * 0.12, 0.04, hh * 0.4), col,
                  rot=(math.radians(10), 0, sx * math.radians(12)), bevel=0.01, rough=0.95)
    elif item == "pk_neck":
        z = thi.z + th * 0.05
        k.box("Torso", (tcx, tcy, z), (tw * 0.62, (thi.y - tlo.y) * 1.25, th * 0.1), col, bevel=0.03, rough=0.95)
    elif item == "pk_scarf":
        red, stripe = "#c8202e", "#f2e6d6"
        z = thi.z - th * 0.06
        k.box("Torso", (tcx, tcy, z), (tw * 0.7, (thi.y - tlo.y) * 1.35, th * 0.16), red, bevel=0.06, rough=0.95)
        for j, (dx, ln) in enumerate(((-0.14, 0.62), (0.1, 0.5))):
            x = tcx + dx * tw
            k.box("Torso", (x, thi.y + 0.08, z - th * ln / 2), (tw * 0.2, 0.08, th * ln), red, bevel=0.03,
                  rot=(0, 0, math.radians(4 if j else -3)), rough=0.95)
            for s in range(3):
                k.box("Torso", (x, thi.y + 0.125, z - th * ln * (0.35 + s * 0.22)), (tw * 0.205, 0.02, th * 0.035),
                      stripe, rough=0.95)
            for f in range(3):                                             # fringe
                k.box("Torso", (x + (f - 1) * tw * 0.06, thi.y + 0.08, z - th * ln - th * 0.04),
                      (tw * 0.03, 0.04, th * 0.07), red)
    elif item == "pk_whistle":
        z = thi.z - th * 0.25
        k.cyl("Torso", (tcx, thi.y + 0.06, z), tw * 0.08, tw * 0.22, "#b07a45", rot=(0, R90, 0), rough=0.6)
        k.ball("Torso", (tcx + tw * 0.1, thi.y + 0.06, z + tw * 0.04), tw * 0.05, "#b07a45")         # bird head
        k.cyl("Torso", (tcx - tw * 0.12, thi.y + 0.06, z), tw * 0.03, tw * 0.06, "#6b4423", rot=(0, R90, 0))
        for sx in (-1, 1):
            k.box("Torso", (tcx + sx * tw * 0.16, thi.y + 0.04, z + th * 0.14), (0.02, 0.02, th * 0.3), "#3a2a1a",
                  rot=(0, sx * math.radians(-30), 0))
