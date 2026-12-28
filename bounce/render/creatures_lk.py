"""THE LAST KID OUT props (2026-12-28): the school's front door leaves (they slam at 3:00), the office door, ceiling
light fixtures that can go out one by one (each carries its own light), wall clocks at 2:59 and 3:00, the hall pass,
the janitor's ring of keys and the principal's drawer stuffed with hall passes."""
import math

import bpy

from creatures_sus import _quad, _light


def door_front(k):
    """one leaf of the school's front doors: hinged at x = 0, extends to +x (3.6 wide, 8 tall). Green steel frame,
    a tall wired-glass window, a silver push bar, a kick plate. Swing it with path yaw."""
    W, H, T = 3.6, 8.0, 0.32
    g = "#2e6a4a"
    k.box((W, T, 0.7), (W / 2, 0, 0.35), g, rough=0.4)
    k.box((W, T, 1.1), (W / 2, 0, H - 0.55), g, rough=0.4)
    k.box((0.55, T, H), (0.275, 0, H / 2), g, rough=0.4)
    k.box((0.55, T, H), (W - 0.275, 0, H / 2), g, rough=0.4)
    k.box((W, T, 2.0), (W / 2, 0, 1.7), g, rough=0.4)                           # lower panel
    k.box((W - 1.1, T * 0.4, 4.3), (W / 2, 0, 4.85), "#bfe4f2", rough=0.05, emit=0.35, bevel=0.0)   # glass
    for z in (3.6, 4.85, 6.1):
        k.box((W - 1.1, T * 0.5, 0.03), (W / 2, 0, z), "#7a8a90", bevel=0.0)    # wire in the glass
    for sy in (1, -1):
        k.box((W - 1.0, 0.18, 0.22), (W / 2, sy * 0.3, 3.4), "#c8ccd0", rough=0.25)                   # push bar
        for x in (0.7, W - 0.7):
            k.box((0.16, 0.3, 0.3), (x, sy * 0.2, 3.4), "#9aa0a6", rough=0.3)
        k.box((W - 0.3, 0.04, 0.6), (W / 2, sy * (T / 2 + 0.02), 0.4), "#b8bcc0", rough=0.3, bevel=0.0)   # kick plate
    for z in (1.0, 4.0, 7.0):
        k.cyl(0.08, 0.5, (0.03, 0, z), "#8a8f94")                               # hinges


def door_office(k):
    """the principal's office door: hinged at x = 0, extends +x (3.2 wide, 7.4 tall), dark wood, frosted glass with
    PRINCIPAL lettered on it, brass knob."""
    W, H, T = 3.2, 7.4, 0.28
    k.box((W, T, H), (W / 2, 0, H / 2), "#6a3f22", rough=0.55)
    for (cz, h) in ((1.6, 2.2),):
        k.box((W - 0.8, T + 0.06, h), (W / 2, 0, cz), "#5a341c", rough=0.6, bevel=0.06)
    k.box((W - 0.9, T + 0.04, 3.0), (W / 2, 0, 4.9), "#e8eef0", rough=0.2, emit=0.25, bevel=0.0)
    pts = [(W / 2 + 1.0, T / 2 + 0.05, 5.55), (W / 2 - 1.0, T / 2 + 0.05, 5.55),
           (W / 2 - 1.0, T / 2 + 0.05, 6.22), (W / 2 + 1.0, T / 2 + 0.05, 6.22)]
    _quad(k, "lk_principal.png", pts, 0.12)                                     # read from +y
    for sy in (1, -1):
        k.sphere(0.2, (W - 0.45, sy * 0.25, 3.5), "#c9a24a", rough=0.25)
        k.box((0.3, 0.05, 0.6), (W - 0.45, sy * 0.16, 3.4), "#a8822f", rough=0.3, bevel=0.0)


def tube(k):
    """a ceiling light: a long box fixture with a glowing diffuser and its own light below (hide it = lights out)."""
    k.box((2.2, 5.2, 0.3), (0, 0, 0.15), "#d8dadc", rough=0.5)
    k.box((1.8, 4.8, 0.08), (0, 0, -0.02), "#f4fbff", emit=9.0, bevel=0.0)
    L = bpy.data.lights.new("lk_tube", "AREA")
    L.energy = 1500.0; L.shape = "RECTANGLE"; L.size = 1.8; L.size_y = 4.8
    L.color = (0.95, 0.98, 1.0)
    try:
        L.use_shadow = False
    except AttributeError:
        pass
    ob = bpy.data.objects.new("lk_tube", L)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root
    ob.location = (0, 0, -0.1)


