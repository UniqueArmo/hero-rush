# Hero Rush – Backlog Runde 2 (Ideen- und Prüfer-Agent)

Stand: 16.12.2026. Grundlage: `team/BRIEF.md`, `docs/IDEEN.md`, `docs/BACKLOG.md`, `index.html` auf main `f223bda` (2171 Zeilen; Spiellogik, Ton, Darstellung, Oberfläche gelesen, nichts verändert).
Nichts hiervon ist ausprobiert. Die Zahlen sind aus dem Code abgeleitet: G = 32, JUMP_V = 11,5 (Scheitel 2,07 m, Luftzeit 0,72 s), Rolle 0,6 s, Tempo `min(44, 20 + dist*0,012)`, Reihenabstand `max(18, speed*0,8)`, `ZONE_LEN = 600`, Nebel endet bei 170 m, `SPAWN_Z = 140`.

Schon an andere Agenten vergeben und hier **nicht** erneut geplant: Helden-Grafik inkl. Dr. Krake 3D, Welt-/Objekt-Grafik, Toast-Warteschlange, Statistik-Seite, Game-Over „Nächstes Ziel", Einstellungs-Sheet, Stolper-/Panzerungs-Anzeige, Kistenstapel, Langzeit-Schwierigkeitskurve, Buchstaben H-E-L-D, Tagesaufgabe. Die Aufträge unten bauen teils darauf auf; das steht jeweils dabei.

---

## 1. Lücken-Analyse: Was trennt Hero Rush noch von einem fertigen, hochwertigen Mobile-Spiel?

### 1.1 Langzeit-Ziele laufen aus (größte Lücke)
- Was man kaufen kann, ist endlich: Helden 400 + 1.000 + 2.000 = 3.400 Münzen, Upgrades 3 × (150+300+600+1.000+1.500) = 10.650. Nach rund **14.050 Münzen** gibt es nur noch „Weiterlaufen" (`reviveCost`). Ab dann sind Münzen – das Hauptsammelobjekt jedes Laufs – wertlos.
- Der Punkte-Multiplikator (`scoreMult`) endet bei ×10 nach 18 Missionen. Danach bleiben Missionen ohne spürbaren Fortschritt, die Belohnungen (80/150/250) fließen in eine Bank ohne Ziel.
- Statistik-Daten (`stats`) gibt es, Statistik-Seite und Tagesaufgabe sind vergeben. Es fehlt aber etwas zum **Sammeln und Vorzeigen**: keine Erfolge, kein Rang, keine optischen Belohnungen. Bei einem Spiel für genau einen Spieler ist das der wichtigste Grund, nach Woche 2 noch zu spielen.

### 1.2 Läufe haben keinen Höhepunkt, das Ziel im Lauf ist unsichtbar
- Dr. Krake ist ein 2D-Bild (`drawVillain`), das nur nach einem Stolperer am unteren Rand auftaucht. Der Schurke des Spiels greift nie an – die Superkraft hat kein Ziel außer Hindernissen.
- Muster und Verschnaufstrecken (Version 16) geben Rhythmus, aber kein Ereignis, auf das man hinläuft. Es gibt keine freiwillige Risiko-Entscheidung außer Haarscharf.
- Die beste Strecke (`stats.bestDist`) wird gespeichert, ist im Lauf aber nirgends zu sehen. Man erfährt erst auf dem Game-Over-Bildschirm, ob man weit gekommen ist. Der stärkste „Noch-ein-Lauf"-Moment im Genre – das Überqueren der eigenen Bestmarke – fehlt.

### 1.3 Ton ist der am wenigsten entwickelte Bereich
- Es gibt genau eine Musikschleife (`sfx.startMusic`: Bass aus 4 Tönen, Arpeggio aus 8 Schritten) für alle Viertel, Menü und Showroom sind stumm.
- Der Takt hängt an `setInterval(…, 130)` und spielt jede Note „jetzt" (`ac.currentTime + 0`). Auf dem iPhone schwankt `setInterval`, sobald das Rendern das Hauptprogramm belastet – der Rhythmus stolpert genau in den hektischen Momenten. Das ist der Grund, warum Runde 1 „Musik, die mitwächst" abgelehnt hat; er ist mit einem Vorausplaner (Noten 0,2 s im Voraus auf `ac.currentTime` legen) lösbar.
- Keine Erkennungsmelodien: Viertelwechsel benutzt `sfx.pickup()`, neuer Rekord und Game Over haben keinen eigenen Klang (`crash` ist nur Rauschen).
- Ton ist der günstigste Hebel für „fühlt sich hochwertig an" bei völlig ruhigem Bild (Regel 4) – und kein Agent hat ihn bisher.

### 1.4 Abwechslung
- 3 Viertel im Kreis (1.800 m), 4 Hindernistypen (+ Kistenstapel), 3 Muster. Die Viertel unterscheiden sich nur im Licht (`THEMES`), nicht im Spiel. Wird durch Schwierigkeitskurve und Welt-Grafik teilweise angegangen; „Viertel mit Spielcharakter" deshalb erst in Runde 3 (sonst drei Agenten gleichzeitig in `spawnRow`).
- Helden unterscheiden sich seit Version 17 durch `passive` – gut. Optisch hat jeder Held genau ein Aussehen.

### 1.5 Ruhe und Feinschliff (Regel 4) – Reste im Code
Noch vorhandene Dauerbewegungen, die das Einstellungs-Sheet bei „Bewegung reduzieren" abschalten sollte (Hinweis an den UI-Agenten, kein eigener Auftrag): `dashGlow` skaliert mit `sin(t*20)`, `shieldMesh` flackert mit `sin(t*8)`, `magnetRing` pulsiert mit `sin(t*10)`, Tempo-Linien beim Dash werden jedes Bild neu gewürfelt, `drawVillain` schwankt mit `sin(g.t*2)*20` px, Kamerawackeln `wob`, `flash`, Sichtfeld +5 beim Dash.

