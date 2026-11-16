# -*- coding: utf-8 -*-
"""
Cozy Christmas Ambience Video Generator
Renders a 3D Pixar Living Room with:
- Window falling snow particle system
- Dynamic fireplace hearth flickering & rising embers
- Twinkling Christmas tree fairy lights
- Rising hot chocolate steam
- Cinematic slow camera breathe
- 10-minute master audio with public domain piano carols + crackling fireplace
"""
import os
import sys
import cv2
import numpy as np
import subprocess
import imageio_ffmpeg

sys.stdout.reconfigure(encoding='utf-8')

ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

base_img_path = r"storage/christmas_ambience/images/cozy_christmas_cabin.jpg"
audio_path = r"storage/christmas_ambience/audio/christmas_ambience_master_10min.m4a"
out_dir = r"storage/christmas_ambience/output"
os.makedirs(out_dir, exist_ok=True)

loop_mp4 = os.path.join(out_dir, "ambience_loop_30s.mp4")
final_10min_mp4 = os.path.join(out_dir, "cozy_christmas_ambience_10min.mp4")

img_bgr = cv2.imread(base_img_path)
h_orig, w_orig = img_bgr.shape[:2]

# Target 1080p resolution
target_w, target_h = 1920, 1080
img_base = cv2.resize(img_bgr, (target_w, target_h), interpolation=cv2.INTER_LANCZOS4)

# Scale factors from (1376, 768) to (1920, 1080)
sx = target_w / w_orig
sy = target_h / h_orig

fps = 30
duration = 30.0 # 30-second seamless loop
total_frames = int(fps * duration)

print(f"🎬 Initializing 30-second loop ({total_frames} frames @ {fps} fps, 1080p)...")

# 1. Snow Particles for Window
# Window bounds in 1080p:
win_x1, win_y1 = int(950 * sx / 1.4), int(180 * sy / 1.4)
win_x2, win_y2 = int(1060 * sx), int(470 * sy)

# Define window polygon in 1080p
window_poly = np.array([
    [int(680 * sx), int(170 * sy)],
    [int(1060 * sx), int(170 * sy)],
    [int(1060 * sx), int(480 * sy)],
    [int(680 * sx), int(480 * sy)]
], dtype=np.int32)

window_mask = np.zeros((target_h, target_w), dtype=np.uint8)
cv2.fillPoly(window_mask, [window_poly], 255)

num_snowflakes = 180
np.random.seed(123)
snow_x = np.random.uniform(window_poly[:, 0].min(), window_poly[:, 0].max(), num_snowflakes)
snow_y = np.random.uniform(window_poly[:, 1].min(), window_poly[:, 1].max(), num_snowflakes)
snow_speed = np.random.uniform(1.2, 3.5, num_snowflakes)
snow_size = np.random.uniform(1.5, 4.0, num_snowflakes)
snow_alpha = np.random.uniform(0.4, 0.9, num_snowflakes)
snow_drift_phase = np.random.uniform(0, 2 * np.pi, num_snowflakes)

# 2. Fireplace Embers
fire_x1, fire_y1 = int(160 * sx), int(420 * sy)
fire_x2, fire_y2 = int(430 * sx), int(640 * sy)
num_embers = 35
ember_x = np.random.uniform(fire_x1, fire_x2, num_embers)
ember_y = np.random.uniform(fire_y1 + 40, fire_y2, num_embers)
ember_speed = np.random.uniform(0.8, 2.2, num_embers)
ember_life = np.random.uniform(0, 1, num_embers)

# 3. Tree Twinkle Mask
# Locate the fairy lights in the tree (cyan box)
tree_x1, tree_y1 = int(1020 * sx), int(70 * sy)
tree_x2, tree_y2 = int(1360 * sx), int(750 * sy)
tree_crop = img_base[tree_y1:tree_y2, tree_x1:tree_x2]
tree_gray = cv2.cvtColor(tree_crop, cv2.COLOR_BGR2GRAY)
_, lights_thresh = cv2.threshold(tree_gray, 205, 255, cv2.THRESH_BINARY)
lights_mask_full = np.zeros((target_h, target_w), dtype=np.uint8)
lights_mask_full[tree_y1:tree_y2, tree_x1:tree_x2] = lights_thresh
# Dilate slightly for glow
lights_mask_full = cv2.GaussianBlur(lights_mask_full, (7, 7), 2)

# 4. Fire Hearth Glow Mask
fire_mask = np.zeros((target_h, target_w), dtype=np.float32)
cv2.circle(fire_mask, (int(290 * sx), int(530 * sy)), int(220 * sx), 1.0, -1)
fire_mask = cv2.GaussianBlur(fire_mask, (101, 101), 35)

# Steam origin
mug_x, mug_y = int(910 * sx), int(515 * sy)

# Open OpenCV VideoWriter
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
writer = cv2.VideoWriter(loop_mp4, fourcc, fps, (target_w, target_h))

