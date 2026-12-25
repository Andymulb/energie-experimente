#import "common.typ": *
#show: sheet.with(
  kit: t("teslaventil", "tesla-valve"), size: t(8.9pt, 9.3pt), hero-height: 42mm,
  kicker: t("Bausatz Teslaventil", "Tesla valve kit (Teslaventil)"),
  title: t("Leicht oder schwer?", "Easy or hard?"),
  lead: t([In diesem Ventil bewegt sich nur das Wasser. Trotzdem läuft es in einer Richtung schneller durch als in der anderen. Nikola Tesla hat es sich vor über 100 Jahren ausgedacht.],
    [Only the water moves in this valve. Still it runs through faster one way than the other. Nikola Tesla thought of it more than 100 years ago.]),
  hero: "tesla-hero", hero-alt: t("Zwei Teslaventile mit blauem Wasser. Eines steht auf dem Kopf. Daneben zwei Stoppuhren.", "Two Tesla valves with blue water, one upside down, and two stopwatches."),
  facts: (
    (t("Alter", "Age"), t([ab etwa 9 Jahren, zu dritt mit einem Erwachsenen], [from about 9 years, three children with an adult])),
    (t("Druckzeit", "Print time"), t([4,1 Stunden, dazu 1,1 Stunden für die Probe], [4.1 hours, plus 1.1 hours for the test strip])),
    (t("Material", "Material"), t([75 g klares PETG], [75 g of clear PETG])),
    (t("Zusammenbau", "Assembly"), t([keiner, das Ventil ist ein Stück], [none, the valve is one piece])),
  ),
)

#grid(columns: (58mm, 1fr), column-gutter: 6mm,
  {
    h(t("Das brauchen Sie", "You need"))
    t(bullets(
      [Schüssel und Tablett],
      [kleine Kanne mit 300 ml Wasser],
      [Lebensmittelfarbe, etwa 30 Tropfen],
      [3 Tropfen Spülmittel gegen Blasen],
      [Stoppuhr und Tuch],
      [Streifen weißes Papier, 21 x 120 mm],
      [Klebeband, etwas Knete],
    ), bullets(
      [bowl and tray],
      [small jug with 300 ml of water],
      [food colouring, about 30 drops],
      [3 drops of dish soap against bubbles],
      [stopwatch and cloth],
      [strip of white paper, 21 x 120 mm],
      [sticky tape, a little modelling clay],
    ))
    h3(t("Vorbereiten", "Get ready"))
    t([Kleben Sie das Papier hinten zwischen die beiden Leisten. Davor sieht man das blaue Wasser gut.],
      [Tape the paper between the two rails on the back. It makes the blue water easy to see.])
  },
  {
    h(t("Drucken", "Print it"))
    t([In der Datei für Bambu Studio sind alle Werte gespeichert. Für andere Drucker nehmen Sie die STL-Dateien und stellen diese Werte ein:],
      [The file for Bambu Studio holds all settings. For other printers use the STL files and set these values:])
    v(2.2mm, weak: true)
    set text(size: 8.3pt)
    plain-table(columns: (auto, 1fr), head: false,
      ..t((
        [*Material*], [klares PETG, 8 Stunden bei 65 °C getrocknet, auf glatter PEI-Platte mit dünnem Klebefilm],
        [*Lage, Größe*], [Fenster nach unten, 240 x 46 x 31 mm, keine Stützen, kein Brim],
        [*Düse, Schicht*], [0,4 mm und 0,2 mm, 250 °C, etwa 5 % mehr Fluss als voreingestellt],
        [*Wände, Füllung*], [3 Wände, 100 % Füllung in geraden Linien quer zum Ventil, Überlappung 30 %, obere und untere Schichten auf 0],
        [*Tempo, Naht*], [außen und Füllung 40 mm/s, innere Wände 60, erste Schicht 25, Naht zufällig],
      ), (
        [*Material*], [clear PETG, dried for 8 hours at 65 °C, on a smooth PEI plate with a thin film of glue],
        [*Position, size*], [window down, 240 x 46 x 31 mm, no supports, no brim],
        [*Nozzle, layer*], [0.4 mm and 0.2 mm, 250 °C, about 5 % more flow than the preset],
        [*Walls, infill*], [3 walls, 100 % infill in straight lines across the valve, overlap 30 %, top and bottom layers set to 0],
        [*Speed, seam*], [outer wall and infill 40 mm/s, inner walls 60, first layer 25, random seam],
      )))
    v(2.4mm, weak: true)
    t([*Drucken Sie zuerst die Fensterprobe* (1,1 Stunden, 15 g). Füllen Sie blaues Wasser ein und stellen Sie die Probe 30 Minuten in ein trockenes Glas auf Küchenpapier. Bleibt das Papier trocken, drucken Sie das Ventil. Prüfen Sie es genauso: das untere Kanalende mit Knete schließen, Wasser einfüllen, auf Küchenpapier stellen.],
      [*Print the test strip "Fensterprobe" first* (1.1 hours, 15 g). Pour in blue water and stand the strip in a dry glass on kitchen paper for 30 minutes. If the paper stays dry, print the valve. Check it the same way: close the lower end of the channel with modelling clay, pour in water and stand it on kitchen paper.])
  },
)

