"""Sets, looks, props and effects for the bounce renderer (Blender side).

Looks (LOOKS, chosen per set in SET_LOOK, overridable from bake.json "look" or --look):
    day       Roblox Future daylight: warm sun (2 deg penumbra), blue-violet ambient, bloom 0.3, sat 1.1x,
              pale-cyan distance haze from 60 studs, light DOF on mediums/close-ups.
    night     moonlit baseplate: same strong key (the floor stays lime), dark navy ambient, bloom 0.6,
              sat 1.5x + contrast, dark blue haze, heavy DOF.
    interior  pastel high key: +0.7 EV, soft key, sat 0.85, warm-pink lift, bloom on highlights.
Sets
    baseplate        Roblox 2022 baseplate (lime, inset rounded squares) under a cloud sky, voxel pines,
                     stepped grey/lavender pillars, pastel blocks far away.
    baseplate_night  the Forsaken-slap look: same floor, navy sky with grey 4-point stars, lavender stepped
                     pillars, dark voxel pines, a few neon glows.
    driveway         suburban: brick house with a white garage door, concrete driveway, lawn, mulch + bushes,
                     road with double yellow, houses across the street and far rows, low-poly pines, clouds.
Props: dict(kind="box", pos=(x,y,z_bottom), size=(sx,sy,sz), color="#rrggbb", yaw=deg)
Effects (keyed per frame at build time, see build_effects):
    dust     t, pos, n=7, size=0.55, spread=2.0, dur=0.45
    sparkle  t, pos, size=0.8, hold=3 (frames), n=1, area=0 (studs), every=4.5 (frames between stars)
    impact   t, pos, radius=1.6, n=7, style="burst" (radial strokes facing camera) | "ground" (arcs on floor), frames=2
    flash    handled in tools/post.py (t, color="#ffffff", half=3 frames, peak=1.0)
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

# ------------------------------------------------------------------ looks

LOOKS = {
    "day": dict(
        exposure=0.0, sat=1.1, contrast=0.04, lift=(0.0, 0.0, 0.0),
        bloom=0.3, bloom_threshold=0.9, bloom_size=0.55,
        haze=dict(color="#cfe6f4", start=60.0, scale=160.0, max=0.72),
        dof=((18.0, 0.0), (10.0, 3.0), (5.5, 6.0)),           # (framed height studs, background blur px @540)
        sun=dict(energy=2.75, elev=52.0, az=-38.0, color="#fff1dc", angle=2.0),
        ambient=dict(color="#a7aef0", strength=0.62),
    ),
    "night": dict(
        # measured on slap f10/f45: floor (88,196,72) = the plain baseplate colour fully lit, sky (3,12,22),
        # pillars (92,87,140), far pines (15,32,39) = sunk into a dark teal haze. The "1.4-1.6x saturation" is
        # saturated albedos against near-black, not a heavy grade: keep the grade mild.
        exposure=0.0, sat=1.12, contrast=0.1, lift=(0.0, 0.0, 0.0),
        bloom=0.6, bloom_threshold=0.9, bloom_size=0.6,
        haze=dict(color="#0f2029", start=30.0, scale=50.0, max=0.85),
        dof=((18.0, 1.5), (10.0, 6.5), (5.5, 10.0)),
        sun=dict(energy=4.5, elev=50.0, az=35.0, color="#eef0ff", angle=2.0),
        ambient=dict(color="#565cb0", strength=0.36),
    ),
    "interior": dict(
        exposure=0.7, sat=0.85, contrast=-0.06, lift=(0.035, 0.012, 0.02),
        bloom=0.4, bloom_threshold=0.85, bloom_size=0.5,
        haze=None,
        dof=((16.0, 0.0), (10.0, 2.0), (5.5, 4.0)),
        sun=dict(energy=1.8, elev=60.0, az=-20.0, color="#fff4ec", angle=6.0),
        ambient=dict(color="#f2e4ec", strength=0.9),
    ),
}
LOOKS["hall"] = dict(          # school interiors: bright even fluorescent key, clean whites, colour from the props
    exposure=0.05, sat=1.05, contrast=0.04, lift=(0.0, 0.0, 0.0),
    bloom=0.35, bloom_threshold=0.92, bloom_size=0.5, haze=None,
    dof=((16.0, 0.0), (10.0, 2.5), (5.5, 5.0)),
    sun=dict(energy=0.0, elev=70.0, az=-30.0, color="#fff6ea", angle=8.0, shadow=False),
    ambient=dict(color="#eef0ff", strength=0.55), lights=1.0)
LOOKS["hall_night"] = dict(    # same rooms after hours: lights off, moonlight through the windows, exit signs
    exposure=0.0, sat=1.1, contrast=0.08, lift=(0.0, 0.0, 0.0),
    bloom=0.6, bloom_threshold=0.85, bloom_size=0.6, haze=None,
    dof=((16.0, 1.5), (10.0, 5.0), (5.5, 8.0)),
    sun=dict(energy=0.0, elev=40.0, az=40.0, color="#9fb4ff", angle=4.0, shadow=False),
    ambient=dict(color="#5a6cc0", strength=0.9), lights=0.4, night=True)
LOOKS["room"] = dict(          # bedroom: warm lamp + window daylight
    exposure=0.3, sat=1.05, contrast=0.04, lift=(0.01, 0.0, 0.0),
    bloom=0.4, bloom_threshold=0.9, bloom_size=0.5, haze=None,
    dof=((16.0, 0.0), (10.0, 3.0), (5.5, 5.5)),
    sun=dict(energy=0.0, elev=40.0, az=-30.0, color="#fff1dc", angle=4.0, shadow=False),
    ambient=dict(color="#f6ecf0", strength=0.6), lights=1.0)
LOOKS["dusk"] = dict(          # sunset: orange-pink sky, low warm sun, long shadows (the maze gates closing)
    exposure=0.05, sat=1.15, contrast=0.06, lift=(0.01, 0.0, 0.0),
    bloom=0.45, bloom_threshold=0.85, bloom_size=0.6,
    haze=dict(color="#f2a37a", start=50.0, scale=140.0, max=0.7),
    dof=((18.0, 0.0), (10.0, 3.0), (5.5, 6.0)),
    sun=dict(energy=3.2, elev=14.0, az=-70.0, color="#ffb070", angle=2.5),
    ambient=dict(color="#b48ad8", strength=0.55),
    sky=[(0.0, "#ffcf8a"), (0.05, "#ff9a62"), (0.2, "#e2607a"), (0.55, "#6a4aa8"), (1.0, "#2d2a6e")],
    clouds=[(0.5, "#d9879a"), (0.75, "#ffd2a8")])
LOOKS["vane_dusk"] = dict(     # medieval dusk: deep purple sky, last orange glow, cold fog, warm lanterns and windows
    exposure=0.0, sat=1.12, contrast=0.08, lift=(0.0, 0.0, 0.01),
    bloom=0.6, bloom_threshold=0.8, bloom_size=0.65,
    haze=dict(color="#4a4470", start=28.0, scale=70.0, max=0.8),
    dof=((18.0, 0.0), (10.0, 3.0), (5.5, 6.0)),
    sun=dict(energy=1.6, elev=8.0, az=-60.0, color="#ff9a5a", angle=3.0),
    ambient=dict(color="#7066c0", strength=0.5),
    sky=[(0.0, "#ff9a5a"), (0.04, "#c2547a"), (0.18, "#6a3f8f"), (0.5, "#2f2766"), (1.0, "#14123a")],
    clouds=[(0.5, "#5b3f7a"), (0.75, "#a06080")])
LOOKS["vane_night"] = dict(    # Vane after dark: deep blue night, thick cold fog, warm lantern pools
    exposure=0.15, sat=1.1, contrast=0.08, lift=(0.0, 0.0, 0.015),
    bloom=0.7, bloom_threshold=0.75, bloom_size=0.65,
    haze=dict(color="#2c2c52", start=12.0, scale=32.0, max=0.92),
    dof=((18.0, 0.0), (10.0, 3.0), (5.5, 6.0)),
    sun=dict(energy=0.35, elev=35.0, az=-40.0, color="#9fb4ff", angle=3.0),
    ambient=dict(color="#4a52a0", strength=0.75),
    sky=[(0.0, "#2c2c52"), (0.1, "#1c1c40"), (0.4, "#10102a"), (1.0, "#07071a")], lights=1.0, night=True)
LOOKS["vane_fog"] = dict(LOOKS["vane_dusk"],     # the square as night falls: the fog rolls in
    haze=dict(color="#3e3a66", start=10.0, scale=30.0, max=0.9),
    sun=dict(energy=0.6, elev=4.0, az=-60.0, color="#c27a8a", angle=3.0))
LOOKS["vane_room"] = dict(     # Milo's room at night: moonlight, dark corners, the lantern does the rest
    exposure=0.75, sat=1.08, contrast=0.06, lift=(0.0, 0.0, 0.012),
    bloom=0.7, bloom_threshold=0.75, bloom_size=0.6, haze=None,
    dof=((16.0, 0.0), (10.0, 3.0), (5.5, 5.5)),
    sun=dict(energy=0.0, elev=40.0, az=-30.0, color="#9fb8ff", angle=4.0, shadow=False),
    ambient=dict(color="#6a74b8", strength=0.8), lights=1.0, night=True)
LOOKS["vane_dawn"] = dict(     # sunrise over Vane: gold and pink, long soft shadows, fog lifting
    exposure=0.1, sat=1.15, contrast=0.06, lift=(0.01, 0.0, 0.0),
    bloom=0.55, bloom_threshold=0.85, bloom_size=0.6,
    haze=dict(color="#f2b9a0", start=30.0, scale=80.0, max=0.6),
    dof=((18.0, 0.0), (10.0, 3.0), (5.5, 6.0)),
    sun=dict(energy=3.2, elev=9.0, az=-70.0, color="#ffc27a", angle=3.0),
    ambient=dict(color="#e0a6b8", strength=0.6),
    sky=[(0.0, "#ffcf80"), (0.06, "#ff9f8a"), (0.25, "#c58fc0"), (0.6, "#7f8fd8"), (1.0, "#4f6fc8")],
    clouds=[(0.5, "#ffb8a0"), (0.75, "#ffe0c0")])
# ---- REALISTIC texture experiment (2026-12-24, the Listener): softer, filmic light and much stronger background
# blur (like the reference Shorts). Used by quiet_street and listener rooms; the cartoony looks above are unchanged.
LOOKS["real_night"] = dict(
    exposure=0.35, sat=1.05, contrast=0.12, lift=(0.0, 0.004, 0.018),
    bloom=0.8, bloom_threshold=0.7, bloom_size=0.7,
    haze=dict(color="#1b2436", start=22.0, scale=60.0, max=0.9),
    dof=((18.0, 5.0), (10.0, 14.0), (5.5, 22.0)),
    sun=dict(energy=0.55, elev=38.0, az=40.0, color="#a9bcff", angle=3.0),
    ambient=dict(color="#3c4a80", strength=0.55),
    sky=[(0.0, "#26304e"), (0.1, "#18203a"), (0.4, "#0d1226"), (1.0, "#050817")], lights=1.0, night=True)
LOOKS["real_dusk"] = dict(
    exposure=0.1, sat=1.1, contrast=0.1, lift=(0.008, 0.0, 0.01),
    bloom=0.6, bloom_threshold=0.8, bloom_size=0.65,
    haze=dict(color="#c28a8e", start=70.0, scale=220.0, max=0.4),
    dof=((18.0, 4.0), (10.0, 12.0), (5.5, 20.0)),
    sun=dict(energy=2.6, elev=9.0, az=-70.0, color="#ffa35e", angle=3.0),
    ambient=dict(color="#8a74c0", strength=0.5),
    sky=[(0.0, "#ffb070"), (0.05, "#f07a62"), (0.2, "#b8547a"), (0.55, "#4e3a86"), (1.0, "#1e1d4e")],
    clouds=[(0.5, "#c27088"), (0.75, "#ffc29a")])
LOOKS["real_dawn"] = dict(
    exposure=0.15, sat=1.08, contrast=0.08, lift=(0.006, 0.0, 0.0),
    bloom=0.55, bloom_threshold=0.85, bloom_size=0.6,
    haze=dict(color="#e8c2a8", start=70.0, scale=220.0, max=0.35),
    dof=((18.0, 4.0), (10.0, 12.0), (5.5, 20.0)),
    sun=dict(energy=3.0, elev=11.0, az=-75.0, color="#ffc890", angle=3.0),
    ambient=dict(color="#c8b0c8", strength=0.6),
    sky=[(0.0, "#ffd09a"), (0.06, "#f8b0a0"), (0.25, "#c8a0c8"), (0.6, "#8aa0d8"), (1.0, "#5a7ac8")],
    clouds=[(0.5, "#ffc0a8"), (0.75, "#ffe6cc")])
LOOKS["real_room"] = dict(     # dark bedroom at night: moonlight through the window, soft blue fill, big blur
    exposure=0.85, sat=1.05, contrast=0.1, lift=(0.0, 0.004, 0.016),
    bloom=0.7, bloom_threshold=0.75, bloom_size=0.6, haze=None,
    dof=((16.0, 4.0), (10.0, 12.0), (5.5, 20.0)),
    sun=dict(energy=0.0, elev=40.0, az=-30.0, color="#9fb8ff", angle=4.0, shadow=False),
    ambient=dict(color="#4a5698", strength=0.7), lights=1.0, night=True)
LOOKS["real_day"] = dict(LOOKS["day"], dof=((18.0, 4.0), (10.0, 12.0), (5.5, 20.0)), contrast=0.08, sat=1.05)
LOOKS["toon_day"] = dict(LOOKS["day"],     # LOOK UP experiment: sunny, cartoonish, colours pop a little more
                         sat=1.22, contrast=0.07, bloom=0.4, bloom_threshold=0.85,
                         haze=dict(color="#bfe3ff", start=90.0, scale=220.0, max=0.55),
                         dof=((18.0, 1.5), (10.0, 5.0), (5.5, 9.0)),
                         sun=dict(energy=3.1, elev=55.0, az=-35.0, color="#fff4e0", angle=3.0),
                         ambient=dict(color="#a9c8ff", strength=0.75))
# ---- DON'T LAUGH (2026-12-25): golden memory (Max), faded sepia flashback (Grandma), the dark sky, the tent at night
LOOKS["laugh_gold"] = dict(LOOKS["toon_day"], exposure=0.12, sat=1.18, contrast=0.05, lift=(0.03, 0.012, 0.0),
                           bloom=0.7, bloom_threshold=0.75, bloom_size=0.7,
                           haze=dict(color="#ffc98a", start=50.0, scale=150.0, max=0.6),
                           dof=((18.0, 3.0), (10.0, 8.0), (5.5, 14.0)),
                           sun=dict(energy=3.4, elev=13.0, az=-65.0, color="#ffb45e", angle=3.0),
                           ambient=dict(color="#ffc9a0", strength=0.7),
                           sky=[(0.0, "#ffe2a0"), (0.06, "#ffbe6e"), (0.25, "#ff9a6a"), (0.6, "#e47aa0"), (1.0, "#8a6ac8")],
                           clouds=[(0.5, "#ffb890"), (0.75, "#fff0d0")])
LOOKS["laugh_sepia"] = dict(LOOKS["toon_day"], exposure=0.05, sat=0.22, contrast=0.12, lift=(0.07, 0.035, -0.01),
                            bloom=0.5, bloom_threshold=0.8, bloom_size=0.6,
                            haze=dict(color="#d8c09a", start=40.0, scale=120.0, max=0.65),
                            dof=((18.0, 3.0), (10.0, 8.0), (5.5, 14.0)),
                            sun=dict(energy=2.8, elev=40.0, az=-40.0, color="#ffe2b8", angle=3.0),
                            ambient=dict(color="#e8d0b0", strength=0.75),
                            sky=[(0.0, "#f2dcb4"), (0.3, "#dcc49c"), (1.0, "#b89c74")],
                            clouds=[(0.5, "#e8d4b0"), (0.75, "#f6e8cc")])
LOOKS["laugh_dark"] = dict(LOOKS["vane_dusk"], exposure=0.25, sat=1.15,
                           haze=dict(color="#4a4470", start=45.0, scale=120.0, max=0.7),
                           sun=dict(energy=1.6, elev=12.0, az=-60.0, color="#c88aff", angle=3.0),
                           ambient=dict(color="#7a70d0", strength=0.75))
LOOKS["laugh_night"] = dict(LOOKS["vane_night"], exposure=0.3, sat=1.15,
                            haze=dict(color="#2c2c58", start=40.0, scale=110.0, max=0.75),
                            sun=dict(energy=0.6, elev=35.0, az=-40.0, color="#9fb4ff", angle=3.0),
                            ambient=dict(color="#5a62b8", strength=0.8))
# ---- DON'T PEEK (2026-12-26): the woods. Misty morning, foggy moonlit night, sepia snowy flashback, sunset ending
LOOKS["peek_mist"] = dict(LOOKS["toon_day"], exposure=0.08, sat=1.12, contrast=0.06, lift=(0.0, 0.006, 0.008),
                          bloom=0.45, bloom_threshold=0.85, bloom_size=0.6,
                          haze=dict(color="#b7c9c4", start=24.0, scale=90.0, max=0.8),
                          dof=((18.0, 2.0), (10.0, 6.0), (5.5, 10.0)),
                          sun=dict(energy=2.2, elev=38.0, az=-35.0, color="#fff0dc", angle=4.0),
                          ambient=dict(color="#a8c4d6", strength=0.85),
                          sky=[(0.0, "#d9e6e2"), (0.2, "#b9d2d6"), (0.6, "#8fb4c8"), (1.0, "#6c96b8")],
                          clouds=[(0.5, "#cfdcdc"), (0.75, "#eef4f2")])
LOOKS["peek_night"] = dict(LOOKS["vane_night"], exposure=0.32, sat=1.12,
                           haze=dict(color="#263a4e", start=12.0, scale=48.0, max=0.9),
                           sun=dict(energy=0.6, elev=40.0, az=-40.0, color="#a9c4ff", angle=3.0),
                           ambient=dict(color="#4f6aa8", strength=0.85),
                           sky=[(0.0, "#2c4058"), (0.1, "#1e2e48"), (0.4, "#121c34"), (1.0, "#070b1c")])
LOOKS["nc_castle_night"] = dict(LOOKS["peek_night"], exposure=0.36,
                                haze=dict(color="#22304a", start=45.0, scale=160.0, max=0.55),
                                sun=dict(energy=1.1, elev=35.0, az=-20.0, color="#b0c8ff", angle=2.0))
LOOKS["peek_sepia"] = dict(LOOKS["laugh_sepia"], haze=dict(color="#e2d2b4", start=20.0, scale=80.0, max=0.8))
LOOKS["peek_sunset"] = dict(LOOKS["laugh_gold"], haze=dict(color="#ffc49a", start=30.0, scale=110.0, max=0.65))
LOOKS["aerial"] = dict(LOOKS["day"], haze=None,
                       dof=((18.0, 0.0), (10.0, 0.0), (5.5, 0.0)))     # high aerials: no haze wash, no blur
SET_LOOK = {"baseplate": "day", "baseplate_night": "night", "driveway": "day", "interior": "interior",
            "school_hall": "hall", "school_hall_night": "hall_night", "cafeteria": "hall", "bedroom": "room",
            "park": "day", "school_front": "day"}


def look_for(set_name, override=None):
    """Look dict for a set; override: a look name or a dict of keys to replace (from bake.json "look")."""
    base = SET_LOOK.get(set_name, "night" if str(set_name).endswith("night") else "day")
    jp = os.path.join(HERE, "setlib", str(set_name) + ".json")          # saved sets declare their look
    if set_name not in SET_LOOK and os.path.exists(jp):
        import json
        base = json.load(open(jp, encoding="utf8")).get("look", base)
    if isinstance(override, str):
        base, override = override, None
    elif isinstance(override, dict) and override.get("base"):          # {"base": "dusk", "doors": "moving"}
        override = dict(override)
        base = override.pop("base")
    lk = {k: (dict(v) if isinstance(v, dict) else v) for k, v in LOOKS[base].items()}
    lk["name"] = base
    for k, v in (override or {}).items():
        if isinstance(v, dict) and isinstance(lk.get(k), dict):
            lk[k].update(v)
        else:
            lk[k] = v
    return lk


# ------------------------------------------------------------------ basics


def hexcol(h, a=1.0):
    if not isinstance(h, str):
        return tuple(h) if len(h) == 4 else (h[0], h[1], h[2], a)
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c]
    return (c[0], c[1], c[2], a)


def mat(name, color, rough=0.6, emit=0.0, spec=0.35):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hexcol(color)
    b.inputs["Roughness"].default_value = rough
    try:
        b.inputs["Specular IOR Level"].default_value = spec
    except KeyError:
        pass
    if emit:
        b.inputs["Emission Color"].default_value = hexcol(color)
        b.inputs["Emission Strength"].default_value = emit
    return m


def emit_mat(name, color, strength=1.0, alpha=1.0):
    """Pure emission (effects, glows, stars): no shading, no haze, optional alpha."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = hexcol(color)
    em.inputs["Strength"].default_value = strength
    if alpha < 1.0:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        mix.inputs[0].default_value = alpha
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    else:
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    m["no_haze"] = True
    return m


