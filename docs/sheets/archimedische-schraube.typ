#import "common.typ": *
#show: sheet.with(
  kit: t("archimedische-schraube", "archimedes-screw"), size: 8.6pt,
  kicker: t("Bausatz Archimedische Schraube", "Archimedes screw kit (Archimedische Schraube)"),
  title: t("Wie steigt Wasser nach oben?", "How does water climb up?"),
  lead: t([Ihr dreht an der Kurbel und das Wasser wandert in der Schraube hinauf. Oben fällt es heraus und läuft als kleiner Bach zurück ins Becken.],
    [You turn the crank and the water travels up inside the screw. At the top it pours out and runs back into the basin as a small brook.]),
  hero: "screw-hero", hero-alt: t("Gelbe Wasserschraube mit Kurbel in einem Becken mit blauem Wasser", "Yellow water screw with a crank in a basin of blue water"),
  facts: (
    (t("Alter", "Age"), t([ab etwa 9 Jahren, mit einem Erwachsenen], [from about 9 years, with an adult])),
    (t("Druckzeit", "Print time"), t([3,1 Stunden, beide Teile zusammen auf einer Platte], [3.1 hours, both parts together on one plate])),
    (t("Material", "Material"), t([113 g PLA+, sonst nichts], [113 g of PLA+, nothing else])),
    (t("Wasser", "Water"), t([230 ml, kalt], [230 ml, cold])),
  ),
)

#grid(columns: (58mm, 1fr), column-gutter: 6mm,
  {
    h(t("Das brauchen Sie", "You need"))
    t(bullets(
      [die beiden Druckteile],
      [230 ml kaltes Wasser],
      [Tablett oder Handtuch als Unterlage],
      [Küchenpapier und Waage zum Prüfen],
    ), bullets(
      [the two printed parts],
      [230 ml of cold water],
      [tray or towel to put under it],
      [kitchen paper and scales for the check],
    ))
    h3(t("Vor dem ersten Spielen prüfen", "Check it before you first play"))
    t([*Becken:* bis MAX füllen und eine Stunde auf Küchenpapier stellen. *Schraube:* wiegen, 30 Minuten mit einem Gewicht unter Wasser halten, gut abtrocknen und wieder wiegen. Ist das Papier nass oder die Schraube schwerer, das Filament trocknen und mit 3 % mehr Fluss neu drucken.],
      [*Basin:* fill it to MAX and stand it on kitchen paper for one hour. *Screw:* weigh it, hold it under water with a weight for 30 minutes, dry it well and weigh it again. If the paper is wet or the screw is heavier, dry the filament and print again with 3 % more flow.])
  },
  {
    h(t("Drucken", "Print it"))
    t([In der Datei für Bambu Studio sind alle Werte gespeichert. Für andere Drucker nehmen Sie die STL-Dateien und diese Werte. Dünnere Wände können undicht sein.],
      [The file for Bambu Studio holds all settings. For other printers use the STL files and these settings. Thinner walls can leak.])
    v(2.2mm, weak: true)
    set text(size: 8.3pt)
    plain-table(columns: (auto, 1fr, 1fr), ..t((
      [], [*Becken*], [*Schraube*],
      [*Größe*], [171 x 74 x 102 mm], [47 x 47 x 196 mm, Kurbel oben],
      [*Wände, Boden*], [4 Wände, 6 untere Schichten], [genauso, Arachne-Wände],
      [*Füllung, Naht*], [15 %, Naht wie voreingestellt], [15 % Lightning, Naht zufällig],
      [*Brim*], [automatisch], [etwa 13 mm breit],
      [*Zeit, Gewicht*], [1,7 Stunden, 70 g], [1,6 Stunden, 43 g],
    ), (
      [], [*Basin (Becken)*], [*Screw (Schraube)*],
      [*Size*], [171 x 74 x 102 mm], [47 x 47 x 196 mm, crank up],
      [*Walls, floor*], [4 walls, 6 bottom layers], [the same, Arachne walls],
      [*Infill, seam*], [15 %, seam as in the preset], [15 % Lightning, random seam],
      [*Brim*], [automatic], [about 13 mm wide],
      [*Time, weight*], [1.7 hours, 70 g], [1.6 hours, 43 g],
    )))
    v(2.2mm, weak: true)
    t([Beide Teile: PLA+, Düse 0,4 mm, Schicht 0,2 mm, keine Stützen. Entfernen Sie den Brim der Schraube ganz und schaben Sie den Rand glatt.],
      [Both parts: PLA+, 0.4 mm nozzle, 0.2 mm layers, no supports. Remove the brim of the screw completely and scrape the edge smooth.])
  },
)

