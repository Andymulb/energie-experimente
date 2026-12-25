#import "common.typ": *
#show: sheet.with(
  kit: t("wasserrad", "water-wheel"), size: 8.1pt, hero-height: 35mm, hero-ratio: 1.05,
  kicker: t("Bausatz Wasserkraftwerk mit Wasserrad", "Hydropower kit with water wheel (Wasserkraftwerk)"),
  title: t("Wer baut das beste Wasserrad?", "Who builds the best water wheel?"),
  lead: t([Kinder bauen Räder aus alten CDs. Jedes Rad bekommt den gleichen Wasserstrahl. Das Rad dreht einen kleinen Motor und der erzeugt Spannung.],
    [Children build wheels from old CDs. Every wheel gets the same jet of water. The wheel turns a small motor and the motor produces a voltage.]),
  hero: "wheel-hero", hero-alt: t("Prüfstand mit Wasserrad, Wassertank auf vier Rohren und Messgerät", "Test bench with water wheel, water tank on four pipes and multimeter"),
  facts: (
    (t("Räder bauen", "Building wheels"), t([Kinder ab etwa 9 Jahren], [children from about 9 years])),
    (t("Prüfstand bauen", "Building the bench"), t([geübte Erwachsene, mit Sägen und Löten], [skilled adults, with sawing and soldering])),
    (t("Druckzeit", "Print time"), t([9,6 Stunden, dazu 6 Minuten je Rad], [9.6 hours, plus 6 minutes for each wheel])),
    (t("Material", "Material"), t([385 g PLA+, dazu 3 g je Rad], [385 g of PLA+, plus 3 g for each wheel])),
  ),
)

#grid(columns: (75mm, 1fr), column-gutter: 5.5mm,
  {
    h(t("Das brauchen Sie", "You need"))
    t(bullets(gap: 1.45mm,
      [4 Installationsrohre M20, je 250 mm lang (innen etwa 17 mm), oder Pfosten drucken (Platte 5)],
      [40 cm weicher Schlauch, innen 8 mm, außen höchstens 12,5 mm],
      [Tauchpumpe für 12 V Gleichstrom, dauerhaft wasserdicht (IPX8), etwa 240 Liter pro Stunde, Förderhöhe 3 m, Auslass oben],
      [12-V-Akkupack mit mindestens 0,5 A],
      [zweiadriges Kabel, 2,5 m, mit Schalter],
      [Gleichstrommotor RF-300 (24,4 mm rund, Welle 2 mm), zwei Drähte, Multimeter],
      [Edelstahlstange, 4 mm dick, 112 mm lang],
      [2 Kabelbinder, 2 Schraubzwingen, Handtuch],
      [*je Rad:* 2 alte CDs, 3 Stücke Rohr (20 mm dick, 25 mm lang, längs halbiert), Heißkleber],
    ), bullets(gap: 1.45mm,
      [4 plastic conduit pipes M20, each 250 mm long (about 17 mm inside), or print posts (plate 5)],
      [40 cm of soft hose, 8 mm inside, at most 12.5 mm outside],
      [submersible pump for 12 V DC, permanently waterproof (IPX8), about 240 litres per hour, delivery head 3 m, outlet at the top],
      [12 V battery pack with at least 0.5 A],
      [two-core cable, 2.5 m, with a switch],
      [DC motor RF-300 (24.4 mm round, 2 mm shaft), two wires, multimeter],
      [stainless steel rod, 4 mm thick, 112 mm long],
      [2 cable ties, 2 screw clamps, towel],
      [*for each wheel:* 2 old CDs, 3 pieces of pipe (20 mm thick, 25 mm long, cut in half lengthwise), hot glue],
    ))
  },
  {
    h(t("Drucken", "Print it"))
    t([In der Datei für Bambu Studio sind alle Werte gespeichert. Für andere Drucker gelten: PLA+, Düse 0,4 mm, Schicht 0,2 mm, keine Stützen. Platte 1 bis 3 brauchen *8 untere Schichten*, sonst werden die Becken undicht. Innere Wände und volle Füllung dort höchstens mit 200 mm/s drucken.],
      [The file for Bambu Studio holds all settings. For other printers: PLA+, 0.4 mm nozzle, 0.2 mm layers, no supports. Plates 1 to 3 need *8 bottom layers*, otherwise the basins leak. Print inner walls and solid infill there at 200 mm/s at most.])
    v(2mm, weak: true)
    set text(size: 7.9pt)
    plain-table(columns: (auto, 1fr, auto), ..t((
      [*Platte*], [*Teile und Zahl der Wände*], [*Zeit*],
      [*1 zuerst*], [Passprobe und Dichtprobe 3, kleines Zahnrad 8 mit Wandgenerator Arachne], [40 min],
      [*2*], [Becken (226 x 150 x 134 mm), Düsen, Füllstutzen, Motorlager 3, Stopfen 4 mit 5 mm Brim], [5,8 h],
      [*3*], [Tank (Speicherbecken) und Mutter 4, Welle 8, Wandgenerator Arachne], [3,1 h],
      [*4*], [20 Naben, voreingestellte Wände, 3 mm Brim], [2,1 h],
    ), (
      [*Plate*], [*Parts and number of walls*], [*Time*],
      [*1 first*], [Fit gauge (Passprobe) and test cup (Dichtprobe) 3, small gear 8 with wall generator Arachne], [40 min],
      [*2*], [Basin (226 x 150 x 134 mm), nozzles, cap, motor mounts 3, plug 4 with 5 mm brim], [5.8 h],
      [*3*], [Tank (Speicherbecken) and nut 4, shaft 8, wall generator Arachne], [3.1 h],
      [*4*], [20 hubs, walls as in the preset, 3 mm brim], [2.1 h],
    )))
    v(2mm, weak: true)
    t([Bei Stopfen und Naben den Abstand zum Brim auf 0 stellen.], [For the plug and the hubs set the gap to the brim to 0.])
  },
)

