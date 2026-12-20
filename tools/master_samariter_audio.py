# -*- coding: utf-8 -*-
"""
Audio Mastering Engine for "Der barmherzige Samariter"
- Measures scene narration durations
- Builds timeline with natural storytelling pauses
- Synthesizes an emotional acoustic & orchestral music bed (warm guitar, strings, flute, desert ambient)
- Mixes master audio with dynamic sidechain ducking
- Outputs: storage/samariter/audio/samariter_timeline.json & samariter_master_audio.mp3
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
audio_dir = "storage/samariter/audio"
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
    (1, "Der gefährliche Weg", "Es war einmal ein Mann, der von Jerusalem hinabzog nach Jericho. Der Weg führte durch eine raue, felsige Wüste, bekannt für seine steilen Schluchten und lauernden Gefahren.", "scene_traveler_road"),
    (2, "Der Überfall", "Plötzlich sprangen Räuber aus dem Hinterhalt! Sie überfielen den wehrlosen Wanderer, raubten ihm alles, schlugen ihn nieder und ließen ihn halbtot am staubigen Wegesrand liegen.", "scene_traveler_road"),
    (3, "Priester und Levit gehen vorüber", "Zufällig kam ein Priester denselben Weg herab. Er sah den schwer verletzten Mann – doch anstatt zu helfen, wechselte er auf die andere Straßenseite und ging schnell vorüber. Bald darauf kam auch ein Levit, ein Gelehrter des Tempels. Er trat heran, blickte auf den Mann – und eilte ebenfalls weiter.", "samariter_helping_scene"),
    (4, "Barmherzigkeit kennt keine Grenzen", "Da ritt ein Samariter des Weges. In jener Zeit galten Samariter und Juden als Feinde. Doch als der Samariter den Verwundeten sah, zögerte er keine Sekunde. Tiefes Mitgefühl erfüllte sein Herz. Er eilte zu ihm, kniete nieder, linderte seine Schmerzen mit reinem Öl und Wein und verband behutsam seine Wunden.", "samariter_helping_scene"),
    (5, "Die Herberge und die Nächstenliebe", "Er hob den geschwächten Mann vorsichtig auf sein eigenes Reittier und brachte ihn zu einer sicheren Herberge, wo er die ganze Nacht an seinem Bett wachte. Am nächsten Morgen gab er dem Wirt zwei Silbermünzen und sprach: 'Pflege ihn gut. Und was du mehr aufwendest, will ich dir bezahlen, wenn ich zurückkomme.'", "scene_inn_sunset"),
    (6, "Die zeitlose Lehre", "Jesus fragte: 'Wer von diesen dreien war nun dem der Nächste, der unter die Räuber gefallen war?' Der Gelehrte antwortete: 'Der, der Barmherzigkeit an ihm geübt hat.' Da sprach Jesus zu ihm: 'So gehe auch du hin – und handle ebenso.'", "samariter_helping_scene")
]

current_t = 3.0 # 3.0s gentle music intro lead-in
timeline = []

print("Measuring narration scene durations...")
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
    current_t = end_s + 1.2 # 1.2s breathing room between biblical chapters

speech_end_s = round(timeline[-1]["end_s"], 3)
total_dur = round(speech_end_s + 6.0, 3) # 6.0s warm music outro

print(f"Timeline: {len(timeline)} scenes, Speech ends at {speech_end_s}s, Total duration: {total_dur}s (~{total_dur/60:.2f} mins)")

timeline_path = os.path.join(audio_dir, "samariter_timeline.json")
with open(timeline_path, "w", encoding="utf-8") as f:
    json.dump({"total_duration": total_dur, "speech_end": speech_end_s, "scenes": timeline}, f, indent=2, ensure_ascii=False)

# Synthesize Cinematic Biblical Score (Warm Acoustic Picking, Soft Strings, Desert Ambient Winds)
print(f"Synthesizing Cinematic Acoustic Biblical Score ({total_dur}s at {sr} Hz)...")
total_samples = int(total_dur * sr)
t = np.linspace(0, total_dur, total_samples, endpoint=False)

# Chords: Am -> F -> C -> G (Classic contemplative cinematic progression)
chords = [
    [220.00, 261.63, 329.63, 440.00], # Am (A3, C4, E4, A4)
    [174.61, 220.00, 261.63, 349.23], # F  (F3, A3, C4, F4)
    [130.81, 164.81, 196.00, 261.63], # C  (C3, E3, G3, C4)
    [146.83, 196.00, 246.94, 293.66], # G  (D3, G3, B3, D4)
]

music_l = np.zeros(total_samples, dtype=np.float32)
music_r = np.zeros(total_samples, dtype=np.float32)

bar_dur = 4.0 # 4 seconds per chord
num_bars = int(np.ceil(total_dur / bar_dur))

for b in range(num_bars):
    s_idx = int(b * bar_dur * sr)
    e_idx = min(total_samples, int((b + 1) * bar_dur * sr))
    b_len = e_idx - s_idx
    if b_len <= 0:
        continue
    t_b = t[s_idx:e_idx] - (b * bar_dur)
    chord = chords[b % len(chords)]
    
    # 1. Warm Strings Pad (gentle swelling volume)
    pad = np.zeros(b_len, dtype=np.float32)
    for f in chord:
        pad += 0.035 * np.sin(2 * np.pi * f * t_b) + 0.015 * np.sin(2 * np.pi * (f * 1.003) * t_b)
    env_pad = np.sin(np.pi * (t_b / bar_dur)) ** 0.6
    music_l[s_idx:e_idx] += pad * env_pad
    music_r[s_idx:e_idx] += pad * env_pad * 0.95
    
    # 2. Gentle Acoustic Harp/Guitar Arpeggio (4 notes per bar)
    sub_step = bar_dur / 4.0
    for note_idx, note_f in enumerate(chord):
        n_start = int(note_idx * sub_step * sr)
        n_end = min(b_len, int((note_idx + 1.8) * sub_step * sr))
        n_len = n_end - n_start
        if n_len <= 0 or (s_idx + n_start) >= total_samples:
            continue
        t_note = np.linspace(0, n_len / sr, n_len, endpoint=False)
        # Pluck envelope
        decay = np.exp(-t_note * 5.0)
        pluck = (0.05 * np.sin(2 * np.pi * note_f * t_note) + 0.02 * np.sin(2 * np.pi * note_f * 2 * t_note)) * decay
        
        # Stereo panning of arpeggios
        pan_l = 0.7 if note_idx % 2 == 0 else 0.4
        pan_r = 0.4 if note_idx % 2 == 0 else 0.7
        music_l[s_idx + n_start:s_idx + n_end] += pluck * pan_l
        music_r[s_idx + n_start:s_idx + n_end] += pluck * pan_r

# Soft warm cello low drone
cello_f = 110.0 # A2
cello = 0.04 * np.sin(2 * np.pi * cello_f * t) + 0.02 * np.sin(2 * np.pi * (cello_f * 2) * t)
music_l += cello * 0.8
music_r += cello * 0.8

# Subtle desert ambient breeze (soft pink noise bandpass)
noise = (np.random.rand(total_samples) * 2 - 1).astype(np.float32)
# Low pass filter for soft breeze
breeze = np.convolve(noise[:100000], np.ones(50)/50, mode='same')
breeze_full = np.tile(breeze, int(np.ceil(total_samples / len(breeze))))[:total_samples] * 0.012
music_l += breeze_full
music_r += breeze_full

# Dynamic Volume Envelope: 0.8 during intro -> 0.16 during speech -> 0.9 during conclusion outro
vol_env = np.ones(total_samples, dtype=np.float32) * 0.16
intro_s = int(3.0 * sr)
vol_env[:intro_s] = np.linspace(0.85, 0.18, intro_s)

outro_start = int(speech_end_s * sr)
if outro_start < total_samples:
    outro_len = total_samples - outro_start
    vol_env[outro_start:] = np.linspace(0.18, 0.90, outro_len)
    fade_len = int(1.8 * sr)
    vol_env[-fade_len:] *= np.linspace(1.0, 0.0, fade_len)

music_l *= vol_env
music_r *= vol_env

# Normalization
max_val = max(np.max(np.abs(music_l)), np.max(np.abs(music_r)), 1e-4)
music_l = (music_l / max_val) * 0.45
music_r = (music_r / max_val) * 0.45

music_path = os.path.join(audio_dir, "samariter_music_bed.wav")
with wave.open(music_path, "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(sr)
    interleaved = np.empty((total_samples * 2,), dtype=np.int16)
    interleaved[0::2] = (np.clip(music_l, -1.0, 1.0) * 32767).astype(np.int16)
    interleaved[1::2] = (np.clip(music_r, -1.0, 1.0) * 32767).astype(np.int16)
    wf.writeframes(interleaved.tobytes())

print(f"Music bed saved: {music_path}")

# Mix Master Audio with FFmpeg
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

out_wav = os.path.join(audio_dir, "samariter_master_audio.wav")
out_mp3 = os.path.join(audio_dir, "samariter_master_audio.mp3")

mix_cmd = [
    ffmpeg, "-y",
    *inputs,
    "-filter_complex", ";".join(filter_parts),
    "-map", "[out]",
    "-ar", "44100",
    "-ac", "2",
    out_wav
]
subprocess.run(mix_cmd, check=True)

# Encode high quality MP3
subprocess.run([ffmpeg, "-y", "-i", out_wav, "-codec:a", "libmp3lame", "-b:a", "192k", out_mp3], check=True)
print(f"Samariter Master Audio Complete: {out_mp3} ({os.path.getsize(out_mp3)/(1024*1024):.2f} MB)")