#v(3.6mm, weak: true)
#h(t("Zusammenbauen", "Put it together"))
#grid(columns: (1fr,) * 4, column-gutter: 3.5mm, ..t((
  step(1, "screw-1", "Einstecken", height: 31mm, fit: "contain", alt: "Die Schraube steht steil im Becken")[Die Schraube steil halten. Das untere Ende in das Lager am Boden stecken.],
  step(2, "screw-2", "Absenken", height: 31mm, fit: "contain", alt: "Die Kurbel zeigt nach oben, die Schraube sinkt zwischen die Lippen am Turm")[Die Kurbel gerade nach oben stellen. Die Schraube zwischen die beiden Lippen am Turm senken.],
  step(3, "screw-3", "Einrasten", height: 31mm, fit: "contain", alt: "Die Schraube ist eingerastet")[Die Platte mit der Hand festhalten. Die Welle neben der Kurbel hinunterdrücken, bis es klickt.],
  step(4, "screw-run", "Wasser einfüllen", height: 31mm, alt: "Becken mit Wasser, die Schraube dreht sich")[Kaltes Wasser bis zur Linie MAX einfüllen. Eine Hand liegt flach auf der Platte, die andere dreht in Pfeilrichtung.],
), (
  step(1, "screw-1", "Put it in", height: 31mm, fit: "contain", alt: "The screw stands steeply in the basin")[Hold the screw at a steep angle. Put the lower end into the socket on the floor.],
  step(2, "screw-2", "Lower it", height: 31mm, fit: "contain", alt: "The crank points up, the screw sinks between the lips on the tower")[Turn the crank straight up. Lower the screw between the two lips on the tower.],
  step(3, "screw-3", "Click it in", height: 31mm, fit: "contain", alt: "The screw has clicked in")[Hold the plate down with your hand. Press down the shaft beside the crank until it clicks.],
  step(4, "screw-run", "Pour in water", height: 31mm, alt: "Basin with water, the screw is turning")[Pour in cold water up to the line MAX. One hand lies flat on the plate, the other turns the way the arrow points.],
)))

#v(3.6mm, weak: true)
#grid(columns: (1fr, 70mm), column-gutter: 6mm,
  {
    h(t("Das Experiment: Langsam oder schnell?", "The experiment: slow or fast?"))
    t(steps(
      [Dreht langsam und schaut auf eine Stelle im Wasser. Wohin wandert sie? Wohin wandert die Wand der Schraube?],
      [Dreht ein paar Mal rückwärts, bis die Schraube leer ist. Dreht dann langsam vorwärts und zählt die Umdrehungen, bis oben Wasser ankommt.],
      [Macht das Gleiche noch einmal schnell. Schreibt auf, was ihr seht.],
    ), steps(
      [Turn slowly and look at one spot in the water. Where does it go? Where does the wall of the screw go?],
      [Turn backwards a few times until the screw is empty. Then turn forwards slowly and count the turns until water comes out at the top.],
      [Do the same again, but fast. Write down what you see.],
    ))
    v(3mm, weak: true)
    write-table(columns: (1fr, 25mm, 25mm), rows: 2, row: 7.6mm,
      [], [*#t("langsam", "slow")*], [*#t("schnell", "fast")*],
      [*#t("Umdrehungen, bis Wasser ankommt", "Turns until water comes out")*], [], [],
      [*#t("Wie viel spritzt zurück?", "How much splashes back?")*], ..(unit(t("wenig / viel", "a little / a lot")),) * 2)
  },
  {
    warn-box(t("Sicherheit", "Safety"), { set text(size: 8.4pt); t(bullets(color: warn,
      [Niemand greift ins Becken, solange sich die Schraube dreht.],
      [Keine Finger zwischen Kurbel und Turm.],
      [Eine Hand hält immer die Platte, sonst kippt die Pumpe.],
      [Nur kaltes Wasser, keine Spülmaschine, kein heißes Auto. PLA wird bei etwa 55 °C weich.],
      [Kleine Kinder nie allein am Wasser lassen. Nicht für Kinder unter 3 Jahren.],
    ), bullets(color: warn,
      [Nobody reaches into the basin while the screw turns.],
      [No fingers between crank and tower.],
      [One hand always holds the plate down, or the pump tips over.],
      [Cold water only, no dishwasher, no hot car. PLA gets soft at about 55 °C.],
      [Never leave small children alone at the water. Not for children under 3.],
    )) })
  },
)
#v(3.4mm, weak: true)
#card(inset: 3mm, grid(columns: (31mm, 1fr), column-gutter: 4mm, align: horizon,
  pic("screw-cut", t("Schnitt durch die Schraube. Das Wasser liegt in einzelnen Taschen.", "The screw cut open. The water lies in separate pockets."), width: 31mm, height: 25mm),
  {
    h(t("Was passiert da?", "What is happening?"))
    t([Das Wasser liegt in einzelnen Taschen, immer am tiefsten Punkt jeder Windung. Beim Drehen wandert dieser Punkt nach oben und das Wasser rutscht hinterher. Die Schraube selbst dreht sich nur auf der Stelle. Die Energie kommt aus eurer Hand.

    Die Rechnung sagt: Jede Umdrehung hebt 6,7 ml Wasser. Das Wasser rückt dabei immer eine Windung weiter, egal wie schnell ihr dreht. Wer schneller dreht, hebt in der gleichen Zeit mehr Wasser. Es fällt aber auch mehr zurück.],
    [The water lies in separate pockets, always at the lowest point of each winding. When you turn the crank, this point moves up and the water slides after it. The screw itself only turns on the spot. The energy comes from your hand.

    The calculation says: each turn of the crank lifts 6.7 ml of water. With each turn the water moves on by one winding, no matter how fast you go. If you turn faster, you lift more water in the same time. But more of it falls back too.])
  }))
