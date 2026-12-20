# -*- coding: utf-8 -*-
"""
Daniel in der Löwengrube - 9:16 Viral Short Engine (1080x1920, 30fps, ~31.3s)
Engineered for 70%+ Retention & Instant Hook:
- Hook in first 1.5s: "Sie warfen ihn lebendig in eine Grube voller hungriger Löwen!"
- Fast 10-second image cuts (Lions -> Angel -> Triumphant Dawn)
- Optimized Fast Slice Rendering (~50 fps)
Output: storage/daniel/output/daniel_short_9x16.mp4
"""

import os
import sys
import json
import time
import subprocess
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

sys.stdout.reconfigure(encoding='utf-8')
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

out_dir = "storage/daniel/output"
img_dir = "storage/daniel/images"
audio_dir = "storage/daniel/audio"
os.makedirs(out_dir, exist_ok=True)

audio_file = os.path.join(audio_dir, "daniel_short_master.mp3")
out_short = os.path.join(out_dir, "daniel_short_9x16.mp4")

# Clean previous file if any
if os.path.exists(out_short):
    try: os.remove(out_short)
    except: pass

def get_audio_duration(file_path):
    cmd = [ffmpeg, "-i", file_path]
    res = subprocess.run(cmd, stderr=subprocess.PIPE, text=True)
    for line in res.stderr.splitlines():
        if "Duration:" in line:
            parts = line.split("Duration:")[1].split(",")[0].strip().split(":")
            h, m, s = float(parts[0]), float(parts[1]), float(parts[2])
            return h * 3600 + m * 60 + s
    return 31.3

seg_dur = round(get_audio_duration(audio_file), 2)
fps = 30
total_frames = int(seg_dur * fps)
out_w, out_h = 1080, 1920

print(f"Building High-Retention 9:16 Short ({out_w}x{out_h}, {total_frames} frames, {seg_dur:.2f}s)...")

# Preload images
raw_img_lions = cv2.imread(os.path.join(img_dir, "scene_daniel_lions.jpg"))
raw_img_angel = cv2.imread(os.path.join(img_dir, "scene_daniel_angel.jpg"))
raw_img_dawn  = cv2.imread(os.path.join(img_dir, "scene_daniel_dawn.jpg"))

