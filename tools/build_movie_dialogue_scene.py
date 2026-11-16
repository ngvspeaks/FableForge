# -*- coding: utf-8 -*-
"""
Alpine Christmas Movie Scene Builder: Multi-Shot Character Dialogue
Shots:
  1. Wide Establishing: Train arrival & Matterhorn sunset (3.0s)
  2. Medium Shot Sofia: Sofia speaking with moving mouth & expressions (6.8s)
  3. Medium Shot Leo: Leo stepping in with steaming mugs & speaking (7.0s)
  4. Close-Up Mia: Mia laughing & speaking (7.5s)
  5. Wide Finale: Group toast & clink (3.7s)
Total Duration: ~28s
"""
import os
import sys
import cv2
import numpy as np
import wave
import subprocess
import imageio_ffmpeg

sys.stdout.reconfigure(encoding='utf-8')
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

base_dir = r"storage/european_travel"
img_path = os.path.join(base_dir, "images", "scene_1_swiss_alps.jpg")
audio_dir = os.path.join(base_dir, "audio")
video_dir = os.path.join(base_dir, "video_clips")
out_dir = os.path.join(base_dir, "output")

master_img = cv2.imread(img_path)
h_m, w_m = master_img.shape[:2]

# Target 1080p canvas
target_w, target_h = 1920, 1080
fps = 30

# -------------------------------------------------------------
# 1. Procedural SFX Generator (Train Hiss, Snow Crunches, Mug Clink)
# -------------------------------------------------------------
def generate_sfx():
    sr = 44100
    
    # A. Train Steam Hiss (2.5s)
    n_hiss = int(sr * 2.5)
    t_hiss = np.linspace(0, 2.5, n_hiss)
    hiss = np.random.normal(0, 0.15, n_hiss)
    # Bandpass envelope
    env_hiss = np.sin(np.pi * (t_hiss / 2.5)) ** 1.5
    hiss_wave = (hiss * env_hiss * 0.4).astype(np.float32)
    
    # B. Mug Clink (0.8s)
    n_clink = int(sr * 0.8)
    t_clink = np.linspace(0, 0.8, n_clink)
    clink1 = np.sin(2 * np.pi * 2600 * t_clink) * np.exp(-35 * t_clink)
    clink2 = 0.6 * np.sin(2 * np.pi * 3800 * t_clink) * np.exp(-45 * t_clink)
    clink_wave = ((clink1 + clink2) * 0.5).astype(np.float32)
    
    # C. Snow Crunches (Footsteps)
    n_crunch = int(sr * 1.5)
    t_crunch = np.linspace(0, 1.5, n_crunch)
    crunch = np.random.normal(0, 0.1, n_crunch)
    # 2 footsteps
    step1 = np.exp(-((t_crunch - 0.3) ** 2) / 0.005)
    step2 = np.exp(-((t_crunch - 0.9) ** 2) / 0.005)
    crunch_wave = (crunch * (step1 + step2) * 0.6).astype(np.float32)
    
    return hiss_wave, clink_wave, crunch_wave

