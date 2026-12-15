# Hero Rush – QA-Report

Laufend gepflegt. Getestet wird immer eine frische Kopie in `/home/claude/qa/build` (Original-Repo wird nicht angefasst, nichts committet).
Werkzeuge: `/home/claude/qa/prep.sh` (Kopie + Test-Hook `_qa.html`), `/home/claude/qa/harness.py`, Tests in `/home/claude/qa/tests/`, Screenshots in `/home/claude/qa/shots/`.
Zeilennummern beziehen sich auf den jeweils genannten Stand von `index.html`.

**Letzter geprüfter Stand: Commit 563600f (index.html md5 2a5f77bf…, sw.js v-Stand 16a821a1…), Abschluss 23:21 Uhr (Europe/Berlin).**

## Runden-Protokoll

| Runde | Stand | Schwerpunkt | Ergebnis |
|---|---|---|---|
| 1 | db18da1 | Code-Review komplett, Physik, Rampen, Kräfte, Shop, Speicher, Generator (5×20.000 Reihen), Bot-Läufe (8×20 km) | F1–F11 |
| 1b | db18da1 | GPU-Speicher über 60 Läufe, Viewports 320×568–932×430, Resize, Touch, Service Worker offline | F12, F13; F10 reproduziert |
| 2 | 77c34d9 | Regression F1–F13, Showroom, Kombo, Stadtviertel, Teilschritte, Kontextverlust, 240 Monkey-Läufe mit Invarianten, Generator 3×20.000 Reihen, Bots 26 Läufe | F1, F2 (über `loop()`), F3–F11 behoben; F13 verschärft; neu F14, F15 |
| 3 | 563600f | Regression F1–F11, Weiterlaufen (revive), Missionen, Upgrades, Grafik-Einstellung, kaputte Werte für die neuen Speicher-Keys, Layout der neuen Bildschirme | alle Regressionen bestanden; neu F16–F19 |

## Übersicht – OFFENE Funde (Stand 563600f), nach Schweregrad

| Nr | Schwere | Titel |
|---|---|---|
| F13 | mittel | GPU-Speicherleck: pro Gebäude mit Dachtank und pro Heldenwechsel neue Geometrien, nie freigegeben |
| F17 | klein | Neue Speicher-Keys: `herorush_gfx` und `herorush_missions` nicht ausreichend geprüft |
| F16 | klein | Erledigte Missionen werden bei „NOCHMAL“ nicht ersetzt (nur beim Besuch des Menüs) |
| F18 | klein | Upgrade-Kauf: Doppeltipp kauft zwei Stufen |
| F14 | klein | WebGL-Kontextverlust: Spiel läuft „blind“ weiter statt zu pausieren |
| F15 | klein | Ein einziger Laufzeitfehler in `update()`/`render()` stoppt die Spielschleife dauerhaft |
| F12 | klein | Querformat: Menü/Showroom abgeschnitten, Grafik-Knopf im Menü nicht erreichbar |
| F19 | klein (Beobachtung) | Auto-Grafik stuft dauerhaft herunter und nie wieder hoch |
| F20 | klein | Stolper-Schonfrist zerschlägt Hindernisse (auch Busse) – als Trick nutzbar |
| F21 | klein (nur Desktop/Maus) | Maustaste außerhalb des Canvas loslassen → nächste Mausbewegung wechselt die Spur |

## Übersicht – BEHOBEN in neuer Version (per Regressionstest bestätigt in 563600f)

| Nr | Titel | Nachweis |
|---|---|---|
| F1 | Sprung auf/vor der Rampe tödlich | `r4.py reg_ramp_jump`: Tempo 20 und 44 überlebt |
| F2 | Durchtunneln bei niedriger Bildrate | Teilschritte in `loop()`; 25/25 Balken-Treffer bei 20 fps, Dash-Münzen 80/80 |
| F3 | Schwung/Dash ohne Schonfrist | Bus 6–14 Einheiten hinter Schwung-Ende: kein Tod; Dash-Ende 0,7 s Schutz |
| F4 | „MENÜ“ verwirft Münzen/Rekord | `bankRun()` im Quit-Handler, Bank und Rekord gebucht |
| F5 | Schild + Randstolpern | `power = 0`, 0,6 s Schutz |
| F6 | kaputte alte localStorage-Werte | 17 Fälle ohne Fehler (bank/best/owned/selected/muted) |
| F7 | Staub in der Pause | Bedingung `state === 'play'` |
| F8 | Seitlicher Wechsel knapp über Dachkante | 0 Tode in 20 Versuchen |
| F9 | Enter löst fokussierten Button aus | globales `blur()` nach Klick |
| F10 | Service Worker cached Fehlerantworten | `res.ok` + Same-Origin-Prüfung in `sw.js` |
| F11 | `die()` Doppelaufruf | `if (g.dead) return;` + `g.banked` |

---

## F13 – GPU-Speicherleck: Geometrien werden laufend neu erzeugt und nie freigegeben  (mittel)

