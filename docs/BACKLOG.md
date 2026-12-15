# Hero Rush – Backlog (Prüfer-Agent)

Stand: 15.12.2026, 23:23 Uhr. Grundlage: `IDEAS.md` (25 Ideen), `BRIEF.md`, `index.html` (Spiellogik Zeilen 184–740 gelesen, Darstellung `makeObstacle`/`makeItem` gelesen).
Nichts hiervon ist ausprobiert – die Zahlen sind aus dem Code abgeleitet (G = 32, JUMP_V = 11,5 → Scheitel 2,07 m, Luftzeit 0,72 s; mit Schuhen 15,5 → 3,75 m; Rolle 0,6 s; Reihenabstand `max(18, speed*0,8)`, nach Bus +12).

## 1. Urteil zu allen Ideen

| Nr. | Idee | Urteil | Begründung |
|---|---|---|---|
| 1 | Streckenmuster + Verschnaufstrecken | umsetzen (Auftrag 3, verkleinert) | Größter Gewinn an Abwechslung, keine Grafiklast; nur 3 Muster und nur mit der bestehenden Freie-Spur-Regel. |
| 2 | Begegnung mit Dr. Krake | später | Groß, braucht neue 3D-Figur, Warnflächen, Töne; hohes Risiko für Unruhe und Fairness. Erst nach Auftrag 3. |
| 3 | Haarscharf-Bonus | umsetzen (Auftrag 2) | Belohnt Können ohne neues Objekt; ohne HUD-Chip, Meldung streng gedrosselt. |
| 4 | Gegenverkehr-Bus | ablehnen | Unterläuft `lastFree`/`nextGap` und die Busdach-Erkennung, braucht Blinken und Bodenwarnung (Regel 4) – Fairness-Risiko zu hoch für den Nutzen. |
| 5 | Kistenstapel | umsetzen (Auftrag 4) | Gibt der Rolle einen aktiven Nutzen, erste Zwischenstufe zwischen „nichts" und „vorbei"; Platzhalter-Optik nötig. |
| 6 | Mutprobe-Tor | später | Braucht HUD-Anzeige und saubere Abrechnung mit `revive`/`bankRun`; Münzverlust kann wie ein Fehler wirken. |
| 7 | Buchstaben H-E-L-D | später | Braucht HUD-Felder und Sprites; die Bonusphase baut auf der Verschnaufstrecke aus Auftrag 3 auf. |
| 8 | Viertel mit Spielcharakter | später | Gewichte je Viertel sind nach Auftrag 3/4 klein nachzurüsten; neue Viertel sind Sache des Grafik-Agenten. |
| 9 | Passive Heldeneigenschaft | umsetzen (Auftrag 5, entschärft) | Heldenwahl zählt im ganzen Lauf; Werte bewusst klein, Weavers Nachsprung gedeckelt. |
| 10 | Held „Kelvin" (Zeitlupe) | später | Neue Figur = Grafik-Agent; Name ist nicht gegen bekannte Figuren geprüft (Regel 2); Punkte-Nachteil ungelöst. |
| 11 | Heldin „Karat" (Goldrausch) | ablehnen | Münzen ×3 plus x2 plus Magnet entwertet alle Preise; hängt an Idee 3; neue Figur nötig. |
| 12 | Staffellauf | ablehnen | Entwertet das bezahlte Weiterlaufen, Modellwechsel mitten im Lauf droht zu ruckeln (Regel 5), neues Menü nötig. |
| 13 | Lieblings-Power-up je Held | ablehnen | Vier Sonderfälle mit kaum spürbarem Effekt, zusätzlicher Farbring im Bild; Idee 9 erreicht dasselbe Ziel einfacher. |
| 14 | Heldenstufen | später | Braucht die Statistik aus Auftrag 6 und Anzeige im Showroom; Balance mit Upgrades (schon +60 %) offen. |
| 15 | Tagesaufgabe mit Serie | später | Sinnvoll, aber braucht Anzeige im Missions-Panel (UI-Agent) und Datumslogik; nach Auftrag 6. |
| 16 | Erfolge und Rang | später | Braucht Auftrag 6 und eine neue Menüseite (UI-Agent). |
| 17 | Statistik + Lauf-Auswertung | umsetzen (Auftrag 6, nur Daten) | Billig und Fundament für 14/15/16/18; die Anzeige gehört dem UI-Agenten. |
| 18 | Rekord-Marke, Meilensteine | später | Guter ruhiger Moment, aber neues 3D-Objekt (Grafik-Agent) und braucht `bestDist` aus Auftrag 6. |
| 19 | Outfits, Spurfarben, Starthilfen | später | Outfits = Grafik/UI. Starthilfen kritisch (machen Missionen trivial) – nur Outfits weiterverfolgen. |
| 20 | Eingabepuffer + Kojoten-Zeit | umsetzen (Auftrag 1) | Kleinster Aufwand, wirkt in jedem Lauf, kein Bild- oder Leistungsrisiko. |
| 21 | Mitwachsende Musik | ablehnen | Takt hängt an `setInterval`, mehr Stimmen = mehr Oszillatoren und hörbares Schwanken; viel Aufwand ohne Spielgewinn. |
| 22 | Ruhige Rückmeldungen | später, UI-Agent (nur a + d) | Stolper-Balken (a) und Kraft-Knopf ohne Dauerpulsieren (d) sind gut. Hüpfender Zähler (b) und Staubwölkchen (c) abgelehnt: zusätzliche Bewegung (Regel 4). |
| 23 | Countdown nach Pause | später, UI-Agent | Klein und fair, aber `togglePause`/`loop`/Anzeige liegen nicht im Bereich des Umsetzers. Klare Empfehlung für den UI-Agenten. |
| 24 | Einstellungs-Seite | später, UI-Agent | Spielstand-Sicherung und getrennte Lautstärke nützlich; „Bewegung reduzieren" besser als fester Standard statt als Schalter. |
| 25 | Geführter erster Lauf | ablehnen | Der einzige Spieler kennt die Steuerung; mittlerer Aufwand ohne Nutzen für ihn. |

