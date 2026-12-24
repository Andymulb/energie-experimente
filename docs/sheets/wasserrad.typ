#import "common.typ": *
#show: sheet.with(
  kit: "wasserrad", size: 8.3pt, hero-height: 37mm, hero-ratio: 1.05,
  kicker: "Bausatz Wasserkraftwerk mit Wasserrad",
  title: "Wer baut das beste Wasserrad?",
  lead: [Kinder bauen Räder aus alten CDs. Jedes Rad bekommt den gleichen Wasserstrahl. Das Rad dreht einen kleinen Motor und der erzeugt Spannung.],
  hero: "wheel-hero", hero-alt: "Prüfstand mit Wasserrad, Wassertank auf vier Rohren und Messgerät",
  facts: (
    ("Räder bauen", [Kinder ab etwa 9 Jahren]),
    ("Prüfstand bauen", [geübte Erwachsene, mit Sägen und Löten]),
    ("Druckzeit", [9,6 Stunden, dazu 6 Minuten je Rad]),
    ("Material", [385 g PLA+, dazu 3 g je Rad]),
  ),
)

#grid(columns: (75mm, 1fr), column-gutter: 5.5mm,
  {
    h("Das brauchen Sie")
    bullets(gap: 1.45mm,
      [4 Installationsrohre M20, je 250 mm lang (innen etwa 17 mm), oder Pfosten drucken (Platte 5)],
      [40 cm weicher Schlauch, innen 8 mm, außen höchstens 12,5 mm],
      [Tauchpumpe für 12 V Gleichstrom, dauerhaft wasserdicht (IPX8), etwa 240 Liter pro Stunde, Förderhöhe 3 m, Auslass oben],
      [12-V-Akkupack mit mindestens 0,5 A],
      [zweiadriges Kabel, 2,5 m, mit Schalter],
      [Gleichstrommotor RF-300 (24,4 mm rund, Welle 2 mm), zwei Drähte, Multimeter],
      [Edelstahlstange, 4 mm dick, 112 mm lang],
      [2 Kabelbinder, 2 Schraubzwingen, Handtuch],
      [*je Rad:* 2 alte CDs, 3 Stücke Rohr (20 mm dick, 25 mm lang, längs halbiert), Heißkleber],
    )
  },
  {
    h("Drucken")
    [In der Datei für Bambu Studio sind alle Werte gespeichert. Für andere Drucker gelten: PLA+, Düse 0,4 mm, Schicht 0,2 mm, keine Stützen. Platte 1 bis 3 brauchen *8 untere Schichten*, sonst werden die Becken undicht. Innere Wände und volle Füllung dort höchstens mit 200 mm/s drucken.]
    v(2mm, weak: true)
    set text(size: 7.9pt)
    plain-table(columns: (auto, 1fr, auto),
      [*Platte*], [*Teile und Zahl der Wände*], [*Zeit*],
      [*1 zuerst*], [Passprobe und Dichtprobe 3, kleines Zahnrad 8 mit Wandgenerator Arachne], [40 min],
      [*2*], [Becken (226 x 150 x 134 mm), Düsen, Füllstutzen, Motorlager 3, Stopfen 4 mit 5 mm Brim], [5,8 h],
      [*3*], [Tank (Speicherbecken) und Mutter 4, Welle 8, Wandgenerator Arachne], [3,1 h],
      [*4*], [20 Naben, voreingestellte Wände, 3 mm Brim], [2,1 h],
    )
    v(2mm, weak: true)
    [Bei Stopfen und Naben den Abstand zum Brim auf 0 stellen.]
  },
)

#v(3.2mm, weak: true)
#grid(columns: (auto, 1fr), column-gutter: 4mm, h("Zusammenbauen"), align(right, text(size: 7.8pt)[Alle Einzelheiten auf Englisch: #link("https://github.com/Andymulb/energie-experimente")[github.com/Andymulb/energie-experimente]]))

