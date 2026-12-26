#import "common.typ": *
#show: sheet.with(
  kit: t("dampfmaschine", "steam-engine"), size: 8.6pt, hero-height: 40mm, hero-ratio: 0.95,
  kicker: t("Bausatz Dampfmaschine", "Steam engine kit (Dampfmaschine)"),
  title: t("Wie läuft eine Dampfmaschine mit\u{a0}Puste?", "How can breath run a steam engine?"),
  lead: t([Du pustest nur in eine Richtung. Trotzdem geht der Kolben auf und ab.],
    [You always blow in the same direction. But the piston goes up and down.]),
  hero: "engine-hero", hero-alt: t("Kleine Maschine mit weißem Zylinder, türkisem Rad, gelber Stange, schwarzem Kamin und grünem Mundstück.", "Small engine with a white cylinder, teal wheel, yellow rod, black chimney and green mouthpiece."),
  facts: (
    (t("Alter", "Age"), t([ab etwa 9 Jahren, mit Hilfe], [from about 9 years, with help])),
    (t("Druckzeit", "Print time"), t([2,25 Stunden je Maschine], [2.25 hours for one engine])),
    (t("Material", "Material"), t([64 g PLA je Maschine], [64 g of PLA for one engine])),
    (t("Dazukaufen", "To buy"), t([Schrauben, Lager, Muttern], [screws, bearing, nuts])),
  ),
)

// page 1, for the children
#grid(columns: (auto, 1fr), column-gutter: 4mm, h(t("Bauen", "Build it")), align(right, text(size: 8.4pt, t([Kurze Schraube: M3~×~8~mm #h-gap Lange Schraube: M3~×~16~mm], [Short screw: M3~×~8~mm #h-gap Long screw: M3~×~16~mm]))))
#let S(n, title, alt, body) = side-step(n, "engine-" + str(n), title, body, size: 32mm, height: 28.4mm, alt: alt)
#grid(columns: (1fr, 1fr), column-gutter: 5mm, row-gutter: 2.5mm,
  ..t((
    S(1, "Kolben", "Kolben, Kolbenstange und Boden, eine Schraube kommt von der Seite")[Schiebe den weißen Boden vom geraden Ende her auf die gelbe Stange. Sein hoher Rand zeigt zum Kolben. Stecke die Stange in den Kolben. Eine lange Schraube von der Seite hält sie fest.],
    S(2, "Zylinder", "Der Kolben kommt von unten in den Zylinder")[Schiebe den Kolben in den Zylinder. Unten an der Stange ist ein Ring. Seine flache Seite zeigt zu den Beinen, die Seite mit der Stufe nach vorne. Schraube den Boden mit zwei kurzen Schrauben an.],
    S(3, "Schieber", "Schieber und Ventildeckel kommen hinten an den Zylinder")[Lege den violetten Schieber in sein Bett. Die dicke Seite vom Ring zeigt nach außen. Schraube den Deckel mit vier kurzen Schrauben an. Der Schieber muss noch leicht gleiten.],
    S(4, "Rad", "Muttern, Rad, Gestell, Kugellager und Ventilkurbel in einer Reihe")[Drücke das Kugellager ins Gestell und die sechs Muttern ins Rad. Stecke die Radwelle durch das Lager. Setze die violette Kurbel auf, flache Seite an flache Seite. Eine lange Schraube hält sie.],
    S(5, "Gestell", "Der Zylinder kommt auf das Gestell, das Gestell auf den Fuß")[Schraube das Gestell mit zwei kurzen Schrauben an die Beine vom Zylinder. Dann mit zwei kurzen Schrauben an den Fuß.],
    S(6, "Stangen, Kamin, Mundstück", "Zwei Stangen, der Kamin und das Mundstück kommen an die Maschine")[*Gelb:* dicker Ring mit langer Schraube ans Rad, anderes Ende mit kurzer an die Kolbenstange. *Violett:* dicker Ring an den Schieber, anderes Ende an die Kurbel, beide mit kurzen Schrauben. Kamin einstecken, Mundstück einschrauben.],
  ), (
    S(1, "Piston", "Piston, piston rod and bottom, a screw comes in from the side")[Slide the white bottom onto the yellow rod from the straight end. Its raised rim faces the piston. Push the rod into the piston. A long screw from the side holds it.],
    S(2, "Cylinder", "The piston goes into the cylinder from below")[Push the piston into the cylinder. The rod has a ring at its lower end. The flat side of the ring faces the legs, the side with the step the front. Screw the bottom on with two short screws.],
    S(3, "Slider", "Slider and valve cover go onto the back of the cylinder")[Lay the violet slider into its bed. The thick side of its ring faces outwards. Screw the cover on with four short screws. The slider must still move freely.],
    S(4, "Wheel", "Nuts, wheel, frame, bearing and valve crank in a row")[Press the ball bearing into the frame and the six nuts into the wheel. Push the shaft of the wheel through the bearing. Put the violet crank on, flat side to flat side. A long screw holds it.],
    S(5, "Frame", "The cylinder goes onto the frame, the frame onto the foot")[Screw the frame to the legs of the cylinder with two short screws. Then screw it to the foot with two short screws.],
    S(6, "Rods, chimney, mouthpiece", "Two rods, the chimney and the mouthpiece go onto the engine")[*Yellow:* thick ring onto the wheel with a long screw, other end onto the piston rod with a short one. *Violet:* thick ring onto the slider, other end onto the crank, both with short screws. Push the chimney in, screw the mouthpiece in.],
  ))
)
#v(2.6mm, weak: true)
#card(inset: (x: 3mm, y: 2.2mm), t([*Wichtig:* Die vier Schrauben aus Schritt 6 bleiben locker. Drehe jede am Ende eine Vierteldrehung zurück.],
  [*Important:* the four screws from step 6 stay loose. At the end turn each one back a quarter turn.]))

