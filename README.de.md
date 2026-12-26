# Energie-Experimente

[English](README.md) · [Sicherheit](SAFETY.de.md) · [Mithelfen](#mithelfen) · [Downloads](https://github.com/Andymulb/energie-experimente/releases/latest)

![Die Archimedische Schraube aufgeschnitten: Das Wasser liegt in einzelnen Taschen in der Schraube](animations/screw-pump/video/screw-pump.poster.de.png)

Mit fünf Bausätzen aus dem 3D-Drucker und fünf kurzen Filmen finden Kinder heraus, wie eine Dampfmaschine mit Puste läuft, wie Wasser nach oben steigt, wie ein Wasserrad Strom macht, wie Dampf ein Boot antreibt und warum Wasser in einer Richtung leicht und in der anderen langsam fließt.

Das Material kommt vom Energiestammtisch Tacherting, einer ehrenamtlichen Gruppe in Oberbayern. Alles darf gedruckt, verändert und weitergegeben werden.

| Bausatz | Frage | Film, 95 s | Druckdateien |
|---|---|---|---|
| [Dampfmaschine](dampfmaschine/README.md), angetrieben nur mit Puste | Wie läuft eine Dampfmaschine mit Puste? | <!-- film link steam-engine --> [Film ansehen](https://www.energie-tacherting.de/experimente/dampfmaschine/), [laden](https://github.com/Andymulb/energie-experimente/releases/latest/download/steam-engine.voice.de.mp4) | [steam-engine-kit.zip](https://github.com/Andymulb/energie-experimente/releases/latest/download/steam-engine-kit.zip) |
| [Archimedische Schraube](archimedische-schraube/README.md) | Wasser fließt bergab. Wie steigt es hier nach oben? | <!-- film link screw-pump --> [Film ansehen](https://www.energie-tacherting.de/experimente/archimedische-schraube/), [laden](https://github.com/Andymulb/energie-experimente/releases/latest/download/screw-pump.voice.de.mp4) | [screw-pump-kit.zip](https://github.com/Andymulb/energie-experimente/releases/latest/download/screw-pump-kit.zip) |
| [Wasserkraftwerk](wasserkraftwerk/README.md) für selbst gebaute Wasserräder | Kann ein Wasserrad seine eigene Pumpe antreiben? | <!-- film link water-wheel --> [Film ansehen](https://www.energie-tacherting.de/experimente/wasserrad/), [laden](https://github.com/Andymulb/energie-experimente/releases/latest/download/water-wheel.voice.de.mp4) | [hydropower-kit.zip](https://github.com/Andymulb/energie-experimente/releases/latest/download/hydropower-kit.zip) |
| [Dampfboot](dampfboot/README.md). Offene Flamme, zuerst die [Sicherheitsregeln](SAFETY.de.md#dampfboot) lesen | Warum fährt das Boot vorwärts, wenn gleich viel Wasser wieder hineinfließt? | <!-- film link steam-boat --> [Film ansehen](https://www.energie-tacherting.de/experimente/dampfboot/), [laden](https://github.com/Andymulb/energie-experimente/releases/latest/download/steam-boat.voice.de.mp4) | [steam-boat-kit.zip](https://github.com/Andymulb/energie-experimente/releases/latest/download/steam-boat-kit.zip) |
| [Teslaventil](teslaventil/README.md) | Warum ist ein Ventil so viel langsamer, wenn beide gleich gebaut sind? | <!-- film link tesla-valve --> [Film ansehen](https://www.energie-tacherting.de/experimente/teslaventil/), [laden](https://github.com/Andymulb/energie-experimente/releases/latest/download/tesla-valve.voice.de.mp4) | [tesla-valve-kit.zip](https://github.com/Andymulb/energie-experimente/releases/latest/download/tesla-valve-kit.zip) |

Die Seiten der Bausätze sind auf Englisch. Die Teile haben deutsche Namen. Zu jedem Bausatz gibt es ein deutsches Blatt für den Tisch. Es liegt im Ordner des Bausatzes.

## Das erste Teil drucken

1. Die ZIP-Datei laden und entpacken. Zuerst die `README.txt` lesen, sie enthält die Sicherheitsregeln auf Deutsch.
2. Die `.3mf`-Datei in Bambu Studio öffnen und Platte 1 wählen. Alle Einstellungen sind gespeichert.
3. Das Filament und die Druckplatte auswählen, die im Drucker sind. Die Projekte für PLA sind auf die Cool Plate eingestellt. Dann Platte 1 drucken.

**Teslaventil:** Das PETG zuerst 8 Stunden bei 65 °C trocknen und einen dünnen Film Kleber auf die glatte Platte streichen. Ohne Kleber kann PETG die Beschichtung der Platte abreißen.

Alle Zahlen sind berechnet. Drucke zuerst ein Teil und prüfe, ob es passt.

Die Projekte sind für den Bambu Lab X1 Carbon mit 0,4-mm-Düse gemacht. Für andere Drucker gibt es STL-Dateien, die nötigen Einstellungen stehen in der `README.txt`. Dampfmaschine, Pumpe, Wasserkraftwerk und Boot werden aus PLA gedruckt, das Ventil aus klarem PETG. Für die Dampfmaschine, das Wasserkraftwerk und das Boot muss man einige Teile kaufen, die Listen stehen auf den Seiten der Bausätze.

## Mithelfen

- **Drucken und [berichten](https://github.com/Andymulb/energie-experimente/issues/new?template=i-printed-it.yml).** Auch was nicht passt, hilft uns weiter.
- **[Einen Film übersetzen](https://github.com/Andymulb/energie-experimente/issues/new?template=translate-a-film.yml).** Dafür füllst du eine Tabelle mit etwa 200 Wörtern aus.
- **[Einen Fehler oder eine Idee melden](https://github.com/Andymulb/energie-experimente/issues/new?template=mistake-or-idea.yml).**

Du kannst auf Deutsch schreiben. Wir arbeiten ehrenamtlich, eine Antwort kann zwei Wochen dauern. Bitte keine Fotos schicken, auf denen Kinder zu erkennen sind. Mehr steht auf Englisch in [CONTRIBUTING.md](CONTRIBUTING.md). Ohne GitHub-Konto erreichst du uns über die [Kontaktseite](https://www.energie-tacherting.de/kontakt/). Dateien kann man dort nicht anhängen. Schreib uns zuerst, dann sagen wir dir, wohin du sie schicken kannst.

## Lizenz

Filme, Texte, Bilder und 3D-Modelle stehen unter [CC BY 4.0](LICENSE), alle `.py`- und `.sh`-Dateien unter [MIT](tools/LICENSE). Du darfst sie auch in Schulbüchern und gewerblich verwenden. Bitte nenne die Quelle mit dieser Zeile und schreibe dazu, wenn du etwas geändert hast:

```text
Energiestammtisch Tacherting, https://www.energie-tacherting.de, CC BY 4.0
```

Es gibt keine Gewährleistung. Bau und Benutzung geschehen auf eigene Verantwortung.

Entwürfe, Skripte, Texte und Filme haben wir mit viel Hilfe von KI gemacht. Die Stimme in den Filmen ist KI-generiert.

[Energiestammtisch Tacherting](https://www.energie-tacherting.de) · [Kontakt](https://www.energie-tacherting.de/kontakt/) · [Impressum](https://www.energie-tacherting.de/impressum/)