#let S = side-step.with(size: 17mm, height: 26mm)
#grid(columns: (1fr,) * 3, column-gutter: 3.6mm, row-gutter: 3.6mm,
  S(1, "wheel-gauge", "Zuerst prüfen", fit: "contain", alt: "Passprobe mit drei Ringen und einem Schlitz")[Rohr und Stange in der Passprobe testen, das Zahnrad am Motor. Die Dichtprobe mit Wasser füllen und einen Tag auf Papier stellen. Es muss trocken bleiben.],
  S(2, "wheel-tower", "Turm bauen", alt: "Schnitt durch den Prüfstand mit Pumpe, Schlauch, Rohren und Rad")[Vier Rohre ins Becken drücken. Schlauch kürzen: 367 mm minus Höhe des Pumpenauslasses (bei 42 mm sind das 325 mm). Auf die Pumpe stecken, mit Kabelbinder sichern. Die Pumpe steht mitten im Turm.],
  S(3, "wheel-tank", "Tank aufsetzen", alt: "Speicherbecken von oben mit Stopfen und Füllstutzen")[Den Schlauch von unten durch das dünne Rohr ziehen. Den Tank aufsetzen, RAD zeigt zum Rad. Den Schlauch auf den Füllstutzen stecken und ihn einrasten.],
  S(4, "wheel-gears", "Antrieb einsetzen", alt: "Großes und kleines Zahnrad neben dem Rad")[Die Stange in die Welle klopfen, bis sie am Zahnrad 12 mm herausschaut. Drähte an den Motor löten. Kleines Zahnrad mit 1 mm Abstand aufstecken. Motor ins Lager schieben, Lager am Becken einrasten.],
  S(5, "wheel-child", "Rad bauen", fit: "contain", alt: "Zwei CDs, eine gelbe Nabe und sechs halbe Rohrstücke")[Nabe mit der flachen Seite in eine CD stecken, die glänzende Seite ist innen. Sechs Schaufeln am Rand vor die Kerben kleben, alle gleich herum. Die zweite CD aufkleben. Das Rad auf die Welle schieben und die Mutter handfest drehen.],
  S(6, "wheel-start", "Starten", alt: "Fertiger Prüfstand")[Die zwei Füße auf der Turmseite am Tisch festklemmen. 1,1 Liter kühles Wasser bis „MAX, Pumpe aus“ einfüllen. Düse und Stopfen einsetzen, Pumpe an. Läuft Wasser in den Überlauf: Stange in die zwei Schlitze legen, großes Zahnrad zum Motor. Stopfen ziehen.],
)

#v(3.2mm, weak: true)
#grid(columns: (1fr, 84mm), column-gutter: 5.5mm,
  {
    h("Das Experiment")
    [Ratet zuerst, welches Rad gewinnt. Lest die Spannung ab, wenn das Rad gleichmäßig läuft (Messbereich 2 V Gleichspannung). Vor dem Radwechsel den Stopfen schließen, das Rad mit der Stange herausheben und die Mutter lösen.]
    v(2.2mm, weak: true)
    write-table(first-fill: white, columns: (1.2fr, 1fr, 1fr), rows: 4, row: 5.9mm,
      [*Rad von*], [*Schaufeln*], [*Spannung*],
      ..(([], unit[Stück], unit[Volt]) * 4))
    v(2mm, weak: true)
    [Am Turm zeigen die offenen Schaufeln nach oben. Probiert auch weniger Schaufeln oder dünneres Rohr. Die Rechnung sagt 0,4 bis 1,2 Volt mit der 8-mm-Düse.]
  },
  warn-box("Sicherheit: Wasser und Strom", { set text(size: 8pt); bullets(color: warn, gap: 1.35mm,
    [Nur die 12-V-Pumpe mit Akkupack benutzen, nie Netzstrom. Nur am Motor messen, nie an der Steckdose.],
    [Stromquelle und Schalter bleiben mindestens 2 m entfernt, nicht auf dem Tisch und nicht darunter. Das Kabel hängt in einem Bogen, der tiefer liegt als der Stecker.],
    [Erst den Stopfen schließen, dann das Rad anfassen. Niemand stützt sich auf den Turm.],
    [Düsen, Füllstutzen, Nabe, Mutter und kleines Zahnrad kann man verschlucken. Nicht für Kinder unter 3 Jahren.],
    [Erwachsene sägen und löten. Beim Heißkleben bleiben sie dabei.],
  ) }),
)
