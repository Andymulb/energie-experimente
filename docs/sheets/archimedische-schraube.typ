#import "common.typ": *
#show: sheet.with(
  kit: "archimedische-schraube", size: 8.6pt,
  kicker: "Bausatz Archimedische Schraube",
  title: "Wie steigt Wasser nach oben?",
  lead: [Ihr dreht an der Kurbel und das Wasser wandert in der Schraube hinauf. Oben fällt es heraus und läuft als kleiner Bach zurück ins Becken.],
  hero: "screw-hero", hero-alt: "Gelbe Wasserschraube mit Kurbel in einem Becken mit blauem Wasser",
  facts: (
    ("Alter", [ab etwa 9 Jahren, mit einem Erwachsenen]),
    ("Druckzeit", [3,1 Stunden, beide Teile zusammen auf einer Platte]),
    ("Material", [113 g PLA+, sonst nichts]),
    ("Wasser", [230 ml, kalt]),
  ),
)

#grid(columns: (58mm, 1fr), column-gutter: 6mm,
  {
    h("Das brauchen Sie")
    bullets(
      [die beiden Druckteile],
      [230 ml kaltes Wasser],
      [Tablett oder Handtuch als Unterlage],
      [Küchenpapier und Waage zum Prüfen],
    )
    h3("Vor dem ersten Spielen prüfen")
    [*Becken:* bis MAX füllen und eine Stunde auf Küchenpapier stellen. *Schraube:* wiegen, 30 Minuten mit einem Gewicht unter Wasser halten, gut abtrocknen und wieder wiegen. Ist das Papier nass oder die Schraube schwerer, das Filament trocknen und mit 3 % mehr Fluss neu drucken.]
  },
  {
    h("Drucken")
    [In der Datei für Bambu Studio sind alle Werte gespeichert. Für andere Drucker nehmen Sie die STL-Dateien und diese Werte. Dünnere Wände können undicht sein.]
    v(2.2mm, weak: true)
    set text(size: 8.3pt)
    plain-table(columns: (auto, 1fr, 1fr),
      [], [*Becken*], [*Schraube*],
      [*Größe*], [171 x 74 x 102 mm], [47 x 47 x 196 mm, Kurbel oben],
      [*Wände, Boden*], [4 Wände, 6 untere Schichten], [genauso, Arachne-Wände],
      [*Füllung, Naht*], [15 %, Naht wie voreingestellt], [15 % Lightning, Naht zufällig],
      [*Brim*], [automatisch], [etwa 13 mm breit],
      [*Zeit, Gewicht*], [1,7 Stunden, 70 g], [1,6 Stunden, 43 g],
    )
    v(2.2mm, weak: true)
    [Beide Teile: PLA+, Düse 0,4 mm, Schicht 0,2 mm, keine Stützen. Entfernen Sie den Brim der Schraube ganz und schaben Sie den Rand glatt.]
  },
)

#v(3.6mm, weak: true)
#h("Zusammenbauen")
#grid(columns: (1fr,) * 4, column-gutter: 3.5mm,
  step(1, "screw-1", "Einstecken", height: 31mm, fit: "contain", alt: "Die Schraube steht steil im Becken")[Die Schraube steil halten. Das untere Ende in das Lager am Boden stecken.],
  step(2, "screw-2", "Absenken", height: 31mm, fit: "contain", alt: "Die Kurbel zeigt nach oben, die Schraube sinkt zwischen die Lippen am Turm")[Die Kurbel gerade nach oben stellen. Die Schraube zwischen die beiden Lippen am Turm senken.],
  step(3, "screw-3", "Einrasten", height: 31mm, fit: "contain", alt: "Die Schraube ist eingerastet")[Die Platte mit der Hand festhalten. Die Welle neben der Kurbel hinunterdrücken, bis es klickt.],
  step(4, "screw-run", "Wasser einfüllen", height: 31mm, alt: "Becken mit Wasser, die Schraube dreht sich")[Kaltes Wasser bis zur Linie MAX einfüllen. Eine Hand liegt flach auf der Platte, die andere dreht in Pfeilrichtung.],
)

#v(3.6mm, weak: true)
#grid(columns: (1fr, 70mm), column-gutter: 6mm,
  {
    h("Das Experiment: Langsam oder schnell?")
    steps(
      [Dreht langsam und schaut auf eine Stelle im Wasser. Wohin wandert sie? Wohin wandert die Wand der Schraube?],
      [Dreht ein paar Mal rückwärts, bis die Schraube leer ist. Dreht dann langsam vorwärts und zählt die Umdrehungen, bis oben Wasser ankommt.],
      [Macht das Gleiche noch einmal schnell. Schreibt auf, was ihr seht.],
    )
    v(3mm, weak: true)
    write-table(columns: (1fr, 25mm, 25mm), rows: 2, row: 7.6mm,
      [], [*langsam*], [*schnell*],
      [*Umdrehungen, bis Wasser ankommt*], [], [],
      [*Wie viel spritzt zurück?*], unit[wenig / viel], unit[wenig / viel])
  },
  {
    warn-box("Sicherheit", { set text(size: 8.4pt); bullets(color: warn,
      [Niemand greift ins Becken, solange sich die Schraube dreht.],
      [Keine Finger zwischen Kurbel und Turm.],
      [Eine Hand hält immer die Platte, sonst kippt die Pumpe.],
      [Nur kaltes Wasser, keine Spülmaschine, kein heißes Auto. PLA wird bei etwa 55 °C weich.],
      [Kleine Kinder nie allein am Wasser lassen. Nicht für Kinder unter 3 Jahren.],
    ) })
  },
)
#v(3.4mm, weak: true)
#card(inset: 3mm, grid(columns: (31mm, 1fr), column-gutter: 4mm, align: horizon,
  pic("screw-cut", "Schnitt durch die Schraube. Das Wasser liegt in einzelnen Taschen.", width: 31mm, height: 25mm),
  {
    h("Was passiert da?")
    [Das Wasser liegt in einzelnen Taschen, immer am tiefsten Punkt jeder Windung. Beim Drehen wandert dieser Punkt nach oben und das Wasser rutscht hinterher. Die Schraube selbst dreht sich nur auf der Stelle. Die Energie kommt aus eurer Hand.

    Die Rechnung sagt: Jede Umdrehung hebt 6,7 ml Wasser. Das Wasser rückt dabei immer eine Windung weiter, egal wie schnell ihr dreht. Wer schneller dreht, hebt in der gleichen Zeit mehr Wasser. Es fällt aber auch mehr zurück.]
  }))