## 2. Freigegebene Aufträge (in dieser Reihenfolge)

Für alle Aufträge gilt: nur Spiellogik (`newGame`, `spawnRow`, `move`, `bump`, `activatePower`, `update`, `revive`, `bankRun`, Daten `HEROES`/`MISSION_POOL`/`UPGRADES`). Kein CSS/HTML, keine neuen Menüs, kein Kamera-Effekt, keine Allokation pro Bild, Speicherstand nur um neue Schlüssel erweitern. Testen über den `__qa`-Hook aus `BRIEF.md`.

---

### Auftrag 1 (KLEIN, ca. 8 Min.) – Sprungpuffer und Kojoten-Zeit  [Idee 20]

**Ziel aus Spielersicht:** Ein Sprung-Wisch kurz vor der Landung geht nicht mehr verloren, und direkt nach dem Herunterlaufen von einem Busdach kann man noch abspringen. Man sieht nichts davon, die Steuerung fühlt sich nur direkter an.

**Regeln und Werte**
- `game.p` bekommt zwei Zeitwerte: `jumpBuf: 0` und `coyote: 0` (in `newGame` anlegen).
- Sprungpuffer: `move('up')` in der Luft (nicht `onGround`, kein `coyote`) setzt `p.jumpBuf = 0.12` und `p.slideQueued = false`. Landet der Held, solange `jumpBuf > 0`, springt er im selben Update sofort ab (gleiche Werte wie ein normaler Sprung: `vy = 15.5` mit Schuhen, sonst `JUMP_V`; `slide = 0`; `sfx.jump()`; `mEvent('jumps', 1)` genau einmal).
- Kojoten-Zeit: In `update` an der Stelle „vom Bus heruntergelaufen" (`if (p.onGround && p.y > floor + 0.01) p.onGround = false;`) zusätzlich `p.coyote = 0.10`. `move('up')` springt, wenn `p.onGround || p.coyote > 0`, und setzt `p.coyote = 0`.
- Beide Werte in `update` je Bild um `dt` verringern (nicht unter 0).
- Die letzte Eingabe gewinnt: `move('down')` in der Luft setzt `p.jumpBuf = 0`; `move('up')` in der Luft hebt eine vorgemerkte Rolle auf.
- Zurücksetzen auf 0: in den Jetpack- und Schwung-Zweigen von `update` (dort, wo schon `slideQueued = false` steht) und in `revive`.