### 1.6 Technische Stolpersteine für die neuen Aufträge
- `buildHero` legt bei jedem Aufruf neue Materialien an; der Cache `heroCache.run/show` ist nur nach Helden-ID geschlüsselt → bei Outfits muss der Schlüssel `id + Outfit` werden.
- `makePortraits` stellt die Renderer-Größe um → nur im Menü/Showroom aufrufen, nie im Lauf.
- `bankRun` läuft nach „Weiterlaufen" erneut → alles, was dort gebucht wird, als Differenz oder mit Merker.
- `spawnRow` wird gerade von mehreren Agenten angefasst (Kistenstapel, Schwierigkeitskurve, H-E-L-D). Neue Eingriffe dort nur über einen klaren Zustand am Anfang der Funktion (wie `g.pat`), nicht verstreut.

---

## 2. Ideenliste Runde 2 (neu bewertet)

Wertung: Spaß 1–5, Aufwand S/M/L, Risiken Fairness (F), Performance (P), Unruhe (U) je niedrig/mittel/hoch, Regelkonformität (R) ok/prüfen.

| Nr. | Idee | Spaß | Aufwand | F / P / U | R | Urteil |
|---|---|---|---|---|---|---|
| 1 | Rekord-Marke auf der Strecke + Meilenstein-Schilder alle 500 m | 4 | S | niedrig / niedrig / niedrig | ok | **freigegeben (A1)** – sichtbares Ziel im Lauf, Daten (`stats.bestDist`) existieren schon |
| 2 | Soundtrack je Viertel mit stabilem Takt, Stimmungs-Ebenen, Jingles | 4 | M | – / niedrig / keine | ok (WebAudio, selbst erzeugt) | **freigegeben (A2)** – neu bewertet: Vorausplaner löst das Takt-Problem aus Runde 1 |
| 3 | Mutprobe-Tor | 4 | S–M | mittel / niedrig / niedrig | ok | **freigegeben (A3)** – Toast-Warteschlange (vergeben) löst das Meldungsproblem aus Runde 1 |
| 4 | Erfolge mit Abzeichen und Heldenrang | 4 | M | – / – / keine | ok | **freigegeben (A4)** – Statistik-Daten sind da; ersetzt den Multiplikator als Antrieb |
| 5 | Outfits / Farbvarianten je Held als Münzziel | 3–4 | M | – / niedrig / keine | prüfen (keine Farbkombis bekannter Figuren) | **freigegeben (A5)** – beantwortet „Münzen wertlos ab 14.050" |
| 6 | Krake-Begegnung als Mini-Bosskampf | 5 | L | hoch / mittel / mittel | ok | **freigegeben (A6, reduziert, zuletzt)** – Krake-3D-Modell entsteht gerade; Höhepunkt des Laufs |
| 7 | Heldenstufen (Meisterschaft) | 3 | M | – / – / – | ok | später – drittes Fortschrittssystem neben Upgrades und Erfolgen; Balance mit +60 % Kraft-Dauer ungeklärt. Nach A4 erneut prüfen, evtl. als „Erfolg je Held" statt eigener Werte |
| 8 | Fünfter Held (z. B. Frost-Held mit Zeitbremse) | 4 | L | mittel / mittel / niedrig | prüfen (Name/Optik gegen bekannte Eis-Figuren) | später (Runde 3) – Grafik-Helden ist mit Neubau und Outfits ausgelastet; Punkte-Nachteil der Zeitlupe ungelöst |
| 9 | Viertel mit Spielcharakter (Gewichte je Viertel, später Hafen/Markt) | 3 | M | mittel / – / – | ok | später (Runde 3) – kollidiert jetzt mit Schwierigkeitskurve und Kistenstapel in `spawnRow` |
| 10 | „Bewegung reduzieren"-Modus | 2 | S | – / – / senkt Unruhe | ok | kein eigener Auftrag – gehört ins vergebene Einstellungs-Sheet; Schalterliste siehe 1.5 |
| 11 | Laufstart-Einlauf: Held beschleunigt in 1,0 s von 0 auf 20 m/s, erste Reihe erst ab 60 m | 2 | S | niedrig / – / niedrig | ok | später – nett, aber kein Engpass |
| 12 | Spielstand als Text sichern/wiederherstellen | 2 | S | – / – / – | ok | Hinweis an UI-Agent (Einstellungs-Sheet); kein eigener Auftrag |
| 13 | Krake-Spottsätze auf dem Game-Over-Bildschirm (8 Sätze, je nach Ursache) | 2 | S | – / – / – | ok | später, Kleinkram für den UI-Agenten, wenn „Nächstes Ziel" fertig ist |
| 14 | Neues Power-up „Zeitbremse" / „Münzregen" | 3 | M | mittel / – / niedrig | ok | abgelehnt – Münzflut bzw. Punkte-Nachteil; vier Power-ups reichen bei einem Takt von jeder 6. Reihe |
| 15 | Geister-Läufer des besten Laufs | 2 | M | – / mittel / mittel | ok | abgelehnt – Strecke ist zufällig, der Geist läuft durch Hindernisse und lenkt ab |
| 16 | Wetter (Regen im Neonviertel) | 2 | M | – / hoch / hoch | ok | abgelehnt – Regel 4 und 5 |
| 17 | Vibration bei Treffern | 2 | S | – | – | abgelehnt – Safari auf dem iPhone unterstützt die Vibrations-Schnittstelle nach meinem Kenntnisstand nicht (nicht geprüft) |

---

## 3. Freigegebene Aufträge (Reihenfolge nach Nutzen/Aufwand)

