# /// script
# requires-python = ">=3.11"
# dependencies = ["reportlab", "pillow"]
# ///
"""Writes the sheet for the table, one page: "Versuch Teslaventil.pdf" (German) and "Tesla valve experiment.pdf" (English).
Uses the step pictures in img/, see tools/captions.py for the words below them.   usage: uv run checks/sheet.py [de|en]
To add a language, add an entry to SHEETS and the captions to checks/captions.json."""
import pathlib
import sys

from PIL import Image as Picture
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, ListFlowable, ListItem, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

KIT = pathlib.Path(__file__).resolve().parents[1]
sys.path.append(str(next(p for p in KIT.parents if (p / "tools/find_apps.py").exists()) / "tools"))
import find_apps

SHEETS = {
    "de": dict(
        file="Versuch Teslaventil.pdf", picture="Versuch - Schritte.png", title="Teslaventil: leicht oder schwer?",
        intro="Dieses Ventil hat keine beweglichen Teile. Trotzdem lässt es Wasser in einer Richtung schneller durch als in der anderen. Nikola Tesla hat es sich vor über 100 Jahren ausgedacht. Messt selbst nach.",
        need_title="Ihr braucht", need="Teslaventil, Schüssel, kleine Kanne mit 300 ml Wasser, Lebensmittelfarbe (etwa 30 Tropfen), 3 Tropfen Spülmittel, Stoppuhr, Tuch.",
        do_title="So geht es zu dritt",
        do=["Einer hält das Ventil senkrecht über die Schüssel, das glatte Fenster nach vorn. Fasst es an den beiden Leisten an. SCHWER ist oben.",
            "Einer gießt zügig Wasser in den Becher, bis es deutlich über der Linie steht.",
            "Einer stoppt die Zeit: Start, wenn das Wasser an der Linie ist. Stopp, wenn der Becher leer ist.",
            "Umdrehen. Jetzt ist LEICHT oben. Noch einmal messen.",
            "Der erste Durchgang zählt nicht, er drückt die Luft heraus. Danach messt ihr jede Richtung dreimal. Ist die Kanne leer, gießt das Wasser aus der Schüssel wieder hinein."],
        runs=["1. Lauf", "2. Lauf", "3. Lauf", "Mittelwert"], rows=["SCHWER oben", "LEICHT oben"], unit="Sekunden",
        why_title="Was passiert da?",
        why="Schnelles Wasser will geradeaus weiter. Bei <b>LEICHT</b> läuft es fast gerade an den Schleifen vorbei. Bei <b>SCHWER</b> schießt das meiste Wasser in jede Schleife, dreht um und kommt dem Rest in die Quere. Das bremst. Zehn Schleifen bremsen zehnmal. "
            "Ausgerechnet sind 4 bis 5 Sekunden für LEICHT und etwa 8 Sekunden für SCHWER. Ganz dicht macht das Ventil nie.",
        help_title="Für die Helfer",
        help=["Hängt eine Blase in einer Schleife, das Ventil leicht gegen die Hand klopfen und noch einmal füllen.",
              "Danach mit klarem Wasser spülen, kräftig ausschütteln und aufrecht trocknen lassen, LEICHT oben. Nicht in die Spülmaschine, nicht über 60 °C. Das Wasser nicht trinken.",
              "Lebensmittelfarbe macht Flecken. Ein Tablett und ein Tuch bereitlegen."]),
    "en": dict(
        file="Tesla valve experiment.pdf", picture="Versuch - Schritte.en.png", title="Tesla valve: easy or hard?",
        intro="This valve has no moving parts. Still it lets water through faster one way than the other. Nikola Tesla thought of it more than 100 years ago. Measure it yourselves. The words on the valve are German: <b>LEICHT</b> means easy, <b>SCHWER</b> means hard.",
        need_title="You need", need="Tesla valve, bowl, small jug with 300 ml of water, food colouring (about 30 drops), 3 drops of dish soap, stopwatch, cloth.",
        do_title="How to do it, three of you",
        do=["One holds the valve upright over the bowl, the smooth window to the front. Hold it by the two rails. SCHWER is on top.",
            "One quickly pours water into the cup until it stands well above the line.",
            "One takes the time: start when the water is at the line, stop when the cup is empty.",
            "Turn it round. Now LEICHT is on top. Measure again.",
            "The first run does not count, it pushes out the air. Then measure each way three times. If the jug is empty, pour the water from the bowl back into it."],
        runs=["Run 1", "Run 2", "Run 3", "Average"], rows=["Hard (SCHWER) on&nbsp;top", "Easy (LEICHT) on&nbsp;top"], unit="seconds",
        why_title="What happens there?",
        why="Fast water wants to go straight on. The <b>easy</b> way it runs almost straight past the loops. The <b>hard</b> way most of the water shoots into each loop, turns round and gets in the way of the rest. That slows it down. Ten loops slow it ten times. "
            "By calculation it takes 4 to 5 seconds the easy way and about 8 seconds the hard way. The valve never closes completely.",
        help_title="For the helpers",
        help=["If a bubble hangs in a loop, tap the valve gently against your hand and fill it again.",
              "Afterwards rinse it with clear water, shake it hard and let it dry upright, LEICHT on top. Not in the dishwasher, not above 60 °C. Do not drink the water.",
              "Food colouring leaves stains. Have a tray and a cloth ready."]),
}
FOOTER = "Energiestammtisch Tacherting, www.energie-tacherting.de, CC BY 4.0"
pdfmetrics.registerFont(TTFont("A", find_apps.font()))
pdfmetrics.registerFont(TTFont("B", find_apps.font(True)))
pdfmetrics.registerFontFamily("A", normal="A", bold="B")
TEAL, LIGHT = HexColor("#1f5f66"), HexColor("#e9f3f5")
WIDTH = A4[0] - 30 * mm
text = ParagraphStyle("text", fontName="A", fontSize=9.7, leading=12.7)
cell = ParagraphStyle("cell", parent=text, alignment=1)
head = ParagraphStyle("head", parent=text, fontName="B", fontSize=20, leading=25, textColor=TEAL, spaceAfter=1.5 * mm)
sub = ParagraphStyle("sub", parent=text, fontName="B", fontSize=12, leading=15, spaceBefore=2.3 * mm, spaceAfter=0.8 * mm)


