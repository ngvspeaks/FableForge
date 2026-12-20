# -*- coding: utf-8 -*-
"""
100% Original, Claim-Free German Sankt Nikolaus Musical Band & Choir Production
Song: 'Lasst uns froh und munter sein' (Traditional German Folk Anthem)
Synthesizes:
1. Acoustic folk guitar strumming & fingerpicking (G - C - D - Em progression)
2. German Bavarian accordion chords & melodic ornaments
3. Glockenspiel / Celesta chimes playing the authentic folk melody
4. Festive Christmas percussion (sleigh bells, handclaps, tambourine, warm kick)
5. Twilight church bells & crackling fireplace warmth
6. 4-part German children's choir (Florian, Seraphina, Amala, Katja)
Produces: storage/nikolaus/audio/nikolaus_sung_master.mp3 (approx 80-85s)
"""

import os
import sys
import subprocess
import numpy as np
import imageio_ffmpeg

sys.stdout.reconfigure(encoding='utf-8')
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

base_dir = r"storage\nikolaus"
audio_dir = os.path.join(base_dir, "audio")
stems_dir = os.path.join(audio_dir, "vocal_stems")
os.makedirs(audio_dir, exist_ok=True)

sr = 44100
bpm = 114.0
beat_dur = 60.0 / bpm # ~0.5263s
bar_dur = beat_dur * 4.0 # ~2.105s

# 40 bars total: 4 intro + 4*8 (4 verses + refrains) + 4 outro = ~84.2s
total_bars = 40
total_dur = round(total_bars * bar_dur, 2)
total_samples = int(total_dur * sr)
t_global = np.linspace(0, total_dur, total_samples, endpoint=False)

print(f"Synthesizing Nikolaus Folk Band & Choir ({total_dur}s at {sr} Hz, {bpm} BPM)...")

# --- 1. Twilight Church Bells & Warm Fireplace ---
# Fireplace / snowy wind crackle
noise = np.random.normal(0, 1, total_samples)
rumble = np.convolve(noise, np.ones(90)/90, mode='same') * 0.05
crackles = np.zeros(total_samples, dtype=np.float32)
np.random.seed(42)
num_pops = int(total_dur * 25)
pop_locs = np.random.randint(0, total_samples - 2500, num_pops)
for loc in pop_locs:
    plen = np.random.randint(150, 1000)
    decay = np.exp(-np.linspace(0, 8, plen))
    crackles[loc:loc+plen] += np.random.normal(0, 1, plen) * decay * np.random.uniform(0.04, 0.20)

ambience = (rumble + crackles) * 0.35

# Church Bells
bell = np.zeros(total_samples, dtype=np.float32)
def add_bell(start_sec, freq=392.0, amp=0.18):
    idx = int(start_sec * sr)
    dur_s = 5.0
    samps = int(dur_s * sr)
    if idx + samps > total_samples:
        samps = total_samples - idx
    tb = np.linspace(0, dur_s, samps, endpoint=False)
    decay = np.exp(-tb * 0.85)
    sig = (np.sin(2*np.pi*freq*tb) * 1.0 +
           np.sin(2*np.pi*freq*0.5*tb) * 0.6 +
           np.sin(2*np.pi*freq*1.2*tb) * 0.5 +
           np.sin(2*np.pi*freq*1.5*tb) * 0.4 +
           np.sin(2*np.pi*freq*2.0*tb) * 0.3) * decay * amp
    bell[idx:idx+samps] += sig

add_bell(0.5, 392.0, 0.16) # G4
add_bell(2.6, 293.7, 0.14) # D4
add_bell(total_dur - 6.0, 392.0, 0.18) # Resolving bell

# --- 2. Acoustic Folk Guitar Strumming ---
guitar_left = np.zeros(total_samples, dtype=np.float32)
guitar_right = np.zeros(total_samples, dtype=np.float32)

chord_dict = {
    'G':  [196.00, 246.94, 293.66, 392.00, 493.88], # G3, B3, D4, G4, B4
    'D':  [146.83, 220.00, 293.66, 369.99, 440.00], # D3, A3, D4, F#4, A4
    'C':  [130.81, 196.00, 261.63, 329.63, 392.00], # C3, G3, C4, E4, G4
    'Em': [164.81, 246.94, 329.63, 392.00, 493.88], # E3, B3, E4, G4, B4
    'D7': [146.83, 220.00, 261.63, 369.99, 440.00], # D3, A3, C4, F#4, A4
}

