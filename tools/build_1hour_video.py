import os
import subprocess
import imageio_ffmpeg
import time

ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
src_10min = os.path.abspath(r"storage/christmas_ambience/output/cozy_christmas_ambience_10min.mp4")
out_1hour = os.path.abspath(r"storage/christmas_ambience/output/cozy_christmas_ambience_1hour.mp4")

print("Generating 1-Hour Cozy Christmas Ambience Master...")
start = time.time()

# -stream_loop 5 loops it 5 additional times (6 times total = ~62 minutes)
subprocess.run([
    ffmpeg, "-y",
    "-stream_loop", "5",
    "-i", src_10min,
    "-c", "copy",
    out_1hour
], check=True)

elapsed = time.time() - start
size_gb = os.path.getsize(out_1hour) / (1024 ** 3)
print(f"Generated 1-Hour Master in {elapsed:.1f}s!")
print(f"File: {out_1hour} ({size_gb:.2f} GB)")