def listing(items, numbers=True):
    return ListFlowable([ListItem(Paragraph(t, text), leftIndent=6 * mm, spaceAfter=0.5 * mm) for t in items], bulletType="1" if numbers else "bullet",
                        bulletFontName="B", bulletFontSize=10, leftIndent=6 * mm, **({} if numbers else {"start": "•"}))


def write(s, lang):
    pic = KIT / "img" / s["picture"]
    with Picture.open(pic) as i:
        w, h = i.size
    first = 36 * mm
    rows = [[Paragraph(t, cell) for t in line] for line in [["", *[f"<b>{r}</b>" for r in s["runs"]]], *[[f"<b>{r}</b>", *[s["unit"]] * 4] for r in s["rows"]]]]
    table = Table(rows, colWidths=[first] + [(WIDTH - first) / 4] * 4, rowHeights=[6.5 * mm, 12 * mm, 12 * mm], style=TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.8, TEAL), ("BACKGROUND", (0, 0), (-1, 0), LIGHT), ("BACKGROUND", (0, 0), (0, -1), LIGHT), ("VALIGN", (0, 0), (-1, 0), "MIDDLE"),
        ("VALIGN", (0, 1), (0, -1), "MIDDLE"), ("VALIGN", (1, 1), (-1, -1), "BOTTOM"), ("TOPPADDING", (0, 0), (-1, -1), 1), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
    story = [Paragraph(s["title"], head), Paragraph(s["intro"], text), Spacer(1, 2 * mm), Image(str(pic), width=WIDTH * 0.96, height=WIDTH * 0.96 * h / w),
             Paragraph(s["need_title"], sub), Paragraph(s["need"], text), Paragraph(s["do_title"], sub), listing(s["do"]), Spacer(1, 1.5 * mm), table,
             Paragraph(s["why_title"], sub), Paragraph(s["why"], text), Paragraph(s["help_title"], sub), listing(s["help"], numbers=False)]

    def footer(c, doc):
        c.setFont("A", 8)
        c.setFillGray(0.4)
        c.drawString(15 * mm, 7 * mm, FOOTER)
        if doc.page > 1:
            raise SystemExit("the sheet no longer fits on one page")

    out = KIT / s["file"]
    SimpleDocTemplate(str(out), pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm, topMargin=11 * mm, bottomMargin=12 * mm, title=s["title"], author="Energiestammtisch Tacherting", lang=lang).build(story, onFirstPage=footer, onLaterPages=footer)
    print(out.name, f"{out.stat().st_size / 1e6:.1f} MB")


for lang in sys.argv[1:] or SHEETS:
    write(SHEETS[lang], lang)