#v(2.8mm, weak: true)
#grid(columns: (auto, 1fr), column-gutter: 4mm, t(h("Zusammenbauen"), h("Put it together")), align(right, text(size: 7.8pt)[#t("Alle Einzelheiten auf Englisch:", "All details:") #link("https://github.com/Andymulb/energie-experimente")[github.com/Andymulb/energie-experimente]]))

#let S = side-step.with(size: 13mm, height: 22mm)
#grid(columns: (1fr,) * 3, column-gutter: 3.6mm, row-gutter: 3.6mm, ..t((
  S(1, "wheel-gauge", "Zuerst prüfen", fit: "contain", alt: "Passprobe mit drei Ringen und einem Schlitz")[Rohr und Stange in der Passprobe testen, das Zahnrad am Motor. Die Dichtprobe mit Wasser füllen und einen Tag auf Papier stellen. Es muss trocken bleiben.],
  S(2, "wheel-tower", "Turm bauen", alt: "Schnitt durch den Prüfstand mit Pumpe, Schlauch, Rohren und Rad")[Vier Rohre ins Becken drücken. Schlauch kürzen: 367 mm minus Höhe des Pumpenauslasses (bei 42 mm sind das 325 mm). Auf die Pumpe stecken, mit Kabelbinder sichern. Die Pumpe steht mitten im Turm.],
  S(3, "wheel-tank", "Tank aufsetzen", alt: "Speicherbecken von oben mit Stopfen und Füllstutzen")[Den Schlauch von unten durch das dünne Rohr ziehen. Den Tank aufsetzen, RAD zeigt zum Rad. Den Schlauch auf den Füllstutzen stecken und ihn einrasten.],
  S(4, "wheel-gears", "Antrieb einsetzen", alt: "Großes und kleines Zahnrad neben dem Rad")[Die Stange in die Welle klopfen, bis sie am Zahnrad 12 mm herausschaut. Drähte an den Motor löten. Kleines Zahnrad mit 1 mm Abstand aufstecken. Motor ins Lager schieben, Lager am Becken einrasten.],
  S(5, "wheel-child", "Rad bauen", fit: "contain", alt: "Zwei CDs, eine gelbe Nabe und sechs halbe Rohrstücke")[Nabe mit der flachen Seite in eine CD stecken, die glänzende Seite ist innen. Sechs Schaufeln am Rand vor die Kerben kleben, alle gleich herum. Die zweite CD aufkleben. Das Rad auf die Welle schieben und die Mutter handfest drehen.],
  S(6, "wheel-start", "Starten", alt: "Fertiger Prüfstand")[Die zwei Füße auf der Turmseite am Tisch festklemmen. 1,1 Liter kühles Wasser bis „MAX, Pumpe aus“ einfüllen. Düse und Stopfen einsetzen, Pumpe an. Läuft Wasser in den Überlauf: Stange in die zwei Schlitze legen, großes Zahnrad zum Motor. Stopfen ziehen.],
), (
  S(1, "wheel-gauge", "Check first", fit: "contain", alt: "Fit gauge with three rings and a slot")[Try pipe and rod in the fit gauge and the gear on the motor. Fill the test cup with water and stand it on paper for a day. The paper must stay dry.],
  S(2, "wheel-tower", "Build the tower", alt: "Test bench cut open, with pump, hose, pipes and wheel")[Press four pipes into the basin. Cut the hose: 367 mm minus the height of the pump outlet (for 42 mm that is 325 mm). Push it onto the pump and secure it with a cable tie. The pump stands in the middle of the tower.],
  S(3, "wheel-tank", "Put on the tank", alt: "Tank from above with plug and cap")[Pull the hose through the thin pipe from below. Put on the tank, RAD (wheel) faces the wheel. Push the hose onto the cap and click the cap in.],
  S(4, "wheel-gears", "Fit the drive", alt: "Big and small gear beside the wheel")[Tap the rod into the shaft until it sticks out 12 mm at the gear. Solder wires to the motor. Push on the small gear with a 1 mm gap. Slide the motor into its mount and click the mount in on the basin.],
  S(5, "wheel-child", "Build a wheel", fit: "contain", alt: "Two CDs, a yellow hub and six half pieces of pipe")[Put the flat side of the hub into a CD, with the shiny side facing in. Glue six blades near the rim, where the notches point, all the same way round. Glue on the second CD. Slide the wheel onto the shaft and tighten the nut by hand.],
  S(6, "wheel-start", "Start", alt: "Finished test bench")[Clamp the two feet on the tower side to the table. Pour in 1.1 litres of cool water up to "MAX, Pumpe aus" (pump off). Put in nozzle and plug, pump on. When water runs into the overflow, lay the rod into the two slots, big gear towards the motor. Pull the plug.],
)))