#v(3.2mm, weak: true)
#grid(columns: (1fr, 1fr), column-gutter: 5mm,
  {
    h(t("Pusten", "Blow"))
    t(steps(gap: 0.9mm,
      [Drehe das Rad langsam von Hand. Es darf nicht klemmen.],
      [Halte den Fuß mit einer Hand fest. Schau auf das Rad und stoße es leicht gegen den Uhrzeigersinn an. Dann puste.],
    ), steps(gap: 0.9mm,
      [Turn the wheel slowly by hand. It must not stick.],
      [Hold the foot with one hand. Look at the wheel and give it a small push counterclockwise. Then blow.],
    ))
    v(2.4mm, weak: true)
    text(fill: warn, weight: "bold", t([Nur dein eigenes Mundstück! Mach Pausen, sonst wird dir schwindlig. Finger weg von Rad und Stangen.], [Only your own mouthpiece! Take breaks, or you get dizzy. Keep your fingers away from wheel and rods.]))
  },
  {
    h(t("Schau genau hin", "Watch closely"))
    t(bullets(
      [Bewegen sich die gelbe und die violette Stange gleichzeitig?],
      [Halte einen Finger über den Kamin, aber nicht darauf. Was spürst du?],
      [Hör auf zu pusten. Wie lange dreht sich das Rad noch?],
      [Stoße das Rad andersherum an und puste. Was macht es?],
    ), bullets(
      [Do the yellow rod and the violet rod move at the same time?],
      [Hold a finger over the chimney, but not on it. What do you feel?],
      [Stop blowing. How long does the wheel go on turning?],
      [Push the wheel the other way round and blow. What does it do?],
    ))
  },
)

#v(3.2mm, weak: true)
#card(inset: 2.6mm, grid(columns: (74mm, 1fr), column-gutter: 4mm,
  pic("engine-cut-" + lang, t("Maschine aufgeschnitten. Frische Luft strömt durch Mundstück und Schieber über den Kolben. Alte Luft strömt von unten zum Kamin hinaus.", "Engine cut open. Fresh air flows through mouthpiece and slider to the top of the piston. Used air flows from below out through the chimney."), width: 74mm, height: 41.8mm),
  {
    h(t("Was passiert da?", "What is happening?"))
    t(bullets(
      [Deine Luft drückt den *Kolben* nach unten. Dann strömt sie unter den Kolben und drückt ihn nach oben.],
      [Der *Schieber* lenkt die Luft um. Die Maschine bewegt ihn selbst, mit der kleinen Kurbel hinten.],
      [Die *Stange am Rad* macht aus Auf und Ab eine Drehung.],
      [Ganz oben und ganz unten kann die Luft das Rad nicht drehen. Dann hilft der Schwung vom *schweren Rad*.],
    ), bullets(
      [Your air pushes the *piston* down. Then it flows in below the piston and pushes it up.],
      [The *slider* sends the air the other way. The engine moves it by itself, with the small crank at the back.],
      [The *rod at the wheel* turns the up and down into rotation.],
      [At the very top and bottom the air cannot turn the wheel. Then the *heavy wheel* carries on.],
    ))
  }))

