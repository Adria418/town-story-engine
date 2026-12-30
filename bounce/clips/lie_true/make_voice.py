"""the locked narration voice: Kokoro am_adam at 0.9, then 1.3x with the pitch"""
import os, re, subprocess, sys
import numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")
sys.path[:0] = [os.path.join(R, "audio_tools"), R]
import make_voice as M
from kokoro_onnx import Kokoro
D = os.path.dirname(os.path.abspath(__file__))
t = Kokoro(os.path.join(M.KOKORO_DIR, "kokoro-v1.0.onnx"), os.path.join(M.KOKORO_DIR, "voices-v1.0.bin"))
out = []
for line in open(os.path.join(D, "script.txt")).read().strip().splitlines():
    for s in re.findall(r'[^.!?]+[.!?]+"?(?:[^.!?]*yelled\.)?|[^.!?]+$', line):
        s = s.strip().replace('"', "")
        if not s:
            continue
        a, sr = t.create(s, voice="am_adam", speed=0.9, lang="en-us")
        k = np.where(abs(a) > 0.01)[0]
        out += [a[max(0, k[0] - int(.02 * sr)):k[-1] + int(.06 * sr)], np.zeros(int(.2 * sr), np.float32)]
a = np.concatenate(out).astype(np.float32)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-af",
                f"asetrate={sr}*1.3,aresample=48000,loudnorm=I=-16:TP=-1.5", "-ar", "48000", os.path.join(D, "audio", "vo_raw.wav")], input=a.tobytes(), check=True)
