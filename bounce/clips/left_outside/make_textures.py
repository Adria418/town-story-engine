"""LEFT OUTSIDE textures: python make_textures.py (writes assets/textures/lo_*.png)"""
import os
from PIL import Image, ImageDraw, ImageFont
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")
T = os.path.join(R, "assets", "textures")
F9 = os.path.join(R, "assets", "fonts", "Montserrat-900.ttf")


def text(d, w, y, s, t, col):
    f = ImageFont.truetype(F9, s)
    d.text(((w - d.textlength(t, font=f)) / 2, y), t, font=f, fill=col)


def person(d, x, y, s, skin, shirt, pants, hat=None, hair=None):
    """a blocky Roblox-style person standing with feet at (x, y), s = unit"""
    d.rectangle([x - 2 * s, y - 4 * s, x + 2 * s, y], fill=pants)
    d.rectangle([x - 2 * s, y - 8 * s, x + 2 * s, y - 4 * s], fill=shirt)
    for k in (-1, 1):
        d.rectangle([x + k * 3 * s - s, y - 8 * s, x + k * 3 * s + s, y - 4 * s], fill=skin)
    d.rounded_rectangle([x - 1.3 * s, y - 10.6 * s, x + 1.3 * s, y - 8 * s], radius=int(s * .6), fill=skin)
    for k in (-1, 1):
        d.ellipse([x + k * .6 * s - .2 * s, y - 9.7 * s, x + k * .6 * s + .2 * s, y - 9.3 * s], fill="#111")
    d.arc([x - .8 * s, y - 9.6 * s, x + .8 * s, y - 8.4 * s], 20, 160, fill="#111", width=max(2, int(s * .18)))
    if hair:
        d.rectangle([x - 1.5 * s, y - 11.2 * s, x + 1.5 * s, y - 10 * s], fill=hair)
    if hat:
        d.pieslice([x - 1.5 * s, y - 12 * s, x + 1.5 * s, y - 9 * s], 180, 360, fill="#d9332b")
        d.rectangle([x - 1.6 * s, y - 12.4 * s, x + 1.6 * s, y - 12.1 * s], fill="#2f6fe0")


# the town's lawn sign: the rule, readable in the first frame
im = Image.new("RGB", (1000, 700), "#f4e9c8"); d = ImageDraw.Draw(im)
d.rectangle([14, 14, 985, 685], outline="#b3261e", width=26)
text(d, 1000, 70, 190, "NOTHING", "#b3261e"); text(d, 1000, 265, 150, "OUTSIDE", "#22304a")
text(d, 1000, 440, 120, "AFTER DARK!", "#22304a"); im.save(T + "/lo_sign.png")
# the poster in the living room: how to get things back
im = Image.new("RGB", (800, 1040), "#f7edd2"); d = ImageDraw.Draw(im)
d.rectangle([14, 14, 785, 1025], outline="#5a3a8a", width=22)
text(d, 800, 55, 108, "LOST IT?", "#5a3a8a")
d.polygon([(280, 850), (520, 850), (465, 430), (335, 430)], fill="#4a3a6a")
for r in range(6):
    for c in range(4):
        cx, cy = 325 + c * 48, 480 + r * 60
        d.rectangle([cx - 14, cy - 12, cx + 14, cy + 14], fill=("#c8553d", "#e0a83a", "#4f8a7a", "#7a5aa8")[(r + c) % 4])
d.ellipse([335, 300, 465, 440], fill="#8e86a8"); d.ellipse([255, 285, 545, 330], fill="#2a2238")
d.polygon([(330, 305), (470, 305), (440, 195), (372, 180)], fill="#2a2238")
for k in (-1, 1):
    d.ellipse([400 + k * 30 - 13, 345, 400 + k * 30 + 13, 371], fill="#ffd24a")
