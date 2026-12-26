"""DON'T PEEK creatures and props (style "pk:<what>[:<pose>]"), built with proplib.Kit. Front is +y.

  watcher[:pose]   THE WATCHER: a tree-thing taller than the cabins (~24 tall at scale 1): four branch legs with root
                   toes, a twisted trunk, long branch arms with twig fingers, a gnarled crown of antler branches, and
                   EYES everywhere (three big ones in the face, dozens on the trunk, arms and legs), glowing yellow-green.
                   poses: idle | water (tipping a tin watering can) | shut (every eye shut) | reach (eyes shut, arms
                   forward low) | scream (eyes slammed shut, mouth wide, arms up)
  ptree[:item]     a people-tree (a person turned to a tree): item cap | scarf (Ivy's red striped scarf) | open (split
                   open, warm light inside: the person stepping out) | none
  bark:1|2|3       bark creeping up a person standing here: 1 feet, 2 knees, 3 waist
  hmirror          Milo's little round pocket mirror (held: scale 1 ~ hand size)
  mirroreyes       the same mirror, close: a hundred tiny eyes staring back out of the glass
  bucket[:reflect] a wooden water bucket; "reflect": the Watcher's reflection upside down in the water
  seed[:open]      the tiny seed it shrinks into; "open": one eye opens
  whistle          a carved bird whistle (big, for close-ups)
  cloth            a blindfold lying on the ground
  bigeye           one huge Watcher eye with bark lids (extreme close-up)
"""
import math
import random

BARK, BARK2, BARK3 = "#3b2c22", "#4e3b2c", "#2a1f18"
MOSS = "#4a7a32"
EYE_W, IRIS, PUPIL = "#f4f1e4", "#c8f24a", "#0c0a08"


def _dir_rot(d):
    """Euler (deg) turning a part's local +z to point along unit vector d."""
    dx, dy, dz = d
    el = math.degrees(math.asin(max(-1.0, min(1.0, dz))))
    phi = math.degrees(math.atan2(dx, -dy))
    return (90.0 - el, 0.0, phi)


def _norm(v):
    L = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / L for c in v)


def branch(k, p0, p1, r0, r1=None, col=BARK, sides=8):
    d = tuple(b - a for a, b in zip(p0, p1))
    L = math.sqrt(sum(c * c for c in d)) or 0.01
    mid = tuple((a + b) / 2 for a, b in zip(p0, p1))
    k.cyl(r0, L, mid, col, rot=_dir_rot(_norm(d)), r2=r1 if r1 is not None else r0 * 0.7, sides=sides, rough=0.95,
          bevel=0.0)
    k.sphere(r0 * 1.02, p0, col, rough=0.95)


def eye(k, loc, r, d, shut=False, glow=1.6):
    """An eye on a surface at loc, looking along d."""
    d = _norm(d)
    if shut:
        k.sphere(r * 1.08, loc, BARK2, rough=0.95)
        k.cyl(r * 0.85, r * 0.12, tuple(c + dd * r * 1.02 for c, dd in zip(loc, d)), "#120c08", rot=_dir_rot(d),
              r2=r * 0.85, sides=12, bevel=0.0)
        k.sphere(r * 0.18, tuple(c + dd * r * 0.98 + (0, 0, -r * 0.05)[i] for i, (c, dd) in enumerate(zip(loc, d))),
                 BARK3)
        return
    k.sphere(r, loc, EYE_W, rough=0.25)
    k.cyl(r * 0.56, r * 0.1, tuple(c + dd * r * 0.96 for c, dd in zip(loc, d)), IRIS, rot=_dir_rot(d), sides=16,
          emit=glow, bevel=0.0)
    k.cyl(r * 0.26, r * 0.12, tuple(c + dd * r * 1.02 for c, dd in zip(loc, d)), PUPIL, rot=_dir_rot(d), sides=12,
          bevel=0.0)
    k.sphere(r * 0.09, tuple(c + dd * r * 1.06 for c, dd in zip(loc, d)), "#ffffff", emit=2.0)
    up = (0, 0, 1)
    k.sphere(r * 1.12, (loc[0] - d[0] * r * 0.15, loc[1] - d[1] * r * 0.15, loc[2] + r * 0.62), BARK2,
             scale=(1, 1, 0.55), rough=0.95)                                       # heavy bark brow