def _link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def box(name, loc, size, material, yaw=0.0, bevel=0.06):
    me = bpy.data.meshes.new(name)
    sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
    v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
         (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me.from_pydata(v, [], f)
    me.materials.append(material)
    ob = _link(bpy.data.objects.new(name, me))
    ob.location = loc
    ob.rotation_euler = (0, 0, math.radians(yaw))
    if bevel:
        md = ob.modifiers.new("bevel", "BEVEL")
        md.width = bevel
        md.segments = 2
    return ob


class Batch:
    """Many boxes / prisms merged into one mesh per material (hundreds of set pieces at the cost of a few objects)."""

    def __init__(self, name):
        self.name = name
        self.parts = {}     # material -> (verts, faces)

    def box(self, center, size, material, yaw=0.0):
        cx, cy, cz = center
        sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        vs, fs = self.parts.setdefault(material, ([], []))
        o = len(vs)
        for (x, y, z) in ((-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
                          (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)):
            vs.append((cx + x * c - y * s, cy + x * s + y * c, cz + z))
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            fs.append(tuple(o + i for i in f))

    def cone(self, center, r0, r1, h, material, sides=7, rot=0.0):
        """Frustum (r1=0: cone) standing on center (bottom centre)."""
        cx, cy, cz = center
        vs, fs = self.parts.setdefault(material, ([], []))
        o = len(vs)
        for k in range(sides):
            a = rot + 2 * math.pi * k / sides
            vs.append((cx + r0 * math.cos(a), cy + r0 * math.sin(a), cz))
        top = []
        if r1 > 1e-4:
            for k in range(sides):
                a = rot + 2 * math.pi * k / sides
                vs.append((cx + r1 * math.cos(a), cy + r1 * math.sin(a), cz + h))
            for k in range(sides):
                k2 = (k + 1) % sides
                fs.append((o + k, o + k2, o + sides + k2, o + sides + k))
            fs.append(tuple(o + sides + k for k in range(sides)))
        else:
            vs.append((cx, cy, cz + h))
            for k in range(sides):
                fs.append((o + k, o + (k + 1) % sides, o + sides))
        fs.append(tuple(o + k for k in reversed(range(sides))))

    def sphere(self, center, r, material, seg=9, rings=6, scale=(1.0, 1.0, 1.0), jitter=None):
        """Low-poly ball (leaf clumps, bushes); jitter: a random.Random to make it lumpy."""
        cx, cy, cz = center
        vs, fs = self.parts.setdefault(material, ([], []))
        o = len(vs)
        vs.append((cx, cy, cz - r * scale[2]))
        for i in range(1, rings):
            ph = math.pi * i / rings - math.pi / 2
            for k in range(seg):
                th = 2 * math.pi * k / seg + (0.5 if i % 2 else 0) * 2 * math.pi / seg
                rr = r * (jitter.uniform(0.82, 1.12) if jitter else 1.0)
                vs.append((cx + rr * math.cos(ph) * math.cos(th) * scale[0],
                           cy + rr * math.cos(ph) * math.sin(th) * scale[1], cz + rr * math.sin(ph) * scale[2]))
        vs.append((cx, cy, cz + r * scale[2]))
        top = len(vs) - 1
        for k in range(seg):
            fs.append((o, o + 1 + (k + 1) % seg, o + 1 + k))
        for i in range(rings - 2):
            b0, b1 = o + 1 + i * seg, o + 1 + (i + 1) * seg
            for k in range(seg):
                k2 = (k + 1) % seg
                fs.append((b0 + k, b0 + k2, b1 + k2, b1 + k))
        last = o + 1 + (rings - 2) * seg
        for k in range(seg):
            fs.append((last + k, last + (k + 1) % seg, top))

    def build(self, shadows=True):
        obs = []
        for m, (vs, fs) in self.parts.items():
            me = bpy.data.meshes.new(self.name)
            me.from_pydata(vs, [], fs)
            me.materials.append(m)
            me.update()
            ob = _link(bpy.data.objects.new(self.name, me))
            if not shadows:
                ob.visible_shadow = False
            obs.append(ob)
        return obs


def plane(name, x0, y0, x1, y1, z, material):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)])
    me.materials.append(material)
    return _link(bpy.data.objects.new(name, me))


# ------------------------------------------------------------------ baseplate texture

STUD_PITCH = 1.36  # studs between square centres: slap f10 floor rows give pitch/camera-height 0.38 with h 3.6


def _stud_images(px=256):
    """Colour + height for one tile of the Roblox 2022 baseplate: a lime plate with one inset rounded square
    (48 % of the pitch, corner radius 30 % of its half size), a dark-green groove ring around it, the square
    floor a touch lighter. Measured from slap f10/f45: plate (82,184,72), square (90,199,72), groove ~#2e8f2c."""
    import numpy as np
    y, x = np.mgrid[0:px, 0:px].astype(np.float32) / px
    cx, cy = x - 0.5, y - 0.5
    half, rad = 0.235, 0.075
    qx, qy = np.abs(cx) - (half - rad), np.abs(cy) - (half - rad)
    d = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2) + np.minimum(np.maximum(qx, qy), 0) - rad
    plate = np.array(hexcol("#58bb47")[:3], np.float32)
    floor = np.array(hexcol("#5fc44c")[:3], np.float32)
    groove = np.array(hexcol("#17681a")[:3], np.float32)
    inside = np.clip(0.5 - d / 0.006, 0, 1)[..., None]
    col = floor * inside + plate * (1 - inside)
    ring = np.exp(-((d + 0.011) / 0.019) ** 2)[..., None]          # groove just inside the edge
    col = col * (1 - ring) + groove * ring
    halo = (np.exp(-np.maximum(d, 0) / 0.03) * (d > 0))[..., None]  # soft shade on the plate around the edge
    col = col * (1 - 0.12 * halo)
    # height: plate 1, recess 0 with a short rounded wall
    h = np.clip((d + 0.012) / 0.024, 0, 1)
    h = h * h * (3 - 2 * h)
    rgba = np.concatenate([col, np.ones_like(col[..., :1])], -1)
    img = bpy.data.images.new("stud_col", px, px, alpha=False, float_buffer=True)
    img.pixels.foreach_set(rgba.astype(np.float32).ravel())
    himg = bpy.data.images.new("stud_h", px, px, alpha=False, float_buffer=True)
    hh = np.repeat(h[..., None], 3, -1)
    himg.pixels.foreach_set(np.concatenate([hh, np.ones_like(hh[..., :1])], -1).astype(np.float32).ravel())
    try:
        himg.colorspace_settings.name = "Non-Color"
    except Exception:
        pass
    img.update()
    himg.update()
    return img, himg