d.arc([350, 345, 450, 420], 15, 165, fill="#fff4d0", width=10)
d.rounded_rectangle([545, 420, 760, 560], 30, fill="#ffffff", outline="#22304a", width=8)
d.polygon([(560, 530), (520, 600), (610, 552)], fill="#ffffff")
f = ImageFont.truetype(F9, 50); d.text((568, 460), "NAME!", font=f, fill="#b3261e")
text(d, 800, 858, 66, "CALL ITS", "#22304a"); text(d, 800, 922, 74, "NAME!", "#b3261e"); im.save(T + "/lo_poster.png")
# the bowl's word
im = Image.new("RGB", (1200, 300), "#2f7fe0"); d = ImageDraw.Draw(im)
text(d, 1200, 40, 200, "BISCUIT", "#ffffff"); im.save(T + "/lo_biscuit.png")
# family photos with something missing: a gap where somebody should be
for n, bg in ((0, "#9fd0ea"), (1, "#c8e6b0")):
    im = Image.new("RGB", (900, 680), bg); d = ImageDraw.Draw(im)
    d.rectangle([0, 520, 900, 680], fill="#6cb84a")
    d.ellipse([720, 40, 840, 160], fill="#fff0a0")
    if n == 0:
        person(d, 150, 600, 32, "#f0c8a0", "#3a8fd0", "#3a3f55", hair="#4a2f1c")
        person(d, 380, 600, 32, "#f0c8a0", "#e07aa0", "#5a3f7a", hair="#7a4a24")
        person(d, 560, 600, 24, "#f7cf2b", "#d9332b", "#2f6fe0", hat=True)
    else:                                             # Milo throws a stick to nobody
        person(d, 260, 600, 30, "#f7cf2b", "#d9332b", "#2f6fe0", hat=True)
        d.line([430, 330, 540, 270], fill="#7a4a24", width=18)
        for k in range(4):
            x = 560 + k * 70
            d.ellipse([x, 585 - (k % 2) * 22, x + 26, 607 - (k % 2) * 22], fill="#3f8a34")
    im.save(T + "/lo_family%d.png" % n)
# breakfast calendar + cereal box
im = Image.new("RGB", (600, 760), "#ffffff"); d = ImageDraw.Draw(im)
d.rectangle([0, 0, 600, 170], fill="#e0522f"); text(d, 600, 8, 84, "BRING", "#fff")
for r in range(5):
    for c in range(6):
        d.rectangle([20 + c * 95, 200 + r * 108, 105 + c * 95, 298 + r * 108], outline="#b8b8b8", width=4)
        if r < 3 or c < 3:
            d.line([35 + c * 95, 250 + r * 108, 55 + c * 95, 280 + r * 108, 92 + c * 95, 215 + r * 108], fill="#3ba55c", width=11)
text(d, 600, 92, 66, "IT IN!", "#ffe36a"); im.save(T + "/lo_calendar.png")
im = Image.new("RGB", (500, 700), "#f2b632"); d = ImageDraw.Draw(im)
text(d, 500, 60, 120, "LOOPS", "#b3261e")
import math
for k in range(26):
    x, y = 250 + 170 * math.cos(k * 2.4) * (k / 26) ** .5, 440 + 150 * math.sin(k * 2.4) * (k / 26) ** .5
    d.ellipse([x - 30, y - 30, x + 30, y + 30], outline=("#d9332b", "#3a8fd0", "#3ba55c", "#fff4d0")[k % 4], width=16)
im.save(T + "/lo_cereal.png")
# the drawing on the fridge: a whole family... one more kid than anybody remembers, and a dog
im = Image.new("RGB", (900, 680), "#fffdf2"); d = ImageDraw.Draw(im)
d.rectangle([0, 560, 900, 680], fill="#8fd06a"); d.ellipse([740, 30, 860, 150], fill="#ffd84a")
person(d, 130, 610, 28, "#f0c8a0", "#3a8fd0", "#3a3f55", hair="#4a2f1c")
person(d, 330, 610, 28, "#f0c8a0", "#e07aa0", "#5a3f7a", hair="#7a4a24")
person(d, 510, 610, 21, "#f7cf2b", "#d9332b", "#2f6fe0", hat=True)
person(d, 660, 610, 19, "#f0c8a0", "#8a5cc7", "#3ba55c", hair="#d98a2e")
d.rectangle([770, 550, 850, 590], fill="#d9964a"); d.rectangle([835, 510, 885, 560], fill="#d9964a"); d.rectangle([775, 590, 790, 612], fill="#d9964a"); d.rectangle([830, 590, 845, 612], fill="#d9964a")
text(d, 900, 40, 90, "MY FAMILY", "#d9332b"); im.save(T + "/lo_drawing.png")
