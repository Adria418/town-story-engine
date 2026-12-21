"""Builds the main character, the classic noob, straight into the engine's avatar format (no Roblox install needed).

    python tools/noob_faces.py && python tools/make_noob.py

Look (always): yellow head + arms, red shirt, blue pants, a red/yellow/blue propeller beanie with a green brim
and a blue propeller, dot eyes + flat line mouth. Body geometry is the standard R6 body copied from a kid avatar.
Roblox space here: x right (the character's left is -x), y up, the character faces -z.
"""
import json
import math
import os
import shutil

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets", "avatars_classic", "ben")
DST = os.path.join(ROOT, "assets", "avatars_classic", "noob")

YELLOW, RED, BLUE, GREEN = "#F5CD30", "#E8392B", "#2F6FE4", "#2E9E3A"
CAP_RED, CAP_YEL, CAP_BLUE, PROP_BLUE = "#E8392B", "#F5CD30", "#1E6FE8", "#1E6FE8"
PART_COLOR = {"Torso": RED, "Left Arm": YELLOW, "Right Arm": YELLOW, "Left Leg": BLUE, "Right Leg": BLUE}


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def paint_body(data):
    """body.png: paint every body triangle (by its UVs) in its part's colour."""
    W, H = 2048, 1024
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    d = ImageDraw.Draw(im)
    for name, col in PART_COLOR.items():
        p = data["parts"][name]
        uv = p["uvs"]
        for f in p["faces"]:
            pts = [(uv[i][0] * W, uv[i][1] * H) for i in f]
            d.polygon(pts, fill=rgb(col) + (255,), outline=rgb(col) + (255,), width=3)
    im.save(os.path.join(DST, "body.png"))


# ---------------- the propeller beanie, as one textured mesh ----------------
SWATCH = [CAP_RED, CAP_YEL, CAP_BLUE, GREEN, "#F5CD30", PROP_BLUE, "#2A2A2A"]


def swatch_uv(i):
    return ((i + .5) / len(SWATCH), .5)


class Mesh:
    def __init__(self):
        self.v, self.n, self.uv, self.f = [], [], [], []

    def tri(self, a, b, c, na, nb, nc, s):
        u = [b[i] - a[i] for i in range(3)]
        w = [c[i] - a[i] for i in range(3)]
        g = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]
        if sum(g[i] * (na[i] + nb[i] + nc[i]) for i in range(3)) < 0:   # wind it to face along its normals
            b, c, nb, nc = c, b, nc, nb                                  # (flat shading needs outward faces)
        k = len(self.v)
        self.v += [a, b, c]
        self.n += [na, nb, nc]
        self.uv += [swatch_uv(s)] * 3
        self.f.append([k, k + 1, k + 2])

    def quad(self, a, b, c, d, n, s):
        self.tri(a, b, c, n, n, n, s)
        self.tri(a, c, d, n, n, n, s)

    def box(self, c, size, s, rot_x=0.0, rot_y=0.0):
        hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2

        def tr(p):
            x, y, z = p
            y, z = y * math.cos(rot_x) - z * math.sin(rot_x), y * math.sin(rot_x) + z * math.cos(rot_x)
            x, z = x * math.cos(rot_y) + z * math.sin(rot_y), -x * math.sin(rot_y) + z * math.cos(rot_y)
            return x, y, z

        def P(x, y, z):
            q = tr((x, y, z))
            return [q[0] + c[0], q[1] + c[1], q[2] + c[2]]

        def N(x, y, z):
            return list(tr((x, y, z)))
        X, Y, Z = hx, hy, hz
        self.quad(P(-X, -Y, Z), P(X, -Y, Z), P(X, Y, Z), P(-X, Y, Z), N(0, 0, 1), s)
        self.quad(P(X, -Y, -Z), P(-X, -Y, -Z), P(-X, Y, -Z), P(X, Y, -Z), N(0, 0, -1), s)
        self.quad(P(X, -Y, Z), P(X, -Y, -Z), P(X, Y, -Z), P(X, Y, Z), N(1, 0, 0), s)
        self.quad(P(-X, -Y, -Z), P(-X, -Y, Z), P(-X, Y, Z), P(-X, Y, -Z), N(-1, 0, 0), s)
        self.quad(P(-X, Y, Z), P(X, Y, Z), P(X, Y, -Z), P(-X, Y, -Z), N(0, 1, 0), s)
        self.quad(P(-X, -Y, -Z), P(X, -Y, -Z), P(X, -Y, Z), P(-X, -Y, Z), N(0, -1, 0), s)

    def dome(self, c, r, ysc, seg=48, rings=12, panel=None):
        def pt(i, j):
            a = 2 * math.pi * i / seg
            t = (math.pi / 2) * j / rings          # 0 = rim, pi/2 = top
            x, y, z = r * math.cos(t) * math.sin(a), r * math.sin(t), -r * math.cos(t) * math.cos(a)
            nx, ny, nz = x / r, y / (r * ysc), z / r      # ellipsoid normal
            ln = math.sqrt(nx * nx + ny * ny + nz * nz)
            return [c[0] + x, c[1] + y * ysc, c[2] + z], [nx / ln, ny / ln, nz / ln], a
        for i in range(seg):
            for j in range(rings):
                (a, na, an), (b, nb, _), (cc, nc, _), (d, nd, _) = pt(i, j), pt(i + 1, j), pt(i + 1, j + 1), pt(i, j + 1)
                s = panel((an + math.pi / seg) % (2 * math.pi)) if panel else 0
                self.tri(a, b, cc, na, nb, nc, s)
                self.tri(a, cc, d, na, nc, nd, s)

    def cyl(self, c, r, h, s, seg=16):
        for i in range(seg):
            a0, a1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
            p = lambda a, y: [c[0] + r * math.sin(a), c[1] + y, c[2] - r * math.cos(a)]
            n = lambda a: [math.sin(a), 0, -math.cos(a)]
            self.tri(p(a0, 0), p(a1, 0), p(a1, h), n(a0), n(a1), n(a1), s)
            self.tri(p(a0, 0), p(a1, h), p(a0, h), n(a0), n(a1), n(a0), s)
            self.tri([c[0], c[1] + h, c[2]], p(a0, h), p(a1, h), [0, 1, 0], [0, 1, 0], [0, 1, 0], s)


