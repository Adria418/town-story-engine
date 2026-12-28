"""Bug creatures for the cooties story (2026-11-19): chunky Roblox-style bugs built from bevelled parts.

Styles (all face +y at yaw 0, base at z = 0, kid-sized so `scale` sets the size the same way turkeys do):
  beetle      a kid turned into a beetle: green shell, big cartoon eyes      ("beetle:#ef4444" adds a cap in that colour)
  ladybug     red shell with black dots                                       ("ladybug:sash" adds the mayor's sash)
  firefly     dark body, glowing yellow tail, flapping wings (fly it with "z")
  cootie      the small cootie bug that spreads it (green, big eyes); scale 0.3-0.5 for swarms
  queen       the Cootie Queen: crowned, angry face, purple-spotted, big wings; use scale 3.5-4.5
  dog         a friendly brown dog with floppy ears and a red collar (scale 0.8)
  gatekeeper  the maze's stone giant ("gatekeeper[:reach|:wide][:red]"); use scale 3.5-4.5
  hush        the Hush, the wind-up maze monster ("hush[:reach|:wide|:hunch]"); ~11 tall at scale 1, use scale 2.4-2.8
  listener    the Listener, blind crawler whose head plates are its ears ("listener[:crawl|:rear|:low][:closed]")

Wing pivots are empties named "bugwing_L/R"; sets.prop() keyframes their flap along the prop's path.
Used through the turkey/creature system: plan beat "turkeys": [{"id": "q", "style": "queen", "scale": 4, ...}].
"""
import math

import proplib

STYLES = ("beetle", "ladybug", "firefly", "cootie", "queen", "dog", "gatekeeper", "cat", "hush", "listener", "babysitter", "bt", "cloud", "lu", "jar", "dl", "pk", "nc", "sus")


def _eyes(k, x0, y, z, r=0.32, angry=False):
    for sx in (-1, 1):
        k.sphere(r, (sx * x0, y, z), "#ffffff", scale=(1, 0.55, 1.15), rough=0.3)
        k.sphere(r * 0.48, (sx * x0 * 0.92, y + r * 0.42, z - r * 0.15), "#111111", scale=(1, 0.5, 1), rough=0.2)
        k.sphere(r * 0.14, (sx * x0 * 0.86, y + r * 0.62, z), "#ffffff", rough=0.2)           # catch-light
        if angry:
            k.box((r * 2.2, 0.18, 0.2), (sx * x0, y + 0.05, z + r * 1.25), "#111111", rot=(0, sx * 22, 0), bevel=0.05)


def _legs(k, color, n=3, half_w=1.1, ys=(0.9, 0.0, -0.9), z=0.75, thick=0.22, reach=0.9):
    for sx in (-1, 1):
        for y in ys[:n]:
            k.box((reach, thick, thick), (sx * (half_w + reach / 2 - 0.1), y, z), color, rot=(0, sx * -20, 0), bevel=0.06)
            k.box((thick, thick, z + 0.1), (sx * (half_w + reach - 0.15), y, (z + 0.1) / 2), color, bevel=0.06)


def _antennae(k, x0, y, z, color, tip, length=1.1):
    for sx in (-1, 1):
        k.box((0.1, 0.1, length), (sx * x0, y + 0.25, z + length / 2), color, rot=(-25, sx * 20, 0), bevel=0.03)
        k.sphere(0.16, (sx * (x0 + 0.2), y + 0.55, z + length * 0.95), tip)


def _wings(k, x0, y, z, L, W, color="#dff6ff", emit=0.35, tilt=20):
    """Two wing pivots (bugwing_L / bugwing_R) at the back; each holds a translucent-looking pane + a vein."""
    import bpy
    for sx, nm in ((-1, "L"), (1, "R")):
        piv = bpy.data.objects.new("bugwing_" + nm, None)
        bpy.context.scene.collection.objects.link(piv)
        piv.parent = k.root
        piv.location = (sx * x0, y, z)
        piv["side"] = sx
        w = k.sphere(1.0, (0, 0, 0), color, scale=(L / 2, W / 2, 0.05), emit=emit, rough=0.2)   # oval wing
        v = k.box((L * 0.85, 0.08, 0.07), (0, 0, 0), "#7dd3fc", bevel=0.02)                     # vein
        for o in (w, v):
            o.parent = piv
            o.location = (sx * L / 2, -W * 0.3, 0.0 if o is w else 0.05)
            o.rotation_euler = (0, 0, math.radians(sx * -tilt))


def beetle(k, cap=None, shell="#2fa84f", dots=None):
    dark = "#14532d" if not dots else "#111111"
    k.box((2.3, 3.0, 0.6), (0, -0.1, 0.75), "#1f2937", bevel=0.2)                          # belly
    k.sphere(1.45, (0, -0.25, 1.35), shell, scale=(0.95, 1.2, 0.62), rough=0.25)           # shell
    k.box((0.09, 3.2, 0.12), (0, -0.25, 2.25), dark, rot=(0, 0, 0), bevel=0.02)             # wing-case split
    if dots:
        for (x, y) in ((-0.7, 0.4), (0.7, 0.4), (-0.85, -0.7), (0.85, -0.7), (-0.4, -1.5), (0.4, -1.5), (0, 0.9)):
            k.sphere(0.28, (x, y - 0.25, 2.0 - 0.15 * abs(x)), "#111111", scale=(1, 1, 0.45), rough=0.3)
    k.box((1.5, 1.2, 1.15), (0, 1.7, 1.3), "#1f2937", bevel=0.3)                            # head
    _eyes(k, 0.42, 2.25, 1.55, r=0.3)
    k.box((0.5, 0.1, 0.12), (0, 2.32, 0.95), "#111111", bevel=0.03)                         # mouth
    _antennae(k, 0.35, 1.9, 1.85, "#111111", "#111111")
    _legs(k, "#111111", half_w=1.0, ys=(0.8, -0.1, -1.0), z=0.7)
    if cap:                                                                                 # the kid's cap
        k.box((1.3, 1.2, 0.45), (0, 1.65, 2.05), cap, bevel=0.15)
        k.box((1.2, 0.8, 0.12), (0, 2.4, 1.86), cap, bevel=0.04)


def ladybug(k, sash=False):
    beetle(k, shell="#e11d2e", dots=True)
    if sash:
        k.box((0.35, 0.12, 2.6), (0, 0.5, 1.75), "#facc15", rot=(55, 0, 90), bevel=0.04)


def firefly(k):
    k.box((1.3, 1.4, 1.1), (0, 0.4, 1.5), "#3f2a1d", bevel=0.3)                             # thorax
    k.box((1.15, 1.8, 1.0), (0, -1.1, 1.35), "#fde047", emit=3.0, bevel=0.35)               # glowing tail
    k.box((1.1, 1.0, 1.0), (0, 1.5, 1.6), "#1f2937", bevel=0.3)                             # head
    k.box((1.25, 0.5, 0.25), (0, 1.3, 2.15), "#ef4444", bevel=0.08)                         # red head shield
    _eyes(k, 0.32, 2.0, 1.65, r=0.26)
    _antennae(k, 0.25, 1.6, 2.0, "#111111", "#111111", length=1.0)
    _legs(k, "#111111", half_w=0.6, ys=(0.7, 0.2, -0.3), z=0.85, thick=0.16, reach=0.6)
    _wings(k, 0.35, 0.2, 2.1, 2.3, 1.3)


def cootie(k):
    k.sphere(1.0, (0, -0.1, 1.15), "#5fd13f", scale=(1.0, 1.2, 0.85), rough=0.4)            # round body
    for (x, y, z) in ((-0.55, -0.6, 1.7), (0.6, -0.2, 1.8), (0.0, -1.1, 1.3), (0.7, -0.9, 1.1)):
        k.sphere(0.22, (x, y, z), "#3c9a2a", scale=(1, 1, 0.5), rough=0.4)
    k.sphere(0.75, (0, 1.05, 1.4), "#7ee05a", rough=0.4)                                     # head
    _eyes(k, 0.3, 1.62, 1.55, r=0.3)
    k.box((0.45, 0.1, 0.1), (0, 1.78, 1.05), "#14532d", bevel=0.03)
    _antennae(k, 0.3, 1.05, 2.0, "#14532d", "#a3e635", length=0.9)
    _legs(k, "#14532d", half_w=0.85, ys=(0.6, -0.1, -0.8), z=0.6, thick=0.17, reach=0.7)


def queen(k):
    body, spot, dark = "#4fbf35", "#7c3aed", "#14532d"
    k.sphere(1.3, (0, -1.4, 1.5), body, scale=(1.0, 1.35, 0.8), rough=0.35)                 # abdomen
    k.box((2.1, 1.6, 1.6), (0, 0.4, 1.7), body, bevel=0.4)                                   # thorax
    for (x, y, z) in ((-0.7, -1.2, 2.3), (0.75, -1.8, 2.1), (0.1, -2.5, 1.8), (-0.9, -2.2, 1.3), (0.9, -0.7, 2.2)):
        k.sphere(0.3, (x, y, z), spot, scale=(1, 1, 0.5), rough=0.3)
    k.box((2.0, 1.7, 1.7), (0, 1.75, 2.35), "#5fd13f", bevel=0.45)                           # big head
    _eyes(k, 0.48, 2.6, 2.55, r=0.38, angry=True)
    k.box((1.0, 0.12, 0.2), (0, 2.66, 1.85), "#111111", bevel=0.04)                          # frown
    for sx in (-1, 1):                                                                       # mandibles
        k.box((0.25, 0.8, 0.25), (sx * 0.45, 2.75, 1.55), dark, rot=(0, 0, sx * 25), bevel=0.08)
    gold = "#facc15"
    k.box((1.5, 1.2, 0.3), (0, 1.75, 3.35), gold, bevel=0.08)                                # crown band
    for i, x in enumerate((-0.55, 0.0, 0.55)):
        k.cyl(0.22, 0.6, (x, 1.75 + (0.35 if i == 1 else 0.0), 3.75), gold, r2=0.02, sides=4, bevel=0.0)
        k.sphere(0.1, (x, 2.3, 3.4), ("#ef4444", "#3b82f6", "#ef4444")[i])
    _antennae(k, 0.55, 1.75, 3.3, dark, "#a3e635", length=1.3)
    _legs(k, dark, half_w=1.0, ys=(0.9, 0.0, -0.9), z=1.0, thick=0.3, reach=1.2)
    _wings(k, 0.6, -0.2, 2.6, 3.2, 1.8, color="#e9d5ff", emit=0.4, tilt=25)


def dog(k, coat="#c58a50"):
    k.box((1.3, 2.6, 1.2), (0, 0, 1.55), coat, bevel=0.3)                                  # body
    k.box((1.15, 1.1, 1.05), (0, 1.55, 2.35), coat, bevel=0.3)                             # head
    k.box((0.7, 0.7, 0.5), (0, 2.25, 2.15), "#e8c79c", bevel=0.18)                         # snout
    k.sphere(0.16, (0, 2.62, 2.3), "#111111", rough=0.3)                                   # nose
    k.box((0.4, 0.04, 0.12), (0, 2.6, 1.98), "#7f1d1d", bevel=0.03)                        # mouth
    k.box((0.3, 0.15, 0.32), (0, 2.5, 1.8), "#f472b6", bevel=0.08)                         # tongue
    for sx in (-1, 1):
        k.sphere(0.13, (sx * 0.3, 2.1, 2.6), "#111111", rough=0.2)                         # eyes
        k.sphere(0.04, (sx * 0.27, 2.21, 2.65), "#ffffff", rough=0.2)
        k.box((0.3, 0.45, 0.7), (sx * 0.62, 1.4, 2.5), "#7c4a24", rot=(0, sx * -15, 0), bevel=0.1)   # floppy ears
        for y in (0.9, -0.9):
            k.box((0.38, 0.38, 1.0), (sx * 0.4, y, 0.5), coat, bevel=0.1)                  # legs
            k.box((0.42, 0.5, 0.18), (sx * 0.4, y + 0.08, 0.09), "#e8c79c", bevel=0.06)    # paws
    k.box((0.22, 0.9, 0.22), (0, -1.6, 2.2), coat, rot=(-40, 0, 0), bevel=0.08)            # tail
    k.box((1.2, 0.2, 0.25), (0, 1.0, 2.0), "#ef4444", bevel=0.06)                          # collar


def cat(k, ice=False, lick=True):
    """Cubito: a chunky orange tabby sitting up; "cat:ice" = frozen solid in pale blue ice, mid-lick."""
    coat, belly, stripe = ("#a5d8ff", "#e0f2fe", "#7cc4f0") if ice else ("#f59e0b", "#fde68a", "#b45309")
    k.box((1.2, 1.5, 1.2), (0, 0, 0.75), coat, bevel=0.3)                                    # body (sitting)
    k.box((1.0, 0.9, 0.9), (0, 0.45, 1.25), belly, bevel=0.25)                              # chest
    k.box((1.15, 1.0, 1.0), (0, 0.35, 2.1), coat, bevel=0.3)                                # head
    for sx in (-1, 1):
        k.box((0.32, 0.2, 0.45), (sx * 0.38, 0.35, 2.75), coat, rot=(0, sx * 12, 0), bevel=0.06)   # ears
        k.box((0.16, 0.06, 0.22), (sx * 0.38, 0.27, 2.75), "#fda4af" if not ice else "#e0f2fe", bevel=0.02)
        k.sphere(0.12, (sx * 0.24, 0.87, 2.25), "#111111", rough=0.2)                       # eyes
        k.box((0.32, 0.4, 0.5), (sx * 0.35, 0.55, 0.25), coat, bevel=0.1)                   # front paws
        for j in range(3):
            k.box((0.4, 0.03, 0.03), (sx * 0.45, 0.87, 2.0 - j * 0.06), "#f8fafc", rot=(0, 0, sx * (8 - j * 8)), bevel=0.0)
    for z in (0.6, 1.0, 1.9):
        k.box((1.22, 0.2, 0.12), (0, -0.3, z), stripe, bevel=0.03)
    k.box((0.25, 0.2, 0.16), (0, 0.88, 2.05), "#f472b6" if not ice else "#bae6fd", bevel=0.05)      # nose
    if lick:
        k.box((0.22, 0.25, 0.3), (0, 0.95, 1.82), "#f472b6" if not ice else "#bae6fd", rot=(20, 0, 0), bevel=0.06)  # tongue out
    k.box((0.25, 1.4, 0.25), (0.5, -0.9, 0.5), coat, rot=(-30, 0, 30), bevel=0.08)          # tail
    if ice:
        for (x, y, z) in ((0.4, 0.6, 2.7), (-0.5, -0.2, 1.5), (0.6, 0.3, 0.9)):
            k.box((0.25, 0.25, 0.25), (x, y, z), "#ffffff", rot=(45, 45, 0), emit=0.4, bevel=0.0)  # frost sparkles


def gatekeeper(k, pose="down", red=False):
    """The maze's Gatekeeper (2026-11-20): a hunched stone giant, mossy, heavy brow, glowing eyes (cyan, or red when
    it hunts), a big nose (it sniffs) and arms so long the fists hang by its ankles. Kid-sized like the other
    creatures: about 7.3 tall at scale 1, so scale 3.5-4.5 makes it 26-33 studs (the maze walls are 36).
    pose: "down" (arms hanging), "reach" (both arms straight forward, hands open), "wide" (arms out to the sides,
    wall to wall). Build variants and swap them with show/hide to change pose or eye colour."""
    import bpy
    st, st2, moss = "#a2a6aa", "#b3b6b8", "#4f9a3f"
    eye = "#ff2a2a" if red else "#5ef2ff"
    dark = eye                                                         # cracks glow with the eyes (reads at night)
    for sx in (-1, 1):                                                                    # legs + feet
        k.box((1.2, 1.3, 2.4), (sx * 0.8, -0.1, 1.3), st, rough=0.9, bevel=0.12)
        k.box((1.5, 1.9, 0.6), (sx * 0.8, 0.15, 0.3), st2, rough=0.9, bevel=0.12)
        k.box((0.7, 0.12, 0.07), (sx * 0.8, 0.56, 1.6), dark, emit=2.5, rough=0.9, bevel=0.0)       # knee crack
    k.box((2.9, 1.5, 0.9), (0, -0.1, 2.9), st2, rough=0.9, bevel=0.15)                   # hips
    k.box((3.8, 2.1, 2.9), (0, 0.1, 4.7), st, rot=(10, 0, 0), rough=0.9, bevel=0.2)       # hunched torso
    k.box((1.6, 0.12, 0.08), (0.6, 1.2, 4.2), dark, rot=(10, 0, 20), emit=2.5, rough=0.9, bevel=0.0)    # cracks
    k.box((0.08, 0.12, 1.0), (-0.9, 1.2, 5.2), dark, rot=(10, 12, 0), emit=2.5, rough=0.9, bevel=0.0)
    for sx in (-1, 1):                                                                    # mossy shoulders
        k.box((1.5, 1.9, 0.5), (sx * 1.6, 0.0, 6.25), moss, rough=0.95, bevel=0.15)
    k.box((2.2, 2.0, 1.8), (0, 0.75, 6.8), st2, rough=0.9, bevel=0.2)                     # head
    k.box((2.4, 0.7, 0.55), (0, 1.75, 7.35), st, rough=0.9, bevel=0.12)                   # heavy brow
    for sx in (-1, 1):
        k.box((0.6, 0.12, 0.3), (sx * 0.5, 1.78, 6.95), eye, emit=9.0, rough=0.4, bevel=0.03)   # glowing eyes
    k.box((0.55, 0.7, 0.75), (0, 1.95, 6.55), st, rough=0.9, bevel=0.12)                  # big nose
    k.box((1.3, 0.12, 0.14), (0, 1.77, 6.0), "#2b2f36", rough=0.9, bevel=0.0)                  # stone mouth slit
    k.box((1.2, 1.4, 0.4), (0.2, 0.6, 7.85), moss, rough=0.95, bevel=0.12)                # moss on its head
    for sx, nm in ((-1, "L"), (1, "R")):                                                  # long arms on pivots
        piv = bpy.data.objects.new("gk_arm_" + nm, None)
        bpy.context.scene.collection.objects.link(piv)
        piv.parent = k.root
        piv.location = (sx * 2.35, 0.2, 6.0)
        parts = [k.box((1.1, 1.1, 2.8), (0, 0, -1.4), st, rough=0.9, bevel=0.12),        # upper arm
                 k.box((1.2, 1.2, 2.6), (0, 0.05, -4.0), st2, rough=0.9, bevel=0.12),     # forearm
                 k.box((1.6, 1.4, 1.3), (0, 0.1, -5.9), st, rough=0.9, bevel=0.15),       # big hand
                 k.box((0.35, 0.4, 0.8), (-0.5, 0.55, -6.7), st2, rough=0.9, bevel=0.06),  # fingers
                 k.box((0.35, 0.4, 0.8), (0.0, 0.6, -6.75), st2, rough=0.9, bevel=0.06),
                 k.box((0.35, 0.4, 0.8), (0.5, 0.55, -6.7), st2, rough=0.9, bevel=0.06),
                 k.box((0.6, 0.12, 0.07), (0.1, 0.6, -2.6), dark, emit=2.5, rough=0.9, bevel=0.0)]    # elbow crack
        for o in parts:
            loc = o.location.copy()
            o.parent = piv
            o.location = loc
        if pose == "reach":
            piv.rotation_euler = (math.radians(95), 0, math.radians(sx * 6))
        elif pose == "wide":
            piv.rotation_euler = (math.radians(-15), math.radians(sx * 95), 0)
        else:
            piv.rotation_euler = (math.radians(6), math.radians(sx * 6), 0)


def _reparent(objs, piv):
    """Kit parts are made around the root; these were placed in the pivot's own space, so keep their location."""
    for o in objs:
        loc = o.location.copy()
        o.parent = piv
        o.location = loc


