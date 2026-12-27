"""NO COUNTDOWN: things people wear.  wear items:
  "nc_cd:<text>"   a glowing countdown floating over the head (e.g. "nc_cd:47 DAYS", "nc_cd:00:00:10"): a dark glass
                   plate with a cyan rim, bright numbers, a thin beam down to the head. "nc_cd_red:<text>" = red.
  "nc_redeyes"     two glowing red dots over the eyes (Milo's clones)
  "nc_beard"       the old man's long white beard down to the belt, with a white moustache
  "nc_cloak"       the old man's long hooded cloak: deep midnight blue with silver stars and a glowing cyan clasp
Front is +y.
"""
import math
import bpy
from animatronics import _Kit, _bbox, _mat


def _text(k, part, body, loc, size, col, emit):
    bpy.ops.object.text_add(location=loc, rotation=(math.radians(90), 0, math.pi))
    o = bpy.context.active_object
    o.data.body = body
    o.data.align_x = "CENTER"; o.data.align_y = "CENTER"
    o.data.size = size; o.data.extrude = size * 0.04
    try:
        import os
        f = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "fonts")
        for n in sorted(os.listdir(f)):
            if n.lower().endswith((".ttf", ".otf")) and "900" in n:
                o.data.font = bpy.data.fonts.load(os.path.join(f, n), check_existing=True); break
    except Exception:
        pass
    bpy.ops.object.convert(target="MESH")
    o = bpy.context.active_object
    return k._fin(o, part, _mat(k.bsets, col, 0.4, emit), smooth=False)


def d_(lo, hi):
    return hi.y - lo.y


