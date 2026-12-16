# Hero Rush – Backlog 3: Die Weltreise

Wunsch des Auftraggebers (sinngemäß): Statt drei sich wiederholender Stadtviertel läuft man durch eine Reise. Erst die weltbekannten Städte mit ihren bekannten Gebäuden (die Strecke pro Stadt muss passen), und je weiter man kommt, desto verrückter wird es: Wüste, über das Meer, irgendwann verlässt man die Erde, Weltall, am Ende rennt man auf ein Schwarzes Loch zu. Züge/Busse und alle Objekte passen sich an den Ort an.

## Grundsätze
- Alles selbst gebaut (Three.js-Grundformen, Extrude/Lathe, Canvas-Texturen, eigene Shader). Wahrzeichen sind STILISIERTE Eigenbauten, erkennbar an Silhouette und Farbe – keine Logos, keine Markennamen, keine fremden Modelle.
- Kollisionsmaße aller Hindernisse bleiben IDENTISCH (Barriere, Balken, Bus 2,0×3,1×12, Rampe, Kiste). Nur das Aussehen wechselt je Welt ("Skin"). Fairness-Regeln unverändert.
- Ruhiges Bild, auch im Weltall/Schwarzen Loch: langsam, groß, schön – kein Flackern.
- Performance: Wahrzeichen sind wenige, große Objekte am Rand (Hintergrund), einmal erzeugt und wiederverwendet; Weltwechsel ohne Ruckler (Objekte vorab beim Laufstart oder schrittweise erzeugen).

## Die Reise (Strecke in m; 600–1200 m je Abschnitt ≈ 15–30 s)
| # | id | Name | von m | Wahrzeichen / Kulisse | Bus-Skin | Boden/Strecke |
|---|---|---|---|---|---|---|
| 0 | heim | Hero City | 0 | heutige Abendstadt | Stadtbus | Gleise |
| 1 | paris | Paris | 800 | Eiffelturm, Triumphbogen, Häuser mit Mansarddächern | Straßenbahn | Gleise, Pflaster |
| 2 | london | London | 1700 | Uhrturm mit Parlament, Turmbrücke | roter Doppeldecker | Gleise |
| 3 | rom | Rom | 2600 | Kolosseum, Säulen | Straßenbahn ocker | Gleise, Pflaster |
| 4 | newyork | New York | 3400 | Freiheitsstatue (Silhouette), Wolkenkratzer mit Spitze | gelbe Taxi-Kolonne als Block | Gleise |
| 5 | tokio | Tokio | 4400 | roter Gitterturm, Pagode, Neon | weißer Schnellzug | Gleise |
| 6 | dubai | Dubai | 5400 | sehr hoher Nadelturm, Segel-Hotel-Silhouette | Luxus-Bus | Gleise in Sand |
| 7 | wueste | Wüste | 6200 | Pyramiden, Dünen, Oase, Kakteen | Karawanen-Wagen / Felsblock | Sandpiste |
| 8 | meer | Über das Meer | 7300 | offenes Meer, Leuchtturm, ferne Schiffe, Wale (selten, langsam) | Frachtkahn/Container | Steg/Brücke über Wasser |
| 9 | himmel | Über den Wolken | 8500 | Wolkenmeer, Luftschiffe, Flugzeug fern | Luftschiff-Gondel | Wolken-/Lichtbrücke |
| 10 | orbit | Orbit | 9600 | Erde unter/neben der Strecke, Raumstation, Satelliten | Raumtransporter | Leuchtschiene |
| 11 | weltall | Weltall | 10800 | Mond, Ringplanet, Asteroiden, Sterne, Nebel | Asteroidenbrocken/Frachter | Leuchtschiene |
| 12 | loch | Schwarzes Loch | 12200 → ∞ | Schwarzes Loch mit Leuchtscheibe am Horizont, wird größer, Raumzeit-Gitter | Monolith | schwebende Plattformen (gleich breit) |

Nach "loch" endet die Reise nicht: Strecke läuft weiter, das Schwarze Loch kommt näher (rein optisch, ruhig).

## Aufgabenteilung
### Gameplay (Umsetzer) – ZUERST, Grundgerüst
1. `WORLDS`-Tabelle mit obigen Daten (id, name, from, palette {sky[6], fog, hemi, key, sun, glow}, style {Gewichte wie ZONE_STYLE}, skin-id) und `worldAt(dist)` → {i, w, into, fade}. Ersetzt `THEMES`/`ZONE_LEN`/`ZONE_STYLE`-Zyklus: `applyTheme` blendet zwischen Welt i und i+1 in den letzten 100 m; `spawnRow`-Gewichte aus `WORLDS[i].style`; Verschnaufstrecke und Mutprobe-Tor beim Weltwechsel statt Viertelwechsel; Musik `sfx.setZone(i)` (Audio-Agent bildet i auf Stücke ab); Weltname-Toast beim Ankommen.
2. Weltabhängige Spielmischung (z. B. Meer: mehr Balken = Ladekräne; Weltall: mehr Kisten = Gesteinsbrocken; Schwarzes Loch: mehr Muster), Fairness unverändert, Simulation.
3. Statistik: `stats.bestWorld`; Mission "Erreiche <Welt>"; Tagesaufgabe-Pool ergänzen.
4. Schnittstelle für Grafik dokumentieren: `game.world` (Index), `WORLDS[i].skin`, Hook-Funktionen, die die Grafik-Agenten liefern: `worldSkin(o)`, `makeLandmark(worldId, k)`, `envForWorld(i)` – bis sie existieren, mit Standardverhalten.

### Grafik-Welt
Je Welt: Boden/Strecke (Gleise → Sandpiste → Steg über Wasser → Wolkenbrücke → Leuchtschiene → schwebende Plattformen), Rand-Kulisse (Häuser im Stil der Stadt, Dünen, Wasserfläche mit sanften Wellen, Wolken, Weltraum ohne Boden), Hindernis-Skins (siehe Tabelle) bei identischen Maßen, Himmel/Licht-Paletten. Übergänge weich.

### Wahrzeichen (neuer Agent)
`makeLandmark(worldId)` → wenige große, hochwertige, stilisierte Modelle je Welt, die am Streckenrand bzw. im Hintergrund auftauchen und vorbeiziehen (einmal je Welt groß, ggf. kleinere Wiederholungen). Dazu die Kulissen-Höhepunkte: Pyramiden, Leuchtturm, Wale, Luftschiffe, Erde, Ringplanet, Schwarzes Loch (Shader: dunkle Scheibe, leuchtende Akkretionsscheibe, sanfte Lichtbeugung), Raumzeit-Gitter.

### Audio
Musik je Welt (13 Abschnitte; mindestens eigene Stücke für: Stadt-Gruppe mit Variationen je Stadt, Wüste, Meer, Himmel, Weltall, Schwarzes Loch – dort dunkler, tiefer, langsam anschwellend). `sfx.setZone(i)` mit Welt-Index.

### UI
Ankunfts-Banner (Name + Distanz, ruhig, 2 s), dezente Reise-Leiste im HUD (Fortschritt zur nächsten Welt), Reise-Seite im Menü ("Weltkarte": erreichte Welten hell, noch nicht erreichte als Umriss), Game Over: "Du bist bis <Welt> gekommen".

### Tester
Fairness je Welt, Übergänge, Performance beim Weltwechsel (keine Ruckler), Speicher über lange Läufe (bis 15.000 m), Weltall ohne Boden-Artefakte.
