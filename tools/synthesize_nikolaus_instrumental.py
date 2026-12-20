# -*- coding: utf-8 -*-
"""
Pristine Acoustic German Folk Instrumental Generator
Song: 'Lasst uns froh und munter sein' (Traditional German Folk Song in G Major)
Pure Instrumental Karaoke:
- Clear Glockenspiel / Celesta chimes playing the authentic vocal melody
- Warm fingerpicked & strummed acoustic folk guitar (G, C, D7, Em)
- Warm Bavarian accordion pads
- Gentle Christmas sleigh bells & soft wooden kick
- Twilight church bells on intro and outro
- ZERO speech / ZERO robotic voices / 100% GEMA-free & Claim-Free
Output: storage/nikolaus/audio/nikolaus_instrumental_master.mp3
"""

import os
import sys
import wave
import subprocess
import numpy as np
import imageio_ffmpeg

sys.stdout.reconfigure(encoding='utf-8')
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

base_dir = r"storage\nikolaus"
audio_dir = os.path.join(base_dir, "audio")
os.makedirs(audio_dir, exist_ok=True)

sr = 44100
bpm = 104.0
beat_dur = 60.0 / bpm # ~0.5769s per beat
bar_dur = beat_dur * 2.0 # 2/4 meter -> ~1.1538s per bar

# Structure: 4 bars Intro + 4 * 10 bars (Verses 1-4) + 4 bars Outro = 48 bars
total_bars = 48
total_dur = total_bars * bar_dur + 3.0 # plus 3.0s ring-out decay
total_samples = int(total_dur * sr)
t_arr = np.linspace(0, total_dur, total_samples, endpoint=False)

print(f"Synthesizing Clean Instrumental Master ({total_dur:.1f}s at {sr} Hz, {bpm} BPM, 2/4 meter)...")

# --- 1. Sound Generators ---

# A. Glockenspiel / Celesta Melody Chimes
melody_left = np.zeros(total_samples, dtype=np.float32)
melody_right = np.zeros(total_samples, dtype=np.float32)

def add_chime(start_sec, freq, dur=1.2, amp=0.28, pan=0.0):
    idx = int(start_sec * sr)
    samps = int(dur * sr)
    if idx + samps > total_samples:
        samps = total_samples - idx
    if samps <= 0:
        return
    t = np.linspace(0, dur, samps, endpoint=False)
    
    # Pure bell harmonics with exponential decay
    h1 = np.sin(2 * np.pi * freq * t) * np.exp(-t * 2.8) * 1.0
    h2 = np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 4.5) * 0.45
    h3 = np.sin(2 * np.pi * freq * 3.0 * t) * np.exp(-t * 6.5) * 0.25
    h4 = np.sin(2 * np.pi * freq * 4.2 * t) * np.exp(-t * 9.0) * 0.15
    sig = (h1 + h2 + h3 + h4) * amp
    
    left_gain = 0.5 * (1.0 - pan)
    right_gain = 0.5 * (1.0 + pan)
    melody_left[idx:idx+samps] += sig * left_gain
    melody_right[idx:idx+samps] += sig * right_gain

# B. Acoustic Folk Guitar (Karplus-Strong Physical Modeling)
guitar_left = np.zeros(total_samples, dtype=np.float32)
guitar_right = np.zeros(total_samples, dtype=np.float32)

def pluck(start_sec, freq, dur=1.8, amp=0.24, pan=0.0):
    idx = int(start_sec * sr)
    samps = int(dur * sr)
    if idx + samps > total_samples:
        samps = total_samples - idx
    if samps <= 0:
        return
    L = max(2, int(sr / freq))
    buf = np.random.uniform(-1, 1, L)
    out = np.zeros(samps, dtype=np.float32)
    b_idx = 0
    prev = 0.0
    damp = 0.009 + (freq / 8000.0) # natural higher frequency damping
    for i in range(samps):
        val = 0.5 * (buf[b_idx] + prev) * (1.0 - damp)
        out[i] = val
        buf[b_idx] = val
        prev = val
        b_idx = (b_idx + 1) % L
    
    sig = out * amp
    left_gain = 0.5 * (1.0 - pan)
    right_gain = 0.5 * (1.0 + pan)
    guitar_left[idx:idx+samps] += sig * left_gain
    guitar_right[idx:idx+samps] += sig * right_gain

