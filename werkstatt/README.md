# Werkstatt

Alles, was man zum Weiterbauen braucht, aber nicht auf die Website gehört. Zuerst `bash werkstatt/einrichten.sh`.

| Ordner oder Datei | Wofür |
|---|---|
| `bauen.py` | Nach jeder Änderung an `index.html` starten. Baut Testseite, Schutzregel, Rechtstexte und Artifact-Fassungen |
| `veroeffentlichen.sh` | Lädt die Testseite oder die echte Website hoch |
| `recht/` | Datenschutz, AGB, Widerruf, Impressum, Konto löschen. Texte in `texte.py` |
| `tests/` | Browser-Tests, siehe unten |
| `pruefen/test.sh` | Sucht Fehler im Programmcode (ESLint) |
| `lauf/` | Prüft den Lauf-Motor (`node werkstatt/lauf/test.mjs`), `vektoren.mjs` schreibt die Vergleichsdaten für Android |
| `regeln/` | Firestore-Regeln mit Platzhalter statt Admin-Adresse, `test.sh` prüft sie |
| `ki-dienst/` | Prüft den Cloudflare-Dienst aus `server/ki` ohne Cloudflare-Konto |
| `kurzbefehl/` | Baut den iPhone-Kurzbefehl für die Apple Watch |
| `ferien/` | Baut die Ferien- und Feiertagsdaten |
| `foto-ki/` | Skripte, mit denen die Bilderkennung gebaut wurde |
| `symbol/` | App-Symbole |
| `playstore/` | Texte und Bilder für den Play Store, `pruefen.py` prüft Längen und Größen |

## Tests

`tests/pfad.py` wechselt beim Start in den Ordner `tests` und sucht den Browser. `srv.sh` startet die Server (8765 Website, 8767 Testordner, 8769 App), `srv.sh aus` beendet sie. `tests/fbmock.js` spielt Firebase nach, es werden nie echte Daten angefasst. Das richtige Passwort im Nachbau ist `richtig1`.

Schnelle Runde nach jeder Änderung: `bash werkstatt/tests/schnell.sh`. Weitere wichtige Tests:

| Test | Was er macht |
|---|---|
| `sim/zust.py 390x844 d` | Einwilligung, dann Einrichtung (d = dunkel, h = hell) |
| `sim/einr.py 390x844 d` | Einrichtung und Führung durch die App |
| `sim/monat.py lena 30` | 30 Tage mit einer erfundenen Person: `lena` (Anfängerin, kostenlos), `marco` (fortgeschritten, Pro), `ute` (älter, wenig Zeit). Dauert 10 bis 25 Minuten |
| `sim/affe.py 1,2 300` | klickt 300 Mal zufällig herum, mit `leer` am Ende ohne Daten |
| `sim/lauftest.py d` | Laufen aufzeichnen, mit `karte` am Ende samt Karte |
| `xss.py`, `csp.py` | Schadcode in Eingaben, Schutzregel |
| `nativ/t2.py`, `nativ/t4.py` | Android-Teil mit nachgebautem Android: Mitteilungen, Health Connect, Zurück-Taste, Laufen im Hintergrund |
| `kontrast2.py`, `fer.py`, `fer2.py`, `essen2` in `sim/` | Lesbarkeit, Ferien, Essenssuche |

Die übrigen Dateien (`t22` bis `t65`, `w1` bis `w10`, `c*`, `d*`, `e*`, `g*`, `k*`) prüfen einzelne ältere Funktionen. Am 25.12.2026 mit Version 32 gelaufen und in Ordnung: t22, t24, t28, t51, t54, t60, t63, t64, t65, w1, w2, w3, w6, e1, e3, c5, d1, g9, fer, fer2, csp, xss, kontrast2. `t26` und `t30` sind nur noch Testdaten für andere Tests. `upd.py` prüft die automatischen Updates auf Port 8443. `t20` sucht einen Knopf an einer alten Stelle, `t21` braucht einen Aufbau, den es nicht mehr gibt (dafür läuft `upd.py`). `t41` dauert viele Minuten und blieb am 25.12.2026 an einem Klick hängen, der Grund ist nicht geklärt. `tq` braucht einen eigenen Server auf Port 8772. `t45` braucht `prevfree.html`, `t61` und `t62` einen eigenen Server auf Port 8766. `g5` braucht `prevt.html`, eine Testseite, die nicht mehr gebaut wird. `e2`, `e4`, `k1` bis `k3` und `ki1` brauchen Fotos oder Videos aus `foto-ki/daten`, die aus Lizenzgründen nicht im Repo liegen.
