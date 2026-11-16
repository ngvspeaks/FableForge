# -*- coding: utf-8 -*-
import wave
import numpy as np

with wave.open('storage/st_martin/audio/ich_geh_mit_meiner_laterne.wav', 'rb') as wf:
    framerate = wf.getframerate()
    n_frames = wf.getnframes()
    data = wf.readframes(n_frames)
    audio = np.frombuffer(data, dtype=np.int16).reshape(-1, wf.getnchannels())
    mono = audio[:, 0].astype(np.float32)

print(f"Total samples: {len(mono)}, duration: {len(mono)/framerate:.2f}s")
# Find non-silent segments
chunk_size = int(framerate * 0.1) # 100ms
energy = np.array([np.sqrt(np.mean(mono[i:i+chunk_size]**2)) for i in range(0, len(mono)-chunk_size, chunk_size)])
print("Max energy:", np.max(energy), "Mean energy:", np.mean(energy))
active_chunks = np.where(energy > 500)[0]
print(f"Active audio from {active_chunks[0]*0.1:.1f}s to {active_chunks[-1]*0.1:.1f}s")

