# -*- coding: utf-8 -*-
import os
import sys
import cv2
import numpy as np
import subprocess
import asyncio
import edge_tts
import imageio_ffmpeg

sys.stdout.reconfigure(encoding='utf-8')
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

base_dir = r"storage/european_travel"
img_path = os.path.join(base_dir, "images", "scene_1_swiss_alps.jpg")
audio_dir = os.path.join(base_dir, "audio")
video_dir = os.path.join(base_dir, "video_clips")
out_dir = os.path.join(base_dir, "output")

for d in [audio_dir, video_dir, out_dir]:
    os.makedirs(d, exist_ok=True)

voice_mp3 = os.path.join(audio_dir, "scene_1_narration.mp3")
script_text = (
    "The red mountain train pulled into Zermatt, high in the Swiss Alps. "
    "Stepping onto the snow-covered platform with hot chocolate in hand, "
    "Mia, Leo, and Sofia looked up in pure wonder. "
    "The legendary Matterhorn stood glowing in the golden winter sun. "
    "Their European Christmas adventure had finally begun."
)

async def generate_speech():
    print("Generating European storyteller narration with en-GB-SoniaNeural...")
    tts = edge_tts.Communicate(script_text, "en-GB-SoniaNeural", rate="-6%", pitch="+0Hz")
    await tts.save(voice_mp3)
    print("Narration saved:", voice_mp3)

asyncio.run(generate_speech())

# Get audio duration using ffprobe/ffmpeg
res = subprocess.run([ffmpeg, "-i", voice_mp3], stderr=subprocess.PIPE, text=True)
dur = 14.0 # default fallback
for line in res.stderr.splitlines():
    if "Duration" in line:
        parts = line.split("Duration:")[1].split(",")[0].strip().split(":")
        dur = float(parts[0]) * 3600 + float(parts[1]) * 60 + float(parts[2])
        break

total_dur = dur + 1.5 # small buffer at end
print(f"Audio duration: {dur:.2f}s (Total video duration: {total_dur:.2f}s)")

# Load image
img = cv2.imread(img_path)
h_orig, w_orig = img.shape[:2]
target_w, target_h = 1920, 1080
img_base = cv2.resize(img, (target_w, target_h), interpolation=cv2.INTER_LANCZOS4)
sx = target_w / w_orig
sy = target_h / h_orig

fps = 30
total_frames = int(fps * total_dur)
raw_video = os.path.join(video_dir, "scene_1_raw.mp4")

# Snow particles across entire sky and platform
num_snow = 220
np.random.seed(42)
snow_x = np.random.uniform(0, target_w, num_snow)
snow_y = np.random.uniform(0, target_h, num_snow)
snow_speed = np.random.uniform(1.2, 3.2, num_snow)
snow_size = np.random.uniform(1.5, 4.0, num_snow)
snow_phase = np.random.uniform(0, 2 * np.pi, num_snow)

# Steam origins for the two cocoa mugs held by Leo
# In 1376x768 Leo holds mugs around x ≈ 760, 830; y ≈ 540
mug1_x, mug1_y = int(770 * sx), int(530 * sy)
mug2_x, mug2_y = int(830 * sx), int(530 * sy)

fourcc = cv2.VideoWriter_fourcc(*'mp4v')
writer = cv2.VideoWriter(raw_video, fourcc, fps, (target_w, target_h))

print(f"Rendering {total_frames} frames of animated motion at 1080p...")
for f in range(total_frames):
    t = f / fps
    frame = img_base.copy()
    
    # 1. Falling snow
    snow_layer = np.zeros_like(frame)
    for i in range(num_snow):
        snow_y[i] += snow_speed[i]
        drift = 1.5 * np.sin(snow_phase[i] + t * 2.2)
        curr_x = int(snow_x[i] + drift)
        if snow_y[i] > target_h:
            snow_y[i] = -5
            snow_x[i] = np.random.uniform(0, target_w)
        curr_y = int(snow_y[i])
        if 0 <= curr_x < target_w and 0 <= curr_y < target_h:
            cv2.circle(snow_layer, (curr_x, curr_y), int(snow_size[i]), (255, 255, 255), -1)
            
    snow_layer = cv2.GaussianBlur(snow_layer, (5, 5), 1.2)
    frame = cv2.addWeighted(frame, 1.0, snow_layer, 0.70, 0)
    
    # 2. Rising hot cocoa steam from both mugs
    steam_layer = np.zeros_like(frame)
    for mx, my in [(mug1_x, mug1_y), (mug2_x, mug2_y)]:
        for s_idx in range(3):
            st = t * 1.5 + s_idx * 0.8
            pos_x = int(mx + 6 * np.sin(st * 3.0))
            pos_y = int(my - 20 - (st % 2.5) * 18)
            rad = int(5 + (st % 2.5) * 4)
            if 0 <= pos_x < target_w and 0 <= pos_y < target_h:
                cv2.circle(steam_layer, (pos_x, pos_y), rad, (230, 230, 230), -1)
    steam_layer = cv2.GaussianBlur(steam_layer, (15, 15), 5)
    frame = cv2.addWeighted(frame, 1.0, steam_layer, 0.55, 0)
    
    # 3. Gentle cinematic camera push-in (0% to 2.5% scale)
    scale = 1.0 + 0.025 * (f / total_frames)
    scaled_w = int(target_w * scale)
    scaled_h = int(target_h * scale)
    scaled = cv2.resize(frame, (scaled_w, scaled_h), interpolation=cv2.INTER_LINEAR)
    x_s = (scaled_w - target_w) // 2
    y_s = (scaled_h - target_h) // 2
    frame = scaled[y_s:y_s + target_h, x_s:x_s + target_w]
    
    writer.write(frame)

writer.release()
print("Raw video rendering complete!")

# Mux with narration + acoustic background music
# Use Deck the Halls / Silent Night piano softly in background (-18dB)
bg_music = r"storage/christmas_ambience/audio/Silent_Night_(Kevin_MacLeod)_(ISRC_USUAN1100075).oga"
final_video = os.path.join(out_dir, "scene_1_swiss_alps_prototype.mp4")

print("Muxing video with narration and background acoustic music...")
subprocess.run([
    ffmpeg, "-y",
    "-i", raw_video,
    "-i", voice_mp3,
    "-stream_loop", "-1", "-i", bg_music,
    "-filter_complex",
    "[1:a]volume=1.0[voice];[2:a]volume=0.20[bg];[voice][bg]amix=inputs=2:duration=first:dropout_transition=2[out]",
    "-map", "0:v", "-map", "[out]",
    "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "192k",
    final_video
], check=True)

size_mb = os.path.getsize(final_video) / (1024 * 1024)
print(f"🎉 Prototype Video Ready: {final_video} ({size_mb:.2f} MB)")