#v(3.2mm, weak: true)
#grid(columns: (1fr, 1fr), column-gutter: 5mm,
  {
    h(t("Versuch: Hebe ein Buch mit Puste", "Experiment: lift a book with your breath"))
    t(steps(gap: 0.7mm,
      [Lege ein Buch auf einen Gefrierbeutel.],
      [Halte den Beutel um einen Strohhalm herum fest zu.],
      [Puste durch den Strohhalm. Was macht das Buch?],
    ), steps(gap: 0.7mm,
      [Lay a book on a freezer bag.],
      [Hold the bag tightly closed round a straw.],
      [Blow through the straw. What does the book do?],
    ))
  },
  {
    h(t("Warum ist das so?", "Why is that?"))
    t([Die Luft drückt überall im Beutel gleichzeitig. Viele kleine Kräfte heben zusammen das Buch. Genauso drückt sie auf den Kolben.], [The air pushes on every spot of the bag at the same time. Many small pushes together lift the book. It pushes the piston in the same way.])
    v(2.4mm, weak: true)
    text(fill: warn, weight: "bold", t([Nimm nur deinen eigenen Strohhalm. Zieh den Beutel nie über den Kopf. Räum ihn danach weg.], [Use only your own straw. Never pull the bag over your head. Put it away afterwards.]))
  },
)

#pagebreak()
#set text(size: 9pt)
// page 2, for the helpers
#grid(columns: (1fr, auto), column-gutter: 6mm, align: (left + horizon, right + horizon),
  {
    block(above: 0pt, below: 3mm, heading(level: 1, outlined: false, text(size: 17pt, fill: green, t("Für alle, die helfen", "For the helpers"))))
    t([Drucken Sie zuerst eine Maschine, bauen Sie sie selbst zusammen und probieren Sie sie aus. Drucken Sie erst danach für die Gruppe.],
      [Print one engine first, put it together yourself and try it. Only then print for the group.])
  },
  grid(columns: (auto, auto), column-gutter: 2.5mm, align: horizon,
    align(left, text(size: 8.4pt)[*#t("Film und Druckdateien", "Film and print files")*\ #link("https://www." + site + "/" + t("dampfmaschine", "steam-engine") + "/")[#site/\ #t("dampfmaschine", "steam-engine")]]),
    box(stroke: 0.6pt + line-color, radius: 1.2mm, clip: true, image("img/qr-" + t("dampfmaschine", "steam-engine") + ".svg", width: 20mm, alt: t("QR-Code zur Seite mit Film und Druckdateien", "QR code to the page with film and print files")))),
)
#v(4.4mm, weak: true)
#grid(columns: (80mm, 1fr), column-gutter: 6mm,
  {
    h(t("Einkaufen", "To buy"))
    plain-table(columns: (1fr, auto, auto), ..t((
      [*Aus dem Baumarkt*], [*für 1*], [*für 20*],
      [Schrauben M3 x 8 mm], [13], [260],
      [Schrauben M3 x 16 mm], [3], [60],
      [Kugellager 608 (8~×~22~×~7~mm)], [1], [20],
      [Muttern M8], [6], [120],
    ), (
      [*From a hardware store*], [*for 1*], [*for 20*],
      [screws M3 x 8 mm], [13], [260],
      [screws M3 x 16 mm], [3], [60],
      [ball bearing 608 (8~×~22~×~7~mm)], [1], [20],
      [nuts M8], [6], [120],
    )))
    v(2.4mm, weak: true)
    t([Die Schrauben haben einen Zylinderkopf mit Innensechskant. Sie schneiden ihr Gewinde selbst in das Plastik.], [The screws have a cylinder head with a hexagon socket. They cut their own thread into the plastic.])
    h3(t("Dazu", "Also"))
    t(bullets(
      [Innensechskant-Schlüssel 2,5 mm],
      [kleine Feile, wasserfester Stift],
      [für den Versuch: Gefrierbeutel, Strohhalm und ein Buch],
    ), bullets(
      [2.5 mm hex key],
      [small file, waterproof pen],
      [for the experiment: freezer bag, straw and a book],
    ))
  },
  {
    h(t("Drucken", "Print it"))
    t([In der Datei für Bambu Studio sind alle Werte gespeichert. Platte 1 ist eine ganze Maschine. Für 20 Maschinen drucken Sie die Platten 2 bis 6, zusammen etwa 43 Stunden und 1,2 kg PLA.],
      [The file for Bambu Studio holds all settings. Plate 1 is one complete engine. For 20 engines print plates 2 to 6, together about 43 hours and 1.2 kg of PLA.])
    v(2.2mm, weak: true)
    plain-table(columns: (auto, 1fr, auto, auto, auto), ..t((
      [*Platte*], [*Inhalt*], [*Zeit*], [*PLA*], [*Wie oft*],
      [*1 zuerst*], [1 Maschine, 2 Kolben], [2,25 h], [64 g], [1-mal],
      [*2*], [4 Zylinder, 4 Ventildeckel], [2,92 h], [97 g], [5-mal],
      [*3*], [je 4 Böden, Kolben, Schieber und Ventilkurbeln], [1,21 h], [34 g], [5-mal],
      [*4*], [je 4 Gestelle, Stangen und Kamine], [1,46 h], [39 g], [5-mal],
      [*5*], [4 Schwungräder, 4 Füße], [2,50 h], [62 g], [5-mal],
      [*6*], [24 Mundstücke], [2,20 h], [57 g], [1-mal],
    ), (
      [*Plate*], [*Content*], [*Time*], [*PLA*], [*How often*],
      [*1 first*], [1 engine, 2 pistons], [2.25 h], [64 g], [once],
      [*2*], [4 cylinders, 4 valve covers], [2.92 h], [97 g], [5 times],
      [*3*], [4 each of bottom, piston, slider, valve crank], [1.21 h], [34 g], [5 times],
      [*4*], [4 each of frame, rods and chimney], [1.46 h], [39 g], [5 times],
      [*5*], [4 flywheels, 4 feet], [2.50 h], [62 g], [5 times],
      [*6*], [24 mouthpieces], [2.20 h], [57 g], [once],
    )))
    v(2.4mm, weak: true)
    t([*Andere Drucker:* STL-Dateien, PLA, Düse 0,4 mm, Schicht 0,2 mm, 10~% Gyroid-Füllung, keine Stützen. 2 Wände. Pleuel, Ventilstange und Ventilkurbel 3 Wände, Kolbenstange und Schieber 4 Wände. Mundstück und Kamin mit 3 mm Brim.],
      [*Other printers:* STL files, PLA, 0.4 mm nozzle, 0.2 mm layers, 10~% gyroid infill, no supports. 2 walls. Connecting rod, valve rod and valve crank 3 walls, piston rod and slider 4 walls. Mouthpiece and chimney with a 3 mm brim.])
  },
)

