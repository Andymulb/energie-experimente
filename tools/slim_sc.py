#!/usr/bin/env python3
"""Takes the cache out of SolidCraft designs. Only the standard library is needed.

usage: python3 tools/slim_sc.py [--check] [design.sc ...]        without names: every .sc file of the repository

A .sc file is a zip. document.json holds the whole design, cache/ only holds finished shapes that SolidCraft calculates again when it opens the file. Without the cache
a design has a few kilobytes instead of many megabytes. SolidCraft fills the cache at every save, so run this before every commit.
--check changes nothing and ends with exit code 1 if a design still holds a cache."""
import os
import pathlib
import sys
import zipfile

DROP = ("cache/", "preview", "thumbnail")  # everything else stays, also files that a later version of SolidCraft may add
ROOT = pathlib.Path(__file__).resolve().parents[1]


def extra(path):
    """Names in the file that belong to the cache or a preview."""
    with zipfile.ZipFile(path) as z:
        names = set(z.namelist())
    if "document.json" not in names:
        raise SystemExit(f"{path}: this is not a SolidCraft design, document.json is missing")
    return sorted(n for n in names if n.startswith(DROP))


def slim(source, target=None):
    """Writes the design without its cache. The same design always gives the same bytes. Returns (old size, new size)."""
    source, target = pathlib.Path(source), pathlib.Path(target or source)
    drop = set(extra(source))
    part = target.with_name(target.name + ".part")
    with zipfile.ZipFile(source) as a, zipfile.ZipFile(part, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as b:
        for name in sorted(set(a.namelist()) - drop):
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.compress_type, info.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            b.writestr(info, a.read(name))
    old = source.stat().st_size
    os.replace(part, target)
    return old, target.stat().st_size


def main():
    only_check = "--check" in sys.argv
    files = [pathlib.Path(a) for a in sys.argv[1:] if not a.startswith("-")] or sorted(p for p in ROOT.rglob("*.sc") if ".git" not in p.parts)
    bad = 0
    for f in files:
        rest = extra(f)
        if not rest:
            print(f"{f.name}: slim")
        elif only_check:
            bad += 1
            print(f"{f.name}: holds {len(rest)} cache files, run python3 tools/slim_sc.py")
        else:
            old, new = slim(f)
            print(f"{f.name}: {old / 1e6:.1f} MB -> {new / 1e3:.0f} KB")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
