"""Build the copy of the site served at dive.buddycheck.dev.

The YouTube channels link to that copy, so it must not carry Eric's name. The
source files stay as they are: this copies the staged site and swaps the few
places that name him, then fails if any name is left in any file.

    python scripts/build_buddycheck.py _site _site-buddycheck
"""
import json
import re
import shutil
import sys
from pathlib import Path

HOST = "https://dive.buddycheck.dev"
LABEL = "Scuba Sessions"
NAME = re.compile(rb"backman|\beric", re.IGNORECASE)
# Search engines would list this copy beside the original, which shows the name.
NOINDEX = '<meta name="robots" content="noindex">'


def swap(path, pairs):
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        if old not in text:
            raise SystemExit(f"{path}: expected text not found: {old!r}")
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")


def find_names(root):
    return [f"{p.relative_to(root)}: {m.group().decode()}"
            for p in sorted(root.rglob("*")) if p.is_file()
            for m in NAME.finditer(p.read_bytes())]


def build(src, out):
    if out.exists():
        raise SystemExit(f"{out} already exists; remove it first")
    shutil.copytree(src, out)
    robots = ("<head>", f"<head>\n  {NOINDEX}")
    swap(out / "index.html", [
        ("<title>Eric's Dive Map</title>", f"<title>{LABEL} Dive Map</title>"),
        ("<h1>Eric's <span>", f"<h1>{LABEL} <span>"),
        robots,
    ])
    swap(out / "how/index.html", [("https://dives.ericbackman.com", HOST), robots])

    path = out / "data/dives.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["diver"]["name"] = LABEL
    data["breathing"].pop("_comment", None)
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    left = find_names(out)
    if left:
        raise SystemExit("Name still in the buddycheck copy:\n" + "\n".join(left))
    print(f"{out}: built, no names found")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    build(Path(sys.argv[1]), Path(sys.argv[2]))
