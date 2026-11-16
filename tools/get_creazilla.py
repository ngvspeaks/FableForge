# -*- coding: utf-8 -*-
import urllib.request
import re

url = 'https://creazilla.com/nodes/83907-ich-geh-mit-meiner-laterne-und-meine-laterne-mit-mir-audio'
# Or search creazilla
search_url = 'https://creazilla.com/search?q=ich+geh+mit+meiner+laterne'
req = urllib.request.Request(search_url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
try:
    with urllib.request.urlopen(req) as resp:
        html = resp.read().decode('utf-8', errors='ignore')
        links = re.findall(r'href=["\'](/nodes/[^"\']+)["\']', html)
        print('Found links:', links)
        for l in links[:3]:
            page_url = 'https://creazilla.com' + l
            print('Checking page:', page_url)
            req2 = urllib.request.Request(page_url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
            with urllib.request.urlopen(req2) as resp2:
                html2 = resp2.read().decode('utf-8', errors='ignore')
                audio_urls = re.findall(r'href=["\'](https?://[^"\']+\.(?:mp3|wav|ogg|midi?))["\']', html2)
                print('Found audio urls:', audio_urls)
except Exception as e:
    print('Error:', e)

