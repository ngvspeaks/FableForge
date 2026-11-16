# -*- coding: utf-8 -*-
import urllib.request
import json

items = [
    'ich-geh-mit-meiner-laterne-beliebte-kinderlieder',
    'ich-geh-mit-meiner-laterne',
    'jamendo-048738'
]

for item in items:
    url = f"https://archive.org/metadata/{item}"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            print(f"=== {item} ===")
            meta = data.get('metadata', {})
            print("Title:", meta.get('title'))
            print("Description:", meta.get('description'))
            print("License:", meta.get('licenseurl'))
            for f in data.get('files', []):
                if f.get('format') in ['VBR MP3', 'MP3', 'Ogg Vorbis']:
                    print(f"  File: {f.get('name')} ({f.get('length')}s)")
    except Exception as e:
        print(f"Error {item}:", e)

