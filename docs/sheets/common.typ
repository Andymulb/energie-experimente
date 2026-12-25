// Common design of all instruction sheets. The words are in the file of each kit.
#let lang = sys.inputs.at("lang", default: "de")
#let t(de, en) = if lang == "de" { de } else { en }
#let site = "energie-tacherting.de/" + t("experimente", "en/experiments") // the kit of a sheet is the name of its page there

#let ink = rgb("#1b1d1c")
#let green = rgb("#003324")
#let brand = rgb("#007956")
#let mint = rgb("#00d397")
#let soft = rgb("#e8f8f2")
#let line-color = rgb("#b9cdc6")
#let warn = rgb("#c2410c")
#let warn-soft = rgb("#fff3e6")

#let h(body, color: green) = block(above: 0pt, below: 2.7mm, sticky: true, heading(level: 2, outlined: false, text(size: 12pt, weight: "bold", fill: color, body)))
#let h3(body) = block(above: 3.6mm, below: 2mm, sticky: true, heading(level: 3, outlined: false, text(size: 9.2pt, weight: "bold", fill: brand, body)))
#let pic(name, alt, ..size) = box(radius: 1.6mm, clip: true, image("img/" + name + ".jpg", alt: alt, fit: "cover", ..size))
#let card(body, fill: soft, stroke: none, inset: 3mm, ..more) = block(width: 100%, fill: fill, stroke: stroke, radius: 2.2mm, inset: inset, ..more, body)

// number in a circle
#let num(n, fill: brand, size: 5mm) = box(width: size, height: size, radius: 50%, fill: fill, align(center + horizon, text(fill: white, weight: "bold", size: size * 0.6, str(n))))

// numbered step without picture
#let steps(..items, start: 1, gap: 1.6mm) = grid(
  columns: (5mm, 1fr), column-gutter: 2mm, row-gutter: gap,
  ..items.pos().enumerate().map(((i, b)) => (num(i + start), pad(top: 0.55mm, b))).flatten()
)

// step with picture on top
#let step(n, picture, title, body, height: 30mm, alt: "", fit: "cover") = block(breakable: false, {
  box(width: 100%, height: height, {
    box(radius: 1.6mm, clip: true, fill: rgb("#edf1f4"), image("img/" + picture + ".jpg", alt: alt, fit: fit, width: 100%, height: height))
    place(top + left, dx: 1.2mm, dy: 1.2mm, num(n, size: 6mm))
  })
  v(1.9mm, weak: true)
  text(weight: "bold", fill: green, title)
  linebreak()
  body
})

// step with a small picture on the left
#let side-step(n, picture, title, body, size: 24mm, height: auto, alt: "", fit: "cover") = grid(columns: (size, 1fr), column-gutter: 2.4mm,
  box(width: size, {
    box(radius: 1.6mm, clip: true, fill: rgb("#edf1f4"), image("img/" + picture + ".jpg", alt: alt, fit: fit, width: size, height: if height == auto { size } else { height }))
    place(top + left, dx: 1mm, dy: 1mm, num(n, size: 5.4mm))
  }),
  { text(weight: "bold", fill: green, title); linebreak(); body })

#let bullets(..items, gap: 1.7mm, color: brand) = grid(
  columns: (2.2mm, 1fr), column-gutter: 1.2mm, row-gutter: gap,
  ..items.pos().map(b => (text(fill: color, weight: "bold", "•"), b)).flatten()
)

#let plain-table(columns: auto, head: true, ..cells) = table(
  columns: columns, stroke: (x, y) => (bottom: 0.5pt + line-color), inset: (x: 1.4mm, y: 1.15mm), align: (x, y) => if x == 0 { left } else { left },
  fill: (x, y) => if head and y == 0 { soft } else { none },
  ..cells
)

