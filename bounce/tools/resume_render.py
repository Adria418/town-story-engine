"""Render a story's segments frame by frame, picking up where it stopped (safe across restarts).
    python bounce/tools/resume_render.py <clip> --res 720x1280 --samples 4 [--quality final] [--budget-min 100]
Stops starting new chunks after the time budget; run it again to continue. Prints ALL DONE when every frame exists.
Then join + sound + captions:  python bounce/tools/story_render.py <clip> --only-post ..."""
import argparse, glob, importlib.util, os, subprocess, sys, time

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument("clip")
ap.add_argument("--res", default="720x1280")
ap.add_argument("--samples", default="4")
ap.add_argument("--quality", default="final")
ap.add_argument("--budget-min", type=float, default=100.0)
ap.add_argument("--chunk", type=int, default=48, help="frames per Blender run")
ap.add_argument("--worker", type=int, default=0, help="this worker's number (several can run at once)")
ap.add_argument("--workers", type=int, default=1, help="how many workers share the segments")
a = ap.parse_args()
spec = importlib.util.spec_from_file_location("story", os.path.join(a.clip, "story.py"))
story = importlib.util.module_from_spec(spec)
spec.loader.exec_module(story)
FPS = story.FPS
start = time.time()
total = done = 0
for i, seg in enumerate(story.SEGMENTS):
    t0, t1 = seg[1], seg[2]
    total += int(round(t1 * FPS)) - int(round(t0 * FPS))
for i, seg in enumerate(story.SEGMENTS):
    if i % a.workers != a.worker:
        continue
    t0, t1 = seg[1], seg[2]
    n = int(round(t1 * FPS)) - int(round(t0 * FPS))
    out = os.path.join(a.clip, "segs", str(i))
    fdir = os.path.join(out, "frames")
    while True:
        have = sorted(glob.glob(os.path.join(fdir, "*.png")))
        k = len(have)
        if k >= n:
            break
        if k:                                   # the last file may be cut off by a restart: redo it
            os.remove(have[-1])
            k -= 1
        if (time.time() - start) / 60.0 > a.budget_min:
            print("BUDGET", "segment", i, "frame", k, flush=True)
            sys.exit(0)
        b = min(n, k + a.chunk)
        cmd = [sys.executable, os.path.join(B, "run.py"), os.path.join(a.clip, "story.py"), "--fps", str(FPS),
               "--res", a.res, "--samples", a.samples, "--quality", a.quality, "--sheet-only",
               "--frames", "%d-%d" % (k + 1, b), "--out", out]
        r = subprocess.run(cmd, env=dict(os.environ, SEG=str(i)), capture_output=True, text=True)
        if "done ->" not in r.stdout:
            print("FAILED segment", i, r.stdout[-1500:], r.stderr[-1500:], flush=True)
            sys.exit(1)
        print("segment %d frames %d-%d of %d" % (i, k + 1, b, n), flush=True)
for i in range(len(story.SEGMENTS)):
    done += len(glob.glob(os.path.join(a.clip, "segs", str(i), "frames", "*.png")))
print("frames %d / %d" % (done, total))
print("ALL DONE" if done >= total else "NOT DONE", flush=True)
