# -*- coding: utf-8 -*-
"""
GameMesh AI 9:16 Vertical Short Video Engine (1080x1920, 30fps)
Focuses on the viral 55-second architecture highlight:
- Java 23 & Spring Boot 3.4
- RabbitMQ topic exchanges (10,000 events/sec)
- Spring AI ChatClient autonomous telemetry agent
- Exponential backoff & DLQ resilience
Output: storage/gamemesh_podcast/output/gamemesh_podcast_short_9x16.mp4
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

out_dir = "storage/gamemesh_podcast/output"
img_dir = "storage/gamemesh_podcast/images"
audio_dir = "storage/gamemesh_podcast/audio"
os.makedirs(out_dir, exist_ok=True)

timeline_file = os.path.join(audio_dir, "podcast_timeline.json")
audio_file = os.path.join(audio_dir, "gamemesh_podcast_master.mp3")
out_short = os.path.join(out_dir, "gamemesh_podcast_short_9x16.mp4")

if not os.path.exists(timeline_file) or not os.path.exists(audio_file):
    print("Timeline or master audio not ready yet.")
    sys.exit(1)

with open(timeline_file, "r", encoding="utf-8") as f:
    t_data = json.load(f)

# Select Turns 9 to 12 (The Core Tech Architecture Segment)
short_turns = [t for t in t_data["turns"] if t["turn"] in (9, 10, 11, 12)]
if not short_turns:
    print("Short turns not found!")
    sys.exit(1)

seg_start = short_turns[0]["start_s"] - 0.2
seg_end = short_turns[-1]["end_s"] + 0.5
seg_dur = round(seg_end - seg_start, 2)
fps = 30
total_frames = int(seg_dur * fps)
out_w, out_h = 1080, 1920

print(f"Building 9:16 Short ({out_w}x{out_h}, {total_frames} frames, {seg_dur:.2f}s, start: {seg_start:.2f}s)...")

# Extract short audio slice with ffmpeg
short_audio_path = os.path.join(audio_dir, "podcast_short_audio.wav")
slice_cmd = [
    ffmpeg, "-y",
    "-ss", str(seg_start),
    "-t", str(seg_dur),
    "-i", audio_file,
    "-ar", "44100",
    "-ac", "2",
    short_audio_path
]
subprocess.run(slice_cmd, check=True)

# Preload images
host_alex_active = cv2.imread(os.path.join(img_dir, "host_alex_active.png"), cv2.IMREAD_UNCHANGED)
host_alex_idle = cv2.imread(os.path.join(img_dir, "host_alex_idle.png"), cv2.IMREAD_UNCHANGED)
host_elena_active = cv2.imread(os.path.join(img_dir, "host_elena_active.png"), cv2.IMREAD_UNCHANGED)
host_elena_idle = cv2.imread(os.path.join(img_dir, "host_elena_idle.png"), cv2.IMREAD_UNCHANGED)

slides = {
    "slide_arch": cv2.imread(os.path.join(img_dir, "slide_arch.png"), cv2.IMREAD_UNCHANGED),
    "slide_ai": cv2.imread(os.path.join(img_dir, "slide_ai.png"), cv2.IMREAD_UNCHANGED),
}

# Resize host cards for vertical layout: 300x420
def resize_rgba(img, nw, nh):
    return cv2.resize(img, (nw, nh), interpolation=cv2.INTER_AREA)

card_w, card_h = 280, 390
alex_act_s = resize_rgba(host_alex_active, card_w, card_h)
alex_idl_s = resize_rgba(host_alex_idle, card_w, card_h)
elena_act_s = resize_rgba(host_elena_active, card_w, card_h)
elena_idl_s = resize_rgba(host_elena_idle, card_w, card_h)

# Resize slides to 960x600 for center stage
slide_w, slide_h = 960, 600
slide_arch_s = resize_rgba(slides["slide_arch"], slide_w, slide_h)
slide_ai_s = resize_rgba(slides["slide_ai"], slide_w, slide_h)

# Base background canvas
base_bg = np.zeros((out_h, out_w, 3), dtype=np.uint8)
base_bg[:] = (12, 16, 26)

font_top = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 34)
font_badge = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 26)
font_sub1 = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 40)
font_sub2 = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 32)

pil_base = Image.fromarray(cv2.cvtColor(base_bg, cv2.COLOR_BGR2RGB))
draw = ImageDraw.Draw(pil_base)

# Top Bar Badge
draw.rounded_rectangle([60, 50, out_w - 60, 120], radius=24, fill=(239, 68, 68, 40), outline=(239, 68, 68), width=2)
top_lbl = "🔥 ARCHITECTURE SPOTLIGHT • ZERO LATENCY"
tl_box = font_badge.getbbox(top_lbl)
tl_w = tl_box[2] - tl_box[0]
draw.text(((out_w - tl_w)//2, 70), top_lbl, font=font_badge, fill=(239, 68, 68))

# Big Hook Title
hook_title = "Inside GameMesh AI's Backbone"
hk_box = font_top.getbbox(hook_title)
hk_w = hk_box[2] - hk_box[0]
draw.text(((out_w - hk_w)//2, 140), hook_title, font=font_top, fill=(255, 255, 255))

base_bgr = cv2.cvtColor(np.array(pil_base), cv2.COLOR_RGB2BGR)

# Pre-render Subtitles for Short
cached_subs = []
sub_x1, sub_y1 = 60, 1480
sub_x2, sub_y2 = 1020, 1720

for item in short_turns:
    speaker = item["speaker"]
    raw_text = item["text"]
    rel_start = item["start_s"] - seg_start
    rel_end = item["end_s"] - seg_start
    
    words = raw_text.split()
    half = len(words) // 2
    line1 = " ".join(words[:half])
    line2 = " ".join(words[half:])
    
    spk_tag = "🎙️ ALEX [Product Strategist]" if speaker == "alex" else "🎧 ELENA [Systems Architect]"
    spk_color = (16, 185, 129) if speaker == "alex" else (168, 85, 247)
    
    img = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    
    d.rounded_rectangle([sub_x1, sub_y1, sub_x2, sub_y2], radius=24, fill=(14, 18, 30, 235), outline=spk_color, width=3)
    d.rounded_rectangle([sub_x1 + 30, sub_y1 - 22, sub_x1 + 440, sub_y1 + 22], radius=10, fill=(20, 28, 44, 255), outline=spk_color, width=2)
    d.text((sub_x1 + 48, sub_y1 - 16), spk_tag, font=font_badge, fill=spk_color)
    
    b1 = font_sub1.getbbox(line1)
    w1 = b1[2] - b1[0]
    d.text(((out_w - w1)//2 + 2, sub_y1 + 48), line1, font=font_sub1, fill=(0, 0, 0, 220))
    d.text(((out_w - w1)//2, sub_y1 + 46), line1, font=font_sub1, fill=(255, 235, 110, 255))
    
    b2 = font_sub2.getbbox(line2)
    w2 = b2[2] - b2[0]
    d.text(((out_w - w2)//2 + 2, sub_y1 + 112), line2, font=font_sub2, fill=(0, 0, 0, 200))
    d.text(((out_w - w2)//2, sub_y1 + 110), line2, font=font_sub2, fill=(230, 240, 255, 255))
    
    rgba = np.array(img, dtype=np.uint8)
    cached_subs.append({
        "turn": item["turn"],
        "speaker": speaker,
        "start_s": rel_start,
        "end_s": rel_end,
        "slide": item["slide"],
        "bgr": rgba[:, :, :3],
        "alpha": rgba[:, :, 3].astype(np.float32) / 255.0
    })

# FFmpeg command for 9:16 Short
cmd = [
    ffmpeg, "-y",
    "-f", "rawvideo",
    "-vcodec", "rawvideo",
    "-s", f"{out_w}x{out_h}",
    "-pix_fmt", "bgr24",
    "-r", str(fps),
    "-i", "-",
    "-i", short_audio_path,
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

# Coordinates
alex_x, alex_y = 100, 210
elena_x, elena_y = out_w - card_w - 100, 210
slide_x, slide_y = 60, 640

num_bars = 36
vis_w = 640
bar_w = vis_w // num_bars
vis_center_x = out_w // 2
vis_base_y = 1380
vis_start_x = vis_center_x - (num_bars * bar_w) // 2

for frame_idx in range(total_frames):
    t_sec = frame_idx / fps
    progress = frame_idx / total_frames
    
    frame = base_bgr.copy()
    
    active_speaker = None
    current_slide = "slide_arch"
    current_sub = None
    
    for sub in cached_subs:
        if sub["start_s"] <= t_sec <= sub["end_s"]:
            active_speaker = sub["speaker"]
            current_slide = sub["slide"]
            current_sub = sub
            break
        elif t_sec < sub["start_s"]:
            break
            
    # Host cards
    alex_img = alex_act_s if active_speaker == "alex" else alex_idl_s
    frame[alex_y:alex_y+card_h, alex_x:alex_x+card_w] = alex_img[:, :, :3]
    
    elena_img = elena_act_s if active_speaker == "elena" else elena_idl_s
    frame[elena_y:elena_y+card_h, elena_x:elena_x+card_w] = elena_img[:, :, :3]
    
    # Slide card
    slide_img = slide_ai_s if current_slide == "slide_ai" else slide_arch_s
    frame[slide_y:slide_y+slide_h, slide_x:slide_x+slide_w] = slide_img[:, :, :3]
    
    # Equalizer bars
    base_amp = 45.0 if active_speaker else 10.0
    bar_col = (16, 185, 129) if active_speaker == "alex" else ((168, 85, 247) if active_speaker == "elena" else (6, 182, 212))
    for b in range(num_bars):
        phase = b * 0.25 + t_sec * 7.5
        height = int(abs(np.sin(phase) * np.cos(phase * 1.4)) * base_amp + 4)
        bx = vis_start_x + b * bar_w
        cv2.rectangle(frame, (bx + 2, vis_base_y - height), (bx + bar_w - 2, vis_base_y + height), bar_col, -1)
        
    # Subtitles
    if current_sub:
        sy1, sy2 = sub_y1 - 30, sub_y2 + 10
        alpha = current_sub["alpha"][sy1:sy2, :][:, :, None]
        frame[sy1:sy2, :] = (frame[sy1:sy2, :] * (1.0 - alpha) + current_sub["bgr"][sy1:sy2, :] * alpha).astype(np.uint8)

    proc.stdin.write(frame.tobytes())
    
    if (frame_idx + 1) % 400 == 0 or frame_idx == total_frames - 1:
        elapsed = time.time() - start_render
        fps_act = (frame_idx + 1) / elapsed
        eta = (total_frames - frame_idx - 1) / fps_act
        print(f"  Short Frame {frame_idx + 1}/{total_frames} ({progress*100:.1f}%) | {fps_act:.1f} fps | ETA: {eta:.0f}s")

proc.stdin.close()
proc.wait()

print(f"9:16 Short Complete: {out_short} ({os.path.getsize(out_short)/(1024*1024):.2f} MB)")

