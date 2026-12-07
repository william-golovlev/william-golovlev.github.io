"""Make a .webp copy of every PNG in assets/blog-images that doesn't have one yet.
The Articles page and post headers use the .webp when it exists (smaller, faster); link previews keep the PNG.
Run: python _scripts/webp.py   (needs Pillow: pip install pillow)"""
from pathlib import Path
from PIL import Image

folder = Path(__file__).resolve().parent.parent / "assets" / "blog-images"
for png in sorted(folder.glob("*.png")):
    out = png.with_suffix(".webp")
    if out.exists():
        continue
    Image.open(png).save(out, "WEBP", quality=82, method=6)
    if out.stat().st_size >= png.stat().st_size:  # not smaller (flat art): keep the PNG only
        out.unlink()
        continue
    print(f"{png.name}: {png.stat().st_size // 1024} KB -> {out.name}: {out.stat().st_size // 1024} KB")
