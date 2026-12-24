# /// script
# requires-python = ">=3.11"
# dependencies = ["reportlab", "pillow"]
# ///
"""Writes the sheet for the helpers, two pages: "Anleitung für Helfer.pdf" (German) and "Guide for helpers.pdf" (English).
Uses the step pictures in img/, see tools/captions.py for the words below them.   usage: uv run checks/helper_sheet.py [de|en]
To add a language, add an entry to SHEETS and the captions to checks/captions.json."""
import pathlib
import sys
from io import BytesIO

from PIL import Image as Picture
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

KIT = pathlib.Path(__file__).resolve().parents[1]
sys.path.append(str(next(p for p in KIT.parents if (p / "tools/find_apps.py").exists()) / "tools"))
import find_apps

SHEETS = {
    "de": dict(
        file="Anleitung für Helfer.pdf", title="Dampfboot: Anleitung für Helfer", pictures=("Biegehilfe - Schritte.png", "Schritte.png"),
        bend="Dampfboot: Rohr biegen",
        prepare=["<b>Bereitlegen.</b> Rohrschneider, Feile, 2-mm-Bohrer zum Entgraten, Schere, Brett, vier Schrauben 4 x 16 mm, zwei Zwingen, Spritze 10 ml mit 5 cm Silikonschlauch, Schnur, Wasserbecken, langes Feuerzeug, Löschdecke.",
                 "<b>Je Boot.</b> 500 mm Messingrohr 3 x 0,5 mm, zwei Stücke Silikonschlauch 3 x 5 mm, ein runder Filzgleiter 33&nbsp;mm, für jede Fahrt ein Teelicht.",
                 "<b>Vorbereiten.</b> Biegehilfe auf ein Brett schrauben. Das Brett mit zwei Zwingen am Tisch festklemmen. Das Rohr auf 500 mm kürzen. Beide Enden gerade feilen. Innen mit dem Bohrer von Hand entgraten.",
                 "<b>Wichtig.</b> Das Rohr immer 2 bis 3 cm neben dem Ring oder dem Stift drücken. Die roten Pfeile zeigen die Stelle."],
        build="Dampfboot: aufbauen und losfahren", tips_title="Tipps",
        tips=["Die Hülsen vorne bündig mit dem Halter einklicken, nicht weiter zur Spule. Der Docht steht genau unter der Spule.",
              "Schnur durch das Loch im Bug binden. Ins Boot kommt kein Wasser. Schwappt etwas hinein, das Licht auspusten, abkühlen lassen und ausleeren.",
              "Es tuckert nicht? Auspusten, abkühlen lassen, Rohr noch einmal füllen. Vor Wind schützen.",
              "Es fährt im Kreis nach links? Beide Rohrenden etwas nach rechts biegen. Und umgekehrt.",
              "Teelicht wechseln: abkühlen lassen, anheben und schräg zur Seite herausziehen."],
        rules_title="Sicherheit",
        rules=["Nur ein Erwachsener zündet an, nur auf dem Wasser und nur im Schatten. Nie auf dem Tisch.",
               "Er bleibt daneben, solange ein Licht brennt.",
               "Beide Rohrenden bleiben offen. Das Rohr nie verschließen oder knicken. Vor dem Anzünden mit der Spritze prüfen, ob Wasser durchläuft.",
               "Spule, Rohr und Teelicht sind heiß. Das Boot nur an der Schnur ziehen.",
               "Für jede Fahrt ein neues Teelicht nehmen, höchstens 30 Minuten. Der Filz hält die Wärme im Becher, darum darf er nie fast leer brennen. Nasse oder wachsige Filzgleiter wegwerfen.",
               "Tuckert das Boot nicht mehr, das Teelicht spätestens nach zwei Minuten auspusten.",
               "Danach fünf Minuten warten. Erst dann das Rohr anfassen oder das Boot herausnehmen.",
               "Brennt das ganze Wachs: nie Wasser darauf. Ein Erwachsener legt eine Löschdecke darüber. Sie liegt immer am Becken bereit."],
        footer="Alle Werte sind berechnet. Energiestammtisch Tacherting, www.energie-tacherting.de, CC BY 4.0", page="Seite"),
    "en": dict(
        file="Guide for helpers.pdf", title="Steam boat: guide for helpers", pictures=("Biegehilfe - Schritte.en.png", "Schritte.en.png"),
        bend="Steam boat: bend the tube",
        prepare=["<b>Get ready.</b> Tube cutter, file, 2 mm drill bit to clear the inner burr, scissors, board, four screws 4 x 16 mm, two clamps, 10 ml syringe with 5 cm of silicone hose, string, water basin, long lighter, fire blanket.",
                 "<b>For each boat.</b> 500 mm of brass tube 3 x 0.5 mm, two pieces of silicone hose 3 x 5 mm, one round felt pad 33&nbsp;mm, a new tea light for every run.",
                 "<b>Prepare.</b> Screw the bending jig onto a board. Clamp the board to the table with two clamps. Cut the tube to 500 mm. File both ends straight. Clear the inner burr with the drill bit, by hand.",
                 "<b>Important.</b> Always push the tube 2 to 3 cm beside the ring or the pin. The red arrows show the place. The jig has German words: ROHR = tube, SCHENKEL = leg, WEICH = soft, HART = hard."],
        build="Steam boat: put it together and go", tips_title="Tips",
        tips=["Click in the sleeves flush with the front of the holder, not further towards the coil. The wick stands exactly under the coil.",
              "Tie a string through the hole in the bow. No water may get into the boat. If some slops in, blow the light out, let it cool down and empty the boat.",
              "It does not putter? Blow the light out, let it cool down and fill the tube again. Keep the wind away.",
              "It goes round in circles to the left? Bend both tube ends a little to the right. And the other way round.",
              "To change the tea light, let it cool down, lift it and pull it out sideways, tilted."],
        rules_title="Safety",
        rules=["Only an adult lights it, only on the water and only in the shade. Never on a table.",
               "The adult stays beside it as long as a light burns.",
               "Both ends of the tube stay open. Never close or kink the tube. Before lighting, check with the syringe that water runs through.",
               "Coil, tube and tea light are hot. Pull the boat only by its string.",
               "A new tea light for every run, at most 30 minutes. The felt keeps the heat in the cup, so the cup must never burn nearly empty. Throw away felt pads that are wet or waxy.",
               "When the boat stops puttering, blow the light out after two minutes at the latest.",
               "Then wait five minutes before you touch the tube or lift the boat out.",
               "If all the wax burns: never use water. An adult covers it with a fire blanket. The blanket always lies ready at the basin."],
        footer="All values are calculated. Energiestammtisch Tacherting, www.energie-tacherting.de, CC BY 4.0", page="Page"),
}
WIDTH = A4[0] - 30 * mm
for n, bold in (("A", False), ("B", True)):
    pdfmetrics.registerFont(TTFont(n, find_apps.font(bold)))
