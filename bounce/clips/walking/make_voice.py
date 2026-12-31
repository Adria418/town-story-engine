"""Narration the user loves (2026-12-31): Adam reads the script in one go, nothing chopped (audio_tools/adam.py one_go), then 1.3x with the pitch."""
import os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, "..", "..", "..", "audio_tools"))
from adam import one_go
t = open(os.path.join(D, "script.txt"), encoding="utf8").read()
for a in ("THUMP", "BOOM", "SLOW", "FASTER", "FAST", "EVERYBODY RUN"):
    t = t.replace(a, a.lower() if a != "EVERYBODY RUN" else "Everybody run")
x, sr, parts = one_go(t)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-af",
                f"asetrate={int(sr*1.3)},aresample=48000,loudnorm=I=-16:TP=-1.5", "-ar", "48000", "-ac", "1", os.path.join(D, "audio", "vo.wav")], input=x.astype("<f4").tobytes(), check=True)
print(len(parts), "stretches", round(len(x) / sr / 1.3, 1), "s")
for p in parts: print(" ", p[:45], "...", p[-45:])
