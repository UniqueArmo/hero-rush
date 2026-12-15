# Hero Rush – Ideenliste (Ideen-Agent)

Stand: 15.12.2026. Grundlage: `BRIEF.md` und `index.html` (1812 Zeilen, vollständig gelesen, nichts verändert).
Das hier sind nur Vorschläge – kein Code, nichts davon ist ausprobiert. Aufwand ist grob geschätzt.
Funktionsnamen beziehen sich auf den aktuellen Stand von `index.html`.

## Was mir beim Lesen aufgefallen ist (Begründung für viele Ideen)

- Tempo: `g.speed = min(44, 20 + dist * 0.012)` – Höchsttempo bei 2000 m, also nach rund 65 Sekunden. Danach ändert sich am Schwierigkeitsgrad nichts mehr.
- `spawnRow` würfelt jede Reihe einzeln (Barriere 22 %, Balken 15 %, Bus 21 % je Spur, danach Fairness-Korrekturen). Es gibt keine gebauten Abschnitte, keine Pausen, keinen Höhepunkt.
- Dr. Krake ist nur ein 2D-Bild am unteren Rand nach einem Stolperer (`drawVillain`). Er greift nie selbst ein.
- Die vier Helden unterscheiden sich nur durch die Superkraft. Beim normalen Laufen sind sie gleich.
- Münzen: Helden kosten zusammen 3.400, alle Upgrades 10.650. Nach rund 14.000 Münzen gibt es außer „Weiterlaufen" nichts mehr zu kaufen. Der Punkte-Multiplikator endet bei ×10 nach 18 Missionen.
- Gespeichert werden Bank, Punkte-Rekord, Helden, Missionen, Upgrades, Grafik, Ton. Keine Statistik, keine beste Strecke.
- Ein Sprung-Wisch in der Luft wird verworfen (`move('up')` nur bei `p.onGround`). Für die Rolle gibt es schon einen Puffer (`slideQueued`), für den Sprung nicht.
- `togglePause` setzt sofort fort – bei bis zu 44 m/s ohne Vorwarnung.
- Die 4 Sekunden Gefahr nach dem Stolpern (`game.stumble`) sind nirgends ablesbar.
- `toast` hat nur einen Platz (700 ms). Meldungen überschreiben sich gegenseitig.
- `#powerBtn.ready` pulsiert endlos – eine Dauer-Animation (Regel 4).

---

## A. Gameplay

### 1. Gebaute Streckenmuster und Verschnaufstrecken
- **Im Spiel:** Zwischen den zufälligen Reihen tauchen kurze, erkennbare Abschnitte auf: „Slalom" (Busse versetzt links/rechts/links), „Dachlauf" (Rampe, dann drei Busse hintereinander mit Münzen oben), „Rolle–Sprung–Rolle", „Münzwelle". Nach jedem Viertelwechsel kommen 4–5 Sekunden ganz ohne Hindernisse, nur Münzen. Ab 2000 m werden die Muster anspruchsvoller, statt dass das Tempo steigt.
- **Nutzen:** Läufe bekommen Rhythmus (Anspannung/Entspannung) und Wiedererkennung. Behebt, dass nach rund 65 Sekunden nichts Neues mehr kommt.
- **Aufwand:** mittel. Neue Tabelle `PATTERNS`; `spawnRow` bekommt einen Zweig „Muster abspielen" und nutzt weiter `game.lastFree` und `game.nextGap`.
- **Risiken:** Jedes Muster muss bei 44 m/s schaffbar sein (Rolle 0,6 s, Sprung ca. 0,72 s in der Luft) – am besten über den `__qa`-Hook mit einem einfachen Test-Läufer prüfen. Keine Zusatzlast für die Grafik.

