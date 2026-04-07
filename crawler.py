import os
import re
import urllib.request
import urllib.error

base_url = "https://controlhub.top/vortexseries/"
assets_dir = "/home/ireddragonicy/Data/projects/controlhub_vortexseries/assets"

def download(path):
    url = base_url + path
    dest = os.path.join(assets_dir, path)
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    try:
        urllib.request.urlretrieve(url, dest)
        print(f"Downloaded: {path}")
    except Exception as e:
        if os.path.exists(dest):
            os.remove(dest)

paths_to_try = set()

# Read JS/CSS
for root, dirs, files in os.walk(assets_dir):
    for f in files:
        if f.endswith('.js') or f.endswith('.css'):
            content = open(os.path.join(root, f), 'r', encoding='utf-8', errors='ignore').read()
            matches = re.findall(r'(?:img|lang|fonts|assets)/[a-zA-Z0-9_/-]+\.(?:png|jpg|jpeg|json|css|ttf|woff|woff2|ico|svg)', content)
            paths_to_try.update(matches)

# Add common ones based on logs
for i in range(1, 20):
    for mode in ['light', 'dark']:
        for state in ['default', 'active']:
            paths_to_try.add(f"img/{mode}/global/{state}/img{i}.png")
            paths_to_try.add(f"img/{mode}/login/{state}/img{i}.png")
            
        paths_to_try.add(f"img/{mode}/login/default/add.png")
        paths_to_try.add(f"img/{mode}/global/logo.png")
        paths_to_try.add(f"img/{mode}/global/max_bg.png")
        paths_to_try.add(f"img/{mode}/global/min_bg.png")
        paths_to_try.add(f"img/{mode}/global/close.png")
        paths_to_try.add(f"img/{mode}/global/min.png")

for i in range(1, 20):
    paths_to_try.add(f"img/devices/mouse/{i}.png")
    paths_to_try.add(f"img/devices/keyboard/{i}.png")
    
for val in [1000, 2000, 4000, 8000]:
    paths_to_try.add(f"img/common/{val}.png")

for lang in ['en', 'id', 'zh', 'zh-CN', 'zh-TW']:
    paths_to_try.add(f"lang/{lang}.json")

print(f"Checking {len(paths_to_try)} possible file paths...")

for path in sorted(paths_to_try):
    download(path)
    
print("Done crawling.")
