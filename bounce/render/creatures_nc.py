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
    for i in range(30):                                                     # branching sub-veins
        a = 2 * math.pi * i / 30 + rng.uniform(-0.1, 0.1)
        r = rng.uniform(13, 19)
        for t in range(2):
            b_ = a + rng.uniform(-0.25, 0.25)
            k.box((rng.uniform(1.5, 3.5), 0.2, 0.18), (math.cos(b_) * r * 1.22, 9.5, math.sin(b_) * r * 0.64), "#8a0a14",
                  rot=(0, -math.degrees(a) + rng.uniform(-50, 50), 0), emit=1.5, bevel=0.0)
    for sx in (-1, 1):                                                      # yellowed, sore corners of the eye
        k.sphere(4.0, (sx * 21.0, 8.4, 0), "#c88a6a", scale=(1.2, 0.3, 1.0), emit=0.6)
        k.sphere(1.6, (sx * 23.0, 8.8, 0), "#7a1a20", scale=(1.0, 0.3, 1.0), emit=0.6)
    for j, (rr, col, em) in enumerate(((10.2, "#c8280a", 9.0), (7.4, "#ffb03a", 15.0), (4.2, "#ff6a1a", 12.0))):
        k.torus(rr, 0.28, (0, 9.95 + j * 0.05, 0), col, rot=(90, 0, 0), emit=em)          # rings in the iris
    for i in range(46):                                                     # dark flecks in the iris
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(3.0, 10.4)
        k.sphere(rng.uniform(0.18, 0.4), (math.cos(a) * r, 10.15, math.sin(a) * r), "#5a1204", scale=(1, 0.3, 1), emit=1.0)
    k.box((3.4, 0.3, 16.2), (0, 10.25, 0), "#3a0602", emit=1.5, bevel=1.0)                # glowing rim of the pupil
    k.sphere(0.7, (-2.6, 10.45, -4.2), "#ffffff", emit=10.0)                              # second, smaller glint
    k.sphere(1.0, (0, 10.4, 3.0), "#c8d8ff", scale=(0.5, 0.2, 0.8), emit=4.0)          # the moon reflected in the pupil
    for sz in (-1, 1):                                                      # lashes and creases on both lids
        for i in range(19):
            t = (i - 9) / 9.5
            x = t * 21.0
            z = sz * (9.4 - (t * t) * 3.0)
            k.box((0.55, 0.5, rng.uniform(2.4, 4.0)), (x, 8.9, z + sz * 1.6), "#3a060c",
                  rot=(0, -t * 28 * sz, 0), bevel=0.2)
        for c_ in range(3):
            k.box((36 - c_ * 7, 0.4, 0.5), (0, 3.0 + c_ * 0.4, sz * (14.0 + c_ * 2.4)), "#1a0206", emit=0.6, bevel=0.2)
    for i in range(10):                                                     # little burning eyes watching from the rift
        a = rng.uniform(0, 2 * math.pi)
        x, z = math.cos(a) * rng.uniform(32, 42), math.sin(a) * rng.uniform(18, 22)
        k.sphere(1.0, (x, -1, z), "#ff4a1a", scale=(1.6, 0.3, 0.7), emit=10.0)
        k.box((0.3, 0.4, 1.2), (x, -0.6, z), "#000000", bevel=0.1)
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
    rng_d = random.Random(17)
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
        k.box((3.2, 0.5, 10.5), (cxl, cyl, 5.4), RED, rot=(0, 0, rz), rough=0.5, emit=0.15)
        for j in range(4):                                                  # iron bands with studs
            k.box((3.25, 0.58, 0.32), (cxl, cyl, 1.4 + j * 2.6), IRON, rot=(0, 0, rz), bevel=0.04)
        k.torus(0.45, 0.09, (cxl - sx * 1.0 * math.cos(a), cyl + 0.4 - 1.0 * math.sin(a) * sx * 0, 5.0), "#8a6a2a",
                rot=(90, 0, rz))
        c, sn = math.cos(math.radians(rz)), math.sin(math.radians(rz))
        def at(u, v):                                                       # a point on this leaf (u across, v out)
            return (cxl + u * c - v * sn, cyl + u * sn + v * c)
        for side in (-1, 1):
            v = side * 0.27
            for g in range(4):                                              # plank grooves
                x_, y_ = at(-1.2 + g * 0.8, v)
                k.box((0.06, 0.04, 10.4), (x_, y_, 5.4), "#4a0a10", rot=(0, 0, rz), bevel=0.0)
            for j in range(4):                                              # rivets on every band
                for g in range(5):
                    x_, y_ = at(-1.3 + g * 0.65, side * 0.33)
                    k.sphere(0.09, (x_, y_, 1.4 + j * 2.6), "#3a3036", rough=0.4)
            x_, y_ = at(-sx * 0.2, side * 0.3)                              # a carved glowing eye on each leaf
            k.torus(0.75, 0.08, (x_, y_, 7.6), RED_HOT, rot=(90, 0, rz), emit=5.0)
            k.sphere(0.32, (x_, y_, 7.6), "#ff6a2a", scale=(1, 0.3, 1.4), emit=7.0)
            k.box((0.08, 0.06, 0.5), (x_, y_ + side * 0.02, 7.6), "#000000", rot=(0, 0, rz), bevel=0.0)
            for r_ in range(6):                                             # rune marks round the eye
                aa = 2 * math.pi * r_ / 6
                x2, y2 = at(-sx * 0.2 + math.cos(aa) * 1.15, side * 0.3)
                k.box((0.2, 0.05, 0.38), (x2, y2, 7.6 + math.sin(aa) * 1.15), RED_HOT, rot=(0, aa * 57.3, rz),
                      emit=3.5, bevel=0.0)
            for j in range(3):                                              # cracks leaking red light
                x2, y2 = at(-sx * rng_d.uniform(-1.0, 1.0), side * 0.27)
                k.box((0.06, 0.05, rng_d.uniform(0.8, 1.8)), (x2, y2, rng_d.uniform(2, 5)), RED_HOT,
                      rot=(0, rng_d.uniform(-30, 30), rz), emit=4.0, bevel=0.0)
    for j in range(16):                                                     # carved runes glowing round the arch
        t = (j + 0.5) / 16
        a = math.pi * t
        x, z = -math.cos(a) * 4.9, 9.0 + math.sin(a) * 4.0 * (1 - abs(t - 0.5) * 0.4)
        k.box((0.32, 0.1, 0.42), (x, -1.08, z), RED_HOT, rot=(0, math.degrees(a), 0), emit=3.0, bevel=0.0)
    for sx in (-1, 1):                                                      # dark roots creeping over the stone
        for j in range(5):
            k.box((0.16, 0.2, rng_d.uniform(1.5, 3.0)), (sx * (4.4 + rng_d.uniform(-0.3, 0.3)), -1.1,
                  rng_d.uniform(1, 10)), "#120c0e", rot=(0, rng_d.uniform(-35, 35), 0), rough=0.9)
        for j in range(4):                                                  # melted candles on the step
            h = rng_d.uniform(0.3, 0.9)
            k.cyl(0.12, h, (sx * rng_d.uniform(2.5, 4.4), -1.0 - rng_d.uniform(0, 0.4), 0.4 + h / 2), "#e0d4b8", rough=0.8)
    if not ang:
        k.box((0.12, 0.6, 10.4), (0, 0.05, 5.4), RED_HOT, emit=6.0, bevel=0.0)            # glowing seam
        for j in range(6):                                                  # chains crossed over the closed door
            for sz in (-1, 1):
                k.box((0.5, 0.2, 0.18 if j % 2 else 0.3), (-2.5 + j * 1.0, -0.42, 6.0 + sz * (-2.5 + j * 1.0) * 0.6),
                      "#2a2228", rot=(0, sz * 31, 0), rough=0.4)
        k.box((0.8, 0.4, 1.0), (0, -0.5, 6.0), "#5a4a2a", rough=0.4)                    # an old padlock
        k.torus(0.3, 0.07, (0, -0.5, 6.6), "#5a4a2a", rot=(90, 0, 0))
    k.box((7.0, 3.0, 0.08), (0, 1.8, 0.42), RED_HOT, emit=5.0, bevel=0.0)                    # light under the door


