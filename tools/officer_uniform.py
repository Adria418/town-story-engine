"""officer_patrol: the police officer in a detailed uniform (tie, collar, flap pockets, badge, name tag, radio, shoulder patches, duty belt, striped trousers, boots).
   python tools/officer_uniform.py   -> assets/avatars_classic/officer_patrol (face and cap come from 'officer')"""
import json, os, shutil, sys
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "tools"))
from remix_character import AV, BACK, FRONT, fill, paint_body, rgb, where
from worker_dad import noise
NAVY, SEAM, TROU, STRIPE, GOLD, GOLDD, BELT, SILV = "#2B3F73", "#16223F", "#1F2D52", "#5C86D6", "#F2C14A", "#A87818", "#15171D", "#C9D0D8"
PX = 1      # which way round the back reads
OUT = os.path.join(AV, "officer_patrol")


def paint(skin):
    def go(part, pos, nrm):
        n = len(pos); f, bk = FRONT(nrm), BACK(nrm); x, y, z = pos[:, 0], pos[:, 1], pos[:, 2]; ax = np.abs(x); C = lambda c: fill(n, c); sd = np.abs(nrm[:, 0]) > .7; h = np.where(sd, z, x)
        fold = noise(h + y * .5, y * .35 - h * .2, 5, 11) * .6 + noise(h * 1.3, y * 1.2, 11, 12) * .4; grain = noise(h, y, 90, 13); weave = .5 + .5 * np.sin(h * 210) * np.sin(y * 210); twill = .5 + .5 * np.sin((h + y) * 170)
        cloth = lambda c, t, a: np.clip(C(c) * (.84 + .30 * fold + a * (t - .5) + .10 * (grain - .5))[:, None], 0, 255); dash = lambda u: (u * 15) % 1 < .6
        R = lambda cx, cy, w, t: (np.abs(x - cx) < w) & (np.abs(y - cy) < t); E = lambda cx, cy, r: (x - cx) ** 2 + (y - cy) ** 2 < r * r
        if part == "Torso":
            col = cloth(NAVY, weave, .20); sm = C(SEAM)
            col = where((f | bk) & (np.abs(y - .60) < .007), sm, col); col = where(bk & (ax < .008), sm, col)
            col = where(f & (ax < .085) & (y > -.72), cloth("#25376A", weave, .2), col); col = where(f & (np.abs(ax - .085) < .006) & (y > -.72), sm, col)                # button strip
            for k in (-.10, -.32, -.54): col = where(f & E(0, k, .024), C(GOLD), col); col = where(f & E(0, k, .009), C(GOLDD), col)
            tie = f & (y > .06) & (ax < .055 + (.86 - y) * .045); tie |= f & (y <= .06) & (y > -.02) & (ax < (y + .02) * 1.05); t = cloth("#14192A", twill, .5); col = where(tie, t, col); col = where(tie & (y > .74) & (np.abs(y - .74) < .01), sm, col); col = where(tie & (np.abs(y - .34) < .02), C(SILV), col)     # tie and clip
            cl = f & (y > .70) & (ax < .36) & (y > .70 + np.abs(ax - .20) * .95); col = where(cl, cloth("#3A528F", weave, .2), col); col = where(f & (y > .70) & (ax < .36) & (np.abs(y - (.70 + np.abs(ax - .20) * .95)) < .012), sm, col); col = where(f & (y > .90) & (ax < (y - .88) * 1.2), C(skin), col)
            for s in (-1, 1):                                                                       # chest pockets with pointed flaps
                px = x - s * .52; b = f & (np.abs(px) < .22) & (y < .34) & (y > -.10); col = where(b, cloth("#2F4580", weave, .2), col); col = where(f & (np.abs(px) < .235) & (y < .352) & (y > -.112) & ~b, sm, col); fe = .20 - .05 * (1 - np.abs(px) / .22); col = where(b & (np.abs(y - fe) < .011), sm, col); col = where(b & (np.abs(px) < .008) & (y < fe), sm, col); col = where(f & E(s * .52, .185, .022), C(GOLD), col)
                col = where(b & (np.abs(np.abs(px) - .195) < .005) & dash(y), C(STRIPE), col)
            bx, by = x + .52, y - .50; a = np.arctan2(bx, by); rr = np.hypot(bx, by); star = .095 + .035 * np.cos(a * 7); col = where(f & (rr < star + .014), C(GOLDD), col); col = where(f & (rr < star), np.clip(C(GOLD) * (.85 + .25 * (by / .13))[:, None], 0, 255), col); col = where(f & (rr < .055), C("#2458A8"), col); col = where(f & (rr < .028), C(GOLD), col)      # badge
            col = where(f & R(.52, .47, .17, .045), C(GOLDD), col); col = where(f & R(.52, .47, .16, .036), C(GOLD), col); col = where(f & R(.52, .47, .11, .010) & ((x * 30) % 1 < .7), C(SEAM), col)
            col = where(f & R(.80, .62, .10, .17), C("#0E1014"), col); col = where(f & R(.80, .66, .07, .07) & ((y * 38) % 1 < .5), C("#3A3F4A"), col); col = where(f & R(.80, .52, .03, .02), C("#E5484D"), col); col = where(f & (np.abs(x - .80 - .05 * np.sin(y * 9)) < .016) & (y < .46) & (y > -.72), C("#0E1014"), col)                    # shoulder radio and its wire
            lb = f & (np.abs(y + .50) < 0)
            be = np.abs(y + .82) < .115; le = np.clip(C(BELT) * (.9 + .5 * noise(h, y, 7, 14))[:, None], 0, 255); col = where(be, le, col); col = where(be & (np.abs(np.abs(y + .82) - .095) < .007) & dash(h), C("#4A4F5C"), col); col = where(be & (np.abs(np.abs(y + .82) - .113) < .008), C("#000000"), col)
            for cx, w in ((-.72, .12), (-.42, .10), (.42, .10), (.74, .13)): m = (f | bk) & R(cx, -.82, w, .135); col = where(m, np.clip(le * 1.5 + 8, 0, 255), col); col = where((f | bk) & R(cx, -.82, w + .012, .147) & ~m, C("#000000"), col); col = where(m & (np.abs(y + .78) < .008), C("#000000"), col); col = where((f | bk) & E(cx, -.81, .018), C(SILV), col)
            col = where(f & R(0, -.82, .17, .105), C("#8E96A0"), col); col = where(f & R(0, -.82, .15, .085), C(SILV), col); col = where(f & R(0, -.82, .10, .045), C(BELT), col); col = where(f & R(.05, -.82, .06, .012), C(SILV), col)
            from PIL import ImageDraw, ImageFont                                                      # POLICE across the back
            im = Image.new("L", (600, 160), 0); ImageDraw.Draw(im).text((300, 80), "POLICE", font=ImageFont.truetype(ROOT + "/assets/fonts/Fredoka-var.ttf", 140), fill=255, anchor="mm", stroke_width=5, stroke_fill=255); im = np.array(im) > 120
            pl = bk & (np.abs(y - .22) < .20) & (ax < .66); col = where(pl, cloth("#1B294F", weave, .2), col); u = np.clip(((.60 + PX * x) / 1.2 * 600).astype(int), 0, 599); w = np.clip(((.38 - y) / .32 * 160).astype(int), 0, 159); col = where(pl & (ax < .6) & (np.abs(y - .22) < .16) & im[w, u], C("#EEF2F7"), col)
        elif "Arm" in part:
            col = cloth(NAVY, weave, .20); cu = y < -.52; col = where(cu, cloth("#25376A", weave, .2), col); col = where(np.abs(y + .52) < .010, C(STRIPE), col); col = where(np.abs(y + .56) < .007, C(SEAM), col); col = where(y < -.70, C(skin), col); col = where(np.abs(y + .70) < .012, C(SEAM), col)
            o = sd | f; cx = np.where(sd, z, x); d = np.maximum(np.abs(cx) / .21, np.abs(y - .44) / .24 + np.clip(.44 - y, 0, 1) * np.abs(cx) * 9); col = where(sd & (d < 1.08), C(GOLD), col); col = where(sd & (d < .94), C("#2458A8"), col); col = where(sd & (np.abs(y - .56) < .035) & (np.abs(cx) < .13) & ((cx * 24) % 1 < .6), C("#FFFFFF"), col); col = where(sd & (cx ** 2 + (y - .40) ** 2 < .07 ** 2), C(GOLD), col)       # shoulder patch
            col = where((y > .86) & (np.abs(h) < .26), cloth("#1B294F", weave, .2), col); col = where((f | bk) & (np.abs(x) ** 2 + (y - .91) ** 2 < .022 ** 2), C(GOLD), col)
            if "Left" in part: m = (y < -.74) & (y > -.84); col = where(m, C("#15171D"), col); col = where(m & f & (ax < .09), C(SILV), col); col = where(m & f & (ax < .065) & (np.abs(y + .79) < .035), C("#BFE0FF"), col)                                     # wrist watch
        else:
            col = cloth(TROU, twill, .28); col = where(sd & (np.abs(z) < .055), C(STRIPE), col); col = where(sd & (np.abs(np.abs(z) - .062) < .007), C("#0F1730"), col); col = where(f & (ax < .010) & (y > -.52), np.clip(cloth(TROU, twill, .2) * 1.45, 0, 255), col)
            b = sd & (np.abs(z) < .28) & (np.abs(y - .08) < .17); col = where(b & ~(np.abs(z) < .055), cloth("#25355F", twill, .28), col); col = where(b & ((np.abs(z) > .265) | (np.abs(y - .08) > .158) | (np.abs(y - .17) < .009)), C("#0F1730"), col)
            lea = np.clip(C("#17191F") * (.9 + .7 * noise(h, y, 7, 15))[:, None], 0, 255); col = where(y < -.56, lea, col); col = where(np.abs(y + .57) < .022, C("#2C303A"), col)
            for k in (-.64, -.70, -.76, -.82): col = where(f & (np.abs(y - k) < .010) & (ax < .15), C("#4B515E"), col); col = where(f & ((ax - .16) ** 2 + (y - k) ** 2 < .016 ** 2), C(SILV), col)
            col = where(y < -.92, C("#07080A"), col)
        return col
    return go


if __name__ == "__main__":
    src = os.path.join(AV, "officer"); shutil.copytree(src, OUT, dirs_exist_ok=True); data = json.load(open(src + "/avatar.json")); c = data["parts"]["Head"]["color"]; skin = "#%02X%02X%02X" % tuple(int(round(v * 255)) for v in c[:3])
    data["name"] = "officer_patrol"; b = Image.open(src + "/body.png").convert("RGBA"); b = b.resize((2048, 2048 * b.height // b.width), Image.LANCZOS); paint_body(data, paint(skin), b).save(OUT + "/body.png"); json.dump(data, open(OUT + "/avatar.json", "w"))
    j = json.load(open(ROOT + "/avatars_classic/officer.json")); j["name"] = "officer_patrol"; j["built_by"] = "tools/officer_uniform.py"; json.dump(j, open(ROOT + "/avatars_classic/officer_patrol.json", "w"), indent=2); print("built officer_patrol", skin)
