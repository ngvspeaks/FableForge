# -*- coding: utf-8 -*-
"""
Audio Mastering Engine for "Daniel in der Löwengrube" (Daniel 6)
- Measures scene narration durations
- Builds timeline with natural storytelling pauses
- Synthesizes an epic, cinematic orchestral score (tense minor strings -> triumphant golden brass/harp)
- Mixes 16:9 Master Audio & dedicated 9:16 Viral Short Audio
- Outputs:
  * storage/daniel/audio/daniel_timeline.json
  * storage/daniel/audio/daniel_master_audio.mp3
  * storage/daniel/audio/daniel_short_master.mp3
"""

import os
import sys
import json
import wave
import subprocess
import numpy as np
import imageio_ffmpeg

sys.stdout.reconfigure(encoding='utf-8')
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

sr = 44100
audio_dir = "storage/daniel/audio"
os.makedirs(audio_dir, exist_ok=True)

def get_audio_duration(file_path):
    cmd = [ffmpeg, "-i", file_path]
    res = subprocess.run(cmd, stderr=subprocess.PIPE, text=True)
    for line in res.stderr.splitlines():
        if "Duration:" in line:
            parts = line.split("Duration:")[1].split(",")[0].strip().split(":")
            h, m, s = float(parts[0]), float(parts[1]), float(parts[2])
            return h * 3600 + m * 60 + s
    return 0.0

scenes_info = [
    (1, "Die heimtückische Falle", "Im antiken Weltreich herrschte König Darius. Daniel war sein treuester und klügster Berater. Doch neidische Statthalter schmiedeten eine bösartige Falle: Dreißig Tage lang durfte niemand zu einem Gott beten – außer zum König allein, bei Strafe der Löwengrube!", "scene_daniel_lions"),
    (2, "Unerschütterlicher Glaube", "Daniel erfuhr von dem grausamen Gesetz. Doch er versteckte sich nicht. Wie gewohnt ging er dreimal am Tag an sein offenes Fenster, blickte nach Jerusalem, kniete nieder und dankte seinem Gott.", "scene_daniel_lions"),
    (3, "Der Sturz in die Grube", "Die Verräter ertappten ihn auf frischer Tat. Schweren Herzens musste der König sein eigenes Gesetz vollstrecken. Soldaten stießen Daniel in die tiefe, dunkle Grube voller ausgehungerter Löwen. Ein schwerer Stein versiegelte den Ausgang.", "scene_daniel_lions"),
    (4, "Der himmlische Engel", "In der Dunkelheit schlichen die riesigen Bestien herbei, ihre Augen blitzten hungrig. Doch plötzlich erstrahlte ein überirdisches Licht! Gott sandte seinen Engel, der den Löwen das Maul verschloss. Sanft wie Kätzchen legten sich die wilden Tiere zu Daniels Füßen nieder.", "scene_daniel_angel"),
    (5, "Der Ruf am Morgengrauen", "Nach einer schlaflosen Nacht eilte der König im ersten Morgengrauen zur Grube. Mit bebender Stimme rief er: 'Daniel, hat dein Gott dich retten können?' Da tönte es klar aus der Tiefe: 'Gott hat seinen Engel gesandt. Mir ist kein Leid geschehen!'", "scene_daniel_dawn"),
    (6, "Der Triumph & Kanal-Aufruf", "Voller Jubel zog man Daniel herauf – kein einziger Kratzer war an ihm zu finden! Der König befahl im ganzen Reich, Daniels Gott zu ehren. Denn wer auf Gott vertraut, für den wird selbst die tiefste Dunkelheit zum Ort des Wunders. Schenke uns ein Like und abonniere für mehr lebendige 3D-Bibelgeschichten!", "scene_daniel_dawn")
]

current_t = 2.5 # 2.5s cinematic intro
timeline = []

print("Measuring narration scene durations for 'Daniel in der Löwengrube'...")
for s_num, s_title, s_text, img_tag in scenes_info:
    p = os.path.join(audio_dir, f"scene_{s_num}_{s_num}.mp3")
    dur = get_audio_duration(p)
    start_s = round(current_t, 3)
    end_s = round(start_s + dur, 3)
    timeline.append({
        "scene": s_num,
        "title": s_title,
        "text": s_text,
        "start_s": start_s,
        "end_s": end_s,
        "duration": dur,
        "image": img_tag,
        "file": p
    })
    current_t = end_s + 1.1 # 1.1s breathing room

speech_end_s = round(timeline[-1]["end_s"], 3)
total_dur = round(speech_end_s + 5.5, 3) # 5.5s triumphant musical outro