| Nr. | Auftrag | Zuständigkeit | Aufwand | Abhängigkeit |
|---|---|---|---|---|
| A1 | Rekord-Marke + Meilenstein-Schilder | Grafik-Welt | klein, ca. 30 Min. | keine (`stats.bestDist` existiert) |
| A2 | Soundtrack je Viertel, stabiler Takt, Jingles | UI (Ton) | mittel, ca. 50 Min. | mit Einstellungs-Sheet abstimmen (Musik-Lautstärke) |
| A3 | Mutprobe-Tor | Gameplay (Tor-Feinoptik: Grafik-Welt) | klein–mittel, ca. 40 Min. | Toast-Warteschlange |
| A4 | Erfolge und Heldenrang | UI | mittel, ca. 55 Min. | Statistik-Daten (da), Statistik-Seite (vergeben) |
| A5 | Outfits / Farbvarianten | Grafik-Helden (kleine Showroom-Ergänzung) | mittel, ca. 50 Min. | erst nach dem laufenden Helden-Neubau |
| A6 | Krake-Begegnung (Mini-Bosskampf) | Gameplay (Krake-Angriffspose: Grafik-Helden) | groß, ca. 90 Min. in 2 Etappen | Krake-3D-Modell; nach A3 |

Damit hat jeder Agent danach Arbeit: Grafik-Welt A1 → Tor-Optik A3; UI A2 → A4; Gameplay A3 → A6; Grafik-Helden A5 → Krake-Pose für A6.

Für alle gilt: Regeln aus `BRIEF.md` (nichts aus dem Internet, keine Emojis, kein neues Kamerawackeln, keine Allokation pro Bild, Speicherstand nur um neue Schlüssel erweitern, `sw.js` nicht anfassen). Testen über den `__qa`-Hook und `integ.py`.

---

### A1 (klein, ca. 30 Min.) – Rekord-Marke und Meilenstein-Schilder  [Grafik-Welt]

**Ziel aus Spielersicht:** Man sieht im Lauf, wo die eigene beste Strecke liegt, läuft bewusst darauf zu und erlebt das Überqueren als ruhigen, klaren Moment. Alle 500 m zeigt ein Schild am Rand die Strecke.

