# -*- coding: utf-8 -*-
"""
Die Geburt Jesu - 16:9 Full HD video (1920x1080, 30fps).
Scene timing comes from storage/jesus_birth/audio/timeline.json (built by master_jesus_birth_audio.py).
Usage:
  python tools/build_jesus_birth_video_16x9.py                    # full render
  python tools/build_jesus_birth_video_16x9.py --stills 2,20,80   # just save PNG previews at those seconds
Output: storage/jesus_birth/output/jesus_birth_16x9.mp4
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
W, H, FPS = 1920, 1080, 30
XF = 1.0  # cross-dissolve seconds

ap = argparse.ArgumentParser()
ap.add_argument("--stills", default="")
ap.add_argument("--placeholder", action="store_true", help="use any existing image if a scene image is missing")
args = ap.parse_args()

tl = json.load(open(os.path.join(S.AUDIO_DIR, "timeline.json"), encoding="utf-8"))
scenes = tl["scenes"]
TOTAL = tl["total_duration"]
SPEECH_END = tl["speech_end"]

imgs = {}
for sc in scenes:
    k = sc["image"]
    if k in imgs:
        continue
    p = os.path.join(S.IMG_DIR, f"{k}.png")
    if not os.path.exists(p) and args.placeholder:
        p = "storage/daniel/images/scene_daniel_dawn.jpg"
    imgs[k] = R.load_image(p, W, H)

fx = R.Effects(W, H)
subs_engine = R.Subtitles(W, box=(210, 880, 1710, 1020), font_size=40, tag_size=22, max_text_w=1380, line_h=52)
TRACK = R.sub_track([dict(c, meta=sc) for sc in scenes for c in sc["subs"]])

# --- static overlays --------------------------------------------------------
f_top = R.font(22)
top = Image.new("RGBA", (W, 84), (0, 0, 0, 0))
d = ImageDraw.Draw(top)
d.rectangle([0, 0, W, 84], fill=(10, 12, 28, 175))
d.line([(0, 83), (W, 83)], fill=R.GOLD, width=2)
lw = f_top.getlength(S.TOP_LEFT) + 44
d.rounded_rectangle([40, 19, 40 + lw, 65], radius=10, fill=(185, 28, 28, 240), outline=(255, 255, 255), width=1)
d.text((62, 28), S.TOP_LEFT, font=f_top, fill=(255, 255, 255))
d.text(((W - f_top.getlength(S.TOP_CENTER)) / 2, 28), S.TOP_CENTER, font=f_top, fill=(240, 244, 255))
d.text((W - f_top.getlength(S.TOP_RIGHT) - 50, 28), S.TOP_RIGHT, font=f_top, fill=R.GOLD_TXT)
TOP_BGR, TOP_A = R.overlay_rgba(top)


def title_card(big, small, big_size=110, small_size=40):
    img = Image.new("RGBA", (W, 330), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fb, fs = R.font(big_size), R.font(small_size)
    for k in range(60):  # soft dark band so the title reads on bright images
        a = int(120 * np.sin(np.pi * k / 60))
        d.rectangle([0, 10 + k * 5, W, 15 + k * 5], fill=(5, 6, 18, a))
    bx = (W - fb.getlength(big)) / 2
    for o in range(8, 0, -2):  # soft glow
        d.text((bx, 40), big, font=fb, fill=(255, 190, 60, 18), stroke_width=o, stroke_fill=(255, 190, 60, 18))
    d.text((bx + 4, 44), big, font=fb, fill=(0, 0, 0, 200))
    d.text((bx, 40), big, font=fb, fill=(255, 226, 140))
    sx = (W - fs.getlength(small)) / 2
    d.line([(W / 2 - 260, 200), (W / 2 + 260, 200)], fill=R.GOLD, width=2)
    d.text((sx + 2, 222), small, font=fs, fill=(0, 0, 0, 200))
    d.text((sx, 220), small, font=fs, fill=(245, 245, 255))
    return R.overlay_rgba(img)


INTRO_BGR, INTRO_A = title_card("DIE GEBURT JESU", "Die Geschichte der allerersten Weihnacht")
OUTRO_BGR, OUTRO_A = title_card("FROHE WEIHNACHTEN", "Abonnieren für mehr Bibelgeschichten in 3D")


def ramp(t, a, b):
    return min(max((t - a) / (b - a), 0.0), 1.0)


def scene_frame(i, t):
    sc = scenes[i]
    vs, ve = sc["vis_start"], sc["vis_end"]
    p = (t - (vs - XF / 2)) / ((ve - vs) + XF)
    frame = R.ken_burns(imgs[sc["image"]], min(max(p, 0), 1), sc["kb"], W, H)
    return fx.apply(frame, sc["effect"], t)


def render(t):
    # which scene(s)
    idx = next(i for i, sc in enumerate(scenes) if t < sc["vis_end"] or i == len(scenes) - 1)
    frame = scene_frame(idx, t)
    sc = scenes[idx]
    if idx + 1 < len(scenes) and t > sc["vis_end"] - XF / 2:
        a = R.ease((t - (sc["vis_end"] - XF / 2)) / XF)
        frame = cv2.addWeighted(frame, 1 - a, scene_frame(idx + 1, t), a, 0)
    elif idx > 0 and t < sc["vis_start"] + XF / 2:
        a = R.ease((t - (sc["vis_start"] - XF / 2)) / XF)
        frame = cv2.addWeighted(scene_frame(idx - 1, t), 1 - a, frame, a, 0)

    # top bar after the intro title
    tb = ramp(t, 2.6, 3.4) * (1 - ramp(t, SPEECH_END + 0.3, SPEECH_END + 1.0))
    if tb > 0:
        R.paste(frame, TOP_BGR, TOP_A, 0, tb)
    # intro title card
    ia = ramp(t, 0.4, 1.2) * (1 - ramp(t, 2.4, 3.0))
    if ia > 0:
        R.paste(frame, INTRO_BGR, INTRO_A, 330 - int(12 * ia), ia)
    # outro card
    oa = ramp(t, SPEECH_END + 0.6, SPEECH_END + 1.6)
    if oa > 0:
        R.paste(frame, OUTRO_BGR, OUTRO_A, 360, oa)
    # karaoke subtitles
    hit = R.pick_sub(TRACK, t)
    if hit:
        c, toks, ai, a = hit
        tag = f"{S.SUB_TAG}  •  SZENE {c['meta']['scene']}: {c['meta']['title'].upper()}"
        subs_engine.composite(frame, toks, ai, tag, a)
    # global fade in/out
    g = ramp(t, 0.0, 1.2) * (1 - ramp(t, TOTAL - 1.8, TOTAL))
    if g < 1:
        frame = (frame.astype(np.float32) * g).astype(np.uint8)
    return frame


os.makedirs(S.OUT_DIR, exist_ok=True)
if args.stills:
    for s in args.stills.split(","):
        t = float(s)
        out = os.path.join(S.OUT_DIR, f"still_16x9_{t:05.1f}.png")
        cv2.imwrite(out, render(t))
        print("saved", out)
    sys.exit(0)

out = os.path.join(S.OUT_DIR, "jesus_birth_16x9.mp4")
n = int(TOTAL * FPS)
print(f"Rendering {W}x{H} {n} frames ({TOTAL:.1f}s)...")
enc = R.open_encoder(W, H, FPS, os.path.join(S.AUDIO_DIR, "master_audio.mp3"), out)
t0 = time.time()
for f in range(n):
    enc.stdin.write(render(f / FPS).tobytes())
    if (f + 1) % 300 == 0:
        el = time.time() - t0
        print(f"  {f + 1}/{n}  {(f + 1) / el:.1f} fps  ETA {(n - f - 1) / ((f + 1) / el):.0f}s", flush=True)
enc.stdin.close()
enc.wait()
print(f"Done: {out} ({os.path.getsize(out) / 1048576:.1f} MB, {time.time() - t0:.0f}s)")
