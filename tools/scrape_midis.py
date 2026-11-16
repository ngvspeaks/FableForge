# -*- coding: utf-8 -*-
import urllib.request
import re

urls = [
    'https://www.kinder-lieder.com/ich-geh-mit-meiner-laterne/',
    'https://www.kindergarten-homepage.de/lieder/martinslieder/laterne-laterne/'
]

for u in urls:
    print('Scraping:', u)
    req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
    try:
        with urllib.request.urlopen(req) as resp:
            html = resp.read().decode('utf-8', errors='ignore')
            mids = re.findall(r'href=["\']([^"\']+\.mid[i]?)["\']', html, re.I)
            print('Midis:', mids)
            mp3s = re.findall(r'href=["\']([^"\']+\.mp3)["\']', html, re.I)
            print('MP3s:', mp3s)
    except Exception as e:
        print('Error:', e)

