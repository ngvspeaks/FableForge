import urllib.request, re, sys
sys.stdout.reconfigure(encoding='utf-8')

url = 'https://www.youtube.com/watch?v=UVTK0kpxTG0'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
try:
    with urllib.request.urlopen(req) as resp:
        html = resp.read().decode('utf-8', errors='ignore')
        title = re.search(r'<title>(.*?)</title>', html)
        desc = re.search(r'"shortDescription":"(.*?)"', html)
        views = re.search(r'"viewCount":"(\d+)"', html)
        channel = re.search(r'"ownerChannelName":"(.*?)"', html)
        length = re.search(r'"approxDurationMs":"(\d+)"', html)
        tags = re.findall(r'"keywords":\[(.*?)\]', html)
        
        print("URL:", url)
        print("Title:", title.group(1) if title else "Unknown")
        print("Channel:", channel.group(1) if channel else "Unknown")
        print("Views:", views.group(1) if views else "Unknown")
        if length:
            print(f"Duration: {int(length.group(1))/1000/60:.2f} mins")
        if desc:
            print("Description:\n", desc.group(1)[:500].replace('\\n', '\n'))
        if tags:
            print("Keywords:", tags[0][:200])
except Exception as e:
    print("Error:", e)

