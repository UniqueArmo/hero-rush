# Hero Rush – Team-Briefing (für alle Agenten)

## Projekt
"Hero Rush" ist ein privates Endless-Runner-Spiel (Stil: 3 Spuren, wischen zum Ausweichen) für das iPhone des Auftraggebers Armo.
Es läuft als Web-App (GitHub Pages, "Zum Home-Bildschirm"), Hochformat, Touch-Steuerung. Sprache der Oberfläche: Deutsch.

- Alles steckt in EINER Datei: `index.html` (CSS im `<style>`, HTML, ein `<script type="module">` mit einer IIFE).
- 3D-Grafik mit Three.js r170 (`three.module.min.js` liegt lokal im Repo, wird per `import * as THREE from './three.module.min.js'` geladen).
- `sw.js` = Service Worker für Offline-Betrieb. NICHT anfassen (der Koordinator erhöht die Version beim Zusammenführen).

## Stand heute (Version 17, main = 6bcaea6)
Neu seit gestern: neue runde Helden-Modelle mit Gelenken, runder Bus, komplett neue Oberfläche (Design-System, SVG-Icons, Tutorial, Countdown nach Pause), Sprungpuffer/Kojoten-Zeit, Haarscharf-Bonus, Streckenmuster (`PAT_LEN`, `startPattern`, `spawnRow`: Slalom, Dachlauf, Rolle–Sprung–Rolle, Verschnaufstrecke bei Viertelwechsel), passive Heldeneigenschaften (`HEROES[].passive`), Statistik-Daten (`stats`, `bookStats`, Key `herorush_stats`).
Unterlagen im Repo: `docs/UEBERGABE.md`, `docs/BACKLOG.md`, `docs/IDEEN.md`, `docs/TESTBERICHT.md`, `docs/abnahmetest.py`.

## Was es schon gibt
- 4 eigene Helden: Volt (Speedster, Dash), Bastion (Tech-Anzug, Schild), Weaver (Wandkletterer, Schwung), Donar (Donnergott, Schockwelle). Aus Three.js-Grundformen gebaut (`buildHero`, `poseHero`).
- Hindernisse: Barriere (springen), Balken (Vorwärtsrolle), Bus (ausweichen), Rampe aufs Busdach. Fairer Generator (`spawnRow`).
- Power-ups: Magnet, x2-Münzen, Sprungschuhe, Jetpack. Energiekugeln laden die Superkraft.
- Münz-Kombo, Stadtviertel mit wechselnder Lichtstimmung (`THEMES`), Lichtspur, Dr. Krake (Verfolger, 2D-Overlay `drawVillain`).
- Menü mit Helden-Chip, Helden-Showroom (Podest + Scheinwerfer), Missionen, Upgrades, Punkte-Multiplikator, Weiterlaufen gegen Münzen, Grafik-Qualität (Auto/Hoch/Mittel/Niedrig, `gfxLevel()`, `applyGfx()`).
- Sound komplett synthetisch (`sfx`, WebAudio), Speicherstand in localStorage (Keys `herorush_*`, Zugriff nur über `store.get/set`).

## Harte Regeln (vom Auftraggeber)
1. NICHTS aus dem Internet einbauen: keine fremden Modelle, Texturen, Bilder, Sounds, Fonts, Bibliotheken, Code-Schnipsel. Alles wird selbst erstellt (Three.js-Geometrien, Canvas-Texturen, CSS, WebAudio). Keine Downloads, keine neuen Abhängigkeiten.
2. Keine geschützten Figuren/Marken (kein Marvel/DC, kein "Subway Surfers"-Material). Die Helden bleiben eigene Figuren.
3. Keine Emojis in der Oberfläche. Deutsche Texte, kurz und klar.
4. Ruhiges Bild: kein Kamerawackeln/Zoomen über das Bestehende hinaus, keine hektischen Dauer-Animationen. Der Auftraggeber hat sich über "zu viel Bewegung" und Ruckeln beschwert.
5. Performance zählt: Zielgerät iPhone, 60 Bilder/s. Keine Allokationen pro Frame in heißen Schleifen, Geometrien/Materialien wiederverwenden (Modul-Konstanten), Dreieckszahl maßvoll, teure Dinge an `gfxLevel()` koppeln (0 = niedrig, 1 = mittel, 2 = hoch).
6. Bestehende Funktionen nicht kaputt machen. Speicherstand-Kompatibilität wahren.