**Nachstellen / Messung:** `renderer.info.memory.geometries` beobachten.
- Im Lauf (Stand 563600f, `tests/r4_layout.py`): Start 107 → nach 2000 m 231. Im Stand 77c34d9 über 6000 m: 107 → 169 → 239 → 289 → 356 → 416 → 457, also ~60 neue Geometrien je 1000 m (bei Tempo 44 ≈ 2,6 pro Sekunde), unbegrenzt wachsend bis zum Neuladen der Seite.
- Im Showroom (Stand 77c34d9, `tests/r3_ctx.py`): 121 → 461 nach 40 Heldenwechseln → 801 nach 80 (≈ 8,5 je Wechsel). `buildHero` ist in 563600f weiterhin ohne Cache (per Code geprüft, dort nicht neu gemessen).
**Erwartet:** konstante Zahl (alle anderen Objekte nutzen bereits geteilte Geometrien wie `G_BOX`, `G_COIN`).
**Ursache/Code:**
1. `makeBuilding()` Zeile ~1076: `if (b.vis.tank) g.add(mesh(new THREE.CylinderGeometry(0.7, 0.7, 1.3, 12), tankMat, …))` – pro Gebäude mit Tank (35 %) eine neue Geometrie; `dyn.remove(c)` in `render()` gibt nichts frei.
2. `buildHero()` erzeugt bei jedem Aufruf neue Cone/Sphere/Torus/Cylinder/Shape-Geometrien und Materialien; aufgerufen bei jedem `showStep()` (`setShowHero`), bei Heldenwechsel in `render()` und 4× in `makePortraits()`; alte Modelle werden nur mit `remove()` entfernt.
**Fix-Vorschlag:**
```js
const G_TANK = new THREE.CylinderGeometry(0.7, 0.7, 1.3, 12);           // einmal, oben bei den anderen G_*
if (b.vis.tank) g.add(mesh(G_TANK, tankMat, …));
const heroCache = {};                                                     // je Zweck ein Modell pro Held
const getHero = (h, slot) => heroCache[slot + h.id] || (heroCache[slot + h.id] = buildHero(h));
// render(): heroModel = getHero(v.hero, 'run');   setShowHero(): showHero = getHero(h, 'show');
```
(Im Showroom vor dem Wiederverwenden `slideK = 0`, Rotation/Position neu setzen.)

---

## F17 – Neue Speicher-Keys nicht ausreichend geprüft  (klein, nur bei kaputtem/manipuliertem Speicher)

Getestet wurden 20 Fälle für `herorush_missions`, `herorush_mdone`, `herorush_upg`, `herorush_gfx`, `herorush_gfxAuto` (`tests/r4.py` → `storage_new`). In Ordnung: `null`, Strings, Objekte statt Arrays, Müll-Einträge, `mdone` = Text/negativ/1e12 (Multiplikator bleibt ≤ ×10), `upg` = null/Array/String/Müll (Stufen auf 0–5 begrenzt), `gfxAuto` = Text/9/null, `gfx` = „ultra“/null/Zahl.
Auffällig:
1. **`herorush_gfx` = `"constructor"`** (ebenso `"toString"`, `"valueOf"`, `"__proto__"`): Prüfung `gfxMode in GFX_LABEL` (Zeile ~269) greift auch auf geerbte Objekt-Eigenschaften. Ergebnis gemessen: `gfxLevel()` = NaN, `renderer.getPixelRatio()` = NaN, Knopf zeigt „Grafik: function Object() { [native code] }“.
   Fix: `if (!Object.hasOwn(GFX_LABEL, gfxMode)) gfxMode = 'auto';`
2. **Missionen** (Filter Zeile ~227 prüft nur Typ und „endliche Zahl“):
   - `progress >= target` bei `done:false` (oder `target <= 0`) → Mission kann nie abgeschlossen werden (`np === m.progress` → `continue`), blockiert den Platz dauerhaft (gemessen: bleibt nach Lauf + Menü unverändert stehen).
   - `reward` beliebig: 99.999.999 wird ausgezahlt; negatives `reward` (−500) macht den Kontostand negativ.
   - Doppelte Typen (3× „coins“) werden übernommen; `target` muss kein Wert aus `MISSION_POOL` sein.
   Fix:
   ```js
   const seen = new Set();
   missions = missions.filter(m => { const q = m && MISSION_POOL.find(q => q.type === m.type); if (!q || seen.has(m.type)) return false;
     const tier = q.targets.indexOf(m.target); if (tier < 0) return false;
     if (!Number.isFinite(m.progress) || m.progress < 0 || m.progress >= m.target) return false;
     m.reward = [80, 150, 250][tier]; m.done = false; seen.add(m.type); return true; }).slice(0, 3);
   ```

---

## F16 – Erledigte Missionen werden bei „NOCHMAL“ nicht ersetzt  (klein)

**Nachstellen:** Mission im Lauf abschließen, sterben, „NOCHMAL“ (oder „WEITERLAUFEN“) wählen. `refreshMissions()` läuft nur in `buildCards()` (Menü). Gemessen (`r4.py` → `missions.afterAgain`): nach `startGame()` steht die erledigte Mission weiter mit `done:true` in der Liste; es sind nur noch 2 (später 1, 0) Missionen aktiv, bis man einmal ins Menü geht.
**Erwartet:** Beim Start eines neuen Laufs sind wieder 3 Missionen aktiv.
**Fix-Vorschlag:** in `startGame()` (Zeile ~1758) vor `newGame()` `refreshMissions();` aufrufen.

