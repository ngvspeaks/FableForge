# -*- coding: utf-8 -*-
"""
Der barmherzige Samariter - 16:9 Full HD Cinematic Video Engine (1920x1080, 30fps)
Features:
- Seamless Ken Burns motion (slow cinematic zoom & pan) on high-res 3D Pixar scenes
- Synchronized scene transitions:
  * 0.0s - 28.0s: The Desert Canyon Road (scene_traveler_road.jpg)
  * 28.0s - 73.0s: The Parable of Compassion & Healing (samariter_helping_scene.jpg)
  * 73.0s - 94.0s: Safe Arrival at the Inn at Twilight (scene_inn_sunset.jpg)
  * 94.0s - 117.6s: The Timeless Moral & Conclusion (samariter_helping_scene.jpg)
- Cinematic German Subtitles (7-9 word bite-sized chunks, auto-wrapped, gold highlights, zero overflow)
- Top subtle cinematic header banner
- Rawvideo FFmpeg stream pipe
Output: storage/samariter/output/samariter_16x9.mp4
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

out_dir = "storage/samariter/output"
img_dir = "storage/samariter/images"
audio_dir = "storage/samariter/audio"
os.makedirs(out_dir, exist_ok=True)

timeline_file = os.path.join(audio_dir, "samariter_timeline.json")
audio_file = os.path.join(audio_dir, "samariter_master_audio.mp3")
out_video = os.path.join(out_dir, "samariter_16x9.mp4")

with open(timeline_file, "r", encoding="utf-8") as f:
    t_data = json.load(f)

total_dur = t_data["total_duration"]
scenes = t_data["scenes"]
fps = 30
total_frames = int(total_dur * fps)
out_w, out_h = 1920, 1080

print(f"Building 16:9 Cinematic Video ({out_w}x{out_h}, {total_frames} frames, {total_dur:.2f}s)...")

# Preload high-resolution scene images
raw_img_road = cv2.imread(os.path.join(img_dir, "scene_traveler_road.jpg"))
raw_img_help = cv2.imread(os.path.join(img_dir, "samariter_helping_scene.jpg"))
raw_img_inn  = cv2.imread(os.path.join(img_dir, "scene_inn_sunset.jpg"))

# Function to crop & apply smooth Ken Burns zoom
def get_ken_burns_frame(img, progress, zoom_start=1.0, zoom_end=1.08, pan_x=0.0, pan_y=0.0):
    ih, iw = img.shape[:2]
    # Current zoom factor
    cur_zoom = zoom_start + (zoom_end - zoom_start) * progress
    crop_w = int(iw / cur_zoom)
    crop_h = int(ih / cur_zoom)
    
    # Calculate crop center with slight pan
    cx = int(iw * (0.5 + pan_x * progress))
    cy = int(ih * (0.5 + pan_y * progress))
    
    x1 = max(0, min(iw - crop_w, cx - crop_w // 2))
    y1 = max(0, min(ih - crop_h, cy - crop_h // 2))
    
    cropped = img[y1:y1+crop_h, x1:x1+crop_w]
    return cv2.resize(cropped, (out_w, out_h), interpolation=cv2.INTER_LINEAR)

# Pre-render Subtitle Chunks with natural pacing and auto-wrap
font_sub = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 36)
font_scene_tag = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 22)
font_top = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 22)

sub_box_x1, sub_box_y1 = 200, 860
sub_box_x2, sub_box_y2 = 1720, 1010
max_text_w = 1400

def build_scene_chunks(scenes_list, max_words=9):
    chunks = []
    for s in scenes_list:
        words = s["text"].split()
        tot_w = len(words)
        dur = s["end_s"] - s["start_s"]
        
        c_list = []
        curr = []
        for w in words:
            curr.append(w)
            has_punct = w.endswith(('.', '!', '?', ';', ':'))
            has_comma = w.endswith(',') and len(curr) >= 5
            is_long = len(curr) >= max_words
            if has_punct or has_comma or is_long:
                c_list.append(" ".join(curr))
                curr = []
        if curr:
            c_list.append(" ".join(curr))
            
        t_ptr = s["start_s"]
        for c_text in c_list:
            c_len = len(c_text.split())
            c_dur = dur * (c_len / tot_w)
            chunks.append({
                "scene": s["scene"],
                "title": s["title"],
                "start_s": t_ptr,
                "end_s": t_ptr + c_dur,
                "text": c_text
            })
            t_ptr += c_dur
    return chunks

all_chunks = build_scene_chunks(scenes, max_words=9)
cached_subs = []

for item in all_chunks:
    raw_text = item["text"]
    title = item["title"]
    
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
        
    img = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    
    # Subtitle Card Box with soft dark tint & golden border
    d.rounded_rectangle([sub_box_x1, sub_box_y1, sub_box_x2, sub_box_y2], radius=18, fill=(10, 14, 22, 225), outline=(245, 158, 11), width=2)
    
    # Scene Title Badge Pill
    badge_label = f"LUKAS 10  •  {title.upper()}"
    bw = font_scene_tag.getbbox(badge_label)[2] - font_scene_tag.getbbox(badge_label)[0] + 40
    d.rounded_rectangle([sub_box_x1 + 30, sub_box_y1 - 16, sub_box_x1 + 30 + bw, sub_box_y1 + 16], radius=8, fill=(20, 28, 44, 255), outline=(245, 158, 11), width=1)
    d.ellipse([sub_box_x1 + 42, sub_box_y1 - 5, sub_box_x1 + 52, sub_box_y1 + 5], fill=(245, 158, 11))
    d.text((sub_box_x1 + 58, sub_box_y1 - 12), badge_label, font=font_scene_tag, fill=(253, 224, 71))
    
    line_h = 48
    tot_h = len(lines) * line_h
    start_y = sub_box_y1 + (sub_box_y2 - sub_box_y1 - tot_h) // 2 + 8
    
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
        "scene": item["scene"],
        "start_s": item["start_s"],
        "end_s": item["end_s"],
        "bgr": rgba[:, :, :3],
        "alpha": rgba[:, :, 3].astype(np.float32) / 255.0
    })

print(f"Pre-rendered {len(cached_subs)} cinematic German subtitle overlays.")

# Pre-render top cinematic bar
top_bar = Image.new("RGBA", (out_w, 75), (8, 12, 20, 200))
d_top = ImageDraw.Draw(top_bar)
d_top.line([(0, 74), (out_w, 74)], fill=(245, 158, 11, 80), width=1)
d_top.rounded_rectangle([40, 18, 360, 56], radius=10, fill=(220, 38, 38, 50), outline=(220, 38, 38), width=1)
d_top.text((55, 24), "BIBELGESCHICHTEN IN 3D", font=font_top, fill=(255, 255, 255))
header_mid = "DAS GLEICHNIS VOM BARMHERZIGEN SAMARITER"
hw = font_top.getbbox(header_mid)[2] - font_top.getbbox(header_mid)[0]
d_top.text(((out_w - hw)//2, 24), header_mid, font=font_top, fill=(255, 230, 130))
d_top.rounded_rectangle([out_w - 320, 18, out_w - 40, 56], radius=10, fill=(15, 23, 42, 100), outline=(56, 189, 248), width=1)
d_top.text((out_w - 295, 24), "LUKAS 10, 25–37", font=font_top, fill=(56, 189, 248))
top_bgr = cv2.cvtColor(np.array(top_bar)[:, :, :3], cv2.COLOR_RGB2BGR)
top_alpha = np.array(top_bar)[:, :, 3].astype(np.float32) / 255.0

# Launch FFmpeg pipe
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
    out_video
]

proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
start_render = time.time()

# Cut transition points
# 0.0s - 28.0s: scene_traveler_road
# 28.0s - 73.0s: samariter_helping_scene
# 73.0s - 94.0s: scene_inn_sunset
# 94.0s - 117.6s: samariter_helping_scene (final moral)
cuts = [
    (0.0, 28.0, raw_img_road, 1.0, 1.07, 0.02, 0.01),
    (28.0, 73.0, raw_img_help, 1.0, 1.06, -0.02, 0.0),
    (73.0, 94.0, raw_img_inn, 1.0, 1.06, 0.01, 0.0),
    (94.0, total_dur + 1.0, raw_img_help, 1.04, 1.10, 0.0, -0.01),
]

for frame_idx in range(total_frames):
    t_sec = frame_idx / fps
    progress = frame_idx / total_frames
    
    # 1. Determine active scene and Ken Burns progress
    frame = None
    for c_start, c_end, c_img, z1, z2, px, py in cuts:
        if c_start <= t_sec < c_end:
            sub_prog = (t_sec - c_start) / max(0.1, c_end - c_start)
            frame = get_ken_burns_frame(c_img, sub_prog, z1, z2, px, py)
            
            # Smooth 12-frame crossfade at cut boundaries
            if t_sec - c_start < 0.4 and c_start > 0:
                fade_alpha = (t_sec - c_start) / 0.4
                # blend with previous scene end
                prev_cut = next(c for c in cuts if c[1] == c_start)
                prev_frame = get_ken_burns_frame(prev_cut[2], 1.0, prev_cut[3], prev_cut[4], prev_cut[5], prev_cut[6])
                frame = cv2.addWeighted(frame, fade_alpha, prev_frame, 1.0 - fade_alpha, 0)
            break
            
    if frame is None:
        frame = get_ken_burns_frame(raw_img_help, 1.0, 1.05, 1.05)
        
    # 2. Overlay Top Cinematic Bar
    frame[:75, :] = (frame[:75, :] * (1.0 - top_alpha[:, :, None]) + top_bgr * top_alpha[:, :, None]).astype(np.uint8)
    
    # 3. Overlay Subtitles
    current_sub = None
    for sub in cached_subs:
        if sub["start_s"] <= t_sec <= sub["end_s"]:
            current_sub = sub
            break
        elif t_sec < sub["start_s"]:
            break
            
    if current_sub:
        sy1, sy2 = sub_box_y1 - 25, sub_box_y2 + 10
        alpha = current_sub["alpha"][sy1:sy2, :][:, :, None]
        frame[sy1:sy2, :] = (frame[sy1:sy2, :] * (1.0 - alpha) + current_sub["bgr"][sy1:sy2, :] * alpha).astype(np.uint8)
        
    proc.stdin.write(frame.tobytes())
    
    if (frame_idx + 1) % 300 == 0 or frame_idx == total_frames - 1:
        elapsed = time.time() - start_render
        fps_act = (frame_idx + 1) / elapsed
        eta = (total_frames - frame_idx - 1) / fps_act
        print(f"  Frame {frame_idx + 1}/{total_frames} ({progress*100:.1f}%) | {fps_act:.1f} fps | ETA: {eta:.0f}s")

proc.stdin.close()
proc.wait()

print(f"16:9 Good Samaritan Video Complete: {out_video} ({os.path.getsize(out_video)/(1024*1024):.2f} MB)")

