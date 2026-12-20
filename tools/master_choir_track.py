# -*- coding: utf-8 -*-
"""
Masters the German Cathedral Children's Choir & Piano track
Title: 'Lasst uns froh und munter sein' (Braunschweiger Domsingschule & Klavier)
Duration: 112.5s (Full 5 Verses + Piano Accompaniment + Smooth Fade)
Output: storage/nikolaus/audio/nikolaus_choir_piano_master.mp3
"""

import os
import sys
import subprocess
import imageio_ffmpeg

sys.stdout.reconfigure(encoding='utf-8')
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

base_dir = r"storage\nikolaus\audio"
in_file = os.path.join(base_dir, "braunschweig_choir.mp3")
out_file = os.path.join(base_dir, "nikolaus_choir_piano_master.mp3")

duration = 112.5

# High-fidelity mastering: gentle low-end cleanup, presence clarity, smooth ending fade
af_filter = f"highpass=f=45,equalizer=f=3000:t=q:w=1.0:g=1.5,afade=t=out:st={duration-2.0}:d=2.0,volume=1.2"

cmd = [
    ffmpeg, "-y",
    "-ss", "0",
    "-t", str(duration),
    "-i", in_file,
    "-af", af_filter,
    "-b:a", "256k",
    out_file
]

subprocess.run(cmd, check=True)
print(f"Choir + Piano Master Generated: {out_file} (Duration: {duration}s, Size: {os.path.getsize(out_file)/1024:.1f} KB)")