def pluck_string(freq, dur, damp=0.015):
    L = max(2, int(sr / freq))
    buf = np.random.uniform(-1, 1, L)
    samps = int(dur * sr)
    out = np.zeros(samps, dtype=np.float32)
    b_idx = 0
    prev = 0.0
    for i in range(samps):
        val = 0.5 * (buf[b_idx] + prev) * (1.0 - damp)
        out[i] = val
        buf[b_idx] = val
        prev = val
        b_idx = (b_idx + 1) % L
    return out

def strum_chord(ch_name, start_sec, dur, amp=0.22, reverse=False):
    notes = chord_dict.get(ch_name, chord_dict['G'])
    if reverse:
        notes = list(reversed(notes))
    s_idx = int(start_sec * sr)
    for i, freq in enumerate(notes):
        offset = int(i * 0.018 * sr)
        actual_start = s_idx + offset
        if actual_start >= total_samples:
            break
        sig = pluck_string(freq, dur, damp=0.012) * amp
        actual_len = min(len(sig), total_samples - actual_start)
        pan = (i / float(len(notes))) # 0.0 to 1.0 stereo spread
        guitar_left[actual_start:actual_start+actual_len] += sig[:actual_len] * (1.0 - pan * 0.5)
        guitar_right[actual_start:actual_start+actual_len] += sig[:actual_len] * (0.5 + pan * 0.5)

# Strumming pattern across 40 bars
# 4 bars intro (G - C - G - D)
# Verse 1: G - G - D - G - C - G - D - G (8 bars)
# Refrain 1: G - C - D - G - C - G - D - G (8 bars)
# Verse 2 + Refrain 2 (8 bars)
# Verse 3 + Refrain 3 (8 bars)
# Verse 4 + Refrain 4 (8 bars)
# Outro: C - G - D - G (4 bars)
song_chords = (
    ['G', 'C', 'G', 'D'] + # Intro 4 bars
    ['G', 'G', 'D', 'G', 'C', 'G', 'D', 'G'] + # Verse 1 (4 bars) + Refrain 1 (4 bars)
    ['G', 'G', 'D', 'G', 'C', 'G', 'D', 'G'] + # Verse 2 (4 bars) + Refrain 2 (4 bars)
    ['G', 'G', 'D', 'G', 'C', 'G', 'D', 'G'] + # Verse 3 (4 bars) + Refrain 3 (4 bars)
    ['G', 'G', 'D', 'G', 'C', 'G', 'D', 'G'] + # Verse 4 (4 bars) + Refrain 4 (4 bars)
    ['C', 'G', 'D7', 'G'] # Outro 4 bars
)

for b_idx, ch in enumerate(song_chords):
    b_time = b_idx * bar_dur
    # Strum on beat 1 and beat 3 (down-up folk pattern)
    strum_chord(ch, b_time, bar_dur * 0.8, amp=0.20, reverse=False)
    strum_chord(ch, b_time + beat_dur, beat_dur * 0.9, amp=0.14, reverse=True)
    strum_chord(ch, b_time + beat_dur * 2, bar_dur * 0.6, amp=0.18, reverse=False)
    strum_chord(ch, b_time + beat_dur * 3, beat_dur * 0.9, amp=0.14, reverse=True)

# --- 3. German Accordion Folk Chords ---
accordion = np.zeros(total_samples, dtype=np.float32)
def add_accordion_chord(ch_name, start_sec, dur, amp=0.10):
    notes = chord_dict.get(ch_name, chord_dict['G'])
    s_idx = int(start_sec * sr)
    samps = int(dur * sr)
    if s_idx + samps > total_samples:
        samps = total_samples - s_idx
    ta = np.linspace(0, dur, samps, endpoint=False)
    # Reed harmonic profile: square-ish rich harmonics with slight vibrato
    env = np.sin(np.pi * np.linspace(0, 1, samps)) ** 0.5
    sig = np.zeros(samps, dtype=np.float32)
    for freq in notes[:3]:
        vib = 1.0 + 0.004 * np.sin(2 * np.pi * 5.5 * ta)
        phase = 2 * np.pi * freq * vib * ta
        sig += (np.sin(phase) + 0.4 * np.sin(2*phase) + 0.25 * np.sin(3*phase))
    accordion[s_idx:s_idx+samps] += sig * env * amp