**Betroffene Funktionen:** `newGame`, `move`, `update` (Lande-Zweig, Dachkante, Jetpack/Schwung-Zweige), `revive`. Empfehlung: die Sprung-Zeile in eine kleine Hilfsfunktion `jump()` ziehen, damit Puffer und normaler Sprung denselben Code nutzen.

**Fairness**
- Kein Doppelsprung: `coyote` entsteht nur beim Herunterlaufen (nicht nach einem Sprung) und wird beim Benutzen gelöscht.
- Kein Sprung während Jetpack, Schwung oder nach dem Tod; Sprunghöhe und `G` bleiben unverändert.

**Abnahme (prüfbar)**
1. Held in der Luft bei `y = 0.3`, `vy = -5`: `move('up')`, dann `update(1/120)` wiederholen → spätestens im Bild der Landung ist `vy > 0`; Missionszähler „Springe" steigt um genau 1.
2. `move('up')` bei `y = 1.5`, `vy = 0` (Landung nach mehr als 0,12 s) → nach der Landung bleibt der Held am Boden.
3. Held läuft vom Busdach (Bus in `game.obs` mit Ende knapp hinter dem Helden, `p.y = 3.1`): `move('up')` innerhalb 0,10 s nach der Kante → Sprung; nach 0,2 s → kein sofortiger Sprung.
4. In der Luft erst `down`, dann `up` → nach der Landung Sprung, keine Rolle. Erst `up`, dann `down` → Rolle, kein Sprung.
5. Jetpack aktiv (`game.pu.jet = 3`): `move('up')` → nach dem Ende des Jetpacks kein vorgemerkter Sprung.
6. Normaler Sprung, Sprung mit Schuhen, Rolle und Schnellfall verhalten sich wie vorher; keine Konsolenfehler.

**Nicht Teil des Auftrags:** Nachspringen in der Luft (kommt in Auftrag 5), Änderungen an Sprunghöhe/Tempo, Ton, HUD, Touch-Schwellen.

---

### Auftrag 2 (klein bis mittel, ca. 25 Min.) – Haarscharf-Bonus  [Idee 3]

**Ziel:** Wer erst im letzten Moment springt, rollt oder die Spur wechselt, bekommt etwas Energie und Punkte.

**Regeln und Werte**
- `move` merkt Zeitpunkte (`game.t`): `p.tJump`, `p.tSlide`, `p.tLane` und `p.fromLane` (Spur vor dem Wechsel). Startwert `-9`.
- In der Hindernis-Schleife von `update`, VOR dem Spur-Filter (`o.lane !== curLane … continue`) und nach der Treffer-Prüfung: Jedes Hindernis wird genau einmal geprüft, wenn seine Vorderkante den Helden erreicht (`o.z <= 0.45`, Merker `o.nm = true`). Haarscharf ist:
  - Barriere in der eigenen Spur, kein Treffer, `g.t - p.tJump <= 0.28`;
  - Balken in der eigenen Spur, `p.slide > 0`, `g.t - p.tSlide <= 0.22`;
  - Bus in `p.fromLane`, Held jetzt in anderer Spur, `g.t - p.tLane <= 0.30`.
- Zählt nicht bei `invuln > 0`, aktiver Superkraft (außer Schild), Jetpack, auf dem Busdach, und nicht für Rampen.
- Belohnung: `g.bonus += 25`; Energie `+4 * upgMul('energy')` (nur wenn `g.power <= 0`); `g.near++`; `mEvent('near', 1)`.
- Rückmeldung: vorhandener Ton `sfx.orb()`; `toast('HAARSCHARF  +25', '#7fe6ff')` höchstens einmal alle 4 s (`g.nearToastT`), sonst still.
- Neue Mission: `{ type: 'near', targets: [5, 10, 20], text: n => `Weiche ${n}-mal haarscharf aus`, add: true }`.

