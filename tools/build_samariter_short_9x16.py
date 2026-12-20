# -*- coding: utf-8 -*-
"""
Der barmherzige Samariter - 9:16 Vertical Short Engine (1080x1920, 30fps, ~52s)
Viral Hook for YouTube Shorts, Reels, TikTok:
- The Priest and Levite pass by
- The unexpected Samaritan stops with deep compassion
- "Wer ist mein Nächster?"
Output: storage/samariter/output/samariter_short_9x16.mp4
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
out_short = os.path.join(out_dir, "samariter_short_9x16.mp4")

with open(timeline_file, "r", encoding="utf-8") as f:
    t_data = json.load(f)

# Slice from Scene 3 start (28.0s) to Scene 4 end (74.0s) -> ~46 seconds!
seg_start = 28.0
seg_end = 74.5
seg_dur = round(seg_end - seg_start, 2)
fps = 30
total_frames = int(seg_dur * fps)
out_w, out_h = 1080, 1920

print(f"Building 9:16 Short ({out_w}x{out_h}, {total_frames} frames, {seg_dur:.2f}s, start: {seg_start:.2f}s)...")

# Slice audio
short_audio = os.path.join(audio_dir, "samariter_short_audio.wav")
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
raw_img_help = cv2.imread(os.path.join(img_dir, "samariter_helping_scene.jpg"))
raw_img_road = cv2.imread(os.path.join(img_dir, "scene_traveler_road.jpg"))

# Crop function for 9:16 vertical Ken Burns
def get_vertical_frame(img, progress, zoom_start=1.0, zoom_end=1.08, center_bias_x=0.55):
    ih, iw = img.shape[:2]
    target_aspect = out_w / out_h # 9/16 = 0.5625
    cur_zoom = zoom_start + (zoom_end - zoom_start) * progress
    
    crop_h = int(ih / cur_zoom)
    crop_w = int(crop_h * target_aspect)
    if crop_w > iw:
        crop_w = iw
        crop_h = int(crop_w / target_aspect)
        
    cx = int(iw * center_bias_x)
    cy = int(ih * 0.5)
    
    x1 = max(0, min(iw - crop_w, cx - crop_w // 2))
    y1 = max(0, min(ih - crop_h, cy - crop_h // 2))
    
    cropped = img[y1:y1+crop_h, x1:x1+crop_w]
    return cv2.resize(cropped, (out_w, out_h), interpolation=cv2.INTER_LINEAR)

font_top = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 36)
font_badge = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 26)
font_sub = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 40)

# Short Subtitles (from Scene 3 & Scene 4)
short_scenes = [s for s in t_data["scenes"] if s["scene"] in (3, 4)]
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
        
    img = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    
    # Subtitle Card Box
    d.rounded_rectangle([sub_x1, sub_y1, sub_x2, sub_y2], radius=24, fill=(10, 14, 22, 235), outline=(245, 158, 11), width=3)
    
    # Top Pill
    pill_label = f"LUKAS 10  •  {title.upper()}"
    pw = font_badge.getbbox(pill_label)[2] - font_badge.getbbox(pill_label)[0] + 50
    d.rounded_rectangle([sub_x1 + 30, sub_y1 - 22, sub_x1 + 30 + pw, sub_y1 + 22], radius=12, fill=(20, 28, 44, 255), outline=(245, 158, 11), width=2)
    d.ellipse([sub_x1 + 44, sub_y1 - 7, sub_x1 + 58, sub_y1 + 7], fill=(245, 158, 11))
    d.text((sub_x1 + 66, sub_y1 - 15), pill_label, font=font_badge, fill=(253, 224, 71))
    
    line_h = 52
    tot_h = len(lines) * line_h
    start_y = sub_y1 + (sub_y2 - sub_y1 - tot_h) // 2 + 10
    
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
        "alpha": rgba[:, :, 3].astype(np.float32) / 255.0
    })

print(f"Pre-rendered {len(cached_subs)} German Short subtitle overlays.")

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
start_render = time.time()

# Top Short Header overlay
top_short = Image.new("RGBA", (out_w, 220), (0, 0, 0, 0))
d_ts = ImageDraw.Draw(top_short)
for y in range(220):
    a = int(180 * (1.0 - y / 220.0))
    d_ts.line([(0, y), (out_w, y)], fill=(6, 10, 18, a))
d_ts.rounded_rectangle([60, 50, out_w - 60, 116], radius=22, fill=(220, 38, 38, 210), outline=(255, 255, 255), width=2)
d_ts.text(((out_w - 360)//2, 68), "BIBELGESCHICHTEN IN 3D", font=font_badge, fill=(255, 255, 255))
d_ts.text(((out_w - 490)//2, 136), "Der barmherzige Samariter", font=font_top, fill=(255, 230, 120))
ts_bgr = cv2.cvtColor(np.array(top_short)[:, :, :3], cv2.COLOR_RGB2BGR)
ts_alpha = np.array(top_short)[:, :, 3].astype(np.float32) / 255.0

for frame_idx in range(total_frames):
    t_sec = frame_idx / fps
    progress = frame_idx / total_frames
    
    # Switch between traveler on road (Scene 3) and Samaritan helping (Scene 4)
    # Scene 4 starts at around 21.8s in relative time
    if t_sec < 21.0:
        sub_p = t_sec / 21.0
        frame = get_vertical_frame(raw_img_road, sub_p, 1.0, 1.08, center_bias_x=0.52)
    else:
        sub_p = (t_sec - 21.0) / (seg_dur - 21.0)
        frame = get_vertical_frame(raw_img_help, sub_p, 1.0, 1.08, center_bias_x=0.62)
        
    # Top overlay
    frame[:220, :] = (frame[:220, :] * (1.0 - ts_alpha[:, :, None]) + ts_bgr * ts_alpha[:, :, None]).astype(np.uint8)
    
    # Subtitles
    current_sub = None
    for sub in cached_subs:
        if sub["start_s"] <= t_sec <= sub["end_s"]:
            current_sub = sub
            break
        elif t_sec < sub["start_s"]:
            break
            
    if current_sub:
        sy1, sy2 = sub_y1 - 30, sub_y2 + 10
        alpha = current_sub["alpha"][sy1:sy2, :][:, :, None]
        frame[sy1:sy2, :] = (frame[sy1:sy2, :] * (1.0 - alpha) + current_sub["bgr"][sy1:sy2, :] * alpha).astype(np.uint8)
        
    proc.stdin.write(frame.tobytes())
    
    if (frame_idx + 1) % 300 == 0 or frame_idx == total_frames - 1:
        elapsed = time.time() - start_render
        fps_act = (frame_idx + 1) / elapsed
        eta = (total_frames - frame_idx - 1) / fps_act
        print(f"  Short Frame {frame_idx + 1}/{total_frames} ({progress*100:.1f}%) | {fps_act:.1f} fps | ETA: {eta:.0f}s")

proc.stdin.close()
proc.wait()

print(f"9:16 Samaritan Short Complete: {out_short} ({os.path.getsize(out_short)/(1024*1024):.2f} MB)")