### 2. Begegnung mit Dr. Krake (Bosskampf in klein)
- **Im Spiel:** Etwa alle 1500 m (erstmals nach ca. 900 m) schwebt Dr. Krake rund 20 Sekunden vor dem Helden über der Strecke. Normale Hindernisse pausieren. Er markiert ein bis zwei Spuren rot am Boden, eine knappe Sekunde später schlägt dort ein Tentakel ein; später kommen flache Schläge (springen) und hohe (rollen). Zwischendurch lässt er Energiekugeln fallen. Mit voller Superkraft trifft man ihn; nach zwei Treffern flieht er und hinterlässt eine Münzspur.
- **Nutzen:** Der Schurke wird vom Hintergrundbild zum Gegner, Läufe bekommen einen Höhepunkt, die Superkraft bekommt ein Ziel.
- **Aufwand:** groß. Neuer Zustand `game.boss` in `update`, `spawnRow` pausieren, Treffer in `activatePower`, 3D-Figur aus Grundformen (neu, in `render`), `drawVillain` währenddessen aus, Warnstreifen als wiederverwendete Fläche, neue Töne in `sfx`, neue Ereignisse für `mEvent`.
- **Risiken:** Vorwarnzeit muss zeitbasiert sein, nicht streckenbasiert; ein Treffer sollte nur Stolpern bedeuten. Krake selbst ruhig schweben lassen, nur der angreifende Tentakel bewegt sich. Ohne Kraft-Treffer zieht er nach Ablauf einfach ab (kein Festhängen). Kleine Vorstufe möglich: wechselnde Spott-Sätze von Krake auf dem Game-Over-Bildschirm (Aufwand klein).

### 3. Haarscharf-Bonus
- **Im Spiel:** Wer erst im letzten Moment ausweicht (Spurwechsel weniger als ca. 0,3 s vor dem Bus), knapp über eine Barriere kommt oder gerade noch unter den Balken rollt, bekommt „Haarscharf": etwas Energie und Punkte, dazu ein kurzer, leiser Ton. Ein kleiner Zähler im HUD statt einer großen Einblendung.
- **Nutzen:** Belohnt Können und Mut, macht jedes vorhandene Hindernis zu einer kleinen Risiko-Entscheidung und lädt die Superkraft aktiver auf.
- **Aufwand:** klein bis mittel. Zeitstempel für Spurwechsel, Sprung und Rolle in `move`; Prüfung in der Hindernis-Schleife von `update` (Moment, in dem `o.z` die Null durchläuft); Gutschrift über `game.energy` und `game.bonus`; neuer Ton in `sfx`; HUD-Chip in `updateHUD`.
- **Risiken:** Die Schwellen müssen stimmen, sonst wirkt es zufällig. Nicht über `toast` melden (würde bei dichter Strecke flackern). Verleitet zu riskantem Spiel – gewollt, aber der Bonus sollte klein bleiben.

### 4. Gegenverkehr: fahrender Bus
- **Im Spiel:** Ab ca. 800 m kommt gelegentlich ein Bus mit Warnblinker entgegen, also schneller als die stehenden. Seine Spur wird vorher am Boden markiert, dazu ein tiefer Warnton. Ausweichen wie gehabt, das Zeitfenster ist aber kürzer.
- **Nutzen:** Bringt Bewegung in die Hindernisse, ohne eine neue Geste. Man muss weiter vorausschauen.
- **Aufwand:** mittel. Hindernis mit Eigengeschwindigkeit (z. B. `o.vz`) im Block „Welt bewegen" von `update`, eigene Regel in `spawnRow`, Warnfläche und Blinklicht in `makeObstacle`/`placeObstacle`, Warnton in `sfx`.
- **Risiken:** Höchstes Fairness-Risiko der Liste: Der Bus überholt die Reihen-Logik (`lastFree`, `nextGap`). Nur erzeugen, wenn zwei Spuren frei sind und die Folgereihe dieselbe Spur freihält. Die Busdach-Erkennung in `update` muss mit bewegten Bussen getestet werden. Blinken sparsam halten.

### 5. Kistenstapel – das weiche Hindernis
- **Im Spiel:** Ein Stapel Kisten auf einer Spur. Mit einer Vorwärtsrolle bricht der Held hindurch, die Kisten fliegen weg und geben Münzen und etwas Energie. Wer normal hineinläuft, stolpert nur (Dr. Krake kommt näher), ist aber nicht sofort raus.
- **Nutzen:** Die Rolle bekommt einen angreifenden Nutzen. Es gibt erstmals eine Zwischenstufe zwischen „nichts passiert" und „sofort vorbei", und eine kleine Entscheidung: ausweichen oder für Münzen durchrollen.
- **Aufwand:** klein bis mittel. Neuer Typ in `spawnRow`, Kollision in `update` (bei `p.slide > 0` → `smash` plus Münzen, sonst `bump`), Aussehen in `makeObstacle` aus `G_BOX` mit einer Canvas-Textur.
- **Risiken:** Muss sich auf den ersten Blick von der Barriere unterscheiden, sonst rollt man in Barrieren. Höhe so wählen, dass ein normaler Sprung nicht reicht (Scheitelhöhe ca. 2,07 m), sonst ist die Regel unklar.

