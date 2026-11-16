import urllib.request
import json
import urllib.parse
import os

titles = [
    'File:Silent Night (Kevin MacLeod) (ISRC USUAN1100075).oga',
    'File:We Wish you a Merry Christmas (Kevin MacLeod) (ISRC USUAN1100369).oga',
    'File:Deck the Halls A (Kevin MacLeod) (ISRC USUAN1100263).oga',
    'File:Oh Holy Night (Kevin MacLeod) (ISRC USUAN1100127).oga',
    'File:It Came Upon a Midnight Clear (Kevin MacLeod) (ISRC USUAN1100191).oga',
    'File:Angels We Have Heard On High (piano) (Kevin MacLeod) (ISRC USUAN1100329).oga'
]

out_dir = r"storage/christmas_ambience/audio"
os.makedirs(out_dir, exist_ok=True)

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}

for title in titles:
    api_url = f"https://commons.wikimedia.org/w/api.php?action=query&titles={urllib.parse.quote(title)}&prop=imageinfo&iiprop=url&format=json"
    req = urllib.request.Request(api_url, headers=headers)
    try:
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            pages = data.get('query', {}).get('pages', {})
            for pid, pdata in pages.items():
                ii = pdata.get('imageinfo', [{}])[0]
                file_url = ii.get('url')
                if file_url:
                    # Strip any query string
                    file_url = file_url.split('?')[0]
                    clean_name = os.path.basename(urllib.parse.unquote(file_url))
                    dest = os.path.join(out_dir, clean_name)
                    print(f"Downloading {clean_name}...")
                    file_req = urllib.request.Request(file_url, headers=headers)
                    with urllib.request.urlopen(file_req) as f_in, open(dest, 'wb') as f_out:
                        f_out.write(f_in.read())
                    print(f"Saved: {clean_name} ({os.path.getsize(dest)/1024/1024:.2f} MB)")
    except Exception as e:
        print(f"Error fetching {title}: {e}")

print("\nAll Carols Downloaded Successfully!")
