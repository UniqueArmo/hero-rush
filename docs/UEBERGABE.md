# Hero Rush – Übergabe (Stand 15.12.2026, Version 15)

Diese Datei fasst zusammen, wo das Projekt steht, damit ein neuer Chat direkt weiterarbeiten kann.

## Kurzfassung
- Privates Endless-Runner-Spiel für das iPhone des Auftraggebers Armo, nur für ihn selbst. Kein App Store.
- Läuft als Web-App über GitHub Pages: https://uniquearmo.github.io/hero-rush/ (in Safari öffnen, "Zum Home-Bildschirm").
- Repo: `UniqueArmo/hero-rush`, Branch `main`. Jeder Push auf `main` wird automatisch veröffentlicht.
- Ein natives iOS-Projekt (Swift) wurde ausprobiert und verworfen. Es bleibt bei der Web-App.

## Regeln des Auftraggebers
1. Nichts aus dem Internet einbauen (keine fremden Modelle, Texturen, Sounds, Fonts, Bibliotheken). Alles selbst erstellen. Vorher fragen, wenn etwas nicht selbst erstellt ist.
2. Helden an bekannte Superhelden-Typen angelehnt, aber eigene Figuren (keine geschützten Namen, Kostüme, Logos).
3. Ruhiges Bild: kein Kamerawackeln, keine hektischen Dauer-Animationen.
4. Flüssig auf dem iPhone. Sauber und rund statt blockig.
5. Andere Repos des Kontos nie anfassen.
Details: `TEAM-BRIEFING.md`.

## Aufbau
- `index.html`: das ganze Spiel (CSS, HTML, ein Modul-Skript). Three.js r170 liegt lokal als `three.module.min.js`.
- `sw.js`: Offline-Cache. Bei jeder Veröffentlichung die Versionsnummer (`hero-rush-vNN`) erhöhen, sonst sehen iPhones das Update nicht.
- `manifest.json`, Icons: für das Home-Bildschirm-Icon.
- `docs/`: diese Unterlagen. `abnahmetest.py` ist der automatische Durchlauf (Playwright), der vor jedem Einspielen lief.

## Was das Spiel kann
- 4 Helden: Volt (Dash), Bastion (Schild), Weaver (Schwung), Donar (Schockwelle). Showroom mit Podest und Scheinwerfern.
- Hindernisse: Barriere, Balken (Vorwärtsrolle), Bus, Rampe aufs Busdach. Fairer Generator mit garantiert freier Spur.
- Power-ups: Magnet, x2-Münzen, Sprungschuhe, Jetpack. Energiekugeln, Münz-Kombo.
- Drei Stadtviertel mit eigener Lichtstimmung, Lichtspur, Dr. Krake als Verfolger (noch 2D).
- Missionen, Upgrades, Punkte-Multiplikator, Weiterlaufen gegen Münzen.
- Sprungpuffer und Kojoten-Zeit, Countdown nach der Pause, Tutorial beim ersten Lauf.
- Grafik-Qualität Auto/Hoch/Mittel/Niedrig, Ton an/aus, Sound komplett synthetisch.

## Offen
- Backlog: Aufträge 2–6 in `BACKLOG.md` (Haarscharf-Bonus, Streckenmuster mit Verschnaufstrecken, Kistenstapel, passive Heldeneigenschaften, Statistik). Auftrag 1 ist umgesetzt.
- Tester: Von den 21 Funden in `TESTBERICHT.md` sind 19 behoben (F1–F11, F13–F18, F20, F21). Offen: F12 (Querformat abgeschnitten), F19 (Auto-Grafik schaltet nicht von selbst wieder hoch). Der Bericht selbst zeigt den Stand vor den letzten Korrekturen.
- Grafik: Barriere, Balken, Rampe, Münzen, Gebäude und Dr. Krake sind noch auf dem alten Stand. Helden ohne gemalte Details und ohne bewegte Umhänge.
- Nie auf einem echten iPhone automatisch getestet: Touch-Gesten, Bildrate, Darstellung an Notch und Rand prüft der Auftraggeber selbst.

## Arbeitsweise mit Agenten (hat sich bewährt)
- Feste Rollen: Ideen, Prüfer, Umsetzer (Spiellogik), Grafik, UI, Tester. Jeder Code-Agent arbeitet auf einem eigenen Branch in einem eigenen Git-Worktree und bleibt in seinem Bereich der Datei.
- Der Koordinator führt zusammen, lässt `abnahmetest.py` laufen, sieht sich die Bilder an und veröffentlicht erst dann.
