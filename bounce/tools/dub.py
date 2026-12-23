"""Dub a finished clip into another language without restaging it.

    python bounce/tools/dub.py <dst_clip_dir> [max_pause=0.22]

<dst>/beats_<lang>.json = {"source": "<src clip name>", "lang": "es", "signs": {"3 DAYS": "3 DÍAS", ...},
                           "beats": ["one translated line per source beat", ...]}
<dst>/audio/vo_raw.(mp3|wav) = the translated narration (same voice as the source).
   or: add "voice": "em_alex" (a Kokoro voice for that language) and dub.py makes the narration itself, one beat
   at a time, so the word timings need no download. "voice": "eleven:" (or "eleven:<voice id>") does the same with
   the ElevenLabs voice in settings.json, so a dub keeps the channel's narrator. "say": {"Shloop": "Shlup"} respells words for the voice only.

Writes into <dst>:
  audio/vo.wav       tightened voice (same tidy/speed rules as vo_prep.py)
  captions.json      the spoken words + their times (faster-whisper word timestamps; story_render shows these)
  timings.json       the SOURCE words, each source beat's word times stretched onto that beat's span in the new
                     voice, so every "wN" action in the staging still lands inside the right beat
  plan.json          the source plan with translated signs; story.py stub
  audio/music.wav    the source clip's music, reused (looped from its music_raw if the dub runs longer)
"""
import difflib
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
ROOT = os.path.dirname(B)
sys.path.insert(0, os.path.join(ROOT, "audio_tools"))
sys.path.insert(0, HERE)
import narrate as N  # noqa: E402

dst = os.path.abspath(sys.argv[1])
maxp = float(sys.argv[2]) if len(sys.argv) > 2 else 0.22
cfg_path = glob.glob(os.path.join(dst, "beats_*.json"))[0]
cfg = json.load(open(cfg_path, encoding="utf8"))
lang = cfg["lang"]
src = os.path.join(B, "clips", cfg["source"])
A = os.path.join(dst, "audio")
SR = N.SR


def read(path, sr):
    tmp = os.path.join(A, "_tmp.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ar", str(sr), "-ac", "1", tmp], check=True)
    f = wave.open(tmp)
    a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768
    f.close()
    return a


def write(path, a, sr):
    w = wave.open(path, "w")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()


def norm(w):
    w = w.lower()
    for a, b in zip("áéíóúüñ", "aeiouun"):
        w = w.replace(a, b)
    return re.sub(r"[^a-z0-9]", "", w)


# ---------------------------------------------------------------- 0. (optional) Kokoro narration, beat by beat
spans_path = os.path.join(A, "beat_spans.json")


def kokoro_beats():
    import soundfile as sf
    from kokoro_onnx import Kokoro
    kd = os.path.join(os.path.expanduser("~"), ".cache", "kokoro")
    tts = Kokoro(os.path.join(kd, "kokoro-v1.0.onnx"), os.path.join(kd, "voices-v1.0.bin"))
    gap = np.zeros(int(0.14 * SR), np.float32)
    parts, spans, t = [], [], 0.0
    for line in cfg["beats"]:
        said = line
        for w, r in cfg.get("say", {}).items():
            said = re.sub(r"\b%s\b" % re.escape(w), r, said)
        smp, sr = tts.create(said, voice=cfg["voice"], speed=float(cfg.get("speed", 1.0)), lang=cfg.get("tts_lang", lang))
        tmp = os.path.join(A, "_beat.wav")
        sf.write(tmp, np.asarray(smp, np.float32), sr)
        b = N.tidy(read(tmp, SR), SR, maxp)
        spans.append([round(t, 3), round(t + len(b) / SR, 3)])
        parts += [b, gap]
        t += (len(b) + len(gap)) / SR
    write(os.path.join(A, "vo_raw.wav"), np.concatenate(parts[:-1]), SR)
    json.dump(spans, open(spans_path, "w"))
    print("narration made beat by beat with Kokoro (%s): %.1fs" % (cfg["voice"], t))