### 6. Mutprobe-Tor
- **Im Spiel:** Kurz nach einem Viertelwechsel steht auf einer Spur ein leuchtendes Tor. Wer hindurchläuft, nimmt die Mutprobe an: Alle Münzen der nächsten 300 m wandern in einen Topf (Anzeige im HUD). Schafft man die 300 m, wird der Topf verdoppelt ausgezahlt; wird man vorher erwischt, ist er weg. Wer am Tor vorbeiläuft, spielt normal weiter.
- **Nutzen:** Ein freiwilliger, klar verständlicher Risiko-Belohnung-Moment pro Viertel. Erzeugt Spannung ohne neue Hindernisse.
- **Aufwand:** klein bis mittel. Tor als neuer Gegenstand (`makeItem`/`placeItem`, ein Torus mit Lichtschein), Zustand `game.dare` in `update`, Abrechnung in `die`/`bankRun` und beim Erreichen der Zielstrecke, HUD-Chip in `updateHUD`.
- **Risiken:** Die Abrechnung muss mit „Weiterlaufen" (`revive`) sauber zusammenspielen (Topf verfällt, nichts doppelt buchen). Die Regel muss in einem Satz erklärt sein, sonst wirkt der Münzverlust wie ein Fehler.

### 7. Buchstaben H-E-L-D und der „Heldenlauf"
- **Im Spiel:** Im Lauf erscheinen nacheinander die Buchstaben H, E, L, D – einzeln, an leicht riskanten Stellen (auf dem Busdach, über einer Barriere). Vier kleine Felder im HUD füllen sich. Sind alle vier gesammelt, startet der Heldenlauf: rund 8 Sekunden freie Strecke mit Münzbahnen auf allen Spuren.
- **Nutzen:** Ein Zwischenziel innerhalb des Laufs und ein verdienter Belohnungsmoment. Passt gut zu 1–5 Minuten.
- **Aufwand:** mittel. Neuer Gegenstand in `spawnRow`, Darstellung über `canvasTex` und Sprite in `makeItem`, Einsammeln in der Item-Schleife von `update`, Bonusphase unterdrückt Hindernisse in `spawnRow`, Anzeige in `updateHUD`, neue Missionsart in `MISSION_POOL`.
- **Risiken:** Im Hochformat sind die Buchstaben nur lesbar, wenn sie groß genug sind. Der Heldenlauf muss fair enden (kurze Unverwundbarkeit wie nach dem Jetpack).

### 8. Stadtviertel mit eigenem Spielcharakter
- **Im Spiel:** Jedes Viertel spielt sich anders, nicht nur das Licht wechselt: im Abendviertel viele Barrieren und Münzbögen, im Neonviertel viele Busse und Dachstrecken, im Morgenviertel Baustellen mit Balken. Zwei weitere Viertel (z. B. Hafen mit Containern statt Bussen, Markt mit Kistenstapeln) verlängern den Weg bis zur Wiederholung von 1800 m auf 3000 m.
- **Nutzen:** Der Viertelname bekommt Bedeutung, man merkt, wie weit man ist, und spätere Viertel werden zu Zielen.
- **Aufwand:** mittel. Gewichte je Eintrag in `THEMES`, die `spawnRow` statt der festen Schwellen (0,22 / 0,37 / 0,58) nutzt; neue Einträge in `THEMES` für `applyTheme`. Neue Optik wäre Sache des Grafik-Agenten (`makeObstacle`, `makeBuilding`).
- **Risiken:** Überschneidung mit dem Grafik-Bereich. Die Fairness-Regeln in `spawnRow` (freie Spur, höchstens zwei Busse) müssen für jede Gewichtung gelten.

---

## B. Helden

### 9. Zweite Fähigkeit: eine passive Eigenschaft je Held
- **Im Spiel:** Jeder Held hat neben der Superkraft eine dauerhafte Eigenheit. Volt „Windschatten": Die Münz-Kombo reißt später ab (2,4 statt 1,6 s). Bastion „Panzerung": Der erste Stolperer pro Lauf wird geschluckt. Weaver „Fadensprung": einmal in der Luft nachspringen. Donar „Donnerlandung": Schnelles Herunterstoßen aus dem Sprung zertrümmert eine Barriere oder Kiste direkt vor ihm.
- **Nutzen:** Die Heldenwahl verändert den ganzen Lauf, nicht nur die Sekunden der Superkraft. Teurere Helden fühlen sich ihr Geld wert an.
- **Aufwand:** klein bis mittel. Neues Feld in `HEROES`, Abzweige in `move` (Nachspringen, Schnellfall), `bump` (Panzerung), `update` (Kombo-Zeit `comboT`, Landung), zweite Textzeile in `updateShowUI`.
- **Risiken:** Balance – Panzerung und Nachspringen sind stark. Mit dem Nachspringen erreicht Weaver Busdächer (3,1 m) auch ohne Rampe; das kann zum Wandkletterer passen, muss aber getestet werden.