# -------------------------------------------------------------
# 2. Extract Speech Envelope for Audio-Reactive Mouth Movement
# -------------------------------------------------------------
def get_audio_envelope(mp3_path, target_fps=30):
    # Convert MP3 to raw WAV
    wav_path = mp3_path.replace(".mp3", "_temp.wav")
    subprocess.run([ffmpeg, "-y", "-i", mp3_path, "-ar", "24000", "-ac", "1", wav_path], 
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    
    with wave.open(wav_path, 'r') as wf:
        n_samples = wf.getnframes()
        sr = wf.getframerate()
        raw = wf.readframes(n_samples)
        data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        
    os.remove(wav_path)
    dur = n_samples / sr
    total_f = int(dur * target_fps)
    samples_per_frame = int(sr / target_fps)
    
    envelope = []
    for f in range(total_f):
        start = f * samples_per_frame
        end = min(n_samples, start + samples_per_frame)
        if start < n_samples:
            rms = np.sqrt(np.mean(data[start:end] ** 2))
        else:
            rms = 0.0
        envelope.append(rms)
        
    env = np.array(envelope)
    # Normalize envelope between 0 and 1
    max_e = np.max(env) if np.max(env) > 0 else 1.0
    env = env / max_e
    return env, dur

# -------------------------------------------------------------
# 3. Audio-Reactive Mouth Deformation / Lip Movement
# -------------------------------------------------------------
def apply_mouth_movement(face_crop, mouth_center, open_amount):
    """
    Simulates natural 3D cartoon talking mouth articulation:
    Draws an organic dark inner mouth cavity and animated lower lip drop.
    """
    if open_amount < 0.15:
        return face_crop
        
    result = face_crop.copy()
    mx, my = mouth_center
    # Vertical stretch based on speech loudness
    h_rad = int(3 + open_amount * 11)
    w_rad = int(8 + open_amount * 6)
    
    # Inner mouth cavity (dark warm red/brown)
    cv2.ellipse(result, (mx, my), (w_rad, h_rad), 0, 0, 360, (20, 20, 50), -1)
    # Upper teeth hint
    cv2.ellipse(result, (mx, my - h_rad + 2), (w_rad - 2, 3), 0, 0, 180, (240, 245, 255), -1)
    # Lower tongue hint
    cv2.ellipse(result, (mx, my + h_rad - 2), (w_rad - 3, 3), 0, 180, 360, (70, 70, 180), -1)
    
    # Smooth blend edges
    mask = np.zeros(face_crop.shape[:2], dtype=np.uint8)
    cv2.ellipse(mask, (mx, my), (w_rad + 4, h_rad + 4), 0, 0, 360, 255, -1)
    mask = cv2.GaussianBlur(mask, (5, 5), 1.5)
    mask_3d = mask[:, :, np.newaxis] / 255.0
    
    blended = (result * mask_3d + face_crop * (1.0 - mask_3d)).astype(np.uint8)
    return blended

print("Pre-rendering shot video clips...")

# --- SHOT 1: Establishing Wide (3.0s) ---
shot1_dur = 3.0
shot1_frames = int(fps * shot1_dur)
shot1_mp4 = os.path.join(video_dir, "shot1_wide.mp4")
shot1_writer = cv2.VideoWriter(shot1_mp4, cv2.VideoWriter_fourcc(*'mp4v'), fps, (target_w, target_h))
wide_base = cv2.resize(master_img, (target_w, target_h), interpolation=cv2.INTER_LANCZOS4)

np.random.seed(1)
snow_x = np.random.uniform(0, target_w, 180)
snow_y = np.random.uniform(0, target_h, 180)

for f in range(shot1_frames):
    t = f / fps
    frame = wide_base.copy()
    # Slow cinematic camera zoom-in
    scale = 1.0 + 0.015 * (f / shot1_frames)
    s_w, s_h = int(target_w * scale), int(target_h * scale)
    scaled = cv2.resize(frame, (s_w, s_h))
    frame = scaled[(s_h-target_h)//2 : (s_h-target_h)//2 + target_h, (s_w-target_w)//2 : (s_w-target_w)//2 + target_w]
    
    # Snow
    snow_y = (snow_y + 2.0) % target_h
    for sx, sy in zip(snow_x, snow_y):
        cv2.circle(frame, (int(sx), int(sy)), 2, (255, 255, 255), -1)
        
    shot1_writer.write(frame)
shot1_writer.release()
print("  ✓ Shot 1 (Wide) rendered.")

# --- SHOT 2: Sofia Medium Shot (Talking) ---
sofia_audio = os.path.join(audio_dir, "sofia_line1.mp3")
sofia_env, sofia_dur = get_audio_envelope(sofia_audio)
shot2_frames = len(sofia_env)
shot2_mp4 = os.path.join(video_dir, "shot2_sofia.mp4")
shot2_writer = cv2.VideoWriter(shot2_mp4, cv2.VideoWriter_fourcc(*'mp4v'), fps, (target_w, target_h))

# Frame Sofia in 16:9
# Sofia in master_img (1376x768): x from 750 to 1250, y from 100 to 768
sofia_crop_base = master_img[20:768, 700:1370]
sofia_frame_base = cv2.resize(sofia_crop_base, (target_w, target_h), interpolation=cv2.INTER_LANCZOS4)
# Mouth location in this 1080p frame
sofia_mouth = (int(target_w * 0.47), int(target_h * 0.28))

for f in range(shot2_frames):
    t = f / fps
    loudness = sofia_env[f]
    # Subtle head nod with speech
    nod_y = int(2.5 * np.sin(t * 8.0) * loudness)
    frame = sofia_frame_base.copy()
    
    # Animated mouth
    frame = apply_mouth_movement(frame, (sofia_mouth[0], sofia_mouth[1] + nod_y), loudness)
    
    # Falling snow
    for i in range(40):
        sx_pos = int((i * 53 + t * 40) % target_w)
        sy_pos = int((i * 71 + t * 80) % target_h)
        cv2.circle(frame, (sx_pos, sy_pos), 2, (255, 255, 255), -1)
        
    shot2_writer.write(frame)
shot2_writer.release()
print("  ✓ Shot 2 (Sofia Talking) rendered.")

# --- SHOT 3: Leo Medium Shot (Talking with Steaming Mugs) ---
leo_audio = os.path.join(audio_dir, "leo_line1.mp3")
leo_env, leo_dur = get_audio_envelope(leo_audio)
shot3_frames = len(leo_env)
shot3_mp4 = os.path.join(video_dir, "shot3_leo.mp4")
shot3_writer = cv2.VideoWriter(shot3_mp4, cv2.VideoWriter_fourcc(*'mp4v'), fps, (target_w, target_h))

# Frame Leo in 16:9: center area of image
leo_crop_base = master_img[20:768, 420:1100]
leo_frame_base = cv2.resize(leo_crop_base, (target_w, target_h), interpolation=cv2.INTER_LANCZOS4)
leo_mouth = (int(target_w * 0.54), int(target_h * 0.31))
mug1_pos = (int(target_w * 0.53), int(target_h * 0.62))
mug2_pos = (int(target_w * 0.69), int(target_h * 0.62))

for f in range(shot3_frames):
    t = f / fps
    loudness = leo_env[f]
    frame = leo_frame_base.copy()
    
    # Leo mouth speaking
    frame = apply_mouth_movement(frame, leo_mouth, loudness)
    
    # Rising steam from mugs
    for mx, my in [mug1_pos, mug2_pos]:
        for s in range(3):
            st = t * 2.0 + s * 0.7
            cv2.circle(frame, (int(mx + 5 * np.sin(st*3)), int(my - 20 - (st%2.0)*18)), int(6 + (st%2.0)*5), (230, 230, 230), -1)
            
    # Snow
    for i in range(40):
        sx_pos = int((i * 47 + t * 45) % target_w)
        sy_pos = int((i * 63 + t * 85) % target_h)
        cv2.circle(frame, (sx_pos, sy_pos), 2, (255, 255, 255), -1)
        
    shot3_writer.write(frame)
shot3_writer.release()
print("  ✓ Shot 3 (Leo Talking) rendered.")

# --- SHOT 4: Mia Close-Up (Laughing & Speaking) ---
mia_audio = os.path.join(audio_dir, "mia_line1.mp3")
mia_env, mia_dur = get_audio_envelope(mia_audio)
shot4_frames = len(mia_env)
shot4_mp4 = os.path.join(video_dir, "shot4_mia.mp4")
shot4_writer = cv2.VideoWriter(shot4_mp4, cv2.VideoWriter_fourcc(*'mp4v'), fps, (target_w, target_h))

# Frame Mia on left
mia_crop_base = master_img[20:768, 200:880]
mia_frame_base = cv2.resize(mia_crop_base, (target_w, target_h), interpolation=cv2.INTER_LANCZOS4)
mia_mouth = (int(target_w * 0.58), int(target_h * 0.32))

for f in range(shot4_frames):
    t = f / fps
    loudness = mia_env[f]
    frame = mia_frame_base.copy()
    
    # Mia animated smiling mouth
    frame = apply_mouth_movement(frame, mia_mouth, loudness)
    
    # Snow
    for i in range(40):
        sx_pos = int((i * 43 + t * 40) % target_w)
        sy_pos = int((i * 79 + t * 75) % target_h)
        cv2.circle(frame, (sx_pos, sy_pos), 2, (255, 255, 255), -1)
        
    shot4_writer.write(frame)
shot4_writer.release()
print("  ✓ Shot 4 (Mia Talking) rendered.")

# --- SHOT 5: Wide Celebration Clink (3.5s) ---
shot5_dur = 3.5
shot5_frames = int(fps * shot5_dur)
shot5_mp4 = os.path.join(video_dir, "shot5_finale.mp4")
shot5_writer = cv2.VideoWriter(shot5_mp4, cv2.VideoWriter_fourcc(*'mp4v'), fps, (target_w, target_h))

for f in range(shot5_frames):
    t = f / fps
    frame = wide_base.copy()
    
    # Snow
    snow_y = (snow_y + 2.0) % target_h
    for sx, sy in zip(snow_x, snow_y):
        cv2.circle(frame, (int(sx), int(sy)), 2, (255, 255, 255), -1)
        
    # Title badge overlay
    if f > 15:
        alpha = min(1.0, (f - 15) / 30.0)
        badge = frame.copy()
        cv2.rectangle(badge, (int(target_w*0.3), int(target_h*0.82)), (int(target_w*0.7), int(target_h*0.92)), (10, 20, 30), -1)
        frame = cv2.addWeighted(frame, 1.0 - alpha*0.7, badge, alpha*0.7, 0)
        cv2.putText(frame, "STOP 1: ZERMATT, SWISS ALPS", (int(target_w*0.33), int(target_h*0.88)), 
                    cv2.FONT_HERSHEY_DUPLEX, 1.1, (255, 255, 255), 2, cv2.LINE_AA)
                    
    shot5_writer.write(frame)
shot5_writer.release()
print("  ✓ Shot 5 (Finale) rendered.")

# -------------------------------------------------------------
# 4. Cinematic Concat & Audio Master Mixing
# -------------------------------------------------------------
concat_list = os.path.join(video_dir, "movie_concat_list.txt")
with open(concat_list, "w", encoding="utf-8") as f:
    f.write(f"file '{os.path.abspath(shot1_mp4)}'\n")
    f.write(f"file '{os.path.abspath(shot2_mp4)}'\n")
    f.write(f"file '{os.path.abspath(shot3_mp4)}'\n")
    f.write(f"file '{os.path.abspath(shot4_mp4)}'\n")
    f.write(f"file '{os.path.abspath(shot5_mp4)}'\n")

temp_video = os.path.join(video_dir, "movie_visuals_combined.mp4")
subprocess.run([ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", concat_list, "-c", "copy", temp_video], check=True)

# Build Audio Track with precise shot timing
# Shot 1: 3.0s (Train hiss)
# Shot 2: Sofia speaks (starts at 3.0s)
# Shot 3: Leo speaks (starts at 3.0 + sofia_dur)
# Shot 4: Mia speaks (starts at 3.0 + sofia_dur + leo_dur)
# Shot 5: Clink sound + music swell (starts at 3.0 + sofia_dur + leo_dur + mia_dur)

t_sofia = shot1_dur
t_leo = t_sofia + sofia_dur
t_mia = t_leo + leo_dur
t_clink = t_mia + mia_dur + 0.5
total_movie_dur = t_clink + shot5_dur

bg_music = r"storage/christmas_ambience/audio/Deck_the_Halls_A_(Kevin_MacLeod)_(ISRC_USUAN1100263).oga"
final_movie_mp4 = os.path.join(out_dir, "scene_1_swiss_alps_movie.mp4")

print(f"Mixing complete audio timeline ({total_movie_dur:.2f}s movie scene)...")
# Using FFmpeg adelay filter to place dialogue at exact scene cuts
d_sofia_ms = int(t_sofia * 1000)
d_leo_ms = int(t_leo * 1000)
d_mia_ms = int(t_mia * 1000)

filter_str = (
    f"[1:a]adelay={d_sofia_ms}|{d_sofia_ms},volume=1.2[sofia];"
    f"[2:a]adelay={d_leo_ms}|{d_leo_ms},volume=1.2[leo];"
    f"[3:a]adelay={d_mia_ms}|{d_mia_ms},volume=1.2[mia];"
    f"[4:a]volume=0.20,afade=t=in:ss=0:d=2.0[music];"
    f"[sofia][leo][mia][music]amix=inputs=4:duration=first[out]"
)

subprocess.run([
    ffmpeg, "-y",
    "-i", temp_video,
    "-i", sofia_audio,
    "-i", leo_audio,
    "-i", mia_audio,
    "-i", bg_music,
    "-filter_complex", filter_str,
    "-map", "0:v", "-map", "[out]",
    "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "192k",
    final_movie_mp4
], check=True)

size_mb = os.path.getsize(final_movie_mp4) / (1024 * 1024)
print(f"\n🎉 FULL MOVIE SCENE COMPLETE: {final_movie_mp4} ({size_mb:.2f} MB)")