def trail(k):
    """glowing red footprints (sole + heel) with small drips between them, fading softly."""
    rng = random.Random(5)
    for i in range(14):
        y = i * 0.72
        sx = (-1) ** i
        x = sx * 0.24 + rng.uniform(-0.05, 0.05)
        yaw = rng.uniform(-8, 8)
        k.box((0.3, 0.42, 0.02), (x, y + 0.12, 0.03), "#ff3a2a", rot=(0, 0, yaw), emit=2.4, bevel=0.0)   # sole
        k.box((0.24, 0.2, 0.02), (x, y - 0.2, 0.03), "#ff3a2a", rot=(0, 0, yaw), emit=2.4, bevel=0.0)    # heel
        for t in range(3):                                                  # toes
            k.cyl(0.05, 0.02, (x - 0.09 + t * 0.09, y + 0.38, 0.03), "#ff5a3a", emit=2.4, bevel=0.0)
        if i % 2 == 0:
            k.cyl(rng.uniform(0.05, 0.1), 0.02, (rng.uniform(-0.6, 0.6), y + 0.36, 0.03), "#c01a14", emit=1.6, bevel=0.0)


def nc(k, arg):
    what, _, pose = str(arg).partition(":")
    fn = dict(moon=lambda: moon(k, pose or None), skyeye=lambda: skyeye(k, pose or None),
              door=lambda: door(k, pose or None), trail=lambda: trail(k))
    if what not in fn:
        raise ValueError("unknown nc prop %r" % arg)
    fn[what]()