print(f"Timeline: {len(timeline)} scenes, Speech ends at {speech_end_s}s, Total duration: {total_dur}s (~{total_dur/60:.2f} mins)")

timeline_path = os.path.join(audio_dir, "daniel_timeline.json")
with open(timeline_path, "w", encoding="utf-8") as f:
    json.dump({"total_duration": total_dur, "speech_end": speech_end_s, "scenes": timeline}, f, indent=2, ensure_ascii=False)

# 1. Synthesize 16:9 Orchestral Biblical Score (Bm -> G -> D -> A: Epic & Heroic)
print(f"Synthesizing 16:9 Orchestral Score ({total_dur}s at {sr} Hz)...")
total_samples = int(total_dur * sr)
t = np.linspace(0, total_dur, total_samples, endpoint=False)

chords = [
    [123.47, 185.00, 246.94, 293.66], # Bm (B2, F#3, B3, D4)
    [98.00,  196.00, 246.94, 293.66], # G  (G2, G3, B3, D4)
    [146.83, 220.00, 293.66, 369.99], # D  (D3, A3, D4, F#4)
    [110.00, 220.00, 277.18, 329.63], # A  (A2, A3, C#4, E4)
]

music_l = np.zeros(total_samples, dtype=np.float32)
music_r = np.zeros(total_samples, dtype=np.float32)

bar_dur = 3.6
num_bars = int(np.ceil(total_dur / bar_dur))

for b in range(num_bars):
    s_idx = int(b * bar_dur * sr)
    e_idx = min(total_samples, int((b + 1) * bar_dur * sr))
    b_len = e_idx - s_idx
    if b_len <= 0:
        continue
    t_b = t[s_idx:e_idx] - (b * bar_dur)
    chord = chords[b % len(chords)]
    
    pad = np.zeros(b_len, dtype=np.float32)
    for f in chord:
        pad += 0.038 * np.sin(2 * np.pi * f * t_b) + 0.016 * np.sin(2 * np.pi * (f * 1.002) * t_b)
    env_pad = np.sin(np.pi * (t_b / bar_dur)) ** 0.5
    music_l[s_idx:e_idx] += pad * env_pad
    music_r[s_idx:e_idx] += pad * env_pad * 0.96
    
    sub_step = bar_dur / 6.0
    for note_idx in range(6):
        note_f = chord[note_idx % len(chord)] * (1.5 if note_idx >= 4 else 1.0)
        n_start = int(note_idx * sub_step * sr)
        n_end = min(b_len, int((note_idx + 1.6) * sub_step * sr))
        n_len = n_end - n_start
        if n_len <= 0 or (s_idx + n_start) >= total_samples:
            continue
        t_note = np.linspace(0, n_len / sr, n_len, endpoint=False)
        decay = np.exp(-t_note * 4.2)
        pluck = (0.055 * np.sin(2 * np.pi * note_f * t_note) + 0.02 * np.sin(2 * np.pi * note_f * 2 * t_note)) * decay
        pan_l = 0.75 if note_idx % 2 == 0 else 0.35
        pan_r = 0.35 if note_idx % 2 == 0 else 0.75
        music_l[s_idx + n_start:s_idx + n_end] += pluck * pan_l
        music_r[s_idx + n_start:s_idx + n_end] += pluck * pan_r

bass_f = 61.74 # B1
bass = 0.045 * np.sin(2 * np.pi * bass_f * t) + 0.02 * np.sin(2 * np.pi * (bass_f * 2) * t)
music_l += bass * 0.8
music_r += bass * 0.8

vol_env = np.ones(total_samples, dtype=np.float32) * 0.16
intro_s = int(2.5 * sr)
vol_env[:intro_s] = np.linspace(0.85, 0.18, intro_s)

outro_start = int(speech_end_s * sr)
if outro_start < total_samples:
    outro_len = total_samples - outro_start
    vol_env[outro_start:] = np.linspace(0.18, 0.95, outro_len)
    fade_len = int(1.8 * sr)
    vol_env[-fade_len:] *= np.linspace(1.0, 0.0, fade_len)

music_l *= vol_env
music_r *= vol_env

max_val = max(np.max(np.abs(music_l)), np.max(np.abs(music_r)), 1e-4)
music_l = (music_l / max_val) * 0.45
music_r = (music_r / max_val) * 0.45