def watcher(k, pose="idle"):
    rr = random.Random(77)
    shut = pose in ("shut", "reach", "scream")
    # ---- legs: hip -> knee -> foot, root toes
    for (sx, sy) in ((-1, 1), (1, 1), (-1, -1), (1, -1)):
        hip = (sx * 1.0, sy * 0.7, 9.0)
        knee = (sx * 4.6, sy * 3.2, 6.4)
        foot = (sx * 3.6, sy * 2.6, 0.2)
        branch(k, hip, knee, 0.75, 0.55)
        branch(k, knee, foot, 0.55, 0.35)
        for t in range(3):
            a = math.atan2(sy, sx) + (t - 1) * 0.6
            branch(k, foot, (foot[0] + math.cos(a) * 1.6, foot[1] + math.sin(a) * 1.6, 0.0), 0.3, 0.06, BARK2, 6)
        if rr.random() < 0.7:
            eye(k, (knee[0] + sx * 0.1, knee[1] + 0.5, knee[2]), 0.46, (sx * 0.3, 1, 0.1), shut)
    # ---- trunk: three tapering twisted segments with vines spiralling up
    pts = [(0, 0, 8.0), (0.3, 0.2, 12.0), (-0.2, 0.4, 15.5), (0.0, 0.5, 18.5)]
    rs = [1.9, 1.6, 1.3, 1.05]
    for i in range(3):
        branch(k, pts[i], pts[i + 1], rs[i], rs[i + 1], BARK if i % 2 else BARK2, 10)
    for v in range(3):
        prev = None
        for j in range(9):
            a = v * 2.1 + j * 0.8
            z = 8.5 + j * 1.1
            r = 1.9 - j * 0.09
            p = (math.cos(a) * r, 0.3 + math.sin(a) * r, z)
            if prev:
                branch(k, prev, p, 0.16, 0.14, BARK3, 6)
            prev = p
    # eyes on the trunk, mostly on the front half
    for j in range(26):
        z = rr.uniform(8.6, 17.8)
        a = rr.uniform(-1.9, 1.9) + math.pi / 2                                       # around +y
        rt = 1.9 - (z - 8) * 0.085
        d = (math.cos(a), math.sin(a), 0.05)
        loc = (math.cos(a) * rt * 0.92, 0.3 + math.sin(a) * rt * 0.92, z)
        eye(k, loc, rr.uniform(0.38, 0.72), d, shut)
    # ---- arms (pose dependent): shoulder -> elbow -> hand -> fingers
    arms = {
        "idle": (((-5.2, 1.8, 12.5), (-5.8, 3.0, 7.0)), ((5.2, 1.8, 12.5), (5.8, 3.0, 7.0))),
        "shut": (((-5.2, 1.8, 12.5), (-5.8, 3.0, 7.0)), ((5.2, 1.8, 12.5), (5.8, 3.0, 7.0))),
        "water": (((-5.2, 1.8, 12.5), (-5.8, 3.0, 7.0)), ((4.2, 4.0, 14.0), (3.0, 7.5, 10.5))),
        "reach": (((-4.0, 4.5, 12.0), (-2.6, 9.0, 6.0)), ((4.0, 4.5, 12.0), (2.6, 9.0, 6.0))),
        "scream": (((-5.5, 1.0, 19.5), (-6.5, 0.5, 25.0)), ((5.5, 1.0, 19.5), (6.5, 0.5, 25.0))),
    }[pose]
    for sx, (elbow, hand) in zip((-1, 1), arms):
        sh = (sx * 1.3, 0.4, 16.8)
        branch(k, sh, elbow, 0.55, 0.42)
        branch(k, elbow, hand, 0.42, 0.25)
        d = _norm(tuple(b - a for a, b in zip(elbow, hand)))
        for f in range(4):                                                        # long twig fingers
            spread = (f - 1.5) * 0.35
            fd = _norm((d[0] + spread * (1 if abs(d[2]) > 0.5 else 0), d[1] + spread * (0 if abs(d[2]) > 0.5 else 1), d[2]))
            tip = tuple(h + c * 2.6 for h, c in zip(hand, fd))
            branch(k, hand, tip, 0.16, 0.03, BARK2, 6)
        mid = tuple((a + b) / 2 for a, b in zip(elbow, hand))
        eye(k, (mid[0], mid[1] + 0.35, mid[2]), 0.42, (sx * 0.2, 1, 0.2), shut)
        eye(k, (elbow[0], elbow[1] + 0.4, elbow[2] + 0.2), 0.48, (sx * 0.4, 1, 0.2), shut)
        for v in range(2):                                                        # hanging moss strands
            p = tuple(a + (b - a) * (0.3 + 0.35 * v) for a, b in zip(sh, elbow))
            k.cyl(0.08, 1.6, (p[0], p[1], p[2] - 0.9), MOSS, sides=6, r2=0.02, bevel=0.0)
    if pose == "water":                                                           # tin watering can in its hand
        hx, hy, hz = arms[1][1]
        k.cyl(0.9, 1.6, (hx, hy + 0.8, hz - 1.4), "#8f9aa3", rot=(25, 0, 0), sides=20, rough=0.35)
        branch(k, (hx, hy + 1.4, hz - 1.8), (hx, hy + 3.4, hz - 2.9), 0.16, 0.12, "#8f9aa3", 8)
        k.cyl(0.32, 0.12, (hx, hy + 3.5, hz - 2.95), "#7d8890", rot=(115, 0, 0), sides=12)
        for w in range(7):                                                        # water pouring
            k.sphere(0.12, (hx + rr.uniform(-0.2, 0.2), hy + 3.7 + w * 0.15, hz - 3.2 - w * 0.6), "#bfe8ff", emit=0.4)
    # ---- head: gnarled bark crown, antler branches, the three big eyes, a hollow mouth
    hc = (0.0, 0.7, 20.6)
    k.sphere(2.3, hc, BARK, scale=(1.05, 0.95, 1.1), rough=0.95)
    for (dx, dz, r) in ((-1.4, 1.2, 1.1), (1.5, 1.0, 1.0), (0.2, 2.0, 1.0), (-0.6, -1.3, 1.0), (0.9, -1.2, 0.9)):
        k.sphere(r, (hc[0] + dx, hc[1] - 0.3, hc[2] + dz), BARK2, rough=0.95)
    for t in range(8):                                                            # antlers
        a = -1.2 + t * 0.34
        base = (hc[0] + math.sin(a) * 1.6, hc[1] - 0.2, hc[2] + 1.8)
        tip = (hc[0] + math.sin(a) * 5.0, hc[1] - 0.6 + rr.uniform(-1, 1), hc[2] + 4.5 + rr.uniform(0, 2.5))
        branch(k, base, tip, 0.26, 0.05, BARK2, 6)
        tw = (tip[0] + math.sin(a) * 1.2, tip[1], tip[2] + 1.4)
        branch(k, tuple((b + c) / 2 for b, c in zip(base, tip)), tw, 0.12, 0.03, BARK2, 5)
        if t % 2:
            k.sphere(0.5, tip, rr.choice(("#7a5a2a", "#5a6a2a", "#8a4a22")), scale=(1, 0.4, 0.8))
    fy = hc[1] + 2.1
    eye(k, (0.0, fy - 0.2, hc[2] + 0.5), 0.85, (0, 1, 0.05), shut, glow=2.4)
    for sx in (-1, 1):
        eye(k, (sx * 1.25, fy - 0.55, hc[2] + 0.2), 0.55, (sx * 0.35, 1, 0.05), shut, glow=2.2)
        eye(k, (sx * 0.8, fy - 0.5, hc[2] + 1.55), 0.36, (sx * 0.2, 1, 0.4), shut)
    mo = (0.0, fy - 0.25, hc[2] - 1.15)
    if pose == "scream":
        k.sphere(0.95, mo, "#0a0604", scale=(1.15, 0.5, 1.3))
        for t in range(7):                                                        # splinter teeth
            a = math.pi * (t + 0.5) / 7
            k.cyl(0.1, 0.5, (mo[0] + math.cos(a) * 0.9, mo[1] + 0.35, mo[2] + 1.0), "#d9c9a0", rot=(180, 0, 0),
                  r2=0.0, sides=5, bevel=0.0)
    else:
        k.sphere(0.55, mo, "#0a0604", scale=(1.5, 0.45, 0.45))
    for t in range(6):                                                            # moss and shelf fungus
        k.sphere(rr.uniform(0.4, 0.7), (rr.uniform(-1.5, 1.5), 0.3 + rr.uniform(0.8, 1.6), rr.uniform(9, 17)),
                 MOSS, scale=(1.4, 0.4, 0.8), rough=0.95)
        k.cyl(0.45, 0.1, (rr.choice((-1, 1)) * 1.6, 0.6, rr.uniform(10, 16)), "#c9a26a", sides=10, bevel=0.0)


