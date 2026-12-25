#import "common.typ": *
#show: sheet.with(
  kit: t("dampfboot", "steam-boat"), size: t(8.7pt, 8.9pt), hero-height: 36mm, hero-ratio: 1.46,
  kicker: t("Bausatz Dampfboot", "Steam boat kit (Dampfboot)"),
  title: t("Ein Boot ohne Propeller", "A boat without a propeller"),
  lead: t([Ein Teelicht heizt eine Rohrspule. Das Wasser darin kocht und schießt hinten in kurzen Stößen hinaus. So fährt das Boot.],
    [A tea light heats a coil of tube. The water in it boils and shoots out at the back in short pulses. So the boat putters forward.]),
  hero: "boat-hero", hero-alt: t("Orange-weißes Boot auf dem Wasser. Ein Teelicht brennt unter einer Rohrspule aus Messing.", "Orange and white boat on the water. A tea light burns under a coil of brass tube."),
  facts: (
    (t("Alter", "Age"), t([ab etwa 9 Jahren, nur zusammen mit Erwachsenen], [from about 9 years, only together with adults])),
    (t("Druckzeit", "Print time"), t([2,5 Stunden für Boot und Biegehilfe], [2.5 hours for boat and bending jig])),
    (t("Material", "Material"), t([109 g PLA, weiß und eine Farbe], [109 g of PLA, white and one colour])),
    (t("Dazukaufen", "To buy"), t([Messingrohr, Schlauch, Filz, Teelichter], [brass tube, hose, felt pad, tea lights])),
  ),
)

#warn-box(t("Sicherheit zuerst: offene Flamme und heißes Metall", "Safety first: open flame and hot metal"), {
  set text(size: 9pt)
  grid(columns: (1fr, 1fr), column-gutter: 6mm,
    t(bullets(color: warn, gap: 2mm,
      [*Nur Erwachsene zünden an, nie Kinder.* Sie bleiben die ganze Zeit direkt daneben.],
      [*Nur draußen, nur bei Windstille, nur im Schatten.* Erst anzünden, wenn das Boot auf dem Wasser ist. Nie auf dem Tisch.],
      [*Nur in einem Becken, in dem Sie das Boot immer erreichen.* Nicht auf einem Teich oder See.],
      [*Für jede Fahrt ein neues Teelicht. Spätestens nach 30 Minuten auspusten.* Der Filz hält die Wärme im Becher. Ist fast kein Wachs mehr da, kann alles auf einmal brennen.],
      [*Tuckert das Boot nicht mehr,* das Licht spätestens nach 2 Minuten auspusten.],
    ), bullets(color: warn, gap: 2mm,
      [*Only adults light it, never children.* They stay right beside it the whole time.],
      [*Only outdoors, only without wind, only in the shade.* Light it only when the boat is on the water. Never on a table.],
      [*Only in a basin where you can always reach the boat.* Not on a pond or lake.],
      [*A new tea light for every run. Blow it out after 30 minutes at the latest.* The felt keeps the heat in the cup. When hardly any wax is left, all of it can catch fire at once.],
      [*When the boat stops puttering,* blow the light out after 2 minutes at the latest.],
    )),
    t(bullets(color: warn, gap: 2mm,
      [*Nach jedem Auspusten 5 Minuten warten.* Erst dann das Rohr anfassen oder das Boot herausnehmen. Solange das Licht brennt, das Boot nicht hochheben und nur langsam an der Schnur ziehen.],
      [*Beide Rohrenden müssen immer offen sein.* Nie zuhalten, verstopfen oder knicken, sonst kann sich Dampf stauen.],
      [*Haare zurückbinden* und weite Ärmel von der Flamme fernhalten.],
      [*Kinder nie allein am Wasser lassen.* Kleine Teile sind nichts für Kinder unter 3 Jahren.],
      [*Brennt das Wachs: nie Wasser nehmen!* Ein Erwachsener legt eine Löschdecke darüber. Sie liegt schon vor dem Anzünden am Becken bereit. Geht das Feuer nicht aus, alle wegbringen und 112 rufen.],
    ), bullets(color: warn, gap: 2mm,
      [*Wait 5 minutes every time you blow the light out.* Only then touch the tube or lift the boat out. While the light burns, do not lift the boat and only pull it slowly by its string.],
      [*Both ends of the tube must always be open.* Never cover, block or kink them, or steam can build up.],
      [*Tie back long hair* and keep loose sleeves away from the flame.],
      [*Never leave children alone at the water.* Small parts are not for children under 3.],
      [*Burning wax: never use water!* An adult covers it with a fire blanket. The blanket lies ready at the basin before you light anything. If the fire does not go out, move everyone away and call the fire service (112 in Europe).],
    )))
})

