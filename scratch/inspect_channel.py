import urllib.request, re, sys
sys.stdout.reconfigure(encoding='utf-8')

# Search web or check channel
url = 'https://www.youtube.com/@FamilyLifeEnglish/videos'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
try:
    with urllib.request.urlopen(req) as resp:
        html = resp.read().decode('utf-8', errors='ignore')
        titles = re.findall(r'"title":\{"runs":\[\{"text":"(.*?)"\}\]', html)
        print("Channel titles:")
        seen = set()
        for t in titles:
            if t not in seen and len(t) > 10:
                print(" -", t)
                seen.add(t)
            if len(seen) >= 8:
                break
except Exception as e:
    print("Error:", e)

