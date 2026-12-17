"""Duyarlı görsel varyantlarını üretir (WebP). Orijinal dosyalara dokunmaz.
Kullanım: python3 tools/make_variants.py   (Pillow gerekir: pip install pillow)
Yeni bir kapak/hero görseli eklediğinizde bir kez çalıştırıp çıktıları commit edin."""
import json, os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "assets")
jobs = []
for f in sorted(os.listdir(os.path.join(A, "media", "kapak"))):
    if f.endswith(".jpg"):
        jobs.append((f"media/kapak/{f}", [800, 1400]))
for f in sorted(os.listdir(os.path.join(A, "media", "hero"))):
    if f.endswith(".jpg"):
        jobs.append((f"media/hero/{f}", [None]))          # aynı boyutta WebP
jobs.append(("brand/logo-light.png", [480]))
manifest = {}
for rel, widths in jobs:
    src = os.path.join(A, rel); base, ext = os.path.splitext(src)
    im = Image.open(src)
    entry = manifest.setdefault(rel, {"w": im.width, "h": im.height, "webp": []})
    for w in widths:
        out = f"{base}-{w}.webp" if w else f"{base}.webp"
        x = im if not w or im.width <= w else im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        entry["webp"].append([os.path.relpath(out, A), x.width])
        if os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(src):
            continue
        if ext == ".png":
            x.save(out, "WEBP", quality=90, method=6)
            x.save(f"{base}-{w}.png", optimize=True)
        else:
            x.convert("RGB").save(out, "WEBP", quality=80, method=6)
        print(out.replace(ROOT + "/", ""), os.path.getsize(out) // 1024, "KB")

with open(os.path.join(A, "media", "variants.json"), "w") as f:
    json.dump(manifest, f, indent=1)
print("variants.json:", len(manifest), "kaynak")
