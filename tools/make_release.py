#!/usr/bin/env python3
"""Packs one zip per kit for a release. Only the standard library is needed.

usage: python3 tools/make_release.py OUTDIR [--projects DIR] [--only steam-boat-kit]

Every zip holds the print project (.3mf), all STL and STEP files, the PDF sheet if there is one, a short README and the licence, all with plain ASCII names.
The .3mf files are not in git. Build them first with tools/update.py or tools/make_project.py. The steam boat has a second one with a pause, from dampfboot/project.py --pause. --projects names another folder with the same kit folders where they lie.
The same files always give the same zip. At the end check_public.py looks through every zip."""
import argparse
import json
import pathlib
import re
import sys
import unicodedata
import zipfile

import check_public

ROOT = pathlib.Path(__file__).resolve().parents[1]
WEB = "https://www.energie-tacherting.de"
SOURCE = "https://github.com/Andymulb/energie-experimente"
ENGLISH = {"Zylinder": "cylinder", "Zylinderboden": "bottom of the cylinder", "Kolben": "piston, 25.9 mm", "Kolben 25.8": "piston for a tight cylinder, 25.8 mm", "Kolbenstange": "piston rod", "Schieber": "slider of the air valve", "Kamin": "chimney",
           "Pleuel": "connecting rod", "Ventilstange": "valve rod", "Ventilkurbel": "valve crank", "Gestell": "frame", "Ventildeckel": "valve cover", "Mundstück": "mouthpiece, one per child", "Schwungrad": "flywheel with shaft", "Fuß": "foot",
           "Schraube": "pump screw with crank", "Becken": "basin", "Boot": "hull of the boat", "Biegehilfe": "bending jig for the brass tube", "Fensterprobe": "test strip, print this first", "Teslaventil": "the valve",
           "Passprobe": "fit gauge, print this first", "Dichtprobe": "small cup for a leak test, print this first", "Zahnrad Generator": "small gear on the motor, print this first", "Speicherbecken": "upper tank",
           "Ablassstutzen 8 mm": "nozzle 8 mm", "Ablassstutzen 6 mm": "nozzle 6 mm", "Stopfen": "plug for the nozzle", "Füllstutzen": "cap that holds the hose", "Generatorlager Original": "motor mount for the motor of our first bench",
           "Generatorlager RF-300": "motor mount for an RF-300", "Generatorlager 130": "motor mount for a 130 motor. It is on no plate, print it with the settings of the RF-300 mount", "Antriebswelle": "drive shaft with the big gear", "Spannmutter": "clamping nut", "Nabe": "hub, one per child",
           "Pfosten": "post, only if you have no M20 pipe"}
