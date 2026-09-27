"""Check the built site: every local src/href in _site/index.html must exist,
and no URL may be absolute (the site must work under a project subpath).

Usage: python tools/tarkista.py   (exit code 1 on problems)
"""
import re
import sys
from pathlib import Path
from urllib.parse import unquote

SITE = Path(__file__).resolve().parent.parent / "_site"


def main():
    page = (SITE / "index.html").read_text()
    urls = set(re.findall(r'(?:src|href|data-original)="([^"]+)"', page))
    problems = []
    for url in sorted(urls):
        if url.startswith("#"):
            continue
        if url.startswith(("/", "http:", "https:", "//")):
            problems.append(f"absoluuttinen osoite: {url}")
        elif not (SITE / unquote(url)).is_file():
            problems.append(f"puuttuu: {url}")
    anchors = set(re.findall(r'href="#([^"]+)"', page)) - {""}
    ids = set(re.findall(r'id="([^"]+)"', page))
    problems += [f"ankkuri ilman kohdetta: #{a}" for a in sorted(anchors - ids)]
    for p in problems:
        print(p)
    print(f"{len(urls)} osoitetta tarkistettu, {len(problems)} ongelmaa")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
