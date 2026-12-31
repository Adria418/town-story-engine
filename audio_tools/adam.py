"""The locked narration voice (Kokoro am_adam, speed 0.9, later sped up 1.3x with the pitch), with clean line endings.

Kokoro's Adam always goes croaky for the last ~0.18 s of whatever he says. So he says one tiny extra word ("pay") after
each line: the croak lands on that word, and it is cut off in the silent gap before its "p". Nothing is pitched or
filtered, so the voice itself stays the same.

    from adam import Adam;  audio, sr = Adam().say("In this town, if you lie, it comes true.")
"""
import os
import numpy as np

SR = 24000
KD = os.path.join(os.path.expanduser("~"), ".cache", "kokoro")
EXTRA = " pˈeɪ."
OPEN = "aæɑɐɔəɚɛɜɪiʊuʌoeɹː"          # last sound is a vowel or r
FADE = 90


def cut_extra(a):
    """Remove the added word: walk back from the end to the silent gap (>= 24 ms) before it. None if there is no gap."""
    h = 48
    n = len(a) // h
    e = 20 * np.log10(np.sqrt((a[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-7)
    e -= np.percentile(e, 95)
    i, quiet, run = np.where(e > -22)[0][-1], e < -38, 0
    first = i
    while i > 0:
        run = run + 1 if quiet[i] else 0
        if run >= 12:
            while i > 0 and quiet[i]:
                i -= 1
            # the extra word lasts 0.1-0.6 s; anything else means the gap belongs to the real line
            return a[:(i + 1) * h].copy() if .08 < (first - i) * h / SR < .7 else None
        i -= 1
    return None


def soften(a, ms=18):
    m = min(len(a), int(ms / 1000 * SR))
    a[-m:] *= .5 + .5 * np.cos(np.linspace(0, np.pi, m))
    return a


class Adam:
    def __init__(self, kokoro=None):
        if kokoro is None:
            from kokoro_onnx import Kokoro
            kokoro = Kokoro(os.path.join(KD, "kokoro-v1.0.onnx"), os.path.join(KD, "voices-v1.0.bin"))
        self.k = kokoro

    def plain(self, text):
        a = self.k.create(text, voice="am_adam", speed=.9, lang="en-us")[0]
        q = np.where(abs(a) > .01)[0]
        return a[max(0, q[0] - 480):q[-1] + 1440].copy()

    def say(self, text):
        """One sentence -> (audio, sample rate). Questions keep their own rising end."""
        text = text.strip().replace('"', "")
        if text.endswith("?"):
            return self.plain(text), SR
        p = self.k.tokenizer.phonemize(text, "en-us").strip().rstrip('.!?,;:…"” ')
        if p[-1] in "pb":                                 # would melt into the extra word's own p
            return self.plain(text), SR
        # after an open sound the extra word needs a comma, or "lie" gets clipped short and sounds like "life"
        a = cut_extra(self.k.create(p + ("," if p[-1] in OPEN else "") + EXTRA, voice="am_adam", speed=.9, is_phonemes=True)[0])
        if a is None:
            return self.plain(text), SR
        q = np.where(abs(a) > .01)[0]
        # open endings (vowels, r) fade like a voice stopping by itself, not like a mouth closing on a p
        return soften(a[max(0, q[0] - 480):], FADE if p[-1] in OPEN else 18), SR

    def read(self, lines, gap=.075, new_thought=.13, inside=.10, speed=1.3):
        """Whole script -> one flowing take (still at normal speed; play it `speed`x faster afterwards).
        gap / new_thought / inside = seconds of silence AFTER the speed-up: between lines, before a line that starts a
        new list entry (blank string in `lines`), and at commas inside a line. Every line gets the same loudness."""
        out, wait = [], 0.
        for s in lines:
            if not s.strip():
                wait = new_thought
                continue
            a = shorten(self.say(s)[0], inside * speed)
            v = a[abs(a) > .02]
            a = a * np.clip(.1 / np.sqrt((v ** 2).mean()), .6, 1.7)
            m = int(.012 * SR)
            a[:m] *= np.linspace(0, 1, m)
            if out:
                out.append(np.zeros(int((wait or gap) * speed * SR), np.float32))
            out.append(a.astype(np.float32))
            wait = 0.
        x = np.concatenate(out)
        return x * min(1, .95 / abs(x).max()), SR


def shorten(a, most):
    """Silences inside a line longer than `most` seconds are cut down to it, in the middle of the silence."""
    h = 48
    n = len(a) // h
    e = 20 * np.log10(np.sqrt((a[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-7)
    q, keep, s = np.r_[e - np.percentile(e, 95) < -42, False], np.ones(len(a), bool), None
    for j in range(n + 1):
        if q[j] and s is None:
            s = j
        elif not q[j] and s is not None:
            extra = (j - s) * h - int(most * SR)
            if s and extra > 0:
                c = (s + j) * h // 2
                keep[c - extra // 2:c - extra // 2 + extra] = False
            s = None
    return a[keep]


def one_go(text, k=None, most=440):
    """THE narration voice: Adam reads long flowing stretches in a single take each. No word is cut; only the
    dead silence where two stretches join is shortened to one of his normal pauses.
    A stretch is as many whole paragraphs of `text` as fit in one Kokoro call. Returns (audio, sr) at normal speed;
    play it 1.3x faster with the pitch (asetrate=24000*1.3) afterwards."""
    k = k or Adam().k
    n = lambda s: len(k.tokenizer.phonemize(s, "en-us"))
    parts = []
    for p in [" ".join(p.split()) for p in text.replace('"', "").strip().split("\n")]:
        if parts and n(parts[-1] + " " + p) <= most:
            parts[-1] += " " + p
        elif p:
            parts.append(p)
    out = []
    for i, p in enumerate(parts):
        a = k.create(p, voice="am_adam", speed=.9, lang="en-us", trim=False)[0]
        q = np.where(abs(a) > .002)[0]                    # only real silence outside this goes, never a word's end
        a = a[max(0, q[0] - 720):q[-1] + 2400]
        out += [a] if i == 0 else [np.zeros(int(.2 * SR), np.float32), a]    # joins end up like Adam's own pauses
    return np.concatenate(out), SR, parts