#v(3.6mm, weak: true)
#grid(columns: (89mm, 1fr), column-gutter: 6mm,
  {
    h(t("Das brauchen Sie", "You need"))
    text(weight: "bold", fill: brand, t("Für jedes Boot, genau in diesen Maßen", "For each boat, in exactly these sizes"))
    v(2mm, weak: true)
    t(bullets(
      [weiches Messingrohr, 500 mm lang, 3 mm dick, Wand 0,5 mm],
      [Silikonschlauch, innen 3 mm, außen 5 mm, 2 × 12 mm lang],
      [runder Filz zum Aufkleben, 33 mm breit, 6 mm dick],
      [Teelichter im Aluminiumbecher, 38 mm breit, 15–17 mm hoch],
    ), bullets(
      [500 mm of brass tube, soft, 3 mm outside, 0.5 mm wall],
      [silicone hose, 3 mm inside, 5 mm outside, 2 × 12 mm long],
      [round self-adhesive felt pad, 33 mm wide, 6 mm thick],
      [tea lights in aluminium cups, 38 mm wide, 15–17 mm high],
    ))
    v(2.8mm, weak: true)
    text(weight: "bold", fill: brand, t("Für die Gruppe", "For the group"))
    v(2mm, weak: true)
    t(bullets(
      [*Löschdecke,* langes Feuerzeug, Schnur, Wasserbecken, mindestens 1,5 m lang],
      [Rohrschneider, Feile, 2-mm-Bohrer, Schere],
      [Brett, vier Schrauben 4 x 16 mm, zwei Zwingen],
      [Spritze mit 10 ml und 5 cm Silikonschlauch],
      [Küchenwaage, Maßband, Stoppuhr],
    ), bullets(
      [*fire blanket,* long lighter, string, water basin, at least 1.5 m long],
      [tube cutter, file, 2 mm drill bit, scissors],
      [board, four screws 4 x 16 mm, two clamps],
      [10 ml syringe with 5 cm of silicone hose],
      [kitchen scales, tape measure, stopwatch],
    ))
  },
  {
    h(t("Drucken", "Print it"))
    t([In der Datei für Bambu Studio sind alle Werte gespeichert. Für andere Drucker nehmen Sie die STL-Dateien und diese Werte:],
      [The file for Bambu Studio holds all settings. For other printers use the STL files and these settings:])
    v(2.2mm, weak: true)
    set text(size: 8.4pt)
    plain-table(columns: (auto, 1fr), head: false, ..t((
      [*Material*], [PLA, unten weiß. Ab 21,8 mm Höhe die Farbe wechseln. Helles Plastik bleibt kühler.],
      [*Größe*], [Boot 235 x 86 x 36 mm, Biegehilfe 200 x 61 x 19 mm],
      [*Schicht*], [0,2 mm, 5 untere und 4 obere, keine Stützen],
      [*Wände*], [3 Wände, je 0,62 mm breit, Naht zufällig],
      [*Füllung*], [Boot 10 % Lightning, Biegehilfe 6 % Gitter],
      [*Zeit*], [Boot allein 1,4 Stunden, 69 g],
    ), (
      [*Material*], [PLA, white below. Change the colour at a height of 21.8 mm. Light-coloured plastic stays cooler.],
      [*Size*], [boat 235 x 86 x 36 mm, jig 200 x 61 x 19 mm],
      [*Layers*], [0.2 mm, 5 at the bottom, 4 at the top, no supports],
      [*Walls*], [3 walls, each 0.62 mm wide, random seam],
      [*Infill*], [boat 10 % Lightning, jig 6 % grid],
      [*Time*], [boat alone 1.4 hours, 69 g],
    )))
    v(2.4mm, weak: true)
    t([*Vor der ersten Fahrt:* Das Boot wiegen, eine Stunde ohne Licht schwimmen lassen, gut abtrocknen und wieder wiegen. Ist es mehr als 1 g schwerer, ist es undicht. Dann mit 4 Wänden drucken. Das erste Boot fahren nur Erwachsene.],
      [*Before the first run:* weigh the boat, let it float for an hour without a light, dry it well and weigh it again. If it is more than 1 g heavier, it leaks. Then print it with 4 walls. Only adults run the first boat.])
    v(2.4mm, weak: true)
    t([*Filz prüfen:* Ein Erwachsener hält draußen einen zweiten Filzgleiter mit einer Zange in eine Flamme, über Stein oder Sand und mit Abstand zum Körper. Tropft er, ist er aus Kunststoff. Nehmen Sie dann einen anderen.],
      [*Check the felt:* outdoors, an adult holds a second felt pad into a flame with tongs, over stone or sand and away from the body. If it drips, it is plastic. Then use a different one.])
  },
)

