# -*- coding: utf-8 -*-
"""
German Sankt Nikolaus 9:16 Vertical YouTube Short (1080x1920, 30fps)
Audio: German Children's Choir & Grand Piano (27.5s Hook Cut)
Output: storage/nikolaus/output/nikolaus_short_9x16.mp4
"""

import os
import sys
import time
import subprocess
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

sys.stdout.reconfigure(encoding='utf-8')
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

base_dir = r"storage\nikolaus"
out_dir = os.path.join(base_dir, "output")
img_dir = os.path.join(base_dir, "images")
audio_dir = os.path.join(base_dir, "audio")
os.makedirs(out_dir, exist_ok=True)

img_path = os.path.join(img_dir, "sankt_nikolaus_scene.jpg")
audio_path = os.path.join(audio_dir, "nikolaus_choir_piano_master.mp3")
out_short = os.path.join(out_dir, "nikolaus_short_9x16.mp4")

if not os.path.exists(img_path) or not os.path.exists(audio_path):
    print("Error: Missing assets for short!")
    sys.exit(1)

base_bgr = cv2.imread(img_path)
orig_h, orig_w = base_bgr.shape[:2]
fps = 30
duration = 27.5 # Piano intro + Verse 1 + Refrain 1
total_frames = int(duration * fps)
out_w, out_h = 1080, 1920

print(f"Rendering 9:16 Short ({total_frames} frames, {duration}s) to 1080x1920...")

# 1. Procedural Snowflakes (160 flakes)
np.random.seed(3333)
snowflakes = []
for _ in range(160):
    snowflakes.append({
        'x': float(np.random.uniform(0, out_w)),
        'y': float(np.random.uniform(0, out_h)),
        'speed_y': float(np.random.uniform(1.8, 4.5)),
        'drift_x': float(np.random.uniform(-0.8, 0.6)),
        'size': int(np.random.choice([2, 3, 4, 5, 7], p=[0.30, 0.35, 0.18, 0.12, 0.05])),
        'sway_phase': float(np.random.uniform(0, 2 * np.pi)),
        'sway_speed': float(np.random.uniform(2.0, 4.0))
    })

# 2. Golden Sparkles (70 particles)
sparkles = []
for _ in range(70):
    sparkles.append({
        'x': float(np.random.uniform(0.2, 0.8) * out_w),
        'y': float(np.random.uniform(0.65, 0.95) * out_h),
        'vx': float(np.random.uniform(-0.5, 0.5)),
        'vy': float(np.random.uniform(-1.2, -2.8)),
        'size': int(np.random.choice([2, 3, 4, 5])),
        'life': float(np.random.uniform(0.3, 1.0)),
        'decay': float(np.random.uniform(0.015, 0.035)),
        'color': (int(np.random.randint(40, 80)), int(np.random.randint(190, 225)), int(np.random.randint(240, 255)))
    })

# 3. Soft Atmospheric Glow Mask for 1080x1920
glow_mask = np.zeros((out_h, out_w, 3), dtype=np.float32)
cv2.circle(glow_mask, (int(out_w * 0.50), int(out_h * 0.76)), 280, (25, 80, 145), -1)
glow_mask = cv2.GaussianBlur(glow_mask, (181, 181), 0)

# 4. Short Lyrics Timeline
lyrics_timeline_short = [
    (0.0, 7.5, "🎅 BALD IST NIKOLAUS!", "Stellt heute die Stiefel raus! 🥾✨"),
    (7.5, 16.0, "⭐ Lasst uns froh und munter sein", "und uns ganz von Herzen freun! ✨"),
    (16.0, 27.5, "🎶 Lustig, lustig, traleralera!", "Bald ist Nik'lausabend da! 🎅")
]

# Fonts
font_head_badge = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 28)
font_head_title = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 36)
font_lyric_1 = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 46)
font_lyric_2 = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 38)
font_cta = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 26)

# Pre-render Short Header
header_img = Image.new("RGBA", (out_w, 220), (10, 15, 28, 235))
h_draw = ImageDraw.Draw(header_img)
h_draw.line([(0, 218), (out_w, 218)], fill=(220, 38, 38), width=4)

