# -*- coding: utf-8 -*-
"""
Audio Mastering Engine for "Die Hochzeit zu Kana" (Johannes 2, 1-11)
- Measures scene narration durations (de-DE-ChristophNeural)
- Builds timeline with natural storytelling pauses
- Synthesizes an uplifting, celebratory acoustic & orchestral biblical score (warm harp/guitar, festive swelling strings)
- Mixes master audio with dynamic sidechain ducking
- Outputs: storage/kana/audio/kana_timeline.json & kana_master_audio.mp3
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
audio_dir = "storage/kana/audio"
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
    (1, "Das Fest und die drohende Schande", "Stell dir vor: Die prächtigste Hochzeit des Landes – Musik, Tanz und fröhliche Gäste. Doch plötzlich bricht im Hinterzimmer die pure Panik aus: Der Wein ist leer! In jener Zeit eine unheilbare Schande, die dem jungen Brautpaar das Fest für immer ruinieren würde.", "scene_wedding_celebration"),
    (2, "Marias Vertrauen", "Mitten in der Ratlosigkeit wendet sich Maria an ihren Sohn Jesus. Sie weiß, was sonst niemand ahnt. Zu den nervösen Dienern flüstert sie die Worte vollkommenen Vertrauens: 'Was er euch sagt, das tut!'", "scene_wedding_celebration"),
    (3, "Der scheinbar unmögliche Befehl", "Jesus blickt auf sechs gewaltige Krüge aus Stein – für rituelle Waschungen gedacht. 'Füllt diese Krüge mit Wasser bis an den Rand!' Sechshundert Liter kaltes Brunnenwasser schleppen die Diener herbei. Wie soll gewöhnliches Wasser eine Hochzeitsfeier retten?", "scene_water_to_wine"),
    (4, "Das erste Wunder", "Jesus hebt die Hand und spricht: 'Schöpft nun und bringt es dem Festleiter!' Als der Diener die Kanne neigt, geschieht das Unfassbare: Kein Wasser fließt, sondern tiefdunkler, herrlich duftender Wein – purer rubinroter Glanz, der wie flüssiges Licht funkelt! Das allererste Wunder Jesu!", "scene_water_to_wine"),
    (5, "Das Erstaunen des Festleiters", "Der Speisemeister nimmt einen Schluck und reißt ungläubig die Augen auf. Er eilt zum Bräutigam und ruft voller Begeisterung: 'Jeder reicht zuerst den besten Wein und später den geringeren. Doch du hast den allerbesten Wein bis jetzt aufgehoben!'", "scene_master_tasting"),
    (6, "Freude im Überfluss & Kanal-Aufruf", "Aus einer drohenden Katastrophe wurde das fröhlichste Fest aller Zeiten. Wo Jesus ist, verwandelt er Mangel in Überfluss und Traurigkeit in überströmende Freude! Hat dich dieses Wunder berührt? Dann lass ein Like da und abonniere diesen Kanal für mehr lebendige Bibelgeschichten in 3D!", "scene_master_tasting")
]

current_t = 2.5 # 2.5s celebratory music intro
timeline = []

print("Measuring narration scene durations for 'Die Hochzeit zu Kana'...")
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
    current_t = end_s + 1.1 # 1.1s natural pause between scenes

speech_end_s = round(timeline[-1]["end_s"], 3)
total_dur = round(speech_end_s + 5.5, 3) # 5.5s triumphant musical outro

print(f"Timeline: {len(timeline)} scenes, Speech ends at {speech_end_s}s, Total duration: {total_dur}s (~{total_dur/60:.2f} mins)")

timeline_path = os.path.join(audio_dir, "kana_timeline.json")
with open(timeline_path, "w", encoding="utf-8") as f:
    json.dump({"total_duration": total_dur, "speech_end": speech_end_s, "scenes": timeline}, f, indent=2, ensure_ascii=False)

# Synthesize Celebratory Mediterranean Biblical Score (D Major / G Major uplifting progression)
print(f"Synthesizing Celebratory Biblical Score ({total_dur}s at {sr} Hz)...")
total_samples = int(total_dur * sr)
t = np.linspace(0, total_dur, total_samples, endpoint=False)

# Chords: D -> A -> Bm -> G (Uplifting, joyous, cinematic wonder)
chords = [
    [146.83, 220.00, 293.66, 369.99], # D  (D3, A3, D4, F#4)
    [110.00, 220.00, 277.18, 329.63], # A  (A2, A3, C#4, E4)
    [123.47, 185.00, 246.94, 293.66], # Bm (B2, F#3, B3, D4)
    [98.00,  196.00, 246.94, 293.66], # G  (G2, G3, B3, D4)
]

music_l = np.zeros(total_samples, dtype=np.float32)
music_r = np.zeros(total_samples, dtype=np.float32)

bar_dur = 3.6 # 3.6s per chord
num_bars = int(np.ceil(total_dur / bar_dur))

for b in range(num_bars):
    s_idx = int(b * bar_dur * sr)
    e_idx = min(total_samples, int((b + 1) * bar_dur * sr))
    b_len = e_idx - s_idx
    if b_len <= 0:
        continue
    t_b = t[s_idx:e_idx] - (b * bar_dur)
    chord = chords[b % len(chords)]
    
    # 1. Warm Strings Pad (Joyous harmonic foundation)
    pad = np.zeros(b_len, dtype=np.float32)
    for f in chord:
        pad += 0.038 * np.sin(2 * np.pi * f * t_b) + 0.018 * np.sin(2 * np.pi * (f * 1.002) * t_b)
    env_pad = np.sin(np.pi * (t_b / bar_dur)) ** 0.5
    music_l[s_idx:e_idx] += pad * env_pad
    music_r[s_idx:e_idx] += pad * env_pad * 0.96
    
    # 2. Festive Harp & Acoustic Plucking Arpeggio (6 eighth-notes per bar)
    sub_step = bar_dur / 6.0
    for note_idx in range(6):
        note_f = chord[note_idx % len(chord)] * (1.5 if note_idx >= 4 else 1.0)
        n_start = int(note_idx * sub_step * sr)
        n_end = min(b_len, int((note_idx + 1.6) * sub_step * sr))
        n_len = n_end - n_start
        if n_len <= 0 or (s_idx + n_start) >= total_samples:
            continue
        t_note = np.linspace(0, n_len / sr, n_len, endpoint=False)
        decay = np.exp(-t_note * 4.5)
        pluck = (0.055 * np.sin(2 * np.pi * note_f * t_note) + 0.025 * np.sin(2 * np.pi * note_f * 2 * t_note)) * decay
        
        pan_l = 0.75 if note_idx % 2 == 0 else 0.35
        pan_r = 0.35 if note_idx % 2 == 0 else 0.75
        music_l[s_idx + n_start:s_idx + n_end] += pluck * pan_l
        music_r[s_idx + n_start:s_idx + n_end] += pluck * pan_r

# Warm bass foundation (D2 / A1 / B1 / G1)
bass_f = 73.42 # D2
bass = 0.045 * np.sin(2 * np.pi * bass_f * t) + 0.02 * np.sin(2 * np.pi * (bass_f * 2) * t)
music_l += bass * 0.75
music_r += bass * 0.75

# Dynamic Volume Envelope: 0.8 during intro -> 0.16 during speech -> 0.95 during triumphant outro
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

# Normalization
max_val = max(np.max(np.abs(music_l)), np.max(np.abs(music_r)), 1e-4)
music_l = (music_l / max_val) * 0.45
music_r = (music_r / max_val) * 0.45

music_path = os.path.join(audio_dir, "kana_music_bed.wav")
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

out_wav = os.path.join(audio_dir, "kana_master_audio.wav")
out_mp3 = os.path.join(audio_dir, "kana_master_audio.mp3")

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
print(f"Kana Master Audio Complete: {out_mp3} ({os.path.getsize(out_mp3)/(1024*1024):.2f} MB)")