for b_idx, ch in enumerate(song_chords):
    if b_idx >= 2: # Join in bar 3
        add_accordion_chord(ch, b_idx * bar_dur, bar_dur * 0.95, amp=0.08)

# --- 4. Glockenspiel & Celesta Folk Melody ---
glock = np.zeros(total_samples, dtype=np.float32)
def add_glock_note(pitch_hz, start_sec, dur=1.2, amp=0.14):
    idx = int(start_sec * sr)
    samps = int(dur * sr)
    if idx + samps > total_samples:
        samps = total_samples - idx
    tg = np.linspace(0, dur, samps, endpoint=False)
    decay = np.exp(-tg * 4.2)
    sig = (np.sin(2*np.pi*pitch_hz*tg) +
           0.35 * np.sin(2*np.pi*pitch_hz*2.0*tg) +
           0.15 * np.sin(2*np.pi*pitch_hz*3.0*tg)) * decay * amp
    glock[idx:idx+samps] += sig

# Authentic Melody Notes: 'Lasst uns froh und munter sein'
# Strophe: G4 G4 A4 B4 | G4 G4 A4 B4 | C5 C5 B4 A4 | G4 G4 D4 -
# Refrain: D5 D5 D5 C5 B4 A4 | B4 B4 B4 A4 G4 - | G4 G4 A4 B4 | A4 - G4 -
melody_pitches = {
    'D4': 293.66, 'E4': 329.63, 'F4': 349.23, 'G4': 392.00,
    'A4': 440.00, 'B4': 493.88, 'C5': 523.25, 'D5': 587.33, 'E5': 659.25
}

# Play melody chimes throughout verses
for v in range(4):
    v_start = (4 + v * 8) * bar_dur
    # 4 bars strophe
    strophe_notes = [
        ('G4', 0.0), ('G4', 0.5), ('A4', 1.0), ('B4', 1.5),
        ('G4', 2.0), ('G4', 2.5), ('A4', 3.0), ('B4', 3.5),
        ('C5', 4.0), ('C5', 4.5), ('B4', 5.0), ('A4', 5.5),
        ('G4', 6.0), ('G4', 6.5), ('D4', 7.0)
    ]
    for n, t_off in strophe_notes:
        add_glock_note(melody_pitches[n], v_start + t_off * beat_dur, dur=0.9, amp=0.12)
        
    # 4 bars refrain
    ref_start = v_start + 4 * bar_dur
    refrain_notes = [
        ('D5', 0.0), ('D5', 0.5), ('D5', 1.0), ('C5', 1.5), ('B4', 2.0), ('A4', 2.5),
        ('B4', 3.0), ('B4', 3.5), ('B4', 4.0), ('A4', 4.5), ('G4', 5.0),
        ('G4', 5.5), ('G4', 6.0), ('A4', 6.5), ('B4', 7.0), ('A4', 7.5), ('G4', 8.0)
    ]
    for n, t_off in refrain_notes:
        add_glock_note(melody_pitches[n], ref_start + t_off * beat_dur * 0.9, dur=0.9, amp=0.13)

# --- 5. Christmas Percussion: Sleigh Bells & March Pulse ---
perc = np.zeros(total_samples, dtype=np.float32)

def add_sleigh_bell(start_sec, amp=0.08):
    idx = int(start_sec * sr)
    samps = int(0.18 * sr)
    if idx + samps > total_samples:
        return
    tp = np.linspace(0, 0.18, samps, endpoint=False)
    # Metallic jingle clusters (high cluster at 2.8kHz, 5.2kHz, 8.4kHz)
    jingle = (np.sin(2*np.pi*2800*tp) + np.sin(2*np.pi*5200*tp) + np.sin(2*np.pi*8400*tp)) * np.random.uniform(0.8, 1.2, samps)
    env = np.exp(-tp * 24.0)
    perc[idx:idx+samps] += jingle * env * amp

def add_kick(start_sec, amp=0.25):
    idx = int(start_sec * sr)
    samps = int(0.25 * sr)
    if idx + samps > total_samples:
        return
    tp = np.linspace(0, 0.25, samps, endpoint=False)
    freq = 90.0 * np.exp(-tp * 22.0) + 35.0
    sig = np.sin(2 * np.pi * freq * tp) * np.exp(-tp * 14.0)
    perc[idx:idx+samps] += sig * amp

