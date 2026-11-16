# -*- coding: utf-8 -*-
import urllib.request
import os

url = "https://archive.org/download/ich-geh-mit-meiner-laterne-beliebte-kinderlieder/Ich%20geh%20mit%20meiner%20Laterne%20-%20Beliebte%20Kinderlieder.mp3"
dest = "storage/st_martin/audio/candidates/europa_first_part.mp3"

req = urllib.request.Request(url, headers={
    'User-Agent': 'Mozilla/5.0',
    'Range': 'bytes=0-3000000' # First 3MB (approx 2 minutes of audio)
})

print("Fetching first 3MB of Europa Kinderserie...")
with urllib.request.urlopen(req) as resp, open(dest, 'wb') as f:
    f.write(resp.read())

print("Downloaded:", dest, os.path.getsize(dest), "bytes")