def hush(k, pose="down"):
    """The Hush (2026-12-23, "never let the music stop"): a wind-up monster that only moves while its music box plays.
    Very tall and thin (about 14.5 studs at scale 1 with its hat; scale 2 = 29, the maze walls are 36). A broken
    porcelain doll face (one half a staring glass-eyed doll, the other half shattered into a black hole with one cold
    eye glowing inside), long black hair; a filthy, patched striped suit and long coat; doll
    ball-joints at the knees and elbows; arms so long its claw fingers drag on the ground; a big brass wind-up key in
    its back. Pivots: hush_key (spin about local y while it moves), hush_head (tilt), hush_arm_L/R, hush_waist.
    pose: down (arms hanging), reach (one arm stretched at you), wide (arms out wall to wall), hunch (bent forward,
    head low, hunting)."""
    import bpy
    suit, suit2, stripe = "#2b2830", "#1f1c24", "#5c2626"
    porc, porc2, crack = "#e6dfcf", "#cfc5ad", "#231a1f"
    brass, brass2 = "#b8892b", "#7d5a1c"
    black = "#0f0c10"

    def pivot(name, loc, parent=None):
        o = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(o)
        o.parent = parent or k.root
        o.location = loc
        return o

    # ---- legs (hips at z 6): long and thin, knock-kneed, trousers too short, porcelain ankles, long curled shoes
    for sx in (-1, 1):
        k.box((0.6, 0.6, 2.9), (sx * 0.5, 0, 4.55), suit, rough=0.9, bevel=0.06)
        k.sphere(0.34, (sx * 0.44, 0.05, 3.05), porc, rough=0.22)                              # knee ball joint
        k.box((0.48, 0.48, 2.2), (sx * 0.42, 0, 1.75), suit2, rough=0.9, bevel=0.06)
        k.box((0.34, 0.34, 0.6), (sx * 0.42, 0, 0.55), porc2, rough=0.3, bevel=0.05)           # bare ankle
        k.box((0.56, 1.9, 0.34), (sx * 0.42, 0.5, 0.17), black, rough=0.5, bevel=0.1)          # long shoe
        k.box((0.3, 0.55, 0.28), (sx * 0.42, 1.5, 0.38), black, rot=(-35, 0, 0), rough=0.5, bevel=0.08)  # curled toe
        for z in (1.2, 2.2, 3.9, 5.0):
            k.box((0.62, 0.62, 0.08), (sx * 0.5 if z > 3 else sx * 0.42, 0, z), stripe, rough=0.9, bevel=0.0)
    waist = pivot("hush_waist", (0, 0, 6.0))
    up = []
    # ---- torso: narrow, tall, a long ragged tailcoat
    up.append(k.box((1.8, 1.0, 3.4), (0, 0, 7.7), suit, rough=0.85, bevel=0.1))
    for x in (-0.55, -0.18, 0.18, 0.55):
        up.append(k.box((0.08, 1.03, 3.3), (x, 0, 7.75), stripe, rough=0.9, bevel=0.0))       # dull red pinstripes
    for (cx, cz, w, h, c) in ((-0.42, 8.5, 0.65, 0.6, "#5a4a3a"), (0.48, 7.0, 0.55, 0.5, "#3f4a35")):
        up.append(k.box((w, 0.08, h), (cx, 0.52, cz), c, rough=0.95, bevel=0.0))              # patches
        for dx in (-0.2, 0.0, 0.2):
            up.append(k.box((0.05, 0.1, 0.24), (cx + dx, 0.57, cz + h / 2), "#d8cfb6", rot=(0, 35, 0), bevel=0.0))
    for z in (8.7, 8.0, 7.3, 6.6):
        up.append(k.cyl(0.1, 0.08, (0.0, 0.53, z), brass2, rot=(90, 0, 0), rough=0.4))         # tarnished buttons
    # ---- long thin neck and the head on its own pivot (tilted)
    up.append(k.cyl(0.14, 1.3, (0, -0.05, 10.15), "#26272b", rough=0.4))                       # metal neck rod
    for z in (9.7, 10.05, 10.4, 10.7):
        up.append(k.cyl(0.24, 0.12, (0, -0.05, z), "#4a4c52", rough=0.35))                     # spine rings
    for j, (x, y, c) in enumerate(((-0.18, 0.12, "#d23b2b"), (0.18, 0.1, "#2f6fd1"), (0.05, 0.2, "#e8c33a"),
                                   (-0.1, -0.2, "#e07a1f"), (0.15, -0.18, "#3aa65a"))):
        up.append(k.cyl(0.03, 1.6, (x, y, 10.0), c, rot=(4 * (j % 2 * 2 - 1), 0, 0), sides=8, bevel=0.0))  # neck wires
    head = pivot("hush_head", (0, 0, 4.6), waist)
    hz = 1.05                                                                                   # head centre above pivot
    hp = []
    # ---- head: a smooth white mask over the top of the face with two huge round hollow eyes (dark rims, a tiny
    # cold light in each pupil). No nose. Below the mask the face is gone: a jaw of big human teeth on pink-red gums,
    # held by a black metal frame, with coloured wires dangling out of it.
    mask, metal, metal2 = "#e9e6df", "#26272b", "#4a4c52"
    gum, tooth, tooth2, void = "#b8505a", "#efe8d6", "#ddd2b8", "#050405"
    mc = hz + 0.3                                                                               # mask centre
    hp.append(k.sphere(1.0, (0, 0, mc), mask, scale=(0.82, 0.8, 1.02), rough=0.22))

    def surf(x, z):                                                                            # front of the mask
        q = 1 - (x / 0.82) ** 2 - ((z - mc) / 1.02) ** 2
        return 0.8 * math.sqrt(max(q, 0.0)) + 0.012

    hp.append(k.box((1.2, 0.7, 0.14), (0, -0.25, mc - 0.86), metal, rough=0.5, bevel=0.03))      # frame behind the gums
    for sx in (-1, 1):                                                                          # huge round eyes
        ex, ez = sx * 0.34, mc + 0.12
        y = surf(ex, ez)
        hp.append(k.torus(0.25, 0.085, (ex, y - 0.01, ez), "#0d0d0f", rot=(90, 0, 0), rough=0.9))       # dark rim
        hp.append(k.cyl(0.22, 0.5, (ex, y - 0.19, ez), void, rot=(90, 0, 0), rough=1.0, bevel=0.0))    # hollow socket
        hp.append(k.sphere(0.024, (ex + sx * -0.02, y + 0.075, ez - 0.02), "#e9f7ff", emit=80.0))      # cold pinpoint
        hp.append(k.sphere(0.07, (ex + sx * -0.02, y + 0.065, ez - 0.02), "#4d7da0", emit=1.5, scale=(1, 0.15, 1)))  # halo
    for sx in (-1, 1):                                                                          # dark tear stains
        for j in range(4):
            z = mc - 0.2 - j * 0.09
            x = sx * 0.36
            hp.append(k.box((0.04 - j * 0.006, 0.02, 0.1), (x, surf(x, z) + 0.001, z), "#3b3530", bevel=0.0))
    for (x, z) in ((-0.7, mc + 0.1), (0.7, mc + 0.1)):                                         # temple bolts
        hp.append(k.cyl(0.07, 0.1, (x, surf(x, z) - 0.05, z), metal2, rot=(90, 0, 0), rough=0.3))
    # mouth cavity and the black jaw frame
    jz = mc - 1.25                                                                              # jaw centre
    hp.append(k.sphere(0.62, (0, 0.05, jz + 0.05), void, scale=(1.0, 0.75, 0.62), rough=1.0))
    hp.append(k.box((1.2, 0.85, 0.16), (0, 0.05, jz - 0.38), metal, rough=0.45, bevel=0.05))    # lower jaw plate
    for sx in (-1, 1):
        hp.append(k.box((0.12, 0.14, 0.85), (sx * 0.6, 0.15, jz + 0.05), metal, rot=(0, sx * -8, 0), bevel=0.02))  # struts
        hp.append(k.cyl(0.09, 0.14, (sx * 0.62, 0.15, jz + 0.42), metal2, rot=(0, 90, 0), rough=0.3))   # hinges
        hp.append(k.cyl(0.09, 0.14, (sx * 0.58, 0.15, jz - 0.32), metal2, rot=(0, 90, 0), rough=0.3))
    # gums and big teeth along two arcs
    for row, (gz, tz, th) in enumerate(((jz + 0.4, jz + 0.2, 0.27), (jz - 0.28, jz - 0.1, 0.24))):
        for i in range(-5, 6):
            an = math.radians(i * 13.0)
            r = 0.52
            x, y = r * math.sin(an), r * math.cos(an) * 0.9 + 0.02
            hp.append(k.box((0.15, 0.14, 0.16), (x, y - 0.04, gz), gum, rot=(0, 0, -math.degrees(an)), rough=0.4,
                            bevel=0.04))                                                        # gum
            w = 0.13 if abs(i) < 2 else (0.12 if abs(i) < 4 else 0.11)
            hp.append(k.box((w, 0.08, th * (1.0 if abs(i) < 3 else 0.85)), (x, y, tz), (tooth, tooth2, "#cfc29d")[(i * 7 + row) % 3],
                            rot=(0, 0, -math.degrees(an)), rough=0.25, bevel=0.025))           # tooth
    # wires hanging out of the jaw and the back of the head: each one bends out, then sags and hangs down
    wcols = ("#d23b2b", "#e07a1f", "#e8c33a", "#2f6fd1", "#3aa65a", "#c9c9c9")

    def wire(lst, p0, out, ln, col, r=0.028, sway=0.0):
        pts = [p0]
        ox, oy = out
        steps = ((ox * 0.25, oy * 0.25, -0.08), (ox * 0.2, oy * 0.2, -0.22), (ox * 0.08 + sway, oy * 0.08, -ln * 0.35),
                 (sway * 0.5, 0.0, -ln * 0.45))
        for d in steps:
            q = pts[-1]
            pts.append((q[0] + d[0], q[1] + d[1], q[2] + d[2]))
        for (a0, a1) in zip(pts, pts[1:]):
            dx, dy, dz = a1[0] - a0[0], a1[1] - a0[1], a1[2] - a0[2]
            L = math.sqrt(dx * dx + dy * dy + dz * dz)
            rx = math.degrees(math.asin(max(-1.0, min(1.0, -dy / L))))
            ry = math.degrees(math.atan2(dx, dz))
            lst.append(k.cyl(r, L + 0.02, ((a0[0] + a1[0]) / 2, (a0[1] + a1[1]) / 2, (a0[2] + a1[2]) / 2), col,
                             rot=(rx, ry, 0), rough=0.4, sides=8, bevel=0.0))
            lst.append(k.sphere(r * 1.05, a1, col, rough=0.4))                                  # smooth bend
        e = pts[-1]
        lst.append(k.box((0.06, 0.06, 0.1), (e[0], e[1], e[2] - 0.05), metal2, bevel=0.0))       # plug

    for j, (x, y, z, ox, oy, ln, sw) in enumerate((
            (-0.45, 0.25, jz - 0.35, -0.6, 0.5, 1.3, -0.05), (-0.25, 0.32, jz - 0.4, -0.2, 0.7, 0.9, 0.04),
            (0.3, 0.32, jz - 0.4, 0.3, 0.7, 1.5, -0.06), (0.5, 0.22, jz - 0.35, 0.7, 0.4, 1.0, 0.05),
            (0.05, 0.36, jz - 0.45, 0.0, 0.9, 0.7, 0.03), (-0.62, -0.3, mc - 0.6, -0.8, -0.3, 1.8, 0.0),
            (0.62, -0.35, mc - 0.5, 0.8, -0.3, 2.0, 0.0), (0.2, -0.6, mc + 0.3, 0.3, -0.8, 2.2, 0.05),
            (-0.25, -0.62, mc + 0.5, -0.3, -0.8, 2.5, -0.05))):
        wire(hp, (x, y, z), (ox, oy), ln, wcols[j % len(wcols)], sway=sw)
    hp.append(k.box((0.9, 0.3, 0.6), (0, -0.72, mc + 0.1), metal, rough=0.5, bevel=0.05))         # box on the back
    for i in range(3):
        hp.append(k.sphere(0.035, (-0.25 + i * 0.25, -0.88, mc + 0.25), ("#ff3b2b", "#3bff6a", "#ff3b2b")[i], emit=8.0))
    hats = []
    hat = None
    # ---- wind-up key in its back
    key = pivot("hush_key", (0, -0.5, 2.0), waist)
    kp = [k.cyl(0.15, 1.3, (0, -0.65, 0), brass2, rot=(90, 0, 0), rough=0.35),
          k.cyl(0.32, 0.25, (0, -0.1, 0), brass2, rot=(90, 0, 0), rough=0.4),
          k.box((0.45, 0.3, 0.5), (0, -1.3, 0), brass, rough=0.3, bevel=0.08)]
    for sz in (-1, 1):
        kp.append(k.torus(0.62, 0.16, (0, -1.4, sz * 0.8), brass, rot=(0, 90, 0), rough=0.28))
        kp.append(k.sphere(0.16, (0, -1.4, sz * 1.42), brass2, rough=0.3))
    key["spin_axis"] = "y"
    key.rotation_euler = (0, math.radians(40), 0)
    # ---- arms: very long, ball-joint elbows, porcelain hands with long black-tipped fingers
    arms = []
    for sx, nm in ((-1, "L"), (1, "R")):
        piv = pivot("hush_arm_" + nm, (sx * 1.2, 0, 3.1), waist)
        arms.append(piv)
        ap = [k.sphere(0.38, (0, 0, 0), suit, rough=0.85),
              k.box((0.46, 0.46, 3.3), (0, 0, -1.75), suit, rough=0.85, bevel=0.05),
              k.box((0.48, 0.48, 0.08), (0, 0, -1.1), stripe, bevel=0.0),
              k.box((0.48, 0.48, 0.08), (0, 0, -2.4), stripe, bevel=0.0),
              k.box((0.56, 0.56, 0.55), (0, 0, -3.35), suit2, rough=0.9, bevel=0.04),           # torn cuff
              k.sphere(0.3, (0, 0, -3.7), porc, rough=0.2),                                     # elbow joint
              k.box((0.32, 0.32, 3.2), (0, 0, -5.4), porc2, rough=0.28, bevel=0.05),             # bare forearm
              k.box((0.035, 0.34, 1.1), (sx * 0.17, 0, -5.2), crack, bevel=0.0),
              k.box((0.36, 0.1, 0.7), (0, 0.2, -4.6), "#1f5a34", bevel=0.01),                     # forearm board
              k.sphere(0.035, (0.1, 0.26, -4.4), "#3bff6a", emit=8.0),
              k.cyl(0.025, 3.0, (sx * 0.2, 0.12, -5.5), "#d23b2b", rot=(0, sx * 3, 0), sides=8, bevel=0.0),
              k.cyl(0.025, 3.0, (sx * -0.2, 0.1, -5.5), "#2f6fd1", rot=(0, sx * -3, 0), sides=8, bevel=0.0),
              k.box((0.58, 0.4, 0.62), (0, 0.04, -7.25), porc, rough=0.22, bevel=0.1)]          # palm
        for f in range(4):
            fx = -0.21 + f * 0.14
            ln = 1.8 + (0.45 if f in (1, 2) else 0.0)
            ap.append(k.box((0.1, 0.1, ln), (fx, 0.08, -7.5 - ln / 2), porc2, rough=0.3, bevel=0.03))
            ap.append(k.sphere(0.07, (fx, 0.08, -7.5 - ln * 0.5), porc, rough=0.25))              # knuckle
            ap.append(k.cyl(0.06, 0.5, (fx, 0.12, -7.5 - ln - 0.22), black, r2=0.0, sides=6, rot=(180 + 12, 0, 0),
                            bevel=0.0))                                                           # claws
        ap.append(k.box((0.1, 0.1, 0.9), (sx * 0.3, 0.1, -7.55), porc2, bevel=0.03))   # thumb
        _reparent(ap, piv)
        if pose == "reach" and sx == 1:
            piv.rotation_euler = (math.radians(82), 0, math.radians(-6))
        elif pose == "wide":
            piv.rotation_euler = (math.radians(10), math.radians(sx * 78), 0)
        elif pose == "scrape":                                                                  # claws on the walls
            piv.rotation_euler = (math.radians(-10), math.radians(sx * 38), 0)
        elif pose == "freeze":                                                                  # stopped mid-step
            piv.rotation_euler = (math.radians(55 if sx > 0 else -20), math.radians(sx * 12), 0)
        elif pose == "hunch":
            piv.rotation_euler = (math.radians(-30), math.radians(sx * 10), 0)
        else:
            piv.rotation_euler = (math.radians(6), math.radians(sx * 4), 0)
    # ---- scarier details: long ragged coat to the knees, gears in a torn chest, teeth, music box, eye glow
    up.append(k.box((1.95, 1.1, 2.7), (0, -0.02, 4.75), suit2, rough=0.92, bevel=0.06))           # long coat skirt
    up.append(k.box((0.1, 1.14, 2.6), (0, 0.0, 4.75), "#0b090c", rough=0.95, bevel=0.0))           # front split
    for x, dz in ((-0.75, 0.25), (-0.3, -0.1), (0.35, 0.2), (0.78, -0.15)):                     # ragged hem
        up.append(k.box((0.36, 1.08, 0.5), (x, -0.02, 3.35 + dz), suit2, rot=(0, 25 if x > 0 else -25, 0),
                        rough=0.92, bevel=0.03))
    for sx in (-1, 1):
        up.append(k.box((0.7, 1.08, 0.32), (sx * 1.15, 0, 9.65), suit, rot=(0, sx * -22, 0), rough=0.85,
                        bevel=0.08))                                                            # sharp shoulders
    up.append(k.box((0.95, 0.25, 1.15), (0.28, 0.42, 7.75), "#09070a", rough=1.0, bevel=0.0))   # torn chest hole
    for (gx, gz, r) in ((0.15, 7.95, 0.34), (0.48, 7.45, 0.26), (0.22, 7.3, 0.18)):          # clockwork inside
        up.append(k.cyl(r, 0.1, (gx, 0.53, gz), brass2, rot=(90, 0, 0), rough=0.35, sides=16))
        for t in range(10):
            an = 2 * math.pi * t / 10
            up.append(k.box((0.09, 0.1, 0.11), (gx + math.cos(an) * (r + 0.04), 0.53, gz + math.sin(an) * (r + 0.04)),
                            brass2, rot=(0, -math.degrees(an), 0), rough=0.35, bevel=0.0))
        up.append(k.cyl(r * 0.3, 0.14, (gx, 0.56, gz), "#3a2a10", rot=(90, 0, 0)))
    up.append(k.box((0.9, 0.05, 1.1), (0.28, 0.4, 7.75), "#ff7a1a", emit=3.0, bevel=0.0))      # ember glow behind
    up.append(k.box((0.8, 0.08, 0.9), (-0.45, 0.55, 8.4), "#1f5a34", rough=0.5, bevel=0.01))    # circuit board
    for (x, z, w) in ((-0.6, 8.6, 0.2), (-0.32, 8.55, 0.14), (-0.5, 8.2, 0.26), (-0.25, 8.15, 0.1)):
        up.append(k.box((w, 0.06, 0.14), (x, 0.6, z), "#111114", bevel=0.0))                    # chips
    up.append(k.sphere(0.04, (-0.75, 0.62, 8.75), "#ff3b2b", emit=10.0))                         # blinking LED
    for j, (x0, c) in enumerate(((-0.6, "#d23b2b"), (-0.4, "#e8c33a"), (-0.2, "#2f6fd1"), (0.0, "#e07a1f"))):
        up.append(k.cyl(0.03, 1.4, (x0 + 0.05, 0.56, 9.2), c, rot=(0, 6 * (j - 1.5), 0), sides=8, bevel=0.0))  # to the neck
    for (x, z, rr) in ((-0.2, 8.3, 20), (0.78, 7.2, -30), (0.7, 8.35, 60), (-0.15, 7.2, -50)):
        up.append(k.box((0.3, 0.12, 0.12), (x, 0.55, z), suit2, rot=(0, rr, 0), bevel=0.0))      # ripped edges
    for sx in (-1, 1):                                                                          # cold eye glow
        L = bpy.data.lights.new("hush_eye", "POINT")
        L.energy, L.color, L.shadow_soft_size = 3.0, (0.7, 0.88, 1.0), 0.05
        lo = bpy.data.objects.new("hush_eye_light", L)
        bpy.context.scene.collection.objects.link(lo)
        lo.parent = head
        lo.location = (sx * 0.34, 0.95, hz + 0.42)
    # the music box hangs from its belt on a chain
    mb = [k.box((0.75, 0.55, 0.55), (-0.95, 0.35, 5.25), "#5a2e1e", rough=0.6, bevel=0.06),
          k.box((0.8, 0.6, 0.12), (-0.95, 0.35, 5.56), "#3a1c12", rough=0.6, bevel=0.03),
          k.box((0.5, 0.05, 0.25), (-0.95, 0.64, 5.25), brass, rough=0.3, bevel=0.0),
          k.cyl(0.04, 0.35, (-1.37, 0.35, 5.3), brass2, rot=(0, 90, 0)),
          k.box((0.06, 0.06, 0.28), (-1.55, 0.35, 5.18), brass2, bevel=0.0)]
    for c in range(5):
        mb.append(k.torus(0.07, 0.025, (-0.95, 0.33, 5.65 + c * 0.11), "#5f5a52", rot=(90 * (c % 2), 0, 0), seg=10, ring=6))
    up.extend(mb)
    # parent the upper body to the waist pivot (positions were made in root space)
    for o in up:
        loc = o.location.copy(); o.parent = waist; o.location = (loc.x, loc.y, loc.z - 6.0)
    for o in hp:
        loc = o.location.copy(); o.parent = head; o.location = loc
    for o in kp:
        loc = o.location.copy(); o.parent = key; o.location = loc
    head.rotation_euler = (math.radians(6), math.radians(-14), math.radians(6))                # creepy head tilt
    waist.rotation_euler = (math.radians(8), 0, 0)                                             # leans at you
    if pose == "hunch":
        waist.rotation_euler = (math.radians(38), 0, 0)
        head.rotation_euler = (math.radians(-30), math.radians(-20), 0)                         # face still on you


