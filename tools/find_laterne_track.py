# -*- coding: utf-8 -*-
import urllib.request
import os
import subprocess
import imageio_ffmpeg

ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
url = "https://archive.org/download/ich-geh-mit-meiner-laterne-beliebte-kinderlieder/Ich%20geh%20mit%20meiner%20Laterne%20-%20Beliebte%20Kinderlieder.mp3"

# Download bytes from 65% to 90% of file (where side B tracks 8-11 are located)
# Total length is 1828s. At 256kbps, total size is ~58MB.
# Let's inspect content-length
req = urllib.request.Request(url, method='HEAD', headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req) as resp:
    total_bytes = int(resp.headers.get('Content-Length', 0))

print(f"Total size: {total_bytes / (1024*1024):.2f} MB")

# Range around minute 24 to minute 28 (approx 78% to 92% of the file)
start_byte = int(total_bytes * 0.78)
end_byte = int(total_bytes * 0.93)
print(f"Fetching range {start_byte} to {end_byte}...")

range_req = urllib.request.Request(url, headers={
    'User-Agent': 'Mozilla/5.0',
    'Range': f'bytes={start_byte}-{end_byte}'
})

dest_part = "storage/st_martin/audio/candidates/side_b_part.mp3"
with urllib.request.urlopen(range_req) as resp, open(dest_part, 'wb') as f:
    f.write(resp.read())

print("Downloaded part:", os.path.getsize(dest_part), "bytes")

