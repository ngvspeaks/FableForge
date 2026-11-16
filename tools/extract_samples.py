# -*- coding: utf-8 -*-
import subprocess
import imageio_ffmpeg
import os

ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
d = "storage/st_martin/audio/candidates"

# Extract first 60 seconds of each
subprocess.run([ffmpeg, "-y", "-i", os.path.join(d, "ey_lou_flynn_laternenlied.mp3"), "-t", "60", os.path.join(d, "sample_ey_lou.mp3")], check=True)
subprocess.run([ffmpeg, "-y", "-i", os.path.join(d, "lena_weber_laterne.mp3"), "-t", "60", os.path.join(d, "sample_lena.mp3")], check=True)

print("Samples extracted!")