def ptree(k, item=None):
    """A people-tree as a prop (same idea as the set's, but a single standalone piece)."""
    rr = random.Random(5 if item == "scarf" else 9)
    for sx in (-1, 1):
        branch(k, (sx * 0.9, 0, 0), (sx * 0.35, 0, 3.2), 0.55, 0.4)
        branch(k, (sx * 0.9, 0, 0.1), (sx * 1.9, 0.6, 0), 0.35, 0.12)
    if item == "open":                                                            # split open: two halves apart
        for sx in (-1, 1):
            branch(k, (sx * 0.5, 0, 2.8), (sx * 1.4, 0, 8.0), 0.55, 0.4)
        k.sphere(1.0, (0, 0.2, 4.5), "#ffe6a0", scale=(0.7, 0.4, 2.4), emit=4.0)
        for t in range(10):
            a = rr.uniform(0, 2 * math.pi)
            k.box((0.3, 0.12, 0.5), (math.cos(a) * rr.uniform(1, 3), math.sin(a) * rr.uniform(1, 3), rr.uniform(0.1, 6)),
                  BARK2, rot=(rr.uniform(0, 90), rr.uniform(0, 90), 0), bevel=0.0)
        return
    branch(k, (0, 0, 2.8), (0, 0, 8.0), 0.85, 0.6, BARK2, 10)
    k.sphere(1.0, (0, 0, 8.6), BARK2, scale=(1, 1, 1.15), rough=0.95)
    for sx in (-0.38, 0.38):
        k.sphere(0.2, (sx, 0.82, 8.85), "#0e0906", scale=(1, 1, 1.3))
    k.sphere(0.24, (0, 0.86, 8.2), "#0e0906", scale=(1.4, 1, 0.8))
    for sx in (-1, 1):
        e = (sx * 2.6, 0, 10.5)
        branch(k, (sx * 0.6, 0, 7.2), e, 0.4, 0.2)
        for t in range(3):
            branch(k, e, (e[0] + sx * (0.6 + 0.3 * t), (t - 1) * 0.6, e[2] + 1.4), 0.16, 0.05)
        for j in range(5):
            k.sphere(rr.uniform(1.1, 1.6), (e[0] + rr.uniform(-1.2, 1.2), rr.uniform(-1.2, 1.2), e[2] + rr.uniform(0.6, 2.4)),
                     rr.choice(("#2c5a24", "#3a6a2a", "#4f7e3c")), rough=0.85)
    for j in range(4):
        k.sphere(rr.uniform(1.4, 1.9), (rr.uniform(-1.4, 1.4), rr.uniform(-1.4, 1.4), 11.2 + rr.uniform(0, 1.8)),
                 rr.choice(("#2c5a24", "#3a6a2a", "#4f7e3c")), rough=0.85)
    if item == "scarf":                                                           # Ivy's red striped scarf
        k.cyl(1.0, 0.7, (0, 0, 7.3), "#c8202e", sides=16, rough=0.95)
        k.box((0.5, 0.18, 2.0), (0.35, 0.95, 6.2), "#c8202e", rot=(8, 0, -5), rough=0.95)
        for s in range(3):
            k.box((0.52, 0.06, 0.12), (0.35, 1.06, 6.9 - s * 0.55), "#f2e6d6", rot=(8, 0, -5), rough=0.95)
        k.box((0.5, 0.15, 0.9), (1.3, -0.3, 9.9), "#c8202e", rot=(0, 30, 20), rough=0.95)   # a tail caught in a branch
    elif item == "cap":
        k.sphere(0.85, (0, 0, 9.5), "#2f6fd1", scale=(1, 1, 0.55))
        k.box((1.0, 1.0, 0.1), (0, 0.85, 9.3), "#2f6fd1")


