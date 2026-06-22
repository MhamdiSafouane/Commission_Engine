import urllib.request
import os

# Font files for Bootstrap Icons
font_files = {
    "static/css/fonts/bootstrap-icons.woff2": "https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.0/font/fonts/bootstrap-icons.woff2",
    "static/css/fonts/bootstrap-icons.woff": "https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.0/font/fonts/bootstrap-icons.woff"
}

os.makedirs("static/css/fonts", exist_ok=True)

for path, url in font_files.items():
    print(f"Downloading {url}...")
    try:
        urllib.request.urlretrieve(url, path)
        print("Success!")
    except Exception as e:
        print(f"Failed: {e}")
