# -*- coding: utf-8 -*-
import urllib.request
import json
import re

for title in ['Ich geh mit meiner Laterne', 'Sankt Martin (Lied)', 'Laterne, Laterne']:
    url = f'https://de.wikipedia.org/w/api.php?action=parse&page={urllib.parse.quote(title)}&prop=images|wikitext&format=json'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            images = data.get('parse', {}).get('images', [])
            print(f'=== {title} ===')
            for img in images:
                if any(ext in img.lower() for ext in ['.ogg', '.mid', '.webm', '.mp3', '.wav']):
                    print('Audio file:', img)
    except Exception as e:
        print('Error:', e)