def build_cap():
    m = Mesh()
    cy = .27                                    # cap rim height, relative to the head centre
    # 6 panels, 60 deg each, starting at the front: red | blue | yellow | red | blue | yellow, so the front
    # shows red (viewer's left) next to yellow (viewer's right), with blue round the sides.
    m.dome([0, cy, 0], .675, .68, panel=lambda a: [0, 2, 1, 0, 2, 1][int(a // (math.pi / 3)) % 6])
    m.box([0, cy + .02, -.74], [.92, .07, .56], 3, rot_x=-.1)            # green brim, tilted down at the front
    top = cy + .675 * .68
    m.cyl([0, top - .02, 0], .07, .06, 4)                                 # yellow button
    m.cyl([0, top + .03, 0], .03, .12, 4)                                 # stem
    m.cyl([0, top + .14, 0], .06, .05, 4)                                 # hub
    for sd in (1, -1):
        m.box([sd * .3, top + .165, 0], [.56, .035, .15], 5, rot_x=sd * .25)
    return m


def main():
    os.makedirs(DST, exist_ok=True)
    data = json.load(open(os.path.join(SRC, "avatar.json")))
    data["name"] = "noob"
    data["height"] = 1.0
    data["parts"]["Head"]["color"] = [c / 255 for c in rgb(YELLOW)]
    paint_body(data)
    if not os.path.exists(os.path.join(DST, "face.png")):
        raise SystemExit("run tools/noob_faces.py first")
    # cap texture: one colour swatch per material
    tex = Image.new("RGBA", (16 * len(SWATCH), 16))
    for i, c in enumerate(SWATCH):
        ImageDraw.Draw(tex).rectangle([i * 16, 0, i * 16 + 15, 15], fill=rgb(c) + (255,))
    tex.save(os.path.join(DST, "acc_propeller_cap.png"))
    cap = build_cap()
    data["accessories"] = [dict(id=0, name="Propeller Cap", part="Head", texture="acc_propeller_cap.png",
                                tint=[1.0, 1.0, 1.0], verts=cap.v, normals=cap.n, uvs=cap.uv, faces=cap.f)]
    json.dump(data, open(os.path.join(DST, "avatar.json"), "w"))
    recipe = dict(name="noob", role="the main character (always): classic noob with a propeller cap", height=1.0,
                  body_colors=dict(head=YELLOW, torso=YELLOW, left_arm=YELLOW, right_arm=YELLOW, left_leg=YELLOW, right_leg=YELLOW),
                  face="assets/avatars_classic/noob/face.png", accessories=[], shirt=None, pants=None,
                  built_by="tools/make_noob.py")
    json.dump(recipe, open(os.path.join(ROOT, "avatars_classic", "noob.json"), "w"), indent=2)
    print("noob built:", DST)


if __name__ == "__main__":
    main()