def bark(k, level="1"):
    lv = int(level or 1)
    h = (1.0, 2.3, 3.8)[lv - 1]
    rr = random.Random(lv)
    k.cyl(1.35, h, (0, 0, h / 2), BARK2, sides=14, r2=1.15, rough=0.95)
    for t in range(14):                                                           # bark plates and ridges
        a = 2 * math.pi * t / 14
        k.box((0.35, 0.25, h * rr.uniform(0.6, 1.0)), (math.cos(a) * 1.35, math.sin(a) * 1.35, h * 0.45), BARK,
              rot=(0, 0, math.degrees(a)), bevel=0.0)
    for t in range(6):                                                            # roots gripping the ground
        a = 2 * math.pi * t / 6 + 0.3
        branch(k, (math.cos(a) * 1.2, math.sin(a) * 1.2, 0.4), (math.cos(a) * 2.6, math.sin(a) * 2.6, 0.0), 0.3, 0.06)
    for t in range(3 * lv):
        a = rr.uniform(0, 2 * math.pi)
        k.sphere(0.25, (math.cos(a) * 1.4, math.sin(a) * 1.4, h + rr.uniform(-0.2, 0.2)), "#4f8a34", scale=(1, 0.5, 0.7))


def hmirror(k):
    k.cyl(0.5, 0.12, (0, 0, 0.5), "#c9963a", rot=(90, 0, 0), sides=28, rough=0.25)
    k.cyl(0.42, 0.05, (0, 0.07, 0.5), "#9fc4d8", rot=(90, 0, 0), sides=28, rough=0.02, emit=0.05)
    k.box((0.5, 0.01, 0.06), (0.1, 0.1, 0.62), "#e8f6ff", rot=(0, 35, 0), emit=0.8, bevel=0.0)
    k.sphere(0.08, (-0.15, 0.1, 0.68), "#ffffff", emit=2.5)
    k.cyl(0.07, 0.5, (0, 0, -0.05), "#8a5a2a", sides=10)


