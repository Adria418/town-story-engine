"""THE REFLECTION MOVES FIRST textures: python make_textures.py (writes assets/textures/mr_*.png)"""
import math
import os
from PIL import Image, ImageDraw, ImageFont, ImageOps
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")
T = os.path.join(R, "assets", "textures")
F9 = os.path.join(R, "assets", "fonts", "Montserrat-900.ttf")


def text(d, w, y, s, t, col, x0=0):
    f = ImageFont.truetype(F9, s)
    d.text((x0 + (w - d.textlength(t, font=f)) / 2, y), t, font=f, fill=col)


def person(d, x, y, s, up, shirt, pants, skin="#f0c8a0", hair="#4a2f1c", mouth=1):
    """blocky figure, feet at (x, y); up = which arm waves (-1 left side of the picture, 1 right side, 0 none)"""
    d.rectangle([x - 2 * s, y - 4 * s, x + 2 * s, y], fill=pants)
    d.rectangle([x - 2 * s, y - 8 * s, x + 2 * s, y - 4 * s], fill=shirt)
    for k in (-1, 1):
        if k == up:
            d.polygon([(x + k * 2 * s, y - 8 * s), (x + k * 2 * s, y - 6.2 * s), (x + k * 5.2 * s, y - 10.6 * s), (x + k * 3.8 * s, y - 11.6 * s)], fill=skin)
        else:
            d.rectangle([x + k * 3 * s - s, y - 8 * s, x + k * 3 * s + s, y - 4 * s], fill=skin)
    d.rounded_rectangle([x - 1.4 * s, y - 10.8 * s, x + 1.4 * s, y - 8 * s], radius=int(s * .6), fill=skin)
    d.rectangle([x - 1.6 * s, y - 11.5 * s, x + 1.6 * s, y - 10.2 * s], fill=hair)
    for k in (-1, 1):
        d.ellipse([x + k * .6 * s - .2 * s, y - 9.8 * s, x + k * .6 * s + .2 * s, y - 9.4 * s], fill="#111")
    if mouth == 1:
        d.arc([x - .8 * s, y - 9.6 * s, x + .8 * s, y - 8.4 * s], 20, 160, fill="#111", width=max(3, int(s * .2)))
    else:
        d.pieslice([x - 1.0 * s, y - 9.9 * s, x + 1.0 * s, y - 8.3 * s], 0, 180, fill="#111")


# how to spot a switched person: the same wave, but with the wrong hand
im = Image.new("RGB", (900, 1100), "#fff3cf"); d = ImageDraw.Draw(im)
d.rectangle([14, 14, 885, 1085], outline="#b3261e", width=26)
text(d, 900, 66, 112, "SWITCHED?", "#b3261e"); text(d, 900, 205, 78, "CHECK THE HAND!", "#22304a")
d.rectangle([50, 320, 440, 930], fill="#c9efc4"); d.rectangle([460, 320, 850, 930], fill="#ffc9c0")
person(d, 262, 890, 36, -1, "#3a8fd0", "#3a3f55"); person(d, 638, 890, 36, 1, "#3a8fd0", "#3a3f55", mouth=2)
d.line([90, 380, 122, 415, 185, 338], fill="#2f9a44", width=24)
d.line([762, 342, 826, 410], fill="#d9332b", width=24); d.line([826, 342, 762, 410], fill="#d9332b", width=24)
text(d, 390, 945, 74, "OK", "#2f9a44", 50); text(d, 390, 945, 74, "RUN!", "#d9332b", 460); im.save(T + "/mr_poster.png")
# the rule on the shop window
im = Image.new("RGB", (1000, 640), "#22304a"); d = ImageDraw.Draw(im)
d.rectangle([14, 14, 985, 625], outline="#ffd24a", width=20)
text(d, 1000, 50, 150, "COPY IT.", "#ffffff"); text(d, 1000, 225, 116, "NEVER MISS", "#ffd24a"); text(d, 1000, 375, 150, "A MOVE!", "#ffd24a"); im.save(T + "/mr_rule.png")
for n, t, c, f in (("hats", "HATS & CAPS", "#7a2f6a", "#ffe9b0"), ("barber", "BARBER", "#b3261e", "#ffffff"), ("bakery", "BAKERY", "#2f6f73", "#fff0c8")):
    im = Image.new("RGB", (1400, 260), c); d = ImageDraw.Draw(im)
    d.rectangle([10, 10, 1390, 250], outline=f, width=12); text(d, 1400, 42, 142, t, f); im.save(T + "/mr_sign_%s.png" % n)
    if n == "hats":
        ImageOps.mirror(im).save(T + "/mr_sign_hats_rev.png")
