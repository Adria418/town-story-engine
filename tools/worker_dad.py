"""dad_work: Milo's dad for SEE YOU NEXT YEAR (classic yellow skin, bald, textured orange work vest over a blue checked shirt).
   python tools/worker_dad.py   -> assets/avatars_classic/dad_work"""
import json, os, sys
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "tools"))
from remix_character import AV, BACK, FRONT, fill, paint_body, rgb, where
sys.path.append(ROOT + "/bounce/clips/keep_light")
SKIN, SHIRT, SHIRTD, VEST, VESTD, TAPE, JEAN, JEAND, BOOT = "#F5CD30", "#3F78C4", "#2F5FA0", "#FF7A1F", "#D95F10", "#E9EEF2", "#33415F", "#26314A", "#8A5A34"
OUT = os.path.join(AV, "dad_work")


def noise(x, y, k, seed=0):
    """smooth random blotches, k per unit"""
    g = np.random.default_rng(seed).random((64, 64)); u, v = (x * k) % 64, (y * k) % 64; i, j = u.astype(int), v.astype(int); a, b = u - i, v - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b); w = lambda p, q: g[(i + p) % 64, (j + q) % 64]
    return (w(0, 0) * (1 - a) + w(1, 0) * a) * (1 - b) + (w(0, 1) * (1 - a) + w(1, 1) * a) * b


def paint(part, pos, nrm):
    n = len(pos); f, bk = FRONT(nrm), BACK(nrm); x, y, z = pos[:, 0], pos[:, 1], pos[:, 2]; ax = np.abs(x); C = lambda c: fill(n, c); h = np.where(np.abs(nrm[:, 0]) > .7, z, x)     # h = across the cloth on every side
    fold = noise(h + y * .5, y * .35 - h * .2, 5, 1) * .6 + noise(h * 1.3, y * 1.2, 11, 2) * .4; grain = noise(h, y, 90, 3); dirt = np.clip(noise(h, y, 4, 4) * .6 + noise(h, y, 13, 5) * .4 - .56, 0, 1) * 4
    mesh = .5 + .5 * np.cos(h * 150) * np.cos(y * 150); twill = .5 + .5 * np.sin((h + y) * 170); weave = .5 + .5 * np.sin(h * 210) * np.sin(y * 210)
    def cloth(c, t, amt, wear=.0): return np.clip(C(c) * (.86 + .26 * fold + amt * (t - .5) + .10 * (grain - .5))[:, None] - wear * np.clip(dirt, 0, 1)[:, None] * 70, 0, 255)
    dash = lambda u: (u * 15) % 1 < .6
    def stitch(col, m, along, c): return where(m & dash(along), C(c), col)
    def tape(col, m, d, half):
        """silver reflective tape: little diamonds, a grey edge, stitching"""
        dm = np.abs(((h * 11 + y * 11) % 1) - .5) < .09; dm |= np.abs(((h * 11 - y * 11) % 1) - .5) < .09; t = np.clip(C("#E6ECF2") * (.90 + .16 * fold)[:, None], 0, 255); t = where(dm, C("#B9C5D1"), t); t = where(np.abs(d) > half * .82, C("#93A0AE"), t); return where(m, t, col)
    if part == "Torso":
        vest = cloth(VEST, mesh, .20, .6); shirt = cloth(SHIRT, weave, .22); shirt = where((np.abs((h * 5.5) % 1 - .5) < .035) | (np.abs((y * 5.5) % 1 - .5) < .035), np.clip(shirt * .74, 0, 255), shirt)
        col = vest; v = (y - .05) * .42
        for s in (-1, 1): d = x - s * .62; m = (f | bk) & (np.abs(d) < .09) & ~(f & (ax < v + .03)); col = tape(col, m, d, .09); col = stitch(col, (f | bk) & (np.abs(np.abs(d) - .108) < .006), y, "#FFE0B8")
        d = y + .34; col = tape(col, np.abs(d) < .10, d, .10); col = stitch(col, np.abs(np.abs(d) - .118) < .006, h, "#FFE0B8")
        fv = f & (y > .05) & (ax < v); col = where(fv, shirt, col); col = where(f & (y > .05) & (np.abs(ax - v) < .03), C("#B84A08"), col); col = stitch(col, f & (y > .05) & (np.abs(ax - v - .045) < .006), y, "#FFE0B8")
        col = where(f & (y > .72) & (ax < (y - .72) * .75), C(SKIN), col); col = where(f & (y > .62) & (np.abs(ax - (y - .66) * .85) < .035) & (ax < v), C("#6FA3E6"), col)     # shirt collar
        for k in (.30, .46, .60): col = where(fv & ((ax ** 2 + (y - k) ** 2) < .017 ** 2), C("#F2EEE4"), col)
        zp = f & (y <= .05) & (ax < .028); col = where(zp, C("#8E3A06"), col); col = where(zp & (ax < .014) & ((y * 26) % 1 < .55), C("#D9DEE4"), col); col = where(f & (ax < .024) & (np.abs(y - .0) < .045), C("#C4CCD4"), col)
        for s in (-1, 1):                                                                        # two flap pockets low down, one chest pocket with a pen
            px, py = np.abs(x - s * .33), y + .68; b = f & (px < .19) & (np.abs(py) < .17); col = where(b, np.clip(vest * .93, 0, 255), col); col = where(b & ((px > .176) | (np.abs(py) > .158)), C("#B84A08"), col); col = where(b & (py > .07) & (py < .09), C("#B84A08"), col); col = stitch(col, b & (np.abs(px - .16) < .005), y, "#FFE0B8"); col = where(b & ((px ** 2 + (py - .115) ** 2) < .016 ** 2), C("#E6ECF2"), col)
        px, py = x + .33, y - .15; b = f & (np.abs(px) < .15) & (np.abs(py) < .15); col = where(b, np.clip(vest * .94, 0, 255), col); col = where(b & ((np.abs(px) > .138) | (np.abs(py) > .138) | (np.abs(py - .08) < .008)), C("#B84A08"), col); col = where(f & (np.abs(px + .06) < .017) & (py > -.02) & (py < .21), C("#22355E"), col)
        px, py = x - .33, y - .17; b = f & (np.abs(px) < .15) & (np.abs(py) < .10); col = where(b, C("#F7F3E8"), col); col = where(b & (py > .045), C("#234A7C"), col); col = where(f & (np.abs(px + .08) < .038) & (np.abs(py + .03) < .045), C(SKIN), col); [None]; col = where(b & (px > -.01) & (px < .12) & ((np.abs(py + .005) < .009) | (np.abs(py + .045) < .009)), C("#7B8794"), col)     # work badge
        col = where(y < -.93, C("#B84A08"), col); col = stitch(col, np.abs(y + .905) < .006, h, "#FFE0B8")
    elif "Arm" in part:
        sh = cloth(SHIRT, weave, .22); sh = where((np.abs((h * 5.5) % 1 - .5) < .035) | (np.abs((y * 5.5) % 1 - .5) < .035), np.clip(sh * .74, 0, 255), sh); cuff = cloth("#6FA3E6", weave, .20)
        col = where(y < -.42, C(SKIN), sh); col = where((y >= -.42) & (y < -.24), cuff, col); col = where((np.abs(y + .24) < .010) | (np.abs(y + .33) < .007) | (np.abs(y + .415) < .008), C("#24497F"), col); col = stitch(col, np.abs(y + .265) < .006, h, "#DCEBFF")
        col = where((y > .78) & (np.abs(y - .8) < .008), C("#24497F"), col)
    else:
        col = cloth(JEAN, twill, .30, .35); fade = np.exp(-((h / .28) ** 2 + ((y + .12) / .3) ** 2)); col = np.clip(col + fade[:, None] * np.array([26, 30, 38]) * f[:, None], 0, 255)
        kp = f & (np.abs(y + .12) < .19) & (ax < .27); col = where(kp, np.clip(cloth("#3F5077", twill, .30), 0, 255), col); col = where(kp & ((np.abs(y + .12) > .178) | (ax > .256)), C("#1E2940"), col); col = stitch(col, kp & ((np.abs(np.abs(y + .12) - .16) < .006)), x, "#D9A45C"); col = stitch(col, kp & (np.abs(ax - .236) < .006), y, "#D9A45C")
        sd = np.abs(nrm[:, 0]) > .7; col = where(sd & (np.abs(z) < .012), C("#1E2940"), col); col = stitch(col, sd & (np.abs(np.abs(z) - .035) < .006), y, "#D9A45C"); b = sd & (np.abs(z) < .26) & (np.abs(y - .18) < .2); col = where(b, np.clip(col * .9, 0, 255), col); col = where(b & ((np.abs(z) > .245) | (np.abs(y - .18) > .187) | (np.abs(y - .28) < .008)), C("#1E2940"), col)
        col = where(np.abs(y + .56) < .012, C("#1E2940"), col); col = stitch(col, np.abs(y + .53) < .006, h, "#D9A45C")
        lea = np.clip(C(BOOT) * (.72 + .42 * noise(h, y, 7, 6) + .16 * grain)[:, None], 0, 255); col = where(y < -.62, lea, col); col = where(np.abs(y + .63) < .025, C("#5A3419"), col); col = where(f & (y < -.66) & (y > -.88) & (ax < .13), np.clip(lea * .72, 0, 255), col)
        for k in (-.70, -.77, -.84): col = where(f & (np.abs(y - k) < .013) & (ax < .17), C("#F1D9A8"), col); col = where(f & ((np.abs(ax - .18) ** 2 + (y - k) ** 2) < .018 ** 2), C("#C9CED4"), col)
        col = where(y < -.91, C("#2A211C"), col); col = where((y < -.95) & ((h * 7) % 1 < .3), C("#14100E"), col)
    return col


