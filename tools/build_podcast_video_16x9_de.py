# -*- coding: utf-8 -*-
"""
GameMesh AI German Podcast 16:9 Full HD Video Audiogram Engine (1920x1080, 30fps)
Features:
- Dynamic 3-Column Studio: Alex (Left), Slide Cards (Center), Elena (Right).
- Speaker Glow: Active speaker card glows ON AIR, inactive shows LISTENING.
- Center Stage: Synchronized slides.
- Real-time Audio Visualizer: 44 reactive EQ bars.
- Real-time German Subtitles: Strictly bounded, auto-wrapped, vector pill badge.
- Zero-lag rawvideo pipe encoding.
Output: storage/gamemesh_podcast_de/output/gamemesh_podcast_16x9_de.mp4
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

out_dir = "storage/gamemesh_podcast_de/output"
img_dir = "storage/gamemesh_podcast/images"
audio_dir = "storage/gamemesh_podcast_de/audio"
os.makedirs(out_dir, exist_ok=True)

timeline_file = os.path.join(audio_dir, "podcast_timeline_de.json")
audio_file = os.path.join(audio_dir, "gamemesh_podcast_master_de.mp3")
out_video = os.path.join(out_dir, "gamemesh_podcast_16x9_de.mp4")

if not os.path.exists(timeline_file) or not os.path.exists(audio_file):
    print("Waiting for German master audio and timeline JSON...")
    sys.exit(1)

with open(timeline_file, "r", encoding="utf-8") as f:
    timeline_data = json.load(f)

total_dur = timeline_data["total_duration"]
turns = timeline_data["turns"]
fps = 30
total_frames = int(total_dur * fps)
out_w, out_h = 1920, 1080

print(f"Building German 16:9 Full HD Video Podcast ({out_w}x{out_h}, {total_frames} frames, {total_dur:.2f}s)...")

host_alex_active = cv2.imread(os.path.join(img_dir, "host_alex_active.png"), cv2.IMREAD_UNCHANGED)
host_alex_idle = cv2.imread(os.path.join(img_dir, "host_alex_idle.png"), cv2.IMREAD_UNCHANGED)
host_elena_active = cv2.imread(os.path.join(img_dir, "host_elena_active.png"), cv2.IMREAD_UNCHANGED)
host_elena_idle = cv2.imread(os.path.join(img_dir, "host_elena_idle.png"), cv2.IMREAD_UNCHANGED)

slides = {}
for s_name in ["slide_intro", "slide_overview", "slide_clutch", "slide_alerts", "slide_arch", "slide_ai", "slide_resilience", "slide_demo", "slide_conclusion"]:
    p = os.path.join(img_dir, f"{s_name}.png")
    if os.path.exists(p):
        slides[s_name] = cv2.imread(p, cv2.IMREAD_UNCHANGED)

base_bg = np.zeros((out_h, out_w, 3), dtype=np.uint8)
base_bg[:] = (11, 15, 25)

yg, xg = np.ogrid[:out_h, :out_w]
d1 = np.sqrt((xg - 200)**2 + (yg - 150)**2)
glow1 = np.clip(1.0 - d1 / 700.0, 0, 1) ** 2
base_bg[:, :, 0] = np.clip(base_bg[:, :, 0] + glow1 * 35, 0, 255)
base_bg[:, :, 1] = np.clip(base_bg[:, :, 1] + glow1 * 25, 0, 255)

d2 = np.sqrt((xg - 1720)**2 + (yg - 150)**2)
glow2 = np.clip(1.0 - d2 / 700.0, 0, 1) ** 2
base_bg[:, :, 0] = np.clip(base_bg[:, :, 0] + glow2 * 40, 0, 255)
base_bg[:, :, 2] = np.clip(base_bg[:, :, 2] + glow2 * 30, 0, 255)

font_header = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 26)
font_htitle = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 22)
font_sub = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 34)
font_badge = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 19)

pil_base = Image.fromarray(cv2.cvtColor(base_bg, cv2.COLOR_BGR2RGB))
draw_base = ImageDraw.Draw(pil_base)

draw_base.rectangle([0, 0, out_w, 90], fill=(16, 21, 35))
draw_base.line([(0, 90), (out_w, 90)], fill=(35, 48, 72), width=2)

# German Badge Left
draw_base.rounded_rectangle([50, 24, 450, 66], radius=21, fill=(239, 68, 68, 30), outline=(239, 68, 68), width=2)
draw_base.text((68, 31), "🔴 ZERO LATENCY • TECH TALK [DEUTSCH]", font=font_badge, fill=(239, 68, 68))

# Header Center
header_title = "GAMEMESH AI: ECHTZEIT-TELEMETRIE & GAMING COMMUNITY"
ht_box = font_htitle.getbbox(header_title)
ht_w = ht_box[2] - ht_box[0]
draw_base.text(((out_w - ht_w)//2, 31), header_title, font=font_htitle, fill=(255, 255, 255))

# Tech Stack Pill Right
draw_base.rounded_rectangle([out_w - 450, 24, out_w - 50, 66], radius=21, fill=(59, 130, 246, 30), outline=(59, 130, 246), width=2)
draw_base.text((out_w - 430, 31), "⚡ JAVA 23 • RABBITMQ • SPRING AI", font=font_badge, fill=(59, 130, 246))

base_bgr = cv2.cvtColor(np.array(pil_base), cv2.COLOR_RGB2BGR)

# Subtitle Chunker & Formatter for German
sub_box_x1, sub_box_y1 = 180, 830
sub_box_x2, sub_box_y2 = 1740, 990
max_text_w = 1420

def build_full_chunks(turns_list, max_words=11):
    chunks = []
    for turn in turns_list:
        words = turn["text"].split()
        tot_w = len(words)
        turn_start = turn["start_s"]
        turn_end = turn["end_s"]
        dur = turn_end - turn_start
        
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
            
        t_ptr = turn_start
        for c_text in c_list:
            c_len = len(c_text.split())
            c_dur = dur * (c_len / tot_w)
            chunks.append({
                "turn": turn["turn"],
                "speaker": turn["speaker"],
                "slide": turn["slide"],
                "start_s": t_ptr,
                "end_s": t_ptr + c_dur,
                "text": c_text
            })
            t_ptr += c_dur
    return chunks

all_chunks = build_full_chunks(turns, max_words=11)
cached_subs = []

for item in all_chunks:
    speaker = item["speaker"]
    raw_text = item["text"]
    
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
        
    spk_label = "ALEX  [Product Strategist]" if speaker == "alex" else "ELENA  [Systems Architect]"
    spk_color = (16, 185, 129) if speaker == "alex" else (168, 85, 247)
    
    img = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    draw.rounded_rectangle([sub_box_x1, sub_box_y1, sub_box_x2, sub_box_y2], radius=20, fill=(12, 17, 28, 235), outline=spk_color, width=2)
    
    pill_w = font_badge.getbbox(spk_label)[2] - font_badge.getbbox(spk_label)[0] + 50
    pill_x1 = sub_box_x1 + 30
    pill_y1 = sub_box_y1 - 18
    pill_x2 = pill_x1 + pill_w
    pill_y2 = sub_box_y1 + 18
    draw.rounded_rectangle([pill_x1, pill_y1, pill_x2, pill_y2], radius=10, fill=(20, 28, 44, 255), outline=spk_color, width=1)
    draw.ellipse([pill_x1 + 14, pill_y1 + 12, pill_x1 + 24, pill_y1 + 22], fill=spk_color)
    draw.text((pill_x1 + 32, pill_y1 + 6), spk_label, font=font_badge, fill=spk_color)
    
    line_h = 46
    tot_h = len(lines) * line_h
    start_y = sub_box_y1 + (sub_box_y2 - sub_box_y1 - tot_h) // 2 + 8
    
    for idx, line in enumerate(lines):
        b = font_sub.getbbox(line)
        lw = b[2] - b[0]
        lx = (out_w - lw) // 2
        ly = start_y + idx * line_h
        draw.text((lx + 2, ly + 2), line, font=font_sub, fill=(0, 0, 0, 220))
        txt_col = (255, 238, 120) if idx == 0 else (235, 245, 255)
        draw.text((lx, ly), line, font=font_sub, fill=txt_col)
        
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

print(f"Pre-rendered {len(cached_subs)} German subtitle overlays for 16:9 Episode.")

alex_x, alex_y = 60, 130
slide_x, slide_y = 440, 130
elena_x, elena_y = 1240, 130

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

num_bars = 44
vis_w = 700
bar_w = vis_w // num_bars
vis_center_x = out_w // 2
vis_base_y = 790
vis_start_x = vis_center_x - (num_bars * bar_w) // 2

for frame_idx in range(total_frames):
    t_sec = frame_idx / fps
    progress = frame_idx / total_frames
    
    frame = base_bgr.copy()
    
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
    
    if not current_sub:
        for sub in reversed(cached_subs):
            if t_sec > sub["end_s"]:
                current_slide = sub["slide"]
                break

    alex_img = host_alex_active if active_speaker == "alex" else host_alex_idle
    ah, aw = alex_img.shape[:2]
    frame[alex_y:alex_y+ah, alex_x:alex_x+aw] = alex_img[:, :, :3]
    
    slide_img = slides.get(current_slide, slides.get("slide_intro"))
    if slide_img is not None:
        sh, sw = slide_img.shape[:2]
        frame[slide_y:slide_y+sh, slide_x:slide_x+sw] = slide_img[:, :, :3]
    
    elena_img = host_elena_active if active_speaker == "elena" else host_elena_idle
    eh, ew = elena_img.shape[:2]
    frame[elena_y:elena_y+eh, elena_x:elena_x+ew] = elena_img[:, :, :3]

    is_speaking = active_speaker is not None
    base_amp = 38.0 if is_speaking else 8.0
    bar_col = (16, 185, 129) if active_speaker == "alex" else ((168, 85, 247) if active_speaker == "elena" else (6, 182, 212))
    
    for b in range(num_bars):
        phase = b * 0.22 + t_sec * 6.5
        height = int(abs(np.sin(phase) * np.cos(phase * 1.5)) * base_amp + 4)
        bx = vis_start_x + b * bar_w
        cv2.rectangle(frame, (bx + 2, vis_base_y - height), (bx + bar_w - 2, vis_base_y + height), bar_col, -1)

    if current_sub:
        sy1, sy2 = sub_box_y1 - 25, sub_box_y2 + 10
        alpha = current_sub["alpha"][sy1:sy2, :][:, :, None]
        frame[sy1:sy2, :] = (frame[sy1:sy2, :] * (1.0 - alpha) + current_sub["bgr"][sy1:sy2, :] * alpha).astype(np.uint8)

    cur_m, cur_s = int(t_sec // 60), int(t_sec % 60)
    tot_m, tot_s = int(total_dur // 60), int(total_dur % 60)
    timer_str = f"⏱️ {cur_m:02d}:{cur_s:02d} / {tot_m:02d}:{tot_s:02d}"
    cv2.putText(frame, timer_str, (vis_center_x - 100, 755), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (160, 180, 210), 1, cv2.LINE_AA)

    proc.stdin.write(frame.tobytes())

    if (frame_idx + 1) % 500 == 0 or frame_idx == total_frames - 1:
        elapsed = time.time() - start_render
        fps_act = (frame_idx + 1) / elapsed
        eta = (total_frames - frame_idx - 1) / fps_act
        print(f"  German Frame {frame_idx + 1}/{total_frames} ({progress*100:.1f}%) | {fps_act:.1f} fps | ETA: {eta:.0f}s")

proc.stdin.close()
proc.wait()

print(f"German 16:9 Podcast Video Complete: {out_video} ({os.path.getsize(out_video)/(1024*1024):.2f} MB)")

