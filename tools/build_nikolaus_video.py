# -*- coding: utf-8 -*-
"""
German Sankt Nikolaus 16:9 Full HD Sing-Along Music Video Engine (1920x1080, 30fps)
Song: 'Lasst uns froh und munter sein'
Audio: Authentic German Cathedral Children's Choir & Grand Piano (Braunschweiger Domsingschule)
Duration: 112.5s (5 Traditional Verses + Grand Finale)
Features:
- Full children's choir singing WITH rich grand piano accompaniment.
- 3D Pixar scene with Ken Burns slow cinematic camera drift.
- Multi-point pulsating warm golden lantern & candle glow (soft Gaussian diffusion).
- 140 procedural soft falling snowflakes with horizontal wind flutter.
- 80 magical golden sparkle dust particles (Sternenstaub) rising from the boots.
- Glowing Sing-Along Karaoke Subtitle Pill with German lyrics synchronized to choir & piano.
Output: storage/nikolaus/output/nikolaus_lied_16x9.mp4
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
out_video = os.path.join(out_dir, "nikolaus_lied_16x9.mp4")

if not os.path.exists(img_path) or not os.path.exists(audio_path):
    print("Error: Image or audio missing!")
    sys.exit(1)

base_bgr = cv2.imread(img_path)
orig_h, orig_w = base_bgr.shape[:2]
fps = 30
duration = 112.5
total_frames = int(duration * fps)
out_w, out_h = 1920, 1080

print(f"Loaded image: {orig_w}x{orig_h}")
print(f"Rendering {total_frames} frames ({duration}s at {fps} fps) to 1920x1080...")

# 1. Precompute Soft Atmospheric Radial Glow
glow_layer = np.zeros((out_h, out_w, 3), dtype=np.float32)
cv2.circle(glow_layer, (int(out_w * 0.52), int(out_h * 0.74)), 260, (20, 75, 135), -1)
cv2.circle(glow_layer, (int(out_w * 0.82), int(out_h * 0.36)), 190, (15, 65, 125), -1)
glow_layer = cv2.GaussianBlur(glow_layer, (151, 151), 0)

# 2. Procedural Snowflakes (140 flakes)
np.random.seed(2026)
snowflakes = []
for _ in range(140):
    snowflakes.append({
        'x': float(np.random.uniform(0, orig_w)),
        'y': float(np.random.uniform(0, orig_h)),
        'speed_y': float(np.random.uniform(1.2, 3.8)),
        'drift_x': float(np.random.uniform(-0.6, 0.4)),
        'size': int(np.random.choice([2, 3, 4, 5, 6], p=[0.35, 0.35, 0.15, 0.10, 0.05])),
        'alpha': float(np.random.uniform(0.35, 0.85)),
        'sway_phase': float(np.random.uniform(0, 2 * np.pi)),
        'sway_speed': float(np.random.uniform(1.5, 3.0))
    })

# 3. Golden Sparkle Dust Particles (80 Sternenstaub particles)
sparkles = []
for _ in range(80):
    sparkles.append({
        'x': float(np.random.uniform(0.35, 0.75) * orig_w),
        'y': float(np.random.uniform(0.60, 0.95) * orig_h),
        'vx': float(np.random.uniform(-0.4, 0.4)),
        'vy': float(np.random.uniform(-1.0, -2.4)),
        'size': int(np.random.choice([2, 3, 4], p=[0.6, 0.3, 0.1])),
        'life': float(np.random.uniform(0.2, 1.0)),
        'decay': float(np.random.uniform(0.012, 0.025)),
        'color': (int(np.random.randint(40, 80)), int(np.random.randint(180, 220)), int(np.random.randint(235, 255)))
    })

# 4. Synchronized Sing-Along Lyrics (Exact alignment with choir & piano)
lyrics_timeline = [
    (0.0, 7.5, "🎅 SANKT NIKOLAUS KOMMT HEUTE NACHT!", "Singt alle mit beim großen Nikolauslied! 🥾✨"),
    (7.5, 16.0, "⭐ Lasst uns froh und munter sein", "und uns ganz von Herzen freun! ✨"),
    (16.0, 26.5, "🎶 Lustig, lustig, traleralera!", "Bald ist Nik'lausabend da! 🎅"),
    (26.5, 36.0, "🍎 Dann stell' ich den Teller auf,", "Nik'laus legt gewiss was drauf! 🌰"),
    (36.0, 46.5, "🎶 Lustig, lustig, traleralera!", "Bald ist Nik'lausabend da! 🎅"),
    (46.5, 56.0, "🌙 Wenn ich schlaf', dann träume ich:", "Jetzt bringt Nik'laus was für mich! 🎁"),
    (56.0, 66.5, "🎶 Lustig, lustig, traleralera!", "Bald ist Nik'lausabend da! 🎅"),
    (66.5, 76.5, "🥾 Wenn ich aufsteh', eilig lauf'", "ich zum Teller hin darauf! 🍊"),
    (76.5, 87.0, "⭐ Lustig, lustig, traleralera!", "Nun war Nik'lausabend da! 🎉"),
    (87.0, 98.0, "🎄 Nik'laus ist ein guter Mann,", "dem man nicht genug danken kann! 🌟"),
    (98.0, 108.5, "🎶 Lustig, lustig, traleralera!", "Nun war Nik'lausabend da! 🎅"),
    (108.5, 112.5, "🎁 Frohen Nikolaustag allerseits!", "Schaut schnell in eure geputzten Stiefel! 🥾🍎")
]

# Fonts
font_title = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 20)
font_badge = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 16)
font_lyric_main = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 36)
font_lyric_sub = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 30)

# Pre-render Cards
lyric_cards = {}
for start_t, end_t, l1, l2 in lyrics_timeline:
    cw, ch = 1480, 130
    c_img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    c_draw = ImageDraw.Draw(c_img)
    c_draw.rounded_rectangle([0, 0, cw - 1, ch - 1], radius=24, fill=(16, 20, 34, 230), outline=(255, 200, 50), width=3)
    c_draw.rounded_rectangle([4, 4, cw - 5, ch - 5], radius=20, outline=(220, 38, 38), width=2)
    
    b1 = font_lyric_main.getbbox(l1)
    w1 = b1[2] - b1[0]
    c_draw.text(((cw - w1)//2, 18), l1, font=font_lyric_main, fill=(255, 255, 255))
    
    b2 = font_lyric_sub.getbbox(l2)
    w2 = b2[2] - b2[0]
    c_draw.text(((cw - w2)//2, 68), l2, font=font_lyric_sub, fill=(255, 215, 0))
    
    lyric_cards[(start_t, end_t)] = cv2.cvtColor(np.array(c_img), cv2.COLOR_RGBA2BGRA)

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

# Pre-render Header
header_img = Image.new("RGBA", (out_w, 90), (14, 18, 30, 220))
h_draw = ImageDraw.Draw(header_img)
h_draw.line([(0, 88), (out_w, 88)], fill=(220, 38, 38), width=3)

h_draw.rounded_rectangle([40, 20, 480, 68], radius=24, fill=(220, 38, 38), outline=(255, 215, 0), width=2)
h_draw.text((60, 28), "🎅 SANKT NIKOLAUS • KINDERCHOR & KLAVIER", font=font_badge, fill=(255, 255, 255))

ctitle = "LASST UNS FROH UND MUNTER SEIN (OFFIZIELLES NIKOLAUSLIED)"
cb = font_title.getbbox(ctitle)
cw = cb[2] - cb[0]
h_draw.text(((out_w - cw)//2, 28), ctitle, font=font_title, fill=(255, 215, 0))

h_draw.rounded_rectangle([out_w - 420, 20, out_w - 40, 68], radius=24, fill=(20, 32, 54), outline=(56, 189, 248), width=2)
h_draw.text((out_w - 395, 28), "⭐ TEXT ZUM MITSINGEN", font=font_badge, fill=(56, 189, 248))

header_mat = cv2.cvtColor(np.array(header_img), cv2.COLOR_RGBA2BGRA)

# Video Writer Process
cmd_ffmpeg = [
    ffmpeg, "-y",
    "-f", "rawvideo",
    "-vcodec", "rawvideo",
    "-s", f"{out_w}x{out_h}",
    "-pix_fmt", "bgr24",
    "-r", str(fps),
    "-i", "-",
    "-i", audio_path,
    "-c:v", "libx264",
    "-pix_fmt", "yuv420p",
    "-preset", "veryfast",
    "-crf", "19",
    "-c:a", "aac",
    "-b:a", "256k",
    "-shortest",
    out_video
]

proc = subprocess.Popen(cmd_ffmpeg, stdin=subprocess.PIPE)
print("Rendering Nikolaus 16:9 Choir & Piano Video stream...")
start_time = time.time()

for frame_idx in range(total_frames):
    t_sec = frame_idx / float(fps)
    prog = frame_idx / float(total_frames)
    
    # 1. Living Ken Burns zoom
    zoom = 1.0 + 0.04 * np.sin(prog * np.pi)
    crop_w = int(orig_w / zoom)
    crop_h = int(orig_h / zoom)
    cx = int(orig_w * (0.50 + 0.02 * np.sin(prog * 2 * np.pi)))
    cy = int(orig_h * (0.50 + 0.01 * np.cos(prog * 2 * np.pi)))
    
    x1 = max(0, min(orig_w - crop_w, cx - crop_w // 2))
    y1 = max(0, min(orig_h - crop_h, cy - crop_h // 2))
    
    cropped = base_bgr[y1:y1+crop_h, x1:x1+crop_w]
    frame = cv2.resize(cropped, (out_w, out_h), interpolation=cv2.INTER_LINEAR)
    
    # 2. Warm Pulsing Lantern & Hearth Glow
    pulse = 0.8 + 0.25 * np.sin(t_sec * 3.8)
    frame = cv2.add(frame, (glow_layer * pulse).astype(np.uint8))
    
    # 3. Animate Golden Sparkle Dust
    for sp in sparkles:
        sp['x'] += sp['vx']
        sp['y'] += sp['vy']
        sp['life'] -= sp['decay']
        if sp['life'] <= 0 or sp['y'] < 0.25 * orig_h:
            sp['x'] = float(np.random.uniform(0.38, 0.72) * orig_w)
            sp['y'] = float(np.random.uniform(0.72, 0.94) * orig_h)
            sp['life'] = float(np.random.uniform(0.7, 1.0))
        sx = int(sp['x'] / orig_w * out_w)
        sy = int(sp['y'] / orig_h * out_h)
        if 0 <= sx < out_w and 0 <= sy < out_h:
            cv2.circle(frame, (sx, sy), sp['size'], sp['color'], -1)
            
    # 4. Animate Falling Snowflakes
    for fl in snowflakes:
        fl['y'] += fl['speed_y']
        fl['x'] += fl['drift_x'] + 0.5 * np.sin(t_sec * fl['sway_speed'] + fl['sway_phase'])
        if fl['y'] > orig_h:
            fl['y'] = -10.0
            fl['x'] = float(np.random.uniform(0, orig_w))
        fx = int(fl['x'] / orig_w * out_w)
        fy = int(fl['y'] / orig_h * out_h)
        if 0 <= fx < out_w and 0 <= fy < out_h:
            cv2.circle(frame, (fx, fy), fl['size'], (245, 248, 255), -1)
            if fl['size'] >= 4:
                cv2.circle(frame, (fx, fy), fl['size'] + 2, (180, 200, 240), 1)

    # 5. Overlay Sing-Along Lyrics Card
    active_card = None
    for (st, et), cmat in lyric_cards.items():
        if st <= t_sec < et:
            active_card = cmat
            break
            
    if active_card is not None:
        overlay_rgba(frame, active_card, (out_w - 1480) // 2, out_h - 165)

    # 6. Overlay Static Header
    overlay_rgba(frame, header_mat, 0, 0)

    proc.stdin.write(frame.tobytes())
    
    if frame_idx % 600 == 0:
        elapsed = time.time() - start_time
        fps_speed = (frame_idx + 1) / max(0.1, elapsed)
        progress = (frame_idx / float(total_frames)) * 100
        print(f"  Frame {frame_idx}/{total_frames} ({progress:.1f}%) @ {fps_speed:.1f} fps")

proc.stdin.close()
proc.wait()

total_render_time = time.time() - start_time
print(f"Nikolaus 16:9 Choir & Piano Video rendered in {total_render_time:.2f}s!")
print(f"Output File: {out_video} (Size: {os.path.getsize(out_video)/1024/1024:.2f} MB)")
