i# -*- coding: utf-8 -*-
import urllib.request
import re

urls = [
    'https://www.heilpaedagogik-info.de/kinderlieder/martinslieder/684-ich-geh-mit-meiner-laterne.html',
    'https://www.heilpaedagogik-info.de/kinderlieder/martinslieder/685-laterne-laterne-sonne-mond-und-sterne.html'
]
for u in urls:
    print('Checking:', u)
    req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
    try:
        with urllib.request.urlopen(req) as resp:
            html = resp.read().decode('utf-8', errors='ignore')
            audios = re.findall(r'(https?://[^\s"\'<>]+\.(?:mp3|ogg|wav|m4a))', html, re.I)
            print('Found audios:', audios)
    except Exception as e:
        print('Error:', e)