def baseplate(size=1600.0, pitch=STUD_PITCH):
    ob = plane("baseplate", -size / 2, -size / 2, size / 2, size / 2, 0, bpy.data.materials.new("baseplate"))
    m = ob.data.materials[0]
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.62
    try:
        b.inputs["Specular IOR Level"].default_value = 0.3
    except KeyError:
        pass
    col, hgt = _stud_images()
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / pitch, 1 / pitch, 1)
    mp.inputs["Location"].default_value = (0.5, 0.5, 0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = col
    tx.interpolation = "Smart"
    th = nt.nodes.new("ShaderNodeTexImage")
    th.image = hgt
    th.interpolation = "Smart"
    for t in (tx, th):
        nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.45
    bump.inputs["Distance"].default_value = 0.05
    nt.links.new(th.outputs["Color"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    return ob


# ------------------------------------------------------------------ procedural ground materials


def _noise_mat(name, c1, c2, scale=40.0, rough=0.85, speck=None, speck_scale=260.0, bump=0.0, detail=4.0):
    """Two-colour noise material (concrete, asphalt, lawn, mulch); optional dark speckles and bump."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    try:
        b.inputs["Specular IOR Level"].default_value = 0.25
    except KeyError:
        pass
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale / 100.0
    nz.inputs["Detail"].default_value = detail
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = hexcol(c1)
    ramp.color_ramp.elements[1].position = 0.65
    ramp.color_ramp.elements[1].color = hexcol(c2)
    nt.links.new(nz.outputs["Fac"], ramp.inputs[0])
    col = ramp.outputs[0]
    if speck:
        vz = nt.nodes.new("ShaderNodeTexNoise")
        vz.inputs["Scale"].default_value = speck_scale / 100.0 * 10
        vz.inputs["Detail"].default_value = 2.0
        nt.links.new(tc.outputs["Object"], vz.inputs["Vector"])
        r2 = nt.nodes.new("ShaderNodeValToRGB")
        r2.color_ramp.elements[0].position = 0.3
        r2.color_ramp.elements[0].color = (1, 1, 1, 1)
        r2.color_ramp.elements[1].position = 0.36
        r2.color_ramp.elements[1].color = (0, 0, 0, 1)
        nt.links.new(vz.outputs["Fac"], r2.inputs[0])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        nt.links.new(r2.outputs[0], mix.inputs[0])
        nt.links.new(col, mix.inputs[6])
        mix.inputs[7].default_value = hexcol(speck)
        col = mix.outputs[2]
    nt.links.new(col, b.inputs["Base Color"])
    if bump:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.02
        nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


TEX = os.path.join(ROOT, "assets", "textures")


def tex_mat(name, kind, tile=10.0, tint="#ffffff", tint_mix=0.0, bright=1.0, rough=0.85, normal=0.6):
    """Image-textured ground (assets/textures/<kind>_col.jpg + _nrm.jpg, CC0), tiled every `tile` studs in object
    space (planes/batches sit at the origin, so this is world space), optionally tinted toward a Roblox colour."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    try:
        b.inputs["Specular IOR Level"].default_value = 0.25
    except KeyError:
        pass
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0 / tile, 1.0 / tile, 1.0 / tile)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    col = nt.nodes.new("ShaderNodeTexImage")
    col.image = bpy.data.images.load(os.path.join(TEX, kind + "_col.jpg"), check_existing=True)
    nt.links.new(mp.outputs["Vector"], col.inputs["Vector"])
    out = col.outputs["Color"]
    if tint_mix > 0:
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "COLOR"
        mix.inputs[0].default_value = tint_mix
        nt.links.new(out, mix.inputs[6])
        mix.inputs[7].default_value = hexcol(tint)
        out = mix.outputs[2]
    if abs(bright - 1.0) > 1e-3:
        bc = nt.nodes.new("ShaderNodeBrightContrast")
        bc.inputs["Bright"].default_value = bright - 1.0
        nt.links.new(out, bc.inputs["Color"])
        out = bc.outputs["Color"]
    nt.links.new(out, b.inputs["Base Color"])
    np_ = os.path.join(TEX, kind + "_nrm.jpg")
    if normal and os.path.exists(np_):
        nm = nt.nodes.new("ShaderNodeTexImage")
        nm.image = bpy.data.images.load(np_, check_existing=True)
        nm.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs["Vector"], nm.inputs["Vector"])
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = normal
        nt.links.new(nm.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], b.inputs["Normal"])
    return m


def grass_mat(name="grass"):
    return tex_mat(name, "grass", tile=9.0, tint="#7fd13b", tint_mix=0.5, bright=1.28, rough=0.95, normal=0.8)


def concrete_mat(name="concrete", tint="#c9c5cf"):
    return tex_mat(name, "concrete", tile=12.0, tint=tint, tint_mix=0.25, bright=1.0, rough=0.9, normal=0.5)


def asphalt_mat(name="asphalt"):
    return tex_mat(name, "asphalt", tile=10.0, tint="#44444c", tint_mix=0.2, bright=1.0, rough=0.85, normal=0.5)


