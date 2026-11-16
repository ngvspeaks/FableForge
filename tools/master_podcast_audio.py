# -*- coding: utf-8 -*-
"""
GameMesh AI Podcast Studio Audio Engine:
1. Synthesizes a lo-fi tech groove (105 BPM) with synth pads, sub bass, and rhythmic percussion.
2. Reads all 20 vocal stems, measures exact duration.
3. Assembles natural conversational flow with realistic inter-turn pauses (0.4s).
4. Spatial stereo panning: Alex at Left 60/40, Elena at Right 40/60.
5. Dynamic music sidechain ducking (0.75 intro -> 0.08 bed -> 0.75 outro).
6. Exports master MP3, WAV, and precise timeline JSON.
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
stem_dir = "storage/gamemesh_podcast/audio/stems"
out_dir = "storage/gamemesh_podcast/audio"
os.makedirs(out_dir, exist_ok=True)

# 1. Measure all speech stems
def get_audio_duration(file_path):
    cmd = [ffmpeg, "-i", file_path]
    res = subprocess.run(cmd, stderr=subprocess.PIPE, text=True)
    for line in res.stderr.splitlines():
        if "Duration:" in line:
            parts = line.split("Duration:")[1].split(",")[0].strip().split(":")
            h, m, s = float(parts[0]), float(parts[1]), float(parts[2])
            return h * 3600 + m * 60 + s
    return 0.0

dialogue_meta = [
    (1, "alex", "Welcome back to Zero Latency! Elena, let me ask you a question that every single competitive gamer or developer has screamed into the void: Have you ever lost a match-winning clutch in Valorant or Counter-Strike because of a micro-stutter, hopped on Reddit to complain, and everyone just told you, 'Skill issue, get better internet'?", "slide_intro"),
    (2, "elena", "Oh, absolutely! Multiple times. And the most infuriating part is you know the server dropped packets, or the physics engine hiccuped. But that data is locked away inside some private Datadog or Sentry dashboard that only backend DevOps engineers at the game studio will ever see three weeks later.", "slide_intro"),
    (3, "alex", "Exactly! The machine telemetry and the player community live in two completely disconnected universes. On one side, cold metrics rotting in Grafana. On the other side, toxic Reddit threads with zero context. But today, we are breaking down a brand-new platform that is smashing those silos together: GameMesh AI.", "slide_intro"),
    (4, "elena", "GameMesh AI. Their one-liner honestly hooked me the second I saw it: 'The world's first AI-curated, event-driven gaming social network.' Think of it as bridging Twitch, Reddit, and Datadog into a single live, real-time arena.", "slide_overview"),
    (5, "alex", "Break down what actually happens when you play while connected to GameMesh. What does the gamer experience?", "slide_overview"),
    (6, "elena", "Okay, picture this: You're in a high-stakes 1v3 situation. As the play happens, GameMesh's telemetry hooks are streaming live match events into an asynchronous message pipeline. If you land an insane flick or pull off an impossible clutch, an autonomous AI agent instantly detects the anomaly in the telemetry, clips the context, writes an engaging story-driven highlight, and pushes it right into your community feed within milliseconds.", "slide_clutch"),
    (7, "alex", "Wait, so you don't have to manually scrub through two hours of VOD footage to find that 10-second clip?", "slide_clutch"),
    (8, "elena", "Zero scrubbing! But here's the game changer, Alex: It doesn't just do highlights. It watches for the bad stuff too. If an entire lobby experiences a 300 millisecond server lag spike, or a PhysX collision glitch occurs, GameMesh doesn't wait for thousands of angry tweets. It surfaces an automated community alert explaining: 'Lobby 402 experienced a 42 percent packet loss burst at 14:02 UTC.' Gamers get instant validation, and the studio engineers get an automated incident report before anyone even files a support ticket!", "slide_alerts"),
    (9, "alex", "That completely eliminates the toxic finger-pointing! Now, you know our listeners—they want to know what's under the hood. How is GameMesh processing thousands of raw game events every second without melting down or dropping frames?", "slide_arch"),
    (10, "elena", "This is where the architecture gets seriously impressive. The backend backbone is built on Java 23 and Spring Boot 3.4, utilizing non-blocking asynchronous RabbitMQ topic exchanges. Game servers publish lightweight telemetry payloads, and topic queues route them concurrently to dedicated worker pools. We're talking thousands of events per second with virtually zero UI overhead.", "slide_arch"),
    (11, "alex", "And where does the AI fit into this pipeline? Because usually, sending real-time streaming data directly to a large language model causes insane latency or massive rate-limit crashes.", "slide_ai"),
    (12, "elena", "Right! They didn't just bolt an LLM onto an API endpoint. GameMesh uses Spring AI ChatClient as an autonomous agent. The agent ingests structured telemetry schemas—things like packet loss ratios, collision error codes, or chat transcripts—and applies intelligent prompt chaining. It assigns a severity score, determines sentiment, crafts a cinematic headline, and even outputs engineering recommendations.", "slide_ai"),
    (13, "alex", "And what happens when a third-party cloud LLM experiences downtime or returns a 503? Does the whole feed crash?", "slide_resilience"),
    (14, "elena", "Nope. They engineered bulletproof resilience. They have an exponential backoff retry mechanism paired with Dead-Letter Queues. Poison pills get isolated automatically so they can't poison the consumer loop. And if the cloud LLM goes dark, the consumer instantly falls back to local deterministic heuristics. The player never sees a broken feed or a spinning wheel.", "slide_resilience"),
    (15, "alex", "That is textbook production-grade engineering. And there's one more feature that blew me away when I tested it—the in-browser demo recording.", "slide_demo"),
    (16, "elena", "Oh, the 1-Click Interactive Walkthrough! Most web apps make you open OBS or QuickTime to record demos. GameMesh built a native MediaRecorder engine with an automated virtual cursor tour right inside the DOM. You click one button, the interface runs a guided feature showcase, and it downloads a crisp, full-resolution webm walkthrough video instantly.", "slide_demo"),
    (17, "alex", "It's rare to see a project that solves a real social problem for gamers while simultaneously demonstrating elite distributed systems architecture with Java 23, RabbitMQ, and Spring AI.", "slide_conclusion"),
    (18, "elena", "GameMesh AI is proof that game data shouldn't be hidden in developer silos. When you democratize telemetry, you don't just fix bugs faster—you create an entirely new category of gaming culture.", "slide_conclusion"),
    (19, "alex", "Couldn't have said it better. To our listeners: whether you're an esports competitor, a backend engineer, or a game studio lead, check out GameMesh AI. The links to the architecture breakdown and repo are in the show notes below. Until next time on Zero Latency, keep your ping low and your frames high!", "slide_conclusion"),
    (20, "elena", "See you in the arena!", "slide_conclusion"),
]

# Calculate timeline
current_t = 3.5 # 3.5s intro music before speech
timeline = []

print("Measuring dialogue durations and building timeline...")
for turn_id, speaker, text, slide_id in dialogue_meta:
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
    # Realistic natural pause: 0.35s to 0.50s between speakers
    pause = 0.38 if speaker == "alex" else 0.42
    current_t = end_s + pause

total_speech_end = current_t
total_podcast_dur = round(total_speech_end + 7.5, 2) # 7.5s outro music
print(f"Timeline calculated: {len(timeline)} turns, Speech ends at {total_speech_end:.2f}s, Total duration: {total_podcast_dur:.2f}s (~{total_podcast_dur/60:.1f} mins)")

# Save timeline JSON
timeline_path = os.path.join(out_dir, "podcast_timeline.json")
with open(timeline_path, "w", encoding="utf-8") as f:
    json.dump({
        "total_duration": total_podcast_dur,
        "speech_end": total_speech_end,
        "turns": timeline
    }, f, indent=2, ensure_ascii=False)
print(f"Timeline JSON saved: {timeline_path}")

# 2. Synthesize Lo-Fi Tech Theme Music Bed
print(f"Synthesizing Lo-Fi Tech Soundtrack ({total_podcast_dur}s at {sr} Hz)...")
total_samples = int(total_podcast_dur * sr)
t = np.linspace(0, total_podcast_dur, total_samples, endpoint=False)

# BPM = 105
bpm = 105.0
beat_dur = 60.0 / bpm # ~0.5714s
bar_dur = beat_dur * 4 # ~2.2857s

# D minor synth progression:
# Dm9 (D3, F3, A3, C4, E4)
# Bbmaj7 (Bb2, D3, F3, A3)
# Gm9 (G2, Bb2, D3, F3, A3)
# Asus4 (A2, E3, A3, D4) -> A (A2, E3, A3, C#4)
chords_prog = [
    [146.83, 174.61, 220.00, 261.63, 329.63], # Dm9
    [116.54, 146.83, 174.61, 220.00],         # Bbmaj7
    [98.00,  116.54, 146.83, 174.61, 220.00], # Gm9
    [110.00, 164.81, 220.00, 293.66],         # Asus4
]

music_l = np.zeros(total_samples, dtype=np.float32)
music_r = np.zeros(total_samples, dtype=np.float32)

num_bars = int(total_podcast_dur / bar_dur) + 1
for b in range(num_bars):
    bar_start_t = b * bar_dur
    bar_idx = int(bar_start_t * sr)
    bar_samps = int(bar_dur * sr)
    if bar_idx + bar_samps > total_samples:
        bar_samps = total_samples - bar_idx
    if bar_samps <= 0:
        break

    tb = np.linspace(0, bar_dur, bar_samps, endpoint=False)
    chord = chords_prog[b % len(chords_prog)]

    # Warm analog synth pad (sawtooth + sine with gentle 4.5 Hz chorus vibrato)
    vib = 1.0 + 0.008 * np.sin(2 * np.pi * 4.5 * tb)
    pad = np.zeros(bar_samps, dtype=np.float32)
    for freq in chord:
        pad += (np.sin(2 * np.pi * freq * vib * tb) * 0.45 +
                (np.sin(2 * np.pi * freq * 2 * vib * tb) % 1.0 - 0.5) * 0.15)
    # Smooth bar envelope
    env = np.ones(bar_samps, dtype=np.float32)
    att = int(0.08 * sr)
    rel = int(0.12 * sr)
    if att < bar_samps: env[:att] = np.linspace(0, 1, att)
    if rel < bar_samps: env[-rel:] = np.linspace(1, 0, rel)
    pad *= env * 0.14

    # Sub Bass pulse on root note
    root_freq = chord[0] * 0.5 # Deep sub
    bass = np.sin(2 * np.pi * root_freq * tb) * 0.18 * env

    music_l[bar_idx:bar_idx+bar_samps] += pad * 0.7 + bass * 0.5
    music_r[bar_idx:bar_idx+bar_samps] += pad * 0.6 + bass * 0.5

    # Beats 0, 1, 2, 3 percussion
    for beat in range(4):
        beat_t = bar_start_t + beat * beat_dur
        b_idx = int(beat_t * sr)
        
        # Soft kick drum on beats 0 and 2
        if beat in (0, 2):
            k_samps = min(int(0.15 * sr), total_samples - b_idx)
            if k_samps > 0:
                tk = np.linspace(0, 0.15, k_samps, endpoint=False)
                k_freq = np.linspace(90, 42, k_samps)
                kick = np.sin(2 * np.pi * k_freq * tk) * np.exp(-tk * 22.0) * 0.22
                music_l[b_idx:b_idx+k_samps] += kick
                music_r[b_idx:b_idx+k_samps] += kick
        
        # Snare rim & clap on beats 1 and 3
        if beat in (1, 3):
            s_samps = min(int(0.12 * sr), total_samples - b_idx)
            if s_samps > 0:
                ts = np.linspace(0, 0.12, s_samps, endpoint=False)
                snare = np.random.normal(0, 1, s_samps) * np.exp(-ts * 28.0) * 0.11
                music_l[b_idx:b_idx+s_samps] += snare * 0.7
                music_r[b_idx:b_idx+s_samps] += snare * 0.8

        # Shaker / hi-hat on every 8th note
        for sub_beat in (0, 0.5):
            hh_t = beat_t + sub_beat * beat_dur
            hh_idx = int(hh_t * sr)
            hh_samps = min(int(0.06 * sr), total_samples - hh_idx)
            if hh_samps > 0:
                th = np.linspace(0, 0.06, hh_samps, endpoint=False)
                hihat = (np.sin(2 * np.pi * 8500 * th) * 0.3 + np.random.normal(0, 1, hh_samps) * 0.7) * np.exp(-th * 45.0) * 0.05
                music_l[hh_idx:hh_idx+hh_samps] += hihat * 0.6
                music_r[hh_idx:hh_idx+hh_samps] += hihat * 0.8

# 3. Dynamic Sidechain Music Ducking Envelope
# High during intro (0 - 3.0s), ducked to 0.07 during speech, swells during outro
duck_env = np.ones(total_samples, dtype=np.float32)

# Intro: 0.0s to 2.8s = 0.75, ramps down to 0.075 by 3.5s
intro_ramp_start = int(2.8 * sr)
intro_ramp_end = int(3.5 * sr)
duck_env[:intro_ramp_start] = 0.75
duck_env[intro_ramp_start:intro_ramp_end] = np.linspace(0.75, 0.075, intro_ramp_end - intro_ramp_start)

# Speech zone: stays at 0.075
speech_end_idx = int(total_speech_end * sr)
duck_env[intro_ramp_end:speech_end_idx] = 0.075

# Outro: ramps up to 0.75 by total_speech_end + 1.2s, then fades to 0 at the end
outro_ramp_end = int((total_speech_end + 1.2) * sr)
outro_fade_start = int((total_podcast_dur - 2.5) * sr)

duck_env[speech_end_idx:outro_ramp_end] = np.linspace(0.075, 0.75, outro_ramp_end - speech_end_idx)
duck_env[outro_ramp_end:outro_fade_start] = 0.75
duck_env[outro_fade_start:] = np.linspace(0.75, 0.0, total_samples - outro_fade_start)

music_l *= duck_env
music_r *= duck_env

# Normalize music
max_m = max(np.max(np.abs(music_l)), np.max(np.abs(music_r)), 1e-4)
music_l = (music_l / max_m) * 0.40
music_r = (music_r / max_m) * 0.40

music_bed_path = os.path.join(out_dir, "music_bed.wav")
music_bed = np.stack([music_l, music_r], axis=1)
with wave.open(music_bed_path, 'wb') as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(sr)
    wf.writeframes((music_bed * 32767).astype(np.int16).tobytes())
print(f"Music bed saved: {music_bed_path}")

# 4. Mix Vocals with Spatial Stereo Panning (FFmpeg)
# Alex: Panned Left (pan=stereo|c0=1.15*c0|c1=0.75*c1)
# Elena: Panned Right (pan=stereo|c0=0.75*c0|c1=1.15*c1)
inputs = ["-i", music_bed_path]
filter_parts = []

for idx, item in enumerate(timeline):
    inputs.extend(["-i", item["file"]])
    in_idx = idx + 1
    delay_ms = int(item["start_s"] * 1000)
    pan = "pan=stereo|c0=1.15*c0|c1=0.75*c1" if item["speaker"] == "alex" else "pan=stereo|c0=0.75*c0|c1=1.15*c1"
    vol = 1.35
    filter_parts.append(f"[{in_idx}:a]adelay={delay_ms}|{delay_ms},{pan},volume={vol}[v{idx}];")

num_voices = len(timeline)
all_v_tags = "".join(f"[v{i}]" for i in range(num_voices))
filter_parts.append(f"[0:a]{all_v_tags}amix=inputs={num_voices + 1}:duration=first:dropout_transition=2,volume=1.25[out]")

master_wav = os.path.join(out_dir, "gamemesh_podcast_master.wav")
master_mp3 = os.path.join(out_dir, "gamemesh_podcast_master.mp3")

cmd = [
    ffmpeg, "-y",
    *inputs,
    "-filter_complex", "".join(filter_parts),
    "-map", "[out]",
    "-t", str(total_podcast_dur),
    "-ar", "44100",
    "-ac", "2",
    master_wav
]

print("Mixing master stereo podcast with FFmpeg...")
res = subprocess.run(cmd, capture_output=True, text=True)
if res.returncode != 0:
    print("FFmpeg error:", res.stderr)
    sys.exit(1)

# Encode to 192k MP3
subprocess.run([ffmpeg, "-y", "-i", master_wav, "-b:a", "192k", master_mp3], check=True)
print(f"Master Podcast Audio Complete: {master_mp3} ({os.path.getsize(master_mp3)/(1024*1024):.2f} MB)")