### 10. Neuer Held „Kelvin" – Zeitlupe
- **Im Spiel:** Kälte-Held mit der Superkraft „Frost": 5 Sekunden läuft die Welt mit etwa halbem Tempo. Hindernisse kommen gemächlich, Münzbögen lassen sich sauber mitnehmen. Kein Schutz – wer trotzdem hineinläuft, ist raus.
- **Nutzen:** Die erste Superkraft, die Können unterstützt, statt Fehler zu verzeihen. Gleichzeitig die ruhigste aller Kräfte.
- **Aufwand:** mittel. Einträge in `HEROES` und `HERO_COL`, Figur in `buildHero`, Tempo-Faktor in `update` (dort, wo der Dash mit 1,7 rechnet), Zweig in `activatePower`, kühler Farbschleier wie beim Dash in `render`. Porträts (`makePortraits`) und Showroom-Punkte wachsen automatisch mit.
- **Risiken:** Langsamer heißt weniger Strecke und damit weniger Punkte – die Kraft darf keine Strafe sein (Streckenpunkte in der Zeit normal gutschreiben). `buildHero` hat mehrere feste Tabellen je Helden-ID (`HERO_COL`, `beltCol`) – alle ergänzen. Figur und Name dürfen nicht an bekannte Eis-Helden erinnern; Name vor der Übernahme gegenprüfen (von mir nicht geprüft).

### 11. Neue Heldin „Karat" – Goldrausch
- **Im Spiel:** Schatzjägerin mit der Superkraft „Goldrausch": 8 Sekunden zählt jede Münze dreifach, und jedes sauber übersprungene, unterrollte oder knapp umlaufene Hindernis wirft zusätzlich Münzen ab. Sie ist dabei verwundbar.
- **Nutzen:** Eine bewusst riskante Heldin zum Münzensammeln – Gegenstück zu den vier schützenden Kräften und ein spätes Kaufziel (z. B. 3.500 Münzen).
- **Aufwand:** mittel. Wie bei Kelvin `HEROES`, `HERO_COL`, `buildHero`, `activatePower`; Münzwert in der Item-Schleife von `update`; die Hindernis-Belohnung baut auf der Erkennung aus Idee 3 auf.
- **Risiken:** Verstärkt zusammen mit „x2 Münzen" und Magnet die Münzflut – Obergrenze festlegen, sonst werden alle Preise bedeutungslos. Ohne Idee 3 fehlt die halbe Kraft. Name gegenprüfen.

### 12. Staffellauf: Ein zweiter Held übernimmt
- **Im Spiel:** Vor dem Lauf wählt man einen zweiten freigeschalteten Helden als Partner. Wird man erwischt, kann man einmal pro Lauf kostenlos den Stab übergeben: Der Partner läuft an derselben Stelle weiter, mit halb gefüllter Energie und seiner eigenen Superkraft.
- **Nutzen:** Jeder gekaufte Held zählt doppelt, Läufe bekommen eine zweite Hälfte mit anderem Spielgefühl.
- **Aufwand:** mittel. Partnerwahl im Showroom (`updateShowUI`, neuer Speicherwert), Knopf auf dem Game-Over-Bildschirm, Variante von `revive` mit Heldentausch (`game.hero`). `render` baut das Modell bei geänderter Helden-ID schon neu, `updateHUD` liest den Helden laufend.
- **Risiken:** Entwertet das bezahlte Weiterlaufen (`reviveCost`) – Reihenfolge und Preise abstimmen. `buildHero` legt Geometrien und Materialien bei jedem Aufruf neu an; der Wechsel kann einen kurzen Ruckler geben.

