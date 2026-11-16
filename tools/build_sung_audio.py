# -*- coding: utf-8 -*-
import os
import sys
import wave
import numpy as np
import subprocess
import imageio_ffmpeg

sys.stdout.reconfigure(encoding='utf-8')
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

song_in = "storage/st_martin/audio/candidates/europa_laterne_track.mp3"
master_out = "storage/st_martin/audio/st_martin_sung_master.mp3"

# 1. Inspect song duration
res = subprocess.run([ffmpeg, "-i", song_in], stderr=subprocess.PIPE, text=True)
dur = 55.5
for l in res.stderr.splitlines():
    if "Duration:" in l:
        parts = l.split("Duration:")[1].split(",")[0].strip().split(":")
        dur = float(parts[0])*3600 + float(parts[1])*60 + float(parts[2])
        break

total_dur = dur + 2.5 # 2.5s intro with church bells & Martinsfeuer
sr = 44100
total_samples = int(total_dur * sr)

print(f"Creating sung master track ({total_dur:.1f}s)...")

# Synthesize crackling bonfire background & distant twilight church bell
noise = np.random.normal(0, 1, total_samples)
rumble = np.convolve(noise, np.ones(60)/60, mode='same') * 0.05
crackles = np.zeros(total_samples, dtype=np.float32)
np.random.seed(42)
num_pops = int(total_dur * 12)
for loc in np.random.randint(0, total_samples - 1500, num_pops):
    pop_len = np.random.randint(150, 800)
    decay = np.exp(-np.linspace(0, 6, pop_len))
    crackles[loc:loc+pop_len] += np.random.normal(0, 1, pop_len) * decay * 0.12

bonfire = (rumble + crackles) * 0.25

# Church bell intro
bell = np.zeros(total_samples, dtype=np.float32)
def add_bell(start_sec, freq=330.0, amp=0.10):
    idx = int(start_sec * sr)
    dur_s = 3.5
    samps = int(dur_s * sr)
    if idx + samps > total_samples:
        samps = total_samples - idx
    tb = np.linspace(0, dur_s, samps, endpoint=False)
    decay = np.exp(-tb * 1.4)
    sig = (np.sin(2*np.pi*freq*tb) * 1.0 +
           np.sin(2*np.pi*freq*1.5*tb) * 0.5 +
           np.sin(2*np.pi*freq*2.0*tb) * 0.3) * decay * amp
    bell[idx:idx+samps] += sig

add_bell(0.3, 330.0, 0.12)
add_bell(1.8, 330.0, 0.09)

# Atmosphere bed
atmos = (bonfire + bell)
atmos_wav = "storage/st_martin/audio/candidates/sung_atmos.wav"
with wave.open(atmos_wav, 'wb') as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(sr)
    stereo = np.stack([atmos, atmos], axis=1)
    wf.writeframes((stereo * 32767).astype(np.int16).tobytes())

# Mix with FFmpeg: song starts at 2.2s with slight fade-in
song_delay_ms = 2200
cmd = [
    ffmpeg, "-y",
    "-i", atmos_wav,
    "-i", song_in,
    "-filter_complex",
    f"[1:a]adelay={song_delay_ms}|{song_delay_ms},volume=1.35[song];"
    f"[0:a][song]amix=inputs=2:duration=first:dropout_transition=2,volume=1.2[out]",
    "-map", "[out]",
    "-t", f"{total_dur:.2f}",
    "-b:a", "192k",
    master_out
]

subprocess.run(cmd, check=True)
print(f"Sung master audio created: {master_out} ({os.path.getsize(master_out)} bytes)")