---

## F18 – Upgrade-Kauf: Doppeltipp kauft zwei Stufen  (klein)

**Nachstellen:** Bank 500, UPGRADES öffnen, Kaufknopf doppelt antippen → Stufe 2 gekauft, 450 Münzen weg (150 + 300), Bank 50 (`r4.py` → `ui.after_dbl`). Nach dem ersten Kauf wird das Panel neu gezeichnet, der neue (teurere) Knopf liegt an derselben Stelle. Beim Helden-Freischalten passiert das nicht, weil der Knopf dort zu „AUSGEWÄHLT“ wird.
**Fix-Vorschlag:** nach einem Kauf ~400 ms sperren: `if (performance.now() - lastBuy < 400) return; lastBuy = performance.now();` im `panelBody`-Click-Handler (Zeile ~1703).

---

## F14 – WebGL-Kontextverlust: Spiel läuft blind weiter  (klein)

**Nachstellen (Stand 77c34d9, `tests/r3_ctx.py`):** im Lauf `renderer.forceContextLoss()` → Bild schwarz, `game.dist` läuft weiter (10 → 28 → 47 m), der Held stirbt unsichtbar. Nach `forceContextRestore()` wird wieder korrekt gezeichnet (Three.js stellt alles her). In 563600f gibt es weiterhin keinen `webglcontextlost`-Handler (per Code geprüft). Auf dem iPhone verliert Safari den Kontext z. B. bei Speicherdruck oder nach längerem Hintergrund.
**Fix-Vorschlag:** `glCanvas.addEventListener('webglcontextlost', e => { e.preventDefault(); if (state === 'play') togglePause(); });`

---

## F15 – Ein Laufzeitfehler stoppt die Spielschleife dauerhaft  (klein, Härtung)

**Nachstellen (Stand 77c34d9, künstlich):** ein ungültiges Objekt in `game.items` → `update()` wirft → `requestAnimationFrame(loop)` am Ende von `loop()` wird nie erreicht → Bild friert ein, nur Neuladen hilft (`game.t` bleibt stehen). `loop()` ist in 563600f gleich aufgebaut. Es ist aktuell kein natürlicher Auslöser bekannt.
**Fix-Vorschlag:** `requestAnimationFrame(loop)` als erste Zeile von `loop()` aufrufen oder den Rumpf in `try { … } catch (e) { console.error(e); }` setzen.

---

## F12 – Querformat: Menü/Showroom abgeschnitten  (klein)

Hochformat 320×568 bis 430×932: Menü, Missions-/Upgrade-Panel, Showroom und Game-Over (inkl. WEITERLAUFEN) vollständig bedienbar (`tests/r4_layout.py`, `shots/r4_*`).
Querformat (844×390, 568×320; im Safari-Tab möglich, die installierte App ist auf Hochformat gesperrt): Logo ragt oben heraus, Hilfetext unten; der Grafik-Knopf im Menü liegt bei y = 420 von 390 und ist nicht erreichbar; im Showroom überlagert der Text den Helden und der Hinweis „Dir fehlen noch …“ liegt außerhalb (`shots/r3_menu_568x320.png`, `shots/r3_show_568x320.png`).
**Fix-Vorschlag:** `.screen { overflow-y:auto; }` plus `@media (orientation:landscape) and (max-height:480px)` mit kleinerem Logo/ausgeblendetem Hilfetext – oder ein „Bitte Gerät drehen“-Hinweis.

---

## F19 – Auto-Grafik stuft dauerhaft herunter  (klein, Beobachtung aus dem Code)

`loop()` Zeile ~1783: Nach zusammen 2 s mit Frames > 37 ms wird `gfxAuto` um eine Stufe gesenkt und gespeichert; es gibt keinen Weg zurück nach oben außer den Grafik-Knopf einmal durchzuschalten. Ein einmaliger Hänger (z. B. Shader-Kompilierung beim ersten Lauf, Hintergrund-Aktivität) verschlechtert die Grafik damit für immer. Nicht auf einem echten Gerät gemessen – daher als Vermutung gekennzeichnet.
**Fix-Vorschlag:** die ersten ~3 s eines Laufs nicht mitzählen und `gfxAuto` beim Start der App (nicht pro Lauf) wieder auf 2 setzen oder nach 30 s stabilen 55+ fps eine Stufe hochgehen.

---

## Geprüft und in Ordnung (Runde 3, Stand 563600f)

