"""The opening shake (user, 2026-12-29: "it's like a CapCut shake effect ... look at each start of the video").

Measured frame by frame on 5 Shorts the user recorded (they all use the same effect): frame 1 is zoomed in, crooked and off
to the side; in 0.1 s it snaps back, overshoots the other way, wobbles once more and is still by about 0.5 s. It is a 2D
effect on the finished picture, so nothing is drawn again. Runs before the captions are burned in: they stay still.
On when the clip folder has an `open_shake` file (make_video.py new adds it).
"""
import glob
import math
import os

import cv2
import numpy as np

# seconds -> turn (deg, + = clockwise), zoom, sideways and up/down shift (fraction of width / height)
STEP = 1 / 30
CURVE = [(18, 1.54, -.24, -.02), (13.4, 1.33, -.033, -.025), (5.6, 1.23, .218, -.02), (-.3, 1.16, .063, -.016),
         (-3.8, 1.12, -.079, -.013), (-5.5, 1.10, -.056, -.01), (-5.2, 1.08, .004, -.008), (-3.5, 1.06, .011, -.006),
         (-1.7, 1.05, -.008, -.005), (-.1, 1.04, -.011, -.004), (.8, 1.03, -.001, -.003), (1.2, 1.02, .004, -.002),
         (1.1, 1.013, .002, -.001), (.8, 1.007, 0, 0), (.3, 1.002, 0, 0), (0, 1, 0, 0)]


def at(t):
    u = t / STEP
    k = int(u)
    if k >= len(CURVE) - 1:
        return None
    a, b, f = CURVE[k], CURVE[k + 1], u - k
    return [a[i] + (b[i] - a[i]) * f for i in range(4)]


def warp(img, t):
    c = at(t)
    if c is None:
        return img
    rot, z, dx, dy = c
    h, w = img.shape[:2]
    a = math.radians(rot)
    M = np.array([[z * math.cos(a), -z * math.sin(a), 0], [z * math.sin(a), z * math.cos(a), 0]])
    M[:, 2] = np.array([w / 2 + dx * w, h / 2 + dy * h]) - M[:, :2] @ np.array([w / 2, h / 2])
    return cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)


def apply(fdir, fps):
    for k, f in enumerate(sorted(glob.glob(os.path.join(fdir, "*.png")))):
        if at(k / fps) is None:
            break
        cv2.imwrite(f, warp(cv2.imread(f), k / fps))
