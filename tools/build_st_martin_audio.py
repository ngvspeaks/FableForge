# -*- coding: utf-8 -*-
import os
import sys
import wave
import numpy as np
import subprocess
import imageio_ffmpeg

sys.stdout.reconfigure(encoding='utf-8')
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

audio_dir = r"storage/st_martin/audio"
sr = 44100
total_dur = 73.0
total_samples = int(total_dur * sr)

print(f"Synthesizing St. Martin audio track ({total_dur}s)...")

# 1. Synthesize Martinsfeuer (crackling bonfire)
# Low frequency warm roar + intermittent random micro-bursts (pops/crackles)
t = np.linspace(0, total_dur, total_samples, endpoint=False)
# Warm low roar
noise = np.random.normal(0, 1, total_samples)
# Filter with moving average for rumble
rumble = np.convolve(noise, np.ones(80)/80, mode='same') * 0.08

# Crackles & pops
crackles = np.zeros(total_samples, dtype=np.float32)
np.random.seed(42)
num_pops = int(total_dur * 18) # ~18 pops per second
pop_locs = np.random.randint(0, total_samples - 2000, num_pops)
for loc in pop_locs:
    pop_len = np.random.randint(200, 1200)
    decay = np.exp(-np.linspace(0, 8, pop_len))
    pop_amp = np.random.uniform(0.04, 0.25)
    crackles[loc:loc+pop_len] += np.random.normal(0, 1, pop_len) * decay * pop_amp

bonfire = (rumble + crackles) * 0.45

# 2. Synthesize Church Bell (Distant twilight Abendglocke)
bell = np.zeros(total_samples, dtype=np.float32)
def add_bell(start_sec, freq=440.0, amp=0.15):
    idx = int(start_sec * sr)
    dur_s = 4.0
    samps = int(dur_s * sr)
    if idx + samps > total_samples:
        samps = total_samples - idx
    tb = np.linspace(0, dur_s, samps, endpoint=False)
    # Bell harmonics
    decay = np.exp(-tb * 1.2)
    sig = (np.sin(2*np.pi*freq*tb) * 1.0 +
           np.sin(2*np.pi*freq*1.5*tb) * 0.6 +
           np.sin(2*np.pi*freq*2.0*tb) * 0.4 +
           np.sin(2*np.pi*freq*2.76*tb) * 0.3) * decay * amp
    bell[idx:idx+samps] += sig

add_bell(0.5, 330.0, 0.12)
add_bell(2.5, 330.0, 0.10)
add_bell(70.0, 330.0, 0.12)

# 3. Synthesize Glockenspiel / Music Box Melody
# "Ich geh mit meiner Laterne" standard notes:
# F F G G A A G | F F G G A | ...
# Let's synthesize warm glockenspiel chimes during key moments
glock = np.zeros(total_samples, dtype=np.float32)
def add_chime(t_sec, note_freq, dur=0.8, amp=0.08):
    idx = int(t_sec * sr)
    samps = int(dur * sr)
    if idx + samps > total_samples:
        samps = total_samples - idx
    tc = np.linspace(0, dur, samps, endpoint=False)
    decay = np.exp(-tc * 4.0)
    sig = (np.sin(2*np.pi*note_freq*tc) + 0.3*np.sin(2*np.pi*note_freq*2*tc)) * decay * amp
    glock[idx:idx+samps] += sig

# Acoustic notes (C major scale: C4=261.6, D4=293.7, E4=329.6, F4=349.2, G4=392.0, A4=440.0, B4=493.9, C5=523.3)
notes_f = {
    'C': 261.63, 'D': 293.66, 'E': 329.63, 'F': 349.23,
    'G': 392.00, 'A': 440.00, 'B': 493.88, 'C5': 523.25, 'D5': 587.33, 'E5': 659.25
}

# Add gentle intro chime arpeggio
for i, n in enumerate(['F', 'A', 'C5', 'A', 'F', 'C5']):
    add_chime(1.0 + i*0.25, notes_f[n]*1.5, 0.9, 0.06)

# Add cheerful chimes under "Rabimmel rabammel rabum"
for start_t in [22.5, 34.8, 66.5]:
    # Triplet chime
    add_chime(start_t, notes_f['F']*2, 0.4, 0.08)
    add_chime(start_t + 0.25, notes_f['A']*2, 0.4, 0.08)
    add_chime(start_t + 0.50, notes_f['C5']*2, 0.7, 0.10)

# Outro resolving chime
for i, n in enumerate(['C5', 'A', 'F']):
    add_chime(70.2 + i*0.4, notes_f[n]*1.5, 1.2, 0.07)

# Combine instrumental bed (stereo)
instr_left = bonfire + bell*0.8 + glock*0.9
instr_right = bonfire + bell*0.6 + glock*1.0

# Normalize instrumental bed
max_inst = max(np.max(np.abs(instr_left)), np.max(np.abs(instr_right)), 1e-5)
instr_left = (instr_left / max_inst) * 0.35
instr_right = (instr_right / max_inst) * 0.35

instr_bed = np.stack([instr_left, instr_right], axis=1)
raw_bed_path = os.path.join(audio_dir, "instr_bed.wav")

with wave.open(raw_bed_path, 'wb') as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(sr)
    wf.writeframes((instr_bed * 32767).astype(np.int16).tobytes())

print(f"Instrumental bed created: {raw_bed_path}")

# 4. Now lay down vocals with FFmpeg amix / adelay
vocals_timeline = [
    ("katja_intro.mp3", 1.8),
    ("katja_v1.mp3", 11.2),
    ("kids_refrain1.mp3", 19.8),
    ("katja_v2.mp3", 25.2),
    ("kids_refrain2.mp3", 33.6),
    ("katja_v3.mp3", 37.0),
    ("katja_v4.mp3", 48.2),
    ("kids_outro.mp3", 62.2),
]

filter_complex = []
inputs = ["-i", raw_bed_path]

for idx, (v_file, start_sec) in enumerate(vocals_timeline):
    v_path = os.path.join(audio_dir, v_file)
    inputs.extend(["-i", v_path])
    delay_ms = int(start_sec * 1000)
    filter_complex.append(f"[{idx+1}:a]adelay={delay_ms}|{delay_ms},volume=1.4[v{idx}];")

all_v_tags = "".join(f"[v{i}]" for i in range(len(vocals_timeline)))
num_inputs = len(vocals_timeline) + 1
filter_complex.append(f"[0:a]{all_v_tags}amix=inputs={num_inputs}:duration=first:dropout_transition=2,volume=1.2[out]")

master_wav = os.path.join(audio_dir, "st_martin_master.wav")
master_mp3 = os.path.join(audio_dir, "st_martin_master.mp3")

cmd = [
    ffmpeg, "-y",
    *inputs,
    "-filter_complex", "".join(filter_complex),
    "-map", "[out]",
    "-t", str(total_dur),
    "-ar", "44100",
    "-ac", "2",
    master_wav
]

print("Mixing master audio track with FFmpeg...")
res = subprocess.run(cmd, capture_output=True, text=True)
if res.returncode != 0:
    print("FFmpeg error:", res.stderr)
    sys.exit(1)

# Convert to MP3
subprocess.run([ffmpeg, "-y", "-i", master_wav, "-b:a", "192k", master_mp3], check=True)
print(f"Master St. Martin audio complete: {master_mp3} ({os.path.getsize(master_mp3)} bytes)")