- **Weiterlaufen:** Münzen werden nie doppelt gebucht (1000 → +40 = 1040 → Revive −150 = 890 → +10 neue Münzen = 900 → Revive −300 = 600 → +5 = 605); Revive vor dem Game-Over-Bildschirm, Doppelklick und zu wenig Münzen werden abgewiesen; Kosten verdoppeln sich (150/300/600); nach Revive: Boden, 2,5 s Schutz, Hindernisse bis 45 voraus entfernt, 5 s danach kein Sofort-Tod; Knopf wird nur bei genug Münzen gezeigt.
- **Missionen:** Fortschritt zählt korrekt, Belohnung genau einmal (+80 je Mission, sofort gespeichert), `mdone` und Multiplikator stimmen (Multiplikator gilt ab dem nächsten Lauf), erledigte Missionen werden im Menü ersetzt, Abrechnung beim Tod zusätzlich korrekt (240 + Münzen).
- **Upgrades:** gesperrt bei zu wenig Münzen, Preisstaffel 150/300/…, Speicherung, Stufen auf 5 begrenzt.
- **Grafik-Knopf:** Reihenfolge Auto → Hoch → Mittel → Niedrig → Auto, wird gespeichert.
- Regression Runde 1/2 (Rampen, Schonfrist, Schild, Dachkante, Tunneln über `loop()`), keine Konsolenfehler.
- 100 weitere Monkey-Läufe (Seeds 1001–1100, je 25 s, inkl. Missionen/Upgrades-Code im Pfad) ohne Invarianten-Verstoß.

## Geprüft und in Ordnung (Runde 2, Stand 77c34d9)

- 240 Monkey-Läufe (zufällige Eingaben, Kräfte, Power-ups; je 30 s Spielzeit, 4 Helden) mit Invarianten (keine NaN, Spur 0–2, Energie 0–100, Arrays begrenzt, Punkte fallen nie, Held nie lebend im Bus, Bank = Münzen, keine Eingabe nach Tod): keine echten Verstöße (einzige Meldungen: Held hängt im Dash einen Teilschritt hinter der Rampenfläche – rein optisch).
- Generator 3 × 20.000 Reihen (Tempo 20/30/44): immer eine durchgehend freie Spur, Abstand ≥ 0,8 s, kein Item im Hindernis. Bots: 6 × 15 km ohne Kraft, 4 Helden × 5 × 10 km mit Kraft – kein einziger Tod.
- Showroom: Kauf/Auswahl/Tastatur/Wischen, 30× schnelles Durchklicken, Zurück; Kombo-Bonus (35 Münzen → +300); Zonen-Toast; localStorage komplett gesperrt (Privatmodus) → Spiel läuft.
- Kontext-Wiederherstellung zeichnet korrekt (`shots/r3_ctx_restored.png`).

## F20 – Stolper-Schonfrist zerschlägt Hindernisse  (klein)

**Nachstellen (563600f, `tests/r4_monkey.py` → `stumble_smash`):** am Rand anstoßen (Stolpern, 0,6 s `invuln`) und direkt danach in einen Bus laufen → der Bus wird zerschlagen, der Held überlebt (`dead:false`, Bus weg). Ursache: `if (g.invuln > 0 || swinging || dashing) { smash(o); continue; }` (Kollision in `update()`) unterscheidet nicht, woher die Unverwundbarkeit kommt. Damit lässt sich alle 4 s ein beliebiges Hindernis „wegstolpern“.
**Fix-Vorschlag:** eigenes Feld für „darf zerschlagen“ (`g.smashT`, gesetzt bei Dash/Schwung-Ende, Jetpack-Ende, Schildbruch, Revive); die Stolper-Schonfrist schützt dann nur vor einem zweiten Stolpern, nicht vor Hindernissen – oder bewusst so lassen.

---

## F21 – Maus: Loslassen außerhalb des Canvas  (klein, nur Desktop-Test)

**Nachstellen (563600f):** Maustaste auf dem Spielfeld drücken, auf den Kraft-Knopf ziehen, dort loslassen; danach die Maus ohne Taste > 30 px bewegen → Spurwechsel (gemessen: Spur 1 → 0). `mouseup` wird nur auf dem Canvas abgefangen (Zeile ~435), `mouse` bleibt gesetzt.
**Fix-Vorschlag:** `window.addEventListener('mouseup', () => { mouse = null; });` und in `mousemove` zusätzlich `if (!(e.buttons & 1)) { mouse = null; return; }`.

---

## Nicht prüfbar in dieser Umgebung

- Echte iPhone-Eigenheiten (Safe-Area, Audio nach Unterbrechung, 120-Hz-Displays, tatsächliche Bildrate) sind im Headless-Chromium nicht prüfbar.

---

# Archiv: Detailbeschreibungen der ersten Runden

## F1 – [BEHOBEN in neuer Version]  Sprung auf/vor der Rampe endet tödlich im Bus  (kritisch)

**Nachstellen:** Auf eine Rampe zulaufen und beim Erreichen des Rampenfußes (oder irgendwo auf der Schräge) nach oben wischen.
Automatisiert: `tests/r1_physics.py` → `ramp_jump_*` (Tempo 20, 30, 44 und mit Sprungschuhen): in allen 4 Fällen tot („Volle Kanne gegen den Bus!“). Ohne Sprung läuft der Held korrekt aufs Dach (y = 3.1).

