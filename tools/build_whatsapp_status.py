# -*- coding: utf-8 -*-
import os
import subprocess
import imageio_ffmpeg

ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
base = r"storage/tech_showcase"
clips_dir = os.path.join(base, "video_clips")
out_dir = os.path.join(base, "whatsapp")
os.makedirs(out_dir, exist_ok=True)

# 1. Part 1 (Scene 1 + Scene 2: Hook + Architecture = ~27.7s)
p1_txt = os.path.join(out_dir, "p1.txt")
with open(p1_txt, "w", encoding="utf-8") as f:
    f.write(f"file '{os.path.abspath(os.path.join(clips_dir, 'scene_1_short_final.mp4'))}'\n")
    f.write(f"file '{os.path.abspath(os.path.join(clips_dir, 'scene_2_short_final.mp4'))}'\n")

p1_out = os.path.join(out_dir, "whatsapp_status_part1.mp4")
subprocess.run([ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", p1_txt, "-c", "copy", p1_out], check=True)

# 2. Part 2 (Scene 3 + Scene 4: Python Pipeline + Unlimited Output = ~27.2s)
p2_txt = os.path.join(out_dir, "p2.txt")
with open(p2_txt, "w", encoding="utf-8") as f:
    f.write(f"file '{os.path.abspath(os.path.join(clips_dir, 'scene_3_short_final.mp4'))}'\n")
    f.write(f"file '{os.path.abspath(os.path.join(clips_dir, 'scene_4_short_final.mp4'))}'\n")

p2_out = os.path.join(out_dir, "whatsapp_status_part2.mp4")
subprocess.run([ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", p2_txt, "-c", "copy", p2_out], check=True)

# 3. Single Standalone 26s Version (Scene 1 Hook + Scene 4 Output Demo)
single_txt = os.path.join(out_dir, "single.txt")
with open(single_txt, "w", encoding="utf-8") as f:
    f.write(f"file '{os.path.abspath(os.path.join(clips_dir, 'scene_1_short_final.mp4'))}'\n")
    f.write(f"file '{os.path.abspath(os.path.join(clips_dir, 'scene_4_short_final.mp4'))}'\n")

single_out = os.path.join(out_dir, "whatsapp_status_single_26s.mp4")
subprocess.run([ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", single_txt, "-c", "copy", single_out], check=True)

print("\n🎉 WhatsApp Status Files Ready:")
for path in [p1_out, p2_out, single_out]:
    size_mb = os.path.getsize(path) / (1024 * 1024)
    print(f"  ▶ {os.path.basename(path)} ({size_mb:.2f} MB)")

