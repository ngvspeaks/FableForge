# -*- coding: utf-8 -*-
"""
GameMesh AI German Podcast Audio Mastering Engine
- Reads all 20 German stems
- Calculates exact timeline JSON
- Synthesizes 105 BPM Lo-Fi Tech Soundtrack
- Applies Spatial Stereo Panning (Alex Left 60/40, Elena Right 40/60)
- Dynamic Sidechain Ducking
- Exports storage/gamemesh_podcast_de/audio/gamemesh_podcast_master_de.mp3
"""

import os
import sys
import json
import wave
import subprocess
import numpy as np
import imageio_ffmpeg
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.generate_podcast_vocals_de import DE_SCRIPT
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

sr = 44100
stem_dir = "storage/gamemesh_podcast_de/audio/stems"
out_dir = "storage/gamemesh_podcast_de/audio"
os.makedirs(out_dir, exist_ok=True)

def get_audio_duration(file_path):
    cmd = [ffmpeg, "-i", file_path]
    res = subprocess.run(cmd, stderr=subprocess.PIPE, text=True)
    for line in res.stderr.splitlines():
        if "Duration:" in line:
            parts = line.split("Duration:")[1].split(",")[0].strip().split(":")
            h, m, s = float(parts[0]), float(parts[1]), float(parts[2])
            return h * 3600 + m * 60 + s
    return 0.0

current_t = 3.5 # 3.5s intro music before speech
timeline = []

print("Measuring German dialogue durations and building timeline...")
for item in DE_SCRIPT:
    turn_id = item["turn"]
    speaker = item["speaker"]
    text = item["text"]
    slide_id = item["slide"]
    fn = os.path.join(stem_dir, f"turn_{turn_id:02d}_{speaker}.mp3")
    if not os.path.exists(fn):
        print(f"Error: Missing stem {fn}")
        sys.exit(1)
    dur = get_audio_duration(fn)
    start_s = round(current_t, 3)
    end_s = round(start_s + dur, 3)
    timeline.append({
        "turn": turn_id,
        "speaker": speaker,
        "start_s": start_s,
        "end_s": end_s,
        "duration": dur,
        "text": text,
        "slide": slide_id,
        "file": fn
    })
    current_t = end_s + 0.38 # 0.38s conversational gap

speech_end_s = round(timeline[-1]["end_s"], 3)
total_dur = round(speech_end_s + 7.5, 3) # 7.5s outro tail
print(f"German Timeline calculated: {len(timeline)} turns, Speech ends at {speech_end_s}s, Total duration: {total_dur}s (~{total_dur/60:.1f} mins)")

timeline_file = os.path.join(out_dir, "podcast_timeline_de.json")
with open(timeline_file, "w", encoding="utf-8") as f:
    json.dump({"total_duration": total_dur, "speech_end": speech_end_s, "turns": timeline}, f, indent=2, ensure_ascii=False)
print(f"German Timeline JSON saved: {timeline_file}")

# 2. Synthesize 105 BPM Lo-Fi Tech Soundtrack
print(f"Synthesizing Lo-Fi Tech Soundtrack ({total_dur}s at {sr} Hz)...")
total_samples = int(total_dur * sr)
t = np.linspace(0, total_dur, total_samples, endpoint=False)

bpm = 105.0
beat_dur = 60.0 / bpm
bar_dur = beat_dur * 4

# Chord Progression: Dm7 (D-F-A-C) -> Bbmaj7 (Bb-D-F-A) -> Gm7 (G-Bb-D-F) -> A7sus4 (A-D-E-G)
chord_notes = [
    [146.83, 174.61, 220.00, 261.63], # Dm7
    [116.54, 146.83, 174.61, 220.00], # Bbmaj7
    [98.00, 116.54, 146.83, 174.61],  # Gm7
    [110.00, 146.83, 164.81, 196.00]  # A7sus4
]

music_left = np.zeros(total_samples, dtype=np.float32)
music_right = np.zeros(total_samples, dtype=np.float32)

num_bars = int(np.ceil(total_dur / bar_dur))
for bar in range(num_bars):
    b_start = int(bar * bar_dur * sr)
    b_end = min(total_samples, int((bar + 1) * bar_dur * sr))
    b_len = b_end - b_start
    if b_len <= 0:
        continue
    t_b = t[b_start:b_end] - (bar * bar_dur)
    chord = chord_notes[bar % len(chord_notes)]
    
    # Warm synth pad
    pad_l = np.zeros(b_len, dtype=np.float32)
    pad_r = np.zeros(b_len, dtype=np.float32)
    for freq in chord:
        pad_l += 0.045 * np.sin(2 * np.pi * freq * t_b) + 0.02 * np.sin(2 * np.pi * (freq * 2.01) * t_b)
        pad_r += 0.045 * np.sin(2 * np.pi * (freq * 0.995) * t_b) + 0.02 * np.sin(2 * np.pi * (freq * 2) * t_b)
        
    fade = np.clip(np.sin(np.pi * (t_b / bar_dur)), 0, 1) ** 0.5
    music_left[b_start:b_end] += pad_l * fade
    music_right[b_start:b_end] += pad_r * fade
    
    # Sub Bass on root note
    root_f = chord[0] * 0.5
    bass = 0.09 * np.sin(2 * np.pi * root_f * t_b) + 0.04 * np.sin(2 * np.pi * (root_f * 2) * t_b)
    music_left[b_start:b_end] += bass
    music_right[b_start:b_end] += bass