**Erwartet:** Ein Sprung auf der Rampe darf nie schlechter sein als einfach weiterlaufen; der Held landet auf Rampe/Dach.
**Tatsächlich:** Der Held ist nach dem Absprung „in der Luft“. Die Rampe steigt (3,1 Höhe auf 3 Einheiten Strecke × Tempo 20–44 = 21–45 Einheiten/s) viel schneller als der Sprung (11,5 bzw. 15,5). Der Held steckt damit unterhalb der Rampenfläche; gelandet wird nur bei `p.vy <= 0`. Beim Bus angekommen ist `p.y` (0,8–2,4) < `o.h - 0.3` → Tod.

**Code:** `update()`, Zeile ~451–456: `if (p.y <= floor && p.vy <= 0) { … }`; Rampenboden Zeile ~448.

**Fix-Vorschlag:** Rampen als festen Boden behandeln, auch im Aufstieg:
```js
if (!p.onGround) {
  p.vy -= G * dt; p.y += p.vy * dt;
  if (p.y < rampFloor) p.y = rampFloor;              // nie unter die Rampenfläche (rampFloor = nur der Rampen-Anteil von floor)
  if (p.y <= floor && p.vy <= 0) { …landen… }
}
```
(dazu `rampFloor` in der Schleife getrennt von `floor` mitführen). Alternativ: auf der Rampe (`rampFloor > 0`) `move('up')` als normalen Sprung mit Start bei `p.y = floor` zulassen und während des Rampenkontakts `p.y = Math.max(p.y, floor)` erzwingen.

---

## F2 – [BEHOBEN in neuer Version]  Hindernisse und Münzen werden bei niedriger Bildrate „durchtunnelt“  (mittel)

**Nachstellen:** Tempo 44 (ab ca. 2000 m), Gerät läuft mit ≤ 30 fps (ältere iPhones, Stromsparmodus halbiert auf 30 fps!). Einfach geradeaus in Balken/Barrieren laufen.
Automatisiert (`tests/r1_physics.py` → `tunnel`, je 200 Versuche mit leicht versetzter Startposition, Held macht nichts):

| Hindernis | 60 fps | 30 fps | 25 fps | 20 fps |
|---|---|---|---|---|
| Balken | 200/200 Treffer | 185/200 | 152/200 | 118/200 |
| Barriere | – | 194/200 | – | 127/200 |

Münzen: bei 20 fps werden nur 82 von 100 Münzen einer Reihe eingesammelt; im Dash bei 30 fps nur 57 von 80.

**Erwartet:** Kollision unabhängig von der Bildrate.
**Tatsächlich:** Pro Frame bewegt sich die Welt um `v*dt` (bei 44 und 30 fps = 1,47; im Dash 2,5; bei dt-Deckel 0,05 = 2,2 bzw. 3,7). Das Trefferfenster ist nur 1,3 (Balken) / 1,4 (Barriere) / 1,8 (Münzen) lang → Objekte werden übersprungen. Das Spiel ist damit auf langsamen Geräten leichter, aber unberechenbar (mal Treffer, mal nicht), und Münzen fehlen.

**Code:** `update()`, Kollision Zeile ~478 (`o.z > 0.45 || o.z + o.len < -0.45`), Items Zeile ~507; `loop()` Zeile ~1280 (ein einziger `update(dt)` pro Frame).

**Fix-Vorschlag:** Feste Teilschritte in `loop()`:
```js
let left = dt; while (left > 0 && state === 'play' && game && !game.dead) { const s = Math.min(left, 1/120); update(s); left -= s; }
```
(1/120 s → max. 0,62 Einheiten pro Schritt im Dash). Alternativ „swept“-Test: überstrichenen Bereich `[o.z, o.z + d]` gegen das Fenster prüfen.

---

## F3 – [BEHOBEN in neuer Version]  Schwung (Weaver) und Dash (Volt) enden ohne Schonfrist  (mittel)

**Nachstellen:** Weaver, Schwung auslösen, 4 s warten. Steht 8–10 Einheiten hinter dem Punkt, an dem die Kraft endet, ein Bus/Balken (bzw. 10 Einheiten: Barriere), fällt der Held aus 4,4 Höhe genau hinein und stirbt – er ist in der Luft und kann weder springen noch (rechtzeitig) ducken.
Automatisiert: `tests/r1_ui.py` → `swing_end_*`: Bus/Balken bei 8 und 10 Einheiten = tot, Barriere bei 10 = tot. Im Bot-Dauerlauf (`bot_power_weaver`, Seed 202) ist genau das nach 9128 m passiert (Tod an einer Barriere direkt nach Schwung-Ende, obwohl der Bot sonst 12 km fehlerfrei läuft).
Dash: endet am Boden; steht das nächste Hindernis < Reaktionsweg entfernt, ist es nicht mehr zu vermeiden (während des Dashs rauscht die Welt mit 1,7× heran, der Abstand der Reihen ist aber für Normaltempo berechnet).

**Erwartet:** Wie beim Jetpack (dort gibt es 1,2 s Unverwundbarkeit „sichere Landung“, Zeile ~432) soll das Ende einer Kraft fair sein.
**Tatsächlich:** Kein Schutz nach Schwung/Dash.

