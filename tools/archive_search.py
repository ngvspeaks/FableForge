# -*- coding: utf-8 -*-
import urllib.request
import json
import urllib.parse

queries = [
    'Laterne mediatype:audio',
    'Martinslied mediatype:audio',
    'Laternenlied mediatype:audio',
    'Ich geh mit meiner Laterne mediatype:audio',
    'Kinderlieder mediatype:audio'
]

for q in queries:
    url = f"https://archive.org/advancedsearch.php?q={urllib.parse.quote(q)}&fl[]=identifier,title,description,creator&sort[]=downloads+desc&output=json&rows=10"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            docs = data.get('response', {}).get('docs', [])
            print(f"=== {q} ({len(docs)}) ===")
            for d in docs:
                print(f"  {d.get('identifier')} | {d.get('title')} | {d.get('creator')}")
    except Exception as e:
        print(f"Error {q}:", e)

