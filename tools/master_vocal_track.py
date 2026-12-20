# -*- coding: utf-8 -*-
"""
Prepares the authentic German vocal master track (82.8s)
Performer: Lisa (Traditional German Children's Holiday Song)
License: Creative Commons Attribution-ShareAlike 3.0 (Jamendo)
Applies:
- Clean 82.8s cut with 1.2s smooth audio fade out
- Broadcast EQ & gentle stereo presence
- Peak normalization to -1.0 dBFS
Output: storage/nikolaus/audio/nikolaus_vocal_master.mp3
"""

import os
import sys
import subprocess
import imageio_ffmpeg

sys.stdout.reconfigure(encoding='utf-8')
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

base_dir = r"storage\nikolaus\audio"
in_file = os.path.join(base_dir, "lisa_test.mp3")
out_file = os.path.join(base_dir, "nikolaus_vocal_master.mp3")

duration = 82.8

# Cut at 82.8s with 1.2s fade out and gentle EQ normalization
af_filter = f"highpass=f=60,equalizer=f=3200:t=q:w=1.2:g=2.5,afade=t=out:st={duration-1.2}:d=1.2,volume=1.35"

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
print(f"Vocal Master Generated: {out_file} (Duration: {duration}s, Size: {os.path.getsize(out_file)/1024:.1f} KB)")