def listener(k, pose="crawl", head_open=True):
    """The Listener (2026-12-24): a blind night creature that crawls on four long bony limbs ending in hooked
    claws. Its head is an armoured pod of crusty plates; the plates are its ears: when it listens they open like a
    flower around a red, wet mouth ringed with long teeth. About 9 studs tall crawling and 13 wide at scale 1 (use
    scale 1.4-2 beside kids). Pivots: listener_head (turn/tilt), listener_petal_0..5 (the ear plates).
    pose: crawl (on all fours), rear (up on the back legs, front claws raised), low (body flat, head forward).
    "listener:crawl:closed" keeps the head shut."""
    import bpy
    import mathutils
    V = mathutils.Vector
    skin, skin2, knob = "#6f6358", "#4b4039", "#8a4b45"
    plate, plate2 = "#8a857c", "#6a665f"
    flesh, flesh2, throat = "#8c1f2c", "#b8404c", "#1a0507"
    tooth = "#e9dfc3"

    def seg(p0, p1, r0, r1, col, rough=0.7):
        p0, p1 = V(p0), V(p1)
        d = p1 - p0
        L = d.length
        th = math.degrees(math.acos(max(-1.0, min(1.0, d.z / L))))
        ph = math.degrees(math.atan2(d.y, d.x))
        return k.cyl(r0, L, tuple((p0 + p1) / 2), col, rot=(0, th, ph), r2=r1, sides=12, rough=rough)

    def frame(name, loc, zaxis, ref, parent):
        z = V(zaxis).normalized()
        x = V(ref).cross(z).normalized()
        y = z.cross(x)
        o = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(o)
        o.parent = parent
        o.location = loc
        o.rotation_euler = mathutils.Matrix((x, y, z)).transposed().to_euler()
        return o

    def claws(at, down, side, n=3, L=1.3):
        out = []
        a = V(at)
        for j in range(n):
            spread = (j - (n - 1) / 2) * 0.42
            p = a + V(side) * spread
            d = V(down).normalized()
            r = 0.18
            for t in range(4):                                       # a hook: straight, then curling under
                q = p + d * (L / 4)
                out.append(seg(p, q, r, r * 0.75, "#2a2320", rough=0.35))
                p, r = q, r * 0.75
                d = (d + V((0, 0.55, 0.35))).normalized() if t >= 1 else d
        return out

    rear = pose == "rear"
    low = pose == "low"
    hip = V((0, -1.8, 4.6 if not low else 3.4))
    chest = V((0, 1.0, 6.2 if not rear else 8.6)) if not low else V((0, 1.4, 4.2))
    neck = chest + V((0, 1.6, 1.3 if not low else 0.4))
    # ---- body: pinched waist, bony hips, a narrow ribbed chest
    k.sphere(1.15, tuple(hip), skin, scale=(1.1, 1.0, 0.85), rough=0.75)
    mid = (hip + chest) / 2
    seg(hip, mid, 0.85, 0.55, skin2)
    seg(mid, chest, 0.55, 1.0, skin2)
    chest_parts = [k.sphere(1.35, tuple(chest), skin, scale=(1.05, 1.1, 0.9), rough=0.75)]
    sp = chest - hip
    for t in (0.15, 0.3, 0.45, 0.6, 0.75, 0.9):                     # spine knobs
        c = hip + sp * t
        k.sphere(0.2, (c.x, c.y, c.z + 0.55 - 0.25 * abs(t - 0.5)), knob, rough=0.8)
    for j in range(4):                                               # ribs on the chest sides
        for sx in (-1, 1):
            c = chest + V((sx * 1.25, -0.6 + j * 0.42, -0.1))
            chest_parts.append(seg(c + V((0, 0, 0.6)), c + V((-sx * 0.35, 0.05, -0.65)), 0.11, 0.08, "#857565"))
    lung = bpy.data.objects.new("lis_chest", None)                    # breathing: sets.prop() scales this
    bpy.context.scene.collection.objects.link(lung)
    lung.parent = k.root
    lung.location = tuple(chest)
    for o in chest_parts:
        loc = o.location.copy(); o.parent = lung; o.location = loc - chest
    seg(chest + V((0, 0.4, 0.4)), neck, 0.6, 0.42, skin)
    # ---- four long bony limbs with knobby joints and hooked claws. Jointed (2026-12-24): each limb hangs on a hip
    # pivot "lisleg_<F|B><L|R>_hip" (swings / lifts the whole limb) with a knee pivot "..._knee" at the first joint
    # (curls the lower limb and claws). sets.prop() steps them along the creature's path.
    def grab(fn):
        before = set(k.root.children)
        fn()
        return [o for o in k.root.children if o not in before]

    def pivot(name, loc, parent, **props):
        o = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(o)
        o.parent = parent
        o.location = tuple(loc)
        for kk, vv in props.items():
            o[kk] = vv
        return o

    def attach(objs, piv, origin):
        for o in objs:
            loc = o.location.copy()
            o.parent = piv
            o.location = loc - V(origin)

    def limb(tag, sx, S, E, M, W, rr, cd, cl_n, cl_L, front):
        def upper():
            seg(S, E, rr[0], rr[1], skin)
            k.sphere(0.62 if front else 0.66, tuple(S), skin2, rough=0.8)
            off = V((0, 0.45 * rr[0] / 0.6, 0.25 * rr[0] / 0.6)) if front else V((sx * 0.3 * rr[0] / 0.7, 0.35 * rr[0] / 0.7, 0))
            seg(S + off, E + off * 0.8, rr[0] * 0.3, rr[0] * 0.19, skin2)
            if front:
                seg(S - off + V((sx * 0.15, 0, 0)), E - off * 0.8, rr[0] * 0.24, rr[0] * 0.17, skin2)

        def lower():
            seg(E, M, rr[1], rr[2], skin)
            seg(M, W, rr[2], rr[3], skin)
            k.sphere(0.5 if front else 0.52, tuple(E), knob, rough=0.8)
            k.sphere(0.35, tuple(M), skin2, rough=0.8)
            k.sphere(0.34, tuple(W), knob, rough=0.8)
            claws(W, cd, (1, 0, 0), n=cl_n, L=cl_L)
            for (p0, p1, r_) in ((E, M, rr[1] * 0.85), (M, W, rr[2] * 0.85)):
                off = V((0, 0.45 * r_ / 0.5, 0.25 * r_ / 0.5)) if front else V((sx * 0.3 * r_ / 0.6, 0.35 * r_ / 0.6, 0))
                seg(p0 + off, p1 + off * 0.8, r_ * 0.35, r_ * 0.22, skin2)
        hp_ = pivot("lisleg_%s_hip" % tag, S, k.root, side=sx, front=int(front))
        kp_ = pivot("lisleg_%s_knee" % tag, E - S, hp_, side=sx, front=int(front))
        attach(grab(upper), hp_, S)
        attach(grab(lower), kp_, E)

    for sx in (-1, 1):
        S = chest + V((sx * 0.95, 0.2, 0.1))
        if rear:
            E, W = S + V((sx * 1.8, 1.2, 2.4)), S + V((sx * 2.6, 3.4, 4.2))
            cd = (sx * 0.2, 1.0, 0.2)
        elif low:
            E, W = S + V((sx * 2.4, 1.0, 3.0)), V((sx * 3.6, 5.6, 1.4))
            cd = (0, 0.4, -1.0)
        else:
            E, W = S + V((sx * 2.0, 1.3, 2.6)), V((sx * 3.6, 4.6, 1.4))
            cd = (0, 0.3, -1.0)
        M = E + (W - E) * 0.5 + V((sx * 0.9, 0.7, 0.3))                    # a slight knobbly bend
        limb(("FL", "FR")[sx > 0], sx, S, E, M, W, (0.6, 0.42, 0.32, 0.24), cd, 3, 1.3, True)
        H = hip + V((sx * 0.75, 0.0, -0.1))
        K = H + V((sx * 2.0, 1.2, 2.4))
        A = V((sx * 3.0, -3.4, 1.6))
        N = K + (A - K) * 0.5 + V((sx * 0.8, -0.3, 0.5))
        limb(("BL", "BR")[sx > 0], sx, H, K, N, A, (0.7, 0.45, 0.33, 0.24), (0, 0.2, -1.0), 3, 1.6, False)

    # ---- the head: an armoured pod on a pivot; six crusty plates (its ears) open around a ring of teeth
    head = bpy.data.objects.new("listener_head", None)
    bpy.context.scene.collection.objects.link(head)
    head.parent = k.root
    head.location = tuple(neck)
    head.scale = (1.5, 1.5, 1.5)
    hp = []
    hp.append(k.sphere(0.75, (0, 0.3, 0), flesh, scale=(1.0, 1.25, 1.0), rough=0.25))             # wet inside
    hp.append(k.sphere(0.55, (0, 1.0, 0), throat, scale=(1.0, 0.5, 1.0), rough=0.6))              # dark throat
    for j in range(16):                                                                           # ring of fangs
        a = 2 * math.pi * j / 16 + 0.07 * ((j * 5) % 3)
        r = V((math.cos(a), 0, math.sin(a)))
        base = V((0, 0.95, 0)) + r * 0.7
        L = 0.55 + 0.5 * ((j * 7) % 5) / 4
        tip = base + (-r * 0.45 + V((0, 1.0, 0))).normalized() * L
        hp.append(seg(base, tip, 0.1, 0.012, tooth if j % 4 else "#d6c9a4", rough=0.3))
    for j in range(12):                                                                           # inner ring
        a = 2 * math.pi * (j + 0.5) / 12
        r = V((math.cos(a), 0, math.sin(a)))
        base = V((0, 0.85, 0)) + r * 0.48
        hp.append(seg(base, base + (-r * 0.7 + V((0, 0.5, 0))).normalized() * 0.32, 0.05, 0.01, tooth, rough=0.3))
    for j in range(6):                                                                            # gum ridges
        a = 2 * math.pi * j / 6
        r = V((math.cos(a), 0, math.sin(a)))
        hp.append(seg(V((0, 0.2, 0)) + r * 0.6, V((0, 1.1, 0)) + r * 0.7, 0.1, 0.07, flesh2, rough=0.3))
    for o in hp:
        loc = o.location.copy(); o.parent = head; o.location = loc
    t_open = math.radians(48 if head_open else 8)
    for j in range(6):
        a = 2 * math.pi * j / 6 + math.radians(30 + (j % 2) * 8)
        r = V((math.cos(a), 0, math.sin(a)))
        d = V((0, 1, 0)) * math.cos(t_open) + r * math.sin(t_open)
        pv0 = frame("listener_petal_%d" % j, tuple(V((0, -0.1, 0)) + r * 0.55), d, r, head)
        pv = bpy.data.objects.new("lispetal_hinge_%d" % j, None)          # sets.prop() opens / shuts the ears
        bpy.context.scene.collection.objects.link(pv)
        pv.parent = pv0
        sz = (1.0, 0.86, 1.1, 0.92, 1.05, 0.8)[j]
        pp = [k.sphere(1.0, (0, 0.06, 1.0 * sz), plate2, scale=(0.62, 0.24, 1.1 * sz), rough=0.9),  # plate
              k.sphere(1.0, (0, 0.0, 1.9 * sz), plate2, scale=(0.3, 0.2, 0.55 * sz), rough=0.9),        # pointed tip
              k.sphere(1.0, (0, -0.07, 0.8 * sz), flesh, scale=(0.36, 0.12, 0.75 * sz), rough=0.25),  # red inside
              k.sphere(0.32, (0, 0.05, 2.0 * sz), plate, scale=(0.8, 0.5, 1.3), rough=0.95)]       # crusty tip
        for (bx, bz, br) in ((-0.22, 0.45, 0.2), (0.2, 0.85, 0.24), (-0.12, 1.3, 0.2), (0.22, 1.55, 0.16),
                             (0.0, 0.15, 0.24), (-0.25, 1.0, 0.15)):
            pp.append(k.sphere(br, (bx, 0.2, bz * sz), plate, scale=(1, 0.55, 1), rough=0.95))    # crust lumps
        for (bx, bz) in ((-0.15, 0.7), (0.12, 1.2)):
            pp.append(seg((bx, -0.13, bz * sz - 0.3), (bx * 0.6, -0.15, bz * sz + 0.35), 0.03, 0.02, flesh2))  # veins
        for o in pp:
            loc = o.location.copy(); o.parent = pv; o.location = loc
    head.rotation_euler = (math.radians(-25 if not rear else -10), 0, math.radians(8))
    if low:
        head.rotation_euler = (math.radians(-5), 0, 0)
    # sinews along the limbs and wrinkles, then real textures on everything (mottled wrinkly skin, crusty plates,
    # wet flesh)
    import sets as S
    def kids(o):
        out, st = [], [o]
        while st:
            c = st.pop(); out.append(c); st.extend(c.children)
        return out
    TX = {
        skin: S._noise_mat("lis_skin", "#54493f", "#857565", scale=380, rough=0.62, speck="#2e2420", bump=0.7, detail=9),
        skin2: S._noise_mat("lis_skin2", "#3b322c", "#625548", scale=380, rough=0.65, speck="#221a16", bump=0.7, detail=9),
        knob: S._noise_mat("lis_knob", "#6a3530", "#a0605a", scale=420, rough=0.55, speck="#3a1a18", bump=0.8, detail=9),
        plate: S._noise_mat("lis_plate", "#5c5852", "#a39d92", scale=600, rough=0.95, speck="#2f2c28", bump=1.4, detail=10),
        plate2: S._noise_mat("lis_plate2", "#46433e", "#86817a", scale=600, rough=0.95, speck="#24221f", bump=1.4, detail=10),
        flesh: S._noise_mat("lis_flesh", "#3e070e", "#8f2232", scale=300, rough=0.35, speck="#1e0306", bump=0.9, detail=8),
        flesh2: S._noise_mat("lis_flesh2", "#7a1a26", "#c4505c", scale=300, rough=0.2, bump=0.5, detail=7),
        tooth: S._noise_mat("lis_tooth", "#c9b98f", "#f2ead2", scale=500, rough=0.3, bump=0.2, detail=5),
        "#2a2320": S._noise_mat("lis_claw", "#151110", "#4a3d32", scale=500, rough=0.3, bump=0.3, detail=5),
        "#857565": S._noise_mat("lis_rib", "#6f6052", "#9c8b78", scale=400, rough=0.6, bump=0.6, detail=8),
    }
    for o in kids(k.root):
        if o.type == "MESH" and o.data.materials:
            nm = o.data.materials[0].name
            for c, m in TX.items():
                if nm.startswith("prop_" + c.strip("#")):
                    o.data.materials[0] = m
                    break


