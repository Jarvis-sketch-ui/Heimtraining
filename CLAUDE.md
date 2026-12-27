# Mantaro (früher Heimtraining): Regeln und Überblick

Trainings-App als Website (https://jarvis-sketch-ui.github.io/Heimtraining/) und bald als iPhone-App im App Store. Android liegt still, die Dateien bleiben. Lies zuerst `docs/STAND.md`, dort steht, was fertig ist und was fehlt.

## Zusammenarbeit

- Antworte auf Deutsch, kurz, ohne Fachwörter. Der Nutzer programmiert nicht und schaut oft am iPhone.
- **Nichts wird ohne sein Ja öffentlich.** Seine Regel: „Mach ab jetzt immer, wenn wir was testen, erst eine unveröffentlichte Version. Ich schaue sie mir an, und wenn sie mir gefällt, machst du sie öffentlich.“ Also erst Testseite `/test/`, dann fragen, dann die echte Website.
- Bitte um Freigabe immer als eine klare Frage am Ende: was wird wohin hochgeladen.
- Das Repo ist öffentlich. Nie hinein: Admin-E-Mail, Namen, geheime Uhr-Adresse, Schlüssel. Private Dateien gehören nach `privat/` (git ignoriert den Ordner).
- Keine Behauptung ohne Prüfung. Nicht auf echten Geräten Getestetes offen sagen.
- Kein Geld und keine bezahlten Credits ohne Nachfrage ausgeben.

## Zweige

- `main` ist die öffentliche Website. Alles, was dort landet, ist nach 1 bis 2 Minuten online.
- `werkstatt` ist der Arbeitszweig mit allem. Hier arbeiten und regelmäßig committen und pushen. **Nie `werkstatt` in `main` mergen**, sonst geht Unfertiges online.
- Hochladen nur mit `werkstatt/veroeffentlichen.sh`, das kopiert die richtigen Dateien.

## Befehle

```
bash werkstatt/einrichten.sh                      # einmal pro Sitzung (mit "android" auch das SDK)
python3 werkstatt/bauen.py                        # nach jeder Änderung an index.html
bash werkstatt/tests/schnell.sh                   # wichtigste Tests, etwa 5 Minuten
bash werkstatt/pruefen/test.sh                    # Fehler im Code suchen
bash werkstatt/regeln/test.sh                     # Datenbank-Regeln
python3 android-app/bauen.py test apk             # Android-Testapp (liegt still)
bash werkstatt/veroeffentlichen.sh test "Text"    # Testseite
bash werkstatt/veroeffentlichen.sh echt "Text"    # echte Website, nur nach Ja
```

## So läuft eine Änderung

1. `index.html` ändern. Die ganze App steckt in dieser Datei, siehe `docs/TECHNIK.md`.
2. Neue Version: `APP_VER` erhöhen und oben in `NEWS` in einfachen Worten schreiben, was neu ist. **Die App soll sich verkaufen:** Jeder Punkt nennt den Nutzen und macht Lust, höchstens fünf Punkte, Kleinigkeiten nur als „Kleine Fehler behoben“. Nichts versprechen, was nicht stimmt. Dasselbe gilt für „Neue Funktionen“ im App Store. `APP_VER` ist nur die innere Nummer für die Update-Suche. Der Nutzer sieht `VER`: Im App Store geht es mit 1.0 los, jedes Update zählt 1.1, 1.2 …, große Updates 2.0, 3.0. Bis zum Start im App Store bleibt `VER` auf 1.0. `ios-app/bauen.py` trägt beide ins Xcode-Projekt ein.
3. `python3 werkstatt/bauen.py`, dann Tests. Neues am Handy-Format ansehen, hell und dunkel, 390 und 320 Pixel breit.
4. Testseite hochladen, Nutzer fragen, erst nach Ja `echt`.

## Stolperfallen

- Neue Felder in `S.cfg` müssen in `normCfg` stehen, sonst gehen sie beim Speichern verloren. `set.*` bleibt von selbst erhalten.
- Ohne `bauen.py` stimmen die Prüfsummen in der Schutzregel nicht und die Seite bleibt leer.
- `test/index.html`, `test/admin/`, `v.txt`, `recht/*.html` werden erzeugt, nie von Hand ändern.
- Nutzerdaten nie überschreiben oder zurücksetzen. Es gab früher Datenverlust, das darf nicht wieder passieren.
- Kommentare mit `//` in den langen Einzeilern schalten den Rest der Zeile ab.
- Alles in `index.html` für Android muss hinter `NAT()` stehen, damit die Website gleich bleibt.

Mehr: `docs/TECHNIK.md`, `docs/ANDROID.md`, `docs/ENTSCHEIDUNGEN.md`, `docs/VIDEOS.md`, `werkstatt/README.md`.