# Lo-fi drums (Kick on 1 & 3, Rimshot on 2 & 4, soft shakers)
num_beats = int(np.ceil(total_dur / beat_dur))
for beat in range(num_beats):
    s_idx = int(beat * beat_dur * sr)
    e_idx = min(total_samples, s_idx + int(0.25 * sr))
    hit_len = e_idx - s_idx
    if hit_len <= 0:
        continue
    t_hit = np.linspace(0, hit_len / sr, hit_len, endpoint=False)
    
    beat_in_bar = beat % 4
    if beat_in_bar in (0, 2): # Kick
        kick_env = np.exp(-t_hit * 30)
        kick_freq = 60 * np.exp(-t_hit * 25)
        kick = 0.11 * np.sin(2 * np.pi * kick_freq * t_hit) * kick_env
        music_left[s_idx:e_idx] += kick
        music_right[s_idx:e_idx] += kick
    else: # Soft Snare/Rimshot
        snare_env = np.exp(-t_hit * 35)
        noise = (np.random.rand(hit_len) * 2 - 1) * 0.035 * snare_env
        music_left[s_idx:e_idx] += noise * 0.9
        music_right[s_idx:e_idx] += noise * 1.1

# Dynamic Volume Envelope: 0.8 during intro -> 0.12 during dialogue -> 0.85 during outro
vol_env = np.ones(total_samples, dtype=np.float32) * 0.12

intro_samples = int(3.5 * sr)
vol_env[:intro_samples] = np.linspace(0.85, 0.14, intro_samples)

outro_start = int(speech_end_s * sr)
if outro_start < total_samples:
    outro_len = total_samples - outro_start
    vol_env[outro_start:] = np.linspace(0.14, 0.90, outro_len)
    fadeout_len = int(1.8 * sr)
    vol_env[-fadeout_len:] *= np.linspace(1.0, 0.0, fadeout_len)

music_left *= vol_env
music_right *= vol_env

# Master normalization
max_amp = max(np.max(np.abs(music_left)), np.max(np.abs(music_right)), 1e-4)
music_left = (music_left / max_amp) * 0.42
music_right = (music_right / max_amp) * 0.42

music_path = os.path.join(out_dir, "music_bed_de.wav")
with wave.open(music_path, "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(sr)
    interleaved = np.empty((total_samples * 2,), dtype=np.int16)
    interleaved[0::2] = (np.clip(music_left, -1.0, 1.0) * 32767).astype(np.int16)
    interleaved[1::2] = (np.clip(music_right, -1.0, 1.0) * 32767).astype(np.int16)
    wf.writeframes(interleaved.tobytes())

print(f"German Music bed saved: {music_path}")

# 3. Assemble Master Stereo Audio with FFmpeg
print("Mixing German master stereo podcast with FFmpeg...")
inputs = ["-i", music_path]
filter_parts = []
filter_inputs = ["[0:a]"]

for i, item in enumerate(timeline, start=1):
    inputs.extend(["-i", item["file"]])
    delay_ms = int(item["start_s"] * 1000)
    spk = item["speaker"]
    # Spatial stereo panning
    if spk == "alex":
        pan = "pan=stereo|c0=0.62*c0+0.38*c1|c1=0.25*c0+0.15*c1"
    else:
        pan = "pan=stereo|c0=0.15*c0+0.25*c1|c1=0.38*c0+0.62*c1"
    filter_parts.append(f"[{i}:a]adelay={delay_ms}|{delay_ms},{pan}[a{i}]")
    filter_inputs.append(f"[a{i}]")

mix_count = len(timeline) + 1
filter_parts.append(f"{''.join(filter_inputs)}amix=inputs={mix_count}:duration=first:dropout_transition=0:weights=1[mixed]")
filter_parts.append("[mixed]volume=1.35,alimiter=limit=0.96[out]")

filter_graph = ";".join(filter_parts)
out_wav = os.path.join(out_dir, "gamemesh_podcast_master_de.wav")
out_mp3 = os.path.join(out_dir, "gamemesh_podcast_master_de.mp3")

mix_cmd = [
    ffmpeg, "-y",
    *inputs,
    "-filter_complex", filter_graph,
    "-map", "[out]",
    "-ar", "44100",
    "-ac", "2",
    out_wav
]
subprocess.run(mix_cmd, check=True)

# Convert to high-quality 192k MP3
mp3_cmd = [
    ffmpeg, "-y",
    "-i", out_wav,
    "-codec:a", "libmp3lame",
    "-b:a", "192k",
    out_mp3
]
subprocess.run(mp3_cmd, check=True)

print(f"German Master Podcast Audio Complete: {out_mp3} ({os.path.getsize(out_mp3)/(1024*1024):.2f} MB)")
