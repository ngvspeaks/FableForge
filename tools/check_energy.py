# -*- coding: utf-8 -*-
import wave
import numpy as np
import subprocess
import imageio_ffmpeg
import os

ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
d = "storage/st_martin/audio/candidates"

for f in ["sample_ey_lou.mp3", "sample_lena.mp3"]:
    wav_p = os.path.join(d, f.replace(".mp3", ".wav"))
    subprocess.run([ffmpeg, "-y", "-i", os.path.join(d, f), "-ar", "22050", "-ac", "1", wav_p], check=True)
    with wave.open(wav_p, 'rb') as wf:
        n = wf.getnframes()
        data = wf.readframes(n)
        samples = np.frombuffer(data, dtype=np.int16).astype(np.float32)
        rms = np.sqrt(np.mean(samples**2))
        print(f"{f}: duration {n/22050:.1f}s, RMS energy: {rms:.1f}, peak: {np.max(np.abs(samples))}")