WATER = ["Use cool water only. PLA gets soft at about 55 °C, so keep the parts out of the sun and out of a hot car.", "Lay a towel or a tray under it. Empty and dry the parts after use."]
WASSER = ["Nur kühles Wasser verwenden. PLA wird bei etwa 55 °C weich, also nicht in die Sonne und nicht ins heiße Auto legen.", "Ein Tuch oder ein Tablett unterlegen. Die Teile danach leeren und trocknen."]
PLA = ["Choose the print plate that is in your printer. The project is set to the Cool Plate."]
PLA_VALUES = "nozzle 220 °C, bed 55 to 60 °C for SUNLU PLA+ 2.0. For another PLA use the values of its maker"
KITS = {
    "steam-engine-kit": dict(folder="dampfmaschine", title="Steam engine", german="Dampfmaschine", what="A small engine with piston, slide valve and flywheel. It runs on breath only. Screws, nuts and bearing are bought parts.",
        first="Plate 1 holds one complete engine with two pistons. Take the 25.9 mm piston if it drops to the closed end of the empty cylinder by its own weight, otherwise the 25.8 mm one. For 20 engines print the plates 2 to 5 five times and plate 6 once.",
        safety=["Only blow into it. Never connect steam, compressed air or a pump. PLA gets soft at about 55 °C, and the parts are not made for more pressure than breath.", "One mouthpiece for each child, marked with the name. Never share it. Wash it with lukewarm water and dish soap.",
                "Take breaks between blowing, or you get dizzy.", "Keep fingers away from the wheel and the rods while they move. Tie long hair back. Hold the foot with one hand.", "Screws and nuts are small enough to swallow. Not for children under three."],
        sicherheit=["Nur hineinpusten. Nie Dampf, Druckluft oder eine Pumpe anschließen. PLA wird bei etwa 55 °C weich und die Teile sind nur für den Druck von Puste gemacht.", "Jedes Kind hat sein eigenes Mundstück mit Namen darauf. Mundstücke nie tauschen. Mit lauwarmem Wasser und Spülmittel waschen.",
                    "Zwischendurch Pausen machen, sonst wird einem schwindlig.", "Keine Finger an Rad und Stangen, solange sie sich bewegen. Lange Haare zurückbinden. Den Fuß mit einer Hand festhalten.", "Schrauben und Muttern sind so klein, dass Kinder sie verschlucken können. Nicht für Kinder unter drei Jahren."]),
    "screw-pump-kit": dict(folder="archimedische-schraube", title="Screw pump (Archimedes screw)", german="Archimedische Schraube", what="A hand-cranked water pump in two printed parts.",
        first="Plate 1 holds one complete kit. Print it, fill the basin and let it stand on kitchen paper before you print more.",
        safety=["Nobody reaches into the basin while the screw turns.", *WATER], sicherheit=["Niemand greift ins Becken, solange sich die Schraube dreht.", *WASSER]),
    "hydropower-kit": dict(folder="wasserkraftwerk", title="Hydropower bench", german="Wasserkraftwerk", what="A test bench for water wheels that children build themselves. Pump, pipes, rod and motor are bought parts.",
        first="Plate 1 shows whether pipes and motor fit and whether your printer makes tight walls. Then follow the README of the kit.",
        safety=["Use only a 12 V battery pack or a power bank with a 12 V socket. No plug-in power supply. Never connect or measure anything at a wall socket.", "Keep the battery at least 2 m away from the water, never on or under the table.",
                "Close the plug before you touch the wheel. Never hold a wheel in the jet.", "Nozzles, plug and cap are small enough to swallow. Not for children under three.", *WATER],
        sicherheit=["Nur ein 12-V-Akkupack oder eine Powerbank mit 12-V-Buchse verwenden. Kein Netzteil. Nie etwas an der Steckdose anschließen oder messen.", "Der Akku steht mindestens 2 m vom Wasser entfernt, nie auf oder unter dem Tisch.",
                    "Erst den Stopfen schließen, dann das Rad anfassen. Nie ein Rad im Strahl festhalten.", "Düsen, Stopfen und Kappe sind so klein, dass Kinder sie verschlucken können. Nicht für Kinder unter drei Jahren.", *WASSER]),
    "steam-boat-kit": dict(folder="dampfboot", title="Steam boat", german="Dampfboot", what="A small boat with a steam engine. A tea light heats a coil of brass tube. OPEN FLAME: read the safety rules first.",
        first="Plate 1 holds one boat and the bending jig. Build and test one boat with adults only before you print more.",
        safety=["Only adults light it. An adult stays beside it as long as a light burns.", "Light it only outdoors, on the water, in the shade and without wind. Never on a table. Use a basin in which you can always reach the boat, not a pond or a lake.", "A fresh tea light for every run. Blow it out after 30 minutes at the latest.", "Both ends of the tube stay open. Never close, squeeze or kink the tube. Before lighting, check with the syringe that water runs through.",
                "The felt pad under the cup holds back heat. When the wax is nearly used up, all of it can catch fire at once. So never let the cup burn nearly empty.",
                "When the boat stops puttering, blow the light out within two minutes.", "Coil, tube and cup are hot. Wait five minutes every time you blow out the light before you touch the tube or lift the boat out.",
                "Burning wax: never use water. Cover it with a fire blanket. It lies ready at the basin before the first light is lit."],
        sicherheit=["Nur Erwachsene zünden an. Ein Erwachsener bleibt daneben, solange ein Licht brennt.", "Nur draußen, auf dem Wasser, im Schatten und bei Windstille anzünden. Nie auf dem Tisch. Ein Becken nehmen, in dem man das Boot immer erreicht, keinen Teich oder See.", "Für jede Fahrt ein neues Teelicht. Spätestens nach 30 Minuten auspusten.", "Beide Rohrenden bleiben offen. Das Rohr nie verschließen, quetschen oder knicken. Vor dem Anzünden mit der Spritze prüfen, ob Wasser durchläuft.",
                    "Der Filz unter dem Becher hält die Wärme zurück. Ist das Wachs fast verbraucht, kann es auf einmal brennen. Den Becher darum nie fast leer brennen lassen.",
                    "Tuckert das Boot nicht mehr, das Licht spätestens nach zwei Minuten auspusten.", "Spule, Rohr und Becher sind heiß. Nach jedem Auspusten fünf Minuten warten, erst dann das Rohr anfassen oder das Boot herausnehmen.",
                    "Brennendes Wachs: nie Wasser nehmen. Mit einer Löschdecke abdecken. Sie liegt schon vor dem ersten Anzünden am Becken bereit."]),
    "tesla-valve-kit": dict(folder="teslaventil", title="Tesla valve", german="Teslaventil", what="A channel without moving parts that lets water through faster one way than the other. For clear PETG on a smooth PEI plate.",
        prepare=["Dry the PETG for 8 hours at 65 °C and print it straight from the dry box. Moist PETG gives bubbles and leaks.", "Use a smooth PEI plate and select 'Smooth PEI Plate / High Temp Plate' in Bambu Studio. Never use a plate made only for PLA.",
                 "Wipe the plate clean and spread a thin, even film of glue on it (liquid glue for print plates or a glue stick). Without it PETG can tear off the coating of the plate.", "Let the plate cool down to room temperature before you take the part off."],
        values="nozzle 250 °C, bed 70 °C. Flow ratio about 5 % above the preset of your PETG (here 1.0 instead of 0.95). Too little flow is the main cause of leaks",
        first="Plate 1 is a small test strip. It shows how clear and tight your prints get.",
        safety=["Do not drink the water that ran through the valve.", "Food colouring leaves stains. Lay a tray under it.", "Not in the dishwasher and not above 60 °C."],
        sicherheit=["Das Wasser aus dem Ventil nicht trinken.", "Lebensmittelfarbe macht Flecken. Ein Tablett unterlegen.", "Nicht in die Spülmaschine und nicht über 60 °C."]),
}


