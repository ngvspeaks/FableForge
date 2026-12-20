# -*- coding: utf-8 -*-
"""
AWS SAA-C03 German Masterclass 16:9 Full HD Video Audiogram Engine (1920x1080, 30fps)
Layout:
- Left Column: Christoph Bauer (Senior Solutions Architect)
- Center Stage: Synchronized Architecture & Exam Slides (1040x540)
- Right Column: Katja Lindner (Cloud & DevOps Engineer)
- Bottom: 44-band reactive audio EQ visualizer + German Subtitles Vector Pill
Output: storage/aws_saa/episodes/ep01_betting_app/output/aws_saa_ep01_betting_app_16x9.mp4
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

base_dir = r"storage\aws_saa\episodes\ep01_betting_app"
out_dir = os.path.join(base_dir, "output")
img_dir = os.path.join(base_dir, "images")
audio_dir = os.path.join(base_dir, "audio")
os.makedirs(out_dir, exist_ok=True)

timeline_file = os.path.join(audio_dir, "podcast_timeline_de.json")
audio_file = os.path.join(audio_dir, "podcast_master_de.mp3")
out_video = os.path.join(out_dir, "aws_saa_ep01_betting_app_16x9.mp4")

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

print(f"Building AWS SAA-C03 16:9 Full HD Video Podcast ({out_w}x{out_h}, {total_frames} frames, {total_dur:.2f}s)...")

# Load Speaker Cards
host_c_active = cv2.imread(os.path.join(img_dir, "host_christoph_active.png"), cv2.IMREAD_UNCHANGED)
host_c_idle = cv2.imread(os.path.join(img_dir, "host_christoph_idle.png"), cv2.IMREAD_UNCHANGED)
host_k_active = cv2.imread(os.path.join(img_dir, "host_katja_active.png"), cv2.IMREAD_UNCHANGED)
host_k_idle = cv2.imread(os.path.join(img_dir, "host_katja_idle.png"), cv2.IMREAD_UNCHANGED)

# Load Slides
slide_names = [
    "slide_intro", "slide_ingress", "slide_sqs_fifo", 
    "slide_databases", "slide_analytics", "slide_exam_overview", 
    "slide_exam_trap1", "slide_exam_trap2", "slide_conclusion"
]
slides = {}
for s_name in slide_names:
    p = os.path.join(img_dir, f"{s_name}.png")
    if os.path.exists(p):
        slides[s_name] = cv2.imread(p, cv2.IMREAD_UNCHANGED)

# Create Base Studio Background (Cyber Dark with AWS Orange & Cyan glow)
base_bg = np.zeros((out_h, out_w, 3), dtype=np.uint8)
base_bg[:] = (12, 16, 26) # Dark navy

# AWS Orange Glow on top-left (behind Christoph)
yg, xg = np.ogrid[:out_h, :out_w]
d1 = np.sqrt((xg - 200)**2 + (yg - 180)**2)
glow1 = np.clip(1.0 - d1 / 750.0, 0, 1) ** 2
base_bg[:, :, 0] = np.clip(base_bg[:, :, 0] + glow1 * 10, 0, 255) # B
base_bg[:, :, 1] = np.clip(base_bg[:, :, 1] + glow1 * 40, 0, 255) # G
base_bg[:, :, 2] = np.clip(base_bg[:, :, 2] + glow1 * 60, 0, 255) # R (Orange)

# Cyan Glow on top-right (behind Katja)
d2 = np.sqrt((xg - 1720)**2 + (yg - 180)**2)
glow2 = np.clip(1.0 - d2 / 750.0, 0, 1) ** 2
base_bg[:, :, 0] = np.clip(base_bg[:, :, 0] + glow2 * 60, 0, 255) # B (Cyan)
base_bg[:, :, 1] = np.clip(base_bg[:, :, 1] + glow2 * 45, 0, 255) # G
base_bg[:, :, 2] = np.clip(base_bg[:, :, 2] + glow2 * 10, 0, 255) # R

# Pre-render static header onto base background using PIL
font_header_aws = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 20)
font_htitle = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 22)
font_sub = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 32)
font_badge = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 16)

pil_base = Image.fromarray(cv2.cvtColor(base_bg, cv2.COLOR_BGR2RGB))
draw_base = ImageDraw.Draw(pil_base)

# Top Header Bar
draw_base.rectangle([0, 0, out_w, 90], fill=(16, 22, 36))
draw_base.line([(0, 90), (out_w, 90)], fill=(34, 48, 74), width=2)

# AWS Orange Pill Left
draw_base.rounded_rectangle([40, 24, 430, 66], radius=21, fill=(255, 153, 0, 40), outline=(255, 153, 0), width=2)
draw_base.text((58, 32), "⚡ AWS SAA-C03 • MASTERCLASS [DE]", font=font_badge, fill=(255, 153, 0))

# Header Center
header_title = "ECHTZEIT-SPORTWETTEN ARCHITEKTUR & 50 EXAM DUMPS"
ht_box = font_htitle.getbbox(header_title)
ht_w = ht_box[2] - ht_box[0]
draw_base.text(((out_w - ht_w)//2, 31), header_title, font=font_htitle, fill=(255, 255, 255))

# Tech Stack Pill Right
draw_base.rounded_rectangle([out_w - 410, 24, out_w - 40, 66], radius=21, fill=(56, 189, 248, 40), outline=(56, 189, 248), width=2)
draw_base.text((out_w - 390, 32), "🚀 SQS FIFO • REDIS • DYNAMODB", font=font_badge, fill=(56, 189, 248))

base_clean = cv2.cvtColor(np.array(pil_base), cv2.COLOR_RGB2BGR)

# Fast alpha overlay helper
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

# Subtitle chunker with text wrapping
def get_subtitle_chunk(full_text, current_turn_time, turn_duration):
    words = full_text.split()
    total_words = len(words)
    if total_words <= 12:
        return full_text
    
    num_chunks = max(2, int(np.ceil(total_words / 10.0)))
    chunk_dur = turn_duration / float(num_chunks)
    c_idx = min(num_chunks - 1, int(current_turn_time / chunk_dur))
    
    w_per_chunk = int(np.ceil(total_words / float(num_chunks)))
    start_w = c_idx * w_per_chunk
    end_w = min(total_words, start_w + w_per_chunk)
    return " ".join(words[start_w:end_w])

def wrap_text(draw, text, font, max_w):
    words = text.split()
    lines = []
    curr = []
    for w in words:
        test = " ".join(curr + [w])
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] <= max_w:
            curr.append(w)
        else:
            if curr:
                lines.append(" ".join(curr))
            curr = [w]
    if curr:
        lines.append(" ".join(curr))
    return lines[:2] # Max 2 lines

# FFMPEG Video Writer Process
cmd_ffmpeg = [
    ffmpeg, "-y",
    "-f", "rawvideo",
    "-vcodec", "rawvideo",
    "-s", f"{out_w}x{out_h}",
    "-pix_fmt", "bgr24",
    "-r", str(fps),
    "-i", "-",
    "-i", audio_file,
    "-c:v", "libx264",
    "-pix_fmt", "yuv420p",
    "-preset", "veryfast",
    "-crf", "20",
    "-c:a", "aac",
    "-b:a", "192k",
    "-shortest",
    out_video
]

proc = subprocess.Popen(cmd_ffmpeg, stdin=subprocess.PIPE)

print("Starting video rendering pipe...")
start_time = time.time()

turn_idx = 0
num_turns = len(turns)

# Visualizer parameters
num_bars = 44
bar_w = 12
bar_gap = 6
vis_total_w = num_bars * (bar_w + bar_gap) - bar_gap
vis_start_x = (out_w - vis_total_w) // 2
vis_base_y = 1040

for frame_idx in range(total_frames):
    t_sec = frame_idx / float(fps)
    
    # Locate active turn
    active_turn = None
    for tr in turns:
        if tr["start"] <= t_sec <= tr["end"]:
            active_turn = tr
            break
        elif t_sec < tr["start"]:
            break
            
    # Copy clean base
    frame = base_clean.copy()
    
    # Determine speaker states
    c_speaking = (active_turn is not None and active_turn["speaker"] == "christoph")
    k_speaking = (active_turn is not None and active_turn["speaker"] == "katja")
    
    # 1. Overlay Christoph Card (Left: x=40, y=140)
    card_c = host_c_active if c_speaking else host_c_idle
    overlay_rgba(frame, card_c, 40, 140)
    
    # 2. Overlay Katja Card (Right: x=1540, y=140)
    card_k = host_k_active if k_speaking else host_k_idle
    overlay_rgba(frame, card_k, 1540, 140)
    
    # 3. Overlay Center Slide (Center: x=440, y=130)
    current_slide_name = active_turn["slide"] if active_turn else "slide_intro"
    if current_slide_name in slides:
        overlay_rgba(frame, slides[current_slide_name], 440, 130)
        
    # 4. Render Reactive Visualizer EQ Bars (Bottom: y=vis_base_y)
    energy = 0.85 if active_turn else 0.12
    for b in range(num_bars):
        # Organic reactive wave calculation
        wave = np.sin(t_sec * 7.5 + b * 0.42) * 0.5 + 0.5
        wave2 = np.cos(t_sec * 12.0 - b * 0.28) * 0.3 + 0.3
        h_val = int((wave * 0.6 + wave2 * 0.4) * 44 * energy + 6)
        
        bx = vis_start_x + b * (bar_w + bar_gap)
        by = vis_base_y - h_val
        
        # Color gradient: Orange to Cyan
        ratio = b / float(num_bars)
        col_b = int(0 * (1 - ratio) + 248 * ratio)
        col_g = int(153 * (1 - ratio) + 189 * ratio)
        col_r = int(255 * (1 - ratio) + 56 * ratio)
        
        cv2.rectangle(frame, (bx, by), (bx + bar_w, vis_base_y), (col_b, col_g, col_r), -1)
        
    # 5. Render Subtitles Pill (Above Visualizer: y=730..840)
    if active_turn:
        sub_text = get_subtitle_chunk(
            active_turn["text"],
            t_sec - active_turn["start"],
            active_turn["duration"]
        )
        
        # Draw subtitles with PIL
        pil_frame = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        draw_sub = ImageDraw.Draw(pil_frame)
        
        sub_lines = wrap_text(draw_sub, sub_text, font_sub, 1200)
        if sub_lines:
            line_h = 42
            box_h = len(sub_lines) * line_h + 30
            box_y1 = 800 - box_h // 2
            box_y2 = box_y1 + box_h
            
            # Subtitle Pill Background
            draw_sub.rounded_rectangle(
                [260, box_y1, 1660, box_y2],
                radius=18,
                fill=(10, 14, 24, 230),
                outline=(255, 153, 0) if c_speaking else (56, 189, 248),
                width=2
            )
            
            # Speaker indicator tag
            speaker_tag = "🎙️ CHRISTOPH (ARCHITECT):" if c_speaking else "🎧 KATJA (DEVOPS):"
            tag_col = (255, 153, 0) if c_speaking else (56, 189, 248)
            draw_sub.text((290, box_y1 + 10), speaker_tag, font=font_badge, fill=tag_col)
            
            # Text lines
            ty = box_y1 + 32
            for ln in sub_lines:
                draw_sub.text((290, ty), ln, font=font_sub, fill=(255, 255, 255))
                ty += line_h
                
        frame = cv2.cvtColor(np.array(pil_frame), cv2.COLOR_RGB2BGR)

    # Write to FFMPEG pipe
    proc.stdin.write(frame.tobytes())
    
    if frame_idx % 300 == 0:
        elapsed = time.time() - start_time
        fps_speed = (frame_idx + 1) / max(0.1, elapsed)
        progress = (frame_idx / float(total_frames)) * 100
        print(f"  Frame {frame_idx}/{total_frames} ({progress:.1f}%) @ {fps_speed:.1f} fps")

proc.stdin.close()
proc.wait()

total_render_time = time.time() - start_time
print(f"Video rendered successfully in {total_render_time:.2f}s!")
print(f"Output File: {out_video} (Size: {os.path.getsize(out_video)/1024/1024:.2f} MB)")