**Regeln und Werte**
- Beim Laufstart in `newGame` den Wert festhalten: `game.recDist = stats.bestDist` (Momentaufnahme; `bookStats` erhöht `bestDist` nach „Weiterlaufen" schon während des Laufs, die Marke darf nicht mitwandern). `game.recPassed = false`.
- Marke nur, wenn `game.recDist >= 200`. Beim allerersten Lauf keine Marke.
- **Position:** relative Entfernung `rz = game.recDist - game.dist`; sichtbar bei `-6 < rz < 170`, Weltposition `z = -rz` (wie Hindernisse in `placeObstacle`).
- **Aussehen (ein Mal beim Start angelegt, Modul-Konstanten, pro Bild nur `position`/`visible`):**
  - Bodenstreifen quer über alle drei Spuren: `PlaneGeometry(TRACK_HALF*2, 0.45)`, flach auf `y = 0.04`, `MeshBasicMaterial` Gold `#ffd84a`, Deckkraft 0,85, keine Animation, kein Blinken.
  - Zwei Pfosten links und rechts außerhalb der Strecke (`x = ±(TRACK_HALF + 0.7)`, Höhe 3,2) mit je einem Schild (1,8 × 0,8) auf Höhe 2,6, Textur per `canvasTex` 256 × 112: oben „BESTE STRECKE", unten die Zahl („1.234 m", `toLocaleString('de-DE')`). Textur nur neu zeichnen, wenn sich `recDist` ändert (also höchstens einmal je Lauf).
  - Nichts über den Spuren (Jetpack fliegt auf 5,2 m, Jetpack-Münzen auf 6,1 m), nicht an die `gantries` hängen (bei Grafik „Niedrig" unsichtbar).
- **Überqueren** (in `update`, eine kleine Prüfung – im Bericht nennen, weil Spiellogik): wenn `!g.recPassed && g.recDist >= 200 && g.dist >= g.recDist` → `g.recPassed = true`, `toast('NEUE BESTSTRECKE', '#ffd84a')`, Ton: `sfx.record()` falls schon vorhanden (A2), sonst `sfx.unlock()`. Kein Lichtblitz, kein Wackeln.
- **Meilenstein-Schild:** ein einzelnes Schild links außen (`x = -(TRACK_HALF + 1.4)`, Höhe 2,2) mit Text „500 m", „1.000 m" … für das nächste Vielfache von 500 vor dem Helden. Ein Mesh, eine Textur; neu zeichnen nur, wenn das nächste Vielfache wechselt (alle 500 m einmal). Fällt das Schild mit der Rekord-Marke auf weniger als 40 m zusammen, Meilenstein ausblenden.
- Meilensteine bei `gfxLevel() === 0` aus; die Rekord-Marke bleibt auf allen Stufen (sie ist Spielinformation).

**Betroffene Funktionen:** Welt-Aufbau (neue Konstanten nahe `gantries`), `render` (Position/Sichtbarkeit), `applyGfx` (Meilenstein), minimal `newGame` und `update` (zwei Felder, eine Prüfung).

**Fairness/Leistung:** Keine Kollision, kein Einfluss auf `spawnRow`. Höchstens +5 Zeichenaufrufe. Keine Allokation pro Bild.

**Abnahme**
1. `localStorage` `herorush_stats` mit `bestDist: 800` → Lauf, `game.dist = 690` setzen: Screenshot zeigt Streifen und beide Schilder mit „800 m" klar lesbar (iPhone-Viewport 390 × 844).
2. Beim Überqueren genau eine Einblendung; nach „Weiterlaufen" kein zweites Mal, Marke wandert nicht.
3. `bestDist: 0` oder `150` → keine Marke, keine Konsolenfehler.
4. Meilenstein „500 m" sichtbar bei `dist = 400`, „1.000 m" bei `dist = 900`; bei Grafik „Niedrig" kein Meilenstein, Marke ja.
5. Im Menü (`menuView`) und im Showroom nichts davon sichtbar.
6. `integ.py` grün.

**Nicht Teil:** Rekord nach Punkten (nur Strecke), Einblendung von Muster-/Viertelnamen, Kamera- oder Zeitlupen-Effekte, Konfetti.

---

### A2 (mittel, ca. 50 Min.) – Soundtrack je Viertel mit stabilem Takt und Jingles  [UI, Bereich `sfx`]

**Ziel aus Spielersicht:** Jedes Viertel klingt anders, die Musik läuft auch bei voller Action im gleichen Takt, Spannung (Stolpern), Kombo und Superkraft sind zu hören. Rekord, Viertelwechsel und Game Over haben eigene kurze Melodien. Alles selbst erzeugt mit WebAudio.

**Regeln und Werte**
- **Vorausplaner statt `setInterval`-Sofortnoten:** Ein Timer (alle 25 ms) legt alle Schritte, deren Zeit in den nächsten **0,2 s** liegt, fest auf `ac.currentTime`-Zeitpunkte (`nextT += STEP`). `STEP = 0.13` s (bisheriges Tempo). `tone()` bekommt dafür eine absolute Startzeit (heute nur relativ `when`). Nach Pause/Neustart beginnt der Plan bei `ac.currentTime + 0.05` an einem Taktanfang (`step = 0`). Liegt `nextT` mehr als 0,3 s in der Vergangenheit (App war im Hintergrund), neu aufsetzen statt nachholen.
- **Drei Stücke** (Index = `zone % 3`, wie `THEMES`), je 16 Schritte × 4 Takte:
  - Abendviertel: heutiges Stück unverändert (Bass `[55, 55, 65.41, 49]`, Arpeggio `[0,7,12,7,0,7,15,12]`, Rechteck).
  - Neonviertel: Grundton 61,74 Hz, Bass-Halbtöne `[0, 0, -4, -2]`, Arpeggio `[0,12,7,12,3,12,7,15]`, Sägezahn leise (0,07), Hi-Hat auf jedem ungeraden Schritt.
  - Morgenviertel: Grundton 65,41 Hz, Dur: Bass `[0, 5, 7, 5]`, Arpeggio `[0,4,7,12,7,4,0,4]`, Dreieck, Kick nur auf Schritt 0 und 8.
  - Wechsel nur an einer Taktgrenze (`step % 16 === 0`) nach `sfx.setZone(i)`. Aufruf an der Stelle in `render`, an der heute der Viertelname eingeblendet wird.
- **Stimmungs-Ebenen** über `sfx.setMood(combo, danger, power)` – aus `update` nur aufrufen, wenn sich einer der drei Wahrheitswerte ändert:
  - `combo` (Kombo ≥ 10): zusätzliche Sinus-Stimme eine Oktave über dem Arpeggio, jeder 2. Schritt, Lautstärke 0,05.
  - `danger` (`game.stumble > 0`): ein einziger, in `init` angelegter Tiefpass (`BiquadFilter`) vor `musicGain` geht mit `setTargetAtTime` in 0,1 s von 12.000 Hz auf 700 Hz und zurück.
  - `power` (Superkraft aktiv): Kick auf jedem 2. statt jedem 4. Schritt.
- **Jingles (neue Methoden im `sfx`-Rückgabeobjekt):** `zone()` (4 Töne aufsteigend in der Tonart des neuen Viertels, ersetzt `sfx.pickup()` beim Viertelwechsel), `record()` (5 Töne, Dreieck, ca. 0,7 s – wird von A1 benutzt), `over()` (3 Töne fallend, 0,6 s nach `crash`, in `die`).
- **Menü:** leise Variante des Abendviertels (nur Bass und Arpeggio, `musicGain` × 0,5), startet nach der ersten Berührung (`sfx.init` braucht eine Geste), stoppt im Showroom nicht. Beim Laufstart Übergang ohne Pause zum Spielstück.
- **Grenzen:** höchstens 5 Oszillatoren je Schritt; kein Oszillator wird gestartet, wenn `muted`; `master`/`musicGain`-Werte und die Stummschaltung bleiben kompatibel. Musik-Lautstärke-Regler des Einstellungs-Sheets (vergeben) über `sfx.setMusicVol(v)` anbinden, falls vorhanden.

**Betroffene Funktionen:** `sfx` (ganzer Block), Aufrufe in `render` (Viertelwechsel), `update` (eine Zeile `setMood`), `die` (`over`), `startGame`/`togglePause` (Start/Stop unverändert über `startMusic`/`stopMusic`), Menü-Start.

**Fairness/Leistung:** Keine Spielauswirkung. Pro Schritt nicht mehr Knoten als heute + 2. Kein Rauschpuffer pro Schritt neu erzeugen (Hi-Hat als kurzer Rechteckton wie heute).

**Abnahme**
1. Testkopie zeichnet die geplanten Startzeiten auf (Hook um `tone`): Abstände der Schritte = 0,130 s ± 0,002, auch wenn per `while(performance.now() < t0 + 150);` das Hauptprogramm 150 ms blockiert wird.
2. `game.dist` über 600 und 1.200 setzen: Stückwechsel erst am nächsten Taktanfang; Jingle `zone` genau einmal.
3. `setMood` wird bei 1.000 Simulationsschritten höchstens bei Zustandswechseln aufgerufen (Zähler).
4. Stumm-Schalter: keine neuen Oszillatoren (Zähler 0); wieder an → Musik läuft.
5. Pause → Countdown → Weiter: Musik setzt am Taktanfang wieder ein, keine doppelte Wiedergabe (nur ein Timer aktiv).
6. Kurzer Hörtest-Bericht (was wie klingt) – Ohren hat die Testumgebung nicht; ehrlich als „nicht gehört" kennzeichnen und dem Koordinator zum Probehören auf dem iPhone empfehlen.

**Nicht Teil:** Aufnahmen/Audio-Dateien, Hall-Effekte mit Faltungs-Puffer, Musik-Editor, Änderung der Spielgeräusche außer den drei Jingles.

---

### A3 (klein–mittel, ca. 40 Min.) – Mutprobe-Tor  [Gameplay; Tor-Feinoptik Grafik-Welt]

**Ziel aus Spielersicht:** Einmal je Viertel steht ein goldenes Tor auf einer Seitenspur. Wer hindurchläuft, wettet: 400 m ohne Stolpern, dann werden alle Münzen dieser Strecke verdoppelt. Stolpern oder Erwischtwerden: Die Münzen im Topf sind weg. Ein Satz Regel, eine freiwillige Entscheidung.

**Regeln und Werte**
- **Erzeugung** in `spawnRow`: während der Verschnaufstrecke (`P.id === 'breath'`), Schritt 2, ab dem zweiten Viertel (`g.zoneRow >= 1`), wenn kein `g.dare` läuft. Tor als neues Item `{ type: 'gate', lane, z: z + 4, y: 0 }` auf einer Seitenspur (0 oder 2), die **nicht** die Münzspur dieses Schritts ist (Münzspur dort ist 1). Höchstens ein Tor je Viertel (`g.gateZone`).
- **Annehmen:** Einsammeln in der Item-Schleife von `update` (gleiche Treffer-Prüfung wie Münzen, `|it.y - cy|`-Grenze für das Tor auf 2,0 erweitern). → `g.dare = { left: 400, pot: 0 }`, `toast('MUTPROBE: 400 m OHNE STOLPERN', '#ffd84a')`, `sfx.pickup()`.
- **Während der Mutprobe:**
  - Münzen gehen in den Topf: `g.dare.pot += (x2 ? 2 : 1)` statt `g.coins`; Kombo, Energie und Münz-Ton wie gewohnt. `mEvent('coins', …)` erst bei der Auszahlung (sonst zählt die Mission verlorene Münzen).
  - Keine Power-ups und keine Energiekugeln in `spawnRow` (`extras = false`, Power-up-Takt aussetzen) – das ist der Preis der Wette.
  - `g.dare.left -= d` (Strecke wie `g.dist`).
- **Geschafft** (`left <= 0`): `g.coins += pot * 2`, `mEvent('coins', pot * 2)`, `g.bonus += 100`, `mEvent('dares', 1)`, `toast('MUTPROBE GESCHAFFT  +' + pot*2, '#ffd84a')`, `sfx.unlock()`, `g.dare = null`.
- **Verloren:** in `bump()` an der Stelle, an der `stumble` gesetzt wird (nicht bei Schild/Panzerung/Schonfrist – die schützen auch die Wette), und in `die()`: `g.dare = null`, Topf verfällt, `toast('MUTPROBE VERLOREN', '#ff5a5a')` (nur bei `bump`, beim Tod genügt der Game-Over-Bildschirm). `revive` startet keine Mutprobe neu.
- **HUD (minimal, Feinschliff UI):** in die bestehende `pubar`-Signatur von `updateHUD` ein Chip „Mutprobe 312 m · 24" (Strecke auf 10 m gerundet, damit sich das DOM höchstens alle 10 m ändert).
- **Neue Mission** in `MISSION_POOL`: `{ type: 'dares', targets: [1, 3], text: n => `Bestehe ${n} Mutprobe${n > 1 ? 'n' : ''}`, add: true }`.
- **Statistik:** neuer Zähler `dares` in `STAT_NUM` (alter Speicherstand → 0), gebucht als Differenz in `bookStats`.
- **Platzhalter-Optik** in `makeItem`: aufrechter Torus (Radius 1,0, Rohr 0,09) auf Höhe 1,1, Gold `#ffd84a`, ein statischer `glow` – kein Drehen, kein Pulsieren. **Feinschliff Grafik-Welt** (zwei Säulen, Schild „MUTPROBE"), Maße beibehalten.

**Betroffene Funktionen:** `newGame` (`dare: null, gateZone: -1`), `spawnRow`, `update` (Items, Strecke), `bump`, `die`, `revive`, `updateHUD` (Chip), `MISSION_POOL`, `STAT_NUM`/`bookStats`, `makeItem`/`placeItem`.

**Fairness:** Das Tor steht in einer Spur ohne Hindernis (Verschnaufstrecke hat keine). Die Wette verändert keine Kollision und keine Hindernisdichte. Die x2-Münzen-Wirkung wird nicht doppelt verdoppelt (Topf zählt die 2, Auszahlung × 2 = × 4 bei x2 ist gewollt, aber durch fehlende Power-ups während der Wette nur möglich, wenn x2 schon vorher lief).

**Abnahme**
1. `game.dist` knapp vor 600 → Verschnaufstrecke enthält genau ein Tor auf Spur 0 oder 2, keins im ersten Viertel.
2. Durchs Tor → `g.dare.left = 400`; 20 Münzen sammeln → `g.coins` unverändert, Topf 20; nach 400 m `g.coins` +40, Mission „dares" +1.
3. Stolpern in der Mutprobe → Topf weg, Lauf geht weiter, Münzen nicht gutgeschrieben; mit Bastions Panzerung → Wette läuft weiter.
4. Tod in der Mutprobe → Bank enthält den Topf nicht; „Weiterlaufen" → keine Mutprobe aktiv, Münzen nicht doppelt gebucht.
5. Während der Mutprobe 100 Reihen simulieren → kein `pu`, kein `orb`.
6. Am Tor vorbeilaufen → nichts passiert. Alter Speicherstand lädt ohne Fehler. Screenshot vom Tor angesehen.

**Nicht Teil:** Topf-Animation, Einsatz-Auswahl, mehrere Tore je Viertel, Änderung der Verschnaufstrecke selbst.

---

### A4 (mittel, ca. 55 Min.) – Erfolge und Heldenrang  [UI]

**Ziel aus Spielersicht:** Eine Seite mit 10 Erfolgen in Bronze, Silber, Gold zeigt, was man schon geschafft hat und was als Nächstes kommt. Jede Stufe bringt Münzen und Rangpunkte; der Rang steht im Menü. Für Wochen statt Tage.

**Regeln und Werte**
- Tabelle `ACHIEVEMENTS` (Wert-Funktion liest vorhandene Daten, nichts Neues im Lauf):

| id | Name | Wert | Bronze / Silber / Gold |
|---|---|---|---|
| `dist` | Langstrecke | `stats.totalDist` | 5.000 / 25.000 / 100.000 m |
| `far` | Weit gekommen | `stats.bestDist` | 1.000 / 2.500 / 5.000 m |
| `runs` | Dauerläufer | `stats.runs` | 10 / 50 / 200 |
| `combo` | Kombo-Profi | `stats.bestCombo` | 30 / 60 / 100 |
| `clean` | Saubere Sache | `stats.bestClean` | 1.000 / 2.000 / 4.000 m |
| `coins` | Schatzsucher | `stats.coinsTotal` | 1.000 / 5.000 / 20.000 |
| `near` | Haarscharf | `stats.near` | 25 / 100 / 300 |
| `team` | Heldenteam | `owned.length` | 2 / 3 / 4 |
| `allround` | Allrounder | kleinste Zahl Läufe über alle 4 Helden in `stats.byHero` | 1 / 5 / 20 |
| `missions` | Auftragsheld | `mdone` | 10 / 25 / 50 |

  Wenn `stats.dares` (A3) bzw. ein Krake-Zähler (A6) existieren, je ein weiterer Eintrag (`dares` 1/5/20, `krake` 1/3/10) – nur, wenn der Wert vorhanden ist.
- **Belohnung je Stufe:** Bronze 50, Silber 150, Gold 400 Münzen; Rangpunkte 1 / 2 / 3. Summe bei 10 Erfolgen: 6.000 Münzen, 60 Punkte.
- **Ränge:** Neuling (0), Streckenläufer (6), Stadtheld (16), Meisterheld (30), Legende (45).
- **Speicher:** neuer Schlüssel `herorush_ach` = `{ id: Stufe 0–3 }`. Beim Laden: nur bekannte IDs, Ganzzahl 0–3, sonst 0.
- **Prüfen** in einer Funktion `checkAch()`: nach `bookStats` in `bankRun` und nach jedem Kauf (Held, Upgrade). Neu erreichte Stufen sofort gutschreiben (`bank`, `store.set`), nie doppelt (Stufe im Speicher ist der Merker; `bankRun` kann mehrfach laufen, ist dadurch unkritisch). Mehrere Stufen auf einmal möglich (z. B. alter Spielstand) – alle gutschreiben.
- **Anzeige:**
  - Game Over: höchstens 2 Zeilen im Stil von `overMissions` („Erfolg: Kombo-Profi Silber  +150"), bei mehr „+ 2 weitere". Mit „Nächstes Ziel" (vergeben) abstimmen: zusammen höchstens 3 Zusatzzeilen.
  - Erfolge-Seite: als Ansicht in `renderPanel`/`openPanel` (oder als Reiter der vergebenen Statistik-Seite, je nachdem, was dort gebaut wurde). Je Zeile: Abzeichen (reines CSS, Kreis 34 px; Bronze `#c98a4a`, Silber `#c9d3e0`, Gold `#ffd84a`, offen grau), Name, Fortschrittsbalken zur nächsten Stufe („3.400 / 5.000 m"), Belohnung der nächsten Stufe.
  - Menü: Rang als kleine Zeile unter dem Logo („Stadtheld · 18 Punkte"); Kachel oder Reiter „Erfolge" mit „7 / 30".
- Keine Einblendungen im Lauf.

**Betroffene Funktionen:** neuer Datenblock nahe `stats`, `bankRun`, Kauf-Handler (`showAct`, Upgrade-Klick), `die` (Game-Over-Zeilen), `renderPanel`/`openPanel`, `buildCards`, HTML/CSS Menü.

**Fairness/Wirtschaft:** 6.000 Münzen über Wochen verteilt; zusammen mit A5 (8.400 Münzen Ausgaben) bleibt die Wirtschaft im Gleichgewicht.

**Abnahme**
1. Frischer Spielstand → alle Erfolge offen, Rang „Neuling", keine Fehler.
2. `herorush_stats` mit `totalDist: 26000` setzen, ein Lauf → Bronze und Silber „Langstrecke" gleichzeitig, Bank +200, zwei Zeilen auf dem Game-Over-Bildschirm.
3. „Weiterlaufen" und erneutes Sterben → keine zweite Gutschrift.
4. Helden kaufen → „Heldenteam" Bronze sofort im Menü sichtbar.
5. `herorush_ach = "x"` → Spiel startet, alle Stufen 0.
6. Screenshots: Erfolge-Seite, Menü mit Rang, Game Over mit Erfolgszeile – angesehen, keine Emojis, kein Text abgeschnitten bei 390 px Breite.

**Nicht Teil:** Erfolge mitten im Lauf, geheime Erfolge, Teilen/Online-Funktionen, neue Statistikwerte im Lauf erfassen.

---

### A5 (mittel, ca. 50 Min.) – Outfits / Farbvarianten  [Grafik-Helden; kleine Showroom-Ergänzung]

**Voraussetzung:** Erst beginnen, wenn der laufende Helden-Grafik-Auftrag eingespielt ist; auf dessen Farbtabelle aufsetzen.

**Ziel aus Spielersicht:** Jeder Held hat zwei zusätzliche Farb-Outfits, die man im Showroom kauft und auswählt. Rein optisch, keine Spielwirkung – ein Ziel für Münzen, wenn Helden und Upgrades gekauft sind.

**Regeln und Werte**
- `OUTFITS[id]` = 3 Einträge: Index 0 „Standard" (Kosten 0, heutige `HERO_COL`-Werte), Index 1 für 600, Index 2 für 1.500 Münzen. Gesamt 8.400 Münzen.
- Jeder Eintrag überschreibt nur Felder der Farbtabelle (`suit`, `limb`, `boot`, `arm`, `head` und Akzente wie `beltCol`), dazu `accent` für die Lichtspur (`trail`). `HEROES[].color` (Oberfläche, Kraft-Knopf) bleibt unverändert.
- Namensvorschläge (eigene Begriffe): Volt „Mitternacht", „Sonnenwind"; Bastion „Wüste", „Polar"; Weaver „Schattenfaden", „Glut"; Donar „Sturmgrau", „Goldblitz".
- **Regel 2:** Keine Farbkombination, die eine bekannte Figur nachstellt – insbesondere bei Weaver kein Rot-Blau mit Netzmuster, bei Donar kein roter Umhang mit silberner Rüstung, bei Volt kein Rot-Gelb-Blitz, bei Bastion kein Rot-Gold. Im Bericht je Outfit die Farben nennen.
- **Speicher:** neuer Schlüssel `herorush_outfits` = `{ id: { own: [0, …], sel: Index } }`; beim Laden prüfen (Index 0–2, `own` enthält immer 0, `sel` muss in `own` sein).
- **Modell:** `buildHero(h, outfit)`; Cache-Schlüssel in `heroCache.run/show` wird `id + ':' + outfit`. Materialien je Outfit nur einmal anlegen. Ein verworfenes Modell nicht neu bauen, sondern im Cache lassen (höchstens 12 Modelle).
- **Showroom (kleine UI-Ergänzung, im Bericht nennen):** unter dem Namen eine Reihe aus 3 Farbpunkten (24 px, Farbe = `suit` des Outfits, gekaufte voll, offene mit Rahmen und Preis darunter). Tippen auf einen gekauften Punkt wählt ihn (Modell auf dem Podest tauscht sofort), auf einen offenen zeigt der vorhandene Knopf `showAct` „Outfit kaufen ‹Münze› 600". Wahl des Outfits nur für freigeschaltete Helden.
- **Porträt:** nach Kauf/Wahl nur das Porträt dieses Helden neu rendern (Teil von `makePortraits` herauslösen), nur im Showroom/Menü.

**Betroffene Funktionen:** `HERO_COL`/neue `OUTFITS`, `buildHero`, `heroCache`-Zugriffe in `render` und `setShowHero`, `trail`-Farbe in `render`, `makePortraits`, `updateShowUI`, `showAct`, HTML/CSS Showroom (Punktereihe).

**Leistung:** Modellwechsel nie im Lauf. Dreieckszahl unverändert (nur Materialfarben).

**Abnahme**
1. Je Held drei Outfits im Showroom per Screenshot angesehen (12 Bilder, in einer Übersicht); alle klar unterscheidbar, keine Ähnlichkeit zu bekannten Figuren.
2. Kauf zieht genau 600 bzw. 1.500 ab, Doppeltipp kauft nicht doppelt (450-ms-Sperre wie bei Upgrades).
3. Gewähltes Outfit erscheint im Lauf, im Menü-Porträt und in der Lichtspur.
4. Alter Spielstand ohne `herorush_outfits` → alle Helden „Standard". Kaputter Wert → „Standard", kein Fehler.
5. 30 s Lauf: Bildrate wie vorher (Vergleich `integ.py`).

**Nicht Teil:** neue Formen/Anbauteile, Lichtspur-Formen, Outfits für Dr. Krake, Freischalten über Erfolge (kann später an A4 angebunden werden).

---

### A6 (groß, ca. 90 Min., 2 Etappen) – Krake-Begegnung als Mini-Bosskampf  [Gameplay; Angriffspose Grafik-Helden]

**Voraussetzung:** Krake-3D-Modell aus dem laufenden Helden-Grafik-Auftrag; A3 abgeschlossen (beide greifen in `spawnRow`).

**Ziel aus Spielersicht:** Einmal je Viertel-Runde schwebt Dr. Krake vor dem Helden über der Strecke und greift rund 12 Sekunden lang an. Rote Bodenflächen kündigen jeden Schlag an. Wer die Superkraft gegen ihn einsetzt, vertreibt ihn und bekommt eine Münzspur. Der Lauf bekommt einen Höhepunkt, die Superkraft ein Ziel.

**Ablauf und Werte** (alles zeitbasiert über `g.t`, nicht streckenbasiert)
- **Auslöser:** `g.dist >= g.bossAt` (Start `bossAt = 1500`, danach `bossAt = g.dist + 1800`), nur wenn kein Muster läuft (`!g.pat`), keine Mutprobe, kein Jetpack, keine aktive Superkraft, `g.stumble <= 0` – sonst verschieben, bis alles frei ist.
- `g.boss = { phase: 'in', t: 0, n: 0, hit: false }`. Phasen: `in` 2,0 s (Krake schwebt von oben herein, `spawnRow` erzeugt nur noch Münzen), `fight` bis zu 6 Angriffe im Abstand von 2,0 s, `out` 2,0 s (Krake zieht ab), danach normale Reihen; die erste Reihe nach dem Kampf frühestens 1,0 s später.
- **Während `in`/`fight`/`out`** erzeugt `spawnRow` keine Hindernisse und keine Power-ups, nur Münzreihen (wie Verschnaufstrecke) und in jeder 4. Reihe eine Energiekugel (`orb`, +34 × `upgMul('energy')`). Bei Tempo 38 (≈ 1.500 m) sind das rund 3–4 Kugeln im Kampf – genug für eine volle Kraft.
- **Angriff „Schlag"** (Angriff 1–6): Ziel 1 Spur, ab Angriff 4 auch 2 Spuren (nie alle 3; die Spur, in der der Held steht, ist mit 60 % dabei). Ablauf: Warnung **0,9 s** (rote Fläche in der Zielspur auf Höhe des Helden, Deckkraft steigt gleichmäßig von 0 auf 0,55 – kein Blinken; tiefer Warnton `sfx.warn()` zu Beginn), dann Einschlag-Fenster **0,15 s**: steht der Held (`curLane`) in einer Zielspur und `p.y < 2.5` → `bump()`. Danach Fläche aus.
- **Angriff „Fegen"** (höchstens einmal, frühestens Angriff 3, ersetzt einen Schlag): Warnung 0,9 s als flacher Streifen quer über alle Spuren, Einschlag-Fenster 0,15 s: `p.y < 0.9` → `bump()`. Mit JUMP_V ist der Held von 0,09 s bis 0,63 s nach dem Absprung über 0,9 m – Absprung-Fenster ca. 0,39 s, der Sprungpuffer hilft zusätzlich.
- Treffer laufen über `bump()`: also Stolpern, zweites Stolpern innerhalb 4 s = erwischt (bestehende Regel). Schild, Panzerung, Schonfrist, Dash, Schwung schützen wie überall.
- **Krake vertreiben:** `activatePower()` während `fight` (jede Superkraft) → `g.boss.hit = true`, sofort Phase `out`, Münzspur aus 20 Münzen in Spur 1 ab `z = 10` (Abstand 2,4), `g.bonus += 300`, `mEvent('krake', 1)`, `toast('DR. KRAKE VERTRIEBEN', '#ffd84a')`, `sfx.unlock()`. Die Kraft wirkt dabei normal weiter.
- **Zeit abgelaufen** (6 Angriffe vorbei): Phase `out`, `toast('Dr. Krake zieht ab', '#ffffff')`, keine Belohnung.
- **Tod während der Begegnung:** `g.boss = null`, `g.bossAt = g.dist + 900`; `revive` startet sie nicht neu.
- **Mission/Statistik:** `{ type: 'krake', targets: [1, 3], text: n => `Vertreibe Dr. Krake ${n}-mal`, add: true }`; `stats.krake` (neuer Zähler in `STAT_NUM`).
- **Darstellung:**
  - Krake (3D-Modell von Grafik-Helden) schwebt bei `z = -16`, `y = 6.5`, ruhiges Auf und Ab (Amplitude 0,15, Periode 3 s); vor jedem Schlag gleitet er in 0,6 s über die Zielspur. Grafik-Helden liefert dazu eine Funktion für den Angriffs-Tentakel (`setAttack(lane, k)` mit `k` 0–1: ausholen/zuschlagen); bis dahin Platzhalter-Zylinder.
  - `drawVillain` (2D) während der Begegnung aus.
  - Warnflächen: zwei wiederverwendete `PlaneGeometry`-Meshes (Spur-Fläche 2,0 × 3,0 und Quer-Streifen `TRACK_HALF*2` × 1,2), `MeshBasicMaterial` `#ff3355`, beim Start angelegt. Feinschliff (Kanten, Muster) gern durch Grafik-Welt.
  - Kein Kamerawackeln beim Einschlag (`g.shake` nicht setzen), kein Lichtblitz. Einschlag nur als Ton (`sfx.slam()`: kurzes Rauschen + 90 Hz) und ein `burst` von 8 Partikeln.
- **Etappe 1:** Ablauf, Angriffe, Treffer, Belohnung mit Platzhalter-Optik + Simulationstests. **Etappe 2:** Krake-Modell einbinden, Töne, Screenshots.

**Betroffene Funktionen:** `newGame` (`boss: null, bossAt: 1500`), `spawnRow` (Zweig am Anfang wie `g.pat`), `update` (Phasen, Einschläge), `activatePower` (Treffer), `die`, `revive`, `render` (Krake, Warnflächen, `drawVillain` aus), `sfx` (`warn`, `slam` – nur zwei neue Methoden, mit dem UI-Agenten/A2 abstimmen), `MISSION_POOL`, `STAT_NUM`.

**Fairness**
- Warnzeit ≥ 0,9 s bei jedem Tempo, weil zeitbasiert. Spurwechsel dauert ca. 0,2 s (`dt*16`-Annäherung).
- Nie alle drei Spuren gleichzeitig; nie Schlag und Fegen gleichzeitig.
- Während der Begegnung keine Hindernisse – man muss nur auf den Kraken achten.
- Kein Festhängen: nach spätestens 2 + 12 + 2 = 16 s ist die Begegnung vorbei.

**Abnahme**
1. `game.dist = 1499`, Simulation → Begegnung startet, keine neuen Hindernisse in `game.obs` bis zum Ende von `out`.
2. Jeder Einschlag liegt ≥ 0,9 s nach Beginn seiner Warnung (Zeitstempel protokollieren).
3. Held bleibt in der Zielspur → `stumble = 4`; wechselt 0,5 s vor dem Einschlag → kein Treffer; zwei Treffer in 4 s → Game Over mit Stolper-Ursache.
4. Fegen: Sprung 0,3 s vor dem Einschlag → kein Treffer; am Boden → Treffer.
5. `game.energy = 100`, `activatePower()` in `fight` → Phase `out`, 20 Münzen erscheinen, Mission „krake" +1, `bossAt` = Strecke + 1800.
6. Ohne Kraft: nach 6 Angriffen zieht er ab; Lauf geht normal weiter, erste neue Reihe ≥ 1,0 s später.
7. Tod mitten im Kampf + „Weiterlaufen" → keine laufende Begegnung, keine Warnfläche sichtbar.
8. Screenshots: Warnung, Fegen-Streifen, Krake über der Spur – angesehen; keine Konsolenfehler; Bildrate über `integ.py` nicht schlechter.

**Nicht Teil:** Lebensbalken des Kraken, mehrere Treffer, Krake wirft Gegenstände, Zwischensequenz/Kamerafahrt, eigene Musik für den Kampf (A2 kann später eine Ebene ergänzen).

---

## 4. Hinweise an andere Agenten (laufende Aufträge)

- **UI / Einstellungs-Sheet:** „Bewegung reduzieren" sollte die in 1.5 genannten Stellen abdecken. Spielstand-Sicherung als Text (Idee 12) dort mit aufnehmen, falls noch nicht geplant. Musik-Lautstärke über `sfx.setMusicVol` anbinden (A2).
- **Helden-Grafik / Krake 3D:** Für A6 eine Angriffspose vorsehen (ein Tentakel holt aus und schlägt auf eine Spur, Parameter 0–1). Für A5 die Farbtabelle so anlegen, dass alle Farben eines Helden an einer Stelle stehen.
- **Gameplay (Kistenstapel, Schwierigkeitskurve, H-E-L-D):** A3 und A6 hängen sich in `spawnRow` an den Anfang (Zustand wie `g.pat`). Bitte Zweige dort nicht umbauen, ohne es im Bericht zu nennen.
- **Koordinator:** A2 kann die Testumgebung nicht hören – auf dem iPhone probehören.