**Code:** `update()` Timer-Block Zeile ~425; Jetpack-Sonderfall Zeile ~430–432.

**Fix-Vorschlag:** analog zum Jetpack:
```js
const hadPower = g.power > 0;
g.power = Math.max(0, g.power - dt);
if (hadPower && g.power <= 0 && (h.power === 'swing' || h.power === 'dash')) g.invuln = Math.max(g.invuln, h.power === 'swing' ? 1.2 : 0.6);
```

---

## F4 – [BEHOBEN in neuer Version]  „MENÜ“ aus der Pause verwirft Münzen und Rekord  (mittel)

**Nachstellen:** Lauf starten, Münzen sammeln, Pause → MENÜ. Kontostand im Menü ist unverändert (Test `r1_ui.py` → `quit`: 50 Münzen im Lauf, Bank bleibt 514). Auch ein neuer Rekord wird nicht gespeichert.
**Erwartet:** Gesammelte Münzen werden gutgeschrieben (wie bei Game Over), Rekord wird geprüft – oder es gibt eine Warnung „Lauf abbrechen? Münzen gehen verloren“.
**Code:** `$('quitBtn').onclick` Zeile ~1270 (setzt nur `game = null`).
**Fix-Vorschlag:** gemeinsame Funktion `bankRun()` (Bank + Rekord speichern), in `die()` und im `quitBtn`-Handler aufrufen.

---

## F5 – [BEHOBEN in neuer Version]  Schild: Randstolpern verbraucht den Schild, Kraft-Timer läuft weiter  (klein)

**Nachstellen:** Bastion, Schild aktivieren, auf der linken Spur nach links wischen (oder seitlich gegen einen Bus). Toast „Schild!“, Schild ist weg (`shield = 0`), aber `game.power` bleibt 8 s (Test `shield_edge`: power 7,95, shield 0). In dieser Zeit zeigt der Kraft-Button weiter den Countdown, Münzen laden keine Energie (`if (g.power <= 0)`), obwohl kein Schild mehr da ist. Beim Treffer durch ein Hindernis wird dagegen korrekt `g.power = 0` gesetzt (Zeile ~485).
**Code:** `bump()` Zeile ~340.
**Fix-Vorschlag:** `if (game.shield > 0) { game.shield = 0; game.power = 0; game.invuln = 0.6; toast('Schild gebrochen!', …); return; }` – oder Randstolpern den Schild gar nicht verbrauchen lassen.

---

## F6 – [BEHOBEN in neuer Version]  Kaputte localStorage-Werte legen das Spiel lahm  (klein)

`store.get` fängt nur ungültiges JSON ab, prüft aber keine Typen. Reproduziert (`r1_ui.py` → `storage`):

| Wert | Wirkung |
|---|---|
| `herorush_owned` = `null`, `5`, `{}` | Skript bricht beim Laden ab (`owned.includes is not a function`) → leeres Menü, nichts klickbar |
| `herorush_bank` = `null` oder `herorush_best` = `null` | `buildCards()` wirft (`toLocaleString` von null) → keine Heldenkarten |
| `herorush_bank` = `"100"` (String) | Münzen werden angehängt statt addiert: 100 + 5 = „1005“ |
| `herorush_bank` = negativ / `1e999` | wird übernommen; `Infinity` wird als `null` zurückgeschrieben → nächster Start: siehe oben |
| `herorush_selected` = unbekannte ID, die auch in `owned` steht | `hero` ist `undefined` → Absturz beim Start (`reading 'color'`) |
| `herorush_muted` = `"no"` | zählt als stumm |

**Code:** Zeile ~131–139.
**Fix-Vorschlag:**
```js
const num = (k) => { const v = Number(store.get(k, 0)); return Number.isFinite(v) && v >= 0 ? Math.floor(v) : 0; };
let bank = num('bank'), best = num('best');
let owned = store.get('owned', ['volt']); if (!Array.isArray(owned)) owned = ['volt'];
owned = owned.filter(id => HEROES.some(h => h.id === id)); if (!owned.includes('volt')) owned.unshift('volt');
let selected = store.get('selected', 'volt'); if (!owned.includes(selected)) selected = 'volt';
let muted = store.get('muted', false) === true;
```

---

## F7 – [BEHOBEN in neuer Version]  Staub-Partikel sammeln sich in der Pause an  (klein)

**Nachstellen:** Im Lauf (Held am Boden) pausieren und warten. `render()` erzeugt weiter Staub (`game.parts.push`, Zeile ~1120), `update()`/`updateParts()` läuft in der Pause aber nicht → Partikel werden nie entfernt. Gemessen: `game.parts` wächst in der Pause stetig bei eingefrorener Distanz (Test `pause_parts`); bei 60 fps ≈ 7 Partikel/s, d. h. ~26.000 pro Stunde vergessener Pause. Sichtbar als eingefrorene Staubwolke an den Füßen (max. 500 werden gezeichnet).
**Fix-Vorschlag:** Bedingung um `state === 'play'` ergänzen: `if (game && state === 'play' && !game.dead && …)`. Gleiches gilt für `game.shake`, das in der Pause weiter abklingt (Zeile ~1137).