#v(4.4mm, weak: true)
#grid(columns: (1fr, 1fr), column-gutter: 6mm,
  {
    h(t("Vorbereiten", "Get ready"))
    t(bullets(
      [*Kolben wählen:* Der Kolben mit 25,9 mm passt, wenn er im leeren Zylinder von selbst bis zum geschlossenen Ende rutscht. Wenn nicht, nehmen Sie den mit 25,8 mm. Er liegt nur auf Platte 1. Brauchen Sie ihn für die Gruppe, ersetzen Sie damit auf Platte 3 den Kolben mit 25,9 mm.],
      [*Glätten:* den Brim von Mundstück und Kamin entfernen. Grate am Schieber und in seinem Bett abfeilen.],
      [*Mundstücke:* mit lauwarmem Wasser und Spülmittel waschen und mit Namen beschriften.],
      [*Teile sortieren:* alle Teile für ein Kind kommen in eine Schale.],
      [*Beim Bauen helfen:* Die lange Schraube in Schritt~4 drückt durch eine dünne Haut aus Plastik. Die vier Schrauben in Schritt~6 nur hineindrehen, bis sie anliegen, dann eine Vierteldrehung zurück. In der violetten Kurbel geht die Schraube schon vorher schwer. Dann nicht weiterdrehen.],
    ), bullets(
      [*Choose the piston:* let the 25.9 mm piston slide into the empty cylinder. It fits if it drops to the closed end by itself. If not, take the 25.8 mm one. It is only on plate 1. If you need it for the group, swap it in on plate 3 before you print.],
      [*Smooth the parts:* remove the brim from mouthpiece and chimney. File off burrs on the slider and in its bed.],
      [*Mouthpieces:* wash them with lukewarm water and dish soap and write the names on, one for each child.],
      [*Sort the parts:* all parts for one child go into one bowl.],
      [*Help with building:* the long screw in step~4 breaks through a thin skin of plastic. Turn the four screws in step~6 in until they touch, then back a quarter turn. In the violet crank the screw gets stiff before that. Do not turn it any further.],
    ))
  },
  {
    h(t("Der erste Start", "First start"))
    t(steps(
      [Drehen Sie das Rad einmal von Hand. Es muss ganz herum gehen, ohne zu klemmen.],
      [Halten Sie den Fuß fest. Stoßen Sie das Rad leicht an. Die Maschine läuft nur gegen den Uhrzeigersinn, wenn man auf das Rad schaut.],
      [Pusten Sie gleichmäßig in das Mundstück.],
    ), steps(
      [Turn the wheel once by hand. It must go all the way round without sticking.],
      [Hold the foot. Give the wheel a small push. The engine only runs counterclockwise when you look at the wheel.],
      [Blow steadily into the mouthpiece.],
    ))
    v(2.8mm, weak: true)
    h3(t("Zahlen zum Erzählen", "Numbers to talk about"))
    t(bullets(
      [Ein Kind pustet mit etwa 20 bis 50 mbar. Bei 50 mbar drückt die Luft auf den Kolben wie ein Gewicht von 270 g. Reibung und undichte Stellen sind nicht mitgerechnet.],
      [Unter dem Buch reichen 20 mbar auf 15 x 20 cm für ein Gewicht von 6 kg.],
      [Echte Dampfmaschinen liefen mit Dampf. Er braucht etwa 1700-mal so viel Platz wie Wasser.],
    ), bullets(
      [A child blows with about 20 to 50 mbar. At 50 mbar the air pushes the piston like a weight of 270 g. Friction and leaks are not counted.],
      [Under the book 20 mbar on 15 x 20 cm are enough for a weight of 6 kg.],
      [Real steam engines ran on steam. It needs about 1700 times as much room as water.],
    ))
  },
)

