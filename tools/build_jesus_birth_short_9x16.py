# -*- coding: utf-8 -*-
"""
Die Geburt Jesu - 9:16 YouTube Short (1080x1920, 30fps, ~34s).
Cuts land exactly on the voiced sentences (short_timeline.json), karaoke subtitles, animated light effects.
Usage:
  python tools/build_jesus_birth_short_9x16.py
  python tools/build_jesus_birth_short_9x16.py --stills 1,10,25
Output: storage/jesus_birth/output/jesus_birth_short_9x16.mp4
"""
import os
import sys
import json
import time
import argparse
import numpy as np
import cv2
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
import jesus_birth_story as S
import jesus_birth_render as R

sys.stdout.reconfigure(encoding="utf-8")
W, H, FPS = 1080, 1920, 30
XF = 0.45
KB = [(1.0, 1.12, 0.0, 0.02), (1.12, 1.0, 0.0, -0.02), (1.0, 1.1, 0.02, 0.0), (1.1, 1.0, -0.02, 0.0), (1.0, 1.15, 0.0, -0.03)]

ap = argparse.ArgumentParser()
ap.add_argument("--stills", default="")
ap.add_argument("--placeholder", action="store_true")
args = ap.parse_args()

tl = json.load(open(os.path.join(S.AUDIO_DIR, "short_timeline.json"), encoding="utf-8"))
lines = tl["lines"]
TOTAL = tl["total_duration"]

imgs = {}
for ln in lines:
    k = ln["image"]
    if k in imgs:
        continue
    p = os.path.join(S.IMG_DIR, f"{k}_v.png")
    if not os.path.exists(p):
        p = os.path.join(S.IMG_DIR, f"{k}.png")
    if not os.path.exists(p) and args.placeholder:
        p = "storage/daniel/images/scene_daniel_dawn.jpg"
    imgs[k] = R.load_image(p, W, H)

fx = R.Effects(W, H, seed=11)
TRACK = R.sub_track([c for ln in lines for c in ln["subs"]])
subs_engine = R.Subtitles(W, box=(70, 1290, 1010, 1500), font_size=58, tag_size=26, max_text_w=860, line_h=72)

# hook header
hdr = Image.new("RGBA", (W, 330), (0, 0, 0, 0))
d = ImageDraw.Draw(hdr)
for k in range(66):
    a = int(200 * (1 - k / 66) ** 1.3)
    d.rectangle([0, k * 5, W, k * 5 + 5], fill=(6, 8, 22, a))
f1, f2 = R.font(76), R.font(46)
x = (W - f1.getlength(S.SHORT_HOOK_TOP)) / 2
d.text((x + 4, 104), S.SHORT_HOOK_TOP, font=f1, fill=(0, 0, 0, 220))
d.text((x, 100), S.SHORT_HOOK_TOP, font=f1, fill=(255, 255, 255))
x = (W - f2.getlength(S.SHORT_HOOK_SUB)) / 2
d.text((x + 3, 203), S.SHORT_HOOK_SUB, font=f2, fill=(0, 0, 0, 220))
d.text((x, 200), S.SHORT_HOOK_SUB, font=f2, fill=R.GOLD_TXT)
HDR_BGR, HDR_A = R.overlay_rgba(hdr)


def ramp(t, a, b):
    return min(max((t - a) / (b - a), 0.0), 1.0)


def line_frame(i, t):
    ln = lines[i]
    vs, ve = ln["vis_start"], ln["vis_end"]
    p = (t - (vs - XF / 2)) / ((ve - vs) + XF)
    frame = R.ken_burns(imgs[ln["image"]], min(max(p, 0), 1), KB[i % len(KB)], W, H)
    return fx.apply(frame, ln["effect"], t)


def render(t):
    idx = next(i for i, ln in enumerate(lines) if t < ln["vis_end"] or i == len(lines) - 1)
    frame = line_frame(idx, t)
    ln = lines[idx]
    if idx + 1 < len(lines) and t > ln["vis_end"] - XF / 2:
        a = R.ease((t - (ln["vis_end"] - XF / 2)) / XF)
        frame = cv2.addWeighted(frame, 1 - a, line_frame(idx + 1, t), a, 0)
    elif idx > 0 and t < ln["vis_start"] + XF / 2:
        a = R.ease((t - (ln["vis_start"] - XF / 2)) / XF)
        frame = cv2.addWeighted(line_frame(idx - 1, t), 1 - a, frame, a, 0)
    # hook header: pops in instantly (slight scale-free slide)
    R.paste(frame, HDR_BGR, HDR_A, 40 - int(40 * ramp(t, 0, 0.3)), 1.0)
    hit = R.pick_sub(TRACK, t, tail=0.3)
    if hit:
        c, toks, ai, a = hit
        subs_engine.composite(frame, toks, ai, "DIE GEBURT JESU  •  LUKAS 2", a)
    return finish(frame, t)


def finish(frame, t):
    g = 1 - ramp(t, TOTAL - 0.8, TOTAL)
    if g < 1:
        frame = (frame.astype(np.float32) * g).astype(np.uint8)
    return frame


os.makedirs(S.OUT_DIR, exist_ok=True)
if args.stills:
    for s in args.stills.split(","):
        t = float(s)
        out = os.path.join(S.OUT_DIR, f"still_9x16_{t:05.1f}.png")
        cv2.imwrite(out, render(t))
        print("saved", out)
    sys.exit(0)

out = os.path.join(S.OUT_DIR, "jesus_birth_short_9x16.mp4")
n = int(TOTAL * FPS)
print(f"Rendering Short {W}x{H} {n} frames ({TOTAL:.1f}s)...")
enc = R.open_encoder(W, H, FPS, os.path.join(S.AUDIO_DIR, "short_master.mp3"), out)
t0 = time.time()
for f in range(n):
    enc.stdin.write(render(f / FPS).tobytes())
    if (f + 1) % 300 == 0:
        el = time.time() - t0
        print(f"  {f + 1}/{n}  {(f + 1) / el:.1f} fps", flush=True)
enc.stdin.close()
enc.wait()
print(f"Done: {out} ({os.path.getsize(out) / 1048576:.1f} MB, {time.time() - t0:.0f}s)")
