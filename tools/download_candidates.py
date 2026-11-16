# -*- coding: utf-8 -*-
import urllib.request
import os

dest_dir = "storage/st_martin/audio/candidates"
os.makedirs(dest_dir, exist_ok=True)

files = [
    ("ey_lou_flynn_laternenlied.mp3", "https://archive.org/download/jamendo-048738/01.mp3"),
    ("lena_weber_laterne.mp3", "https://archive.org/download/ich-geh-mit-meiner-laterne/Ich%20geh%E2%80%99%20mit%20meiner%20Laterne.mp3"),
]

for name, url in files:
    dest = os.path.join(dest_dir, name)
    print(f"Downloading {name} from {url}...")
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req) as resp, open(dest, 'wb') as f:
            f.write(resp.read())
        print(f"  Downloaded: {dest} ({os.path.getsize(dest)} bytes)")
    except Exception as e:
        print(f"  Error downloading {name}:", e)

