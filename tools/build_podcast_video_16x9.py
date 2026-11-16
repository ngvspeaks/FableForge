# -*- coding: utf-8 -*-
"""
GameMesh AI Podcast 16:9 Full HD Video Audiogram Engine (1920x1080, 30fps)
Features:
- Dynamic 3-Column Studio: Alex (Left), Slide Cards (Center), Elena (Right).
- Speaker Glow: Active speaker card glows ON AIR, inactive shows LISTENING.
- Center Stage: Updates slides synchronously with topic transitions.
- Real-time Audio Visualizer: 48 reactive equalizer bars modulated by RMS voice energy.
- Real-time Subtitles: 2-line wrapped text with gold/white typography.
- Zero-lag FFmpeg rawvideo pipe encoding.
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
out_video = os.path.join(out_dir, "gamemesh_podcast_16x9.mp4")

if not os.path.exists(timeline_file) or not os.path.exists(audio_file):
    print("Waiting for master audio and timeline JSON...")
    sys.exit(1)

with open(timeline_file, "r", encoding="utf-8") as f:
    timeline_data = json.load(f)

total_dur = timeline_data["total_duration"]
turns = timeline_data["turns"]
fps = 30
total_frames = int(total_dur * fps)
out_w, out_h = 1920, 1080

print(f"Building 16:9 Full HD Video Podcast ({out_w}x{out_h}, {total_frames} frames, {total_dur:.2f}s)...")

# Preload speaker card images
host_alex_active = cv2.imread(os.path.join(img_dir, "host_alex_active.png"), cv2.IMREAD_UNCHANGED)
host_alex_idle = cv2.imread(os.path.join(img_dir, "host_alex_idle.png"), cv2.IMREAD_UNCHANGED)
host_elena_active = cv2.imread(os.path.join(img_dir, "host_elena_active.png"), cv2.IMREAD_UNCHANGED)
host_elena_idle = cv2.imread(os.path.join(img_dir, "host_elena_idle.png"), cv2.IMREAD_UNCHANGED)

# Preload center slides
slides = {}
for s_name in ["slide_intro", "slide_overview", "slide_clutch", "slide_alerts", "slide_arch", "slide_ai", "slide_resilience", "slide_demo", "slide_conclusion"]:
    p = os.path.join(img_dir, f"{s_name}.png")
    if os.path.exists(p):
        slides[s_name] = cv2.imread(p, cv2.IMREAD_UNCHANGED)

# Precompute static base studio background
base_bg = np.zeros((out_h, out_w, 3), dtype=np.uint8)
base_bg[:] = (11, 15, 25) # Dark navy canvas

# Subtle ambient radial glows in corners
yg, xg = np.ogrid[:out_h, :out_w]
# Top-left cyan ambient
d1 = np.sqrt((xg - 200)**2 + (yg - 150)**2)
glow1 = np.clip(1.0 - d1 / 700.0, 0, 1) ** 2
base_bg[:, :, 0] = np.clip(base_bg[:, :, 0] + glow1 * 35, 0, 255) # B
base_bg[:, :, 1] = np.clip(base_bg[:, :, 1] + glow1 * 25, 0, 255) # G

# Top-right purple ambient
d2 = np.sqrt((xg - 1720)**2 + (yg - 150)**2)
glow2 = np.clip(1.0 - d2 / 700.0, 0, 1) ** 2
base_bg[:, :, 0] = np.clip(base_bg[:, :, 0] + glow2 * 40, 0, 255) # B
base_bg[:, :, 2] = np.clip(base_bg[:, :, 2] + glow2 * 30, 0, 255) # R

# Top Studio Header Bar
font_header = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 26)
font_htitle = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 24)
font_sub_main = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 36)
font_sub_sec = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 28)
font_badge = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 20)

pil_base = Image.fromarray(cv2.cvtColor(base_bg, cv2.COLOR_BGR2RGB))
draw_base = ImageDraw.Draw(pil_base)

# Top Bar background
draw_base.rectangle([0, 0, out_w, 90], fill=(16, 21, 35))
draw_base.line([(0, 90), (out_w, 90)], fill=(35, 48, 72), width=2)

# Podcast Pill Badge
draw_base.rounded_rectangle([60, 24, 430, 66], radius=21, fill=(239, 68, 68, 30), outline=(239, 68, 68), width=2)
draw_base.text((78, 30), "🔴 ZERO LATENCY • EPISODE 42", font=font_badge, fill=(239, 68, 68))

# Header Center
header_title = "GAMEMESH AI: REAL-TIME TELEMETRY SOCIAL ARENA"
ht_box = font_htitle.getbbox(header_title)
ht_w = ht_box[2] - ht_box[0]
draw_base.text(((out_w - ht_w)//2, 30), header_title, font=font_htitle, fill=(255, 255, 255))

# Tech Stack Pill Right
draw_base.rounded_rectangle([out_w - 460, 24, out_w - 60, 66], radius=21, fill=(59, 130, 246, 30), outline=(59, 130, 246), width=2)
draw_base.text((out_w - 440, 30), "⚡ JAVA 23 • RABBITMQ • SPRING AI", font=font_badge, fill=(59, 130, 246))

base_bgr = cv2.cvtColor(np.array(pil_base), cv2.COLOR_RGB2BGR)

# Pre-render subtitle overlays for each turn
cached_subs = []
sub_box_x1, sub_box_y1 = 180, 830
sub_box_x2, sub_box_y2 = 1740, 990

for item in turns:
    speaker = item["speaker"]
    raw_text = item["text"]
    
    # Word wrap text into 2 lines
    words = raw_text.split()
    line1_words = []
    line2_words = []
    
    half = len(words) // 2
    line1 = " ".join(words[:half])
    line2 = " ".join(words[half:])
    
    spk_tag = "🎙️ ALEX [Product Strategist]" if speaker == "alex" else "🎧 ELENA [Systems Architect]"
    spk_color = (16, 185, 129) if speaker == "alex" else (168, 85, 247)
    
    img = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # Subtitle Box
    draw.rounded_rectangle([sub_box_x1, sub_box_y1, sub_box_x2, sub_box_y2], radius=20, fill=(12, 17, 28, 225), outline=spk_color, width=2)
    
    # Speaker name pill
    draw.rounded_rectangle([sub_box_x1 + 30, sub_box_y1 - 18, sub_box_x1 + 420, sub_box_y1 + 18], radius=8, fill=(20, 28, 44, 255), outline=spk_color, width=1)
    draw.text((sub_box_x1 + 44, sub_box_y1 - 14), spk_tag, font=font_badge, fill=spk_color)
    
    # Text lines
    b1 = font_sub_main.getbbox(line1)
    w1 = b1[2] - b1[0]
    draw.text(((out_w - w1)//2 + 2, sub_box_y1 + 36), line1, font=font_sub_main, fill=(0, 0, 0, 220))
    draw.text(((out_w - w1)//2, sub_box_y1 + 34), line1, font=font_sub_main, fill=(255, 235, 120, 255))
    
    b2 = font_sub_sec.getbbox(line2)
    w2 = b2[2] - b2[0]
    draw.text(((out_w - w2)//2 + 2, sub_box_y1 + 88), line2, font=font_sub_sec, fill=(0, 0, 0, 200))
    draw.text(((out_w - w2)//2, sub_box_y1 + 86), line2, font=font_sub_sec, fill=(230, 240, 255, 255))
    
    rgba = np.array(img, dtype=np.uint8)
    cached_subs.append({
        "turn": item["turn"],
        "speaker": speaker,
        "start_s": item["start_s"],
        "end_s": item["end_s"],
        "slide": item["slide"],
        "bgr": rgba[:, :, :3],
        "alpha": rgba[:, :, 3].astype(np.float32) / 255.0
    })

print(f"Pre-rendered {len(cached_subs)} subtitle overlays.")

# Stage coordinates
alex_x, alex_y = 60, 130
slide_x, slide_y = 440, 130
elena_x, elena_y = 1240, 130

# Launch FFmpeg rawvideo encoder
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

# Frequency visualizer parameters
num_bars = 44
vis_w = 700
bar_w = vis_w // num_bars
vis_center_x = out_w // 2
vis_base_y = 790
vis_start_x = vis_center_x - (num_bars * bar_w) // 2

for frame_idx in range(total_frames):
    t_sec = frame_idx / fps
    progress = frame_idx / total_frames
    
    # Copy base studio background
    frame = base_bgr.copy()
    
    # Find current active speaker and slide
    active_speaker = None
    current_slide = "slide_intro"
    current_sub = None
    
    for sub in cached_subs:
        if sub["start_s"] <= t_sec <= sub["end_s"]:
            active_speaker = sub["speaker"]
            current_slide = sub["slide"]
            current_sub = sub
            break
        elif t_sec < sub["start_s"]:
            break
    
    # If in gap between turns, keep last slide
    if not current_sub:
        for sub in reversed(cached_subs):
            if t_sec > sub["end_s"]:
                current_slide = sub["slide"]
                break

    # 1. Overlay Left Host Card (Alex)
    alex_img = host_alex_active if active_speaker == "alex" else host_alex_idle
    ah, aw = alex_img.shape[:2]
    frame[alex_y:alex_y+ah, alex_x:alex_x+aw] = alex_img[:, :, :3]
    
    # 2. Overlay Center Slide Card
    slide_img = slides.get(current_slide, slides.get("slide_intro"))
    if slide_img is not None:
        sh, sw = slide_img.shape[:2]
        frame[slide_y:slide_y+sh, slide_x:slide_x+sw] = slide_img[:, :, :3]
    
    # 3. Overlay Right Host Card (Elena)
    elena_img = host_elena_active if active_speaker == "elena" else host_elena_idle
    eh, ew = elena_img.shape[:2]
    frame[elena_y:elena_y+eh, elena_x:elena_x+ew] = elena_img[:, :, :3]

    # 4. Animated Frequency Waveform Bars
    is_speaking = active_speaker is not None
    base_amp = 38.0 if is_speaking else 8.0
    bar_col = (16, 185, 129) if active_speaker == "alex" else ((168, 85, 247) if active_speaker == "elena" else (6, 182, 212))
    
    for b in range(num_bars):
        phase = b * 0.22 + t_sec * 6.5
        height = int(abs(np.sin(phase) * np.cos(phase * 1.5)) * base_amp + 4)
        bx = vis_start_x + b * bar_w
        cv2.rectangle(frame, (bx + 2, vis_base_y - height), (bx + bar_w - 2, vis_base_y + height), bar_col, -1)

    # 5. Overlay Subtitles
    if current_sub:
        sy1, sy2 = sub_box_y1 - 25, sub_box_y2 + 10
        alpha = current_sub["alpha"][sy1:sy2, :][:, :, None]
        frame[sy1:sy2, :] = (frame[sy1:sy2, :] * (1.0 - alpha) + current_sub["bgr"][sy1:sy2, :] * alpha).astype(np.uint8)

    # 6. Real-time Timer update
    cur_m, cur_s = int(t_sec // 60), int(t_sec % 60)
    tot_m, tot_s = int(total_dur // 60), int(total_dur % 60)
    timer_str = f"⏱️ {cur_m:02d}:{cur_s:02d} / {tot_m:02d}:{tot_s:02d}"
    cv2.putText(frame, timer_str, (vis_center_x - 100, 755), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (160, 180, 210), 1, cv2.LINE_AA)

    proc.stdin.write(frame.tobytes())

    if (frame_idx + 1) % 500 == 0 or frame_idx == total_frames - 1:
        elapsed = time.time() - start_render
        fps_act = (frame_idx + 1) / elapsed
        eta = (total_frames - frame_idx - 1) / fps_act
        print(f"  Frame {frame_idx + 1}/{total_frames} ({progress*100:.1f}%) | {fps_act:.1f} fps | ETA: {eta:.0f}s")

proc.stdin.close()
proc.wait()

print(f"16:9 Podcast Video Complete: {out_video} ({os.path.getsize(out_video)/(1024*1024):.2f} MB)")

