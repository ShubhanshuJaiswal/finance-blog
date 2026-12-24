"""Save an Unsplash photo for a post, cropped to 1500x1000.
Usage: python3 -B confessions/scripts/photo.py <photo id such as 1609523235157-e8df446242ab> <file name without .jpg>
Only free Unsplash photos, never Unsplash+ (plus.unsplash.com).
"""
import pathlib, subprocess, sys, tempfile
from PIL import Image, ImageOps
pid, name = sys.argv[1].removeprefix("photo-"), sys.argv[2]
out = pathlib.Path(__file__).resolve().parent.parent / "images" / f"{name}.jpg"
with tempfile.NamedTemporaryFile(suffix=".jpg") as t:
    subprocess.run(["curl", "-sfm", "60", "-o", t.name, f"https://images.unsplash.com/photo-{pid}?w=1800&q=85&fm=jpg"], check=True)
    ImageOps.fit(Image.open(t.name).convert("RGB"), (1500, 1000), Image.LANCZOS).save(out, quality=82, progressive=True)
print(out)