def mirroreyes(k):
    rr = random.Random(3)
    k.cyl(3.2, 0.3, (0, 0, 0), "#c9963a", rot=(90, 0, 0), sides=40, rough=0.25)
    k.cyl(2.9, 0.1, (0, 0.16, 0), "#18221a", rot=(90, 0, 0), sides=40, rough=0.1)
    for t in range(70):
        a, r = rr.uniform(0, 2 * math.pi), 2.6 * math.sqrt(rr.random())
        eye(k, (math.cos(a) * r, 0.2, math.sin(a) * r), rr.uniform(0.14, 0.32), (0, 1, 0))
    eye(k, (0.0, 0.3, 0.0), 0.7, (0, 1, 0), glow=2.4)


def bucket(k, pose=None):
    k.cyl(0.72, 1.1, (0, 0, 0.55), "#7a4a26", sides=20, r2=0.85, rough=0.7)
    for z in (0.2, 0.9):
        k.torus(0.76 + z * 0.12, 0.05, (0, 0, z), "#2a2a2e")
    k.torus(0.84, 0.04, (0, 0, 1.1), "#2a2a2e")
    branch(k, (-0.84, 0, 1.05), (0, 0, 1.9), 0.035, 0.035, "#2a2a2e", 5)
    branch(k, (0, 0, 1.9), (0.84, 0, 1.05), 0.035, 0.035, "#2a2a2e", 5)
    k.cyl(0.8, 0.04, (0, 0, 1.0), "#9ac0c8" if pose != "reflect" else "#b8c8c8", sides=24, rough=0.02, emit=0.15)
    if pose == "reflect":                                                         # the Watcher, upside down, in the water
        k.cyl(0.78, 0.02, (0, 0, 1.03), "#c8d4d4", sides=24, rough=0.0, emit=0.5)
        rr = random.Random(2)
        for t in range(3):                                                        # its dark shape
            k.sphere(0.25 - t * 0.04, (rr.uniform(-0.1, 0.1), rr.uniform(-0.2, 0.2), 1.06), "#2a1f18", scale=(1, 1.6, 0.05))
        for t in range(14):                                                       # glowing eyes in the reflection
            a, r = rr.uniform(0, 2 * math.pi), 0.5 * math.sqrt(rr.random())
            k.sphere(rr.uniform(0.025, 0.06), (math.cos(a) * r, math.sin(a) * r, 1.07), IRIS, scale=(1, 1, 0.3), emit=3.0)
        for t in range(6):
            a = rr.uniform(0, 2 * math.pi)
            branch(k, (0, 0, 1.065), (math.cos(a) * 0.7, math.sin(a) * 0.7, 1.065), 0.02, 0.005, "#2a1f18", 4)


