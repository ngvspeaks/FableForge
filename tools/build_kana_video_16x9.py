# -*- coding: utf-8 -*-
"""
Die Hochzeit zu Kana - 16:9 Full HD Cinematic Video Engine (1920x1080, 30fps)
Fast Sliced Blending (~50 fps):
- Seamless Ken Burns motion (cinematic zoom & slow pan) on high-res 3D Pixar scenes
- Synchronized scene transitions:
  * 0.0s - 36.5s: The Joyous Feast & Dilemma (scene_wedding_celebration.jpg)
  * 36.5s - 74.5s: The Miraculous 600L Transformation (scene_water_to_wine.jpg)
  * 74.5s - 117.1s: The Banquet Master's Wonder & Joyful Celebration (scene_master_tasting.jpg)
- Cinematic German Subtitles (gold highlight for active line, dark translucent pill, zero overflow)
- Top subtle cinematic header banner
- Rawvideo FFmpeg stream pipe
Output: storage/kana/output/kana_16x9.mp4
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

out_dir = "storage/kana/output"
img_dir = "storage/kana/images"
audio_dir = "storage/kana/audio"
os.makedirs(out_dir, exist_ok=True)

timeline_file = os.path.join(audio_dir, "kana_timeline.json")
audio_file = os.path.join(audio_dir, "kana_master_audio.mp3")
out_video = os.path.join(out_dir, "kana_16x9.mp4")

with open(timeline_file, "r", encoding="utf-8") as f:
    t_data = json.load(f)

total_dur = t_data["total_duration"]
scenes = t_data["scenes"]
fps = 30
total_frames = int(total_dur * fps)
out_w, out_h = 1920, 1080

print(f"Building 16:9 Cinematic Video ({out_w}x{out_h}, {total_frames} frames, {total_dur:.2f}s)...")

# Preload high-resolution scene images
raw_img_wedding = cv2.imread(os.path.join(img_dir, "scene_wedding_celebration.jpg"))
raw_img_miracle = cv2.imread(os.path.join(img_dir, "scene_water_to_wine.jpg"))
raw_img_master  = cv2.imread(os.path.join(img_dir, "scene_master_tasting.jpg"))

# Function to crop & apply smooth Ken Burns zoom
def get_ken_burns_frame(img, progress, zoom_start=1.0, zoom_end=1.08, pan_x=0.0, pan_y=0.0):
    ih, iw = img.shape[:2]
    cur_zoom = zoom_start + (zoom_end - zoom_start) * progress
    crop_w = int(iw / cur_zoom)
    crop_h = int(ih / cur_zoom)
    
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

sub_slice_y1 = sub_box_y1 - 30
sub_slice_y2 = sub_box_y2 + 10
sub_slice_h = sub_slice_y2 - sub_slice_y1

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

sub_chunks = build_scene_chunks(scenes, max_words=9)
cached_subs = []

for item in sub_chunks:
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
        
    img = Image.new("RGBA", (out_w, sub_slice_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    
    box_top = 30
    box_bot = box_top + (sub_box_y2 - sub_box_y1)
    
    # Dark rounded pill container
    d.rounded_rectangle([sub_box_x1, box_top, sub_box_x2, box_bot], radius=20, fill=(10, 14, 22, 225), outline=(245, 158, 11), width=2)
    
    # Scene Tag badge at top edge of box
    tag_label = f"JOHANNES 2  •  SZENE {item['scene']}: {title.upper()}"
    tw = font_scene_tag.getbbox(tag_label)[2] - font_scene_tag.getbbox(tag_label)[0] + 40
    tag_x1 = sub_box_x1 + 30
    tag_y1 = box_top - 18
    d.rounded_rectangle([tag_x1, tag_y1, tag_x1 + tw, tag_y1 + 36], radius=10, fill=(20, 28, 44, 255), outline=(245, 158, 11), width=2)
    d.ellipse([tag_x1 + 12, tag_y1 + 12, tag_x1 + 24, tag_y1 + 24], fill=(245, 158, 11))
    d.text((tag_x1 + 32, tag_y1 + 6), tag_label, font=font_scene_tag, fill=(253, 224, 71))
    
    # Render 1-2 lines centered
    line_h = 48
    tot_h = len(lines) * line_h
    start_y = box_top + (box_bot - box_top - tot_h) // 2 + 6
    
    for idx, line in enumerate(lines):
        b = font_sub.getbbox(line)
        lw = b[2] - b[0]
        lx = (out_w - lw) // 2
        ly = start_y + idx * line_h
        d.text((lx + 2, ly + 2), line, font=font_sub, fill=(0, 0, 0, 240))
        col = (255, 235, 120) if idx == 0 else (240, 248, 255)
        d.text((lx, ly), line, font=font_sub, fill=col)
        
    rgba = np.array(img, dtype=np.uint8)
    cached_subs.append({
        "start_s": item["start_s"],
        "end_s": item["end_s"],
        "bgr": rgba[:, :, :3],
        "alpha": (rgba[:, :, 3].astype(np.float32) / 255.0)[:, :, None]
    })

print(f"Pre-rendered {len(cached_subs)} cinematic fast German subtitle overlays.")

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

# Top Bar Overlay (only top 85px)
top_bar = Image.new("RGBA", (out_w, 85), (0, 0, 0, 0))
td = ImageDraw.Draw(top_bar)
td.rectangle([0, 0, out_w, 85], fill=(8, 12, 20, 190))
td.line([(0, 84), (out_w, 84)], fill=(245, 158, 11), width=2)

# Left brand
td.rounded_rectangle([40, 18, 330, 64], radius=10, fill=(220, 38, 38, 240), outline=(255, 255, 255), width=1)
td.text((60, 28), "BIBELWUNDER IN 3D", font=font_top, fill=(255, 255, 255))

# Center title
c_txt = "DIE HOCHZEIT ZU KANA  •  JOHANNES 2, 1–11"
cb = font_top.getbbox(c_txt)
cw = cb[2] - cb[0]
td.text(((out_w - cw) // 2, 28), c_txt, font=font_top, fill=(240, 248, 255))

# Right tag
r_txt = "DAS ERSTE WUNDER JESU ✨"
rb = font_top.getbbox(r_txt)
rw = rb[2] - rb[0]
td.text((out_w - rw - 50, 28), r_txt, font=font_top, fill=(253, 224, 71))

top_rgba = np.array(top_bar, dtype=np.uint8)
top_bgr = top_rgba[:, :, :3]
top_alpha = (top_rgba[:, :, 3].astype(np.float32) / 255.0)[:, :, None]

# Render loop
start_render = time.time()
print_interval = 300

for frame_idx in range(total_frames):
    t_sec = frame_idx / fps
    progress = frame_idx / total_frames
    
    # Scene transitions:
    # 0.0s - 36.5s: Scene 1 & 2 -> Wedding Celebration
    # 36.5s - 74.5s: Scene 3 & 4 -> Water to Wine Miracle
    # 74.5s - 117.1s: Scene 5 & 6 -> Master of Feast Astonishment & Celebration
    if t_sec < 36.5:
        p = t_sec / 36.5
        frame = get_ken_burns_frame(raw_img_wedding, p, zoom_start=1.0, zoom_end=1.07, pan_x=0.03, pan_y=0.0)
    elif t_sec < 74.5:
        p = (t_sec - 36.5) / 38.0
        frame = get_ken_burns_frame(raw_img_miracle, p, zoom_start=1.0, zoom_end=1.08, pan_x=-0.02, pan_y=0.0)
    else:
        p = (t_sec - 74.5) / (total_dur - 74.5)
        frame = get_ken_burns_frame(raw_img_master, p, zoom_start=1.0, zoom_end=1.07, pan_x=0.02, pan_y=0.0)
        
    # Apply top bar (only top 85px slice)
    frame[:85, :] = (frame[:85, :] * (1.0 - top_alpha) + top_bgr * top_alpha).astype(np.uint8)
    
    # Apply active subtitle overlay (only sub_slice slice)
    current_sub = None
    for sub in cached_subs:
        if sub["start_s"] <= t_sec <= sub["end_s"]:
            current_sub = sub
            break
        elif t_sec < sub["start_s"]:
            break
            
    if current_sub:
        alpha = current_sub["alpha"]
        frame[sub_slice_y1:sub_slice_y2, :] = (frame[sub_slice_y1:sub_slice_y2, :] * (1.0 - alpha) + current_sub["bgr"] * alpha).astype(np.uint8)
        
    proc.stdin.write(frame.tobytes())
    
    if (frame_idx + 1) % print_interval == 0 or frame_idx == total_frames - 1:
        elapsed = time.time() - start_render
        fps_act = (frame_idx + 1) / elapsed
        eta = (total_frames - frame_idx - 1) / fps_act
        print(f"  Frame {frame_idx + 1}/{total_frames} ({progress*100:.1f}%) | {fps_act:.1f} fps | ETA: {eta:.0f}s")

proc.stdin.close()
proc.wait()

print(f"16:9 Kana Video Complete: {out_video} ({os.path.getsize(out_video)/(1024*1024):.2f} MB)")