### 13. Lieblings-Power-up je Held
- **Im Spiel:** Jeder Held hat ein Power-up, das bei ihm mehr kann: Volt + Magnet (größere Reichweite), Bastion + x2 Münzen (ein abgefangener Treffer gibt Bonusmünzen), Weaver + Sprungschuhe (der Schwung dauert länger), Donar + Jetpack (die Landung löst eine kleine Schockwelle aus). Das passende Power-up trägt auf der Strecke einen Ring in der Heldenfarbe.
- **Nutzen:** Kleine Vorfreude bei jedem Power-up und mehr Unterschied zwischen den Helden, ohne neue Bedienung.
- **Aufwand:** klein bis mittel. Neues Feld in `HEROES`, Abzweige beim Einsammeln in `update` und in `activatePower`, Ringfarbe in `makeItem`, Hinweiszeile in `updateShowUI`.
- **Risiken:** Vier Sonderfälle mehr im Regelwerk – gut testen, besonders die Landung nach dem Jetpack (dort gibt es schon 1,2 s Schutz). Die Wirkung muss spürbar, aber nicht spielentscheidend sein.

### 14. Heldenstufen (Meisterschaft)
- **Im Spiel:** Jeder Held sammelt Erfahrung durch gelaufene Meter und steigt von Stufe 1 bis 10. Jede Stufe gibt diesem Helden einen kleinen Bonus (z. B. +2 % Kraft-Dauer); Stufe 5 und 10 schalten eine Spurfarbe bzw. einen goldenen Podestring im Showroom frei. Nach dem Lauf zeigt ein Balken den Fortschritt.
- **Nutzen:** Ein langfristiges Ziel pro Held und ein Grund, alle vier zu spielen statt nur den stärksten.
- **Aufwand:** mittel. Neuer Speicherwert, Gutschrift in `bankRun`, Bonus neben `upgMul` in `activatePower`, Anzeige in `updateShowUI`/`setShowHero` und auf dem Game-Over-Bildschirm (`die`).
- **Risiken:** Zusammen mit den Upgrades (bis +60 % Kraft-Dauer) kann die Superkraft zu lang werden – Boni klein halten. `bankRun` läuft nach „Weiterlaufen" ein zweites Mal: Erfahrung als Differenz buchen (Vorbild `bankedCoins`).

---

## C. Langzeitmotivation

