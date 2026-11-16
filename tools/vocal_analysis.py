# -*- coding: utf-8 -*-
import wave
import numpy as np

with wave.open('storage/st_martin/audio/candidates/europa_laterne_track.wav', 'rb') as wf:
    framerate = wf.getframerate()
    n_frames = wf.getnframes()
    data = wf.readframes(n_frames)
    samples = np.frombuffer(data, dtype=np.int16).astype(np.float32)

sr = framerate
dur = n_frames / sr
print(f"Total duration: {dur:.2f}s, sample rate: {sr}")

# Analyze 500ms windows
win_s = 0.5
win_len = int(win_s * sr)

print("\n--- Energy Profile (0.5s windows) ---")
for i in range(0, len(samples) - win_len, win_len):
    t = i / sr
    chunk = samples[i:i+win_len]
    rms = np.sqrt(np.mean(chunk**2))
    fft = np.abs(np.fft.rfft(chunk * np.hanning(len(chunk))))
    freqs = np.fft.rfftfreq(len(chunk), 1/sr)
    # Mid frequencies (vocal range 400 - 2500 Hz)
    vocal_band = (freqs >= 400) & (freqs <= 2500)
    vocal_energy = np.mean(fft[vocal_band])
    bars = '#' * int(vocal_energy / 1500)
    print(f"{t:4.1f}s | RMS: {rms:5.0f} | Voc: {vocal_energy:6.0f} | {bars}")