def eleven_beats():
    """Same as kokoro_beats, with the ElevenLabs voice from settings.json (multilingual model), so the dub keeps
    the channel's narrator. Neighbouring lines go along as context so the beats sound like one read."""
    import urllib.request
    sys.path.insert(0, ROOT)
    import settings
    key = settings.key("ELEVENLABS_API_KEY")
    vc = settings.load()["voice"]
    voice = cfg["voice"].split(":", 1)[1] or vc.get("elevenlabs_voice")
    speed = max(0.7, min(1.2, float(cfg.get("speed", vc.get("speed", 1.0)))))
    gap = np.zeros(int(0.14 * SR), np.float32)
    parts, spans, t = [], [], 0.0
    lines = cfg["beats"]
    for i, line in enumerate(lines):
        said = line
        for w, r in cfg.get("say", {}).items():
            said = re.sub(r"\b%s\b" % re.escape(w), r, said)
        body = dict(text=said, model_id="eleven_multilingual_v2", language_code=lang,
                    previous_text=" ".join(lines[max(0, i - 2):i]) or None,
                    next_text=" ".join(lines[i + 1:i + 3]) or None,
                    voice_settings=dict(stability=0.45, similarity_boost=0.8, speed=speed))
        body = {k: v for k, v in body.items() if v is not None}
        tmp = os.path.join(A, "_beat.mp3")
        for attempt in range(4):
            try:
                req = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/%s" % voice,
                                             data=json.dumps(body).encode(),
                                             headers={"xi-api-key": key, "Content-Type": "application/json",
                                                      "Accept": "audio/mpeg"})
                open(tmp, "wb").write(urllib.request.urlopen(req, timeout=120).read())
                break
            except Exception as e:  # noqa: BLE001
                if attempt == 3:
                    raise
                print("retry beat", i, e)
        b = N.tidy(read(tmp, SR), SR, maxp)
        spans.append([round(t, 3), round(t + len(b) / SR, 3)])
        parts += [b, gap]
        t += (len(b) + len(gap)) / SR
    write(os.path.join(A, "vo_raw.wav"), np.concatenate(parts[:-1]), SR)
    json.dump(spans, open(spans_path, "w"))
    print("narration made beat by beat with ElevenLabs (%s): %.1fs" % (voice, t))


os.makedirs(A, exist_ok=True)
if cfg.get("voice") and not glob.glob(os.path.join(A, "vo_raw.*")):
    eleven_beats() if cfg["voice"].startswith("eleven:") else kokoro_beats()

# ---------------------------------------------------------------- 1. voice: tidy pauses, keep the natural pace
src_tm = json.load(open(os.path.join(src, "timings.json")))
raw = glob.glob(os.path.join(A, "vo_raw.*"))[0]
spans = json.load(open(spans_path)) if os.path.exists(spans_path) else None
a = read(raw, SR) if spans else N.tidy(read(raw, SR), SR, maxp)   # beat-made voice is already tidy
d0 = len(a) / SR
target = float(os.environ.get("DUB_TARGET", src_tm["duration"]))
speed = min(1.25, max(1.0, d0 / target))
tight = os.path.join(A, "_tight.wav")
write(tight, a, SR)
vo = os.path.join(A, "vo.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tight, "-filter:a", "atempo=%.4f" % speed, "-ar", "48000",
                "-ac", "1", vo], check=True)
dur = len(read(vo, SR)) / SR
print("voice %.1fs raw-tidied -> %.1fs (speed %.3f)" % (d0, dur, speed))

# ---------------------------------------------------------------- 2. align the spoken words (faster-whisper)
toks = " ".join(cfg["beats"]).split()
if spans:          # beat-made voice: beats are known exactly, words share each beat by length
    T = []
    for (b0, b1), line in zip(spans, cfg["beats"]):
        ws = line.split()
        wt = [len(norm(w)) + 2 + (3 if w[-1] in ".,?!" else 0) for w in ws]
        b0, b1, c = b0 / speed, b1 / speed, 0
        for w in wt:
            s0 = b0 + (b1 - b0) * c / sum(wt); c += w
            T.append([s0, b0 + (b1 - b0) * c / sum(wt)])
    miss = len(toks)
