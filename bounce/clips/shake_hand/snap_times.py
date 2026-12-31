"""captions: a word never starts inside a silence between lines (moves it to where the sound starts, and ends the last one where it stops)"""
import json, os, re, subprocess
D = os.path.dirname(os.path.abspath(__file__)); p = os.path.join(D, "timings.json"); t = json.load(open(p))
o = subprocess.run(["ffmpeg", "-hide_banner", "-i", os.path.join(D, "audio", "vo.wav"), "-af", "silencedetect=n=-42dB:d=0.25", "-f", "null", "-"], capture_output=True, text=True).stderr
s = list(zip(map(float, re.findall(r"silence_start: ([\d.]+)", o)), map(float, re.findall(r"silence_end: ([\d.]+)", o)))); T = t["times"]
ends = [i for i, w in enumerate(t["words"][:-1]) if w.rstrip('"')[-1] in ".!?"]
for a, b in s:
    i = min(ends, key=lambda i: abs(T[i + 1][0] - b) + abs(T[i][1] - a))
    if abs(T[i + 1][0] - b) > .08 or abs(T[i][1] - a) > .12:
        print("moved", t["words"][i], T[i], t["words"][i + 1], T[i + 1], "->", a, b)
    if T[i + 1][1] > b + .04 and T[i][0] < a:
        T[i][1], T[i + 1][0] = round(a, 3), round(b - .02, 3)
json.dump(t, open(p, "w"), indent=0)
