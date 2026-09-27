"""Build the static demo site into _site/ from photos/ and luokitus.json.

Steps: scan photos/<lens>/<role>/*.JPG -> manifest.json -> previews -> index.html.
Originals are copied (hard-linked when possible) unchanged. All URLs are relative,
so the site works under a GitHub Pages project path.

Usage: python tools/rakenna.py
"""
import html
import json
import os
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exif_nikon  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PHOTOS = ROOT / "photos"
SITE = ROOT / "_site"
TEMPLATE = ROOT / "site"
SIZES = {"thumb": 900, "large": 2400}
SHOWN_ROLES = ["maisema", "paperitesti", "klaffi"]
ROLE_TITLES = {"maisema": "Maisemakuvat", "paperitesti": "Paperitesti"}


def caption(info, manual):
    """EXIF first; manual values from luokitus.json fill in what a non-CPU lens does not record."""
    parts = []
    focal = info["focal"] or manual.get("polttovali")
    if focal:
        parts.append(f"{focal:g} mm")
    if info["aperture"]:
        parts.append(f"f/{info['aperture']:g}".replace(".", ","))
    elif manual.get("aukko"):
        parts.append(manual["aukko"])
    if info["exposure"]:
        parts.append(exif_nikon.shutter_text(info["exposure"]))
    if info["iso"]:
        parts.append(f"ISO {info['iso']}")
    return " · ".join(parts)


def build_manifest(config):
    lenses = []
    for key, meta in config["objektiivit"].items():
        groups = {}
        for role in SHOWN_ROLES:
            files = sorted((PHOTOS / key / role).glob("*.JPG"))
            items = []
            for path in files:
                info = exif_nikon.read(path)
                with Image.open(path) as im:
                    w, h = ImageOps.exif_transpose(im).size
                items.append({
                    "file": path.name,
                    "original": f"photos/{key}/{role}/{path.name}",
                    "thumb": f"esikatselu/thumb/{key}/{path.name}",
                    "large": f"esikatselu/large/{key}/{path.name}",
                    "width": w,
                    "height": h,
                    "caption": caption(info, meta.get("kasin", {})),
                    "datetime": info["datetime"],
                })
            if items:
                groups[role] = items
        lenses.append({"key": key, "nimi": meta["nimi"], "kuvaus": meta.get("kuvaus", ""), "kuvat": groups})
    return {"objektiivit": lenses}


def link_or_copy(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        return
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def make_previews(manifest):
    for lens in manifest["objektiivit"]:
        for items in lens["kuvat"].values():
            for item in items:
                src = ROOT / item["original"]
                link_or_copy(src, SITE / item["original"])
                for size_name, edge in SIZES.items():
                    dst = SITE / item[size_name]
                    if dst.exists():
                        continue
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    with Image.open(src) as im:
                        im.draft("RGB", (edge, edge))
                        im = ImageOps.exif_transpose(im).convert("RGB")
                        im.thumbnail((edge, edge), Image.LANCZOS)
                        im.save(dst, "JPEG", quality=82 if size_name == "thumb" else 88, progressive=True)


def figure(item, lens_name):
    e = html.escape
    ratio = f"{item['width']} / {item['height']}"
    return (
        f'<figure>'
        f'<a class="kuva" href="{e(item["large"])}" data-original="{e(item["original"])}" '
        f'data-caption="{e(lens_name)} — {e(item["caption"])}">'
        f'<img src="{e(item["thumb"])}" alt="{e(lens_name)}, {e(item["caption"])}" '
        f'loading="lazy" style="aspect-ratio: {ratio}"></a>'
        f'<figcaption><span>{e(item["caption"])}</span>'
        f'<a href="{e(item["original"])}">Avaa alkuperäinen JPEG</a></figcaption>'
        f'</figure>'
    )


def render(manifest):
    e = html.escape
    nav, sections = [], []
    for n, lens in enumerate(manifest["objektiivit"], 1):
        if not lens["kuvat"]:
            continue
        num = f"{n:02d}"
        nav.append(f'<li><a href="#{lens["key"]}"><b>{num}</b> {e(lens["nimi"])}</a></li>')
        body = []
        for role in ("maisema", "paperitesti"):
            items = lens["kuvat"].get(role)
            if items:
                body.append(f'<h3>{ROLE_TITLES[role]}</h3><div class="ruudukko">'
                            + "".join(figure(i, lens["nimi"]) for i in items) + "</div>")
        klaffi = lens["kuvat"].get("klaffi", [])
        if klaffi:
            links = ", ".join(f'<a href="{e(i["original"])}">{e(i["file"])}</a>' for i in klaffi)
            body.append(f'<p class="tunniste">Sarjan tunniste: {links}</p>')
        sections.append(
            f'<section id="{lens["key"]}"><header><span class="nro">{num}</span>'
            f'<h2>{e(lens["nimi"])}</h2><p>{e(lens["kuvaus"])}</p></header>{"".join(body)}</section>'
        )
    page = (TEMPLATE / "index.template.html").read_text()
    return page.replace("{{NAV}}", "\n".join(nav)).replace("{{SECTIONS}}", "\n".join(sections))


def main():
    config = json.loads((ROOT / "luokitus.json").read_text())
    manifest = build_manifest(config)
    SITE.mkdir(exist_ok=True)
    make_previews(manifest)
    for name in ("tyyli.css", "katselin.js"):
        shutil.copy2(TEMPLATE / name, SITE / name)
    (SITE / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1))
    (SITE / "index.html").write_text(render(manifest))
    (SITE / ".nojekyll").touch()
    count = sum(len(v) for lens in manifest["objektiivit"] for v in lens["kuvat"].values())
    print(f"Valmis: {count} kuvaa -> {SITE.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