def wear_nc(aname, rig, item, bsets, to_rig):
    k = _Kit(aname, rig, bsets, to_rig)
    head = rig["parts"].get("Head")
    if head is None:
        return
    lo, hi = _bbox(head)
    w, hh = hi.x - lo.x, hi.z - lo.z
    cx, cy = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2
    if item.startswith(("nc_cd:", "nc_cd_red:")):
        red = item.startswith("nc_cd_red:")
        body = item.split(":", 1)[1]
        rim, num = ("#ff2a3a", "#ffd0d0") if red else ("#3fe8ff", "#eaffff")
        top = hi.z + hh * (0.9 if aname == "milo" else 0.55)      # above the hat / hair
        z = top + hh * 0.45 + 0.5
        n = max(4, len(body))
        pw, ph = w * (0.3 + 0.17 * n), hh * 0.62
        obs = [k.box("Head", (cx, cy, z), (pw, 0.06, ph), "#0a1a24" if not red else "#240a0e", bevel=0.04, rough=0.2,
                     emit=0.4)]
        for (dz, sw, sh) in ((ph / 2, pw * 1.02, 0.05), (-ph / 2, pw * 1.02, 0.05)):
            obs.append(k.box("Head", (cx, cy + 0.04, z + dz), (sw, 0.04, sh), rim, emit=3.0))
        for sx in (-1, 1):
            obs.append(k.box("Head", (cx + sx * pw / 2, cy + 0.04, z), (0.05, 0.04, ph), rim, emit=3.0))
        obs.append(_text(k, "Head", body, (cx, cy + 0.08, z), ph * 0.62, num, 3.2))
        k.box("Head", (cx, cy, (top + z - ph / 2) / 2), (0.04, 0.04, max(0.05, z - ph / 2 - top)), rim, emit=3.0)
        # the plate always turns to face the camera (a billboard on a pivot over the head)
        piv = bpy.data.objects.new("%s_anim" % aname, None)
        bpy.context.scene.collection.objects.link(piv)
        piv.parent = head
        piv.location = (cx, cy, z)
        to_rig(piv, rig)
        for o in obs:
            o.parent = piv
            o.location = (o.location[0] - cx, o.location[1] - cy, o.location[2] - z)
        cam = bpy.context.scene.camera
        if cam is not None:
            c = piv.constraints.new("TRACK_TO")
            c.target = cam
            c.track_axis = "TRACK_Y"
            c.up_axis = "UP_Z"
    elif item == "nc_beard":
        tor = rig["parts"].get("Torso")
        tlo, thi = _bbox(tor)
        th = thi.z - tlo.z
        k.box("Head", (cx, hi.y + 0.06, lo.z + hh * 0.32), (w * 0.62, 0.14, hh * 0.16), "#f2f2ee", bevel=0.05, rough=0.9)
        k.box("Head", (cx, hi.y + 0.09, lo.z + hh * 0.1), (w * 0.8, 0.22, hh * 0.42), "#e8e8e4", bevel=0.08, rough=0.95)
        for j, (wf, ln) in enumerate(((0.7, 0.35), (0.55, 0.6), (0.36, 0.82))):
            k.box("Torso", (cx, thi.y + 0.14 + j * 0.02, thi.z - th * ln / 2), (w * wf, 0.2, th * ln), "#ecece8",
                  bevel=0.06, rough=0.95)
        k.ball("Torso", (cx, thi.y + 0.2, thi.z - th * 0.86), w * 0.14, "#e2e2de", rough=0.95)
    elif item == "nc_cloak":
        tor = rig["parts"].get("Torso")
        tlo, thi = _bbox(tor)
        tw, td, th = thi.x - tlo.x, thi.y - tlo.y, thi.z - tlo.z
        tcx, tcy = (tlo.x + thi.x) / 2, (tlo.y + thi.y) / 2
        blue, star = "#1a2348", "#d8e4ff"
        k.box("Head", (cx, cy - d_(lo, hi) * 0.3, lo.z + hh * 0.62), (w * 1.22, d_(lo, hi) * 1.0, hh * 1.12), blue,
              bevel=0.12, rough=0.9)                                                    # the hood
        k.box("Torso", (tcx, tcy - td * 0.12, tlo.z - th * 0.55), (tw * 1.4, td * 1.5, th * 2.1), blue, bevel=0.1,
              rough=0.9)                                                                # the cloak hanging to the ground
        k.box("Torso", (tcx, tlo.y - td * 0.1, thi.z - th * 0.5), (tw * 1.25, 0.2, th * 1.05), blue, bevel=0.08)
        import random as _r
        rr = _r.Random(11)
        for i in range(14):
            k.ball("Torso", (tcx + rr.uniform(-0.65, 0.65) * tw, tcy - td * 0.12 + td * 0.76 * (1 if i % 2 else -1),
                             tlo.z - th * rr.uniform(-0.3, 1.5)), 0.06, star, emit=3.0, seg=8)
        k.ball("Torso", (tcx, thi.y + 0.12, thi.z - th * 0.08), tw * 0.08, "#4af0ff", emit=8.0, seg=12)
        k.box("Head", (cx, cy + d_(lo, hi) * 0.2, lo.z + hh * 1.12), (w * 1.24, 0.06, hh * 0.06), "#8a9ad8", emit=0.4, bevel=0.03)
        for sx in (-1, 1):                                                              # hood trim down the sides
            k.box("Head", (cx + sx * w * 0.6, cy + d_(lo, hi) * 0.2, lo.z + hh * 0.62), (0.05, 0.06, hh * 1.0), "#8a9ad8",
                  emit=0.4, bevel=0.02)
            k.box("Head", (cx + sx * w * 0.24, hi.y + 0.03, lo.z + hh * 0.72), (w * 0.26, 0.08, hh * 0.07), "#f2f2ee",
                  rot=(0, sx * 12, 0), bevel=0.02)                                      # bushy white eyebrows
        k.box("Torso", (tcx, thi.y + 0.1, tlo.z + th * 0.12), (tw * 1.42, 0.14, th * 0.12), "#5a3a22", bevel=0.03)
        k.box("Torso", (tcx, thi.y + 0.18, tlo.z + th * 0.12), (tw * 0.16, 0.06, th * 0.14), "#d8b04a", bevel=0.02,
              metal=True)                                                               # belt + buckle
        for sx in (-1, 1):
            k.box("Torso", (tcx + sx * tw * 0.5, thi.y + 0.2, tlo.z - th * 0.02), (tw * 0.22, 0.2, th * 0.22), "#6a4428",
                  bevel=0.05)                                                           # pouches
        hz = thi.z - th * 0.5                                                           # glowing hourglass pendant
        k.box("Torso", (tcx, thi.y + 0.22, hz + th * 0.12), (tw * 0.18, 0.06, 0.04), "#d8b04a", metal=True)
        k.box("Torso", (tcx, thi.y + 0.22, hz - th * 0.12), (tw * 0.18, 0.06, 0.04), "#d8b04a", metal=True)
        for sz in (-1, 1):
            k.ball("Torso", (tcx, thi.y + 0.22, hz + sz * th * 0.06), tw * 0.07, "#8af4ff", emit=6.0, seg=10)
        for i in range(10):                                                             # more stars on the hood and front
            k.ball("Torso", (tcx + rr.uniform(-0.7, 0.7) * tw, tlo.y - td * 0.22 if i % 3 == 0 else thi.y + 0.16,
                             tlo.z - th * rr.uniform(-0.9, 1.4)), 0.05, star, emit=3.0, seg=8)
        k.ball("Torso", (tcx + tw * 0.45, thi.y + 0.17, tlo.z - th * 0.9), tw * 0.12, "#e8e0a0", emit=2.0, seg=12)
    elif item == "nc_redeyes":
        ez = lo.z + hh * 0.55
        for sx in (-1, 1):
            k.ball("Head", (cx + sx * w * 0.24, hi.y + 0.01, ez), w * 0.075, "#ff1a1a", emit=12.0)
            k.ball("Head", (cx + sx * w * 0.24, hi.y + 0.0, ez), w * 0.13, "#ff1a1a", emit=1.5)       # a red glow ring
        k.box("Head", (cx, hi.y + 0.01, lo.z + hh * 0.3), (w * 0.5, 0.03, hh * 0.05), "#120006", bevel=0.01)  # thin grin
        for sx in (-1, 1):
            k.box("Head", (cx + sx * w * 0.27, hi.y + 0.01, lo.z + hh * 0.34), (w * 0.08, 0.03, hh * 0.1), "#120006",
                  bevel=0.01)