**Betroffene Funktionen:** `newGame`, `move`, `update`, `MISSION_POOL`.

**Fairness:** Der Bonus ändert keine Kollision. Er bleibt klein (25 Punkte entsprechen 25 m Strecke bei Multiplikator ×1 und 2,5 m bei ×10), damit niemand dafür Läufe wegwerfen muss.

**Abnahme**
1. Barriere bei `z = 6`, Tempo 20: Sprung 0,2 s vor Kontakt → `bonus` +25, Energie steigt; Sprung 0,5 s vorher → nichts.
2. Rolle 0,15 s vor einem Balken → Bonus; Rolle 0,4 s vorher → nichts.
3. Spurwechsel 0,2 s vor einem Bus → Bonus; Held, der schon lange in der Nachbarspur läuft → nichts.
4. Jedes Hindernis zählt höchstens einmal; mit Dash/Schwung/Jetpack kein Bonus.
5. Fünf Boni in 3 s → genau eine Einblendung. Alter Speicherstand lädt ohne Fehler.

**Nicht Teil:** HUD-Zähler (UI-Agent), eigener Ton (später), Zeitlupe oder Kamera-Effekt.

---

### Auftrag 3 (mittel, ca. 45 Min.) – Verschnaufstrecken und drei Streckenmuster  [Idee 1]

**Ziel:** Läufe bekommen Rhythmus: erkennbare Abschnitte und kurze Pausen nur mit Münzen.

**Regeln und Werte**
- Neue Tabelle `PATTERNS`; `spawnRow` spielt ein laufendes Muster Reihe für Reihe ab (`game.pat = { id, step, mirror }`), sonst wie bisher.
- Start eines Musters: frühestens ab Reihe 12, danach jeweils 10–14 Zufallsreihen Abstand (`game.patIn`).
- **Verschnaufstrecke:** Bei jedem Viertelwechsel (`Math.floor((g.dist + SPAWN_Z) / 600)` ändert sich) 5 Reihen ohne Hindernisse, je 6 Münzen, Spurfolge 1 → 0 → 1 → 2 → 1. Abstand wie üblich (`max(18, speed*0.8)`) → ca. 4–4,5 s.
- **Slalom:** 3 Reihen, Bus in Spur 0, dann 1, dann 2 (oder gespiegelt), keine Rampe, Münzen jeweils in einer Spur, die auch in der nächsten Reihe frei ist.
- **Dachlauf** (ab Reihe 20): eine Spur mit Rampe und 3 Bussen direkt hintereinander (`z`, `z+12`, `z+24`), Münzen auf den Dächern (`y = 4.0`, alle 2,2); eine Nachbarspur mit einer Barriere bei `z+12`; dritte Spur leer. `nextGap = 36 + max(18, speed*0.8)`.
- **Rolle–Sprung–Rolle:** 3 Reihen; zwei Spuren tragen Balken, dann Barrieren (mit Münzbogen), dann Balken; die dritte Spur bleibt durchgehend leer und ohne Münzen.

**Betroffene Funktionen:** `newGame` (neue Felder), `spawnRow`, neue Konstante `PATTERNS`.

**Fairness**
- Nie eine Reihe ohne ganz freie Spur; die freie Spur der Vorreihe bleibt frei (`game.lastFree` weiter pflegen). Passt die erste Musterreihe nicht dazu: spiegeln, sonst Muster verschieben.
- Reihenabstände nie kleiner als bisher; kein Power-up-Takt (`rows % 6`) geht verloren.

**Abnahme**
1. Simulation über 5000 Reihen bei Tempo 44: jede Reihe hat mindestens eine Spur `none`, die auch in der Vorreihe frei war.
2. Jedes Muster erscheint in der Simulation; kein Muster vor Reihe 12, Dachlauf nicht vor Reihe 20.
3. Beim Dachlauf bleibt der Held in der Rampenspur ohne Eingabe über alle drei Dächer oben (`p.y ≈ 3.1`), die Mission „Busdach" zählt einmal.
4. Verschnaufstrecke: 5 Reihen ohne Eintrag in `game.obs`.
5. Screenshot von Slalom und Dachlauf angesehen; keine Konsolenfehler.