else:
    from faster_whisper import WhisperModel  # noqa: E402

    pcm = read(vo, 16000)
    model = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = model.transcribe(pcm, language=lang, word_timestamps=True, beam_size=5,
                               initial_prompt=" ".join(cfg["beats"])[:800])
    heard = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
    T = [None] * len(toks)
    sm = difflib.SequenceMatcher(None, [norm(t) for t in toks], [norm(h[0]) for h in heard], autojunk=False)
    for i, j, n in sm.get_matching_blocks():
        for k in range(n):
            T[i + k] = [heard[j + k][1], heard[j + k][2]]
    miss = sum(1 for x in T if x is None)
    T = N.fill(T, toks, dur)
json.dump(dict(words=toks, times=[[round(s, 3), round(e, 3)] for s, e in T], duration=round(dur, 3)),
          open(os.path.join(dst, "captions.json"), "w", encoding="utf8"), ensure_ascii=False, indent=0)
print("aligned %d/%d spoken words (%d filled by weight)" % (len(toks) - miss, len(toks), miss))

# ---------------------------------------------------------------- 3. stretch the source staging onto the new beats
plan = json.load(open(os.path.join(src, "plan.json"), encoding="utf8"))
beats = plan["beats"]
assert len(beats) == len(cfg["beats"]), "need one translated line per source beat (%d)" % len(beats)
sw, st = src_tm["words"], src_tm["times"]
k, src_start, src_idx = 0, [], []          # source beat word ranges (same walk as plan_story._time_beats)
for b in beats:
    n = len(b["text"].split())
    src_idx.append((k, k + n))
    src_start.append(0.0 if not src_start else st[k][0])
    k += n
assert k == len(sw), "source timings do not match the source plan words"
k, new_start = 0, []
for i, line in enumerate(cfg["beats"]):
    new_start.append(0.0 if i == 0 else T[k][0])
    k += len(line.split())
src_start.append(src_tm["duration"]); new_start.append(dur)
words, times = [], []
for i, (w0, w1) in enumerate(src_idx):
    e0, e1, s0, s1 = src_start[i], src_start[i + 1], new_start[i], new_start[i + 1]
    f = (s1 - s0) / max(1e-6, e1 - e0)
    for j in range(w0, w1):
        words.append(sw[j])
        times.append([round(s0 + (st[j][0] - e0) * f, 3), round(s0 + (st[j][1] - e0) * f, 3)])
json.dump(dict(words=words, times=times, duration=round(dur, 3)), open(os.path.join(dst, "timings.json"), "w"),
          indent=0)
long = [(i, round(new_start[i + 1] - new_start[i], 2), round(src_start[i + 1] - src_start[i], 2))
        for i in range(len(beats)) if (new_start[i + 1] - new_start[i]) > 1.35 * (src_start[i + 1] - src_start[i])]
for i, n, o in long:
    print("beat %2d runs %.2fs (was %.2fs): check its shots stay under 3 s" % (i, n, o))

# ---------------------------------------------------------------- 4. plan (translated signs), story stub, music
for b in beats:
    for sg in b.get("signs", []):
        sg["text"] = cfg["signs"].get(sg["text"], sg["text"])
json.dump(plan, open(os.path.join(dst, "plan.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
shutil.copy(os.path.join(src, "story.py"), os.path.join(dst, "story.py"))
music = os.path.join(src, "audio", "music.wav")
if not os.path.exists(music):
    print("no music in", cfg["source"], "(the render adds its usual bed)")
    print("ready:", dst)
    sys.exit(0)
mlen = wave.open(music).getnframes() / wave.open(music).getframerate()
if mlen >= dur + 1.0:
    shutil.copy(music, os.path.join(A, "music.wav"))
else:                                       # same track, just looped longer (never regenerated)
    mraw = (glob.glob(os.path.join(src, "audio", "music_raw.*")) or [music])[0]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-i", mraw, "-t", "%.2f" % (dur + 2),
                    "-ar", "48000", "-ac", "2", os.path.join(A, "music.wav")], check=True)
print("music reused from", cfg["source"], "(%.0fs track, voice %.1fs)" % (mlen, dur))
print("ready:", dst)
