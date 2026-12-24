#!/usr/bin/env python3
"""Finds the programs and fonts that the scripts need, on macOS, Windows and Linux. Only the standard library is needed.

usage: python3 tools/find_apps.py          shows what was found

Every place can be set by hand with an environment variable. It wins over the search:
  SOLIDCRAFT_CLI   the program solidcraft-cli (comes with SolidCraft)
  BAMBU_STUDIO     the program of Bambu Studio
  BAMBU_PROFILES   its folder resources/profiles/BBL
  BAMBU_PRESETS    the folder with your own presets, named "user"
  BLENDER          the program of Blender 4.4
  KIT_FONT, KIT_FONT_BOLD   TrueType fonts for pictures and PDF sheets (standard: Inter, in animations/lib/font/)
  ANIM_FONT        font for the films (standard: Inter, in animations/lib/font/)
After the variable the search looks at the PATH, then at the usual folders. Used and tested on macOS. The places for Windows and Linux are not tested,
so tell us if one is wrong."""
import glob
import os
import pathlib
import shutil
import sys

HOME = pathlib.Path.home()
MAC, WINDOWS = sys.platform == "darwin", os.name == "nt"
FONTS = pathlib.Path(__file__).resolve().parents[1] / "animations/lib/font"
NICE = ["nice", "-n", "10"] if shutil.which("nice") else []  # put in front of a command: run it with low priority where that exists


def _windows(*ends):
    roots = [os.environ.get(k) for k in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA")]
    return [os.path.join(r, *mid, e) for r in roots if r for mid in ((), ("Programs",)) for e in ends]


def _find(name, variable, commands, places):
    """The program as text, or None."""
    own = os.environ.get(variable)
    if own:
        if pathlib.Path(own).expanduser().is_file():
            return str(pathlib.Path(own).expanduser())
        if shutil.which(own):
            return shutil.which(own)
        raise SystemExit(f"{variable} is set to {own}, but there is no program")
    for c in commands:
        if shutil.which(c):
            return shutil.which(c)
    for p in places:
        for hit in sorted(glob.glob(str(pathlib.Path(p).expanduser())), reverse=True):  # the newest version first
            if os.path.isfile(hit):
                return hit
    return None


def _need(path, name, variable, url):
    if not path:
        raise SystemExit(f"{name} was not found. Install it ({url}) or set the environment variable {variable} to the program.")
    return path


def solidcraft(need=True):
    places = (["/Applications/SolidCraft.app/Contents/MacOS/solidcraft-cli", "~/Applications/SolidCraft.app/Contents/MacOS/solidcraft-cli"] if MAC else
              _windows(r"SolidCraft\solidcraft-cli.exe") if WINDOWS else
              ["~/.local/bin/solidcraft-cli", "/usr/lib/solidcraft/solidcraft-cli", "/opt/SolidCraft/solidcraft-cli", "/opt/solidcraft/solidcraft-cli"])
    p = _find("SolidCraft", "SOLIDCRAFT_CLI", ["solidcraft-cli"], places)
    return _need(p, "SolidCraft", "SOLIDCRAFT_CLI", "https://github.com/tangency-labs/solidcraft") if need else p


def bambu(need=True):
    places = (["/Applications/BambuStudio.app/Contents/MacOS/BambuStudio", "~/Applications/BambuStudio.app/Contents/MacOS/BambuStudio"] if MAC else
              _windows(r"Bambu Studio\bambu-studio.exe") if WINDOWS else
              ["~/Applications/Bambu*Studio*.AppImage", "/opt/BambuStudio/bambu-studio", "/opt/bambu-studio/bambu-studio", "/usr/lib/bambu-studio/bambu-studio"])
    p = _find("Bambu Studio", "BAMBU_STUDIO", ["bambu-studio", "BambuStudio"], places)
    return _need(p, "Bambu Studio", "BAMBU_STUDIO", "https://bambulab.com/en/download/studio") if need else p


def bambu_profiles(need=True):
    """Folder with the printer, process and filament profiles that come with Bambu Studio."""
    own = os.environ.get("BAMBU_PROFILES")
    program = bambu(need=False)
    places = [own] if own else []
    if program:
        home = pathlib.Path(program).resolve().parent
        places += [home.parent / "Resources/profiles/BBL", home / "resources/profiles/BBL", home.parent / "resources/profiles/BBL", home.parent / "share/BambuStudio/profiles/BBL"]
    if not MAC and not WINDOWS:
        places += ["/usr/share/BambuStudio/profiles/BBL", "/opt/bambu-studio/resources/profiles/BBL"]
    places.append(bambu_presets().parent / "system/BBL")  # an unpacked copy that Bambu Studio keeps beside your own presets
    for p in map(pathlib.Path, places):
        if (p / "machine").is_dir():
            return p
    if need:
        raise SystemExit("The profiles of Bambu Studio were not found. Set BAMBU_PROFILES to its folder resources/profiles/BBL.")


def bambu_presets():
    """Folder with your own presets. It may not exist."""
    if os.environ.get("BAMBU_PRESETS"):
        return pathlib.Path(os.environ["BAMBU_PRESETS"])
    base = HOME / "Library/Application Support" if MAC else pathlib.Path(os.environ.get("APPDATA") or HOME) if WINDOWS else pathlib.Path(os.environ.get("XDG_CONFIG_HOME") or HOME / ".config")
    return base / "BambuStudio/user"


def blender(need=True):
    places = (["/Applications/Blender.app/Contents/MacOS/Blender", "~/Applications/Blender.app/Contents/MacOS/Blender"] if MAC else
              _windows(r"Blender Foundation\Blender 4.4\blender.exe", r"Blender Foundation\Blender*\blender.exe") if WINDOWS else
              ["/snap/bin/blender", "/opt/blender*/blender", "~/blender*/blender"])
    p = _find("Blender", "BLENDER", ["blender"], places)
    return _need(p, "Blender", "BLENDER", "https://www.blender.org/download/releases/4-4/") if need else p


def font(bold=False):
    """A TrueType font with umlauts as text. Inter comes with this repository, so pictures and sheets look the same everywhere."""
    own = os.environ.get("KIT_FONT_BOLD" if bold else "KIT_FONT")
    b = "Bold" if bold else ""
    places = [own, FONTS / f"Inter-{b or 'Regular'}.ttf", f"/System/Library/Fonts/Supplemental/Arial{' Bold' if bold else ''}.ttf",
              os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts", "arialbd.ttf" if bold else "arial.ttf"),
              f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if bold else ''}.ttf", f"/usr/share/fonts/truetype/liberation/LiberationSans-{b or 'Regular'}.ttf"]
    for p in places:
        if p and os.path.isfile(p):
            return str(p)
    raise SystemExit("No font was found. Set KIT_FONT and KIT_FONT_BOLD to two TrueType files.")


def film_font():
    """The font for the texts in the films. A variable font, so that one file holds all weights."""
    return os.environ.get("ANIM_FONT") or str(FONTS / "Inter.woff2")


if __name__ == "__main__":
    for title, value in (("SolidCraft", solidcraft(False)), ("Bambu Studio", bambu(False)), ("its profiles", bambu_profiles(False)), ("Blender", blender(False)),
                         ("ffmpeg", shutil.which("ffmpeg")), ("uv", shutil.which("uv")), ("font", font()), ("bold font", font(True)), ("film font", film_font())):
        print(f"{title:13} {value or 'not found'}")