**Nicht Teil:** Muster-Namen einblenden, neue Hindernistypen, Viertel-Gewichte (Idee 8), Tempo-Änderungen.

---

### Auftrag 4 (mittel, ca. 40 Min.) – Kistenstapel  [Idee 5]

**Ziel:** Ein weiches Hindernis: durchrollen bringt Münzen, hineinlaufen lässt nur stolpern.

**Regeln und Werte**
- Neuer Typ `crate`: `{ type: 'crate', lane, z, len: 1.0, h: 2.4 }`. Normaler Sprung (2,07 m) reicht nicht, Sprungschuhe (3,75 m) reichen.
- Erzeugung in `spawnRow`: ab Reihe 10 wird eine gewürfelte Barriere mit 25 % zur Kiste; höchstens eine Kiste je Reihe; kein Münzbogen darüber.
- Kollision in `update` (Treffer, wenn `p.y < o.h - 0.05`):
  - `p.slide > 0` → `smash(o)`, `g.coins += 5` (mit x2: 10), Energie `+6 * upgMul('energy')`, `mEvent('coins', …)`, `mEvent('crates', 1)`, `burst` in `'#c98a4a'`.
  - `invuln`/Dash/Schwung → `smash(o)` ohne Münzen (wie bisher).
  - sonst → `o.gone = true` und `bump()` (Stolpern; zweites Stolpern beendet den Lauf wie gehabt).
- Neue Mission: `{ type: 'crates', targets: [5, 10], text: n => `Rolle durch ${n} Kistenstapel`, add: true }`.
- **Platzhalter-Darstellung** (in `makeObstacle`, minimal): 4 Würfel aus `G_BOX` in 2 × 2 (je 0,95 × 1,15 × 0,95, bei x = ±0,5, y = 0,6 und 1,8), ein neues Modul-Material `M.crate = mat('#b07a3a', { r: 0.8 })`. **Feinschliff Grafik-Agent** (muss sich klar von der Barriere unterscheiden).

**Betroffene Funktionen:** `spawnRow`, `update`, `MISSION_POOL`, minimal `makeObstacle` (im Bericht nennen).

**Fairness:** Die Kiste zählt für die Freie-Spur-Regel als Hindernis (nicht `none`). Donars Schockwelle räumt sie wie alles andere weg.

**Abnahme**
1. Rolle durch die Kiste → +5 Münzen, Kiste weg, kein Stolpern.
2. Hineinlaufen → `game.stumble = 4`, Lauf geht weiter; zweites Mal innerhalb 4 s → Game Over.
3. Normaler Sprung → Stolpern; Sprung mit Schuhen → sauber darüber, keine Münzen.
4. Keine Kiste vor Reihe 10; Simulation 2000 Reihen: nie zwei Kisten in einer Reihe.
5. Screenshot: Kiste ist von Barriere unterscheidbar; keine Konsolenfehler.

**Nicht Teil:** Textur/Feinoptik, fliegende Kistentrümmer als eigene Objekte, neue Töne.

---

### Auftrag 5 (mittel, ca. 40 Min.) – Passive Heldeneigenschaften  [Idee 9, entschärft]

**Ziel:** Jeder Held spielt sich auch ohne Superkraft etwas anders.

**Regeln und Werte** (neues Feld `passive` + `passiveDesc` in `HEROES`)
- Volt „Windschatten": Kombo-Zeit `comboT = 2.4` statt 1,6.
- Bastion „Panzerung": Der erste Stolperer je Lauf wird geschluckt (`g.armor = 1`; in `bump`: verbrauchen, `invuln = 0.6`, `toast('Panzerung!')`, kein `stumble`, `cleanFrom` bleibt).
- Weaver „Fadensprung": einmal je Sprung in der Luft nachspringen, `vy = Math.max(p.vy, 9)` (max. +1,27 m ab Scheitel); zurückgesetzt bei Landung. Nicht während Jetpack/Schwung.
- Donar „Donnerlandung": Landet er nach einem Schnellfall (`move('down')` in der Luft), wird eine Barriere oder Kiste in seiner Spur mit `0 < o.z < 4` zertrümmert (`smash`), keine Münzen.