## Arbeitsweise
- Jeder Code-Agent arbeitet NUR in seinem eigenen Git-Worktree auf seinem eigenen Branch (steht in deinem Auftrag). Niemals in `/home/claude/gh-hero-rush` schreiben, niemals `git push`, niemals andere Branches verändern.
- Bleib in deinem Zuständigkeitsbereich (steht in deinem Auftrag), damit sich die Änderungen der Agenten in der einen Datei nicht überschneiden. Wenn du etwas außerhalb deines Bereichs brauchst: so klein wie möglich halten und im Bericht ausdrücklich nennen.
- Kleine, thematisch saubere Commits mit deutscher Commit-Nachricht (`git add -A && git commit -m "..."`). Vor dem Abschlussbericht: `git rebase main` (Konflikte sauber lösen) und danach nochmal testen.
- Arbeite in ETAPPEN. Nach jeder abgeschlossenen, getesteten Etappe committen. Der Koordinator spielt fertige Etappen laufend ein (main bewegt sich also während deiner Arbeit) – vor jeder neuen Etappe `git rebase main`.
- Dein Arbeitsumfang: alle Etappen deines Auftrags, mindestens aber ca. 45 Minuten konzentrierte Arbeit. Melde dich dann mit dem Abschlussbericht; der Koordinator gibt dir danach ggf. die nächste Runde.
- Wenn die Datei /home/claude/team/STOP existiert: sofort sauberen Stand herstellen (Halbfertiges verwerfen), berichten, aufhören.
- Nichts als "fertig" melden, was du nicht selbst getestet hast. Sag klar, was getestet ist und was nicht.

## Testen
Python-Playwright ist installiert. Chromium braucht Software-WebGL:
```python
b = await p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
pg = await b.new_page(viewport={'width':390,'height':844})   # iPhone-Hochformat
pg.on('pageerror', lambda e: errs.append(str(e)))
```
- Immer über einen lokalen Server laden (`python3 -m http.server <dein Port>` im Worktree), nicht über file://. Server danach beenden (nur deinen eigenen Prozess, per PID).
- Screenshots machen und mit dem Read-Werkzeug WIRKLICH ansehen (Menü, Showroom, Lauf, Sprung, Rolle, Game Over …). Keine Fehler in der Konsole.
- Für gezielte Zustände eine Testkopie erzeugen (z. B. `_test.html`, NICHT committen), die vor der Zeile `// ---------- Loop ----------` einen Hook einfügt:
  `window.__qa = { get game(){return game}, get state(){return state}, set state(v){state=v}, move, activatePower, update, startGame, die };`
  Damit lassen sich Zustände setzen (`game.energy = 100`, `game.pu.jet = 6`, Hindernisse in `game.obs` einfügen) und `update(1/120)` deterministisch aufrufen.
- Die Testumgebung rendert langsam (Software-GL). Das Spiel schaltet dann die Grafik automatisch herunter ("Auto"). Für Grafik-Screenshots vorher `localStorage.setItem('herorush_gfx', '"2"')` und `localStorage.setItem('herorush_tut', '4')` (Tutorial aus) setzen (per `add_init_script`).
- Fertiger Abnahmetest zum Mitbenutzen: `python3 /home/claude/integ.py <worktree-pfad> <dein-port> <name>` (Menü, Showroom, Missionen, Upgrades, Lauf, Rolle, HUD, Pause, Game Over, 40-s-Simulation; Ergebnisbild /home/claude/integ_<name>.png). Vor jedem Commit laufen lassen.

## Abschlussbericht (deine letzte Nachricht geht an den Koordinator)
Kurz und konkret, auf Deutsch:
1. Was wurde geändert (Stichpunkte, mit Commit-Hashes).
2. Was wurde wie getestet, was nicht.
3. Bekannte Schwächen / offene Punkte.
4. Vorschläge für den nächsten Schritt in deinem Bereich.