---

## F8 – [BEHOBEN in neuer Version]  Seitlicher Wechsel aufs Busdach knapp über der Dachkante tötet  (klein)

**Nachstellen:** Mit Sprungschuhen neben einem Bus springen und im Fallen, wenn der Held nur noch knapp über Dachhöhe ist (y 2,8–3,2), zum Bus wechseln. Die Seitenprüfung in `move()` lässt den Wechsel zu (`p.y >= o.h - 0.3`), während der ~0,05 s Spurwechsel fällt der Held aber unter 2,8 → Frontalkollisions-Regel greift → sofort tot. Test `side_fall`: 22 Tode bei 37 erlaubten Wechseln.
**Erwartet:** Entweder Landung auf dem Dach oder nur Stolpern (wie beim normalen seitlichen Anstoßen).
**Code:** `move()` Zeile ~325 vs. Kollision Zeile ~482.
**Fix-Vorschlag:** In der Kollision unterscheiden, ob der Bus von vorn erreicht wurde (`o.z > -0.45` im Vor-Frame) oder seitlich betreten: bei seitlichem Eintritt `p.lane` zurücksetzen und `bump()` statt `die()`. Einfacher: in `move()` vorausschauend prüfen (`p.y + p.vy*0.1 - 0.5*G*0.01 < o.h - 0.3` → blockiert).

---

## F9 – [BEHOBEN in neuer Version]  Enter löst den zuletzt angeklickten HUD-Button erneut aus  (klein, nur Tastatur/Desktop)

**Nachstellen:** Im Lauf den Pause-Button mit der Maus klicken, mit „P“ fortsetzen, dann Enter drücken → Spiel pausiert wieder (Button hat noch Fokus). Ebenso Ton-Button: Enter schaltet den Ton um. (Leertaste ist nicht betroffen, weil `preventDefault` greift.)
**Fix-Vorschlag:** Nach Klick `ev.currentTarget.blur()` bzw. den Buttons `tabindex="-1"` geben und in `keydown` bei Enter `preventDefault()`.

---

## F10 – [BEHOBEN in neuer Version]  Service Worker cached auch Fehlerantworten  (klein)

`sw.js`, fetch-Handler: Jede GET-Antwort wird ungeprüft in den Cache geschrieben (`c.put(e.request, copy)`), auch 404/500-Seiten oder die Login-Seite eines WLAN-Portals. Danach liefert der Offline-Fallback diese Fehlerseite statt des Spiels.
Reproduziert (`tests/r2_touch_sw.py`, SW auf localhost von Hand registriert): `fetch('gibtsnicht.png')` → 404 landet im Cache und wird offline wieder als 404 ausgeliefert. Würde der Server (GitHub Pages) einmal kurz 404/5xx für `index.html` liefern, wäre das Spiel danach offline kaputt. Nebenbefund: für unbekannte Dateien liefert der Offline-Fallback `index.html` (HTML als Bild/Script) – harmlos, aber unsauber; besser nur bei `request.mode === 'navigate'`.
Positiv: Installation cached alle 7 Dateien, Offline-Reload und Offline-Start über `./` funktionieren. Außerdem: kein Timeout bei „Netz zuerst“ – bei sehr schlechtem Netz hängt der Start, obwohl ein Cache da wäre (Vermutung, nicht gemessen).
Dateiliste (`FILES`) ist vollständig für den aktuellen Stand (index, manifest, 3 Icons, three.module.min.js).
**Fix-Vorschlag:** `if (res.ok && new URL(e.request.url).origin === location.origin) { …put… }`; optional `Promise.race` mit 3-s-Timeout auf den Cache.

---

## F11 – [BEHOBEN in neuer Version]  `die()` ohne eigenen Schutz gegen Doppelaufruf  (klein, Härtung)

Wird `die()` zweimal aufgerufen, werden die Münzen doppelt gutgeschrieben (direkt per Hook nachgestellt: Bank 500 → 514 bei 7 Münzen). Im aktuellen Code verhindern die Aufrufer das (`move()` prüft `game.dead`, `update()` kehrt früh zurück) – es wurde kein Spielweg gefunden, der es auslöst. Empfehlung: erste Zeile `if (g.dead) return;`.

---

## F12 (alte Fassung, Stand db18da1) – Menü: Heldenkarten abgeschnitten – im Hochformat BEHOBEN durch neues Menü, Rest siehe oben