**Betroffene Funktionen:** `HEROES`, `newGame`, `move`, `bump`, `update`. Die Textzeile im Showroom (`updateShowUI`) gehört dem UI-Agenten – nur `passiveDesc` bereitstellen.

**Fairness/Balance:** Panzerung gilt nicht nach `revive` erneut. Weaver darf mit dem Nachsprung Busdächer erreichen (gewollt), die Kollision mit der Busfront bleibt unverändert.

**Abnahme**
1. Volt: Kombo hält bei 2,0 s Pause, reißt bei 2,5 s; andere Helden reißen bei 1,7 s.
2. Bastion: erster Rempler → kein `stumble`; zweiter → `stumble = 4`.
3. Weaver: zweites `move('up')` in der Luft hebt `vy` auf 9, ein drittes bewirkt nichts; Mission „Springe" zählt den Nachsprung nicht doppelt.
4. Donar: Schnellfall 2 m vor einer Barriere → Barriere weg; Bus und Balken bleiben stehen.
5. Auftrag 1 (Sprungpuffer) funktioniert bei allen vier Helden weiter.

**Nicht Teil:** Anzeige im Showroom, neue Upgrades, Änderungen an den Superkräften.

---

### Auftrag 6 (klein, ca. 20 Min.) – Statistik als Datengrundlage  [Idee 17, nur Daten]

**Ziel:** Das Spiel merkt sich Lauf-Daten, damit UI-Agent (Auswertung), Rekord-Marke und Erfolge darauf aufbauen können. Für den Spieler noch unsichtbar.

**Regeln und Werte**
- Neuer Schlüssel `herorush_stats` (über `store`), Objekt mit: `runs`, `totalDist`, `bestDist`, `bestCombo`, `bestClean`, `coinsTotal`, `near`, `byHero: {id: Läufe}`, `causes: {bus, bar, barrier, stumble}`. Beim Laden jedes Feld prüfen (endliche Zahl ≥ 0, sonst 0) – Vorbild `storedNum`.
- Buchen in `bankRun` als Differenz (Vorbild `bankedCoins`), weil `bankRun` nach „Weiterlaufen" erneut läuft: `runs` und `byHero` nur beim ersten Mal je Lauf, Strecke/Münzen als Differenz, Bestwerte per `Math.max`.
- `g.maxCombo` und `g.maxClean` im Lauf mitführen (bei Kombo-Erhöhung bzw. in `bump`/am Ende).
- Ursache in `die` als Kennung mitgeben (zusätzlich zum Text).

**Betroffene Funktionen:** Speicher-Block, `newGame`, `update` (eine Zeile Kombo), `bump`, `die`, `bankRun`.

**Abnahme**
1. Ein Lauf → `runs = 1`, `totalDist` = gelaufene Meter (±1).
2. Lauf mit einmal „Weiterlaufen" → `runs` bleibt 1, `totalDist` enthält beide Teilstrecken genau einmal.
3. Kaputter Wert in `localStorage` (`herorush_stats = "x"`) → Spiel startet, Statistik beginnt bei 0.
4. Bestehende Schlüssel (`bank`, `best`, `missions`, `upg`) unverändert.

**Nicht Teil:** jede Anzeige (Game-Over-Zeilen, Statistik-Seite → UI-Agent), Erfolge, Tagesaufgabe.

## 3. Hinweise an andere Agenten (nicht für den Umsetzer)

- UI-Agent: Idee 23 (Countdown nach Pause), 22a (Stolper-Balken), 22d (Kraft-Knopf ohne Dauerpulsieren – das ist heute ein Verstoß gegen Regel 4), später Anzeige zu Auftrag 2, 5 und 6.
- Grafik-Agent: Kistenstapel aus Auftrag 4 ausgestalten; später Rekord-Marke (Idee 18) auf Basis von `bestDist`.
- Offene Beobachtung des Ideen-Agenten, ungeprüft: `toast` hat nur einen Platz, Meldungen überschreiben sich. Auftrag 2 drosselt deshalb seine eigene Meldung.
