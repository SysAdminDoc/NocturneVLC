"""Build the project icon set from the chosen logo.

usage: python tools/icons.py [design/logo/emblem.png]

Writes icon.png (1024), icon.ico (16 to 256) and assets/icons/icon-<size>.png. Stray alpha below 12 is
cleared first so the transparent area is truly empty, then the mark is centered on a square canvas.
"""
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SIZES = (16, 24, 32, 48, 64, 128, 256, 512)


def main() -> int:
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "design" / "logo" / "emblem.png"
    im = Image.open(src).convert("RGBA")
    alpha = im.getchannel("A").point(lambda v: 0 if v < 12 else v)
    im.putalpha(alpha)
    box = alpha.getbbox()
    mark = im.crop(box)
    side = round(max(mark.size) * 1.04)
    square = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    square.alpha_composite(mark, ((side - mark.width) // 2, (side - mark.height) // 2))
    out = ROOT / "assets" / "icons"
    out.mkdir(parents=True, exist_ok=True)
    for s in SIZES:
        square.resize((s, s), Image.LANCZOS).save(out / f"icon-{s}.png", optimize=True)
    square.resize((1024, 1024), Image.LANCZOS).save(ROOT / "icon.png", optimize=True)
    square.resize((256, 256), Image.LANCZOS).save(ROOT / "icon.ico", sizes=[(s, s) for s in SIZES if s <= 256])
    print(f"icons from {src.name}: {len(SIZES)} sizes, icon.png, icon.ico")
    return 0


if __name__ == "__main__":
    sys.exit(main())