**Nachstellen:** Spiel bei 320×568 (iPhone SE 1) oder im Querformat (568×320, 844×390, 932×430 – z. B. iPhone im Safari-Tab drehen) öffnen. Screenshots: `shots/menu_320x568.png`, `shots/menu_568x320.png`, `shots/menu_932x430.png`.
Gemessen (`tests/r2_layout.py`): Die Karte braucht 320 px Höhe, der Kartenbereich `.cards` wird aber zusammengequetscht auf 179 px (320×568) bzw. 20–41 px (Querformat). Name, Beschreibung und der Button WÄHLEN/FREISCHALTEN liegen außerhalb des sichtbaren Bereichs (`elementFromPoint` trifft den Button nicht). Im Querformat ragt zusätzlich das Logo oben aus dem Bild (top = −25 px) und der Hilfetext unten heraus. Bei 390×664 / 393×659 (iPhone im Safari-Tab mit Adressleiste) wird der Button um 5–10 px angeschnitten, ab 375×667 passt es knapp, ab 390×844 sauber.
**Erwartet:** Karten vollständig sichtbar oder Menü scrollbar.
**Ursache:** `.cards` hat `overflow-x:auto` (damit Mindesthöhe 0) und darf als Flex-Kind schrumpfen; `.screen` hat kein `overflow-y`.
**Code:** CSS Zeile ~39 (`.screen`), ~43 (`.cards`), ~44 (`.card`), ~45 (`.card img.portrait { height:150px }`).
**Fix-Vorschlag:**
```css
.cards { flex-shrink:0; }
#menu { justify-content:flex-start; overflow-y:auto; touch-action:pan-y; }   /* bzw. safe center */
#menu > :first-child { margin-top:auto; }  #menu > :last-child { margin-bottom:auto; }
@media (max-height:620px) { .card img.portrait { height:90px; } .logo { font-size:40px; } .help { display:none; } }
```

---

## F13 (alte Fassung, Stand db18da1) – GPU-Speicherleck beim Heldenwechsel – weiter offen, aktuelle Fassung siehe oben

**Nachstellen:** Im Menü zwischen Helden hin- und herwechseln (oder Läufe mit wechselnden Helden). `renderer.info.memory.geometries` wächst je Wechsel um ~3 und fällt nie: Start 46 → nach 100 Wechseln 535 → nach 200 Wechseln 835 (`tests/r2_mem.py`). Über 60 Läufe mit festem Helden wächst dagegen nichts (Szene, Texturen, Programme stabil; Arrays `obs/items/parts/blds/rings` bleiben klein: max. 6/66/111/42/2).
**Ursache:** `buildHero()` erzeugt pro Aufruf neue Geometrien (`ConeGeometry`, `SphereGeometry`, `TorusGeometry`, `CylinderGeometry`, `ShapeGeometry`) und ~10 Materialien; in `render()` wird das alte Modell nur mit `scene.remove()` entfernt (Zeile ~1090), ebenso die 4 Porträt-Modelle in `makePortraits()`.
**Fix-Vorschlag:** Modelle cachen (`heroCache[h.id] = heroCache[h.id] || buildHero(h)`) – dann wird jeder Held genau einmal gebaut; oder beim Entfernen `root.traverse(o => { if (o.isMesh && !SHARED.has(o.geometry)) o.geometry.dispose(); … material.dispose(); })`.

---

## Geprüft und in Ordnung (Runde 1b)

- Touch: Wischen links/rechts/hoch/runter, ein Wisch = genau eine Aktion, kurzer Wisch (< 28 px) = nichts, Doppeltipp (50/150 ms) löst Kraft aus, langsamer Doppeltipp nicht, Kraft-Button per Tipp, Wisch ab Kraft-Button bewegt den Helden nicht, Pause/Weiter per Tipp, Karten lassen sich per Finger horizontal scrollen.
- Resize/Rotation im Lauf (844×390, 320×568, 1×1, 2000×1200): keine Fehler, Canvas-Größen korrekt.
- Game-Over- und Spiel-HUD bei 320×568 bis 932×430 bedienbar (Stat-Kacheln bei 320 px Breite 3 px über den Rand – kosmetisch).
- WebGL-Kontext bleibt über 60 Läufe erhalten; keine Konsolenfehler.

## Geprüft und in Ordnung (Runde 1)

- Generator: 5 × 20.000 Reihen bei Tempo 20/22/30/38/44: immer eine Spur, die in zwei aufeinanderfolgenden Reihen frei ist; nie alle drei Spuren blockiert; Mindestabstand ≥ 0,8 s (≥ 0,9 s bei Tempo 20), auch hinter Bus-Enden; kein Item in einem Hindernis.
- Bot (perfekte Reaktion) überlebt 8 × 20 km ohne Kraft und 4 Helden × 5 × 12 km mit Kraft (einzige Ausnahme: F3).
- Ducken: feste 0,6 s, nicht verlängerbar; in der Luft → schneller Fall, dann Ducken.
- Busdach: Landen mit Sprungschuhen, Herunterlaufen am Ende, seitliches Anstoßen = Stolpern, zweites Stolpern = Tod.
- Tod: Eingaben ohne Wirkung, Münzen einmal gebucht, Rekord gespeichert, „NOCHMAL“ startet sauber.
- Shop: zu wenig Münzen → Button gesperrt; Kauf zieht korrekt ab; Doppelklick kauft nicht doppelt; Auswahl bleibt nach Reload.
- Tab-Wechsel pausiert; Rückkehr bleibt pausiert.
- dt = 5 s, 0, 1e-9: keine NaN-Werte.
- Konsole: keine Fehler (nur SwiftShader-ReadPixels-Hinweise der Testumgebung).
