# -*- coding: utf-8 -*-
import urllib.request
import json

url = "https://archive.org/metadata/lp_children-sing-for-children-kinder-singen-f_der-klner-kinderchor-der-klner-volksmusikg"
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req) as resp:
    data = json.loads(resp.read().decode('utf-8'))
    for f in data.get('files', []):
        if 'Laterne' in f.get('title', '') or 'Laterne' in f.get('name', '') or 'Side 2' in f.get('title', ''):
            print(f.get('name'), '|', f.get('length'), '|', f.get('title'))

