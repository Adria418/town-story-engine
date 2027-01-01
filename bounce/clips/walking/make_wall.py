"""the giant wall's stones: python make_wall.py -> assets/textures/wk_wall_col.jpg, wk_wall_nrm.png + wk_wall_h.png, wk_wall_stones.json
Real old stonework: uneven blocks with worn round corners, sandy mortar, chips, thin cracks, rain streaks, moss growing in the joints."""
import json, os, numpy as np, cv2
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."); T = os.path.join(R, "assets", "textures")
r = np.random.RandomState(11); P = 32; W, H = 58, 54; w, h = W * P, H * P
def fbm(sc, oct=5, seed=0):
    q = np.random.RandomState(seed); o = np.zeros((h, w), np.float32); a = 1.; t = 0
    for k in range(oct):
        n = max(2, int(sc * 2 ** k)); o += a * cv2.resize(q.rand(max(2, int(n * h / w) + 1), n + 1).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); t += a; a *= .55
    return o / t
# courses of different heights, blocks of different lengths
st = []; z = 0.; prev = []
while z < H - .5:
    c = min(H - z, r.uniform(3.6, 6.4)); c = H - z if H - z - c < 2.6 else c; y = 0.; cur = []
    while y < W - .1:
        b = r.uniform(4.2, 10.5)
        for _ in range(12):
            if all(abs(y + b - q) > 1.3 for q in prev): break
            b = r.uniform(4.2, 10.5)
        b = W - y if W - y - b < 3.2 else b; st.append([y, z, b, c]); y += b; cur.append(y)
    prev = cur[:-1]; z += c
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); X = xx / P; Z = H - yy / P                 # v up
wx = (fbm(30, 4, 1) - .5) * .7; wz = (fbm(30, 4, 2) - .5) * .7
hgt = np.zeros((h, w), np.float32); col = np.zeros((h, w, 3), np.float32); edge = np.full((h, w), -1., np.float32)
pal = np.array([(150, 146, 140), (163, 158, 150), (138, 138, 140), (171, 162, 146), (128, 129, 134), (156, 150, 147), (146, 138, 126)], np.float32)
for y, z, b, c in st:
    a0, a1, b0, b1 = max(0, int((H - z - c) * P)), min(h, int((H - z) * P) + 1), max(0, int(y * P)), min(w, int((y + b) * P) + 1); s = np.s_[a0:a1, b0:b1]
    px = np.abs(X[s] + wx[s] - y - b / 2) - (b / 2 - .16 - .55); pz = np.abs(Z[s] + wz[s] - z - c / 2) - (c / 2 - .16 - .55)
    d = .55 - (np.hypot(np.maximum(px, 0), np.maximum(pz, 0)) + np.minimum(np.maximum(px, pz), 0))          # inside distance to a rounded edge
    edge[s] = np.maximum(edge[s], d); tilt = r.uniform(-.03, .03, 2)
    m = np.clip(d / .5, 0, 1); m = m * m * (3 - 2 * m); hgt[s] = np.maximum(hgt[s], m * (.75 + r.uniform(0, .25)) + (tilt[0] * (X[s] - y) + tilt[1] * (Z[s] - z)) * m)
    col[s] = np.where((d > 0)[..., None], pal[r.randint(len(pal))] * r.uniform(.9, 1.08), col[s])
big, mid, fine, grit = fbm(5, 5, 3), fbm(22, 5, 4), fbm(110, 3, 5), r.rand(h, w).astype(np.float32); stone = edge > 0
hgt += np.where(stone, (mid - .5) * .30 + (fine - .5) * .16, (fine - .5) * .1)
pits = np.clip((fbm(150, 2, 6) - .72) * 8, 0, 1) * stone * np.clip(fbm(9, 3, 9) * 3 - 1.1, 0, 1); hgt -= pits * .16
col *= (1 + (mid - .5) * .55 + (fine - .5) * .28 + (grit - .5) * .07 - pits * .28)[..., None]
col = np.where(stone[..., None], col, np.array([112, 104, 94], np.float32) * (1 + (fine - .5) * .5)[..., None])       # sandy mortar, set back
shade = np.clip(edge / .3, 0, 1); col *= (.60 + .40 * shade)[..., None]; col *= (1 + .10 * np.clip(1 - np.abs(edge - .42) / .14, 0, 1))[..., None]    # dark joints, worn light rims
crk = np.zeros((h, w), np.uint8)
def crack(x, y, n, a, t):
    for i in range(n):
        a += r.uniform(-.55, .55); q = r.uniform(12, 30); x2, y2 = x + q * np.cos(a), y + q * np.sin(a); cv2.line(crk, (int(x), int(y)), (int(x2), int(y2)), 255, t, cv2.LINE_AA)
        if r.rand() < .16 and n > 6: crack(x2, y2, n // 3, a + r.choice([-1, 1]) * .9, max(1, t - 1))
        x, y = x2, y2
for y, z, b, c in [st[i] for i in r.choice(len(st), 11, replace=False)]: crack((y + b * r.uniform(.2, .8)) * P, (H - z - c) * P + 6, r.randint(6, 13), 1.57 + r.uniform(-.5, .5), 3)
k = cv2.GaussianBlur(crk, (3, 3), 0).astype(np.float32) / 255; col *= (1 - .62 * k)[..., None]; hgt -= .4 * k
drip = cv2.GaussianBlur(np.repeat(np.clip((cv2.resize(r.rand(1, 90).astype(np.float32), (w, 1), interpolation=cv2.INTER_CUBIC) - .58) * 3, 0, 1), h, 0), (31, 1), 0)
col *= (1 - .34 * drip * np.clip(1 - (H - Z) / (14 + 20 * big), 0, 1))[..., None]                          # rain streaks from the cap down
col *= (1 - .30 * np.clip(1 - Z / 9 + (mid - .5), 0, 1))[..., None]; col = col * (.90 + .22 * big)[..., None]           # damp foot, big stains
joint = np.clip(1 - np.maximum(edge, 0) / .55, 0, 1)
g = np.clip((fbm(7, 5, 7) + .26 * np.clip(1 - Z / 13, 0, 1) + .13 * np.clip((Z - 44) / 10, 0, 1) - .80 + .20 * joint + (mid - .5) * .35 + (fine - .5) * .25) * 7, 0, 1)      # moss: joints first, most at the foot
mc = np.array([92, 128, 52], np.float32) * (.72 + .55 * fine + .45 * (mid - .5))[..., None]; col = col * (1 - .88 * g[..., None]) + mc * .88 * g[..., None]; hgt += g * (.10 + .22 * (fine - .4))
cv2.imwrite(T + "/wk_wall_col.jpg", np.clip(col[..., ::-1] * 1.12, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
hb = cv2.GaussianBlur(hgt, (0, 0), 1.1); gx = cv2.Sobel(hb, cv2.CV_32F, 1, 0, ksize=3) / 8 * P * .34; gy = cv2.Sobel(hb, cv2.CV_32F, 0, 1, ksize=3) / 8 * P * .34
n = np.stack([-gx, gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); cv2.imwrite(T + "/wk_wall_nrm.png", ((n[..., ::-1] * .5 + .5) * 255).astype(np.uint8))
cv2.imwrite(T + "/wk_wall_h.png", np.clip(cv2.resize(cv2.GaussianBlur(hgt, (0, 0), 2), (W * 3 + 1, H * 3 + 1), interpolation=cv2.INTER_AREA) * 160, 0, 255).astype(np.uint8))
json.dump([[round(float(v), 3) for v in q] for q in st], open(os.path.join(T, "wk_wall_stones.json"), "w")); print(len(st), "stones", w, h)
