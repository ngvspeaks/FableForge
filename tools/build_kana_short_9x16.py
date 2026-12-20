# -*- coding: utf-8 -*-
"""
Die Hochzeit zu Kana - 9:16 Vertical Short Engine (1080x1920, 30fps, ~52s)
Optimized Fast Pipeline (~50 fps with sub-region slicing):
- Jesus commands 600 Liters of water into 6 stone jars
- The miraculous transformation: glowing ruby wine flows!
- The banquet master's astonishment: "The best wine until now!"
Output: storage/kana/output/kana_short_9x16.mp4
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
out_short = os.path.join(out_dir, "kana_short_9x16.mp4")

with open(timeline_file, "r", encoding="utf-8") as f:
    t_data = json.load(f)

# Slice from Scene 3 start (36.5s) to Scene 5 end (88.5s) -> 52.0 seconds!
seg_start = 36.5
seg_end = 88.5
seg_dur = round(seg_end - seg_start, 2)
fps = 30
total_frames = int(seg_dur * fps)
out_w, out_h = 1080, 1920

print(f"Building 9:16 Short ({out_w}x{out_h}, {total_frames} frames, {seg_dur:.2f}s, start: {seg_start:.2f}s)...")

# Slice audio
short_audio = os.path.join(audio_dir, "kana_short_audio.wav")
subprocess.run([
    ffmpeg, "-y",
    "-ss", str(seg_start),
    "-t", str(seg_dur),
    "-i", audio_file,
    "-ar", "44100",
    "-ac", "2",
    short_audio
], check=True)

# Preload images
raw_img_miracle = cv2.imread(os.path.join(img_dir, "scene_water_to_wine.jpg"))
raw_img_master = cv2.imread(os.path.join(img_dir, "scene_master_tasting.jpg"))

# Crop function for 9:16 vertical Ken Burns
def get_vertical_frame(img, progress, zoom_start=1.0, zoom_end=1.10, center_bias_x=0.50):
    ih, iw = img.shape[:2]
    target_aspect = out_w / out_h # 9/16 = 0.5625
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
font_sub = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 40)

# Short Subtitles (from Scene 3, 4, 5)
short_scenes = [s for s in t_data["scenes"] if s["scene"] in (3, 4, 5)]
sub_x1, sub_y1 = 80, 1420
sub_x2, sub_y2 = 1000, 1740
max_text_w = 820

def build_short_chunks(sc_list, max_words=7):
    chunks = []
    for s in sc_list:
        words = s["text"].split()
        tot_w = len(words)
        s_rel = s["start_s"] - seg_start
        e_rel = s["end_s"] - seg_start
        dur = e_rel - s_rel
        
        c_list = []
        curr = []
        for w in words:
            curr.append(w)
            has_punct = w.endswith(('.', '!', '?', ';', ':'))
            has_comma = w.endswith(',') and len(curr) >= 4
            is_long = len(curr) >= max_words
            if has_punct or has_comma or is_long:
                c_list.append(" ".join(curr))
                curr = []
        if curr:
            c_list.append(" ".join(curr))
            
        t_ptr = s_rel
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

short_chunks = build_short_chunks(short_scenes, max_words=7)
cached_subs = []

sy1_slice, sy2_slice = sub_y1 - 30, sub_y2 + 10
slice_h = sy2_slice - sy1_slice

for item in short_chunks:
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
        
    img = Image.new("RGBA", (out_w, slice_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    
    # Subtitle Card Box relative to slice
    box_top = 30
    box_bot = box_top + (sub_y2 - sub_y1)
    d.rounded_rectangle([sub_x1, box_top, sub_x2, box_bot], radius=24, fill=(10, 14, 22, 235), outline=(245, 158, 11), width=3)
    
    # Top Pill
    pill_label = f"JOHANNES 2  •  {title.upper()}"
    pw = font_badge.getbbox(pill_label)[2] - font_badge.getbbox(pill_label)[0] + 50
    d.rounded_rectangle([sub_x1 + 30, box_top - 22, sub_x1 + 30 + pw, box_top + 22], radius=12, fill=(20, 28, 44, 255), outline=(245, 158, 11), width=2)
    d.ellipse([sub_x1 + 44, box_top - 7, sub_x1 + 58, box_top + 7], fill=(245, 158, 11))
    d.text((sub_x1 + 66, box_top - 15), pill_label, font=font_badge, fill=(253, 224, 71))
    
    line_h = 52
    tot_h = len(lines) * line_h
    start_y = box_top + (box_bot - box_top - tot_h) // 2 + 10
    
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
        "start_s": item["start_s"],
        "end_s": item["end_s"],
        "bgr": rgba[:, :, :3],
        "alpha": (rgba[:, :, 3].astype(np.float32) / 255.0)[:, :, None]
    })

print(f"Pre-rendered {len(cached_subs)} fast German Kana Short subtitle overlays.")

# Launch FFmpeg pipe
cmd = [
    ffmpeg, "-y",
    "-f", "rawvideo",
    "-vcodec", "rawvideo",
    "-s", f"{out_w}x{out_h}",
    "-pix_fmt", "bgr24",
    "-r", str(fps),
    "-i", "-",
    "-i", short_audio,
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

# Top Banner Overlay (only top 220px)
banner_img = Image.new("RGBA", (out_w, 220), (0, 0, 0, 0))
bd = ImageDraw.Draw(banner_img)
for y in range(220):
    a = int(190 * (1.0 - y / 220.0))
    bd.line([(0, y), (out_w, y)], fill=(6, 10, 18, a))
bd.rounded_rectangle([60, 40, out_w - 60, 108], radius=22, fill=(220, 38, 38, 220), outline=(255, 255, 255), width=2)
bd.text(((out_w - 380)//2, 54), "BIBELWUNDER IN 3D", font=font_top, fill=(255, 255, 255))
bd.text(((out_w - 480)//2, 136), "Die Hochzeit zu Kana", font=font_top, fill=(255, 230, 120))

b_rgba = np.array(banner_img, dtype=np.uint8)
top_bgr = b_rgba[:, :, :3]
top_alpha = (b_rgba[:, :, 3].astype(np.float32) / 255.0)[:, :, None]

# Render loop
start_render = time.time()
print_interval = 250

for frame_idx in range(total_frames):
    t_sec = frame_idx / fps
    progress = frame_idx / total_frames
    
    # Timing image transitions:
    # Scene 3 (0s - 18s): Miracle scene zoom
    # Scene 4 (18s - 38s): Miracle scene pan right/center
    # Scene 5 (38s - 52s): Banquet Master astonishment
    if t_sec < 18.0:
        p = t_sec / 18.0
        frame = get_vertical_frame(raw_img_miracle, p, zoom_start=1.0, zoom_end=1.08, center_bias_x=0.48)
    elif t_sec < 38.0:
        p = (t_sec - 18.0) / 20.0
        frame = get_vertical_frame(raw_img_miracle, p, zoom_start=1.08, zoom_end=1.16, center_bias_x=0.55)
    else:
        p = (t_sec - 38.0) / (seg_dur - 38.0)
        frame = get_vertical_frame(raw_img_master, p, zoom_start=1.02, zoom_end=1.12, center_bias_x=0.50)
        
    # Top overlay (only top 220px slice)
    frame[:220, :] = (frame[:220, :] * (1.0 - top_alpha) + top_bgr * top_alpha).astype(np.uint8)
    
    # Subtitles (only slice_h slice)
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

print(f"9:16 Kana Short Complete: {out_short} ({os.path.getsize(out_short)/(1024*1024):.2f} MB)")
