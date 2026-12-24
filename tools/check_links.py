#!/usr/bin/env python3
"""Checks the links in all Markdown files that point to files or headings of this repository. Web links are not opened. Only the standard library is needed.
usage: python3 tools/check_links.py"""
import pathlib
import re
import sys
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parents[1]


def anchors(path):
    """The names that GitHub gives to the headings of a page."""
    out, seen = set(), {}
    for h in re.findall(r"^#{1,6}\s+(.+?)\s*#*$", re.sub(r"^```.*?^```", "", path.read_text(encoding="utf-8"), flags=re.M | re.S), re.M):
        h = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", h)
        s = re.sub(r"[^\w\- ]", "", h.lower().replace("`", "")).replace(" ", "-")
        n = seen.get(s, 0)
        seen[s] = n + 1
        out.add(s if not n else f"{s}-{n}")
    return out


count, bad = 0, []
for page in sorted(p for p in ROOT.rglob("*.md") if not {".git", "node_modules", ".venv"} & set(p.parts)):
    text = page.read_text(encoding="utf-8")
    text = re.sub(r"^```.*?^```", lambda m: "\n" * m[0].count("\n"), text, flags=re.M | re.S)
    found = [(m.start(), m[1]) for m in re.finditer(r"\]\(\s*<?([^)\s>]+(?: [^)\s>\"]+)*)>?(?:\s+\"[^\"]*\")?\s*\)", text)] + [(m.start(), m[1]) for m in re.finditer(r"(?:src|href)=\"([^\"]+)\"", text)]
    for at, link in found:
        if re.match(r"[a-z][a-z0-9+.-]*:|//", link):
            continue
        count += 1
        name, _, mark = urllib.parse.unquote(link).partition("#")
        target = (ROOT / name.lstrip("/") if name.startswith("/") else page.parent / name).resolve() if name else page
        where = f"{page.relative_to(ROOT)}:{text.count(chr(10), 0, at) + 1}"
        if not target.exists() or ROOT not in (target, *target.parents):
            bad.append(f"{where}: {link} does not exist")
        elif mark and target.suffix == ".md" and mark not in anchors(target):
            bad.append(f"{where}: {link}, there is no such heading")
print("\n".join(bad + [f"check_links: {count} local links, {len(bad)} broken"]))
sys.exit(1 if bad else 0)