def ascii_name(name):
    name = unicodedata.normalize("NFC", name)
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("Ä", "Ae"), ("Ö", "Oe"), ("Ü", "Ue"), ("ß", "ss"), (" ", "-")):
        name = name.replace(a, b)
    if not re.fullmatch(r"[A-Za-z0-9._-]+", name):
        raise SystemExit(f"no plain name for {name!r}")
    return name


def readme(kit, spec, names):
    k, line = KITS[kit], "=" * 60
    bullets = lambda items: "\n".join(f"- {i}" for i in items)
    common, rows = [p.get("settings", {}) for p in spec["parts"].values()], []
    same = {a: b for a, b in common[0].items() if all(c.get(a) == b for c in common)}
    for p in [*spec["parts"].values(), *spec.get("extra", [])]:
        stem = pathlib.Path(p["stl"]).stem
        own = ", ".join(f"{a} {b}" for a, b in p.get("settings", {}).items() if a not in same)
        rows.append(f"- stl/{ascii_name(stem)}.stl: {ENGLISH[stem]}" + (f"\n    own settings: {own}" if own else ""))
    filament = spec.get("filament", "SUNLU PLA+ 2.0")
    changed = ", ".join(f"{a} {b}" for a, b in spec.get("filament_settings", {}).items())
    values = k.get("values", PLA_VALUES) + (f". In Bambu Studio: {changed}" if changed else "")
    pause = f"\nFor a printer without a multi-colour unit open {names['pause']} instead. The printer stops at {spec['change']['z']} mm, then you change the filament by hand." if "pause" in names else ""
    return f"""{k['title']} / {k['german']}
{line}
{k['what']}

By {check_public.CREDIT}, {WEB}
Pictures, assembly, shopping list and films: {SOURCE}

SAFETY
{bullets(k['safety'])}

SICHERHEIT
{bullets(k['sicherheit'])}

PRINT
Open {names['project']} in Bambu Studio. Plates, positions and settings are stored in it (Bambu Lab X1 Carbon, 0.4 mm nozzle, 0.20 mm layers, {filament.split(' @')[0]}).{pause}
{k['first']}
{bullets(k.get('prepare', PLA))}
Numbers are calculated. Print one part first and check the fit.

With another printer or slicer use the STL files. They lie as they must be printed, without supports, 0.20 mm layers. Change these settings, otherwise the parts may leak or break:
- filament: {values}
{"- all parts: " + ", ".join(f"{a} {b}" for a, b in same.items()) + chr(10) if same else ""}{chr(10).join(rows)}
""" + ("- The boat has a filament change at %s mm: white below, a colour above. It is stored in the project, not in the STL file.\n" % spec["change"]["z"] if "change" in spec else "") + f"""
FILES
- {names['project']}: print project for Bambu Studio
{f"- {names['pause']}: the same with a pause instead of a second filament{chr(10)}" if "pause" in names else ""}- stl/: parts for any slicer
- step/: the same parts for any CAD program
{''.join(f"- {n}: sheet for the table, in {'German' if '-anleitung' in n else 'English'}{chr(10)}" for n in names['sheets'])}- LICENSE.txt: the full licence

LICENCE
Creative Commons Attribution 4.0 International (CC BY 4.0). You may print, change, share and sell it if you name the source:
"{check_public.CREDIT}, {WEB}, CC BY 4.0"
Please say if you changed something. There is no warranty: you build and use it at your own risk.
"""