def seed(k, pose=None):
    k.sphere(0.4, (0, 0, 0.45), "#8a5a2a", scale=(1, 1, 1.25), rough=0.6)
    k.sphere(0.43, (0, 0, 0.75), "#5a3a1e", scale=(1, 1, 0.55), rough=0.9)
    branch(k, (0, 0, 0.95), (0.1, 0.05, 1.25), 0.04, 0.03, "#5a3a1e", 5)
    branch(k, (0, 0, 0.0), (0.3, 0.1, 0.0), 0.03, 0.01, "#e8e0c0", 4)            # a little root
    k.sphere(0.12, (0.15, 0.1, 1.3), "#4f8a34", scale=(1.4, 0.5, 0.8))            # a sprout leaf
    eye(k, (0.0, 0.33, 0.42), 0.15, (0, 1, 0), shut=(pose != "open"), glow=3.0)


def whistle(k):
    k.cyl(0.35, 1.3, (0, 0, 0), "#b07a45", rot=(0, 90, 0), sides=16, rough=0.6)
    k.sphere(0.33, (0.75, 0, 0.18), "#b07a45")
    k.cyl(0.12, 0.3, (1.05, 0, 0.18), "#d9a441", rot=(0, 90, 0), r2=0.0, sides=8)
    k.sphere(0.05, (0.88, 0.28, 0.3), "#1a120c")
    k.cyl(0.1, 0.25, (-0.75, 0, 0), "#6b4423", rot=(0, 90, 0), sides=10)
    k.box((0.3, 0.05, 0.12), (0.1, 0.36, 0.1), "#1a120c", bevel=0.0)
    for t in range(3):
        k.box((0.5, 0.04, 0.06), (-0.2 + t * 0.05, 0.0, 0.33 + t * 0.03), "#8a5a2a", rot=(0, -20, 0), bevel=0.0)


def cloth(k):
    k.box((2.2, 0.6, 0.06), (0, 0, 0.03), "#7a1f2b", rot=(0, 0, 10), rough=0.95)
    k.box((0.8, 0.25, 0.05), (1.3, 0.3, 0.03), "#7a1f2b", rot=(0, 0, 40), rough=0.95)
    k.box((0.8, 0.25, 0.05), (-1.3, -0.25, 0.03), "#7a1f2b", rot=(0, 0, -30), rough=0.95)


def bigeye(k, pose=None):
    eye(k, (0, 0, 0), 2.0, (0, 1, 0), shut=(pose == "shut"), glow=2.6)
    k.sphere(2.5, (0, -0.5, -2.1), BARK, scale=(1.3, 1, 0.55), rough=0.95)
    for t in range(9):
        a = math.pi * t / 8
        branch(k, (math.cos(a) * 2.2, 0.2, math.sin(a) * 2.2 + 0.4), (math.cos(a) * 3.6, -0.4, math.sin(a) * 3.6 + 0.6), 0.3, 0.1)


def mirror(k):
    """a square wooden-framed mirror standing up (glass toward +y)."""
    k.box((1.3, 0.12, 1.7), (0, 0, 0.85), "#8a5a2a", rough=0.6)
    k.box((1.05, 0.05, 1.45), (0, 0.07, 0.85), "#9fc4d8", rough=0.02, emit=0.05)
    k.box((0.6, 0.01, 0.06), (0.1, 0.1, 1.15), "#e8f6ff", rot=(0, 35, 0), emit=0.8, bevel=0.0)
    k.box((0.2, 0.6, 0.08), (0, -0.3, 0.04), "#8a5a2a")


def pk(k, arg):
    what, _, pose = str(arg).partition(":")
    fn = dict(watcher=lambda: watcher(k, pose or "idle"), ptree=lambda: ptree(k, pose or None),
              bark=lambda: bark(k, pose or "1"), hmirror=lambda: hmirror(k), mirroreyes=lambda: mirroreyes(k),
              bucket=lambda: bucket(k, pose or None), seed=lambda: seed(k, pose or None), whistle=lambda: whistle(k),
              cloth=lambda: cloth(k), mirror=lambda: mirror(k), bigeye=lambda: bigeye(k, pose or None))
    if what not in fn:
        raise ValueError("unknown pk prop %r" % arg)
    fn[what]()