def _clock(k, hh, mm, r=0.95, frame="#2a2e34"):
    """a round wall clock facing +y, centred 0,0,r (hands at hh:mm)."""
    k.cyl(r + 0.12, 0.2, (0, -0.05, r), frame, rot=(90, 0, 0), sides=40, rough=0.35)
    k.cyl(r, 0.06, (0, 0.06, r), "#f6f2e6", rot=(90, 0, 0), sides=40, rough=0.5, bevel=0.0)
    for i in range(12):
        a = math.radians(i * 30)
        L = 0.22 if i % 3 == 0 else 0.11
        k.box((0.06 if i % 3 else 0.09, 0.03, L), (math.sin(a) * (r - 0.18), 0.1, r + math.cos(a) * (r - 0.18)),
              "#1a1c20", rot=(0, math.degrees(a), 0), bevel=0.0)

    def hand(ang, ln, w, col, y):
        a = math.radians(ang)
        k.box((w, 0.03, ln), (math.sin(a) * ln * 0.42, y, r + math.cos(a) * ln * 0.42), col,
              rot=(0, ang, 0), bevel=0.0)
    hand((hh % 12 + mm / 60.0) * 30.0, r * 0.55, 0.11, "#1a1c20", 0.12)
    hand(mm * 6.0, r * 0.85, 0.07, "#1a1c20", 0.135)
    hand(mm * 6.0 + 140, r * 0.8, 0.03, "#d33a2c", 0.15)                       # red second hand
    k.cyl(0.07, 0.06, (0, 0.17, r), "#d33a2c", rot=(90, 0, 0), sides=12, bevel=0.0)


def clock_259(k):
    _clock(k, 2, 59)


def clock_300(k):
    _clock(k, 3, 0)


def pass_held(k):
    """the HALL PASS: a yellow card on a lanyard-free wooden paddle, held up (card faces +y)."""
    k.box((0.16, 0.16, 0.7), (0, 0, 0.35), "#8a5a2a", rough=0.6)
    k.box((0.9, 0.06, 1.25), (0, 0, 1.3), "#1e2a5a", rough=0.5, bevel=0.0)
    for sy, flip in ((1, False), (-1, True)):
        y = sy * 0.045
        if not flip:
            pts = [(0.4, y, 0.73), (-0.4, y, 0.73), (-0.4, y, 1.87), (0.4, y, 1.87)]
        else:
            pts = [(-0.4, y, 0.73), (0.4, y, 0.73), (0.4, y, 1.87), (-0.4, y, 1.87)]
        _quad(k, "lk_pass.png", pts, 0.35)


def keys(k):
    """the janitor's big ring of keys (held out, jingling)."""
    k.torus(0.42, 0.05, (0, 0, 0.9), "#c9b26a", rot=(90, 0, 0), seg=24, ring=8, rough=0.3)
    for i in range(8):
        a = math.radians(-70 + i * 20)
        x, z = math.sin(a) * 0.42, 0.9 - math.cos(a) * 0.42
        col = "#c9a24a" if i % 2 else "#b8bcc0"
        k.box((0.1, 0.04, 0.42), (x + math.sin(a) * 0.2, 0, z - math.cos(a) * 0.2), col, rot=(0, -math.degrees(a), 0),
              rough=0.3, bevel=0.0)
        k.box((0.2, 0.05, 0.16), (x, 0, z), col, rot=(0, -math.degrees(a), 0), rough=0.3, bevel=0.0)


def pass_drawer(k):
    """the principal's big desk drawer, pulled out and stuffed with yellow hall passes (front faces +y)."""
    k.box((3.4, 2.4, 0.12), (0, 0, 0.06), "#5a341c", rough=0.6)
    for sx in (1, -1):
        k.box((0.12, 2.4, 1.1), (sx * 1.64, 0, 0.55), "#5a341c", rough=0.6)
    k.box((3.4, 0.12, 1.1), (0, -1.14, 0.55), "#5a341c", rough=0.6)
    k.box((3.7, 0.18, 1.4), (0, 1.25, 0.6), "#6a3f22", rough=0.55)
    k.box((0.9, 0.16, 0.18), (0, 1.4, 0.75), "#c9a24a", rough=0.25)
    import random
    rr = random.Random(7)
    for row in range(5):
        for col in range(7):
            x = -1.35 + col * 0.45 + rr.uniform(-0.05, 0.05)
            y = -0.85 + row * 0.42
            t = rr.uniform(-12, 12)
            k.box((0.38, 0.05, 0.9), (x, y, 0.62 + rr.uniform(-0.04, 0.08)), "#f5cd30", rot=(-18, t, 0), rough=0.6,
                  emit=0.15, bevel=0.0)
            k.box((0.3, 0.055, 0.1), (x, y, 0.9), "#1e2a5a", rot=(-18, t, 0), bevel=0.0)
    _light(k, (0, 0.4, 1.6), 120.0, "#ffe08a", 0.4)
