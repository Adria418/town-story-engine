"""THE LAST KID OUT textures: python make_textures.py (writes assets/textures/lk_*.png)"""
import os
from PIL import Image, ImageDraw, ImageFont
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")
T = os.path.join(R, "assets", "textures")
F9 = os.path.join(R, "assets", "fonts", "Montserrat-900.ttf")
FR = os.path.join(R, "assets", "fonts", "Fredoka-var.ttf")


def font(p, s):
    return ImageFont.truetype(p, s)


def card(name, w, h, bg, lines, border=None, rnd=0):
    im = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(im)
    if border:
        d.rectangle([8, 8, w - 9, h - 9], outline=border, width=12)
    y = None
    tot = sum(s for (_, s, _, _) in lines) + 18 * (len(lines) - 1)
    y = (h - tot) / 2
    for (txt, s, col, fp) in lines:
        f = font(fp, s)
        tw = d.textlength(txt, font=f)
        d.text(((w - tw) / 2, y - s * 0.12), txt, font=f, fill=col)
        y += s + 18
    im.save(os.path.join(T, name))


card("lk_sign.png", 1600, 260, "#1f3b2c", [("MAPLE HILL SCHOOL", 118, "#f4e9c8", F9)], border="#c9a24a")
card("lk_principal.png", 600, 200, "#e8dcc0", [("PRINCIPAL", 110, "#2a1e16", F9)], border="#8a6a2a")
card("lk_pass.png", 400, 560, "#f5cd30", [("HALL", 120, "#1e2a5a", F9), ("PASS", 120, "#1e2a5a", F9),
                                           ("No. 7", 70, "#b3261e", F9)], border="#1e2a5a")
card("lk_poster1.png", 500, 650, "#e84a3a", [("DON'T", 110, "#ffffff", F9), ("BE", 110, "#ffffff", F9),
                                              ("LAST!", 120, "#ffe36a", F9)], border="#ffffff")
card("lk_poster2.png", 500, 650, "#2f7fd1", [("DOORS", 100, "#ffffff", F9), ("CLOSE", 100, "#ffffff", F9),
                                              ("AT 3:00", 96, "#ffe36a", F9)], border="#ffffff")
card("lk_poster3.png", 500, 650, "#3ba55c", [("NO", 120, "#ffffff", F9), ("RUNNING", 84, "#ffffff", F9),
                                              ("IN HALLS", 80, "#fff2b0", F9)], border="#ffffff")
card("lk_poster4.png", 500, 650, "#f2b632", [("SPELLING", 80, "#3a2a1e", F9), ("BEE", 140, "#3a2a1e", F9),
                                              ("FRIDAY", 80, "#b3261e", F9)], border="#3a2a1e")
card("lk_poster5.png", 500, 650, "#8a5cc7", [("ART", 130, "#ffffff", F9), ("CLUB", 130, "#ffe36a", F9),
                                              ("ROOM 12", 70, "#ffffff", F9)], border="#ffffff")
card("lk_banner.png", 1800, 300, "#1e3a8a", [("GO MAPLE HILL OWLS!", 120, "#ffd84a", F9)], border="#ffd84a")
card("lk_rules.png", 600, 800, "#f4f1e6", [("SCHOOL RULES", 64, "#b3261e", F9), ("1. BE KIND", 52, "#1e2a5a", F9),
                                            ("2. BE ON TIME", 52, "#1e2a5a", F9), ("3. NEVER", 52, "#1e2a5a", F9),
                                            ("BE LAST OUT", 52, "#b3261e", F9)], border="#1e2a5a")
card("lk_office_sign.png", 700, 200, "#1e3a8a", [("OFFICE", 120, "#ffffff", F9)], border="#ffd84a")
card("lk_exit.png", 400, 160, "#b81c1c", [("EXIT", 110, "#ffffff", F9)])
card("lk_lost.png", 600, 200, "#f2b632", [("LOST + FOUND", 70, "#3a2a1e", F9)], border="#3a2a1e")
card("lk_diploma.png", 600, 450, "#f4ecd6", [("CERTIFICATE", 60, "#8a6a2a", F9), ("OF EDUCATION", 44, "#3a2a1e", F9),
                                              ("~~~~~~~~", 50, "#3a2a1e", FR)], border="#8a6a2a")
