# -*- coding: utf-8 -*-
import subprocess
import imageio_ffmpeg
import os

ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

for fn in ['ey_lou_flynn_laternenlied.mp3', 'lena_weber_laterne.mp3']:
    p = os.path.join('storage/st_martin/audio/candidates', fn)
    res = subprocess.run([ffmpeg, '-i', p], stderr=subprocess.PIPE, text=True)
    print(f"=== {fn} ({os.path.getsize(p)/(1024*1024):.2f} MB) ===")
    for l in res.stderr.splitlines():
        if 'Duration:' in l or 'Audio:' in l:
            print(" ", l.strip())

