"""Print time, filament and support share of every plate in a Bambu Studio command-line output folder.
usage: python3 sliceinfo.py FOLDER [...]"""
import pathlib
import re
import sys

UNITS = {"d": 86400, "h": 3600, "m": 60, "s": 1}


def plate(gcode):
    head, used, feature = {}, {}, None
    with open(gcode, errors="ignore") as f:
        for line in f:
            if line.startswith("; "):
                if m := re.match(r"; (total layer number|total filament weight \[g\]|max_z_height)\s*[:=]\s*(.*)", line):
                    head.setdefault(m[1], m[2].strip())
                if m := re.search(r"model printing time: ([^;]+); total estimated time: (.+)", line):
                    head["time"] = m[2].strip()
                if m := re.match(r"; FEATURE: (.+)", line):
                    feature = m[1].strip()
            elif feature and line[:3] in ("G1 ", "G2 ", "G3 ") and (m := re.search(r" E(-?[\d.]+)", line)):
                if float(m[1]) > 0 and (" X" in line or " Y" in line):
                    used[feature] = used.get(feature, 0) + float(m[1])
    seconds = sum(int(n) * UNITS[u] for n, u in re.findall(r"(\d+)([dhms])", head.get("time", "")))
    grams = sum(float(x) for x in head.get("total filament weight [g]", "0").split(",") if x.strip())
    return seconds, grams, head, used


def main():
    for folder in map(pathlib.Path, sys.argv[1:]):
        print("==", folder.name)
        hours = weight = 0
        for g in sorted(folder.glob("plate_*.gcode"), key=lambda p: int(re.findall(r"\d+", p.stem)[0])):
            seconds, grams, head, used = plate(g)
            total = sum(used.values()) or 1
            support = 100 * sum(v for k, v in used.items() if "upport" in k) / total
            top = ", ".join(f"{k} {100 * v / total:.0f}%" for k, v in sorted(used.items(), key=lambda t: -t[1])[:5])
            print(f"  {g.stem}: {seconds / 3600:5.2f} h  {grams:6.1f} g  layers {head.get('total layer number')}"
                  f"  height {head.get('max_z_height')}  support {support:.0f}%  {top}")
            hours += seconds / 3600
            weight += grams
        print(f"  TOTAL {hours:.2f} h, {weight:.0f} g")


if __name__ == "__main__":
    main()