# kids' drawings for the bulletin board
import random
rng = random.Random(4)
for k in range(4):
    im = Image.new("RGB", (400, 400), "#fbfaf4"); d = ImageDraw.Draw(im)
    col = ["#e84a3a", "#2f7fd1", "#3ba55c", "#f2b632"][k]
    d.ellipse([60, 260, 340, 420], fill="#6ac46a")
    d.ellipse([290, 20, 380, 110], fill="#ffd84a")
    d.rectangle([120, 150, 270, 300], fill=col); d.polygon([(100, 150), (195, 70), (290, 150)], fill="#8a3a2a")
    d.rectangle([180, 230, 215, 300], fill="#5a3a22")
    for j in range(3):
        x = rng.randint(40, 340); d.ellipse([x, 300, x + 30, 330], fill="#ffcf9a")
    im.save(os.path.join(T, "lk_draw%d.png" % k))
print("ok")

# ---- more detail (user 2026-12-28: "Add more detail to each set")
card("lk_marquee.png", 1400, 600, "#1e2a5a", [("HAVE A GREAT", 110, "#ffffff", F9), ("WEEKEND!", 130, "#ffd84a", F9),
                                              ("DISMISSAL 3:00 SHARP", 70, "#ff8a7a", F9)], border="#c9a24a")
card("lk_spirit.png", 1600, 260, "#e84a3a", [("SPIRIT WEEK!", 150, "#ffffff", F9)], border="#ffd84a")
card("lk_room.png", 300, 200, "#f4f1e6", [("ROOM 7", 90, "#1e2a5a", F9)], border="#1e2a5a")
card("lk_bell.png", 500, 300, "#2a2e34", [("BELL", 110, "#ffd84a", F9), ("SYSTEM", 70, "#ffffff", F9)], border="#c9a24a")
card("lk_detention.png", 400, 300, "#f2b8b8", [("DETENTION", 64, "#8a1e1e", F9), ("SLIP", 64, "#8a1e1e", F9)])
for k in range(3):                                      # class photos: rows of blocky smiling heads
    im = Image.new("RGB", (600, 420), "#d8d2c0"); d = ImageDraw.Draw(im)
    d.rectangle([20, 20, 580, 360], fill="#6a8ab0")
    cols = ["#f5cd30", "#e6b48e", "#8a5a3a", "#c88a5a", "#f2d0a0"]
    for row in range(3):
        for c in range(7):
            x, y = 50 + c * 75, 60 + row * 95
            d.rectangle([x, y + 40, x + 50, y + 85], fill=["#e84a3a", "#2f7fd1", "#3ba55c", "#f2b632"][(c + row + k) % 4])
            d.rectangle([x + 8, y, x + 42, y + 38], fill=cols[(c * 3 + row + k) % 5])
            d.ellipse([x + 15, y + 12, x + 19, y + 16], fill="#000"); d.ellipse([x + 31, y + 12, x + 35, y + 16], fill="#000")
            d.arc([x + 15, y + 18, x + 35, y + 32], 0, 180, fill="#000", width=3)
    f = font(F9, 30); t = "CLASS OF %d" % (2019 + k * 2)
    d.text(((600 - d.textlength(t, font=f)) / 2, 370), t, font=f, fill="#2a1e16")
    im.save(os.path.join(T, "lk_class%d.png" % k))
im = Image.new("RGB", (900, 600), "#7ab8e8"); d = ImageDraw.Draw(im)       # a friendly world map
for (x, y, w, h, c) in ((80, 120, 240, 200, "#6ac46a"), (180, 330, 120, 200, "#5ab45a"), (380, 90, 160, 140, "#8ad46a"),
                        (400, 250, 150, 230, "#d8b46a"), (560, 100, 280, 220, "#6ac46a"), (700, 400, 140, 110, "#d8a45a")):
    d.ellipse([x, y, x + w, y + h], fill=c)
d.rectangle([0, 0, 899, 599], outline="#8a6a2a", width=14)
im.save(os.path.join(T, "lk_map.png"))
print("more ok")
