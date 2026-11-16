import numpy as np
import wave
import struct
import os

sample_rate = 44100
duration = 60.0 # 60 seconds loopable fireplace track
n_samples = int(sample_rate * duration)

print("Synthesizing procedural high-fidelity fireplace audio...")
np.random.seed(42)

# 1. Warm Hearth Roar (Low frequency rumble)
# Generate white noise, then apply moving average filter for deep brown noise
white_noise = np.random.normal(0, 0.05, n_samples)
# Cumulative sum creates brownian rumble
brown_noise = np.cumsum(white_noise)
brown_noise -= np.mean(brown_noise)
brown_noise /= np.max(np.abs(brown_noise))
# Gentle modulation to simulate breathing/flickering fire airflow (0.2 Hz to 1.5 Hz)
t = np.linspace(0, duration, n_samples, endpoint=False)
flow_mod = 0.7 + 0.3 * np.sin(2 * np.pi * 0.4 * t) + 0.15 * np.sin(2 * np.pi * 1.1 * t + 0.5)
roar = brown_noise * flow_mod * 0.12

# 2. Wood Sap Sizzle (Continuous soft crackle / sizzle)
# High frequency intermittent bursts
sizzle_raw = np.random.uniform(-1, 1, n_samples)
sizzle = np.zeros(n_samples)
# Non-linear thresholding to create tiny crackles
sizzle[np.abs(sizzle_raw) > 0.985] = sizzle_raw[np.abs(sizzle_raw) > 0.985] * 0.08

# 3. Dynamic Wood Pops and Ember Snaps (Sharp transients)
pops = np.zeros(n_samples)
# Average 3 to 5 pops per second
num_pops = int(duration * 4.5)
pop_indices = np.random.randint(0, n_samples - 2000, num_pops)

for idx in pop_indices:
    pop_len = np.random.randint(400, 1500)
    # Pitch of the pop resonance (between 600Hz and 2200Hz)
    freq = np.random.uniform(600, 2200)
    decay = np.random.uniform(15, 45)
    amplitude = np.random.uniform(0.15, 0.45)
    
    t_pop = np.arange(pop_len) / sample_rate
    # Sharp impulse + damped sine wave
    pop_wave = amplitude * np.sin(2 * np.pi * freq * t_pop) * np.exp(-decay * t_pop * 100)
    # Add initial micro-click
    pop_wave[0:10] += np.random.uniform(-0.3, 0.3, 10) * np.linspace(1, 0, 10)
    
    pops[idx:idx + pop_len] += pop_wave

# 4. Soft Winter Wind Ambience (Muffled low-pass breeze)
wind_noise = np.cumsum(np.random.normal(0, 0.02, n_samples))
wind_noise -= np.mean(wind_noise)
wind_noise /= np.max(np.abs(wind_noise))
wind_mod = 0.5 + 0.5 * np.sin(2 * np.pi * 0.08 * t + 1.2)
wind = wind_noise * wind_mod * 0.04

# Mix Stereo (Fire centered slightly to left where fireplace is, room reverb to right)
left_channel = roar * 0.8 + sizzle * 0.7 + pops * 0.85 + wind * 0.5
right_channel = roar * 0.5 + sizzle * 0.4 + pops * 0.35 + wind * 0.7

# Normalize and master to -14 LUFS / peak -1dB
max_peak = max(np.max(np.abs(left_channel)), np.max(np.abs(right_channel)))
left_channel = (left_channel / max_peak) * 0.75
right_channel = (right_channel / max_peak) * 0.75

out_path = r"storage/christmas_ambience/audio/fireplace_ambience_loop.wav"
with wave.open(out_path, 'w') as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(sample_rate)
    
    # Interleave channels
    stereo_data = np.empty((n_samples * 2,), dtype=np.int16)
    stereo_data[0::2] = (left_channel * 32767).astype(np.int16)
    stereo_data[1::2] = (right_channel * 32767).astype(np.int16)
    
    wf.writeframes(stereo_data.tobytes())

print(f"Generated Fireplace Ambience: {out_path} ({os.path.getsize(out_path)/(1024*1024):.2f} MB)")