#v(3mm, weak: true)
#grid(columns: (1fr, 76mm), column-gutter: 5.5mm,
  {
    h(t("Das Experiment", "The experiment"))
    t([Ratet zuerst, welches Rad gewinnt. Lest die Spannung ab, wenn das Rad gleichmäßig läuft (Messbereich 2 V Gleichspannung). Vor dem Radwechsel den Stopfen schließen, das Rad mit der Stange herausheben und die Mutter lösen.],
      [First guess which wheel will win. Read the voltage when the wheel runs steadily (range 2 V DC). Before you change the wheel, close the plug, lift the wheel out by its rod and undo the nut.])
    v(2mm, weak: true)
    t([Am Turm zeigen die offenen Schaufeln nach oben. Probiert auch weniger Schaufeln oder dünneres Rohr. Die Rechnung sagt 0,4 bis 1,2 Volt mit der 8-mm-Düse.],
      [On the tower side the open sides of the blades point up. Try fewer blades or thinner pipe too. The calculation says 0.4 to 1.2 volts with the 8 mm nozzle.])
  },
  write-table(first-fill: white, columns: (1.2fr, 1fr, 1fr), rows: 4, row: 5.4mm,
      [*#t("Rad von", "Wheel by")*], [*#t("Schaufeln", "Blades")*], [*#t("Spannung", "Voltage")*],
      ..(([], unit(t("Stück", "number")), unit(t("Volt", "volts"))) * 4)),
)

#v(3mm, weak: true)
#warn-box(t("Sicherheit: Wasser und Strom", "Safety: water and electricity"), { set text(size: 8.1pt); t(bullets(color: warn, gap: 1.6mm,
    [Nur die 12-V-Pumpe mit Akkupack benutzen, nie Netzstrom. Nur am Motor messen, nie an der Steckdose.],
    [Stromquelle und Schalter bleiben mindestens 2 m entfernt, nicht auf dem Tisch und nicht darunter. Das Kabel hängt in einem Bogen, der tiefer liegt als der Stecker.],
    [Erst den Stopfen schließen, dann das Rad anfassen. Nie ein Rad im Strahl festhalten. Niemand stützt sich auf den Turm.],
    [Düsen, Füllstutzen, Nabe, Mutter und kleines Zahnrad kann man verschlucken. Nicht für Kinder unter 3 Jahren.],
    [Erwachsene sägen und löten. Zum Kleben eine Pistole mit niedriger Temperatur nehmen, ein Erwachsener bleibt dabei.],
    [Nur kühles Wasser. PLA wird bei etwa 55 °C weich, den Prüfstand nicht im heißen Auto lassen.],
    [Kleine Kinder nie allein an einem Becken mit Wasser lassen.],
  ), bullets(color: warn, gap: 1.6mm,
    [Use only the 12 V pump with a battery pack, never mains power. Measure only at the motor, never at a wall socket.],
    [The power source and the switch stay at least 2 m away, not on the table and not under it. The cable hangs in a loop that is lower than its connector.],
    [First close the plug in the tank, then touch the wheel. Never hold a wheel in the jet. Nobody leans on the tower.],
    [Nozzles, cap, hub, nut and small gear can be swallowed. Not for children under 3.],
    [Adults do the sawing and soldering. They stay with the children during hot gluing. Use a low temperature glue gun.],
    [Cool water only. PLA gets soft at about 55 °C, so do not leave the bench in a hot car.],
    [Never leave small children alone near a basin of water.],
  )) })