def pack(kit, out, projects):
    folder = ROOT / KITS[kit]["folder"]
    spec = json.loads((folder / "plates.json").read_text(encoding="utf-8"))
    project = projects / KITS[kit]["folder"] / f"{spec['title']}.3mf"
    if not project.is_file():
        raise SystemExit(f"{project} is missing. Build it with: uv run tools/update.py {KITS[kit]['folder']}")
    names = {"project": ascii_name(project.name), "sheets": [ascii_name(p.name) for p in sorted(folder.glob("*.pdf"))]}
    pause = project.with_name(f"{project.stem}-Pause.3mf")
    if "change" in spec:  # a second project for printers without a multi-colour unit
        if not pause.is_file():
            raise SystemExit(f"{pause} is missing. Build it with: python3 {KITS[kit]['folder']}/project.py --pause {KITS[kit]['folder']}/{pause.name}")
        names["pause"] = ascii_name(pause.name)
    files = {"README.txt": readme(kit, spec, names).encode("utf-8-sig"), "LICENSE.txt": (ROOT / "LICENSE").read_bytes(), names["project"]: project.read_bytes()}
    if "pause" in names:
        files[names["pause"]] = pause.read_bytes()
    files.update({ascii_name(p.name): p.read_bytes() for p in sorted(folder.glob("*.pdf"))})
    for p in [*spec["parts"].values(), *spec.get("extra", [])]:
        stl = folder / p["stl"]
        for f in (stl, stl.parent.parent / "step" / f"{stl.stem}.step"):
            files[f"{f.parent.name}/{ascii_name(f.name)}"] = f.read_bytes()
    target = out / f"{kit}.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, data in files.items():
            info = zipfile.ZipInfo(f"{kit}/{name}", (1980, 1, 1, 0, 0, 0))
            info.compress_type, info.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            z.writestr(info, data)
    print(f"{target.name}: {len(files)} files, {target.stat().st_size / 1e6:.1f} MB")
    return target


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out")
    ap.add_argument("--projects", default=str(ROOT))
    ap.add_argument("--only", choices=list(KITS), action="append")
    a = ap.parse_args()
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    zips = [pack(k, out, pathlib.Path(a.projects)) for k in a.only or KITS]
    sys.exit(check_public.report(check_public.look_at(zips), len(zips)))


if __name__ == "__main__":
    main()
