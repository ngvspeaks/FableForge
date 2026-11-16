# -*- coding: utf-8 -*-
import urllib.request
import re

url = 'https://www.liederlexikon.de/lieder/ich_geh_mit_meiner_laterne'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
try:
    with urllib.request.urlopen(req) as resp:
        html = resp.read().decode('utf-8', errors='ignore')
        audios = re.findall(r'href=["\']([^"\']+\.(?:mp3|ogg|wav|midi?))["\']', html)
        print('Audios:', audios)
        scores = re.findall(r'href=["\']([^"\']+\.(?:pdf|png|jpg))["\']', html)
        print('Scores/Media:', scores[:5])
except Exception as e:
    print('Error:', e)

