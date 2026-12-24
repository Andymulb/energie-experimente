#!/usr/bin/env python3
"""Looks for things that must not become public. Only the standard library is needed.

usage: python3 tools/check_public.py [file, folder or zip ...]        without names: the whole repository

It finds home folders with a user name, email addresses, keys and passwords, private network addresses, user ids of design platforms, author names in STEP and PDF files,
a cache in .sc files, the name from tools/LICENSE outside the licence files, forbidden files (films, voice recordings, print projects and G-code belong into a release) and files over 50 MB. It also looks inside zip, .3mf, .sc
and .npz files and into the compressed parts of PNG and PDF files. In a folder with git it looks at the files that git knows or would add. Exit code 1 if something was found."""
import io
import os
import pathlib
import re
import subprocess
import sys
import zipfile
import zlib

import slim_sc

ROOT = pathlib.Path(__file__).resolve().parents[1]
CREDIT = "Energiestammtisch Tacherting"
FORBIDDEN = [(r"(^|/)(original|archiv)/", "private folder"), (r"(^|/)voice/", "voice recordings belong into a release"), (r"(^|/)CLAUDE(\.local)?\.md$", "private notes"), (r"(^|/)\.env($|\.)", "file with secrets"),
             (r"\.(pem|key|p12|pfx|keychain)$", "key file"), (r"\.(pkl|pickle)$", "a pickle can run code when it is opened"), (r"\.(gcode|bak|blend\d*|part)$", "working file"),
             (r"(^|/)(__pycache__|node_modules|\.venv|frames\d+)/|\.pyc$|(^|/)\.DS_Store$|(^|/)Thumbs\.db$", "working file")]
ONLY_RELEASE = (r"\.(mp4|mov|webm|mp3|wav|3mf)$", "belongs into a release, not into git")
STRICT = [  # so special that they do not turn up by chance, also searched in binary files
    ("home folder with a user name", rb"/(?:Users|home)/(?!(?:you|name|user|username|me|runner|Shared)\b)[A-Za-z][\w.-]{1,40}/|[A-Z]:\\{1,2}Users\\{1,2}(?!(?:you|name|user|username|Public)\b)[A-Za-z][\w.-]{1,40}\\"),
    ("key or token", rb"\bsk-[A-Za-z0-9_-]{20,}|\bgh[pousr]_[A-Za-z0-9]{30,}|\bgithub_pat_\w{30,}|\bAKIA[0-9A-Z]{16}\b|\bAIza[\w-]{35}|\bxox[abprs]-[\w-]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY"),
    ("user id of a design platform", rb'name="(?:Designer|DesignerUserId|ProfileUserId|ProfileUserName|DesignerCover|DesignProfileId|DesignModelId)"\s*>[^<\s][^<]*'),
    ("printer or account data", rb'"?(?:dev_id|device_id|access_code|user_id|account_id|printer_sn|serial_number|generation_id)"?\s*[=:]\s*"[^"\s]{4,}"')]
TEXT = [
    ("email address", rb"[A-Za-z0-9._%+-]+@(?:[A-Za-z0-9-]+\.)+(?:com|org|net|de|eu|io|info|edu|at|ch|fr|uk|me|cloud|app|dev)\b"),
    ("password or secret", rb"(?i)\b(?:password|passwd|passwort|secret|api_?key|token)\b[\"']?\s*[=:]\s*[\"'][^\"'\s{}$<]{8,}[\"']"),
    ("private network address", rb"\b(?:192\.168\.\d{1,3}\.\d{1,3}|10\.\d{1,3}\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})\b"),
    ("network card address", rb"\b(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}\b")]
IS_TEXT = {".md", ".txt", ".py", ".sh", ".json", ".yml", ".yaml", ".csv", ".srt", ".step", ".stp", ".xml", ".rels", ".model", ".config", ".cff", ".html", ".svg", ""}
NAME = re.search(r"Copyright \(c\) [\d-]+ ([^,\n]+), ", (ROOT / "tools/LICENSE").read_text(encoding="utf-8"))  # stands only in the licence files
if NAME:
    STRICT.append(("name of a person outside the licence files", re.escape(NAME[1].encode())))
STRICT, TEXT = [[(n, re.compile(p)) for n, p in group] for group in (STRICT, TEXT)]
LICENCES = ("LICENSE", "LICENSES.md", "LICENSE.txt")


