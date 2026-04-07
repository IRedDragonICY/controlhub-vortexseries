import os
import re
import urllib.request
import subprocess

base_url = "https://controlhub.top/vortexseries/"
project_dir = "/home/ireddragonicy/Data/projects/controlhub-vortexseries"
assets_dir = os.path.join(project_dir, "assets")

def download(path):
    # Hilangkan tanda '?' beserta string di belakangnya (seperti ?t=123) untuk nama file lokal
    clean_path = path.split('?')[0]
    url = base_url + path
    dest = os.path.join(assets_dir, clean_path)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    try:
        urllib.request.urlretrieve(url, dest)
        print(f"Downloaded: {clean_path}")
        return True
    except Exception as e:
        if os.path.exists(dest):
            os.remove(dest)
        return False

print("Fetching latest index.html...")
download("index.html")

# Read index.html to find the latest CSS and JS bundles
try:
    with open(os.path.join(assets_dir, "index.html"), "r", encoding="utf-8") as f:
        html_content = f.read()
        
    # Extract asset paths like assets/index-Cc9dPVmA.css or assets/index-kVq-F6nN.js
    bundle_paths = re.findall(r'assets/index-[a-zA-Z0-9_-]+\.(?:css|js)', html_content)
    for bp in bundle_paths:
        download(bp)
except Exception as e:
    print(f"Error parsing index.html: {e}")

paths_to_try = set()

# Read all JS/CSS to find hidden assets and CLEAN UP query parameters automatically
for root, dirs, files in os.walk(assets_dir):
    for f in files:
        if f.endswith('.js') or f.endswith('.css'):
            file_path = os.path.join(root, f)
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
                    content = file.read()
                
                # Match paths with optional query parameters e.g., font.ttf?t=123
                matches = re.findall(r'(?:img|lang|fonts|assets)/[a-zA-Z0-9_/-]+\.(?:png|jpg|jpeg|json|css|ttf|woff|woff2|ico|svg)(?:\?[a-zA-Z0-9_=-]+)?', content)
                
                modified = False
                for match in matches:
                    clean_path = match.split('?')[0]
                    # Kita ingin mendownload path yang sudah bersih
                    paths_to_try.add(clean_path)
                    
                    # Jika ada query parameter (?), replace isi file CSS/JS dengan path yang bersih
                    if '?' in match:
                        content = content.replace(match, clean_path)
                        modified = True
                        
                if modified:
                    with open(file_path, 'w', encoding='utf-8') as file:
                        file.write(content)
                    print(f"Cleaned query parameters in: {f}")
            except Exception as e:
                print(f"Error processing {f}: {e}")

# Add common UI images dynamically loaded by JS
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
        paths_to_try.add(f"img/{mode}/global/battery.png")
        paths_to_try.add(f"img/{mode}/global/mouse.png")
        paths_to_try.add(f"img/{mode}/global/keyboard.png")

for i in range(1, 20):
    paths_to_try.add(f"img/devices/mouse/{i}.png")
    paths_to_try.add(f"img/devices/keyboard/{i}.png")
    paths_to_try.add(f"img/common/color/{i}.png")
    
for val in [1000, 2000, 4000, 8000]:
    paths_to_try.add(f"img/common/{val}.png")

paths_to_try.add("img/common/melange.png")

for lang in ['en', 'id', 'zh', 'zh-CN', 'zh-TW']:
    paths_to_try.add(f"lang/{lang}.json")

# Mandatory Root configurations
paths_to_try.add("cfg.json")
paths_to_try.add("sensor.json")
paths_to_try.add("root.css")
paths_to_try.add("logo.ico")

print(f"Checking {len(paths_to_try)} possible file paths for offline synchronization...")

for path in sorted(paths_to_try):
    dest = os.path.join(assets_dir, path)
    if not (os.path.exists(dest) and os.path.getsize(dest) > 0):
        download(path)
    
print("Assets synced. Rebuilding Rust application to embed new assets...")
os.system(f"touch {os.path.join(project_dir, 'src/main.rs')}")
subprocess.run(["cargo", "build", "--release"], cwd=project_dir, check=True)
print("Update complete! You can run your controlhub-vortexseries app.")