"""NO COUNTDOWN props (style "nc:<what>[:<pose>]"), built with proplib.Kit. Front is +y.

  moon[:crack|broken]  a huge pale moon with craters (radius 10 at scale 1). crack: glowing orange cracks across it;
                       broken: the cracks split wide open with light pouring out and chunks floating off
  skyeye               the thing staring through the sky: one ENORMOUS eye (about 40 wide at scale 1) in a ragged
                       black-blue rift, molten orange-gold iris, slit pupil, veins, glowing lids, wisps around it
  door[:open|half]     the giant red door at the top of the castle (about 11 tall): pointed stone arch, two red iron-
                       studded leaves with glowing seams, red light spilling out under it; half/open = leaves swung in
  trail                a glowing red trail of drips and footprints (10 long, along +y)
  clock                a stopped countdown plate standing on its own (big, for close-ups) reading 00:00:03
"""
import math
import random

STONE, STONE2, DARK = "#2a2a30", "#3a3a42", "#060608"
RED, RED_HOT, IRON = "#a8141e", "#ff3a2a", "#1a1416"


def moon(k, pose=None):
    rng = random.Random(7)
    k.sphere(10.0, (0, 0, 0), "#e8e4d6", rough=0.9, emit=1.6)
    for i in range(22):                                                     # craters on the front half
        a, b = rng.uniform(-1.2, 1.2), rng.uniform(-1.1, 1.1)
        p = (10.0 * math.sin(a) * math.cos(b), 10.0 * math.cos(a) * math.cos(b), 10.0 * math.sin(b))
        k.sphere(rng.uniform(0.6, 2.0), p, "#b8b4a6", scale=(1, 0.35, 1), rough=0.95, emit=0.9)
    if pose in ("crack", "broken"):
        w = 0.25 if pose == "crack" else 0.7
        pts = [(0.0, 0.0)]
        for i in range(9):                                                  # a branching zig-zag crack
            x, z = pts[-1]
            pts.append((x + rng.uniform(-2.2, 2.2), z + (1.9 if i % 2 else -1.6) * (1 + i * 0.1)))
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
            mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
            L = math.hypot(x1 - x0, z1 - z0)
            ang = math.degrees(math.atan2(z1 - z0, x1 - x0))
            y = math.sqrt(max(0.1, 100 - mx * mx - mz * mz))
            k.box((L, 0.4, w), (mx, y, mz), "#ffb04a", rot=(0, -ang, 0), emit=14.0, bevel=0.0)
        for i in range(7):                                                  # side branches
            x, z = pts[1 + i]
            y = math.sqrt(max(0.1, 100 - x * x - z * z))
            k.box((rng.uniform(1.0, 2.4), 0.3, w * 0.6), (x + 0.6, y, z), "#ffb04a",
                  rot=(0, rng.uniform(-70, 70), 0), emit=10.0, bevel=0.0)
    if pose == "broken":
        for i in range(8):
            a = rng.uniform(0, 2 * math.pi)
            k.box((rng.uniform(0.8, 2.2),) * 3, (math.cos(a) * 13, 4.0, math.sin(a) * 13), "#d8d4c6",
                  rot=(rng.uniform(0, 90), rng.uniform(0, 90), 0), emit=1.2, bevel=0.1)


def skyeye(k, pose=None):
    rng = random.Random(3)
    k.sphere(30.0, (0, -6, 0), "#2a0206", scale=(1.6, 0.3, 0.85), rough=1.0, emit=1.2)          # the black rift in the sky
    for i in range(34):                                                     # ragged edge of the rift, glowing red
        a = 2 * math.pi * i / 34
        k.box((rng.uniform(5, 11), 2.0, rng.uniform(1.0, 3.0)), (math.cos(a) * 45, -3, math.sin(a) * 24),
              "#ff2a1a", rot=(0, -math.degrees(a) + rng.uniform(-25, 25), 0), emit=4.0, bevel=0.2)
    for i in range(12):                                                     # cracks running out of the rift
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(46, 56)
        k.box((rng.uniform(6, 14), 1.0, 0.5), (math.cos(a) * r, -3, math.sin(a) * r * 0.55), "#ff4a2a",
              rot=(0, -math.degrees(a), 0), emit=6.0, bevel=0.0)
    k.sphere(18.0, (0, 0, 0), "#f0d8c8", scale=(1.35, 0.55, 0.78), rough=0.3, emit=0.9)  # the eyeball
    for i in range(30):                                                     # thick bloodshot veins
        a = 2 * math.pi * i / 30 + rng.uniform(-0.08, 0.08)
        ln = rng.uniform(6, 12)
        r = 11.0 + ln / 2
        k.box((ln, 0.25, rng.uniform(0.25, 0.5)), (math.cos(a) * r * 1.2, 9.4, math.sin(a) * r * 0.62),
              "#b0101a", rot=(0, -math.degrees(a), 0), emit=2.5, bevel=0.0)
    k.cyl(11.0, 0.6, (0, 9.6, 0), "#ff3a0a", rot=(90, 0, 0), sides=48, emit=10.0)        # burning iris
    k.cyl(8.5, 0.62, (0, 9.75, 0), "#ff8a1a", rot=(90, 0, 0), sides=48, emit=14.0)
    k.cyl(5.5, 0.64, (0, 9.9, 0), "#ffd04a", rot=(90, 0, 0), sides=48, emit=18.0)
    for i in range(32):                                                     # iris streaks
        a = 2 * math.pi * i / 32
        k.box((6.0, 0.1, 0.3), (math.cos(a) * 7.5, 10.1, math.sin(a) * 7.5), "#8a1a06",
              rot=(0, -math.degrees(a), 0), emit=4.0, bevel=0.0)
    k.box((2.2, 0.3, 15.0), (0, 10.3, 0), "#000000", emit=0.0, bevel=0.9)                 # slit pupil
    k.sphere(1.5, (4.0, 10.4, 4.6), "#ffffff", emit=24.0)                                 # glint
    for sz in (-1, 1):                                                      # heavy black lids, glowing red rims
        k.sphere(20.0, (0, 2.0, sz * 12.5), "#3a0408", scale=(1.4, 0.5, 0.36), rough=0.8, emit=1.0)
        k.box((46, 0.8, 0.8), (0, 8.8, sz * 9.6), "#ff2a1a", emit=8.0, bevel=0.2)
    for i in range(7):                                                      # red lightning forking out of the rift
        a = rng.uniform(0, 2 * math.pi)
        x, z = math.cos(a) * 44, math.sin(a) * 23
        for j in range(5):
            dx, dz = math.cos(a) * rng.uniform(3, 6) + rng.uniform(-3, 3), math.sin(a) * rng.uniform(2, 4) + rng.uniform(-3, 3)
            L = math.hypot(dx, dz)
            k.box((L, 0.4, 0.45), (x + dx / 2, -2, z + dz / 2), "#ff5a3a",
                  rot=(0, -math.degrees(math.atan2(dz, dx)), 0), emit=12.0, bevel=0.0)
            x, z = x + dx, z + dz
    for i in range(14):                                                     # rocks pulled up into the rift
        a = rng.uniform(0, 2 * math.pi)
        k.box((rng.uniform(1.0, 2.6),) * 3, (math.cos(a) * rng.uniform(30, 52), 6, math.sin(a) * rng.uniform(16, 30)),
              "#1a1418", rot=(rng.uniform(0, 90), rng.uniform(0, 90), 0), emit=0.3, bevel=0.2)
    for i in range(18):                                                     # black storm wisps round the rift
        a = rng.uniform(0, 2 * math.pi)
        k.sphere(rng.uniform(4, 8), (math.cos(a) * 50, -2, math.sin(a) * 27), "#2a0410",
                 scale=(1.8, 0.5, 0.7), rough=1.0, emit=0.8)