def streams(name, data):
    """Compressed parts of PNG texts and PDF files, unpacked."""
    if name.endswith(".png"):
        i = 8
        while i + 8 <= len(data):
            size, kind = int.from_bytes(data[i:i + 4], "big"), data[i + 4:i + 8]
            if kind in (b"tEXt", b"iTXt", b"eXIf"):
                yield data[i + 8:i + 8 + size]
            elif kind == b"zTXt":
                yield _unpack(data[i + 8:i + 8 + size].split(b"\0", 1)[-1][1:])
            i += 12 + size
    if name.endswith(".pdf"):
        for m in re.finditer(rb"stream\r?\n", data):
            yield _unpack(data[m.end():])


def _unpack(data):
    try:
        return zlib.decompressobj().decompress(data)
    except zlib.error:
        return b""


def show(hit):
    """Enough to find the place, but not the whole secret."""
    t = hit.decode("utf-8", "replace").strip()
    return t[:12] + "..." if len(t) > 16 else t


def content(name, data, found, depth=0):
    low = name.lower()
    kind = pathlib.PurePosixPath(low).suffix
    if data[:4] == b"PK\x03\x04" and depth < 4:
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                if low.endswith(".sc") and any(n.startswith(slim_sc.DROP) for n in z.namelist()):
                    found.append((name, "holds a cache, run python3 tools/slim_sc.py"))
                for n in z.namelist():
                    if n.endswith("/") or (low.endswith(".sc") and n.startswith(slim_sc.DROP)):
                        continue
                    paths(f"{name}!/{n}", True, found)
                    content(f"{name}!/{n}", z.read(n), found, depth + 1)
        except zipfile.BadZipFile:
            found.append((name, "damaged zip"))
        return
    rules = STRICT + (TEXT if kind in IS_TEXT else [])
    for blob in (data, *streams(low, data)):
        for what, rule in rules:
            if (m := rule.search(blob)) and not (what.startswith("name of a person") and pathlib.PurePosixPath(name).name in LICENCES):
                line = f":{blob.count(bytes([10]), 0, m.start()) + 1}" if kind in IS_TEXT else ""
                found.append((name + line, f"{what}: {show(m[0])}"))
    if kind in (".step", ".stp"):
        head = data[:4000].decode("latin-1")
        if m := re.search(r"FILE_NAME\s*\(\s*'([^']*)'\s*,\s*'[^']*'\s*,\s*\(([^)]*)\)\s*,\s*\(([^)]*)\)", head):
            if re.search(r"[/\\]", re.sub(r"\\X2\\[0-9A-F]*\\X0\\|\\X\\..|\\S\\.", "", m[1])) or re.fullmatch(r"[0-9a-f]{24}(\..*)?", m[1]):
                found.append((name, f"path or id in the STEP header: {m[1][:12]}..."))
            if any(re.sub(r"[\s',]", "", x).lower() not in ("", "unknown", "none", "$", "solidcraft") for x in (m[2], m[3])):
                found.append((name, "author or company in the STEP header"))
    if kind == ".pdf":
        for m in re.finditer(rb"/Author\s*\(([^)]*)\)", data):
            if m[1].strip().lower() not in (b"", b"anonymous", b"unspecified", CREDIT.lower().encode()):
                found.append((name, "author in the PDF"))


def paths(name, release, found):
    for rule, why in FORBIDDEN + ([] if release else [ONLY_RELEASE]):
        if re.search(rule, name.split("!/")[-1], re.I):
            found.append((name, why))


def files(base):
    base = pathlib.Path(base)
    if base.is_file():
        return [base]
    if (base / ".git").exists():
        r = subprocess.run(["git", "-C", str(base), "ls-files", "-z", "--cached", "--others", "--exclude-standard"], capture_output=True, check=True)
        return [base / n for n in sorted(r.stdout.decode().split("\0")) if n and (base / n).is_file()]
    return sorted(p for p in base.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.name != ".DS_Store")  # .gitignore keeps these two out


def look_at(places):
    found = []
    for base in places:
        base = pathlib.Path(base).resolve()
        for f in files(base):
            name = f.relative_to(base).as_posix() if base.is_dir() else f.name
            if not name.lower().endswith(".zip"):
                paths(name, base.is_file(), found)
            if f.stat().st_size > 50 * 2 ** 20 and base.is_dir():
                found.append((name, "over 50 MB"))
            content(name, f.read_bytes(), found)
    return found


def report(found, count):
    for name, why in found:
        print(f"{name}: {why}")
    print(f"check_public: {len(found)} problems" if found else f"check_public: nothing found in {count} {'place' if count == 1 else 'places'}")
    return 1 if found else 0


if __name__ == "__main__":
    if any(a in ("-h", "--help") for a in sys.argv[1:]):
        sys.exit(__doc__)
    targets = [a for a in sys.argv[1:] if os.path.exists(a)] or ([ROOT] if len(sys.argv) == 1 else sys.exit("there is no such file"))
    sys.exit(report(look_at(targets), len(targets)))