// table for the results of the children, with room to write
#let write-table(first-fill: soft, columns: auto, row: 8.5mm, head-row: 6.5mm, rows: 2, ..cells) = table(
  columns: columns, rows: (auto,) + (row,) * rows, stroke: 0.7pt + brand, inset: (x: 1.8mm, y: 1.3mm),
  align: (x, y) => if y == 0 or x > 0 { center + horizon } else { left + horizon },
  fill: (x, y) => if y == 0 { soft } else if x == 0 { first-fill } else { white },
  ..cells
)
#let unit(u) = align(right + bottom, text(size: 7.4pt, fill: rgb("#4a5a54"), u))

#let h-gap = std.h(3mm)
#let warn-box(title, body) = card(fill: warn-soft, stroke: 1pt + warn, inset: (x: 3.5mm, y: 2.8mm), {
  h(color: warn, title)
  body
})

#let sheet(title: "", kicker: "", lead: [], hero: "", hero-alt: "", hero-height: 40mm, facts: (), hero-ratio: 1.42, kit: "", size: 8.8pt, body) = {
  set document(title: kicker + ": " + title, author: "Energiestammtisch Tacherting", keywords: ("CC BY 4.0", "Experiment", kicker), description: t("Anleitung zum Drucken, Bauen und Ausprobieren", "How to print, build and try it"))
  // this build of Inter has wide hyphens by default, proportional figures are the normal ones
  set text(font: "Inter", size: size, number-width: "proportional", fill: ink, lang: lang, hyphenate: false)
  show regex("\\d x \\d"): it => it.text.replace(" x ", "\u{a0}×\u{a0}")
  // keep number and unit together
  show regex("\\d (mm|cm|m|g|ml|V|A|h|Stunden|Minuten|Jahren|Liter|Volt|hours|minutes|years|litres|volts|%|°C)\\b"): it => it.text.replace(" ", "\u{a0}")
  set par(leading: 0.58em, spacing: 0.9em, justify: false)
  set page(paper: "a4", margin: (x: 12mm, top: 9mm, bottom: 12mm), footer-descent: 3mm, footer: context {
    set text(size: 7.6pt, fill: rgb("#3f4d48"))
    grid(columns: (1fr, auto), align: (left, right),
      [Energiestammtisch Tacherting, CC BY 4.0, #site], // an accessible PDF allows no links in the footer
      [#t("Alle Zahlen sind berechnet.", "All numbers are calculated.") #h-gap #t("Stand", "Version") 12/2026#if counter(page).final().first() > 1 [ #h-gap #t("Seite", "Page") #counter(page).display() #t("von", "of") #counter(page).final().first()]])
  })
  grid(columns: (1fr, auto), column-gutter: 6mm, align: (left + horizon, right + horizon),
    {
      text(size: 9pt, weight: "bold", fill: brand, kicker)
      v(2.6mm, weak: true)
      block(above: 0pt, below: 3.4mm, heading(level: 1, outlined: false, par(leading: 0.42em, text(size: 21pt, weight: "bold", fill: green, title))))
      text(size: 10pt, lead)
      v(3.4mm, weak: true)
      grid(columns: (auto, 1fr), column-gutter: 2.5mm, align: horizon,
        box(stroke: 0.6pt + line-color, radius: 1.2mm, clip: true, image("img/qr-" + kit + ".svg", width: 16mm, alt: t("QR-Code zur Seite mit dem Film", "QR code to the page with the film"))),
        text(size: 8.4pt)[*#t("Zuerst den Film ansehen", "Watch the film first")*\ #t("Er dauert etwa 95 Sekunden.", "It takes about 95 seconds.")\ #link("https://www." + site + "/" + kit + "/")[#site/#kit]])
    },
    pic(hero, hero-alt, height: hero-height, width: hero-height * hero-ratio),
  )
  v(2.6mm, weak: true)
  card(inset: (x: 3mm, y: 2mm), grid(columns: (1fr,) * facts.len(), column-gutter: 3mm,
    ..facts.map(((a, b)) => [#text(size: 7.8pt, fill: brand, weight: "bold", a)\ #b])))
  v(4.2mm, weak: true)
  body
}