# the spoon: Milo's face stretched by the metal, smirking and waving on his own
W, H = 700, 1000
im = Image.new("RGB", (W, H), "#a9b8c6"); d = ImageDraw.Draw(im)
for y in range(H):
    v = 0.5 + 0.5 * math.sin(y / H * math.pi * 2.2 + 0.6); d.line([0, y, W, y], fill=(int(120 + 100 * v), int(142 + 92 * v), int(165 + 84 * v)))
d.ellipse([100, 700, 600, 1200], fill="#d9332b")                                      # shirt
d.polygon([(560, 830), (650, 780), (655, 420), (560, 420)], fill="#e8bd28"); d.rounded_rectangle([545, 350, 670, 480], 40, fill="#f7cf2b")   # the waving hand
d.ellipse([130, 250, 570, 780], fill="#f7cf2b"); d.ellipse([170, 280, 420, 560], fill="#fbdc55")
d.pieslice([125, 130, 575, 560], 180, 360, fill="#2f6fe0"); d.pieslice([215, 130, 485, 560], 180, 360, fill="#ffd23c"); d.pieslice([300, 130, 400, 560], 180, 360, fill="#d9332b")
d.rounded_rectangle([110, 330, 590, 385], 26, fill="#2f9a44"); d.ellipse([200, 95, 500, 145], fill="#2f6fe0"); d.rectangle([338, 110, 362, 160], fill="#24427f")
for x, y in ((235, 480), (445, 466)):
    d.ellipse([x - 24, y - 34, x + 24, y + 34], fill="#111")
d.arc([215, 500, 500, 680], 12, 150, fill="#111", width=26)
d.ellipse([60, 60, 170, 330], fill="#eef6fc"); im.save(T + "/mr_spoon.png")
# hallway family picture, bathroom rules, barber price list
im = Image.new("RGB", (900, 680), "#9fd0ea"); d = ImageDraw.Draw(im); d.rectangle([0, 520, 900, 680], fill="#6cb84a")
person(d, 250, 610, 34, 0, "#e07aa0", "#5a3f7a", hair="#7a4a24"); person(d, 600, 610, 28, 0, "#d9332b", "#2f6fe0", skin="#f7cf2b", hair="#2f6fe0"); im.save(T + "/mr_family.png")
im = Image.new("RGB", (700, 900), "#fffaf0"); d = ImageDraw.Draw(im); d.rectangle([10, 10, 689, 889], outline="#2f6fe0", width=16)
text(d, 700, 50, 92, "KEEP THE", "#22304a"); text(d, 700, 160, 100, "MIRROR", "#d9332b"); text(d, 700, 280, 92, "COVERED!", "#22304a")
d.rounded_rectangle([190, 450, 510, 820], 30, fill="#c9a24a"); d.polygon([(170, 430), (530, 430), (545, 760), (470, 800), (400, 750), (310, 810), (230, 755), (155, 790)], fill="#dfe6f2"); im.save(T + "/mr_note.png")
im = Image.new("RGB", (700, 900), "#fff3cf"); d = ImageDraw.Draw(im); text(d, 700, 40, 96, "HAIRCUTS", "#b3261e")
for k, (a, b) in enumerate((("SHORT", "$5"), ("SPIKY", "$6"), ("CHICKEN", "$9"), ("BALD", "$1"))):
    f = ImageFont.truetype(F9, 74); d.text((50, 210 + k * 160), a, font=f, fill="#22304a"); d.text((540, 210 + k * 160), b, font=f, fill="#b3261e")
im.save(T + "/mr_prices.png")