### 15. Tagesaufgabe mit Serie
- **Im Spiel:** Jeden Tag gibt es eine besondere Aufgabe, etwas schwerer als normale Missionen (z. B. „Laufe 1500 m mit Weaver"), mit größerer Belohnung. Für jeden Tag in Folge wächst ein Serienbonus bis Tag 7. Im Menü zeigt die Missions-Kachel „Tagesaufgabe offen".
- **Nutzen:** Ein Grund, täglich für einen kurzen Lauf zurückzukommen. Läuft ganz ohne Server über das Datum des Geräts.
- **Aufwand:** klein bis mittel. Neuer Speicherwert (Datum, Aufgabe, Fortschritt, Serie), Auswahl aus `MISSION_POOL` mit dem Datum als Startwert, Fortschritt über `mEvent`, Anzeige in `renderPanel` (Missionen) und `buildCards`.
- **Risiken:** Serien können Druck machen – besser „Serie pausiert" als „Serie verloren". Datumswechsel um Mitternacht während eines Laufs sauber behandeln. Belohnung mit der Münzwirtschaft abstimmen.

### 16. Erfolge mit Abzeichen und Heldenrang
- **Im Spiel:** Eine Seite mit rund 20 dauerhaften Erfolgen in drei Stufen (Bronze, Silber, Gold), z. B. „50 km insgesamt", „Kombo 60", „Alle Viertel in einem Lauf", „Dr. Krake dreimal vertrieben". Jeder Erfolg gibt Münzen und Rangpunkte. Der Rang (Neuling, Streckenläufer, Stadtheld, Legende) steht im Menü unter dem Logo.
- **Nutzen:** Ziele für Wochen statt Tage. Ersetzt den Punkte-Multiplikator als Antrieb, sobald der bei ×10 endet.
- **Aufwand:** mittel. Neue Tabelle, Prüfung nach jedem Lauf in `bankRun` auf Basis der Statistik aus Idee 17, neue Ansicht in `renderPanel`/`openPanel`, dritte Kachel in der `menurow`, Abzeichen rein mit CSS.
- **Risiken:** Braucht Idee 17 als Grundlage. Das Menü wird voller (UI-Agent). Keine Einblendungen mitten im Lauf – erst auf dem Game-Over-Bildschirm zeigen.

### 17. Statistik und Lauf-Auswertung mit „Nächstes Ziel"
- **Im Spiel:** Nach dem Lauf steht unter den Punkten eine kurze Aufschlüsselung (Strecke × Multiplikator, Münzen, Kombo-Bonus) und genau ein Hinweis auf das nächstliegende Ziel („Noch 140 m bis zu deiner besten Strecke", „Mission Busdach: 5 von 6"). Im Menü gibt es eine Statistik-Seite: Läufe, Gesamtstrecke, beste Kombo, längste fehlerfreie Strecke, Lieblingsheld, woran man am häufigsten scheitert.
- **Nutzen:** Macht Fortschritt sichtbar und liefert den Anstoß für „noch einen Lauf". Grundlage für Erfolge, Rekord-Marke und Tagesaufgabe.
- **Aufwand:** klein. Neuer Speicherwert, Zählen in `bankRun` und `die` (die Ursache steht dort schon als Text), Anzeige im `over`-Bildschirm und als neue Ansicht in `renderPanel`.
- **Risiken:** `bankRun` wird nach „Weiterlaufen" erneut aufgerufen – alles als Differenz buchen. Den Game-Over-Bildschirm nicht überladen: höchstens drei zusätzliche Zeilen.

### 18. Rekord-Marke und Meilensteine auf der Strecke
- **Im Spiel:** An der Stelle der bisher besten Strecke liegt ein leuchtender Streifen quer über den Gleisen mit einem kleinen Schild „BESTE STRECKE". Beim Überqueren gibt es einen ruhigen Jingle und eine Einblendung. Alle 500 m zeigt ein Schild die gelaufene Strecke.
- **Nutzen:** Das Ziel ist im Lauf sichtbar. Das Überqueren ist ein starker Moment ganz ohne Kameraeffekt.
- **Aufwand:** klein. Neuer Speicherwert für die beste Strecke (bisher wird nur der Punkte-Rekord `best` gespeichert), eine wiederverwendete Fläche plus Schild-Textur (`canvasTex`, einmal pro Lauf gezeichnet) in `render`, Auslöser in `update`, Ton über `sfx.unlock`.
- **Risiken:** Beim allerersten Lauf gibt es noch keine Marke. Das Schild nicht an die `gantries` hängen (bei Grafik „Niedrig" ausgeblendet). Die Einblendung darf nicht mit dem Viertelnamen zusammenfallen (`toast` hat nur einen Platz).

### 19. Münz-Ziele für später: Outfits, Spurfarben, Starthilfen
- **Im Spiel:** Im Showroom lassen sich je Held zwei bis drei Farb-Outfits und andere Farben für die Lichtspur kaufen oder über Erfolge verdienen. Vor dem Lauf kann man optional eine Starthilfe kaufen: „Volle Energie" (Superkraft sofort bereit) oder „Schutzengel" (der erste Zusammenstoß zählt nur als Stolpern).
- **Nutzen:** Münzen behalten ihren Wert, wenn Helden und Upgrades gekauft sind. Outfits sind rein optisch und verändern die Balance nicht.
- **Aufwand:** mittel. Farbvarianten in `HERO_COL`, Auswahl in `buildHero` und bei `trail` (in `render`), Kauf im Showroom (`updateShowUI`), `makePortraits` nach einem Wechsel neu aufrufen; Starthilfen als zwei Schalter im Menü, Wirkung in `newGame`.
- **Risiken:** `makePortraits` stellt die Renderer-Größe um – nur im Menü aufrufen. Starthilfen dürfen Missionen nicht trivial machen. Speicherstand: nur neue Schlüssel, alte unberührt lassen.

---

## D. Spielgefühl (ruhig)

### 20. Eingabepuffer und Kojoten-Zeit
- **Im Spiel:** Man sieht nichts davon, es fühlt sich nur besser an. Ein Sprung-Wisch kurz vor der Landung (ca. 0,12 s) wird gemerkt und beim Aufsetzen ausgeführt. Wer gerade von einem Busdach heruntergelaufen ist, kann noch einen Wimpernschlag lang abspringen.
- **Nutzen:** Beseitigt die häufigste Quelle für „Ich habe doch gewischt!". Die Steuerung wirkt direkter, besonders bei hohem Tempo.
- **Aufwand:** klein. Zwei kleine Zeitwerte am Spieler (`game.p`), gesetzt in `move('up')`, ausgewertet im Lande-Zweig von `update`.
- **Risiken:** Sehr gering. Zu großzügige Fenster führen zu ungewollten Sprüngen – mit 0,10–0,15 s anfangen und auf dem iPhone ausprobieren. Kein Einfluss auf Bild und Leistung.

### 21. Musik, die mitwächst
- **Im Spiel:** Jedes Viertel hat eine eigene Basslinie und Tonart; beim Viertelwechsel blendet die Musik weich um. Bei hoher Kombo kommt eine helle Zusatzstimme dazu, nach einem Stolperer wird der Klang kurz dumpf (Dr. Krake ist nah), bei aktiver Superkraft klingt es voller.
- **Nutzen:** Spannung und Belohnung wandern ins Ohr statt ins Bild – mehr Gefühl bei völlig ruhigem Bildschirm.
- **Aufwand:** mittel. Der Sequenzer in `sfx.startMusic` (Felder `bass`, `arp`) bekommt Parameter, dazu ein Tiefpassfilter vor `musicGain`; Aufrufe aus `render` (Viertel) und `update` (Kombo, Stolpern).
- **Risiken:** Der Takt hängt an `setInterval` (130 ms) und kann leicht schwanken – mehr Stimmen machen das hörbarer. Jede Note erzeugt neue Oszillatoren; Stimmenzahl begrenzen. Getrennte Lautstärke für Musik anbieten (Idee 24).

### 22. Ruhige, klare Rückmeldungen
- **Im Spiel:** Vier kleine Dinge. (a) Nach einem Stolperer zeigt ein schmaler roter Balken im HUD, wie lange Dr. Krake noch nah ist. (b) Der Münzzähler hüpft beim Einsammeln ganz leicht. (c) Beim Landen ein Staubwölkchen und ein leiser Ton. (d) Ist die Superkraft voll, ertönt einmal ein Signal und der Knopf leuchtet ruhig, statt endlos zu pulsieren.
- **Nutzen:** Mehr Information und Belohnungsgefühl bei weniger Bewegung. (d) entfernt eine Dauer-Animation, (a) macht die wichtigste Regel des Spiels sichtbar.
- **Aufwand:** klein. `updateHUD` (Balken, Zähler), `update` (Landung mit dem vorhandenen `burst`), zwei Töne in `sfx`, CSS von `#powerBtn.ready`. Zusätzlich sinnvoll: `toast` bekommt eine Warteschlange mit Mindestanzeigezeit.
- **Risiken:** Überschneidung mit dem UI-Agenten. Die Summe der kleinen Effekte darf nicht wieder unruhig werden. `updateHUD` läuft in jedem Bild: das DOM nur bei Wertwechsel anfassen (wie beim vorhandenen `sig`-Vergleich).

---

## E. Komfort

### 23. Countdown nach der Pause
- **Im Spiel:** Nach „WEITER" (und nach dem Zurückkehren in die App) zählt das Spiel „3 – 2 – 1", erst dann läuft der Held los.
- **Nutzen:** Heute geht es sofort mit vollem Tempo weiter – das kostet unverdient Läufe. Winzige Änderung, spürbar fairer.
- **Aufwand:** klein. `togglePause` und ein Zwischenzustand in `loop` (zeichnen ja, `update` nein), Musikstart erst bei „Los".
- **Risiken:** Kaum. Festlegen, ob Wischer während des Countdowns verworfen oder als erste Eingabe gemerkt werden.

### 24. Einstellungs-Seite
- **Im Spiel:** Eine Seite „Einstellungen" im Menü und in der Pause bündelt: Grafik (vorhanden), Musik und Effekte getrennt regelbar, „Bewegung reduzieren" (kein Kamerawackeln, schwächerer Lichtblitz, keine Tempo-Linien, kein Pulsieren), Wisch-Empfindlichkeit in drei Stufen, Kraft-Knopf links oder rechts, Doppeltipp an/aus, Spielstand als Text sichern und wiederherstellen.
- **Nutzen:** „Bewegung reduzieren" beantwortet die Beschwerde über zu viel Bewegung dauerhaft und nach eigenem Geschmack. Die Sicherung schützt den Spielstand, der nur im Browser-Speicher des iPhones liegt.
- **Aufwand:** klein bis mittel. Neue Ansicht in `renderPanel`/`openPanel`, ein Einstellungs-Objekt über `store`, Abfragen in `render` (Wackeln `wob`, `flash`, Tempo-Linien, Sichtfeld beim Dash), in den Touch-Handlern (Schwelle 28 px, Doppeltipp), in `sfx` (`master`, `musicGain`), CSS-Klasse für `#powerBtn`.
- **Risiken:** Beim Wiederherstellen müssen dieselben Prüfungen greifen wie beim Laden, sonst entsteht ein kaputter Spielstand. Nicht mehr als 7–8 Zeilen, sonst wird es ein Technik-Menü.

### 25. Geführter erster Lauf und Hilfspfeile
- **Im Spiel:** Beim allerersten Start folgt eine feste, langsame Abfolge: eine Barriere (Hinweis „Nach oben wischen"), ein Balken („Nach unten wischen"), ein Bus („Zur Seite wischen"), dann eine Energiekugel, die die Kraft füllt („Doppeltipp oder Kraft-Knopf"). Jeder Schritt wartet auf die richtige Geste, danach beginnt der normale Lauf. Optional: Bodenpfeile vor Hindernissen, in den Einstellungen dauerhaft einschaltbar.
- **Nutzen:** Ersetzt die Textzeile im Menü durch Lernen beim Tun – wertvoll, sobald jemand anderes das iPhone in die Hand bekommt.
- **Aufwand:** mittel. Merker im Speicher, feste Reihen statt `spawnRow` in `newGame`, Tempo-Bremse in `update`, Hinweis-Element im HTML, Auswertung in `move`/`activatePower`; Bodenpfeile als Flächen mit `canvasTex` in `makeObstacle`.
- **Risiken:** Ehrliche Einordnung: Der Auftraggeber ist der einzige Spieler und kennt die Steuerung – für ihn selbst ist der Nutzen gering. „Überspringen" und „Erneut zeigen" sind Pflicht. Missionen und Rekord im Übungsteil nicht werten.

---

## Abhängigkeiten zwischen den Ideen

- 17 (Statistik) zuerst, dann 16 (Erfolge) und 18 (Rekord-Marke) – beide brauchen die neuen Speicherwerte.
- 3 (Haarscharf) vor 11 (Karat).
- 5 (Kistenstapel) wird von 8 (Markt-Viertel) und 9 (Donars Landung) mitbenutzt.
- 1 (Muster/Verschnaufstrecken) vor 2 (Krake) – nach der Begegnung braucht es eine Verschnaufstrecke.
- 24 (Einstellungen) nimmt Schalter aus 21 (Musik-Lautstärke) und 25 (Hilfspfeile) auf.

## Bewusst nicht vorgeschlagen

- Vibration bei Treffern: Safari auf dem iPhone unterstützt die Vibrations-Schnittstelle nach meinem Kenntnisstand nicht (hier nicht nachgeprüft).
- Online-Bestenliste, Freundes-Geist, Cloud-Speicher: brauchen einen Server.
- Zeitlupen-Kamerafahrten, Zoom bei Beinahe-Treffern, Wackeln als Belohnung: verstoßen gegen Regel 4.
- Hoverboard, Wachmann mit Hund als Verfolger und Ähnliches: zu nah am bekannten Vorbild (Regel 2).

---

## Meine Top 8

1. **Idee 20 – Eingabepuffer und Kojoten-Zeit.** Kleinster Aufwand, wirkt in jeder Sekunde jedes Laufs und hat kein Risiko für Bild und Leistung.
2. **Idee 1 – Gebaute Streckenmuster und Verschnaufstrecken.** Größter Gewinn an Abwechslung; behebt, dass nach rund 65 Sekunden nichts Neues mehr kommt.
3. **Idee 3 – Haarscharf-Bonus.** Macht aus jedem vorhandenen Hindernis eine Risiko-Entscheidung, ohne ein einziges neues Objekt auf der Strecke.
4. **Idee 17 – Statistik und Lauf-Auswertung.** Billig, liefert den Anstoß für „noch einen Lauf" und ist das Fundament für Erfolge, Rekord-Marke und Tagesaufgabe.
5. **Idee 24 – Einstellungs-Seite mit „Bewegung reduzieren".** Direkte, dauerhafte Antwort auf die Beschwerde über zu viel Bewegung.
6. **Idee 15 – Tagesaufgabe mit Serie.** Der beste Grund, täglich für einen kurzen Lauf zurückzukommen, und ohne Server machbar.
7. **Idee 9 – Passive Heldeneigenschaften.** Macht die Heldenwahl für den ganzen Lauf bedeutsam, mit wenigen Zeilen an vier bekannten Stellen.
8. **Idee 2 – Begegnung mit Dr. Krake.** Das Schaustück des Spiels, aber groß – erst sinnvoll, wenn Muster und Fairness-Grundlagen stehen.

Außer Konkurrenz: Idee 23 (Countdown nach der Pause) ist so klein, dass sie unabhängig von der Rangliste einfach mitgenommen werden sollte.