#v(4.4mm, weak: true)
#h(t("Wenn etwas nicht klappt", "If something does not work"))
#plain-table(columns: (56mm, 1fr), ..t((
  [*Was passiert*], [*Was hilft*],
  [*Die Maschine startet nicht*], [Das Rad anstoßen. Steht der Kolben ganz oben oder ganz unten, kann sie nicht von selbst anlaufen.],
  [*Sie geht schwer*], [Die vier Schrauben an den Stangen eine Vierteldrehung zurückdrehen. Rutscht der Kolben im leeren Zylinder von selbst bis zum geschlossenen Ende? Wenn nicht, den Kolben mit 25,8 mm nehmen.],
  [*Der Schieber klemmt*], [Den Deckel abnehmen und Grate am Schieber und in seinem Bett entfernen. Die vier Schrauben am Deckel nicht zu fest anziehen.],
  [*Sie macht nur eine halbe Drehung*], [Das Rad gegen den Uhrzeigersinn anstoßen. Sitzt die Ventilkurbel richtig auf der flachen Seite der Welle (Schritt 4)?],
), (
  [*What happens*], [*What helps*],
  [*The engine does not start*], [Push the wheel. It cannot start by itself when the piston is right at the top or at the bottom.],
  [*It is stiff*], [Turn the four screws at the rods back a quarter turn. Does the piston drop to the closed end of the empty cylinder by itself? If not, take the 25.8 mm one.],
  [*The slider sticks*], [Take off the cover and remove burrs from the slider and its bed. Do not tighten the four cover screws too much.],
  [*It only makes half a turn*], [Push the wheel counterclockwise. Does the valve crank sit correctly on the flat side of the shaft (step 4)?],
)))

#v(4.4mm, weak: true)
#warn-box(t("Sicherheit: nur mit Puste", "Safety: breath only"), grid(columns: (1fr, 1fr), column-gutter: 6mm,
  t(bullets(color: warn,
    [*Nur hineinpusten.* Nie Dampf, Druckluft oder eine Pumpe anschließen. PLA wird bei etwa 55 °C weich und die Teile sind nur für den Druck von Puste gemacht.],
    [*Jedes Kind hat sein eigenes Mundstück.* Nie tauschen.],
    [*Pausen machen,* sonst wird den Kindern schwindlig.],
  ), bullets(color: warn,
    [*Only blow into it.* Never connect steam, compressed air or a pump. PLA gets soft at about 55 °C and the parts are only made for the pressure of breath.],
    [*Each child has its own mouthpiece.* Never share it.],
    [*Take breaks,* or the children get dizzy.],
  )),
  t(bullets(color: warn,
    [*Finger weg von Rad und Stangen,* solange sie sich bewegen. Lange Haare zurückbinden.],
    [*Schrauben und Muttern kann man verschlucken.* Nicht für Kinder unter 3 Jahren.],
    [*Den Gefrierbeutel nie über den Kopf ziehen.* Nach dem Versuch einsammeln.],
  ), bullets(color: warn,
    [*Keep fingers away from the wheel and the rods* while they move. Tie back long hair.],
    [*Screws and nuts can be swallowed.* Not for children under 3.],
    [*Never pull the freezer bag over the head.* Collect the bags after the experiment.],
  )),
))