# C. Soft Accordion Pads (Warm German folk harmony)
accordion_left = np.zeros(total_samples, dtype=np.float32)
accordion_right = np.zeros(total_samples, dtype=np.float32)

def add_accordion_chord(start_sec, freqs, dur=1.1, amp=0.12):
    idx = int(start_sec * sr)
    samps = int(dur * sr)
    if idx + samps > total_samples:
        samps = total_samples - idx
    if samps <= 0:
        return
    t = np.linspace(0, dur, samps, endpoint=False)
    # Gentle attack and release envelope
    env = np.ones(samps, dtype=np.float32)
    att = min(int(0.08 * sr), samps // 4)
    rel = min(int(0.12 * sr), samps // 4)
    if att > 0:
        env[:att] = np.linspace(0, 1, att)
    if rel > 0:
        env[-rel:] = np.linspace(1, 0, rel)
    
    trem = 1.0 + 0.08 * np.sin(2 * np.pi * 4.6 * t)
    sig = np.zeros(samps, dtype=np.float32)
    for f in freqs:
        f_sig = (np.sin(2 * np.pi * f * t) * 1.0 +
                 np.sin(2 * np.pi * f * 2.0 * t) * 0.35 +
                 np.sin(2 * np.pi * f * 3.0 * t) * 0.15)
        sig += f_sig
    
    sig = sig * env * trem * (amp / len(freqs))
    accordion_left[idx:idx+samps] += sig * 0.48
    accordion_right[idx:idx+samps] += sig * 0.52

# D. Festive Percussion (Sleigh bells & soft kick)
perc_left = np.zeros(total_samples, dtype=np.float32)
perc_right = np.zeros(total_samples, dtype=np.float32)

def add_sleigh_bell(start_sec, amp=0.10):
    idx = int(start_sec * sr)
    dur = 0.25
    samps = int(dur * sr)
    if idx + samps > total_samples:
        samps = total_samples - idx
    if samps <= 0:
        return
    t = np.linspace(0, dur, samps, endpoint=False)
    decay = np.exp(-t * 22.0)
    # Cluster of metallic bell frequencies
    metallic = (np.sin(2 * np.pi * 2800 * t) * 0.3 +
                np.sin(2 * np.pi * 4200 * t) * 0.3 +
                np.sin(2 * np.pi * 6400 * t) * 0.25 +
                np.sin(2 * np.pi * 8800 * t) * 0.15)
    sig = metallic * decay * amp
    perc_left[idx:idx+samps] += sig * 0.6
    perc_right[idx:idx+samps] += sig * 0.4

def add_warm_kick(start_sec, amp=0.18):
    idx = int(start_sec * sr)
    dur = 0.20
    samps = int(dur * sr)
    if idx + samps > total_samples:
        samps = total_samples - idx
    if samps <= 0:
        return
    t = np.linspace(0, dur, samps, endpoint=False)
    freq = 65.0 * np.exp(-t * 25.0) + 40.0
    sig = np.sin(2 * np.pi * freq * t) * np.exp(-t * 16.0) * amp
    perc_left[idx:idx+samps] += sig * 0.5
    perc_right[idx:idx+samps] += sig * 0.5

# E. Twilight Church Bell
church_bell = np.zeros(total_samples, dtype=np.float32)
def add_church_bell(start_sec, freq=392.0, amp=0.22):
    idx = int(start_sec * sr)
    dur = 5.0
    samps = int(dur * sr)
    if idx + samps > total_samples:
        samps = total_samples - idx
    if samps <= 0:
        return
    t = np.linspace(0, dur, samps, endpoint=False)
    decay = np.exp(-t * 0.8)
    sig = (np.sin(2*np.pi*freq*t) * 1.0 +
           np.sin(2*np.pi*freq*0.5*t) * 0.6 +
           np.sin(2*np.pi*freq*1.2*t) * 0.4 +
           np.sin(2*np.pi*freq*2.0*t) * 0.3) * decay * amp
    church_bell[idx:idx+samps] += sig

# --- 2. Musical Note Frequencies (G Major) ---
D4 = 293.66
E4 = 329.63
Fsharp4 = 369.99
G4 = 392.00
A4 = 440.00
B4 = 493.88
C5 = 523.25
D5 = 587.33
E5 = 659.25

# Chord Voicings
chords = {
    'G':  [196.00, 293.66, 392.00, 493.88],       # G3, D4, G4, B4
    'C':  [261.63, 329.63, 392.00, 523.25],       # C4, E4, G4, C5
    'D7': [146.83, 293.66, 369.99, 440.00, 523.25], # D3, D4, F#4, A4, C5
    'Em': [164.81, 246.94, 329.63, 392.00],       # E3, B3, E4, G4
}

# Traditional Melody Pattern of 1 Verse (10 bars = 20 beats)
# (beat_offset, note_freq, note_duration_in_beats)
verse_melody = [
    # Bar 1: "Lasst uns froh und"
    (0.0, G4, 0.48), (0.5, G4, 0.48), (1.0, A4, 0.48), (1.5, A4, 0.48),
    # Bar 2: "mun-ter sein"
    (2.0, B4, 0.48), (2.5, A4, 0.48), (3.0, G4, 0.95),
    # Bar 3: "und uns ganz von"
    (4.0, B4, 0.48), (4.5, B4, 0.48), (5.0, C5, 0.48), (5.5, C5, 0.48),
    # Bar 4: "Her-zen freun!"
    (6.0, D5, 0.48), (6.5, C5, 0.48), (7.0, B4, 0.95),
    # Bar 5: "Lus-tig, lus-tig,"
    (8.0, D5, 0.48), (8.5, D5, 0.48), (9.0, C5, 0.48), (9.5, A4, 0.48),
    # Bar 6: "tra-le-ra-le-ra!"
    (10.0, B4, 0.48), (10.5, B4, 0.48), (11.0, A4, 0.95),
    # Bar 7: "Bald ist Nik'-laus-"
    (12.0, G4, 0.48), (12.5, G4, 0.48), (13.0, A4, 0.48), (13.5, A4, 0.48),
    # Bar 8: "abend da,"
    (14.0, B4, 0.48), (14.5, A4, 0.48), (15.0, G4, 0.95),
    # Bar 9: "bald ist Nik'-laus-"
    (16.0, D4, 0.48), (16.5, D4, 0.48), (17.0, G4, 0.48), (17.5, B4, 0.48),
    # Bar 10: "abend da!"
    (18.0, A4, 0.95), (19.0, G4, 0.95)
]

# Harmony Chords for 10 bars (2 beats per bar)
verse_chords = [
    (0, 'G'), (1, 'G'), (2, 'G'), (3, 'G'),
    (4, 'D7'), (5, 'G'), (6, 'D7'), (7, 'G'),
    (8, 'C'), (9, 'G')
]

# --- 3. Sequence Composition ---

# Church bell on opening
add_church_bell(0.4, 392.0, 0.24)
add_church_bell(2.2, 293.66, 0.20)

# Intro (4 bars = 8 beats, 0s to 4.6s)
for bar in range(4):
    b_time = bar * bar_dur
    c_name = 'G' if bar < 3 else 'D7'
    add_accordion_chord(b_time, chords[c_name], dur=bar_dur * 0.95, amp=0.10)
    # Gentle guitar arpeggios
    for i, f in enumerate(chords[c_name]):
        pluck(b_time + i * (beat_dur / 2.0), f, dur=1.4, amp=0.18, pan=-0.25 if i%2==0 else 0.25)
    # Sleigh bells start in bar 3 & 4
    if bar >= 2:
        add_sleigh_bell(b_time + beat_dur, amp=0.08)

# Verses 1 to 4
verse_start_bars = [4, 14, 24, 34]

for v_idx, start_bar in enumerate(verse_start_bars):
    v_time = start_bar * bar_dur
    
    # 1. Glockenspiel Melody
    for b_off, note_f, n_dur in verse_melody:
        note_time = v_time + b_off * beat_dur
        add_chime(note_time, note_f, dur=n_dur * beat_dur * 2.2, amp=0.26, pan=0.0)
    
    # 2. Chords (Guitar & Accordion)
    for bar_rel, c_name in verse_chords:
        bar_abs = start_bar + bar_rel
        bar_time = bar_abs * bar_dur
        
        # Accordion pad
        add_accordion_chord(bar_time, chords[c_name], dur=bar_dur * 0.95, amp=0.12)
        
        # Guitar fingerpicking
        c_notes = chords[c_name]
        # Root bass on beat 1
        pluck(bar_time, c_notes[0], dur=1.5, amp=0.22, pan=-0.3)
        # Treble strings on beat 1.5
        pluck(bar_time + beat_dur * 0.5, c_notes[2], dur=1.2, amp=0.16, pan=0.25)
        # Inner string on beat 2
        pluck(bar_time + beat_dur * 1.0, c_notes[1], dur=1.2, amp=0.18, pan=-0.15)
        # Higher string on beat 2.5
        pluck(bar_time + beat_dur * 1.5, c_notes[-1], dur=1.2, amp=0.16, pan=0.3)
        
        # Percussion (Kick on beat 1, sleigh bells on beat 2)
        add_warm_kick(bar_time, amp=0.15)
        add_sleigh_bell(bar_time + beat_dur, amp=0.11)

# Outro (Bars 44 to 47)
outro_bar = 44
for b in range(4):
    b_time = (outro_bar + b) * bar_dur
    c_name = 'G' if b != 2 else 'C'
    add_accordion_chord(b_time, chords[c_name], dur=bar_dur * 0.95, amp=0.10)
    for i, f in enumerate(chords[c_name]):
        pluck(b_time + i * (beat_dur / 2.0), f, dur=1.6, amp=0.18, pan=-0.2 if i%2==0 else 0.2)
    add_sleigh_bell(b_time + beat_dur, amp=0.08)

# Final Resolving G Chord & Bell
final_time = 47 * bar_dur
for f in [196.00, 293.66, 392.00, 493.88, 587.33]:
    pluck(final_time, f, dur=4.0, amp=0.22, pan=0.0)
add_church_bell(final_time + 0.2, 392.0, 0.25)

# --- 4. Stereo Mix & Normalization ---
print("Mixing audio channels & applying studio mastering...")
mix_left = (melody_left * 1.1 + guitar_left * 0.95 + accordion_left * 0.75 + perc_left * 0.70 + church_bell * 0.50)
mix_right = (melody_right * 1.1 + guitar_right * 0.95 + accordion_right * 0.75 + perc_right * 0.70 + church_bell * 0.50)

# Soft limiter / Normalization to -1 dBFS
peak = max(np.max(np.abs(mix_left)), np.max(np.abs(mix_right)))
if peak > 0:
    target_peak = 0.89 # -1 dBFS
    gain = target_peak / peak
    mix_left *= gain
    mix_right *= gain

stereo_int16 = np.zeros((total_samples, 2), dtype=np.int16)
stereo_int16[:, 0] = (np.clip(mix_left, -1.0, 1.0) * 32767).astype(np.int16)
stereo_int16[:, 1] = (np.clip(mix_right, -1.0, 1.0) * 32767).astype(np.int16)

temp_wav = os.path.join(audio_dir, "temp_instrumental.wav")
with wave.open(temp_wav, 'wb') as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(sr)
    wf.writeframes(stereo_int16.tobytes())

out_mp3 = os.path.join(audio_dir, "nikolaus_instrumental_master.mp3")

# Convert to high-grade MP3 via FFmpeg
cmd = [
    ffmpeg, "-y",
    "-i", temp_wav,
    "-b:a", "256k",
    out_mp3
]
subprocess.run(cmd, check=True)

if os.path.exists(temp_wav):
    os.remove(temp_wav)

actual_dur = round(total_samples / sr, 2)
print(f"Pristine Instrumental Complete: {out_mp3} ({actual_dur}s, Size: {os.path.getsize(out_mp3)/1024:.1f} KB)")
