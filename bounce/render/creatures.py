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

Wing pivots are empties named "bugwing_L/R"; sets.prop() keyframes their flap along the prop's path.
Used through the turkey/creature system: plan beat "turkeys": [{"id": "q", "style": "queen", "scale": 4, ...}].
"""
import math

import proplib

STYLES = ("beetle", "ladybug", "firefly", "cootie", "queen", "dog", "gatekeeper", "cat", "hush")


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
    Very tall and thin (about 14.5 studs at scale 1 with its hat; scale 2 = 29, the maze walls are 36). A cracked
    porcelain mask with two deep, uneven eye holes (a cold light deep inside each), a stitched grin that runs up its
    cheeks, stringy black hair, a crushed top hat; a filthy, patched striped suit that is too short for it; doll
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
    for i, (x, h) in enumerate(((-0.75, 1.3), (-0.38, 0.8), (0.0, 1.5), (0.4, 0.9), (0.75, 1.6))):
        up.append(k.box((0.38, 0.9, h), (x, -0.12, 6.0 - h / 2 + 0.05), suit2, rot=(0, (i - 2) * 7, 0),
                        rough=0.9, bevel=0.03))                                                # torn coat tails
    for (cx, cz, w, h, c) in ((-0.42, 8.5, 0.65, 0.6, "#5a4a3a"), (0.48, 7.0, 0.55, 0.5, "#3f4a35")):
        up.append(k.box((w, 0.08, h), (cx, 0.52, cz), c, rough=0.95, bevel=0.0))              # patches
        for dx in (-0.2, 0.0, 0.2):
            up.append(k.box((0.05, 0.1, 0.24), (cx + dx, 0.57, cz + h / 2), "#d8cfb6", rot=(0, 35, 0), bevel=0.0))
    for z in (8.7, 8.0, 7.3, 6.6):
        up.append(k.cyl(0.1, 0.08, (0.0, 0.53, z), brass2, rot=(90, 0, 0), rough=0.4))         # tarnished buttons
    for sx in (-1, 1):
        up.append(k.box((0.75, 1.05, 0.5), (sx * 0.95, 0, 9.35), suit, rot=(0, sx * -18, 0), rough=0.85, bevel=0.1))  # raised shoulders
    # ---- high stiff coat collar and a torn black cravat
    for sx in (-1, 1):
        up.append(k.box((0.75, 0.18, 1.2), (sx * 0.5, -0.35, 9.95), suit, rot=(-15, 0, sx * 25), rough=0.85, bevel=0.04))
        up.append(k.box((0.5, 0.15, 0.95), (sx * 0.55, 0.35, 9.55), suit2, rot=(20, 0, sx * -30), rough=0.85, bevel=0.04))
    up.append(k.box((0.5, 0.15, 0.3), (0, 0.52, 9.3), "#0d0b0e", rough=0.6, bevel=0.04))
    for sx in (-1, 1):
        up.append(k.box((0.22, 0.1, 0.8), (sx * 0.12, 0.54, 8.85), "#0d0b0e", rot=(0, sx * 12, 0), rough=0.6, bevel=0.02))
    # ---- long thin neck and the head on its own pivot (tilted)
    up.append(k.cyl(0.24, 1.2, (0, 0, 10.1), porc2, rough=0.3))
    for z in (9.8, 10.2, 10.55):
        up.append(k.cyl(0.26, 0.06, (0, 0, z), crack, rough=0.9))                               # neck seams
    head = pivot("hush_head", (0, 0, 4.6), waist)
    hz = 1.05                                                                                   # head centre above pivot
    hp = []
    hp.append(k.sphere(1.0, (0, 0, hz), "#b9af9b", scale=(0.74, 0.78, 1.45), rough=0.55))

    def surf(x, z):                                                                            # front of the mask
        q = 1 - (x / 0.74) ** 2 - ((z - hz) / 1.45) ** 2
        return 0.78 * math.sqrt(max(q, 0.0)) + 0.015

    for sx, r, dz in ((-1, 0.3, 0.3), (1, 0.25, 0.4)):                                       # uneven eye holes
        x = sx * 0.31
        hp.append(k.sphere(r, (x, surf(x, hz + dz) - 0.12, hz + dz - (0.05 if sx < 0 else 0)), black,
                           scale=(0.85, 0.5, 1.45), rough=0.95))
        hp.append(k.sphere(0.065, (x * 0.95, surf(x, hz + dz) - 0.03, hz + dz - 0.08), "#f2fbff", emit=40.0))
        for j in range(3):                                                                      # black drips
            dx = x + (j - 1) * 0.08
            ln = 0.55 + 0.45 * ((j + (sx > 0)) % 2)
            hp.append(k.box((0.06, 0.05, ln), (dx, surf(dx, hz + dz - 0.4 - ln / 2) + 0.005, hz + dz - 0.42 - ln / 2),
                            crack, bevel=0.0))
    for i in range(13):                                                                         # grin up the cheeks
        t = (i - 6) / 6.0
        x, z = t * 0.62, hz - 0.7 + 0.62 * t * t
        hp.append(k.box((0.13, 0.06, 0.05), (x, surf(x, z), z), crack, rot=(0, -math.degrees(math.atan(1.47 * t)), 0),
                        bevel=0.0))
        if i % 3 == 0:
            hp.append(k.box((0.025, 0.07, 0.3), (x, surf(x, z) + 0.005, z), "#2a1a14",
                            rot=(0, -math.degrees(math.atan(1.47 * t)) + 15, 0), bevel=0.0))    # thread stitches
    for (x, z, ln, r) in ((0.18, hz + 0.95, 0.8, 20), (0.32, hz + 0.6, 0.45, -35), (-0.55, hz - 0.15, 0.6, 65),
                          (-0.1, hz + 0.8, 0.5, -12), (0.5, hz - 0.35, 0.4, 30)):
        hp.append(k.box((0.035, 0.05, ln), (x, surf(x, z), z), crack, rot=(0, r, 0), bevel=0.0))   # cracks
    hp.append(k.sphere(0.2, (0.5, surf(0.5, hz + 0.85) - 0.1, hz + 0.85), "#2a2128", scale=(1, 0.45, 0.8), rough=0.9))
    for i in range(14):                                                                         # stringy black hair
        an = math.radians(-120 + i * 17.0)
        x, y = math.sin(an) * 0.8, -abs(math.cos(an)) * 0.72 if abs(math.degrees(an)) > 60 else math.cos(an) * -0.2 - 0.55
        ln = 1.1 + 0.6 * ((i * 7) % 3) / 2
        hp.append(k.box((0.09, 0.09, ln), (x, y, hz + 1.0 - ln / 2), "#121014", rot=(0, math.sin(an) * 12, 0),
                        rough=0.6, bevel=0.02))
    hats = []
    hat = None
    for i in range(11):                                                                         # long black hair:
        an = math.radians(-160 + i * 32.0)                                                      # flat locks hanging
        if abs(math.degrees(an)) < 40:                                                          # from the scalp, not
            continue                                                                            # over the mask
        x, y = math.sin(an) * 0.72, math.cos(an) * 0.72 - 0.08
        ln = 2.6 + 1.3 * ((i * 7) % 5) / 4
        hp.append(k.box((0.5, 0.14, ln), (x, y, hz + 1.05 - ln / 2), "#09070a",
                        rot=(0, 0, -math.degrees(an)), rough=0.85, bevel=0.04))
        hp.append(k.box((0.22, 0.12, 0.6), (x + 0.1, y, hz + 1.05 - ln - 0.25), "#09070a",
                        rot=(0, 10, -math.degrees(an)), rough=0.85, bevel=0.03))                 # ragged tip
    for (x, ln, r) in ((-0.5, 2.7, 5), (-0.36, 2.0, -3)):                                     # locks over one eye
        hp.append(k.box((0.12, 0.07, ln), (x, surf(x, hz + 0.3) + 0.07, hz + 1.2 - ln / 2), "#09070a",
                        rot=(0, r, 0), rough=0.85, bevel=0.02))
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
              k.box((0.58, 0.4, 0.62), (0, 0.04, -7.25), porc, rough=0.22, bevel=0.1)]          # palm
        for f in range(4):
            fx = -0.21 + f * 0.14
            ln = 1.8 + (0.45 if f in (1, 2) else 0.0)
            ap.append(k.box((0.1, 0.1, ln), (fx, 0.1, -7.55 - ln / 2), porc2, rot=(-10, 0, 0), rough=0.3, bevel=0.03))
            ap.append(k.box((0.1, 0.12, 0.55), (fx, 0.3, -7.7 - ln), black, rot=(-35, 0, 0), bevel=0.02))   # claws
        ap.append(k.box((0.1, 0.1, 1.0), (sx * 0.32, 0.1, -7.6), porc2, rot=(0, sx * 16, 0), bevel=0.03))   # thumb
        _reparent(ap, piv)
        if pose == "reach" and sx == 1:
            piv.rotation_euler = (math.radians(82), 0, math.radians(-6))
        elif pose == "wide":
            piv.rotation_euler = (math.radians(10), math.radians(sx * 78), 0)
        elif pose == "hunch":
            piv.rotation_euler = (math.radians(-30), math.radians(sx * 10), 0)
        else:
            piv.rotation_euler = (math.radians(6), math.radians(sx * 4), 0)
    # ---- scarier details: long ragged coat to the knees, gears in a torn chest, teeth, music box, eye glow
    for sx in (-1, 1):                                                                          # coat skirt
        for j in range(4):
            x = sx * (0.35 + j * 0.2)
            h = 2.4 + 0.5 * ((j * 3 + (sx > 0)) % 3) / 2
            up.append(k.box((0.24, 1.08, h), (x, -0.02, 6.1 - h / 2), suit2, rot=(0, sx * (4 + j * 3), 0),
                            rough=0.95, bevel=0.02))
            up.append(k.box((0.2, 0.1, 0.35), (x + sx * 0.05, 0.5, 6.1 - h + 0.1), suit2,
                            rot=(0, sx * 30, 0), bevel=0.0))                                    # torn tips
        up.append(k.box((0.75, 1.1, 0.35), (sx * 1.25, 0, 9.7), suit, rot=(0, sx * -32, 0), rough=0.85,
                        bevel=0.06))                                                            # pointed shoulders
        up.append(k.box((0.12, 0.6, 0.55), (sx * 1.55, 0, 9.95), suit2, rot=(0, sx * -40, 0), bevel=0.02))
    up.append(k.box((0.95, 0.25, 1.15), (0.28, 0.42, 7.75), "#09070a", rough=1.0, bevel=0.0))   # torn chest hole
    for (gx, gz, r) in ((0.15, 7.95, 0.34), (0.48, 7.45, 0.26), (0.22, 7.3, 0.18)):          # clockwork inside
        up.append(k.cyl(r, 0.1, (gx, 0.53, gz), brass2, rot=(90, 0, 0), rough=0.35, sides=16))
        for t in range(10):
            an = 2 * math.pi * t / 10
            up.append(k.box((0.09, 0.1, 0.11), (gx + math.cos(an) * (r + 0.04), 0.53, gz + math.sin(an) * (r + 0.04)),
                            brass2, rot=(0, -math.degrees(an), 0), rough=0.35, bevel=0.0))
        up.append(k.cyl(r * 0.3, 0.14, (gx, 0.56, gz), "#3a2a10", rot=(90, 0, 0)))
    up.append(k.box((0.9, 0.05, 1.1), (0.28, 0.4, 7.75), "#ff7a1a", emit=3.0, bevel=0.0))      # ember glow behind
    for (x, z, rr) in ((-0.2, 8.3, 20), (0.78, 7.2, -30), (0.7, 8.35, 60), (-0.15, 7.2, -50)):
        up.append(k.box((0.3, 0.12, 0.12), (x, 0.55, z), suit2, rot=(0, rr, 0), bevel=0.0))      # ripped edges
    # mouth: a black gap behind the stitches with little crooked teeth
    for i in range(11):
        t = (i - 5) / 5.0
        x, z = t * 0.56, hz - 0.7 + 0.62 * (t * 0.92) ** 2
        hp.append(k.box((0.14, 0.04, 0.2), (x, surf(x, z) - 0.015, z), "#060406",
                        rot=(0, -math.degrees(math.atan(1.3 * t)), 0), bevel=0.0))
        if abs(t) < 0.95:                                                                       # sharp teeth
            hp.append(k.cyl(0.04, 0.17, (x - 0.02, surf(x, z) - 0.005, z + 0.05), "#d8ccab", r2=0.0, sides=4,
                            rot=(180, 0, 0), bevel=0.0))
            hp.append(k.cyl(0.035, 0.14, (x + 0.035, surf(x, z) - 0.005, z - 0.05), "#c4b895", r2=0.0, sides=4,
                            bevel=0.0))
    for (x, z, sc) in ((-0.3, hz + 0.05, 0.22), (0.55, hz + 0.2, 0.18), (0.1, hz - 0.95, 0.2)):   # grime stains
        hp.append(k.sphere(sc, (x, surf(x, z) - sc * 0.55, z), "#8d826e", scale=(1, 0.4, 1.3), rough=0.95))
    for sx in (-1, 1):                                                                          # cold light in the eyes
        L = bpy.data.lights.new("hush_eye", "POINT")
        L.energy, L.color, L.shadow_soft_size = 3.0, (0.7, 0.88, 1.0), 0.05
        lo = bpy.data.objects.new("hush_eye_light", L)
        bpy.context.scene.collection.objects.link(lo)
        lo.parent = head
        lo.location = (sx * 0.31, 0.95, hz + 0.32)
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
    else:
        raise ValueError("unknown creature style %r" % style_spec)
    k.root.location = loc
    k.root.rotation_euler = (0, 0, math.radians(yaw))
    k.root.scale = (scale, scale, scale)
    return k.root


def is_bug(style_spec):
    return str(style_spec).partition(":")[0] in STYLES
