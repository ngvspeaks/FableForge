import urllib.request, re, sys
sys.stdout.reconfigure(encoding='utf-8')

url = 'https://www.youtube.com/watch?v=UVTK0kpxTG0'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
with urllib.request.urlopen(req) as resp:
    html = resp.read().decode('utf-8', errors='ignore')

channel_url = re.search(r'"channelUrl":"(.*?)"', html)
thumbs = re.findall(r'https://i\.ytimg\.com/vi/UVTK0kpxTG0/[^"&]+', html)
full_desc = re.search(r'"description":\{"simpleText":"(.*?)"\}', html)
if not full_desc:
    full_desc = re.search(r'"shortDescription":"(.*?)"', html)

print("Channel URL:", channel_url.group(1) if channel_url else "Not found")
print("Thumbs:", thumbs[:3])
if full_desc:
    print("Full description snippet:\n", full_desc.group(1)[:1000].replace('\\n', '\n'))

