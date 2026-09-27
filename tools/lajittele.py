"""Sort camera JPEGs into photos/<lens>/<role>/ by Nikon maker note lens data.

Originals in testikuvat/ are never modified; files are copied. NEF files stay put.
Usage: .venv/bin/python tools/lajittele.py [--dry-run]
"""
import json
import shutil
import sys
from pathlib import Path

import exif_nikon

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "testikuvat"
TARGET = ROOT / "photos"


def main(dry_run):
    config = json.loads((ROOT / "luokitus.json").read_text())
    by_lens = {tuple(v["exif_lens"]): k for k, v in config["objektiivit"].items()}
    roles = config["roolit"]
    unknown = []
    for path in sorted(SOURCE.glob("*.JPG")):
        info = exif_nikon.read(path)
        lens_dir = by_lens.get(tuple(info["lens"] or []))
        if lens_dir is None:
            unknown.append((path.name, info["lens"]))
            continue
        role = roles.get(path.name, "maisema")
        dest = TARGET / lens_dir / role / path.name
        print(f"{path.name}  {lens_dir:24} {role:12} {info['focal']:>5.0f} mm  f/{info['aperture']:g}  "
              f"{exif_nikon.shutter_text(info['exposure'])}  ISO {info['iso']}")
        if not dry_run and not dest.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, dest)
    for name, lens in unknown:
        print(f"TUNTEMATON OBJEKTIIVI: {name} {lens}", file=sys.stderr)
    return 1 if unknown else 0


if __name__ == "__main__":
    sys.exit(main("--dry-run" in sys.argv))