# Percussion starts at Bar 5 (Verse 1)
for b_idx in range(4, total_bars - 2):
    b_time = b_idx * bar_dur
    for beat in range(4):
        t_beat = b_time + beat * beat_dur
        # Sleigh bells on every beat
        add_sleigh_bell(t_beat, amp=0.07)
        # Warm folk kick on beat 1 and beat 3
        if beat == 0 or beat == 2:
            add_kick(t_beat, amp=0.22)

# --- 6. Blend Instrumental Mix ---
left_mix = guitar_left + ambience + bell * 0.7 + accordion * 0.5 + glock * 0.7 + perc * 0.5
right_mix = guitar_right + ambience + bell * 0.7 + accordion * 0.5 + glock * 0.7 + perc * 0.5

# Save backing track to temporary WAV
back_wav = os.path.join(audio_dir, "backing_track_temp.wav")
import wave
scaled_l = np.int16(np.clip(left_mix, -1.0, 1.0) * 32767)
scaled_r = np.int16(np.clip(right_mix, -1.0, 1.0) * 32767)
stereo = np.empty((total_samples * 2,), dtype=np.int16)
stereo[0::2] = scaled_l
stereo[1::2] = scaled_r

with wave.open(back_wav, 'wb') as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(sr)
    wf.writeframes(stereo.tobytes())

print(f"Backing track generated: {back_wav} ({total_dur}s)")

# --- 7. Overlay German Children's Choir Stems via FFMPEG ---
print("Aligning and mixing German Children's Choir Stems with Reverb & Dynamics...")

# Choir Vocal Alignment Schedule (matching the musical bars):
# Intro cheer: bar 2 (approx 4.0s)
# Verse 1: bar 5 (approx 8.4s)
# Refrain 1: bar 9 (approx 16.8s)
# Verse 2: bar 13 (approx 25.2s)
# Refrain 2: bar 17 (approx 33.6s)
# Verse 3: bar 21 (approx 42.1s)
# Refrain 3: bar 25 (approx 50.5s)
# Verse 4: bar 29 (approx 58.9s)
# Refrain 4: bar 33 (approx 67.3s)
# Outro cheer: bar 37 (approx 75.7s)

cue_offsets = [
    ("intro_cheer", 3.8),
    ("verse_1", 8.4),
    ("refrain_1", 16.8),
    ("verse_2", 25.2),
    ("refrain_2", 33.6),
    ("verse_3", 42.1),
    ("refrain_3", 50.5),
    ("verse_4", 58.9),
    ("refrain_4", 67.3),
    ("outro_cheer", 75.8)
]

# We combine all 4 singers (Florian, Seraphina, Amala, Katja) per cue with adelay
input_args = ["-i", back_wav]
filter_nodes = ["[0:a]volume=0.92[back];"]
stream_idx = 1

for cue_id, offset_s in cue_offsets:
    offset_ms = int(offset_s * 1000)
    for vname in ["florian", "seraphina", "amala", "katja"]:
        stem_path = os.path.join(stems_dir, f"{cue_id}_{vname}.mp3")
        if os.path.exists(stem_path):
            input_args.extend(["-i", stem_path])
            # Pan spread: Florian left (-0.3), Seraphina center, Amala right (+0.3), Katja center-high
            delay_jitter = np.random.randint(-15, 15) # slight humanized vocal spread
            actual_delay = max(0, offset_ms + delay_jitter)
            filter_nodes.append(f"[{stream_idx}:a]adelay={actual_delay}|{actual_delay},volume=0.72[v_{stream_idx}];")
            stream_idx += 1

# Mix all vocal nodes + backing
all_v_tags = "".join([f"[v_{i}]" for i in range(1, stream_idx)])
filter_nodes.append(f"[back]{all_v_tags}amix=inputs={stream_idx}:dropout_transition=2:normalize=0,acompressor=threshold=-18dB:ratio=3:attack=10:release=120,volume=1.4[outa]")

filter_complex = "".join(filter_nodes)
final_master_mp3 = os.path.join(audio_dir, "nikolaus_sung_master.mp3")

cmd_mix = [
    ffmpeg, "-y"
] + input_args + [
    "-filter_complex", filter_complex,
    "-map", "[outa]",
    "-t", str(total_dur),
    "-b:a", "192k",
    final_master_mp3
]

subprocess.run(cmd_mix, check=True)

# Clean up temp backing wav
if os.path.exists(back_wav):
    os.remove(back_wav)

print(f"Nikolaus Sung Master Audio Complete: {final_master_mp3} (Size: {os.path.getsize(final_master_mp3)/1024:.1f} KB)")