print("Rendering frames...")
for f in range(total_frames):
    t = f / fps
    frame = img_base.copy()
    
    # --- EFFECT 1: Falling Snow in Bay Window ---
    snow_layer = np.zeros_like(frame)
    for i in range(num_snowflakes):
        # Update y
        snow_y[i] += snow_speed[i]
        drift = 1.2 * np.sin(snow_drift_phase[i] + t * 2.0)
        curr_x = int(snow_x[i] + drift)
        
        # Wrap around seamlessly
        if snow_y[i] > window_poly[:, 1].max():
            snow_y[i] = window_poly[:, 1].min() + (snow_y[i] - window_poly[:, 1].max())
        curr_y = int(snow_y[i])
        
        # Only draw if inside window mask
        if 0 <= curr_x < target_w and 0 <= curr_y < target_h and window_mask[curr_y, curr_x] > 0:
            cv2.circle(snow_layer, (curr_x, curr_y), int(snow_size[i]), (255, 255, 255), -1)
    
    # Blur snow slightly for realistic camera depth of field
    snow_layer = cv2.GaussianBlur(snow_layer, (5, 5), 1.5)
    # Alpha blend snow into frame
    frame = cv2.addWeighted(frame, 1.0, snow_layer, 0.75, 0)
    
    # --- EFFECT 2: Fireplace Glow & Flicker ---
    # Organic double-sine flame flicker
    flame_flicker = 1.0 + 0.08 * np.sin(2 * np.pi * 3.7 * t) + 0.05 * np.sin(2 * np.pi * 7.1 * t + 1.2) + 0.03 * np.sin(2 * np.pi * 1.3 * t)
    # Add warm orange glow to hearth
    glow_bgr = np.zeros_like(frame, dtype=np.float32)
    glow_bgr[:, :, 0] = fire_mask * 15 * (flame_flicker - 1.0) # blue
    glow_bgr[:, :, 1] = fire_mask * 45 * (flame_flicker - 1.0) # green
    glow_bgr[:, :, 2] = fire_mask * 85 * (flame_flicker - 1.0) # red
    frame = np.clip(frame.astype(np.float32) + glow_bgr, 0, 255).astype(np.uint8)
    
    # Rising fire sparks / embers
    for i in range(num_embers):
        ember_y[i] -= ember_speed[i]
        ember_life[i] += 0.015
        if ember_y[i] < fire_y1:
            ember_y[i] = fire_y2 - np.random.uniform(10, 40)
            ember_x[i] = np.random.uniform(fire_x1 + 40, fire_x2 - 40)
            ember_life[i] = 0.0
        ex = int(ember_x[i] + 4.0 * np.sin(t * 3.0 + i))
        ey = int(ember_y[i])
        if 0 <= ex < target_w and 0 <= ey < target_h:
            cv2.circle(frame, (ex, ey), np.random.choice([1, 2]), (30, 160, 255), -1)
            
    # --- EFFECT 3: Christmas Tree Lights Twinkle ---
    twinkle = 1.0 + 0.22 * np.sin(2 * np.pi * 1.5 * t) + 0.15 * np.sin(2 * np.pi * 2.8 * t + 0.5)
    twinkle_layer = (lights_mask_full.astype(np.float32) / 255.0) * (twinkle - 1.0) * 45.0
    twinkle_bgr = np.stack([twinkle_layer * 0.4, twinkle_layer * 0.9, twinkle_layer * 1.0], axis=-1)
    frame = np.clip(frame.astype(np.float32) + twinkle_bgr, 0, 255).astype(np.uint8)
    
    # --- EFFECT 4: Cocoa Mug Rising Steam ---
    steam_layer = np.zeros_like(frame)
    for s_idx in range(4):
        steam_t = t * 1.2 + s_idx * 0.7
        sx_pos = int(mug_x + 8 * np.sin(steam_t * 2.5))
        sy_pos = int(mug_y - 25 - (steam_t % 3.0) * 20)
        s_radius = int(6 + (steam_t % 3.0) * 5)
        s_opacity = max(0.0, 1.0 - (steam_t % 3.0) / 3.0) * 0.4
        if 0 <= sx_pos < target_w and 0 <= sy_pos < target_h:
            cv2.circle(steam_layer, (sx_pos, sy_pos), s_radius, (220, 220, 220), -1)
    steam_layer = cv2.GaussianBlur(steam_layer, (15, 15), 4)
    frame = cv2.addWeighted(frame, 1.0, steam_layer, 0.6, 0)
    
    # --- EFFECT 5: Ultra-slow Subtle Parallax Push (0.8% scale breathe) ---
    scale = 1.0 + 0.008 * (0.5 + 0.5 * np.sin(2 * np.pi * (f / total_frames)))
    if scale != 1.0:
        scaled_w = int(target_w * scale)
        scaled_h = int(target_h * scale)
        scaled = cv2.resize(frame, (scaled_w, scaled_h), interpolation=cv2.INTER_LINEAR)
        x_start = (scaled_w - target_w) // 2
        y_start = (scaled_h - target_h) // 2
        frame = scaled[y_start:y_start + target_h, x_start:x_start + target_w]
    
    writer.write(frame)
    if f % 150 == 0:
        print(f"  Frame {f}/{total_frames} ({(f/total_frames)*100:.1f}%)")

writer.release()
print("30s Video Loop Render Complete!")

# 5. FFmpeg: Loop 30s video seamlessly across 10-minute master audio
print("Concatenating into full 10-minute master with M4A audio...")
subprocess.run([
    ffmpeg, "-y",
    "-stream_loop", "-1", "-i", loop_mp4,
    "-i", audio_path,
    "-map", "0:v", "-map", "1:a",
    "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
    "-c:a", "copy",
    "-shortest",
    final_10min_mp4
], check=True)

size_mb = os.path.getsize(final_10min_mp4) / (1024 * 1024)
print(f"\n🎉 Master 10-Minute Cozy Christmas Ambience Ready: {final_10min_mp4} ({size_mb:.2f} MB)")