h_draw.rounded_rectangle([out_w//2 - 270, 25, out_w//2 + 270, 80], radius=28, fill=(220, 38, 38), outline=(255, 215, 0), width=3)
tb_text = "🎅 SANKT NIKOLAUSLIED"
tbb = font_head_badge.getbbox(tb_text)
h_draw.text(((out_w - (tbb[2] - tbb[0]))//2, 33), tb_text, font=font_head_badge, fill=(255, 255, 255))

tt_text = "LASST UNS FROH UND MUNTER SEIN"
ttb = font_head_title.getbbox(tt_text)
h_draw.text(((out_w - (ttb[2] - ttb[0]))//2, 98), tt_text, font=font_head_title, fill=(255, 215, 0))

st_text = "⭐ KINDERCHOR & KLAVIER • ZUM MITSINGEN ⭐"
stb = font_cta.getbbox(st_text)
h_draw.text(((out_w - (stb[2] - stb[0]))//2, 160), st_text, font=font_cta, fill=(56, 189, 248))

header_mat = cv2.cvtColor(np.array(header_img), cv2.COLOR_RGBA2BGRA)

# Pre-render Bottom CTA
footer_img = Image.new("RGBA", (out_w, 140), (10, 15, 28, 235))
f_draw = ImageDraw.Draw(footer_img)
f_draw.line([(0, 2), (out_w, 2)], fill=(255, 200, 50), width=3)
f_draw.rounded_rectangle([50, 25, out_w - 50, 115], radius=24, fill=(20, 30, 50), outline=(220, 38, 38), width=3)
cta_text = "🔔 Ganzes Lied mit allen 5 Strophen auf unserem Kanal!"
cb = font_cta.getbbox(cta_text)
f_draw.text(((out_w - (cb[2] - cb[0]))//2, 50), cta_text, font=font_cta, fill=(255, 255, 255))
footer_mat = cv2.cvtColor(np.array(footer_img), cv2.COLOR_RGBA2BGRA)

# Pre-render Lyrics Cards
short_cards = {}
for st, et, l1, l2 in lyrics_timeline_short:
    cw, ch = 980, 190
    c_img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    c_draw = ImageDraw.Draw(c_img)
    c_draw.rounded_rectangle([0, 0, cw-1, ch-1], radius=28, fill=(14, 18, 32, 235), outline=(255, 215, 0), width=4)
    c_draw.rounded_rectangle([6, 6, cw-7, ch-7], radius=24, outline=(220, 38, 38), width=2)
    
    b1 = font_lyric_1.getbbox(l1)
    w1 = b1[2] - b1[0]
    c_draw.text(((cw - w1)//2, 28), l1, font=font_lyric_1, fill=(255, 255, 255))
    
    b2 = font_lyric_2.getbbox(l2)
    w2 = b2[2] - b2[0]
    c_draw.text(((cw - w2)//2, 105), l2, font=font_lyric_2, fill=(255, 215, 0))
    
    short_cards[(st, et)] = cv2.cvtColor(np.array(c_img), cv2.COLOR_RGBA2BGRA)

def overlay_rgba(dst, src_rgba, x, y):
    h, w = src_rgba.shape[:2]
    dh, dw = dst.shape[:2]
    if x >= dw or y >= dh or x + w <= 0 or y + h <= 0:
        return
    x1, y1 = max(0, x), max(0, y)
    x2, y2 = min(dw, x + w), min(dh, y + h)
    sx1, sy1 = x1 - x, y1 - y
    sx2, sy2 = sx1 + (x2 - x1), sy1 + (y2 - y1)
    
    alpha = src_rgba[sy1:sy2, sx1:sx2, 3].astype(np.float32) / 255.0
    alpha = np.repeat(alpha[:, :, np.newaxis], 3, axis=2)
    bgr = src_rgba[sy1:sy2, sx1:sx2, :3].astype(np.float32)
    dst[y1:y2, x1:x2] = (bgr * alpha + dst[y1:y2, x1:x2].astype(np.float32) * (1.0 - alpha)).astype(np.uint8)

# Audio with clean 1.2s fade out at end of short
temp_short_audio = os.path.join(audio_dir, "short_choir_temp.mp3")
cmd_cut_audio = [
    ffmpeg, "-y",
    "-ss", "0",
    "-t", str(duration),
    "-i", audio_path,
    "-af", f"afade=t=out:st={duration - 1.2}:d=1.2",
    temp_short_audio
]
subprocess.run(cmd_cut_audio, check=True)

# Video Writer Process
cmd_ffmpeg = [
    ffmpeg, "-y",
    "-f", "rawvideo",
    "-vcodec", "rawvideo",
    "-s", f"{out_w}x{out_h}",
    "-pix_fmt", "bgr24",
    "-r", str(fps),
    "-i", "-",
    "-i", temp_short_audio,
    "-c:v", "libx264",
    "-pix_fmt", "yuv420p",
    "-preset", "veryfast",
    "-crf", "19",
    "-c:a", "aac",
    "-b:a", "256k",
    "-shortest",
    out_short
]

proc = subprocess.Popen(cmd_ffmpeg, stdin=subprocess.PIPE)
print("Rendering Nikolaus 9:16 Choir Short stream...")
start_time = time.time()

target_crop_w = int(orig_h * (9.0 / 16.0))
target_crop_h = orig_h

for frame_idx in range(total_frames):
    t_sec = frame_idx / float(fps)
    prog = frame_idx / float(total_frames)
    
    pan_x = int(orig_w * 0.42 + orig_w * 0.10 * np.sin(prog * np.pi))
    x1 = max(0, min(orig_w - target_crop_w, pan_x - target_crop_w // 2))
    y1 = 0
    
    cropped = base_bgr[y1:y1+target_crop_h, x1:x1+target_crop_w]
    frame = cv2.resize(cropped, (out_w, out_h), interpolation=cv2.INTER_LANCZOS4)
    
    pulse = 0.8 + 0.25 * np.sin(t_sec * 3.8)
    frame = cv2.add(frame, (glow_mask * pulse).astype(np.uint8))
    
    for sp in sparkles:
        sp['x'] += sp['vx']
        sp['y'] += sp['vy']
        sp['life'] -= sp['decay']
        if sp['life'] <= 0 or sp['y'] < 0.3 * out_h:
            sp['x'] = float(np.random.uniform(0.2, 0.8) * out_w)
            sp['y'] = float(np.random.uniform(0.70, 0.95) * out_h)
            sp['life'] = float(np.random.uniform(0.7, 1.0))
        sx = int(sp['x'])
        sy = int(sp['y'])
        if 0 <= sx < out_w and 0 <= sy < out_h:
            cv2.circle(frame, (sx, sy), sp['size'], sp['color'], -1)
            
    for fl in snowflakes:
        fl['y'] += fl['speed_y']
        fl['x'] += fl['drift_x'] + 0.6 * np.sin(t_sec * fl['sway_speed'] + fl['sway_phase'])
        if fl['y'] > out_h:
            fl['y'] = -10.0
            fl['x'] = float(np.random.uniform(0, out_w))
        fx = int(fl['x'])
        fy = int(fl['y'])
        if 0 <= fx < out_w and 0 <= fy < out_h:
            cv2.circle(frame, (fx, fy), fl['size'], (250, 250, 255), -1)

    active_card = None
    for (st, et), cmat in short_cards.items():
        if st <= t_sec < et:
            active_card = cmat
            break
            
    if active_card is not None:
        overlay_rgba(frame, active_card, (out_w - 980) // 2, out_h - 380)

    overlay_rgba(frame, header_mat, 0, 0)
    overlay_rgba(frame, footer_mat, 0, out_h - 140)

    proc.stdin.write(frame.tobytes())
    
    if frame_idx % 300 == 0:
        elapsed = time.time() - start_time
        fps_speed = (frame_idx + 1) / max(0.1, elapsed)
        print(f"  Short Frame {frame_idx}/{total_frames} ({frame_idx/total_frames*100:.1f}%) @ {fps_speed:.1f} fps")

proc.stdin.close()
proc.wait()

if os.path.exists(temp_short_audio):
    os.remove(temp_short_audio)

total_render_time = time.time() - start_time
print(f"Nikolaus 9:16 Choir Short rendered in {total_render_time:.2f}s!")
print(f"Output File: {out_short} (Size: {os.path.getsize(out_short)/1024/1024:.2f} MB)")
