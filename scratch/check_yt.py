import urllib.request, re, sys
sys.stdout.reconfigure(encoding='utf-8')

for name, url in [('Cinema (16:9)', 'https://www.youtube.com/watch?v=drwIPEJSRzc'), ('Short (9:16)', 'https://www.youtube.com/shorts/8yVM1bN6YsY')]:
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
    with urllib.request.urlopen(req) as resp:
        html = resp.read().decode('utf-8', errors='ignore')
        channel = re.search(r'"ownerChannelName":"(.*?)"', html)
        views = re.search(r'"viewCount":"(\d+)"', html)
        print(f"[{name}]")
        print("  Channel:", channel.group(1) if channel else "Unknown")
        print("  Views:", views.group(1) if views else "Unknown")