#v(3.6mm, weak: true)
#card(inset: 3.5mm, grid(columns: (1fr, 82mm), column-gutter: 6mm,
  {
    h(t("Das Experiment", "The experiment"))
    t(steps(
      [*Ohne Feuer:* Hängt einen Papierstreifen auf. Haltet einen Strohhalm etwa 8 cm davor und pustet. Saugt dann. Was macht das Papier?],
      [*Mit Boot:* Messt am Becken einen Meter ab. Ein Erwachsener zündet an. Stoppt die Zeit, die das Boot dafür braucht.],
    ), steps(
      [*Without fire:* hang up a strip of paper. Hold a straw about 8 cm in front of it and blow. Then suck. What does the paper do?],
      [*With the boat:* measure one metre along the basin. An adult lights the tea light. Measure how long the boat takes.],
    ))
    v(3mm, weak: true)
    let u = unit(t("Sekunden", "seconds"))
    write-table(columns: (1.15fr, 1fr, 1fr, 1fr), rows: 1, row: 8.5mm,
      [], [*1.*], [*2.*], [*3.*], [*#t("1 Meter", "1 metre")*], u, u, u)
  },
  {
    h(t("Was passiert da?", "What is happening?"))
    t([Dampf braucht viel mehr Platz als Wasser. Er drückt das Wasser als schmalen Strahl nach hinten hinaus. Danach strömt genauso viel Wasser wieder hinein, aber von allen Seiten. Nur der Strahl verlässt das Boot. Sein Schub treibt es an.

    Die Rechnung sagt etwa 12 cm in der Sekunde. Für einen Meter sind das ungefähr 8 Sekunden.],
    [Steam needs much more room than water. It pushes the water out at the back as a narrow jet. Then the same amount of water flows back in, but from all sides. Only the jet leaves the boat. Its push drives it.

    The calculation says about 12 cm per second. That is about 8 seconds for one metre.])
  }))

#pagebreak()
#set text(size: 8.3pt)
#block(above: 0pt, below: 3mm, heading(level: 1, outlined: false, text(size: 17pt, fill: green, t("Dampfboot bauen", "Build the steam boat"))))
#h(t("Zuerst das Rohr biegen", "First bend the tube"))
#t([Schrauben Sie die Biegehilfe auf ein Brett und klemmen Sie es mit zwei Zwingen am Tisch fest. Das Rohr auf 500 mm kürzen, die Enden gerade feilen und innen mit dem Bohrer von Hand entgraten. Drücken Sie das Rohr immer 2 bis 3 cm neben dem Ring oder dem Stift. Die roten Pfeile zeigen die Stelle.],
  [Screw the bending jig onto a board and clamp the board to the table with two clamps. Cut the tube to 500 mm, file the ends straight and clear the inner burr with the drill bit, by hand. Always push the tube 2 to 3 cm beside the ring or the pin. The red arrows show the place. Words on the jig: ROHR = tube, SCHENKEL = leg, WEICH = soft, HART = hard.])
