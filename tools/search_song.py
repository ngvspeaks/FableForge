# -*- coding: utf-8 -*-
import yt_dlp
import sys

sys.stdout.reconfigure(encoding='utf-8')

ydl_opts = {
    'quiet': True,
    'extract_flat': True,
}

queries = [
    'ytsearch8:Ich geh mit meiner Laterne creative commons',
    'ytsearch8:Laterne Laterne Sonne Mond und Sterne creative commons',
    'ytsearch8:Ich geh mit meiner Laterne kinderlieder singen'
]

with yt_dlp.YoutubeDL(ydl_opts) as ydl:
    for q in queries:
        print(f"=== {q} ===")
        res = ydl.extract_info(q, download=False)
        for entry in res.get('entries', []):
            vid_id = entry.get('id')
            title = entry.get('title')
            dur = entry.get('duration')
            channel = entry.get('channel') or entry.get('uploader')
            print(f"  [{vid_id}] ({dur}s) {title} - {channel}")