def get_vertical_frame(img, progress, zoom_start=1.0, zoom_end=1.10, center_bias_x=0.50):
    ih, iw = img.shape[:2]
    target_aspect = out_w / out_h
    cur_zoom = zoom_start + (zoom_end - zoom_start) * progress
    crop_h = int(ih / cur_zoom)
    crop_w = int(crop_h * target_aspect)
    if crop_w > iw:
        crop_w = iw
        crop_h = int(crop_w / target_aspect)
    cx = int(iw * center_bias_x)
    cy = int(ih * 0.50)
    x1 = max(0, min(iw - crop_w, cx - crop_w // 2))
    y1 = max(0, min(ih - crop_h, cy - crop_h // 2))
    cropped = img[y1:y1+crop_h, x1:x1+crop_w]
    return cv2.resize(cropped, (out_w, out_h), interpolation=cv2.INTER_LINEAR)

font_top = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 36)
font_badge = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 26)
font_sub = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 42)

# Subtitle sentences timed to the 30.5s audio
short_subtitles = [
    (0.2, 3.8, "Sie warfen ihn lebendig in eine Grube voller hungriger Löwen! 😱"),
    (3.8, 7.8, "Die gewaltigen Raubkatzen umkreisten Daniel in der Dunkelheit."),
    (7.8, 12.5, "Doch statt in Panik zu geraten, faltete er die Hände und betete."),
    (12.5, 17.5, "Mitten in der Nacht erschien ein strahlender Engel! ✨"),
    (17.5, 22.0, "Er verschloss den Bestien das Maul – sie wurden sanft wie Kätzchen! 🦁"),
    (22.0, 26.5, "Am Morgen fand der König Daniel völlig unverletzt! 🎉"),
    (26.5, 31.0, "Wahre Treue besiegt jede Angst! Like & Abonniere für mehr Wunder! ❤️")
]

sub_x1, sub_y1 = 80, 1420
sub_x2, sub_y2 = 1000, 1740
sy1_slice, sy2_slice = sub_y1 - 30, sub_y2 + 10
slice_h = sy2_slice - sy1_slice
max_text_w = 840

cached_subs = []
for start_s, end_s, raw_text in short_subtitles:
    words = raw_text.split()
    lines = []
    curr = []
    for w in words:
        cand = " ".join(curr + [w])
        bw = font_sub.getbbox(cand)[2] - font_sub.getbbox(cand)[0]
        if bw > max_text_w:
            lines.append(" ".join(curr))
            curr = [w]
        else:
            curr.append(w)
    if curr:
        lines.append(" ".join(curr))
        
    img = Image.new("RGBA", (out_w, slice_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    
    box_top = 30
    box_bot = box_top + (sub_y2 - sub_y1)
    d.rounded_rectangle([sub_x1, box_top, sub_x2, box_bot], radius=24, fill=(10, 14, 22, 235), outline=(245, 158, 11), width=3)
    
    pill_label = "DANIEL 6  •  BIBELWUNDER IN 3D"
    pw = font_badge.getbbox(pill_label)[2] - font_badge.getbbox(pill_label)[0] + 50
    d.rounded_rectangle([sub_x1 + 30, box_top - 22, sub_x1 + 30 + pw, box_top + 22], radius=12, fill=(20, 28, 44, 255), outline=(245, 158, 11), width=2)
    d.ellipse([sub_x1 + 44, box_top - 7, sub_x1 + 58, box_top + 7], fill=(245, 158, 11))
    d.text((sub_x1 + 66, box_top - 15), pill_label, font=font_badge, fill=(253, 224, 71))
    
    line_h = 54
    tot_h = len(lines) * line_h
    start_y = box_top + (box_bot - box_top - tot_h) // 2 + 8
    
    for idx, line in enumerate(lines):
        b = font_sub.getbbox(line)
        lw = b[2] - b[0]
        lx = (out_w - lw) // 2
        ly = start_y + idx * line_h
        d.text((lx + 2, ly + 2), line, font=font_sub, fill=(0, 0, 0, 220))
        col = (255, 235, 110) if idx == 0 else (240, 248, 255)
        d.text((lx, ly), line, font=font_sub, fill=col)
        
    rgba = np.array(img, dtype=np.uint8)
    cached_subs.append({
        "start_s": start_s,
        "end_s": end_s,
        "bgr": rgba[:, :, :3],
        "alpha": (rgba[:, :, 3].astype(np.float32) / 255.0)[:, :, None]
    })

print(f"Pre-rendered {len(cached_subs)} fast high-retention German Short subtitle overlays.")

cmd = [
    ffmpeg, "-y",
    "-f", "rawvideo",
    "-vcodec", "rawvideo",
    "-s", f"{out_w}x{out_h}",
    "-pix_fmt", "bgr24",
    "-r", str(fps),
    "-i", "-",
    "-i", audio_file,
    "-c:v", "libx264",
    "-preset", "faster",
    "-crf", "18",
    "-pix_fmt", "yuv420p",
    "-c:a", "aac",
    "-b:a", "192k",
    "-shortest",
    out_short
]
proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

# Top Hook Header (only top 220px)
banner_img = Image.new("RGBA", (out_w, 220), (0, 0, 0, 0))
bd = ImageDraw.Draw(banner_img)
for y in range(220):
    a = int(190 * (1.0 - y / 220.0))
    bd.line([(0, y), (out_w, y)], fill=(6, 10, 18, a))

# Eye-catching top hook badge
bd.rounded_rectangle([60, 40, out_w - 60, 108], radius=22, fill=(220, 38, 38, 235), outline=(255, 255, 255), width=2)
bd.text(((out_w - 480)//2, 54), "ÜBERLEBT ER DIE LÖWEN?! 🦁", font=font_top, fill=(255, 255, 255))
bd.text(((out_w - 530)//2, 136), "Daniel in der Löwengrube", font=font_top, fill=(255, 230, 120))

b_rgba = np.array(banner_img, dtype=np.uint8)
top_bgr = b_rgba[:, :, :3]
top_alpha = (b_rgba[:, :, 3].astype(np.float32) / 255.0)[:, :, None]

# Render loop
start_render = time.time()
print_interval = 250

for frame_idx in range(total_frames):
    t_sec = frame_idx / fps
    progress = frame_idx / total_frames
    
    # 3 Fast Dramatic Cuts:
    # 0.0s - 10.5s: Lions Pit prowling in the dark
    # 10.5s - 21.0s: The Angel & Tamed Lions
    # 21.0s - End: King Darius & Triumphant Dawn
    if t_sec < 10.5:
        p = t_sec / 10.5
        frame = get_vertical_frame(raw_img_lions, p, zoom_start=1.0, zoom_end=1.09, center_bias_x=0.50)
    elif t_sec < 21.0:
        p = (t_sec - 10.5) / 10.5
        frame = get_vertical_frame(raw_img_angel, p, zoom_start=1.0, zoom_end=1.10, center_bias_x=0.52)
    else:
        p = (t_sec - 21.0) / (seg_dur - 21.0)
        frame = get_vertical_frame(raw_img_dawn, p, zoom_start=1.02, zoom_end=1.11, center_bias_x=0.50)
        
    # Apply top header (only top 220px slice)
    frame[:220, :] = (frame[:220, :] * (1.0 - top_alpha) + top_bgr * top_alpha).astype(np.uint8)
    
    # Apply active subtitle overlay
    current_sub = None
    for sub in cached_subs:
        if sub["start_s"] <= t_sec <= sub["end_s"]:
            current_sub = sub
            break
        elif t_sec < sub["start_s"]:
            break
            
    if current_sub:
        alpha = current_sub["alpha"]
        frame[sy1_slice:sy2_slice, :] = (frame[sy1_slice:sy2_slice, :] * (1.0 - alpha) + current_sub["bgr"] * alpha).astype(np.uint8)
        
    proc.stdin.write(frame.tobytes())
    
    if (frame_idx + 1) % print_interval == 0 or frame_idx == total_frames - 1:
        elapsed = time.time() - start_render
        fps_act = (frame_idx + 1) / elapsed
        eta = (total_frames - frame_idx - 1) / fps_act
        print(f"  Short Frame {frame_idx + 1}/{total_frames} ({progress*100:.1f}%) | {fps_act:.1f} fps | ETA: {eta:.0f}s")

proc.stdin.close()
proc.wait()

print(f"9:16 Daniel Short Complete: {out_short} ({os.path.getsize(out_short)/(1024*1024):.2f} MB)")