music_path = os.path.join(audio_dir, "daniel_music_bed.wav")
with wave.open(music_path, "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(sr)
    interleaved = np.empty((total_samples * 2,), dtype=np.int16)
    interleaved[0::2] = (np.clip(music_l, -1.0, 1.0) * 32767).astype(np.int16)
    interleaved[1::2] = (np.clip(music_r, -1.0, 1.0) * 32767).astype(np.int16)
    wf.writeframes(interleaved.tobytes())

# Mix 16:9 Master
inputs = ["-i", music_path]
filter_parts = []
filter_inputs = ["[0:a]"]
for idx, item in enumerate(timeline, start=1):
    inputs.extend(["-i", item["file"]])
    delay_ms = int(item["start_s"] * 1000)
    filter_parts.append(f"[{idx}:a]adelay={delay_ms}|{delay_ms},volume=1.45[a{idx}]")
    filter_inputs.append(f"[a{idx}]")

mix_count = len(timeline) + 1
filter_parts.append(f"{''.join(filter_inputs)}amix=inputs={mix_count}:duration=first:dropout_transition=0:weights=1[mixed]")
filter_parts.append("[mixed]alimiter=limit=0.96[out]")

out_wav = os.path.join(audio_dir, "daniel_master_audio.wav")
out_mp3 = os.path.join(audio_dir, "daniel_master_audio.mp3")

subprocess.run([
    ffmpeg, "-y",
    *inputs,
    "-filter_complex", ";".join(filter_parts),
    "-map", "[out]",
    "-ar", "44100",
    "-ac", "2",
    out_wav
], check=True)
subprocess.run([ffmpeg, "-y", "-i", out_wav, "-codec:a", "libmp3lame", "-b:a", "192k", out_mp3], check=True)
print(f"Daniel 16:9 Master Audio Complete: {out_mp3}")

# 2. Mix Dedicated 9:16 Short Audio (Instant Hook, 31.0s Total)
short_vocal_p = os.path.join(audio_dir, "daniel_short_vocal.mp3")
short_vocal_dur = get_audio_duration(short_vocal_p)
short_total_dur = round(short_vocal_dur + 0.8, 2) # Minimal lead-in/lead-out for high retention!

print(f"Mixing Dedicated Short Audio ({short_total_dur}s, vocal: {short_vocal_dur:.2f}s)...")
short_samples = int(short_total_dur * sr)
t_sh = np.linspace(0, short_total_dur, short_samples, endpoint=False)

# Snappy, energetic bed for Short
smusic_l = (music_l[:short_samples] if short_samples <= total_samples else np.tile(music_l, 2)[:short_samples]).copy()
smusic_r = (music_r[:short_samples] if short_samples <= total_samples else np.tile(music_r, 2)[:short_samples]).copy()

# Short volume envelope (immediate punchy start, gentle ducking, fast finish)
s_env = np.ones(short_samples, dtype=np.float32) * 0.16
s_env[:int(0.3 * sr)] = np.linspace(0.6, 0.18, int(0.3 * sr))
s_outro_start = int(short_vocal_dur * sr)
if s_outro_start < short_samples:
    s_env[s_outro_start:] = np.linspace(0.18, 0.75, short_samples - s_outro_start)

smusic_l *= s_env
smusic_r *= s_env

short_bed_path = os.path.join(audio_dir, "daniel_short_bed.wav")
with wave.open(short_bed_path, "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(sr)
    interleaved = np.empty((short_samples * 2,), dtype=np.int16)
    interleaved[0::2] = (np.clip(smusic_l, -1.0, 1.0) * 32767).astype(np.int16)
    interleaved[1::2] = (np.clip(smusic_r, -1.0, 1.0) * 32767).astype(np.int16)
    wf.writeframes(interleaved.tobytes())

short_out_wav = os.path.join(audio_dir, "daniel_short_master.wav")
short_out_mp3 = os.path.join(audio_dir, "daniel_short_master.mp3")

# Delay vocal by only 0.2s for INSTANT HOOK!
subprocess.run([
    ffmpeg, "-y",
    "-i", short_bed_path,
    "-i", short_vocal_p,
    "-filter_complex", "[1:a]adelay=200|200,volume=1.55[vocal];[0:a][vocal]amix=inputs=2:duration=first:weights=1[mixed];[mixed]alimiter=limit=0.96[out]",
    "-map", "[out]",
    "-ar", "44100",
    "-ac", "2",
    short_out_wav
], check=True)
subprocess.run([ffmpeg, "-y", "-i", short_out_wav, "-codec:a", "libmp3lame", "-b:a", "192k", short_out_mp3], check=True)
print(f"Daniel Short Master Audio Complete: {short_out_mp3} ({short_total_dur:.2f}s)")

