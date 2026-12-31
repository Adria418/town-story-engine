"""Narration: Kokoro am_adam at 0.9, 1.3x with the pitch, clean line endings (audio_tools/adam.py say), nothing else done to the voice.
User, 2026-12-31: the "clean endings" Adam with a 0.4 s gap between lines"""
import os, re, subprocess, sys
import numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")
sys.path[:0] = [os.path.join(R, "audio_tools"), R]
from adam import Adam
D = os.path.dirname(os.path.abspath(__file__))
A, out, n = Adam(), [], 0
for line in open(os.path.join(D, "script.txt")).read().strip().split("\n"):
    q = line.replace('"', "").replace("POOF", "poof")
    for s in re.findall(r'[^.!?]+[.!?]+(?:\s+(?:I yelled|he said|I said|my brother cried)\.)?', q):
        a, sr = A.say(s.strip())
        out += [np.asarray(a, np.float32), np.zeros(int(.4 * 1.3 * sr), np.float32)]; n += 1
x = np.concatenate(out)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-af",
                f"asetrate={int(sr*1.3)},aresample=48000,loudnorm=I=-16:TP=-1.5", "-ar", "48000", os.path.join(D, "audio", "vo_raw.wav")], input=x.tobytes(), check=True)
print(n, "lines", round(len(x) / sr / 1.3, 1), "s")
