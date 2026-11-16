# -*- coding: utf-8 -*-
import yt_dlp
import json

ids = ['Tx4cLzMd8gw', 'Vx7dVjiRNdU', 'bXhjjZBXeJY', '7DY8KQCFhyg']
ydl_opts = {'quiet': True}

with yt_dlp.YoutubeDL(ydl_opts) as ydl:
    for vid in ids:
        url = f'https://www.youtube.com/watch?v={vid}'
        try:
            info = ydl.extract_info(url, download=False)
            print(f"=== {vid} ===")
            print("Title:", info.get('title'))
            print("Duration:", info.get('duration'))
            print("Description snippet:", (info.get('description') or '')[:300].replace('\n', ' '))
        except Exception as e:
            print(f"Error {vid}:", e)