#v(2.8mm, weak: true)
#let B(n, title, alt, body) = step(n, "bend-" + str(n) + "-" + lang, title, body, height: 25mm, alt: alt, fit: "contain")
#grid(columns: (1fr,) * 3, column-gutter: 4mm, row-gutter: 3.4mm,
  ..t((
    B(1, "Haken biegen", "Das Rohr liegt am Anschlag und wird um den Ring gebogen")[Rohrende an den Anschlag legen. Das lange Ende von sich weg drücken, bis es in der Rille liegt. Das Rohr flach auf dem Tisch herumdrehen und am anderen Ende genauso. Es sieht jetzt aus wie ein Z.],
    B(2, "Bogen biegen", "Das Rohr wird zwischen Leiste und Stift gedrückt")[Den Haken um den rechten Ring legen. Das lange Ende zu sich ziehen, über die Leiste heben und zwischen Leiste und Stift drücken. Herausnehmen, herumdrehen, am anderen Ende genauso. Jetzt bleibt das Rohr drin.],
    B(3, "Spule wickeln", "Das Rohr wird um den Stift gewickelt")[In Pfeilrichtung eng um den Stift wickeln, Windung auf Windung. In der ersten Runde das freie Ende etwas anheben. Kommt der Schenkel hoch, mit einem Finger festhalten.],
    B(4, "Bis zur Marke", "Nach dreieinhalb Windungen zeigt das freie Ende zur Marke")[Nach 3,5 Windungen liegt das freie Ende über der dünnen Linie bei ROHR. Von dort weiter bis zur Marke: weiches Messing bis WEICH, hartes bis HART, halbhartes bis in die Mitte. Dann loslassen.],
    B(5, "Prüfen", "Beide Rohrenden liegen übereinander")[Beide Rohrenden liegen jetzt fast übereinander. Wenn nicht, von Hand nachbiegen. Dann das Rohr gerade nach oben herausheben.],
    B(6, "Hülsen aufschieben", "Fertiges Rohr mit zwei roten Hülsen")[Zwei Stücke Silikonschlauch abschneiden, je 12 mm. Das Rohr nass machen. Auf jedes Ende eine Hülse schieben, über die Bögen bis auf das gerade Stück.],
  ), (
    B(1, "Bend the hook", "The tube lies against the stop and is bent round the ring")[Lay the end of the tube against the stop. Push the long end away from you until it lies in the groove. Turn the tube round, flat on the table, and do the same at the other end. It now looks like a Z.],
    B(2, "Bend the curve", "The tube is pressed between rail and pin")[Lay the hook round the right ring. Pull the long end towards you, lift it over the rail and press it down between rail and pin. Take it out, turn it round and do the same at the other end. This time the tube stays in.],
    B(3, "Wind the coil", "The tube is wound round the pin")[Wind it tightly round the pin in the direction of the arrow, turn on top of turn. In the first round lift the free end a little. If the straight leg comes up, hold it down with a finger.],
    B(4, "Up to the mark", "After three and a half turns the free end points to the mark")[After 3.5 turns the free end lies over the thin line beside ROHR. Go on from there to the mark: soft brass to WEICH, hard brass to HART, half-hard brass to the middle. Then let go.],
    B(5, "Check", "Both ends of the tube lie on top of each other")[Both ends of the tube now lie almost on top of each other. If not, bend them by hand. Then lift the tube straight up and out.],
    B(6, "Push on the sleeves", "Finished tube with two red sleeves")[Cut two pieces of silicone hose, 12 mm each. Wet the tube. Push one sleeve onto each end, over the bends and onto the straight part.],
  ))
)
#v(4.6mm, weak: true)
#h(t("Dann das Boot aufbauen", "Then put the boat together"))
#let C(n, title, alt, body) = step(n, "boat-" + str(n), title, body, height: 28mm, alt: alt)
#grid(columns: (1fr,) * 3, column-gutter: 4mm, row-gutter: 3.4mm,
  ..t((
    C(1, "Rohr einklicken", "Das Rohr mit den Hülsen kommt von oben in den Halter")[Die zwei Hülsen von oben in die Rillen drücken, vorne bündig mit dem Halter. Die Spule zeigt nach vorne.],
    C(2, "Filz ankleben", "Filzgleiter unter dem Teelicht")[Folie abziehen. Den Filzgleiter genau in die Mitte unter das Teelicht kleben.],
    C(3, "Teelicht einsetzen", "Das Teelicht wird schräg unter die Spule geschoben")[Schräg unter der Spule hineinschieben. Der Filz passt in den Ring am Boden. Der Docht steht genau unter der Spule.],
    C(4, "Rohr füllen", "Eine Spritze drückt Wasser in das Rohr")[Die Schnur durch das Loch im Bug binden. Das Boot ins Wasser setzen. Mit der Spritze Wasser durchdrücken, bis keine Blasen mehr kommen. Spritze abziehen, beide Rohrenden bleiben offen.],
    C(5, "Anzünden", "Die Flamme brennt unter der Spule")[*Nur Erwachsene,* mit einem langen Feuerzeug. Erst jetzt, auf dem Wasser, im Schatten und ohne Wind.],
    C(6, "Los geht’s", "Das Boot fährt")[Nach ein bis zwei Minuten tuckert das Boot. Hört es auf, das Teelicht spätestens nach 2 Minuten auspusten.],
  ), (
    C(1, "Click in the tube", "The tube with its sleeves goes into the holder from above")[Press the two sleeves into the slots from above, flush with the front of the holder. The coil points to the bow.],
    C(2, "Stick on the felt", "Felt pad under the tea light")[Peel off the film. Stick the felt pad exactly in the middle under the tea light.],
    C(3, "Put in the tea light", "The tea light is slid under the coil at an angle")[Tilt it and slide it in under the coil. The felt fits into the ring on the floor. The wick stands exactly under the coil.],
    C(4, "Fill the tube", "A syringe pushes water into the tube")[Tie the string through the hole in the bow. Set the boat on the water. Push water through with the syringe until no more bubbles come. Pull off the syringe, both tube ends stay open.],
    C(5, "Light it", "The flame burns under the coil")[*Adults only,* with a long lighter. Only now, on the water, in the shade and without wind.],
    C(6, "Off it goes", "The boat is moving")[After one or two minutes the boat putters. When it stops, blow the light out after 2 minutes at the latest.],
  ))
)
#v(4.2mm, weak: true)
#card(inset: (x: 3.5mm, y: 3mm), {
  h(t("Wenn etwas nicht klappt", "If something does not work"))
  grid(columns: (1fr, 1fr), column-gutter: 6mm,
    t(bullets(
      [*Es tuckert nach 3 Minuten noch nicht:* auspusten, 5 Minuten warten, das Rohr noch einmal füllen und ein neues Teelicht nehmen.],
      [*Es fährt im Kreis nach links:* beide Rohrenden etwas nach rechts biegen. Und umgekehrt.],
    ), bullets(
      [*It does not putter after 3 minutes:* blow the light out, wait 5 minutes, fill the tube again and take a new tea light.],
      [*It goes round in circles to the left:* bend both tube ends a little to the right. And the other way round.],
    )),
    t(bullets(
      [*Wasser im Boot:* auspusten, abkühlen lassen und ausleeren.],
      [*Filz nass oder voll Wachs:* wegwerfen und einen neuen nehmen.],
    ), bullets(
      [*Water in the boat:* blow the light out, let it cool down and empty the boat.],
      [*Felt pad wet or waxy:* throw it away and take a new one.],
    )))
})