def _brick_mat(name="brick", c1="#a66a5c", c2="#97604f", mortar="#d4c6c0", scale=1.7):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.85
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    # bricks on vertical faces: use (x + y, z) so walls facing either axis get bricks
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    nt.links.new(sep.outputs["X"], add.inputs[0])
    nt.links.new(sep.outputs["Y"], add.inputs[1])
    nt.links.new(add.outputs[0], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    nt.links.new(comb.outputs[0], mp.inputs["Vector"])
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value = hexcol(c1)
    br.inputs["Color2"].default_value = hexcol(c2)
    br.inputs["Mortar"].default_value = hexcol(mortar)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.035
    br.inputs["Brick Width"].default_value = 1.1
    br.inputs["Row Height"].default_value = 0.42
    br.offset = 0.5
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.35
    bp.inputs["Distance"].default_value = 0.03
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


# ------------------------------------------------------------------ sky / lights


def sky(scene, kind, lk):
    """World: the camera sees a painted skybox (gradient + clouds, or navy + 4-point stars); everything else is lit
    by a flat ambient colour (blue-violet: that is what tints the shadows)."""
    w = bpy.data.worlds.new("sky")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    L = nt.links.new
    out = nt.nodes.new("ShaderNodeOutputWorld")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nrm = nt.nodes.new("ShaderNodeVectorMath")
    nrm.operation = "NORMALIZE"
    L(tc.outputs["Generated"], nrm.inputs[0])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    L(nrm.outputs[0], sep.inputs[0])

    def math(op, a, b=None, v=None):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, x in enumerate((a, b)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            else:
                L(x, n.inputs[i])
        return n.outputs[0]

    def ramp(fac, stops):
        r = nt.nodes.new("ShaderNodeValToRGB")
        els = r.color_ramp.elements
        while len(els) < len(stops):
            els.new(0.5)
        for e, (p, c) in zip(els, stops):
            e.position = p
            e.color = hexcol(c)
        L(fac, r.inputs[0])
        return r.outputs[0]

    def mixc(fac, a, b, blend="MIX"):
        n = nt.nodes.new("ShaderNodeMix")
        n.data_type = "RGBA"
        n.blend_type = blend
        for i, x in ((0, fac), (6, a), (7, b)):
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            elif isinstance(x, tuple):
                n.inputs[i].default_value = x
            else:
                L(x, n.inputs[i])
        return n.outputs[2]

    z = sep.outputs["Z"]
    # dome projection for clouds / stars: p = xy / (z + 0.12)
    zc = math("ADD", z, 0.12)
    zc = math("MAXIMUM", zc, 0.02)
    px = math("DIVIDE", sep.outputs["X"], zc)
    py = math("DIVIDE", sep.outputs["Y"], zc)
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    L(px, comb.inputs["X"])
    L(py, comb.inputs["Y"])
    dome = comb.outputs[0]
    if kind == "night":
        col = ramp(z, lk.get("night_sky") or [(0.0, "#0f2029"), (0.06, "#08141f"), (0.3, "#040c16"), (1.0, "#02060c")])
        # big sparse grey 4-point stars + a few small dots
        rot = nt.nodes.new("ShaderNodeVectorRotate")
        rot.rotation_type = "Z_AXIS"
        rot.inputs["Angle"].default_value = math_rad(17)
        L(dome, rot.inputs["Vector"])
        vor = nt.nodes.new("ShaderNodeTexVoronoi")
        vor.voronoi_dimensions = "2D"
        vor.inputs["Scale"].default_value = 1.5
        vor.inputs["Randomness"].default_value = 0.7
        L(rot.outputs[0], vor.inputs["Vector"])
        d = nt.nodes.new("ShaderNodeVectorMath")
        d.operation = "SUBTRACT"
        L(rot.outputs[0], d.inputs[0])
        L(vor.outputs["Position"], d.inputs[1])
        ds = nt.nodes.new("ShaderNodeSeparateXYZ")
        L(d.outputs[0], ds.inputs[0])
        ax = math("POWER", math("ABSOLUTE", ds.outputs["X"]), 0.5)
        ay = math("POWER", math("ABSOLUTE", ds.outputs["Y"]), 0.5)
        astro = math("ADD", ax, ay)                     # astroid-like: small along the axes -> 4 points
        star = math("SUBTRACT", 1.0, math("DIVIDE", astro, 0.42))
        star = math("MAXIMUM", star, 0.0)
        star = math("POWER", star, 1.6)
        # keep only ~35 % of cells, random brightness
        cs = nt.nodes.new("ShaderNodeSeparateColor")
        L(vor.outputs["Color"], cs.inputs[0])
        keep = math("GREATER_THAN", cs.outputs[0], 0.78)
        star = math("MULTIPLY", star, keep)
        star = math("MULTIPLY", star, math("ADD", 0.45, math("MULTIPLY", cs.outputs[1], 0.5)))
        above = math("GREATER_THAN", z, 0.06)
        star = math("MULTIPLY", star, above)
        col = mixc(star, col, hexcol("#8a90b8"))
        # tiny dots
        vor2 = nt.nodes.new("ShaderNodeTexVoronoi")
        vor2.voronoi_dimensions = "2D"
        vor2.inputs["Scale"].default_value = 14.0
        L(dome, vor2.inputs["Vector"])
        dot = math("LESS_THAN", vor2.outputs["Distance"], 0.035)
        cs2 = nt.nodes.new("ShaderNodeSeparateColor")
        L(vor2.outputs["Color"], cs2.inputs[0])
        dot = math("MULTIPLY", dot, math("GREATER_THAN", cs2.outputs[0], 0.7))
        dot = math("MULTIPLY", dot, math("MULTIPLY", above, 0.0))
        col = mixc(dot, col, hexcol("#9aa0c8"))
    else:
        col = ramp(z, lk.get("sky") or [(0.0, "#cfe9f6"), (0.06, "#a9d6f6"), (0.25, "#5aa6f2"), (0.7, "#2a78e6")])
        # cumulus: fbm noise on the dome, thresholded, with a slightly grey-blue underside
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.noise_dimensions = "3D"
        nz.inputs["Scale"].default_value = 0.9
        nz.inputs["Detail"].default_value = 7.0
        nz.inputs["Roughness"].default_value = 0.58
        L(dome, nz.inputs["Vector"])
        cov = ramp(nz.outputs["Fac"], [(0.48, "#000000"), (0.62, "#ffffff")])
        cs = nt.nodes.new("ShaderNodeSeparateColor")
        L(cov, cs.inputs[0])
        cloud = cs.outputs[0]
        fade = math("MULTIPLY", math("SUBTRACT", z, 0.015), 9.0)
        fade = math("MINIMUM", math("MAXIMUM", fade, 0.0), 1.0)
        cloud = math("MULTIPLY", cloud, fade)
        shade = ramp(nz.outputs["Fac"], lk.get("clouds") or [(0.5, "#c8d6ea"), (0.75, "#ffffff")])
        col = mixc(math("MULTIPLY", cloud, 0.95), col, shade)
    cam_bg = nt.nodes.new("ShaderNodeBackground")
    cam_bg.inputs["Strength"].default_value = 1.0
    L(col, cam_bg.inputs["Color"])
    amb = lk["ambient"]
    light_bg = nt.nodes.new("ShaderNodeBackground")
    light_bg.inputs["Color"].default_value = hexcol(amb["color"])
    light_bg.inputs["Strength"].default_value = amb["strength"]
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixShader")
    L(lp.outputs["Is Camera Ray"], mix.inputs[0])
    L(light_bg.outputs[0], mix.inputs[1])
    L(cam_bg.outputs[0], mix.inputs[2])
    L(mix.outputs[0], out.inputs["Surface"])
    return w


def math_rad(d):
    return math.radians(d)


def sun(energy=2.75, elev=52, az=-38, color="#fff1dc", angle=2.0, shadow=True):
    """az in camera terms: 0 = behind the default camera (+y side), negative = screen-left (+x)."""
    s = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    s.data.energy = energy
    s.data.angle = math.radians(angle)
    s.data.color = hexcol(color)[:3]
    s.data.use_shadow = shadow
    a, e = math.radians(az), math.radians(elev)
    d = Vector((-math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
    s.rotation_mode = "QUATERNION"
    s.rotation_quaternion = d.to_track_quat("Z", "Y")
    try:
        s.data.shadow_maximum_resolution = float(os.environ.get("TSE_SHRES", 0.02))
    except Exception:
        pass
    _link(s)
    return s


def point(loc, color, energy=300.0, radius=0.5):
    L = bpy.data.lights.new("glow", "POINT")
    L.energy = energy
    L.color = hexcol(color)[:3]
    L.shadow_soft_size = radius
    ob = _link(bpy.data.objects.new("glow", L))
    ob.location = loc
    return ob


# ------------------------------------------------------------------ haze


def low_fog_group(lf):
    """Smooth low fog as one shared node group (strongest at the ground, thinning out with height, denser far away,
    drifting patches). No flat fog sheets, so nothing cuts a line across a character."""
    g = bpy.data.node_groups.get("low_fog")
    if g:
        return g
    g = bpy.data.node_groups.new("low_fog", "ShaderNodeTree")
    g.interface.new_socket("Fac", in_out="OUTPUT", socket_type="NodeSocketFloat")
    N, L = g.nodes, g.links
    out = N.new("NodeGroupOutput")

    def m(op, a, b=None, c=None):
        n = N.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L.new(v, n.inputs[i])
        return n.outputs[0]
    pos = N.new("ShaderNodeNewGeometry").outputs["Position"]
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(pos, sep.inputs[0])
    dist = N.new("ShaderNodeCameraData").outputs["View Distance"]
    height = m("EXPONENT", m("MULTIPLY", m("MAXIMUM", sep.outputs["Z"], 0.0), -1.0 / lf["height"]))
    far = m("SUBTRACT", 1.0, m("EXPONENT", m("MINIMUM", m("MULTIPLY", m("SUBTRACT", dist, lf["start"]), -1.0 / lf["scale"]), 0.0)))
    mp = N.new("ShaderNodeMapping")
    L.new(pos, mp.inputs["Vector"])
    mp.inputs["Scale"].default_value = (0.05, 0.08, 0.0)
    nz = N.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.0
    nz.inputs["Detail"].default_value = 2.0
    L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    patch = N.new("ShaderNodeMapRange")
    patch.interpolation_type = "SMOOTHSTEP"
    L.new(nz.outputs["Fac"], patch.inputs["Value"])
    patch.inputs["From Min"].default_value, patch.inputs["From Max"].default_value = 0.35, 0.68
    patch.inputs["To Min"].default_value, patch.inputs["To Max"].default_value = 0.3, 1.0
    L.new(m("MULTIPLY", m("MULTIPLY", m("MULTIPLY", height, far), patch.outputs[0]), lf["max"]), out.inputs[0])
    loc = mp.inputs["Location"]
    loc.default_value = (0, 0, 0)
    loc.keyframe_insert("default_value", frame=1)
    loc.default_value = (9.0, 1.0, 0)
    loc.keyframe_insert("default_value", frame=2401)
    for layer in g.animation_data.action.layers:
        for st in layer.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    fc.extrapolation = "LINEAR"
                    for kp in fc.keyframe_points:
                        kp.interpolation = "LINEAR"
    return g


def apply_haze(lk):
    """Distance haze baked into every set material (not actors, not effects): mix toward the haze colour by
    view distance, f = max * (1 - exp(-(d - start) / scale)). Cheap, anti-aliased, leaves the skybox alone."""
    hz = lk.get("haze")
    if not hz:
        return
    for m in list(bpy.data.materials):
        if not m.use_nodes or m.get("no_haze") or m.get("hazed"):
            continue
        nt = m.node_tree
        outs = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"]
        if not outs or not outs[0].inputs["Surface"].is_linked:
            continue
        o = outs[0]
        src = o.inputs["Surface"].links[0].from_socket
        cam = nt.nodes.new("ShaderNodeCameraData")
        n1 = nt.nodes.new("ShaderNodeMath")
        n1.operation = "SUBTRACT"
        nt.links.new(cam.outputs["View Distance"], n1.inputs[0])
        n1.inputs[1].default_value = hz["start"]
        n2 = nt.nodes.new("ShaderNodeMath")
        n2.operation = "MULTIPLY"
        nt.links.new(n1.outputs[0], n2.inputs[0])
        n2.inputs[1].default_value = -1.0 / hz["scale"]
        n3 = nt.nodes.new("ShaderNodeMath")
        n3.operation = "MINIMUM"
        nt.links.new(n2.outputs[0], n3.inputs[0])
        n3.inputs[1].default_value = 0.0
        n4 = nt.nodes.new("ShaderNodeMath")
        n4.operation = "EXPONENT"
        nt.links.new(n3.outputs[0], n4.inputs[0])
        n5 = nt.nodes.new("ShaderNodeMath")
        n5.operation = "MULTIPLY_ADD"     # (exp * -max) + max
        nt.links.new(n4.outputs[0], n5.inputs[0])
        n5.inputs[1].default_value = -hz["max"]
        n5.inputs[2].default_value = hz["max"]
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = hexcol(hz["color"])
        mix = nt.nodes.new("ShaderNodeMixShader")
        alphas = [n.inputs["Alpha"].links[0].from_socket for n in nt.nodes if n.type == "BSDF_PRINCIPLED" and n.inputs["Alpha"].is_linked]

        def seen(sock):      # see-through decals (chalk, cracks): fog only where there is paint, or the clear part turns grainy
            if not lk.get("low_fog") or not alphas:
                return sock
            q = nt.nodes.new("ShaderNodeMath")
            q.operation = "MULTIPLY"
            nt.links.new(sock, q.inputs[0])
            nt.links.new(alphas[0], q.inputs[1])
            return q.outputs[0]
        nt.links.new(seen(n5.outputs[0]), mix.inputs[0])
        nt.links.new(src, mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        if lk.get("low_fog") and not any(n.type == "BSDF_TRANSPARENT" for n in nt.nodes):
            lf = lk["low_fog"]
            gn = nt.nodes.new("ShaderNodeGroup")
            gn.node_tree = low_fog_group(lf)
            e2 = nt.nodes.new("ShaderNodeEmission")
            e2.inputs["Color"].default_value = hexcol(lf["color"])
            mx2 = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(seen(gn.outputs[0]), mx2.inputs[0])
            nt.links.new(mix.outputs[0], mx2.inputs[1])
            nt.links.new(e2.outputs[0], mx2.inputs[2])
            mix = mx2
        nt.links.new(mix.outputs[0], o.inputs["Surface"])
        m["hazed"] = True


def ground_fog(prefix, lk, color, strength=1.0, half=160.0,
               layers=((0.3, 0.26, 0.06), (0.9, 0.2, 0.045), (1.7, 0.14, 0.035))):
    """Low drifting fog: a few see-through noise layers near the ground (z, opacity, noise scale), sliding slowly
    forever. Shadows and silhouettes read against it. Skipped for looks without haze."""
    if not lk.get("haze") or lk.get("low_fog"):      # low_fog = the smooth kind, mixed into the materials instead
        return
    for i, (z, a, sc) in enumerate(layers):
        fm = bpy.data.materials.new(prefix + "%d" % i)
        fm.use_nodes = True
        nt = fm.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 1.0
        nz.inputs["Detail"].default_value = 3.0
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        mp.inputs["Scale"].default_value = (sc, sc * 1.6, 1.0)
        nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.42
        ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
        ramp.color_ramp.elements[1].position = 0.75
        ramp.color_ramp.elements[1].color = (a, a, a, 1)
        nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = hexcol(color)
        em.inputs["Strength"].default_value = strength
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(ramp.outputs["Color"], mix.inputs[0])
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
        try:
            fm.surface_render_method = "BLENDED"
        except Exception:
            pass
        fm["no_haze"] = True
        ob = plane(prefix + "plane%d" % i, -half, -half, half, half, z, fm)
        if ob is not None:
            ob.visible_shadow = False
            try:
                ob.visible_diffuse = ob.visible_glossy = False
            except Exception:
                pass
        # drift: slide the noise along x forever
        mp.inputs["Location"].default_value = (0, 0, 0)
        mp.inputs["Location"].keyframe_insert("default_value", frame=1)
        mp.inputs["Location"].default_value = (6.0 * (1 + i * 0.5), 1.0, 0)
        mp.inputs["Location"].keyframe_insert("default_value", frame=2401)
        ad = nt.animation_data
        if ad and ad.action:
            try:
                curves = ad.action.fcurves
            except AttributeError:
                curves = [c for l in ad.action.layers for s in l.strips for cb in s.channelbags for c in cb.fcurves]
            for fc in curves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
                fc.extrapolation = "LINEAR"


# ------------------------------------------------------------------ dressing


def voxel_pine(B, x, y, s, leaf, trunk, steps=5, rot=0.0):
    """Blocky stepped pine (slap video): a square trunk and 5 stacked square slabs getting narrower."""
    B.box((x, y, 2.0 * s), (1.6 * s, 1.6 * s, 4.0 * s), trunk, rot)
    w0, hstep = 9.0, 2.2
    for i in range(steps):
        w = w0 * (1 - i / (steps + 0.6))
        B.box((x, y, (3.2 + hstep * (i + 0.5)) * s), (w * s, w * s, hstep * s), leaf, rot)
    B.box((x, y, (3.2 + hstep * steps + 0.8) * s), (1.4 * s, 1.4 * s, 1.6 * s), leaf, rot)


def lowpoly_pine(B, x, y, s, leaf, trunk, rot=0.0):
    """Low-poly suburban pine (groceries video): 3 stacked 7-sided cones on a short trunk."""
    B.cone((x, y, 0), 0.45 * s, 0.38 * s, 2.0 * s, trunk, 6, rot)
    for i, (r, z0, h) in enumerate(((2.9, 1.6, 4.2), (2.3, 3.8, 3.8), (1.6, 5.9, 3.6))):
        B.cone((x, y, z0 * s), r * s, 0.0, h * s, leaf, 7, rot + i * 0.4)


def stepped_wall(B, x0, y, length, base_h, material, depth=4.0, yaw=0.0, rng=None, w=(2.5, 4.5)):
    """Row of tall blocks of varying height side by side (the lavender pillars in the slap video)."""
    rng = rng or random.Random(1)
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    u = 0.0
    while u < length:
        bw = rng.uniform(*w)
        h = base_h * rng.uniform(0.55, 1.25)
        cx, cy = x0 + c * (u + bw / 2), y + s * (u + bw / 2)
        B.box((cx, cy, h / 2), (bw, depth * rng.uniform(0.8, 1.2), h), material, yaw)
        u += bw


def ring(rng, r0, r1, n, fn, a0=0.0, a1=2 * math.pi):
    for i in range(n):
        a = rng.uniform(a0, a1)
        r = rng.uniform(r0, r1)
        fn(math.cos(a) * r, math.sin(a) * r, i)


def _clear(x, y, r=14.0):
    """Keep the acting area (origin) free."""
    return math.hypot(x, y) > r


def _behind_ok(x, y):
    """Near dressing must not stand between the default camera (+y, up to ~40 studs out) and the actors."""
    return _lane_ok(x, y, 16.0, 22.0)


def _lane_ok(x, y, half=9.0, r0=22.0):
    """Outside the action radius and outside a lane toward the default camera (+y, az 0)."""
    if math.hypot(x, y) < r0:
        return False
    return not (y > 0 and abs(x) < half + 0.15 * y)


def _midground(B, rng, night):
    """Small Roblox builds between the action and the tree wall: little block houses with pyramid roofs, crate
    stacks, low walls, lamp posts, a spawn pad."""
    if night:
        wallc = [mat("mg_wall%d" % i, c, 0.7) for i, c in enumerate(("#8e88c4", "#7a76a8", "#a69ee0"))]
        roofc = [mat("mg_roof%d" % i, c, 0.7) for i, c in enumerate(("#5a3a6a", "#3a4a6a"))]
    else:
        wallc = [mat("mg_wall%d" % i, c, 0.7) for i, c in enumerate(("#f5f0e6", "#f2c14e", "#7cc3e8", "#e8a0b4",
                                                                      "#b9b5d9"))]
        roofc = [mat("mg_roof%d" % i, c, 0.7) for i, c in enumerate(("#c4473a", "#3b6fb6", "#6b4630"))]
    crate = mat("mg_crate", "#a8743e" if not night else "#7a5a3e", 0.8)
    stone = mat("mg_stone", "#a3a2a5" if not night else "#6e6c88", 0.75)
    lamp = emit_mat("mg_lamp", "#ffe2a0" if not night else "#ff9ae8", 4.0)
    placed = []

    def spot(r0, r1, pad):
        for _ in range(60):
            a = rng.uniform(0, 2 * math.pi)
            r = rng.uniform(r0, r1)
            x, y = math.cos(a) * r, math.sin(a) * r
            if not _lane_ok(x, y):
                continue
            if 0 < x < 50 and -40 < y < -22:
                continue
            if all(math.hypot(x - px, y - py) > pad + pp for px, py, pp in placed):
                placed.append((x, y, pad))
                return x, y
        return None

    for i in range(7):                      # block houses
        p = spot(28, 58, 7)
        if not p:
            continue
        x, y = p
        w, d, h = rng.uniform(7, 11), rng.uniform(7, 10), rng.uniform(5, 7)
        yaw = rng.choice((0, 15, 30, 45, 60, 90))
        B.box((x, y, h / 2), (w, d, h), rng.choice(wallc), yaw)
        B.cone((x, y, h), max(w, d) * 0.78, 0.0, rng.uniform(3, 4.5), rng.choice(roofc), 4,
               math.radians(yaw + 45))
        B.box((x, y, 1.6), (1.8, d + 0.1, 3.2), stone, yaw)          # door strip
    for i in range(8):                      # crate stacks
        p = spot(23, 50, 3)
        if not p:
            continue
        x, y = p
        for k in range(rng.randint(2, 4)):
            B.box((x + rng.uniform(-1.2, 1.2), y + rng.uniform(-1.2, 1.2), 1.0 + 2.0 * (k // 2)), (2, 2, 2), crate,
                  rng.uniform(0, 90))
    for i in range(6):                      # low walls
        p = spot(24, 55, 5)
        if not p:
            continue
        x, y = p
        B.box((x, y, 1.0), (rng.uniform(7, 12), 1.0, 2.0), stone, rng.uniform(0, 180))
    for i in range(8):                      # lamp posts
        p = spot(23, 55, 2)
        if not p:
            continue
        x, y = p
        B.box((x, y, 4.0), (0.45, 0.45, 8.0), stone)
        B.box((x, y, 8.4), (1.0, 1.0, 1.0), lamp)
    p = spot(24, 40, 5)                     # spawn pad
    if p:
        B.box((p[0], p[1], 0.2), (6, 6, 0.4), stone)


def _models():
    sys.path.insert(0, os.path.join(ROOT, "blender"))
    import props as rbx_props   # blender/props.py: converted Roblox models (reused, not modified)
    return rbx_props


# ------------------------------------------------------------------ sets


def _baseplate_set(rng, night):
    bp = baseplate()
    if night:
        bp.data.materials[0]["no_haze"] = True     # slap: the lime floor stays bright to the horizon
    B = Batch("set")
    if night:
        leaf, trunk = mat("leaf", "#2c3e37", 0.85), mat("trunk", "#6a1c24", 0.8)
        pillar, pillar2 = mat("pillar", "#a69ee0", 0.7), mat("pillar2", "#8e88c4", 0.7)
    else:
        leaf, trunk = mat("leaf", "#3f9c3c", 0.8), mat("trunk", "#6b4630", 0.8)
        pillar, pillar2 = mat("pillar", "#b9b5d9", 0.7), mat("pillar2", "#a3a2a5", 0.7)
    # a wall of stepped pillars on screen-left (+x) and behind-left, like the slap arena
    stepped_wall(B, 9.0, -30.0, 34.0, 16.0, pillar, depth=6.0, yaw=0, rng=rng, w=(4.0, 8.0))
    stepped_wall(B, 44.0, -30.0, 40.0, 18.0, pillar2, depth=6.0, yaw=90, rng=rng, w=(4.0, 8.0))
    stepped_wall(B, -40.0, 60.0, 50.0, 18.0, pillar, depth=6.0, yaw=-60, rng=rng, w=(4.0, 8.0))
    stepped_wall(B, -70.0, -50.0, 40.0, 22.0, pillar2, depth=6.0, yaw=20, rng=rng, w=(4.0, 8.0))
    # mid-ground 24-60 studs (clear 22-stud radius around the action, a narrow lane toward the default camera):
    # voxel pines + small Roblox builds, so wides and cameras 30-45 studs out never see bare floor
    for i in range(46):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(26, 60) if i < 30 else rng.uniform(60, 92)
        x, y = math.cos(a) * r, math.sin(a) * r
        if 0 < x < 50 and -40 < y < -6:
            continue            # leave the pillar wall readable (screen-left of the default camera)
        if not _lane_ok(x, y, 11.0):
            continue
        voxel_pine(B, x, y, rng.uniform(1.1, 1.9), leaf, trunk, rot=rng.uniform(-0.3, 0.3))
    _midground(B, rng, night)
    for i in range(90):         # far ring (hazed): fills the horizon everywhere
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(95, 220)
        voxel_pine(B, math.cos(a) * r, math.sin(a) * r, rng.uniform(2.0, 3.6), leaf, trunk)
    if not night:
        cols = ["#f2c14e", "#e86a5c", "#7cc3e8", "#b58be0", "#f5f0e6", "#8fd18b"]
        cm = [mat("bldg%d" % i, c, 0.7) for i, c in enumerate(cols)]
        for i in range(26):
            a = rng.uniform(0, 2 * math.pi)
            r = rng.uniform(140, 260)
            B.box((math.cos(a) * r, math.sin(a) * r, 0), (rng.uniform(12, 26), rng.uniform(12, 26),
                                                          2 * rng.uniform(14, 40)), rng.choice(cm), rng.uniform(0, 90))
    B.build()
    if night:
        # neon glows: a pink gem + magenta lamps that tint the floor (Future-style local lights)
        gem = emit_mat("gem", "#ff4fd8", 6.0)
        for (x, y) in ((-14.0, -16.0), (18.0, 22.0), (-26.0, 10.0)):
            g = box("gem", (x, y, 1.4), (0.9, 0.9, 1.3), gem, yaw=45, bevel=0)
            g.rotation_euler[0] = math.radians(45)
            g.visible_shadow = False
            point((x, y, 1.6), "#ff5ae0", 900.0, 0.3)


def _driveway_set(rng):
    """Suburban driveway. Actors around the origin on the driveway, facing +y (camera side). The house is behind
    them (-y), the street in front (+y)."""
    Bm = Batch("ground")
    lawn = grass_mat("lawn")
    concrete = concrete_mat("concrete", "#bdb6c0")
    asphalt = asphalt_mat("asphalt")
    sidewalk = concrete_mat("sidewalk", "#d0cdd4")
    mulch = _noise_mat("mulch", "#6a3626", "#7d4430", scale=90.0, rough=0.95, bump=0.4)
    yellow = mat("yline", "#f2c230", 0.6)
    white = mat("white", "#f4f4f2", 0.55)
    plane("lawn", -900, -900, 900, 900, 0.0, lawn)
    # driveway: from the garage (y=-26) to the road (y=26), x -8..8
    Bm.box((0.0, 0.0, 0.04), (17.0, 54.0, 0.08), concrete)
    # walk to the front door
    Bm.box((16.0, -18.0, 0.04), (3.0, 12.0, 0.08), concrete)
    # sidewalk, curb, road (double yellow), far sidewalk
    Bm.box((0.0, 24.0, 0.06), (900.0, 5.0, 0.12), sidewalk)
    Bm.box((0.0, 37.0, 0.03), (900.0, 21.0, 0.06), asphalt)
    Bm.box((0.0, 36.75, 0.07), (900.0, 0.25, 0.02), yellow)
    Bm.box((0.0, 37.25, 0.07), (900.0, 0.25, 0.02), yellow)
    Bm.box((0.0, 26.75, 0.07), (900.0, 0.3, 0.02), white)
    Bm.box((0.0, 47.25, 0.07), (900.0, 0.3, 0.02), white)
    Bm.box((0.0, 50.0, 0.06), (900.0, 5.0, 0.12), sidewalk)
    # mulch beds along the house front
    Bm.box((25.5, -27.5, 0.05), (30.0, 3.0, 0.1), mulch)
    Bm.box((-14.0, -30.0, 0.05), (6.0, 8.0, 0.1), mulch)
    Bm.build()
    # ---- the house: a garage block with a front-facing brick gable (groceries f91) + a living wing on screen-left
    brick = _brick_mat()
    trim = mat("trim", "#f2f0ec", 0.6)
    roofm = _noise_mat("roof", "#4f4a52", "#5d5860", scale=120.0, rough=0.9, bump=0.3)
    door = mat("door", "#7a3a2a", 0.6)
    glass = mat("glass", "#9cc8e8", 0.12, emit=0.15, spec=0.8)
    y0 = -26.0
    H = Batch("house")
    gw, gd, gh, pitch = 21.0, 26.0, 11.0, math.radians(32)
    H.box((0.0, y0 - gd / 2, gh / 2), (gw, gd, gh), brick)
    ww, wd, wh = 30.0, 22.0, 10.0                     # wing: x 10.5 .. 40.5, set back 3 studs
    H.box((gw / 2 + ww / 2, y0 - 3 - wd / 2, wh / 2), (ww, wd, wh), brick)
    H.build()
    # garage gable (front + back) and its roof (ridge along y)
    rise = gw / 2 * math.tan(pitch)
    for yy in (y0 + 0.01, y0 - gd - 0.01):
        me = bpy.data.meshes.new("gable")
        me.from_pydata([(gw / 2, yy, gh), (-gw / 2, yy, gh), (0.0, yy, gh + rise)], [], [(0, 1, 2)])
        me.materials.append(brick)
        _link(bpy.data.objects.new("gable", me))
    slab = gw / 2 / math.cos(pitch) + 1.0
    for side in (-1, 1):
        r = box("roof", (side * (gw / 4 + 0.25), y0 - gd / 2, gh + rise / 2 + 0.45), (slab, gd + 1.6, 0.6), roofm, bevel=0)
        r.rotation_euler[1] = side * pitch
    # wing roof (ridge along x, slopes front/back)
    wrise = wd / 2 * math.tan(math.radians(26))
    wslab = wd / 2 / math.cos(math.radians(26)) + 1.0
    for side in (-1, 1):
        r = box("roof", (gw / 2 + ww / 2 + 0.5, y0 - 3 - wd / 2 + side * (wd / 4 + 0.2), wh + wrise / 2 + 0.4),
                (ww + 1.0, wslab, 0.6), roofm, bevel=0)
        r.rotation_euler[0] = -side * math.radians(26)
    for xx in (gw / 2 + ww + 0.01,):
        me = bpy.data.meshes.new("gable")
        me.from_pydata([(xx, y0 - 3, wh), (xx, y0 - 3 - wd, wh), (xx, y0 - 3 - wd / 2, wh + wrise)], [], [(0, 1, 2)])
        me.materials.append(brick)
        _link(bpy.data.objects.new("gable", me))
    # garage door: white panels in a trim frame, a row of small windows, white fascia along the gable
    G = Batch("garage")
    G.box((0.0, y0 + 0.15, 4.45), (17.2, 0.3, 8.9), trim)
    gdoor = mat("garage_door", "#ececea", 0.45)
    for k in range(4):
        G.box((0.0, y0 + 0.35, 0.95 + k * 2.05), (16.0, 0.25, 1.85), gdoor)
    for k in range(4):
        G.box((-5.7 + k * 3.8, y0 + 0.5, 7.0), (3.0, 0.12, 0.85), glass)
    G.box((0.0, y0 + 0.2, gh + 0.2), (gw + 0.4, 0.4, 0.4), trim)
    # wing: front door, two windows with sills
    wy = y0 - 3 + 0.01
    G.box((16.0, wy + 0.2, 3.6), (4.2, 0.3, 7.4), trim)
    G.box((16.0, wy + 0.35, 3.4), (3.4, 0.3, 6.8), door)
    for wx in (24.0, 34.0):
        G.box((wx, wy + 0.2, 5.6), (6.4, 0.3, 4.8), trim)
        G.box((wx, wy + 0.4, 5.6), (5.6, 0.25, 4.0), glass)
        G.box((wx, wy + 0.55, 5.6), (0.3, 0.12, 4.0), trim)
        G.box((wx, wy + 0.3, 3.0), (7.0, 0.8, 0.4), trim)
    G.build()
    # ---- models: bushes on the mulch, houses next door / across the street / far rows, lamps
    P = _models()
    BUSH, BUSH2, LAMP = "1353190583", "5003870763", "15077974482"
    HOUSES = ["8881398029", "9870718323", "8990504731"]
    for bx in (20, 29, 38):
        P.place(BUSH if bx % 2 else BUSH2, (bx, -27.5, 0.1), yaw=bx * 17, scale=0.42)
    P.place(BUSH2, (-14.0, -29.0, 0.1), yaw=40, scale=0.5)

    def house_row(y, yaw, xs, scale=1.0, cheap=False):
        for i, x in enumerate(xs):
            mid = HOUSES[(i + int(abs(y))) % len(HOUSES)]
            r = P.place(mid, (x, y, 0), yaw=yaw, scale=scale)
            if cheap:
                for o in [r] + list(r.children_recursive):
                    try:
                        o.visible_shadow = False
                    except Exception:
                        pass

    house_row(-46.0, 0, (-75.0, 70.0, -130.0, 125.0))                       # next door (beside our house)
    house_row(78.0, 180, (-60.0, -10.0, 40.0, 90.0, -110.0, 140.0))          # across the street
    house_row(-120.0, 0, (-160.0, -100.0, -40.0, 20.0, 80.0, 140.0, 200.0), 1.1, cheap=True)
    house_row(170.0, 180, (-170.0, -100.0, -30.0, 40.0, 110.0, 180.0), 1.1, cheap=True)
    for lx in (-40.0, 30.0, 95.0, -105.0):
        P.place(LAMP, (lx, 22.0, 0.12), yaw=180, scale=0.9)
    for lx in (-70.0, 0.0, 65.0):
        P.place(LAMP, (lx, 52.0, 0.12), yaw=0, scale=0.9)
    # ---- pines: yard edges, behind the houses, far rings (all hazed with distance)
    T = Batch("pines")
    leaf, trunk = mat("pine", "#2f6b48", 0.85), mat("pine_trunk", "#5a3a28", 0.9)
    for (x, y, s) in ((-40.0, -12.0, 1.6), (38.0, -8.0, 1.5), (-52.0, 14.0, 1.3), (46.0, 12.0, 1.4),
                      (-8.0, 64.0, 1.5), (34.0, 62.0, 1.3), (-48.0, 63.0, 1.6), (-20.0, -66.0, 2.2),
                      (24.0, -70.0, 2.4), (60.0, -64.0, 2.0), (-60.0, -70.0, 2.3)):
        lowpoly_pine(T, x, y, s, leaf, trunk, rot=rng.uniform(0, 1))
    for i in range(120):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(110, 320)
        lowpoly_pine(T, math.cos(a) * r, math.sin(a) * r, rng.uniform(2.0, 3.6), leaf, trunk, rot=rng.uniform(0, 1))
    T.build()


SCHOOL_SETS = ("school_hall", "cafeteria", "bedroom", "park", "school_front")


def build(name, scene, look=None):
    rng = random.Random(7)
    lk = look or look_for(name)
    night = lk["name"] == "night" or bool(lk.get("night"))
    sky(scene, "night" if night else "day", lk)
    s = lk["sun"]
    if s["energy"] > 0:
        sun(s["energy"], s["elev"], s["az"], s["color"], s["angle"], s.get("shadow", True))
    base = name[:-6] if name.endswith("_night") and name != "baseplate_night" else name
    if base == "driveway":
        _driveway_set(rng)
    elif base in SCHOOL_SETS:
        import sets_school
        sets_school.build(base, rng, lk)
    elif os.path.exists(os.path.join(HERE, "setlib", base + ".py")):
        # saved sets: render/setlib/<name>.py with build(rng, lk) (+ <name>.json metadata for core/setinfo.py)
        import importlib.util
        spec = importlib.util.spec_from_file_location("setlib_" + base, os.path.join(HERE, "setlib", base + ".py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.build(rng, lk)
    else:
        _baseplate_set(rng, night)
    return dict(night=night, look=lk)


def finish(lk):
    """Call after the set and the scene props exist (before actors): haze on everything built so far."""
    apply_haze(lk)


# ------------------------------------------------------------------ cutaways (indoor sets)
# A wall group is hidden on every frame the camera is behind it (outside the room), like a sitcom set, so any
# shot angle works indoors. Register: cutaway(objs, point_on_wall, inward_normal).
CUTAWAYS = []


def cutaway(objs, p, n, margin=0.25):
    CUTAWAYS.append(dict(objs=[o for o in objs if o is not None], p=p, n=n, m=margin))


def _all_children(ob):
    out = [ob]
    for c in ob.children:
        out += _all_children(c)
    return out


OCCLUDERS = []


def occluder(objs, pad=0.15):
    """Free-standing props (tables, benches, lamps, bins): hidden on frames where they stand between the camera
    and the shot's subject (segment camera -> target crosses their box), so a prop never blocks the hero."""
    objs = [o for o in objs if o is not None]
    bpy.context.view_layer.update()
    lo, hi = [1e9] * 3, [-1e9] * 3
    for o in objs:
        for oo in _all_children(o):
            if oo.type != "MESH":
                continue
            for c in oo.bound_box:
                w = oo.matrix_world @ Vector(c)
                for i in range(3):
                    lo[i], hi[i] = min(lo[i], w[i] - pad), max(hi[i], w[i] + pad)
    if lo[0] < hi[0]:
        OCCLUDERS.append(dict(objs=objs, lo=lo, hi=hi))


def _seg_hits_box(a, b, lo, hi):
    t0, t1 = 0.0, 1.0
    for i in range(3):
        d = b[i] - a[i]
        if abs(d) < 1e-9:
            if a[i] < lo[i] or a[i] > hi[i]:
                return False
            continue
        u0, u1 = (lo[i] - a[i]) / d, (hi[i] - a[i]) / d
        if u0 > u1:
            u0, u1 = u1, u0
        t0, t1 = max(t0, u0), min(t1, u1)
        if t0 > t1:
            return False
    return True


MOVERS = []      # animated props (turkeys, vehicles): dict(objs, keys [(t, x, y, z)], half=(hx, hy, hz))


def _mover_pos(keys, t):
    if t <= keys[0][0]:
        return keys[0][1:4]
    for a, b in zip(keys, keys[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-6, b[0] - a[0])
            return tuple(a[i] + (b[i] - a[i]) * u for i in (1, 2, 3))
    return keys[-1][1:4]


def update_movers(t, cam_pos, target):
    if not MOVERS or target is None:
        return
    d = [target[i] - cam_pos[i] for i in range(3)]
    n = max(1e-6, sum(v * v for v in d) ** 0.5)
    end = [target[i] - d[i] / n * 2.4 for i in range(3)]
    for m in MOVERS:
        x, y, z = _mover_pos(m["keys"], t)
        hx, hy, hz = m["half"]
        lo, hi = (x - hx, y - hy, z), (x + hx, y + hy, z + 2 * hz)
        if ((x - target[0]) ** 2 + (y - target[1]) ** 2) ** 0.5 < 3.0:
            m["blocked"] = False                  # it IS the shot's subject: always visible
            continue
        near = sum((cam_pos[i] - (x, y, z + hz)[i]) ** 2 for i in range(3)) ** 0.5 < 5.0
        block = near or _seg_hits_box(cam_pos, end, lo, hi)
        if block:
            for o in m["objs"]:
                o.hide_render = True
        m["blocked"] = block


def occluder_blocks(g, cam_pos, target):
    d = [target[i] - cam_pos[i] for i in range(3)]
    n = max(1e-6, sum(v * v for v in d) ** 0.5)
    end = [target[i] - d[i] / n * 1.2 for i in range(3)]
    return _seg_hits_box(cam_pos, end, g["lo"], g["hi"])


def mover_blocks(m, t, cam_pos, target):
    x, y, z = _mover_pos(m["keys"], t)
    if ((x - target[0]) ** 2 + (y - target[1]) ** 2) ** 0.5 < 3.0:
        return False
    hx, hy, hz = m["half"]
    if sum((cam_pos[i] - (x, y, z + hz)[i]) ** 2 for i in range(3)) ** 0.5 < 5.0:
        return True
    d = [target[i] - cam_pos[i] for i in range(3)]
    n = max(1e-6, sum(v * v for v in d) ** 0.5)
    end = [target[i] - d[i] / n * 2.4 for i in range(3)]
    return _seg_hits_box(cam_pos, end, (x - hx, y - hy, z), (x + hx, y + hy, z + 2 * hz))


SHOT_HIDE = {}   # ("occ"|"mov", index, cut) -> True: precomputed per shot by precompute_shot_hides()


def precompute_shot_hides(frames, fps):
    SHOT_HIDE.clear()
    for i, fr in enumerate(frames):
        cam, cut = fr["cam"], fr.get("cut", 0)
        tg = cam.get("target")
        if tg is None:
            continue
        for gi, g in enumerate(OCCLUDERS):
            if ("occ", gi, cut) not in SHOT_HIDE and occluder_blocks(g, cam["pos"], tg):
                SHOT_HIDE[("occ", gi, cut)] = True
        for mi, m in enumerate(MOVERS):
            if ("mov", mi, cut) not in SHOT_HIDE and mover_blocks(m, i / fps, cam["pos"], tg):
                SHOT_HIDE[("mov", mi, cut)] = True


def apply_shot_hides(cut, t):
    for gi, g in enumerate(OCCLUDERS):
        hide = SHOT_HIDE.get(("occ", gi, cut), False)
        for o in g["objs"]:
            for oo in _all_children(o):
                oo.hide_render = hide
    for mi, m in enumerate(MOVERS):
        vis = True
        for tv, v in (m.get("vis") or []):
            if t + 1e-6 >= tv:
                vis = v
        hide = (not vis) or SHOT_HIDE.get(("mov", mi, cut), False)
        for o in m["objs"]:
            o.hide_render = hide


def update_cutaways(cam_pos, target=None):
    if target is not None and OCCLUDERS and not SHOT_HIDE and False:
        d = [target[i] - cam_pos[i] for i in range(3)]
        n = max(1e-6, sum(v * v for v in d) ** 0.5)
        end = [target[i] - d[i] / n * 1.2 for i in range(3)]       # stop short of the subject itself
        for g in OCCLUDERS:
            hide = _seg_hits_box(cam_pos, end, g["lo"], g["hi"])
            for o in g["objs"]:
                for oo in _all_children(o):
                    oo.hide_render = hide
    for g in CUTAWAYS:
        d = sum((cam_pos[i] - g["p"][i]) * g["n"][i] for i in range(3))
        hide = d < g["m"]
        for o in g["objs"]:
            for oo in _all_children(o):
                oo.hide_render = hide


def _sign(p, fps):
    """Floating sign (plan "signs"): bold text on a dark rounded panel, facing the +y camera side, pops in."""
    import sets_school
    x, y, z = p["pos"]
    sz = p.get("size", 1.0)
    root = bpy.data.objects.new("sign", None)
    bpy.context.scene.collection.objects.link(root)
    txt = str(p["text"])
    w = max(2.0, 0.85 * len(txt) * sz + 1.0)
    pan = box("sign_panel", (0, 0, 0), (w, 0.25, 1.7 * sz), emit_mat("sign_panel", "#111827", 1.0), bevel=0.35)
    pan.parent = root
    rim = box("sign_rim", (0, -0.03, 0), (w + 0.3, 0.2, 1.7 * sz + 0.3), emit_mat("sign_rim", p.get("color", "#facc15"), 1.5),
              bevel=0.4)
    rim.parent = root
    t = sets_school.text(txt, (0, 0.2, -0.45 * sz), 1.15 * sz, "#ffffff", emit=2.5)
    t.parent = root
    root.location = (x, y, z)
    s0 = p.get("show", 0.0)
    for (tt, sc) in ((max(0.0, s0 - 0.01), 0.001), (s0, 0.2), (s0 + 0.12, 1.2), (s0 + 0.22, 1.0)):
        root.scale = (sc, sc, sc)
        root.keyframe_insert("scale", frame=int(round(tt * fps)) + 1)
    return root


def prop(p, fps=24):
    if p.get("kind") == "sign":
        r = _sign(p, fps)
        obs = _all_children(r)
        for o in obs:
            o.hide_render = not p["vis"][0][1]
            o.keyframe_insert("hide_render", frame=0)
            for t, v in p["vis"]:
                o.hide_render = not v
                o.keyframe_insert("hide_render", frame=int(round(t * fps)) + 1)
        return r
    if p.get("kind") in ("model", "bus", "turkey", "lib"):
        x, y, z = p.get("pos", (0, 0, 0))
        if p.get("kind") == "lib":                    # prop library (render/proplib.py, core/propinfo.py)
            import proplib
            r = proplib.build(p["prop"])
            r.location = (x, y, z)
            r.rotation_euler = (0, 0, math.radians(p.get("yaw", 0)))
            sc = p.get("scale", 1.0)
            r.scale = (sc, sc, sc)
        elif p.get("kind") == "bus":
            import sets_school
            r = sets_school.school_bus((x, y, z), p.get("yaw", 0))
        elif p.get("kind") == "turkey":
            import creatures
            if creatures.is_bug(p.get("style", "turkey")):        # cooties bugs (render/creatures.py)
                r = creatures.build(p["style"], (x, y, z), p.get("yaw", 0), p.get("scale", 1.0))
            else:
                import sets_school
                r = sets_school.turkey((x, y, z), p.get("yaw", 0), p.get("scale", 1.0), p.get("style", "turkey"))
        else:
            r = _models().place(p["id"], (x, y, z), yaw=p.get("yaw", 0), scale=p.get("scale", 1.0),
                                shadows=p.get("shadows", True))
        for key in p.get("path", []):         # animated prop: keys (t, x, y, yaw[, z, pitch]), linear between
            t, px, py, pyaw = key[:4]
            pz = key[4] if len(key) > 4 else z
            pitch = key[5] if len(key) > 5 else 0.0
            r.location = (px, py, pz)
            r.rotation_euler = (math.radians(pitch), 0, math.radians(pyaw))
            f = int(round(t * fps)) + 1
            r.keyframe_insert("location", frame=f)
            r.keyframe_insert("rotation_euler", frame=f)
            if len(key) > 6:                  # 7th value: scale (creatures that grow / shrink)
                r.scale = (key[6],) * 3
                r.keyframe_insert("scale", frame=f)
        wings = [o for o in _all_children(r) if o.name.startswith("bugwing")]
        if wings and p.get("path"):           # buzzing wings: flap on every frame of the path
            t_end = p["path"][-1][0]
            rate = p.get("flap", 7.0)
            for i in range(int(t_end * fps) + 2):
                for w in wings:
                    sx = w.get("side", 1)
                    w.rotation_euler = (0, math.radians(-sx * (30 + 25 * math.sin(i / fps * 2 * math.pi * rate))),
                                        math.radians(sx * 10))           # V-shaped, beating around 30 deg up
                    w.keyframe_insert("rotation_euler", frame=i + 1)
        keyp = [o for o in _all_children(r) if o.name.startswith("hush_key")]
        if keyp and p.get("path"):            # the Hush's wind-up key turns; key_spin [[t, deg/s], ...] (0 = stopped)
            ks = p.get("key_spin") or [[0.0, 140.0]]
            t_end = p["path"][-1][0]
            ang = math.radians(40)

            def _rate(t):
                if t <= ks[0][0]:
                    return ks[0][1]
                for (ta, va), (tb, vb) in zip(ks, ks[1:]):
                    if ta <= t <= tb:
                        return va + (vb - va) * (t - ta) / max(1e-6, tb - ta)
                return ks[-1][1]
            for i in range(int(t_end * fps) + 2):
                ang += math.radians(_rate(i / fps)) / fps
                for o in keyp:
                    o.rotation_euler = (0, ang, 0)
                    o.keyframe_insert("rotation_euler", frame=i + 1)
        lads = [o for o in _all_children(r) if o.name == "truckladder" or o.name.startswith("truckladder.")]
        if lads:                              # LOOK UP fire truck: the ladder raises by "ladder" [[t, deg], ...]
            lk = p.get("ladder") or [[0.0, 0.0]]
            for o in lads:
                for t, deg in lk:
                    o.rotation_euler = (math.radians(deg), 0, 0)
                    o.keyframe_insert("rotation_euler", frame=int(round(t * fps)) + 1)
        if p.get("path") and any(o.name.startswith("lisleg_") for o in _all_children(r)):
            _listener_anim(r, p, fps)
        if p.get("path") and any(o.name.startswith("sitter_head") for o in _all_children(r)):
            _sitter_anim(r, p, fps)
        if p.get("kind") == "turkey" and p.get("path"):
            sc = p.get("scale", 1.0) * (p.get("size_mult", 1.0))
            MOVERS.append(dict(objs=_all_children(r), keys=[(k[0], k[1], k[2], k[4] if len(k) > 4 else z)
                                                             for k in p["path"]], half=(1.6 * sc, 1.6 * sc, 1.9 * sc),
                               vis=p.get("vis")))
        if p.get("vis") and p.get("kind") != "turkey":   # timed visibility keys (turkeys: per-frame, see MOVERS)
            obs = _all_children(r)
            for o in obs:
                o.hide_render = not p["vis"][0][1]
                o.keyframe_insert("hide_render", frame=0)
                for t, v in p["vis"]:
                    o.hide_render = not v
                    o.keyframe_insert("hide_render", frame=int(round(t * fps)) + 1)
                pass                           # constant interpolation is set by blender_render's final pass
        return r
    if p.get("kind", "box") == "box":
        sx, sy, sz = p["size"]
        x, y, z = p["pos"]
        return box(p.get("name") or "prop", (x, y, z + sz / 2), (sx, sy, sz), mat("prop", p.get("color", "#a3a2a5")),
                   p.get("yaw", 0), bevel=p.get("bevel", 0.05))


# ------------------------------------------------------------------ effects
# Every effect is keyed on every frame it lives (no interpolation surprises), hidden outside its life.


def _key_life(ob, f0, f1):
    ob.hide_render = True
    ob.keyframe_insert("hide_render", frame=max(0, f0 - 1))
    ob.hide_render = False
    ob.keyframe_insert("hide_render", frame=f0)
    ob.hide_render = True
    ob.keyframe_insert("hide_render", frame=f1 + 1)


def _star_mesh(name, inner=0.16):
    """Flat 4-point star in XY (points at +-1), facing +Z."""
    v = [(0, 0, 0)]
    for k in range(8):
        a = math.pi / 2 * (k / 2)
        r = 1.0 if k % 2 == 0 else inner
        a = math.pi / 4 * k
        v.append((r * math.cos(a), r * math.sin(a), 0))
    f = [(0, 1 + k, 1 + (k + 1) % 8) for k in range(8)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    return me


def _billboard(ob):
    cam = bpy.context.scene.camera
    if cam is None:
        return
    c = ob.constraints.new("TRACK_TO")
    c.target = cam
    c.track_axis = "TRACK_Z"
    c.up_axis = "UP_Y"


def _ease_out(u):
    return 1 - (1 - u) ** 3


def build_effects(data):
    fps = data["fps"]
    rng = random.Random(3)
    puff = mat("puff", "#eeeae6", rough=1.0, emit=0.35, spec=0.1)
    puff["no_haze"] = True
    spark = emit_mat("sparkle", "#ffffff", 9.0)
    arcs = emit_mat("impact", "#ffffff", 2.2, alpha=0.85)
    star_me = None
    k = fps / 30.0            # effect timings are in 30-fps frames
    for e in data.get("effects", []):
        kind = e["kind"]
        f0 = int(round(e["t"] * fps)) + 1
        if kind == "dust":
            n, size = e.get("n", 7), e.get("size", 0.55)
            spread = e.get("spread", 2.0)
            dur = max(4, int(round(e.get("dur", 0.45) * fps)))
            for i in range(n):
                bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
                ob = bpy.context.object
                bpy.ops.object.shade_smooth()
                ob.data.materials.append(puff)
                ob.visible_shadow = False
                a = 2 * math.pi * i / n + rng.uniform(-0.35, 0.35)
                dirv = Vector((math.cos(a), math.sin(a), 0))
                p0 = Vector(e["pos"]) + dirv * 0.45 + Vector((0, 0, 0.25))
                p1 = p0 + dirv * spread * rng.uniform(0.75, 1.15) + Vector((0, 0, rng.uniform(0.35, 0.8)))
                sz = size * rng.uniform(0.75, 1.2)
                _key_life(ob, f0, f0 + dur)
                for f in range(f0, f0 + dur + 1):
                    u = (f - f0) / dur
                    ob.location = p0.lerp(p1, _ease_out(u))
                    grow = min(1.0, 0.45 + u / 0.25 * 0.55)
                    shrink = 1.0 if u < 0.45 else max(0.0, 1 - (u - 0.45) / 0.55) ** 1.5
                    s = sz * grow * shrink
                    ob.scale = (s, s, s * 0.8)
                    ob.keyframe_insert("location", frame=f)
                    ob.keyframe_insert("scale", frame=f)
        elif kind == "swing":         # ring a hanging thing (the Vane bell): {"obj": "vn_bell_pivot", "amp": 28, "dur": 3.5}
            ob = bpy.data.objects.get(e.get("obj", "vn_bell_pivot"))
            if ob is not None:
                amp, dur, per = math.radians(e.get("amp", 28.0)), e.get("dur", 3.5), e.get("period", 1.3)
                axis = 1 if e.get("axis", "y") == "y" else 0
                n = int(dur * fps)
                for i in range(n + 2):
                    t = i / fps
                    env = min(1.0, t / 0.25) * max(0.0, 1.0 - max(0.0, t - dur * 0.45) / (dur * 0.55))
                    r = [0.0, 0.0, 0.0]
                    r[axis] = amp * env * math.sin(2 * math.pi * t / per)
                    ob.rotation_euler = r
                    ob.keyframe_insert("rotation_euler", frame=f0 + i)
                ob.rotation_euler = (0, 0, 0)
                ob.keyframe_insert("rotation_euler", frame=max(0, f0 - 1))
        elif kind == "sparkle":
            n = e.get("n", 1)
            area = e.get("area", 0.0)
            hold = max(1, int(round(e.get("hold", 3) * k)))
            every = e.get("every", 4.5) * k
            if star_me is None:
                star_me = _star_mesh("star")
                star_me.materials.append(spark)
            for i in range(n):
                fs = f0 + int(round(i * every + (rng.uniform(-1, 1) * k if i else 0)))
                ob = _link(bpy.data.objects.new("sparkle", star_me))
                ob.visible_shadow = False
                _billboard(ob)
                off = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * area if i else Vector()
                ob.location = Vector(e["pos"]) + off
                sz = e.get("size", 0.8) * (rng.uniform(0.6, 1.1) if i else 1.0)
                # pop in at full size, hold, shrink out over 2 frames
                seq = [1.0] * hold + [0.55, 0.22]
                _key_life(ob, fs, fs + len(seq) - 1)
                for j, sc in enumerate(seq):
                    ob.scale = (sz * sc, sz * sc, sz * sc)
                    ob.keyframe_insert("scale", frame=fs + j)
        elif kind == "impact":
            nlines = e.get("n", 7)
            rad = e.get("radius", 1.6)
            frames = max(1, int(round(e.get("frames", 2) * k)))
            style = e.get("style", "burst")
            pos = Vector(e["pos"])
            for i in range(nlines):
                a = 2 * math.pi * (i + rng.uniform(-0.3, 0.3)) / nlines
                span = math.radians(rng.uniform(18, 30))
                me = bpy.data.meshes.new("impact")
                if style == "ground":
                    # thin curved arc lying on the floor
                    seg = 5
                    vs, fs_ = [], []
                    for j in range(seg + 1):
                        t = a - span / 2 + span * j / seg
                        w = 0.07 * math.sin(math.pi * j / seg) + 0.01
                        for rr in (1 - w / 2, 1 + w / 2):
                            vs.append((math.cos(t) * rr, math.sin(t) * rr, 0.0))
                    for j in range(seg):
                        fs_.append((2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2))
                    me.from_pydata(vs, [], fs_)
                else:
                    # radial streak in the camera plane (billboarded group)
                    r0, r1, w = 0.75, 1.35, 0.045
                    c, s = math.cos(a), math.sin(a)
                    vs = [(c * r0, s * r0, 0), (c * r1 - s * w, s * r1 + c * w, 0), (c * r1 + s * w, s * r1 - c * w, 0)]
                    me.from_pydata(vs, [], [(0, 1, 2)])
                me.materials.append(arcs)
                ob = _link(bpy.data.objects.new("impact", me))
                ob.visible_shadow = False
                ob.location = pos + Vector((0, 0, 0.06 if style == "ground" else 0))
                if style != "ground":
                    _billboard(ob)
                _key_life(ob, f0, f0 + frames - 1)
                for j in range(frames):
                    sc = rad * (1.0 + 0.45 * j / max(1, frames - 1))
                    ob.scale = (sc, sc, sc)
                    ob.keyframe_insert("scale", frame=f0 + j)


def update_effects(frame, data, fr):
    pass


def _sitter_anim(r, p, fps):
    """The Giant Babysitter (creatures.babysitter): slow sleepy head sway, arms swing while she walks, and the plan's
    moments: "listens" [[t, deg], ...] (her head turns to look, + = her left, held until the next), "snaps" [t, ...]
    (a slow nod: kiss / whisper), "lunges" [t, ...] (her right arm reaches forward and down, 1.6 s)."""
    objs = _all_children(r)
    head = next((o for o in objs if o.name.startswith("sitter_head")), None)
    arms = [o for o in objs if o.name.startswith("sitter_arm_")]
    path = p["path"]
    t_end = path[-1][0]
    R = math.radians
    rest = {o.name: tuple(o.rotation_euler) for o in arms + ([head] if head else [])}
    listens = sorted(p.get("listens") or [])
    snaps, lunges = p.get("snaps") or [], p.get("lunges") or []

    def pos(t):
        if t <= path[0][0]:
            return path[0][1], path[0][2]
        for a, b in zip(path, path[1:]):
            if a[0] <= t <= b[0]:
                u = (t - a[0]) / max(1e-6, b[0] - a[0])
                return a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u
        return path[-1][1], path[-1][2]

    def smooth(u):
        u = max(0.0, min(1.0, u))
        return u * u * (3 - 2 * u)

    def look(t):
        v = 0.0
        for (t0, deg) in listens:
            if t >= t0:
                v = v + (deg - v) * smooth((t - t0) / 0.6)
        return v

    def pulse(t, ts, rise, hold, fall):
        best = 0.0
        for t0 in ts:
            d = t - t0
            if 0 <= d < rise:
                best = max(best, smooth(d / rise))
            elif rise <= d < rise + hold:
                best = 1.0
            elif rise + hold <= d < rise + hold + fall:
                best = max(best, 1 - smooth((d - rise - hold) / fall))
        return best
    phase = 0.0
    px, py = pos(0.0)
    sc = p.get("scale", 1.0)
    for i in range(int(t_end * fps) + 2):
        t = i / fps
        x, y = pos(t)
        sp = math.hypot(x - px, y - py) * fps / max(0.1, sc)
        px, py = x, y
        walking = min(1.0, sp / 1.5)
        phase += sp / fps / 4.0 * 2 * math.pi
        if head:
            hr = rest[head.name]
            nod = pulse(t, snaps, 0.5, 0.5, 0.7)
            head.rotation_euler = (hr[0] + R(2.5 * math.sin(t * 1.1) + 16 * nod), hr[1] + R(3 * math.sin(t * 0.7)),
                                   hr[2] + R(5 * math.sin(t * 0.45) + look(t)))
            head.keyframe_insert("rotation_euler", frame=i + 1)
        reach = pulse(t, lunges, 0.5, 0.8, 0.6)
        for o in arms:
            ar = rest[o.name]
            side = -1 if o.name.startswith("sitter_arm_L") else 1
            swing = R(14) * walking * math.sin(phase + (0 if side < 0 else math.pi)) + R(1.5) * math.sin(t * 1.3)
            rx = ar[0] + swing
            if side > 0 and reach > 0:
                rx = rx + (R(85) - rx) * reach
            o.rotation_euler = (rx, ar[1], ar[2])
            o.keyframe_insert("rotation_euler", frame=i + 1)


def _listener_anim(r, p, fps):
    """The jointed Listener (render/creatures.py listener): every frame of its path it steps its four limbs
    (diagonal pairs, stride tied to the distance really travelled, so no foot slides), breathes (chest swells, ear
    plates flutter), sways its head while it waits, and plays the plan's moments: "snaps" (ears clamp shut then
    burst open, head jerks), "lunges" (front claws and head strike forward), "listens" ([t, deg]: freeze, head turns
    to the sound and tilts, ear plates tremble)."""
    objs = _all_children(r)
    legs = [o for o in objs if o.name.startswith("lisleg_")]
    head = next((o for o in objs if o.name.startswith("listener_head")), None)
    chest = next((o for o in objs if o.name.startswith("lis_chest")), None)
    hinges = sorted((o for o in objs if o.name.startswith("lispetal_hinge")), key=lambda o: o.name)
    path = p["path"]
    t_end = path[-1][0]
    sc = p.get("scale", 1.0)
    stride = 4.4 * sc
    snaps, lunges = p.get("snaps") or [], p.get("lunges") or []
    listens = sorted(p.get("listens") or [])
    h_rot = tuple(head.rotation_euler) if head else (0, 0, 0)
    h_loc = tuple(head.location) if head else (0, 0, 0)
    R = math.radians

    def pos(t):
        if t <= path[0][0]:
            return path[0][1], path[0][2]
        for a, b in zip(path, path[1:]):
            if a[0] <= t <= b[0]:
                u = (t - a[0]) / max(1e-6, b[0] - a[0])
                return a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u
        return path[-1][1], path[-1][2]

    def pulse(t, ts, rise, fall):                        # 0 -> 1 in `rise` s, back to 0 over `fall` s
        best = 0.0
        for t0 in ts:
            d = t - t0
            if 0 <= d < rise:
                best = max(best, math.sin(0.5 * math.pi * d / rise))
            elif rise <= d < rise + fall:
                u = (d - rise) / fall
                best = max(best, 1 - u * u * (3 - 2 * u))
        return best

    def listen_at(t):                                    # (amount 0..1, yaw deg) of the latest listen
        cur = None
        for i, (t0, deg) in enumerate(listens):
            if t >= t0:
                nxt = listens[i + 1][0] if i + 1 < len(listens) else t0 + 2.6
                cur = (t0, min(nxt, t0 + 2.6), deg)
        if not cur:
            return 0.0, 0.0
        t0, t1, deg = cur
        if t < t0 + 0.22:
            a = (t - t0) / 0.22
        elif t < t1:
            a = 1.0
        else:
            a = max(0.0, 1 - (t - t1) / 0.5)
        return a * a * (3 - 2 * a), deg

    seed = (hash(p.get("style", "")) % 97) / 97.0 * 6.28 + path[0][1] * 0.37
    prev = pos(0.0)
    dist, move = 0.0, 0.0
    for i in range(int(t_end * fps) + 2):
        t = i / fps
        cur = pos(t)
        v = math.hypot(cur[0] - prev[0], cur[1] - prev[1]) * fps
        prev = cur
        dist += v / fps
        move += (min(1.0, v / (2.5 * sc)) - move) * 0.3            # 0 = standing, 1 = walking / running
        ph = dist / stride
        L = pulse(t, lunges, 0.14, 0.6)
        Sn = pulse(t, snaps, 0.07, 0.55)
        la, ldeg = listen_at(t)
        breath = math.sin(2 * math.pi * (0.35 + 0.5 * move) * t + seed)
        for o in legs:
            sx, front = o.get("side", 1), o.get("front", 1)
            diag = ("_FL_" in o.name) or ("_BR_" in o.name)
            a = 2 * math.pi * (ph + (0.0 if diag else 0.5))
            sw, lift = math.sin(a), max(0.0, math.cos(a))
            twitch = math.sin(t * 1.7 + sx * 1.3 + front * 2.1 + seed)
            if o.name.endswith("_hip"):
                rx = R(22 * sw * move + (34 * L if front else -6 * L) + 1.2 * twitch * (1 - move) - 4 * la * front)
                ry = -sx * R(16 * lift * move + 4 * L * front)
                o.rotation_euler = (rx, ry, 0)
            else:
                rx = R(16 * lift * move + (14 * L if front else 0) + 2.5 * twitch * (1 - move))
                o.rotation_euler = (rx, 0, 0)
            o.keyframe_insert("rotation_euler", frame=i + 1)
        if chest:
            k = 1 + 0.035 * breath + 0.05 * L
            chest.scale = (k, 1 + 0.02 * breath, k)
            chest.keyframe_insert("scale", frame=i + 1)
        if head:
            sway = (1 - move) * (1 - la)
            head.rotation_euler = (
                h_rot[0] + R(2.5 * breath + 3 * math.sin(4 * math.pi * ph) * move + 14 * L - 10 * Sn + 6 * la),
                h_rot[1] + R(12 * la * (1 if ldeg >= 0 else -1) + 3 * math.sin(t * 0.7 + seed) * sway),
                h_rot[2] + R(ldeg * la + 14 * math.sin(t * 0.45 + seed) * sway))
            head.location = (h_loc[0], h_loc[1] + 1.8 * L + 0.4 * Sn, h_loc[2] + 0.12 * breath - 0.5 * L)
            head.keyframe_insert("rotation_euler", frame=i + 1)
            head.keyframe_insert("location", frame=i + 1)
        for j, o in enumerate(hinges):
            d = 0.0
            for t0 in snaps:                              # clamp shut, then burst wide open
                u = t - t0
                if 0 <= u < 0.1:
                    d = min(d, -38 * math.sin(math.pi * u / 0.2))
                elif 0.1 <= u < 0.75:
                    w = (u - 0.1) / 0.65
                    d = -38 * (1 - w / 0.25) if w < 0.25 else 24 * math.sin(math.pi * (w - 0.25) / 0.75)
            d += 5 * math.sin(2 * math.pi * 0.35 * t + j * 1.1 + seed) + 4 * la * math.sin(t * 38 + j * 2.3)
            o.rotation_euler = (R(d), 0, 0)
            o.keyframe_insert("rotation_euler", frame=i + 1)
# ---- THE TOWN WHERE EVERYONE IS A SUSPECT (2026-12-27): grim, rainy, desaturated grey-blue; practical lights do
# the work. sus_rain = outside in the storm, sus_room = gloomy rooms (one hard lamp each).
LOOKS["sus_rain"] = dict(LOOKS["real_night"], exposure=0.3, sat=0.72, contrast=0.16, lift=(0.0, 0.008, 0.026),
                         bloom=0.85, bloom_threshold=0.65, bloom_size=0.7,
                         haze=dict(color="#28324a", start=26.0, scale=80.0, max=0.82),
                         sun=dict(energy=0.9, elev=48.0, az=40.0, color="#9fb4ff", angle=2.0, shadow=True),   # user 12-28: shadows, not crazy
                         ambient=dict(color="#34405e", strength=0.42),
                         sky=[(0.0, "#2a3346"), (0.12, "#1c2434"), (0.45, "#10151f"), (1.0, "#06080d")])
LOOKS["sus_room"] = dict(LOOKS["real_room"], exposure=0.7, sat=0.72, contrast=0.16, lift=(0.0, 0.006, 0.02),
                         bloom=0.75, bloom_threshold=0.7, bloom_size=0.6,
                         ambient=dict(color="#3e4866", strength=0.5))      # less fill so the lamp shadows read

# ---- THE LAST KID OUT (2026-12-28): sunny afternoon school, bright hallway, the school with the lights out, the
# golden escape into the sunlight. The lit hallway's light comes from the lk_tube props.
LOOKS["lk_day"] = dict(LOOKS["toon_day"], exposure=0.05)
LOOKS["lk_hall"] = dict(LOOKS["hall"], exposure=0.15, sat=1.12, ambient=dict(color="#f2eee6", strength=0.45))
LOOKS["lk_dark"] = dict(LOOKS["hall_night"], exposure=0.5, sat=1.05, contrast=0.1,
                        ambient=dict(color="#4a58a0", strength=0.42), lights=1.0, night=True)
LOOKS["lk_gold"] = dict(LOOKS["toon_day"], exposure=0.08, sat=1.2, bloom=0.6, bloom_threshold=0.8,
                       sun=dict(energy=3.3, elev=28.0, az=-55.0, color="#ffdcae", angle=3.0),
                       ambient=dict(color="#c8c8f0", strength=0.7),
                       haze=dict(color="#ffe0b8", start=70.0, scale=200.0, max=0.5))
# ---- LEFT OUTSIDE (2026-12-29): vivid sunset, moonlit night with easy-to-see fog, golden morning, cosy rooms
LOOKS["lo_dusk"] = dict(LOOKS["real_dusk"], exposure=0.3, sat=1.0, sun=dict(energy=2.4, elev=16.0, az=-50.0, color="#ffc890", angle=3.0), dof=((18.0, 2.0), (10.0, 6.0), (5.5, 10.0)),
                        ambient=dict(color="#d0b4c4", strength=0.85))
LOOKS["lo_night"] = dict(LOOKS["real_night"], exposure=0.55, sat=1.15, contrast=0.08,
                         haze=dict(color="#4c5f9c", start=17.0, scale=52.0, max=0.8),
                         dof=((18.0, 2.0), (10.0, 6.0), (5.5, 10.0)),
                         sun=dict(energy=1.1, elev=42.0, az=35.0, color="#b4c6ff", angle=3.0),
                         ambient=dict(color="#5062a8", strength=0.75),
                         night_sky=[(0.0, "#4c5f9c"), (0.14, "#42548f"), (0.4, "#22306a"), (1.0, "#121b45")])
LOOKS["lo_dawn"] = dict(LOOKS["real_dawn"], exposure=0.2, sat=1.0, ambient=dict(color="#d8ccd8", strength=0.8), dof=((18.0, 2.0), (10.0, 6.0), (5.5, 10.0)))
LOOKS["lo_room"] = dict(LOOKS["room"], exposure=0.2, sat=1.12, dof=((16.0, 0.0), (10.0, 2.0), (5.5, 4.0)))
LOOKS["lo_room_night"] = dict(LOOKS["real_room"], exposure=0.6, sat=1.12, dof=((16.0, 0.0), (10.0, 3.0), (5.5, 6.0)),
                              ambient=dict(color="#5a66a8", strength=0.75))
# EVERY LIE COMES TRUE (user, 2026-12-30: "make sure lighting is perfect"): the sun stands in front of the shops and the house
# and low enough to reach in under the porches, so walls, signs and faces are lit instead of standing in their own shade; night a touch brighter
LOOKS["lie_day"] = dict(LOOKS["real_day"], exposure=0.0, sat=1.1, sun=dict(energy=2.45, elev=40.0, az=-26.0, color="#fff0d2", angle=3.0),
                        ambient=dict(color="#b9cbff", strength=0.74), dof=((18.0, 2.0), (10.0, 6.0), (5.5, 10.0)))
LOOKS["lie_night"] = dict(LOOKS["lo_night"], low_fog=dict(color="#7f90c8", max=0.62, height=3.2, start=8.0, scale=22.0), exposure=0.64, sat=1.2, contrast=0.13, ambient=dict(color="#5c6cb4", strength=0.95))
LOOKS["lie_night_sharp"] = dict(LOOKS["lie_night"], dof=((18.0, 0.0), (5.0, 0.0)))     # no blur: a see-through Milo is blurred together with what is behind him
LOOKS["lie_day_b"] = dict(LOOKS["lie_day"], sun=dict(LOOKS["lie_day"]["sun"], az=205.0))     # for the shops across the road (they face -y)
LOOKS["lie_bath"] = dict(LOOKS["lo_room"], exposure=0.0, sat=1.3, contrast=0.2, bloom=0.3)     # the mirror glass washes the picture out: deeper, richer
# NEVER SHAKE HIS HAND (2026-12-31): south = the sun stands on the castle's side; dusk = the vibrant sunset with every lamp and window lit; hall = bright, rich castle hall
LOOKS["sh_day_s"] = dict(LOOKS["lie_day"], dof=((18.0, 0.0), (10.0, 1.0), (5.5, 2.0)), sun=dict(LOOKS["lie_day"]["sun"], az=205.0))
LOOKS["sh_day_turn"] = dict(LOOKS["sh_day_s"], sun_turn=LOOKS["lie_day"]["sun"].get("az", -38))      # the sun stays behind the camera when a beat cuts to the other side of the street
LOOKS["sh_morning"] = dict(LOOKS["lie_day"], sun=dict(energy=2.7, elev=34.0, az=212.0, color="#ffe6b8", angle=3.0), sat=1.15)
LOOKS["sh_dusk"] = dict(LOOKS["lo_dusk"], lit=True, exposure=0.02, sat=1.24, contrast=0.12, sun=dict(energy=2.7, elev=19.0, az=-58.0, color="#ffc48a", angle=3.0), dof=((18.0, 0.0), (10.0, 2.0), (5.5, 4.0)),
                        ambient=dict(color="#b8a4e0", strength=0.9))
# NEVER STOP WALKING (2026-12-31): the cliff town. Clear air far out (the ocean must be seen), sharp backgrounds
LOOKS["wk_day"] = dict(LOOKS["lie_day"], sat=1.08, haze=dict(color="#c4e8ff", start=230.0, scale=700.0, max=0.6), dof=((18.0, 0.0), (10.0, 1.5), (5.5, 4.0)), contrast=0.13, bloom=0.5, bloom_threshold=0.85, sun=dict(energy=3.15, elev=40.0, az=24.0, color="#ffedcf", angle=0.5), ambient=dict(color="#b4c6f6", strength=0.9))
LOOKS["wk_night"] = dict(LOOKS["lo_night"], exposure=0.78, sat=1.14, contrast=0.1, haze=dict(color="#3f5496", start=150.0, scale=420.0, max=0.6), dof=((18.0, 0.0), (10.0, 1.5), (5.5, 4.0)), bloom=0.9, sun=dict(energy=1.55, elev=40.0, az=-38.0, color="#b4c8ff", angle=0.5, fixed=True), ambient=dict(color="#5f74c0", strength=0.95))
LOOKS["wk_dusk"] = dict(LOOKS["sh_dusk"], sat=1.16, dof=((18.0, 0.0), (10.0, 1.5), (5.5, 4.0)), haze=dict(color="#e89a92", start=260.0, scale=700.0, max=0.5), contrast=0.14, bloom=0.7, sun=dict(energy=3.1, elev=22.0, az=44.0, color="#ffb469", angle=0.5))
LOOKS["wk_day_wall"] = dict(LOOKS["wk_day"], sun=dict(LOOKS["wk_day"]["sun"], az=-48.0, elev=46.0))     # the sun rakes over the stones of the wall
LOOKS["sh_hall"] = dict(LOOKS["lo_room"], sat=1.18, contrast=0.08)
