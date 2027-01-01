"""leaf picture with see-through edges: python make_nature.py -> assets/textures/wk_leaves.png"""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "assets", "textures"); r = random.Random(4); N = 1024
im = Image.new("RGBA", (N, N), (58, 92, 34, 0)); d = ImageDraw.Draw(im)
def leaf(x, y, a, s, c):
    pts = []; w = .34
    for i in range(13):
        t = i / 12; pts.append((t, w * math.sin(math.pi * t ** .8) * (1 + .12 * (i % 2))))
    f = lambda u, v: (x + s * (u * math.cos(a) - v * math.sin(a)), y + s * (u * math.sin(a) + v * math.cos(a)))
    d.polygon([f(u, v) for u, v in pts] + [f(u, 0) for u, v in reversed(pts)], fill=tuple(int(q * 1.1) for q in c) + (255,))
    d.polygon([f(u, -v) for u, v in pts] + [f(u, 0) for u, v in reversed(pts)], fill=tuple(int(q * .84) for q in c) + (255,))
    d.line([f(0, 0), f(.96, 0)], fill=tuple(min(255, int(q * 1.35)) for q in c) + (255,), width=3)
for k in range(5):                                                 # twigs growing from the middle of the lower edge
    a0 = -math.pi / 2 + (k - 2) * .42; x, y = N / 2, N * .96
    for i in range(11):
        x2, y2 = x + 84 * math.cos(a0), y + 84 * math.sin(a0); d.line([(x, y), (x2, y2)], fill=(86, 66, 44, 255), width=9); a0 += r.uniform(-.16, .16); x, y = x2, y2
        if not 90 < x < N - 90 or y < 110: break
        for s in (-1, 1):
            g = r.uniform(.75, 1.15); leaf(x, y, a0 + s * r.uniform(.5, 1.2), r.uniform(105, 165), (int(74 * g), int(112 * g), int(42 * g)))
    leaf(x, y, a0, 130, (88, 128, 48))
im.resize((512, 512), Image.LANCZOS).save(T + "/wk_leaves.png")