#v(4.6mm, weak: true)
#h(t("Das Experiment: Wie lange braucht das Wasser?", "The experiment: how long does the water take?"))
#let s(n, title, body, alt) = grid(columns: (11mm, 1fr), column-gutter: 2mm,
  pic("tesla-" + str(n), alt, width: 11mm, height: 42mm),
  { num(n); v(2mm, weak: true); text(weight: "bold", fill: green, title); linebreak(); body })
#grid(columns: (1fr,) * 4, column-gutter: 3.5mm,
  s(1, t("SCHWER oben", "SCHWER on top"), t([Haltet das Ventil an den Leisten senkrecht über die Schüssel. Gießt schnell Wasser ein, bis es deutlich über der Linie steht.], [SCHWER means hard. Hold the valve upright over the bowl by its rails. Pour in water quickly until it stands well above the line.]), t("Ventil mit SCHWER oben, der Becher ist voll", "Valve with SCHWER on top, the cup is full")),
  s(2, t("Zeit messen", "Measure the time"), t([Start: Das Wasser ist an der Linie. Stopp: Der Becher ist leer.], [Start when the water is at the line. Stop when the cup is empty.]), t("Der Becher läuft leer", "The cup runs empty")),
  s(3, t("LEICHT oben", "LEICHT on top"), t([Dreht das Ventil um und messt noch einmal.], [LEICHT means easy. Turn the valve round and measure again.]), t("Ventil umgedreht, LEICHT ist oben", "Valve turned round, LEICHT is on top")),
  s(4, t("Leeren", "Empty it"), t([Spült am Ende mit klarem Wasser und schüttelt kräftig. Lasst das Ventil aufrecht trocknen, LEICHT oben.], [At the end rinse with clear water and shake it hard. Let it dry upright, LEICHT on top.]), t("Leeres Ventil, LEICHT ist oben", "Empty valve, LEICHT is on top")),
)
#v(4mm, weak: true)
#grid(columns: (1fr, 62mm), column-gutter: 6mm,
  {
    let u = unit(t("Sekunden", "seconds"))
    write-table(columns: (30mm, 1fr, 1fr, 1fr, 1.1fr), rows: 2, row: 9.5mm,
      [], [*#t("1. Lauf", "Run 1")*], [*#t("2. Lauf", "Run 2")*], [*#t("3. Lauf", "Run 3")*], [*#t("Mittelwert", "Average")*],
      [*#t("SCHWER oben", "SCHWER (hard)")*], u, u, u, u,
      [*#t("LEICHT oben", "LEICHT (easy)")*], u, u, u, u)
    v(2.4mm, weak: true)
    t([Der allererste Durchgang zählt nicht, er drückt die Luft heraus. Ist die Kanne leer, gießt das Wasser aus der Schüssel zurück. Hängt eine Blase in einer Schleife, klopft leicht gegen das Ventil.],
      [The very first run does not count, it pushes out the air. If the jug is empty, pour the water from the bowl back into it. If a bubble gets stuck in a loop, tap the valve gently.])
  },
  warn-box(t("Sicherheit", "Safety"), { set text(size: 8.4pt); t(bullets(color: warn,
    [Das Wasser aus dem Ventil nicht trinken.],
    [Lebensmittelfarbe macht Flecken.],
    [Kleine Kinder nie allein am Wasser lassen. Nicht für Kinder unter 3 Jahren.],
    [Nicht in die Spülmaschine, nicht über 60 °C.],
  ), bullets(color: warn,
    [Do not drink the water from the valve.],
    [Food colouring leaves stains.],
    [Never leave small children alone at the water. Not for children under 3.],
    [Not in the dishwasher, not above 60 °C.],
  )) }),
)
#v(4.6mm, weak: true)
#card(inset: 3mm, grid(columns: (17mm, 17mm, 1fr), column-gutter: 3mm, align: horizon,
  pic("tesla-easy", t("Leichte Richtung: Das Wasser läuft an den Schleifen vorbei", "Easy way: the water runs past the loops"), width: 17mm, height: 26mm),
  pic("tesla-hard", t("Schwere Richtung: Das Wasser läuft durch die Schleifen", "Hard way: the water runs through the loops"), width: 17mm, height: 26mm),
  {
    h(t("Was passiert da?", "What is happening?"))
    t([Schnelles Wasser will geradeaus weiter. Bei *LEICHT* (linkes Bild) läuft es fast gerade an den Schleifen vorbei. Bei *SCHWER* (rechtes Bild) schießt das meiste Wasser in jede Schleife, dreht um und kommt dem Rest in die Quere. Zehn Schleifen bremsen zehnmal.

    Die Rechnung sagt 4 bis 5 Sekunden für LEICHT und etwa 8 Sekunden für SCHWER. Ganz dicht macht das Ventil nie.],
    [Fast water wants to go straight on. With *LEICHT* on top (left picture) it runs almost straight past the loops. With *SCHWER* on top (right picture) most of the water shoots into each loop, turns round and gets in the way of the rest. Ten loops slow it down ten times.

    The calculation says 4 to 5 seconds for LEICHT and about 8 seconds for SCHWER. The valve never closes completely.])
  }))
