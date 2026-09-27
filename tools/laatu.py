"""Flag overexposed and blurry frames. Reports only; never deletes or moves files.

Exposure: share of pixels with luma >= 250 (clipped highlights) and mean luma.
Sharpness: variance of the Laplacian on a 1600 px wide grayscale copy. The value
depends on scene detail, so compare frames of the same subject/lens, not across
scenes. A frame well below the median of its group is a blur candidate.

Usage: .venv/bin/python tools/laatu.py [photos-dir]
"""
import statistics
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

CLIP_LEVEL = 250
CLIP_WARN = 0.02      # over 2 % of the frame blown out
BLUR_RATIO = 0.5      # under half of the group median


def measure(path):
    im = ImageOps.exif_transpose(Image.open(path))
    im.draft("L", (1600, 1600))
    gray = im.convert("L")
    gray.thumbnail((1600, 1600))
    a = np.asarray(gray, dtype=np.float32)
    lap = a[1:-1, :-2] + a[1:-1, 2:] + a[:-2, 1:-1] + a[2:, 1:-1] - 4 * a[1:-1, 1:-1]
    return {
        "clipped": float((a >= CLIP_LEVEL).mean()),
        "mean": float(a.mean()),
        "sharp": float(lap.var()),
    }


def main(base):
    groups = {}
    for path in sorted(base.glob("*/*/*.JPG")):
        groups.setdefault(path.parent, []).append((path, measure(path)))
    for group, rows in groups.items():
        median = statistics.median(r["sharp"] for _, r in rows)
        print(f"\n{group.relative_to(base)}  (terävyyden mediaani {median:.0f})")
        for path, r in rows:
            flags = []
            if r["clipped"] > CLIP_WARN:
                flags.append("YLIVALOTUS")
            if len(rows) > 1 and r["sharp"] < BLUR_RATIO * median:
                flags.append("EPÄTARKKA?")
            print(f"  {path.name}  puhki {r['clipped']*100:5.1f} %  keskiarvo {r['mean']:5.1f}  "
                  f"terävyys {r['sharp']:7.0f}  {' '.join(flags)}")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "photos")