if __name__ == "__main__":
    import faces
    os.makedirs(OUT, exist_ok=True); src = os.path.join(AV, "dad"); data = json.load(open(src + "/avatar.json"))
    data["name"], data["height"] = "dad_work", 1.2; data["parts"]["Head"]["color"] = [float(v) for v in rgb(SKIN) / 255]
    b = Image.open(src + "/body.png").convert("RGBA"); b = b.resize((2048, 2048 * b.height // b.width), Image.LANCZOS); paint_body(data, paint, b).save(OUT + "/body.png")
    p = OUT + "/face.png"
    if os.path.exists(p): os.remove(p)
    faces.look(p, "classic", smile=.6)
    data["accessories"] = []                                                                     # bald
    for o in os.listdir(OUT):
        if o.startswith("acc_"): os.remove(OUT + "/" + o)
    json.dump(data, open(OUT + "/avatar.json", "w"))
    json.dump(dict(name="dad_work", role="Milo's dad (yellow skin, bald, orange work vest, blue checked shirt, jeans, boots)", height=1.2, body_colors={k: SKIN for k in ("head", "torso", "left_arm", "right_arm", "left_leg", "right_leg")}, face="assets/avatars_classic/dad_work/face.png", accessories=[], shirt=None, pants=None, built_by="tools/worker_dad.py"), open(ROOT + "/avatars_classic/dad_work.json", "w"), indent=2); print("built dad_work")