pdfmetrics.registerFontFamily("A", normal="A", bold="B")
text = ParagraphStyle("text", fontName="A", fontSize=10.5, leading=13.8)
item = ParagraphStyle("item", parent=text, leftIndent=5 * mm, bulletFontName="B", spaceAfter=.5 * mm)
head = ParagraphStyle("head", parent=text, fontName="B", fontSize=20, leading=25, textColor=HexColor("#1d3b4a"), spaceAfter=2 * mm)
sub = ParagraphStyle("sub", parent=text, fontName="B", fontSize=12.5, leading=16, spaceAfter=1 * mm)


def picture(name, width):
    b, i = BytesIO(), Picture.open(KIT / "img" / name).convert("RGB")
    i.thumbnail((1800, 2400))
    i.save(b, "JPEG", quality=88)
    b.seek(0)
    return Image(b, width=width, height=width * i.height / i.width)


def bullets(items):
    return [Paragraph(t, item, bulletText="•") for t in items]


def write(s, lang):
    box = Table([[[Paragraph(s["rules_title"], sub), *bullets(s["rules"])]]], colWidths=[WIDTH], style=TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), HexColor("#fdf1e3")), ("BOX", (0, 0), (-1, -1), 1, HexColor("#f2561d")),
        ("LEFTPADDING", (0, 0), (-1, -1), 4 * mm), ("RIGHTPADDING", (0, 0), (-1, -1), 4 * mm), ("TOPPADDING", (0, 0), (-1, -1), 2 * mm), ("BOTTOMPADDING", (0, 0), (-1, -1), 2 * mm)]))
    bend, build = s["pictures"]
    story = [Paragraph(s["bend"], head), *[Paragraph(t, text) for t in s["prepare"]], Spacer(1, 2 * mm), picture(bend, WIDTH * .94), PageBreak(),
             Paragraph(s["build"], head), picture(build, WIDTH), Spacer(1, 1 * mm), Paragraph(s["tips_title"], sub), *bullets(s["tips"]), Spacer(1, 2 * mm), box]

    def footer(c, doc):
        c.setFont("A", 8)
        c.setFillGray(.4)
        c.drawString(15 * mm, 8 * mm, s["footer"])
        c.drawRightString(A4[0] - 15 * mm, 8 * mm, f"{s['page']} {doc.page}")

    out = KIT / s["file"]
    d = SimpleDocTemplate(str(out), pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm, topMargin=11 * mm, bottomMargin=13 * mm, title=s["title"], author="Energiestammtisch Tacherting", lang=lang)
    d.build(story, onFirstPage=footer, onLaterPages=footer)
    print(out.name, d.page, "pages", f"{out.stat().st_size / 1e6:.1f} MB")
    if d.page != 2:
        raise SystemExit("the sheet must have two pages")


for lang in sys.argv[1:] or SHEETS:
    write(SHEETS[lang], lang)