def babysitter(k, arms="carry"):
    """The Giant Babysitter (BEDTIME, 2026-12-24): a kind, tired old nanny in Roblox block style, about 9.4 studs
    tall at scale 1 (use scale 5-7 to tower over the clock tower). Grey hair in a bun with a pencil stuck in it,
    round reading glasses on a bead chain, sleepy half-closed eyes, rosy cheeks, a soft smile; a lavender cardigan
    over a flowered blue dress, a white apron with big pockets (a baby bottle and a rattle poke out), pink bunny
    slippers. A patchwork quilt hangs over her left arm and her right hand holds a glowing lantern.
    Pivots: sitter_head (nod / turn), sitter_arm_L / sitter_arm_R (shoulders), sitter_quilt.
    arms: carry (quilt + lantern), reach (both arms out, quilt held open to tuck someone in)."""
    import bpy
    skin, skin2 = "#f0c6a0", "#e2aa86"
    hair, hair2 = "#bdb6ae", "#9d958c"
    cardi, cardi2 = "#a98bc9", "#8d70ae"
    dress, dot = "#7fb2e0", "#fdf3c8"
    apron, slip, slip2 = "#fbf8f1", "#f4a6c4", "#ffd6e5"
    brass, glass = "#c9a24a", "#cfe8ff"

    def piv(name, loc, parent=None):
        o = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(o)
        o.parent = parent or k.root
        o.location = loc
        return o

    def grab(fn):
        before = set(k.root.children)
        fn()
        return [o for o in k.root.children if o not in before]

    def attach(objs, pv, origin):
        for o in objs:
            loc = o.location.copy()
            o.parent = pv
            o.location = (loc[0] - origin[0], loc[1] - origin[1], loc[2] - origin[2])

    # ---- bunny slippers, stockings
    for sx in (-1, 1):
        x = sx * 0.62
        k.box((1.05, 1.75, 0.55), (x, 0.25, 0.28), slip, bevel=0.22, rough=0.95)
        k.sphere(0.32, (x, 1.05, 0.5), slip2, rough=1.0)                                      # bunny face
        for ex in (-0.18, 0.18):
            k.box((0.16, 0.12, 0.62), (x + ex, 0.95, 1.0), slip, rot=(-15, ex * 60, 0), bevel=0.06, rough=0.95)
            k.box((0.08, 0.13, 0.42), (x + ex, 0.96, 1.0), slip2, rot=(-15, ex * 60, 0), bevel=0.03)
        for ex in (-0.12, 0.12):
            k.sphere(0.05, (x + ex, 1.33, 0.58), "#222222", rough=0.3)
        k.sphere(0.06, (x, 1.37, 0.5), "#ff7fa8")
        k.sphere(0.22, (x, -0.6, 0.45), "#ffffff", rough=1.0)                                  # pompom tail
        k.box((0.82, 0.82, 1.3), (x, 0.0, 1.2), "#d9b89a", rough=0.7)                          # stockings
    # ---- the dress: a flared square skirt with little flowers, then the bodice
    k.cyl(1.9, 2.9, (0, 0, 3.0), dress, r2=1.42, sides=4, rot=(0, 0, 45), bevel=0.12, rough=0.6)
    import random
    rr = random.Random(7)
    for j in range(70):                                                                          # flower print
        z = rr.uniform(1.8, 4.3)
        half = 1.32 + (4.45 - z) / 2.9 * 0.32 - 0.02
        side = rr.choice(("f", "l", "r", "b"))
        u = rr.uniform(-half + 0.15, half - 0.15)
        loc = {"f": (u, half + 0.02, z), "b": (u, -half - 0.02, z), "l": (-half - 0.02, u, z),
               "r": (half + 0.02, u, z)}[side]
        k.sphere(0.09, loc, rr.choice((dot, "#ffffff", "#ffd1e3")), scale=(1, 1, 1), rough=0.6)
    k.box((2.62, 1.32, 2.3), (0, 0, 5.55), dress, bevel=0.1)
    # ---- apron with pockets (a bottle and a rattle poke out), ties
    k.box((2.1, 0.08, 3.1), (0, 1.46, 3.25), apron, rot=(-4, 0, 0), bevel=0.04, rough=0.8)
    k.box((1.5, 0.08, 1.2), (0, 0.72, 5.6), apron, bevel=0.04, rough=0.8)
    for sx in (-1, 1):
        k.box((0.18, 0.08, 0.5), (sx * 0.62, 0.72, 6.42), apron, bevel=0.03)
        k.box((0.18, 0.7, 0.08), (sx * 0.62, 0.35, 6.66), apron, bevel=0.03)                     # over the shoulder
        k.box((0.85, 0.1, 0.8), (sx * 0.55, 1.58, 2.7), apron, rot=(-4, 0, 0), bevel=0.05, rough=0.8)  # pocket
        k.box((0.85, 0.11, 0.08), (sx * 0.55, 1.6, 3.1), "#f2a3bf", rot=(-4, 0, 0), bevel=0.02)       # pocket trim
        for t in range(9):                                                                            # lace hem
            k.sphere(0.1, (-0.95 + t * 0.237, 1.5 + 0.06, 1.72), apron, rough=0.9)
    k.cyl(0.15, 0.6, (-0.55, 1.6, 3.35), "#f6fbff", sides=12)                                    # baby bottle
    k.cyl(0.11, 0.25, (-0.55, 1.6, 3.75), "#f4a6c4", sides=12)
    k.sphere(0.09, (-0.55, 1.6, 3.95), "#e8c070")
    k.cyl(0.04, 0.5, (0.55, 1.62, 3.3), "#ffd84d", sides=8)                                      # rattle
    k.sphere(0.2, (0.55, 1.62, 3.65), "#6fd3c2", rough=0.4)
    k.box((2.68, 1.38, 0.18), (0, 0, 4.5), apron, bevel=0.05)                                    # waist tie
    k.box((0.5, 0.2, 0.4), (0, -0.75, 4.5), apron, rot=(0, 45, 0), bevel=0.08)                   # bow at the back
    # ---- cardigan (open at the front over the dress), buttons, collar
    for sx in (-1, 1):
        k.box((0.75, 1.42, 2.36), (sx * 1.0, 0.0, 5.52), cardi, bevel=0.12, rough=0.9)
        k.box((2.7 / 2 - 0.05, 0.1, 2.36), (sx * 0.68, -0.68, 5.52), cardi, bevel=0.04, rough=0.9)
        for t in range(4):
            k.sphere(0.08, (sx * 0.66, 0.74, 4.6 + t * 0.55), "#f3e6c8", rough=0.3)
        k.box((0.7, 0.12, 0.5), (sx * 0.38, 0.62, 6.55), "#ffffff", rot=(0, sx * 30, 0), bevel=0.04)  # collar
    for t in range(6):                                                                          # knit ribbing
        k.box((2.74, 1.46, 0.07), (0, 0, 4.45 + t * 0.06 + (t // 2) * 0.0), cardi2, bevel=0.02)
    # ---- more detail: lace hem ruffle, bib embroidery, pocket watch stuck at 7:59, a ring of everyone's keys,
    #      hanky in the cardigan pocket, brooch, safety pins, a bow with long tails, slipper whiskers, stocking seams
    def half(z):
        return 1.32 + (4.45 - z) / 2.9 * 0.32
    hz = 1.66
    hh = half(hz) + 0.04
    n = 15
    for t in range(n):
        u = -hh + (t + 0.5) * 2 * hh / n
        for loc in ((u, hh, hz), (u, -hh, hz), (hh, u, hz), (-hh, u, hz)):
            k.sphere(0.13, loc, "#fffaf0", scale=(1, 1, 0.8), rough=0.95)
    for (sz, c) in ((1.95, "#f4a6c4"),):
        hb = half(sz) + 0.03
        for (sx_, sy_, w, d) in ((0, 1, 2 * hb, 0.06), (0, -1, 2 * hb, 0.06), (1, 0, 0.06, 2 * hb), (-1, 0, 0.06, 2 * hb)):
            k.box((w, d, 0.12), (sx_ * hb, sy_ * hb, sz), c, bevel=0.0)
    k.sphere(0.22, (0.0, 0.78, 5.78), "#f5d36b", scale=(1, 0.25, 1), rough=0.5)              # embroidered moon
    k.sphere(0.19, (0.09, 0.8, 5.84), apron, scale=(1, 0.25, 1), rough=0.8)
    for (sx_, sz_) in ((-0.42, 5.95), (0.4, 5.6), (-0.3, 5.45), (0.45, 6.05)):
        k.sphere(0.05, (sx_, 0.78, sz_), "#f5d36b", rough=0.5)
    for t in range(12):                                                                       # bib stitching
        a = 2 * math.pi * t / 12
        k.box((0.1, 0.03, 0.03), (math.cos(a) * 0.6, 0.78, 5.62 + math.sin(a) * 0.45), "#f4a6c4", bevel=0.0)
    wx_, wy_, wz_ = -1.05, 0.76, 5.15                                                         # pocket watch
    k.box((0.6, 0.06, 0.45), (wx_, 0.73, wz_ - 0.15), cardi2, bevel=0.03)                     # cardigan pocket
    k.cyl(0.2, 0.08, (wx_ + 0.05, wy_ + 0.04, wz_ + 0.18), brass, rot=(90, 0, 0), sides=18)
    k.cyl(0.16, 0.09, (wx_ + 0.05, wy_ + 0.05, wz_ + 0.18), "#fffaf0", rot=(90, 0, 0), sides=18)
    k.box((0.03, 0.03, 0.1), (wx_ + 0.0, wy_ + 0.1, wz_ + 0.16), "#222222", rot=(0, -60, 0), bevel=0.0)   # ~8
    k.box((0.025, 0.03, 0.14), (wx_ + 0.04, wy_ + 0.1, wz_ + 0.25), "#222222", rot=(0, -6, 0), bevel=0.0)  # ~59
    for t in range(8):
        k.sphere(0.03, (wx_ + 0.05 + t * 0.09, wy_ + 0.03, wz_ + 0.4 + math.sin(t / 7 * math.pi) * -0.18), brass)
    k.box((0.22, 0.06, 0.2), (1.02, 0.74, 5.3), "#ffffff", rot=(0, 20, 0), bevel=0.04)          # hanky poking out
    k.box((0.5, 0.06, 0.4), (1.02, 0.73, 5.05), cardi2, bevel=0.03)
    k.sphere(0.12, (0.62, 0.74, 6.25), "#e05a7a", rough=0.3)                                   # heart brooch
    k.sphere(0.06, (0.62, 0.8, 6.27), "#ffd1e3", rough=0.2)
    for t in range(3):                                                                         # safety pins
        k.box((0.04, 0.04, 0.22), (-0.62, 0.78, 6.0 - t * 0.12), "#c9ccd2", rot=(0, 0, 90), bevel=0.0)
    k.cyl(0.26, 0.05, (1.2, 0.72, 4.15), brass, rot=(90, 0, 0), sides=16)                    # key ring
    k.cyl(0.21, 0.07, (1.2, 0.72, 4.15), cardi, rot=(90, 0, 0), sides=16)
    for t in range(5):
        a = math.radians(-70 + t * 35)
        kx, kz = 1.2 + math.sin(a) * 0.3, 4.15 - math.cos(a) * 0.35
        k.box((0.06, 0.04, 0.32), (kx, 0.74, kz - 0.1), ("#c9a24a", "#c9ccd2", "#c9a24a", "#e08a5a", "#c9ccd2")[t],
              rot=(0, math.degrees(a), 0), bevel=0.0)
        k.sphere(0.06, (kx, 0.74, kz + 0.05), ("#c9a24a", "#c9ccd2", "#c9a24a", "#e08a5a", "#c9ccd2")[t])
    for sx_ in (-1, 1):                                                                        # bow tails
        k.box((0.18, 0.05, 1.1), (sx_ * 0.2, -0.78, 3.85), apron, rot=(0, sx_ * 12, 0), bevel=0.03)
        k.box((0.45, 0.25, 0.32), (sx_ * 0.3, -0.76, 4.5), apron, rot=(0, sx_ * 30, 0), bevel=0.08)
        x = sx_ * 0.62
        for wz in (-0.05, 0.05):
            for ws in (-1, 1):
                k.box((0.32, 0.02, 0.02), (x + ws * 0.22, 1.36, 0.52 + wz), "#444444", rot=(0, ws * wz * 200, 0),
                      bevel=0.0)                                                             # slipper whiskers
        k.box((0.04, 0.04, 1.25), (x, -0.42, 1.2), "#b99878", bevel=0.0)                        # stocking seams
    # ---- arms on shoulder pivots
    pose_reach = arms == "reach"
    for sx in (-1, 1):
        S = (sx * 1.82, 0.0, 6.4)
        def arm(sx=sx):
            k.box((1.0, 1.05, 1.25), (sx * 1.82, 0.0, 5.95), cardi, bevel=0.2, rough=0.9)            # sleeve top
            k.box((0.98, 1.0, 1.25), (sx * 1.82, 0.0, 4.8), cardi, bevel=0.15, rough=0.9)
            k.box((1.02, 1.04, 0.22), (sx * 1.82, 0.0, 4.2), cardi2, bevel=0.06)                     # cuff
            k.box((0.9, 0.9, 0.95), (sx * 1.82, 0.0, 3.6), skin, bevel=0.25)                          # hand
            k.box((0.3, 0.3, 0.12), (sx * 1.82 - sx * 0.1, 0.42, 3.62), "#e8a5a5", bevel=0.05)       # nail polish hint
            k.box((0.62, 0.08, 0.62), (sx * 1.82, -0.53, 4.95), "#7c6aa0", bevel=0.05, rough=0.95)   # elbow patch
            for t in range(8):
                a = 2 * math.pi * t / 8
                k.box((0.05, 0.03, 0.05), (sx * 1.82 + math.cos(a) * 0.26, -0.58, 4.95 + math.sin(a) * 0.26), "#f3e6c8",
                      bevel=0.0)
            for t in range(5):                                                                        # cuff ribs
                k.box((0.06, 1.06, 0.24), (sx * 1.82 - 0.4 + t * 0.2, 0.0, 4.2), cardi, bevel=0.0)
            k.box((0.18, 0.18, 0.3), (sx * 1.82 + sx * 0.32, 0.45, 3.45), skin2, bevel=0.06)          # thumb
        pv = piv("sitter_arm_%s" % ("L" if sx < 0 else "R"), S)
        attach(grab(arm), pv, S)
        if pose_reach:
            pv.rotation_euler = (math.radians(80), 0, math.radians(-sx * 18))
        elif sx < 0:
            pv.rotation_euler = (math.radians(55), 0, math.radians(-10))                  # bent forward: quilt
        else:
            pv.rotation_euler = (math.radians(35), 0, math.radians(6))                  # holding the lantern
        if sx > 0 and arms == "bag":                                                          # her carpet bag
            def bag():
                L = (sx * 1.82, 0.0, 2.3)
                k.box((1.6, 0.9, 1.25), (L[0], L[1], 2.1), "#8a3a4a", bevel=0.2, rough=0.95)
                for t in range(10):
                    k.sphere(0.11, (L[0] - 0.65 + (t % 5) * 0.32, 0.47, 1.85 + (t // 5) * 0.5),
                             ("#f5d36b", "#f4a6c4", "#8ec5ff")[t % 3], scale=(1, 0.3, 1))
                k.box((1.66, 0.96, 0.16), (L[0], L[1], 2.7), "#5a2a32", bevel=0.05)
                k.box((0.3, 0.1, 0.25), (L[0], 0.5, 2.6), brass, bevel=0.03)
                for ex in (-0.4, 0.4):
                    k.box((0.12, 0.12, 0.7), (L[0] + ex, 0, 3.05), "#5a2a32", rot=(0, -ex * 50, 0), bevel=0.04)
                k.box((0.95, 0.12, 0.12), (L[0], 0, 3.4), "#5a2a32", bevel=0.04)
                k.box((0.25, 0.3, 0.5), (L[0] + 0.5, 0.0, 2.9), "#f28b82", rot=(0, 20, 0), bevel=0.05)   # quilt corner
            attach(grab(bag), pv, S)
        elif sx > 0:                                                                         # the lantern
            def lantern():
                L = (sx * 1.82, 0.0, 2.6)
                k.cyl(0.06, 0.7, (L[0], L[1], 3.15), brass, sides=8)
                k.cyl(0.42, 0.12, (L[0], L[1], 2.8), brass, sides=8)
                k.cyl(0.36, 0.95, (L[0], L[1], 2.25), "#ffd27a", sides=8, emit=6.0, rough=0.2)
                for a in range(4):
                    ang = math.radians(a * 90 + 45)
                    k.cyl(0.04, 1.0, (L[0] + math.cos(ang) * 0.38, L[1] + math.sin(ang) * 0.38, 2.25), brass, sides=6)
                k.cyl(0.46, 0.14, (L[0], L[1], 1.72), brass, sides=8)
                k.cyl(0.22, 0.24, (L[0], L[1], 2.95), brass, r2=0.08, sides=8)
                k.sphere(0.13, (L[0], L[1], 2.2), "#fff3b0", scale=(1, 1, 1.7), emit=12.0)                # flame
                k.cyl(0.05, 0.3, (L[0], L[1], 1.95), "#f8f1e0", sides=8)                                   # candle
                k.box((0.5, 0.05, 0.05), (L[0], L[1], 3.5), brass, bevel=0.0)                              # handle
            attach(grab(lantern), pv, S)
        else:                                                                                 # the quilt
            def quilt():
                # folded over the forearm: it lies along the arm (local z) and hangs down on the outer side
                cols = ("#f28b82", "#fbbc04", "#fff475", "#ccff90", "#a7ffeb", "#aecbfa", "#d7aefb", "#fdcfe8")
                x0 = sx * 1.82
                k.box((1.3, 1.25, 2.1), (x0, 0.0, 4.35), "#f28b82", bevel=0.18, rough=0.95)          # roll on the arm
                for r_ in range(4):                                                             # hanging patchwork
                    for c in range(3):
                        col = cols[(r_ * 3 + c) % len(cols)]
                        k.box((0.12, 0.7, 0.7), (x0 - 0.68 - 0.04 * r_, 0.75 - r_ * 0.71, 4.95 - c * 0.7),
                              col, bevel=0.04, rough=0.95)
                for r_ in range(4):
                    k.box((0.14, 0.05, 2.15), (x0 - 0.7 - 0.04 * r_, 0.4 - r_ * 0.71, 4.25), "#ffffff", bevel=0.01)
            qv = piv("sitter_quilt", S, pv)
            qv.location = (0, 0, 0)
            attach(grab(quilt), qv, S)
    # ---- head on a neck pivot: Roblox head, grey bun, glasses, sleepy kind face
    N = (0.0, 0.0, 6.7)
    def head():
        k.cyl(0.42, 0.3, (0, 0, 6.82), skin, sides=16)                                          # neck
        k.cyl(0.78, 1.35, (0, 0, 7.6), skin, sides=24, bevel=0.3, rough=0.5)                    # head
        k.sphere(0.84, (0, -0.22, 8.18), hair, scale=(1.0, 0.92, 0.48), rough=0.95)             # hair cap
        k.sphere(0.8, (0, -0.32, 7.6), hair, scale=(1.02, 0.7, 0.9), rough=0.95)                # back of hair
        for sx_ in (-1, 1):
            k.sphere(0.36, (sx_ * 0.72, -0.05, 7.75), hair2, rough=0.95)                        # side curls
            k.sphere(0.3, (sx_ * 0.66, 0.2, 7.45), hair, rough=0.95)
        k.sphere(0.5, (0, -0.2, 8.75), hair, rough=0.95)                                        # the bun
        k.sphere(0.32, (0.12, -0.12, 9.1), hair2, rough=0.95)
        k.cyl(0.05, 1.1, (0.15, -0.2, 9.0), "#f5c542", rot=(0, 55, 20), sides=6)                # pencil in the bun
        k.cyl(0.05, 0.14, (0.6, -0.04, 9.32), "#f29bb3", rot=(0, 55, 20), sides=6)              # its eraser
        fy = 0.79
        for sx_ in (-1, 1):
            ex = sx_ * 0.3
            k.sphere(0.13, (ex, fy - 0.02, 7.62), "#2b2320", scale=(1, 0.4, 1.15), rough=0.3)  # eye
            k.box((0.34, 0.08, 0.15), (ex, fy + 0.02, 7.72), skin2, bevel=0.05)                 # sleepy lid
            k.box((0.28, 0.05, 0.05), (ex, fy + 0.03, 7.97), hair2, rot=(0, sx_ * 14, 0), bevel=0.02)  # kind brow
            k.sphere(0.13, (sx_ * 0.48, fy - 0.1, 7.38), "#f19a9a", scale=(1, 0.35, 0.7), rough=0.9)  # cheek
            for t in range(14):                                                                 # glasses rim (a ring)
                a = 2 * math.pi * t / 14
                k.box((0.11, 0.05, 0.04), (ex + math.cos(a) * 0.22, fy + 0.08, 7.62 + math.sin(a) * 0.22), brass,
                      rot=(0, -math.degrees(a) + 90, 0), bevel=0.0)
            k.box((0.3, 0.04, 0.04), (sx_ * 0.66, fy - 0.1, 7.66), brass, rot=(0, 0, sx_ * 70))   # arms
            k.sphere(0.08, (sx_ * 0.8, 0.0, 7.3), "#f5efe6", rough=0.2)                         # pearl earrings
        k.box((0.14, 0.04, 0.04), (0, fy + 0.08, 7.66), brass)                                  # bridge
        for sx_ in (-1, 1):
            ex = sx_ * 0.3
            for t in range(3):                                                                   # smile lines
                k.box((0.1, 0.03, 0.025), (ex + sx_ * 0.27, fy - 0.01, 7.56 + t * 0.07), skin2,
                      rot=(0, sx_ * (25 - t * 25), 0), bevel=0.0)
            for t in range(3):                                                                   # lashes
                k.box((0.025, 0.03, 0.08), (ex - 0.1 + t * 0.1, fy + 0.03, 7.82), "#2b2320", rot=(0, (t - 1) * 20, 0),
                      bevel=0.0)
            k.box((0.04, 0.04, 0.3), (sx_ * 0.62, 0.3, 7.95), "#3a3530", rot=(0, sx_ * 30, 0), bevel=0.0)   # bobby pins
            for t in range(3):                                                                   # freckles
                k.sphere(0.022, (sx_ * (0.4 + t * 0.06), fy - 0.03, 7.45 + (t % 2) * 0.05), "#c98a6a")
        k.cyl(0.42, 0.12, (0, -0.2, 8.42), "#a98bc9", sides=16)                                  # ribbon round the bun
        for sx_ in (-1, 1):
            k.box((0.3, 0.1, 0.22), (sx_ * 0.2, 0.18, 8.5), "#a98bc9", rot=(0, sx_ * 25, 0), bevel=0.05)
        k.sphere(0.08, (0, 0.2, 8.5), "#8d70ae")
        k.box((0.22, 0.03, 0.035), (0, fy, 7.22), "#d46a7a", bevel=0.0)                          # a little lipstick
        k.sphere(0.1, (0, fy + 0.02, 7.44), skin2, scale=(1, 0.6, 0.9))                         # nose
        for t in range(7):                                                                       # soft smile
            a = math.radians(-60 + t * 20)
            k.sphere(0.035, (math.sin(a) * 0.18, fy - 0.01, 7.22 + (1 - math.cos(a)) * 0.12), "#7a3b33")
        for t in range(10):                                                                      # bead chain
            a = math.radians(-80 + t * 160 / 9)
            k.sphere(0.035, (math.sin(a) * 0.8, 0.2 + math.cos(a) * 0.62, 7.45 - math.cos(a) ** 0.6 * 0.95), "#d8c8f0")
    hv = piv("sitter_head", N)
    attach(grab(head), hv, N)


BT_PATCH = ("#f28b82", "#fbbc04", "#fff475", "#ccff90", "#a7ffeb", "#aecbfa", "#d7aefb", "#fdcfe8", "#ffffff")


def _quilt_box(k, cx, cy, z0, w, d, h, patch=2.4, base="#f6e7d0", top=True, seed=1, hem=None):
    """A box wrapped in a patchwork quilt: patches on every side, white stitch lines, a ruffled hem."""
    import random
    rr = random.Random(seed)
    k.box((w, d, h), (cx, cy, z0 + h / 2), base, bevel=min(1.2, h * 0.08), rough=0.95)
    def grid(nu, nv):
        return max(1, int(round(nu / patch))), max(1, int(round(nv / patch)))
    for face in ("f", "b", "l", "r"):
        L = w if face in "fb" else d
        nu, nv = grid(L, h)
        for i in range(nu):
            for j in range(nv):
                u = -L / 2 + (i + 0.5) * L / nu
                zz = z0 + (j + 0.5) * h / nv
                pw, ph = L / nu - 0.14, h / nv - 0.14
                col = BT_PATCH[rr.randrange(len(BT_PATCH))]
                if face == "f":
                    k.box((pw, 0.12, ph), (cx + u, cy + d / 2 + 0.04, zz), col, bevel=0.03, rough=0.95)
                elif face == "b":
                    k.box((pw, 0.12, ph), (cx + u, cy - d / 2 - 0.04, zz), col, bevel=0.03, rough=0.95)
                elif face == "l":
                    k.box((0.12, pw, ph), (cx - w / 2 - 0.04, cy + u, zz), col, bevel=0.03, rough=0.95)
                else:
                    k.box((0.12, pw, ph), (cx + w / 2 + 0.04, cy + u, zz), col, bevel=0.03, rough=0.95)
    if top:
        nu, nv = grid(w, d)
        for i in range(nu):
            for j in range(nv):
                col = BT_PATCH[rr.randrange(len(BT_PATCH))]
                k.box((w / nu - 0.14, d / nv - 0.14, 0.12),
                      (cx - w / 2 + (i + 0.5) * w / nu, cy - d / 2 + (j + 0.5) * d / nv, z0 + h + 0.04), col,
                      bevel=0.03, rough=0.95)
    hem = hem if hem is not None else min(0.45, patch * 0.2)
    n = max(6, int((w + d) * 2 / (hem * 2)))                                               # ruffled hem
    per = 2 * (w + d)
    for t in range(n):
        q = per * t / n
        if q < w:
            loc = (cx - w / 2 + q, cy + d / 2 + 0.25)
        elif q < w + d:
            loc = (cx + w / 2 + 0.25, cy + d / 2 - (q - w))
        elif q < 2 * w + d:
            loc = (cx + w / 2 - (q - w - d), cy - d / 2 - 0.25)
        else:
            loc = (cx - w / 2 - 0.25, cy - d / 2 + (q - 2 * w - d))
        k.sphere(hem, (loc[0], loc[1], z0 + hem * 0.8), "#fffaf0", scale=(1, 1, 0.7), rough=0.95)


def _sleepy_head(k, x, y, z, skin, s=1.0, cap=None, stache=None, hair=None, face_y=1):
    """A blocky Roblox head propped up, eyes closed, little smile (faces +y)."""
    k.box((1.15 * s, 1.15 * s, 1.15 * s), (x, y, z), skin, bevel=0.25 * s)
    fy = y + face_y * 0.6 * s
    for ex in (-0.24, 0.24):
        for t in range(5):
            a = math.radians(-60 + t * 30)
            k.box((0.07 * s, 0.04, 0.035 * s), (x + (ex + math.sin(a) * 0.1) * s, fy, z + (0.08 - (1 - math.cos(a)) * 0.06) * s),
                  "#222222", bevel=0.0)
    for t in range(5):
        a = math.radians(-50 + t * 25)
        k.box((0.06 * s, 0.04, 0.035 * s), (x + math.sin(a) * 0.16 * s, fy, z + (-0.25 + (1 - math.cos(a)) * 0.1) * s),
              "#222222", bevel=0.0)
    if stache:
        for sx in (-1, 1):
            k.sphere(0.17 * s, (x + sx * 0.15 * s, fy + 0.03, z - 0.13 * s), stache, scale=(1.3, 0.5, 0.7))
        for ex in (-0.24, 0.24):
            k.box((0.3 * s, 0.06, 0.08 * s), (x + ex * s, fy + 0.02, z + 0.27 * s), stache, bevel=0.02)
    if hair:
        k.box((1.22 * s, 1.22 * s, 0.35 * s), (x, y, z + 0.5 * s), hair, bevel=0.1 * s, rough=0.95)
    if cap == "chef":
        k.cyl(0.62 * s, 0.35 * s, (x, y, z + 0.75 * s), "#ffffff", sides=20, rough=0.9)
        for a in range(6):
            ang = a * math.pi / 3
            k.sphere(0.38 * s, (x + math.cos(ang) * 0.35 * s, y + math.sin(ang) * 0.35 * s, z + 1.15 * s), "#ffffff", rough=0.95)
    elif cap:
        k.cyl(0.66 * s, 1.3 * s, (x, y, z + 1.1 * s), cap, r2=0.08 * s, sides=16, rot=(0, -25, 0), rough=0.95)
        k.cyl(0.68 * s, 0.22 * s, (x, y, z + 0.55 * s), "#ffffff", sides=16, rough=0.95)
        k.sphere(0.22 * s, (x + 0.6 * s, y, z + 1.6 * s), "#ffffff", rough=1.0)


def bt(k, what):
    """BEDTIME story props (each built around its own origin, bottom at z 0):
    hand: her giant hand holding a patchwork blanket down (blanket bottom at z 0; use z_keys to lower it);
    lump / lump_kid: someone tucked in on the ground (blanket mound, pillow, sleepy head, nightcap);
    dough: the night-shift baker tucked into a giant bread-dough loaf on his bakery table;
    couch: a guy tucked in with his couch AND his TV under one blanket (antenna and remote poking out);
    moon: the sleepy moon in a nightcap, tucked under a cloud blanket (radius 6);
    quilt_bakery: the bakery folded into a quilt (fits the BAKERY at x -38, centre y -23);
    pillowcase: a truck stuffed in a giant pillowcase, its back end and wheels sticking out;
    church: a blanket over the church body + a nightcap on the steeple (origin = church x 40, y 0);
    clock_broken: the cracked clock face with hands hanging loose and a spring popping out (tower front)."""
    if what == "hand":
        skin, skin2, cardi = "#f0c6a0", "#e2aa86", "#a98bc9"
        bw, bh = 14.0, 10.0
        # the blanket hangs from her fingers, a little wavy
        import random
        rr = random.Random(5)
        nu, nv = 6, 4
        for i in range(nu):
            for j in range(nv):
                x = -bw / 2 + (i + 0.5) * bw / nu
                z = (j + 0.5) * bh / nv
                y = math.sin(i * 1.3) * 0.35
                k.box((bw / nu - 0.08, 0.35, bh / nv - 0.08), (x, y, z), BT_PATCH[rr.randrange(8)], bevel=0.06, rough=0.95)
        for t in range(20):
            k.sphere(0.4, (-bw / 2 + 0.35 + t * (bw - 0.7) / 19, 0.0, 0.1), "#fffaf0", scale=(1, 0.8, 0.7), rough=0.95)
        for i in range(nu + 1):
            k.box((0.06, 0.4, bh), (-bw / 2 + i * bw / nu, math.sin(i * 1.3) * 0.35, bh / 2), "#ffffff", bevel=0.0)
        # the hand gripping the top edge (palm towards the camera side +y, fingers over the edge)
        hz = bh + 0.6
        k.box((4.2, 2.6, 3.4), (0, 0.9, hz + 1.2), skin, bevel=0.8)
        for f in range(4):
            k.box((0.95, 1.1, 2.4), (-1.5 + f * 1.0, 1.9, hz - 0.3), skin, bevel=0.42)
            k.box((0.5, 0.15, 0.4), (-1.5 + f * 1.0, 2.46, hz - 1.15), "#e8a5a5", bevel=0.1)
        k.box((1.1, 1.2, 2.2), (2.5, 1.3, hz + 0.4), skin, rot=(0, -25, 0), bevel=0.45)
        for t in range(3):
            k.box((0.9, 0.05, 0.05), (-0.8 + t * 0.8, 2.22, hz + 1.6 + (t % 2) * 0.3), skin2, bevel=0.0)
        k.cyl(2.5, 1.2, (0, 0.6, hz + 3.4), "#8d70ae", sides=20, rough=0.95)                    # cuff
        k.cyl(2.6, 18.0, (0, 0.6, hz + 13.0), cardi, sides=20, rough=0.95)                     # sleeve up out of frame
        for t in range(10):
            a = 2 * math.pi * t / 10
            k.box((0.12, 0.12, 1.2), (math.cos(a) * 2.52, 0.6 + math.sin(a) * 2.52, hz + 3.4), "#7c6aa0", bevel=0.0)
    elif what in ("lump", "lump_kid", "lump_noob"):
        skin = {"lump": "#e9b48f", "lump_kid": "#f3c6a0", "lump_noob": "#f5cd30"}[what]
        _quilt_box(k, 0.4, 0, 0, 4.2, 2.6, 1.1, patch=0.9, seed=hash(what) % 97)
        k.sphere(1.3, (0.6, 0, 1.1), "#f6e7d0", scale=(1.5, 0.9, 0.45), rough=0.95)              # body bump
        k.box((1.9, 2.6, 0.7), (-2.1, 0, 0.45), "#ffffff", bevel=0.3, rough=0.9)                 # pillow
        _sleepy_head(k, -2.0, 0.1, 1.3, skin, 0.9, cap="#7fb2e0")
        for t in range(2):
            k.box((0.35, 0.5, 0.2), (2.75, -0.5 + t * 1.0, 0.25), "#ffd6e5", bevel=0.1)          # toes poking out
    elif what == "dough":
        wood, wood2 = "#a8743f", "#7a5230"
        k.box((8.0, 4.0, 0.4), (0, 0, 3.0), wood, bevel=0.08)
        for lx in (-3.6, 3.6):
            for ly in (-1.6, 1.6):
                k.box((0.4, 0.4, 2.8), (lx, ly, 1.4), wood2, bevel=0.05)
        for t in range(14):
            k.sphere(0.25, (-3.5 + (t * 0.53) % 7, -1.5 + (t * 0.37) % 3, 3.22), "#ffffff", scale=(1, 1, 0.2), rough=1.0)
        k.sphere(1.0, (0.8, 0, 4.4), "#f1dcb0", scale=(3.0, 1.55, 1.15), rough=0.9)            # the dough "blanket"
        k.sphere(1.0, (-1.1, 0.05, 4.95), "#ead1a0", scale=(0.6, 1.62, 0.6), rough=0.9)         # folded edge at his chin
        for t in range(6):
            k.sphere(0.12, (0.0 + t * 0.6, 1.45, 4.6 + math.sin(t) * 0.2), "#fff6e0", rough=1.0)  # flour dust
        k.sphere(0.9, (-2.9, 0, 4.0), "#d99a52", scale=(1.1, 1.4, 0.55), rough=0.6)              # bread-roll pillow
        _sleepy_head(k, -2.7, 0.1, 4.75, "#f0c6a0", 0.9, cap="chef", stache="#f5f5f0")
        k.cyl(0.2, 3.2, (2.6, 1.9, 3.4), wood, rot=(0, 90, 10), sides=12)                       # rolling pin
        k.box((1.4, 0.9, 1.8), (-3.2, -1.2, 4.1), "#efe6d2", rot=(0, 0, 15), bevel=0.2, rough=1.0)  # flour bag
        k.box((1.0, 0.92, 0.5), (-3.2, -1.2, 5.0), "#efe6d2", rot=(0, 0, 15), bevel=0.15, rough=1.0)
    elif what == "couch":
        # a couch (back to -y) with a TV in front of it, one huge blanket over both
        _quilt_box(k, 0, -0.8, 0, 7.4, 3.4, 3.3, patch=1.2, seed=11)                            # couch under the blanket
        k.box((7.0, 1.0, 1.6), (0, -2.1, 4.0), "#f6e7d0", bevel=0.45, rough=0.95)                # back cushion bump
        for i in range(5):
            k.box((1.3, 0.12, 1.3), (-2.8 + i * 1.4, -1.55, 4.1), BT_PATCH[(i * 3) % 8], bevel=0.04)
        _quilt_box(k, 0, 3.6, 0, 3.4, 2.4, 3.6, patch=1.2, seed=12)                             # the TV under it too
        k.box((3.4, 2.6, 0.5), (0, 2.0, 3.0), "#f6e7d0", bevel=0.2, rough=0.95)                  # blanket bridge
        for sx in (-1, 1):
            k.cyl(0.05, 2.4, (sx * 0.6, 3.6, 4.6), "#c9ccd2", rot=(0, sx * 30, 0), sides=6)        # antenna poking out
            k.sphere(0.12, (sx * 1.2, 3.6, 5.65), "#c9ccd2")
        k.box((2.4, 0.08, 0.5), (0, 4.82, 0.55), "#9fd8ff", emit=3.0)                            # TV glow under the hem
        for lx in (-3.4, 3.4):
            k.cyl(0.18, 0.4, (lx, 0.7, 0.2), "#5a3a22", sides=8)                                 # couch feet
        _sleepy_head(k, -2.3, 0.5, 4.2, "#c98d5e", 1.0, cap="#f28b82")
        k.box((0.9, 0.4, 0.9), (-1.4, 1.0, 3.7), "#c98d5e", bevel=0.2)                           # hand on top
        k.box((0.35, 1.2, 0.18), (-1.4, 1.5, 4.2), "#222222", bevel=0.05)                        # remote
        for t in range(3):
            k.sphere(0.06, (-1.4 - 0.1 + t * 0.1, 1.9, 4.32), ("#ef4444", "#22c55e", "#3b82f6")[t])
        for t in range(6):
            k.sphere(0.35, (-3.0 + t * 0.4, 0.8 + (t % 2) * 0.3, 3.4), "#ffd84d", rough=0.9)        # spilled popcorn
    elif what == "moon":
        R = 6.0
        k.sphere(R, (0, 0, R), "#fff0b8", emit=0.45, rough=0.6)
        for (cx, cz, cr) in ((-2.5, 9.0, 0.9), (2.8, 8.2, 0.6), (1.2, 10.5, 0.5), (-3.8, 6.0, 0.5)):
            k.sphere(cr, (cx, R * 0.62, cz), "#e8d590", scale=(1, 0.4, 1), emit=0.3)
        fy = R * 0.97
        for ex in (-1.8, 1.8):
            for t in range(7):
                a = math.radians(-60 + t * 20)
                k.box((0.4, 0.2, 0.18), (ex + math.sin(a) * 0.8, fy, R + 0.9 - (1 - math.cos(a)) * 0.5), "#5a4a2a", bevel=0.0)
        for t in range(7):
            a = math.radians(-60 + t * 20)
            k.box((0.35, 0.2, 0.18), (math.sin(a) * 1.2, fy - 0.2, R - 1.3 + (1 - math.cos(a)) * 0.6), "#5a4a2a", bevel=0.0)
        for sx in (-1, 1):
            k.sphere(0.7, (sx * 3.0, fy - 0.7, R - 0.7), "#f6a2a2", scale=(1, 0.3, 0.7), emit=0.3)
        k.cyl(4.6, 7.0, (1.2, 0, R + 7.0), "#7fb2e0", r2=0.4, rot=(0, -28, 0), sides=20, rough=0.95)  # nightcap
        k.cyl(5.0, 1.2, (0.2, 0, R + 4.4), "#ffffff", rot=(0, -14, 0), sides=20, rough=0.95)
        k.sphere(1.1, (4.6, 0, R + 10.3), "#ffffff", rough=1.0)
        import random
        rr = random.Random(3)
        for t in range(22):                                                                        # the cloud blanket
            x = -9 + t * 0.85
            k.sphere(rr.uniform(2.0, 3.2), (x, rr.uniform(-0.5, 1.5), rr.uniform(1.5, 3.8)), "#f4f1ff", emit=0.12, rough=1.0)
        for t in range(9):
            k.sphere(1.6, (-7 + t * 1.8, 2.8, 4.6), "#e7e1ff", emit=0.12, rough=1.0)
    elif what == "quilt_bakery":
        D = 19.0                                                         # front reaches past the awning (y -12.5)
        cy = 1.5
        _quilt_box(k, 0, cy, 0, 22.0, D, 17.5, patch=2.9, seed=21)
        k.box((13.0, 7.0, 3.0), (0, cy - 2.0, 19.0), "#ffffff", bevel=1.2, rough=0.9)            # pillow on top
        for t in range(14):
            k.sphere(0.5, (-6.3 + t * 0.97, cy + 1.6, 18.0), "#fffaf0", rough=0.95)
        fy = cy + D / 2 + 0.15
        k.box((22.4, 0.3, 1.0), (0, fy, 9.0), "#e05a7a", bevel=0.1)                              # ribbon round it
        k.box((0.3, D + 0.4, 1.0), (0, cy, 17.9), "#e05a7a", bevel=0.1)
        for sx in (-1, 1):
            k.box((2.6, 0.6, 1.6), (sx * 1.5, fy + 0.2, 9.0), "#e05a7a", rot=(0, sx * 25, 0), bevel=0.4)
            k.box((0.6, 0.4, 3.2), (sx * 0.9, fy + 0.2, 7.0), "#e05a7a", rot=(0, sx * 18, 0), bevel=0.1)
        k.sphere(0.6, (0, fy + 0.3, 9.0), "#c2405e")
        k.box((5.0, 2.2, 0.4), (-6.0, fy + 1.0, 0.7), "#d99a52", bevel=0.15)                     # bread spilling out
        for t in range(5):
            k.sphere(0.6, (-8 + t * 1.0, fy + 1.6 + (t % 2) * 0.5, 0.6), "#d99a52", scale=(1.4, 0.8, 0.6), rough=0.6)
        k.box((2.2, 1.6, 4.0), (6.5, cy - 3.0, 19.0), "#a0522d", bevel=0.1)                     # the chimney pokes out
        for t in range(3):
            k.sphere(0.9 + t * 0.3, (6.5 + t * 0.4, cy - 3.0, 22.0 + t * 1.6), "#d8d8e0", rough=1.0)  # still smoking
    elif what == "pillowcase":
        k.sphere(1.0, (0, 0, 2.6), "#f8f4ff", scale=(5.5, 2.9, 2.6), rough=0.9)                 # stuffed pillowcase
        for t in range(9):
            k.box((0.4, 5.6, 0.12), (-4.0 + t * 1.0, 0, 5.15 - abs(t - 4) * 0.12), "#aecbfa", bevel=0.02)  # stripes
        for t in range(16):
            a = 2 * math.pi * t / 16
            k.sphere(0.45, (5.4, math.cos(a) * 2.5, 2.6 + math.sin(a) * 2.3), "#fdcfe8", rough=0.95)  # lace at the open end
        # the truck's back end sticking out
        k.box((3.2, 4.0, 2.6), (6.6, 0, 2.4), "#d9443a", bevel=0.2)
        k.box((0.2, 3.6, 2.0), (8.2, 0, 2.6), "#b8352d", bevel=0.05)
        for sy in (-1.4, 1.4):
            k.box((0.2, 0.6, 0.4), (8.25, sy, 3.2), "#ff5050", emit=4.0)                       # tail lights
            k.cyl(0.85, 0.7, (7.0, sy * 1.45, 0.85), "#222222", rot=(90, 0, 0), sides=18)        # wheels
            k.cyl(0.4, 0.75, (7.0, sy * 1.45, 0.85), "#c9ccd2", rot=(90, 0, 0), sides=12)
        k.box((0.25, 2.0, 0.6), (8.3, 0, 1.3), "#c9ccd2", bevel=0.05)                            # bumper
        k.box((0.1, 1.4, 0.45), (8.4, 0, 2.0), "#fbbf24", bevel=0.02)                            # licence plate
        k.box((2.0, 0.08, 1.0), (6.5, 2.05, 2.9), "#ffffff", bevel=0.02)                         # door stripe
    elif what == "church":
        # the church body (x 40 +-11, y -20..-52, wall 15, roof ridge ~25) under a blanket + the steeple's nightcap
        _quilt_box(k, 0, -36.0, 0, 24.0, 33.5, 16.0, patch=3.0, seed=31)
        import random
        rr = random.Random(9)
        rise = 11.5
        for i in range(8):                                                                    # blanket over the roof
            for sgn in (-1, 1):
                for j in range(11):
                    u = (i + 0.5) / 8
                    x = sgn * (12.0 - u * 12.0)
                    z = 16.0 + u * rise
                    k.box((3.3, 3.0, 0.4), (x, -51.0 + j * 3.0 + 1.5, z), BT_PATCH[rr.randrange(9)],
                          rot=(0, sgn * -44, 0), bevel=0.05, rough=0.95)
        k.box((14.0, 6.0, 3.6), (0, -48.0, 28.0), "#ffffff", bevel=1.4, rough=0.9)               # a pillow at the back
        # the steeple tower wrapped too, up to the belfry
        _quilt_box(k, 0, -17.0, 0, 10.4, 10.4, 26.0, patch=2.6, seed=32)
        # nightcap on the spire (spire base z 36.4, top 53.4)
        k.cyl(4.2, 13.0, (0.0, -17.0, 47.5), "#7fb2e0", r2=0.6, rot=(0, -12, 0), sides=20, rough=0.95)
        k.cyl(4.4, 1.4, (0.0, -17.0, 41.2), "#ffffff", sides=20, rough=0.95)
        k.sphere(1.3, (2.6, -17.0, 54.6), "#ffffff", rough=1.0)
    elif what == "clock_broken":
        # sits on the tower's front clock (face at y 0 here, centre z 0; place at (0, -33.4, 33.5) ... z offset)
        k.cyl(3.98, 0.12, (0, 0.55, 4.0), "#cfc8b4", rot=(90, 0, 0), sides=28, rough=0.8)          # dead, cracked glass
        for t in range(12):
            a = 2 * math.pi * t / 12
            k.box((0.22, 0.08, 0.7 if t % 3 == 0 else 0.4), (math.sin(a) * 3.4, 0.62, 4.0 + math.cos(a) * 3.4), "#2b2320",
                  rot=(0, math.degrees(a), 0), bevel=0.0)
        k.box((1.8, 0.1, 1.4), (-1.6, 0.63, 5.2), "#1a1210", rot=(0, 30, 0), bevel=0.0)             # a missing chunk
        for t in range(9):                                                                          # cracks
            a = rr_a = t * 0.7 + 0.3
            L = 1.5 + (t % 3) * 0.8
            k.box((L, 0.1, 0.26), (math.cos(a) * L / 2, 0.62, 4.0 + math.sin(a) * L / 2), "#1a1210",
                  rot=(0, -math.degrees(a), 0), bevel=0.0)
        k.box((0.35, 0.2, 3.2), (0.6, 0.75, 2.2), "#2b2320", rot=(0, -12, 0), bevel=0.04)          # hands hang down
        k.box((0.3, 0.2, 2.4), (-0.3, 0.8, 2.6), "#2b2320", rot=(0, 18, 0), bevel=0.04)
        for t in range(14):                                                                         # spring popping out
            a = t * 0.9
            k.sphere(0.12, (1.2 + math.cos(a) * 0.4, 0.9 + t * 0.12, 4.6 + math.sin(a) * 0.4), "#c9a24a")
        k.cyl(0.6, 0.25, (-1.4, 1.2, 5.0), "#c9a24a", rot=(70, 0, 20), sides=12)                  # a gear
        for t in range(8):
            a = 2 * math.pi * t / 8
            k.box((0.25, 0.25, 0.25), (-1.4 + math.cos(a) * 0.7, 1.2, 5.0 + math.sin(a) * 0.7), "#c9a24a", bevel=0.0)
    else:
        raise ValueError("unknown bt prop %r" % what)


# ------------------------------------------------------------------ LOOK UP: the Cloud
CL_TOP, CL_MID, CL_LOW, CL_BELLY = "#ffffff", "#f1f4ff", "#cdd8ff", "#9fb1ff"     # bright top -> periwinkle belly


def _puff(k, r, loc, color, sq=(1.0, 0.9, 0.85), emit=0.18):
    return k.sphere(r, loc, color, scale=sq, rough=0.95, emit=emit)


def _cloud_arm(k, sx, pose):
    """A stubby puff arm on side sx: a chain of shrinking puffs ending in a round puff 'hand' with 3 nubs."""
    if pose in ("slurp", "sneeze"):
        pts = [(7.0, 0.6, 4.4), (8.4, 1.0, 5.4), (9.6, 1.4, 6.6)]            # out wide, up
    elif pose == "scared":
        pts = [(6.6, 1.6, 4.6), (6.2, 3.0, 5.8), (5.0, 4.0, 6.6)]             # hands up to the cheeks
    else:
        pts = [(7.0, 0.4, 3.6), (8.0, 0.9, 2.8), (8.6, 1.4, 2.0)]             # resting, hanging down
    for i, (x, y, z) in enumerate(pts):
        _puff(k, 1.25 - 0.18 * i, (sx * x, y, z), CL_MID if i < 2 else CL_TOP)
    hx, hy, hz = pts[-1]
    for a in (-35, 0, 35):                                                 # three round finger nubs
        r = math.radians(a)
        _puff(k, 0.42, (sx * (hx + 0.7 * math.cos(r)), hy + 0.35, hz + 0.75 * math.sin(r) + 0.5), CL_TOP)


def _cloud_face(k, pose):
    fy = 4.15                                         # front surface of the face puff
    ink, navy = "#1b1640", "#241a5c"
    # eyes
    for sx in (-1, 1):
        ex, ez = sx * 2.25, 6.0
        if pose == "sneeze":                          # squeezed shut: thick ^ ^ arcs
            for t in range(6):
                a = math.radians(-70 + t * 28)
                k.box((0.55, 0.3, 0.34), (ex + math.sin(a) * 0.9, fy + 0.25, ez + math.cos(a) * 0.55 - 0.2), ink,
                      rot=(0, math.degrees(a), 0), bevel=0.08)
            continue
        big = 1.7 if pose == "scared" else 1.5
        k.sphere(big, (ex, fy - 0.25, ez), "#ffffff", scale=(0.9, 0.45, 1.12), rough=0.25, emit=0.15)
        k.torus(big * 0.93, 0.13, (ex, fy - 0.05, ez), ink, rot=(90, 0, 0), seg=36, ring=8)
        k.objects_last().scale = (1.0 * 0.92, 1.12, 1.0)
        pr = 0.42 if pose == "scared" else 0.82
        px = ex + (0.0 if pose in ("scared", "hat") else -sx * 0.12)
        py = fy - 0.25 + 0.45 * big - pr * 0.25        # just proud of the eye's front
        k.sphere(pr, (px, py, ez - (0.05 if pose == "scared" else 0.18)), navy, scale=(1, 0.4, 1.12), rough=0.2)
        k.sphere(pr * 0.34, (px + 0.22, py + 0.2, ez + pr * 0.45), "#ffffff", rough=0.1, emit=0.6)   # catch-lights
        k.sphere(pr * 0.16, (px - 0.18, py + 0.2, ez - pr * 0.3), "#ffffff", rough=0.1, emit=0.6)
        # brows: hungry/mischievous (inner end down) | scared (raised, worried) | hat (happy arch)
        tilt = {"scared": 24, "hat": 8}.get(pose, -26)
        bz = ez + (2.0 if pose == "scared" else 1.55)
        k.box((1.9, 0.5, 0.5), (ex - sx * 0.1, fy + 0.05, bz), ink, rot=(0, sx * tilt, 0), bevel=0.22)
        for lx in (-0.55, 0.0, 0.55):                                          # three chunky lashes
            k.box((0.14, 0.22, 0.5), (ex + lx * 1.4 + sx * 0.35, fy - 0.05, ez + big * 1.05), ink,
                  rot=(0, sx * 25 + lx * 30, 0), bevel=0.05)
    # cheeks
    for sx in (-1, 1):
        k.sphere(0.85, (sx * 3.9, fy - 0.55, 4.55), "#ff8fb8", scale=(1, 0.3, 0.62), rough=0.7, emit=0.25)
    # mouth
    if pose == "slurp":
        k.sphere(1.8, (0, fy - 0.35, 3.0), "#2a0b3d", scale=(1.0, 0.4, 1.0), rough=0.6)            # big round O
        k.torus(1.75, 0.38, (0, fy - 0.05, 3.0), "#7c3aed", rot=(90, 0, 0), rough=0.5)              # lips
        k.sphere(0.8, (0, fy + 0.15, 2.0), "#ff5fa2", scale=(1.1, 0.4, 0.55), rough=0.5)            # tongue
        for sx in (-1, 1):
            k.sphere(0.35, (sx * 0.7, fy + 0.1, 4.35), "#ffffff", scale=(1, 0.6, 1.25), rough=0.3)  # two puffy teeth
    elif pose == "scared":
        for t in range(9):                                                                        # wobbly line
            x = -1.8 + t * 0.45
            k.box((0.52, 0.3, 0.34), (x, fy + 0.15, 3.25 + (0.22 if t % 2 else -0.08)), ink,
                  rot=(0, 28 if t % 2 else -28, 0), bevel=0.1)
        k.sphere(0.5, (4.6, fy - 0.2, 7.6), "#7dd3fc", scale=(0.7, 0.4, 1.1), rough=0.1, emit=0.35)   # sweat drop
        k.cyl(0.36, 0.7, (4.6, fy - 0.2, 8.15), "#7dd3fc", r2=0.02, rot=(90, 0, 0), sides=12, emit=0.35)
    elif pose == "sneeze":
        k.sphere(1.3, (0, fy - 0.3, 3.1), "#2a0b3d", scale=(1.35, 0.4, 0.8), rough=0.6)
        k.torus(1.25, 0.3, (0, fy - 0.05, 3.1), "#7c3aed", rot=(90, 0, 0), rough=0.5)
        import random
        rr = random.Random(7)
        for t in range(26):                                                                       # the sneeze burst
            a = rr.uniform(0, 2 * math.pi)
            d = rr.uniform(2.0, 6.5)
            _puff(k, rr.uniform(0.35, 0.9), (math.cos(a) * d * 0.8, fy + 1.5 + d, 3.1 + math.sin(a) * d * 0.55),
                  CL_TOP, emit=0.3)
    else:                                             # hungry grin (idle) / happy grin (hat)
        w = 2.0 if pose == "hat" else 2.4
        k.sphere(1.0, (0, fy - 0.3, 3.15), "#2a0b3d", scale=(w, 0.4, 0.95), rough=0.6)              # open mouth
        k.box((w * 1.55, 0.5, 0.42), (0, fy - 0.08, 3.85), "#ffffff", bevel=0.18)                    # top teeth row
        k.sphere(0.9, (0, fy - 0.02, 2.55), "#ff5fa2", scale=(1.25, 0.4, 0.5), rough=0.5)            # tongue
        k.torus(1.0, 0.14, (0, fy - 0.1, 3.15), ink, rot=(90, 0, 0), seg=40, ring=8)
        k.objects_last().scale = (w, 0.95, 1.0)
        if pose != "hat":
            k.sphere(0.36, (w * 0.75, fy + 0.02, 2.4), "#7dd3fc", scale=(0.7, 0.5, 1.3), rough=0.1, emit=0.4)  # drool

def cloud(k, pose="idle"):
    """The Cloud (LOOK UP): a giant, round, cartoon cloud with a face, puffy arms and a slurping mouth.
    ~20 wide, ~11 tall at scale 1, base at z 0, face toward +y. Poses: idle | slurp (wind funnel) | scared | sneeze | hat."""
    import random
    rr = random.Random(11)
    # belly row: wide flattened periwinkle puffs
    for i in range(9):
        x = -6.4 + i * 1.6
        _puff(k, 2.0 + 0.35 * math.cos(i), (x, rr.uniform(-0.6, 0.6), 1.7), CL_BELLY, sq=(1.15, 1.6, 0.6), emit=0.12)
    # body: a ring of big puffs, lighter as they go up
    for (x, z, r) in ((-6.0, 3.4, 2.6), (6.0, 3.4, 2.6), (-4.2, 5.6, 3.2), (4.2, 5.6, 3.2), (-1.6, 7.6, 3.3),
                      (1.9, 7.9, 3.0), (0.0, 4.2, 4.0), (-2.8, 3.0, 3.0), (2.8, 3.0, 3.0), (-6.8, 5.6, 1.8),
                      (6.8, 5.6, 1.8), (-4.0, 8.6, 1.9), (4.4, 8.8, 1.6), (0.2, 10.2, 1.8)):
        col = CL_TOP if z > 6 else (CL_MID if z > 3.8 else CL_LOW)
        _puff(k, r, (x, rr.uniform(-0.8, 0.0), z), col)
    for (x, z, r) in ((-3.4, 7.0, 3.0), (3.4, 7.0, 3.0), (0.0, 7.3, 3.9), (0.0, 4.6, 3.4)):           # face puffs
        _puff(k, r, (x, 2.0, z), CL_TOP, sq=(1.0, 0.85, 0.95))
    for (x, z, r) in ((-3.2, 11.4, 2.8), (2.6, 12.0, 2.6), (-0.2, 13.4, 2.4), (5.2, 10.0, 2.2), (-5.8, 9.6, 2.2)):
        _puff(k, r, (x, -0.4, z), CL_TOP)                                                             # tall top
    # back fill so it reads round from the side
    for (x, z, r) in ((-3.0, 5.0, 3.0), (3.0, 5.0, 3.0), (0.0, 6.5, 3.4)):
        _puff(k, r, (x, -2.4, z), CL_MID)
    # little highlight dabs on top puffs (cartoon shine)
    for (x, y, z) in ((-2.6, 1.6, 13.6), (2.2, 1.6, 14.0), (-5.6, 1.4, 11.2)):
        k.sphere(0.5, (x, y, z), "#ffffff", scale=(1.6, 0.6, 0.5), rough=0.2, emit=0.9)
    # baby cloudlets floating around it
    for (x, y, z, r) in ((-11.5, 0.5, 8.5, 0.9), (11.2, -0.5, 9.8, 0.8), (-10.0, 1.5, 0.8, 0.7), (10.8, 2.0, 1.4, 0.6)):
        for dx in (-0.8, 0.0, 0.8):
            _puff(k, r * (1.0 if dx == 0 else 0.75), (x + dx * r, y, z + (0.25 * r if dx == 0 else 0)), CL_TOP)
    for sx in (-1, 1):
        _cloud_arm(k, sx, pose)
    n0 = len(k.root.children)
    _cloud_face(k, pose)
    for ob in list(k.root.children)[n0:]:            # the face sits proud of the fluff, higher up
        ob.location = (ob.location[0], ob.location[1] + 1.4, ob.location[2] + 1.6)
    if pose == "slurp":                               # the suction funnel: spinning translucent wind rings
        for i in range(9):
            R = 3.2 - i * 0.28
            ring = k.torus(R, 0.16 + 0.02 * (i % 2), (0.25 * math.sin(i * 1.3), 6.6 + i * 0.35, 2.6 - i * 2.0),
                           "#bff4ff", rot=(8 * math.sin(i), 4 * math.cos(i), i * 23), rough=0.3, emit=0.9)
            ring.data.materials[0] = S_emit("cl_wind%d" % (i % 3), "#c6f6ff", 1.4, 0.55)
        for t in range(16):                                                    # streaks swirling up
            a = t * 0.8
            z = 0.8 - t * 1.05
            R = 2.8 - t * 0.11
            st = k.box((0.12, 0.12, 1.4), (math.cos(a) * R, 6.8 + math.sin(a) * R * 0.4 + t * 0.2, z + 1.4), "#e0fbff",
                       rot=(30 * math.cos(a), 30 * math.sin(a), 0), bevel=0.0, emit=1.0)
            st.data.materials[0] = S_emit("cl_streak", "#effdff", 1.6, 0.7)
    if pose == "hat":                                 # the ending: the Cloud in the biggest hat of all
        k.cyl(10.5, 0.6, (0, 0, 14.6), "#ffd21f", sides=48, rough=0.7, emit=0.7)                                # brim
        k.cyl(10.6, 0.25, (0, 0, 14.3), "#f5b800", sides=48, rough=0.7)
        k.cyl(4.8, 4.6, (0, -0.4, 17.1), "#ffd21f", r2=4.3, sides=40, rough=0.7, emit=0.7)                    # crown
        k.cyl(4.85, 1.0, (0, -0.4, 15.6), "#ff3b3b", sides=40, rough=0.6, emit=0.3)                           # band
        k.sphere(1.0, (3.6, 3.4, 15.8), "#22c55e", scale=(1, 0.5, 1.2), rough=0.5)                   # flower
        for a in range(5):
            r = math.radians(a * 72)
            k.sphere(0.6, (3.6 + 0.9 * math.cos(r), 3.75, 15.8 + 0.9 * math.sin(r)), "#f472b6", scale=(1, 0.4, 1))
        k.sphere(0.45, (3.6, 3.95, 15.8), "#fde047", emit=0.4)


def _ktext(k, body, loc, size, color, rot=(90, 0, 0), emit=0.0):
    """Raised lettering parented to a prop Kit (rot in degrees; default reads from +y... flip with rot z)."""
    import sets_school as SS
    ob = SS.text(body, loc, size, color, rot=tuple(math.radians(r) for r in rot), extrude=0.04, emit=emit)
    ob.parent = k.root
    return ob


def _fire_truck(k):
    """The town's fire ladder truck (front +y, ~25 long, ~6.4 wide, ladder raised to the sky at 62 deg).
    Rounded red cab with a roof light bar, chrome grille, bumper, mirrors, steps and a brass bell; gold 'FIRE DEPT'
    lettering and shield; side lockers with roll-up doors, a pump panel with gauges, hose reels, an axe and an
    extinguisher; six wheels with chrome hubs and mud flaps; outrigger legs; a truss ladder with a rescue basket."""
    red, dk, chrome, gold, blk, wh = "#e3262b", "#9e1418", "#e6e9ee", "#ffcc33", "#1c1c20", "#f8fafc"
    glass = "#33475e"
    # ---- chassis + body
    k.box((5.4, 24.0, 0.8), (0, -0.8, 1.35), "#2b2e35", bevel=0.1)                             # frame rails
    k.box((6.2, 17.0, 3.2), (0, -3.4, 3.0), red, bevel=0.35)                                    # rear body
    k.box((6.0, 16.8, 0.2), (0, -3.4, 4.65), dk, bevel=0.06)                                    # red deck on top
    for sx in (-1, 1):
        k.box((0.25, 17.2, 0.3), (sx * 3.08, -3.4, 4.7), chrome, rough=0.2, bevel=0.05)          # chrome edge trim
    for i in range(8):
        k.box((5.6, 0.15, 0.06), (0, -11.0 + i * 2.0, 4.78), "#b91c1c")                          # deck tread plates
    k.box((6.35, 16.8, 0.55), (0, -3.4, 1.9), wh, bevel=0.08)                                   # white stripe
    k.box((6.38, 16.8, 0.14), (0, -3.4, 2.25), gold, emit=0.3, bevel=0.03)                      # gold pinstripe
    k.box((6.38, 16.8, 0.14), (0, -3.4, 1.58), gold, emit=0.3, bevel=0.03)
    # ---- cab (rounded, crew windows)
    k.box((6.2, 6.4, 4.4), (0, 8.4, 3.6), red, bevel=0.6)
    k.box((6.0, 6.0, 0.5), (0, 8.4, 6.0), red, bevel=0.35)                                      # roof
    k.box((5.4, 0.25, 2.0), (0, 11.55, 4.9), glass, rough=0.05, bevel=0.15)                     # windshield
    k.box((0.12, 0.12, 2.0), (0, 11.65, 4.9), blk)                                              # centre post
    for sx in (-1, 1):
        k.box((0.2, 2.4, 1.7), (sx * 3.08, 9.8, 4.9), glass, rough=0.05, bevel=0.1)              # front door window
        k.box((0.2, 2.0, 1.7), (sx * 3.08, 6.9, 4.9), glass, rough=0.05, bevel=0.1)              # crew window
        k.box((0.1, 0.12, 3.2), (sx * 3.12, 8.45, 3.6), dk)                                      # door seam
        k.box((0.18, 0.5, 0.14), (sx * 3.15, 9.0, 3.9), chrome, rough=0.2)                       # door handle
        k.sphere(0.95, (sx * 3.14, 9.7, 2.9), gold, scale=(0.12, 0.85, 1.0), emit=0.35)          # gold shield
        k.sphere(0.72, (sx * 3.2, 9.7, 2.9), red, scale=(0.1, 0.85, 1.0))
        k.box((0.1, 0.6, 0.1), (sx * 3.25, 9.7, 3.1), gold, emit=0.4)                            # shield cross
        k.box((0.1, 0.1, 0.6), (sx * 3.25, 9.7, 3.0), gold, emit=0.4)
        k.box((0.15, 0.15, 1.3), (sx * 3.4, 11.2, 5.2), blk)                                     # mirror arm
        k.box((0.3, 0.6, 1.0), (sx * 3.75, 11.2, 5.3), blk, bevel=0.08)                          # mirror
        k.box((0.06, 0.5, 0.85), (sx * 3.92, 11.25, 5.3), "#bcd7f0", rough=0.05)
        for z in (1.2, 1.9):                                                                     # cab steps
            k.box((0.9, 1.6, 0.18), (sx * 3.0, 9.6, z), chrome, rough=0.3, bevel=0.04)
        k.box((0.12, 0.12, 2.4), (sx * 3.15, 10.9, 3.9), chrome, rough=0.2)                      # grab rail
    _ktext(k, "FIRE DEPT", (3.3, -3.0, 3.4), 0.9, gold, rot=(90, 0, 90), emit=0.4)               # lettering, both sides
    _ktext(k, "FIRE DEPT", (-3.3, -3.0, 3.4), 0.9, gold, rot=(90, 0, -90), emit=0.4)
    _ktext(k, "5", (3.25, 6.9, 3.0), 1.0, gold, rot=(90, 0, 90), emit=0.4)
    _ktext(k, "5", (-3.25, 6.9, 3.0), 1.0, gold, rot=(90, 0, -90), emit=0.4)
    # ---- front: grille, bumper, lights, bell, siren
    k.box((4.6, 0.3, 2.0), (0, 11.65, 2.7), chrome, rough=0.15, bevel=0.1)
    for i in range(7):
        k.box((4.2, 0.1, 0.12), (0, 11.82, 1.95 + i * 0.25), "#7b818c")                          # grille slats
    k.box((6.8, 0.8, 0.9), (0, 12.0, 1.4), chrome, rough=0.15, bevel=0.2)                       # bumper
    k.box((1.4, 0.2, 0.4), (0, 12.42, 1.4), wh)                                                  # plate
    _ktext(k, "5", (0, 12.54, 1.32), 0.3, "#c81e2e", rot=(90, 0, 180))
    for sx in (-1, 1):
        k.cyl(0.5, 0.25, (sx * 2.45, 11.8, 2.9), chrome, rot=(90, 0, 0), sides=18)
        k.sphere(0.4, (sx * 2.45, 11.95, 2.9), "#fff6c8", scale=(1, 0.5, 1), emit=2.0)          # headlights
        k.box((0.5, 0.15, 0.3), (sx * 2.45, 11.85, 3.6), "#ff9d2e", emit=1.5)                    # turn signals
        k.box((0.6, 0.2, 0.4), (sx * 2.6, 11.9, 4.0), "#ff2a2a", emit=2.0, bevel=0.06)           # warning lights
    k.cyl(0.5, 0.55, (-2.0, 11.9, 1.4), gold, r2=0.28, rot=(-90, 0, 0), sides=16, rough=0.2)    # brass bell
    k.cyl(0.4, 0.4, (2.0, 11.9, 1.4), chrome, r2=0.25, rot=(-90, 0, 0), sides=16, rough=0.2)    # siren
    # roof light bar
    k.box((5.2, 1.0, 0.25), (0, 9.8, 6.3), blk, bevel=0.05)
    for i, c in enumerate(("#ff2a2a", "#ffffff", "#ff2a2a", "#3b82f6", "#ff2a2a", "#ffffff", "#ff2a2a")):
        k.box((0.62, 0.85, 0.45), (-2.2 + i * 0.73, 9.8, 6.6), c, emit=2.2 if c != "#ffffff" else 1.0, bevel=0.08)
    k.cyl(0.2, 0.6, (1.6, 7.0, 6.5), chrome, sides=10)                                           # horns
    k.cyl(0.18, 1.0, (1.6, 7.0, 6.8), chrome, r2=0.38, rot=(-90, 0, 0), sides=12)
    # ---- side lockers (roll-up doors), pump panel, gear
    for sx in (-1, 1):
        for (y, w) in ((-9.6, 3.4), (-6.0, 3.4), (-2.4, 3.4)):
            k.box((0.1, w - 0.3, 2.2), (sx * 3.12, y, 3.2), chrome, rough=0.35, bevel=0.04)
            for i in range(7):
                k.box((0.13, w - 0.4, 0.06), (sx * 3.15, y, 2.25 + i * 0.3), "#aeb4bd")        # roll-up ribs
            k.box((0.18, 0.7, 0.12), (sx * 3.2, y, 2.25), blk)                                   # pull bar
        k.box((0.12, 3.2, 2.4), (sx * 3.12, 2.0, 3.3), "#cfd4db", rough=0.3, bevel=0.05)         # pump panel
        for (dy, dz) in ((-0.8, 3.9), (0.0, 3.9), (0.8, 3.9)):
            k.cyl(0.36, 0.1, (sx * 3.2, 2.0 + dy, dz), wh, rot=(0, 90, 0), sides=16)             # gauges
            k.cyl(0.4, 0.06, (sx * 3.18, 2.0 + dy, dz), chrome, rot=(0, 90, 0), sides=16)
            k.box((0.05, 0.05, 0.25), (sx * 3.27, 2.0 + dy, dz + 0.08), "#c81e2e")
        for dy in (-0.9, 0.0, 0.9):
            k.cyl(0.28, 0.4, (sx * 3.3, 2.0 + dy, 2.6), gold, rot=(0, 90, 0), sides=12, rough=0.2)  # hose outlets
        k.cyl(0.95, 1.1, (sx * 2.7, 5.2, 5.3), "#facc15", rot=(0, 90, 0), sides=20)              # hose reel
        k.cyl(1.05, 0.15, (sx * 2.15, 5.2, 5.3), chrome, rot=(0, 90, 0), sides=20)
        k.cyl(1.05, 0.15, (sx * 3.25, 5.2, 5.3), chrome, rot=(0, 90, 0), sides=20)
        for i in range(3):
            k.torus(0.6 + i * 0.12, 0.08, (sx * (2.4 + i * 0.3), 5.2, 5.3), "#f5f0e0", rot=(0, 90, 0), seg=20, ring=6)
        k.box((0.3, 12.0, 0.3), (sx * 2.9, -4.0, 5.2), chrome, rough=0.2)                         # rail
        for y in (-9.0, -5.0, -1.0):
            k.box((0.12, 0.12, 0.6), (sx * 2.9, y, 4.95), chrome, rough=0.2)
    k.box((0.12, 0.25, 1.6), (3.22, -0.2, 3.3), "#a0632e", rot=(0, 0, 0))                        # axe handle
    k.box((0.14, 0.8, 0.5), (3.24, -0.2, 4.1), "#c0c4cc", rough=0.25, bevel=0.03)                 # axe head
    k.cyl(0.3, 1.2, (-3.35, -0.2, 3.2), "#e11d48", sides=14, rough=0.3)                          # extinguisher
    k.box((0.2, 0.3, 0.2), (-3.35, -0.2, 3.9), blk)
    # ---- wheels: tyres, chrome hubs, lug nuts, mud flaps
    for (y, sx) in ((8.8, -1), (8.8, 1), (-4.0, -1), (-4.0, 1), (-7.2, -1), (-7.2, 1)):
        k.cyl(1.35, 0.95, (sx * 3.0, y, 1.35), blk, rot=(0, 90, 0), sides=24, rough=0.8)
        k.torus(1.05, 0.12, (sx * 3.5, y, 1.35), "#2f3238", rot=(0, 90, 0), seg=24, ring=6, rough=0.8)
        k.cyl(0.75, 0.2, (sx * 3.45, y, 1.35), chrome, rot=(0, 90, 0), sides=18, rough=0.15)
        k.cyl(0.3, 0.3, (sx * 3.6, y, 1.35), "#c81e2e", rot=(0, 90, 0), sides=12)
        for i in range(6):
            a = 2 * math.pi * i / 6
            k.sphere(0.08, (sx * 3.6, y + math.cos(a) * 0.5, 1.35 + math.sin(a) * 0.5), "#9ca3af")
        if sx > 0:
            k.box((6.5, 2.9, 0.25), (0, y, 2.85), dk, bevel=0.1)                                 # wheel arch lip
        if y < 0:
            k.box((0.12, 1.0, 1.3), (sx * 3.0, y - 1.7, 0.9), blk)                               # mud flap
    # ---- rear: tail lights, step, outriggers
    k.box((6.3, 0.3, 3.2), (0, -12.0, 3.0), red, bevel=0.15)
    for sx in (-1, 1):
        k.box((0.7, 0.2, 1.0), (sx * 2.5, -12.2, 3.6), "#ff2a2a", emit=1.8, bevel=0.06)
        k.box((0.7, 0.2, 0.4), (sx * 2.5, -12.2, 2.8), "#ff9d2e", emit=1.4)
        k.box((0.6, 0.6, 2.2), (sx * 4.0, -8.6, 1.1), "#facc15", bevel=0.06)                     # outrigger legs
        k.box((2.0, 0.5, 0.5), (sx * 3.4, -8.6, 2.2), "#facc15", bevel=0.06)
        k.box((1.4, 1.4, 0.2), (sx * 4.0, -8.6, 0.1), "#2b2e35")
        for i in range(4):                                                                       # chevrons
            k.box((0.5, 0.2, 0.18), (-1.8 + i * 1.2 + sx * 0.0, -12.18, 2.0 + 0.0), "#facc15" if i % 2 else red)
    k.box((5.6, 1.0, 0.25), (0, -12.4, 1.7), chrome, rough=0.3)                                  # rear step
    # ---- the turntable + truss ladder raised to the sky, with a rescue basket
    k.cyl(2.0, 0.9, (0, -7.0, 5.1), chrome, sides=24, rough=0.2)
    k.box((2.8, 2.8, 1.6), (0, -7.0, 6.2), red, bevel=0.2)
    k.box((1.2, 1.2, 1.1), (1.2, -7.6, 7.5), "#2b2e35", bevel=0.1)                               # control pedestal
    k.box((1.0, 0.1, 0.6), (1.2, -7.0, 7.9), "#7dd3fc", emit=0.6)
    # the ladder is its own group "truckladder" pivoting at the turntable: lies flat over the cab (pointing +y);
    # sets.py raises it by the prop's "ladder" keys [[t, deg], ...] (62 = up toward the sky)
    lk = proplib.Kit("truckladder")
    lk.root.parent = k.root
    lk.root.location = (0, -7.0, 7.2)
    lk.root.rotation_euler = (math.radians(k.__dict__.get("ladder_deg", 0.0)), 0, 0)
    L = 26.0
    for sx in (-1, 1):
        for off in (0.0, 0.9):                                                                   # truss: two rails per side
            lk.box((0.22, L, 0.22), (sx * 1.15, L / 2, off), "#d1d5db", bevel=0.03, rough=0.25)
        for i in range(26):
            t = (i + 0.5) / 26 * L
            lk.box((0.1, 0.1, 1.15), (sx * 1.15, t, 0.45), "#aeb4bd", rot=(35 if i % 2 else -35, 0, 0))
        for t in (4.0, 13.0, 22.0):                                                              # red section bands
            lk.box((0.3, 1.3, 0.3), (sx * 1.15, t, 0.45), red)
    for i in range(30):                                                                          # rungs
        lk.box((2.3, 0.16, 0.16), (0, (i + 0.5) / 30 * L, 0.0), "#f1f3f6", rough=0.3)
    lk.box((1.6, 1.6, 0.9), (0, 0.4, -0.3), "#2b2e35", bevel=0.1)                                # hinge block
    lk.cyl(0.35, 2.6, (0, 0.2, -0.1), chrome, rot=(0, 90, 0), sides=12)                          # hinge pin
    lk.box((3.2, 2.2, 0.25), (0, L + 0.6, -0.4), chrome, rough=0.25)                             # rescue basket
    for sx in (-1, 1):
        lk.box((0.12, 2.2, 1.4), (sx * 1.6, L + 0.6, 0.3), "#facc15")
    lk.box((3.2, 0.12, 1.4), (0, L + 1.7, 0.3), "#facc15")
    lk.box((3.3, 2.3, 0.15), (0, L + 0.6, 1.05), "#facc15")
    lk.sphere(0.3, (1.4, L + 1.7, 1.2), "#ff2a2a", emit=2.5)
    lk.cyl(0.25, 0.8, (-1.0, L + 1.7, 0.9), chrome, rot=(-60, 0, 0), sides=10)                   # water cannon

def lu(k, what):
    """LOOK UP story props (base z 0, front +y):
    ladder        a wooden ladder standing up (12 tall), paint drips, a rag on a rung
    truck         the fire ladder truck: red cab, chrome, lights, hoses, the ladder raised to the sky (~24 long)
    balloon       Dex's red balloon on a long string with a bow (string end at z 0)
    puddle        a puddle with the Cloud's face reflected in it, seen from above (r ~3.2)
    puddle_swerve the same puddle, the reflected Cloud turning away (scared face, tilted)
    hat:<n>       one flying hat (n picks the colours; 0-7)
    """
    import random
    what, _, arg = what.partition(":")
    if what == "ladder":
        for sx in (-1, 1):
            k.box((0.35, 0.35, 12.0), (sx * 1.1, 0, 6.0), "#c8873f", bevel=0.06)
        for i in range(10):
            k.box((2.2, 0.28, 0.28), (0, 0, 0.9 + i * 1.18), "#b47534", bevel=0.05)
        for (x, z) in ((-1.1, 7.4), (1.1, 3.9), (0.4, 5.1)):
            k.box((0.12, 0.38, 0.5), (x, 0.0, z), "#ffffff", bevel=0.04)                      # paint drips
        k.box((0.8, 0.12, 0.9), (0.6, 0.18, 4.4), "#ef4444", rot=(0, 10, 0), bevel=0.05)       # a rag
        for sx in (-1, 1):
            k.box((0.5, 0.5, 0.3), (sx * 1.1, 0, 0.15), "#2a2d34", bevel=0.08)                 # rubber feet
    elif what == "truck":
        _fire_truck(k)
    elif what == "balloon":
        import math as _m
        for i in range(14):                                                                     # wavy string
            z = 0.4 + i * 0.6
            k.box((0.05, 0.05, 0.62), (0.18 * _m.sin(i * 0.9), 0, z), "#f8fafc", bevel=0.0)
        k.sphere(1.25, (0, 0, 10.2), "#ef2b3b", scale=(1, 1, 1.18), rough=0.18, emit=0.15)
        k.sphere(0.32, (-0.45, 0.9, 10.8), "#ffffff", scale=(0.6, 0.4, 1.0), emit=0.8)          # shine
        k.cyl(0.18, 0.35, (0, 0, 8.75), "#c81e2e", r2=0.05, sides=10)                           # knot
        for sx in (-1, 1):
            k.box((0.5, 0.12, 0.25), (sx * 0.28, 0, 8.55), "#ef2b3b", rot=(0, sx * 30, 0), bevel=0.04)
    elif what in ("puddle", "puddle_swerve"):
        k.cyl(3.4, 0.05, (0, 0, 0.21), "#7fd8ff", sides=36, rough=0.1, emit=0.2)               # rim
        k.cyl(3.15, 0.06, (0, 0, 0.24), "#4cc0ff", sides=36, rough=0.02, emit=0.35)             # the sky in it
        rr = random.Random(5)
        for t in range(5):                                                                     # ripples
            k.torus(1.0 + t * 0.55, 0.035, (0.0, 0.0, 0.28), "#c6f1ff", seg=36, ring=6, emit=0.6)
        # the reflected Cloud: a mini cloud face lying flat under the water line, seen from above
        sw = what == "puddle_swerve"
        pk = proplib.Kit("bug_puddlecloud")
        cloud(pk, pose="scared" if sw else "idle")
        pk.root.parent = k.root
        pk.root.scale = (0.17, 0.17, 0.17)
        pk.root.location = (0.6 if sw else 0.0, 0.9, 0.3)
        pk.root.rotation_euler = (math.radians(90), 0, math.radians(35 if sw else 0))           # face up out of the water
        for t in range(6):                                                                     # pebbles and a leaf
            a = rr.uniform(0, 2 * math.pi)
            k.sphere(0.25, (math.cos(a) * 3.5, math.sin(a) * 3.5, 0.25), "#8b8f97", scale=(1.3, 1, 0.5))
        k.box((0.7, 0.4, 0.04), (-2.2, -1.4, 0.3), "#f2a33a", rot=(0, 0, 30), bevel=0.02)
    elif what == "hat":
        pal = (("#ffd21f", "#ff3b3b"), ("#ff7ab8", "#7c3aed"), ("#38bdf8", "#facc15"), ("#4ade80", "#ef4444"),
               ("#fb923c", "#2563eb"), ("#a78bfa", "#fde047"), ("#f472b6", "#22c55e"), ("#facc15", "#0ea5e9"))
        hc, bc = pal[int(arg or 0) % len(pal)]
        k.cyl(1.9, 0.12, (0, 0, 0.06), hc, sides=32, emit=0.1)
        k.cyl(0.8, 0.75, (0, 0, 0.5), hc, r2=0.72, sides=24, emit=0.1)
        k.cyl(0.82, 0.2, (0, 0, 0.22), bc, sides=24)
        k.sphere(0.2, (0.6, 0.55, 0.3), "#ffffff", emit=0.2)
    else:
        raise ValueError("unknown LOOK UP prop %r" % what)


# ------------------------------------------------------------------ DON'T LAUGH: the Grinner (a giant glass jar)

def _glass_mat(name, tint="#bfefff", alpha=0.07, edge=0.7):
    """Clear glass that still reads in a cartoon: almost see-through in the middle, bright tinted edges."""
    import bpy
    import sets as SS
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = tuple(SS.hexcol(tint)[:3]) + (1.0,)
    gl = nt.nodes.new("ShaderNodeBsdfPrincipled")
    gl.inputs["Base Color"].default_value = tuple(SS.hexcol(tint)[:3]) + (1.0,)
    gl.inputs["Roughness"].default_value = 0.05
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = tuple(SS.hexcol(tint)[:3]) + (1.0,)
    em.inputs["Strength"].default_value = 0.45
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(gl.outputs[0], add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    mp = nt.nodes.new("ShaderNodeMath")                       # edge factor -> mix (alpha in the middle, edge at rims)
    mp.operation = "MULTIPLY_ADD"
    mp.inputs[1].default_value = edge - alpha
    mp.inputs[2].default_value = alpha
    nt.links.new(lw.outputs["Facing"], mp.inputs[0])
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mp.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(add.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        m.blend_method = "BLEND"
    try:
        m.use_backface_culling = False
    except Exception:
        pass
    m["no_haze"] = True
    return m


JAR_R, JAR_H = 5.0, 12.0
JAR_PEOPLE = (("#f5c79a", "#3b82f6", "#1f2937", "#5a3a22"), ("#8d5a3a", "#ef4444", "#334155", "#1c1c1c"),
              ("#ffd8b0", "#22c55e", "#0f766e", "#c8a050"), ("#c68a5a", "#a855f7", "#475569", "#2a1a10"),
              ("#f1c27d", "#f97316", "#1e3a8a", "#e8e0d0"), ("#ffe0bd", "#ec4899", "#374151", "#7a4a2a"),
              ("#a86b45", "#eab308", "#14532d", "#111111"), ("#ffd1a8", "#06b6d4", "#3f3f46", "#a0522d"),
              ("#e0ac69", "#f43f5e", "#1f2937", "#3a2a1a"))


def _jar_person(k, x, y, z, i, s=1.0, tilt=(0, 0, 0)):
    """A small sleeping blocky person floating inside the jar (about 2 tall at scale 1)."""
    import random
    skin, shirt, pants, hair = JAR_PEOPLE[i % len(JAR_PEOPLE)]
    before = set(k.root.children)
    k.box((0.8 * s, 0.42 * s, 0.82 * s), (0, 0, 0), shirt, bevel=0.06 * s)
    for sx in (-1, 1):
        k.box((0.38 * s, 0.4 * s, 0.8 * s), (sx * 0.2 * s, 0, -0.8 * s), pants, bevel=0.05 * s,
              rot=(sx * 8, 0, 0))
        k.box((0.36 * s, 0.38 * s, 0.78 * s), (sx * 0.6 * s, 0, 0.18 * s), skin, bevel=0.05 * s,
              rot=(0, -sx * 35, 0))
    _sleepy_head(k, 0, 0, 0.82 * s, skin, s=0.68 * s, hair=hair)
    piv = __import__("bpy").data.objects.new("jar_person%d" % i, None)
    __import__("bpy").context.scene.collection.objects.link(piv)
    piv.parent = k.root
    for ob in list(k.root.children):
        if ob not in before and ob is not piv:
            ob.parent = piv
    piv.location = (x, y, z)
    piv.rotation_euler = tuple(math.radians(a) for a in tilt)
    return piv


def _jar_paint(k, pose):
    """The painted face on the glass (front +y): wide staring eyes and a huge painted grin."""
    R = JAR_R + 0.06
    ink, white, red, gum = "#1b1640", "#fffdf4", "#e11d48", "#7f1d1d"

    def at(deg, z, d=0.0):
        a = math.radians(deg)
        return (R * math.sin(a) + d * math.sin(a), R * math.cos(a) + d * math.cos(a), z)

    wide = 1.18 if pose == "swell" else 1.0
    EZ = 12.7                                                            # eyes up by the shoulder, small and staring
    for sx in (-1, 1):
        for t in range(5):
            a = sx * 21 * wide + (t - 2) * 3.0
            hz = 0.95 * math.cos((t - 2) / 2.6 * math.pi / 2) + 0.08
            k.box((0.56, 0.06, 2 * hz), at(a, EZ), white, rot=(0, 0, -a), bevel=0.0, emit=0.25)
            k.box((0.56, 0.05, 0.14), at(a, EZ + hz + 0.05, 0.02), ink, rot=(0, 0, -a), bevel=0.0)
            k.box((0.56, 0.05, 0.14), at(a, EZ - hz - 0.05, 0.02), ink, rot=(0, 0, -a), bevel=0.0)
        k.sphere(0.24, at(sx * 20 * wide, EZ - 0.05, 0.05), ink, scale=(1.0, 0.2, 1.0))
        k.sphere(0.08, at(sx * 20 * wide + 1.0, EZ + 0.15, 0.12), "#ffffff", emit=0.8)
        for t in range(4):                                               # painted brows, arched
            a = sx * (15 + t * 3.4) * wide
            k.box((0.66, 0.05, 0.22), at(a, EZ + 1.45 + 0.25 * math.sin(t / 3 * math.pi), 0.02), ink, rot=(0, 0, -a),
                  bevel=0.0)
    # the grin: a wide crescent low on the jar, dark mouth, a band of teeth, red lips, dimples
    n = 25
    for t in range(n):
        u = (t - (n - 1) / 2) / ((n - 1) / 2)
        a = u * 48 * wide
        top = 4.7 - 0.8 * u * u
        bot = top - 1.9 * (1 - u * u) - 0.2
        mid = (top + bot) / 2
        k.box((0.78, 0.06, max(0.18, top - bot)), at(a, mid), gum, rot=(0, 0, -a), bevel=0.0)
        if abs(u) < 0.9:
            k.box((0.74, 0.05, 0.6), at(a, top - 0.32, 0.02), white, rot=(0, 0, -a), bevel=0.0, emit=0.2)
            k.box((0.06, 0.05, 0.6), at(a + 1.9, top - 0.32, 0.04), "#9ca3af", rot=(0, 0, -a), bevel=0.0)
        k.box((0.8, 0.05, 0.2), at(a, top + 0.07, 0.03), red, rot=(0, 0, -a), bevel=0.0)
        k.box((0.8, 0.05, 0.22), at(a, bot - 0.08, 0.03), red, rot=(0, 0, -a), bevel=0.0)
        if abs(u) < 0.45:
            k.box((0.74, 0.05, 0.4), at(a, bot + 0.26, 0.02), "#fb7185", rot=(0, 0, -a), bevel=0.0)     # tongue
    for sx in (-1, 1):
        k.sphere(0.26, at(sx * 50 * wide, 4.1, 0.03), red, scale=(1.0, 0.2, 1.0))
        k.sphere(0.6, at(sx * 34 * wide, 11.3, 0.01), "#fda4af", scale=(1.2, 0.12, 0.6), emit=0.15)    # cheeks
    for (a, z) in ((-8, 14.0), (12, 14.2), (32, 13.6)):                  # little painted sparkles
        k.box((0.5, 0.05, 0.11), at(a, z, 0.03), "#facc15", rot=(0, 0, -a), bevel=0.0, emit=0.6)
        k.box((0.11, 0.05, 0.5), at(a, z, 0.03), "#facc15", rot=(0, 0, -a), bevel=0.0, emit=0.6)


def jar(k, pose="idle"):
    """The Grinner (DON'T LAUGH): a giant floating glass jar with a painted grin, full of sleeping people and
    glowing laughs. ~10 wide, ~17 tall at scale 1 (use scale 2.4-3), base at z 0, painted face toward +y.
    Poses: idle | open (lid flipped back) | scoop (tilted forward, lid open) | swell (bulging, cracking) |
    pop (burst: shards + confetti, no jar) | hiccup (lid popped off, people tumbling out)."""
    import random
    import bpy
    rr = random.Random(21)
    glass = _glass_mat("jar_glass")
    R, H = JAR_R, JAR_H
    before = set(k.root.children)
    if pose == "pop":
        for t in range(46):                                              # glass shards flying out
            a = rr.uniform(0, 2 * math.pi)
            z = rr.uniform(1, 16)
            d = rr.uniform(5.5, 11)
            sh = k.box((rr.uniform(0.6, 1.6), 0.08, rr.uniform(0.8, 2.2)), (math.cos(a) * d, math.sin(a) * d, z),
                       "#cdf3ff", rot=(rr.uniform(-60, 60), rr.uniform(-60, 60), math.degrees(a)), bevel=0.0)
            sh.data.materials[0] = glass
        for t in range(160):                                             # confetti burst
            a = rr.uniform(0, 2 * math.pi)
            e = rr.uniform(-0.4, 1.0)
            d = rr.uniform(3, 15)
            k.box((0.35, 0.05, 0.25), (math.cos(a) * d, math.sin(a) * d, 8 + e * d),
                  rr.choice(("#ff3b4e", "#ffd21f", "#3aa0ff", "#36c25a", "#b45cff", "#ff8a1f", "#ffffff")),
                  rot=(rr.uniform(0, 180), rr.uniform(0, 180), rr.uniform(0, 180)), bevel=0.0, emit=0.4)
        fl = k.sphere(6.0, (0, 0, 8), "#fff6c8", rough=1.0, emit=3.0)    # the flash
        fl.data.materials[0] = S_emit("jar_flash", "#fff3c0", 3.0, 0.35)
        for t in range(14):                                              # golden laughs set free
            a = rr.uniform(0, 2 * math.pi)
            k.sphere(rr.uniform(0.3, 0.6), (math.cos(a) * rr.uniform(4, 12), math.sin(a) * rr.uniform(4, 12),
                                            rr.uniform(4, 20)), "#ffe066", emit=3.0)
        return
    sw = pose == "swell"
    body_sc = (1.28, 1.28, 1.06) if sw else (1.0, 1.0, 1.0)
    # glass body: a rounded cylinder (thick base, rounded shoulders, a neck with screw threads)
    b = k.cyl(R, H, (0, 0, 1.2 + H / 2), "#cdf3ff", sides=48, rough=0.05, bevel=0.0)
    b.data.materials[0] = glass
    b.scale = body_sc
    for (z, r, sq) in ((1.2, R, 0.35), (1.2 + H, R, 0.42)):
        e = k.sphere(r, (0, 0, z), "#cdf3ff", scale=(body_sc[0], body_sc[1], sq), rough=0.05)
        e.data.materials[0] = glass
    nk = k.cyl(R * 0.82, 1.6, (0, 0, H + 2.7), "#cdf3ff", sides=40, rough=0.05, bevel=0.0)
    nk.data.materials[0] = glass
    for t in range(3):                                                   # screw threads
        th = k.torus(R * 0.83, 0.1, (0, 0, H + 2.2 + t * 0.45), "#e6fbff", rot=(0, 0, 0), seg=40, ring=6)
        th.data.materials[0] = glass
    base = k.cyl(R * 0.98, 0.9, (0, 0, 0.75), "#a8e4f5", sides=48, rough=0.05, bevel=0.0)
    base.data.materials[0] = _glass_mat("jar_glass_thick", "#9fdcf0", 0.35, 0.85)
    base.scale = body_sc
    for t in range(2):                                                   # shine streaks on the glass
        a = math.radians(-44 + t * 7)
        st = k.box((0.16 if t % 2 else 0.34, 0.04, H * (0.7 - 0.2 * t)),
                   (R * 1.01 * math.sin(a) * body_sc[0], R * 1.01 * math.cos(a) * body_sc[1], 1.2 + H * 0.52),
                   "#ffffff", rot=(0, 0, -math.degrees(a)), bevel=0.0, emit=1.6)
        st.data.materials[0] = S_emit("jar_shine", "#ffffff", 1.2, 0.35)
    # the lid: chunky purple-and-gold screw lid with ridges and a knob
    lid_parts = []
    lz = H + 3.5
    lid_parts.append(k.cyl(R * 0.95, 1.5, (0, 0, lz + 0.75), "#7c3aed", sides=48, rough=0.35, bevel=0.12))
    for t in range(24):
        a = 2 * math.pi * t / 24
        lid_parts.append(k.box((0.3, 0.25, 1.3), (R * 0.96 * math.cos(a), R * 0.96 * math.sin(a), lz + 0.75), "#a78bfa",
                               rot=(0, 0, math.degrees(a)), bevel=0.05))
    lid_parts.append(k.cyl(R * 0.88, 0.35, (0, 0, lz + 1.6), "#facc15", sides=48, rough=0.3, bevel=0.05))
    lid_parts.append(k.cyl(1.2, 0.9, (0, 0, lz + 2.1), "#facc15", sides=24, rough=0.3, bevel=0.1))
    lid_parts.append(k.sphere(0.9, (0, 0, lz + 2.9), "#fde047", rough=0.25, emit=0.2))
    for t in range(6):                                                   # star rivets on the lid top
        a = 2 * math.pi * t / 6
        lid_parts.append(k.sphere(0.32, (R * 0.6 * math.cos(a), R * 0.6 * math.sin(a), lz + 1.85), "#fde047", emit=0.3))
    if pose in ("open", "scoop"):                                        # hinged at the back, flipped up
        hinge = bpy.data.objects.new("jar_lid_hinge", None)
        bpy.context.scene.collection.objects.link(hinge)
        hinge.parent = k.root
        hinge.location = (0, -R * 0.95, lz)
        for ob in lid_parts:
            ob.parent = hinge
            ob.location = (ob.location[0], ob.location[1] + R * 0.95, ob.location[2] - lz)
        hinge.rotation_euler = (math.radians(-115), 0, 0)
    elif pose == "hiccup":                                               # popped right off, tumbling
        hinge = bpy.data.objects.new("jar_lid_pop", None)
        bpy.context.scene.collection.objects.link(hinge)
        hinge.parent = k.root
        hinge.location = (1.5, 0, lz + 6.5)
        for ob in lid_parts:
            ob.parent = hinge
            ob.location = (ob.location[0], ob.location[1], ob.location[2] - lz)
        hinge.rotation_euler = (math.radians(25), math.radians(-30), 0)
    _jar_paint(k, pose)
    if sw:                                                               # stretched paint + cracks
        for ob in list(k.root.children):
            if ob.name.startswith(k.name + "_part") and ob not in (b, nk, base) and ob.location[2] < H + 2:
                pass
        for t in range(9):
            a = math.radians(rr.uniform(-70, 70))
            z = rr.uniform(3, 12)
            x0, y0 = R * 1.3 * math.sin(a), R * 1.3 * math.cos(a)
            for j in range(4):
                k.box((0.12, 0.06, 1.1), (x0 + j * 0.25 * math.cos(a), y0 - j * 0.25 * math.sin(a), z + j * 0.9),
                      "#ffffff", rot=(0, rr.uniform(-40, 40), -math.degrees(a)), bevel=0.0, emit=1.5)
        for ob in list(k.root.children):
            if ob in before:
                continue
            if "jar_" not in ob.name and ob.location[2] < H + 2.5 and ob.location[2] > 0.5:
                d = math.hypot(ob.location[0], ob.location[1])
                if d > R * 0.9:                                          # push the painted face out with the bulge
                    f = 1.27
                    ob.location = (ob.location[0] * f, ob.location[1] * f, ob.location[2])
    # inside: sleeping people floating, golden laughs swirling
    people = []                                                          # packed with sleeping people
    for i in range(24):
        a = rr.uniform(0, 2 * math.pi) if i % 3 else rr.uniform(-0.9, 0.9) + math.pi / 2     # a third near the front
        r = rr.uniform(1.6, R * 0.8)
        people.append((math.cos(a) * r, math.sin(a) * r, 2.6 + (i * 0.43) % 10.2,
                       (rr.uniform(-25, 25), rr.uniform(-25, 25), rr.uniform(0, 360))))
    if pose == "hiccup":
        people = people[6:]
    for i, (x, y, z, tl) in enumerate(people):
        _jar_person(k, x * body_sc[0], y * body_sc[1], z, i, s=1.0, tilt=tl)
    for t in range(40):                                                  # the kept laughs: glowing gold motes
        a = rr.uniform(0, 2 * math.pi)
        r = rr.uniform(0.5, R * 0.85)
        k.sphere(rr.uniform(0.1, 0.28), (math.cos(a) * r * body_sc[0], math.sin(a) * r * body_sc[1], rr.uniform(2, H)),
                 rr.choice(("#ffe066", "#fff3b0", "#ffd21f")), emit=3.5)
    for t in range(5):                                                   # swirls of laugh light
        z = 2.5 + t * 2.2
        sw_ = k.torus(R * rr.uniform(0.5, 0.8), 0.07, (0, 0, z), "#ffe580", rot=(rr.uniform(-15, 15), rr.uniform(-15, 15), 0),
                      seg=40, ring=6, emit=2.5)
        sw_.data.materials[0] = S_emit("jar_swirl", "#ffe580", 2.2, 0.5)
    if pose == "hiccup":                                                 # people tumbling out of the top + a HIC burst
        for i, (x, z, tl) in enumerate(((-3.0, 20.5, (40, 20, 30)), (2.5, 22.0, (-30, -20, 100)),
                                       (0.0, 24.5, (70, 10, -40)))):
            _jar_person(k, x, 0.5, z, i, s=1.0, tilt=tl)
        for t in range(12):
            a = 2 * math.pi * t / 12
            k.box((0.25, 0.25, 1.6), (math.cos(a) * 7.0, 0.5, H + 5 + math.sin(a) * 4.0), "#ffffff",
                  rot=(0, -math.degrees(a) + 90, 0), bevel=0.05, emit=1.5)
    if pose == "scoop":                                                  # tip the whole jar forward, mouth first
        piv = bpy.data.objects.new("jar_tilt", None)
        bpy.context.scene.collection.objects.link(piv)
        piv.parent = k.root
        piv.location = (0, 0, H / 2)
        for ob in list(k.root.children):
            if ob is piv or ob in before:
                continue
            ob.parent = piv
            ob.location = (ob.location[0], ob.location[1], ob.location[2] - H / 2)
        piv.rotation_euler = (math.radians(52), 0, 0)
    # a soft glow from the laughs inside so the jar reads at night
    L = bpy.data.lights.new("jar_glow", "POINT")
    L.energy = 900.0
    L.color = (1.0, 0.86, 0.45)
    L.shadow_soft_size = 3.0
    L.use_shadow = False
    lo = bpy.data.objects.new("jar_glow", L)
    bpy.context.scene.collection.objects.link(lo)
    lo.parent = k.root
    lo.location = (0, 0, H * 0.6)


def dl(k, what):
    """DON'T LAUGH story props (base z 0, front +y):
    recorder   Max's old cassette tape recorder (handle, speaker grille, tape window with reels, red PLAY light)
    ball       the juggling ball with the silly face Max drew (r 0.45)
    ballN      plain juggling balls (N = 0..2: red, blue, yellow)
    shoes      Max's red sneakers left on the ground
    balloon    one red balloon on a short string (Grandma's, held high; the knot at z 0)
    pop        a balloon bursting: rubber scraps + a white flash star
    confetti   a cloud of confetti and streamers (~14 wide, falls with z_keys)
    planks     a pile of torn-off boards
    laughs     glowing gold motes drifting up (a laugh being swallowed)
    """
    import random
    rr = random.Random(3)
    what, _, arg = what.partition(":")
    if what == "recorder":
        k.box((2.4, 1.0, 1.5), (0, 0, 0.75), "#3a3f4a", bevel=0.12, rough=0.4)
        k.box((2.42, 0.6, 0.18), (0, 0.25, 1.42), "#9aa3b2", bevel=0.05)
        for t in range(5):                                               # keys on top
            k.box((0.32, 0.4, 0.2), (-0.8 + t * 0.4, -0.15, 1.6), ("#d1d5db", "#ef4444", "#d1d5db", "#d1d5db", "#d1d5db")[t],
                  bevel=0.04)
        k.cyl(0.42, 0.06, (-0.6, 0.52, 0.78), "#1f2937", rot=(90, 0, 0), sides=20)   # speaker
        for t in range(4):
            k.box((0.7, 0.05, 0.04), (-0.6, 0.56, 0.6 + t * 0.12), "#9aa3b2", bevel=0.0)
        k.box((1.0, 0.06, 0.62), (0.55, 0.52, 0.85), "#1e293b", bevel=0.03)          # tape window
        for sx in (-1, 1):
            k.cyl(0.18, 0.04, (0.55 + sx * 0.26, 0.56, 0.86), "#fbbf24", rot=(90, 0, 0), sides=12)
            k.cyl(0.07, 0.05, (0.55 + sx * 0.26, 0.58, 0.86), "#ffffff", rot=(90, 0, 0), sides=8)
        k.box((0.6, 0.05, 0.12), (0.55, 0.57, 1.06), "#f8fafc", bevel=0.0)
        k.sphere(0.08, (1.0, 0.52, 1.25), "#ff2a2a", emit=3.0)                      # red PLAY light
        for sx in (-1, 1):
            k.box((0.15, 0.15, 0.6), (sx * 0.9, 0, 1.75), "#9aa3b2", bevel=0.04)    # handle
        k.box((1.95, 0.15, 0.15), (0, 0, 2.05), "#9aa3b2", bevel=0.05)
        k.box((1.0, 0.05, 0.3), (-0.55, 0.53, 1.25), "#facc15", bevel=0.0)          # a strip of tape: "MAX"
        _ktext(k, "MAX", (-0.55, 0.57, 1.25), 0.2, "#1b1640", rot=(90, 0, 180))
    elif what == "ball":                                                 # the silly face
        k.sphere(0.45, (0, 0, 0.45), "#ffffff", rough=0.6, emit=0.1)
        for t in range(10):                                              # stitched seam like Max drew
            a = math.radians(-80 + t * 18)
            k.box((0.05, 0.03, 0.12), (0.44 * math.cos(a) * 0.98, 0.44 * math.sin(a) * 0.2, 0.45 + 0.44 * math.sin(a) * 0.9),
                  "#ef4444", bevel=0.0)
        for sx in (-1, 1):                                               # crossed googly eyes
            k.sphere(0.12, (sx * 0.15, 0.4, 0.58), "#ffffff", scale=(1, 0.4, 1))
            k.sphere(0.055, (sx * 0.15 - sx * 0.04, 0.45, 0.57), "#111111", scale=(1, 0.4, 1))
        k.box((0.36, 0.04, 0.05), (0, 0.44, 0.38), "#111111", rot=(0, 8, 0), bevel=0.0)   # grin
        k.sphere(0.09, (0.07, 0.43, 0.31), "#fb7185", scale=(1, 0.4, 1.3))                # tongue out
    elif what.startswith("ball") and what[4:].isdigit():
        col = ("#ef4444", "#3b82f6", "#facc15")[int(what[4:]) % 3]
        k.sphere(0.42, (0, 0, 0.42), col, rough=0.5, emit=0.1)
        k.torus(0.42, 0.04, (0, 0, 0.42), "#ffffff", rot=(90, 0, 30), seg=24, ring=6)
    elif what == "shoes":
        for sx, yaw in ((-0.7, 12), (0.75, -25)):
            k.box((0.9, 1.9, 0.6), (sx, 0, 0.3), "#ef4444", rot=(0, 0, yaw), bevel=0.2)
            k.box((0.95, 1.95, 0.18), (sx, 0, 0.09), "#f8fafc", rot=(0, 0, yaw), bevel=0.06)
            k.box((0.6, 0.6, 0.1), (sx, -0.3, 0.62), "#1f2937", rot=(0, 0, yaw), bevel=0.04)
            for t in range(3):
                k.box((0.6, 0.06, 0.05), (sx, 0.15 + t * 0.22, 0.62), "#ffffff", rot=(0, 0, yaw), bevel=0.0)
    elif what == "balloon":
        k.sphere(0.9, (0, 0, 2.0), "#ff3b4e", scale=(1, 1, 1.2), rough=0.2, emit=0.12)
        k.sphere(0.2, (-0.3, 0.6, 2.5), "#ffffff", scale=(0.6, 0.4, 1.0), emit=0.8)
        k.cyl(0.12, 0.25, (0, 0, 0.82), "#c81e2e", r2=0.04, sides=10)
        k.box((0.04, 0.04, 0.8), (0, 0, 0.4), "#f8fafc", bevel=0.0)
    elif what == "pop":
        for t in range(9):
            a = 2 * math.pi * t / 9
            k.box((0.4, 0.08, 0.25), (math.cos(a) * 1.4, math.sin(a) * 0.3, 2.0 + math.sin(a) * 1.2), "#ff3b4e",
                  rot=(0, math.degrees(a), 0), bevel=0.02)
        for t in range(8):
            a = 2 * math.pi * t / 8
            k.box((0.18, 0.06, 1.2), (math.cos(a) * 0.9, 0.2, 2.0 + math.sin(a) * 0.9), "#ffffff",
                  rot=(0, -math.degrees(a) + 90, 0), bevel=0.0, emit=2.0)
        fl = k.sphere(0.9, (0, 0.1, 2.0), "#ffffff", emit=4.0)
        fl.data.materials[0] = S_emit("pop_flash", "#fffbe0", 4.0, 0.6)
    elif what == "confetti":
        for t in range(260):
            k.box((0.32, 0.04, 0.22), (rr.uniform(-7, 7), rr.uniform(-7, 7), rr.uniform(0, 10)),
                  rr.choice(("#ff3b4e", "#ffd21f", "#3aa0ff", "#36c25a", "#b45cff", "#ff8a1f", "#ffffff")),
                  rot=(rr.uniform(0, 180), rr.uniform(0, 180), rr.uniform(0, 180)), bevel=0.0, emit=0.4)
        for t in range(10):                                              # curly streamers
            x, y, z = rr.uniform(-6, 6), rr.uniform(-6, 6), rr.uniform(2, 9)
            col = rr.choice(("#ff3b4e", "#ffd21f", "#3aa0ff", "#b45cff"))
            for j in range(8):
                k.box((0.12, 0.04, 0.4), (x + 0.3 * math.sin(j), y, z - j * 0.35), col, rot=(0, 30 * math.cos(j), 0),
                      bevel=0.0, emit=0.4)
    elif what == "planks":
        for t in range(6):
            k.box((5.0, 0.9, 0.25), (rr.uniform(-0.6, 0.6), rr.uniform(-0.5, 0.5), 0.15 + t * 0.26), "#9a7550",
                  rot=(0, 0, rr.uniform(-30, 30)), bevel=0.04, rough=0.9)
        for t in range(5):
            k.box((0.12, 0.12, 0.3), (rr.uniform(-2, 2), rr.uniform(-0.4, 0.4), 1.7), "#4b5563", bevel=0.0)
    elif what == "laughs":
        for t in range(30):
            a = rr.uniform(0, 2 * math.pi)
            r = rr.uniform(0.2, 1.4)
            k.sphere(rr.uniform(0.08, 0.2), (math.cos(a) * r, math.sin(a) * r, rr.uniform(0, 8)),
                     rr.choice(("#ffe066", "#fff3b0")), emit=3.5)
    else:
        raise ValueError("unknown DON'T LAUGH prop %r" % what)


def S_emit(name, color, strength, alpha):
    import sets
    return sets.emit_mat(name, color, strength, alpha)


def build(style_spec, loc=(0, 0, 0), yaw=0.0, scale=1.0):
    style, _, arg = str(style_spec).partition(":")
    k = proplib.Kit("bug_" + style)
    if style == "beetle":
        beetle(k, cap=arg or None)
    elif style == "ladybug":
        ladybug(k, sash=(arg == "sash"))
    elif style == "firefly":
        firefly(k)
    elif style == "cootie":
        cootie(k)
    elif style == "queen":
        queen(k)
    elif style == "dog":
        dog(k)
    elif style == "cat":                             # "cat", "cat:ice"
        cat(k, ice=(arg == "ice"))
    elif style == "gatekeeper":                      # "gatekeeper", "gatekeeper:reach", "gatekeeper:wide:red"
        opts = arg.split(":") if arg else []
        gatekeeper(k, pose=next((o for o in opts if o in ("down", "reach", "wide")), "down"), red="red" in opts)
    elif style == "hush":                            # "hush", "hush:reach", "hush:wide", "hush:hunch"
        hush(k, pose=arg or "down")
    elif style == "listener":                        # "listener", "listener:rear", "listener:low", ":closed"
        opts = arg.split(":") if arg else []
        listener(k, pose=next((o for o in opts if o in ("crawl", "rear", "low")), "crawl"),
                 head_open="closed" not in opts)
    elif style == "bt":                              # BEDTIME story props: "bt:hand", "bt:lump", ...
        bt(k, arg)
    elif style == "lu":                              # LOOK UP props: "lu:ladder", "lu:truck", "lu:hat:3", ...
        lu(k, arg)
    elif style == "jar":                             # DON'T LAUGH: "jar", "jar:open|scoop|swell|pop|hiccup"
        jar(k, pose=arg or "idle")
    elif style == "dl":                              # DON'T LAUGH props: "dl:recorder", "dl:ball", ...
        dl(k, arg)
    elif style == "pk":                              # DON'T PEEK: "pk:watcher[:pose]", "pk:ptree:scarf", ...
        import creatures_peek
        creatures_peek.pk(k, arg)
    elif style == "nc":                              # NO COUNTDOWN: "nc:moon:crack", "nc:skyeye", "nc:door:open", ...
        import creatures_nc
        creatures_nc.nc(k, arg)
    elif style == "sus":                             # EVERYONE IS A SUSPECT: "sus:photo:me", "sus:locker:open", ...
        import creatures_sus
        creatures_sus.sus(k, arg)
    elif style == "cloud":                           # LOOK UP: "cloud", "cloud:slurp|scared|sneeze|hat"
        cloud(k, pose=arg or "idle")
    elif style == "babysitter":                      # "babysitter", "babysitter:reach", "babysitter:bag"
        babysitter(k, arms=arg or "carry")
    else:
        raise ValueError("unknown creature style %r" % style_spec)
    k.root.location = loc
    k.root.rotation_euler = (0, 0, math.radians(yaw))
    k.root.scale = (scale, scale, scale)
    if style == "babysitter":                         # a soft warm glow on her face so she reads at night
        import bpy
        L = bpy.data.lights.new("sitter_facelight", "POINT")
        L.energy = 260.0 * scale * scale
        L.color = (1.0, 0.86, 0.7)
        L.shadow_soft_size = 1.5 * scale
        L.use_shadow = False
        ob = bpy.data.objects.new("sitter_facelight", L)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = k.root
        ob.location = (0.0, 3.2, 7.4)                 # in her own (unscaled) space: in front of the face
    return k.root


def is_bug(style_spec):
    return str(style_spec).partition(":")[0] in STYLES