def door(k, pose=None):
    ang = {"half": 28, "open": 70}.get(pose, 0)
    for sx in (-1, 1):                                                      # stone jambs
        k.box((1.6, 2.0, 9.0), (sx * 4.0, 0, 4.5), STONE, rough=0.95)
        for j in range(5):
            k.box((1.9, 2.1, 0.25), (sx * 4.0, 0, 1.0 + j * 1.8), STONE2, bevel=0.05)
    for j in range(11):                                                     # pointed arch blocks
        t = j / 10
        a = math.pi * t
        x, z = -math.cos(a) * 4.0, 9.0 + math.sin(a) * 3.2 * (1 - abs(t - 0.5) * 0.4)
        k.box((1.5, 2.0, 1.4), (x, 0, z), STONE if j % 2 else STONE2, rot=(0, math.degrees(a) - 90, 0), bevel=0.08)
    k.box((1.2, 2.2, 1.6), (0, 0.1, 12.6), "#4a1a1e", rot=(0, 45, 0), emit=1.0)              # keystone
    k.box((9.6, 2.6, 0.4), (0, 0.4, 0.2), STONE2)                                            # step
    # the glow behind (seen through the gap)
    k.box((6.2, 0.2, 11.0), (0, -1.0, 5.6), RED_HOT, emit=5.0 if ang else 2.5, bevel=0.0)
    for sx in (-1, 1):                                                      # two leaves hinged at the jambs
        hx = sx * 3.2
        a = math.radians(ang)
        cxl = hx - sx * 1.6 * math.cos(a)
        cyl = -1.6 * math.sin(a) * 1.0
        rz = sx * ang
        k.box((3.2, 0.5, 10.5), (cxl, cyl, 5.4), RED, rot=(0, 0, rz), rough=0.5, emit=0.6)
        for j in range(4):                                                  # iron bands with studs
            k.box((3.25, 0.58, 0.32), (cxl, cyl, 1.4 + j * 2.6), IRON, rot=(0, 0, rz), bevel=0.04)
        k.torus(0.45, 0.09, (cxl - sx * 1.0 * math.cos(a), cyl + 0.4 - 1.0 * math.sin(a) * sx * 0, 5.0), "#8a6a2a",
                rot=(90, 0, rz))
    if not ang:
        k.box((0.12, 0.6, 10.4), (0, 0.05, 5.4), RED_HOT, emit=6.0, bevel=0.0)            # glowing seam
    k.box((7.0, 3.0, 0.08), (0, 1.8, 0.42), RED_HOT, emit=5.0, bevel=0.0)                    # light under the door


def trail(k):
    rng = random.Random(5)
    for i in range(22):
        y = i * 0.48
        sx = (-1) ** i
        k.box((0.32, 0.55, 0.03), (sx * 0.28 + rng.uniform(-0.1, 0.1), y, 0.02), RED_HOT, rot=(0, 0, rng.uniform(-12, 12)),
              emit=8.0, bevel=0.0)
        if i % 3 == 0:
            k.cyl(rng.uniform(0.08, 0.16), 0.03, (rng.uniform(-0.8, 0.8), y + 0.2, 0.02), RED_HOT, emit=10.0, bevel=0.0)


def nc(k, arg):
    what, _, pose = str(arg).partition(":")
    fn = dict(moon=lambda: moon(k, pose or None), skyeye=lambda: skyeye(k, pose or None),
              door=lambda: door(k, pose or None), trail=lambda: trail(k))
    if what not in fn:
        raise ValueError("unknown nc prop %r" % arg)
    fn[what]()
