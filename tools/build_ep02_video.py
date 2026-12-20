# -*- coding: utf-8 -*-
"""
High-Speed Video Audiogram Engine for AWS SAA-C03 Episode 2 (50 Real Exam Dumps):
- Layout:
  * Left Host Card: x=35, y=160 (w=340, ends at 375)
  * Center Slide: x=400, y=110 (w=1120, h=780, ends at 1520) -> ZERO OVERLAP!
  * Right Host Card: x=1545, y=160 (w=340, ends at 1885)
- Phase Caching: Pre-composites the 3 cards per turn/phase, giving a 3x speedup.
Output: storage/aws_saa/episodes/ep02_50_mcqs/output/aws_saa_ep02_50_mcqs_fullhd.mp4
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

base_dir = r"storage\aws_saa\episodes\ep02_50_mcqs"
out_dir = os.path.join(base_dir, "output")
slides_dir = os.path.join(base_dir, "slides")
audio_dir = os.path.join(base_dir, "audio")
host_img_dir = r"storage\aws_saa\episodes\ep01_betting_app\images"
os.makedirs(out_dir, exist_ok=True)

timeline_file = os.path.join(audio_dir, "ep02_timeline.json")
master_audio = os.path.join(audio_dir, "ep02_master_audio.mp3")
out_video = os.path.join(out_dir, "aws_saa_ep02_50_mcqs_fullhd.mp4")

if not os.path.exists(timeline_file):
    print("Error: ep02_timeline.json missing!")
    sys.exit(1)

with open(timeline_file, "r", encoding="utf-8") as f:
    timeline_data = json.load(f)

total_dur = timeline_data["total_duration"]
turns = timeline_data["turns"]
fps = 30
total_frames = int(total_dur * fps)
out_w, out_h = 1920, 1080

print(f"Building High-Speed Episode 02 Video ({out_w}x{out_h}, {total_frames} frames, {total_dur/60:.2f} mins)...")

# 1. Ensure Master Audio Exists
if not os.path.exists(master_audio):
    print("Concatenating audio stems into master audio track...")
    concat_list_file = os.path.join(audio_dir, "concat_list.txt")
    silence_3500 = os.path.abspath(os.path.join(audio_dir, "silence_3500ms.mp3")).replace('\\', '/')
    silence_600 = os.path.abspath(os.path.join(audio_dir, "silence_600ms.mp3")).replace('\\', '/')
    silence_800 = os.path.abspath(os.path.join(audio_dir, "silence_800ms.mp3")).replace('\\', '/')

    with open(concat_list_file, "w", encoding="utf-8") as cl:
        for tr in turns:
            if tr["type"] == "intro":
                cl.write(f"file '{os.path.abspath(tr['stem_file']).replace(chr(92), '/')}'\n")
                cl.write(f"file '{silence_800}'\n")
            elif tr["type"] == "mcq":
                cl.write(f"file '{os.path.abspath(tr['q_stem']).replace(chr(92), '/')}'\n")
                cl.write(f"file '{silence_3500}'\n")
                cl.write(f"file '{os.path.abspath(tr['a_stem']).replace(chr(92), '/')}'\n")
                cl.write(f"file '{silence_600}'\n")
                
    cmd_concat = [
        ffmpeg, "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", concat_list_file,
        "-c:a", "libmp3lame",
        "-b:a", "192k",
        master_audio
    ]
    subprocess.run(cmd_concat, check=True)
    print(f"Master audio ready: {master_audio}")

# Load Host Cards
host_c_active = cv2.imread(os.path.join(host_img_dir, "host_christoph_active.png"), cv2.IMREAD_UNCHANGED)
host_c_idle = cv2.imread(os.path.join(host_img_dir, "host_christoph_idle.png"), cv2.IMREAD_UNCHANGED)
host_k_active = cv2.imread(os.path.join(host_img_dir, "host_katja_active.png"), cv2.IMREAD_UNCHANGED)
host_k_idle = cv2.imread(os.path.join(host_img_dir, "host_katja_idle.png"), cv2.IMREAD_UNCHANGED)

# Slides Cache
slides_cache = {}
def get_slide(name):
    if name in slides_cache:
        return slides_cache[name]
    p = os.path.join(slides_dir, name)
    if os.path.exists(p):
        mat = cv2.imread(p, cv2.IMREAD_UNCHANGED)
        slides_cache[name] = mat
        return mat
    return None

# Base Studio Background (1920x1080)
base_bg = np.zeros((out_h, out_w, 3), dtype=np.uint8)
base_bg[:] = (12, 16, 26)

yg, xg = np.ogrid[:out_h, :out_w]
d1 = np.sqrt((xg - 200)**2 + (yg - 180)**2)
glow1 = np.clip(1.0 - d1 / 750.0, 0, 1) ** 2
base_bg[:, :, 0] = np.clip(base_bg[:, :, 0] + glow1 * 10, 0, 255)
base_bg[:, :, 1] = np.clip(base_bg[:, :, 1] + glow1 * 40, 0, 255)
base_bg[:, :, 2] = np.clip(base_bg[:, :, 2] + glow1 * 60, 0, 255)

d2 = np.sqrt((xg - 1720)**2 + (yg - 180)**2)
glow2 = np.clip(1.0 - d2 / 750.0, 0, 1) ** 2
base_bg[:, :, 0] = np.clip(base_bg[:, :, 0] + glow2 * 60, 0, 255)
base_bg[:, :, 1] = np.clip(base_bg[:, :, 1] + glow2 * 45, 0, 255)
base_bg[:, :, 2] = np.clip(base_bg[:, :, 2] + glow2 * 10, 0, 255)

# Render Header on Base
font_htitle = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 22)
font_badge = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 16)

pil_base = Image.fromarray(cv2.cvtColor(base_bg, cv2.COLOR_BGR2RGB))
draw_base = ImageDraw.Draw(pil_base)

draw_base.rectangle([0, 0, out_w, 90], fill=(16, 22, 36))
draw_base.line([(0, 90), (out_w, 90)], fill=(34, 48, 74), width=2)

draw_base.rounded_rectangle([40, 24, 430, 66], radius=21, fill=(255, 153, 0, 40), outline=(255, 153, 0), width=2)
draw_base.text((58, 32), "⚡ AWS SAA-C03 • 50 EXAM DUMPS [DE]", font=font_badge, fill=(255, 153, 0))

header_title = "EPISODE 02: DIE 50 WICHTIGSTEN PRÜFUNGSFRAGEN"
ht_box = font_htitle.getbbox(header_title)
ht_w = ht_box[2] - ht_box[0]
draw_base.text(((out_w - ht_w)//2, 31), header_title, font=font_htitle, fill=(255, 255, 255))

draw_base.rounded_rectangle([out_w - 410, 24, out_w - 40, 66], radius=21, fill=(16, 185, 129, 40), outline=(16, 185, 129), width=2)
draw_base.text((out_w - 390, 32), "🏆 ARCHITEKTUR & PRÜFUNGSFALLEN", font=font_badge, fill=(16, 185, 129))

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

# FFMPEG Video Writer Process
cmd_ffmpeg = [
    ffmpeg, "-y",
    "-f", "rawvideo",
    "-vcodec", "rawvideo",
    "-s", f"{out_w}x{out_h}",
    "-pix_fmt", "bgr24",
    "-r", str(fps),
    "-i", "-",
    "-i", master_audio,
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
print("Rendering Episode 2 video stream with optimized phase caching...")
start_time = time.time()

num_bars = 44
bar_w = 12
bar_gap = 6
vis_total_w = num_bars * (bar_w + bar_gap) - bar_gap
vis_start_x = (out_w - vis_total_w) // 2
vis_base_y = 1040

current_phase_key = None
cached_phase_frame = None

for frame_idx in range(total_frames):
    t_sec = frame_idx / float(fps)
    
    active_turn = None
    for tr in turns:
        t_start = tr["start"] if tr["type"] == "intro" else tr["q_start"]
        t_end = tr["end"]
        if t_start <= t_sec <= t_end:
            active_turn = tr
            break
        elif t_sec < t_start:
            break
            
    is_intro = (active_turn and active_turn["type"] == "intro")
    is_mcq = (active_turn and active_turn["type"] == "mcq")
    
    c_speaking = False
    k_speaking = False
    in_think_phase = False
    slide = None
    
    if is_intro:
        c_speaking = True
        phase_id = "intro"
        slide_name = "q01_question.png"
    elif is_mcq:
        qid = active_turn["qid"]
        speaker = active_turn["speaker"]
        
        in_q_phase = (active_turn["q_start"] <= t_sec < active_turn["think_start"])
        in_think_phase = (active_turn["think_start"] <= t_sec < active_turn["a_start"])
        in_a_phase = (active_turn["a_start"] <= t_sec <= active_turn["end"])
        
        if in_q_phase:
            phase_id = f"q{qid}_q"
            slide_name = f"q{qid:02d}_question.png"
            if speaker == "christoph": c_speaking = True
            else: k_speaking = True
        elif in_think_phase:
            phase_id = f"q{qid}_think"
            slide_name = f"q{qid:02d}_question.png"
        else:
            phase_id = f"q{qid}_a"
            slide_name = f"q{qid:02d}_answer.png"
            if speaker == "christoph": c_speaking = True
            else: k_speaking = True
    else:
        phase_id = "idle"
        slide_name = "q01_question.png"
        
    # Phase Cache Check
    if phase_id != current_phase_key:
        current_phase_key = phase_id
        cached_phase_frame = base_clean.copy()
        
        slide_mat = get_slide(slide_name)
        if slide_mat is not None:
            overlay_rgba(cached_phase_frame, slide_mat, 400, 110)
            
        card_c = host_c_active if c_speaking else host_c_idle
        overlay_rgba(cached_phase_frame, card_c, 35, 160)
        
        card_k = host_k_active if k_speaking else host_k_idle
        overlay_rgba(cached_phase_frame, card_k, 1545, 160)
        
    frame = cached_phase_frame.copy()
    
    # 1. Animate thinking countdown timer
    if in_think_phase and is_mcq:
        think_dur = active_turn["a_start"] - active_turn["think_start"]
        time_left = active_turn["a_start"] - t_sec
        ratio = max(0.0, min(1.0, time_left / think_dur))
        
        tb_x1, tb_y = 428, 844
        tb_max_w = 1064
        curr_w = int(tb_max_w * ratio)
        cv2.rectangle(frame, (tb_x1, tb_y), (tb_x1 + curr_w, tb_y + 8), (248, 189, 56), -1)
        
    # 2. Bottom EQ Visualizer Bars
    energy = 0.85 if (c_speaking or k_speaking) else 0.15
    for b in range(num_bars):
        wave = np.sin(t_sec * 8.0 + b * 0.45) * 0.5 + 0.5
        wave2 = np.cos(t_sec * 11.0 - b * 0.3) * 0.3 + 0.3
        h_val = int((wave * 0.6 + wave2 * 0.4) * 44 * energy + 6)
        
        bx = vis_start_x + b * (bar_w + bar_gap)
        by = vis_base_y - h_val
        
        ratio = b / float(num_bars)
        col_b = int(0 * (1 - ratio) + 248 * ratio)
        col_g = int(153 * (1 - ratio) + 189 * ratio)
        col_r = int(255 * (1 - ratio) + 56 * ratio)
        
        cv2.rectangle(frame, (bx, by), (bx + bar_w, vis_base_y), (col_b, col_g, col_r), -1)

    proc.stdin.write(frame.tobytes())
    
    if frame_idx % 1800 == 0:
        elapsed = time.time() - start_time
        fps_speed = (frame_idx + 1) / max(0.1, elapsed)
        progress = (frame_idx / float(total_frames)) * 100
        print(f"  Frame {frame_idx}/{total_frames} ({progress:.1f}%) @ {fps_speed:.1f} fps")

proc.stdin.close()
proc.wait()

total_render_time = time.time() - start_time
print(f"Episode 02 Video rendered successfully in {total_render_time:.2f}s!")
print(f"Output: {out_video} (Size: {os.path.getsize(out_video)/1024/1024:.2f} MB)")
